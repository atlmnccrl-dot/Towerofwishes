// Props for District IV, the Belfry: the set below the walkways (kit builds sunk into the dark, sheer
// faces, lean-to aisle roofs, the city far down and the storm mist over it), flying buttresses,
// pinnacles, gargoyles, railings broken over the drop, flights of steps, wind-torn pennants, hanging
// lanterns, rubble and the great bell in its timber frame.
import * as THREE from '../../../vendor/three.module.min.js';
import { add, box, cyl, cone, geo, inst, mat4, solid, solidCircle, plane, torus } from '../kit.js';
import { M, cutout } from '../../engine/materials.js';
import * as T from '../../engine/textures.js';
import { MC } from '../kit_city.js';
import { mergeGeometries } from '../../../vendor/BufferGeometryUtils.js';

const q16 = (v) => Math.round(v * 16) / 16;

// A part at a local offset of a prop turned by ry around (x, z); its own tilt (rx, rz) is applied first.
function part(ctx, g, mat, x, y, z, ry, lx, ly, lz, rx = 0, rz = 0, o = {}) {
  const c = Math.cos(ry), s = Math.sin(ry);
  const m = add(ctx, g, mat, x + lx * c + lz * s, y + ly, z - lx * s + lz * c, o);
  m.rotation.set(rx, ry, rz, 'YXZ'); return m;
}

// ---------------------------------------------------------------- below the walkways
// Stone that sinks into the night: the further below the walkways, the more it fades into the dark.
export const VOID = 0x0a0e15;
const deepCache = new Map();
export function deep(base, range = 11) {
  if (!base || !base.onBeforeCompile || base.userData.deep) return base;
  const key = base.uuid + ':' + range; if (deepCache.has(key)) return deepCache.get(key);
  const m = base.clone(); m.userData.deep = true;
  m.onBeforeCompile = (sh, r) => {
    base.onBeforeCompile(sh, r);
    sh.uniforms.deepCol = { value: new THREE.Color(VOID) };
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 deepCol;')
      .replace('#include <fog_fragment>', `gl_FragColor.rgb = mix(gl_FragColor.rgb, deepCol, clamp(-vWPos.y / ${range.toFixed(1)}, 0.0, 1.0));\n#include <fog_fragment>`);
  };
  m.customProgramCacheKey = () => base.customProgramCacheKey() + 'deep' + range;
  deepCache.set(key, m); return m;
}
const D = (mat) => deep(mat);

// Runs kit builders, then lowers everything they made by dy: set dressing under the walks (no solids, no lights).
export function sunk(ctx, dy, fn, opts = {}) {
  const n0 = ctx.group.children.length, s0 = ctx.solids.length, w0 = ctx.lowSolids.length, l0 = ctx.lights.length;
  fn();
  const kids = ctx.group.children;
  for (let i = n0; i < kids.length; i++) {
    const k = kids[i]; k.position.y += dy; if (opts.noShadow) k.castShadow = false;
    if (k.isMesh && opts.deep !== false) k.material = deep(k.material);
  }
  ctx.solids.length = s0; ctx.lowSolids.length = w0; ctx.lights.length = l0;
}

// A sheet of storm mist below the walkways: everything under it sinks into the dark.
export function mist(ctx, x0, z0, x1, z1, y, opacity, color = 0x121a24, order = -10) {
  const m = new THREE.Mesh(plane(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false, fog: false }));
  m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); m.renderOrder = order; ctx.group.add(m);
  return m;
}

// Torn cloud racing east under the walkways on the wind (dithered pixel wisps).
const cloudTex = new Map();
function cloudImg(seed, density = 0.8) {
  const key = seed + ':' + density; if (cloudTex.has(key)) return cloudTex.get(key);
  const S = 192; const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d');
  const r = T.rng(seed); const blobs = [];
  for (let i = 0; i < 30; i++) blobs.push([r() * S, r() * S, 6 + r() * 18, 0.35 + r() * 0.65, 2.2 + r() * 2.4]);
  const img = g.createImageData(S, S); const B = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    let v = 0;
    for (const [bx, by, br, bs, st] of blobs) { let dx = Math.abs(x - bx); dx = Math.min(dx, S - dx) / st; let dy = Math.abs(y - by); dy = Math.min(dy, S - dy); v += bs * Math.exp(-(dx * dx + dy * dy) / (br * br)); }
    const a = v * density; const th = (B[(y & 3) * 4 + (x & 3)] + 0.5) / 16;
    const k = (y * S + x) * 4; img.data[k] = img.data[k + 1] = img.data[k + 2] = 255;
    img.data[k + 3] = a > 0.62 ? 255 : (a > 0.42 && (a - 0.42) / 0.2 > th ? 255 : 0); // solid cores, dithered edges
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  cloudTex.set(key, t); return t;
}
export function clouds(ctx, x0, z0, x1, z1, y, opts = {}) {
  const w = x1 - x0, d = z1 - z0; const tile = opts.tile || 24;
  const tex = cloudImg(opts.seed || 41, opts.density ?? 0.8).clone(); tex.needsUpdate = true; tex.repeat.set(w / tile, d / tile);
  const m = new THREE.Mesh(plane(w, d), new THREE.MeshBasicMaterial({ map: tex, color: opts.color ?? 0x2c3848, transparent: true, opacity: opts.opacity ?? 0.5, depthWrite: false, fog: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(x0 + w / 2, y, z0 + d / 2); m.renderOrder = opts.order ?? -9; ctx.group.add(m);
  const speed = (opts.speed ?? 2.2) / tile; let ox = 0, oy = 0;
  ctx.anims.push({ update(dt) { ox -= dt * speed; oy += dt * speed * 0.35; tex.offset.set(Math.round(ox * 192) / 192, Math.round(oy * 192) / 192); return false; } });
  return m;
}

// The sheer stone face under a walkway's edge, falling into the dark; lancets on the sides the camera sees.
export function drop(ctx, x0, z0, x1, z1, depth, opts = {}) {
  const tone = opts.tone || '#303a4c'; const w = x1 - x0, d = z1 - z0; const top = opts.top ?? -0.02;
  add(ctx, box(w, depth, d), D(M.brick(tone)), x0 + w / 2, top - depth / 2, z0 + d / 2, { cast: false });
  // a string course a little below the walk
  add(ctx, box(w + 0.12, 0.25, d + 0.12), D(M.ashlar('#3c4656')), x0 + w / 2, top - 0.9, z0 + d / 2, { cast: false });
  const r = T.rng(Math.round(x0 * 13 + z0 * 7 + depth)); const lit = opts.lit ?? 0.2; const gap = opts.gap || 3.2;
  const faces = opts.faces || [];
  for (const f of faces) {
    const len = f === 'x' ? d : w; const n = Math.max(1, Math.floor(len / gap));
    for (let row = 0; row < (opts.rows || 2); row++) for (let i = 0; i < n; i++) {
      const p = -len / 2 + (i + 0.5) * (len / n); const isLit = r() < lit; const y = top - 3.2 - row * 5;
      const mat = D(M.decal(T.lancet(isLit, 12, 42), isLit ? 0.45 : 0));
      if (f === 'x') add(ctx, plane(0.75, 2.6), mat, x1 + 0.01, y, z0 + d / 2 + p, { ry: Math.PI / 2, cast: false });
      else add(ctx, plane(0.75, 2.6), mat, x0 + w / 2 + p, y, z1 + 0.01, { cast: false });
    }
  }
  // buttress strips down the face
  if (opts.strips) for (const f of faces) {
    const len = f === 'x' ? d : w; const n = Math.max(1, Math.round(len / opts.strips));
    for (let i = 0; i <= n; i++) {
      const p = -len / 2 + (i * len) / n;
      if (f === 'x') add(ctx, box(0.5, depth, 0.6), D(M.ashlar('#343e50')), x1 + 0.25, top - 0.4 - depth / 2, z0 + d / 2 + p, { cast: false });
      else add(ctx, box(0.6, depth, 0.5), D(M.ashlar('#343e50')), x0 + w / 2 + p, top - 0.4 - depth / 2, z1 + 0.25, { cast: false });
    }
  }
}

// A lean-to roof below a walk: slate falling from yHigh at a0 to yLow at a1, running from b0 to b1.
// axis 'x': the slope runs along X (b is Z); 'z': along Z (b is X).
export function leanRoof(ctx, a0, a1, yHigh, yLow, b0, b1, axis = 'x', tone = '#1c2430') {
  const run = Math.abs(a1 - a0), fall = yHigh - yLow, len = Math.abs(b1 - b0); const slope = Math.hypot(run, fall); const ang = Math.atan2(fall, run) * Math.sign(a1 - a0);
  const mat = D(M.slate(tone));
  if (axis === 'x') add(ctx, box(slope, 0.16, len), mat, (a0 + a1) / 2, (yHigh + yLow) / 2, (b0 + b1) / 2, { rz: -ang, cast: false });
  else add(ctx, box(len, 0.16, slope), mat, (b0 + b1) / 2, (yHigh + yLow) / 2, (a0 + a1) / 2, { rx: ang, cast: false });
}

// The city far below in the storm: only its windows show, tiny and warm, through the mist and cloud.
export function cityLights(ctx, x0, z0, x1, z1, y, n = 260, opts = {}) {
  const r = T.rng(opts.seed || 77); const skip = opts.skip || []; const pos = [];
  while (pos.length < n * 3) {
    // clusters of windows: a house front, a street
    const cx = x0 + r() * (x1 - x0), cz = z0 + r() * (z1 - z0); if (skip.some(([a, b, c, d]) => cx > a && cx < c && cz > b && cz < d)) continue;
    const k = 1 + ((r() * 4) | 0), along = r() < 0.5;
    for (let i = 0; i < k; i++) pos.push(cx + (along ? i * 0.9 : 0), y - r() * 5, cz + (along ? 0 : i * 0.9));
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({ color: new THREE.Color(opts.color ?? 0xffa040).multiplyScalar(opts.bright ?? 0.85), size: 1, sizeAttenuation: false, transparent: true, depthWrite: false, fog: false });
  const pts = new THREE.Points(g, m); pts.renderOrder = -5; pts.frustumCulled = false; ctx.group.add(pts);
  return pts;
}

// ---------------------------------------------------------------- the cathedral's stonework
// A pinnacle: square shaft, a cornice, a crocketed spire and a finial; y0 is its foot.
export function pinnacle(ctx, x, z, y0, h = 3, s = 0.8, tone = '#3a4454') {
  const st = M.ashlar(tone); const shaft = q16(h * 0.42); const sp = h - shaft;
  add(ctx, box(s, shaft, s), st, x, y0 + shaft / 2, z);
  add(ctx, box(s + 0.18, 0.16, s + 0.18), M.ashlar('#4a5464'), x, y0 + shaft, z);
  // gablets on the four faces of the shaft top
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2; add(ctx, cone(s * 0.32, 0.5, 3), st, x + Math.sin(a) * s * 0.42, y0 + shaft + 0.3, z + Math.cos(a) * s * 0.42, { ry: a }); }
  add(ctx, cone(s * 0.6, sp, 4), st, x, y0 + shaft + sp / 2, z, { ry: Math.PI / 4 });
  const hw = s * 0.6 * Math.SQRT1_2;
  for (let i = 1; i <= 3; i++) {
    const t = i / 4.2, k = hw * (1 - t) + 0.05, yy = y0 + shaft + t * sp;
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) inst(ctx, 'crocket', box(0.12, 0.1, 0.12), st, mat4(x + sx * k, yy, z + sz * k, Math.PI / 4));
  }
  add(ctx, cone(0.09, 0.4, 4), M.ashlar('#56606e'), x, y0 + h + 0.15, z);
}

// A flying buttress: from the wall under a parapet at (wx, wz) out along +X or +Z to a pier rising out of
// the dark, crowned by a pinnacle. yTop is the height where the flyer meets the wall.
export function flyer(ctx, wx, wz, axis, len, opts = {}) {
  const yTop = opts.yTop ?? -0.3, fall = opts.fall ?? 2.2, depth = opts.depth ?? 26; const L = len - 0.6;
  const yWall = yTop - 1.3, ySpring = yTop - fall - 2.8, H = yWall - ySpring;
  const g = geo(`flyer${len},${yTop},${fall}`, () => {
    const s = new THREE.Shape(); s.moveTo(0, yTop); s.lineTo(L, yTop - fall); s.lineTo(L, ySpring);
    for (let i = 1; i <= 10; i++) { const a = (i / 10) * Math.PI / 2; s.lineTo(L * Math.cos(a), ySpring + H * Math.sin(a)); }
    s.lineTo(0, yTop);
    return new THREE.ExtrudeGeometry(s, { depth: 0.6, bevelEnabled: false });
  });
  const st = D(M.ashlar(opts.tone || '#3a4454'));
  if (axis === 'x') add(ctx, g, st, wx, 0, wz - 0.3);
  else add(ctx, g, st, wx + 0.3, 0, wz, { ry: -Math.PI / 2 });
  // coping along the top of the flyer
  const cl = Math.hypot(L, fall), ca = Math.atan2(fall, L);
  if (axis === 'x') add(ctx, box(cl, 0.16, 0.72), M.ashlar('#4a5464'), wx + L / 2, yTop - fall / 2 + 0.08, wz, { rz: -ca });
  else add(ctx, box(0.72, 0.16, cl), M.ashlar('#4a5464'), wx, yTop - fall / 2 + 0.08, wz + L / 2, { rx: ca });
  // the pier and its pinnacle
  const px = axis === 'x' ? wx + len : wx, pz = axis === 'x' ? wz : wz + len; const pTop = yTop - fall + 0.6;
  add(ctx, box(1.2, depth, 1.3), D(M.ashlar('#343e50')), px, pTop - depth / 2, pz, { cast: false });
  add(ctx, box(1.36, 0.2, 1.46), M.ashlar('#4a5464'), px, pTop, pz);
  pinnacle(ctx, px, pz, pTop + 0.1, opts.pin ?? 3.2, 0.9);
  if (opts.gargoyle !== false) gargoyle(ctx, axis === 'x' ? px + 0.55 : px, pTop - 0.9, axis === 'x' ? pz : pz + 0.55, axis === 'x' ? Math.PI / 2 : 0, { stream: 1.8 });
}

// A square tower body rising from the dark, its top at y1 (the crossing's lantern tower).
export function tower(ctx, x0, z0, x1, z1, y1, opts = {}) {
  const w = x1 - x0, d = z1 - z0, depth = opts.depth ?? 26; const tone = opts.tone || '#323c4e';
  add(ctx, box(w, y1 + depth, d), D(M.brick(tone)), x0 + w / 2, (y1 - depth) / 2, z0 + d / 2);
  add(ctx, box(w + 0.3, 0.3, d + 0.3), M.ashlar('#4a5464'), x0 + w / 2, y1, z0 + d / 2);
  // corner buttresses
  for (const [cx, cz] of [[x0, z0], [x1, z0], [x0, z1], [x1, z1]]) add(ctx, box(0.9, y1 + depth - 0.4, 0.9), D(M.ashlar('#3a4454')), cx, (y1 - 0.4 - depth) / 2, cz);
  solid(ctx, x0 - 0.45, z0 - 0.45, x1 + 0.45, z1 + 0.45, y1);
}

// A tall octagonal slate spire on a tower top at height y0, with lucarnes and a finial cross.
export function spire(ctx, x, z, y0, r, h) {
  add(ctx, cyl(r * 0.92, r, 0.6, 8), M.ashlar('#3a4454'), x, y0 + 0.3, z, { ry: Math.PI / 8 });
  add(ctx, cone(r * 0.9, h, 8), M.slate('#1c2430'), x, y0 + 0.6 + h / 2, z, { ry: Math.PI / 8 });
  for (let i = 0; i < 4; i++) { // lucarnes on the four main faces
    const a = i * Math.PI / 2 + Math.PI / 4; const lx = Math.sin(a) * r * 0.62, lz = Math.cos(a) * r * 0.62;
    add(ctx, box(0.7, 1.0, 0.7), M.ashlar('#3a4454'), x + lx, y0 + 2.4, z + lz, { ry: a });
    add(ctx, cone(0.55, 0.9, 4), M.slate('#1c2430'), x + lx, y0 + 3.3, z + lz, { ry: a + Math.PI / 4 });
  }
  add(ctx, box(0.08, 1.2, 0.08), M.ironLit(), x, y0 + 0.6 + h + 0.5, z);
  add(ctx, box(0.6, 0.08, 0.08), M.ironLit(), x, y0 + 0.6 + h + 0.7, z, { ry: Math.PI / 4 });
}

// A gargoyle crouched at height y, leaning out toward ry (0 = +Z), spitting rain into the dark.
export function gargoyle(ctx, x, y, z, ry = 0, opts = {}) {
  const st = M.flat(opts.tone ?? 0x4a5462), dark = M.flat(0x343c48);
  part(ctx, box(0.5, 0.22, 0.8), M.ashlar('#4a5464'), x, y, z, ry, 0, 0.11, 0.05);       // corbel
  part(ctx, box(0.46, 0.34, 0.4), st, x, y, z, ry, 0, 0.38, -0.12);                      // haunches
  part(ctx, box(0.36, 0.34, 0.5), st, x, y, z, ry, 0, 0.56, 0.16, 0.45);                 // hunched back
  part(ctx, box(0.28, 0.24, 0.3), st, x, y, z, ry, 0, 0.66, 0.46, 0.1);                  // head
  part(ctx, box(0.18, 0.12, 0.24), dark, x, y, z, ry, 0, 0.6, 0.66, 0.15);               // snout
  for (const s of [-1, 1]) {
    part(ctx, cone(0.05, 0.22, 4), dark, x, y, z, ry, s * 0.1, 0.84, 0.4, -0.5);          // horns
    part(ctx, box(0.06, 0.44, 0.5), dark, x, y, z, ry, s * 0.24, 0.74, -0.08, -0.3, s * 0.45); // folded wings
    part(ctx, box(0.09, 0.3, 0.09), st, x, y, z, ry, s * 0.13, 0.32, 0.36);               // forelegs
  }
  if (opts.stream) { // the spout: a thread of rain falling out of the mouth
    part(ctx, box(0.04, opts.stream, 0.04), streamMat(), x, y, z, ry, 0, 0.56 - opts.stream / 2, 0.8, 0, 0, { cast: false });
  }
}
let _stream;
function streamMat() { return _stream || (_stream = new THREE.MeshBasicMaterial({ color: 0x8ea4c0, transparent: true, opacity: 0.3, depthWrite: false, fog: false })); }

// ---------------------------------------------------------------- railings and steps
// A railing along X or Z on a stone kerb over the drop. style 'iron' (bars and spear tips, see-through) or
// 'stone' (balusters and a coping rail). broken: [[t0, t1], ...] spans (fractions of the length) where the
// kerb is cracked and the rail gone or bent out over the edge (out: '+x', '-x', '+z' or '-z').
export function railing(ctx, x0, z0, x1, z1, opts = {}) {
  const alongX = Math.abs(x1 - x0) >= Math.abs(z1 - z0); const len = alongX ? Math.abs(x1 - x0) : Math.abs(z1 - z0);
  const a0 = alongX ? Math.min(x0, x1) : Math.min(z0, z1); const c = alongX ? z0 : x0;
  const h = opts.h ?? 1.15, kerb = opts.kerb ?? 0.45, style = opts.style || 'timber'; const broken = opts.broken || []; // timber: the scaffold rails the bell-wrights lashed up
  const out = opts.out || (alongX ? '+z' : '+x'); const od = out[0] === '+' ? 1 : -1;
  const at = (p) => alongX ? [p, c] : [c, p];
  const iron = M.ironLit(), st = M.ashlar(opts.tone || '#4a5464');
  const isBroken = (p) => broken.some(([t0, t1]) => p >= a0 + t0 * len && p <= a0 + t1 * len);
  // kerb (always there: it is what stops a fall)
  const [kx, kz] = at(a0 + len / 2); const kw = opts.kw ?? 0.5;
  add(ctx, box(alongX ? len : kw, kerb, alongX ? kw : len), style === 'timber' ? MC.boards('#4a3c2e') : st, kx, kerb / 2, kz);
  // the rail itself, run by run
  const runs = []; let start = a0;
  const edges = broken.map(([t0, t1]) => [a0 + t0 * len, a0 + t1 * len]).sort((p, q) => p[0] - q[0]);
  for (const [b0, b1] of edges) { if (b0 > start) runs.push([start, b0]); start = Math.max(start, b1); }
  if (start < a0 + len) runs.push([start, a0 + len]);
  const r = T.rng(Math.round(x0 * 31 + z0 * 17 + len * 7));
  for (const [p0, p1] of runs) {
    const rl = p1 - p0; if (rl < 0.2) continue;
    const [mx, mz] = at((p0 + p1) / 2);
    if (style === 'timber') {
      const pole = M.wood('#6a5236'), lash = M.flat(0x6a5638); const np = Math.max(1, Math.round(rl / 1.6));
      for (let i = 0; i <= np; i++) { const [bx, bz] = at(p0 + (i / np) * rl); inst(ctx, 'bf-tpole', cyl(0.07, 0.08, h + 0.35, 6), pole, mat4(bx, kerb + (h + 0.35) / 2, bz)); inst(ctx, 'bf-tlash', cyl(0.095, 0.095, 0.1, 6), lash, mat4(bx, kerb + h - 0.08, bz)); }
      add(ctx, box(alongX ? rl : 0.09, 0.09, alongX ? 0.09 : rl), pole, mx, kerb + h - 0.08, mz);
      // a rope rail, sagging between the poles
      for (let i = 0; i < np; i++) { const [ax, az] = at(p0 + (i / np) * rl), [bx2, bz2] = at(p0 + ((i + 0.5) / np) * rl), [cx2, cz2] = at(p0 + ((i + 1) / np) * rl);
        for (const [a, b] of [[[ax, az, 0.55], [bx2, bz2, 0.42]], [[bx2, bz2, 0.42], [cx2, cz2, 0.55]]]) { const dx = b[0] - a[0], dz = b[1] - a[1], dy = b[2] - a[2], L = Math.hypot(dx, dy, dz);
          const mm = new THREE.Matrix4().compose(new THREE.Vector3((a[0] + b[0]) / 2, kerb + (a[2] + b[2]) / 2, (a[1] + b[1]) / 2), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(dx / L, dy / L, dz / L)), new THREE.Vector3(0.035, L, 0.035)); inst(ctx, 'bf-trope', box(1, 1, 1), lash, mm); } }
    } else if (style === 'iron') {
      const nb = Math.max(1, Math.round(rl / 0.24));
      for (let i = 0; i <= nb; i++) {
        const [bx, bz] = at(p0 + (i / nb) * rl); const post = i % 8 === 0 || i === nb;
        if (post) { inst(ctx, 'rpost', box(0.12, h + 0.2, 0.12), iron, mat4(bx, kerb + (h + 0.2) / 2, bz)); inst(ctx, 'rfin', cone(0.09, 0.3, 4), iron, mat4(bx, kerb + h + 0.35, bz, Math.PI / 4)); }
        else { inst(ctx, 'rbar', box(0.05, h, 0.05), iron, mat4(bx, kerb + h / 2, bz)); inst(ctx, 'rtip', cone(0.06, 0.2, 4), iron, mat4(bx, kerb + h + 0.1, bz, Math.PI / 4)); }
      }
      for (const yy of [0.12, h - 0.25]) add(ctx, box(alongX ? rl : 0.05, 0.05, alongX ? 0.05 : rl), iron, mx, kerb + yy, mz);
      for (let i = 0; i < nb; i += 2) { const [bx, bz] = at(p0 + ((i + 0.5) / nb) * rl); inst(ctx, 'rring', torus(0.09, 0.02), iron, mat4(bx, kerb + h - 0.42, bz, alongX ? 0 : Math.PI / 2)); }
    } else {
      const nb = Math.max(1, Math.round(rl / 0.32));
      for (let i = 0; i < nb; i++) { const [bx, bz] = at(p0 + ((i + 0.5) / nb) * rl); inst(ctx, 'baluster', cyl(0.07, 0.1, h - 0.2, 6), st, mat4(bx, kerb + (h - 0.2) / 2, bz)); }
      add(ctx, box(alongX ? rl : 0.42, 0.2, alongX ? 0.42 : rl), M.ashlar('#56606e'), mx, kerb + h - 0.1, mz);
      for (const p of [p0 + 0.2, p1 - 0.2]) { const [bx, bz] = at(p); add(ctx, box(0.4, h, 0.4), st, bx, kerb + h / 2, bz); }
    }
  }
  // broken spans: bars bent out over the edge, a few stones on the kerb
  for (const [b0, b1] of edges) {
    const n = Math.max(1, Math.round((b1 - b0) / 0.7));
    for (let i = 0; i < n; i++) {
      const p = b0 + (i + 0.5) / n * (b1 - b0) + (r() - 0.5) * 0.2; const [bx, bz] = at(p); const lean = 0.5 + r() * 0.9;
      if (style === 'iron' && r() < 0.75) {
        const hh = h * (0.4 + r() * 0.6);
        const m = add(ctx, box(0.05, hh, 0.05), iron, bx + (alongX ? 0 : od * Math.sin(lean) * hh / 2), kerb + Math.cos(lean) * hh / 2, bz + (alongX ? od * Math.sin(lean) * hh / 2 : 0));
        if (alongX) m.rotation.x = od * lean; else m.rotation.z = -od * lean;
      } else add(ctx, box(q16(0.25 + r() * 0.2), q16(0.15 + r() * 0.15), q16(0.25 + r() * 0.2)), st, bx, kerb + 0.08, bz, { ry: r() * 3 });
    }
  }
  // collision: the full rail where it stands, the kerb alone where it is broken (both see-through)
  const pad = Math.max(0.2, kw / 2);
  const seg = (p0, p1, hh) => { const s0 = alongX ? [p0, c - pad, p1, c + pad] : [c - pad, p0, c + pad, p1]; solid(ctx, ...s0, hh); ctx.lowSolids.push(ctx.solids[ctx.solids.length - 1]); };
  for (const [p0, p1] of runs) seg(p0, p1, kerb + h);
  for (const [b0, b1] of edges) seg(b0, b1, kerb);
}

// A flight of steps climbing toward dir ('z-' or 'x-'), laid flat (the walk stays level): bright risers,
// dark treads, and cheek walls that step up beside it.
export function flight(ctx, x0, z0, x1, z1, dir = 'z-', opts = {}) {
  const alongZ = dir[0] === 'z'; const len = alongZ ? z1 - z0 : x1 - x0; const wid = alongZ ? x1 - x0 : z1 - z0;
  const n = opts.n || Math.round(len / 0.5); const step = len / n; const tone = opts.tone || '#56606e';
  const tread = M.ashlar('#4a5464'), riser = M.ashlar(tone), shade = M.flat(0x1a1e26);
  for (let i = 0; i < n; i++) {
    // i = 0 is the bottom step (nearest the camera)
    const a = alongZ ? z1 - i * step : x1 - i * step;
    const parts = [[0.06, shade], [step * 0.38, riser], [step * 0.62 - 0.06, tread]]; let o = 0;
    for (const [dp, mat] of parts) {
      const c = a - o - dp / 2; o += dp;
      if (alongZ) add(ctx, box(wid, 0.03, dp), mat, (x0 + x1) / 2, 0.015, c, { cast: false });
      else add(ctx, box(dp, 0.03, wid), mat, c, 0.015, (z0 + z1) / 2, { cast: false });
    }
  }
  // cheeks: low walls either side, stepping up toward the top
  const cw = opts.cheek ?? 0.5; const h0 = opts.h0 ?? 0.9, h1 = opts.h1 ?? 1.9;
  if (cw > 0) for (const side of [-1, 1]) {
    for (let i = 0; i < n; i++) {
      const a = (alongZ ? z1 : x1) - (i + 0.5) * step; const hh = q16(h0 + (h1 - h0) * (i / (n - 1 || 1)));
      if (alongZ) add(ctx, box(cw, hh, step + 0.01), M.ashlar('#3e4858'), side < 0 ? x0 - cw / 2 : x1 + cw / 2, hh / 2, a);
      else add(ctx, box(step + 0.01, hh, cw), M.ashlar('#3e4858'), a, hh / 2, side < 0 ? z0 - cw / 2 : z1 + cw / 2);
    }
    if (alongZ) solid(ctx, side < 0 ? x0 - cw : x1, z0, side < 0 ? x0 : x1 + cw, z1, h1);
    else solid(ctx, x0, side < 0 ? z0 - cw : z1, x1, side < 0 ? z0 : z1 + cw, h1);
  }
}

// ---------------------------------------------------------------- wind and light
// A torn pennant on a pole, snapping in the wind (which blows toward +X). y is the pole's top.
export function pennant(ctx, x, y, z, opts = {}) {
  const ph = opts.pole ?? 2.4; const len = opts.len ?? 1.6, w = opts.w ?? 0.5;
  add(ctx, cyl(0.04, 0.05, ph, 5), M.ironLit(), x, y - ph / 2, z);
  add(ctx, cone(0.06, 0.2, 4), M.ironLit(), x, y + 0.1, z);
  const g = new THREE.PlaneGeometry(len, w, 8, 1); g.translate(len / 2, -w / 2, 0);
  const pos = g.attributes.position; const base = Float32Array.from(pos.array);
  // taper and tear the fly end
  for (let i = 0; i < pos.count; i++) { const u = base[i * 3] / len; const vy = base[i * 3 + 1]; base[i * 3 + 1] = vy * (1 - u * 0.45) - (u > 0.8 && vy < -w * 0.5 ? 0.12 : 0); }
  const m = new THREE.Mesh(g, cutout(new THREE.MeshLambertMaterial({ color: opts.color ?? 0x6a161a, side: THREE.DoubleSide })));
  m.position.set(x, y - 0.05, z); m.rotation.y = opts.ry ?? 0; m.castShadow = true; ctx.group.add(m);
  let t = Math.random() * 10; const sp = opts.speed ?? 9;
  ctx.anims.push({ update(dt) {
    t += dt; const gust = 0.7 + 0.3 * Math.sin(t * 0.7);
    for (let i = 0; i < pos.count; i++) { const u = base[i * 3] / len; pos.array[i * 3] = base[i * 3] * (0.92 + 0.08 * gust); pos.array[i * 3 + 1] = base[i * 3 + 1]; pos.array[i * 3 + 2] = Math.sin(t * sp - u * 5) * 0.16 * u * gust; }
    pos.needsUpdate = true; return false;
  } });
}

// A lantern hanging from a hook at (x, y, z), rocking in the wind (an iron cage and its glass: two meshes).
const lanternIron = () => geo('lanternIron', () => {
  const parts = [[box(0.03, 0.5, 0.03), 0, -0.25, 0], [cone(0.26, 0.22, 4), 0, -0.42, 0], [box(0.36, 0.05, 0.36), 0, -0.95, 0]];
  for (const [ox, oz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) parts.push([box(0.035, 0.46, 0.035), ox * 0.15, -0.72, oz * 0.15]);
  return mergeGeometries(parts.map(([g, px, py, pz], i) => { const c = (g.index ? g.toNonIndexed() : g.clone()); if (i === 1) c.rotateY(Math.PI / 4); c.translate(px, py, pz); for (const k of Object.keys(c.attributes)) if (!['position', 'normal', 'uv'].includes(k)) c.deleteAttribute(k); return c; }), false);
});
export function hangLantern(ctx, x, y, z, opts = {}) {
  const pivot = new THREE.Group(); pivot.position.set(x, y, z); ctx.group.add(pivot);
  const cage = new THREE.Mesh(lanternIron(), M.ironLit()); cage.castShadow = true; pivot.add(cage);
  const glass = new THREE.Mesh(box(0.28, 0.4, 0.28), M.glow(opts.color || '#ffc46a', 2.4)); glass.position.y = -0.72; pivot.add(glass);
  let t = Math.random() * 10;
  ctx.anims.push({ update(dt) { t += dt; pivot.rotation.z = Math.sin(t * 1.6) * 0.1 + Math.sin(t * 3.7) * 0.03; pivot.rotation.x = Math.sin(t * 1.1) * 0.05; return false; } });
  ctx.lights.push({ x, y: y - 0.7, z, color: 0xffb45a, intensity: opts.intensity || 6, dist: opts.dist || 8.5, halo: true, flicker: 0.06 });
}

// Fallen masonry scattered over the leads (no collision: small enough to walk through).
export function rubble(ctx, x, z, w, d, n = 8, opts = {}) {
  const r = T.rng(Math.round(x * 37 + z * 19 + 5)); const tones = ['#3c4656', '#4a5464', '#56606e'];
  for (let i = 0; i < n; i++) {
    const s = q16(0.18 + r() * (opts.big ? 0.5 : 0.3));
    add(ctx, box(s, q16(s * (0.5 + r() * 0.4)), q16(s * (0.7 + r() * 0.5))), M.ashlar(tones[(r() * 3) | 0]), x + (r() - 0.5) * w, s * 0.22, z + (r() - 0.5) * d, { ry: r() * 3, rx: (r() - 0.5) * 0.5 });
  }
  if (opts.solid) solid(ctx, x - w * 0.4, z - d * 0.4, x + w * 0.4, z + d * 0.4, opts.solid);
}

// A fallen pinnacle lying across the leads: the drum of its shaft and its broken spire.
export function fallenPinnacle(ctx, x, z, ry = 0) {
  const st = M.ashlar('#3e4858');
  part(ctx, box(0.9, 0.9, 1.8), st, x, 0, z, ry, 0, 0.45, 0, 0, 0.08);
  part(ctx, cone(0.55, 1.8, 4), st, x, 0, z, ry, 0.1, 0.42, -1.7, -Math.PI / 2 + 0.1);
  part(ctx, box(1.0, 0.16, 1.0), M.ashlar('#4a5464'), x, 0, z, ry, 0, 0.9, 0.95, 0.3);
  rubble(ctx, x + 0.6, z + 0.9, 2, 1.6, 7);
  const c = Math.abs(Math.cos(ry)), s = Math.abs(Math.sin(ry)); const hw = 0.5, hd = 1.6;
  solid(ctx, x - (c * hw + s * hd), z - (s * hw + c * hd), x + (c * hw + s * hd), z + (s * hw + c * hd), 1);
}

// A coil of bell-rope dropped on the stones.
export function rope(ctx, x, z) {
  const m = M.flat(0x6a5a40);
  for (let i = 0; i < 3; i++) add(ctx, torus(0.22 + i * 0.07, 0.03), m, x + i * 0.04, 0.04 + i * 0.03, z, { rx: Math.PI / 2, cast: false });
  add(ctx, box(0.05, 0.04, 1.4), m, x + 0.5, 0.03, z + 0.6, { ry: 0.6, cast: false });
}

// ---------------------------------------------------------------- the great bell
// The great bell of St. Orrin hanging still in its timber frame; the frame runs along X, the wheel on +X.
// Returns a handle: ring() sets the bell swinging on its headstock (the wheel turns with it).
function mergedPart(parts, mat, parent) {
  const g = mergeGeometries(parts.map(([geom, px, py, pz, rx = 0, ry = 0]) => { const c = geom.index ? geom.toNonIndexed() : geom.clone(); if (rx) c.rotateX(rx); if (ry) c.rotateY(ry); c.translate(px, py, pz); for (const k of Object.keys(c.attributes)) if (!['position', 'normal', 'uv'].includes(k)) c.deleteAttribute(k); return c; }), false);
  const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
}
export function greatBell(ctx, x, z, opts = {}) {
  const lip = opts.lip ?? 1.2; const oak = M.wood('#4a3626'), dark = M.wood('#36281c'); const iron = M.ironLit();
  const prof = [[0, 3.2], [0.55, 3.18], [0.86, 3.04], [1.0, 2.74], [1.05, 2.2], [1.12, 1.62], [1.25, 1.02], [1.44, 0.52], [1.62, 0.18], [1.72, 0.04], [1.7, 0], [1.52, 0.06], [1.32, 0.4], [1.12, 1.0], [0.96, 1.8], [0.86, 2.6], [0, 2.8]];
  const bronze = cutout(new THREE.MeshPhongMaterial({ color: 0x5a4426, specular: 0xb09660, shininess: 36 }));
  const band = cutout(new THREE.MeshPhongMaterial({ color: 0x6e5630, specular: 0xc8ac70, shininess: 40 }));
  // the swinging part hangs from the headstock's axis
  const ax = lip + 3.75; const pivot = new THREE.Group(); pivot.position.set(x, ax, z); ctx.group.add(pivot);
  const y = (v) => v - ax;
  mergedPart([[new THREE.LatheGeometry(prof.map(([r, yy]) => new THREE.Vector2(r, yy)), 20), 0, y(lip), 0], [torus(0.28, 0.07), 0, y(lip + 3.42), 0], [torus(0.28, 0.07), 0, y(lip + 3.42), 0, 0, Math.PI / 2]], bronze, pivot);
  // bands: the sound bow, the waist, the shoulder; a streak of verdigris
  mergedPart([[new THREE.TorusGeometry(1.5, 0.05, 4, 20), 0, y(lip + 0.42), 0, Math.PI / 2], [new THREE.TorusGeometry(1.08, 0.04, 4, 20), 0, y(lip + 2.2), 0, Math.PI / 2], [new THREE.TorusGeometry(1.02, 0.05, 4, 20), 0, y(lip + 2.75), 0, Math.PI / 2]], band, pivot);
  mergedPart([[new THREE.TorusGeometry(1.2, 0.03, 4, 20), 0, y(lip + 1.35), 0, Math.PI / 2]], M.flat(0x3a5a4a), pivot);
  mergedPart([[cyl(0.06, 0.06, 1.6, 6), 0, y(lip + 0.6), 0], [cyl(0.22, 0.16, 0.4, 8), 0, y(lip - 0.18), 0]], iron, pivot); // clapper
  mergedPart([[box(6.6, 0.5, 0.6), 0, 0, 0]], dark, pivot); // headstock
  // the frame: two trestles, sills, a top plate and braces
  const fx = 3.1, fz = 1.05, top = lip + 4.2;
  for (const s of [-1, 1]) {
    add(ctx, box(6.8, 0.32, 0.36), oak, x, 0.16, z + s * fz);
    add(ctx, box(0.36, 0.32, 2.5), oak, x + s * fx, 0.16, z);
    for (const t of [-1, 1]) add(ctx, box(0.34, top, 0.34), oak, x + s * fx, top / 2, z + t * fz);
    add(ctx, box(0.4, 0.34, 2.5), oak, x + s * fx, top + 0.17, z);
    add(ctx, box(0.5, 0.3, 0.7), iron, x + s * fx, ax, z); // bearings
    const bl = Math.hypot(2 * fz, top * 0.62), ba = Math.atan2(2 * fz, top * 0.62);
    for (const t of [-1, 1]) add(ctx, box(0.18, bl, 0.18), dark, x + s * fx, top * 0.36, z, { rx: t * ba });
    for (const t of [-1, 1]) add(ctx, box(1.2, 0.16, 0.16), dark, x + s * (fx - 0.5), top - 0.45, z + t * fz, { rz: s * 0.7 });
  }
  for (const t of [-1, 1]) add(ctx, box(6.6, 0.3, 0.3), oak, x, top + 0.15, z + t * fz);
  // the bell wheel on the +X side turns with the bell; its rope hangs to the floor
  const wx = x + fx + 0.55; const wheel = new THREE.Group(); wheel.position.set(wx, ax, z); ctx.group.add(wheel);
  const spokes = [[new THREE.TorusGeometry(1.7, 0.07, 4, 20), 0, 0, 0, 0, Math.PI / 2]];
  for (let i = 0; i < 4; i++) spokes.push([box(0.08, 3.3, 0.08), 0, 0, 0, i * Math.PI / 4]);
  mergedPart(spokes, dark, wheel);
  add(ctx, box(0.05, lip + 3.7, 0.05), M.flat(0x6a5a40), wx, (lip + 3.7) / 2 + 0.05, z + 1.7);
  add(ctx, box(0.36, 0.3, 0.36), oak, wx, 0.15, z + 1.7);
  solid(ctx, x - fx - 0.3, z - fz - 0.3, x + fx + 0.3, z + fz + 0.3, top);
  solid(ctx, wx - 0.3, z - 1.8, wx + 0.3, z + 1.95, 2);
  const h = { pivot, a: 0, t: 0, amp: 0, ring(amp = 0.9) { this.amp = Math.max(this.amp, amp); }, still() { this.amp = Math.min(this.amp, 0.0015); }, end() {}, // still(): stopped dead (Saint Silence's hand)
    update(dt) { if (this.amp < 0.002) { if (this.a) { this.a = 0; pivot.rotation.x = 0; wheel.rotation.x = 0; } return false; } this.t += dt; this.amp *= Math.exp(-dt * 0.12); this.a = Math.sin(this.t * 2.1) * this.amp; pivot.rotation.x = this.a; wheel.rotation.x = this.a; return true; } };
  ctx.anims.push(h);
  return h;
}

// ---------------------------------------------------------------- the bridge, the oculus, braziers
// A bridge deck carried on a pointed arch between two piers that fall into the dark; runs along Z.
export function archBridge(ctx, x0, x1, z0, z1, opts = {}) {
  const u0 = -z1, u1 = -z0, pw = opts.pier ?? 1, deep = opts.depth ?? 26; const a = u0 + pw, b = u1 - pw, S = b - a;
  const vs = (opts.apex ?? -2.4) - S * Math.sin(Math.PI / 3);
  const g = geo(`archBridge${u0},${u1},${vs},${deep},${x1 - x0}`, () => {
    const s = new THREE.Shape(); s.moveTo(u0, 0); s.lineTo(u1, 0); s.lineTo(u1, -deep); s.lineTo(b, -deep); s.lineTo(b, vs);
    for (let i = 1; i <= 8; i++) { const al = (i / 8) * Math.PI / 3; s.lineTo(a + S * Math.cos(al), vs + S * Math.sin(al)); }
    for (let i = 1; i <= 8; i++) { const al = Math.PI * 2 / 3 + (i / 8) * Math.PI / 3; s.lineTo(b + S * Math.cos(al), vs + S * Math.sin(al)); }
    s.lineTo(a, -deep); s.lineTo(u0, -deep); s.lineTo(u0, 0);
    return new THREE.ExtrudeGeometry(s, { depth: x1 - x0, bevelEnabled: false });
  });
  add(ctx, g, D(M.ashlar(opts.tone || '#384252')), x0, -0.05, 0, { ry: Math.PI / 2, cast: false });
  // a string course along the deck's edge
  add(ctx, box(x1 - x0 + 0.1, 0.22, z1 - z0), M.ashlar('#4a5464'), (x0 + x1) / 2, -0.75, (z0 + z1) / 2, { cast: false });
}

// The crossing's oculus: an iron grille over the vault, candlelight rising from the nave below.
export function oculus(ctx, x, z, r = 1.3) {
  add(ctx, cyl(r + 0.3, r + 0.3, 0.06, 16), M.ashlar('#4a5464'), x, 0.02, z, { cast: false });
  add(ctx, cyl(r, r, 0.02, 16), M.glow('#ff9a50', 0.12), x, 0.05, z, { cast: false });
  const iron = M.ironLit();
  add(ctx, geo('ocring' + r, () => new THREE.TorusGeometry(r, 0.07, 4, 20)), iron, x, 0.08, z, { rx: Math.PI / 2 });
  add(ctx, geo('ocring2' + r, () => new THREE.TorusGeometry(r * 0.55, 0.05, 4, 14)), iron, x, 0.08, z, { rx: Math.PI / 2 });
  for (let i = -3; i <= 3; i++) { const o = i * r / 3.5, l = 2 * Math.sqrt(Math.max(0, r * r - o * o)); add(ctx, box(l, 0.05, 0.06), iron, x, 0.08, z + o); add(ctx, box(0.06, 0.05, l), iron, x + o, 0.09, z); }
  ctx.lights.push({ x, y: 0.9, z, color: 0xff8a3a, intensity: 2.5, dist: 4.5 });
}

// A brazier on three iron legs.
export function brazier(ctx, x, z) {
  const iron = M.ironLit();
  for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2 + 0.4; add(ctx, box(0.05, 1.05, 0.05), iron, x + Math.sin(a) * 0.24, 0.5, z + Math.cos(a) * 0.24, { rx: -Math.cos(a) * 0.22, rz: Math.sin(a) * 0.22 }); }
  add(ctx, cyl(0.4, 0.22, 0.32, 8), iron, x, 1.08, z);
  add(ctx, cyl(0.35, 0.35, 0.04, 8), M.glow('#ff8a30', 1.6), x, 1.22, z, { cast: false });
  const t0 = T.flame().clone(); t0.needsUpdate = true; t0.repeat.set(1 / 4, 1);
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t0, color: new THREE.Color(2.2, 1.9, 1.6), fog: false }));
  sp.scale.set(0.75, 1.0, 1); sp.position.set(x, 1.68, z); ctx.group.add(sp);
  let t = Math.random() * 10; ctx.anims.push({ update(dt) { t += dt; t0.offset.x = (Math.floor(t * 10) % 4) / 4; return false; } });
  ctx.lights.push({ x, y: 2, z, color: 0xff8a30, intensity: 5.5, dist: 7.5, halo: true, flicker: 0.25 });
  solidCircle(ctx, x, z, 0.42, 1.2);
}

// The bell-ringers' compass inlaid in the platform: two rings of dark stone and eight spokes.
export function compass(ctx, x, z, R = 7) {
  const dark = M.flags('#3e4654'), light = M.ashlar('#6c7686');
  const ring = (r0, r1, mat) => { const m = add(ctx, geo(`ring${r0},${r1}`, () => new THREE.RingGeometry(r0, r1, 48)), mat, x, 0.008, z, { cast: false, rx: -Math.PI / 2 }); return m; };
  ring(R - 0.75, R, dark); ring(R * 0.42 - 0.45, R * 0.42, dark); ring(R - 0.95, R - 0.8, light);
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4, l = R * 0.58 - 0.75, rm = R * 0.42 + l / 2;
    add(ctx, box(i % 2 ? 0.22 : 0.36, 0.016, l), i % 2 ? dark : light, x + Math.sin(a) * rm, 0.008, z + Math.cos(a) * rm, { ry: a, cast: false });
  }
  add(ctx, cyl(0.9, 0.9, 0.016, 16), light, x, 0.008, z, { cast: false });
}

// The drop itself: every part of the bounds that is not a walk gets a low, see-through solid, so nothing
// that blinks, reappears or is summoned can land out in the dark (merged into as few boxes as possible).
export function voidFill(ctx, bounds, walks, h = 1.2) {
  const uniq = (a) => [...new Set(a.map((v) => Math.round(v * 1000) / 1000))].sort((p, q) => p - q);
  const xs = uniq([bounds[0], bounds[2], ...walks.flatMap((r) => [r[0], r[2]])]).filter((v) => v >= bounds[0] && v <= bounds[2]);
  const zs = uniq([bounds[1], bounds[3], ...walks.flatMap((r) => [r[1], r[3]])]).filter((v) => v >= bounds[1] && v <= bounds[3]);
  const inWalk = (x, z) => walks.some((r) => x > r[0] && x < r[2] && z > r[1] && z < r[3]);
  const open = new Map(); const out = [];
  for (let j = 0; j < zs.length - 1; j++) {
    const row = []; let start = null;
    for (let i = 0; i < xs.length - 1; i++) {
      const v = !inWalk((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2);
      if (v && start === null) start = xs[i];
      if (start !== null && (!v || i === xs.length - 2)) { row.push([start, v ? xs[i + 1] : xs[i]]); start = null; }
    }
    const next = new Map();
    for (const [a, b] of row) { const k = a + ',' + b; const s = open.get(k); if (s) { s.z1 = zs[j + 1]; next.set(k, s); open.delete(k); } else { const n = { x0: a, x1: b, z0: zs[j], z1: zs[j + 1] }; out.push(n); next.set(k, n); } }
    open.clear(); for (const [k, s] of next) open.set(k, s);
  }
  for (const s of out) { solid(ctx, s.x0, s.z0, s.x1, s.z1, h); ctx.lowSolids.push(ctx.solids[ctx.solids.length - 1]); }
  return out.length;
}

// ---------------------------------------------------------------- district variety: climbing the tower itself
// Bell-wrights' scaffolding: a grid of lashed poles round a footprint from y0 to y0 + h, ledgers and plank
// lifts every 2 m, a ladder up the camera-facing side. Decor on the tower faces, off the walkways.
export function scaffold(ctx, x0, z0, x1, z1, y0, h, o = {}) {
  const pole = M.wood('#6a5236'), plank = MC.boards('#5a4a38'), lash = M.flat(0x6a5638);
  const nx = Math.max(1, Math.round((x1 - x0) / 1.8)), nz = Math.max(1, Math.round((z1 - z0) / 1.8));
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) { if (i > 0 && i < nx && j > 0 && j < nz) continue; const x = x0 + (x1 - x0) * i / nx, z = z0 + (z1 - z0) * j / nz;
    inst(ctx, 'bf-spole', cyl(0.07, 0.08, h + 0.6, 6), pole, mat4(x, y0 + (h + 0.6) / 2, z)); }
  for (let y = y0 + 2; y <= y0 + h + 0.01; y += 2) {
    for (const z of [z0, z1]) { add(ctx, box(x1 - x0 + 0.3, 0.08, 0.08), pole, (x0 + x1) / 2, y, z); inst(ctx, 'bf-slash', cyl(0.1, 0.1, 0.1, 6), lash, mat4(x0, y, z)); }
    for (const x of [x0, x1]) add(ctx, box(0.08, 0.08, z1 - z0 + 0.3), pole, x, y, (z0 + z1) / 2);
    if (o.lifts !== false) { add(ctx, box(x1 - x0 + 0.2, 0.06, 0.5), plank, (x0 + x1) / 2, y + 0.07, z1 - 0.25); add(ctx, box(0.5, 0.06, z1 - z0 + 0.2), plank, x1 - 0.25, y + 0.07, (z0 + z1) / 2); }
  }
  // cross braces on the two faces toward the camera
  for (let y = y0; y < y0 + h - 0.1; y += 2) { add(ctx, box(0.05, 0.05, Math.hypot(z1 - z0, 2)), pole, x1, y + 1, (z0 + z1) / 2, { rx: Math.atan2(2, z1 - z0) - Math.PI / 2 }); add(ctx, box(Math.hypot(x1 - x0, 2), 0.05, 0.05), pole, (x0 + x1) / 2, y + 1, z1, { rz: Math.atan2(2, x1 - x0) }); }
  // a ladder
  const lx = x1 + 0.25, lz = (z0 + z1) / 2 + 0.6; for (const s of [-0.22, 0.22]) add(ctx, box(0.06, h, 0.06), pole, lx, y0 + h / 2, lz + s);
  for (let y = y0 + 0.3; y < y0 + h; y += 0.4) inst(ctx, 'bf-srung', box(0.05, 0.04, 0.44), pole, mat4(lx, y, lz));
  // buckets and a pulley at the top
  add(ctx, box(0.12, 0.12, 1.4), pole, x1 + 0.5, y0 + h + 0.4, z1 - 0.3); add(ctx, cyl(0.16, 0.16, 0.06, 8), M.ironLit(), x1 + 1.1, y0 + h + 0.25, z1 - 0.3, { rx: Math.PI / 2 });
  add(ctx, box(0.025, Math.min(4, h), 0.025), lash, x1 + 1.25, y0 + h + 0.2 - Math.min(4, h) / 2, z1 - 0.3); add(ctx, cyl(0.16, 0.13, 0.3, 6), M.wood('#4a3626'), x1 + 1.25, y0 + h + 0.1 - Math.min(4, h), z1 - 0.3);
}

// A rope bridge slung across the drop between two points (decor high above the walk): plank treads on
// two foot ropes sagging in a curve, hand ropes above, swaying a little in the wind.
export function ropeBridge(ctx, a, b, sag = 1.2, w = 1.0) {
  const g = new THREE.Group(); ctx.group.add(g); const plankM = M.wood('#5a4630'), lash = M.flat(0x6a5638);
  const dx = b[0] - a[0], dz = b[2] - a[2], L = Math.hypot(dx, dz), px = -dz / L * w / 2, pz = dx / L * w / 2; const n = Math.max(6, Math.round(L / 0.35));
  const at = (t) => [a[0] + dx * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + dz * t];
  const ang = Math.atan2(dx, dz);
  for (let i = 0; i <= n; i++) { const [x, y, z] = at(i / n); if (i % 7 === 3) continue; const m = new THREE.Mesh(box(w + 0.1, 0.05, 0.22), plankM); m.position.set(x, y, z); m.rotation.y = ang; g.add(m); }
  for (const s of [-1, 1]) for (const hy of [0, 0.9]) for (let i = 0; i < n; i++) {
    const [x0, y0, z0] = at(i / n), [x1, y1, z1] = at((i + 1) / n); const A = new THREE.Vector3(x0 + s * px, y0 + hy, z0 + s * pz), B = new THREE.Vector3(x1 + s * px, y1 + hy, z1 + s * pz); const D = B.clone().sub(A);
    const m = new THREE.Mesh(box(0.035, D.length(), 0.035), lash); m.position.copy(A).add(B).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), D.normalize()); g.add(m);
    if (hy && i % 2 === 0) { const v = new THREE.Mesh(box(0.025, 0.9, 0.025), lash); v.position.set(A.x, A.y - 0.45, A.z); g.add(v); }
  }
  let t = Math.random() * 5; const c = new THREE.Vector3((a[0] + b[0]) / 2, Math.max(a[1], b[1]), (a[2] + b[2]) / 2);
  g.position.copy(c); g.children.forEach((m) => m.position.sub(c));
  ctx.anims.push({ update(dt) { t += dt; g.rotation.z = Math.sin(t * 0.9) * 0.012; g.rotation.x = Math.sin(t * 0.7) * 0.01; return false; } });
}

// A bell frame: oak posts and a headstock beam with bells hung in a row (the lesser bells of the tower,
// silent). Stands against a wall facing +x; occupies a 1.4 m strip.
export function bellFrame(ctx, x, z0, z1, h = 3.4, bells = [0.6, 0.75]) {
  const oak = M.wood('#4a3626'), dark = M.wood('#33241a');
  const bronze = cutout(new THREE.MeshPhongMaterial({ color: 0x7a5a2a, specular: 0xe0b070, shininess: 50, emissive: 0x1a1006 }));
  for (const z of [z0, z1]) { add(ctx, box(0.24, h, 0.24), oak, x, h / 2, z); add(ctx, box(1.2, 0.2, 0.24), dark, x, 0.1, z); add(ctx, box(0.1, 1.4, 0.1), dark, x + 0.35, 0.65, z, { rz: 0.5 }); }
  add(ctx, box(0.28, 0.28, z1 - z0 + 0.4), oak, x, h, (z0 + z1) / 2);
  const bellG = geo('bf-lbell', () => new THREE.LatheGeometry([[0.02, 0.62], [0.22, 0.6], [0.3, 0.45], [0.34, 0.2], [0.42, 0.04], [0.45, 0], [0.38, 0.02]].map(([a2, b2]) => new THREE.Vector2(a2, b2)), 12));
  bells.forEach((s, i) => { const z = z0 + (i + 1) * (z1 - z0) / (bells.length + 1); add(ctx, box(0.16, 0.3, 0.16), M.ironLit(), x, h - 0.28, z); add(ctx, bellG, bronze, x, h - 0.4 - 0.62 * s * 1.5, z, { s: new THREE.Vector3(s * 1.5, s * 1.5, s * 1.5) }); });
  solid(ctx, x - 0.3, z0 - 0.2, x + 0.75, z1 + 0.2, h);
}
