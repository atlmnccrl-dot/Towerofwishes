// The title's vista: a rooftop at the edge of the city, and the Belfry over it. Built once, far from any level
// (VZ), shown only behind the title. Looking north from the ledge: the roofs of Bellmourn going down into the mist with
// their few lit windows, and past them the tower the whole game walks toward, its great cracked bell swinging in
// the open arches against the moon. The lens drifts; the bell swings; birds turn about the spire; now and then
// lightning. Everything still is merged into a handful of meshes (kit.js finishCtx).
import * as THREE from '../../vendor/three.module.min.js';
import * as K from './kit.js';
import { M } from '../engine/materials.js';
import * as T from '../engine/textures.js';
import { glowSprite, mistSheet } from './kit3.js';

export const VZ = -900;                       // the vista's place in the world
const LOW = -12;                              // the city's streets, below the ledge
const TX = 19.5, TZ = -52;                      // the Belfry
export const STAND = { x: 2.75, z: VZ - 0.1 }; // where the warden stands

const stone = '#3a4456', dark = '#262e3c', slate = '#1c2432';
const lathe = (pts, n = 24) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), n);

function belfry(ctx, anims) {
  const { box, cone, cyl, add, plane } = K; const W = 17, D = 7, H = 29, x = TX, z = TZ, F = z + D / 2; const lit = M.ashlar('#5a6880');
  // the shaft, stepped in twice, clasped by buttresses. Shallow: from this far below, the sky has to show through its top
  add(ctx, box(W + 4, 12, D + 4), M.ashlar(dark), x, 6, z); add(ctx, box(W, H, D), M.ashlar(stone), x, H / 2, z);
  for (const y of [12, 20, H]) add(ctx, box(W + 1.6, 0.8, D + 1.6), lit, x, y, z);
  const top = H + 14; for (const sx of [-1, 1]) { add(ctx, box(2.2, top + 1, D + 0.6), M.ashlar('#3c4860'), x + sx * (W / 2 - 0.4), (top + 1) / 2, z); add(ctx, box(1.0, top + 1, 1.0), lit, x + sx * (W / 2 + 0.6), (top + 1) / 2, F + 0.5); add(ctx, cone(1.7, 9, 4), M.slate(slate), x + sx * (W / 2 + 0.2), top + 5.6, z, { ry: Math.PI / 4 }); }
  // the face toward us: a rose, lit from within, over tall lancets
  add(ctx, plane(7.4, 7.4), M.decal(T.roseWindow(true), 1.5), x, 24.6, F + 0.06, { cast: false });
  for (const dx of [-3.6, 0, 3.6]) add(ctx, plane(1.8, 6.6), M.decal(T.lancet(true, 12, 42), 1.1), x + dx, 15.8, F + 0.06, { cast: false });
  // the open stage: a pointed arch's shoulders, a low balustrade, and through it the moon
  add(ctx, box(W + 2, 1.8, D + 1), M.ashlar(stone), x, top, z); for (const s of [-1, 1]) add(ctx, box(6.2, 1.2, D), M.ashlar(stone), x + s * 5.2, top - 2.2, z, { rz: s * -0.62 });
  for (let i = -5; i <= 5; i++) add(ctx, box(0.3, 0.9, 0.3), lit, x + i * 1.3, H + 0.8, F + 0.4); add(ctx, box(W - 2, 0.3, 0.6), lit, x, H + 1.3, F + 0.4);
  // the spire over it, and its cross
  add(ctx, box(W + 2.6, 0.9, D + 2.6), lit, x, top + 1.3, z); const sp = cone(W * 0.62, 32, 4); add(ctx, sp, M.slate('#2a3650'), x, top + 17.6, z, { ry: Math.PI / 4 });
  add(ctx, box(0.35, 6, 0.35), M.iron(), x, top + 36, z); add(ctx, box(2.6, 0.35, 0.35), M.iron(), x, top + 37, z);
  // the bell: bronze, cracked, the crack still warm
  const pivot = new THREE.Group(); pivot.position.set(x, top - 1.4, z); ctx.group.add(pivot);
  const bronze = new THREE.MeshPhongMaterial({ color: 0x7a5426, specular: 0xffc070, shininess: 18, emissive: 0x2a1606, side: THREE.DoubleSide });
  const s = 2.75; const prof = [[0, 0], [0.55, -0.02], [0.86, -0.16], [1.0, -0.46], [1.05, -1.0], [1.12, -1.58], [1.25, -2.18], [1.44, -2.68], [1.66, -3.05], [1.74, -3.2], [1.5, -3.14]].map(([r, y]) => [r * s, y * s - 0.6]);
  pivot.add(new THREE.Mesh(lathe(prof), bronze));
  const crack = M.glow(0xff7a28, 2.6); for (const [cx, cy, l, a] of [[0.5, -8.7, 2.0, 0.25], [0.95, -7.1, 1.7, -0.35], [0.45, -5.7, 1.6, 0.4]]) { const m = new THREE.Mesh(K.box(0.2, l, 0.2), crack); const r = 1.62 * s - (cy + 9.4) * 0.36; m.position.set(cx, cy, Math.sqrt(Math.max(0.1, r * r - cx * cx)) - 0.1); m.rotation.z = a; pivot.add(m); }
  const clap = new THREE.Group(); clap.position.y = -1; pivot.add(clap); const c1 = new THREE.Mesh(cyl(0.22, 0.22, 8, 6), M.iron()); c1.position.y = -4; clap.add(c1); const c2 = new THREE.Mesh(cyl(0.95, 0.7, 1.4, 8), M.iron()); c2.position.y = -8.8; clap.add(c2);
  K.add(ctx, box(W, 0.9, 1.0), M.wood('#36281c'), x, top - 1.2, z);
  let t = 0, last = 0; anims.push((dt, v) => { t += dt; const a = Math.sin(t * 0.78) * 0.3; pivot.rotation.z = a; clap.rotation.z = Math.sin(t * 0.78 - 0.55) * 0.14; const e = Math.sign(Math.cos(t * 0.78)); if (e !== last) { if (last && e < 0 && v.onToll) v.onToll(); last = e; } });
  // fires round the foot of the open stage, so the bell has a warm edge
  const fire = [glowSprite(ctx, x - 5.4, H + 2.4, F + 0.8, 7, 0xff8a30, 0.8), glowSprite(ctx, x + 5.4, H + 2.4, F + 0.8, 7, 0xff8a30, 0.8), glowSprite(ctx, x, 24.6, F + 1, 15, 0xff9a48, 0.32)];
  anims.push((dt, v) => { fire.forEach((f, i) => { f.material.opacity = 0.82 + 0.18 * Math.sin(v.t * (6 + i) + i * 2) * Math.sin(v.t * 3.1 + i); }); });
  add(ctx, box(0.8, 1.2, 0.8), M.glow(0xff9040, 2.2), x - 5.4, H + 1.6, F + 0.9, { cast: false }); add(ctx, box(0.8, 1.2, 0.8), M.glow(0xff9040, 2.2), x + 5.4, H + 1.6, F + 0.9, { cast: false });
}

// The city climbs toward the Belfry: each row stands on its own terrace, so every row's windows show over the roofs before it.
function city(rows) {
  const R = T.rng(1187); const tones = ['#46546c', '#3e4a62', '#4c5470', '#475066'];
  rows.forEach((ctx, row) => {
    const z = -14 - row * 7.4, half = 24 + row * 9; let x = -half;
    while (x < half) {
      const w = 5 + Math.floor(R() * 4), d = 5 + Math.floor(R() * 2), h = 6 + Math.floor(R() * 4); const cx = x + w / 2; x += w + 0.4 + R() * 1.6;
      if (row > 3 && Math.abs(cx - TX) < 13) continue;
      const hz = z + (R() - 0.5) * 2.4, alongX = R() < 0.55, rh = 3.4 + R() * 2.4;
      // what shows over the next row's ridge: a dormer in the slope, or a window high in the gable; some of them lit
      const warm = M.glow([0xff9a3c, 0xffb050, 0xff8428][Math.floor(R() * 3)], 1.15), F = hz + d / 2, on = R() < 0.62;
      if (alongX) { for (const q of w > 6 ? [-0.25, 0.25] : [0]) { const dx = cx + q * w; K.add(ctx, K.box(1.3, 1.5, 1.6), M.brick('#46546c'), dx, h + 1.1, F - 0.7); K.add(ctx, K.cone(1.15, 0.9, 4), M.slate('#2c3850'), dx, h + 2.25, F - 0.6, { ry: Math.PI / 4 }); K.add(ctx, K.box(0.62, 0.8, 0.06), on && R() < 0.75 ? warm : M.flat(0x10151f), dx, h + 1.1, F + 0.12, { cast: false }); } }
      else { K.add(ctx, K.box(0.8, 1.2, 0.08), on ? warm : M.flat(0x10151f), cx, h + 0.7, F + 0.05, { cast: false }); if (on && w > 6) for (const s of [-1, 1]) K.add(ctx, K.box(0.55, 0.8, 0.08), R() < 0.5 ? warm : M.flat(0x10151f), cx + s * w * 0.27, h - 0.9, F + 0.05, { cast: false }); }
      K.house(ctx, cx, hz, w, d, h, { tone: tones[Math.floor(R() * 4)], ridge: alongX ? 'x' : 'z', lit: 0.42, windowLights: false, roofTone: R() < 0.5 ? '#34425e' : '#2c3850', roofH: rh, style: false });
    }
  });
}
function skyline(ctx) {
  const R = T.rng(77);
  K.chapel(ctx, -23, -47, 10, 13, 17, { front: '+z', litRose: true, belfry: true }); K.chapel(ctx, 47, -44, 9, 12, 16, { front: '+z', litRose: true, belfry: true });
  // the skyline: spires and towers, one flat dark against the sky
  const far = M.flat(0x1a2230); for (let i = 0; i < 26; i++) { const x = -105 + i * 8.4 + R() * 5, h = 13 + R() * 20, w = 3 + R() * 5, z = -88 - R() * 26; K.add(ctx, K.box(w, h, w), far, x, h / 2, z, { cast: false }); K.add(ctx, K.cone(w * 0.75, w * (1.5 + R() * 2), 4), far, x, h + w * (0.75 + R()), z, { ry: Math.PI / 4, cast: false }); }
}

function ledge(ctx) {
  const { box, cone, add } = K; const st = M.ashlar('#465266'), dk = M.ashlar('#343e50');
  // the roof's edge under the warden: worn slabs, a broken parapet, a finial, a gargoyle leaning out
  add(ctx, box(13, 1.2, 5.4), st, 5.2, -0.6, 1.6); add(ctx, box(13.6, 0.5, 6.0), dk, 5.2, -1.35, 1.6); add(ctx, box(12, 14, 4.6), M.brick('#2e3646'), 5.4, -8.6, 1.8);
  for (const [x, w, h] of [[-0.6, 1.3, 0.8], [0.7, 0.9, 0.35], [6.5, 1.6, 0.9], [8.4, 1.5, 0.95], [10.3, 1.6, 0.6]]) { add(ctx, box(w, h, 0.55), st, x, h / 2, -0.85); if (h > 0.7) add(ctx, box(w + 0.16, 0.16, 0.72), dk, x, h + 0.05, -0.85); }
  add(ctx, box(1.2, 2.6, 1.2), st, 11.2, 1.3, -0.5); add(ctx, cone(0.95, 2.6, 4), M.slate(slate), 11.2, 3.9, -0.5, { ry: Math.PI / 4 });
  const g = M.flat(0x2c3442); add(ctx, box(0.6, 0.55, 1.5), g, 7.4, 1.15, -1.5, { rx: 0.25 }); add(ctx, box(0.5, 0.5, 0.55), g, 7.4, 1.3, -2.4); for (const s of [-1, 1]) { add(ctx, box(0.1, 0.9, 0.7), g, 7.4 + s * 0.42, 1.65, -1.1, { rz: s * -0.5 }); add(ctx, cone(0.1, 0.4, 4), g, 7.4 + s * 0.17, 1.68, -2.35); }
  // a lantern set down on the stone
  add(ctx, box(0.34, 0.08, 0.34), M.iron(), 4.55, 0.04, -0.2); add(ctx, box(0.22, 0.34, 0.22), M.glow(0xffa040, 2.6), 4.55, 0.26, -0.2, { cast: false }); add(ctx, cone(0.26, 0.2, 4), M.iron(), 4.55, 0.54, -0.2, { ry: Math.PI / 4 });
  for (const s of [-1, 1]) add(ctx, box(0.04, 0.4, 0.04), M.iron(), 4.55 + s * 0.14, 0.26, -0.06);
  return glowSprite(ctx, 4.55, 0.32, 0.0, 1.5, 0xff9440, 0.6);
}

export async function buildVista() {
  const group = new THREE.Group(); group.position.z = VZ; const anims = [];
  const rows = []; for (let i = 0; i < 6; i++) rows.push(K.makeCtx()); city(rows); for (const [i, c] of rows.entries()) { await K.finishCtx(c); c.group.position.y = LOW - 5 + i * 2.3; group.add(c.group); }
  const low = K.makeCtx(); skyline(low); belfry(low, anims); await K.finishCtx(low); low.group.position.y = LOW; group.add(low.group);
  const near = K.makeCtx(); const lampGlow = ledge(near); await K.finishCtx(near); group.add(near.group);
  const mist = K.makeCtx(); for (const [z0, z1, y, o] of [[-64, -8, LOW + 5.5, 0.16], [-90, -34, LOW + 10, 0.2], [-120, -58, LOW + 15, 0.22]]) mistSheet(mist, -95, z0, 110, z1, y, o, 0x7c90b4, { tile: 46, vx: 0.012 }); group.add(mist.group);
  // birds about the spire
  const birds = []; const bm = new THREE.MeshBasicMaterial({ color: 0x07090e, side: THREE.DoubleSide, fog: false });
  const wing = new THREE.BufferGeometry(); wing.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.35, 0, 0, -0.35, 1.5, 0.1, -0.1], 3));
  for (let i = 0; i < 9; i++) { const b = new THREE.Group(); const l = new THREE.Mesh(wing, bm), r = new THREE.Mesh(wing, bm); l.scale.x = -1; b.add(l, r); b.scale.setScalar(0.75); group.add(b); birds.push({ b, l, r, a: i * 0.7, R: 11 + (i % 4) * 4, y: LOW + 27 + (i * 5) % 17, s: 0.2 + (i % 3) * 0.05 }); }
  const v = { group, t: 0, onToll: null,
    // the lantern's light goes through the game's own pool (atmos.js sources): a light of its own would have every shader built again
    light: { x: 4.4, y: 0.9, z: VZ + 0.5, color: 0xff9a48, intensity: 6, dist: 7 }, show(on) { group.visible = on; },
    groundAt: (x, z) => (x > -1.3 && x < 11.7 && z > VZ - 1.1 && z < VZ + 4.3 ? 0 : -14), // the rain falls past the ledge
    update(dt) {
      v.t += dt; for (const f of anims) f(dt, v); for (const c of [low, near, mist]) for (const a of c.anims) a.update(dt);
      const fl = 0.88 + 0.12 * Math.sin(v.t * 9) * Math.sin(v.t * 5.3); lampGlow.material.opacity = fl;
      for (const q of birds) { const a = q.a + v.t * q.s; q.b.position.set(TX + Math.sin(a) * q.R, q.y + Math.sin(v.t * 0.7 + q.a) * 1.2, TZ + Math.cos(a) * q.R * 0.8); q.b.rotation.y = a + Math.PI / 2; const f = Math.sin(v.t * 9 + q.a * 5) * 0.6 * (Math.sin(v.t * 0.9 + q.a) > -0.2 ? 1 : 0.1); q.l.rotation.z = -f; q.r.rotation.z = f; }
    },
    // k: 0 as the title opens (high, near the bell) .. 1 settled behind the warden; then it only drifts
    lens(k) {
      const e = 1 - Math.pow(1 - Math.min(1, k), 4); const t = v.t; const m = (a, b) => a + (b - a) * e;
      return { pos: [m(6, 1.35) + Math.sin(t * 0.11) * 0.32, m(9, 1.75) + Math.sin(t * 0.17 + 1) * 0.08, VZ + m(-14, 6.1) + Math.cos(t * 0.09) * 0.2], look: [m(TX, 1.05) + Math.sin(t * 0.07) * 0.15, m(24, 4.75), VZ + m(TZ, -7)], fov: m(40, 49), roll: Math.sin(t * 0.13) * 0.35, fog: [9, 118], sky: SKY };
    },
  };
  return v;
}
const SKY = { horizon: 0x36486a, zenith: 0x070a14, glow: [0.05, 0.07, 0.13], moon: { yaw: 162.6, pitch: 19.6, r: 11.5, color: [1.05, 1.12, 1.3] }, clouds: 0.95 };
