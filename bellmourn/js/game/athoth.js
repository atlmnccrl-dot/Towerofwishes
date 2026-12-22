// ATHOTH, THE FIRST SHEPHERD: the first of the seven Authorities (docs/transition/BOSSES.md), met in the
// Cathedral of the First Name. Self-registering (content.js); pure logic, runs in Node.
//
// The fight is an argument about safety.
//   THE NAMING.   It writes your name on the floor and tolls the crook: a wave of judgement rolls through the nave.
//                 On your name the wave parts round you, but the name is written again smaller each time you obey.
//                 Dash THROUGH the wave instead and you refuse the name: it cracks, and the Shepherd is staggered.
//   THE PENDULUM. The weight is hung from the vault and swings the length of the nave, one lane at a time. The
//                 register's rows close over the floor from the walls inward; hanging tablets, broken, open a row
//                 again and free the voice that was filed there, who fights beside you a while.
//   THE FOLD.     The mask splits. Ribs rise round you like a sheepfold and shut: leave by a gap. Your name is
//                 still written on the floor, but now it is the bait.
// What the floor shows (names, rows, the weight, the ribs) is drawn from world.reg by engine/fx_register.js.
// No parry, no slow motion: every blow is marked by the body, by the floor and by a sound before it lands.
//
// PROPOSAL: every line, number and name here.
import { strike } from './ai.js';
import { BOSSES2, BOSS_AI2 } from './bosses2.js';
import { ENTRANCES } from './bosses4.js';
import { UNITS, UNIT_AI } from './units.js';
import { HEROES } from './heroes.js';
import { BOSS_LINES } from './scenes/lines.js';
import { SPEAKERS } from './scenes/cast.js';

const deg = (d) => (d * Math.PI) / 180;
const TAU = Math.PI * 2, S = Math.sin, C = Math.cos;
const angTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z), dist = (a, b) => Math.hypot(b.x - a.x, b.z - a.z);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), clamp01 = (k) => clamp(k, 0, 1);

BOSSES2.athoth = {
  // name and title are what the bar and the codex show until it has fallen once; trueName is earned (game.js)
  name: 'The First Shepherd', title: '', trueName: 'Athoth', hp: 8200, poise: 999, speed: 2.5, r: 0.95, mass: 40, scale: 1.9, boss: true, hover: true, authority: 1,
  pull: 0.3, // the camera stands a little further back (approved for the Authorities only)
  look: { rig: 'athoth', scale: 1.3, eyes: 0xffe2a0, colors: {} },
};

// the voices the register filed: the names a broken tablet gives back
export const FILED = ['MARET', 'OLD TOBIN', 'ISKE', 'THE MILLER', 'SORREL', 'ANSA', 'TWO BROTHERS', 'WILLEM', 'NESSA', 'THE FERRYMAN', 'PIP', 'GRETE', 'A CHILD', 'HOB', 'LENNART', 'THE MIDWIFE'];

// the hanging tablet: struck, it breaks; it hurts nobody
UNITS.nametablet = { name: 'A Filed Name', hp: 60, poise: 999, flinch: 0, speed: 0, r: 0.45, mass: 99, aggro: 99, keep: 0, attacks: [], drop: 0, summon: true, target: true, look: { rig: 'nametablet', colors: {} } };
UNIT_AI.nametablet = (w, e) => { e.mx = 0; e.mz = 0; e.moveSpeed = 0; e.anim = 'idle'; e.ai.aggro = true; return true; };

const SIZE = { start: 2.6, min: 0.72, obey: 0.76, refuse: 0.35, freed: 0.45 };
const ROW = 1.45, MAX_ROWS = 5; // a closed row's depth; how many of them there may be at once
const WEIGHT = { R: 7.4, r: 1.05, T: 3.5, y: 1.0 }; // the swing's reach, the weight's size, its period

// ------------------------------------------------------------------ the register: what is written on the floor
function rectOf(w, e) {
  if (e.rect) return { x0: e.rect[0], z0: e.rect[1], x1: e.rect[2], z1: e.rect[3] };
  const s = e.ai.spawnAt || e, [x0, z0, x1, z1] = w.bounds; return { x0: Math.max(x0 + 0.6, s.x - 8), z0: Math.max(z0 + 0.6, s.z - 4), x1: Math.min(x1 - 0.6, s.x + 8), z1: Math.min(z1 - 0.6, s.z + 12) };
}
function reg(w, e) {
  if (w.reg && w.reg.boss === e) return w.reg;
  const h = w.main || w.hero; const kit = h && HEROES[h.heroId];
  const R = w.reg = { boss: e, rect: rectOf(w, e), text: (kit && kit.name) || 'YOU', size: SIZE.start, names: [], rows: [], tabs: [], freed: [], folds: [], weight: null, obeyed: 0, refused: 0, broken: 0, id: 1, tabAt: 0 };
  // the register is worked every step, whatever the Shepherd is doing (as bosses5.js hookWorld5)
  const step = w._hero; w._hero = function (a, h2) { if (w.reg === R && a === (w.main || w.hero)) work(w, R, h2); step.call(this, a, h2); };
  return R;
}
const inRow = (R, z) => R.rows.some((r) => !r.out && Math.abs(z - r.z) < ROW / 2);
function clearSpot(w, R, x, z, r) { return x > R.rect.x0 + r && x < R.rect.x1 - r && z > R.rect.z0 + r * 0.6 && z < R.rect.z1 - r * 0.6 && !w._blocked(x, z, 0.5) && !inRow(R, z); }
// a place for a name: a few steps from the warden, on open floor, off the Shepherd
function nameSpot(w, R, near, min, max) {
  for (let k = 0; k < 40; k++) { const a = w.rand() * TAU, d = min + w.rand() * (max - min), x = near.x + S(a) * d, z = near.z + C(a) * d; if (clearSpot(w, R, x, z, 0.9) && Math.hypot(x - R.boss.x, z - R.boss.z) > 2.6 && !R.names.some((n) => n.state !== 'gone' && Math.hypot(n.x - x, n.z - z) < 2.4)) return { x, z }; }
  return { x: clamp(near.x, R.rect.x0 + 1, R.rect.x1 - 1), z: clamp(near.z, R.rect.z0 + 1, R.rect.z1 - 1) };
}
function write(w, R, p, o = {}) {
  for (const n of R.names) if (!o.bait && n.state === 'safe') n.state = 'fade';
  const n = { id: R.id++, x: p.x, z: p.z, r: o.bait ? 1.25 : R.size, t: 0, st: 0, state: o.bait ? 'bait' : 'safe', text: R.text, life: o.life || 7 };
  R.names.push(n); w.emit('regWrite', { n, bait: !!o.bait }); return n;
}
const named = (R, h) => R.names.find((n) => n.state === 'safe' && Math.hypot(h.x - n.x, h.z - n.z) < n.r + 0.12);

// the wave: it parts round whoever stands on their name; whoever dashes through it has refused
function judge(w, e, R, o = {}) {
  w.emit('regToll', { e });
  w.addHazard({
    shape: 'ring', x: e.x, z: e.z, r0: 1.0, r1: o.reach || 17, warn: o.warn ?? 0.2, life: (o.reach || 17) / 9.4, dmg: 20 * e.dmgMul, src: e, kind: 'reading', kb: 8,
    safe: o.nowhere ? null : (h, z) => { const n = named(R, h); if (!n) return false; if (!n.kept) { n.kept = true; n.state = 'kept'; n.st = 0; R.obeyed++; R.size = Math.max(SIZE.min, R.size * SIZE.obey); w.emit('regKept', { n, first: R.obeyed === 1, size: R.size }); } return true; },
    dodged: (h, z) => { if (z.refused || h.state !== 'dash') return; z.refused = true; R.refused++; for (const n of R.names) if (n.state === 'safe') { n.state = 'broken'; n.st = 0; } R.size = Math.min(SIZE.start, R.size + SIZE.refuse); w.emit('regRefused', { x: h.x, z: h.z, first: R.refused === 1 }); if (!e.dead && e.state !== 'roar') w._stagger(e, 1.7); },
  });
}
// a row of the register closes over the floor, from the wall inward: what stands on it is being filed
function closeRow(w, e, R) {
  if (R.rows.filter((r) => !r.out).length >= MAX_ROWS) return null;
  const n = Math.floor((R.rect.z1 - R.rect.z0) / ROW); const order = []; for (let i = 0; i < n / 2; i++) order.push(i, n - 1 - i);
  const i = order.find((k) => !R.rows.some((r) => !r.out && r.i === k)); if (i === undefined) return null;
  const z = R.rect.z0 + (i + 0.5) * ROW; const row = { id: R.id++, i, z, x0: R.rect.x0, x1: R.rect.x1, d: ROW, t: 0, out: false, seed: 1 + ((w.rand() * 1e6) | 0) };
  row.h = w.addHazard({ shape: 'line', x: R.rect.x0, z, face: Math.PI / 2, len: R.rect.x1 - R.rect.x0, width: ROW - 0.55, warn: 1.8, life: 9999, tick: 0.8, dmg: 3.4 * e.dmgMul, src: e, kind: 'register', quiet: true });
  R.rows.push(row); w.emit('regRow', { row }); return row;
}
function openRow(w, R) { const L = R.rows.filter((r) => !r.out); const row = L[L.length - 1]; if (!row) return null; row.out = true; row.st = 0; row.h.life = 0; w.emit('regOpen', { row }); return row; }

// ------------------------------------------------------------------ worked every step
function work(w, R, h) {
  const e = R.boss; const over = e.dead || w.interlude; const heroes = w.heroTeam();
  for (const n of R.names) {
    n.t += h; n.st += h;
    if ((n.state === 'safe' || n.state === 'bait') && (n.t > n.life || e.dead)) { n.state = 'fade'; n.st = 0; }
    if (n.state === 'fade' ? n.st > 0.8 : (n.state === 'kept' || n.state === 'broken') && n.st > 1.3) n.state = 'gone';
  }
  R.names = R.names.filter((n) => n.state !== 'gone');
  for (const r of R.rows) { r.t += h; if (r.out) r.st += h; } R.rows = R.rows.filter((r) => !r.out || r.st < 1.1);
  if (e.dead) { for (const r of R.rows) if (!r.out) { r.out = true; r.st = 0; r.h.life = 0; } }
  weigh(w, R, h, over); hang(w, R, h, over);
  // a freed voice fights a while, then goes home
  for (const f of R.freed) { f.t += h; if (!f.gone && (f.t > f.life || f.a.dead || (e.dead && f.t > 1.5))) { f.gone = true; w.emit('regHome', { x: f.a.x, z: f.a.z, name: f.name }); w.ents = w.ents.filter((x) => x !== f.a); w.allies = w.allies.filter((x) => x !== f.a); } }
  R.freed = R.freed.filter((f) => !f.gone);
  for (const f of R.folds) { f.t += h; if (e.dead && f.t < f.warn) f.t = f.warn + f.life; if (!f.shut && f.t >= f.warn) { f.shut = true; w.emit('foldShut', { x: f.x, z: f.z }); } }
  if (R.folds.some((f) => f.t > f.warn + 1.0)) { R.folds = R.folds.filter((f) => f.t <= f.warn + 1.0); w.solids = w.solids.filter((s) => !(s.fold && s.off)); }
  void heroes;
}
// the weight: swings a lane end to end twice, is drawn up, and comes down in another lane
function lane(w, R) {
  const c = { x: (R.rect.x0 + R.rect.x1) / 2, z: (R.rect.z0 + R.rect.z1) / 2 }, h = w.hero || c; const W = R.weight; const turn = W ? W.n + 1 : 0;
  const a = [Math.PI / 2, 0, Math.PI / 4, -Math.PI / 4][turn % 4]; const px = C(a), pz = -S(a); const off = clamp(((h.x - c.x) * px + (h.z - c.z) * pz) * 0.85, -4.2, 4.2);
  return { n: turn, a, x: c.x + px * off, z: c.z + pz * off, t: 0, ph: 'down', s: WEIGHT.R, y: 9, hz: W ? W.hz : null };
}
function weigh(w, R, h, over) {
  const e = R.boss; const W = R.weight; if (!W) return;
  if (over || e.phase >= 3) { if (W.ph !== 'gone') { W.ph = 'gone'; W.t = 0; if (W.hz) W.hz.life = 0; w.emit('weightFall', { x: W.x, z: W.z }); } W.t += h; if (W.t > 1.6) R.weight = null; return; }
  W.t += h; const live = Math.abs(W.s) < WEIGHT.R * 0.8;
  if (W.ph === 'down') { const k = clamp01(W.t / 1.5); W.s = WEIGHT.R; W.y = 9 - (9 - WEIGHT.y - 3.1) * k * k; if (W.t >= 1.5) { W.ph = 'swing'; W.t = 0; } }
  else if (W.ph === 'swing') {
    W.s = WEIGHT.R * C(W.t / WEIGHT.T * TAU); W.y = WEIGHT.y + 3.1 * Math.pow(Math.abs(W.s) / WEIGHT.R, 3); const pass = Math.floor(W.t / WEIGHT.T * 2);
    if (pass !== W.pass) { W.pass = pass; w.emit('weightPass', { x: W.x, z: W.z }); }
    if (W.t >= WEIGHT.T * 2) { W.ph = 'up'; W.t = 0; }
  } else if (W.ph === 'up') { W.y += h * 7; if (W.t > 1.0) { R.weight = lane(w, R); w.emit('weightLane', { x: R.weight.x, z: R.weight.z }); return; } }
  W.px = W.x + S(W.a) * W.s; W.pz = W.z + C(W.a) * W.s;
  if (!W.hz) W.hz = w.addHazard({ shape: 'circle', x: W.px, z: W.pz, r: WEIGHT.r, warn: 0, t: 0.01, life: 9999, dmg: 21 * e.dmgMul, src: e, kind: 'weight', kb: 9, quiet: true });
  W.hz.x = W.px; W.hz.z = W.pz; const on = W.ph === 'swing' && live;
  if (!on) for (const q of w.heroTeam()) W.hz.hitSet.add(q.id); else if (!W.on) W.hz.hitSet.clear(); W.on = on;
}
// the hanging tablets: up to three at once; a broken one opens a row, widens your name and frees a voice
function hang(w, R, h, over) {
  const e = R.boss;
  for (const t of R.tabs) {
    t.e.age = (t.e.age || 0) + h; t.e.kbx = t.e.kbz = t.e.vx = t.e.vz = 0; t.e.x = t.x; t.e.z = t.z;
    if (t.e.dead && !t.done) { t.done = true; if (!t.quiet) free(w, R, t); }
    else if (over && !t.e.dead && e.dead) { t.quiet = true; t.e.hp = 0; w._kill(t.e, null, {}); }
  }
  R.tabs = R.tabs.filter((t) => !t.done); if (over || e.phase !== 2 || e.mini) return;
  if (w.t < R.tabAt || R.tabs.length >= 3) return; R.tabAt = w.t + 6.5;
  const c = R.rect, cx = (c.x0 + c.x1) / 2, cz = (c.z0 + c.z1) / 2; const spots = []; for (const sx of [-1, 1]) for (const sz of [-1, 0, 1]) spots.push({ x: cx + sx * (c.x1 - c.x0) * 0.31, z: cz + sz * (c.z1 - c.z0) * 0.27 });
  const open = spots.filter((p) => !w._blocked(p.x, p.z, 0.5) && !R.tabs.some((t) => Math.hypot(t.x - p.x, t.z - p.z) < 1) && (!w.hero || Math.hypot(w.hero.x - p.x, w.hero.z - p.z) > 1.6)); if (!open.length) return;
  const p = open[Math.floor(w.rand() * open.length)]; const t = w.spawnFoe('nametablet', p.x, p.z, { tier: 0, aggro: true, rise: false });
  t.hp = t.maxHp = Math.max(40, Math.round(e.maxHp * 0.011)); t.ai.locked = true; t.age = 0; t.face = 0.6; R.tabs.push({ e: t, x: p.x, z: p.z }); w.emit('regHang', { x: p.x, z: p.z });
}
function free(w, R, t) {
  R.broken++; R.size = Math.min(SIZE.start, R.size + SIZE.freed); openRow(w, R);
  const name = FILED[(R.broken * 5 + Math.floor(w.rand() * 3)) % FILED.length]; const ids = Object.keys(HEROES).filter((id) => !w.hero || id !== w.hero.heroId);
  w.emit('regFreed', { x: t.x, z: t.z, name, first: R.broken === 1 }); if (R.freed.length >= 2 || R.boss.dead) return;
  const p = w._blocked(t.x, t.z, 0.4) ? w.hero : t; const a = w.spawnAlly(ids[Math.floor(w.rand() * ids.length)], p.x, p.z, { scale: 0.34 }); a.tintHex = 0xffe6b0; a.voice = name; a.ghost = true; R.freed.push({ a, name, t: 0, life: 9 });
}
// the fold: ribs rise in a ring round a point, with gaps, and shut
function fold(w, e, R, x, z, o = {}) {
  const r = o.r || 3.3, warn = o.warn || 2.1, n = 22; const g0 = w.rand() * TAU; const gaps = [g0, g0 + TAU / 2 + (w.rand() - 0.5) * 0.9]; if (o.gaps > 2) gaps.push(g0 + TAU / 4);
  const F = { id: R.id++, x, z, r, t: 0, warn, life: 0.35, gaps, posts: [], shut: false }; const near = (a) => gaps.some((g) => Math.abs(((a - g + Math.PI * 5) % TAU) - Math.PI) < 0.37);
  for (let i = 0; i < n; i++) { const a = i / n * TAU; if (!near(a)) F.posts.push(a); }
  R.folds.push(F); w.solids = w.solids.slice();
  // solid once they stand (a post never rises through a warden: that one stays a gap)
  const at = w.t; for (const a of F.posts) { const px = x + S(a) * r, pz = z + C(a) * r; w.solids.push({ x: px, z: pz, r: 0.2, h: 1.6, fold: true, get off() { const t = w.t - at; if (t > 0.3 && this.free === undefined) this.free = w.heroTeam().some((q) => Math.hypot(q.x - px, q.z - pz) < q.r + 0.22); return t < 0.3 || t >= warn || !!e.dead || !!this.free; } }); }
  w.addHazard({ shape: 'circle', x, z, r: r - 0.35, warn, life: 0.22, dmg: 27 * e.dmgMul, src: e, kind: 'foldshut', kb: 4 }); w.emit('foldRise', { x, z, first: !R.folded }); R.folded = true; return F;
}

// ------------------------------------------------------------------ its blows
const spot = (w, e, x, z, r, o) => w.addHazard({ shape: 'circle', x, z, r, warn: o.warn, life: o.life ?? 0.3, dmg: o.dmg * e.dmgMul, src: e, kind: o.kind, kb: o.kb ?? 5 });
const M = {
  // the crook dragged round in a wide hook
  crook: (q) => ({ id: 'crook', w: 2.5, max: 4.3, a: { ...strike({ name: 'crook', anim: 'crook', range: 4.3, arc: deg(230), windup: 0.85 * q, active: 1.0 * q, dur: 1.65, dmg: 20, kb: 7, lunge: 1.6 }) } }),
  // the crook driven into the floor, and the crack that runs on from it
  tap: (q) => ({ id: 'tap', w: 2.1, max: 6.5, cd: 3, a: strike({ name: 'tap', anim: 'tap', shape: 'circle', offset: 1.9, radius: 1.9, windup: 0.95 * q, active: 1.05 * q, dur: 1.75, dmg: 24, kb: 8, lunge: 0, tele: 'circle', onStrike: (w, e) => { w.emit('shake', { amt: 0.4 }); for (let k = 0; k < 6; k++) spot(w, e, e.x + S(e.face) * (4 + k * 1.35), e.z + C(e.face) * (4 + k * 1.35), 0.85, { warn: 0.28 + k * 0.09, dmg: 17, kind: 'bone' }); } }) }),
  // slips torn off the sleeve: a fan of five, then (later) another between them
  fling: (n = 5) => ({ id: 'fling', w: 2.0, min: 2.6, cd: 4, a: { name: 'fling', anim: 'fling', dur: 1.3, windup: 0.6, active: 0.62, tele: 'line', teleRange: 5, width: 0.8, dmg: 0, ranged: { kind: 'slip', speed: 8.2, r: 0.26, dmg: 13, life: 2.2, fan: n, spread: 0.2, y: 1.2 } } }),
  // the page is ruled: every other line of the nave fills with ink, then the lines between
  rows: (e0) => ({ id: 'rows', w: 1.9, cd: 8, a: { name: 'rows', anim: 'rows', dur: 1.7, windup: 0.75, active: 0.8, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => {
    const R = reg(w, e), q = R.rect, D = 2.0, n = Math.ceil((q.z1 - q.z0) / D); const mine = Math.floor((w.hero.z - q.z0) / D);
    for (let i = 0; i < n; i++) { const second = (i - mine) % 2 !== 0; w.addHazard({ shape: 'line', x: i % 2 ? q.x0 : q.x1, z: q.z0 + (i + 0.5) * D, face: i % 2 ? Math.PI / 2 : -Math.PI / 2, len: q.x1 - q.x0, width: D - 0.25, warn: second ? 1.95 : 0.95, life: 0.28, dmg: 18 * e.dmgMul, src: e, kind: 'ink', kb: 4 }); }
  } } }),
  // your name on the floor; then the toll
  naming: () => ({ id: 'naming', w: 3.2, cd: 9, a: { name: 'naming', anim: 'name', dur: 2.7, windup: 1.75, active: 1.85, tele: 'none', dmg: 0, heavy: true, turn: 2, onStrike: (w, e) => { const R = reg(w, e); judge(w, e, R); if (e.phase === 2) closeRow(w, e, R); } } }),
  clasp: () => ({ id: 'clasp', w: 2.6, max: 4.2, a: strike({ name: 'clasp', anim: 'clasp', range: 4.2, arc: deg(170), windup: 0.8, active: 0.95, dur: 1.6, dmg: 24, kb: 6, lunge: 3.4 }) }),
  // ribs run through the floor toward you in three lines
  ribs: () => ({ id: 'ribs', w: 2.0, min: 2, cd: 5, a: { name: 'ribs', anim: 'rows', dur: 1.6, windup: 0.75, active: 0.8, tele: 'none', dmg: 0, onStrike: (w, e) => { const a = angTo(e, w.hero); for (const o of [-0.42, 0, 0.42]) for (let k = 0; k < 8; k++) spot(w, e, e.x + S(a + o) * (2 + k * 1.3), e.z + C(a + o) * (2 + k * 1.3), 0.8, { warn: 0.35 + k * 0.1, dmg: 18, kind: 'bone' }); } } }),
  fold: () => ({ id: 'fold', w: 3, cd: 8.5, a: { name: 'fold', anim: 'fold', dur: 1.6, windup: 0.6, active: 0.7, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => { const h = w.hero, R = reg(w, e), q = R.rect; fold(w, e, R, clamp(h.x, q.x0 + 2, q.x1 - 2), clamp(h.z, q.z0 + 2, q.z1 - 2), {}); } } }),
  // your name in three places at once: every one of them shuts
  bait: () => ({ id: 'bait', w: 2.1, cd: 8, a: { name: 'bait', anim: 'name', dur: 1.8, windup: 0.9, active: 0.95, tele: 'none', dmg: 0, onStrike: (w, e) => { const R = reg(w, e), h = w.hero; const at = [{ x: h.x, z: h.z }, nameSpot(w, R, h, 2.6, 4.2), nameSpot(w, R, h, 2.6, 5)]; at.forEach((p, i) => { write(w, R, p, { bait: true, life: 1.15 + i * 0.25 }); spot(w, e, p.x, p.z, 1.45, { warn: 1.1 + i * 0.25, dmg: 21, kind: 'bone', kb: 7 }); }); } } }),
  // the last toll: two waves and nowhere written; out of reach of it, or through
  toll: () => ({ id: 'toll', w: 1.7, cd: 11, a: { name: 'toll', anim: 'name', dur: 2.4, windup: 1.3, active: 1.4, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => { judge(w, e, reg(w, e), { nowhere: true, reach: 9.5 }); } } }),
};
const barks = { 2: 'YOU HAVE MORE ROOM THAN YOU NEED.', 3: 'COME IN. THE FOLD IS OPEN.' };
BOSS_AI2.athoth = {
  phases: [0.68, 0.34], keep: 3.0, turn: 3.2,
  tick(w, e) {
    reg(w, e); if (e.firstName === undefined) { e.firstName = w.t + 5; }
    // the name is written as the arm goes up, so there is time to read it and to walk to it
    if (w.t > e.firstName && !e.ai.taught && e.state === 'idle' && !e.mini) { e.ai.taught = true; e.ai.cd_naming = w.t + 9; e.ai.chan = { id: 'naming' }; }
  },
  channel(w, e) { e.ai.chan = null; w.foeAttack(e, M.naming().a); begin(w, e, reg(w, e)); return true; }, // the first naming comes by itself, early, so nobody misses the rule
  moves(p) {
    if (p <= 1) return [M.crook(1), M.tap(1), M.fling(5), M.rows(), naming()];
    if (p === 2) return [M.crook(0.95), M.tap(0.95), M.fling(7), M.rows(), naming()];
    return [M.clasp(), M.ribs(), M.fold(), M.bait(), M.toll()];
  },
  onPhase(w, e, p) {
    const R = reg(w, e); w.emit('bark', { e, text: barks[p] });
    if (p === 2) { R.weight = lane(w, R); R.tabAt = w.t + 2.5; closeRow(w, e, R); closeRow(w, e, R); w.emit('weightHung', { e }); }
    if (p === 3) { for (const r of R.rows) if (!r.out) { r.out = true; r.st = 0; r.h.life = 0; } for (const n of R.names) n.state = 'fade'; for (const t of R.tabs) if (!t.e.dead) { t.quiet = true; w._kill(t.e, null, {}); } w.emit('maskSplit', { e }); e.ai.cd_fold = w.t + 1.5; }
  },
};
function begin(w, e, R) { const h = w.hero || e; write(w, R, nameSpot(w, R, h, 2.2, 4.2), { life: 6 }); }
// the naming chosen by the brain: write the name first, then the blow
function naming() { const m = M.naming(); return { ...m, run: (w, e) => { w.foeAttack(e, m.a); begin(w, e, reg(w, e)); } }; }

// ------------------------------------------------------------------ the entrance
// PROPOSAL: it is standing at the great register with its back to you, writing. It finishes the line. It turns. It
// holds the blank tablet out to you, and lights it.
ENTRANCES.athoth = { kind: 'register', dur: 5.0, cam: { zoom: 0.92, lift: 2.2 }, script(w, e, t, F, st) {
  const once = (k, fn) => { if (!st.fired.has(k)) { st.fired.add(k); fn(); } };
  const k = clamp01((t - 2.6) / 1.4), back = st.at(-2.6); const u = k * k * (3 - 2 * k); st.put(back.x + (st.home.x - back.x) * u, back.z + (st.home.z - back.z) * u);
  if (t < 1.9) { e.face = st.home.face + Math.PI; st.anim('offer', Math.min(1, t)); if (st.every(0.42, 'pen')) w.emit('regPen', { x: e.x, z: e.z }); }
  else if (t < 2.9) { once('turn', () => w.emit('regStop', { e })); const q = clamp01((t - 1.9) / 0.9); e.face = st.home.face + Math.PI * (1 - q * q * (3 - 2 * q)); st.anim('idle', t); }
  else if (t < 3.9) { e.face = st.home.face; st.anim('walk', t); }
  else { once('hold', () => { w.emit('regHold', { e }); F((fx) => fx.shockRing(st.home.x, st.home.z, 9, [3, 2.5, 1.4], 0.9)); }); st.anim('offer', t - 3.9); }
} };

BOSS_LINES.athoth = { intro: 'STAND ON YOUR NAME. IT IS THE ONLY SAFE PLACE.', fall: 'THEN WHO... WILL TELL THEM... WHERE TO STAND?' };
SPEAKERS.athoth = { name: 'THE FIRST SHEPHERD', color: '#ffe2a0' };
export const _athoth = { reg, write, judge, closeRow, openRow, fold, lane, SIZE, WEIGHT, ROW, MAX_ROWS, M };
