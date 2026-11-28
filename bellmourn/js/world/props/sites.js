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

// ------------------------------------------------------------------ the Bell Foundry: the furnace's face
// The Bellfounder is in his furnace. The firebrick face of the arena's furnace is real brickwork here: hit(k):
// it jumps and the seams go white; burst(): it is blown out across the floor and the furnace stands torn open,
// white-hot inside; pour(): molten bronze runs out of it along the floor. What stays: the open furnace, the
// cooling bronze on the floor, the bricks where they fell.
export function furnaceFace(ctx, K, o) {
  const { x, z, w = 2.1, h = 3.0, run = 7 } = o; const g = piece(ctx); const parts = [];
  const mats = [M.brick('#5e3226'), M.brick('#54291f')]; const cols = 3, rows = 4, bw = w / cols, bh = h / rows;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const m = dyn(g, K.box(0.3, bh - 0.06, bw - 0.06), mats[(r + c) % 2], x + 0.2, 0.5 + bh / 2 + r * bh, z - w / 2 + bw / 2 + c * bw); parts.push({ m, home: m.position.clone(), hy: (bh - 0.06) / 2, row: r, col: c, v: null }); }
  const heat = basic(1.0, 0.4, 0.1, { fog: false }); const core = dyn(g, K.box(0.05, h - 0.1, w - 0.1), heat, x + 0.08, 0.5 + h / 2, z, { cast: false });
  const open = dyn(g, K.box(0.06, h - 0.3, w - 0.3), basic(3.2, 2.0, 0.8, { fog: false }), x + 0.1, 0.5 + h / 2, z, { cast: false }); open.visible = false;
  const stream = new THREE.Group(); stream.position.set(x + 0.4, 0.05, z); g.add(stream); const sm = new THREE.Mesh(K.box(1, 0.04, 0.7), basic(3.2, 1.5, 0.3, { fog: false })); sm.position.x = 0.5; stream.add(sm); stream.scale.x = 0.001; stream.visible = false;
  const pool = new THREE.Mesh(new THREE.CircleGeometry(1.3, 20), basic(3.0, 1.3, 0.25, { fog: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(x + 0.4 + run, 0.055, z); pool.scale.setScalar(0.01); pool.visible = false; g.add(pool);
  ctx.lights.push({ x: x + 1.2, y: 1.6, z, color: 0xff7a28, intensity: 8, dist: 8, flicker: 0.15 });
  let k0 = 1, flare = 0, jolt = 0, pt = -1, cool = 0, broken = false;
  const P = {
    x, z, get broken() { return broken; },
    hit(k = 1) { if (broken) return; k0 += 0.8 * k; flare = 1; jolt = 0.2; for (const p of parts) { p.home.x += (0.02 + R() * 0.05) * k; p.m.rotation.y += (R() - 0.5) * 0.06 * k; } },
    burst() { if (broken) return; broken = true; core.visible = false; open.visible = true; for (const p of parts) fling(p, 1, (p.col - 1) * 0.35, 1); },
    pour() { if (pt >= 0) return; pt = 0; stream.visible = true; pool.visible = true; },
    end() { if (!broken) { broken = true; core.visible = false; open.visible = true; for (const p of parts) { fling(p, 1, (p.col - 1) * 0.35, 1); } } if (pt < 0) P.pour(); pt = Math.max(pt, 3); },
    update(dt) {
      if (!broken) { flare = Math.max(0, flare - dt * 2.5); const hk = k0 * (0.85 + 0.15 * Math.sin(performance.now() * 0.014)) + flare * 3; heat.color.setRGB(hk, hk * 0.42, hk * 0.1); if (jolt > 0) { jolt -= dt; const q = Math.max(0, jolt / 0.2); for (const p of parts) p.m.position.x = p.home.x + Math.sin(jolt * 90 + p.row * 2 + p.col) * 0.03 * q; } }
      stepChunks(parts, dt);
      if (pt >= 0) { pt += dt; stream.scale.x = Math.max(0.001, run * ease(clamp01(pt / 1.2))); pool.scale.setScalar(Math.max(0.01, ease(clamp01((pt - 0.9) / 1.2))));
        if (pt > 5) { cool = Math.min(1, cool + dt * 0.12); const c = 1 - cool * 0.75; sm.material.color.setRGB(3.2 * c, 1.5 * c * c, 0.3 * c); pool.material.color.setRGB(3.0 * c, 1.3 * c * c, 0.25 * c); open.material.color.setRGB(3.2 - cool * 1.4, 2.0 - cool * 1.2, 0.8 - cool * 0.5); } }
    },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Bell Foundry: the saint's stake
// When the Pyre Saint keeps the foundry, a martyr's stake stands in the middle of the casting floor: an iron
// post, a charred shape bound to it with chains, faggots heaped round its foot. light(): it catches; freed(): the
// chains burst and the stake goes down into the fire. What stays: a ring of ash and embers.
export function pyreStake(ctx, K, o) {
  const { x, z } = o; const g = piece(ctx); const iron = M.ironLit(), char = M.flat(0x16120f), wood = M.wood('#3a2a1c');
  const post = new THREE.Group(); post.position.set(x, 0, z); g.add(post);
  dyn(post, K.box(0.22, 4.0, 0.22), iron, 0, 2.0, 0); dyn(post, K.box(1.3, 0.16, 0.16), iron, 0, 3.3, 0);
  const fig = new THREE.Group(); post.add(fig);
  dyn(fig, K.box(0.5, 1.5, 0.36), char, 0, 1.75, 0.28); dyn(fig, K.box(0.34, 0.36, 0.34), char, 0, 2.72, 0.3); for (const sx of [-1, 1]) dyn(fig, K.box(0.14, 1.0, 0.14), char, sx * 0.5, 2.7, 0.2, { rz: sx * 0.5 });
  const chains = []; for (let i = 0; i < 6; i++) { const m = dyn(g, K.box(0.9, 0.07, 0.07), iron, x, 1.3 + i * 0.3, z + 0.48, { rz: (i % 2 ? 1 : -1) * 0.25 }); chains.push({ m, hy: 0.04, v: null }); }
  const fag = new THREE.Group(); fag.position.set(x, 0, z); g.add(fag);
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, d = 0.8 + (i % 3) * 0.25; dyn(fag, K.box(0.14, 0.14, 1.1), wood, Math.cos(a) * d, 0.16 + (i % 2) * 0.14, Math.sin(a) * d, { ry: -a + 0.6, rx: 0.2 }); }
  const ash = new THREE.Mesh(new THREE.RingGeometry(0.4, 1.9, 24), basic(0.05, 0.04, 0.04)); ash.rotation.x = -Math.PI / 2; ash.position.set(x, 0.04, z); ash.visible = false; g.add(ash);
  const glow = new THREE.Mesh(new THREE.CircleGeometry(1.5, 20), basic(3.0, 1.2, 0.2, { fog: false, alpha: 0.9 })); glow.rotation.x = -Math.PI / 2; glow.position.set(x, 0.05, z); glow.visible = false; g.add(glow);
  let lit = false, sink = -1;
  const P = {
    x, z,
    light() { lit = true; glow.visible = true; },
    freed() { fig.visible = false; for (const c of chains) { const a = R() * Math.PI * 2; fling(c, Math.cos(a), Math.sin(a), 0.8); } sink = 0; ash.visible = true; },
    end() { post.visible = false; fag.visible = false; fig.visible = false; for (const c of chains) c.m.visible = false; ash.visible = true; glow.visible = false; sink = 9; },
    update(dt) { stepChunks(chains, dt); if (sink >= 0 && sink < 9) { sink += dt; const k = ease(clamp01(sink / 1.6)); post.position.y = -4.2 * k; fag.scale.setScalar(Math.max(0.01, 1 - k)); glow.material.opacity = 0.9 * (1 - clamp01((sink - 2) / 2)); if (sink > 4) { post.visible = false; fag.visible = false; glow.visible = false; sink = 9; } } },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Crown Heights: the palace doors
// The great doors at the head of the court's stair. open(): they swing wide and the ballroom's light falls down
// the steps; shut(): they slam. They are shut again when the fight begins.
export function palaceDoors(ctx, K, o) {
  const { x, z, y = 1.6, w = 1.9, h = 3.2 } = o; const g = piece(ctx); const wood = M.wood('#3a2630'), gilt = M.flat(0xc8a040);
  const light = dyn(g, K.box(w, h, 0.04), basic(3.2, 2.6, 1.6, { fog: false }), x, y + h / 2, z + 0.05, { cast: false }); light.visible = false;
  const leaves = [];
  for (const sx of [-1, 1]) { const hinge = new THREE.Group(); hinge.position.set(x + sx * w / 2, y, z + 0.1); g.add(hinge);
    dyn(hinge, K.box(w / 2, h, 0.09), wood, -sx * w / 4, h / 2, 0); dyn(hinge, K.box(w / 2 - 0.2, 0.08, 0.11), gilt, -sx * w / 4, h * 0.3, 0); dyn(hinge, K.box(w / 2 - 0.2, 0.08, 0.11), gilt, -sx * w / 4, h * 0.72, 0); dyn(hinge, K.box(0.08, 0.3, 0.14), gilt, -sx * (w / 2 - 0.12), h * 0.5, 0.02);
    leaves.push({ hinge, sx }); }
  // the light it throws down the stair and out over the court
  const beam = new THREE.Mesh(new THREE.PlaneGeometry(w + 1.2, 9), basic(3.0, 2.4, 1.4, { fog: false, alpha: 0.22, side: THREE.DoubleSide })); beam.rotation.x = -Math.PI / 2 + 0.2; beam.position.set(x, 0.75, z + 4.4); beam.visible = false; g.add(beam);
  let a = 0, want = 0, sp = 2.2;
  const P = {
    x, z, y,
    open() { want = 1; sp = 1.6; light.visible = true; beam.visible = true; },
    shut() { want = 0; sp = 7; },
    end() { want = 0; a = 0; light.visible = false; beam.visible = false; for (const l of leaves) l.hinge.rotation.y = 0; },
    update(dt) { if (a === want) return; a += Math.sign(want - a) * Math.min(Math.abs(want - a), dt * sp); const e = ease(a); for (const l of leaves) l.hinge.rotation.y = l.sx * e * 1.9; beam.material.opacity = 0.22 * e; if (a === 0) { light.visible = false; beam.visible = false; } },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Crown Heights: the statue the Ronin cuts
// A stone warden at the edge of the court, sword grounded. cut(): the Stilled Ronin's draw passes through it; a
// beat later its upper half slides off along the cut and falls. It lies there for the fight.
export function cutStatue(ctx, K, o) {
  const { x, z, face = -Math.PI / 2 } = o; const g = piece(ctx); g.position.set(x, 0, z); g.rotation.y = face; const st = M.ashlar('#8a8680'), dk = M.ashlar('#5e5a58');
  dyn(g, K.box(1.0, 0.5, 1.0), dk, 0, 0.25, 0); dyn(g, K.box(0.5, 0.9, 0.34), st, 0, 0.95, 0); dyn(g, K.box(0.08, 1.5, 0.08), dk, 0, 1.2, 0.3);
  const top = new THREE.Group(); top.position.set(0, 1.4, 0); g.add(top);
  dyn(top, K.box(0.62, 0.8, 0.38), st, 0, 0.4, 0); dyn(top, K.box(0.3, 0.32, 0.3), st, 0, 0.98, 0); for (const sx of [-1, 1]) dyn(top, K.box(0.16, 0.7, 0.16), st, sx * 0.38, 0.4, 0.1); dyn(top, K.box(0.5, 0.1, 0.1), dk, 0, 0.3, 0.3);
  K.solidCircle(ctx, x, z, 0.6, 2);
  let t = -1;
  const P = {
    x, z,
    cut() { if (t < 0) t = 0; },
    end() { t = 9; top.position.set(0.9, 0.3, 0.5); top.rotation.set(1.3, 0.3, 0.9); },
    update(dt) { if (t < 0 || t >= 9) return; t += dt; const k = clamp01((t - 0.5) / 0.9);
      if (k <= 0) return; const s = ease(clamp01(k / 0.45)), f = clamp01((k - 0.4) / 0.6);
      top.position.set(0.5 * s + 0.4 * f, 1.4 - 0.25 * s - 0.85 * f * f, 0.5 * f); top.rotation.set(1.3 * f, 0.3 * f, 0.25 * s + 0.65 * f);
      if (k >= 1) P.end(); },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Frostmarch: the king in the ice
// A blister of clear ice on the glacier's face, a giant shape dark inside it, two points of blue where its eyes
// are. hit(k): cracks run across it; burst(): it comes apart and the slabs skid out over the cirque. What stays:
// the hollow in the glacier, the slabs where they stopped.
export function iceTomb(ctx, K, o) {
  const { x, z, w = 3.6, h = 5.2 } = o; const g = piece(ctx);
  const ice = new THREE.MeshPhongMaterial({ color: 0x9ccdf0, emissive: 0x123048, specular: 0xffffff, shininess: 90, transparent: true, opacity: 0.62, flatShading: true });
  dyn(g, K.box(w + 0.5, h + 0.4, 0.2), basic(0.02, 0.04, 0.07), x, (h + 0.4) / 2, z + 0.02, { cast: false }); // the hollow behind
  const shape = new THREE.Group(); shape.position.set(x, 0, z + 0.45); g.add(shape); const dark = basic(0.03, 0.06, 0.1);
  dyn(shape, K.box(1.5, 2.2, 0.5), dark, 0, 2.6, 0, { cast: false }); dyn(shape, K.box(0.8, 0.8, 0.5), dark, 0, 4.1, 0, { cast: false }); for (const sx of [-1, 1]) { dyn(shape, K.box(0.55, 2.0, 0.5), dark, sx * 1.05, 2.5, 0, { cast: false }); dyn(shape, K.box(0.6, 1.5, 0.5), dark, sx * 0.42, 0.75, 0, { cast: false }); }
  const eyes = []; for (const sx of [-1, 1]) eyes.push(dyn(shape, K.box(0.14, 0.1, 0.06), basic(0.2, 0.5, 0.8, { fog: false }), sx * 0.2, 4.2, 0.28, { cast: false }));
  const parts = []; const cols = 3, rows = 4, bw = w / cols, bh = h / rows;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const m = dyn(g, K.box(bw - 0.03, bh - 0.03, 0.7), ice, x - w / 2 + bw / 2 + c * bw, bh / 2 + r * bh, z + 0.75); parts.push({ m, home: m.position.clone(), hy: 0.35, row: r, col: c, v: null }); }
  const cracks = []; const cm = basic(2.6, 2.9, 3.2, { fog: false });
  for (let i = 0; i < 9; i++) { const m = dyn(g, K.box(0.05, 0.6 + (i % 3) * 0.5, 0.03), cm, x + ((i * 0.37) % 1 - 0.5) * (w - 0.6), 0.8 + ((i * 0.61) % 1) * (h - 1.4), z + 1.12, { rz: (i % 2 ? 1 : -1) * (0.4 + (i % 4) * 0.3), cast: false }); m.visible = false; cracks.push(m); }
  ctx.lights.push({ x, y: 3, z: z + 2.2, color: 0x7ac8ff, intensity: 6, dist: 8 });
  let hits = 0, broken = false, jolt = 0, glow = 0.3;
  const P = {
    x, z, get broken() { return broken; },
    wake() { glow = 2.6; },
    hit(k = 1) { if (broken) return; hits++; jolt = 0.2; for (let i = 0; i < Math.min(cracks.length, hits * 3); i++) cracks[i].visible = true; for (const p of parts) { p.home.z += (0.02 + R() * 0.04) * k; p.m.rotation.x += (R() - 0.5) * 0.04; p.m.rotation.y += (R() - 0.5) * 0.04; } },
    burst() { if (broken) return; broken = true; shape.visible = false; for (const c of cracks) c.visible = false; for (const p of parts) fling(p, (p.col - 1) * 0.5, 1, 0.9); },
    end() { P.burst(); },
    update(dt) { for (const e of eyes) { e.material.color.setRGB(0.2 * glow * (0.8 + 0.2 * Math.sin(performance.now() * 0.01)), 0.5 * glow, 0.8 * glow); } if (!broken && jolt > 0) { jolt -= dt; const q = Math.max(0, jolt / 0.2); for (const p of parts) p.m.position.z = p.home.z + Math.sin(jolt * 90 + p.row * 2 + p.col) * 0.03 * q; } stepChunks(parts, dt); },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Ash Dunes: what moves under the sand
// A mound of sand that races (the entrance moves it: move(x, z), show(on)), and a tall broken obelisk at the
// bowl's rim that goes over when the mound passes under it (topple()), and lies there for the fight.
export function sandBurrow(ctx, K, o) {
  const { obelisk } = o; const g = piece(ctx); const sand = M.flat(0xb89860), dk = M.flat(0x8a6e44);
  const mound = new THREE.Group(); g.add(mound); mound.visible = false;
  dyn(mound, K.cyl(0.5, 1.9, 0.5, 9), sand, 0, 0.25, 0); dyn(mound, K.cyl(0.2, 0.9, 0.4, 7), dk, 0.1, 0.62, 0.05);
  const ob = new THREE.Group(); ob.position.set(obelisk[0], 0, obelisk[1]); g.add(ob); const st = M.ashlar('#8a6a44');
  dyn(ob, K.box(0.9, 0.5, 0.9), st, 0, 0.25, 0); dyn(ob, K.box(0.62, 5.0, 0.62), st, 0, 3.0, 0); dyn(ob, K.cone(0.44, 0.8, 4), st, 0, 5.9, 0, { ry: Math.PI / 4 }); dyn(ob, K.box(0.64, 0.14, 0.64), M.flat(0xc08040), 0, 4.4, 0);
  K.solidCircle(ctx, obelisk[0], obelisk[1], 0.6, 3);
  let ft = -1, dirx = 1, dirz = 0;
  const P = {
    obelisk,
    show(on) { mound.visible = !!on; },
    move(p) { mound.position.set(p[0], 0, p[1]); mound.rotation.y += 0.2; },
    topple(dir) { if (ft < 0) { ft = 0; dirx = dir[0]; dirz = dir[1]; ob.rotation.order = 'YXZ'; ob.rotation.y = Math.atan2(dirx, dirz); } },
    end() { mound.visible = false; if (ft < 0) { ob.rotation.order = 'YXZ'; ob.rotation.y = 0.6; } ft = 9; ob.rotation.x = Math.PI / 2 - 0.06; },
    update(dt) { if (ft < 0 || ft >= 9) return; ft += dt; const k = clamp01(ft / 1.0); ob.rotation.x = (Math.PI / 2 - 0.06) * k * k; if (k >= 1) ft = 9; },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Catacombs: the abbot's bier
// The black slab of the bier has a lid. slide(): it grinds aside and tips off the dais; green light stands up out
// of the open bier. It lies broken by the dais for the fight; the light dies down to a glow.
export function bierLid(ctx, K, o) {
  const { x, z, y = 1.7 } = o; const g = piece(ctx); const st = M.ashlar('#5a5048');
  const lid = new THREE.Group(); lid.position.set(x, y, z); g.add(lid); dyn(lid, K.box(2.9, 0.18, 1.5), st, 0, 0.09, 0); dyn(lid, K.box(1.6, 0.06, 0.2), M.flat(0x2a2620), 0, 0.2, 0); dyn(lid, K.box(0.2, 0.06, 0.9), M.flat(0x2a2620), 0, 0.2, 0);
  const glowM = basic(0.3, 2.4, 0.9, { fog: false }); const glow = dyn(g, K.box(2.4, 0.04, 1.0), glowM, x, y + 0.02, z, { cast: false }); glow.visible = false;
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.9, 9, 10, 1, true), basic(0.3, 2.2, 0.8, { fog: false, alpha: 0.22, side: THREE.DoubleSide })); beam.material.blending = THREE.AdditiveBlending; beam.position.set(x, y + 4.5, z); beam.visible = false; g.add(beam);
  let t = -1;
  const P = {
    x, z, y,
    slide() { if (t < 0) { t = 0; glow.visible = true; beam.visible = true; } },
    dim() { beam.visible = false; },
    end() { t = 9; lid.position.set(x + 2.6, 0.5, z + 1.0); lid.rotation.set(0.2, 0.3, 1.1); glow.visible = true; beam.visible = false; },
    update(dt) { if (t < 0 || t >= 9) return; t += dt; const a = ease(clamp01(t / 1.2)), f = clamp01((t - 1.0) / 0.6);
      lid.position.set(x + 1.6 * a + 1.0 * f, y - 1.2 * f * f, z + 0.3 * a + 0.7 * f); lid.rotation.set(0.2 * f, 0.3 * a, 1.1 * f);
      beam.material.opacity = 0.22 * clamp01(t / 0.6); if (t > 2.2) P.end(); },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Abyss: the eye of the wheel
// The great wheel that hangs over the ritual circle has a hub. open(): an eye opens in it; shaft(): a column of
// light falls from it to the seal in the middle of the circle. shut(): the eye closes to a slit and the light goes.
export function wheelEye(ctx, K, o) {
  const { x, z, y, seal } = o; const g = piece(ctx); const eye = new THREE.Group(); eye.position.set(x, y, z); g.add(eye);
  eye.lookAt(x + 0.54, y + 0.64, z + 0.54); // it looks down the camera's usual line, as the wheel does
  const ringM = basic(3.0, 1.5, 0.4, { fog: false }), irisM = basic(3.2, 0.5, 0.2, { fog: false });
  const white = new THREE.Mesh(new THREE.CircleGeometry(1.6, 28), basic(2.8, 2.4, 1.6, { fog: false })); eye.add(white);
  const iris = new THREE.Mesh(new THREE.CircleGeometry(0.85, 22), irisM); iris.position.z = 0.02; eye.add(iris);
  const pupil = new THREE.Mesh(new THREE.CircleGeometry(0.36, 16), basic(0.02, 0.0, 0.0, { fog: false })); pupil.position.z = 0.04; eye.add(pupil);
  const ring = new THREE.Mesh(new THREE.RingGeometry(1.6, 1.85, 32), ringM); ring.position.z = 0.01; eye.add(ring);
  eye.scale.set(1, 0.02, 1); eye.visible = false;
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 2.2, 1, 14, 1, true), basic(3.0, 1.6, 0.5, { fog: false, alpha: 0.2, side: THREE.DoubleSide }));
  const mid = [(x + seal[0]) / 2, y / 2, (z + seal[1]) / 2]; const L = Math.hypot(x - seal[0], y, z - seal[1]); beam.position.set(mid[0], mid[1], mid[2]); beam.scale.y = L; beam.lookAt(x, y, z); beam.rotateX(Math.PI / 2); beam.visible = false; g.add(beam);
  let a = 0, want = 0, bt = 0, bon = false;
  const P = {
    x, y, z,
    open() { want = 1; eye.visible = true; },
    shaft() { bon = true; beam.visible = true; },
    shut() { want = 0.06; bon = false; },
    end() { want = 0.06; a = 0.06; eye.visible = true; eye.scale.set(1, 0.06, 1); bon = false; beam.visible = false; },
    update(dt) { a += (want - a) * Math.min(1, dt * 4); if (eye.visible) { eye.scale.set(1, Math.max(0.02, a), 1); iris.position.x = Math.sin(performance.now() * 0.0013) * 0.3 * a; pupil.position.x = iris.position.x; }
      bt += (bon ? 1 : -1) * dt * 2; bt = clamp01(bt); beam.material.opacity = 0.2 * bt * (0.85 + 0.15 * Math.sin(performance.now() * 0.01)); if (bt <= 0) beam.visible = false; },
  };
  ctx.anims.push(P); return P;
}

// ------------------------------------------------------------------ the Clockwork Spire: the great hand
// The great clock behind the chamber has a third hand, as long as the face is wide. sweep(): it races twice round
// the dial and stops dead at twelve; fall(): it comes forward and down like a drawbridge and bites the deck's
// edge: a road from the hub of the clock to the chamber; door(): light opens in the hub; lift(): it goes back up.
export function clockHand(ctx, K, o) {
  const { x, y, z, deck } = o; const g = piece(ctx); const gilt = M.flat(0xc8a040), dark = M.flat(0x1a1410);
  const dz = deck - z, L = Math.hypot(dz, y) + 0.3; const down = Math.PI / 2 + Math.atan2(y, dz); // from upright to lying on the deck's edge
  const pivot = new THREE.Group(); pivot.position.set(x, y, z + 0.5); g.add(pivot); const spin = new THREE.Group(); pivot.add(spin);
  dyn(spin, K.box(1.3, L, 0.16), dark, 0, L / 2, 0); dyn(spin, K.box(1.0, L - 0.4, 0.2), gilt, 0, L / 2, 0); dyn(spin, K.cone(0.9, 1.6, 4), gilt, 0, L + 0.6, 0, { ry: Math.PI / 4 });
  for (let i = 1; i < 9; i++) dyn(spin, K.box(1.34, 0.08, 0.24), dark, 0, i * L / 9, 0);
  const hub = dyn(g, K.cyl(1.2, 1.2, 0.3, 14), dark, x, y, z + 0.5, { rx: Math.PI / 2 });
  const door = new THREE.Mesh(new THREE.CircleGeometry(0.95, 18), basic(3.2, 2.6, 1.4, { fog: false })); door.position.set(x, y, z + 0.68); door.scale.setScalar(0.01); door.visible = false; g.add(door);
  let mode = 'idle', t = 0, a = 0, d = 0, dw = 0;
  const P = {
    x, y, z, deck, len: L,
    sweep() { mode = 'sweep'; t = 0; },
    fall() { mode = 'fall'; t = 0; spin.rotation.z = 0; },
    door(on) { dw = on ? 1 : 0; door.visible = true; },
    lift() { mode = 'lift'; t = 0; },
    end() { mode = 'idle'; a = 0; pivot.rotation.x = 0; spin.rotation.z = 0; dw = 0; d = 0; door.visible = false; },
    update(dt) {
      t += dt; d += (dw - d) * Math.min(1, dt * 5); if (door.visible) { door.scale.setScalar(Math.max(0.01, d)); if (!dw && d < 0.02) door.visible = false; }
      if (mode === 'sweep') { const k = clamp01(t / 1.5); spin.rotation.z = -Math.PI * 4 * (1 - (1 - k) * (1 - k)); if (k >= 1) { spin.rotation.z = 0; mode = 'idle'; } }
      else if (mode === 'fall') { const k = clamp01(t / 0.9); a = down * k * k; pivot.rotation.x = a; if (k >= 1) mode = 'down'; }
      else if (mode === 'lift') { const k = ease(clamp01(t / 1.6)); a = down * (1 - k); pivot.rotation.x = a; if (k >= 1) mode = 'idle'; }
    },
  };
  ctx.anims.push(P); return P;
}
