// The Drowned Carillon, area II: The Bell Reef. (PROPOSAL: names and texts in this file are proposals for the author.)
// Round the foot of the tower the bells that fell when the sea came in lie in a reef: great bells on their
// sides, stone heaped round them, the water breaking white between. Isles of rubble joined by fallen beams,
// a grotto under a cracked bell off to the side, the reef's heart where the tide pools, the tower door.
import * as P from '../props/marsh.js';
import { hangBell } from '../props/choir.js';
import { slab, W4 } from '../kit4.js';
import { barrier3 } from '../kit3.js';
import { tower, rubble } from '../props/belfry.js';

const ROOMS = [
  [-3, 8, 9, 16],        // the landing on the reef
  [-8, -12, 12, 2],      // the first isle (first fight)
  [-19, -9, -11, -1],    // the grotto under the cracked bell (a side fight)
  [-6, -40, 13, -20],    // the reef's heart (second fight)
  [-1, -50, 7, -44],     // the tower door
];
const WAYS = [[1.4, 2, 4.4, 8], [-11, -6.4, -8, -3.6], [1.4, -20, 4.4, -12], [1.4, -44, 4.4, -40], [1.6, -56, 4.2, -50]];
const WALKS = [...ROOMS, ...WAYS];
const BOUNDS = [-24, -56, 24, 19];
const wet = (x, z) => !WALKS.some((r) => x > r[0] - 0.3 && x < r[2] + 0.3 && z > r[1] - 0.3 && z < r[3] + 0.3);

export default {
  id: 'bellreef', name: 'The Bell Reef', tagline: 'EVERY BELL THAT FELL STILL HAS ONE NOTE LEFT IN IT.', tier: 9.5, act: 7,
  start: { x: 2.9, z: 14, face: Math.PI },
  bounds: BOUNDS, apron: false,
  gatesOpen: ['reefGate', 'grottoGate'],
  ambience: {
    fog: 0x0e1c22, fogNear: 60, fogFar: 128, moon: 2.1, moonColor: 0xa0d8e0, moonDir: [0.4, 1, -0.5], hemi: 1.5, hemiSky: 0x4a7e88, hemiGround: 0x0a1416,
    fill: 1.4, fillColor: 0x70a0a8, ambient: 0x14242a, ambientI: 0.85, rain: 0.6, drizzle: 0.4, lightning: true, weather: 'rain',
    grade: { gain: [0.9, 1.0, 1.06], lift: [0.0, 0.01, 0.016], sat: 0.74, vignette: 0.4 },
    beams: [],
  },
  lamps: [{ id: 'reef', x: 0, z: 11, sx: 1.2, sz: 0.3 }],
  items: [{ id: 'c1', x: -17.6, z: -2.6, ry: Math.PI / 2, kind: 'tonic' }, { id: 'c2', x: 11.4, z: -38, ry: -Math.PI / 2, kind: 'embers', amount: 380 }],
  hints: [
    { zone: [-3, 10, 9, 16], text: 'THE BELLS FELL WHEN THE SEA CAME IN. LISTEN: THEY STILL HUM.' },
    { zone: [-11, -6.4, -8, -3.6], text: 'A GROTTO UNDER A CRACKED BELL. SOMETHING SINGS INSIDE.' },
    { zone: [1.4, -44, 4.4, -41], text: 'THE TOWER DOOR. ABOVE, THE CARILLONNEUR IS STILL PLAYING.' },
  ],
  foes: [{ t: 'diver', x: 2.9, z: 5 }, { t: 'ringer', x: 2.9, z: -46.4 }],
  encounters: [
    { id: 'isle', zone: [-7, -11.4, 11, 0.4], gates: ['reefGate'], opens: ['heartWay'], msg: 'THE REEF RINGS. THE DROWNED CLIMB OUT OF IT.', done: 'THE REEF FALLS QUIET',
      waves: [
        { pre: true, foes: [{ t: 'ringer', x: -3, z: -6 }, { t: 'diver', x: 8, z: -7 }, { t: 'cantor', x: 3, z: -10.4 }] },
        { foes: [{ t: 'ringer', x: 8.6, z: -2 }, { t: 'cantor', x: -5.6, z: -10 }, { t: 'diver', x: -4, z: -1 }, { t: 'ringer', x: 3, z: -10 }] },
      ] },
    { id: 'grotto', zone: [-18.4, -8.4, -11.6, -1.6], gates: ['grottoGate'], opens: ['grottoGate'], msg: 'THE CRACKED BELL SINGS. THE GROTTO IS NOT EMPTY.', done: 'THE GROTTO IS STILL',
      waves: [
        { pre: true, foes: [{ t: 'cantor', x: -14, z: -3.4, face: 0 }, { t: 'cantor', x: -13, z: -7.4 }] },
        { foes: [{ t: 'diver', x: -15, z: -3 }, { t: 'ringer', x: -13, z: -7 }] },
      ] },
    { id: 'heart', zone: [-5, -39.4, 12, -20.6], gates: ['heartWay'], opens: ['doorGate'], msg: 'THE TIDE POOLS IN THE REEF\'S HEART', done: 'THE TIDE GOES OUT. THE DOOR STANDS OPEN.',
      waves: [
        { pre: true, foes: [{ t: 'ringer', x: -2, z: -30 }, { t: 'ringer', x: 9, z: -31 }, { t: 'cantor', x: 3.4, z: -37.6, face: 0 }, { t: 'diver', x: 3.4, z: -24 }] },
        { foes: [{ t: 'cantor', x: 0, z: -36.6 }, { t: 'cantor', x: 10.4, z: -37 }, { t: 'diver', x: 0, z: -24 }, { t: 'diver', x: 9.6, z: -23 }] },
        { foes: [{ t: 'ringer', x: 3.4, z: -36, elite: 'shielded' }, { t: 'ringer', x: -3.4, z: -26 }, { t: 'cantor', x: 10.6, z: -26 }, { t: 'diver', x: 3.4, z: -22 }] },
      ] },
  ],
  exit: { zone: [1.6, -56, 4.2, -54.4], to: 'carillon' },
  build(K, ctx) {
    P.water(ctx, BOUNDS[0] - 30, BOUNDS[1] - 30, BOUNDS[2] + 30, BOUNDS[3] + 30);
    const stone = W4.drown('#56666a'), beam = W4.drown('#4e5650');
    for (const r of ROOMS) slab(ctx, ...r, stone, 0x061014, { kerb: W4.verd(), depth: 0 });
    for (const r of WAYS) slab(ctx, ...r, beam, 0x061014, { kerb: false, depth: 0 });
    P.voidFill(ctx, BOUNDS, WALKS, 1.0);

    // ------------------------------------------------ the landing
    P.punt(ctx, -1.6, 15.6, -0.3); P.lantern(ctx, 8, 9.4, { ry: -0.6 });
    P.sunkBell(ctx, -6, 12.6, 1.8, { ring: true }); P.sunkBell(ctx, 13, 12, 1.4); K.fallenBody(ctx, 6, 13, 1.2, 0x10181a);

    // ------------------------------------------------ the first isle: great bells on their sides, stone heaped round them
    fallen(ctx, -5.6, -1.4, 0.9, 0.7); fallen(ctx, 9.8, -9.6, -1.1, 0.6);
    rubble(ctx, -6.4, -10.4, 2.4, 2, 8); rubble(ctx, 10.6, 0.8, 2.2, 1.8, 7);
    P.sunkBell(ctx, 4.6, -1.4, 0.9, { y: 0, sink: 0.3, solid: true, ring: true }); P.bonePile(ctx, -1.4, -10.6, 0.6, 6);
    hangBell(ctx, -12, 0, -14, 1.4, { ring: true }); hangBell(ctx, 16, 0, -6, 1.1);
    ctx.marks.reefGate = barrier3(ctx, 2.9, 1.4, 3.6, 'x', 'light', { open: true });
    ctx.marks.heartWay = barrier3(ctx, 2.9, -12.6, 3.6, 'x', 'light');

    // ------------------------------------------------ the grotto under the cracked bell
    P.sunkBell(ctx, -17.2, -7.2, 2.4, { y: 0, sink: 0.3, solid: true, ring: true, every: 4 }); P.wisp(ctx, -15, 1.2, -5, { r: 0.6, color: 0x9af0e0, light: 2.2 });
    ctx.marks.grottoGate = barrier3(ctx, -10.4, -5, 3, 'z', 'light', { open: true });

    // ------------------------------------------------ the reef's heart
    fallen(ctx, -3.4, -22.6, 0.4, 0.8); fallen(ctx, 10.6, -35.6, -2.4, 0.9); fallen(ctx, -3.6, -37.4, 2.0, 0.6);
    rubble(ctx, 10.4, -23, 2.6, 2.2, 8); P.sunkBell(ctx, 3.4, -30, 1.1, { y: 0, sink: 0.36, solid: true, ring: true });
    P.lantern(ctx, -4.8, -30, { ry: 1.5 }); P.lantern(ctx, 11.8, -29, { ry: -1.5 });
    hangBell(ctx, -10, 0, -30, 1.7, { ring: true }); hangBell(ctx, 17, 0, -34, 1.3, { ring: true });
    ctx.marks.doorGate = barrier3(ctx, 2.9, -40.6, 3.6, 'x', 'light');

    // ------------------------------------------------ the tower, rising out of the reef beyond the door
    tower(ctx, -8, -70, 14, -57, 28, { tone: '#2a3a40', depth: 4 });
    for (const [x, y] of [[-3, 20], [3, 23], [9, 20]]) hangBell(ctx, x, y, -56.2, 1.6, { ring: true });
    P.lantern(ctx, 6.2, -46, { ry: -2.4 });

    // ------------------------------------------------ the reef far out, the water breaking, wisps, fog
    for (const [x, z, s] of [[-20, -18, 2.2], [20, -20, 1.8], [-21, -42, 1.6], [20, -46, 2.4], [-20, 8, 1.4], [21, 6, 1.6]]) P.sunkBell(ctx, x, z, s, { ring: s > 1.7 });
    for (const [x, y, z] of [[-14, 1.2, -24], [17, 1.1, -14], [-12, 1.3, -46], [18, 1.2, -40]]) P.wisp(ctx, x, y, z, { r: 1.3, color: 0x9af0e0 });
    for (const r of [[-24, -56, -14, 19], [14, -56, 24, 19]]) P.fogBank(ctx, ...r, { opacity: 0.1, y: -0.2, color: 0x6a8a90 });
    P.glints(ctx, wet, [BOUNDS]);
  },
};

// a great bell lying on its side in the shallows, half buried in the stone (it blocks the way)
function fallen(ctx, x, z, ry, s) {
  P.sunkBell(ctx, x, z, 1.9 * s + 0.6, { y: 0, sink: 0.15, solid: true, ring: false, rx: 1.35, rz: ry * 0.3 });
}
