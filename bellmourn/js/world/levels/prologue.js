// Prologue — The Old Road. The last mile to the city gate in the rain: a walled road past a roadside
// graveyard and a wayside shrine. The training happens here (js/game/tutorial.js drives it).
// Outside the walk (dressing only, never in reach): the parish graveyard and its mortuary chapel behind the west wall,
// burnt cottages and dead firs beyond; the city's roofs and its belfry over the gate wall; on the near side the
// drowned fields, broken field walls and the old gibbet, kept low so nothing stands between the camera and a fight.
import { boulder, mound, snag, pine, brazier } from '../kit2.js';
import { fogBank as fogBank3 } from '../kit3.js';
export default {
  id: 'prologue', name: 'The Old Road', tagline: 'THE CITY IS DARK. THE ROAD IS NOT EMPTY.', tier: 0, tutorial: true,
  start: { x: 0, z: 27, face: Math.PI },
  bounds: [-11, -22, 11, 31],
  ambience: {
    fog: 0x1f2834, fogNear: 76, fogFar: 140, sky: 0x0b0f17, moon: 2.2, hemi: 0.8, rain: 1, lightning: true,
    beams: [{ x: 0, z: 22, r: 5, h: 26, from: [6, 0, -10], intensity: 70 }, { x: 0, z: 0, r: 6, h: 26, from: [6, 0, -10], intensity: 80 }],
  },
  lamps: [{ id: 'shrine', x: -4.2, z: -9.6, sx: 1.4, sz: 0.6 }],
  items: [],
  foes: [],
  exit: { zone: [-3, -22, 3, -18.5], to: 'gate' },
  build(K, ctx) {
    K.floor(ctx, -11, -22, 11, 31, K.M.dirt('#363a3a'));
    K.floor(ctx, -4, -22, 4, 31, K.M.cobble('#545e6c'), 0.02, 0.42);
    // the walls that line the road (far side tall, near side low and broken)
    K.wall(ctx, -6.2, -22, -6.2, 31, 3.2, { face: 1, buttress: 6 });
    K.fence(ctx, 6, -17, 6, 31, { kerb: 0.5 });
    // a roadside graveyard behind the west wall's gap
    for (const [x, z, r] of [[-8.6, 16, 0.2], [-9.4, 13.4, -0.3], [-8.4, 10.8, 0.1], [-9.6, 8.2, 0.4], [-8.8, 5.6, -0.2]]) K.grave(ctx, x, z, r);
    K.deadTree(ctx, -9, 20, 1.1); K.deadTree(ctx, 8.6, 12, 0.9); K.deadTree(ctx, 8.8, -4, 1.2);
    // things left on the road
    K.cart(ctx, 3.2, 19, 0.4); K.barrel(ctx, 4.4, 17.2); K.crate(ctx, -4.6, 6.4, { s: 0.7 });
    K.fallenBody(ctx, 1.6, 9.4, 2.4, 0x1c181a); K.droppedSword(ctx, 2.6, 8.6, 0.8);
    K.puddle(ctx, -1, 23, 2, 1.2); K.puddle(ctx, 1.4, 2, 1.6, 1); K.puddle(ctx, -1.6, -6, 1.4, 1.1);
    K.lamp(ctx, 4.6, 24.6); K.lamp(ctx, -5, 13); K.lamp(ctx, 4.6, 1.2); K.lamp(ctx, 4.4, -14);
    // the wayside shrine with the first warden's lamp
    K.statue(ctx, -7.6, -11.6);
    K.runeMark(ctx, -7.0, -10.6, '#e8c060'); // at the statue's foot, out of the arena
    // the city wall and its gate ahead (the way into Gallows Gate)
    K.wall(ctx, -11, -21.4, -3.6, -21.4, 6, { face: 1, buttress: 4, arches: 1 });
    K.wall(ctx, 3.6, -21.4, 11, -21.4, 6, { face: 1, buttress: 4, arches: 1, litArches: [0] });
    K.torch(ctx, -3.6, 2.6, -21.0, '+z'); K.torch(ctx, 3.0, 2.6, -21.0, '+z');
    outskirts(K, ctx);
  },
};

// ------------------------------------------------------------------ the outskirts (PROPOSAL: the dressing)
function outskirts(K, ctx) {
  const dirt = K.M.dirt('#2c3030'), dirtD = K.M.dirt('#262a2a'), mud = K.M.dirt('#232626');
  const R = mulberry(1777);
  // ground all round, so the road never ends at the edge of the world
  K.floor(ctx, -42, -22, -11, 31, dirt); K.floor(ctx, 11, -22, 36, 31, dirtD);
  K.floor(ctx, -42, 31, 36, 58, dirt); K.floor(ctx, -4, 31, 4, 58, K.M.cobble('#4c5562'), 0.02, 0.42);
  K.floor(ctx, -42, -48, 36, -22, K.M.cobble('#3e4652'));
  // ---- west: the parish graveyard behind the road wall, its chapel, the burnt cottages and dead firs
  K.fence(ctx, -24, -3, -7, -3, { kerb: 0.4, h: 1.7 }); K.fence(ctx, -24, -3, -24, 27, { kerb: 0.4, h: 1.7 }); K.fence(ctx, -24, 27, -7, 27, { kerb: 0.4, h: 1.7 });
  const keep = (x, z) => !(x > -10.2 && z > 4 && z < 17.5) && !(x < -14.5 && x > -21.5 && z > 5 && z < 15) && !(x < -18.5 && z > 18.5 && z < 23.5);
  for (const gx of [-9.6, -11.8, -14, -16.2, -18.4, -20.6, -22.6]) for (let gz = -1; gz < 26; gz += 2.4) {
    const x = gx + (R() - 0.5) * 0.5, z = gz + (R() - 0.5) * 0.6; if (!keep(x, z) || R() < 0.22) continue;
    if (R() < 0.18) K.statue(ctx, x, z, (R() - 0.5) * 0.6); else K.grave(ctx, x, z, (R() - 0.5) * 0.4 + (R() < 0.15 ? 0.5 : 0));
  }
  K.chapel(ctx, -18, 10, 5.2, 7.4, 5.2, { front: '+x', tone: '#30394a' });
  K.house(ctx, -21, 21, 3.2, 3.2, 3.0, { tone: '#2c3442', lit: 0, chimney: false, windowLights: false }); // a mausoleum
  K.lamp(ctx, -14.4, 6.2); // over the chapel's door
  for (const [x, z, sc] of [[-13.4, 16.2, 1.3], [-21.6, 13.4, 1.1], [-11.6, 24.6, 1.0], [-19.4, -1.6, 1.2], [-15.6, 2.4, 0.9]]) K.deadTree(ctx, x, z, sc);
  // beyond the graveyard: the cottages the night burnt out, the dead firs, and fog
  K.house(ctx, -31, 6, 5.6, 4.4, 3.4, { tone: '#2a2f38', lit: 0.12, windowLights: false });
  K.house(ctx, -32, 19, 4.6, 5.2, 3.0, { tone: '#2a2f38', lit: 0, windowLights: false, chimney: false });
  K.house(ctx, -30, -10, 6, 4.4, 4.2, { tone: '#2a2f38', lit: 0.25, windowLights: false });
  for (let i = 0; i < 16; i++) { const x = -27 - R() * 13, z = -18 + R() * 70; if (Math.abs(z - 6) < 4 && x > -35) continue; if (R() < 0.55) snag(ctx, x, z, 3 + R() * 2.2, 0x1c1a1a, { solid: false }); else pine(ctx, x, z, 5 + R() * 2.5, { snowy: false, tone: 0x141e1a, solid: false }); }
  fogBank3(ctx, -42, -20, -26, 56, { color: 0x6a7884, per: 34 });
  // ---- north: the city over its wall, roofs stepping up to the belfry where the bell hangs silent
  for (const [x, z, w, d, h] of [[-9, -26, 5, 4, 8], [-15, -27, 4.4, 4.6, 9.5], [-21, -26.5, 5, 4, 7], [7.5, -26, 4.6, 4, 8.5], [13.5, -27, 5, 4.4, 7.5], [19.5, -26, 4.4, 4.4, 9], [-5, -31, 5, 5, 10.5], [5, -31.5, 5, 5, 11], [-13, -33, 6, 5, 12], [13, -33, 5.6, 5, 10]])
    K.house(ctx, x, z, w, d, h, { tone: '#2e3646', lit: 0.4, windowLights: false });
  K.house(ctx, 0, -37, 4.6, 4.6, 19, { tone: '#2c3444', lit: 0.12, windowLights: false, chimney: false, roofH: 6.5 }); // the belfry
  // ---- east (the camera's side): drowned fields, broken field walls, a wayside cross, the old gibbet; all low
  for (const [z0, z1] of [[-17, -5], [-1.5, 11], [14.5, 30.5]]) K.wall(ctx, 13, z0, 13, z1, 1.0, { face: -1, thick: 0.5 });
  for (const [x, z, w, d] of [[9.4, 24, 3.4, 2.2], [16.5, 12, 4, 2.6], [9.8, -1, 2.6, 2], [17, -11, 4.4, 3], [18, 25, 3.6, 2.4]]) mound(ctx, x, z, w, d, 0.55, mud, { solid: false });
  for (let i = 0; i < 9; i++) boulder(ctx, 8 + R() * 14, -18 + R() * 48, 0.5 + R() * 0.7, K.M.flat(0x3a4048), { solid: false });
  K.gallows(ctx, 16.2, -10.5); brazier(ctx, 14.4, -7.4, { h: 0.7 }); // the gibbet by the gate road and its watch-fire, burnt low
  // the drainage ditch along the fence, then the ploughed strips of the drowned fields up to the field wall
  K.water(ctx, 6.9, -16.5, 8.6, 30.5, -0.12, 0x0d151b);
  for (let x = 9.6; x < 12.6; x += 0.95) for (const [z0, z1] of [[-15.5, -5.5], [-0.5, 10.5], [15.5, 29.5]]) mound(ctx, x, (z0 + z1) / 2, 0.55, z1 - z0, 0.18, K.M.dirt('#2a2c2a'), { solid: false });
  // a farmer's cart that never reached the gate: its load in the mud, a lantern still burning beside it
  K.cart(ctx, 10.8, 13.4, 1.1); K.barrel(ctx, 9.9, 15.2); K.barrel(ctx, 11.6, 15.6, { tipped: true }); K.crate(ctx, 12.2, 11.6, { s: 0.6 }); K.crate(ctx, 9.8, 11.9, { s: 0.5 });
  brazier(ctx, 9.4, 13.2, { h: 0.5, color: 0xffa040 });
  K.fallenBody(ctx, 10.2, 26.4, 0.7, 0x17191e); K.fallenBody(ctx, 11.6, -9.8, 2.1, 0x17191e);
  for (const [x, z] of [[7.6, 2.4], [7.9, -7.6], [8.0, 21], [7.5, 10.2]]) K.grave(ctx, x, z, (x * 7) % 0.6 - 0.3); // the road's own dead, buried where they fell
  brazier(ctx, 9.8, 3.4, { h: 0.35, color: 0xffb060, intensity: 3, dist: 5 }); // a mourner's candle-dish at their heads
  K.grave(ctx, 7.4, 28.6, 0.3); K.grave(ctx, 8.2, -13.2, -0.2);
  for (const [x, z, h] of [[10.4, 6, 2.4], [16.8, 19.5, 2.8], [20.5, -15, 3.2]]) snag(ctx, x, z, h, 0x1e1a18, { solid: false });
  K.puddle(ctx, 15.5, 4, 2.6, 1.6); K.puddle(ctx, 10.5, 16, 2, 1.2); K.puddle(ctx, 19, 28, 2.4, 1.4);
  fogBank3(ctx, 22, -20, 36, 56, { color: 0x6a7884, per: 34 });
  // ---- south: the road the warden came along, back into the rain
  K.wall(ctx, -6.2, 31, -6.2, 50, 3.2, { face: 1, buttress: 6 }); K.fence(ctx, 6, 31, 6, 50, { kerb: 0.5 });
  K.lamp(ctx, 4.6, 40); boulder(ctx, 5.2, 34.5, 0.5, K.M.ashlar('#4a5464'), { solid: false, sy: 1.6 }); // a milestone
  K.deadTree(ctx, -8.6, 36, 1.1); K.deadTree(ctx, 9, 44, 1.0);
  fogBank3(ctx, -20, 44, 22, 58, { color: 0x6a7884, per: 30 });
}
function mulberry(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
