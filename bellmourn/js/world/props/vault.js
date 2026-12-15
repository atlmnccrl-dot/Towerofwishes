// The Gilded Vault's furniture (levels/counting.js, levels/treasury.js): coin heaps, ledger shelves, the clerks'
// desks, the great scales, and the light of the place. (PROPOSAL: everything here.)
import { add, box, cyl, solid, solidCircle } from '../kit.js';
import { M } from '../../engine/materials.js';
import { gilt } from './heights.js';

// a heap of coins: a low gilt cone of stacked discs, a few loose coins round it (walkable round, solid in the middle)
export function coinHeap(ctx, x, z, s = 1) {
  const g = gilt();
  for (let i = 0; i < 4; i++) { const r = (0.9 - i * 0.2) * s; add(ctx, cyl(r * 0.8, r, 0.16 * s, 10), g, x, 0.08 * s + i * 0.15 * s, z, { cast: i === 0 }); }
  for (let i = 0; i < 6; i++) { const a = i * 1.1 + s; add(ctx, cyl(0.09, 0.09, 0.03, 8), g, x + Math.sin(a) * (1.0 * s + 0.2), 0.02, z + Math.cos(a) * (1.0 * s + 0.2), { cast: false }); }
  solidCircle(ctx, x, z, 0.6 * s, 0.6 * s);
}
// a shelf of ledgers against a wall: a dark frame, rows of spines in leather colours
export function ledgerShelf(ctx, x, z, ry = 0) {
  const along = Math.abs(Math.sin(ry)) < 0.5; const w = 2.2, d = 0.5, h = 3.0;
  const W = along ? w : d, D = along ? d : w;
  add(ctx, box(W, h, D), M.wood('#2a1e14'), x, h / 2, z);
  const cols = [0x5a1e18, 0x2a3a24, 0x3a2a14, 0x6a5020, 0x22283a];
  for (let r = 0; r < 4; r++) for (let i = 0; i < 6; i++) {
    const o = -w / 2 + 0.24 + i * 0.34; const y = 0.42 + r * 0.7; const c = cols[(r * 3 + i) % cols.length];
    const sx = along ? x + o : x + (ry > 0 ? 0.27 : -0.27), sz = along ? z + 0.27 : z + o;
    add(ctx, box(along ? 0.26 : 0.06, 0.5, along ? 0.06 : 0.26), M.flat(c), sx, y, sz, { cast: false });
  }
  solid(ctx, x - W / 2, z - D / 2, x + W / 2, z + D / 2, h);
}
// a clerk's high desk with an open ledger, an inkpot and a candle
export function desk(ctx, x, z, ry = 0) {
  add(ctx, box(1.4, 1.1, 0.8), M.wood('#3a2a1c'), x, 0.55, z, { ry });
  add(ctx, box(1.0, 0.04, 0.6), M.flat(0xd8ccb0), x, 1.13, z, { ry: ry + 0.1 });
  add(ctx, box(0.1, 0.1, 0.1), M.flat(0x101010), x + 0.5, 1.16, z);
  add(ctx, box(0.06, 0.2, 0.06), M.flat(0xe8e0c8), x - 0.55, 1.2, z); add(ctx, box(0.05, 0.06, 0.05), M.glow(0xffc860, 2.4), x - 0.55, 1.33, z);
  solid(ctx, x - 0.7, z - 0.4, x + 0.7, z + 0.4, 1.1);
}
// the great scales: a gilt beam on a post, a pan hanging at each end, coins in one, a ledger in the other
export function scales(ctx, x, z) {
  const g = gilt();
  add(ctx, box(0.9, 0.3, 0.9), M.ashlar('#4a4034'), x, 0.15, z); add(ctx, cyl(0.1, 0.14, 2.8, 8), g, x, 1.7, z);
  add(ctx, box(3.0, 0.12, 0.12), g, x, 3.1, z, { rz: 0.12 });
  for (const s of [-1, 1]) {
    const px = x + s * 1.4, py = 3.1 - s * 0.17;
    for (const o of [-0.2, 0.2]) add(ctx, box(0.03, 1.1, 0.03), g, px + o, py - 0.55, z, { cast: false });
    add(ctx, cyl(0.42, 0.32, 0.1, 10), g, px, py - 1.15, z);
  }
  add(ctx, cyl(0.24, 0.3, 0.16, 8), g, x - 1.4, 3.1 + 0.17 - 1.02, z); add(ctx, box(0.36, 0.08, 0.26), M.flat(0x3a2a14), x + 1.4, 3.1 - 0.17 - 1.06, z);
  solidCircle(ctx, x, z, 0.5, 1.4);
}
// the light of the vault: no sky, braziers and gold; a warm dark
export const VAULT_AMBIENCE = {
  fog: 0x1c150c, fogNear: 70, fogFar: 160, sky: 0x020202, moon: 1.4, moonColor: 0xe0c490, moonDir: [0.3, 1, -0.5], hemi: 1.9, hemiSky: 0x9a7a50, hemiGround: 0x241a0c,
  fill: 2.6, fillColor: 0xc8a870, ambient: 0x3a2c18, ambientI: 1.1, rain: 0, lightning: false, weather: 'dust',
  grade: { gain: [1.08, 0.98, 0.82], lift: [0.008, 0.006, 0.002], sat: 0.82, vignette: 0.42, bloom: 0.25 },
  beams: [],
};
