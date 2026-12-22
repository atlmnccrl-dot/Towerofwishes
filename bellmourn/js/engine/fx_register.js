// What the First Shepherd writes (game/athoth.js keeps it in world.reg; here it is drawn): your name on the floor,
// which grows shorter as it shrinks; the rows of the register closing from the walls; the great weight on its rod;
// the ribs of the fold; and the sounds and words that go with each. regFrame(fx, world, dt) every frame,
// regEvent(game, ev) for each of its events. Everything is written at the game's own pixel size.
// PROPOSAL: every look, sound and line here.
import * as THREE from '../../vendor/three.module.min.js';
import { GLYPHS, COL } from './ui.js';

const TAU = Math.PI * 2, S = Math.sin, C = Math.cos, rnd = Math.random;
const clamp01 = (k) => Math.max(0, Math.min(1, k)), ease = (k) => k * k * (3 - 2 * k);
const LIT = [2.7, 2.2, 1.2], PALE = [2.2, 2.1, 1.8], REDC = [2.6, 0.45, 0.4];

// ------------------------------------------------------------------ pixels
const texes = new Map();
function canvasTex(key, w, h, draw) {
  if (texes.has(key)) return texes.get(key);
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.SRGBColorSpace; texes.set(key, t);
  if (texes.size > 60) { const k = texes.keys().next().value; texes.get(k).dispose(); texes.delete(k); } return t;
}
// a name in its ring: as much of the name as fits. The register has a notch in every tablet, lower right.
function nameTex(text, D, kind) {
  const big = D >= 20, adv = big ? 11 : 6, gh = big ? 14 : 7; const n = Math.max(1, Math.min(text.length, Math.floor((D - 6) / adv))); const cut = text.slice(0, n);
  return canvasTex('n' + cut + D + kind, D, D, (g) => {
    const m = (D - 1) / 2, col = kind === 'bait' ? '#ff5a4a' : '#ffe9b8', dim = kind === 'bait' ? '#8a2030' : '#c89a48';
    for (let y = 0; y < D; y++) for (let x = 0; x < D; x++) {
      const dx = x - m, dy = y - m, d = Math.hypot(dx, dy); if (d > m + 0.3) continue; const notch = dx > m * 0.45 && dy > m * 0.45; if (notch && d > m * 0.78) continue;
      if (d > m - 1) { g.fillStyle = col; g.fillRect(x, y, 1, 1); } else if (d > m - 4 && d <= m - 3) { g.fillStyle = dim; g.fillRect(x, y, 1, 1); }
      else { g.fillStyle = kind === 'bait' ? 'rgba(60,8,14,0.62)' : 'rgba(26,19,14,0.8)'; g.fillRect(x, y, 1, 1); }
      if (kind === 'bait' && d <= m - 1 && d > m - 7 && (Math.floor((Math.atan2(dy, dx) + Math.PI) / TAU * 18) % 2 === 0) && d > m - 1 - 6 * Math.abs(S((Math.atan2(dy, dx) + Math.PI) * 9))) { g.fillStyle = col; g.fillRect(x, y, 1, 1); }
    }
    const w = cut.length * adv - 1; const x0 = Math.round((D - w) / 2), y0 = Math.round((D - gh) / 2);
    if (big) { const px = Math.max(0, x0 - 4), pw = Math.min(D, w + 8); g.fillStyle = kind === 'bait' ? 'rgba(44,6,10,0.94)' : 'rgba(20,14,11,0.94)'; g.fillRect(px, y0 - 5, pw, gh + 10); g.fillStyle = dim; g.fillRect(px, y0 - 5, pw, 1); g.fillRect(px, y0 + gh + 4, pw, 1); } // the plate the name stands on: whole letters, whatever the ring does behind them
    const put = (dy, c) => { g.fillStyle = c; [...cut].forEach((ch, k) => { const G = GLYPHS[ch] || GLYPHS[' '], u = big ? 2 : 1; for (let j = 0; j < 7; j++) for (let i = 0; i < 5; i++) if (G[j] >> (4 - i) & 1) g.fillRect(x0 + k * adv + i * u, y0 + dy + j * u, u, u); }); }; put(1, 'rgba(0,0,0,0.85)'); put(0, kind === 'bait' ? '#ffb0a0' : '#fff6dc');
  });
}
// a closed row: lines of small writing, nobody's name legible
function rowTex(seed, W, H) {
  return canvasTex('r' + (seed % 6) + W + 'x' + H, W, H, (g) => {
    let s = 1 + (seed % 6) * 977; const r = () => (s = s * 16807 % 2147483647) / 2147483647; g.fillStyle = 'rgba(16,12,18,0.86)'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#c89a48'; g.fillRect(0, 0, W, 1); g.fillRect(0, H - 1, W, 1); g.fillStyle = 'rgba(200,154,72,0.35)'; for (let y = 6; y < H - 2; y += 5) g.fillRect(0, y, W, 1);
    for (let y = 2; y < H - 4; y += 5) { let x = 2; while (x < W - 8) { const n = 2 + Math.floor(r() * 5); const hot = r() > 0.9; for (let i = 0; i < n; i++) { g.fillStyle = hot ? '#ffe9b8' : r() > 0.4 ? '#9a7c50' : '#6a5438'; g.fillRect(x, y + (r() > 0.6 ? 0 : 1), 1, 2 + (r() > 0.5 ? 1 : 0)); if (r() > 0.5) g.fillRect(x, y + 1 + (r() > 0.5 ? 1 : 0), 2, 1); x += 3; } x += 3; } }
  });
}
const flatM = (map, o = {}) => new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, ...o });
const addM = (c, o = 0.8) => new THREE.MeshBasicMaterial({ color: new THREE.Color(...c), transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide });
const lay = (m, y) => { m.rotation.x = -Math.PI / 2; m.position.y = y; return m; };
function drop(o) { if (!o) return; if (o.parent) o.parent.remove(o); o.traverse((c) => { if (c.geometry && !c.geometry.userData.keep) c.geometry.dispose(); if (c.material && !c.material.userData.keep) c.material.dispose(); if (c.isInstancedMesh) c.dispose(); }); }
const kept = {}; const keep = (k, f) => { if (!kept[k]) { kept[k] = f(); kept[k].userData.keep = true; } return kept[k]; };
const plane1 = () => keep('p1', () => new THREE.PlaneGeometry(1, 1));

// ------------------------------------------------------------------ the pieces
function makeName(n) {
  const g = new THREE.Group(); g.position.set(n.x, 0, n.z); const p = lay(new THREE.Mesh(plane1(), flatM(null)), 0.056); const turn = new THREE.Group(); turn.rotation.y = Math.PI / 4; turn.add(p); g.add(turn); p.renderOrder = 4;
  const glow = lay(new THREE.Mesh(plane1(), addM(n.state === 'bait' ? [0.9, 0.1, 0.08] : [0.55, 0.42, 0.18], 0.4)), 0.05); glow.material.map = keep('soft', softTex); g.add(glow); return { g, p, glow, D: 0 };
}
function softTex() { return canvasTex('soft', 32, 32, (g) => { for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { const d = Math.hypot(x - 15.5, y - 15.5) / 16; const a = Math.max(0, 1 - d); g.fillStyle = `rgba(255,255,255,${Math.round(a * a * 6) / 6})`; g.fillRect(x, y, 1, 1); } }); }
function makeRow(r) {
  const W = Math.round((r.x1 - r.x0) * 16), H = Math.round(r.d * 16); const g = new THREE.Group(); const t = rowTex(r.seed, W, H).clone(); t.needsUpdate = true;
  const geo = new THREE.PlaneGeometry(r.x1 - r.x0, r.d); geo.translate((r.x1 - r.x0) / 2, 0, 0); const m = lay(new THREE.Mesh(geo, flatM(t)), 0.045); g.add(m); g.position.set(r.x0, 0, r.z); m.renderOrder = 3;
  const head = lay(new THREE.Mesh(new THREE.PlaneGeometry(0.14, r.d), addM([3, 2.4, 1.2], 0.9)), 0.06); g.add(head); return { g, m, t, head, w: r.x1 - r.x0 };
}
function makeWeight() { // a gold ring round a disc of bronze with a blank white tablet let into it, on a long rod: a clock's bob the size of a cart
  const g = new THREE.Group(); const L = (c, e = 0) => keep('w' + c, () => new THREE.MeshLambertMaterial({ color: c, emissive: e })); const bob = new THREE.Group(); g.add(bob);
  const B = (w, h, d, m, x, y, z, rz = 0) => { const q = new THREE.Mesh(keep(`wb${w},${h},${d}`, () => new THREE.BoxGeometry(w, h, d)), m); q.position.set(x, y, z); q.rotation.z = rz; q.castShadow = true; bob.add(q); return q; };
  const gold = L(0xd9a94e, 0x2a1a04), dk = L(0x7a5a2a, 0x140c02), wh = L(0xf4f0e6, 0x2a261c);
  for (let i = 0; i < 14; i++) { const a = (i + 0.5) / 14 * TAU; B(0.5, 0.3, 0.42, gold, S(a) * 0.95, C(a) * 0.95, 0, -a); } B(1.4, 1.4, 0.26, dk, 0, 0, 0); B(0.62, 0.95, 0.4, wh, 0, 0, 0); for (let k = 0; k < 3; k++) B(0.36, 0.06, 0.42, dk, 0, 0.24 - k * 0.24, 0);
  B(0.4, 0.4, 0.4, gold, 0, 1.15, 0, 0.785); const rod = new THREE.Mesh(keep('rod', () => { const q = new THREE.BoxGeometry(0.12, 1, 0.12); q.translate(0, 0.5, 0); return q; }), gold); bob.add(rod); rod.position.y = 1.2;
  const shadow = lay(new THREE.Mesh(new THREE.CircleGeometry(1.15, 18), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0, depthWrite: false, fog: false })), 0.05); g.add(shadow);
  const path = new THREE.Group(); g.add(path); const edge = []; for (const s of [-1, 1]) { const m = lay(new THREE.Mesh(plane1(), addM(LIT, 0.5)), 0.05); m.position.x = s * 1.2; path.add(m); edge.push(m); }
  const bed = lay(new THREE.Mesh(plane1(), addM([0.6, 0.45, 0.18], 0.16)), 0.047); path.add(bed); const ticks = []; for (let i = -3; i <= 3; i++) { const m = lay(new THREE.Mesh(plane1(), addM(LIT, 0.4)), 0.05); m.scale.set(i % 3 ? 0.5 : 1.2, 0.09, 1); m.position.z = i * 2; path.add(m); ticks.push({ m, i }); }
  return { g, bob, rod, shadow, path, edge, bed, ticks, n: -1 };
}
const RIB_H = 2.3;
function ribGeo() { return keep('rib', () => { // one rib: five boxes along an arc, thinner toward the tip, leaning in (+Z is inward)
  const pos = [], nor = [], idx = []; const q = new THREE.Matrix4(), e = new THREE.Euler(), v = new THREE.Vector3();
  for (let i = 0; i < 6; i++) { const t = i / 5, w = 0.24 * (1.1 - t * 0.7), h = RIB_H / 5.4; const b = new THREE.BoxGeometry(w, h * 1.12, w * 1.35); e.set(0.12 + t * 0.7, 0, 0); q.makeRotationFromEuler(e); q.setPosition(0, h * (i + 0.5) * (1 - t * 0.12), t * t * 0.95); b.applyMatrix4(q); const o = pos.length / 3; for (let k = 0; k < b.attributes.position.count; k++) { v.fromBufferAttribute(b.attributes.position, k); pos.push(v.x, v.y, v.z); v.fromBufferAttribute(b.attributes.normal, k); nor.push(v.x, v.y, v.z); } for (let k = 0; k < b.index.count; k++) idx.push(b.index.getX(k) + o); b.dispose(); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); G.setIndex(idx); return G; }); }
function makeFold(f) {
  const g = new THREE.Group(); g.position.set(f.x, 0, f.z); const ribs = new THREE.InstancedMesh(ribGeo(), keep('ribM', () => new THREE.MeshLambertMaterial({ color: 0xefe8da, emissive: 0x2a2418 })), f.posts.length); ribs.castShadow = true; ribs.frustumCulled = false; g.add(ribs);
  const ways = []; for (const a of f.gaps) { const p = new THREE.Group(); p.rotation.y = a; g.add(p); for (let k = 0; k < 3; k++) for (const s of [-1, 1]) { const m = lay(new THREE.Mesh(plane1(), addM(LIT, 0)), 0.06); m.scale.set(0.16, 0.75, 1); m.position.set(s * 0.24, 0.06, f.r - 0.5 + k * 0.75); m.rotation.z = s * 0.8; p.add(m); ways.push({ m, k }); } }
  return { g, ribs, ways };
}
const _o = new THREE.Object3D();

// ------------------------------------------------------------------ every frame
export function regFrame(fx, world, dt) {
  const R = world && world.reg; let V = fx._reg;
  if (V && V.R !== R) { for (const k of ['names', 'rows', 'folds']) for (const o of V[k].values()) drop(o.g); if (V.weight) drop(V.weight.g); V = fx._reg = null; }
  if (!R) return; if (!V) V = fx._reg = { R, names: new Map(), rows: new Map(), folds: new Map(), weight: null, t: 0 }; V.t += dt; const t = V.t;
  const sync = (map, list, make) => { const live = new Set(list); for (const [k, o] of map) if (!live.has(k)) { drop(o.g); map.delete(k); } for (const k of list) if (!map.has(k)) { const o = make(k); map.set(k, o); fx.group.add(o.g); } };
  // the names
  sync(V.names, R.names, makeName);
  for (const [n, o] of V.names) {
    const D = Math.max(9, Math.round(n.r * 2 * 16)); if (o.D !== D) { o.D = D; o.p.material.map = nameTex(n.text, D, n.state === 'bait' ? 'bait' : 'safe'); o.p.material.needsUpdate = true; }
    const w = ease(clamp01(n.t / 0.55)); let s = n.r * 2, op = w, up = 0; const pulse = 0.5 + 0.5 * S(t * 3.2);
    if (n.state === 'kept') { const k = clamp01(n.st / 1.3); s *= 1 - 0.32 * ease(k); op = 1 - k * k; o.p.material.color.setRGB(1.7, 1.6, 1.3); }
    else if (n.state === 'broken') { const k = clamp01(n.st / 1.0); s *= 1 + k * 0.5; op = 1 - k; o.p.material.color.setRGB(2, 0.7, 0.5); }
    else if (n.state === 'fade') op *= 1 - clamp01(n.st / 0.8); else o.p.material.color.setScalar(1 + 0.22 * pulse);
    o.p.scale.set(s, s, 1); o.p.position.y = 0.056 + up; o.p.material.opacity = op; const q = s * (1.35 + 0.08 * pulse); o.glow.scale.set(q, q, 1); o.glow.material.opacity = op * (0.45 + 0.2 * pulse);
    if (n.t < 0.6 && rnd() < dt * 50) { const a = n.t / 0.6 * TAU; fx.emit(n.x + S(a) * n.r, 0.08, n.z + C(a) * n.r, { n: 2, speed: 0.5, up: 1, vy: 1.6, life: 0.5, grav: 2, color: n.state === 'bait' ? REDC : LIT, size: 1 }); }
  }
  // the rows
  sync(V.rows, R.rows, makeRow);
  for (const [r, o] of V.rows) {
    const k = r.out ? 1 : ease(clamp01(r.t / 1.8)); o.m.scale.x = Math.max(0.001, k); o.t.repeat.x = k; o.m.material.opacity = r.out ? 1 - clamp01(r.st / 1.0) : 0.96; o.head.visible = k < 1; o.head.position.x = k * o.w;
    if (k < 1 && rnd() < dt * 40) fx.emit(r.x0 + k * o.w, 0.1, r.z + (rnd() - 0.5) * r.d, { n: 1, speed: 0.4, up: 1, vy: 1.4, life: 0.5, grav: 3, color: LIT, size: 1 });
    if (r.out && rnd() < dt * 60 * (1 - r.st)) fx.emit(r.x0 + rnd() * o.w, 0.1, r.z + (rnd() - 0.5) * r.d, { n: 1, speed: 0.3, up: 1, vy: 2.4, life: 0.9, grav: -0.8, color: LIT, size: 1 });
  }
  // the weight
  const W = R.weight; if (!W && V.weight) { drop(V.weight.g); V.weight = null; }
  if (W) {
    if (!V.weight) { V.weight = makeWeight(); fx.group.add(V.weight.g); } const o = V.weight;
    const reach = 7.4; o.path.position.set(W.x, 0, W.z); o.path.rotation.y = W.a; const grow = W.ph === 'down' ? ease(clamp01(W.t / 1.1)) : W.ph === 'up' ? 1 - clamp01(W.t / 0.9) : W.ph === 'gone' ? 0 : 1; o.path.visible = grow > 0.01;
    for (const e of o.edge) { e.scale.set(0.09, reach * 1.64 * grow, 1); e.material.opacity = 0.55; } o.bed.scale.set(2.4, reach * 1.64 * grow, 1); for (const q of o.ticks) q.m.visible = Math.abs(q.i) * 2 < reach * grow;
    if (W.ph === 'gone') { o.bob.position.y = Math.max(0.55, (W.y || 1) + 1 - W.t * W.t * 14); o.bob.rotation.x = Math.min(1.45, W.t * 3); o.rod.visible = false; o.bob.visible = W.t < 1.45; o.shadow.material.opacity = 0.5; }
    else {
      const x = W.px ?? W.x, z = W.pz ?? W.z; o.bob.position.set(x, W.y + 0.55, z); o.bob.rotation.set(0, 0, 0); o.bob.rotation.order = 'YXZ'; const top = 15 - W.y, tilt = Math.atan2(W.s, top); o.bob.rotation.y = W.a; o.bob.rotation.x = -tilt; o.rod.scale.y = Math.hypot(top, W.s) - 1.2; o.rod.visible = true; o.bob.visible = true;
      o.shadow.position.x = x; o.shadow.position.z = z; const low = clamp01(1 - (W.y - 1) / 3.2); o.shadow.material.opacity = 0.18 + 0.42 * low; o.shadow.scale.setScalar(1.25 - 0.25 * low);
      if (W.on && rnd() < dt * 40) fx.emit(x + (rnd() - 0.5) * 1.6, 0.1, z + (rnd() - 0.5) * 1.6, { n: 1, speed: 1, up: 0.6, vy: 0.8, life: 0.5, grav: 4, color: [1.5, 1.35, 1.1], size: 1 });
    }
  }
  // the fold
  sync(V.folds, R.folds, makeFold);
  for (const [f, o] of V.folds) {
    const up = ease(clamp01(f.t / 0.5)), late = clamp01((f.t - f.warn * 0.55) / (f.warn * 0.45)), shut = clamp01((f.t - f.warn) / 0.12), down = clamp01((f.t - f.warn - 0.5) / 0.45);
    f.posts.forEach((a, i) => { const lag = clamp01(up * 1.5 - (i % 5) * 0.1), lean = -0.18 * S(late * Math.PI) + 1.05 * shut; const r = f.r - shut * 0.9; _o.position.set(S(a) * r, -0.05 - (1 - lag) * RIB_H - down * RIB_H * 1.1, C(a) * r); _o.rotation.order = 'YXZ'; _o.rotation.set(lean + 0.05 * S(t * 23 + i) * late * (1 - shut), a + Math.PI, 0); _o.scale.setScalar(1); _o.updateMatrix(); o.ribs.setMatrixAt(i, _o.matrix); }); o.ribs.instanceMatrix.needsUpdate = true;
    for (const { m, k } of o.ways) m.material.opacity = shut ? 0 : up * (0.35 + 0.65 * Math.max(0, S(t * 5 - k * 1.1)));
    if (f.t < 0.5 && rnd() < dt * 90) { const a = f.posts[(rnd() * f.posts.length) | 0]; fx.emit(f.x + S(a) * f.r, 0.1, f.z + C(a) * f.r, { n: 2, speed: 1, up: 1.5, vy: 1.8, life: 0.5, grav: 8, color: [1.3, 1.2, 1.0], size: 2 }); }
  }
}

// ------------------------------------------------------------------ what each thing sounds like and says
// returns true when the event was one of these
export function regEvent(G, ev) {
  const fx = G.fx, snd = G.sound, ui = G.ui, say = (text, o) => ui.toast(text, { color: COL.gold, life: 3, ...o });
  switch (ev.type) {
    case 'regPen': snd.play('pen'); fx.emit(ev.x, 1.6, ev.z, { n: 3, speed: 0.6, up: 0.4, life: 0.4, grav: 5, color: LIT, size: 1 }); return true;
    case 'regStop': snd.play('shepherd', { vol: 0.6 }); return true;
    case 'regHold': snd.play('shepherd'); return true;
    case 'regWrite': snd.play(ev.bait ? 'nameBait' : 'nameWrite'); return true;
    case 'regToll': snd.play('judge'); fx.shockRing(ev.e.x, ev.e.z, 3, LIT, 0.4); if (G.settings.shake !== false) G.r.shake(0.3, 0.3); return true;
    case 'regKept': snd.play('kept'); fx.shockRing(ev.n.x, ev.n.z, ev.n.r + 0.6, PALE, 0.5); if (ev.first) say('YOUR NAME KEPT YOU. NEXT TIME IT WILL BE SMALLER.'); return true;
    case 'regRefused': snd.play('refused'); fx.shockRing(ev.x, ev.z, 3.2, [2.8, 1.2, 0.7], 0.45); fx.emit(ev.x, 0.8, ev.z, { n: 34, speed: 3, up: 1.2, life: 0.7, grav: 5, color: LIT, size: 1, jit: 0.4 }); say(ev.first ? 'YOU REFUSED THE NAME. THE SHEPHERD REELS.' : 'REFUSED', { life: ev.first ? 3 : 1.2 }); return true;
    case 'regRow': snd.play('rowClose'); return true;
    case 'regOpen': snd.play('rowOpen'); return true;
    case 'regHang': snd.play('clang', { vol: 0.35 }); if (!G.regHinted) { G.regHinted = true; say('BREAK THE HANGING NAMES TO WIN BACK THE FLOOR'); } return true;
    case 'regFreed': snd.play('freed'); fx.shockRing(ev.x, ev.z, 2.6, LIT, 0.6); fx.emit(ev.x, 1.4, ev.z, { n: 46, speed: 2.4, up: 1, vy: 1.6, life: 1.0, grav: 1, color: LIT, size: 1, jit: 0.4 }); if (fx.debris) fx.debris(ev.x, 1.4, ev.z, 12, [0.9, 0.87, 0.8]); say(ev.name + (/^TWO/.test(ev.name) ? ' ARE FREE' : ' IS FREE'), { life: 1.8 }); return true;
    case 'regHome': fx.mist(ev.x, 1, ev.z, 20, [0.9, 0.8, 0.5]); fx.emit(ev.x, 0.5, ev.z, { n: 24, speed: 0.4, up: 1, vy: 3, life: 1.1, grav: -1, color: LIT, size: 1, jit: 0.3 }); return true;
    case 'weightHung': snd.play('chainHaul'); say('THE WEIGHT SWINGS'); return true;
    case 'weightLane': snd.play('chainHaul', { vol: 0.6 }); return true;
    case 'weightPass': snd.play('weightPass'); return true;
    case 'weightFall': snd.play('boom'); snd.play('bigBell', { vol: 0.5, delay: 0.05 }); if (ev.x !== undefined) { fx.dust(ev.x, ev.z, 24); fx.shockRing(ev.x, ev.z, 4, [1.8, 1.6, 1.2], 0.5); } return true;
    case 'maskSplit': snd.play('maskSplit'); fx.emit(ev.e.x, 4, ev.e.z, { n: 60, speed: 3, up: 0.8, life: 1.1, grav: 4, color: LIT, size: 2, jit: 0.4 }); G.after && G.after(0.8, () => { fx.emit(ev.e.x, 1.6, ev.e.z, { n: 90, speed: 4.5, up: 0.8, life: 1.0, grav: 6, color: [2, 1.9, 1.6], colorVar: 0.3, size: 2, jit: 0.8, jitY: 1.2 }); fx.shockRing(ev.e.x, ev.e.z, 8, LIT, 0.7); if (G.settings.shake !== false) G.r.shake(0.7, 0.7); }); return true;
    case 'foldRise': snd.play('ribsRise'); if (ev.first) say('THE FOLD CLOSES. LEAVE BY A GAP.'); return true;
    case 'foldShut': snd.play('foldShut'); fx.shockRing(ev.x, ev.z, 3.6, PALE, 0.35); if (G.settings.shake !== false) G.r.shake(0.45, 0.3); return true;
  }
  return false;
}
