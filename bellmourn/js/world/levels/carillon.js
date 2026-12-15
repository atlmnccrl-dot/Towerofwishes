// The Drowned Carillon, area III: the carillon itself. (PROPOSAL: names and texts in this file are proposals for the author.)
// Inside the tower the sea has come up to the ringing floor. The ringing chamber with its ropes still hanging,
// a stair up, and the clavier floor: a wide round deck open to the storm, the carillon's bells hanging over it
// in rows from the frame above, the clavier (the keyboard of wooden batons the Carillonneur plays) at its far
// side. The tide washes over the deck's edge. The Carillonneur plays on.
import * as P from '../props/marsh.js';
import { hangBell } from '../props/choir.js';
import { slab, W4 } from '../kit4.js';
import { barrier3 } from '../kit3.js';
import { tower, bellFrame, rubble } from '../props/belfry.js';
import { M } from '../../engine/materials.js';
import { add, box, solid } from '../kit.js';

const ROOMS = [
  [-3, 8, 9, 16],        // the landing at the tower door
  [-6, -12, 12, 2],      // the ringing chamber (a fight)
  [-9, -46, 15, -18],    // the clavier floor (the Carillonneur)
];
const WAYS = [[1.6, 2, 4.4, 8], [1.6, -18, 4.4, -12], [1.6, -52, 4.4, -46]];
const WALKS = [...ROOMS, ...WAYS];
const BOUNDS = [-16, -52, 22, 19];
const wet = (x, z) => !WALKS.some((r) => x > r[0] - 0.3 && x < r[2] + 0.3 && z > r[1] - 0.3 && z < r[3] + 0.3);

export default {
  id: 'carillon', name: 'The Drowned Carillon', tagline: 'HE KEPT PLAYING AS THE SEA CAME UP THE TOWER.', tier: 11, act: 7,
  start: { x: 3, z: 14, face: Math.PI },
  bounds: BOUNDS, apron: false,
  gatesOpen: ['ropeGate', 'clavierGate'],
  ambience: {
    fog: 0x0a161c, fogNear: 58, fogFar: 124, moon: 2.2, moonColor: 0xa8e0e8, moonDir: [0.2, 1, -0.6], hemi: 1.45, hemiSky: 0x4a7a86, hemiGround: 0x081014,
    fill: 1.4, fillColor: 0x70a4ac, ambient: 0x12222a, ambientI: 0.85, rain: 0.9, drizzle: 0.3, lightning: true, weather: 'rain',
    grade: { gain: [0.9, 1.0, 1.07], lift: [0.0, 0.01, 0.018], sat: 0.76, vignette: 0.45, bloom: 0.3 },
    beams: [],
  },
  lamps: [{ id: 'door', x: -1.4, z: 11.6, sx: 1.2, sz: 0.3 }],
  items: [{ id: 'c1', x: 10.8, z: -10.4, ry: -Math.PI / 2, kind: 'tonic' }],
  hints: [
    { zone: [-3, 10, 9, 16], text: 'THE TOWER DOOR. THE BELLS ABOVE ARE PLAYING A HYMN NO ONE HAS SUNG IN A HUNDRED YEARS.' },
    { zone: [1.6, -18, 4.4, -14], text: 'UP THERE HE PLAYS. HE HAS NOT STOPPED SINCE THE SEA CAME.' },
  ],
  foes: [{ t: 'cantor', x: 3, z: 5 }],
  encounters: [
    { id: 'ropes', zone: [-5, -11.4, 11, 0.4], gates: ['ropeGate'], opens: ['stairGate'], msg: 'THE ROPES JERK. THE RINGERS COME DOWN THEM.', done: 'THE ROPES HANG STILL',
      waves: [
        { pre: true, foes: [{ t: 'ringer', x: -2.6, z: -6 }, { t: 'ringer', x: 8.6, z: -6.4 }, { t: 'cantor', x: 3, z: -10.6, face: 0 }] },
        { foes: [{ t: 'diver', x: 3, z: -2 }, { t: 'diver', x: -3, z: -10 }, { t: 'ringer', x: 9, z: -10 }, { t: 'cantor', x: -4, z: -1 }] },
      ] },
  ],
  boss: { type: 'carillonneur', x: 3, z: -36, face: 0, zone: [-8, -45, 14, -19], gates: ['clavierGate'], opens: ['exitGate', 'clavierGate'] },
  exit: { zone: [1.6, -52, 4.4, -50.4], to: 'end', requires: 'boss' },
  build(K, ctx) {
    P.water(ctx, BOUNDS[0] - 30, BOUNDS[1] - 30, BOUNDS[2] + 30, BOUNDS[3] + 30);
    const stone = W4.drown('#5a686c'), deck = W4.drown('#6a6458');
    slab(ctx, ...ROOMS[0], stone, 0x061014, { kerb: W4.verd(), depth: 0 }); slab(ctx, ...ROOMS[1], stone, 0x061014, { kerb: W4.verd(), depth: 0 });
    slab(ctx, ...ROOMS[2], deck, 0x061014, { kerb: W4.verd(), depth: 0 });
    for (const r of WAYS) slab(ctx, ...r, stone, 0x061014, { kerb: false, depth: 0 });
    P.voidFill(ctx, BOUNDS, WALKS, 1.0);
    const oak = M.wood('#3a2c20');

    // ------------------------------------------------ the landing at the tower door
    P.lantern(ctx, 8, 9, { ry: -0.6 }); P.sunkBell(ctx, -7, 6, 1.4, { ring: true }); K.fallenBody(ctx, 6.4, 12.6, 1.0, 0x10181a);

    // ------------------------------------------------ the ringing chamber: the ropes still hang from the dark
    for (const [x, z] of [[-3, -3], [0, -8], [6, -3.4], [9, -8.6], [-4, -10], [3, -5.6]]) { add2(ctx, oak, x, z); }
    rubble(ctx, -4.6, 0.6, 2, 1.4, 6); rubble(ctx, 10.6, -11, 2, 1.4, 6); P.bonePile(ctx, 9.6, -0.6, 0.6, 5);
    hangBell(ctx, -10, 0, -6, 1.4, { ring: true }); hangBell(ctx, 16, 0, -5, 1.2, { ring: true });
    ctx.marks.ropeGate = barrier3(ctx, 3, 1.4, 3.6, 'x', 'light', { open: true });
    ctx.marks.stairGate = barrier3(ctx, 3, -12.6, 3.6, 'x', 'light');

    // ------------------------------------------------ the clavier floor: the carillon hanging over it, the clavier at the far side
    bellFrame(ctx, -8.2, -42, -22, 4.2, [0.7, 0.85, 1.0, 0.85]); bellFrame(ctx, 14.2, -42, -22, 4.2, [0.8, 1.0, 0.9, 0.7]);
    for (let i = 0; i < 5; i++) for (const r of [0, 1]) hangBell(ctx, -4 + i * 3.6, 5 + r * 2.2, -41 + r * 2.6, 0.9 + ((i + r) % 3) * 0.25, { ring: (i + r) % 2 === 0 });
    clavier(ctx, 3, -44.2, oak);
    for (const [x, z] of [[-8, -19], [14, -19], [-8, -45], [14, -45]]) add2(ctx, oak, x, z, 5);
    P.lantern(ctx, -7.6, -30, { ry: 1.5 }); P.lantern(ctx, 13.6, -30, { ry: -1.5 });
    K.fallenBody(ctx, 9.4, -24, 0.7, 0x10181a); K.droppedSword(ctx, 10.2, -23.4, 2.4); P.bonePile(ctx, -5.6, -40, 0.6, 6);
    ctx.marks.clavierGate = barrier3(ctx, 3, -17.4, 3.6, 'x', 'light', { open: true });
    ctx.marks.exitGate = barrier3(ctx, 3, -47, 3.6, 'x', 'light');
    tower(ctx, -10, -64, 16, -53, 30, { tone: '#2a3a40', depth: 4 });

    // ------------------------------------------------ the storm and the sea round the tower
    for (const [x, z, s] of [[-14, -10, 1.6], [20, -14, 1.4], [-14, -34, 2.0], [20, -40, 1.8]]) P.sunkBell(ctx, x, z, s, { ring: true });
    for (const [x, y, z] of [[-13, 1.2, -24], [19, 1.1, -28], [-12, 1.3, 2], [19, 1.2, 4]]) P.wisp(ctx, x, y, z, { r: 1.3, color: 0x9af0e0 });
    for (const r of [[-16, -52, -11, 19], [17, -52, 22, 19]]) P.fogBank(ctx, ...r, { opacity: 0.1, y: -0.2, color: 0x6a8a90 });
    P.glints(ctx, wet, [BOUNDS]);
  },
};

// a bell rope hanging from the dark above, its sally (the woollen grip) at hand height
function add2(ctx, oak, x, z, h = 9) {
  add(ctx, box(0.05, h, 0.05), oak, x, h / 2 + 0.8, z, { cast: false });
  add(ctx, box(0.14, 0.5, 0.14), M.flat(0x7a2a2a), x, 1.6, z, { cast: false });
}
// the clavier: a long frame of wooden batons (the keys) on a bench, a pedal board below, a board behind
function clavier(ctx, x, z, oak) {
  add(ctx, box(5.2, 1.2, 0.8), oak, x, 0.6, z); add(ctx, box(5.2, 0.12, 1.2), oak, x, 1.26, z + 0.2);
  for (let i = 0; i < 16; i++) add(ctx, box(0.12, 0.08, 0.5), M.flat(i % 3 === 1 ? 0x2a2018 : 0xd8c8a8), x - 2.25 + i * 0.3, 1.36, z + 0.4, { cast: false });
  add(ctx, box(5.6, 2.6, 0.3), oak, x, 2.4, z - 0.4);
  solid(ctx, x - 2.7, z - 0.6, x + 2.7, z + 0.8, 2.6);
}
