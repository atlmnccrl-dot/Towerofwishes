// The Gilded Vault (an expedition from the title once the Pale Regent has fallen; act 8 in run.js): the
// Chancellor's treasury under Crown Heights and its keepers. Self-registering (js/game/content.js imports it):
// units into UNITS / UNIT_AI / HOME / BESTIARY_TEXT. Pure logic, no DOM: the bodies are the humanoid rig with
// extra parts (look.extra runs only in the browser). The boss is the Gilded Chancellor (chancellor.js).
//
// The Debt-Collector walks up with a lantern and a weighted chain: it swings the chain round up close, and from
// further off throws it straight at you down a marked line. The Tally Clerk keeps its distance and settles
// accounts: three coins thrown at marked spots, and now and then a lien, a gold circle under you that closes
// a moment later. Every blow is marked first.
//
// Names, texts and every comment describing what these things are: PROPOSAL.
import { UNITS, UNIT_AI, UNIT_ATTACKS } from './units.js';
import { HOME, BESTIARY_TEXT, hookWorld } from './units2.js';

const deg = (d) => (d * Math.PI) / 180;
const TAU = Math.PI * 2;
const S = Math.sin, C = Math.cos;
const wrap = (a) => { a %= TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; return a; };
const angDiff = (a, b) => wrap(b - a);
const turn = (a, b, max) => wrap(a + Math.max(-max, Math.min(max, angDiff(a, b))));
const dist = (a, b) => Math.hypot(b.x - a.x, b.z - a.z);
const angTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);

// ------------------------------------------------------------------ helpers (as in carillon.js)
function steer(w, e, ang) {
  for (const off of [0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9]) { const a = ang + off * (e.ai.strafeDir || 1); if (!w._blocked(e.x + S(a) * 0.9, e.z + C(a) * 0.9, e.r * 0.9)) return a; }
  return ang;
}
function inside(w, x, z, m = 1.0) { const [x0, z0, x1, z1] = w.bounds; return { x: Math.max(x0 + m, Math.min(x1 - m, x)), z: Math.max(z0 + m, Math.min(z1 - m, z)) }; }
const circle = (w, e, x, z, r, o) => w.addHazard({ shape: 'circle', x, z, r, warn: o.warn ?? 0.6, life: o.life ?? 0.3, dmg: (o.dmg ?? 12) * e.dmgMul, src: e, kind: o.kind || 'gold', kb: o.kb ?? 5 });
function lob(w, e, tx, tz, o) {
  const a = Math.atan2(tx - e.x, tz - e.z); const sx = e.x + S(a) * (e.r + 0.3), sz = e.z + C(a) * (e.r + 0.3);
  w.projs.push({ id: w.nextId++, kind: 'halo', team: 'foe', x: sx, z: sz, y: 1.6, vx: (tx - sx) / o.arc, vz: (tz - sz) / o.arc, r: 0.24, dmg: 0, life: o.arc, lob: o.arc, lobT: 0, tx, tz, face: a, hitSet: new Set(), src: e });
  return circle(w, e, tx, tz, o.splash, { warn: o.arc, life: 0.25, dmg: o.dmg, kb: o.kb ?? 4 });
}
const move = (w, e, ang, sp) => { const a = steer(w, e, ang); e.mx = S(a); e.mz = C(a); e.moveSpeed = sp; e.anim = sp > e.speed * 0.6 ? 'run' : 'walk'; return a; };
const attack = (w, e, atk) => { w.foeAttack(e, atk); w.attackers++; };
const meleeToken = (w) => w.attackers < w.tokensMax;
const rangedToken = (w) => w.attackers < w.tokensMax + 1;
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

// ------------------------------------------------------------------ the keepers' moves
const A = {
  vswing: { name: 'vswing', anim: 'sweep', dur: 1.25, windup: 0.58, active: 0.74, range: 2.8, arc: deg(220), dmg: 15, kb: 5, lunge: 1.2, tele: 'arc', heavy: true },
  vchain: { name: 'vchain', anim: 'fthrust', dur: 1.3, windup: 0.7, active: 0.84, shape: 'line', range: 5.6, width: 0.9, dmg: 16, kb: 6, lunge: 0.4, tele: 'line', teleRange: 5.6, heavy: true },
  tcoins: { name: 'tcoins', anim: 'cast', dur: 1.3, windup: 0.55, active: 0.58, tele: 'none', dmg: 0 },
  tlien: { name: 'tlien', anim: 'cast', dur: 1.4, windup: 0.6, active: 0.62, tele: 'none', dmg: 0 },
};
A.tcoins.onStrike = (w, e) => { // three coins: one on you, one either side a little behind
  const h = w.hero; if (!h) return; const a = angTo(e, h); const px = C(a), pz = -S(a);
  for (let i = -1; i <= 1; i++) { const q = inside(w, h.x + px * i * 1.8 + S(a) * Math.abs(i) * 0.8, h.z + pz * i * 1.8 + C(a) * Math.abs(i) * 0.8, 1.0); lob(w, e, q.x, q.z, { arc: 0.85 + Math.abs(i) * 0.15, splash: 0.95, dmg: 12 }); }
  w.emit('fire', { e, kind: 'bell' });
};
A.tlien.onStrike = (w, e) => { // a lien: a wide gold circle under you that closes after a breath
  const h = w.hero; if (!h) return; const c = inside(w, h.x, h.z, 1.4);
  circle(w, e, c.x, c.z, 1.9, { warn: 1.25, life: 0.3, dmg: 16, kb: 5 });
};

// ------------------------------------------------------------------ looks: extra parts on the humanoid rig
const looks = {
  collector: (rig, part, box) => { // a debt-collector of the Chancery: a tall hat, a lantern at the belt, a gilt badge
    const black = 0x1a1612, gilt = 0xd8a840;
    part('head', box(0.32, 0.05, 0.32), black, 0, 0.22, 0); part('head', box(0.22, 0.24, 0.22), black, 0, 0.36, 0); part('head', box(0.23, 0.04, 0.23), gilt, 0, 0.26, 0);
    part('chest', box(0.08, 0.1, 0.03), gilt, -0.12, 0.12, 0.16, { glow: 1.2 });
    part('chest', box(0.12, 0.16, 0.12), 0x3a2a14, 0.24, -0.3, 0.06); part('chest', box(0.08, 0.1, 0.08), 0xffd070, 0.24, -0.3, 0.06, { glow: 2.4 });
  },
  tallyclerk: (rig, part, box) => { // a clerk of the tally: spectacles lit gold, quills behind the ear, an abacus on the chest
    const ink = 0x221c16, gilt = 0xe0b850;
    part('head', box(0.22, 0.04, 0.03), gilt, 0, 0.08, 0.14, { glow: 2.2 }); part('head', box(0.02, 0.2, 0.02), 0xe8e0d0, 0.15, 0.2, -0.02);
    part('chest', box(0.34, 0.24, 0.04), ink, 0, 0.0, 0.16); for (let r = 0; r < 3; r++) for (let i = 0; i < 4; i++) part('chest', box(0.04, 0.04, 0.03), gilt, -0.1 + i * 0.065 + (r % 2) * 0.03, 0.07 - r * 0.07, 0.19);
  },
};

// ------------------------------------------------------------------ stats and looks
const UNITS_V = {
  collector: {
    name: 'Debt-Collector', hp: 170, poise: 60, flinch: 0.6, speed: 3.0, r: 0.45, mass: 1.8, aggro: 14, keep: 2.4, drop: 16, home: 9.5,
    attacks: [{ a: A.vswing, w: 1, min: 0, max: 2.8 }],
    look: { weapon: 'flail', blade: 0xb89a50, bladeGlow: 0x2a1c04, eyes: 0xf0c860, extra: looks.collector, bulk: 1.15, scale: 1.05,
      colors: { skin: 0xb8a890, tunic: 0x2a2018, pants: 0x1a140e, boots: 0x100c08, shoulder: 0x3a2c18, glove: 0x2a2018, belt: 0xd8a840 } },
  },
  tallyclerk: {
    name: 'Tally Clerk', hp: 100, poise: 30, flinch: 1, speed: 2.8, r: 0.4, mass: 0.9, aggro: 15, keep: 6.5, ranged: true, drop: 14, home: 9.5,
    attacks: [{ a: A.tcoins, w: 1, min: 2, max: 10 }],
    look: { weapon: 'none', eyes: 0xf0d070, skirt: 0x2a2018, extra: looks.tallyclerk,
      colors: { skin: 0xc8b8a0, hair: 0x6a6050, tunic: 0x2a2018, pants: 0x1a140e, boots: 0x100c08, shoulder: 0x3a2c18, glove: 0xc8b8a0, belt: 0xe0b850 } },
  },
};
const BESTIARY_V = {
  collector: 'IT SWINGS THE CHAIN ROUND UP CLOSE, AND THROWS IT DOWN A LINE FROM FURTHER OFF.',
  tallyclerk: 'THREE COINS AT A TIME. WHEN THE GOLD CIRCLE CLOSES UNDER YOU, LEAVE IT.',
};

const AI_V = {
  // Walks you down; swings the chain round up close; from a few paces throws it straight at you down a line.
  collector: unit((w, e, h, hero, d, ang) => {
    const ai = e.ai; strafeFlip(w, e, h); e.face = turn(e.face, ang, 5 * h);
    if (ai.cd <= 0 && facing(e, ang, 0.45) && meleeToken(w)) {
      if (d < 2.5) { attack(w, e, A.vswing); return; }
      if (d >= 3 && d <= 5.4 && (ai.chainAt ?? 0) <= w.t) { attack(w, e, A.vchain); ai.chainAt = w.t + 4.2 * haste(e); return; }
    }
    if (d > 2.3) move(w, e, ang, e.speed * (d > 5 ? 1 : 0.7)); else move(w, e, ang + Math.PI / 2 * (ai.strafeDir || 1), e.speed * 0.3);
  }),
  // Keeps its distance: three coins at marked spots, and a lien under you now and then; backs off if you close.
  tallyclerk: unit((w, e, h, hero, d, ang) => {
    const ai = e.ai; strafeFlip(w, e, h); e.face = turn(e.face, ang, 5 * h);
    if (ai.cd <= 0 && ai.sees && rangedToken(w) && facing(e, ang, 0.6) && d >= 2 && d <= 10) {
      if ((ai.lienAt ?? w.t + 3) <= w.t && !busy(w, 'tallyclerk', e)) { attack(w, e, A.tlien); ai.lienAt = w.t + 6.5 * haste(e); return; }
      ai.lienAt ??= w.t + 3; attack(w, e, A.tcoins); ai.cd = 1.3; return;
    }
    if (d < 4.5) move(w, e, ang + Math.PI + 0.5 * (ai.strafeDir || 1), e.speed);
    else if (d > 8.5) move(w, e, ang, e.speed);
    else move(w, e, ang + Math.PI / 2 * (ai.strafeDir || 1), e.speed * 0.45);
  }),
};

// ------------------------------------------------------------------ registration
Object.assign(UNITS, UNITS_V); Object.assign(UNIT_AI, AI_V); Object.assign(UNIT_ATTACKS, A);
for (const k in UNITS_V) HOME[k] = UNITS_V[k].home;
Object.assign(BESTIARY_TEXT, BESTIARY_V);
export const VAULT_FOES = Object.keys(UNITS_V);
