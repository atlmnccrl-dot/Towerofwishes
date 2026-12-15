// The Drowned Carillon (an expedition from the title, act 7 in run.js): the foes of the flooded bell tower and
// its keeper. Self-registering (js/game/content.js imports it): units into UNITS / UNIT_AI / HOME / BESTIARY_TEXT,
// the boss into BOSSES2 / BOSS_AI2, its lines into BOSS_LINES. Pure logic, no DOM: every body is the humanoid
// rig with extra parts (look.extra runs only in the browser).
//
// The ringers who drowned at their ropes when the sea came up the tower:
//  - a Drowned Ringer swings a bell on its rope in a wide arc, and slams it down so a ring rolls out;
//  - a Tide Cantor sings the water up: lanes of tide sweep across the floor one after another, and an
//    undertow opens under you and pulls;
//  - a Bell-Diver sinks under the water in its bronze helm and comes up under you (the spot is marked).
// The Carillonneur plays the drowned carillon in two parts. First, at his clavier: chords of bells dropped in
// rows, a peal of rings with a gap in each, the baton up close. At half health the tide comes in: he leaps
// into the flood, the water rises round the edge of the floor and keeps rising, the ringers climb out of it,
// and he plays the full peal, faster: cascades of lanes, the undertow, a toll that rolls the whole floor.
// Every blow is marked first and can be dashed through or walked out of.
//
// Names, titles, lines, the bestiary text and every comment describing what these things are: PROPOSAL.
import { UNITS, UNIT_AI, UNIT_ATTACKS } from './units.js';
import { HOME, BESTIARY_TEXT, hookWorld } from './units2.js';
import { BOSSES2, BOSS_AI2, free, countOf, quick } from './bosses2.js';
import { strike, summon } from './ai.js';
import { beat, nearPt, pool, gapRings, sweepLanes, form, onFloor } from './bosses4.js';
import { BOSS_LINES } from './scenes/lines.js';

const deg = (d) => (d * Math.PI) / 180;
const TAU = Math.PI * 2;
const S = Math.sin, C = Math.cos;
const wrap = (a) => { a %= TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; return a; };
const angDiff = (a, b) => wrap(b - a);
const turn = (a, b, max) => wrap(a + Math.max(-max, Math.min(max, angDiff(a, b))));
const dist = (a, b) => Math.hypot(b.x - a.x, b.z - a.z);
const angTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);

// ------------------------------------------------------------------ helpers (as in units5.js)
function steer(w, e, ang) {
  for (const off of [0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9]) { const a = ang + off * (e.ai.strafeDir || 1); if (!w._blocked(e.x + S(a) * 0.9, e.z + C(a) * 0.9, e.r * 0.9)) return a; }
  return ang;
}
function inside(w, x, z, m = 1.0) { const [x0, z0, x1, z1] = w.bounds; return { x: Math.max(x0 + m, Math.min(x1 - m, x)), z: Math.max(z0 + m, Math.min(z1 - m, z)) }; }
const circle = (w, e, x, z, r, o) => w.addHazard({ shape: 'circle', x, z, r, warn: o.warn ?? 0.6, life: o.life ?? 0.3, dmg: (o.dmg ?? 12) * e.dmgMul, src: e, kind: o.kind || 'slam', kb: o.kb ?? 5, status: o.status });
const ringOut = (w, e, x, z, r0, r1, o) => w.addHazard({ shape: 'ring', x, z, r0, r1, warn: o.warn ?? 0, life: o.life ?? 0.9, dmg: (o.dmg ?? 12) * e.dmgMul, src: e, kind: o.kind || 'toll', kb: o.kb ?? 5 });
const laneAt = (w, e, x, z, face, o) => w.addHazard({ shape: 'line', x, z, face, len: o.len, width: o.width ?? 1, warn: o.warn ?? 0.6, life: o.life ?? 0.3, dmg: (o.dmg ?? 12) * e.dmgMul, src: e, kind: o.kind || 'tide', kb: o.kb ?? 5 });
function lob(w, e, tx, tz, o) {
  const a = Math.atan2(tx - e.x, tz - e.z); const sx = e.x + S(a) * (e.r + 0.3), sz = e.z + C(a) * (e.r + 0.3);
  w.projs.push({ id: w.nextId++, kind: o.kind || 'bell', team: 'foe', x: sx, z: sz, y: o.y ?? 2.0, vx: (tx - sx) / o.arc, vz: (tz - sz) / o.arc, r: o.size ?? 0.4, dmg: 0, life: o.arc, lob: o.arc, lobT: 0, tx, tz, face: a, hitSet: new Set(), src: e });
  return circle(w, e, tx, tz, o.splash, { warn: o.arc, life: 0.25, dmg: o.dmg, kind: o.hazard || 'toll', kb: o.kb ?? 5 });
}
const move = (w, e, ang, sp) => { const a = steer(w, e, ang); e.mx = S(a); e.mz = C(a); e.moveSpeed = sp; e.anim = sp > e.speed * 0.6 ? 'run' : 'walk'; return a; };
const stand = (e, anim = 'idle') => { e.mx = 0; e.mz = 0; e.moveSpeed = 0; e.anim = anim; };
const attack = (w, e, atk) => { w.foeAttack(e, atk); w.attackers++; };
const meleeToken = (w) => w.attackers < w.tokensMax;
const rangedToken = (w) => w.attackers < w.tokensMax + 1;
const facing = (e, ang, tol = 0.5) => Math.abs(angDiff(e.face, ang)) < tol;
const haste = (e) => (e.elite === 'hasted' ? 0.6 : 1);
const busy = (w, type, e) => w.ents.some((f) => f !== e && f.type === type && !f.dead && (f.state === 'windup' || f.state === 'attack' || f.hidden));
function strafeFlip(w, e, h) { const ai = e.ai; ai.flip = (ai.flip ?? 1.5 + w.rand() * 2) - h; if (ai.flip <= 0) { ai.flip = 1.5 + w.rand() * 2.5; ai.strafeDir = -(ai.strafeDir || 1); } }
function spotNear(w, x, z, rad) {
  if (free(w, x, z, rad)) return { x, z };
  for (const rr of [0.8, 1.6]) for (let k = 0; k < 8; k++) { const a = k / 8 * TAU; if (free(w, x + S(a) * rr, z + C(a) * rr, rad)) return { x: x + S(a) * rr, z: z + C(a) * rr }; }
  return null;
}
function lost(w, e, h, hero, d) {
  e.ai.seeT = (e.ai.seeT || 0) - h; if (e.ai.seeT <= 0) { e.ai.seeT = 0.3; e.ai.sees = w.sees(e, hero); }
  e.ai.lost = (d > e.def.aggro * 1.7 || (!e.ai.sees && d > 6)) ? (e.ai.lost || 0) + h : 0;
  if (e.ai.lost > 4 && !e.ai.locked) { e.ai.aggro = false; e.ai.lost = 0; w.emit('calm', { e }); e.anim = 'idle'; if (e.hidden) { e.hidden = false; e.iframes = 0; e.ai.sunk = null; } return true; }
  return false;
}
const unit = (fn) => (w, e, h) => {
  hookWorld(w); const hero = w.hero;
  if (!hero || hero.dead || !e.ai.aggro) { if (e.hidden) { e.hidden = false; e.iframes = 0; e.ai.sunk = null; } return false; }
  const d = dist(e, hero);
  if (!e.hidden && lost(w, e, h, hero, d)) return true;
  e.ai.cd -= h; fn(w, e, h, hero, d, angTo(e, hero)); return true;
};

// ------------------------------------------------------------------ the ringers' moves
const A = {
  rswing: { name: 'rswing', anim: 'sweep', dur: 1.3, windup: 0.62, active: 0.78, range: 2.7, arc: deg(200), dmg: 15, kb: 6, lunge: 1.4, tele: 'arc', heavy: true },
  rslam: { name: 'rslam', anim: 'slam', dur: 1.6, windup: 0.8, active: 0.9, shape: 'circle', offset: 1.6, radius: 1.3, dmg: 17, kb: 6, lunge: 0.6, tele: 'circle', heavy: true },
  ctide: { name: 'ctide', anim: 'cast', dur: 1.4, windup: 0.6, active: 0.62, tele: 'none', dmg: 0 },
  cpull: { name: 'cpull', anim: 'cast', dur: 1.3, windup: 0.6, active: 0.62, tele: 'none', dmg: 0 },
  dhook: { name: 'dhook', anim: 'fthrust', dur: 1.05, windup: 0.5, active: 0.64, shape: 'line', range: 2.2, width: 0.9, dmg: 14, kb: 4, lunge: 6, lungeT: [0.5, 0.66], tele: 'line', teleRange: 4.2 },
  drise: { name: 'drise', anim: 'slam', dur: 0.9, windup: 0.05, active: 0.3, tele: 'none', dmg: 0 },
};
A.rslam.onStrike = (w, e) => { const x = e.x + S(e.face) * 1.6, z = e.z + C(e.face) * 1.6; ringOut(w, e, x, z, 1.2, 5.2, { life: 0.95, dmg: 10, kind: 'toll', kb: 4 }); w.emit('shake', { amt: 0.25 }); };
A.ctide.onStrike = (w, e) => { // three lanes of tide across you, one after another, from the cantor's side
  const h = w.hero; if (!h) return; const a = angTo(e, h); const px = C(a), pz = -S(a);
  for (let i = -1; i <= 1; i++) { const q = i * 2.1; laneAt(w, e, h.x - S(a) * 7 + px * q, h.z - C(a) * 7 + pz * q, a, { len: 14, width: 1.2, warn: 0.85 + (i + 1) * 0.3, life: 0.3, dmg: 12, kind: 'tide', kb: 4 }); }
  w.emit('splash', { e });
};
A.cpull.onStrike = (w, e) => { // an undertow under you: it pulls, then the water closes over the middle
  const h = w.hero; if (!h) return; const c = inside(w, h.x, h.z, 1.4);
  w.addHazard({ shape: 'circle', x: c.x, z: c.z, r: 2.6, warn: 0.6, life: 1.8, dmg: 0, tick: 0.5, src: e, kind: 'tide', pull: 0.6, kb: 0 });
  circle(w, e, c.x, c.z, 1.1, { warn: 2.1, life: 0.3, dmg: 15, kind: 'tide', kb: 6 }); w.emit('splash', { e });
};

// ------------------------------------------------------------------ looks: extra parts on the humanoid rig
const looks = {
  ringer: (rig, part, box) => { // a bell-ringer drowned at the rope: a sodden hood, a rope round the waist, barnacles
    const rope = 0x8a7a5a, wet = 0x1e2e30, barn = 0xb8b8a8;
    part('head', box(0.3, 0.2, 0.3), wet, 0, 0.2, -0.03); part('head', box(0.2, 0.03, 0.03), 0x7ae0d0, 0, 0.12, 0.14, { glow: 2 });
    part('chest', box(0.46, 0.05, 0.3), rope, 0, -0.16, 0); for (let i = 0; i < 3; i++) part('chest', box(0.05, 0.04, 0.05), barn, -0.12 + i * 0.11, 0.18 - i * 0.07, 0.15);
  },
  cantor: (rig, part, box) => { // a cantor of the drowned choir: a tall wet cowl, a tide-green stole, a mouth open on the water's note
    const stole = 0x2e8a7a, cowl = 0x16262a;
    part('head', box(0.32, 0.34, 0.32), cowl, 0, 0.22, -0.04); part('head', box(0.08, 0.1, 0.03), 0x0a1214, 0, 0.06, 0.13); part('head', box(0.04, 0.04, 0.03), 0x9af0e0, 0, 0.06, 0.145, { glow: 3 });
    for (const sx of [-1, 1]) part('chest', box(0.08, 0.6, 0.03), stole, sx * 0.1, -0.06, 0.14, { glow: 0.6 });
  },
  diver: (rig, part, box) => { // a diver in a helm cast from a small bell, one round porthole lit from inside
    const bronze = 0x6a7a4a, verd = 0x4e8a72;
    part('head', box(0.4, 0.42, 0.4), bronze, 0, 0.12, 0); part('head', box(0.46, 0.06, 0.46), verd, 0, -0.08, 0);
    part('head', box(0.16, 0.16, 0.03), 0xc8f0e0, 0, 0.12, 0.205, { glow: 2.6 }); part('head', box(0.06, 0.12, 0.06), bronze, 0, 0.38, 0);
    part('chest', box(0.5, 0.12, 0.34), verd, 0, 0.2, 0); for (const s of ['L', 'R']) part('ha' + s, box(0.03, 0.2, 0.03), 0x8a8a70, 0, -0.14, 0.04);
  },
  carillonneur: (rig, part, box) => { // the keeper of the carillon: a drowned coat of office, a collar of little bells, a bronze baton
    const bronze = 0xb08a44, verd = 0x4e9a82, coat = 0x1a2a34;
    part('head', box(0.26, 0.05, 0.03), 0x9af0e0, 0, 0.12, 0.13, { glow: 2.4 });
    part('head', box(0.36, 0.12, 0.36), coat, 0, 0.3, -0.02); part('head', box(0.14, 0.18, 0.14), coat, 0, 0.42, -0.02);
    for (let i = 0; i < 7; i++) { const a = -1.2 + i * 0.4; part('chest', box(0.07, 0.08, 0.07), i % 2 ? verd : bronze, S(a) * 0.24, 0.26, C(a) * 0.16); }
    part('chest', box(0.5, 0.56, 0.06), coat, 0, -0.05, -0.18); for (const s of ['L', 'R']) part('sh' + s, box(0.28, 0.1, 0.3), verd, 0, 0.06, 0);
    part('chest', box(0.03, 0.4, 0.03), bronze, 0, 0.02, 0.135, { glow: 0.8 });
  },
};

// ------------------------------------------------------------------ stats and looks
const UNITS_C = {
  ringer: {
    name: 'Drowned Ringer', hp: 150, poise: 60, flinch: 0.6, speed: 2.9, r: 0.45, mass: 1.8, aggro: 14, keep: 2.2, drop: 14, home: 9.5,
    attacks: [{ a: A.rswing, w: 1, min: 0, max: 2.7 }],
    look: { weapon: 'bell', blade: 0x6a9a7a, bladeGlow: 0x0a2a24, eyes: 0x7ae0d0, extra: looks.ringer, bulk: 1.15, scale: 1.05,
      colors: { skin: 0x7a9a96, tunic: 0x23383c, pants: 0x1a2a2c, boots: 0x101a1c, shoulder: 0x2e4a4c, glove: 0x6a8a86, belt: 0x8a7a5a } },
  },
  cantor: {
    name: 'Tide Cantor', hp: 96, poise: 30, flinch: 1, speed: 2.7, r: 0.4, mass: 0.9, aggro: 15, keep: 6.5, ranged: true, drop: 12, home: 9.5,
    attacks: [{ a: A.ctide, w: 1, min: 2, max: 10 }],
    look: { weapon: 'none', eyes: 0x9af0e0, noHair: true, skirt: 0x16262a, extra: looks.cantor,
      colors: { skin: 0x8aa8a4, tunic: 0x16262a, pants: 0x101c1e, boots: 0x0c1416, shoulder: 0x1e3436, glove: 0x8aa8a4, belt: 0x2e8a7a } },
  },
  diver: {
    name: 'Bell-Diver', hp: 128, poise: 50, flinch: 0.8, speed: 3.6, r: 0.42, mass: 1.4, aggro: 14, keep: 2.6, drop: 14, home: 10,
    attacks: [{ a: A.dhook, w: 1, min: 0, max: 2.4 }],
    look: { weapon: 'knife', blade: 0xc8d8d0, eyes: null, noHair: true, extra: looks.diver,
      colors: { skin: 0x6a7a4a, tunic: 0x2a3a30, pants: 0x1e2a24, boots: 0x141c18, shoulder: 0x4e8a72, glove: 0x5a6a46, belt: 0x3a3a2a } },
  },
};
const BESTIARY_C = {
  ringer: 'IT DROWNED AT ITS ROPE. IT STILL RINGS.',
  cantor: 'IT SINGS THE TIDE IN. WATCH THE LANES.',
  diver: 'A HELM CAST FROM A BELL. IT COMES UP UNDER YOU.',
};

const AI_C = {
  // Walks in under its bell; swings it wide up close, and from a little further slams it down so a ring rolls out.
  ringer: unit((w, e, h, hero, d, ang) => {
    const ai = e.ai; strafeFlip(w, e, h); e.face = turn(e.face, ang, 5 * h);
    if (ai.cd <= 0 && facing(e, ang, 0.5) && meleeToken(w)) {
      if (d < 2.4) { attack(w, e, A.rswing); return; }
      if (d <= 4.2 && (ai.slamAt ?? 0) <= w.t) { attack(w, e, A.rslam); ai.slamAt = w.t + 4.5 * haste(e); return; }
    }
    if (d > 2.2) move(w, e, ang, e.speed * (d > 5 ? 1 : 0.7)); else move(w, e, ang + Math.PI / 2 * (ai.strafeDir || 1), e.speed * 0.3);
  }),
  // Keeps its distance and sings: the tide in lanes; the undertow under you now and then; it backs off if you close.
  cantor: unit((w, e, h, hero, d, ang) => {
    const ai = e.ai; strafeFlip(w, e, h); e.face = turn(e.face, ang, 5 * h);
    if (ai.cd <= 0 && ai.sees && rangedToken(w) && facing(e, ang, 0.6) && d >= 2 && d <= 10) {
      if ((ai.pullAt ?? w.t + 3) <= w.t && !busy(w, 'cantor', e)) { attack(w, e, A.cpull); ai.pullAt = w.t + 7 * haste(e); return; }
      ai.pullAt ??= w.t + 3; attack(w, e, A.ctide); ai.cd = 1.2; return;
    }
    if (d < 4.5) move(w, e, ang + Math.PI + 0.5 * (ai.strafeDir || 1), e.speed);
    else if (d > 8.5) move(w, e, ang, e.speed);
    else move(w, e, ang + Math.PI / 2 * (ai.strafeDir || 1), e.speed * 0.45);
  }),
  // Sinks under the water and comes up under you (the spot is marked); up close it hooks forward.
  diver: unit((w, e, h, hero, d, ang) => {
    const ai = e.ai; strafeFlip(w, e, h);
    if (ai.sunk) {
      const s = ai.sunk; e.iframes = 0.2;
      if (w.t < s.until) { const a = Math.atan2(s.x - e.x, s.z - e.z); const dd = Math.hypot(s.x - e.x, s.z - e.z); if (dd > 0.2) { e.mx = S(a); e.mz = C(a); e.moveSpeed = Math.min(8, dd / Math.max(0.1, s.until - w.t)); } else stand(e); e.anim = 'run'; return; }
      ai.sunk = null; e.hidden = false; e.iframes = 0; if (free(w, s.x, s.z, e.r)) { e.x = s.x; e.z = s.z; }
      e.face = angTo(e, hero); attack(w, e, A.drise); ai.cd = 1.1; ai.backT = 0.6; w.emit('splash', { e }); return;
    }
    e.face = turn(e.face, ang, 8 * h);
    if (ai.backT > 0) { ai.backT -= h; move(w, e, ang + Math.PI - 0.8 * (ai.strafeDir || 1), e.speed); return; }
    if (ai.cd <= 0 && (ai.sinkAt ?? w.t + 3) <= w.t && d <= 10 && meleeToken(w) && !busy(w, 'diver', e)) {
      const p = spotNear(w, hero.x + (hero.vx || 0) * 0.4, hero.z + (hero.vz || 0) * 0.4, e.r);
      if (p) {
        const warn = 1.2; ai.sunk = { x: p.x, z: p.z, until: w.t + warn }; e.hidden = true; e.iframes = 99; e.tele = null; ai.sinkAt = w.t + 7.5 * haste(e);
        circle(w, e, p.x, p.z, 1.2, { warn, life: 0.25, dmg: 17, kind: 'tide', kb: 6 }); w.emit('vanish', { e }); w.attackers++; return;
      }
    }
    ai.sinkAt ??= w.t + 3;
    if (ai.cd <= 0 && meleeToken(w) && facing(e, ang, 0.45) && d < 3.4) { attack(w, e, A.dhook); ai.backT = 0.4; return; }
    if (d > 2.6) move(w, e, ang, e.speed); else move(w, e, ang + Math.PI / 2 * (ai.strafeDir || 1), e.speed * 0.5);
  }),
};

// ------------------------------------------------------------------ the Carillonneur
const K = 1.75; // his blows, against the tier (between the Abyss and the Marsh)
const ADD_TIER = 10;
export const CARILLON_BOSS = 'carillonneur';
const BOSSES_C = {
  carillonneur: {
    name: 'The Carillonneur', title: 'Who Plays the Drowned Bells', hp: 8200, poise: 999, speed: 2.9, r: 0.8, mass: 9, scale: 1.9, boss: true,
    look: { weapon: 'staff', orb: 0x9af0e0, eyes: 0x9af0e0, hood: true, cloak: true, cloakLen: [0.48, 0.5, 0.48], cloakGlow: 0x06201c, skirt: 0x1a2a34, extra: looks.carillonneur,
      colors: { skin: 0x9ab4b0, tunic: 0x1a2a34, pants: 0x121e26, boots: 0x0c141a, glove: 0x7a948e, shoulder: 0x4e9a82, belt: 0xb08a44, trim: 0xb08a44, cloak: 0x1e3640, cloakDark: 0x12222a } },
  },
};
// a chord: bells dropped in a row across you, the middle one on you; a second row behind it in the flood
function chord(w, e, flood) {
  const h = w.hero; const a = angTo(e, h); const px = C(a), pz = -S(a); const rows = flood ? 2 : 1;
  for (let r = 0; r < rows; r++) for (let i = -2; i <= 2; i++) {
    const q = inside(w, h.x + px * i * 2.2 + S(a) * r * 2.4, h.z + pz * i * 2.2 + C(a) * r * 2.4, 1.2);
    lob(w, e, q.x, q.z, { arc: 0.95 + Math.abs(i) * 0.16 + r * 0.45, splash: 1.15, dmg: 17 * K, hazard: 'toll', kb: 6, size: 0.42 });
  }
  w.emit('fire', { e, kind: 'bell' });
}
const carillonneur = {
  phases: [0.5], keep: 3.2, turn: 3.6,
  moves(p) {
    const flood = p >= 2; const q = flood ? 0.86 : 1;
    const m = [
      { id: 'baton', w: 3, max: 3.2, a: quick(strike({ name: 'baton', anim: 'fslash', range: 3.2, arc: deg(150), windup: 0.6, active: 0.72, dur: 1.8, dmg: 18 * K, lunge: 3 }), q) },
      { id: 'chord', w: 2, min: 2.5, cd: 4.5, a: { name: 'chord', anim: 'cast', dur: 1.4, windup: 0.6, active: 0.62, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => chord(w, e, flood) } },
      { id: 'peal', w: 1.5, cd: 7, a: { name: 'peal', anim: 'roar', dur: 1.6, windup: 0.6, active: 0.62, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => gapRings(w, e, e.x, e.z, { n: flood ? 3 : 2, r0: 2.4, step: 2.2, warn: 0.7, gapT: 0.45, dmg: 15 * K, kind: 'toll' }) } },
      { id: 'clapper', w: 1.6, min: 3, max: 9, cd: 5, a: quick({ name: 'clapper', anim: 'fthrust', shape: 'line', range: 2.2, width: 1.4, windup: 0.75, active: 1.05, dur: 1.6, dmg: 21 * K, kb: 8, lunge: 12, lungeT: [0.75, 1.0], tele: 'line', teleRange: 7, turn: 4, heavy: true }, q) },
    ];
    if (!flood) return m;
    m.push({ id: 'cascade', w: 1.6, cd: 6.5, a: { name: 'cascade', anim: 'sweep', dur: 1.5, windup: 0.6, active: 0.62, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => sweepLanes(w, e, { n: 2, gap: 2.7, width: 1.4, warn: 0.85, step: 0.28, dmg: 15 * K, kind: 'tide' }) } });
    m.push({ id: 'undertow', w: 1.2, cd: 8, a: { name: 'undertow', anim: 'cast', dur: 1.4, windup: 0.6, active: 0.62, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => {
      const c = inside(w, w.hero.x, w.hero.z, 1.6); pool(w, e, c.x, c.z, 3.2, { warn: 0.6, life: 2.2, dmg: 0, tick: 9, kind: 'tide', pull: 0.7 }); circle(w, e, c.x, c.z, 1.3, { warn: 2.5, life: 0.3, dmg: 22 * K, kind: 'tide', kb: 9 }); w.emit('splash', { e });
    } } });
    m.push({ id: 'ringers', w: 0.8, cd: 18, run: (w, e) => { const t = countOf(w, 'ringer') < 2 ? 'ringer' : 'diver'; if (countOf(w, t) < 2) summon(w, e, t, 1, ADD_TIER, 5); e.ai.cd = 0.8; } });
    return m;
  },
  // the flood: the water rises round the edge of the floor and keeps rising (pools that stay, capped), and
  // the great toll rolls over the whole floor now and then
  tick(w, e) {
    if (e.mini || e.dead || e.hidden || w.interlude || !e.ai.flood) return; const h = w.hero; if (!h) return;
    if (beat(w, e, 'rise', 2.6) && onFloor(w, e, 'water') < 7) {
      const sp = e.ai.spawnAt || { x: e.x, z: e.z }; const R = Math.max(3.5, 9 - (w.t - e.ai.flood) * 0.05);
      const p = nearPt(w, sp.x, sp.z, R, R + 2.5, 0.5); if (p) pool(w, e, p.x, p.z, 1.9, { warn: 1.1, life: 14, dmg: 3 * K, kind: 'water' });
    }
    if (beat(w, e, 'greattoll', 13)) { const sp = e.ai.spawnAt || e; ringOut(w, e, sp.x, sp.z, 0.8, 12, { warn: 1.0, life: 1.6, dmg: 12 * K, kind: 'toll', kb: 5 }); w.emit('toll', { e, k: 1 }); }
  },
  onPhase(w, e, p) {
    if (p !== 2) return;
    // the tide comes in: he leaps back into the flood, two ringers climb out of it, the water starts rising
    form(w, e, 2); e.ai.flood = w.t; e.speed *= 1.12;
    const sp = e.ai.spawnAt || { x: e.x, z: e.z }; ringOut(w, e, sp.x, sp.z, 1, 10, { warn: 0.4, life: 1.2, dmg: 10 * K, kind: 'tide', kb: 6 });
    if (countOf(w, 'ringer') < 2) summon(w, e, 'ringer', 2, ADD_TIER, 5);
    w.emit('splash', { e }); w.emit('shake', { amt: 0.9 });
  },
};

const LINES_C = { carillonneur: { intro: 'THE SEA CAME UP THE TOWER AND I KEPT PLAYING. LISTEN.', fall: 'THE LAST NOTE... IS YOURS.' } };

// ------------------------------------------------------------------ registration
Object.assign(UNITS, UNITS_C); Object.assign(UNIT_AI, AI_C); Object.assign(UNIT_ATTACKS, A);
for (const k in UNITS_C) HOME[k] = UNITS_C[k].home;
Object.assign(BESTIARY_TEXT, BESTIARY_C);
Object.assign(BOSSES2, BOSSES_C); Object.assign(BOSS_AI2, { carillonneur });
for (const k in LINES_C) if (!BOSS_LINES[k]) BOSS_LINES[k] = LINES_C[k];
export { UNITS_C, AI_C, BOSSES_C };
