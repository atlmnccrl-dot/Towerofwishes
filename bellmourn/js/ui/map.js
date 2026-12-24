// MapScreen({ run, map, meta }, { pick(nodeId) }): the road. It asks one thing, where next?, and shows the places open
// now as picture cards side by side: what kind of stop it is in plain words, its name, what it gives (for a fight or a
// boss the element of its boons, roadRes in game/run.js), and the area's condition when it has one. The first tap
// chooses a card, GO (or a second tap on it) leaves; the only place open is chosen already and gets one wide card.
// Along the foot runs the act as a single line of stops (behind you, now, still to come, the boss at its end), and under
// it where the chosen place leads, so nobody walks past a merchant or a hunt without knowing.
// Only the chosen card's picture moves; the others are still, painted once each.
import { Screen, hpOf, PAL, ease, clamp, mix, iron, backdrop, button, alpha, ROMAN, fit, lines, canvas, into, resOf, diamond } from './kit.js';
import { icon, sigil, KIND, conditionOf } from './icons.js';
import { drawVignette } from './vignettes.js';
import { boonDef, DATA } from './data.js';
import { roadRes } from '../game/run.js';
import { onSeven, unmet } from '../game/firmament.js';

const ACT_NAME = { 1: 'THE CITY', 2: 'BEYOND THE WALLS', 3: 'THE WHEEL', 4: 'THE DROWNED HEAVEN', 5: "THE GOD'S DREAM", 6: 'THE THRONE' }; // as in story.js ACT_NAMES (PROPOSAL)
const LEAVE = 0.45; // GO: the other cards fade, then pick()
// PROPOSAL (every word below): the kind of stop, a shorter word for a narrow card, one line on what it is for, and how
// the foot calls it when the road leads there next
const STOP = {
  area: { word: 'FIGHT', next: 'A FIGHT' }, boss: { word: 'BOSS', next: 'THE BOSS' },
  shrine: { word: 'RESTING PLACE', short: 'REST', line: 'HEAL, OR GROW YOUR BOONS.', next: 'A RESTING PLACE' },
  merchant: { word: 'MERCHANT', short: 'SHOP', line: 'SPEND YOUR EMBERS.', next: 'A MERCHANT' },
  event: { word: 'EVENT', line: 'SOMETHING WAITS ON THE ROAD.', next: 'AN EVENT' },
  trial: { word: 'HARD FIGHT', short: 'TRIAL', line: 'ELITES ONLY. A STRONGER BOON.', next: 'A HARD FIGHT' },
  quest: { word: 'QUEST', line: 'A HINT YOU FOUND.', fight: 'A HINT YOU FOUND. A FIGHT FIRST.', next: 'A QUEST' },
  hunt: { word: 'HUNT', line: 'ONE GREAT BEAST. A STRONGER BOON.', next: 'A HUNT' },
  duel: { word: 'DUEL', line: 'ONE SWORDSMAN. A STRONGER BOON.', next: 'A DUEL' },
};
const UNMET = 'SOMEONE HERE WILL JOIN YOU'; // a district whose own boss has never fallen holds a warden (firmament.js)
// the picture of each place: an event scene (vignettes.js) and its palette
const PLACE = {
  gate: ['gallows', 'night'], market: ['alley', 'gold'], docks: ['docks', 'cold'], nave: ['chapel', 'cold'], undercroft: ['catacomb', 'bone'], foundry: ['forge', 'ember'], heights: ['ballroom', 'gold'], belfry: ['bell', 'night'],
  frostmarch: ['snow', 'frost'], ashdunes: ['desert', 'sand'], catacombs: ['catacomb', 'sick'], abyss: ['hell', 'blood'], marsh: ['marsh', 'sick'], spire: ['machine', 'gold'], empyrean: ['heaven', 'gold'],
  choir: ['chapel', 'void'], orchard: ['mirror', 'cold'], echoes: ['door', 'void'], halo: ['heaven', 'dawn'], ribs: ['chapel', 'bone'], unborn: ['docks', 'dawn'], wake: ['roof', 'dawn'], cradle: ['forge', 'gold'], throne: ['heaven', 'void'],
  tidestair: ['door', 'cold'], bellreef: ['bell', 'cold'], veyr: ['alley', 'cold'], carillon: ['bell', 'void'], counting: ['letter', 'gold'], treasury: ['door', 'gold'], firstname: ['chapel', 'gold'], sunkencoast: ['docks', 'sick'],
};
const HUNT_ART = { crab: ['docks', 'sick'], ashmaw: ['desert', 'ember'], ronin: ['roof', 'night'] };
const EVENT_ART = [['rain', 'night'], ['lamp', 'void'], ['crow', 'night'], ['well', 'night']]; // what waits is not told: two events side by side only look different
// a condition paints its place in its own light
const COND_PAL = { flooded: 'cold', burning: 'ember', bloodmoon: 'blood', plague: 'sick', frozen: 'frost', eclipse: 'void', ash: 'bone', sun: 'gold', storm: 'night' };

export class MapScreen extends Screen {
  onOpen(d) {
    this.map = d.map || (d.run && d.run.map) || { nodes: [] }; this.byId = new Map((this.map.nodes || []).map((n) => [n.id, n])); this.ids = this.nextIds();
    this.go = null; this.sel = this.ids.length === 1 ? this.ids[0] : null; this.selT = 0; this.focusId = this.sel ? 'go' : null;
    this.hot = {}; this.pics = {}; this.far = new Map();
  }
  get run() { return this.data.run || {}; }
  get covers() { return !this.data.veil; } // it paints every pixel: the game need not draw what is behind it
  // the heads: an act of the old campaign, an expedition, or a door on the new road (map.head / map.name, game/run.js)
  head() { const act = this.map.act || this.run.act || 1; return this.map.head || (this.run.expedition ? '' : 'ACT ' + (ROMAN[act] || act)); }
  road() { return this.map.name || ACT_NAME[this.map.act || this.run.act || 1] || ''; }
  nextIds() { const at = this.byId.get(this.run.at); if (!at) { const st = this.map.start; return (Array.isArray(st) ? st : st ? [st] : []).filter((id) => this.byId.has(id)); } return (at.next || []).filter((id) => this.byId.has(id)); }
  // how many steps from a stop to the act's boss (0: it is the boss)
  steps(id, seen = 0) { if (this.far.has(id)) return this.far.get(id); const n = this.byId.get(id); let d = 0; if (n && n.kind !== 'boss' && seen < 40) { const L = (n.next || []).filter((x) => this.byId.has(x)).map((x) => this.steps(x, seen + 1)); d = L.length ? 1 + Math.min(...L) : 0; } this.far.set(id, d); return d; }
  // does someone wait in this district who has never been met? (the first-visit rule, new road only)
  waits(n) { if (n.kind !== 'area' || !onSeven(this.run) || !n.boss) return false; return !!unmet(this.data.meta || {}, this.run, n.boss); }
  held(res) { return (this.run.boons || []).filter((b) => { const d = boonDef(b.id); return d && (d.res === res || (d.duo || []).includes(res)); }).length; }
  // what a card says: the kind, the place's own name (not the kind over again), what it gives
  words(n) {
    const S = STOP[n.kind] || STOP.event; const own = String(n.label || '').toUpperCase(); const plain = !own || n.kind === 'shrine' || n.kind === 'merchant' || n.kind === 'event' || n.kind === 'trial';
    const name = plain ? '' : own; const res = n.kind === 'area' || n.kind === 'boss' ? roadRes(this.run, n) : null;
    let line = res ? '' : (n.kind === 'quest' && n.encounter ? S.fight : S.line || ''); if (n.kind === 'quest' && this.ids.length > 3) line = line.replace(S.line, '').trim(); // four side by side: only what matters
    return { S, name, res, line, cond: n.condition || n.cond ? { ...conditionOf(n.condition || n.cond), ...(n.condition && n.cond ? { name: conditionOf(n.condition).name } : {}) } : null, waits: this.waits(n) };
  }
  artOf(n, i) {
    if (n.kind === 'shrine') return { scene: 'shrine', palette: 'gold' }; if (n.kind === 'merchant') return { scene: 'merchant', palette: 'gold' };
    if (n.kind === 'event') { const k = this.ids.filter((id) => this.byId.get(id).kind === 'event').indexOf(n.id); const [scene, palette] = EVENT_ART[Math.max(0, k) % EVENT_ART.length]; return { scene, palette }; }
    if (n.kind === 'quest') { const E = DATA.EVENTS, ev = E && n.event && (Array.isArray(E) ? E.find((x) => x.id === n.event) : E[n.event]); return (ev && ev.art) || { scene: 'letter', palette: 'gold' }; }
    if (HUNT_ART[n.hunt]) { const [scene, palette] = HUNT_ART[n.hunt]; return { scene, palette }; }
    const [scene, own] = PLACE[n.area] || ['door', 'night']; const c = n.condition || n.cond; const palette = n.kind === 'trial' ? 'blood' : (c && COND_PAL[conditionOf(c).icon]) || own; return { scene, palette };
  }

  // ---- choosing and leaving
  select(id) { if (this.sel === id) return; this.sel = id; this.selT = 0; this.sound('ui'); }
  leave(id) { if (this.go || this.t < 0.2) return; this.go = { id, t: 0 }; this.sound('uiOk'); this.sound('toll', { f: 196, vol: 0.6 }); }
  onDir(dir) {
    const ids = this.ids, n = ids.length; if (this.go || !n) return true; this.keyMode = true;
    if (dir[0]) { const i = ids.indexOf(this.sel); this.select(ids[i < 0 ? (dir[0] > 0 ? 0 : n - 1) : (i + dir[0] + n) % n]); this.focusId = 'node:' + this.sel; } else if (this.sel) this.focusId = dir[1] > 0 ? 'go' : 'node:' + this.sel; else { this.select(ids[0]); this.focusId = 'node:' + this.sel; }
    return true;
  }
  onTap(id) {
    if (this.go) return; if (id === 'go') { if (this.sel) this.leave(this.sel); return; }
    if (id.startsWith('node:')) { const nid = id.slice(5); if (this.sel === nid && (this.selT > 0.15 || this.ids.length === 1)) this.leave(nid); else this.select(nid); }
  }
  onBack() { if (this.sel && !this.go && this.ids.length > 1) { this.sel = null; this.focusId = null; } }
  onUpdate(dt, inp) {
    this.selT += dt; if (inp.confirm && !this.sel && !this.go && this.focusId && this.focusId.startsWith('node:')) this.select(this.focusId.slice(5)); // the first press of a key or a pad chooses
    for (const id of this.ids) { const want = this.sel === id ? 1 : 0, k = this.hot[id] ?? want; this.hot[id] = k + (want - k) * Math.min(1, dt * 14); }
    if (this.go) { this.go.t += dt; if (this.go.t >= LEAVE && !this.go.sent) { this.go.sent = true; this.call('pick', this.go.id); } }
  }

  // ---- drawing
  layout(ui) {
    const B = this.box(ui); const n = this.ids.length || 1; const avail = B.R - B.L; const footH = 24, footY = B.B - footH; const y0 = B.T + 25, h = footY - 8 - y0;
    const gap = n < 4 ? 8 : avail < 280 ? 2 : 4; const most = n === 1 ? 400 : n === 2 ? 190 : 140; const cw = Math.min(most, Math.floor((avail - gap * (n - 1)) / n)); const x0 = Math.round((B.L + B.R) / 2 - (cw * n + gap * (n - 1)) / 2);
    return { B, n, gap, cw, x0, y0, h, footY, footH, pad: cw < 80 ? 3 : 5 };
  }
  render(ui) {
    const t = this.t; const L = this.layout(ui); const { B } = L; backdrop(ui, t, { veil: this.data.veil, motes: 6 });
    this.drawHead(ui, B);
    const cards = this.ids.map((id, i) => ({ n: this.byId.get(id), i, w: this.words(this.byId.get(id)) }));
    if (!cards.length) { ui.text('THE ROAD ENDS HERE', ui.w / 2, ui.h / 2 - 4, { align: 'center', color: PAL.dim }); return; } // PROPOSAL
    if (cards.length === 1) this.drawWide(ui, L, cards[0]);
    else {
      // the words take what the longest card needs; the pictures get the rest, all the same height
      const iw = L.cw - L.pad * 2; for (const c of cards) this.setText(ui, c, iw);
      const textH = Math.max(...cards.map((c) => c.textH)); const ph = Math.max(24, L.h - textH);
      for (const c of [...cards.filter((q) => q.n.id !== this.sel), ...cards.filter((q) => q.n.id === this.sel)]) this.drawCard(ui, L, c, ph); // the chosen one over its neighbours
    }
    this.drawFoot(ui, L, cards);
  }
  drawHead(ui, B) {
    const run = this.run; const title = this.ids.length === 1 ? 'NEXT STOP' : 'WHERE NEXT?'; // PROPOSAL
    ui.text(title, B.L, B.T + 1, { color: PAL.text, scale: 2 }); const x = B.L + ui.measure(title, 2) + 10;
    let rx = B.R; const stat = (name, col, txt, tc) => { const w = ui.measure(txt); ui.text(txt, rx, B.T + 5, { align: 'right', color: tc }); icon(ui, name, rx - w - 10, B.T + 5, col); rx -= w + 19; };
    stat('ember', PAL.ember, String(run.embers ?? 0), PAL.goldHi); stat('tonic', PAL.tonic, String(run.tonics ?? this.data.tonics ?? '-'), PAL.text);
    const H = hpOf(run); stat('hp', PAL.hp, H.hp + '/' + H.max, H.k < 0.3 ? PAL.bad : PAL.text);
    const room = rx - x; const hd = this.head(), rd = this.road(); const sub = [hd + (hd && rd ? '  ' : '') + rd, hd || rd, rd].find((s) => s && ui.measure(s) <= room); if (sub) ui.text(sub, x, B.T + 7, { color: PAL.dim, shadow: false });
  }
  // the kind of stop as wide as there is room for, with its icon if that fits too
  kindWord(ui, S, w) { for (const [s, ic] of [[S.word, true], [S.short || S.word, true], [S.short || S.word, false]]) if (ui.measure(s) + (ic ? 12 : 0) <= w) return { s, ic }; return { s: fit(ui, S.short || S.word, w), ic: false }; }
  // the words of a card laid out for its width, and how tall they are
  setText(ui, c, iw) {
    const split = (s) => s.split(' ').map((w) => (ui.measure(w) > iw ? w.replace(/-/g, '- ') : w)).join(' '); // a long name may break at its hyphen
    c.kind = this.kindWord(ui, c.w.S, iw); c.nameL = c.w.name ? lines(ui, split(c.w.name), iw, 4) : []; c.lineL = (c.w.line.match(/[^.]+\./g) || []).flatMap((q) => lines(ui, q.trim(), iw, 4)); // each sentence on a line of its own
    if (c.w.line.split(' ').some((q) => ui.measure(q) > iw)) c.lineL = []; // five on the smallest phone: the kind and the name are enough
    c.gift = c.w.res ? this.giftOf(ui, c.w.res, iw) : null;
    c.textH = 5 + 9 + (c.nameL.length ? 2 + c.nameL.length * 9 : 0) + (c.lineL.length ? 3 + c.lineL.length * 9 : 0) + (c.gift ? 5 + c.gift.h : 0) + 4; return c;
  }
  // what a fight gives: the element's sigil, its name, and how many of its boons are held already
  giftOf(ui, res, w) {
    const R = resOf(res); const held = this.held(res); const big = [R.name + ' BOONS', R.name].find((s) => ui.measure(s) + 22 <= w); // PROPOSAL
    if (big) return { res, R, scale: 2, s: big, held: held ? ['YOU HOLD ' + held, 'HELD ' + held].find((s) => ui.measure(s) + 22 <= w) || '' : '', h: 16 }; // PROPOSAL
    return { res, R, scale: 1, s: fit(ui, R.name, w - 11), held: '', h: 9 };
  }
  drawGift(ui, G, x, y) { const s = G.scale; sigil(ui, G.res, x + (s > 1 ? 1 : 0), y + (s > 1 ? 1 : 0), { scale: s }); const tx = x + (s > 1 ? 21 : 11); const ty = s > 1 ? (G.held ? y : y + 5) : y; ui.text(G.s, tx, ty, { color: G.R.hi }); if (G.held) ui.text(G.held, tx, ty + 9, { color: PAL.dim, shadow: false }); }
  // a card's picture: painted once and kept; only the chosen one goes on moving
  picture(ui, n, i, x, y, w, h, live) {
    let p = this.pics[n.id]; if (!p || p.w !== w || p.h !== h) { p = this.pics[n.id] = { ...canvas(w, h), w, h, t: 1.4 + i * 0.9, done: false }; }
    const still = this.game && this.game.settings && this.game.settings.motion === false; if (live && !still) { p.t += this.dt || 0; p.done = false; }
    if (!p.done) { p.done = true; into(ui, p.g, () => drawVignette(ui, this.artOf(n, i), 0, 0, w, h, p.t)); }
    ui.g.drawImage(p.c, Math.round(x), Math.round(y));
  }
  // over the picture: the area's condition in the corner, and along its foot the news that someone waits there
  marks(ui, w, x, y, pw, ph) {
    const C = w.cond; if (C) { const tw = ui.measure(C.name) + 14, full = tw <= pw - 6; ui.rect(x + 3, y + 3, full ? tw : 11, 11, 'rgba(6,7,10,0.82)'); icon(ui, C.icon, x + 5, y + 5, C.col, { outline: false }); if (full) ui.text(C.name, x + 15, y + 5, { color: C.col, shadow: false }); }
    if (w.waits) {
      const L = lines(ui, UNMET, pw - 20, 3); const h = L.length * 9 + 3; ui.rect(x, y + ph - h, pw, h, 'rgba(6,7,10,0.86)'); const cy = y + ph - Math.round(h / 2);
      ui.rect(x + 7, cy - 4, 3, 3, PAL.goldHi); ui.rect(x + 6, cy, 5, 1, PAL.goldHi); ui.rect(x + 5, cy + 1, 7, 3, PAL.goldHi); L.forEach((l, i) => ui.text(l, x + 17, y + ph - h + 2 + i * 9, { color: PAL.goldHi, shadow: false }));
    }
  }
  // GO: the chosen card stays, the others fade
  fade(id) { return this.go && this.go.id !== id ? 1 - clamp(this.go.t / 0.22) : 1; }
  frame(ui, x, y, w, h, hot, st) {
    if (hot > 0.02) for (let i = 4; i >= 2; i--) alpha(ui, hot * 0.34 / i, () => ui.outline(x - i, y - i, w + i * 2, h + i * 2, PAL.candle));
    iron(ui, x, y, w, h, { fill: hot > 0.5 ? '#1b1c22' : PAL.iron0, edge: st.hover ? PAL.iron4 : PAL.iron2 });
  }
  rim(ui, x, y, w, h, hot) { if (hot > 0.02) alpha(ui, hot, () => { ui.outline(x, y, w, h, PAL.candle); ui.outline(x - 1, y - 1, w + 2, h + 2, PAL.gold); }); }
  drawCard(ui, L, c, ph) {
    const { n, i, w } = c; const hot = this.hot[n.id] || 0; const rise = ease.out(clamp((this.t - 0.06 - i * 0.05) / 0.25)); const cw = L.cw, h = L.h; const x = L.x0 + i * (cw + L.gap);
    const st = this.go ? { hover: false } : this.hit('node:' + n.id, x, L.y0 - 3, cw, h + 3, { tick: true }); const y = L.y0 - Math.round(3 * hot) + Math.round((1 - rise) * 6); const K = KIND[n.kind] || KIND.event;
    alpha(ui, rise * this.fade(n.id), () => {
      this.frame(ui, x, y, cw, h, hot, st); this.picture(ui, n, i, x + 1, y + 1, cw - 2, ph - 1, this.sel === n.id); this.marks(ui, w, x + 1, y + 1, cw - 2, ph - 1); ui.rect(x + 1, y + ph, cw - 2, 1, mix(K.col, '#000000', 0.45));
      let ty = y + ph + 5; const tx = x + L.pad; ty = this.drawWords(ui, c, tx, ty, K, 1);
      // one is chosen: the others step back
      if (this.sel && hot < 0.98) alpha(ui, 1 - hot, () => ui.rect(x, y, cw, h, st.hover ? 'rgba(6,7,10,0.24)' : 'rgba(6,7,10,0.46)'));
      this.rim(ui, x, y, cw, h, hot);
    });
  }
  drawWords(ui, c, tx, ty, K, scale) {
    if (c.big) { icon(ui, K.icon, tx, ty - 1, K.col, { outline: false, scale: 2 }); ty += 20; for (const l of c.big) { ui.text(l, tx, ty, { color: K.col, scale: 2 }); ty += 17; } }
    else { if (c.kind.ic) icon(ui, K.icon, tx, ty - 1, K.col, { outline: false }); ui.text(c.kind.s, tx + (c.kind.ic ? 12 : 0), ty, { color: K.col }); ty += 9; }
    if (c.nameL.length) { ty += scale > 1 ? 5 : 2; for (const l of c.nameL) { ui.text(l, tx, ty, { color: '#ffffff', scale }); ty += scale > 1 ? 17 : 9; } }
    if (c.lineL.length) { ty += scale > 1 ? 5 : 3; for (const l of c.lineL) { ui.text(l, tx, ty, { color: PAL.soft, shadow: false }); ty += 9; } }
    if (c.gift) { ty += scale > 1 ? 6 : 5; this.drawGift(ui, c.gift, tx, ty); ty += c.gift.h; }
    return ty;
  }
  // the only place open: one wide card, the picture beside its words, the name large
  drawWide(ui, L, c) {
    const { n, w } = c; const { x0: x, cw, h } = L; const rise = ease.out(clamp((this.t - 0.06) / 0.25)); const y = L.y0 + Math.round((1 - rise) * 6); const K = KIND[n.kind] || KIND.event;
    const pw = Math.round(cw * 0.54), tx = x + pw + 11, iw = x + cw - 9 - tx; this.setText(ui, c, iw); let scale = 1;
    const st = this.go ? { hover: false } : this.hit('node:' + n.id, x, y, cw, h, { nav: false, tick: false });
    let th = c.textH - 9;
    if (!w.name) { const big = lines(ui, w.S.word, iw / 2, 3); if (big.every((l) => ui.measure(l, 2) <= iw)) { c.big = big; th = 20 + big.length * 17 + (c.lineL.length ? 5 + c.lineL.length * 9 : 0); scale = 2; } } // a stop with no name of its own: its kind is the name
    if (w.name) { const big = ui.wrap(w.name, iw / 2); const H = 9 + 5 + big.length * 17 + (c.gift ? 6 + c.gift.h : 0) + (c.lineL.length ? 5 + c.lineL.length * 9 : 0); if (big.every((l) => ui.measure(l, 2) <= iw) && H <= h - 10) { c.nameL = big; scale = 2; th = H; } }
    alpha(ui, rise, () => {
      this.frame(ui, x, y, cw, h, 0, st); this.picture(ui, n, 0, x + 1, y + 1, pw, h - 2, true); this.marks(ui, w, x + 1, y + 1, pw, h - 2); ui.rect(x + pw + 1, y + 1, 1, h - 2, mix(K.col, '#000000', 0.45));
      this.drawWords(ui, c, tx, Math.round(y + (h - th) / 2) + 1, K, scale); this.rim(ui, x, y, cw, h, 0.55);
    });
  }
  // ---- the foot: the act as one line of stops, where the chosen place leads, GO
  drawFoot(ui, L, cards) {
    const { B, footY, footH } = L; const gw = Math.min(92, Math.round((B.R - B.L) * 0.24)), gx = B.R - gw; const w = gx - 10 - B.L;
    const st = this.go ? { press: true } : this.hit('go', gx, footY, gw, footH, { disabled: !this.sel }); button(ui, { x: gx, y: footY, w: gw, h: footH }, 'GO', st, { primary: !!this.sel }); // PROPOSAL
    this.drawRoad(ui, B.L, footY + 2, w);
    const s = this.sel ? this.leads(ui, this.byId.get(this.sel), w) : (this.touch ? 'TAP A PLACE TO CHOOSE IT.' : 'CHOOSE A PLACE.'); ui.text(fit(ui, s, w), B.L, footY + 16, { color: this.sel ? PAL.soft : PAL.dim, shadow: false }); // PROPOSAL
  }
  drawRoad(ui, x, y, w) {
    const here = new Set((this.run.visited || []).filter((id) => this.byId.has(id))); const done = here.size; const left = Math.min(...this.ids.map((id) => this.steps(id))); const total = done + left + 1;
    const say = [left === 0 ? 'THE BOSS IS NEXT' : left + (left === 1 ? ' STOP, THEN THE BOSS' : ' STOPS, THEN THE BOSS'), left === 0 ? 'THE BOSS' : left + (left === 1 ? ' STOP LEFT' : ' STOPS LEFT')]; // PROPOSAL
    const need = (s) => ui.measure(s) + 20 + 12 * (total - 1); const s = say.find((q) => need(q) <= w) || say[1]; const sp = clamp(Math.floor((w - ui.measure(s) - 20) / Math.max(1, total - 1)), 6, 16); const cy = y + 4, X = (i) => x + 4 + i * sp;
    for (let i = 0; i + 1 < total; i++) ui.rect(X(i), cy, sp, 1, i < done ? PAL.bronze3 : PAL.iron2);
    for (let i = 0; i < total; i++) {
      const px = X(i), now = i === done;
      if (now) diamond(ui, px, cy, 6, 'rgba(255,210,122,' + (0.16 + 0.08 * Math.sin(this.t * 2.4)).toFixed(3) + ')');
      if (i === total - 1) { ui.rect(px - 6, cy - 5, 12, 11, PAL.bg0); icon(ui, 'boss', px, cy, now ? KIND.boss.col : mix(KIND.boss.col, '#000000', 0.3), { center: true, outline: false }); continue; }
      if (i < done) ui.rect(px - 1, cy - 1, 3, 3, PAL.bronze3); else if (now) diamond(ui, px, cy, 4, PAL.candle, PAL.candleHi); else { ui.rect(px - 2, cy - 2, 5, 5, PAL.iron3); ui.rect(px - 1, cy - 1, 3, 3, PAL.bg0); }
    }
    ui.text(s, X(total - 1) + 11, cy - 3, { color: PAL.dim, shadow: false });
  }
  // where a place leads: the stops after it, named if there is room, each kind once
  leads(ui, n, w) {
    const after = (n.next || []).map((id) => this.byId.get(id)).filter(Boolean); if (!after.length) return n.kind !== 'boss' ? '' : this.head().startsWith('ACT') ? 'THE LAST FIGHT OF THE ACT.' : 'THE LAST FIGHT HERE.'; // PROPOSAL
    const say = (f) => { const L = [...new Set(after.map(f))]; return 'LEADS TO ' + (L.length > 1 ? L.slice(0, -1).join(', ') + ' OR ' : '') + L[L.length - 1] + '.'; };
    const next = (m) => (STOP[m.kind] || STOP.event).next, own = (m) => String(m.label || '').toUpperCase();
    const tries = [say((m) => (m.kind === 'area' && own(m) ? own(m) : m.kind === 'boss' && own(m) ? 'THE BOSS: ' + own(m) : next(m))), say(next), say((m) => next(m).replace(/^(A|AN) /, '').replace('RESTING PLACE', 'REST'))];
    return tries.find((s) => ui.measure(s) <= w) || tries[2];
  }
}
