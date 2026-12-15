// The Drowned Carillon, area I: The Tide Stair. (PROPOSAL: names and texts in this file are proposals for the author.)
// A causeway of drowned stone steps runs out across a black estuary at night toward the carillon tower; the
// tide has come over it. Broken lamp posts, bells fallen off the tower half sunk in the water, the stair's
// landings where the drowned ringers wait, a lamp terrace off to the side, the tide gate, the tower's foot.
import * as P from '../props/marsh.js';
import { hangBell } from '../props/choir.js';
import { slab, W4 } from '../kit4.js';
import { barrier3 } from '../kit3.js';
import { tower, spire } from '../props/belfry.js';

const ROOMS = [
  [-4, 6, 8, 15],        // the landing
  [-6, -14, 10, 0],      // the first landing of the stair (first fight)
  [12, -10, 20, -2],     // the lamp terrace (off to the side)
  [-5, -34, 9, -20],     // the tide gate (second fight)
  [-2, -44, 6, -38],     // the tower's foot
];
const WAYS = [[0.6, 0, 3.6, 6], [10, -7.4, 12, -4.6], [0.6, -20, 3.6, -14], [0.6, -38, 3.6, -34], [0.8, -50, 3.4, -44]];
const WALKS = [...ROOMS, ...WAYS];
const BOUNDS = [-14, -50, 24, 18];
const wet = (x, z) => !WALKS.some((r) => x > r[0] - 0.3 && x < r[2] + 0.3 && z > r[1] - 0.3 && z < r[3] + 0.3);

export default {
  id: 'tidestair', name: 'The Tide Stair', tagline: 'THE SEA CAME UP THE STEPS. THE BELLS WENT DOWN.', tier: 8, act: 7,
  start: { x: 2.1, z: 13, face: Math.PI },
  bounds: BOUNDS, apron: false,
  gatesOpen: ['stepGate'],
  ambience: {
    fog: 0x0c1a20, fogNear: 60, fogFar: 128, moon: 2.0, moonColor: 0x9ad0d8, moonDir: [-0.4, 1, -0.6], hemi: 1.5, hemiSky: 0x4a7a84, hemiGround: 0x0a1214,
    fill: 1.4, fillColor: 0x6a9aa4, ambient: 0x142228, ambientI: 0.85, rain: 0.8, drizzle: 0.3, lightning: true, weather: 'rain',
    grade: { gain: [0.9, 1.0, 1.06], lift: [0.0, 0.01, 0.016], sat: 0.72, vignette: 0.4 },
    beams: [],
  },
  lamps: [{ id: 'terrace', x: 17.6, z: -6, sx: -1.2, sz: 0 }],
  items: [{ id: 'c1', x: 18.8, z: -3.4, ry: -Math.PI / 2, kind: 'embers', amount: 320 }],
  hints: [
    { zone: [-4, 9, 8, 15], text: 'THE CARILLON STILL PLAYS. NO ONE HAS CLIMBED TO IT IN A HUNDRED TIDES.' },
    { zone: [0.6, -20, 3.6, -16], text: 'THE RINGERS DROWNED AT THEIR ROPES. THEY HAVE NOT LET GO.' },
    { zone: [-2, -44, 6, -40], text: 'THE TOWER. THE WAY GOES ON THROUGH THE REEF OF FALLEN BELLS.' },
  ],
  foes: [{ t: 'ringer', x: 2.2, z: 2.8 }, { t: 'cantor', x: 16.4, z: -8.4 }, { t: 'diver', x: 2.2, z: -36.6 }],
  encounters: [
    { id: 'steps', zone: [-5, -13.4, 9, -1.4], gates: ['stepGate'], opens: ['tideWay'], msg: 'THE DROWNED LET GO OF THEIR ROPES', done: 'THE WATER STILLS ON THE STEPS',
      waves: [
        { pre: true, foes: [{ t: 'ringer', x: -2.4, z: -8.6 }, { t: 'ringer', x: 6.6, z: -9.4 }, { t: 'cantor', x: 2, z: -12.4 }] },
        { foes: [{ t: 'diver', x: 7.6, z: -4 }, { t: 'ringer', x: -3.6, z: -4.4 }, { t: 'cantor', x: 6.6, z: -10.4 }] },
      ] },
    { id: 'tide', zone: [-4, -33.4, 8, -20.6], gates: ['tideWay'], opens: ['footGate'], msg: 'THE TIDE GATE GROANS OPEN. THE SEA COMES THROUGH.', done: 'THE TIDE DRAWS BACK',
      waves: [
        { pre: true, foes: [{ t: 'cantor', x: -2.4, z: -31, face: 0 }, { t: 'cantor', x: 6.8, z: -31.4, face: 0 }, { t: 'ringer', x: 2, z: -26 }] },
        { foes: [{ t: 'diver', x: -2.6, z: -23 }, { t: 'diver', x: 6.6, z: -23.4 }, { t: 'ringer', x: 2.2, z: -31 }] },
        { foes: [{ t: 'ringer', x: -2.4, z: -29 }, { t: 'ringer', x: 6.8, z: -29 }, { t: 'cantor', x: 2.2, z: -32.4 }, { t: 'diver', x: 2, z: -22 }] },
      ] },
  ],
  exit: { zone: [0.8, -50, 3.4, -48.4], to: 'bellreef' },
  build(K, ctx) {
    P.water(ctx, BOUNDS[0] - 30, BOUNDS[1] - 30, BOUNDS[2] + 30, BOUNDS[3] + 30);
    const stone = W4.drown('#5a6a6a'), step = W4.drown('#6a7a78'), kerb = W4.verd();
    for (const r of ROOMS) slab(ctx, ...r, stone, 0x061014, { kerb, depth: 0 });
    for (const r of WAYS) slab(ctx, ...r, step, 0x061014, { kerb: false, depth: 0 });
    // the stair's treads across each way (a riser every metre)
    for (const [x0, z0, x1, z1] of WAYS) { if (x1 - x0 > z1 - z0) continue; for (let z = z0 + 0.5; z < z1; z += 1) K.floor(ctx, x0 + 0.1, z, x1 - 0.1, z + 0.12, W4.verd(), 0.0, 0.06); }
    P.voidFill(ctx, BOUNDS, WALKS, 1.0);

    // ------------------------------------------------ the landing
    P.punt(ctx, 9.6, 13.2, 0.4); P.sunkBell(ctx, -7.4, 11.4, 1.6, { ring: true }); P.sunkBell(ctx, 11.6, 6.4, 1.1);
    P.lantern(ctx, -2.8, 13.6, { ry: 0.6 }); P.lantern(ctx, 6.8, 7.2, { ry: -0.8 });
    K.fallenBody(ctx, 5.2, 10.4, 1.1, 0x10181a); K.droppedSword(ctx, 6, 11, 2.2);
    P.log(ctx, -9, 3.4, 4.2, 0.5, P.WATER_Y + 0.05);

    // ------------------------------------------------ the first landing of the stair
    P.sunkBell(ctx, -4.6, -3.2, 1.3, { y: 0, sink: 0.32, solid: true, ring: true }); P.sunkBell(ctx, 8.4, -12, 1.0, { y: 0, sink: 0.3, solid: true });
    P.totem(ctx, -5, -12.6, 2.6, 0.3); P.lantern(ctx, 9, -1.4, { ry: -2.2 });
    P.bonePile(ctx, 6.2, -2.4, 0.5, 5); K.fallenBody(ctx, -1.6, -10.4, 0.6, 0x10181a);
    hangBell(ctx, -9, 0, -6, 1.3, { ring: true }); hangBell(ctx, 13.4, 0, -14, 1.0);
    ctx.marks.stepGate = barrier3(ctx, 2.1, -0.6, 3.6, 'x', 'light', { open: true });
    ctx.marks.tideWay = barrier3(ctx, 2.1, -14.6, 3.6, 'x', 'light');

    // ------------------------------------------------ the lamp terrace
    P.sunkBell(ctx, 19.2, -9.2, 0.9, { y: 0, sink: 0.3, solid: true, ring: true }); P.reeds(ctx, 21.4, -2.4, 0.6, 8);

    // ------------------------------------------------ the tide gate
    P.ruinWall(ctx, -5, -34, -5, -26, 1.2, 3.8); P.ruinWall(ctx, 9, -34, 9, -27, 1.0, 3.4, { gaps: 0.2 });
    P.sunkBell(ctx, 7.4, -22, 1.2, { y: 0, sink: 0.3, solid: true, ring: true }); P.sunkBell(ctx, -3, -32.6, 0.9, { y: 0, sink: 0.3, solid: true });
    P.lantern(ctx, -4, -21.2, { ry: 1.2 }); P.bonePile(ctx, 4.6, -32.4, 0.6, 6);
    hangBell(ctx, -9.4, 0, -28, 1.6, { ring: true }); hangBell(ctx, 13, 0, -24, 1.2, { ring: true });
    ctx.marks.footGate = barrier3(ctx, 2.1, -34.6, 3.6, 'x', 'light');

    // ------------------------------------------------ the tower's foot (it rises out of the water past the bounds)
    tower(ctx, -7, -64, 11, -52, 24, { tone: '#2a3a40', depth: 4 }); spire(ctx, 2, -58, 24, 7, 12); for (const [x, y] of [[-3, 16], [7, 16], [2, 20]]) hangBell(ctx, x, y, -51.2, 1.4, { ring: true });
    P.sunkBell(ctx, -1.2, -43, 0.8, { y: 0, sink: 0.3, solid: true }); P.lantern(ctx, 5.2, -39, { ry: -2.6 });

    // ------------------------------------------------ the estuary: bells half sunk far out, wisps, fog on the water
    for (const [x, z, s, ring] of [[-11, -20, 1.8, 1], [16, -22, 1.4, 0], [-10, -40, 1.2, 1], [18, -36, 2.0, 1], [-11, 2, 1.0, 0], [20, 10, 1.4, 1]]) P.sunkBell(ctx, x, z, s, { ring: !!ring });
    for (const [x, y, z] of [[-10, 1.2, -12], [15, 1.1, -16], [-8, 1.3, -32], [16, 1.2, -42], [12, 1.0, 12]]) P.wisp(ctx, x, y, z, { r: 1.3, color: 0x9af0e0 });
    for (const r of [[-14, -50, -7, 18], [13, -50, 24, -12], [20, -12, 24, 18]]) P.fogBank(ctx, ...r, { opacity: 0.1, y: -0.2, color: 0x6a8a90 });
    P.glints(ctx, wet, [BOUNDS]);
  },
};
