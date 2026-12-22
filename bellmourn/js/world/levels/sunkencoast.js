// The Sunken Coast: a hunting ground, not a district (game/firmament.js HUNTS.crab). Below the harbour the tide has
// gone out further than anyone remembers and has not come back: black sand, still pools, the ribs of a ship big
// enough to walk through, and bells no one hung lying mouth-up in the shallows. The Drowned King-Crab wears the last
// hulk like a shell; it is in the scour pool, waiting for whoever came to ring them.
// PROPOSAL: the place and its words. One short walk, one fight; nothing here is on the old campaign's road.
import * as P from '../props/docks.js';
import { reeds, sunkBell } from '../props/marsh.js';
import { W2, mound } from '../kit2.js';
import * as T from '../../engine/textures.js';

const SAND = '#3e4048', WET = '#2c323c', DUNE = '#4a4a52', POOL = { x0: -20.5, x1: -10.4, z0: -24, z1: -9.5 };

export default {
  id: 'sunkencoast', name: 'The Sunken Coast', tagline: 'THE TIDE WENT OUT. IT LEFT ITS KING BEHIND.', tier: 2,
  start: { x: 0.2, z: 14.6, face: Math.PI },
  bounds: [-24, -31, 14, 18],
  gatesOpen: ['ribGate'],
  apron: false,
  // a clear night after so much fog: a hard low moon on wet black sand, far breakers, no rain (a face of its own)
  ambience: {
    fog: 0x182438, fogNear: 60, fogFar: 150, sky: 0x0a1020, moon: 2.7, moonColor: 0xbcd0f4, hemi: 0.95, hemiSky: 0x5a70a0, hemiGround: 0x10141c,
    fill: 1.15, fillColor: 0x8094c0, ambient: 0x161e2e, ambientI: 0.6, rain: 0, lightning: false,
    grade: { gain: [0.92, 1.0, 1.12], lift: [0.006, 0.01, 0.02], sat: 0.95, exposure: 1.24 },
    beams: [{ x: 0, z: 4, r: 4.5, h: 26, from: [6, 0, -10], intensity: 60 }, { x: 0.5, z: -17, r: 8, h: 28, from: [6, 0, -10], intensity: 90 }],
  },
  lamps: [{ id: 'strand', x: -3.6, z: 12.4, sx: 1.2, sz: 0.4 }],
  items: [{ id: 'c1', x: 4.6, z: 9.2, ry: -Math.PI / 2, kind: 'tonic' }],
  hints: [
    { zone: [-5, 11, 5, 18], text: 'NO GULLS. NO SURF. THE SEA IS A LONG WAY OUT.' },
    { zone: [-3, 0, 3, 4], text: 'THESE RIBS WERE A SHIP. SOMETHING PICKED THEM CLEAN.' },
  ],
  foes: [
    { t: 'crab', x: -1.6, z: 5.6 }, { t: 'crab', x: 1.8, z: 4.2 }, { t: 'diver', x: 0.2, z: 1.4, face: 0 },
  ],
  encounters: [],
  boss: { type: 'kingcrab', x: 0.6, z: -17, face: 0, zone: [-9.4, -26.4, 10.4, -7.0], gates: ['ribGate'], opens: ['ribGate'],
    entries: { kingcrab: { wreck: { x: -15.2, z: -16.4 }, pit: -2.4, edge: { x: -9.0, z: -16.6 } } } },
  exit: { zone: [-2, -26.2, 3.4, -24.0], requires: 'boss' },
  build(K, ctx) {
    const R = T.rng(4417); const sand = W2.sand(SAND), wet = W2.sand(WET), dune = W2.sand(DUNE);
    // ------------------------------------------------ the sea, a long way off; the flats it left
    K.floor(ctx, -60, -70, 50, -31, wet, -0.5, 0.2); K.water(ctx, -70, -90, 60, -36, -0.36, 0x0c1622); // the far tide line
    K.floor(ctx, -7, -2, 7, 22, sand, 0, 0.6); K.floor(ctx, -10.2, -31, 12.4, -2, sand, 0, 0.6);
    K.floor(ctx, -60, -31, -20.7, 50, wet, -0.16, 0.4); K.floor(ctx, -20.7, -9.3, -10.2, -2, wet, -0.06, 0.5); K.floor(ctx, -20.7, -31, -10.2, -24.2, wet, -0.06, 0.5); K.floor(ctx, -20.7, -2, -7, 50, wet, -0.12, 0.5);
    K.floor(ctx, 7, -2, 50, 50, wet, -0.12, 0.5); K.floor(ctx, 12.4, -31, 50, -2, wet, -0.12, 0.5); K.floor(ctx, -7, 22, 7, 50, sand, -0.02, 0.5);
    // the tide's own pools: wide sheets of still water lying on the flats either side of the way
    for (const [x0, z0, x1, z1] of [[-19, 0.5, -8.4, 13], [8.6, -1, 21, 15], [14, -28, 27, -6], [-34, -30, -22, 6]]) K.water(ctx, x0, z0, x1, z1, -0.07, 0x2c5078);
    // banks: low drifts that keep the way, and the arena, in
    const bank = (x, z, w, d, h) => mound(ctx, x, z, w, d, h, R() < 0.4 ? dune : sand, { solid: false, ry: (R() - 0.5) * 0.5 });
    const wallOf = (x0, z0, x1, z1, h) => { const len = Math.hypot(x1 - x0, z1 - z0), n = Math.round(len / 2.1), v = Math.abs(z1 - z0) > Math.abs(x1 - x0); for (let i = 0; i <= n; i++) { const k = i / n; bank(x0 + (x1 - x0) * k + (R() - 0.5) * 0.5, z0 + (z1 - z0) * k + (R() - 0.5) * 0.5, v ? 2.6 + R() : 3.4 + R(), v ? 3.4 + R() : 2.4 + R(), h * (0.75 + R() * 0.5)); } K.solid(ctx, Math.min(x0, x1) - (v ? 0.7 : 0), Math.min(z0, z1) - (v ? 0 : 0.7), Math.max(x0, x1) + (v ? 0.7 : 0), Math.max(z0, z1) + (v ? 0 : 0.7), 1); };
    wallOf(-6.2, -4.6, -6.2, 18, 1.0); wallOf(6.2, -4.6, 6.2, 18, 0.55); wallOf(-6.2, 17.4, 6.2, 17.4, 0.6);
    wallOf(-9.8, -6.2, -2.9, -6.2, 0.7); wallOf(2.9, -6.2, 11, -6.2, 0.7); wallOf(11.2, -27, 11.2, -6.2, 0.55); wallOf(-9.8, -27.2, 11.2, -27.2, 1.0);

    // ------------------------------------------------ a ship's ribs, standing in the sand: you walk through her
    const oak = K.M.wood('#4a4038'), old = K.M.wood('#5e5448'); const rib = (z, h, w, broken) => {
      for (const s of [-1, 1]) { const top = broken === s ? 0.45 : 1; let px = s * w * 0.62, py = -0.4; const n = 7; for (let i = 1; i <= n * top; i++) { const a = i / n * 1.42; const nx = s * (w * 0.62 + Math.sin(a) * w * 0.42 - Math.max(0, a - 0.9) * w * 1.05), ny = -0.4 + Math.pow(i / n, 0.9) * h; const L = Math.hypot(nx - px, ny - py); K.add(ctx, K.box(0.34 - i * 0.02, L + 0.12, 0.42 - i * 0.02), i % 3 ? oak : old, (px + nx) / 2, (py + ny) / 2, z, { rz: -Math.atan2(nx - px, ny - py) }); px = nx; py = ny; } K.solid(ctx, s * w * 0.62 - 0.3, z - 0.3, s * w * 0.62 + 0.3, z + 0.3, 2.5); }
    };
    [[9.2, 3.6, 5.2, 1], [6.6, 4.6, 5.8, 0], [4.0, 5.4, 6.2, 0], [1.4, 5.8, 6.4, -1], [-1.2, 5.4, 6.2, 0], [-3.8, 4.6, 5.8, 1]].forEach(([z, h, w, b]) => rib(z, h, w, b));
    K.add(ctx, K.box(0.5, 0.36, 16.5), oak, 0, -0.06, 2.4, { ry: 0.012 }); // her keel, sunk flush in the sand: walked over
    for (const [x, z, l, a] of [[-3.0, 7.4, 2.6, 0.5], [3.1, 2.6, 3.0, -0.4], [-2.6, -1.8, 2.2, 1.2]]) K.add(ctx, K.box(l, 0.1, 0.34), old, x, 0.05, z, { ry: a });
    ctx.marks.ribGate = K.gate(ctx, 0, -6.2, 4.4, 'x', { h: 2.4, open: true, swingDir: -1 });

    // ------------------------------------------------ the scour pool: the hulk the King wears
    const { x0, x1, z0, z1 } = POOL; const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    K.floor(ctx, x0 - 0.4, z0 - 0.4, x1 + 0.4, z1 + 0.4, W2.sand('#262c36'), -2.4, 0.3);
    for (const [bx, bz, w, d] of [[x0 - 0.3, cz, 0.8, z1 - z0 + 1.4], [x1 + 0.25, cz, 0.6, z1 - z0 + 1.2], [cx, z0 - 0.3, x1 - x0 + 1, 0.8], [cx, z1 + 0.3, x1 - x0 + 1, 0.8]]) K.add(ctx, K.box(w, 2.5, d), wet, bx, -1.3, bz);
    K.water(ctx, x0, z0, x1, z1, -1.15, 0x0a1a26); P.waterSolid(ctx, x0 - 0.4, z0 - 0.4, x1 + 0.3, z1 + 0.4);
    for (let i = 0; i < 9; i++) bank(x1 + 0.3 + R() * 0.3, z0 + 0.8 + i * (z1 - z0 - 1.6) / 8, 1.3 + R() * 0.7, 1.8 + R(), 0.16 + R() * 0.16);
    P.wreck(ctx, -15.2, -1.75, -16.4, { len: 11, beam: 4.6, depth: 3.6, heel: 0.36, along: 'z', floorY: -2.4 });

    // ------------------------------------------------ the arena: what the tide left lying
    for (const [x, z, w, d] of [[-4.4, -11, 3.4, 1.8], [5.2, -13.4, 2.8, 2.0], [-2.6, -21.4, 3.6, 1.6], [6.4, -21.8, 2.4, 1.6], [1.2, 11.4, 2.4, 1.2], [-3.2, 3.2, 2.2, 1.4], [2.6, -0.8, 1.8, 1.2]]) K.puddle(ctx, x, z, w, d);
    for (const [x, z, s] of [[-13, 7.4, 1.7], [12.6, 9.2, 1.3], [15.8, 2.4, 2.2], [17.6, -13, 2.6], [14.2, -22.6, 1.5], [-26.4, -9, 2.4], [-15.4, 2.2, 1.1]]) sunkBell(ctx, x, z, s, { y: -0.07 }); // bells no one hung
    P.anchor(ctx, 8.6, -9.4, 0.7); P.ropeCoil(ctx, 7.4, -8.6); P.pots(ctx, -4.4, 9.8, 3); P.ropeCoil(ctx, 4.4, 14.4); P.basket(ctx, -4.5, 15.6);
    P.rowboat(ctx, 9.6, 5.2, 4.6, 'z', { tone: '#2e241a' }); K.barrel(ctx, 4.8, 12.6, { s: 0.85 }); K.crate(ctx, 4.7, 6.6, { s: 0.6 });
    K.fallenBody(ctx, 3.4, -10.2, 0.6); K.droppedSword(ctx, 4.4, -10.6, 1.9); K.fallenBody(ctx, -5.6, -23.6, 2.2, 0x1c2026); K.fallenBody(ctx, 1.4, 7.6, -0.8, 0x1a1c20);
    for (const [x, z] of [[-7.4, 14.2], [-7.6, 3.4], [7.6, 11.6], [7.8, 0.6], [12.4, -9.6], [12.6, -18.4], [-9.4, -26.2], [9.8, -28.4]]) reeds(ctx, x, z, 0.7, 10, -0.05);
    K.lamp(ctx, 5.0, 15.6, { h: 2.6 }); K.lamp(ctx, -8.9, -7.4, { h: 2.4 }); K.lamp(ctx, 9.9, -25.6, { h: 2.4 });
    P.lighthouse(ctx, 23, -38, { h: 9 }); P.ship(ctx, -31, -44, { len: 15, beam: 4.6, bow: '+x', masts: [10, 12], sails: ['hang', 'bare', 'hang'] });
    P.mist(ctx, [[-40, -60, 40, -32]], 0.5, 0.2); P.mist(ctx, [[-34, -30, -21, 8], [13, -28, 28, 14]], 0.35, 0.12); P.mist(ctx, [[POOL.x0, POOL.z0, POOL.x1, POOL.z1]], -0.8, 0.2);
    for (const [a, b, c, d] of [[-18.5, 1, -9, 12.5], [9, -0.5, 20.5, 14.5], [14.4, -27.5, 26.5, -6.5]]) for (let i = 0; i < 26; i++) K.add(ctx, K.box(0.4 + R() * 1.1, 0.01, 0.05), i % 3 ? K.M.flat(0x5a84b8) : K.M.glow('#a8c8f0', 1.2), a + R() * (c - a), -0.05, b + R() * (d - b), { ry: Math.PI / 4, cast: false }); // the moon, in pieces, on the pools
    P.finish(ctx);
  },
};
