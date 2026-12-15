// The Gilded Vault, area II: the Treasury of Years. (PROPOSAL: names and texts in this file are proposals for the author.)
// Past the round door: the hall of contracts, where the signed papers hang from the dark like washing, and below
// it the treasury floor, a wide gilt-checkered deck over the shaft, heaped with the coin the years were sold for.
// The Chancellor's desk stands at the far side. He is counting.
import * as K from '../kit.js';
import { slab, voidFill } from '../kit4.js';
import { barrier3 } from '../kit3.js';
import { M } from '../../engine/materials.js';
import { checkerFloor, brazier, urn, trunk, gilt } from '../props/heights.js';
import { coinHeap, ledgerShelf, scales, VAULT_AMBIENCE } from '../props/vault.js';

const ROOMS = [
  [-3, 8, 9, 16],        // the landing behind the round door
  [-6, -12, 12, 2],      // the hall of contracts (a fight)
  [-9, -46, 15, -18],    // the treasury floor (the Chancellor)
];
const WAYS = [[1.6, 2, 4.4, 8], [1.6, -18, 4.4, -12], [1.6, -52, 4.4, -46]];
const WALKS = [...ROOMS, ...WAYS];
const BOUNDS = [-16, -52, 22, 19];

export default {
  id: 'treasury', name: 'The Treasury of Years', tagline: 'SIX HUNDRED YEARS BOUGHT. NOT ONE OF THEM SPENT.', tier: 7, act: 8,
  start: { x: 3, z: 14, face: Math.PI },
  bounds: BOUNDS, apron: false,
  gatesOpen: ['hallGate', 'floorGate'],
  ambience: VAULT_AMBIENCE,
  lamps: [{ id: 'door', x: -1.4, z: 11.6, sx: 1.2, sz: 0.3 }],
  items: [{ id: 'c1', x: 10.8, z: -10.4, ry: -Math.PI / 2, kind: 'tonic' }],
  hints: [
    { zone: [-3, 10, 9, 16], text: 'CONTRACTS HANG FROM THE DARK. EVERY ONE IS SIGNED. EVERY ONE IS PAID.' },
    { zone: [1.6, -18, 4.4, -14], text: 'BELOW, SOMEONE IS COUNTING OUT LOUD. HE HAS REACHED A VERY LARGE NUMBER.' },
  ],
  foes: [{ t: 'tallyclerk', x: 3, z: 5 }],
  encounters: [
    { id: 'contracts', zone: [-5, -11.4, 11, 0.4], gates: ['hallGate'], opens: ['stairGate'], msg: 'THE COLLECTORS COME DOWN BETWEEN THE CONTRACTS', done: 'THE PAPERS STOP MOVING',
      waves: [
        { pre: true, foes: [{ t: 'collector', x: -2.6, z: -6 }, { t: 'collector', x: 8.6, z: -6.4 }, { t: 'tallyclerk', x: 3, z: -10.6, face: 0 }] },
        { foes: [{ t: 'knight', x: 3, z: -2 }, { t: 'tallyclerk', x: -3, z: -10 }, { t: 'collector', x: 9, z: -10 }, { t: 'tallyclerk', x: -4, z: -1 }] },
      ] },
  ],
  boss: { type: 'chancellor', x: 3, z: -36, face: 0, zone: [-8, -45, 14, -19], gates: ['floorGate'], opens: ['exitGate', 'floorGate'] },
  exit: { zone: [1.6, -52, 4.4, -50.4], to: 'end', requires: 'boss' },
  build(K2, ctx) {
    const stone = M.ashlar('#8a7a62'), deck = M.ashlar('#94825e');
    slab(ctx, ...ROOMS[0], stone, 0x0a0804, { kerb: gilt(), depth: 0 }); slab(ctx, ...ROOMS[1], stone, 0x0a0804, { kerb: gilt(), depth: 0 });
    slab(ctx, ...ROOMS[2], deck, 0x0a0804, { kerb: gilt(), depth: 0 });
    for (const r of WAYS) slab(ctx, ...r, stone, 0x0a0804, { kerb: false, depth: 0 });
    checkerFloor(ctx, -8.6, -45.6, 14.6, -18.4); checkerFloor(ctx, -5.6, -11.6, 11.6, 1.6);
    voidFill(ctx, BOUNDS, WALKS, 1.0);
    const wallTone = '#3a3026';

    // ------------------------------------------------ the landing behind the round door
    brazier(ctx, -1.8, 9.4); brazier(ctx, 7.8, 9.4); coinHeap(ctx, 7.4, 13.6, 0.6); urn(ctx, -2.2, 0, 14.6, 1.1);

    // ------------------------------------------------ the hall of contracts: papers hanging on cords from the dark
    for (const [x, z] of [[-3, -3], [0, -8], [6, -3.4], [9, -8.6], [-4, -10], [3, -5.6]]) contract(ctx, x, z);
    K.wall(ctx, -6, -12, 1.2, -12, 4.2, { tone: wallTone, thick: 0.5 }); K.wall(ctx, 4.8, -12, 12, -12, 4.2, { tone: wallTone, thick: 0.5 });
    ledgerShelf(ctx, -4.4, -11.4); ledgerShelf(ctx, 10.4, -11.4); trunk(ctx, 10.6, 0.8, 0.4, {}); K.fallenBody(ctx, -3.6, 0.4, 0.8, 0x18120c);
    ctx.marks.hallGate = barrier3(ctx, 3, 1.4, 3.4, 'x', 'light', { open: true });
    ctx.marks.stairGate = barrier3(ctx, 3, -12.6, 3.4, 'x', 'light');

    // ------------------------------------------------ the treasury floor: heaps of coin, the scales, his desk at the far side
    for (const [x, z, s] of [[-6.4, -21.4, 1.0], [12.4, -21.6, 0.9], [-6.6, -43, 1.2], [12.6, -42.6, 1.1], [-7, -32, 0.7], [13, -31, 0.7]]) coinHeap(ctx, x, z, s);
    scales(ctx, -5.2, -27); scales(ctx, 11.2, -27);
    chancellorDesk(ctx, -4.2, -43.6); // off the way out
    for (const [x, z] of [[-8.2, -19], [14.2, -19], [-8.2, -45.2], [14.2, -45.2]]) brazier(ctx, x, z);
    K.wall(ctx, -9, -46, 1.2, -46, 5, { tone: wallTone, thick: 0.6 }); K.wall(ctx, 4.8, -46, 15, -46, 5, { tone: wallTone, thick: 0.6 });
    ctx.marks.floorGate = barrier3(ctx, 3, -17.4, 3.4, 'x', 'light', { open: true });
    ctx.marks.exitGate = barrier3(ctx, 3, -47, 3.4, 'x', 'light');
  },
};

// a signed contract hanging on a cord from the dark: a pale sheet, a red seal
function contract(ctx, x, z) {
  K.add(ctx, K.box(0.03, 7, 0.03), M.flat(0x6a5a40), x, 5.2, z, { cast: false });
  K.add(ctx, K.box(0.6, 0.85, 0.03), M.flat(0xd8ccb0), x, 1.45, z, { cast: false, ry: (x * 7 + z * 3) % 1 });
  K.add(ctx, K.box(0.14, 0.14, 0.04), M.flat(0x8a1e1a), x, 1.2, z + 0.02, { cast: false });
}
// the Chancellor's desk: long, gilt-edged, a ledger the size of a door open on it, the chain that ties it to him
function chancellorDesk(ctx, x, z) {
  const oak = M.wood('#2a1e14');
  K.add(ctx, K.box(5.4, 1.3, 1.2), oak, x, 0.65, z); K.add(ctx, K.box(5.6, 0.1, 1.4), gilt(), x, 1.33, z);
  K.add(ctx, K.box(2.4, 0.08, 1.0), M.flat(0xd8ccb0), x, 1.42, z + 0.05);
  K.add(ctx, K.box(5.8, 3.2, 0.3), oak, x, 2.0, z - 0.8);
  K.solid(ctx, x - 2.8, z - 0.9, x + 2.8, z + 0.7, 2.6);
}
