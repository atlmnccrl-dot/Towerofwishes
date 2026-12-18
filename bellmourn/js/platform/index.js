// The platform: ads, the store, consent and the developer tools, for the game (game.js) to use. On Android
// it talks to the native app (bridge.js); in a plain browser there are no ads and no purchases (the game is the
// same, the shop says where it can be used). Developer builds (Android 'internal' flavour, or localhost with
// ?dev=1) add the developer tools; nothing a developer tool does ever reaches Google Play: simulated ownership
// lives apart (DEV.key) and is ignored entirely in any other build.
import { call, on, nativeInfo, useSimulator, mode } from './bridge.js';
import { DEV } from './config.js';
import { Store } from './store.js';
import { Ads } from './ads.js';
import { productById } from './catalog.js';
import { Notify } from './notify.js';

function load(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* */ } }
const localDev = () => { try { return /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && new URLSearchParams(location.search).get('dev') === '1'; } catch (e) { return false; } };

class Dev {
  constructor(on) { this.on = on; const d = (on && load(DEV.key)) || {}; this.sim = on && Array.isArray(d.sim) ? d.sim.filter((id) => productById(id)) : []; this.pretendOffline = on && !!d.pretendOffline; this.ignoreCaps = on && !!d.ignoreCaps; }
  persist() { if (this.on) save(DEV.key, { sim: this.sim, pretendOffline: this.pretendOffline, ignoreCaps: this.ignoreCaps }); }
  toggleSim(id) { if (!this.on) return; this.sim = this.sim.includes(id) ? this.sim.filter((x) => x !== id) : [...this.sim, id]; this.persist(); }
  clearSim() { this.sim = []; this.persist(); }
}

export const Platform = {
  game: null, info: null, mode: 'none', dev: new Dev(false), ads: null, store: null, notify: null,
  consent: { canRequestAds: false, privacyRequired: false, status: 'unknown' }, ready: false, listeners: new Set(),
  get native() { return this.mode === 'native'; },
  init(game) {
    this.game = game; this.info = nativeInfo();
    const dev = this.info ? !!this.info.dev : localDev();
    this.dev = new Dev(dev);
    if (!this.info && dev) useSimulator(makeSimulator(this));
    this.mode = mode();
    this.ads = new Ads(this); this.store = new Store(this);
    if (this.info && this.info.ads) this.ads.testMode = this.info.ads.testMode !== false;
    on('consent', (d) => { Object.assign(this.consent, d); if (d.canRequestAds !== undefined) this.ads.canRequest = !!d.canRequestAds; });
    on('app', (d) => this.onApp(d));
    this.store.subscribe(() => this.changed());
    this.notify = Notify.init(this);
    if (this.mode !== 'none') {
      call('consent.status', {}, 8000).then((d) => { Object.assign(this.consent, d); this.ads.canRequest = !!d.canRequestAds; }).catch(() => {});
      this.ads.refresh(); this.store.connect();
    }
    this.ready = true; return this;
  },
  subscribe(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); },
  changed() { for (const fn of this.listeners) { try { fn(this); } catch (e) { console.error(e); } } },
  // the app went to the background and came back: hold a fight, and ask the store again (a refund elsewhere)
  onApp(d) {
    const g = this.game; if (!g) return;
    if (d.type === 'pause') { if (g.state === 'play') g.go('pause'); try { g.persist(); } catch (e) { /* */ } }
    if (d.type === 'resume') { this.store.restore(true); this.ads.refresh(); }
    if (d.type === 'back' && g.state === 'title' && this.native) { call('app.minimize', {}, 3000).catch(() => {}); return; } // back at the title leaves the app
    if (d.type === 'back') { try { const o = { key: 'Escape', code: 'Escape', bubbles: true }; dispatchEvent(new KeyboardEvent('keydown', o)); setTimeout(() => dispatchEvent(new KeyboardEvent('keyup', o)), 60); } catch (e) { /* */ } }
  },
  privacyRequired() { return this.native && !!this.consent.privacyRequired; },
  showPrivacyOptions() { return call('consent.privacyForm', {}, 0).then((d) => { Object.assign(this.consent, d || {}); this.ads.canRequest = !!this.consent.canRequestAds; }).catch(() => {}); },
  // a short buzz (game.buzz decides when): the app's haptics on Android, the Vibration API where a browser has it
  haptic(kind) { if (this.native) { call('app.haptic', { kind }, 2000).catch(() => {}); return; } try { if (navigator.vibrate) navigator.vibrate(kind === 'heavy' ? 35 : 12); } catch (e) { /* */ } },
  openUrl(url) { if (this.native) return call('app.openUrl', { url }, 5000).catch(() => {}); try { window.open(url, '_blank', 'noopener'); } catch (e) { /* */ } return Promise.resolve(); },
};

// ---- the developer's simulated provider: localhost with ?dev=1 only. Ads are a plain overlay that says what it
// is; purchases go to the developer's simulated list, never to the owned list the store keeps.
function makeSimulator(P) {
  const state = { rewarded: 'ready', interstitial: 'ready' };
  const emit = (recv, event, data) => setTimeout(() => recv({ event, data: { ...data, simulated: true } }), 0);
  return {
    post({ id, cmd, args }, recv) {
      const ok = (data) => setTimeout(() => recv({ id, ok: true, data: { ...data, simulated: true } }), 30);
      const fail = (code) => setTimeout(() => recv({ id, ok: false, error: { code, message: code } }), 30);
      if (P.dev.pretendOffline) return fail('offline');
      if (cmd === 'ads.status') return ok({ state, canRequest: true, testMode: true });
      if (cmd === 'consent.status' || cmd === 'consent.privacyForm') return ok({ canRequestAds: true, privacyRequired: true, status: 'simulated' });
      if (cmd === 'ads.load') { setTimeout(() => { state[args.kind] = 'ready'; emit(recv, 'ads', { kind: args.kind, state: 'ready' }); }, 400); return ok({}); }
      if (cmd === 'ads.show') {
        if (state[args.kind] !== 'ready') return fail('not-ready');
        state[args.kind] = 'none'; ok({});
        const el = document.createElement('div'); el.style.cssText = 'position:fixed;inset:0;z-index:20;background:#0b0d12;color:#e8dcc0;font:20px monospace;display:flex;align-items:center;justify-content:center;text-align:center';
        let n = 3; const draw = () => { el.innerHTML = 'SIMULATED ' + args.kind.toUpperCase() + ' AD<br><small>developer build on this computer only: no real ad</small><br><br>' + (n > 0 ? n : 'tap to close'); };
        draw(); document.body.appendChild(el); emit(recv, 'ad', { type: 'showed', token: args.token });
        const tick = setInterval(() => { n--; draw(); if (n <= 0) { clearInterval(tick); if (args.kind === 'rewarded') emit(recv, 'ad', { type: 'reward', token: args.token, amount: 1 }); el.onclick = () => { el.remove(); emit(recv, 'ad', { type: 'dismissed', token: args.token }); }; } }, 700);
        return;
      }
      if (cmd === 'billing.products') return ok({ products: args.ids.map((pid) => ({ id: pid, price: '$' + (productById(pid) || { usd: 0 }).usd.toFixed(2), micros: Math.round((productById(pid) || { usd: 0 }).usd * 1e6), currency: 'USD', title: pid })), unfetched: [] });
      if (cmd === 'billing.restore') return ok({ purchases: [] });
      if (cmd === 'billing.buy') { ok({ status: 'launched' }); setTimeout(() => { if (!P.dev.sim.includes(args.id)) P.dev.toggleSim(args.id); emit(recv, 'purchase', { productId: args.id, status: 'purchased' }); }, 600); return; }
      if (cmd === 'app.openUrl') { try { window.open(args.url, '_blank', 'noopener'); } catch (e) { /* */ } return ok({}); }
      return fail('unknown-command');
    },
  };
}
