// CONCEPT BODIES for the transition's eight flagships (docs/transition/BOSSES.md). The game does not load this file:
// nothing under js/ imports it. tools/shoot-authorities.js photographs them for review.
// Same building blocks as the game's own beasts (lit boxes on joints, glowing parts), facing +Z.
// PROPOSAL: every look here is original and waits for the creator's review.
import * as THREE from '../vendor/three.module.min.js';
import { Beast } from '../js/actors/beasts2.js';

const TAU = Math.PI * 2, S = Math.sin, C = Math.cos, V = (x, y, z) => new THREE.Vector3(x, y, z);
const UP = V(0, 1, 0), M4 = new THREE.Matrix4();
// a repeatable scatter, so a body is the same every time it is built
const dice = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

class Authority extends Beast {
  constructor(form = 0) { super({ scale: 1, colors: {} }); this.form = form; this.baseY = 0; this.joint('base', null, 0, 0, 0); }
  // a box from a to b
  seg(j, a, b, w, h, c, o = {}) {
    const L = a.distanceTo(b); const m = this.part(j, w, h, L * (o.over || 1.08), c, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2, o);
    const d = b.clone().sub(a).normalize(); m.quaternion.setFromRotationMatrix(M4.lookAt(b, a, Math.abs(d.y) > 0.97 ? V(0, 0, 1) : UP)); if (o.roll) m.rotateZ(o.roll); return m;
  }
  // a limb or a serpent along a curve: w(t) wide, h(t) high, c(t, i) its colour
  curve(j, pts, n, w, h, c, o = {}) {
    const P = new THREE.CatmullRomCurve3(pts.map((p) => V(...p))).getSpacedPoints(n);
    for (let i = 0; i < n; i++) { const t = i / (n - 1); this.seg(j, P[i], P[i + 1], w(t), h(t), typeof c === 'function' ? c(t, i) : c, typeof o === 'function' ? o(t, i) : o); }
    return P;
  }
  ring(j, R, n, w, h, d, c, o = {}) { const a0 = o.from ?? 0, a1 = o.to ?? TAU; for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * (i + 0.5) / n; this.part(j, w, h, d, typeof c === 'function' ? c(i) : c, (o.x || 0) + S(a) * R, (o.y || 0) + C(a) * R, o.z || 0, { ...o, rz: -a }); } }
  hoop(j, R, n, w, h, d, c, o = {}) { for (let i = 0; i < n; i++) { const a = (i + (o.off || 0)) / n * TAU; this.part(j, w, h, d, typeof c === 'function' ? c(i) : c, S(a) * R, o.y || 0, C(a) * R + (o.z || 0), { ...o, ry: a }); } }
  // a tiny person: the scale of everything these beings decide about
  person(j, x, y, z, s, c, o = {}) { this.part(j, 0.1 * s, 0.1 * s, 0.1 * s, o.head || c, x, y + 0.4 * s, z, o); this.part(j, 0.15 * s, 0.2 * s, 0.09 * s, c, x, y + 0.24 * s, z, o); for (const k of [-1, 1]) { this.part(j, 0.05 * s, 0.16 * s, 0.06 * s, c, x + k * 0.04 * s, y + 0.07 * s, z, o); this.part(j, 0.035 * s, 0.17 * s, 0.05 * s, c, x + k * 0.1 * s, y + 0.23 * s, z, o); } }
  animate() {}
}

// ------------------------------------------------------------------ 1. Athoth, the First Shepherd
// A hierophant whose robe is every name it ever handed out. Unmasked, its ribs open into the fold it keeps people in.
export class Athoth extends Authority {
  constructor(form) {
    super(form); const P = 0xe9e4da, B = 0xb9ae9c, D = 0x2b2630, R = 0x9a2f3c, G = 0xd9a94e, W = 0xf4f0e6, L = 0xffe2a0; const r = dice(7);
    const tiers = form ? [[0.62, 9, 0.1, 0.5], [0.5, 8, 0.55, 0.5]] : [[1.06, 17, 0.05, 0.62], [0.92, 15, 0.52, 0.6], [0.77, 13, 0.98, 0.58], [0.62, 11, 1.42, 0.52], [0.48, 9, 1.8, 0.44]];
    for (const [R0, n, y, h] of tiers) {
      this.hoop('base', R0 * 0.8, 10, R0 * 0.55, h, 0.1, D, { y: y + h / 2 });
      for (let i = 0; i < n; i++) { const a = (i + r() * 0.3) / n * TAU; const x = S(a) * R0, z = C(a) * R0, dy = r() * 0.09; const c = r() > 0.55 ? P : B;
        this.part('base', R0 * 0.3, h, 0.05, c, x, y + h / 2 - dy, z, { ry: a, rx: -0.09 * C(a), rz: 0.05 * (r() - 0.5) });
        for (let k = 0; k < 3; k++) this.part('base', R0 * (0.1 + r() * 0.1), 0.025, 0.02, r() > 0.88 ? L : D, x * 1.04, y + h * (0.32 + k * 0.17) - dy, z * 1.04, { ry: a, glow: r() > 0.93 ? 2.5 : 0 });
        this.part('base', 0.025, 0.12, 0.025, R, x * 0.99, y + h - dy + 0.04, z * 0.99); }
    }
    const top = form ? 1.1 : 2.15;
    if (!form) { // the ribbed mantle over the shoulders
      for (let k = 0; k < 5; k++) for (const s of [-1, 1]) this.curve('base', [[s * 0.06, top + 0.32 - k * 0.07, -0.3], [s * (0.62 - k * 0.03), top + 0.2 - k * 0.12, -0.12], [s * (0.6 - k * 0.04), top - 0.05 - k * 0.13, 0.3], [s * 0.14, top - 0.12 - k * 0.12, 0.5 - k * 0.02]], 9, () => 0.06, () => 0.085, k % 2 ? B : W);
      this.part('base', 0.5, 0.6, 0.4, D, 0, top - 0.02, 0.02); this.part('base', 0.09, 0.95, 0.05, R, 0, top - 0.45, 0.6, { rx: -0.1 }); this.part('base', 0.2, 0.2, 0.05, G, 0, top - 0.08, 0.6, { rz: 0.78 });
    } else { // the fold: a spine and nine pairs of ribs opening around whoever stands before it
      this.curve('base', [[0, 0.6, -0.1], [0, 1.4, -0.42], [0, 2.3, -0.35], [0, 3.1, 0.05]], 15, () => 0.2, () => 0.17, (t, i) => (i % 2 ? B : W));
      for (let k = 0; k < 9; k++) for (const s of [-1, 1]) { const y = 0.95 + k * 0.25, reach = 1.05 + S(k / 8 * Math.PI) * 0.75; this.curve('base', [[s * 0.08, y, -0.38], [s * reach * 0.75, y + 0.36, -0.2], [s * reach, y + 0.2, 0.5], [s * reach * 0.62, y - 0.22, 1.05]], 11, (t) => 0.085 * (1.15 - t * 0.7), (t) => 0.11 * (1.15 - t * 0.7), (t, i) => (i % 5 === 4 ? G : k % 2 ? P : W)); }
      for (let i = 0; i < 11; i++) { const a = i / 11 * TAU + 0.2, q = 1.55 + r() * 0.5; this.part('base', 0.19, 0.34, 0.04, i % 3 ? P : L, S(a) * q, 1.0 + r() * 2.5, C(a) * q * 0.5 - 0.35, { ry: r(), rz: r() - 0.5, glow: i % 3 ? 0 : 1.6 }); }
      this.part('base', 0.38, 0.56, 0.1, L, 0, 1.78, 0.02, { glow: 1.6, rz: 0.06 }); for (let k = 0; k < 3; k++) this.part('base', 0.46, 0.04, 0.16, R, 0, 1.6 + k * 0.17, 0.02, { rz: 0.06 + (k - 1) * 0.1 }); // the one tablet it has kept bound: a blank
    }
    // the head: a long porcelain sheep's face, horns curling out like two questions
    const h = this.joint('head', 'base', 0, top + (form ? 2.08 : 0.72), form ? 0.2 : 0.3); h.rotation.x = 0.16;
    if (!form) this.part('head', 0.2, 0.62, 0.22, B, 0, -0.42, -0.18, { rx: 0.35 });
    const half = (s, dx, rot) => { const g = this.fixed('head', dx, 0, 0, 0, 0, rot); this.part(g, 0.2, 0.42, 0.4, P, s * 0.1, 0.12, 0); this.part(g, 0.155, 0.62, 0.26, W, s * 0.075, -0.24, 0.16, { rx: -0.2 }); this.part(g, 0.12, 0.13, 0.22, B, s * 0.06, -0.55, 0.25, { rx: -0.2 }); this.part(g, 0.04, 0.03, 0.02, D, s * 0.05, -0.5, 0.375);
      this.part(g, 0.14, 0.085, 0.03, D, s * 0.135, 0.06, 0.225, { rz: s * -0.12 }); this.part(g, 0.115, 0.045, 0.02, L, s * 0.135, 0.06, 0.245, { glow: 4, rz: s * -0.12 }); this.part(g, 0.03, 0.05, 0.02, D, s * 0.135, 0.06, 0.258); // an eye with a sheep's bar of a pupil
      this.part(g, 0.02, 0.34, 0.02, G, s * 0.1, -0.2, 0.302, { rx: -0.2 }); this.part(g, 0.34, 0.12, 0.09, B, s * 0.36, 0.0, -0.05, { rz: s * -0.55 }); this.part(g, 0.24, 0.06, 0.04, R, s * 0.36, 0.0, 0.0, { rz: s * -0.55 });
      const pts = []; for (let i = 0; i <= 12; i++) { const a = -0.6 + i / 12 * TAU * 1.3, q = 0.52 * (1 - i / 12 * 0.7); pts.push([s * (0.44 + C(a + 1.5) * q * 0.95), 0.2 + S(a + 1.5) * q, -0.12 + i * 0.032]); }
      this.curve(g, pts, 26, (t) => 0.2 * (1 - t * 0.68), (t) => 0.2 * (1 - t * 0.68), (t, i) => (i % 3 === 2 ? 0x7d7060 : B)); };
    if (!form) { half(1, 0, 0); half(-1, 0, 0); for (let i = 0; i < 15; i++) { const a = -1.7 + i / 14 * 3.4; this.part('head', 0.2, 0.2, 0.2, i % 2 ? W : P, S(a) * 0.27, 0.26 + C(a) * 0.17, -0.12, { rz: a, ry: a }); } }
    else { half(1, 0.24, -0.34); half(-1, -0.24, 0.34); for (let i = 0; i < 7; i++) this.part('head', 0.05, 0.5 - Math.abs(i - 3) * 0.07, 0.05, L, (i - 3) * 0.075, -0.05, -0.05, { glow: 3 }); }
    if (form) return;
    // the arms: one offers a blank name, one holds the crook and its pendulum
    for (const s of [1, -1]) { const E = s > 0 ? [0.98, 1.72, 0.62] : [-0.95, 1.9, 0.55]; const H = s > 0 ? [0.72, 1.62, 1.22] : [-1.18, 2.05, 0.95]; this.curve('base', [[s * 0.44, 2.2, 0.1], E, H], 9, (t) => 0.2 - t * 0.12, (t) => 0.26 - t * 0.18, (t) => (t < 0.55 ? W : B)); for (let f = 0; f < 4; f++) this.part('base', 0.028, 0.03, 0.2, P, H[0] + (f - 1.5) * 0.05, H[1] - 0.02, H[2] + 0.12); }
    this.part('base', 0.3, 0.42, 0.045, L, 0.72, 1.88, 1.3, { glow: 1.5, rx: -0.15 }); this.part('base', 0.36, 0.48, 0.03, G, 0.72, 1.88, 1.275, { rx: -0.15 });
    this.seg('base', V(-1.2, 0, 0.98), V(-1.2, 3.3, 0.98), 0.075, 0.075, 0x6a4a30);
    const hook = []; for (let i = 0; i <= 10; i++) { const a = i / 10 * 4.3; hook.push([-1.2 - 0.42 + C(a) * 0.42, 3.3 + S(a) * 0.5, 0.98]); } this.curve('base', hook, 14, () => 0.09, () => 0.09, (t, i) => (i % 4 ? G : W));
    this.seg('base', V(-1.62, 3.72, 0.98), V(-1.78, 1.55, 1.02), 0.025, 0.025, G); const pd = this.fixed('base', -1.8, 1.35, 1.02, 0, 0.2, -0.08); this.ring(pd, 0.27, 12, 0.16, 0.09, 0.12, G); this.part(pd, 0.4, 0.4, 0.07, 0x7a5a2a, 0, 0, 0); this.part(pd, 0.17, 0.27, 0.1, W, 0, 0, 0.02);
  }
}

// ------------------------------------------------------------------ 2. Eloaios, the Collector of Hours
// A donkey under a yoke of its own making: its load is people's years, and it weighs every one of them.
export class Eloaios extends Authority {
  constructor(form) {
    super(form); const B = 0xb48a3e, K = 0x2a2420, T = 0x4b8478, F = 0x6a5c50, W = 0xcdbfa8, L = 0xffcf70;
    for (const s of [-1, 1]) for (const [z0, z1, z2] of [[0.1, 0.42, 0.18], [-0.3, -0.75, -0.42]]) { this.curve('base', [[s * 0.26, 1.35, z0], [s * 0.5, 0.95, z1], [s * 0.46, 0.45, z2], [s * 0.5, 0.1, z1 * 0.8]], 8, (t) => 0.17 - t * 0.08, (t) => 0.19 - t * 0.08, (t, i) => (i % 3 === 1 ? B : F)); this.part('base', 0.2, 0.16, 0.24, K, s * 0.5, 0.08, z1 * 0.8 + 0.03); this.part('base', 0.21, 0.04, 0.25, B, s * 0.5, 0.17, z1 * 0.8 + 0.03); }
    // the belly is an hourglass: other people's time, running
    for (let i = 0; i < 13; i++) { const q = Math.abs(i - 6) / 6; const w = 0.1 + Math.pow(S(Math.min(1, q * 1.15) * 1.5), 1.2) * 0.62; const y = 0.98 + i * 0.085; if (i === 0 || i === 12) this.part('base', 0.92, 0.09, 0.8, B, 0, y, 0.05); else { const grain = i < 5 || (i > 7 && i < 10); this.part('base', w, 0.086, w * 0.85, grain ? L : 0x9fc4bc, 0, y, 0.05, grain ? { glow: 0.85 } : { emissive: 0x9fc4bc, ei: 0.25 }); } } this.part('base', 0.035, 0.4, 0.035, L, 0, 1.4, 0.05, { glow: 1 });
    for (const sx of [-1, 1]) this.part('base', 0.06, 1.0, 0.06, B, sx * 0.42, 1.49, -0.22);
    // the spine: escapement wheels, arching up and over
    const sp = this.curve('base', [[0, 1.75, -0.45], [0, 2.4, -0.85], [0, 3.1, -0.55], [0, 3.25, 0.15], [0, 2.95, 0.6]], 13, (t) => 0.22 - t * 0.05, (t) => 0.2 - t * 0.05, K);
    const wheel = (x, y, z, R, n, c, off, hub) => { const g = this.fixed('base', x, y, z, 0.05, 0.12, off); this.ring(g, R, n, TAU * R / n * 1.12, R * 0.2, 0.1, c); for (let k = 0; k < n; k++) { const a = (k + 0.5) / n * TAU; this.part(g, TAU * R / n * 0.5, R * 0.2, 0.09, c, S(a) * R * 1.17, C(a) * R * 1.17, 0, { rz: -a }); } for (let k = 0; k < 5; k++) { const a = k / 5 * TAU; this.part(g, R * 0.1, R * 0.9, 0.06, hub, S(a) * R * 0.48, C(a) * R * 0.48, 0, { rz: -a }); } this.part(g, R * 0.34, R * 0.34, 0.16, hub, 0, 0, 0, { rz: 0.785 }); };
    wheel(0.05, 2.35, -0.95, 0.5, 14, T, 0.1, B); wheel(-0.62, 3.05, -1.0, 0.44, 12, B, 0.2, K); wheel(0.42, 3.5, -0.75, 0.74, 18, B, 0, T); wheel(-0.35, 3.95, -0.7, 0.34, 10, T, 0.3, B); wheel(0.78, 2.5, -1.05, 0.3, 9, B, 0, K);
    // the yoke, and the lives hung from it
    this.part('base', 3.5, 0.13, 0.15, B, 0, 3.02, -0.62, {}); this.part('base', 3.3, 0.05, 0.17, K, 0, 3.02, -0.62); for (const s of [-1, 1]) { this.part('base', 0.13, 0.42, 0.13, T, s * 1.74, 3.02, -0.62); [[1.62, 1.15], [1.22, 1.75], [0.84, 0.85]].forEach(([x, l], k) => { const y = 2.95 - l; this.seg('base', V(s * x, 2.95, -0.62), V(s * x, y, -0.6), 0.028, 0.028, K); this.part('base', 0.24, 0.05, 0.16, B, s * x, y, -0.6); this.person('base', s * x, y - 0.62 * 1.15, -0.6, 1.35, L, { glow: 1.0 - k * 0.22 }); }); }
    // the head: a long ass's mask, one eye behind a lens for reading small print
    const h = this.joint('head', 'base', 0, 2.82, 0.72); h.rotation.x = 0.55;
    this.part('head', 0.42, 0.46, 0.44, F, 0, 0.02, 0); this.part('head', 0.34, 0.32, 0.72, B, 0, -0.06, 0.45); this.part('head', 0.29, 0.1, 0.66, K, 0, -0.27, 0.42); this.part('head', 0.38, 0.36, 0.2, W, 0, -0.08, 0.84); for (const s of [-1, 1]) this.part('head', 0.06, 0.08, 0.03, K, s * 0.1, 0.0, 0.95);
    this.part('head', 0.08, 0.05, 0.86, T, 0, 0.13, 0.4); for (let i = 0; i < 6; i++) this.part('head', 0.26, 0.018, 0.02, K, 0, 0.108, 0.2 + i * 0.1); // a rule engraved down the nose
    for (const s of [-1, 1]) { const g = this.fixed('head', s * 0.17, 0.2, -0.08, -0.75, 0, s * -0.22); this.part(g, 0.16, 0.86, 0.08, F, 0, 0.42, 0); this.part(g, 0.09, 0.7, 0.03, 0xb98a78, 0, 0.42, 0.05); this.part(g, 0.18, 0.05, 0.1, B, 0, 0.22, 0); }
    this.ring('head', 0.13, 10, 0.09, 0.05, 0.14, B, { x: 0.2, y: 0.08, z: 0.26 }); this.part('head', 0.17, 0.17, 0.05, 0xfff0c8, 0.2, 0.08, 0.32, { glow: 3.4 }); this.part('head', 0.07, 0.05, 0.04, L, -0.2, 0.08, 0.235, { glow: 3 });
    // four arms: calliper, scoop, rule, and one open hand
    const arm = (s, y, e, p) => this.curve('base', [[s * 0.3, y, 0.05], e, p], 9, () => 0.085, () => 0.085, (t, i) => (i === 4 ? T : i % 2 ? K : B));
    arm(1, 1.95, [1.15, 2.1, 0.55], [1.0, 1.55, 1.25]); for (const k of [-1, 1]) this.curve('base', [[1.0, 1.55, 1.25], [1.0 + k * 0.24, 1.35, 1.45], [1.0 + k * 0.05, 0.98, 1.55]], 6, () => 0.045, () => 0.07, T);
    arm(-1, 1.95, [-1.15, 2.15, 0.5], [-1.05, 1.75, 1.2]); this.seg('base', V(-1.05, 2.45, 1.2), V(-1.05, 0.75, 1.24), 0.09, 0.03, W); for (let i = 0; i < 12; i++) this.part('base', i % 3 ? 0.04 : 0.08, 0.018, 0.04, K, -1.03, 0.9 + i * 0.13, 1.235);
    arm(1, 1.65, [0.75, 1.35, 0.6], [0.42, 1.15, 1.1]); this.part('base', 0.26, 0.1, 0.3, B, 0.4, 1.1, 1.22); this.part('base', 0.2, 0.06, 0.24, L, 0.4, 1.17, 1.22, { glow: 2 });
    arm(-1, 1.65, [-0.75, 1.3, 0.6], [-0.38, 1.3, 1.12]); for (let f = 0; f < 4; f++) this.part('base', 0.03, 0.03, 0.2, B, -0.46 + f * 0.055, 1.3, 1.25);
  }
}

// ------------------------------------------------------------------ 3. Astaphaios, the Hound of the Veil
// Shoulders too high, hips too low, a mane of torn pages, and a kind white mask over a mouth that has eaten the rest.
export class Astaphaios extends Authority {
  constructor(form) {
    super(form); const K = 0x23222c, N = 0x383444, W = 0xe9e3d6, R = 0xc0313a, G = 0xd8cba8, I = 0x4a4356, E = 0xff5a3a; const r = dice(19);
    const back = [[0, 0.95, -1.35], [0, 1.25, -0.85], [0, 1.85, -0.15], [0, 2.05, 0.35], [0, 1.72, 0.85]];
    const P = this.curve('base', back, 15, (t) => 0.42 + S(t * 3.0) * 0.36, (t) => 0.46 + S(t * 3.0) * 0.34, (t, i) => (i % 3 === 1 ? N : K));
    // the cloak: long torn strips falling from the back, and the four hunting limbs it becomes
    for (let i = 2; i < 15; i++) for (const s of [-1, 1]) { const L = 0.55 + r() * 0.6; this.part('base', 0.05, L, 0.13, r() > 0.6 ? N : K, s * (0.36 + S(i / 15 * 3) * 0.15), P[i].y - 0.18 - L / 2, P[i].z, { rz: s * 0.16, rx: (r() - 0.5) * 0.3 }); }
    const limb = (s, z, foot, w, up = 0) => { this.curve('base', [[s * 0.34, 1.75 - (z < 0 ? 0.55 : 0) + up, z], [s * (0.75 + up * 0.5), 1.45 - (z < 0 ? 0.35 : 0) + up * 1.3, z + 0.22], [s * 0.8, 0.72, z - 0.05], foot], 12, (t) => w * (1.25 - t * 0.75), (t) => w * (1.45 - t * 0.95), (t, i) => (i % 4 === 3 ? W : i % 2 ? K : N)); for (let k = -1; k <= 1; k++) this.part('base', 0.05, 0.06, 0.3, W, foot[0] + k * 0.09, 0.05, foot[2] + 0.16, { ry: k * 0.25 }); };
    limb(1, 0.4, [0.78, 0.1, 0.95], 0.25); limb(-1, 0.4, [-0.72, 0.1, 0.3], 0.25); limb(1, -1.0, [0.62, 0.1, -1.35], 0.22); limb(-1, -1.0, [-0.66, 0.1, -0.75], 0.22);
    // engraved plates at the shoulder
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { this.part('base', 0.07, 0.4 - k * 0.05, 0.42 - k * 0.05, W, s * (0.52 + k * 0.045), 1.98 - k * 0.27, 0.22 - k * 0.06, { rz: s * 0.3 }); for (let q = 0; q < 3; q++) this.part('base', 0.02, 0.025, 0.24, I, s * (0.575 + k * 0.045), 2.08 - k * 0.27 - q * 0.08, 0.22 - k * 0.06, { rz: s * 0.3 }); }
    // the mane: pages, standing on end, written on both sides
    for (let i = 0; i < 46; i++) { const t = 0.22 + (i / 46) * 0.76; const p = P[Math.floor(t * 15)]; const s = r() - 0.5; const H = 0.42 + r() * 0.38; const c = r() > 0.3 ? G : W; const g = this.fixed('base', s * 0.42, p.y + 0.26, p.z + (r() - 0.5) * 0.14, -0.55 + r() * 0.5, r() * 0.8, -s * 1.5); this.part(g, 0.27, H, 0.025, c, 0, H / 2, 0); for (let q = 0; q < 3; q++) this.part(g, 0.17, 0.022, 0.032, r() > 0.86 ? R : I, 0, H * (0.35 + q * 0.18), 0); }
    this.curve('base', [[0, 1.0, -1.4], [0.1, 1.2, -1.75], [0.35, 0.95, -2.15], [0.3, 1.2, -2.5]], 9, (t) => 0.2 - t * 0.12, (t) => 0.2 - t * 0.12, (t, i) => (i % 2 ? K : R));
    // the head: a hyena's, under five plates that never quite meet
    const head = (x, y, z, rx, ry, k, open) => { const g = this.fixed('base', x, y, z, rx, ry, 0); g.scale.setScalar(k);
      this.part(g, 0.5, 0.42, 0.5, K, 0, 0.02, 0); this.part(g, 0.34, 0.24, 0.52, K, 0, -0.08, 0.42); this.part(g, 0.3, 0.09, 0.6, N, 0, -0.3 - open * 0.12, 0.32, { rx: 0.18 + open * 0.55 });
      for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { this.part(g, 0.04, 0.1, 0.04, W, s * 0.14, -0.23, 0.2 + i * 0.09); if (i < 5) this.part(g, 0.035, 0.08, 0.035, W, s * 0.12, -0.24 - open * (0.1 + i * 0.05), 0.24 + i * 0.09); }
      this.part(g, 0.3, 0.03, 0.5, R, 0, -0.215, 0.4, { glow: 0.9 });
      this.part(g, 0.25, 0.3, 0.07, W, 0.145, 0.13, 0.26, { rz: 0.08 }); this.part(g, 0.25, 0.3, 0.07, W, -0.145, 0.13, 0.26, { rz: -0.08 }); this.part(g, 0.22, 0.09, 0.44, W, 0, 0.075, 0.5); this.part(g, 0.09, 0.2, 0.4, G, 0.2, -0.05, 0.42); this.part(g, 0.09, 0.2, 0.4, G, -0.2, -0.05, 0.42);
      this.part(g, 0.03, 0.34, 0.08, R, 0, 0.14, 0.27, { glow: 1.2 }); this.part(g, 0.17, 0.1, 0.06, 0x6b5560, 0, 0.0, 0.7); for (let i = 0; i < 5; i++) this.part(g, 0.04, i % 4 ? 0.07 : 0.13, 0.03, W, (i - 2) * 0.066, -0.17 - (i % 4 ? 0 : 0.03), 0.69); for (const s of [-1, 1]) { this.part(g, 0.13, 0.045, 0.03, K, s * 0.14, 0.12, 0.3, { rz: s * -0.35 }); this.part(g, 0.07, 0.03, 0.02, E, s * 0.14, 0.12, 0.318, { glow: 5, rz: s * -0.35 }); const e = this.fixed(g, s * 0.24, 0.26, -0.05, -0.15, 0, s * -0.4); this.part(e, 0.24, 0.32, 0.07, K, 0, 0.12, 0); this.part(e, 0.14, 0.2, 0.03, 0x7a3038, 0, 0.12, 0.045); }
    };
    head(0, 1.5, 1.2, -0.02, form ? 0 : -0.12, 1.32, form ? 1 : 0.35);
    if (form) { // the archive: too many limbs, each still carrying what it took
      for (const s of [-1, 1]) { head(s * 0.62, 1.85, 0.82, 0.05, s * 0.6, 0.72, 0.8); for (let k = 0; k < 3; k++) { this.curve('base', [[s * 0.2, 2.0, 0.1 - k * 0.42], [s * (0.95 + k * 0.12), 2.95 + k * 0.12, 0.05 - k * 0.45], [s * (1.55 + k * 0.14), 2.0, 0.35 - k * 0.55], [s * (1.75 + k * 0.1), 0.08, 0.6 - k * 0.75]], 14, (t) => 0.2 - t * 0.12, (t) => 0.22 - t * 0.13, (t, i) => (i % 4 === 3 ? W : i % 2 ? K : N)); this.part('base', 0.24, 0.34, 0.03, G, s * (1.2 + k * 0.1), 2.6 + k * 0.1, 0.12 - k * 0.45, { rz: s * 0.4 }); } }
    } else for (let i = 0; i < 9; i++) this.part('base', 0.24, 0.32, 0.02, i % 3 ? G : W, (r() - 0.5) * 2.6, 0.9 + r() * 1.9, -0.6 - r() * 1.1, { rx: r(), ry: r() * 2, rz: r() });
  }
}

// ------------------------------------------------------------------ 4. Yao, the Seven-Headed Threshold
// It is not a beast that guards a gate. The gate is a wound in the sky and Yao is what has been holding it shut.
export class Yao extends Authority {
  constructor(form) {
    super(form); const T = 0x1f5a62, U = 0x2f7c7c, D = 0x173b46, A = 0xc9c1ae, Q = 0x8e8778, V0 = 0x0b1022; const y0 = 2.35, R = 1.75; const r = dice(5);
    const hues = [0xff8f6a, 0xffcf6a, 0xc6f07a, 0xf2f6ff, 0x7ad6ff, 0x9a8cff, 0xff8ad0];
    this.part('base', 3.3, 0.28, 1.2, Q, 0, 0.14, 0); this.part('base', 2.5, 0.24, 0.95, A, 0, 0.38, 0);
    this.ring('base', R, 28, 0.46, 0.42, 0.5, (i) => (i % 4 === 0 ? Q : A), { y: y0 }); this.ring('base', R - 0.24, 28, 0.36, 0.08, 0.56, 0x6d675a, { y: y0 });
    for (let i = 0; i < 7; i++) { const a = (i - 3) / 7 * TAU; this.part('base', 0.3, 0.3, 0.6, hues[i], S(a) * R, y0 + C(a) * R, 0, { rz: -a + 0.78, glow: 0.9 }); }
    this.part('base', 2.2, 2.2, 0.06, V0, 0, y0, -0.12); this.part('base', 2.2, 2.2, 0.05, V0, 0, y0, -0.13, { rz: 0.785 }); for (let i = 0; i < 40; i++) { const a = r() * TAU, q = Math.sqrt(r()) * 1.25; const s = 0.02 + r() * 0.04; this.part('base', s, s, 0.02, 0xdfe8ff, S(a) * q, y0 + C(a) * q, -0.07, { glow: 1 + r() * 2 }); }
    this.part('base', 0.035, 2.3, 0.03, 0xdfe8ff, 0, y0, -0.06, { glow: 2.4 });
    // the body: wound through the ring and round its foot
    const wind = []; for (let i = 0; i <= 60; i++) { const a = 0.35 + i / 60 * (TAU - 0.7) + Math.PI, b = i / 60 * TAU * 6; wind.push([S(a) * (R + C(b) * 0.42), y0 + C(a) * (R + C(b) * 0.42), S(b) * 0.5]); }
    this.curve('base', wind, 120, () => 0.3, () => 0.3, (t, i) => (i % 6 === 0 ? 0x8fc7b0 : i % 2 ? T : U));
    this.curve('base', [[1.9, 0.3, 0.6], [0.9, 0.3, 1.15], [-0.6, 0.28, 1.2], [-1.9, 0.3, 0.75], [-2.1, 0.26, -0.3], [-1.2, 0.2, -1.0]], 26, (t) => 0.42 - t * 0.28, (t) => 0.4 - t * 0.26, (t, i) => (i % 6 === 0 ? 0x8fc7b0 : i % 2 ? D : T));
    // seven heads, each a different answer to the same question
    const at = [[-2.35, 1.5, 1.15], [-2.15, 2.95, 1.0], [-1.25, 3.95, 0.95], [0, 3.05, 1.65], [1.3, 4.0, 0.95], [2.2, 2.85, 1.05], [2.3, 1.4, 1.2]];
    at.forEach(([x, y, z], i) => { const a = Math.atan2(x, y - y0) ; const bx = S(a) * R, by = y0 + C(a) * R; this.curve('base', [[bx * (i === 3 ? 0.2 : 0.98), i === 3 ? y0 + R : by, 0], [bx * 0.9 + x * 0.12, i === 3 ? 4.0 : by * 0.85 + y * 0.18, 0.75], [x * 1.02, y + 0.16, z - 0.4], [x, y, z]], 12, (t) => 0.3 - t * 0.09, (t) => 0.3 - t * 0.09, (t, k) => (k % 4 === 0 ? 0x8fc7b0 : k % 2 ? T : U));
      const g = this.fixed('base', x, y, z, 0.15, i === 3 ? 0 : -x * 0.06, 0); g.scale.setScalar(1.18); const c = hues[i]; const eye = (ex, ey, ez, w = 0.08, h = 0.045) => { for (const s of [-1, 1]) this.part(g, w, h, 0.03, c, s * ex, ey, ez, { glow: 3.6 }); };
      this.part(g, 0.3, 0.24, 0.34, U, 0, 0, 0.05);
      if (i === 0) { this.part(g, 0.34, 0.34, 0.12, A, 0, 0.03, 0.26, { rz: 0.785 }); this.part(g, 0.2, 0.12, 0.3, T, 0, -0.1, 0.32); eye(0.1, 0.05, 0.33); } // the diamond
      else if (i === 1) { this.part(g, 0.46, 0.4, 0.16, A, 0, 0.03, 0.22); this.part(g, 0.3, 0.05, 0.03, V0, 0, -0.08, 0.31); eye(0.13, 0.08, 0.31, 0.11, 0.08); } // the block
      else if (i === 2) { for (const s of [-1, 1]) this.curve(g, [[s * 0.1, -0.1, 0.24], [s * 0.42, 0.1, 0.16], [s * 0.3, 0.55, 0.1]], 6, () => 0.09, () => 0.13, A); this.part(g, 0.24, 0.3, 0.14, A, 0, 0, 0.26); eye(0.07, 0.03, 0.34); } // the crescent
      else if (i === 3) { this.part(g, 0.42, 0.56, 0.12, A, 0, 0.06, 0.24); this.part(g, 0.3, 0.68, 0.1, A, 0, 0.06, 0.23); for (const s of [-1, 1]) this.part(g, 0.13, 0.025, 0.03, V0, s * 0.11, 0.08, 0.31, { rz: s * 0.18 }); this.part(g, 0.07, 0.16, 0.03, c, 0, 0.27, 0.305, { glow: 3.4 }); this.ring(g, 0.42, 9, 0.05, 0.2, 0.05, A, { from: -1.4, to: 1.4, y: 0.12, z: 0.15 }); } // the one with its eyes shut
      else if (i === 4) { this.ring(g, 0.24, 10, 0.17, 0.12, 0.12, A, { z: 0.24, y: 0.03 }); this.part(g, 0.24, 0.24, 0.06, c, 0, 0.03, 0.27, { glow: 2.4 }); this.part(g, 0.08, 0.2, 0.04, V0, 0, 0.03, 0.31); } // the lens
      else if (i === 5) { this.part(g, 0.18, 0.16, 0.85, A, 0, 0, 0.45); this.part(g, 0.1, 0.09, 0.4, c, 0, 0, 0.95, { glow: 1.6 }); eye(0.11, 0.05, 0.28); } // the needle
      else { this.part(g, 0.72, 0.17, 0.22, A, 0, 0.12, 0.2); this.part(g, 0.5, 0.12, 0.22, A, 0, -0.14, 0.22); this.part(g, 0.4, 0.07, 0.1, c, 0, -0.01, 0.26, { glow: 1.6 }); eye(0.25, 0.13, 0.32); } // the hammer
    });
  }
}

// ------------------------------------------------------------------ 5. Adonin, the Architect of Flesh
// A craftsman so patient that it never noticed when its work began to say no.
export class Adonin extends Authority {
  constructor(form) {
    super(form); const F = 0x5d7568, H = 0x3c4f4a, B = 0xe6dcc6, I = 0xb8a98c, R = 0xff8fa0, S0 = 0x9aa4a6, K = 0x22262a;
    for (const s of [-1, 1]) { this.curve('base', [[s * 0.3, 0.75, -0.3], [s * 0.72, 0.72, 0.1], [s * 0.6, 0.3, -0.05], [s * 0.62, 0.1, 0.35]], 8, (t) => 0.34 - t * 0.15, (t) => 0.32 - t * 0.14, (t, i) => (i % 3 === 2 ? B : F)); for (let k = 0; k < 4; k++) this.part('base', 0.06, 0.07, 0.24, B, s * 0.62 + (k - 1.5) * 0.08, 0.05, 0.5); }
    this.part('base', 0.75, 0.42, 0.6, H, 0, 0.8, -0.22);
    // the vessel: a finished body no one has asked for, carried behind glass ribs
    this.part('base', 0.62, 0.98, 0.2, R, 0, 1.45, -0.18, { glow: 0.75 }); this.person('base', 0, 0.98, 0.1, 1.95, 0xfff0ea, { glow: 1.25 });
    for (let k = 0; k < 7; k++) for (const s of [-1, 1]) this.curve('base', [[s * 0.05, 1.06 + k * 0.15, -0.5], [s * (0.56 + S(k / 6 * 3) * 0.14), 1.12 + k * 0.15, -0.2], [s * (0.5 + S(k / 6 * 3) * 0.12), 1.04 + k * 0.15, 0.24], [s * 0.2, 0.98 + k * 0.15, 0.44]], 8, () => 0.055, () => 0.065, k % 2 ? B : I, { emissive: 0xff9aa0, ei: 0.18 });
    this.part('base', 1.35, 0.4, 0.6, F, 0, 2.18, -0.22); this.part('base', 0.95, 0.24, 0.5, H, 0, 2.42, -0.2);
    // two great arms that walk, four thin ones that work
    for (const s of [-1, 1]) { this.curve('base', [[s * 0.72, 2.2, -0.15], [s * 1.35, 1.75, 0.05], [s * 1.5, 1.1, 0.42], [s * 1.25, 0.42, 0.85]], 12, (t) => 0.36 - t * 0.06, (t) => 0.36 - t * 0.04, s > 0 ? (t, i) => (i % 4 === 3 ? K : i % 2 ? B : 0xf4ecda) : (t, i) => (i % 4 === 3 ? S0 : i % 2 ? F : H)); this.part('base', 0.42, 0.3, 0.34, s > 0 ? B : F, s * 1.23, 0.24, 0.92); if (s > 0) for (const [jx, jy, jz] of [[1.42, 1.62, 0.1], [1.46, 0.98, 0.5]]) this.part('base', 0.4, 0.1, 0.4, S0, jx, jy, jz, { rz: 0.2 }); for (let k = 0; k < 4; k++) this.part('base', 0.09, 0.2, 0.16, B, s * 1.23 + (k - 1.5) * 0.11, 0.1, 1.08); this.part('base', 0.54, 0.46, 0.5, s > 0 ? 0xf4ecda : H, s * 0.86, 2.3, -0.15, { rz: s * 0.3 }); for (let k = 0; k < 3; k++) this.part('base', 0.05, 0.05, 0.54, S0, s * (0.72 + k * 0.14), 2.5 - k * 0.05, -0.13); }
    [[1, 1.95, [1.0, 2.35, 0.75], [0.62, 1.75, 1.15]], [-1, 1.95, [-1.0, 2.4, 0.75], [-0.6, 1.95, 1.2]], [1, 1.6, [0.95, 1.35, 0.8], [0.4, 1.12, 1.15]], [-1, 1.6, [-0.95, 1.3, 0.8], [-0.42, 1.28, 1.2]]].forEach(([s, y, e, p], i) => { this.curve('base', [[s * 0.55, y, 0.1], e, p], 10, (t) => 0.1 - t * 0.04, (t) => 0.1 - t * 0.04, (t, k) => (k % 3 === 2 ? S0 : B)); for (let f = 0; f < 5; f++) this.part('base', 0.022, 0.022, 0.24, i % 2 ? S0 : B, p[0] + (f - 2) * 0.04, p[1], p[2] + 0.13, { ry: (f - 2) * 0.16 }); });
    // the forest of tools growing out of its back
    const tools = [[-1.15, 3.1], [-0.85, 3.75], [-0.5, 3.45], [-0.18, 4.05], [0.2, 3.65], [0.52, 4.0], [0.88, 3.4], [1.2, 3.3], [1.65, 2.75], [-1.62, 2.7]];
    tools.forEach(([x, y], i) => { this.curve('base', [[x * 0.4, 2.1, -0.5], [x * 0.95, 2.6, -0.95], [x * 1.2, y - 0.4, -0.7], [x * 1.12, y, -0.3]], 12, () => 0.07, () => 0.07, (t, k) => (k % 3 === 0 ? B : k % 3 === 1 ? S0 : H)); const g = this.fixed('base', x * 1.12, y, -0.28, 0.35, 0, -x * 0.15);
      if (i % 5 === 0) this.part(g, 0.03, 0.03, 0.6, S0, 0, 0, 0.3); else if (i % 5 === 1) this.curve(g, [[0, 0, 0], [0.02, 0.1, 0.25], [0, -0.1, 0.42], [0, -0.28, 0.3]], 7, () => 0.045, () => 0.045, S0); else if (i % 5 === 2) { this.part(g, 0.05, 0.34, 0.3, S0, 0, -0.08, 0.2); this.part(g, 0.03, 0.34, 0.05, 0xffffff, 0, -0.08, 0.36); } else if (i % 5 === 3) { this.part(g, 0.2, 0.24, 0.05, I, 0, 0, 0.1); this.part(g, 0.14, 0.18, 0.03, 0xdff6ff, 0, 0, 0.135, { glow: 1.3 }); } else for (let k = 0; k < 6; k++) this.part(g, 0.025, 0.24, 0.025, S0, (k - 2.5) * 0.055, -0.12, 0.12); });
    for (const [x, y, l] of [[-1.82, 2.72, 0.5], [1.85, 2.78, 0.75]]) { this.seg('base', V(x, y, -0.25), V(x, y - l, -0.22), 0.02, 0.02, K); this.person('base', x, y - l - 0.72, -0.22, 1.5, B, { emissive: 0xffc0b8, ei: 0.12 }); }
    // the head: an ape's brow under a face of two halves, one finished and one still being decided
    const h = this.joint('head', 'base', 0, 2.72, 0.36); h.rotation.x = 0.12; h.scale.setScalar(1.28); this.part('head', 0.32, 0.54, 0.5, F, -0.16, 0.08, -0.08); this.part('head', 0.32, 0.58, 0.5, B, 0.16, 0.1, -0.08); this.part('head', 0.14, 0.24, 0.14, F, -0.37, 0.02, -0.04);
    // the left half: the ape it began as
    this.part('head', 0.3, 0.15, 0.22, H, -0.16, 0.2, 0.2); this.part('head', 0.26, 0.24, 0.3, 0x8d9b86, -0.13, -0.14, 0.24); this.part('head', 0.16, 0.12, 0.05, K, -0.17, 0.07, 0.19); this.part('head', 0.07, 0.06, 0.03, 0xffd070, -0.17, 0.07, 0.222, { glow: 1.6 }); this.part('head', 0.2, 0.03, 0.03, K, -0.12, -0.17, 0.395); this.part('head', 0.05, 0.05, 0.03, K, -0.05, -0.04, 0.395); this.part('head', 0.05, 0.1, 0.05, 0xf4ecda, -0.17, -0.2, 0.39);
    // the right half: the face it is trying to finish
    this.part('head', 0.3, 0.6, 0.12, 0xf8f2e6, 0.155, 0.06, 0.2); this.part('head', 0.22, 0.16, 0.12, 0xf8f2e6, 0.12, -0.26, 0.2); this.part('head', 0.13, 0.035, 0.04, K, 0.17, 0.08, 0.262); this.part('head', 0.15, 0.025, 0.04, I, 0.17, 0.17, 0.262, { rz: 0.1 }); this.part('head', 0.05, 0.2, 0.08, 0xf8f2e6, 0.035, 0.0, 0.28); this.part('head', 0.1, 0.035, 0.03, R, 0.07, -0.19, 0.265); for (let k = 0; k < 4; k++) this.part('head', 0.025, 0.05, 0.03, S0, 0.3, 0.24 - k * 0.13, 0.25);
    this.part('head', 0.03, 0.8, 0.3, S0, 0, 0.06, 0.16); this.part('head', 0.05, 0.2, 0.05, S0, 0, 0.5, 0.2);
  }
}

// ------------------------------------------------------------------ 6. Sabaoth, the Rebel of the Veil
// An old dragon that took its war chariot apart to build roofs. The wings are houses. There are people in them.
export class Sabaoth extends Authority {
  constructor(form) {
    super(form); const N = 0x33447c, D = 0x222d58, A = 0x8f9ac0, G = 0xffb858, W = 0xcfd2dc, T = 0x6a5648, B = 0xc09a58, K = 0x20222c; const r = dice(31);
    // the coil, and those asleep inside it
    this.curve('base', [[0.5, 0.35, -0.6], [1.45, 0.32, -0.1], [1.3, 0.28, 1.0], [0.1, 0.2, 1.5], [-1.3, 0.2, 1.05], [-1.6, 0.24, -0.1], [-2.1, 0.2, 0.5], [-2.6, 0.2, 0.3]], 34, (t) => 0.54 - t * 0.4, (t) => 0.5 - t * 0.38, (t, i) => (i % 5 === 0 ? A : i % 2 ? N : D));
    for (const [x, z, s, c] of [[-0.55, 0.55, 1.3, 0x9a6a58], [-0.18, 0.68, 0.95, 0x6a7a90], [0.2, 0.6, 1.25, 0x7c6a88], [0.62, 0.5, 1.05, 0x8a8a70]]) this.person('base', x, 0.16, z + 0.12, s * 1.15, c, { head: 0xe0b896 }); this.part('base', 0.09, 0.12, 0.09, G, 0.02, 0.36, 1.0, { glow: 4 });
    const neck = this.curve('base', [[0.4, 0.5, -0.62], [0, 1.1, -0.7], [-0.18, 1.8, -0.3], [0.05, 2.45, -0.18], [0.1, 3.0, 0.2]], 18, (t) => 0.66 - t * 0.33, (t) => 0.6 - t * 0.28, (t, i) => (i % 4 === 0 ? A : i % 2 ? N : D));
    for (let i = 3; i < 17; i++) this.part('base', 0.4 - i * 0.011, 0.1, 0.1, B, neck[i].x, neck[i].y - 0.02, neck[i].z + 0.31 - i * 0.008, { rx: -0.2 });
    // broken chains, worn as armour
    for (let k = 0; k < 3; k++) for (let i = 0; i < 9; i++) { const a = -1.5 + i / 8 * 3.0; const n = neck[5 + k * 3]; const g = this.fixed('base', n.x + S(a) * (0.46 - k * 0.05), n.y - C(a) * 0.12 + 0.05, n.z + C(a) * (0.44 - k * 0.04), 0, a, i % 2 ? 1.57 : 0.3); this.ring(g, 0.085, 6, 0.09, 0.035, 0.04, W); }
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const g = this.fixed('base', s * 0.5, 1.35 - i * 0.15, 0.05, 0, i % 2 ? 1.57 : 0, 0); this.ring(g, 0.08, 6, 0.085, 0.035, 0.04, i === 3 ? G : W); }
    // the wings: beams, shingles, lit windows
    for (const s of [-1, 1]) { const tips = [[2.75, 3.35], [2.85, 2.35], [2.45, 1.45]]; const root = [s * 0.35, 2.0, -0.45];
      tips.forEach(([x, y], k) => this.curve('base', [root, [s * x * 0.45, 2.55 + (y - 2.4) * 0.5, -0.62], [s * x, y, -0.5]], 10, (t) => 0.13 - t * 0.05, (t) => 0.13 - t * 0.05, T));
      for (let k = 0; k < 2; k++) for (let c = 1; c < 8; c++) { const t = c / 8; const p = (q, m) => { const [x, y] = tips[q]; const u = m; return [root[0] + (s * x - root[0]) * u, root[1] + (y - root[1]) * u + S(u * Math.PI) * 0.33, -0.55]; }; const a = p(k, t), b = p(k + 1, t); const len = Math.hypot(a[0] - b[0], a[1] - b[1]); const rows = Math.max(1, Math.round(len / 0.17)); for (let q = 0; q < rows; q++) { const u = (q + 0.5) / rows; const lit = r() > 0.82 && len > 0.4; this.part('base', 0.3, 0.19, 0.05, lit ? G : r() > 0.5 ? N : (r() > 0.5 ? D : 0x47558c), a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, -0.54 + (q % 2) * 0.035, lit ? { glow: 1.9, rz: s * 0.1 } : { rz: s * (0.05 + (r() - 0.5) * 0.1), rx: 0.2 }); } }
      this.part('base', 0.26, 0.26, 0.2, B, s * 0.62, 2.18, -0.5); }
    // the four wheels of the chariot it gave up, each a shield with a face
    for (const [x, y, z, R, ry] of [[1.78, 0.98, 0.85, 0.62, -0.35], [-1.82, 1.02, 0.8, 0.62, 0.35], [0.98, 2.72, -0.95, 0.5, 0], [-1.0, 2.76, -0.95, 0.5, 0]]) { const g = this.fixed('base', x, y, z, 0, ry, 0.2); this.ring(g, R, 18, R * 0.38, 0.12, 0.13, (i) => (i % 6 === 5 ? B : T)); this.ring(g, R - 0.09, 18, R * 0.3, 0.03, 0.15, B); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; this.part(g, 0.05, R * 0.62, 0.05, T, S(a) * R * 0.6, C(a) * R * 0.6, 0, { rz: -a }); } this.part(g, 0.34, 0.4, 0.12, W, 0, 0, 0.05); this.part(g, 0.24, 0.5, 0.1, W, 0, 0, 0.05); for (const s of [-1, 1]) this.part(g, 0.08, 0.025, 0.03, K, s * 0.075, 0.05, 0.12, { rz: s * -0.15 }); this.part(g, 0.03, 0.14, 0.05, 0xb0b4c4, 0, -0.03, 0.125); this.part(g, 0.1, 0.02, 0.03, K, 0, -0.14, 0.115); }
    // the head: tired, attentive
    const h = this.joint('head', 'base', 0.1, 3.18, 0.32); h.rotation.set(0.28, -0.1, 0); this.part('head', 0.46, 0.4, 0.5, N, 0, 0.03, 0); this.part('head', 0.32, 0.22, 0.6, N, 0, -0.03, 0.48); this.part('head', 0.28, 0.09, 0.58, D, 0, -0.19, 0.42); this.part('head', 0.26, 0.07, 0.5, A, 0, 0.1, 0.46); this.part('head', 0.3, 0.1, 0.12, W, 0, -0.02, 0.76);
    for (const s of [-1, 1]) { this.part('head', 0.05, 0.1, 0.13, D, s * 0.235, 0.1, 0.15); this.part('head', 0.04, 0.06, 0.1, G, s * 0.245, 0.09, 0.18, { glow: 4 }); this.part('head', 0.1, 0.06, 0.03, G, s * 0.13, 0.1, 0.255, { glow: 3 }); this.part('head', 0.2, 0.07, 0.2, A, s * 0.15, 0.2, 0.18, { rz: s * -0.3 });
      this.curve('head', [[s * 0.16, 0.2, -0.12], [s * 0.36, 0.45, -0.45], [s * 0.34, 0.85, -0.65], [s * 0.5, 1.1, -0.55]], 9, (t) => 0.13 - t * 0.08, (t) => 0.13 - t * 0.08, (t, i) => (i % 3 ? W : B)); this.curve('head', [[s * 0.22, 0.0, -0.15], [s * 0.5, 0.05, -0.4], [s * 0.62, 0.2, -0.65]], 6, (t) => 0.1 - t * 0.05, (t) => 0.1 - t * 0.05, W); this.curve('head', [[s * 0.14, -0.05, 0.7], [s * 0.4, -0.18, 0.95], [s * 0.55, -0.55, 0.85], [s * 0.72, -0.72, 0.95]], 9, () => 0.035, () => 0.035, W); }
    for (let i = 0; i < 5; i++) this.part('head', 0.05, 0.05 + (i % 2) * 0.05, 0.14, A, 0, 0.24 - i * 0.01, 0.12 - i * 0.16);
  }
}

// ------------------------------------------------------------------ 7. Sabbataios, the Undying Sun
// A sun with a lid. Under it hangs a city built the wrong way up, and in its mouth stands the man who feeds it.
export class Sabbataios extends Authority {
  constructor(form) {
    super(form); const K = 0x2a2024, I = 0x4a3436, G = 0xf0b548, F = 0xff7a2a, Y = 0xffd98a, W = 0xfff2cc, P = 0xf0a0a4; const y0 = 2.75; const r = dice(43);
    for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; const L = i % 2 ? 0.55 : i % 4 ? 0.95 : 1.4; const R = 1.42 + L / 2; for (let k = 0; k < 3; k++) this.part('base', 0.16 - k * 0.045, L / 3, 0.06, k === 2 ? P : G, S(a) * (1.42 + L / 6 + k * L / 3), y0 + C(a) * (1.42 + L / 6 + k * L / 3), -0.28, { rz: -a, glow: 1.5 - k * 0.35 }); }
    // the fire and its face
    this.part('base', 1.5, 1.5, 0.1, F, 0, y0, -0.12, { glow: 1.0 }); this.part('base', 1.5, 1.5, 0.1, F, 0, y0, -0.13, { rz: 0.785, glow: 1.0 }); this.part('base', 1.05, 1.05, 0.12, Y, 0, y0, -0.06, { glow: 1.25 }); this.part('base', 1.05, 1.05, 0.12, Y, 0, y0, -0.07, { rz: 0.785, glow: 1.25 });
    for (const s of [-1, 1]) { this.part('base', 0.3, 0.075, 0.06, K, s * 0.27, y0 + 0.17, 0.06, { rz: s * -0.1 }); this.part('base', 0.32, 0.1, 0.07, 0xffb850, s * 0.27, y0 + 0.24, 0.06, { rz: s * -0.1, glow: 0.95 }); this.part('base', 0.1, 0.03, 0.05, W, s * 0.26, y0 + 0.155, 0.1, { glow: 1 }); this.part('base', 0.36, 0.035, 0.06, 0xc8501c, s * 0.28, y0 + 0.4, 0.05, { rz: s * -0.22 }); } this.part('base', 0.08, 0.26, 0.06, 0xe06a20, 0, y0 + 0.04, 0.05);
    this.part('base', 0.3, 0.44, 0.06, K, 0, y0 - 0.3, 0.05); this.part('base', 0.38, 0.3, 0.06, K, 0, y0 - 0.34, 0.045); this.part('base', 0.4, 0.05, 0.12, I, 0, y0 - 0.5, 0.12); this.person('base', 0, y0 - 0.48, 0.14, 0.78, W, { glow: 1.1 });
    // the shutters: three rings of iron slats, half closed
    const shut = (R, n, w, h, z, open, c) => { for (let i = 0; i < n; i++) { const a = i / n * TAU + z; const g = this.fixed('base', S(a) * R, y0 + C(a) * R, z, 0, 0, -a); const q = this.fixed(g, 0, 0, 0, open, 0.5, 0); this.part(q, w, h, 0.05, i % 5 === 0 ? I : c, 0, 0, 0); this.part(q, w, 0.045, 0.07, G, 0, -h / 2, 0); } };
    shut(1.34, 22, 0.36, 0.42, 0.02, 0.35, K); shut(1.06, 16, 0.36, 0.34, 0.18, 0.95, I); shut(0.84, 12, 0.32, 0.22, 0.34, 1.25, K);
    this.ring('base', 1.56, 28, 0.36, 0.09, 0.3, (i) => (i % 7 === 0 ? G : K), { y: y0, z: 0 }); for (let i = 0; i < 7; i++) { const a = i / 7 * TAU; this.part('base', 0.2, 0.26, 0.4, G, S(a) * 1.58, y0 + C(a) * 1.58, 0.02, { rz: -a }); }
    // the city that hangs from it
    this.part('base', 2.3, 0.2, 0.9, I, 0, y0 - 1.62, -0.05); this.part('base', 1.8, 0.16, 0.75, K, 0, y0 - 1.78, -0.05);
    for (const [x, z, L, w] of [[0, 0.02, 1.0, 0.34], [-0.42, 0.18, 0.66, 0.26], [0.42, 0.15, 0.74, 0.26], [-0.78, 0, 0.5, 0.24], [0.78, -0.02, 0.44, 0.24], [-0.22, -0.28, 0.82, 0.24], [0.26, -0.3, 0.6, 0.22], [-1.0, -0.1, 0.28, 0.2], [1.0, -0.1, 0.3, 0.2]]) { const y = y0 - 1.84; this.part('base', w, L * 0.62, w, r() > 0.5 ? I : 0x5c3f3e, x, y - L * 0.31, z); for (let k = 0; k < 3; k++) this.part('base', w * (0.9 - k * 0.3), L * 0.14, w * (0.9 - k * 0.3), K, x, y - L * (0.69 + k * 0.13), z); for (let k = 0; k < 3; k++) if (r() > 0.25) this.part('base', 0.05, 0.08, 0.02, Y, x + (r() - 0.5) * w * 0.5, y - L * (0.12 + k * 0.17), z + w / 2 + 0.01, { glow: 2.4 }); }
    // the pipes that bring it other people's mornings
    for (const s of [-1, 1]) this.curve('base', [[s * 1.05, y0 - 1.55, 0.1], [s * 1.9, y0 - 1.7, 0.2], [s * 2.25, 0.6, 0.15], [s * 2.15, 0.05, 0.1]], 14, () => 0.15, () => 0.15, (t, i) => (i % 3 === 0 ? G : I), (t, i) => (i % 3 === 0 ? { glow: 0.9 } : {}));
  }
}

// ------------------------------------------------------------------ 8. Yaldabaoth, the Self-Crowned
// A lion's face on a serpent that has folded itself into a throne, and two hands that have never once let go of the crown.
export class Yaldabaoth extends Authority {
  constructor(form) {
    super(form); const N = 0x232a52, M = 0x37427a, G = 0xd8a845, H = 0xf0cc7a, D = 0x8a5e24, E = 0xeaf4ff, K = 0x17182a; const hues = [0xe9e4da, 0xb48a3e, 0xc0313a, 0x3f9a94, 0x8fae98, 0x5a6cc0, 0xff8a3a];
    if (!form) {
      // the coil, folded square: he made himself his own throne
      const sq = (v) => Math.sign(v) * Math.pow(Math.abs(v), 0.42); const co = []; for (let i = 0; i <= 78; i++) { const t = i / 78, a = -0.5 + t * TAU * 3.25, R = 2.0 - t * 1.35; co.push([sq(S(a)) * R, 0.3 + Math.floor(t * 3.25) * 0.08 + t * 1.25, sq(C(a)) * R * 0.8]); }
      const body = this.curve('base', co, 150, (t) => 0.66 - t * 0.12, (t) => 0.62 - t * 0.1, (t, i) => (i % 12 === 0 ? G : i % 12 === 6 ? H : i % 2 ? N : M));
      for (let i = 1; i < 150; i += 2) { const q = body[i]; if (q.z < 0.3) continue; this.part('base', 0.1, 0.1, 0.06, i % 4 === 1 ? G : D, q.x, q.y + 0.02, q.z + 0.33 - i * 0.0004, { rz: 0.785 }); }
      this.curve('base', [[-1.0, 0.3, 1.5], [-1.9, 0.25, 1.75], [-2.7, 0.22, 1.35], [-3.05, 0.35, 0.9], [-2.9, 0.75, 0.85]], 14, (t) => 0.5 - t * 0.38, (t) => 0.48 - t * 0.36, (t, i) => (i % 5 === 0 ? G : i % 2 ? N : M));
      const nk = this.curve('base', [[0, 1.5, -0.2], [0, 2.1, -0.45], [0, 2.75, -0.3], [0, 3.3, 0.0]], 13, (t) => 0.86 - t * 0.26, (t) => 0.7 - t * 0.18, (t, i) => (i % 2 ? N : M)); for (let i = 0; i < 12; i++) this.part('base', 0.5 - i * 0.012, 0.13, 0.1, i % 2 ? H : G, 0, nk[i].y + 0.05, nk[i].z + 0.4 - i * 0.012, { rx: -0.12 });
      // the arms that hold the crown up, always
      for (const s of [-1, 1]) { this.part('base', 0.34, 0.3, 0.4, G, s * 0.5, 2.75, -0.2, { rz: s * 0.4 }); this.curve('base', [[s * 0.5, 2.78, -0.2], [s * 1.2, 2.92, 0.0], [s * 1.68, 3.2, 0.08], [s * 1.66, 3.5, 0.06], [s * 1.3, 4.25, 0.02], [s * 0.9, 5.02, 0.02]], 17, (t) => 0.27 - t * 0.14, (t) => 0.27 - t * 0.14, (t, i) => (i === 8 || i === 9 || i === 2 || i === 15 ? G : 0xcbb79a)); for (let f = 0; f < 4; f++) this.part('base', 0.18, 0.035, 0.035, 0xcbb79a, s * 0.78, 5.06 + (f - 1.5) * 0.05, 0.05 + f * 0.03, { rz: s * 0.4 }); }
      const cr = this.fixed('base', 0, 5.12, 0.02, 0.22, 0, 0); for (let i = 0; i < 7; i++) { const a = (i + 0.5) / 7 * TAU; this.part(cr, 0.68, 0.2, 0.09, G, S(a) * 0.7, 0, C(a) * 0.7, { ry: a }); this.part(cr, 0.7, 0.04, 0.11, H, S(a) * 0.7, -0.1, C(a) * 0.7, { ry: a }); const b = i / 7 * TAU; this.part(cr, 0.12, 0.5, 0.1, H, S(b) * 0.76, 0.24, C(b) * 0.76, { ry: b }); this.part(cr, 0.13, 0.13, 0.13, hues[i], S(b) * 0.76, 0.54, C(b) * 0.76, { ry: b, rz: 0.785, glow: 1.6 }); }
    } else { // what is left: small, bare, both hands on a broken crown
      this.curve('base', [[1.05, 0.12, -0.7], [0.5, 0.14, -0.95], [-0.5, 0.16, -0.6], [-0.45, 0.18, 0.1], [0.3, 0.2, 0.15], [0.42, 0.45, -0.25], [0.12, 0.85, -0.32], [0, 1.22, 0.0]], 34, (t) => 0.1 + S(t * 2.6) * 0.2, (t) => 0.1 + S(t * 2.6) * 0.19, (t, i) => (i % 5 === 0 ? 0x6a6f92 : i % 2 ? 0x4a5078 : 0x3c426a));
      for (const s of [-1, 1]) this.curve('base', [[s * 0.13, 0.98, -0.12], [s * 0.42, 0.72, 0.2], [s * 0.3, 0.3, 0.62]], 8, (t) => 0.09 - t * 0.03, (t) => 0.09 - t * 0.03, 0xb8a48c);
      const cr = this.fixed('base', 0, 0.16, 0.86, 0.1, 0.2, 0); for (let i = 0; i < 5; i++) { const a = (i - 2) / 7 * TAU + Math.PI; this.part(cr, 0.34, 0.13, 0.06, G, S(a) * 0.36, 0, C(a) * 0.36, { ry: a }); this.part(cr, 0.07, 0.24, 0.06, D, S(a + 0.3) * 0.38, 0.14, C(a + 0.3) * 0.38, { ry: a }); }
      this.part('base', 0.3, 0.12, 0.06, G, 0.78, 0.07, 0.95, { ry: 0.7 });
    }
    // the face: a lion's, calm, with eyes like lightning
    const h = this.joint('head', 'base', 0, form ? 1.36 : 3.62, form ? 0.14 : 0.22); h.rotation.x = form ? 0.3 : 0.1; h.scale.setScalar(form ? 0.52 : 1); const T0 = form ? 0xb08c5a : 0xd9a85a;
    if (!form) { for (let i = 0; i < 7; i++) { const a = (i - 3) / 7 * TAU; const g = this.fixed('head', S(a) * 0.86, C(a) * 0.86, -0.32, 0, 0, -a); this.part(g, 0.46, 0.62, 0.08, K, 0, 0.02, 0); this.part(g, 0.42, 0.42, 0.09, K, 0, 0.32, 0, { rz: 0.785 }); this.part(g, 0.34, 0.5, 0.1, hues[i], 0, 0.02, 0.01); this.part(g, 0.3, 0.3, 0.11, hues[i], 0, 0.3, 0.01, { rz: 0.785 }); this.part(g, 0.05, 0.62, 0.13, H, 0, 0.1, 0.02); }
      for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; this.part('head', 0.16, 0.42 + (i % 2) * 0.14, 0.14, i % 2 ? D : G, S(a) * 0.56, C(a) * 0.56, -0.16, { rz: -a, rx: 0.25 }); } for (let i = 0; i < 18; i++) { const a = i / 18 * TAU; this.part('head', 0.14, 0.26, 0.14, i % 2 ? H : D, S(a) * 0.4, C(a) * 0.4, 0.0, { rz: -a }); } }
    else for (let i = 0; i < 9; i++) { const a = -1.6 + i / 8 * 3.2; this.part('head', 0.06, 0.12, 0.05, D, S(a) * 0.38, C(a) * 0.32, -0.1, { rz: -a }); }
    this.part('head', 0.68, 0.64, 0.46, T0, 0, 0.02, 0.04); this.part('head', 0.46, 0.18, 0.14, T0, 0, 0.27, 0.26); this.part('head', 0.2, 0.44, 0.2, form ? T0 : H, 0, 0.04, 0.34); for (const s of [-1, 1]) { this.part('head', 0.23, 0.22, 0.26, form ? T0 : H, s * 0.12, -0.2, 0.36); this.part('head', 0.25, 0.09, 0.12, form ? D : G, s * 0.2, 0.18, 0.31, { rz: s * (form ? -0.28 : 0.16) }); this.part('head', 0.17, 0.1, 0.05, K, s * 0.21, 0.08, 0.285); this.part('head', form ? 0.13 : 0.15, form ? 0.1 : 0.05, 0.04, E, s * 0.21, 0.08, 0.31, { glow: form ? 1.5 : 5 }); if (form) this.part('head', 0.05, 0.07, 0.03, K, s * 0.21, 0.07, 0.335); this.part('head', 0.2, 0.2, 0.09, form ? D : T0, s * 0.33, 0.36, -0.02, { rz: s * 0.4 }); }
    this.part('head', 0.2, 0.1, 0.08, K, 0, -0.08, 0.47); this.part('head', 0.03, 0.14, 0.04, K, 0, -0.19, 0.49); this.part('head', 0.28, 0.03, 0.04, K, 0, -0.29, 0.47); this.part('head', 0.32, 0.12, 0.26, T0, 0, -0.36, 0.28); if (!form) for (let i = 0; i < 5; i++) this.part('head', 0.09, 0.4 - Math.abs(i - 2) * 0.09, 0.09, i % 2 ? D : G, (i - 2) * 0.09, -0.58 + Math.abs(i - 2) * 0.04, 0.3);
  }
}

export const AUTHORITIES = { athoth: Athoth, eloaios: Eloaios, astaphaios: Astaphaios, yao: Yao, adonin: Adonin, sabaoth: Sabaoth, sabbataios: Sabbataios, yaldabaoth: Yaldabaoth };
export const SECOND = ['athoth', 'astaphaios', 'yaldabaoth']; // the three whose changed body is sketched too
// the size each is planned at next to a warden (2 units tall); to be tuned in its arena
export const SCALE = { athoth: 1.3, eloaios: 1.25, astaphaios: 1.3, yao: 1.2, adonin: 1.25, sabaoth: 1.25, sabbataios: 1.15, yaldabaoth: 1.15 };
