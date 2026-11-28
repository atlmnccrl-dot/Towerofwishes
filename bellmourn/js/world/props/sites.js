// The arenas' own ways in for their bosses: set pieces that stand in the level from the start, real and solid
// where they should be, and come alive when the boss arrives (game/entrances.js SITE scripts drive them with
// 'site' events: { mark, do: method, arg }). Each is built into its level (ctx.marks[name] = piece) and pushed on
// ctx.anims (update(dt) every frame). Every piece has end(): the state it is left in when the entrance is over
// (or skipped), which is how the arena looks for the fight.
// PROPOSAL: every piece.
import * as THREE from '../../../vendor/three.module.min.js';
import { M } from '../../engine/materials.js';

const R = Math.random;
const clamp01 = (k) => Math.max(0, Math.min(1, k));
const ease = (k) => k * k * (3 - 2 * k);
const basic = (r, g, b, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), fog: o.fog ?? true, transparent: !!o.alpha, opacity: o.alpha ?? 1, depthWrite: !o.alpha, side: o.side });
const dyn = (group, geo, mat, x, y, z, o = {}) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); if (o.rx) m.rotation.x = o.rx; if (o.ry) m.rotation.y = o.ry; if (o.rz) m.rotation.z = o.rz; m.castShadow = o.cast !== false; m.receiveShadow = true; group.add(m); return m; };
const piece = (ctx) => { const g = new THREE.Group(); ctx.group.add(g); return g; };
// chunks thrown out and left lying (a broken wall, a split coffin lid...): fling(list, dir, pow), step(list, dt)
const fling = (p, ax, az, pow = 1) => { p.v = { x: ax * (6 + R() * 6) * pow + (R() - 0.5) * 3, y: (3 + R() * 5) * (0.5 + 0.5 * pow), z: az * (6 + R() * 6) * pow + (R() - 0.5) * 3, sx: (R() - 0.5) * 12, sy: (R() - 0.5) * 9, sz: (R() - 0.5) * 12, n: 0, rest: false }; };
const stepChunks = (list, dt, floor = 0) => { for (const p of list) { const v = p.v; if (!v || v.rest) continue; const m = p.m; v.y -= 24 * dt; m.position.x += v.x * dt; m.position.y += v.y * dt; m.position.z += v.z * dt; m.rotation.x += v.sx * dt; m.rotation.y += v.sy * dt; m.rotation.z += v.sz * dt;
  if (m.position.y <= floor + p.hy) { m.position.y = floor + p.hy; v.n++; if (Math.abs(v.y) > 2.2 && v.n < 4) { v.y = -v.y * 0.34; v.x *= 0.6; v.z *= 0.6; v.sx *= 0.5; v.sy *= 0.5; v.sz *= 0.5; } else { v.rest = true; m.rotation.x = Math.round(m.rotation.x / (Math.PI / 2)) * (Math.PI / 2); m.rotation.z = Math.round(m.rotation.z / (Math.PI / 2)) * (Math.PI / 2); } } } };

// ------------------------------------------------------------------ Lantern Row: the candle square's wax
// Mother Tallow is the square's own candles. The ring of candles round the middle of the square is there from
// the start. When the warden comes: flow(): wax runs in from every candle of the ring, eighteen white streams
// drawing a wheel on the stones; heap(): it heaps up in the middle, taller than a man; shed(): the heap splits and
// slides off her as she rises out of it. What stays: the wheel of wax on the stones.
export function waxWheel(ctx, K, o) {
  const { x, z, R: rad = 3.2, n = 18 } = o; const g = piece(ctx);
  const wax = basic(1.25, 1.14, 0.88), waxHot = basic(1.9, 1.5, 0.8);
  const streams = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2; const holder = new THREE.Group(); holder.position.set(x + Math.cos(a) * rad, 0.045, z + Math.sin(a) * rad); holder.rotation.y = -a + Math.PI; g.add(holder);
    const s = new THREE.Mesh(K.box(1, 0.03, 0.16 + (i % 3) * 0.05), wax); s.position.x = 0.5; const arm = new THREE.Group(); arm.add(s); arm.scale.x = 0.001; holder.add(arm); arm.visible = false;
    streams.push({ arm, len: rad - 0.25, at: i / n });
  }
  // the heap: three tiers of soft wax
  const heap = new THREE.Group(); heap.position.set(x, 0, z); g.add(heap); heap.visible = false;
  dyn(heap, K.cyl(0.9, 1.5, 1.0, 10), wax, 0, 0.5, 0); dyn(heap, K.cyl(0.55, 0.95, 1.1, 10), wax, 0.05, 1.5, 0); dyn(heap, K.cyl(0.2, 0.6, 1.0, 8), waxHot, 0, 2.5, 0.05);
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; dyn(heap, K.box(0.16, 0.9 + (i % 2) * 0.5, 0.16), wax, Math.cos(a) * 1.0, 0.5, Math.sin(a) * 1.0); }
  const stain = dyn(g, K.cyl(1.7, 1.7, 0.03, 16), wax, x, 0.04, z, { cast: false }); stain.visible = false;
  let mode = 'idle', t = 0;
  const P = {
    x, z, R: rad, n,
    flow() { if (mode !== 'idle') return; mode = 'flow'; t = 0; for (const s of streams) s.arm.visible = true; },
    heap() { if (mode === 'heap' || mode === 'shed' || mode === 'done') return; P.endFlow(); mode = 'heap'; t = 0; heap.visible = true; heap.scale.set(0.3, 0.01, 0.3); },
    shed() { if (mode === 'shed' || mode === 'done') return; mode = 'shed'; t = 0; stain.visible = true; },
    endFlow() { for (const s of streams) { s.arm.visible = true; s.arm.scale.x = s.len; } },
    end() { P.endFlow(); heap.visible = false; stain.visible = true; mode = 'done'; },
    update(dt) {
      t += dt;
      if (mode === 'flow') for (const s of streams) s.arm.scale.x = Math.max(0.001, s.len * ease(clamp01((t - s.at * 0.5) / 1.1)));
      else if (mode === 'heap') { const k = ease(clamp01(t / 1.3)); heap.scale.set(0.3 + 0.7 * k, Math.max(0.01, k) * (1 + 0.04 * Math.sin(t * 9)), 0.3 + 0.7 * k); }
      else if (mode === 'shed') { const k = ease(clamp01(t / 1.1)); heap.scale.set(1 + 0.7 * k, Math.max(0.01, 1 - k), 1 + 0.7 * k); if (k >= 1) { heap.visible = false; mode = 'done'; } }
    },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ Mirewater Docks: the Harbormaster's chain
// Out of the harbour, over the quay's edge: an iron hook on a chain comes up out of the water (cast()), bites
// into the setts and holds; the chain runs back over the edge into the sea, taut and shaking while he hauls
// himself up it. When he stands on the quay he tears it free (end(): it is gone, the gouge in the stones stays).
export function haulChain(ctx, K, o) {
  const { x, z, edge = 10, water = -1.0 } = o; const g = piece(ctx); g.visible = false; const iron = M.ironLit();
  const links = []; const n1 = Math.ceil((edge - x) / 0.22);
  for (let i = 0; i <= n1; i++) links.push(dyn(g, K.box(i % 2 ? 0.2 : 0.1, i % 2 ? 0.06 : 0.14, 0.1), iron, x + i * 0.22, 0.1, z));
  for (let i = 1; i <= 8; i++) links.push(dyn(g, K.box(i % 2 ? 0.1 : 0.14, 0.22, 0.1), iron, edge + 0.12 + i * 0.05, 0.1 - i * 0.2, z));
  const hook = new THREE.Group(); hook.position.set(x, 0.12, z); g.add(hook);
  dyn(hook, K.box(0.5, 0.12, 0.12), iron, -0.2, 0.05, 0); for (const sz of [-1, 1]) { dyn(hook, K.box(0.14, 0.12, 0.4), iron, -0.45, 0.05, sz * 0.2, { ry: sz * 0.5 }); dyn(hook, K.box(0.12, 0.3, 0.12), iron, -0.5, -0.05, sz * 0.36); }
  const gouge = dyn(ctx.group, K.box(0.9, 0.02, 0.5), basic(0.02, 0.02, 0.03), x - 0.4, 0.035, z, { cast: false }); gouge.visible = false;
  let t = 0, on = false;
  const P = {
    hook: { x, z }, edge,
    cast() { g.visible = true; gouge.visible = true; on = true; t = 0; },
    end() { g.visible = false; gouge.visible = true; on = false; },
    update(dt) { if (!on) return; t += dt; const k = Math.sin(t * 38) * 0.02 * Math.max(0.3, 1 - t * 0.2); links.forEach((m, i) => { m.position.z = z + k * Math.sin(i * 0.9); }); },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Drowned Nave: the body on the altar
// The Drowned Deacon lies on his own altar under a sodden cloth, as he has since the nave flooded. wake(): the
// cloth slides off as he sits up. flood(): black water spreads from the altar over the sanctuary floor;
// ebb(): it draws back into him. What stays: the wet cloth on the altar steps.
export function altarBier(ctx, K, o) {
  const { x, z, top = 1.6 } = o; const g = piece(ctx); const cloth = M.flat(0x8a9aa0), dark = M.flat(0x5a6a70);
  const shroud = new THREE.Group(); shroud.position.set(x, top, z); g.add(shroud);
  dyn(shroud, K.box(2.3, 0.3, 0.8), cloth, 0, 0.15, 0); dyn(shroud, K.box(0.5, 0.42, 0.6), cloth, -0.75, 0.24, 0); dyn(shroud, K.box(0.5, 0.36, 0.5), cloth, 0.85, 0.2, 0);
  dyn(shroud, K.box(2.5, 0.5, 0.05), dark, 0, -0.1, 0.42); dyn(shroud, K.box(0.5, 0.36, 0.3), cloth, 0.1, 0.4, 0);
  const fallen = dyn(g, K.box(2.2, 0.06, 1.0), dark, x + 0.3, 0.66, z + 1.5, { ry: 0.3, cast: false }); fallen.visible = false;
  const water = new THREE.Mesh(new THREE.CircleGeometry(1, 40), basic(0.08, 0.5, 0.52, { alpha: 0.55, fog: false })); water.rotation.x = -Math.PI / 2; water.position.set(x, 0.05, z + 3); water.scale.setScalar(0.01); water.visible = false; g.add(water);
  const rim = new THREE.Mesh(new THREE.RingGeometry(0.97, 1, 48), basic(0.6, 1.8, 1.8, { alpha: 0.8, fog: false })); rim.rotation.x = -Math.PI / 2; rim.position.copy(water.position); rim.position.y = 0.06; rim.visible = false; g.add(rim);
  let mode = 'idle', t = 0, r = 0;
  const P = {
    x, z, top,
    wake() { shroud.visible = false; fallen.visible = true; },
    flood() { if (mode !== 'idle') return; mode = 'flood'; t = 0; water.visible = rim.visible = true; },
    ebb(to) { mode = 'ebb'; t = 0; if (to) { P.ex = to.x; P.ez = to.z; } },
    end() { shroud.visible = false; fallen.visible = true; water.visible = rim.visible = false; mode = 'done'; },
    update(dt) {
      t += dt;
      if (mode === 'flood') r = 11 * ease(clamp01(t / 2.6));
      else if (mode === 'ebb') { r = Math.max(0, r - dt * 14); if (P.ex !== undefined) { water.position.x += (P.ex - water.position.x) * Math.min(1, dt * 6); water.position.z += (P.ez - water.position.z) * Math.min(1, dt * 6); rim.position.x = water.position.x; rim.position.z = water.position.z; } if (r <= 0) { water.visible = rim.visible = false; mode = 'done'; } }
      if (water.visible) { water.scale.setScalar(Math.max(0.01, r)); rim.scale.setScalar(Math.max(0.01, r * (1 + 0.01 * Math.sin(t * 6)))); }
    },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Undercroft: the bones come to him
// The Ossuary Knight is every bone in the hall. gather(): bones leave the piles along the walls, the mounds in the
// corners and the corona hung over the ring of names, and fly to the middle of it, heaping up; skull(): last, a
// skull leaves the shrine and comes down on the heap; stand(): the heap is him (the bones are gone into him).
export function boneGather(ctx, K, o) {
  const { x, z, sources, shrine } = o; const g = piece(ctx); const bone = M.flat(0xc8bc9a), pale = M.flat(0xe0d8bc);
  const bones = []; const N = 46;
  for (let i = 0; i < N; i++) {
    const s = sources[i % sources.length]; const long = i % 3 !== 0;
    const m = dyn(g, long ? K.box(0.07, 0.07, 0.5) : K.box(0.2, 0.18, 0.2), i % 4 ? bone : pale, s[0], s[1], s[2]); m.visible = false;
    const a = (i * 2.399) % (Math.PI * 2), d = 0.15 + (i % 7) * 0.11;
    bones.push({ m, from: s, to: [x + Math.cos(a) * d, 0.12 + (i / N) * 1.5, z + Math.sin(a) * d], at: 0.05 + (i / N) * 2.0, spin: [(i % 5) * 2.1, (i % 3) * 3.3, (i % 4) * 2.7] });
  }
  const skull = new THREE.Group(); skull.position.set(shrine[0], shrine[1], shrine[2]); g.add(skull); skull.visible = false;
  dyn(skull, K.box(0.42, 0.42, 0.42), pale, 0, 0, 0); dyn(skull, K.box(0.3, 0.14, 0.3), pale, 0, -0.26, 0.04);
  for (const sx of [-1, 1]) dyn(skull, K.box(0.1, 0.1, 0.04), basic(0.6, 2.6, 0.7, { fog: false }), sx * 0.1, 0.02, 0.22, { cast: false });
  let mode = 'idle', t = 0, st = 0;
  const P = {
    x, z,
    gather() { if (mode !== 'idle') return; mode = 'gather'; t = 0; },
    skull() { skull.visible = true; st = 0; mode = 'skull'; },
    stand() { for (const b of bones) b.m.visible = false; skull.visible = false; mode = 'done'; },
    end() { P.stand(); },
    update(dt) {
      t += dt; if (mode === 'idle' || mode === 'done') return;
      for (const b of bones) {
        const k = clamp01((t - b.at) / 0.7); if (k <= 0) continue; b.m.visible = true; const e = ease(k);
        b.m.position.set(b.from[0] + (b.to[0] - b.from[0]) * e, b.from[1] + (b.to[1] - b.from[1]) * e + Math.sin(k * Math.PI) * 2.4, b.from[2] + (b.to[2] - b.from[2]) * e);
        if (k < 1) b.m.rotation.set(t * b.spin[0], t * b.spin[1], t * b.spin[2]);
      }
      if (mode === 'skull') { st += dt; const k = ease(clamp01(st / 0.8)); skull.position.set(shrine[0] + (x - shrine[0]) * k, shrine[1] + (2.2 - shrine[1]) * k + Math.sin(k * Math.PI) * 2.0, shrine[2] + (z - shrine[2]) * k); skull.rotation.y = Math.atan2(x - shrine[0], z - shrine[2]) + (1 - k) * 6; }
    },
  };
  ctx.anims.push(P); return P;
}
