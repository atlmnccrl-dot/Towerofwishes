// The Sunken Streets of Veyr (the Drowned Carillon's second road; act 7 in run.js): a deep creature that came
// up into the drowned city. Self-registering (js/game/content.js imports it): units into UNITS / UNIT_AI / HOME /
// BESTIARY_TEXT. Pure logic, no DOM: the body is the humanoid rig with extra parts (look.extra runs in the browser).
//
// The Angler is hunched and slow until it lunges: up close it bites forward down a short marked line, and from
// further off it sets its lure, a light in the water under you that tugs you toward its middle for a moment and
// then snaps shut. Step out of the light before it closes. Every blow is marked first.
//
// Names, texts and every comment describing what these things are: PROPOSAL.
import { UNITS, UNIT_AI, UNIT_ATTACKS } from './units.js';
import { HOME, BESTIARY_TEXT, hookWorld } from './units2.js';

const TAU = Math.PI * 2;
const S = Math.sin, C = Math.cos;
const wrap = (a) => { a %= TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; return a; };
const angDiff = (a, b) => wrap(b - a);
const turn = (a, b, max) => wrap(a + Math.max(-max, Math.min(max, angDiff(a, b))));
const dist = (a, b) => Math.hypot(b.x - a.x, b.z - a.z);
const angTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
function steer(w, e, ang) {
  for (const off of [0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9]) { const a = ang + off * (e.ai.strafeDir || 1); if (!w._blocked(e.x + S(a) * 0.9, e.z + C(a) * 0.9, e.r * 0.9)) return a; }
  return ang;
}
function inside(w, x, z, m = 1.0) { const [x0, z0, x1, z1] = w.bounds; return { x: Math.max(x0 + m, Math.min(x1 - m, x)), z: Math.max(z0 + m, Math.min(z1 - m, z)) }; }
const move = (w, e, ang, sp) => { const a = steer(w, e, ang); e.mx = S(a); e.mz = C(a); e.moveSpeed = sp; e.anim = sp > e.speed * 0.6 ? 'run' : 'walk'; return a; };
const attack = (w, e, atk) => { w.foeAttack(e, atk); w.attackers++; };
const meleeToken = (w) => w.attackers < w.tokensMax;
const facing = (e, ang, tol = 0.5) => Math.abs(angDiff(e.face, ang)) < tol;
const haste = (e) => (e.elite === 'hasted' ? 0.6 : 1);
const busy = (w, type, e) => w.ents.some((f) => f !== e && f.type === type && !f.dead && (f.state === 'windup' || f.state === 'attack'));
function strafeFlip(w, e, h) { const ai = e.ai; ai.flip = (ai.flip ?? 1.5 + w.rand() * 2) - h; if (ai.flip <= 0) { ai.flip = 1.5 + w.rand() * 2.5; ai.strafeDir = -(ai.strafeDir || 1); } }
function lost(w, e, h, hero, d) {
  e.ai.seeT = (e.ai.seeT || 0) - h; if (e.ai.seeT <= 0) { e.ai.seeT = 0.3; e.ai.sees = w.sees(e, hero); }
  e.ai.lost = (d > e.def.aggro * 1.7 || (!e.ai.sees && d > 6)) ? (e.ai.lost || 0) + h : 0;
  if (e.ai.lost > 4 && !e.ai.locked) { e.ai.aggro = false; e.ai.lost = 0; w.emit('calm', { e }); e.anim = 'idle'; return true; }
  return false;
}
const unit = (fn) => (w, e, h) => {
  hookWorld(w); const hero = w.hero;
  if (!hero || hero.dead || !e.ai.aggro) return false;
  const d = dist(e, hero);
  if (lost(w, e, h, hero, d)) return true;
  e.ai.cd -= h; fn(w, e, h, hero, d, angTo(e, hero)); return true;
};

const A = {
  abite: { name: 'abite', anim: 'fthrust', dur: 1.15, windup: 0.62, active: 0.76, shape: 'line', range: 2.6, width: 1.1, dmg: 17, kb: 5, lunge: 5, lungeT: [0.62, 0.76], tele: 'line', teleRange: 4.4, heavy: true },
  alure: { name: 'alure', anim: 'cast', dur: 1.3, windup: 0.6, active: 0.62, tele: 'none', dmg: 0 },
};
A.alure.onStrike = (w, e) => { // the lure: a light under you that tugs toward its middle, then snaps shut
  const h = w.hero; if (!h) return; const c = inside(w, h.x, h.z, 1.4);
  w.addHazard({ shape: 'circle', x: c.x, z: c.z, r: 2.2, warn: 0.5, life: 1.3, dmg: 0, tick: 0.5, src: e, kind: 'deepsong', pull: 0.45, kb: 0 });
  w.addHazard({ shape: 'circle', x: c.x, z: c.z, r: 1.15, warn: 1.6, life: 0.3, dmg: 16 * e.dmgMul, src: e, kind: 'deepsong', kb: 6 });
  w.emit('splash', { e });
};

const looks = {
  angler: (rig, part, box) => { // hunched, a wide jaw of needle teeth, a stalk over the head with a lit bulb on it
    const hide = 0x1a2a30, belly = 0x5a7a74, tooth = 0xd8e0d0;
    part('head', box(0.44, 0.16, 0.4), hide, 0, 0.0, 0.04); part('head', box(0.42, 0.06, 0.36), belly, 0, -0.1, 0.06);
    for (let i = 0; i < 6; i++) part('head', box(0.03, 0.07, 0.03), tooth, -0.15 + i * 0.06, -0.04, 0.23);
    part('head', box(0.03, 0.36, 0.03), hide, 0, 0.3, 0.12); part('head', box(0.03, 0.03, 0.22), hide, 0, 0.48, 0.22);
    part('head', box(0.1, 0.1, 0.1), 0x9af0d0, 0, 0.44, 0.34, { glow: 3.2 });
    for (let i = 0; i < 4; i++) part('chest', box(0.06, 0.14, 0.04), belly, -0.12 + i * 0.08, 0.22, -0.16);
  },
};
const UNITS_V = {
  angler: {
    name: 'Reef Angler', hp: 160, poise: 55, flinch: 0.7, speed: 2.6, r: 0.48, mass: 1.9, aggro: 14, keep: 3.2, drop: 15, home: 10,
    attacks: [{ a: A.abite, w: 1, min: 0, max: 3.2 }],
    look: { weapon: 'none', eyes: 0x9af0d0, noHair: true, extra: looks.angler, bulk: 1.25, scale: 1.08,
      colors: { skin: 0x3a5a5c, tunic: 0x1a2a30, pants: 0x142228, boots: 0x0c161a, shoulder: 0x2a4044, glove: 0x3a5a5c, belt: 0x5a7a74 } },
  },
};
const BESTIARY_V = { angler: 'ITS LIGHT TUGS YOU IN, THEN SNAPS SHUT. STEP OUT OF THE LIGHT. UP CLOSE IT BITES FORWARD.' };

const AI_V = {
  // Hunched and slow; up close it bites forward; from a few paces it sets its lure under you now and then.
  angler: unit((w, e, h, hero, d, ang) => {
    const ai = e.ai; strafeFlip(w, e, h); e.face = turn(e.face, ang, 4 * h);
    if (ai.cd <= 0 && meleeToken(w) && facing(e, ang, 0.5)) {
      if (d <= 3.6) { attack(w, e, A.abite); ai.cd = 0.6; return; }
      if (d <= 9 && (ai.lureAt ?? w.t + 2) <= w.t && !busy(w, 'angler', e)) { attack(w, e, A.alure); ai.lureAt = w.t + 6 * haste(e); return; }
    }
    ai.lureAt ??= w.t + 2;
    if (d > 3) move(w, e, ang, e.speed); else move(w, e, ang + Math.PI / 2 * (ai.strafeDir || 1), e.speed * 0.35);
  }),
};

Object.assign(UNITS, UNITS_V); Object.assign(UNIT_AI, AI_V); Object.assign(UNIT_ATTACKS, A);
for (const k in UNITS_V) HOME[k] = UNITS_V[k].home;
Object.assign(BESTIARY_TEXT, BESTIARY_V);
export const VEYR_FOES = Object.keys(UNITS_V);
