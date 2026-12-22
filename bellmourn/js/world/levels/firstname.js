// The first door: the Cathedral of the First Name (docs/transition/BOSSES.md). PROPOSAL: names and texts here.
// The Bell's bronze cracks and there is a door behind it, and behind the door an office: a queue of plaster people
// who were told to wait, a room of desks where names were given out, and a nave ruled like a page, with the
// register for its far wall. The First Shepherd keeps it, and is still writing.
import * as P from '../props/firstname.js';
import { slab, span, voidFill, barrier4, motes, depths } from '../kit4.js';

const ROOMS = [
  [-5, 10, 5, 19],        // the threshold: the door you came through
  [-10, -9, 10, 6],       // the queue (first fight)
  [-11, -29, 9, -13],     // the desks where the names were given (second fight)
  [12, -26, 19, -17],     // the blank room (a chest)
  [-10, -54, 10, -33],    // the nave (Athoth)
];
const WAYS = [[-1.7, 6, 1.7, 10], [-1.7, -13, 1.7, -9], [9, -23, 12, -19.6], [-1.7, -33, 1.7, -29]];
const WALKS = [...ROOMS, ...WAYS], BOUNDS = [-16, -62, 24, 24];

export default {
  id: 'firstname', name: 'The Cathedral of the First Name', tagline: 'EVERYONE HERE WAS TOLD WHO THEY WERE. SOMEONE HAD TO DO THE TELLING.', tier: 11, act: 2, door: 1, palette: 8,
  start: { x: 0, z: 17, face: Math.PI }, bounds: BOUNDS, apron: false, gatesOpen: ['inGate', 'blankGate', 'naveGate'],
  ambience: {
    fog: 0x0a0a12, fogNear: 66, fogFar: 150, background: 0x060609, moon: 3.1, moonColor: 0xfff4e2, moonDir: [0.5, 1, 0.4], hemi: 1.9, hemiSky: 0xd8d8ec, hemiGround: 0x2a2434, fill: 1.2, fillColor: 0xa8a8d0, ambient: 0x24222e, ambientI: 1,
    rain: 0, drizzle: 0, lightning: false, weather: 'dust', grade: { gain: [1.0, 0.97, 0.93], lift: [0.006, 0.006, 0.012], sat: 0.9, vignette: 0.46, bloom: 0.36 }, beams: [],
  },
  lamps: [{ id: 'threshold', x: 3.4, z: 13, sx: -1.2, sz: 0.3 }],
  items: [{ id: 'c1', x: 17.6, z: -21.5, ry: -Math.PI / 2, kind: 'embers', amount: 420 }],
  hints: [
    { zone: [-5, 12, 5, 19], text: 'THE DOOR BEHIND THE BELL. IT WAS NEVER LOCKED. NOBODY LOOKED UP.' },
    { zone: [-1.7, 5, 1.7, 9], text: 'THEY ARE WAITING IN LINE. THE LINE HAS NEVER MOVED.' },
    { zone: [-1.7, -13, 1.7, -9], text: 'THE SAME NOTCHED TABLET AS IN THE GAOL. THIS IS WHERE THEY CAME FROM.' },
    { zone: [12, -26, 19, -17], text: 'A TABLET WITH NOTHING ON IT. IT HAS BEEN RUBBED OUT FORTY-ONE TIMES.' },
    { zone: [-1.7, -33, 1.7, -29], text: 'A PEN IS SCRATCHING ON THE OTHER SIDE.' },
  ],
  foes: [{ t: 'hushed', x: -1, z: 1 }, { t: 'tallyclerk', x: -3, z: -20 }],
  encounters: [
    { id: 'queue', zone: [-9.4, -8.4, 9.4, 5.4], gates: ['inGate'], opens: ['deskGate', 'inGate'], msg: 'SOMEONE HAS STEPPED OUT OF LINE', done: 'THE LINE CLOSES UP AGAIN',
      waves: [{ pre: true, foes: [{ t: 'hushed', x: -3, z: -3 }, { t: 'hushed', x: 3, z: -4 }, { t: 'hushed', x: 0, z: -6 }, { t: 'tallyclerk', x: 6, z: -6 }] }, { foes: [{ t: 'echoknight', x: 0, z: -6 }, { t: 'hushed', x: -6, z: 1 }, { t: 'hushed', x: 6, z: 2 }, { t: 'tallyclerk', x: -7, z: -6 }] }] },
    { id: 'desks', zone: [-10.4, -28.4, 8.4, -13.6], gates: ['deskGate', 'blankGate'], opens: ['naveInGate', 'blankGate', 'deskGate'], msg: 'THE CLERKS PUT DOWN THEIR PENS', done: 'THE PENS ARE STILL',
      waves: [{ pre: true, foes: [{ t: 'tallyclerk', x: -7, z: -24 }, { t: 'tallyclerk', x: 5, z: -24 }, { t: 'hushed', x: -2, z: -22 }, { t: 'hushed', x: 1, z: -26 }] }, { foes: [{ t: 'echoknight', x: -6, z: -17 }, { t: 'echoknight', x: 5, z: -26 }, { t: 'tallyclerk', x: -2, z: -27 }, { t: 'choirwraith', x: 0, z: -20 }] }] },
  ],
  boss: { type: 'athoth', x: 0, z: -47.4, face: 0, rect: [-8.4, -51.6, 8.4, -34.2], zone: [-9.4, -53.4, 9.4, -34.4], gates: ['naveGate'], opens: ['exitGate', 'naveGate'] },
  exit: { zone: [-3, -52.6, 3, -50.4], requires: 'boss' },
  build(K, ctx) {
    const page = P.W.page(), gold = P.W.gold();
    for (const r of ROOMS) slab(ctx, ...r, page, P.DEEP, { kerb: gold, depth: 6, range: 7, under: P.W.wall(), rockTone: '#77727a' }); for (const r of WAYS) span(ctx, ...r, page, P.DEEP, { rail: gold, under: P.W.wall() });
    voidFill(ctx, BOUNDS, WALKS); depths(ctx, BOUNDS, { deep: P.DEEP, window: 0xffe0a8, glow: 0x2a2838, y: -13 });
    motes(ctx, [[-14, -60, 22, 22]], 90, { vy: -0.1, h: 8, y0: 0, color: 0xfff0d0, add: true, k: 0.9, blink: true, sway: 0.5, seed: 8131 });
    // the threshold: the door you came through, and the other six standing dark in the air round about
    P.doorFrame(ctx, 0, 0.1, 18.6, 0, 1, true); for (const [x, y, z, r, s] of [[-14, -3, 14, 0.7, 1.2], [15, -4, 12, -0.6, 1.2], [-15, -4, -12, 1.2, 1.4], [20, -5, -2, -1.0, 1.5], [22, -6, -38, -1.3, 1.7], [-16, -5, -32, 1.3, 1.6]]) P.doorFrame(ctx, x, y, z, r, s, false);
    P.post(ctx, -4.2, 11); P.post(ctx, 4.2, 18); K.fallenBody(ctx, -3, 15.4, 0.6, 0x2a2630);
    ctx.marks.inGate = barrier4(ctx, 0, 7.4, 3.6, 'x', 'tablets', { open: true });
    // the queue
    P.wall(ctx, -10, -9, -9.3, 6, 3.4); P.wall(ctx, -9.3, -9, -2, -8.3, 3.4); P.wall(ctx, 2, -9, 10, -8.3, 3.4);
    for (let i = 0; i < 9; i++) P.tag(ctx, -9.22, 1.2 + (i % 3) * 0.7, -7 + i * 1.4, Math.PI / 2, 1.2); for (let i = 0; i < 7; i++) P.tag(ctx, 3 + i, 1.2 + (i % 3) * 0.7, -8.22, 0, 1.2);
    P.queue(ctx, -7.6, 4.4, 8, Math.PI, { empty: 5 }); P.queue(ctx, 8.4, 4.6, 7, Math.PI, { empty: 2 }); P.queue(ctx, -5.4, -7.2, 3, Math.PI / 2); P.post(ctx, -8.4, -7.4); P.post(ctx, 8.8, -7.4); P.post(ctx, 9.2, 5.4, 1.8);
    ctx.marks.deskGate = barrier4(ctx, 0, -10.4, 3.6, 'x', 'tablets');
    // the desks
    P.wall(ctx, -11, -29, -10.3, -13, 3.8); P.wall(ctx, -10.3, -29, -2, -28.3, 3.8); P.wall(ctx, 2, -29, 9, -28.3, 3.8);
    for (let i = 0; i < 10; i++) P.tag(ctx, -10.22, 1.1 + (i % 4) * 0.66, -27.4 + i * 1.45, Math.PI / 2, 1.2); for (let i = 0; i < 12; i++) if (i < 5 || i > 7) P.tag(ctx, -9.4 + i * 1.5, 1.1 + (i % 4) * 0.66, -28.22, 0, 1.2);
    for (const [x, z, l] of [[-7.6, -18, 1], [-7.6, -22], [-7.6, -26, 1], [6.4, -15.4], [6.6, -26.6, 1], [-3.8, -14.6]]) P.desk(ctx, x, z, x < 0 && z < -15 ? Math.PI / 2 : z > -16 ? Math.PI : -Math.PI / 2, { lamp: !!l });
    P.pier(ctx, -2.6, -19, 4.6); P.pier(ctx, 3.4, -23.4, 4.6); P.post(ctx, 8.2, -18.6, 1.8);
    ctx.marks.blankGate = barrier4(ctx, 10.4, -21.3, 3.6, 'z', 'tablets', { open: true });
    // the blank room: one tablet on a stand, rubbed out
    P.wall(ctx, 12, -26, 19, -25.3, 3); P.post(ctx, 13, -24.6); K.add(ctx, K.box(1.2, 0.8, 0.8), P.W.shade(), 15.5, 0.4, -24.3); P.tag(ctx, 15.5, 1.35, -24.2, 0, 2.6); K.solidCircle(ctx, 15.5, -24.3, 0.6, 1.4);
    ctx.marks.naveInGate = barrier4(ctx, 0, -30.2, 3.6, 'x', 'tablets'); ctx.marks.naveGate = barrier4(ctx, 0, -32, 3.6, 'x', 'tablets', { open: true });
    // the nave: piers down both sides, the far wall is the register
    P.wall(ctx, -10, -54, -9.4, -33, 5.4); for (let i = 0; i < 26; i++) P.tag(ctx, -9.32, 1.1 + (i % 6) * 0.66, -52.6 + i * 0.74, Math.PI / 2, 1.15);
    for (const z of [-50, -44.6, -39.2]) { P.pier(ctx, -9.1, z, 6.4); } for (const z of [-50, -36]) P.pier(ctx, 9.3, z, z === -50 ? 6.4 : 1.2, { tags: z === -50 }); P.post(ctx, -8.9, -35, 2.6); P.post(ctx, 9.2, -43, 1.8);
    P.register(ctx, -9.4, -53.1, 10, 8.4); P.dial(ctx, 0, 11.4, -53.4, 2.8);
    ctx.marks.exitGate = { t: 1, target: 1, solid: { open: true }, set() {}, update() { return false; } }; // the way out is the dark register itself: nothing to unlock
  },
};
