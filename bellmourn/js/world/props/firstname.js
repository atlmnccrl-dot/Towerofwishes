// Props for the first door: the Cathedral of the First Name (PROPOSAL: names and descriptions are proposals for the
// author). Not a church anybody prayed in: an office. White stone ruled like a page, line under line, each line
// numbered at its left edge; people of plaster standing in a queue that never moved; desks with their pens in a
// row; and, over the far end of the nave, the register itself, a wall of slots taller than a house, which fills
// from the top left while the First Shepherd still stands.
// Chalk, ink and a little old gold. Everything drawn here in code, 16 texels to the metre.
import * as THREE from '../../../vendor/three.module.min.js';
import { add, box, cyl, geo, solid, solidCircle } from '../kit.js';
import { cutout } from '../../engine/materials.js';
import * as T from '../../engine/textures.js';
import { once, worldMat, pix, put, part, floorGlow } from '../kit2.js';
import { glowSprite } from '../kit3.js';
import { glowM, bossOf, gameOf } from '../kit4.js';

export const DEEP = 0x07070c;
const TAU = Math.PI * 2;
const tex = (key, W, H, draw) => { const t = pix(key, W, H, draw, true); t.userData.worldSize = [W / 16, H / 16]; return t; };
const grey = (v, w = 0) => { const k = Math.max(0, Math.min(255, Math.round(v))); return `rgb(${k},${Math.max(0, k - 3 - w)},${Math.max(0, k - 9 - w * 2)})`; };
// the floor: chalk slabs two metres by one and a half, ruled in ink (a line every half metre), the lines' numbers as ticks
const pageTex = () => tex('fn-page', 64, 48, (g, W, H) => {
  const R = T.rng(8101); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const ex = x % 32, ey = y % 24; let v = 148 + Math.floor(R() * 3) * 3 + ((Math.floor(x / 32) * 7 + Math.floor(y / 24) * 5) % 4) * 5; if (ex === 0 || ey === 0) v = 92; else if (ex === 1 || ey === 1) v += 14; // (a white floor, in shade: everything written on it is brighter)
    g.fillStyle = grey(v); g.fillRect(x, y, 1, 1);
  }
  for (let y = 6; y < H; y += 8) { g.fillStyle = 'rgba(90,60,54,0.3)'; g.fillRect(0, y, W, 1); g.fillStyle = 'rgba(120,40,34,0.6)'; g.fillRect(3, y - 3, 1, 3); g.fillRect(5, y - 3, 1 + (y >> 3) % 3, 1); }
  for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(60,50,56,${0.15 + R() * 0.25})`; g.fillRect((R() * W) | 0, (R() * H) | 0, 1 + (R() * 3 | 0), 1); }
});
const wallTex = () => tex('fn-wall', 48, 48, (g, W, H) => {
  const R = T.rng(8102); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const row = Math.floor(y / 12), ex = (x + (row % 2) * 12) % 24, ey = y % 12; let v = 196 + ((row * 5 + Math.floor((x + (row % 2) * 12) / 24) * 3) % 4) * 6 + Math.floor(R() * 2) * 4; if (ex === 0 || ey === 0) v = 128; else if (ey === 1) v += 18; g.fillStyle = grey(v, 2); g.fillRect(x, y, 1, 1); }
});
const lam = (key, t, o = {}) => once('fn' + key, () => worldMat(new THREE.MeshLambertMaterial(o), t));
export const W = {
  page: () => lam('page', pageTex()), wall: () => lam('wall', wallTex()),
  chalk: () => once('fn-chalk', () => cutout(new THREE.MeshLambertMaterial({ color: 0xd8d2c4 }))), shade: () => once('fn-shade', () => cutout(new THREE.MeshLambertMaterial({ color: 0x9a948c }))),
  face: () => once('fn-face', () => cutout(new THREE.MeshLambertMaterial({ color: 0xf0eadc, emissive: 0x2e2a26 }))), ink: () => once('fn-ink', () => cutout(new THREE.MeshLambertMaterial({ color: 0x241c22 }))), wood: () => once('fn-wood', () => cutout(new THREE.MeshLambertMaterial({ color: 0x3a2a24 }))),
  gold: () => once('fn-gold', () => cutout(new THREE.MeshPhongMaterial({ color: 0xb8904a, specular: 0xffe6b0, shininess: 60, emissive: 0x1e1406 }))),
};

// a square pier of chalk, reeded, its cap a stack of blank tablets; a few filed tablets hang down its face
export function pier(ctx, x, z, h = 6, o = {}) {
  const c = W.chalk(), s = W.shade(), g = W.gold(); const P = (key, m, px, y, pz, sx, sy, sz, ry = 0) => put(ctx, 'fn' + key, m, x + px, y, z + pz, sx, sy, sz, ry);
  P('b', s, 0, 0.25, 0, 1.3, 0.5, 1.3); P('b', g, 0, 0.54, 0, 1.12, 0.08, 1.12); P('b', c, 0, 0.5 + h / 2, 0, 0.8, h, 0.8); for (const [a, b] of [[-0.28, 0.42], [0, 0.42], [0.28, 0.42], [0.42, -0.28], [0.42, 0], [0.42, 0.28]]) P('b', s, a, 0.6 + h / 2, b, 0.1, h - 0.4, 0.1);
  for (let i = 0; i < 3; i++) P('b', i % 2 ? c : s, 0, h + 0.62 + i * 0.22, 0, 1.0 + i * 0.16, 0.18, 1.0 + i * 0.16);
  if (o.tags !== false) for (let i = 0; i < 4; i++) { const y = 1.5 + i * 0.95 + ((x * 3 + z) % 3) * 0.1; tag(ctx, x + (i % 2 ? 0.2 : -0.2), y, z + 0.5, 0); tag(ctx, x + 0.5, y + 0.4, z + (i % 2 ? 0.2 : -0.2), Math.PI / 2); }
  solidCircle(ctx, x, z, 0.62, h);
}
// a filed name: a small tablet with its lower right corner notched off, three lines on it (part of the wall it hangs on)
export function tag(ctx, x, y, z, ry = 0, s = 1) {
  const c = Math.cos(ry), n = Math.sin(ry); const P = (m, lx, ly, sx, sy, off = 0) => put(ctx, 'fnt', m, x + lx * c * s + off * n, y + ly * s, z - lx * n * s + off * c, sx * s, sy * s, 0.06, ry);
  P(W.chalk(), -0.03, 0, 0.24, 0.42); P(W.chalk(), 0.12, 0.06, 0.08, 0.3); for (let i = 0; i < 3; i++) P(W.ink(), -0.02, 0.1 - i * 0.1, 0.18 - i * 0.03, 0.03, 0.04);
}
// a wall of chalk blocks between two points of the grid; o.low for the near sides, so the camera sees over it
export function wall(ctx, x0, z0, x1, z1, h) {
  const w = x1 - x0, d = z1 - z0; add(ctx, box(w, h, d), W.wall(), (x0 + x1) / 2, h / 2, (z0 + z1) / 2); add(ctx, box(w + 0.16, 0.16, d + 0.16), W.gold(), (x0 + x1) / 2, h + 0.08, (z0 + z1) / 2, { cast: false }); solid(ctx, x0, z0, x1, z1, h);
}
// The queue: people of plaster, one behind the other, each with a blank tablet on their chest and no face to speak
// of. Not statues of anyone: moulds. Every so often one place in the line is empty, and there are footprints in it.
export function queue(ctx, x, z, n, ry, o = {}) {
  const s = Math.sin(ry), c = Math.cos(ry), R = T.rng(8110 + Math.round(x * 7 + z)); const gap = o.gap ?? 1.3;
  for (let i = 0; i < n; i++) {
    const px = x + s * i * gap, pz = z + c * i * gap; const h = 1.45 + R() * 0.35; const empty = i === (o.empty ?? -1); const m = i % 3 ? W.chalk() : W.shade(); const a = ry + (R() - 0.5) * 0.2;
    const P = (mm, lx, y, lz, sx, sy, sz, rx = 0) => put(ctx, 'fnq', mm, px + lx * Math.cos(a) + lz * Math.sin(a), y, pz - lx * Math.sin(a) + lz * Math.cos(a), sx, sy, sz, a, rx);
    P(W.shade(), 0, 0.06, 0, 0.62, 0.12, 0.62); if (empty) { for (const q of [-0.12, 0.12]) P(W.ink(), q, 0.13, 0.02, 0.13, 0.02, 0.3); continue; }
    P(m, 0, 0.12 + h * 0.24, 0, 0.4, h * 0.48, 0.32); P(m, 0, h * 0.68, 0.01, 0.62, h * 0.24, 0.32); P(W.shade(), 0, h * 0.85, 0.02, 0.14, 0.1, 0.14); P(W.face(), 0, h * 0.98, 0.07, 0.27, 0.28, 0.27, 0.35); for (const q of [-1, 1]) P(m, q * 0.36, h * 0.56, 0.04, 0.12, h * 0.42, 0.16);
    P(W.chalk(), 0, h * 0.62, 0.21, 0.24, 0.32, 0.05); P(W.gold(), 0, h * 0.8, 0.19, 0.03, 0.12, 0.04);
    solidCircle(ctx, px, pz, 0.34, 1.5);
  }
}
// a clerk's desk: sloped top, a page on it, a pen standing in its well, a stool behind
export function desk(ctx, x, z, ry = 0, o = {}) {
  const P = (gg, m, lx, ly, lz, oo) => part(ctx, gg, m, x, z, ry, lx, ly, lz, oo); const w = W.wood(), k = W.ink();
  P(box(1.3, 0.9, 0.1), w, 0, 0.45, 0.34); for (const s of [-1, 1]) P(box(0.1, 0.9, 0.7), w, s * 0.6, 0.45, 0); P(box(1.4, 0.08, 0.86), w, 0, 0.98, 0, { rx: -0.22 }); P(box(0.8, 0.03, 0.55), W.chalk(), 0, 1.04, 0.02, { rx: -0.22, cast: false }); for (let i = 0; i < 4; i++) P(box(0.6 - (i % 2) * 0.12, 0.02, 0.03), k, -0.04, 1.075 - i * 0.024, -0.16 + i * 0.11, { rx: -0.22, cast: false });
  P(box(0.1, 0.1, 0.1), W.gold(), 0.56, 1.05, 0.1); P(box(0.03, 0.42, 0.03), W.chalk(), 0.56, 1.26, 0.1, { rz: -0.2 }); P(box(0.4, 0.5, 0.4), w, 0, 0.25, -0.75);
  if (o.lamp) { P(box(0.12, 0.2, 0.12), glowM(0xffe2a8, 2.2), -0.56, 1.18, 0.1, { cast: false }); glowSprite(ctx, x, 1.3, z, 1.5, 0xffd890, 0.45); ctx.lights.push({ x, y: 1.9, z, color: 0xffdca0, intensity: 3, dist: 6, flicker: 0.05 }); }
  solidCircle(ctx, x, z, 0.6, 1.2);
}
// a pillar of light with no flame in it: a tall slot of glow in a chalk post
export function post(ctx, x, z, h = 2.4) {
  put(ctx, 'fnp', W.shade(), x, 0.15, z, 0.7, 0.3, 0.7); put(ctx, 'fnp', W.chalk(), x, h / 2, z, 0.34, h, 0.34); put(ctx, 'fnp', W.gold(), x, h + 0.06, z, 0.5, 0.12, 0.5);
  for (const [a, b, w, d] of [[0, 0.18, 0.12, 0.03], [0.18, 0, 0.03, 0.12]]) add(ctx, box(w, h * 0.55, d), glowM(0xffe6b4, 1.9), x + a, h * 0.58, z + b, { cast: false }); glowSprite(ctx, x, h * 0.6, z, 2, 0xffdca0, 0.4); floorGlow(ctx, x, z, 4, 4, 0xffdca0, 0.2);
  ctx.lights.push({ x, y: h * 0.8, z, color: 0xffe2b0, intensity: 4, dist: 7.5, flicker: 0.02 }); solidCircle(ctx, x, z, 0.32, h);
}
// the great ring over the register: a dial with no hands, a tablet at each of its twenty-four places
export function dial(ctx, x, y, z, R = 2.6) {
  const n = 24; for (let i = 0; i < n; i++) { const a = i / n * TAU; put(ctx, 'fnd', W.gold(), x + Math.sin(a) * R, y + Math.cos(a) * R, z, TAU * R / n + 0.04, 0.22, 0.24, 0, 0, -a); put(ctx, 'fnd', W.chalk(), x + Math.sin(a) * (R - 0.42), y + Math.cos(a) * (R - 0.42), z, 0.16, 0.36, 0.1, 0, 0, -a); }
}
// THE REGISTER: the far wall of the nave, a grid of slots. Each filled slot is a lit name; it fills as the First
// Shepherd loses the fight (he is writing faster). When he falls the wall goes dark, and one place, the last, is
// left open and lit: room for one more name, and it is not going to be written by anybody else.
export function register(ctx, x0, z, x1, h, type = 'athoth') {
  const w = x1 - x0, cx = (x0 + x1) / 2; add(ctx, box(w, h, 1.0), W.wall(), cx, h / 2, z - 0.5); add(ctx, box(w - 0.6, h - 1.2, 0.1), W.ink(), cx, h / 2 + 0.2, z + 0.02, { cast: false }); add(ctx, box(w + 0.3, 0.3, 1.3), W.gold(), cx, h + 0.15, z - 0.5);
  solid(ctx, x0, z - 1, x1, z + 0.3, h);
  const cols = Math.floor((w - 1) / 0.46), rows = Math.floor((h - 1.7) / 0.44), N = cols * rows; const mesh = new THREE.InstancedMesh(geo('fn-slot', () => new THREE.BoxGeometry(0.26, 0.3, 0.06)), once('fn-slotM', () => new THREE.MeshBasicMaterial({ fog: false })), N); mesh.frustumCulled = false; ctx.group.add(mesh);
  const m = new THREE.Matrix4(), dark = new THREE.Color(0x2c2428), cold = new THREE.Color(0x4a3e3a), lit = new THREE.Color(0xffdf9a).multiplyScalar(1.25), new1 = new THREE.Color(0xfff4d8).multiplyScalar(2.4); const R = T.rng(8120); const gone = []; for (let i = 0; i < N; i++) gone.push(R() < 0.02);
  for (let i = 0; i < N; i++) { const c = i % cols, r = Math.floor(i / cols); m.makeTranslation(x0 + 0.72 + c * 0.46, h - 0.85 - r * 0.44, z + 0.08); mesh.setMatrixAt(i, m); mesh.setColorAt(i, dark); }
  const last = N - 1; let n = -1, state = '', want = Math.round(N * 0.18), t = 0; const paint = (i) => mesh.setColorAt(i, gone[i] ? dark : i < n ? (i > n - 4 ? new1 : lit) : i === last ? new1 : dark);
  const glow = floorGlow(ctx, cx, z + 2.4, w, 5, 0xffdca0, 0.0); ctx.lights.push({ x: cx, y: 4, z: z + 1.6, color: 0xffe0a8, intensity: 6, dist: 13, flicker: 0.02 });
  ctx.anims.push({ update(dt) {
    t += dt; if (t < 0.06) return false; const step = t; t = 0; const b = bossOf(type), G = gameOf(); const down = G && ((G.world && G.world.reg && G.world.reg.boss.dead) || (type === 'athoth' && G.bossState === 'done'));
    if (down) { if (state !== 'down') { state = 'down'; } if (n !== 0) { const from = Math.max(0, n < 0 ? N : n), to = Math.max(0, from - Math.ceil(N * step / 2.2)); n = to; for (let i = to; i < from; i++) mesh.setColorAt(i, i === last ? new1 : cold); mesh.instanceColor.needsUpdate = true; } glow.material.color.setScalar(0.12); return false; }
    want = Math.round(N * (b ? 0.18 + 0.8 * (1 - b.hp / b.maxHp) : 0.18)); if (n !== want) { const o = Math.max(0, n); if (n < 0) { n = want; for (let i = 0; i < N; i++) paint(i); } else { n = Math.min(want, n + Math.max(1, Math.round((want - n) * 0.08))); for (let i = Math.max(0, o - 5); i <= Math.min(last, n); i++) paint(i); } mesh.instanceColor.needsUpdate = true; }
    glow.material.color.set(0xffdca0).multiplyScalar(0.12 + 0.3 * n / N); return false;
  } });
  return { N, last: { x: x0 + 0.72 + (cols - 1) * 0.46, y: h - 0.85 - (rows - 1) * 0.44, z: z + 0.1 } };
}
// a door standing in the air: a frame of dark stone round a slot of light (the seven doors behind the Bell)
export function doorFrame(ctx, x, y, z, ry, s, lit) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); ctx.group.add(g); const B = (w, h, d, m, a, b) => { const q = new THREE.Mesh(box(w, h, d), m); q.position.set(a, b, 0); g.add(q); return q; };
  const f = lit ? W.chalk() : W.ink(); B(0.4, 4, 0.5, f, -1.1, 2); B(0.4, 4, 0.5, f, 1.1, 2); B(2.9, 0.45, 0.6, f, 0, 4.2); B(2.9, 0.3, 0.9, f, 0, -0.15); const l = B(1.8, 3.9, 0.06, lit ? glowM(0xffe6b8, 1.7) : glowM(0x14121c, 1), 0, 2); if (lit) glowSprite(ctx, x, y + 2 * s, z, 5 * s, 0xffdca0, 0.5); return { g, l };
}
void cyl;
