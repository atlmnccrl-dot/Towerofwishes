// StoreScreen({ platform }, { preview(heroId, lookId), buy(id) -> Promise<result>, restore() -> Promise, wear(heroId, lookId), back() }):
// the shop, staged like the select screen: the warden stands at the gate in the rain, close and low, wearing what
// is being looked at (game.js points the camera, shifted so they stand to the right of the list). On the left the
// wares, grouped, as iron rows: the name and the store's own price (localised by Google Play) or OWNED / PENDING.
// Under the figure what the chosen one is and the BUY button. Nothing here grants anything: the store decides,
// and the screen redraws from it. Touch: tap a row to look, tap BUY. Keys: up/down, confirm buys, back leaves.
import { Screen, PAL, ease, clamp, mix, button, lines, alpha, fit, brackets } from './kit.js';
import { icon } from './icons.js';
import { heroColour } from './portraits.js';
import { HEROES, HERO_ORDER } from '../game/heroes.js';
import { REGALIA } from '../game/looks.js';

const GROUP = { support: 'SUPPORT', bundle: 'BUNDLES', regalia: 'REGALIA' }; // PROPOSAL
const ORDER = ['support', 'bundle', 'regalia'];

export class StoreScreen extends Screen {
  onOpen(d) { this.idx = Math.max(0, this.rows().findIndex((p) => d.focus && p.id === d.focus)); this.scroll = 0; this.cycle = 0; this.cycleT = 0; this.busy = null; this.showcase(); this.focusId = 'buy'; }
  get P() { return this.data.platform; }
  get S() { return this.P && this.P.store; }
  rows() { const list = this.S ? this.S.products() : []; return ORDER.flatMap((g) => list.filter((p) => p.group === g)); }
  cur() { return this.rows()[this.idx] || null; }
  // what the figure wears: a regalia shows its warden in it; a bundle walks through its wardens; the rest, the last warden as they are
  showcase() {
    const p = this.cur(); if (!p) return; const last = (this.game && this.game.meta && this.game.meta.lastHero) || 'warden';
    if (p.hero) this.call('preview', p.hero, p.look);
    else if (p.grants.some((g) => g.startsWith('look:'))) { const h = HERO_ORDER[this.cycle % HERO_ORDER.length]; this.call('preview', h, REGALIA); }
    else this.call('preview', last, null);
  }
  pick(i) { const n = this.rows().length; if (!n) return; i = (i + n) % n; if (i === this.idx) return; this.idx = i; this.cycle = 0; this.cycleT = 0; this.changeT = 0; this.sound('ui'); this.showcase(); }
  onDir(dir) { if (dir[1]) { this.pick(this.idx + dir[1]); this.focusId = 'buy'; this.keyMode = true; return true; } return false; }
  onBack() { if (!this.busy) this.call('back'); }
  onTap(id) {
    if (id.startsWith('row:')) { this.pick(+id.slice(4)); return; }
    if (id === 'buy') { this.buy(); return; }
    if (id === 'wear') { const p = this.cur(); if (p && p.hero) { this.call('wear', p.hero, p.look); this.sound('uiOk'); this.pop('WORN', this.ui.w * 0.7, this.ui.h * 0.4, PAL.goldHi); } return; } // PROPOSAL
    if (id === 'restore') { if (this.busy) return; this.busy = 'restore'; Promise.resolve(this.call('restore')).then((r) => { this.busy = null; this.note = r && r.ok ? (r.owned && r.owned.length ? 'YOUR PURCHASES ARE RESTORED.' : 'NOTHING TO RESTORE ON THIS ACCOUNT.') : 'THE STORE DID NOT ANSWER. TRY AGAIN LATER.'; this.noteT = 0; }); return; } // PROPOSAL
    if (id === 'back') this.onBack();
  }
  buy() {
    const p = this.cur(); const S = this.S; if (!p || !S || this.busy) return;
    if (!S.canBuy(p.id)) { this.deny(this.items.find((x) => x.id === 'buy')); return; }
    this.busy = 'buy'; this.sound('uiOk');
    Promise.resolve(this.call('buy', p.id)).then((r) => {
      this.busy = null; const st = r && r.status; this.noteT = 0;
      if (st === 'purchased') { const W = this.ui.w, H = this.ui.h; this.flash(0, 0, W, H, PAL.gold, 0.35); this.ring(Math.round(W * 0.7), Math.round(H * 0.45), PAL.goldHi, 60, 0.8); this.burst(Math.round(W * 0.7), Math.round(H * 0.45), PAL.gold, 40, 90); this.sound('bigBell'); this.note = 'IT IS YOURS. THANK YOU.'; } // PROPOSAL
      else if (st === 'pending') this.note = 'THE PAYMENT IS PENDING. IT ARRIVES WHEN IT CLEARS.'; // PROPOSAL
      else if (st === 'canceled') this.note = '';
      else if (st === 'owned') this.note = 'ALREADY YOURS.'; // PROPOSAL
      else this.note = 'THE STORE COULD NOT FINISH THAT (' + String((r && r.code) || 'ERROR').toUpperCase() + ').'; // PROPOSAL
    });
  }
  onUpdate(dt, inp) {
    this.changeT = (this.changeT || 0) + dt; this.noteT = (this.noteT || 0) + dt;
    if (inp.wheel) this.pick(this.idx + (inp.wheel > 0 ? 1 : -1));
    const p = this.cur(); if (p && !p.hero && p.grants.some((g) => g.startsWith('look:'))) { this.cycleT += dt; if (this.cycleT > 2.4) { this.cycleT = 0; this.cycle++; this.showcase(); } }
    const g = this.game; const h = g && g.world && g.world.hero; if (h) h.face = Math.PI / 4 + Math.sin(this.t * 0.5) * 0.3;
  }
  render(ui) {
    const t = this.t, W = ui.w, H = ui.h; const B = this.box(ui); const S = this.S; const rows = this.rows(); const p = this.cur();
    // the world shows through on the right; the list side and the foot go dark
    const listW = Math.min(196, Math.round(W * 0.48));
    for (let i = 0; i < 24; i++) ui.rect(B.L + listW + i * 2, 0, 2, H, 'rgba(3,4,7,' + (0.82 * (1 - i / 24)).toFixed(3) + ')');
    ui.rect(0, 0, B.L + listW, H, 'rgba(3,4,7,0.82)');
    const footY = B.B - 52; for (let i = 0; i < 12; i++) ui.rect(B.L + listW, footY - 12 + i, W, 1, 'rgba(3,4,7,' + (0.8 * i / 12).toFixed(3) + ')'); ui.rect(B.L + listW, footY, W, H - footY, 'rgba(3,4,7,0.8)');
    // header
    ui.text('THE SHOP', B.L, B.T, { color: PAL.text, scale: 2 }); ui.rect(B.L, B.T + 15, 40, 1, PAL.blood); // PROPOSAL
    const tag = this.P.dev && this.P.dev.on ? (this.P.mode === 'simulated' ? 'SIMULATED PURCHASES' : 'DEVELOPER BUILD') : ''; // PROPOSAL
    if (tag) ui.text(tag, B.R, B.T + 2, { align: 'right', color: PAL.bad, shadow: false });
    // the list: groups, rows with the price or the state; it scrolls to keep the chosen row in view
    const top = B.T + 22, rh = 15, bottom = B.B - 20; const view = bottom - top;
    let y = 0; const pos = []; let g0 = null; rows.forEach((r, i) => { if (r.group !== g0) { g0 = r.group; y += (i ? 4 : 0) + 9; } pos.push(y); y += rh + 2; });
    const want = pos[this.idx] ?? 0; if (want - this.scroll > view - rh - 2) this.scroll = want - view + rh + 2; if (want - this.scroll < 10) this.scroll = Math.max(0, want - 10);
    const g = ui.g; g.save(); g.beginPath(); g.rect(0, top, B.L + listW + 2, view); g.clip();
    g0 = null; rows.forEach((r, i) => {
      const ry = top + pos[i] - this.scroll; if (r.group !== g0) { g0 = r.group; ui.text(GROUP[r.group] || '', B.L + 2, ry - 9, { color: PAL.dim, shadow: false }); }
      if (ry + rh < top || ry > bottom) return;
      const on = i === this.idx; const owned = S && (S.ownsProduct(r.id) || S.coverage(r.id).full); const pend = S && S.isPending(r.id);
      const st = this.hit('row:' + i, B.L, ry, listW, rh, { nav: false, tick: false });
      ui.rect(B.L, ry, listW, rh, on ? '#241a10' : (st.hover ? '#181b22' : '#0f1116')); ui.rect(B.L, ry, 2, rh, r.hero ? heroColour(r.hero) : (r.group === 'support' ? PAL.blood : PAL.gold));
      if (on) brackets(ui, B.L - 1, ry - 1, listW + 2, rh + 2, PAL.gold, 4, Math.sin(t * 5) > 0 ? 1 : 0);
      const right = owned ? 'OWNED' : pend ? 'PENDING' : (r.price ? r.price.text : (S && S.state === 'loading' ? '...' : '')); // PROPOSAL
      const rc = owned ? PAL.ok : pend ? PAL.gold : PAL.goldHi; const rw = ui.measure(right);
      ui.text(fit(ui, r.hero ? HEROES[r.hero].name : r.name, listW - rw - 14), B.L + 6, ry + 4, { color: on ? '#ffffff' : PAL.soft, shadow: false });
      ui.text(right, B.L + listW - 4, ry + 4, { align: 'right', color: rc, shadow: false });
    });
    g.restore();
    // restore and back along the foot of the list
    const bh = 16, by = B.B - bh; const rw = ui.measure('RESTORE') + 22;
    if (this.P.native || this.P.mode === 'simulated') { const st = this.hit('restore', B.L, by, rw, bh); button(ui, { x: B.L, y: by, w: rw, h: bh }, this.busy === 'restore' ? '...' : 'RESTORE', st, { icon: (u, x, yy) => icon(u, 'reroll', x, yy, PAL.soft) }); } // PROPOSAL
    const bw = 56; const sb = this.hit('back', B.L + listW - bw, by, bw, bh); button(ui, { x: B.L + listW - bw, y: by, w: bw, h: bh }, 'BACK', sb); // PROPOSAL
    // the chosen ware, under the figure
    if (!p) { ui.text('NOTHING TO SHOW YET.', B.L + listW + 12, footY + 6, { color: PAL.dim, shadow: false }); return; } // PROPOSAL
    const k = ease.out(clamp(this.changeT / 0.25)); const x0 = B.L + listW + 14, x1 = B.R; const w = x1 - x0;
    alpha(ui, k, () => {
      let yy = footY - 4; ui.text(fit(ui, p.name, w), x0, yy, { color: '#ffffff', shadow: '#000' }); yy += 10;
      const L = lines(ui, p.desc, w, 3); for (const l of L) { ui.text(l, x0, yy, { color: PAL.soft, shadow: false }); yy += 9; }
      const c = S ? S.coverage(p.id) : null; if (c && c.owned > 0 && !c.full && p.grants.length > 1) ui.text('YOU OWN ' + c.owned + ' OF ' + c.of + ' ALREADY.', x0, yy, { color: PAL.gold, shadow: false }); // PROPOSAL
    });
    // BUY (or OWNED / PENDING / WEAR); the store's state when it cannot be reached
    const bwB = 104, bxB = B.R - bwB, byB = B.B - bh; const owned = S && (S.ownsProduct(p.id) || S.coverage(p.id).full); const pend = S && S.isPending(p.id); const can = S && S.canBuy(p.id);
    if (owned && p.hero) { const st = this.hit('wear', bxB, byB, bwB, bh); button(ui, { x: bxB, y: byB, w: bwB, h: bh }, 'WEAR IT', st, { primary: true }); } // PROPOSAL
    else { const label = owned ? 'OWNED' : pend ? 'PENDING' : this.busy === 'buy' ? '...' : (p.price ? 'BUY  ' + p.price.text : 'BUY'); const st = this.hit('buy', bxB, byB, bwB, bh, { disabled: !can }); button(ui, { x: bxB, y: byB, w: bwB, h: bh }, label, st, { primary: can }); } // PROPOSAL
    const why = this.note && this.noteT < 5 ? this.note : (!S || !S.available ? 'PURCHASES NEED THE ANDROID APP AND A CONNECTION.' : (S.state === 'error' ? 'THE STORE CANNOT BE REACHED RIGHT NOW.' : (p.missing ? 'NOT ON SALE IN THIS STORE YET.' : ''))); // PROPOSAL
    if (why) { const WL = lines(ui, why, bxB - x0 - 6, 2); WL.forEach((l, i) => ui.text(l, x0, byB + 5 - (WL.length - 1 - i) * 9, { color: this.note && this.noteT < 5 ? PAL.goldHi : PAL.dim, shadow: false })); }
  }
}
