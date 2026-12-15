// The Gilded Vault, area I: the Counting Halls. (PROPOSAL: names and texts in this file are proposals for the author.)
// Under Crown Heights the Chancery cut its counting floors out of the rock: slabs of gilt-checkered stone over a
// dark shaft, joined by narrow stairs. Ledger shelves, scales, coin heaps, the clerks' desks, the debt-collectors'
// lanterns; a strongroom off to the side; the ledger gallery; the treasury door at the bottom.
import * as K from '../kit.js';
import { slab, voidFill } from '../kit4.js';
import { barrier3 } from '../kit3.js';
import { M } from '../../engine/materials.js';
import { checkerFloor, brazier, urn, trunk, gilt } from '../props/heights.js';
import { coinHeap, ledgerShelf, scales, desk, VAULT_AMBIENCE } from '../props/vault.js';

const ROOMS = [
  [-4, 6, 8, 15],        // the landing at the foot of the Heights' stair
  [-7, -14, 11, 0],      // the counting floor (first fight)
  [13, -10, 21, -2],     // the strongroom (off to the side)
  [-6, -34, 10, -20],    // the ledger gallery (second fight)
  [-1, -44, 5, -38],     // the treasury door
];
const WAYS = [[0.6, 0, 3.6, 6], [11, -7.4, 13, -4.6], [0.6, -20, 3.6, -14], [0.6, -38, 3.6, -34], [0.8, -50, 3.4, -44]];
const WALKS = [...ROOMS, ...WAYS];
const BOUNDS = [-14, -50, 24, 18];

export default {
  id: 'counting', name: 'The Counting Halls', tagline: 'EVERY YEAR SOLD IN THE CITY WAS WRITTEN DOWN HERE.', tier: 6, act: 8,
  start: { x: 2.1, z: 13, face: Math.PI },
  bounds: BOUNDS, apron: false,
  gatesOpen: ['floorGate'],
  ambience: VAULT_AMBIENCE,
  lamps: [{ id: 'strongroom', x: 17.6, z: -6, sx: -1.2, sz: 0 }],
  items: [{ id: 'c1', x: 19.6, z: -3.4, ry: -Math.PI / 2, kind: 'embers', amount: 300 }],
  hints: [
    { zone: [-4, 9, 8, 15], text: 'THE CHANCERY\'S STAIR. THE GOLD DOWN HERE WAS PAID IN YEARS, NOT COIN.' },
    { zone: [0.6, -20, 3.6, -16], text: 'EACH LEDGER IS A STREET. EACH LINE IS SOMEONE WHO SOLD THEIR OLD AGE.' },
    { zone: [-1, -44, 5, -40], text: 'THE TREASURY DOOR. HE IS STILL COUNTING ON THE OTHER SIDE.' },
  ],
  foes: [{ t: 'collector', x: 2.2, z: 2.8 }, { t: 'tallyclerk', x: 15.6, z: -4.6 }, { t: 'knight', x: 2.2, z: -36.6 }],
  encounters: [
    { id: 'floor', zone: [-6, -13.4, 10, -1.4], gates: ['floorGate'], opens: ['galleryWay'], msg: 'THE CLERKS LOOK UP FROM THEIR BOOKS', done: 'THE PENS ARE STILL',
      waves: [
        { pre: true, foes: [{ t: 'collector', x: -2.4, z: -8.6 }, { t: 'collector', x: 6.6, z: -9.4 }, { t: 'tallyclerk', x: 2, z: -12.4 }] },
        { foes: [{ t: 'tallyclerk', x: 8.6, z: -3 }, { t: 'collector', x: -1.2, z: -3.4 }, { t: 'knight', x: 6.6, z: -11.4 }] },
      ] },
    { id: 'gallery', zone: [-5, -33.4, 9, -20.6], gates: ['galleryWay'], opens: ['doorGate'], msg: 'THE COLLECTORS CALL IN THE DEBT', done: 'THE ACCOUNT IS CLOSED',
      waves: [
        { pre: true, foes: [{ t: 'tallyclerk', x: -2.4, z: -31, face: 0 }, { t: 'tallyclerk', x: 6.8, z: -31.4, face: 0 }, { t: 'collector', x: 2, z: -26 }] },
        { foes: [{ t: 'knight', x: -2.6, z: -23 }, { t: 'collector', x: 6.6, z: -23.4 }, { t: 'tallyclerk', x: 2.2, z: -31 }] },
        { foes: [{ t: 'collector', x: -2.4, z: -29 }, { t: 'collector', x: 6.8, z: -29 }, { t: 'tallyclerk', x: 2.2, z: -32.4 }, { t: 'knight', x: 2, z: -22 }] },
      ] },
  ],
  exit: { zone: [0.8, -50, 3.4, -48.4], to: 'treasury' },
  build(K2, ctx) {
    const stone = M.ashlar('#8a7a62'), step = M.ashlar('#9a8a70'), kerb = gilt();
    for (const r of ROOMS) slab(ctx, ...r, stone, 0x0a0804, { kerb, depth: 0 });
    for (const r of WAYS) slab(ctx, ...r, step, 0x0a0804, { kerb: false, depth: 0 });
    for (const [x0, z0, x1, z1] of WAYS) { if (x1 - x0 > z1 - z0) continue; for (let z = z0 + 0.5; z < z1; z += 1) K.floor(ctx, x0 + 0.1, z, x1 - 0.1, z + 0.12, M.ashlar('#3a3228'), 0.0, 0.06); }
    for (const r of [ROOMS[1], ROOMS[3]]) checkerFloor(ctx, r[0] + 0.4, r[1] + 0.4, r[2] - 0.4, r[3] - 0.4);
    voidFill(ctx, BOUNDS, WALKS, 1.0);
    // the far wall of each room, cut where the stair goes on
    const wallTone = '#3a3026';
    for (const [x0, z0, x1] of [[-4, 6, 8], [-7, -14, 11], [-6, -34, 10]]) { K.wall(ctx, x0, z0, 0.4, z0, 4.2, { tone: wallTone, thick: 0.5 }); K.wall(ctx, 3.8, z0, x1, z0, 4.2, { tone: wallTone, thick: 0.5 }); }
    K.wall(ctx, 13, -10, 21, -10, 3.6, { tone: wallTone, thick: 0.5 });

    // ------------------------------------------------ the landing
    brazier(ctx, -2.6, 13.4); brazier(ctx, 6.8, 13.4); urn(ctx, -3, 0.0, 7.4, 1.1); urn(ctx, 7, 0.0, 7.4, 1.1);
    K.fallenBody(ctx, 5.2, 10.4, 1.1, 0x18120c); coinHeap(ctx, -2.4, 9.6, 0.7);

    // ------------------------------------------------ the counting floor: desks in rows, shelves at the far wall
    for (const [x, z] of [[-4, -4], [-4, -9], [8, -4], [8, -9]]) desk(ctx, x, z, Math.PI);
    for (const x of [-5.6, -2.6, 6.8, 9.6]) ledgerShelf(ctx, x, -13.4);
    scales(ctx, 2.1, -6.8); coinHeap(ctx, -5.8, -1.6, 0.8); coinHeap(ctx, 9.8, -12.2, 0.6);
    brazier(ctx, -6.2, -0.8); brazier(ctx, 10.2, -0.8);
    ctx.marks.floorGate = barrier3(ctx, 2.1, -0.4, 3.4, 'x', 'light', { open: true });
    ctx.marks.galleryWay = barrier3(ctx, 2.1, -14.6, 3.4, 'x', 'light');

    // ------------------------------------------------ the strongroom: chests and heaps behind a grille
    trunk(ctx, 15, -8.6, 0.2, {}); trunk(ctx, 19.4, -8.8, -0.3, {}); coinHeap(ctx, 17.2, -8.4, 1.0); coinHeap(ctx, 20, -6, 0.6);

    // ------------------------------------------------ the ledger gallery
    for (const z of [-22, -26, -30]) { ledgerShelf(ctx, -5.4, z, Math.PI / 2); ledgerShelf(ctx, 9.4, z, -Math.PI / 2); }
    for (const x of [-3.6, -0.6, 4.8, 7.8]) ledgerShelf(ctx, x, -33.4);
    scales(ctx, 2.1, -27); coinHeap(ctx, -3.4, -21.4, 0.6); K.fallenBody(ctx, 6.4, -24.6, 0.6, 0x18120c);
    brazier(ctx, -5.2, -20.8); brazier(ctx, 9.2, -20.8);
    ctx.marks.doorGate = barrier3(ctx, 2.1, -34.6, 3.4, 'x', 'light');

    // ------------------------------------------------ the treasury door: a round vault door in the rock, ajar
    K.wall(ctx, -1, -44, 0.6, -44, 5, { tone: wallTone, thick: 0.6 }); K.wall(ctx, 3.6, -44, 5, -44, 5, { tone: wallTone, thick: 0.6 });
    K.add(ctx, K.cyl(2.6, 2.6, 0.5, 20), gilt(), -2.6, 2.6, -45.2, { rx: Math.PI / 2 });
    for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; K.add(ctx, K.box(0.18, 0.18, 0.7), M.ironLit(), -2.6 + Math.sin(a) * 1.9, 2.6 + Math.cos(a) * 1.9, -44.9); }
    brazier(ctx, -0.4, -39); brazier(ctx, 4.6, -39);
  },
};
