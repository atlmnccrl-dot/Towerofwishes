// The Authorities (docs/transition/BOSSES.md): the seven who run the Sevenfold Prison. This file holds the first,
// Athoth, the First Shepherd, and the nameless tablets and freed voices of its cathedral.
//
// A body here is several hundred small boxes on some thirty joints. fuse() pours the boxes of each joint into one
// mesh per material as the body is built, so what the baker (bake.js) moves every frame is a few dozen pieces.
// Same surface as every beast (beasts2.js Beast): faces +Z, animate(e, t, dt) poses it from e.anim / e.animT / e.atk.
// PROPOSAL: every look here is original (the approved concept bodies of prototype/authorities.js).
import * as THREE from '../../vendor/three.module.min.js';
import { Beast, clamp01, ease, mixP } from './beasts2.js';

const TAU = Math.PI * 2, S = Math.sin, C = Math.cos, V = (x, y, z) => new THREE.Vector3(x, y, z);
const UP = V(0, 1, 0), M4 = new THREE.Matrix4(), N3 = new THREE.Matrix3(), P3 = V(0, 0, 0);
const dice = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

// ------------------------------------------------------------------ one mesh per joint and material
const fused = new Map();
function pourGroup(key, list) {
  if (fused.has(key)) return fused.get(key);
  let nv = 0, ni = 0; for (const m of list) { nv += m.geometry.attributes.position.count; ni += m.geometry.index.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), idx = new Uint16Array(ni); let v = 0, k = 0;
  for (const m of list) {
    m.updateMatrix(); N3.getNormalMatrix(m.matrix); const g = m.geometry, P = g.attributes.position, N = g.attributes.normal;
    for (let i = 0; i < g.index.count; i++) idx[k++] = g.index.getX(i) + v;
    for (let i = 0; i < P.count; i++, v++) { P3.fromBufferAttribute(P, i).applyMatrix4(m.matrix).toArray(pos, v * 3); P3.fromBufferAttribute(N, i).applyMatrix3(N3).normalize().toArray(nor, v * 3); }
  }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); G.setIndex(new THREE.BufferAttribute(idx, 1));
  fused.set(key, G); return G;
}
function fuse(rig, name) {
  const by = new Map(); let n = 0;
  for (const m of rig.parts) { if (m.userData.live) continue; const k = m.parent.uuid + '|' + m.material.uuid + (m.castShadow ? 's' : ''); if (!by.has(k)) by.set(k, []); by.get(k).push(m); }
  const keep = new Set(rig.parts);
  for (const list of by.values()) {
    const id = n++; if (list.length < 2) continue; const a = list[0];
    const M = new THREE.Mesh(pourGroup(name + ':' + id, list), a.material); M.castShadow = a.castShadow; a.parent.add(M);
    for (const m of list) { m.parent.remove(m); keep.delete(m); } keep.add(M);
  }
  rig.parts = [...keep];
}

class Authority extends Beast {
  constructor(look) { super(look); this.baseY = 0; this.joint('base', null, 0, 0, 0); this.at0 = { base: V(0, 0, 0) }; }
  // a joint at a point of the body (the concept's coordinates: feet at 0, facing +Z)
  jAt(name, parent, x, y, z) { const p = this.at0[parent]; this.at0[name] = V(x, y, z); return this.joint(name, parent, x - p.x, y - p.y, z - p.z); }
  // a box in body coordinates, hung on a joint
  bx(j, w, h, d, c, x, y, z, o) { const p = this.at0[j]; return this.part(j, w, h, d, c, x - p.x, y - p.y, z - p.z, o); }
  seg(j, a, b, w, h, c, o = {}) {
    const L = a.distanceTo(b); const m = this.bx(j, w, h, Math.round(L * (o.over || 1.08) * 1000) / 1000, c, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2, o);
    const d = b.clone().sub(a).normalize(); m.quaternion.setFromRotationMatrix(M4.lookAt(b, a, Math.abs(d.y) > 0.97 ? V(0, 0, 1) : UP)); return m;
  }
  curve(j, pts, n, w, h, c, o = {}) {
    const P = new THREE.CatmullRomCurve3(pts.map((p) => V(...p))).getSpacedPoints(n);
    for (let i = 0; i < n; i++) { const t = i / (n - 1); this.seg(j, P[i], P[i + 1], w(t), h(t), typeof c === 'function' ? c(t, i) : c, o); }
    return P;
  }
  hoop(j, R, n, w, h, d, c, o = {}) { for (let i = 0; i < n; i++) { const a = i / n * TAU; this.bx(j, w, h, d, c, S(a) * R, o.y || 0, C(a) * R, { ry: a }); } }
}

// ------------------------------------------------------------------ Athoth, the First Shepherd
// A hierophant in a robe made of every name it has handed out; a long porcelain sheep's face, horns curling out like
// two questions; a blank tablet in one hand, in the other a crook with a gold weight hanging from it. In the last
// stage the mask splits in two and the robe falls: a spine and nine pairs of ribs, open like the gate of a fold.
const PORC = 0xe9e4da, BONE = 0xb9ae9c, INK = 0x2b2630, RED = 0x9a2f3c, GOLD = 0xd9a94e, WHITE = 0xf4f0e6, LIT = 0xffe2a0;
class Athoth extends Authority {
  constructor(look) {
    super(look); this.split = 0; this.swing = 0; this.swingV = 0;
    this.whole = this.jAt('whole', 'base', 0, 0, 0); this.open = this.jAt('open', 'base', 0, 0, 0); this.open.visible = false;
    this._robed(dice(7)); this._ribbed(dice(11));
    fuse(this, 'athoth');
    this.j.head.add(this.hand); this.hand.position.set(0, 0.2, 0);
  }
  tiers(j, list, r) {
    for (const [R0, n, y, h, jn] of list) {
      const J = jn || j; this.hoop(J, R0 * 0.8, 10, R0 * 0.55, h, 0.1, INK, { y: y + h / 2 });
      for (let i = 0; i < n; i++) {
        const a = (i + r() * 0.3) / n * TAU, x = S(a) * R0, z = C(a) * R0, dy = r() * 0.09, c = r() > 0.55 ? PORC : BONE;
        this.bx(J, R0 * 0.3, h, 0.05, c, x, y + h / 2 - dy, z, { ry: a, rx: -0.09 * C(a), rz: 0.05 * (r() - 0.5) });
        for (let k = 0; k < 3; k++) { const lit = r() > 0.93; this.bx(J, R0 * (0.1 + r() * 0.1), 0.025, 0.02, lit || r() > 0.88 ? LIT : INK, x * 1.04, y + h * (0.32 + k * 0.17) - dy, z * 1.04, { ry: a, glow: lit ? 2.5 : 0 }); }
        this.bx(J, 0.025, 0.12, 0.025, RED, x * 0.99, y + h - dy + 0.04, z * 0.99);
      }
    }
  }
  _robed(r) {
    this.jAt('hem', 'whole', 0, 0, 0); this.jAt('skirt', 'hem', 0, 0.98, 0); this.jAt('torso', 'skirt', 0, 1.42, 0);
    this.tiers('hem', [[1.06, 17, 0.05, 0.62], [0.92, 15, 0.52, 0.6], [0.77, 13, 0.98, 0.58, 'skirt'], [0.62, 11, 1.42, 0.52, 'torso'], [0.48, 9, 1.8, 0.44, 'torso']], r);
    const top = 2.15;
    for (let k = 0; k < 5; k++) for (const s of [-1, 1]) this.curve('torso', [[s * 0.06, top + 0.32 - k * 0.07, -0.3], [s * (0.62 - k * 0.03), top + 0.2 - k * 0.12, -0.12], [s * (0.6 - k * 0.04), top - 0.05 - k * 0.13, 0.3], [s * 0.14, top - 0.12 - k * 0.12, 0.5 - k * 0.02]], 9, () => 0.06, () => 0.085, k % 2 ? BONE : WHITE);
    this.bx('torso', 0.5, 0.6, 0.4, INK, 0, top - 0.02, 0.02); this.bx('torso', 0.09, 0.95, 0.05, RED, 0, top - 0.45, 0.6, { rx: -0.1 }); this.bx('torso', 0.2, 0.2, 0.05, GOLD, 0, top - 0.08, 0.6, { rz: 0.78 });
    this.jAt('head', 'torso', 0, 2.87, 0.3); this.bx('head', 0.2, 0.62, 0.22, BONE, 0, 2.45, 0.12, { rx: 0.35 });
    this.jAt('faceR', 'head', 0, 2.87, 0.3); this.jAt('faceL', 'head', 0, 2.87, 0.3); this.half('faceR', 1); this.half('faceL', -1);
    for (let i = 0; i < 15; i++) { const a = -1.7 + i / 14 * 3.4; this.part('head', 0.2, 0.2, 0.2, i % 2 ? WHITE : PORC, S(a) * 0.27, 0.26 + C(a) * 0.17, -0.12, { rz: a, ry: a }); }
    // the light behind the mask, seen when it begins to part
    this.leak = []; for (let i = 0; i < 5; i++) { const m = this.part('head', 0.05, 0.62 - Math.abs(i - 2) * 0.12, 0.05, LIT, (i - 2) * 0.05, -0.06, 0.24, { glow: 3.4 }); m.userData.live = true; m.visible = false; this.leak.push(m); }
    // the arms: one offers a blank name, one holds the crook and its weight
    for (const s of [1, -1]) {
      const n = s > 0 ? 'R' : 'L'; const E = s > 0 ? [0.98, 1.72, 0.62] : [-0.95, 1.9, 0.55], H = s > 0 ? [0.72, 1.62, 1.22] : [-1.18, 2.05, 0.95];
      this.jAt('arm' + n, 'torso', s * 0.44, 2.2, 0.1); this.jAt('fore' + n, 'arm' + n, ...E);
      this.curve('arm' + n, [[s * 0.44, 2.2, 0.1], [(s * 0.44 + E[0]) / 2 + s * 0.08, (2.2 + E[1]) / 2 + 0.03, (0.1 + E[2]) / 2], E], 5, (t) => 0.2 - t * 0.05, (t) => 0.26 - t * 0.08, WHITE);
      this.curve('fore' + n, [E, [(E[0] + H[0]) / 2, (E[1] + H[1]) / 2 - 0.02, (E[2] + H[2]) / 2], H], 4, (t) => 0.14 - t * 0.05, (t) => 0.17 - t * 0.08, BONE);
      for (let f = 0; f < 4; f++) this.bx('fore' + n, 0.028, 0.03, 0.2, PORC, H[0] + (f - 1.5) * 0.05, H[1] - 0.02, H[2] + 0.12);
      for (let k = 0; k < 3; k++) this.bx('arm' + n, 0.03, 0.34, 0.16, k % 2 ? PORC : BONE, s * (0.6 + k * 0.13), 1.9 - k * 0.07, 0.24 + k * 0.13); // slips of names hang from the sleeve
    }
    this.jAt('slab', 'foreR', 0.72, 1.7, 1.26); this.bx('slab', 0.3, 0.42, 0.045, LIT, 0.72, 1.88, 1.3, { glow: 1.5, rx: -0.15 }); this.bx('slab', 0.36, 0.48, 0.03, GOLD, 0.72, 1.88, 1.275, { rx: -0.15 });
    this.jAt('crook', 'foreL', -1.2, 2.05, 0.98); this.seg('crook', V(-1.2, 0, 0.98), V(-1.2, 3.3, 0.98), 0.075, 0.075, 0x6a4a30);
    const hook = []; for (let i = 0; i <= 10; i++) { const a = i / 10 * 4.3; hook.push([-1.62 + C(a) * 0.42, 3.3 + S(a) * 0.5, 0.98]); } this.curve('crook', hook, 14, () => 0.09, () => 0.09, (t, i) => (i % 4 ? GOLD : WHITE));
    this.jAt('weight', 'crook', -1.62, 3.72, 0.98); this.seg('weight', V(-1.62, 3.72, 0.98), V(-1.62, 2.3, 0.98), 0.025, 0.025, GOLD);
    for (let i = 0; i < 12; i++) { const a = (i + 0.5) / 12 * TAU; this.bx('weight', 0.16, 0.09, 0.12, GOLD, -1.62 + S(a) * 0.27, 2.05 + C(a) * 0.27, 0.98, { rz: -a }); }
    this.bx('weight', 0.4, 0.4, 0.07, 0x7a5a2a, -1.62, 2.05, 0.98); this.bx('weight', 0.17, 0.27, 0.1, WHITE, -1.62, 2.05, 1.0);
    this.j.crook.add(this.tip); this.tip.position.set(-0.3, 1.6, 0);
  }
  // half of the mask: a long sheep's face, an eye with a bar of a pupil, an ear, a horn
  half(j, s) {
    const g = this.j[j]; const P = (w, h, d, c, x, y, z, o) => this.part(g, w, h, d, c, x, y, z, o);
    P(0.2, 0.42, 0.4, PORC, s * 0.1, 0.12, 0); P(0.155, 0.62, 0.26, WHITE, s * 0.075, -0.24, 0.16, { rx: -0.2 }); P(0.12, 0.13, 0.22, BONE, s * 0.06, -0.55, 0.25, { rx: -0.2 }); P(0.04, 0.03, 0.02, INK, s * 0.05, -0.5, 0.375);
    P(0.14, 0.085, 0.03, INK, s * 0.135, 0.06, 0.225, { rz: s * -0.12 }); P(0.115, 0.045, 0.02, LIT, s * 0.135, 0.06, 0.245, { glow: 4, rz: s * -0.12 }); P(0.03, 0.05, 0.02, INK, s * 0.135, 0.06, 0.258);
    P(0.02, 0.34, 0.02, GOLD, s * 0.1, -0.2, 0.302, { rx: -0.2 }); P(0.34, 0.12, 0.09, BONE, s * 0.36, 0, -0.05, { rz: s * -0.55 }); P(0.24, 0.06, 0.04, RED, s * 0.36, 0, 0, { rz: s * -0.55 });
    const pts = []; for (let i = 0; i <= 12; i++) { const a = -0.6 + i / 12 * TAU * 1.3, q = 0.52 * (1 - i / 12 * 0.7); pts.push(V(s * (0.44 + C(a + 1.5) * q * 0.95), 0.2 + S(a + 1.5) * q, -0.12 + i * 0.032)); }
    const L = new THREE.CatmullRomCurve3(pts).getSpacedPoints(24);
    for (let i = 0; i < 24; i++) { const t = i / 23, a = L[i], b = L[i + 1]; const m = P(0.2 * (1 - t * 0.68), 0.2 * (1 - t * 0.68), Math.round(a.distanceTo(b) * 1.08 * 1000) / 1000, i % 3 === 2 ? 0x7d7060 : BONE, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); m.quaternion.setFromRotationMatrix(M4.lookAt(b, a, UP)); }
  }
  _ribbed(r) {
    this.jAt('low', 'open', 0, 0, 0); this.tiers('low', [[0.62, 9, 0.1, 0.5], [0.5, 8, 0.55, 0.5]], r);
    this.jAt('spine', 'open', 0, 0.9, -0.1); this.curve('spine', [[0, 0.6, -0.1], [0, 1.4, -0.42], [0, 2.3, -0.35], [0, 3.1, 0.05]], 15, () => 0.2, () => 0.17, (t, i) => (i % 2 ? BONE : WHITE));
    for (let g = 0; g < 3; g++) for (const s of [-1, 1]) {
      const jn = 'rib' + g + (s > 0 ? 'R' : 'L'); this.jAt(jn, 'spine', s * 0.06, 0.95 + g * 0.75 + 0.25, -0.38);
      for (let q = 0; q < 3; q++) { const k = g * 3 + q; const y = 0.95 + k * 0.25, reach = 1.05 + S(k / 8 * Math.PI) * 0.75;
        this.curve(jn, [[s * 0.08, y, -0.38], [s * reach * 0.75, y + 0.36, -0.2], [s * reach, y + 0.2, 0.5], [s * reach * 0.62, y - 0.22, 1.05]], 11, (t) => 0.085 * (1.15 - t * 0.7), (t) => 0.11 * (1.15 - t * 0.7), (t, i) => (i % 5 === 4 ? GOLD : k % 2 ? PORC : WHITE)); }
    }
    this.jAt('orbit', 'spine', 0, 2.2, -0.35);
    for (let i = 0; i < 11; i++) { const a = i / 11 * TAU + 0.2, q = 1.55 + r() * 0.5; this.bx('orbit', 0.19, 0.34, 0.04, i % 3 ? PORC : LIT, S(a) * q, 1.0 + r() * 2.5, C(a) * q * 0.6 - 0.35, { ry: r(), rz: r() - 0.5, glow: i % 3 ? 0 : 1.6 }); }
    // the one tablet it has kept bound at its heart: a blank
    this.jAt('heart', 'spine', 0, 1.78, 0.02); this.bx('heart', 0.38, 0.56, 0.1, LIT, 0, 1.78, 0.02, { glow: 1.6, rz: 0.06 }); for (let k = 0; k < 3; k++) this.bx('heart', 0.46, 0.04, 0.16, RED, 0, 1.6 + k * 0.17, 0.02, { rz: 0.06 + (k - 1) * 0.1 });
    this.jAt('head2', 'spine', 0, 3.18, 0.2); this.jAt('half2R', 'head2', 0.24, 3.18, 0.2); this.jAt('half2L', 'head2', -0.24, 3.18, 0.2); this.half('half2R', 1); this.half('half2L', -1);
    for (let i = 0; i < 7; i++) this.part('head2', 0.05, 0.5 - Math.abs(i - 3) * 0.07, 0.05, LIT, (i - 3) * 0.075, -0.05, -0.05, { glow: 3 });
  }

  animate(e, t, dt) {
    this.time += dt; const tm = this.time; const a = e.anim; const third = e.phase >= 3 && !e.mini;
    // the turn into the last stage: the mask parts, the light comes out, then the robe is gone
    if (third && !e.dead) this.split = Math.min(1, this.split + dt / 1.25);
    const bare = third && this.split > 0.62; if (bare === this.whole.visible) { this.whole.visible = !bare; this.open.visible = bare; if (bare) this.pop = 1; }
    this.pop = Math.max(0, (this.pop || 0) - dt * 1.3);
    const sp = Math.min(1, this.speedOf(e) / 3); let P, rate = 8;
    P = bare ? this.poseOpen(e, a, t, tm, sp) : this.poseWhole(e, a, t, tm, sp);
    if (P.rate) { rate = P.rate; delete P.rate; }
    this.pose(P, dt, rate);
    // the weight on its chain follows late: a real pendulum, pushed by the way the body moves
    if (!bare) {
      const want = (e.vx || 0) * C(e.face) - (e.vz || 0) * S(e.face); this.swingV += (-this.swing * 14 - want * 0.6 - this.swingV * 0.7) * dt; this.swing += this.swingV * dt;
      const cr = this.j.crook.rotation; this.j.weight.rotation.set(-(cr.x + this.j.foreL.rotation.x + this.j.armL.rotation.x) + S(tm * 1.7) * 0.1, 0, clampA(this.swing + S(tm * 1.9) * 0.22, 1));
      this.j.weight.visible = !(e.phase >= 2 && !e.mini); // it hangs from the vault by then
      const k = third ? clamp01(this.split / 0.6) : 0; this.leak.forEach((m) => { m.visible = k > 0.05; m.scale.set(1 + k * 1.6, 0.6 + k * 0.9, 1); });
      this.j.faceR.rotation.z = -0.34 * k; this.j.faceL.rotation.z = 0.34 * k; this.j.faceR.position.x = 0.2 * k; this.j.faceL.position.x = -0.2 * k;
    } else {
      this.j.orbit.rotation.y = tm * 0.5; this.j.half2R.rotation.z = -0.34 - S(tm * 1.3) * 0.05 - this.pop * 0.5; this.j.half2L.rotation.z = 0.34 + S(tm * 1.3) * 0.05 + this.pop * 0.5;
      this.open.scale.setScalar(1 + this.pop * 0.18);
    }
  }
  poseWhole(e, a, t, tm, sp) {
    const br = S(tm * 1.3); const g = S(tm * 4.2) * sp;
    const REST = { hem: [0.06 * sp, 0, g * 0.05], skirt: [0.05 * sp, g * 0.05, -g * 0.04], torso: [0.04 + br * 0.015 + sp * 0.06, S(tm * 0.6) * 0.06, 0], head: [0.16 + br * 0.03, S(tm * 0.7) * 0.12, S(tm * 0.5) * 0.05], armR: [br * 0.05, 0, 0], foreR: [0, 0, 0], armL: [0, 0, 0], foreL: [0, 0, 0], crook: [0, 0, S(tm * 0.9) * 0.03], lift: 0.02 + br * 0.02 };
    const A = e.atk; const ph = this.atkPhase(e, t);
    if (a === 'crook') { // the crook laid down flat behind it, then dragged round in a great hook
      const W = { ...REST, torso: [0.1, -1.25, 0.1], hem: [0, -0.4, 0], skirt: [0, -0.3, 0], armL: [-0.5, -0.5, -0.3], foreL: [-0.2, 0, 0], crook: [1.35, 0, 0], head: [0.1, 0.9, 0], armR: [0.4, 0, 0.3] };
      const H = { ...REST, torso: [0.28, 1.15, -0.1], hem: [0, 0.3, 0], skirt: [0, 0.3, 0], armL: [-0.7, 0.6, 0.2], foreL: [-0.3, 0, 0], crook: [1.55, 0, 0], head: [0.2, -0.7, 0], armR: [0.7, 0, 0.5], rate: 26 };
      return ph.part === 'windup' ? mixP(REST, W, ease(clamp01(ph.k * 1.3))) : ph.part === 'strike' ? H : { ...mixP(H, REST, ease(ph.k)), rate: 9 };
    }
    if (a === 'tap') { // the crook lifted high, held a breath, and driven down
      const W = { ...REST, torso: [-0.3, 0.2, 0], head: [-0.25, 0, 0], armL: [-1.1, 0, -0.2], foreL: [-0.5, 0, 0], crook: [1.3, 0, 0], armR: [-0.3, 0, 0.5], lift: 0.22 };
      const H = { ...REST, torso: [0.42, -0.1, 0], head: [0.4, 0, 0], armL: [0.35, 0, 0], foreL: [0.25, 0, 0], crook: [-0.45, 0, 0], armR: [0.5, 0, 0.5], lift: -0.08, rate: 30 };
      return ph.part === 'windup' ? mixP(REST, W, ease(clamp01(ph.k * 1.25))) : ph.part === 'strike' ? H : { ...mixP(H, REST, ease(clamp01(ph.k * 1.2 - 0.2))), rate: 9 };
    }
    if (a === 'name') { // it holds the blank tablet up to the light, writes, turns it to the floor; then the crook tolls
      const W = { ...REST, torso: [-0.22, -0.25, 0], head: [-0.3, -0.35, 0.1], armR: [-1.35, 0, 0.1], foreR: [-0.5, 0, 0], slab: [0.3, 0, 0], armL: [0.1, 0, 0.1], lift: 0.3 };
      const D = { ...REST, torso: [0.35, 0.2, 0], head: [0.45, 0.1, 0], armR: [0.5, 0, 0.1], foreR: [0.3, 0, 0], slab: [1.2, 0, 0], armL: [-0.9, 0, -0.1], foreL: [-0.3, 0, 0], crook: [1.1, 0, 0], lift: 0.12 };
      const H = { ...REST, torso: [0.4, 0, 0], head: [0.5, 0, 0], armR: [0.4, 0, 0.4], armL: [0.3, 0, 0], crook: [-0.35, 0, 0], lift: -0.06, rate: 28 };
      if (ph.part === 'windup') return ph.k < 0.5 ? mixP(REST, W, ease(clamp01(ph.k * 3))) : mixP(W, D, ease(clamp01((ph.k - 0.5) * 2.6)));
      return ph.part === 'strike' ? H : { ...mixP(H, REST, ease(clamp01(ph.k * 1.6 - 0.5))), rate: 8 };
    }
    if (a === 'fling') { // slips torn off the sleeve and thrown
      const W = { ...REST, torso: [0, 0.9, 0], armR: [-0.4, 0.9, 0.5], foreR: [-0.6, 0.5, 0], head: [0.1, -0.6, 0] }; const H = { ...REST, torso: [0.12, -0.7, 0], armR: [-0.6, -0.9, 0], foreR: [0, -0.3, 0], head: [0.15, 0.4, 0], rate: 26 };
      return ph.part === 'windup' ? mixP(REST, W, ease(clamp01(ph.k * 1.3))) : ph.part === 'strike' ? H : { ...mixP(H, REST, ease(ph.k)), rate: 9 };
    }
    if (a === 'rows') { // both arms out, palms down: the page is ruled
      const W = { ...REST, torso: [-0.15, 0, 0], head: [-0.2, 0, 0], armR: [-0.7, 0.4, 0.8], foreR: [0, 0.5, 0], armL: [-0.7, -0.4, -0.8], foreL: [0, -0.5, 0], crook: [0.4, 0, 0], lift: 0.25 };
      const H = { ...REST, torso: [0.35, 0, 0], head: [0.4, 0, 0], armR: [0.3, 0.2, 0.9], armL: [0.3, -0.2, -0.9], crook: [0.2, 0, 0], rate: 22 };
      return ph.part === 'windup' ? mixP(REST, W, ease(clamp01(ph.k * 1.4))) : ph.part === 'strike' ? H : { ...mixP(H, REST, ease(ph.k)), rate: 8 };
    }
    if (a === 'roar') { const k = clamp01(t / 0.4), o = S(clamp01(t / 1.3) * Math.PI); return { ...REST, torso: [-0.25 * k, 0, S(t * 9) * 0.03 * o], head: [-0.5 * o + 0.1, 0, S(t * 7) * 0.08 * o], armR: [-1.0 * o, 0, 0.7 * o], armL: [-0.9 * o, 0, -0.5 * o], lift: 0.4 * o, skirt: [0, S(t * 5) * 0.1 * o, 0], rate: 12 }; }
    if (a === 'offer') { const k = ease(clamp01(t / 0.8)); return mixP(REST, { ...REST, torso: [0.2, 0, 0], head: [0.4, 0, 0], armR: [-0.35, 0, -0.1], foreR: [0, 0, 0] }, k); }
    if (a === 'bow') { const k = ease(clamp01(t / 0.8)); return mixP(REST, { ...REST, torso: [0.75, 0, 0], skirt: [0.2, 0, 0], head: [0.6, 0, 0], armR: [0.5, 0, 0.2], armL: [0.2, 0, 0], lift: -0.1 }, k); }
    if (a === 'hurt' || a === 'stagger') { const k = clamp01(t / 0.25); return { ...REST, torso: [-0.3 * k, 0.2, 0.2 * k], skirt: [0.1, 0, 0.1], head: [-0.4 * k, 0.3, 0.3 * k], armR: [0.6 * k, 0, 0.6 * k], armL: [0.3, 0, -0.4 * k], crook: [0.3, 0, 0.35 * k], lift: -0.14 * k, rate: 14 }; }
    if (a === 'die' || a === 'dieHard') { const k = ease(clamp01(t / 1.6)); return { ...REST, torso: [0.8 * k, 0, 0.1 * k], head: [0.7 * k, 0, 0.2 * k], skirt: [0.3 * k, 0, 0], armR: [0.6 * k, 0, 0.3], armL: [0.4 * k, 0, -0.2], crook: [0.9 * k, 0, 0.4 * k], lift: -0.5 * k, rate: 7 }; }
    return REST;
  }
  poseOpen(e, a, t, tm, sp) {
    const br = S(tm * 1.5); const wave = (g, s) => [0.05 * S(tm * 1.5 + g), s * (0.06 * S(tm * 1.5 + g * 0.8)), s * 0.04 * S(tm * 1.1 + g)];
    const ribs = (f) => { const o = {}; for (let g = 0; g < 3; g++) for (const s of [-1, 1]) o['rib' + g + (s > 0 ? 'R' : 'L')] = f(g, s); return o; };
    const REST = { ...ribs(wave), low: [0.08 * sp, 0, S(tm * 3) * 0.05 * sp], spine: [0.05 + br * 0.03 + sp * 0.1, S(tm * 0.8) * 0.08, 0], head2: [0.16 + br * 0.05, S(tm * 0.6) * 0.16, 0], heart: [0, S(tm) * 0.15, 0], lift: 0.12 + br * 0.06 };
    const wide = (k) => ribs((g, s) => [-0.1 * k, s * (0.75 + g * 0.08) * k, s * 0.22 * k]), shut = (k) => ribs((g, s) => [0.12 * k, s * -(0.62 + g * 0.05) * k, s * -0.05 * k]);
    const ph = this.atkPhase(e, t);
    if (a === 'clasp' || a === 'fold') { // the gate swings wide; the gate shuts
      const W = { ...REST, ...wide(1), spine: [-0.35, 0, 0], head2: [-0.4, 0, 0], lift: 0.5 }, H = { ...REST, ...shut(1), spine: [0.5, 0, 0], head2: [0.4, 0, 0], lift: 0, rate: 26 };
      return ph.part === 'windup' ? mixP(REST, W, ease(clamp01(ph.k * 1.4))) : ph.part === 'strike' ? H : { ...mixP(H, REST, ease(clamp01(ph.k * 1.3 - 0.3))), rate: 9 };
    }
    if (a === 'rows' || a === 'name' || a === 'fling') { // it bends back like a bow; the ribs run up the spine one after another; it falls forward
      const W = { ...REST, ...ribs((g, s) => [-0.5, s * 0.3, s * (0.5 - g * 0.12)]), spine: [-0.5, 0, 0], head2: [-0.6, 0, 0], lift: 0.7 }, H = { ...REST, ...ribs((g, s) => [0.5, s * -0.2, s * -0.2]), spine: [0.75, 0, 0], head2: [0.5, 0, 0], lift: -0.1, rate: 24 };
      return ph.part === 'windup' ? mixP(REST, W, ease(clamp01(ph.k * 1.4))) : ph.part === 'strike' ? H : { ...mixP(H, REST, ease(ph.k)), rate: 8 };
    }
    if (a === 'roar') { const o = S(clamp01(t / 1.3) * Math.PI); return { ...REST, ...wide(o), spine: [-0.4 * o, 0, S(t * 10) * 0.04 * o], head2: [-0.5 * o, 0, S(t * 8) * 0.1 * o], lift: 0.6 * o, rate: 12 }; }
    if (a === 'hurt' || a === 'stagger') { const k = clamp01(t / 0.25); return { ...REST, ...ribs((g, s) => [0.3 * k, s * 0.1, s * -0.6 * k]), spine: [0.45 * k, 0.2, 0.25 * k], head2: [0.5 * k, 0.3, 0.3 * k], lift: -0.3 * k, rate: 14 }; }
    if (a === 'die' || a === 'dieHard') { const k = ease(clamp01(t / 2)); return { ...REST, ...wide(1 - k * 0.4), ...ribs((g, s) => [0.5 * k, s * 0.9 * k, s * -(0.5 + g * 0.2) * k]), spine: [0.95 * k, 0, 0.12 * k], head2: [0.8 * k, 0, 0.2 * k], lift: -0.55 * k, rate: 6 }; }
    return REST;
  }
}
const clampA = (v, m) => Math.max(-m, Math.min(m, v));

// ------------------------------------------------------------------ a hanging name: a tablet on a chain from the vault
class NameTablet extends Beast {
  constructor(look) {
    super(look); this.baseY = 0; const r = dice(3);
    this.joint('base', null, 0, 0, 0); this.joint('chain', 'base', 0, 9, 0); this.joint('slab', 'chain', 0, -7.55, 0);
    for (let i = 0; i < 26; i++) this.part('chain', i % 2 ? 0.05 : 0.1, 0.26, i % 2 ? 0.1 : 0.05, 0x8a7446, 0, -0.14 - i * 0.26, 0);
    this.part('slab', 0.78, 1.12, 0.1, WHITE, 0, 0, 0); this.part('slab', 0.88, 0.1, 0.14, GOLD, 0, 0.58, 0); this.part('slab', 0.2, 0.2, 0.16, GOLD, 0, 0.7, 0, { rz: 0.785 });
    this.part('slab', 0.18, 0.18, 0.12, INK, 0.34, -0.5, 0); // the notch every tablet of the register has
    for (let k = 0; k < 6; k++) { const w = 0.3 + r() * 0.26; for (const z of [0.06, -0.06]) this.part('slab', w, 0.05, 0.02, k === 2 ? LIT : INK, -0.3 + w / 2, 0.36 - k * 0.14, z, { glow: k === 2 ? 3 : 0 }); }
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.72, 0.84, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(LIT).multiplyScalar(1.5), transparent: true, opacity: 0.6, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    this.ring.rotation.x = -Math.PI / 2; this.ring.position.y = 0.05; this.j.base.add(this.ring);
    fuse(this, 'nametablet'); this.shake = 0;
  }
  animate(e, t, dt) {
    this.time += dt; if (e.flash > 0 && !this.was) this.shake = 1; this.was = e.flash > 0; this.shake = Math.max(0, this.shake - dt * 1.6);
    const k = S(this.time * 1.1 + e.id) * 0.04 + S(this.time * 17) * 0.09 * this.shake; const down = ease(clamp01((e.age || 9) / 0.9));
    this.pose({ chain: [k * 0.7, 0, k], slab: [0, S(this.time * 0.8 + e.id) * 0.35, -k] }, dt, 16); this.j.chain.position.y = 9 + (1 - down) * 7;
    this.ring.rotation.z = this.time * 0.4; this.ring.material.opacity = e.dead ? 0 : 0.6;
    this.j.slab.visible = !e.dead;
  }
}

export function makeBeast8(look) {
  switch (look.rig) {
    case 'athoth': return new Athoth(look);
    case 'nametablet': return new NameTablet(look);
  }
  return null;
}
