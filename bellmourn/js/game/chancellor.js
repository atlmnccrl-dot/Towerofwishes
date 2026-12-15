// The Gilded Chancellor (docs/lore/CHARACTERS.md): the Sinner of Greed, who sold years of life. An alternate
// boss of Crown Heights (the Gilded Frost) and a returning boss in Act I's pool. Self-registering
// (js/game/content.js imports it): the boss into BOSSES2 / BOSS_AI2, its lines into BOSS_LINES. Pure logic, no
// DOM: the body is the humanoid rig with extra parts (look.extra runs only in the browser).
//
// He fights in two parts. First as a clerk with a gilded cane: a cut of the cane, a volley of coins thrown
// in a fan (each lands where it is marked), the ledger's chain whipped forward in a line, and two of the
// Regent's Pale Knights called as debt-collectors. At half health he pays for power with his own bought
// years ("EVERYTHING HAS A PRICE. EVEN THIS."): he loses a little health on the spot, moves faster, gold
// rains round you now and then, and the audit rolls out from him in rings with a gap to step through. Every
// blow is marked first and can be dashed through or walked out of.
//
// Names, titles, lines and every comment describing what these things are: PROPOSAL.
import { BOSSES2, BOSS_AI2, free, countOf, quick } from './bosses2.js';
import { strike, summon } from './ai.js';
import { beat, nearPt, gapRings, form } from './bosses4.js';
import { BOSS_LINES } from './scenes/lines.js';

const deg = (d) => (d * Math.PI) / 180;
const S = Math.sin, C = Math.cos;
const angTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
function inside(w, x, z, m = 1.0) { const [x0, z0, x1, z1] = w.bounds; return { x: Math.max(x0 + m, Math.min(x1 - m, x)), z: Math.max(z0 + m, Math.min(z1 - m, z)) }; }
const circle = (w, e, x, z, r, o) => w.addHazard({ shape: 'circle', x, z, r, warn: o.warn ?? 0.6, life: o.life ?? 0.3, dmg: (o.dmg ?? 12) * e.dmgMul, src: e, kind: o.kind || 'gold', kb: o.kb ?? 5 });
// a coin thrown in an arc: it flies, the spot it lands on is marked the whole way
function coin(w, e, tx, tz, o) {
  const a = Math.atan2(tx - e.x, tz - e.z); const sx = e.x + S(a) * (e.r + 0.3), sz = e.z + C(a) * (e.r + 0.3);
  w.projs.push({ id: w.nextId++, kind: 'bell', team: 'foe', x: sx, z: sz, y: 2.0, vx: (tx - sx) / o.arc, vz: (tz - sz) / o.arc, r: 0.3, dmg: 0, life: o.arc, lob: o.arc, lobT: 0, tx, tz, face: a });
  return circle(w, e, tx, tz, o.splash, { warn: o.arc, life: 0.25, dmg: o.dmg, kb: 5 });
}

const K = 1.85; // his blows, against the tier (Crown Heights, tier 6)
const ADD_TIER = 6;
export const CHANCELLOR = 'chancellor';
// his look: ceremonial gold on a starved body, a coat of stitched contracts, a ledger chained to his wrist
const extra = (rig, part, box) => {
  const gold = 0xe0b040, paper = 0xd8ccb0, ink = 0x2a2018, chain = 0xb89a50;
  part('head', box(0.34, 0.07, 0.34), gold, 0, 0.3, -0.02, { glow: 0.6 }); // a gilt skullcap
  for (let i = 0; i < 4; i++) part('head', box(0.05, 0.09, 0.05), gold, -0.12 + i * 0.08, 0.37, 0.12, { glow: 0.8 }); // its points
  for (let i = 0; i < 5; i++) part('chest', box(0.1, 0.16, 0.02), i % 2 ? paper : 0xc8b890, -0.2 + i * 0.1, -0.06 - (i % 2) * 0.05, 0.16); // contracts sewn to his coat
  part('chest', box(0.5, 0.04, 0.04), chain, 0, 0.12, 0.17, { glow: 0.4 }); part('chest', box(0.08, 0.08, 0.03), gold, 0, 0.06, 0.19, { glow: 1.2 }); // the chain of office, the Golden Hand on it
  part('haL', box(0.22, 0.28, 0.08), ink, 0, -0.18, 0.04); part('haL', box(0.18, 0.24, 0.02), paper, 0, -0.18, 0.09); // the ledger
  part('haL', box(0.03, 0.2, 0.03), chain, 0, 0.02, 0.0);
};
const BOSSES_X = {
  chancellor: {
    name: 'The Gilded Chancellor', title: 'The Collector of Years', hp: 6600, poise: 999, speed: 2.9, r: 0.65, mass: 7, scale: 1.6, boss: true,
    look: { weapon: 'staff', orb: 0xf0c850, eyes: 0xf0d070, crown: 0xe0b040, crownGlow: true, cloak: true, cloakLen: [0.44, 0.46, 0.44], cloakGlow: 0x2a1c04, skirt: 0x3a2a10, extra,
      colors: { skin: 0xc8bca8, hair: 0x8a8070, tunic: 0x3a2a12, pants: 0x241a0c, boots: 0x140e06, glove: 0xd8b860, shoulder: 0xc09a40, belt: 0xe0b040, trim: 0xe0b040, cloak: 0x4a3414, cloakDark: 0x2a1c0a } },
  },
};
// a fan of coins across you: the middle one on you, the rest to either side and a little behind
function coins(w, e, n) {
  const h = w.hero; const a = angTo(e, h); const px = C(a), pz = -S(a); const half = (n - 1) / 2;
  for (let i = 0; i < n; i++) { const k = i - half; const q = inside(w, h.x + px * k * 1.9 + S(a) * Math.abs(k) * 0.6, h.z + pz * k * 1.9 + C(a) * Math.abs(k) * 0.6, 1.1); coin(w, e, q.x, q.z, { arc: 0.9 + Math.abs(k) * 0.14, splash: 1.05, dmg: 15 * K }); }
  w.emit('fire', { e, kind: 'bell' });
}
const chancellor = {
  phases: [0.5], keep: 3.0, turn: 3.6,
  moves(p) {
    const paid = p >= 2; const q = paid ? 0.85 : 1;
    const m = [
      { id: 'cane', w: 3, max: 3.0, a: quick(strike({ name: 'cane', anim: 'fslash', range: 3.0, arc: deg(140), windup: 0.6, active: 0.72, dur: 1.7, dmg: 17 * K, lunge: 2.6 }), q) },
      { id: 'coins', w: 2, min: 2.5, cd: 4.5, a: { name: 'coins', anim: 'cast', dur: 1.4, windup: 0.6, active: 0.62, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => coins(w, e, paid ? 7 : 5) } },
      { id: 'ledger', w: 1.6, min: 3, max: 9, cd: 5, a: quick({ name: 'ledger', anim: 'fthrust', shape: 'line', range: 2.2, width: 1.3, windup: 0.75, active: 1.05, dur: 1.6, dmg: 20 * K, kb: 8, lunge: 10, lungeT: [0.75, 1.0], tele: 'line', teleRange: 7, turn: 4, heavy: true }, q) },
      { id: 'collect', w: 0.9, cd: 16, run: (w, e) => { if (countOf(w, 'knight') < 2) summon(w, e, 'knight', paid ? 2 : 1, ADD_TIER, 4.5); e.ai.cd = 0.8; } },
    ];
    if (!paid) return m;
    m.push({ id: 'audit', w: 1.5, cd: 6.5, a: { name: 'audit', anim: 'roar', dur: 1.6, windup: 0.6, active: 0.62, tele: 'none', dmg: 0, heavy: true, onStrike: (w, e) => gapRings(w, e, e.x, e.z, { n: 2, r0: 2.4, step: 2.2, warn: 0.7, gapT: 0.45, dmg: 14 * K, kind: 'gold' }) } });
    return m;
  },
  // paid: gold rains round you now and then (three marked spots near you)
  tick(w, e) {
    if (e.mini || e.dead || e.hidden || w.interlude || !e.ai.paid) return; const h = w.hero; if (!h) return;
    if (beat(w, e, 'rain', 3.6)) for (let i = 0; i < 3; i++) { const p = i === 0 ? inside(w, h.x, h.z, 1) : nearPt(w, h.x, h.z, 1.8, 4.2, 0.5); if (p) circle(w, e, p.x, p.z, 1.15, { warn: 1.0, life: 0.3, dmg: 13 * K, kb: 4 }); }
  },
  onPhase(w, e, p) {
    if (p !== 2) return;
    // the price: he spends his own bought years (a little health, on the spot) to move faster and hit harder
    form(w, e, 2); e.ai.paid = w.t; e.speed *= 1.12;
    if (!e.mini) e.hp = Math.max(1, e.hp - Math.round(e.maxHp * 0.04));
    w.emit('bark', { e, text: 'EVERYTHING HAS A PRICE. EVEN THIS.' }); w.emit('shake', { amt: 0.7 });
    if (countOf(w, 'knight') < 2) summon(w, e, 'knight', 1, ADD_TIER, 4.5);
  },
};
const LINES_X = { chancellor: { intro: 'EVERYTHING HAS A PRICE, WARDEN. LET US DISCUSS YOURS.', fall: 'I CAN PAY... I CAN STILL PAY...' } };

// ------------------------------------------------------------------ registration
Object.assign(BOSSES2, BOSSES_X); Object.assign(BOSS_AI2, { chancellor });
for (const k in LINES_X) if (!BOSS_LINES[k]) BOSS_LINES[k] = LINES_X[k];
export { BOSSES_X };
