// The store: what the player owns, what each product costs here, buying and restoring. The store app (Google
// Play; later Apple) is the source of truth: on every launch and every return to the game the full list of
// purchases is asked for again, and what is not in it any more (a refund, a revoked purchase) is no longer owned.
// Between answers (offline) the last known list stands (STORE.cacheKey). Entitlements are never granted from a
// purchase the native side has not reported as PURCHASED; a PENDING one is shown as pending and grants nothing.
import { call, on } from './bridge.js';
import { STORE } from './config.js';
import { productIds, productById, entitlementsOf, canBuy, coverage, liveProducts } from './catalog.js';
import { fontHas } from '../engine/ui.js';
// a price the game's pixel font can draw: Google Play's own text, else the currency code and the amount
export const priceText = (p) => (p.price && fontHas(p.price) ? p.price : (p.currency ? p.currency + ' ' + (p.micros / 1e6).toFixed(2) : String(p.price || '')));

function load(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } }

export class Store {
  constructor(platform) {
    this.P = platform; const c = load(STORE.cacheKey) || {};
    this.owned = Array.isArray(c.owned) ? c.owned.filter((id) => productById(id)) : []; // purchased product ids
    this.pending = []; this.prices = {}; this.unfetched = []; this.state = 'idle'; this.lastError = null; this.verified = c.verified || {};
    this.lastSync = c.at || 0; this.listeners = new Set(); this.waiting = new Map(); // productId -> resolve of a buy()
    on('purchases', (d) => this.onPurchases(d));
    on('purchase', (d) => this.onPurchaseResult(d));
  }
  get available() { return this.P.mode !== 'none' && !this.P.dev.pretendOffline; }
  subscribe(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); }
  changed() { save(STORE.cacheKey, { owned: this.owned, verified: this.verified, at: this.lastSync }); for (const fn of this.listeners) { try { fn(this); } catch (e) { console.error(e); } } }

  // what counts as owned: the store's purchases, plus (developer builds only) simulated ones, kept apart
  ownedIds() { const sim = this.P.dev.on ? this.P.dev.sim : []; return [...new Set([...this.owned, ...sim])]; }
  entitlements() { return entitlementsOf(this.ownedIds()); }
  owns(ent) { return this.entitlements().has(ent); }
  ownsProduct(id) { return this.ownedIds().includes(id); }
  isPending(id) { return this.pending.includes(id); }
  canBuy(id) { return this.available && !this.isPending(id) && canBuy(id, this.ownedIds()); }
  coverage(id) { return coverage(id, this.entitlements()); }
  // the shop's list: the catalog with the store's localised price (null until the store answers)
  products() { return liveProducts().map((p) => ({ ...p, price: this.prices[p.id] || null, missing: this.unfetched.includes(p.id) })); }

  async connect() {
    if (!this.available) { this.state = 'unavailable'; this.changed(); return; }
    this.state = 'loading';
    try {
      const d = await call('billing.products', { ids: productIds() }, 20000);
      this.prices = {}; for (const p of d.products || []) this.prices[p.id] = { text: priceText(p), raw: p.price, micros: p.micros, currency: p.currency, title: p.title };
      this.unfetched = d.unfetched || []; this.state = 'ready'; this.lastError = null;
    } catch (e) { this.state = 'error'; this.lastError = { where: 'products', code: e.code || 'error', message: e.message }; }
    await this.restore(true); this.changed();
  }
  // ask the store for everything owned (also what "RESTORE PURCHASES" does); quiet: no error shown
  async restore(quiet = false) {
    if (!this.available) return { ok: false, code: 'unavailable' };
    try { const d = await call('billing.restore', {}, 20000); this.onPurchases({ ...d, complete: true }); return { ok: true, owned: this.owned.slice() }; }
    catch (e) { if (!quiet) this.lastError = { where: 'restore', code: e.code || 'error', message: e.message }; this.changed(); return { ok: false, code: e.code || 'error' }; }
  }
  // buy: resolves when the store has an answer: { status: 'purchased' | 'pending' | 'canceled' | 'error' | 'owned' }
  buy(id) {
    const p = productById(id); if (!p || !p.live) return Promise.resolve({ status: 'error', code: 'unknown-product' });
    if (!this.available) return Promise.resolve({ status: 'error', code: 'unavailable' });
    if (!canBuy(id, this.ownedIds())) return Promise.resolve({ status: 'owned' });
    if (this.waiting.has(id)) return Promise.resolve({ status: 'error', code: 'in-progress' });
    return new Promise((resolve) => {
      this.waiting.set(id, resolve);
      call('billing.buy', { id }, 0).then((d) => { if (d && d.status && d.status !== 'launched') this.onPurchaseResult({ productId: id, ...d }); })
        .catch((e) => this.onPurchaseResult({ productId: id, status: 'error', code: e.code || 'error', message: e.message }));
    });
  }
  // the native side's purchase list: complete = the whole list (replace: what is gone is no longer owned)
  onPurchases(d) {
    const list = d.purchases || []; const bought = [], pend = [];
    for (const pu of list) for (const id of (pu.products || [pu.productId]).filter(Boolean)) {
      if (!productById(id)) continue;
      if (pu.state === 'purchased') { bought.push(id); this.verified[id] = !!pu.verified; } else if (pu.state === 'pending') pend.push(id);
    }
    if (d.complete) { this.owned = [...new Set(bought)]; this.pending = [...new Set(pend)]; this.lastSync = Date.now(); }
    else { this.owned = [...new Set([...this.owned, ...bought])]; this.pending = [...new Set([...this.pending.filter((id) => !bought.includes(id)), ...pend])]; }
    for (const id of bought) this.settle(id, { status: 'purchased' });
    for (const id of pend) this.settle(id, { status: 'pending' });
    this.changed();
  }
  onPurchaseResult(d) {
    const id = d.productId;
    if (d.status === 'purchased' && id) { if (d.simulated) this.changed(); /* the simulator put it in the developer's list */ else if (!this.owned.includes(id)) { this.owned.push(id); this.changed(); } }
    if (d.status === 'note') { this.lastError = { where: 'acknowledge', code: d.code || 'note', message: '' }; return; } // informational: settles nothing
    if (d.status === 'error') this.lastError = { where: 'buy', code: d.code || 'error', message: d.message || '' };
    if (id) this.settle(id, d); else for (const k of [...this.waiting.keys()]) this.settle(k, d);
  }
  settle(id, d) { const r = this.waiting.get(id); if (r) { this.waiting.delete(id); r(d); } }
}
