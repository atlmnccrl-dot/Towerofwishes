// ShrineScreen({ run, meta, inScene, veil, heal, tonic, grow, done }, { rest, grow(res), leave }): the resting
// place. One free choice of two: REST (health back and a tonic) or GROW (every boon of one element gains a
// level). heal: the health REST gives now; tonic: it fills a tonic too; grow: [{ res, n, list: [{ id, name, from,
// to }] }], the elements that can grow, fullest first; done: 'rest' or 'grow' when the choice was already made
// here. With several elements GROW opens them, each showing what it would do; with one it is done at once. Then
// the firelight comes over the page, the choice is marked, and LEAVE is what is left. Leaving with nothing asks once.
// MerchantScreen({ run, stock, maxTonics? }, { buy(item), leave }): his wares in plain words, two columns; a tap
// shows what one is and does, BUY buys it. What cannot be bought is dim and says why.
// A handler that returns false (or a refusal) refuses: the row shakes; a string is a short text to show.
import { Screen, hpOf, refused, PAL, ease, clamp, lerp, mix, hash, iron, backdrop, button, lines, alpha, fit, bar, resOf, RARITY_ORDER, header } from './kit.js';
import { icon, sigil, register, COST_ICON } from './icons.js';
import { drawVignette } from './vignettes.js';

register({
  'shop:grow': ['...#...', '..#+#..', '.#+.+#.', '#+.#.+#', '..#+#..', '.#+.+#.', '#+...+#'],
  'shop:armor': ['##...##', '#+###+#', '#++o++#', '.#+++#.', '.#+++#.', '.#+++#.', '.#####.'],
});

// ------------------------------------------------------------------ the resting place
// the least height of what a finger must hit: 24 UI pixels, and as much of the screen when the picture is set coarser
// (GRAPHICS: BALANCED, FAST), where a UI pixel is bigger
const touchH = (ui) => Math.min(24, Math.round(ui.h * 0.133));
const WARM = '#ff9a40', GAIN = '#8ae096';
const levelN = (r) => Math.max(0, RARITY_ORDER.indexOf(r || 'common')) + 1;
// A boon's level as four pips: the full ones it has, a plus where it is about to gain one, hollow ones still ahead.
// k (0-1): how far the gained ones have filled in.
const PIPS_W = 26;
function pips(ui, x, y, from, to, col, k = 0) {
  const full = (px) => { ui.rect(px, y, 5, 5, col); ui.rect(px, y, 5, 1, mix(col, '#ffffff', 0.45)); };
  for (let i = 0; i < 4; i++) {
    const px = Math.round(x) + i * 7;
    if (i < from) full(px);
    else if (i < to) { if (k < 1) alpha(ui, 1 - k, () => { ui.rect(px, y + 2, 5, 1, '#ffffff'); ui.rect(px + 2, y, 1, 5, '#ffffff'); }); if (k > 0) alpha(ui, k, () => full(px)); }
    else ui.outline(px, y, 5, 5, '#4a4640');
  }
}
// blocks of these heights spread over h: where each one starts
function spread(h, hs) {
  const sum = hs.reduce((a, b) => a + b, 0); const n = hs.length - 1; const gap = n ? clamp(Math.floor((h - sum - 8) / n), 2, 7) : 0;
  let y = Math.round((h - sum - gap * n) / 2); return hs.map((v) => { const at = y; y += v + gap; return at; });
}

// both screens: with keys or a pad the first press only shows where the focus is, so nothing is taken or paid for blind
class Careful extends Screen {
  activate(it, how) { if (how && how.key && !this.keyMode) { this.keyMode = true; this.sound('ui'); return; } super.activate(it, how); }
}

export class ShrineScreen extends Careful {
  onOpen(d) {
    this.opening = !d.inScene; // beside the fire the page fades in: no doors shutting over the scene
    this.view = 'main'; this.viewT = 0; this.sel = 0; this.ask = false; this.askT = 0; this.did = null; this.doneT = 9;
    this.focusId = d.done ? 'leave' : this.can('rest') ? 'opt:rest' : this.can('grow') ? 'opt:grow' : 'leave';
  }
  get run() { return this.data.run || {}; }
  get grows() { return (this.data.grow || []).filter((g) => g && (g.list || []).length); }
  get done() { return this.did ? this.did.kind : this.data.done || null; }
  heal() { const H = hpOf(this.run); return Math.max(0, Math.min(Math.round(this.data.heal || 0), H.max - H.hp)); }
  can(k) { return k === 'rest' ? this.heal() > 0 || !!this.data.tonic : this.grows.length > 0; }
  // beside the fire (data.inScene) the page keeps to the right and leaves the kneeling hero in view; elsewhere it
  // paints its own fire on the left
  lay(ui) { const B = this.box(ui); const W = B.R - B.L;
    if (this.data.inScene) { const px = Math.round(ui.w * 0.47); return { B, vig: null, x: px, w: B.R - px, free: px - 6 }; }
    const vw = Math.round(W * 0.4); return { B, vig: { x: B.L + 3, y: B.T + 3, w: vw, h: B.B - B.T - 6 }, x: B.L + vw + 14, w: B.R - (B.L + vw + 14), free: 0 }; }
  layout(ui) { const L = this.lay(ui); return { freeX0: Math.round((ui.safe && ui.safe.l) || 0), freeX1: L.free }; }

  onTap(id, it, how) {
    if (id === 'leave') { if (this.done || !(this.can('rest') || this.can('grow'))) this.go(); else { this.ask = true; this.askT = 0; this.focusId = 'stay'; this.sound('ui'); } return; }
    if (id === 'anyway') { if (this.askT > 0.35) this.go(); return; }
    this.ask = false;
    if (id === 'stay') { this.focusId = this.can('rest') ? 'opt:rest' : 'opt:grow'; this.sound('ui'); return; }
    if (id === 'back') { this.toMain(); return; }
    if (id === 'opt:rest') { this.rest(it); return; }
    if (id === 'opt:grow') { if (this.grows.length === 1) this.grow(this.grows[0], it); else { this.view = 'pick'; this.viewT = 0; this.sel = 0; this.focusId = 'res:0'; this.sound('ui'); } return; }
    if (id === 'grow') { this.grow(this.grows[this.sel], it); return; }
    if (id.startsWith('res:')) { const i = +id.slice(4); if (i === this.sel && how && how.key && this.viewT > 0.35) this.grow(this.grows[i], it); else { this.sel = i; this.sound('ui'); } }
  }
  onFocus(id) { if (id.startsWith('res:')) this.sel = +id.slice(4); } // keys and pad: moving over an element shows it
  onTapNothing() { this.ask = false; }
  onBack() { if (this.view === 'pick') this.toMain(); else if (this.ask) this.ask = false; else this.onTap('leave'); }
  toMain() { this.view = 'main'; this.viewT = 0; this.focusId = 'opt:grow'; this.sound('ui'); }
  go() { this.sound('ui'); this.call('leave'); }
  rest(it) {
    if (this.done) return; const run = this.run, H = hpOf(run), n = run.tonics, heal = this.heal(), tonic = !!this.data.tonic;
    const r = this.call('rest'); if (refused(r)) { this.no(it, r); return; }
    const hp1 = Math.max(hpOf(run).hp, Math.min(H.max, H.hp + heal)); // (the game has already changed the run: the bar fills up to it)
    this.settle({ kind: 'rest', hp0: H.hp, hp1, gain: hp1 - H.hp, max: H.max, tonic, n0: n, n1: n == null ? n : Math.max(run.tonics ?? n, n + (tonic ? 1 : 0)) }, r, it, PAL.ember);
    this.sound('heal');
  }
  grow(G, it) {
    if (this.done || !G) return; const list = G.list.map((b) => ({ ...b }));
    const r = this.call('grow', G.res); if (refused(r)) { this.no(it, r); return; }
    this.settle({ kind: 'grow', res: G.res, list, picked: this.view === 'pick' }, r, it, resOf(G.res).col);
    this.sound(this.data.inScene ? 'uiOk' : 'upgrade'); // (beside the fire the flame answers with the bell: haven.js)
  }
  no(it, r) { this.deny(it); if (typeof r === 'string' && it) this.pop(fit(this.ui, r, it.w), it.x + it.w / 2, it.y, PAL.bad); }
  // it is done: a few embers rise, the page warms, LEAVE is next
  settle(did, r, it, col) {
    this.did = did; this.doneT = 0; this.view = 'main'; this.viewT = 0; this.focusId = 'leave';
    if (it) for (let i = 0; i < 3; i++) this.burst(it.x + it.w * (0.2 + 0.3 * i), it.y + it.h / 2, i === 1 ? WARM : col, 6, 22, { grav: -26, up: 8 });
    if (typeof r === 'string' && it && this.ui) { const L = this.lay(this.ui); const s = fit(this.ui, r, L.w * 0.55); this.pop(s, L.x + L.w - this.ui.measure(s) / 2 - 2, L.B.T + 18, GAIN, 2); }
  }
  onUpdate(dt) { this.viewT += dt; this.askT += dt; this.doneT += dt; }

  render(ui) {
    const t = this.t, L = this.lay(ui); const { B, x, w } = L; const done = this.done, any = this.can('rest') || this.can('grow');
    if (this.data.inScene) { const x0 = x - 30; for (let i = 0; i < 30; i++) alpha(ui, (i / 30) * 0.86, () => ui.rect(x0 + i, 0, 1, ui.h, '#080504')); ui.rect(x, 0, ui.w - x, ui.h, 'rgba(8,5,4,0.86)'); }
    else { backdrop(ui, t, { veil: this.data.veil, tint: '#4a2410', cx: 0.25, bell: false, motes: 0 }); const V = L.vig; iron(ui, V.x - 3, V.y - 3, V.w + 6, V.h + 6, { fill: '#000' }); drawVignette(ui, { scene: 'shrine', palette: 'gold' }, V.x, V.y, V.w, V.h, t); }
    if (this.did) this.warmth(ui, x, ui.w - x);
    // PROPOSAL (every word on this page)
    header(ui, x, B.T, done === 'rest' ? 'RESTED' : done === 'grow' ? 'GROWN' : this.view === 'pick' ? 'GROW WHICH?' : !any ? 'ALL IS WELL' : this.ask ? 'CHOOSE FIRST?' : 'CHOOSE ONE', null, {});
    const TH = touchH(ui), top = B.T + 24, fy = B.B - TH; const area = { x, y: top, w, h: fy - 5 - top };
    if (this.view === 'pick' && !done) { this.drawPick(ui, area, fy); return; }
    const ch = Math.min(64, Math.floor((area.h - 5) / 2)); const y2 = top + ch + 5;
    if (!done || this.doneT < 0.35) { // the two choices (the one not taken fades away)
      const out = this.did ? 1 - this.doneT / 0.35 : 1;
      [['rest', top], ['grow', y2]].forEach(([k, y], i) => {
        if (this.did && (this.did.kind === k || this.did.picked)) return;
        const a = ease.out(clamp((t - i * 0.09) / 0.35)) * out; const ok = this.can(k);
        const st = done ? { disabled: !ok } : this.hit('opt:' + k, x, y, w, ch, { disabled: !ok });
        alpha(ui, a, () => { const r = button(ui, { x, y, w, h: ch }, '', st, {}); if (k === 'rest') this.restCard(ui, r, ok); else this.growCard(ui, r, ok); });
      });
    }
    if (done) { // the one that was taken, marked, at the top
      const D = this.did; const k = D ? ease.inOut(clamp((this.doneT - 0.1) / 0.5)) : 1; const from = D && D.kind === 'grow' && !D.picked ? y2 : top;
      const h = D && D.list ? clamp(26 + D.list.length * 10, ch, area.h) : ch;
      alpha(ui, D && D.picked ? ease.out(this.doneT / 0.35) : 1, () => {
        const r = button(ui, { x, y: Math.round(lerp(from, top, k)), w, h: Math.round(lerp(ch, h, k)) }, '', {}, { primary: true });
        icon(ui, 'check', r.x + r.w - 14, r.y + (done === 'rest' ? this.restCard(ui, r, true) : this.growCard(ui, r, true)) + 4, GAIN);
      });
    }
    if (this.ask && !done) { // the safe answer lies under the finger that asked
      const sw = Math.round(w * 0.45), aw = w - sw - 4; const a = this.hit('anyway', x, fy, aw, TH), s = this.hit('stay', x + aw + 4, fy, sw, TH);
      button(ui, { x, y: fy, w: aw, h: TH }, 'LEAVE ANYWAY', a, { danger: true }); button(ui, { x: x + aw + 4, y: fy, w: sw, h: TH }, 'STAY', s, { primary: true });
      return;
    }
    const next = !!done || !any; const lw = next ? w : 72; const st = this.hit('leave', x + w - lw, fy, lw, TH);
    button(ui, { x: x + w - lw, y: fy, w: lw, h: TH }, 'LEAVE', st, { primary: next && (!this.did || this.doneT > 0.9) });
  }
  // the firelight comes over the page once, slowly, and goes again; embers drift up in it
  warmth(ui, x, w) {
    const T = 2.6, k = Math.sin(Math.PI * clamp(this.doneT / T)); if (this.doneT < T) { const x0 = this.data.inScene ? x - 30 : x - 6, W = x + w - x0; for (let i = 0; i < W; i += 2) alpha(ui, 0.2 * k * Math.min(1, i / 30) * (1 - i / W), () => ui.rect(x0 + i, 0, 2, ui.h, WARM)); }
    for (let i = 0; i < 12; i++) { const u = this.doneT * (0.16 + hash(i * 5) * 0.12) - hash(i * 3) * 0.5; if (u <= 0 || u >= 1) continue; alpha(ui, Math.sin(Math.PI * u) * 0.8, () => ui.rect(Math.round(x + hash(i * 7 + 2) * w + Math.sin(this.doneT * 1.3 + i) * 5), Math.round(ui.h * (1 - u)), 1, 1, i % 3 ? WARM : '#ffd9a0')); }
  }
  // (both cards return where their title stands: the check goes beside it)
  // REST: the health bar with the part that comes back marked on it, the tonics as a number
  restCard(ui, r, ok) {
    const D = this.did && this.did.kind === 'rest' ? this.did : null; const H = hpOf(this.run); const was = !D && this.done; const heal = D ? D.gain : was ? 0 : this.heal();
    const hp0 = D ? D.hp0 : H.hp, k = D ? ease.inOut(clamp((this.doneT - 0.35) / 1.1)) : 0; const hp = hp0 + heal * k;
    const Y = spread(r.h, [14, 6, 7]); const tx = r.x + 29, tw = r.w - 36; const dim = '#6a655c'; let y = r.y + Y[0];
    alpha(ui, ok ? 1 : 0.4, () => icon(ui, 'hp', r.x + 8, r.y + Math.round((r.h - 14) / 2), PAL.hp, { scale: 2 }));
    ui.text('REST', tx, y, { scale: 2, color: ok ? PAL.text : dim });
    const n = D ? (this.doneT > 0.9 ? D.n1 : D.n0) : this.run.tonics; const s = (n == null ? '' : n + ' ') + (D || was || this.data.tonic || n == null ? (n == null ? 'FULL' : '') : 'FULL'); const ex = r.x + r.w - (this.done ? 22 : 7);
    ui.text(s.trim(), ex, y + 4, { align: 'right', color: ok ? PAL.text : dim }); alpha(ui, ok ? 1 : 0.4, () => icon(ui, 'tonic', ex - ui.measure(s.trim()) - 10, y + 4, PAL.tonic));
    y = r.y + Y[1]; const num = Math.round(hp) + '/' + H.max; const bw = tw - ui.measure(H.max + '/' + H.max) - 6; const px = (v) => Math.round(bw * clamp(v / H.max));
    bar(ui, tx, y, bw, 6, hp / H.max, ok ? PAL.hp : '#6e2c2e'); const a = px(hp), b = px(hp0 + heal);
    if (b > a) { ui.rect(tx + a, y, b - a, 6, mix(GAIN, '#0a120c', 0.45)); for (let i = a; i < b; i++) for (let j = 0; j < 6; j++) if ((i + j) % 3 === 0) ui.rect(tx + i, y + j, 1, 1, GAIN); ui.rect(tx + b - 1, y - 1, 1, 8, '#d8ffe0'); }
    ui.text(num, tx + tw, y, { align: 'right', color: ok ? PAL.soft : dim });
    y = r.y + Y[2];
    if (!ok) { ui.text('YOU NEED NO REST NOW.', tx, y, { color: dim, shadow: false }); return Y[0]; }
    if (was) { ui.text('YOU HAVE RESTED HERE.', tx, y, { color: PAL.soft, shadow: false }); return Y[0]; }
    let gx = tx; for (const g of [heal > 0 ? '+' + heal + ' HEALTH' : '', (D ? D.tonic : this.data.tonic) ? '+1 TONIC' : '']) if (g) { ui.text(g, gx, y, { color: GAIN }); gx += ui.measure(g) + 12; }
    return Y[0];
  }
  // GROW: with one element its boons and the pips they gain; with several, which ones can; done: what has grown
  growCard(ui, r, ok) {
    const D = this.did && this.did.kind === 'grow' ? this.did : null; const Gs = this.grows; const G = D || (this.done ? null : Gs.length === 1 ? Gs[0] : null); const R = G && resOf(G.res);
    const tx = r.x + 29, tw = r.w - 36; const cy = r.y + Math.round(Math.min(r.h, 64) / 2); const dim = '#6a655c';
    const L = G ? null : lines(ui, this.done ? 'AN ELEMENT HAS GROWN HERE.' : ok ? 'ALL YOUR BOONS OF ONE ELEMENT GAIN A LEVEL.' : (this.run.boons || []).length ? 'YOUR BOONS ARE FULLY GROWN.' : 'YOU HAVE NO BOONS YET.', tw, 2);
    const rows = G ? Math.max(1, Math.min(G.list.length, Math.floor((r.h - 24) / 10))) : L.length; const Y = spread(r.h, [14, G ? rows * 10 - 3 : L.length * 9 - 2]); const y = r.y + Y[0];
    alpha(ui, ok ? 1 : 0.4, () => (R ? sigil(ui, G.res, r.x + 15, cy, { scale: 2, center: true }) : icon(ui, 'shop:grow', r.x + 8, cy - 7, PAL.gold, { scale: 2 })));
    if (!D) ui.text('GROW', tx, y, { scale: 2, color: ok ? PAL.text : dim });
    if (R) { const nx = D ? tx : tx + 53; const big = ui.measure(R.name, 2) <= tx + tw - nx - (D ? 12 : 0); ui.text(R.name, nx, big ? y : y + 5, { scale: big ? 2 : 1, color: R.col }); }
    else if (ok && !this.done) { const m = Math.min(Gs.length, Math.floor((tw - 56) / 12)); for (let i = 0; i < m; i++) sigil(ui, Gs[m - 1 - i].res, tx + tw - 4 - i * 12, y + 7, { center: true }); }
    if (G) this.boonRows(ui, G.list, tx, r.y + Y[1], tw, rows, R.col, D ? (i) => ease.inOut(clamp((this.doneT - 0.5 - i * 0.12) / 0.6)) : null);
    else L.forEach((l, i) => ui.text(l, tx, r.y + Y[1] + i * 9, { color: ok ? PAL.soft : dim, shadow: false }));
    return Y[0];
  }
  // the boons an element's growing touches: each one's name and its pips; at most max rows, then how many more
  boonRows(ui, list, x, y, w, max, col, k, lh = 10) {
    const n = list.length > max ? max - 1 : list.length;
    for (let i = 0; i < n; i++) { const b = list[i]; ui.text(fit(ui, String(b.name).toUpperCase(), w - PIPS_W - 5), x, y + i * lh, { color: PAL.text, shadow: false }); pips(ui, x + w - PIPS_W, y + i * lh + 1, levelN(b.from), levelN(b.to), col, k ? k(i) : 0); }
    if (n < list.length) ui.text(n ? 'AND ' + (list.length - n) + ' MORE' : list.length + ' BOONS', x, y + n * lh, { color: PAL.dim, shadow: false });
  }
  // GROW WHICH?: the elements that can grow, the chosen one's boons under them, and one button that does it
  drawPick(ui, A, fy) {
    const TH = touchH(ui), Gs = this.grows; const G = Gs[this.sel] || Gs[0]; if (!G) return; const R = resOf(G.res); const { x, w } = A; const a = ease.out(this.viewT / 0.25);
    // names on the tiles while they fit; a small screen with many elements shows their signs, the chosen one named below
    let cols = clamp(Math.floor((w + 4) / (Math.max(...Gs.map((g) => ui.measure(resOf(g.res).name))) + 21)), 1, 4), rows = Math.ceil(Gs.length / cols); const named = rows * (TH + 4) + 30 <= A.h; if (!named) { cols = Math.max(4, Math.ceil(Gs.length / 2)); rows = Math.ceil(Gs.length / cols); }
    const tw = Math.floor((w - (cols - 1) * 4) / cols);
    alpha(ui, a, () => {
      Gs.forEach((g, i) => {
        const tx = x + (i % cols) * (tw + 4), ty = A.y + Math.floor(i / cols) * (TH + 4); const Q = resOf(g.res), on = i === this.sel; const st = this.hit('res:' + i, tx, ty, tw, TH);
        const b = button(ui, { x: tx, y: ty, w: tw, h: TH }, '', st, { primary: on }); const nw = named ? ui.measure(Q.name) + 11 : 0; const cx = b.x + Math.round((tw - nw) / 2);
        if (named) { sigil(ui, g.res, cx + 3, b.y + 12, { center: true }); ui.text(Q.name, cx + 11, b.y + 9, { color: on ? '#ffffff' : PAL.soft }); } else sigil(ui, g.res, b.x + tw / 2, b.y + 12, { center: true });
      });
      let y = A.y + rows * (TH + 4) + 4; if (!named) { ui.text(R.name, x + 2, y, { color: R.col }); y += 11; }
      const room = A.y + A.h - y + 3, lh = G.list.length * 13 <= room ? 13 : 10; this.boonRows(ui, G.list, x + 2, y, w - 4, Math.max(1, Math.floor(room / lh)), R.col, null, lh);
    });
    const s1 = this.hit('back', x, fy, 48, TH), s2 = this.hit('grow', x + 52, fy, w - 52, TH);
    button(ui, { x, y: fy, w: 48, h: TH }, 'BACK', s1, {}); button(ui, { x: x + 52, y: fy, w: w - 52, h: TH }, 'GROW ' + R.name, s2, { primary: true });
  }
}

// ------------------------------------------------------------------ the merchant
// What each kind of ware is, in plain words (PROPOSAL). Relics and weapons go by their own names; kind: the word
// that says what such a name is; note: what the buyer should know before paying.
const WARES = {
  tonic: { label: 'TONIC', icon: 'tonic', col: PAL.tonic },
  heal: { label: 'HEALING', icon: 'hp', col: PAL.hp },
  boon: { label: 'NEW BOON', icon: 'boon', col: '#e8b860' },
  upgrade: { label: 'GROW', icon: 'shop:grow', col: '#ffd070' },
  reroll: { label: 'REROLL', icon: 'reroll', col: '#8fd0ff' },
  relic: { kind: 'RELIC', icon: 'relic', col: '#8fd0ff' },
  weapon: { kind: 'WEAPON', icon: 'weapon', col: '#c8d0dc', note: 'IT REPLACES YOUR WEAPON.' },
  armor: { label: 'ARMOR', own: true, icon: 'shop:armor', col: '#c8a878' },
};
const wareOf = (it) => WARES[it.kind] || { icon: 'star', col: PAL.soft };
const labelOf = (it) => String(wareOf(it).label || it.name || '').toUpperCase();
export class MerchantScreen extends Careful {
  get covers() { return !this.data.veil; } // every pixel is its own
  onOpen(d) { this.sel = 0; this.selT = 0; this.said = null; this.focusId = 'item:0'; this.purse = (d.run || {}).embers ?? 0; const bought = ((d.run || {}).bought) || []; this.sold = new Set((d.stock || []).filter((s) => s.sold || (bought.includes(s.id) && s.kind !== 'tonic')).map((s) => s.id)); }
  get run() { return this.data.run || {}; }
  get stock() { return this.data.stock || []; }
  // why an item cannot be bought now (PROPOSAL), or null
  why(it, w = 999, ui = null) {
    const r = this.run; if (this.sold.has(it.id)) return 'BOUGHT.';
    if (it.kind === 'heal' && hpOf(r).full) return 'YOUR HEALTH IS FULL.';
    if (it.kind === 'tonic' && this.data.maxTonics != null && (r.tonics ?? this.data.maxTonics) >= this.data.maxTonics) return 'YOUR TONICS ARE FULL.';
    const miss = (it.price ?? 0) - (r.embers ?? 0); if (miss <= 0) return null; const s = 'NEED ' + miss + ' MORE EMBER' + (miss === 1 ? '' : 'S') + '.'; return ui && ui.measure(s) > w ? 'NEED ' + miss + ' MORE.' : s;
  }
  layout(ui) {
    const B = this.box(ui); const W = B.R - B.L; const th0 = touchH(ui), top = B.T + (th0 < 24 ? 24 : 28), H = B.B - top; const n = Math.max(1, this.stock.length); const gap = th0 < 24 ? 2 : 3, row = (cols) => Math.floor((H + gap) / Math.ceil(n / cols)) - gap;
    let cols = 2; while (cols < 4 && row(cols) < th0 - 2) cols++;
    const gw = Math.round(W * (cols > 2 ? 0.66 : 0.6)); const tw = Math.floor((gw - (cols - 1) * 4) / cols);
    return { B, cols, tw, gap, th: Math.min(32, row(cols)), top, gx: B.L, px: B.L + gw + 8, pw: W - gw - 8, lh: th0, bh: th0 + (th0 < 24 ? 0 : 2) };
  }
  onTap(id) {
    if (id === 'leave') { this.sound('ui'); this.call('leave'); return; }
    if (id.startsWith('item:')) { const i = +id.slice(5); if (i !== this.sel) { this.sel = i; this.selT = 0; this.sound('ui'); } else if (!this.lastTouch) this.buy(); return; }
    if (id === 'buy') this.buy();
  }
  onFocus(id) { if (id.startsWith('item:')) { this.sel = +id.slice(5); this.selT = 0; } } // keys and pad: moving over an item shows it
  buy() {
    const it = this.stock[this.sel]; const rect = this.items.find((x) => x.id === 'buy'); if (!it) return;
    this.said = null; if (this.why(it)) { this.deny(rect); return; }
    const r = this.call('buy', it); if (refused(r)) { this.deny(rect); const m = typeof r === 'string' ? r : r && r.msg; if (m) this.said = { it, m }; return; } // the game's refusal stands where the reason stands
    if (it.kind !== 'tonic') { this.sold.add(it.id); it.sold = true; } const row = this.items.find((x) => x.id === 'item:' + this.sel);
    if (row) this.burst(row.x + 13, row.y + row.h / 2, PAL.gold, 14, 45); if (it.price && this.ui) { const B = this.box(this.ui); this.pop('-' + it.price, B.R - 106 - this.ui.measure(String(Math.round(this.purse)), 2), B.T + 18, PAL.ember, 1.4); }
    this.sound('equip'); this.sound('ember');
  }
  onUpdate(dt) { this.selT += dt; const e = this.run.embers ?? 0; this.purse = Math.abs(e - this.purse) < 1 ? e : this.purse + (e - this.purse) * Math.min(1, dt * 9); }
  onBack() { this.call('leave'); }
  render(ui) {
    const t = this.t, r = this.run; const L = this.layout(ui); const { B } = L; backdrop(ui, t, { veil: this.data.veil, tint: '#3a2a10', cx: 0.3, bell: false });
    header(ui, B.L, B.T, 'MERCHANT', null, {}); // PROPOSAL
    const some = this.stock.some((it) => !this.why(it)); const s2 = this.hit('leave', B.R - 60, B.T - 2, 60, L.lh); button(ui, { x: B.R - 60, y: B.T - 2, w: 60, h: L.lh }, 'LEAVE', s2, { primary: !some }); // PROPOSAL
    const em = String(Math.round(this.purse)); ui.text(em, B.R - 70, B.T + 3, { align: 'right', scale: 2, color: PAL.goldHi }); icon(ui, 'ember', B.R - 70 - ui.measure(em, 2) - 18, B.T + 3, PAL.ember, { scale: 2 });
    this.stock.forEach((it, i) => {
      const x = L.gx + (i % L.cols) * (L.tw + 4), y = L.top + Math.floor(i / L.cols) * (L.th + L.gap); const W = wareOf(it), on = this.sel === i; const sold = this.sold.has(it.id), ok = !this.why(it); const col = it.res ? resOf(it.res).col : W.col;
      const st = this.hit('item:' + i, x, y, L.tw, L.th);
      alpha(ui, ease.out(clamp((t - i * 0.03) / 0.25)), () => {
        const b = button(ui, { x, y, w: L.tw, h: L.th }, '', st, { primary: on });
        const cy = b.y + Math.round(L.th / 2), sc = L.tw >= 110 && L.th >= 22 ? 2 : 1, ix = x + (sc === 2 ? 16 : 11), nx = x + (sc === 2 ? 29 : 20), ny = cy - (L.th < 21 ? 8 : 9), dy = L.th < 21 ? 9 : 11, nw = L.tw - (nx - x) - 4;
        alpha(ui, ok ? 1 : 0.35, () => (it.res ? sigil(ui, it.res, ix, cy, { scale: sc, center: true }) : icon(ui, W.icon, ix, cy, col, { scale: sc, center: true })));
        const label = labelOf(it), cn = ok ? (on ? '#ffffff' : PAL.text) : '#7a7468'; const p = String(it.price), pw = ui.measure(p) + 10; const words = ui.wrap(label, nw), rest = words.slice(1).join(' '), two = !!rest && !sold && ui.measure(rest) <= nw - pw - 3; // a long name runs on beside its price
        ui.text(fit(ui, two ? words[0] : label, nw), nx, ny, { color: cn });
        if (sold) { icon(ui, 'check', nx, ny + dy, GAIN); ui.text('BOUGHT', nx + 10, ny + dy, { color: cn }); return; } // PROPOSAL
        const px = two ? x + L.tw - 5 - pw : nx; if (two) ui.text(rest, nx, ny + Math.min(dy, 10), { color: cn });
        alpha(ui, ok ? 1 : 0.45, () => icon(ui, 'ember', px, ny + Math.min(dy, two ? 10 : 11), PAL.ember)); ui.text(p, px + 10, ny + Math.min(dy, two ? 10 : 11), { color: ok ? PAL.goldHi : (r.embers ?? 0) < (it.price ?? 0) ? '#c05a52' : cn });
      });
    });
    // the chosen one: its name, what it does, what it means for you now
    const it = this.stock[this.sel]; if (!it) return; const W = wareOf(it), sold = this.sold.has(it.id), tight = L.lh < 22; const pad = tight ? 5 : 8, by = B.B - L.bh; const P = { x: L.px, y: L.top, w: L.pw, h: by - 5 - L.top }; const x = P.x + pad, w = P.w - pad * 2;
    const no = this.why(it), why = sold ? null : no ? this.why(it, w, ui) : this.said && this.said.it === it ? this.said.m : null;
    iron(ui, P.x, P.y, P.w, P.h, { fill: '#0e1016' });
    alpha(ui, ease.out(clamp(this.selT / 0.2)), () => {
      const name = W.own ? String(it.name).toUpperCase() : labelOf(it); let y = P.y + pad; const big = !tight && ui.measure(name, 2) <= w; const NL = big ? [name] : lines(ui, name, w, 2);
      for (const l of NL) { ui.text(l, x, y, { color: PAL.goldHi, scale: big ? 2 : 1 }); y += big ? 18 : 9; }
      const kind = W.own ? W.label : W.kind; if (kind) { ui.text(kind, x, y, { color: PAL.dim, shadow: false }); y += 9; } y += tight ? 2 : 4;
      const H = hpOf(r); const note = sold ? null : it.kind === 'tonic' && r.tonics != null ? 'YOU HAVE ' + r.tonics + '.' : it.kind === 'heal' && !H.full ? 'YOU ARE AT ' + H.hp + '/' + H.max + '.' : W.note; // PROPOSAL
      const wl = why ? lines(ui, why, w, 2) : [], y1 = P.y + P.h - pad + 2 - wl.length * 9; // the reason stands at the foot, over BUY
      for (const l of lines(ui, it.desc || '', w, Math.max(1, Math.floor((y1 - y) / 9)))) { ui.text(l, x, y, { color: PAL.text, shadow: false }); y += 9; }
      const nl = note ? lines(ui, note, w, 2) : []; if (y + 4 + nl.length * 9 <= y1 - (wl.length ? 3 : 0)) nl.forEach((l, i) => ui.text(l, x, y + 4 + i * 9, { color: PAL.dim, shadow: false }));
      wl.forEach((l, i) => ui.text(l, x, y1 + i * 9, { color: '#ff8a7a', shadow: false }));
    });
    const st = this.hit('buy', P.x, by, P.w, L.bh, { disabled: !!no });
    button(ui, { x: P.x, y: by, w: P.w, h: L.bh }, sold ? 'BOUGHT' : 'BUY', st, { primary: !no, cost: sold ? null : { icon: COST_ICON.embers, n: it.price, ok: (r.embers ?? 0) >= (it.price ?? 0) } }); // PROPOSAL
  }
}
