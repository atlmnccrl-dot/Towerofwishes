// The Crow-Masked Warden, Keeper of the Old Road: the tutorial's mini boss (game/tutorial.js stages him). He is meant
// to win: a fair, readable fight in three stages that never lets him fall. His body, his flock and his mind are here;
// the mind runs through sim.js (`e.think`). Everything is drawn in code. PROPOSAL: his moves and his titles.
// Each stage has something the player does to him, not only something to avoid:
//   I   shield and sword: thrust, a cut and its return, a wide sweep. The shield cracks, then shatters: he is open.
//       A thrust or a dive that misses buries the sword in the stones: he is open (the rule of the whole fight)
//   II  the wings open: a dive with a shock ring, a flying pass, a fan of feathers that a swing sends back at him
//   III the storm: three dives in a row, a ring of feathers, lightning that walks after the warden: lead it to him
import * as THREE from '../../vendor/three.module.min.js';
import { FALLBACK_LOOKS } from './scenes/cast.js';

const TAU = Math.PI * 2, deg = (d) => (d * Math.PI) / 180;
export const STAGES = [0.7, 0.36, 0.1]; // his health at the end of each stage; at the last one he ends it

// ------------------------------------------------------------------ the body: black mail, a long beak, wings of blades
export const CROW_LOOK = {
  ...FALLBACK_LOOKS.crow, offhand: null, scale: 1.3, blade: 0xdfe8f4, bladeGlow: 0x4a5a78, weapon: 'greatsword',
  colors: { ...FALLBACK_LOOKS.crow.colors, tunic: 0x272b34, shoulder: 0x59626f, cloak: 0x15161c, cloakDark: 0x0d0e13, hood: 0x15161c },
  extra(rig, part, box) {
    const bone = 0xb9ae98, ink = 0x12131a, edge = 0x2c3040, red = 0xff3a28;
    // the mask: a long bone beak, hooked, and two burning eyes over it
    part('head', box(0.17, 0.13, 0.1), bone, 0, 0.1, 0.17);
    const beak = [part('head', box(0.1, 0.1, 0.16), bone, 0, 0.09, 0.28), part('head', box(0.06, 0.07, 0.14), bone, 0, 0.06, 0.4, { rx: 0.35 }), part('head', box(0.03, 0.06, 0.05), 0x7a705e, 0, 0.0, 0.47)]; // broken off in the last clash (e.cracked)
    const eyes = [-1, 1].map((s) => part('head', box(0.05, 0.05, 0.03), red, s * 0.07, 0.16, 0.22, { glow: 3.4 }));
    const stump = [part('head', box(0.07, 0.06, 0.05), 0x7a705e, -0.02, 0.08, 0.23, { rz: 0.5 }), part('head', box(0.02, 0.16, 0.02), ink, 0.06, 0.14, 0.225, { rz: -0.4 })]; for (const m of stump) m.visible = false;
    for (const s of [-1, 0, 1]) part('head', box(0.05, 0.05, 0.2), ink, s * 0.08, 0.3 - Math.abs(s) * 0.03, -0.12, { rx: 0.5 }); // the crest
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) part('chest', box(0.13, 0.05, 0.2), i % 2 ? edge : ink, s * (0.2 + i * 0.05), 0.33 - i * 0.05, -0.02, { rz: -s * (0.3 + i * 0.25) }); // feathered shoulders
    part('chest', box(0.09, 0.11, 0.05), 0xc9a24a, 0, 0.12, 0.15); // the warden's bell he still wears
    // the shield: a church door's worth of iron, a bell struck through on it
    const shield = [part('elL', box(0.07, 0.86, 0.6), 0x39404c, 0.1, -0.14, 0.08), part('elL', box(0.03, 0.72, 0.09), 0x6a7484, 0.145, -0.14, 0.08), part('elL', box(0.03, 0.09, 0.48), 0x6a7484, 0.145, -0.04, 0.08), part('elL', box(0.05, 0.16, 0.16), 0xc9a24a, 0.15, -0.04, 0.08)];
    const cracks = [[-0.3, 0.2, 0.7], [0.02, -0.06, -0.5], [0.16, 0.22, 0.3]].map(([y, z, r]) => part('elL', box(0.02, 0.34, 0.035), 0xffd9a0, 0.18, -0.14 + y, 0.08 + z * 0.8, { rx: r, glow: 2.2 })); for (const m of cracks) m.visible = false;
    // the wings: an arm and seven long feathers a side, hung from the back; onEnt opens and beats them
    const wings = [-1, 1].map((s) => {
      const arm = new THREE.Group(); arm.position.set(s * 0.12, 0.24, -0.17); rig.j.chest.add(arm);
      arm.add(part('chest', box(0.95, 0.09, 0.08), ink, s * 0.48, 0, 0));
      const fs = [];
      for (let i = 0; i < 7; i++) {
        const f = new THREE.Group(); f.position.set(s * (0.16 + i * 0.135), 0, -0.02 - (i % 2) * 0.03); arm.add(f);
        const L = 0.62 + 0.62 * Math.sin((i + 1) / 8 * 2.5); f.add(part('chest', box(0.13, L, 0.035), i % 2 ? ink : edge, 0, -L / 2, 0)); f.add(part('chest', box(0.06, 0.16, 0.03), 0x596174, 0, -L - 0.05, 0));
        fs.push(f);
      }
      return { s, arm, fs };
    });
    let open = 0, t = 0;
    rig.onEnt = (e, dt) => {
      t += dt; const want = e.wing || 0; open += (want - open) * Math.min(1, dt * 7);
      const beat = open * Math.sin(t * (e.leapH > 0.05 ? 17 : 3.2)) * (e.leapH > 0.05 ? 0.55 : 0.1);
      for (const w of wings) {
        w.arm.scale.x = 0.34 + 0.86 * open; w.arm.rotation.set(0, w.s * (0.95 - 0.6 * open), w.s * (-1.05 + 1.45 * open + beat));
        w.fs.forEach((f, i) => { f.rotation.z = w.s * (0.1 + open * (0.05 + i * 0.13)); });
      }
      const sh = (e.phase || 1) < 2 && !e.bare; if (shield[0].visible !== sh) for (const m of shield) m.visible = sh;
      cracks.forEach((m, i) => { m.visible = sh && (e.crack || 0) > i; });
      if (!!e.cracked !== stump[0].visible) { for (const m of stump) m.visible = !!e.cracked; for (const m of beak) m.visible = !e.cracked; eyes[1].visible = !e.cracked; }
    };
  },
};

// ------------------------------------------------------------------ the flock: one instanced mesh, a draw call for all
export class Flock {
  constructor(scene, n = 46) {
    const g = new THREE.BufferGeometry(); // a V of two wings with a body between; the matrix's height makes them beat
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.16, 0, 0, -0.14, 0.52, 0.4, -0.12, 0, 0, 0.16, -0.52, 0.4, -0.12, 0, 0, -0.14, -0.05, 0, 0.3, 0.05, 0, 0.3, 0, 0, -0.3], 3));
    this.scene = scene; this.m = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: 0x05060a, side: THREE.DoubleSide, fog: true }), n); this.m.frustumCulled = false; scene.add(this.m);
    let s = 9; const R = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    this.b = Array.from({ length: n }, () => ({ a: R() * TAU, k: 0.55 + R() * 0.75, h: R(), v: 0.75 + R() * 0.6, p: R() * TAU, sz: 0.7 + R() * 0.7 }));
    this.c = { x: 0, z: -18, r: 7, y: 7, tall: 5, v: 0.7 }; this.to = { ...this.c }; this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.M = new THREE.Matrix4(); this.P = new THREE.Vector3(); this.S = new THREE.Vector3(); this.t = 0; this.rate = 1.4;
  }
  // circle (x, z) at radius r, from height y up to y + tall, v radians a second; rate: how fast they gather there
  go(o, rate = 1.4) { Object.assign(this.to, o); this.rate = rate; }
  update(dt) {
    this.t += dt; const q = Math.min(1, dt * this.rate), c = this.c; for (const k in this.to) c[k] += (this.to[k] - c[k]) * q;
    this.b.forEach((b, i) => {
      b.a += dt * c.v * b.v; const r = c.r * b.k, bob = Math.sin(this.t * 1.7 * b.v + b.p) * 0.5;
      this.P.set(c.x + Math.sin(b.a) * r, c.y + b.h * c.tall + bob, c.z + Math.cos(b.a) * r);
      this.e.set(-bob * 0.2, b.a + Math.PI / 2, -0.35); this.q.setFromEuler(this.e); this.S.set(b.sz, b.sz * Math.sin(this.t * (9 + b.v * 5) + b.p), b.sz);
      this.m.setMatrixAt(i, this.M.compose(this.P, this.q, this.S));
    });
    this.m.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.scene.remove(this.m); this.m.geometry.dispose(); this.m.material.dispose(); }
}

// ------------------------------------------------------------------ the moves
const ring = (r1, dmg, o = {}) => (w, e) => w.addHazard({ shape: 'ring', x: e.x, z: e.z, r0: 0.8, r1, warn: 0.02, life: r1 / 9, dmg, src: e, kb: 5, kind: 'slam', ...o });
export const MOVES = {
  thrust: { name: 'thrust', anim: 'fthrust', dur: 1.45, windup: 0.75, active: 0.9, shape: 'line', range: 3.1, width: 0.9, dmg: 10, kb: 6, lunge: 6, lungeT: [0.6, 0.88], tele: 'line', teleRange: 4.4 },
  twin: { name: 'twin', anim: 'fslash', dur: 1.9, windup: 0.7, active: 0.82, range: 2.7, arc: deg(130), dmg: 9, kb: 3, lunge: 3.4, tele: 'arc', chain: { at: 1.0, windup: 1.35, active: 1.47, lunge: 3.4 } },
  sweep: { name: 'sweep', anim: 'sweep', dur: 1.7, windup: 0.95, active: 1.1, range: 3.3, arc: deg(220), dmg: 13, kb: 9, lunge: 1.6, tele: 'arc', heavy: true },
  dive: { name: 'dive', anim: 'leap', leap: true, dur: 2.0, windup: 0.8, active: 1.25, shape: 'circle', radius: 2.3, dmg: 14, kb: 8, tele: 'circle', heavy: true, onStrike: ring(5.4, 8) },
  dive3: { name: 'dive3', anim: 'leap', leap: true, dur: 1.4, windup: 0.6, active: 1.0, shape: 'circle', radius: 2.2, dmg: 13, kb: 8, tele: 'circle', heavy: true, onStrike: ring(4.4, 7) },
  feathers: { name: 'feathers', anim: 'cast', dur: 1.5, windup: 0.8, active: 0.82, ranged: { kind: 'plume', speed: 8.5, r: 0.26, dmg: 7, life: 1.8, fan: 5, spread: deg(17) }, tele: 'ray', teleRange: 9 },
  halo: { name: 'halo', anim: 'cast', dur: 1.8, windup: 0.95, active: 0.97, ranged: { kind: 'plume', speed: 6, r: 0.26, dmg: 7, life: 2.2, fan: 14, spread: TAU / 14 }, tele: 'none' },
  pass: { name: 'pass', anim: 'charge', dur: 1.7, windup: 0.85, active: 1.25, shape: 'line', range: 2.0, width: 1.5, dmg: 12, kb: 8, lunge: 17, lungeT: [0.85, 1.25], tele: 'line', teleRange: 7.6, heavy: true },
};
const PLAN = [
  ['thrust', 'twin', 'sweep', 'thrust', 'twin', 'sweep'],
  ['feathers', 'dive', 'pass', 'feathers', 'dive', 'twin+dive', 'pass+feathers'],
  ['storm', 'dive3+dive3+dive3', 'halo', 'pass+pass', 'storm', 'feathers+dive3'],
];
const STUCK = { thrust: 1.3, dive: 1.7, dive3: 1.5 }; // a miss with these leaves the sword in the stones, this long
const REST = [1.05, 0.8, 0.65]; // the breath between two moves, by stage: the opening the player learns to use

// ------------------------------------------------------------------ the mind
export class CrowMind {
  constructor(o = {}) { this.o = o; this.i = 0; this.cd = 0.9; this.q = []; this.hold = 0; this.want = 0; this.busy = false; this.dives = 0; }
  // step back and wait (the player is getting up, a stage is turning)
  rest(t, anim = 'idle') { this.hold = t; this.q = []; this.holdAnim = anim; }
  think(w, e, h) {
    const p = w.hero, st = Math.min(3, e.phase || 1); e.hpFloor = Math.ceil(e.maxHp * STAGES[st - 1]);
    if (this.busy) { this.busy = false; this.cd = this.q.length ? 0.12 : REST[st - 1]; const stuck = this.last && !this.landed && STUCK[this.last]; if (!this.q.length && (this.triple || stuck)) { const T = this.triple ? 2.4 : stuck; this.triple = false; w._stagger(e, T); if (this.o.open) this.o.open(this.last); return; } if (this.o.rest && !this.q.length) this.o.rest(e); }
    if (this.hold > 0) { this.hold -= h; if (e.anim !== this.holdAnim) { e.anim = this.holdAnim; e.animT = 0; } if (this.hold <= 0) { e.anim = 'idle'; this.cd = Math.max(this.cd, 0.35); } return; }
    if (!p || p.dead) { e.anim = 'idle'; return; }
    if (e.hp <= e.hpFloor + 0.5) { if (this.o.stage) this.o.stage(e, st); return; }
    const dx = p.x - e.x, dz = p.z - e.z, d = Math.hypot(dx, dz) || 1, a = Math.atan2(dx, dz);
    let df = (a - e.face) % TAU; if (df > Math.PI) df -= TAU; if (df < -Math.PI) df += TAU; e.face += Math.max(-6 * h, Math.min(6 * h, df));
    this.cd -= h;
    if (!this.q.length) this.q = PLAN[st - 1][this.i++ % PLAN[st - 1].length].split('+'), this.want = 0, this.triple = this.q.length === 3;
    let id = this.q[0]; this.want += h;
    if (st > 1 && this.want > 2 && MOVES[id] && !MOVES[id].leap && !MOVES[id].ranged) this.q[0] = id = 'pass'; // he will not chase a runner for long
    const M = MOVES[id], reach = id === 'storm' || M.ranged || M.leap ? 9 : id === 'pass' ? 7 : (M.range || 2) + (M.lunge > 4 ? 1.1 : 0.2);
    if (this.cd <= 0 && d < reach) {
      this.q.shift(); this.busy = true; this.last = id; this.landed = false;
      if (id === 'storm') { this.storm(w, e, p); this.busy = false; this.cd = 1.5; e.anim = 'roar'; e.animT = 0; this.rest(1.3, 'roar'); return; }
      if (M.ranged && d < 4) { e.kbx = -dx / d * 17; e.kbz = -dz / d * 17; w.emit('leapBack', { e }); } // a beat of the wings, away: room to see the feathers come
      e.wing = st > 1 ? 1 : 0.15; w.foeAttack(e, M); if (this.o.move) this.o.move(e, id); return;
    }
    e.wing = st > 1 ? 0.45 : 0.1;
    if (d > 2.3) { e.mx = dx / d; e.mz = dz / d; e.moveSpeed = this.cd > 0.5 ? 1.7 : 3 + st * 0.6; e.anim = 'walk'; } else e.anim = 'idle';
  }
  // every frame of the fight (tutorial.js): a swing sends his feathers back; the lightning takes him if he stands in it
  watch(w, e, dt) {
    const p = w.hero; if (!p || p.dead) return;
    if (p.state === 'attack' || p.state === 'shoot') for (const b of w.projs) {
      if (b.team !== 'foe' || b.src !== e || Math.hypot(b.x - p.x, b.z - p.z) > 2.3) continue;
      const to = Math.atan2(b.x - p.x, b.z - p.z); if (Math.cos(to - p.face) < 0.1) continue;
      const a = Math.atan2(e.x - b.x, e.z - b.z); Object.assign(b, { team: 'hero', src: p, back: true, vx: Math.sin(a) * 19, vz: Math.cos(a) * 19, face: a, life: 1.4, dmg: 16, poise: 34, kb: 1, status: null, hitSet: new Set() }); if (this.o.back) this.o.back(b);
    }
    for (const z of w.hazards) if (z.kind === 'lightning' && z.started && !z.seen) { z.seen = true; if (e.state !== 'stagger' && !(e.leapH > 0.5) && Math.hypot(z.x - e.x, z.z - e.z) < z.r + e.r) { w._damage(p, e, 45, { special: true, heavy: true }); w._stagger(e, 2.2); this.q = []; this.busy = true; this.last = null; this.triple = false; if (this.o.open) this.o.open('storm'); } }
  }
  // lightning walks after the warden: keep moving, and lead it to him
  storm(w, e, p) { for (let i = 0; i < 6; i++) { const k = i * 0.42; w.addHazard({ shape: 'circle', x: p.x + (i % 2 ? (w.rand() - 0.5) * 4.4 : 0) + p.vx * k * 0.4, z: p.z + (i % 2 ? (w.rand() - 0.5) * 4.4 : 0) + p.vz * k * 0.4, r: 1.35, warn: 0.85 + k, life: 0.14, dmg: 11, src: e, kb: 4, kind: 'lightning' }); } }
}

// put him in the world: a foe that thinks with CrowMind and wears a boss's plate
export function spawnCrow(w, x, z, o = {}) {
  const c = w.spawnFoe('warden', x, z, { rise: false, passive: true, face: 0 });
  c.def = { ...c.def, look: CROW_LOOK, name: 'The Crow-Masked Warden', title: 'Keeper of the Old Road', shield: false, scale: 1.3, drop: 0 };
  c.boss = true; c.armor = true; c.ticks = STAGES.slice(0, 2); c.maxHp = c.hp = o.hp || 900; c.poise = c.maxPoise = 190; c.r = 0.55; c.mass = 6; c.phase = 1; c.crack = 0; c.wing = 0; c.mind = new CrowMind(o); c.think = null; c.dmgMul = o.dmg || 1;
  return c;
}
