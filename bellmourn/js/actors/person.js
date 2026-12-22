// What makes a warden a person up close (the traits, the title, the cinema's lens): a face, hair that falls, and the
// small things they wear. In a fight it is a pixel or two, and costs nothing: bake.js pours it into the same mesh.
// Every colour is the warden's own (heroes.js look.colors); nothing here changes who they are.
import * as THREE from '../../vendor/three.module.min.js';

const tone = (c, k) => { const q = new THREE.Color(c); if (k < 0) q.multiplyScalar(1 + k); else q.lerp(new THREE.Color(0xffffff), k); return q.getHex(); };

export function dressPerson(rig, d, box) {
  const C = d.colors, hs = d.headSize || 0.24, u = hs / 8, bulk = d.bulk || 1; const tw = 0.36 * bulk, td = 0.22 * bulk, aw = 0.1 * bulk, lw = 0.13 * bulk;
  const P = (j, w, h, dd, c, x, y, z, o) => rig._part(j, box(+w.toFixed(3), +h.toFixed(3), +dd.toFixed(3)), c, x, y, z, o);
  if (!d.noHead) {
    // under a hood the face is there, in its shadow (rig.js puts a black panel over it: this stands in front)
    const hood = !!d.hood; const z = hood ? hs / 2 + 0.045 : hs / 2 + 0.004; const sk = hood ? tone(C.skin, -0.5) : C.skin, sh = tone(sk, -0.28), dk = 0x120c0c; const hair = C.hair ?? 0x302820;
    if (hood) { P('head', u * 5.6, u * 4.6, 0.012, sk, 0, u * 2.9, z); P('head', u * 5.6, u * 1.8, 0.016, tone(C.skin, -0.25), 0, u * 1.3, z); } else P('head', u * 7.2, u * 1.5, 0.014, tone(sk, -0.1), 0, u * 0.75, z);
    const f = z + 0.008, ey = u * 3.6;
    for (const s of [-1, 1]) {
      P('head', u * 2.0, u * 1.25, 0.01, sh, s * u * 1.75, ey, f);
      if (d.eyes) { P('head', u * 1.7, u * 0.8, 0.012, dk, s * u * 1.75, ey - u * 0.1, f + 0.003); P('head', u * 1.0, u * 0.75, 0.016, d.eyes, s * u * 1.65, ey - u * 0.1, f + 0.005, { glow: 1.5 }); }
      else { P('head', u * 1.7, u * 0.8, 0.012, hood ? 0xb8b4a8 : 0xece6da, s * u * 1.75, ey - u * 0.1, f + 0.003); P('head', u * 0.75, u * 0.85, 0.014, dk, s * u * 1.6, ey - u * 0.1, f + 0.005); }
      P('head', u * 2.1, u * 0.5, 0.02, hood ? dk : tone(hair, -0.35), s * u * 1.8, ey + u * 0.85, f + 0.004, { rz: s * 0.1 });
      if (!hood) { P('head', 0.022, u * 4.0, u * 3, hair, s * (hs / 2 + 0.012), u * 4.6, u * 1.2); P('head', 0.016, u * 1.4, u * 1.2, tone(sk, -0.15), s * (hs / 2 + 0.008), u * 3.4, -u * 0.6); }
    }
    P('head', u * 1.0, u * 1.9, 0.034, tone(sk, 0.06), 0, u * 2.7, f); P('head', u * 1.2, u * 0.5, 0.036, sh, 0, u * 1.95, f);
    P('head', u * 2.4, u * 0.42, 0.01, tone(sk, -0.55), 0, u * 1.15, f + 0.004);
    if (!hood && hair && !d.noHair) { // a fringe, parted, uneven; the crown is broken up
      for (const [x, h, w] of [[-3.2, 2.2, 1.7], [-1.6, 1.3, 1.6], [0.2, 0.9, 1.8], [2.0, 1.6, 1.7], [3.4, 2.5, 1.3]]) P('head', u * w, u * h, 0.03, x === 0.2 || x === 3.4 ? tone(hair, -0.14) : hair, x * u, u * 6.3 - u * h / 2 + u * 0.7, hs / 2 + 0.022);
      P('head', hs * 0.7, 0.03, hs * 0.8, tone(hair, 0.1), -u * 0.4, hs + 0.026, -0.01); for (const [x, l, k] of [[-3.0, 2.2, -0.2], [-1.2, 3.0, -0.06], [0.9, 2.5, -0.26], [2.9, 3.1, -0.12]]) P('head', u * 1.7, u * l, 0.04, tone(hair, k), x * u, u * (2.6 - l / 2), -hs / 2 - 0.03); for (const x of [-2, 0.4, 2.6]) P('head', u * 0.5, hs * 0.72, 0.014, tone(hair, -0.3), x * u, hs * 0.6, -hs / 2 - 0.062);
    }
    P('chest', hs * 0.55, 0.09, hs * 0.5, tone(sk, -0.3), 0, 0.31, 0); // the neck
  }
  // the coat: a collar, lapels, a strap across it, a buckle, a pouch
  const T = C.tunic, b = C.belt || 0x3a2a20, fz = td * 0.525; const lite = tone(T, 0.13), deep = tone(T, -0.35), brass = d.guard || 0xa88a50;
  for (const s of [-1, 1]) { P('chest', tw * 0.2, 0.08, 0.05, lite, s * tw * 0.2, 0.285, fz - 0.01, { rz: s * -0.35 }); P('chest', 0.018, 0.27, 0.012, lite, s * tw * 0.17, 0.1, fz + 0.008); P('spine', tw * 0.3, 0.13, 0.014, deep, s * tw * 0.27, -0.02, td * 0.5 + 0.005); }
  if (!d.ruff) P('chest', 0.05, Math.hypot(tw, 0.34) * 0.94, 0.02, b, 0, 0.12, fz + 0.016, { rz: Math.atan2(tw, 0.34) * 0.92 });
  P('spine', tw * 0.99, 0.055, td * 1.08, tone(b, -0.15), 0, -0.05, 0); P('spine', 0.07, 0.065, 0.02, brass, 0, -0.05, td * 0.55 + 0.008); P('hips', 0.09, 0.1, 0.06, tone(b, 0.08), -tw * 0.34, -0.02, td * 0.5 + 0.02);
  if (!d.skirt) for (const s of [-1, 1]) P('hips', tw * 0.42, 0.2, 0.02, T, s * tw * 0.25, -0.15, td * 0.5, { rz: s * 0.07 });
  // cuffs, boot tops, knees
  const g = C.glove || deep, bt = C.boots || 0x14100e;
  for (const s of ['L', 'R']) { P('el' + s, aw * 1.16, 0.05, aw * 1.16, tone(g, 0.16), 0, -0.1, 0); P('el' + s, aw * 1.04, 0.03, aw * 1.04, brass, 0, -0.2, 0); P('kn' + s, lw * 1.1, 0.055, lw * 1.12, tone(bt, 0.14), 0, -0.1, 0); P('kn' + s, lw * 0.8, 0.09, 0.03, tone(bt, 0.08), 0, 0.0, lw * 0.5); P('kn' + s, lw * 1.0, 0.03, lw * 1.02, tone(b, 0.05), 0, -0.3, 0); }
}
