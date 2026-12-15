// The Drowned Carillon, area II (the other road): the Sunken Streets of Veyr. (PROPOSAL: names and texts in this
// file are proposals for the author.) Where the tide goes out far enough, the old city shows: a street of drowned
// houses with the water to the doorsteps, a merchant ship that broke its back across the square, the record house
// where Veyr wrote down every ship its reef-bells rang home, and the sea gate toward the carillon tower.
import * as P from '../props/marsh.js';
import { hangBell } from '../props/choir.js';
import { slab, W4 } from '../kit4.js';
import { barrier3 } from '../kit3.js';
import { tower } from '../props/belfry.js';
import { ledgerShelf } from '../props/vault.js';
import { M } from '../../engine/materials.js';
import { add, box, solid } from '../kit.js';

const ROOMS = [
  [-4, 6, 8, 15],        // the landing at the end of the street
  [-7, -14, 11, 0],      // the drowned street (first fight)
  [-19, -10, -10, -2],   // the record house (off to the side)
  [-7, -36, 12, -20],    // the square, the wreck across it (second fight)
  [-1, -46, 5, -40],     // the sea gate
];
const WAYS = [[0.6, 0, 3.6, 6], [-10, -7.4, -7, -4.6], [0.6, -20, 3.6, -14], [0.6, -40, 3.6, -36], [0.8, -52, 3.4, -46]];
const WALKS = [...ROOMS, ...WAYS];
const BOUNDS = [-24, -52, 24, 18];
const wet = (x, z) => !WALKS.some((r) => x > r[0] - 0.3 && x < r[2] + 0.3 && z > r[1] - 0.3 && z < r[3] + 0.3);

export default {
  id: 'veyr', name: 'The Sunken Streets', tagline: 'AT LOW TIDE, VEYR COMES UP TO BREATHE.', tier: 9.5, act: 7,
  start: { x: 2.1, z: 13, face: Math.PI },
  bounds: BOUNDS, apron: false,
  gatesOpen: ['streetGate', 'recordGate'],
  ambience: {
    fog: 0x0e1c22, fogNear: 60, fogFar: 128, moon: 2.1, moonColor: 0xa0d8e0, moonDir: [-0.3, 1, -0.6], hemi: 1.5, hemiSky: 0x4a7e88, hemiGround: 0x0a1416,
    fill: 1.4, fillColor: 0x70a0a8, ambient: 0x14242a, ambientI: 0.85, rain: 0.5, drizzle: 0.4, lightning: true, weather: 'rain',
    grade: { gain: [0.9, 1.0, 1.06], lift: [0.0, 0.01, 0.016], sat: 0.74, vignette: 0.4 },
    beams: [],
  },
  lamps: [{ id: 'street', x: -1.4, z: 11, sx: 1.2, sz: 0.3 }],
  items: [{ id: 'c1', x: -17.4, z: -3.2, ry: Math.PI / 2, kind: 'tonic' }, { id: 'c2', x: 10.6, z: -34, ry: -Math.PI / 2, kind: 'embers', amount: 380 }],
  hints: [
    { zone: [-4, 9, 8, 15], text: 'VEYR. THE TIDE IS OUT, AND THE CITY IS STILL HERE, WAITING FOR IT TO COME BACK.' },
    { zone: [-10, -7.4, -7, -4.6], text: 'THE RECORD HOUSE. EVERY SHIP THE BELLS RANG HOME, AND EVERY ONE THEY DID NOT.' },
    { zone: [0.6, -20, 3.6, -16], text: 'A SHIP BROKE ITS BACK ACROSS THE SQUARE. ITS CARGO WAS BELLS.' },
    { zone: [-1, -46, 5, -42], text: 'THE SEA GATE. THE CARILLON IS PLAYING BEYOND IT.' },
  ],
  foes: [{ t: 'angler', x: 2.2, z: 2.8 }, { t: 'cantor', x: 2.2, z: -38.6 }],
  encounters: [
    { id: 'street', zone: [-6, -13.4, 10, -1.4], gates: ['streetGate'], opens: ['squareWay'], msg: 'SOMETHING LIGHTS A LAMP UNDER THE WATER', done: 'THE LIGHTS GO OUT IN THE STREET',
      waves: [
        { pre: true, foes: [{ t: 'angler', x: -2.4, z: -8.6 }, { t: 'ringer', x: 6.6, z: -9.4 }, { t: 'cantor', x: 2, z: -12.4 }] },
        { foes: [{ t: 'diver', x: 8.6, z: -3 }, { t: 'angler', x: -3.6, z: -4.4 }, { t: 'cantor', x: 6.6, z: -11.4 }] },
      ] },
    { id: 'records', zone: [-18.4, -9.4, -10.6, -2.6], gates: ['recordGate'], opens: ['recordGate'], msg: 'THE CLERKS OF VEYR ARE STILL AT THEIR DESKS', done: 'THE RECORDS ARE QUIET',
      waves: [
        { pre: true, foes: [{ t: 'cantor', x: -14, z: -4, face: 0 }, { t: 'angler', x: -13, z: -8 }] },
        { foes: [{ t: 'diver', x: -16, z: -4 }, { t: 'ringer', x: -12, z: -8 }] },
      ] },
    { id: 'square', zone: [-6, -35.4, 11, -20.6], gates: ['squareWay'], opens: ['seaGate'], msg: 'THE WRECK GROANS. THE DEEP COMES UP THROUGH ITS HULL.', done: 'THE SQUARE DRAINS. THE SEA GATE STANDS OPEN.',
      waves: [
        { pre: true, foes: [{ t: 'angler', x: -5.4, z: -33.4 }, { t: 'angler', x: 7.4, z: -29 }, { t: 'cantor', x: 2, z: -34.4, face: 0 }] },
        { foes: [{ t: 'diver', x: -3, z: -23 }, { t: 'diver', x: 10.6, z: -26 }, { t: 'ringer', x: 2.2, z: -31 }] },
        { foes: [{ t: 'angler', x: 2, z: -33, elite: 'shielded' }, { t: 'ringer', x: -3.4, z: -25 }, { t: 'cantor', x: 9.6, z: -26 }, { t: 'diver', x: 2, z: -22 }] },
      ] },
  ],
  exit: { zone: [0.8, -52, 3.4, -50.4], to: 'carillon' },
  build(K, ctx) {
    P.water(ctx, BOUNDS[0] - 30, BOUNDS[1] - 30, BOUNDS[2] + 30, BOUNDS[3] + 30);
    const stone = W4.drown('#5a6a6a'), cobble = W4.drown('#64706c'), kerb = W4.verd();
    for (const r of ROOMS) slab(ctx, ...r, r === ROOMS[1] || r === ROOMS[3] ? cobble : stone, 0x061014, { kerb, depth: 0 });
    for (const r of WAYS) slab(ctx, ...r, stone, 0x061014, { kerb: false, depth: 0 });
    P.voidFill(ctx, BOUNDS, WALKS, 1.0);

    // ------------------------------------------------ the landing: a broken lamp, a punt tied to nothing
    P.punt(ctx, 9.6, 13.2, 0.4); P.lantern(ctx, -2.8, 13.6, { ry: 0.6 }); P.sunkBell(ctx, -7.4, 11.4, 1.4, { ring: true });
    K.fallenBody(ctx, 5.2, 10.4, 1.1, 0x10181a);

    // ------------------------------------------------ the drowned street: house fronts along its far side, doors to the water
    for (const [x, w, h] of [[-5.2, 3.2, 5.2], [-1.4, 3.0, 6.0], [6.8, 3.4, 5.6], [10.2, 2.6, 4.8]]) houseFront(ctx, x, -14.4, w, h);
    P.lantern(ctx, -6.2, -1.2, { ry: 1.2 }); P.lantern(ctx, 10.2, -1.2, { ry: -1.2 }); P.bonePile(ctx, 8.6, -6.4, 0.5, 5);
    P.sunkBell(ctx, -4.6, -4.4, 0.9, { y: 0, sink: 0.3, solid: true, ring: true });
    ctx.marks.streetGate = barrier3(ctx, 2.1, -0.4, 3.4, 'x', 'light', { open: true });
    ctx.marks.squareWay = barrier3(ctx, 2.1, -14.6, 3.4, 'x', 'light');

    // ------------------------------------------------ the record house: shelves of sea-swollen ledgers
    P.ruinWall(ctx, -19, -10, -10, -10, 2.4, 4.2); P.ruinWall(ctx, -19, -10, -19, -2, 1.6, 3.6, { gaps: 0.2 });
    ledgerShelf(ctx, -17.6, -9.4); ledgerShelf(ctx, -13.4, -9.4); ledgerShelf(ctx, -18.4, -6, Math.PI / 2);
    ctx.marks.recordGate = barrier3(ctx, -9.6, -6, 2.8, 'z', 'light', { open: true });

    // ------------------------------------------------ the square: the wreck broken across it, its cargo of bells spilled
    wreck(ctx, -3.2, -28.4);
    for (const [x, z, s] of [[8.4, -23.6, 0.9], [10, -31, 1.1], [5.6, -34.2, 0.8]]) P.sunkBell(ctx, x, z, s, { y: 0, sink: 0.3, solid: true, ring: s > 1 });
    P.lantern(ctx, 11.4, -21, { ry: -1.5 }); P.totem(ctx, -6.2, -21.2, 2.6, 0.3);
    hangBell(ctx, -11, 0, -26, 1.4, { ring: true }); hangBell(ctx, 16, 0, -30, 1.2, { ring: true });
    ctx.marks.seaGate = barrier3(ctx, 2.1, -36.6, 3.4, 'x', 'light');

    // ------------------------------------------------ the sea gate, the carillon tower beyond
    P.ruinWall(ctx, -1, -46, 0.6, -46, 2.8, 4.4); P.ruinWall(ctx, 3.6, -46, 5, -46, 2.8, 4.4);
    tower(ctx, -6, -66, 12, -55, 26, { tone: '#2a3a40', depth: 4 }); for (const [x, y] of [[-1, 18], [5, 21], [10, 18]]) hangBell(ctx, x, y, -54.2, 1.4, { ring: true });

    // ------------------------------------------------ the bay: roofs of drowned houses, bells, wisps, fog
    for (const [x, z, w] of [[-16, -20, 4], [-15, -36, 5], [17, -16, 4], [18, -40, 5], [-14, 8, 4], [17, 6, 4]]) roofIsle(ctx, x, z, w);
    for (const [x, y, z] of [[-12, 1.2, -14], [15, 1.1, -24], [-10, 1.3, -40], [16, 1.2, -46]]) P.wisp(ctx, x, y, z, { r: 1.3, color: 0x9af0e0 });
    for (const r of [[-24, -52, -20, 18], [20, -52, 24, 18]]) P.fogBank(ctx, ...r, { opacity: 0.1, y: -0.2, color: 0x6a8a90 });
    P.glints(ctx, wet, [BOUNDS]);
  },
};

// a drowned house front: a wall with a door and two windows, a roof edge, weed hanging from the sills
function houseFront(ctx, x, z, w, h) {
  const wall = W4.drown('#4a5a5c'), dark = M.flat(0x081014);
  add(ctx, box(w, h, 0.5), wall, x, h / 2, z); add(ctx, box(w + 0.3, 0.3, 0.9), W4.verd(), x, h + 0.1, z + 0.1);
  add(ctx, box(0.9, 1.7, 0.06), dark, x, 0.85, z + 0.27); for (const s of [-1, 1]) add(ctx, box(0.6, 0.7, 0.06), dark, x + s * w * 0.28, h * 0.62, z + 0.27);
  for (const s of [-1, 1]) add(ctx, box(0.08, 0.6, 0.05), M.flat(0x2a4a30), x + s * w * 0.28, h * 0.62 - 0.6, z + 0.29, { cast: false });
  solid(ctx, x - w / 2, z - 0.25, x + w / 2, z + 0.25, h);
}
// the wreck: a merchant ship's hull broken in two across the square, ribs showing, the mast down
function wreck(ctx, x, z) {
  const oak = M.wood('#2e2a22'), dark = M.wood('#1e1a14');
  add(ctx, box(2.4, 1.6, 5.4), oak, x, 0.8, z, { ry: 0.35 }); add(ctx, box(2.0, 0.3, 5.0), dark, x, 1.65, z, { ry: 0.35 });
  for (let i = 0; i < 4; i++) add(ctx, box(0.18, 1.4, 0.18), dark, x + 2.2 + i * 0.5, 1.2, z - 1.6 + i * 1.1, { rz: 0.5 });
  add(ctx, box(0.22, 0.22, 8.0), oak, x + 3.6, 0.3, z + 1.2, { ry: -0.9 });
  solid(ctx, x - 1.5, z - 2.8, x + 1.5, z + 2.8, 1.8);
}
// the roof of a drowned house out in the bay: a ridge above the water
function roofIsle(ctx, x, z, w) {
  const slate = W4.drown('#3a4448');
  add(ctx, box(w, 0.2, 2.2), slate, x, 0.5, z - 0.6, { rx: 0.5, cast: false }); add(ctx, box(w, 0.2, 2.2), slate, x, 0.5, z + 0.6, { rx: -0.5, cast: false });
}
