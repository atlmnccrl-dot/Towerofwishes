// BoonScreen({ run, offers, source, title?, show?, rerolls?, rerollCost?, adReroll? }, { pick(id), reroll(), adReroll() }):
// the boons a voice offers, as three cards side by side (cards.js draws them), over the fight's ground, dimmed. Nothing
// else is on the screen but a line saying what to do, TAKE, and REROLL when there is one to use.
// Touch: a tap chooses a card, a second tap on it (or TAKE) takes it. Mouse: hover chooses, a click takes. Keys and
// pad: left and right choose, confirm takes; down goes to REROLL, up comes back. show: the element the road promised.
// Taking a card sends its light into the warden (a ring on the ground, embers), then pick(id). REROLL turns the hand
// over (reroll() may return the new offers, or the game calls setOffers(offers) / open() again).
import { Screen, PAL, ease, clamp, resOf, rgb, backdrop, button, alpha } from './kit.js';
import { icon, sigil, sigilName, iconSize, COST_ICON } from './icons.js';
import { drawBoonCard, cardLayout, defOf } from './cards.js';
import { CALM } from '../engine/calm.js';

const DEAL = 0.18, STAGGER = 0.05;        // each card rises into place, one just behind the other (0.28 s in all; then taps count)
const LAND = 0.2, SENT = 0.42;            // a card is taken: its light lands in the warden, then pick()
const SENT_GROW = 0.7;                    // a GROW card stays a breath longer, for its pips to be seen filling
const OUT = 0.16;                         // a hand put away for a reroll
const AGAIN = 0.15;                       // a second tap takes; one this close behind the first is the same thumb, still fighting

export class BoonScreen extends Screen {
  onOpen(d) {
    this.offers = (d.offers || []).slice(0, 3); this.phase = 'deal'; this.phaseT = 0; this.sel = -1; this.selT = 0; this.picked = -1; this.sent = false; this.landed = false; this.hot = [0, 0, 0]; this.dealt = [];
    const g = this.game; this.inWorld = !!(g && g.r && g.r.scene && g.world && g.world.hero && g.levelId !== 'map' && !g.inHaven && !d.veil);
    this.focusId = 'take';
  }
  setOffers(offers) { const d = { ...this.data, offers }; this.data = d; this.onOpen(d); }
  rerollState() {
    const d = this.data, run = d.run || {}; const free = d.rerolls ?? d.freeRerolls ?? run.rerolls ?? 0; const cost = d.rerollCost ?? null; const has = typeof this.handlers.reroll === 'function';
    const paid = has && (free > 0 || (cost !== null && (run.embers ?? 0) >= cost));
    // none left: one more for a rewarded ad, when the game offers it (d.adReroll, handlers.adReroll)
    const ad = !paid && !!(typeof d.adReroll === 'function' ? d.adReroll() : d.adReroll) && typeof this.handlers.adReroll === 'function';
    return { free, cost, can: paid || ad, ad, show: ad || (has && (free > 0 || cost !== null)) };
  }
  // the line at the top, the cards, the buttons under them
  layout(ui) {
    const B = this.box(ui); const n = Math.max(1, this.offers.length); const gap = 6, bh = 24; const top = B.T + 13, footY = B.B - bh; const h = footY - 7 - top;
    const w = Math.min(136, Math.floor((B.R - B.L - gap * 2) / 3)); const all = w * n + gap * (n - 1); const x0 = Math.round((B.L + B.R - all) / 2);
    const key = w + 'x' + h; if (!this.card || this.cardKey !== key || this.cardOf !== this.offers) { this.card = cardLayout(ui, this.offers, w, h); this.cardKey = key; this.cardOf = this.offers; }
    return { B, n, gap, bh, top, footY, w, h, x0, all, x: (i) => x0 + i * (w + gap) };
  }
  // the cards count as one row: left and right choose among them, down goes to the reroll, up comes back
  onDir(dir) {
    if (this.phase !== 'idle') return true; this.keyMode = true; const re = this.items.find((x) => x.id === 'reroll' && !x.disabled);
    if (dir[1]) { const id = dir[1] > 0 && re ? 'reroll' : 'take'; if (id !== this.focusId) { this.focusId = id; this.sound('ui'); } return true; }
    const n = this.offers.length; this.focusId = 'take'; this.choose(this.sel < 0 ? (dir[0] > 0 ? 0 : n - 1) : (this.sel + dir[0] + n) % n); return true;
  }
  choose(i, quiet) { if (i === this.sel) return; this.sel = i; this.selT = 0; if (!quiet && i >= 0) this.sound('ui'); }
  onTap(id, it, how) {
    if (this.phase !== 'idle') return;
    if (id === 'reroll') { this.doReroll(); return; }
    if (id === 'take') { if (this.sel >= 0) this.takeTapped(how); else if (how.key) this.choose(Math.floor((this.offers.length - 1) / 2)); return; }
    if (id.startsWith('card')) { const i = +id.slice(4); this.focusId = 'take'; if (how.touch && this.sel !== i) this.choose(i); else this.takeTapped(how, i); }
  }
  takeTapped(how, i = this.sel) { if (how.touch && this.selT < AGAIN) return; this.take(i); }
  take(i) { const o = this.offers[i]; if (!o || this.phase !== 'idle') return; this.picked = i; this.sel = i; this.phase = 'pick'; this.phaseT = 0; this.landed = false; this.sent = false; this.sound('dash'); this.sound('uiOk'); }
  // the card's light lands in the warden: a ring on the ground, embers, in its colour
  land() {
    const o = this.offers[this.picked]; if (!o) return; const g = this.game; const R = resOf(defOf(o).res); const L = this.layout(this.ui); const cx = L.x(this.picked) + L.w / 2, cy = L.top + this.card.band / 2;
    this.ring(cx, cy, R.col, 40, 0.4); this.burst(cx, cy, R.col, 18, 80);
    if (this.inWorld && g.world && g.world.hero && g.fx) { const h = g.world.hero; const c = rgb(R.col).map((v) => 0.15 + v / 255 * 2.4);
      try { g.fx.shockRing(h.x, h.z, 3.2, c, 0.6); g.fx.embers(h.x, 1, h.z, 40, c); g.fx.emit(h.x, 1.2, h.z, { n: 30, speed: 2.4, life: 0.6, grav: -1, color: c, size: 1 }); } catch (e) { /* the page still works without them */ } }
  }
  doReroll() {
    const rs = this.rerollState(); if (!rs.can || this.phase !== 'idle' || this.adWait) { this.deny(this.items.find((x) => x.id === 'reroll')); return; }
    if (rs.ad) { this.adWait = true; Promise.resolve(this.call('adReroll')).then((ok) => { this.adWait = false; if (ok && this.phase === 'idle') this.doReroll(); }); return; } // the ad is watched first, then the reroll
    this.phase = 'out'; this.phaseT = 0; this.sound('dash');
  }
  onUpdate(dt) {
    this.phaseT += dt; this.selT += dt; const n = this.offers.length;
    if (this.phase === 'deal') {
      for (let i = 0; i < n; i++) if (!this.dealt[i] && this.phaseT >= i * STAGGER) { this.dealt[i] = true; this.sound('ui'); }
      if (this.phaseT >= (n - 1) * STAGGER + DEAL) { this.phase = 'idle'; this.phaseT = 0; }
    } else if (this.phase === 'pick') {
      const o = this.offers[this.picked]; const wait = o.grow ? SENT_GROW - SENT : 0;
      if (!this.landed && this.phaseT >= LAND + wait) { this.landed = true; this.land(); }
      if (this.phaseT >= SENT + wait && !this.sent) { this.sent = true; this.call('pick', o.id); }
    } else if (this.phase === 'out' && this.phaseT >= OUT) {
      const r = this.call('reroll'); if (Array.isArray(r)) this.setOffers(r); else if (this.phase === 'out') this.setOffers(this.data.offers || this.offers);
    }
    // the mouse chooses by resting on a card
    if (this.phase === 'idle' && this.pointer && !this.pointer.touch && this.hoverId && this.hoverId.startsWith('card')) this.choose(+this.hoverId.slice(4), true);
    for (let i = 0; i < 3; i++) { const want = this.sel === i && this.phase !== 'out' ? 1 : 0; this.hot[i] += (want - this.hot[i]) * Math.min(1, dt * 16); }
  }

  render(ui) {
    const t = this.t; const L = this.layout(ui); const { B, n } = L; const taking = this.phase === 'pick', idle = this.phase === 'idle';
    if (this.inWorld) ui.rect(0, 0, ui.w, ui.h, 'rgba(4,5,8,0.74)'); else backdrop(ui, t, { veil: this.data.veil || 0.82, motes: 0, tint: '#1a1420' });
    // ---- what to do, and what the road promised
    const away = taking ? 1 - clamp(this.phaseT / 0.15) : 1;
    alpha(ui, away, () => {
      const show = this.data.show ? resOf(this.data.show) : null; const title = this.data.title || 'CHOOSE A BOON'; // PROPOSAL
      if (!show) { ui.text(title, L.x0 + L.all / 2, B.T - 1, { align: 'center', color: PAL.text }); return; }
      ui.text(title, L.x0, B.T - 1, { color: PAL.text }); const pre = 'THIS PLACE GIVES', sw = iconSize(sigilName(show.id)).w; let x = L.x0 + L.all - ui.measure(show.name); ui.text(show.name, x, B.T - 1, { color: show.hi }); // PROPOSAL
      x -= sw + 4; sigil(ui, show.id, x, B.T - 1); x -= ui.measure(pre) + 5; if (x > L.x0 + ui.measure(title) + 10) ui.text(pre, x, B.T - 1, { color: PAL.dim });
    });
    // ---- TAKE comes first, so confirm lands on it
    const mid = L.x0 + Math.round((L.all - L.w) / 2); const st = this.hit('take', mid, L.footY, L.w, L.bh); const ready = (idle && this.sel >= 0) || taking;
    // ---- the cards
    for (let i = 0; i < n; i++) {
      let k = 1, dy = 0; const hot = this.hot[i] || 0; const picked = taking && i === this.picked; const o = this.offers[i];
      if (this.phase === 'deal') { k = ease.out(clamp((this.phaseT - i * STAGGER) / DEAL)); dy = Math.round((1 - k) * 14); }
      else if (this.phase === 'out') { k = 1 - clamp(this.phaseT / OUT); dy = Math.round((1 - k) * 10); }
      else if (taking && !picked) { k = 1 - clamp(this.phaseT / 0.14); dy = Math.round((1 - k) * 6); }
      else if (picked && this.landed) k = 1 - clamp((this.phaseT - LAND - (o.grow ? SENT_GROW - SENT : 0)) / 0.2);
      const x = L.x(i), y = L.top + dy - Math.round(hot); if (idle) this.hit('card' + i, x - 2, L.top - 2, L.w + 4, L.h + 5, { tick: false, nav: false });
      if (k > 0.02) alpha(ui, k * (idle && this.sel >= 0 ? 0.62 + 0.38 * hot : 1), () => drawBoonCard(ui, o, x, y, this.card, { t, hot, won: picked ? clamp(this.phaseT / 0.42) : 0, calm: CALM.on }));
    }
    // ---- the buttons: TAKE under the middle card, REROLL under the last one, only when there is one
    alpha(ui, away * (ready ? 1 : 0.5), () => button(ui, { x: mid, y: L.footY, w: L.w, h: L.bh }, 'TAKE', ready ? (idle ? st : {}) : {}, { primary: ready }));
    const rs = this.rerollState(); if (!rs.show) return; const rx = L.x0 + L.all - L.w; const sr = this.hit('reroll', rx, L.footY, L.w, L.bh, { disabled: !rs.can });
    const cost = rs.ad ? { n: this.adWait ? '...' : 'AD', col: PAL.goldHi } : rs.free > 0 ? { n: 'X' + rs.free, col: PAL.goldHi } : { icon: COST_ICON.embers, n: rs.cost, ok: rs.can };
    alpha(ui, away, () => button(ui, { x: rx, y: L.footY, w: L.w, h: L.bh }, 'REROLL', sr, { icon: (u, x, y) => icon(u, 'reroll', x, y, rs.can ? PAL.text : PAL.faint), cost }));
  }
}
