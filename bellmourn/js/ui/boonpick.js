// BoonScreen({ run, offers, title?, rerollCost?, rerolls? }, { pick(id), reroll() }): the Voice's offering, in
// the world. The fight's ground stays on screen and the camera closes on the warden; each boon is a light that
// kindles round them: a medallion with its Resonance sigil, a shaft of its colour down to a ring on the stones,
// motes rising. Under each light, straight on the shaded foot of the screen (no cards, no boxes): its name,
// slot, rarity and tier, what it does. The chosen one's chain (tiers, held, what it opens next) runs along the
// foot beside TAKE. Touch: a tap chooses a light, a second tap (or TAKE) takes it. Mouse: hover chooses, a
// click takes. Keys and pad: left/right, confirm. Taking one sends its light into the warden: a ring on the
// ground, embers, a flash in its colour; the others gutter out; then pick(id). REROLL puts the lights out and
// kindles a new hand (reroll() may return the new offers, or A calls setOffers(offers) / open() again).
// Where there is no warden to stand round (the route map, the Haven) the same lights hang over a dark veil.
import * as THREE from '../../vendor/three.module.min.js';
import { Screen, PAL, ease, clamp, resOf, rarityOf, mix, brackets, backdrop, button, rays, lines, alpha, fit, diamond, ROMAN } from './kit.js';
import { icon, sigil, sigilName, iconSize, COST_ICON, SLOT } from './icons.js';
import { boonParts, duoHints } from './cards.js';
import { boonDef } from './data.js';
import { drawBoonStrip } from './hud.js';
import { PPU, PITCH } from '../engine/renderer.js';

const KINDLE = 0.34, STAGGER = 0.15, FIRST = 0.12; // each light kindles in turn
const FLY0 = 0.1, FLY1 = 0.4, SENT = 0.8;           // taking one: it swells, flies into the warden, lands; then pick()
const LIGHT_Y = 2.2;                                // how high the lights hang over the stones (m)

// ---- the lights in the world: a halo, a shaft down to the ground and a ring on it, in the boon's colour
const texCache = {};
function tex(key, w, h, fn) {
  if (texCache[key]) return texCache[key];
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); const img = g.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = Math.round(clamp(fn((x + 0.5) / w * 2 - 1, (y + 0.5) / h) ) * 255); }
  g.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; return (texCache[key] = t);
}
const haloTex = () => tex('halo', 32, 32, (u, v) => Math.max(0, 1 - Math.hypot(u, v * 2 - 1)) ** 1.5);
const shaftTex = () => tex('shaft', 16, 64, (u, v) => Math.max(0, 1 - Math.abs(u)) ** 1.6 * Math.min(1, v * 5) * Math.min(1, (1 - v) * 10) * (0.45 + 0.55 * v)); // v: 0 top, 1 the ground
const ringTex = () => tex('ring', 64, 64, (u, v) => { const d = Math.hypot(u, v * 2 - 1); return d > 1 ? 0 : Math.exp(-(((d - 0.8) / 0.09) ** 2)) + 0.2 * (1 - d); });
let ringGeo = null;

class Lights {
  constructor(game, cols) {
    this.game = game; this.group = new THREE.Group(); game.r.scene.add(this.group); ringGeo = ringGeo || new THREE.PlaneGeometry(2, 2);
    this.it = cols.map((hex, i) => {
      const col = new THREE.Color(hex); const mat = (map, depthTest) => new THREE.SpriteMaterial({ map, color: col.clone(), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest, fog: false });
      const halo = new THREE.Sprite(mat(haloTex(), false)); halo.renderOrder = 9;
      const shaft = new THREE.Sprite(mat(shaftTex(), true)); shaft.center.set(0.5, 0); shaft.renderOrder = 6;
      const ring = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({ map: ringTex(), color: col.clone(), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); ring.rotation.x = -Math.PI / 2; ring.renderOrder = 4;
      this.group.add(halo, shaft, ring);
      return { halo, shaft, ring, col, rgb: [col.r * 2.4, col.g * 2.4, col.b * 2.4], moteT: i * 0.07 };
    });
  }
  // light i hangs at world point p; k: how far it is lit (0-1), hot: how far it is the chosen one (0-1)
  set(i, p, k, hot, t, dt, sc = 1) {
    const L = this.it[i]; if (!L) return; const fx = this.game.fx; k = clamp(k);
    const hs = (1.7 + 0.7 * hot + 0.1 * Math.sin(t * 3 + i * 2)) * (0.35 + 0.65 * k) * Math.min(1, sc);
    L.halo.position.copy(p); L.halo.scale.set(hs, hs, 1); L.halo.material.opacity = k * (0.5 + 0.4 * hot); L.halo.material.color.copy(L.col).multiplyScalar(1.3 + 1.1 * hot);
    L.shaft.position.set(p.x, 0, p.z); L.shaft.scale.set(0.55 + 0.3 * hot, Math.max(0.05, p.y * Math.cos(PITCH)), 1); L.shaft.material.opacity = k * (0.14 + 0.3 * hot); L.shaft.material.color.copy(L.col).multiplyScalar(1.2 + 0.8 * hot);
    L.ring.position.set(p.x, 0.06, p.z); L.ring.scale.setScalar((0.7 + 0.25 * hot + 0.04 * Math.sin(t * 2.4 + i * 2)) * (0.5 + 0.5 * k)); L.ring.material.opacity = k * (0.4 + 0.5 * hot); L.ring.material.color.copy(L.col).multiplyScalar(1.2 + 1.0 * hot);
    L.moteT -= dt; if (fx && fx.emit && k > 0.6 && L.moteT <= 0) { L.moteT = hot > 0.5 ? 0.06 : 0.2; fx.emit(p.x, 0.1, p.z, { n: 1, speed: 0.25, up: 0.2, vy: 1.3 + hot * 0.9, life: 1.1, grav: -0.9, color: L.rgb, size: 1, jit: 0.9 }); }
  }
  burst(i, p, n = 14) { const L = this.it[i]; const fx = this.game.fx; if (L && fx && fx.emit) { fx.emit(p.x, 0.15, p.z, { n, speed: 1.6, up: 1.4, vy: 0.8, life: 0.7, grav: -0.4, color: L.rgb, size: 1, jit: 0.5 }); fx.emit(p.x, p.y, p.z, { n: Math.round(n * 0.6), speed: 1.2, life: 0.5, grav: 1, color: L.rgb, size: 1 }); } }
  gutter(i, p) { const L = this.it[i]; const fx = this.game.fx; if (L && fx && fx.emit) fx.emit(p.x, p.y, p.z, { n: 12, speed: 0.9, up: 0.1, life: 0.8, grav: 5, color: L.rgb.map((c) => c * 0.6), size: 1, jit: 0.4 }); }
  dispose() { this.game.r.scene.remove(this.group); for (const L of this.it) { L.halo.material.dispose(); L.shaft.material.dispose(); L.ring.material.dispose(); } this.it = []; }
}

export class BoonScreen extends Screen {
  onOpen(d) {
    this.offers = (d.offers || []).slice(0, 3); this.phase = 'deal'; this.phaseT = 0; this.sel = -1; this.picked = -1; this.sent = false; this.lit = []; this.landed = false; this.selT = 9; this.hot = [0, 0, 0]; this.pts = [];
    const g = this.game; this.inWorld = !!(g && g.r && g.r.unproject && g.r.scene && g.world && g.world.hero && g.levelId !== 'map' && !g.inHaven && !d.veil);
    this.dropLights(); if (this.inWorld) { try { this.lights = new Lights(g, this.offers.map((o) => resOf((o.def || boonDef(o.id) || {}).res).col)); } catch (e) { console.error('bellmourn: boon lights', e); this.lights = null; this.inWorld = false; } }
    this.focusId = 'take';
  }
  onClose() { this.dropLights(); }
  dropLights() { if (this.lights) { try { this.lights.dispose(); } catch (e) { /* */ } this.lights = null; } }
  setOffers(offers) { const d = { ...this.data, offers }; this.data = d; this.onOpen(d); }
  defOf(o) { return o.def || boonDef(o.id) || { name: o.id, res: 'ember', slot: 'passive', tier: 1, kind: 'boon', desc: '' }; }
  rerollState() {
    const d = this.data, run = d.run || {}; const free = d.rerolls ?? d.freeRerolls ?? run.rerolls ?? 0; const cost = d.rerollCost ?? null;
    const paid = typeof this.handlers.reroll === 'function' && (free > 0 || (cost !== null && (run.embers ?? 0) >= cost));
    // none left: one more for a rewarded ad, when the game offers it (d.adReroll, handlers.adReroll)
    const ad = !paid && !!(typeof d.adReroll === 'function' ? d.adReroll() : d.adReroll) && typeof this.handlers.adReroll === 'function';
    return { free, cost, can: paid || ad, ad, show: typeof this.handlers.reroll === 'function' };
  }
  // where everything stands: the header, the lights over the warden, the words under them, the foot row
  layout(ui) {
    const B = this.box(ui); const W = ui.w, H = ui.h; const n = Math.max(1, this.offers.length);
    const bh = 16, footY = B.B - bh; const bandH = Math.min(78, Math.round(H * 0.39)); const bandY = footY - 7 - bandH; const topH = B.T + 20;
    const availW = B.R - B.L; const D = Math.min(132, Math.floor(availW / n)); const cw = Math.min(124, D - 6); const x0 = W / 2 - D * (n - 1) / 2;
    const mid = bandY - topH; const r = clamp(Math.round(mid * 0.17), 11, 16); const sy = topH + r + 5;
    const cols = []; for (let i = 0; i < n; i++) cols.push({ cx: Math.round(x0 + i * D), cy: sy + (n === 3 && i !== 1 ? Math.round(mid * 0.14) : 0) });
    return { B, W, H, n, bh, footY, bandH, bandY, topH, cw, D, r, cols, mid, feetY: bandY - 10, zoom: clamp(mid / 90 * 1.5, 1.05, 1.7) };
  }
  // game.js asks each frame while this is open: close on the warden, their feet just over the words
  // (the lights are put in place here too, before the world is drawn, so they sit under their medallions)
  worldCam(dt) {
    if (!this.inWorld || !this.ui) return null; const h = this.game.world && this.game.world.hero; if (!h) return null;
    const L = this.layout(this.ui); if (this.lights) { this.setLights(this.place(L), dt || 0); this.lightsT = this.t; }
    return { target: new THREE.Vector3(h.x, (L.feetY - L.H / 2) / (PPU * L.zoom * Math.cos(PITCH)), h.z), zoom: L.zoom };
  }
  // where each light is this frame: { cx, cy, k (how lit), words (how far its words show), sc, lightY, hot }
  place(L) {
    const t = this.t; const { B, W } = L; const g = this.game; const r = g && g.r;
    // where a taken light flies: the warden's chest (or the middle of the screen when they are not in sight)
    let fly = { x: W / 2, y: L.feetY - 16 };
    if (this.inWorld && r && g.world && g.world.hero) { const p = r.project(new THREE.Vector3(g.world.hero.x, 1.1, g.world.hero.z)); if (p.x > B.L + 20 && p.x < B.R - 20 && p.y > L.topH && p.y < L.bandY + 6) fly = { x: Math.round(p.x), y: Math.round(p.y) }; }
    this.flyTo = fly;
    return this.offers.map((o, i) => {
      const C = L.cols[i]; let k = 1, cx = C.cx, cy = C.cy + Math.round(Math.sin(t * 1.7 + i * 2.1) * 1.5), words = 1, sc = 1, lightY = LIGHT_Y; const picked = this.phase === 'pick' && i === this.picked;
      if (this.phase === 'deal') { k = ease.out(clamp((this.phaseT - FIRST - i * STAGGER) / KINDLE)); words = k; }
      else if (this.phase === 'out') { k = 1 - ease.in(clamp(this.phaseT / 0.36)); cy -= Math.round((1 - k) * 10); words = k; }
      else if (this.phase === 'pick') {
        const f = ease.inOut(clamp((this.phaseT - FLY0) / (FLY1 - FLY0)));
        if (picked) { sc = 1 + 0.25 * Math.sin(clamp(this.phaseT / FLY0) * Math.PI * 0.5) - 0.7 * f; cx = Math.round(cx + (fly.x - cx) * f); cy = Math.round(cy + (fly.y - cy) * f - Math.sin(f * Math.PI) * 14); lightY = LIGHT_Y + (1.1 - LIGHT_Y) * f; k = this.landed ? Math.max(0, 1 - (this.phaseT - FLY1) / 0.25) : 1; words = 1 - clamp(this.phaseT / 0.2); }
        else { k = 1 - clamp(this.phaseT / 0.3); cy += Math.round((1 - k) * 8); words = k; }
      }
      return { cx, cy, k, words, sc, lightY, hot: Math.max(this.hot[i] || 0, picked ? 1 : 0) };
    });
  }
  setLights(S, dt) { const r = this.game.r; S.forEach((s, i) => { const p = r.unproject(s.cx, s.cy, s.lightY); this.pts[i] = p; this.lights.set(i, p, s.k, s.hot, this.t, dt, s.sc); }); }
  onDir(dir) { if (this.phase !== 'idle' || !dir[0]) return false; const n = this.offers.length; this.choose(this.sel < 0 ? (dir[0] > 0 ? 0 : n - 1) : (this.sel + dir[0] + n) % n); this.focusId = 'take'; this.keyMode = true; return true; }
  choose(i, quiet) { if (i === this.sel) return; this.sel = i; this.selT = 0; if (!quiet && i >= 0) this.sound('ui'); }
  onTap(id, it, how) {
    if (id === 'reroll') { this.doReroll(); return; }
    if (this.phase !== 'idle') return;
    if (id === 'take') { if (this.sel < 0) this.choose(Math.floor((this.offers.length - 1) / 2)); else this.take(this.sel); return; }
    if (id.startsWith('card')) { const i = +id.slice(4); if (how.touch && this.sel !== i) { this.choose(i); return; } this.take(i); }
  }
  onTapNothing() { if (this.phase === 'idle' && this.lastTouch) this.sel = -1; }
  take(i) {
    const o = this.offers[i]; if (!o || this.phase !== 'idle') return; this.picked = i; this.sel = i; this.phase = 'pick'; this.phaseT = 0; this.landed = false; this.sent = false;
    const RA = rarityOf(o.rarity); this.sound('dash'); this.sound('uiOk'); if (RA.n >= 2) this.sound('perfect');
    if (this.lights && this.pts) this.offers.forEach((x, j) => { if (j !== i && this.pts[j]) this.lights.gutter(j, this.pts[j]); });
  }
  // the light lands in the warden
  land() {
    const o = this.offers[this.picked]; if (!o) return; const g = this.game; const def = this.defOf(o); const R = resOf(def.res); const RA = rarityOf(o.rarity); const T = this.flyTo || { x: this.ui.w / 2, y: this.ui.h / 2 };
    this.ring(T.x, T.y, R.col, 46, 0.6); this.ring(T.x, T.y, RA.n > 0 ? RA.col : R.hi, 28, 0.45); this.burst(T.x, T.y, R.col, 26, 90); this.shake(2, 0.25); this.pop(String(def.name).toUpperCase(), T.x, T.y - 30, R.hi, 0.9);
    if (this.inWorld && g.world && g.world.hero && g.fx) { const h = g.world.hero; const c = this.lights && this.lights.it[this.picked] ? this.lights.it[this.picked].rgb : [2.6, 2.4, 2];
      try { g.fx.shockRing(h.x, h.z, 3.2, c, 0.6); g.fx.embers(h.x, 1, h.z, 40, c); g.fx.emit(h.x, 1.2, h.z, { n: 30, speed: 2.4, life: 0.6, grav: -1, color: c, size: 1 }); if (g.r.shake && (!g.settings || g.settings.shake !== false)) g.r.shake(0.25, 0.3); } catch (e) { /* the page still works without them */ } }
  }
  doReroll() {
    const rs = this.rerollState(); if (!rs.can || this.phase !== 'idle' || this.adWait) { this.deny(this.items.find((x) => x.id === 'reroll')); return; }
    if (rs.ad) { this.adWait = true; Promise.resolve(this.call('adReroll')).then((ok) => { this.adWait = false; if (ok && this.phase === 'idle') this.doReroll(); }); return; } // the ad is watched first, then the reroll
    this.phase = 'out'; this.phaseT = 0; this.sound('dash');
    if (this.lights && this.pts) this.offers.forEach((x, j) => { if (this.pts[j]) this.lights.gutter(j, this.pts[j]); });
  }
  onUpdate(dt) {
    this.phaseT += dt; this.selT += dt; const n = this.offers.length;
    if (this.phase === 'deal') {
      for (let i = 0; i < n; i++) { const t0 = FIRST + i * STAGGER; if (!this.lit[i] && this.phaseT >= t0) { this.lit[i] = true; const RA = rarityOf(this.offers[i].rarity); this.sound('dash', { vol: 0.4 }); this.sound(RA.n >= 3 ? 'perfect' : 'ui'); if (this.lights && this.pts && this.pts[i]) this.lights.burst(i, this.pts[i]); } }
      if (this.phaseT >= FIRST + (n - 1) * STAGGER + KINDLE) { this.phase = 'idle'; this.phaseT = 0; }
    } else if (this.phase === 'pick') {
      if (!this.landed && this.phaseT >= FLY1) { this.landed = true; this.land(); }
      if (this.phaseT >= SENT && !this.sent) { this.sent = true; const o = this.offers[this.picked]; this.call('pick', o.id); }
    } else if (this.phase === 'out' && this.phaseT >= 0.42) {
      const r = this.call('reroll'); if (Array.isArray(r)) this.setOffers(r); else if (this.phase === 'out') this.setOffers(this.data.offers || this.offers);
    }
    // mouse hover chooses a light
    if (this.phase === 'idle' && this.pointer && !this.pointer.touch && this.hoverId && this.hoverId.startsWith('card')) this.choose(+this.hoverId.slice(4), true);
    for (let i = 0; i < 3; i++) { const want = this.sel === i && (this.phase === 'idle' || this.phase === 'pick') ? 1 : 0; this.hot[i] += (want - this.hot[i]) * Math.min(1, dt * 10); }
  }

  render(ui) {
    const t = this.t, dt = this.dt || 0; const L = this.layout(ui); const { B, W, H, n } = L; const run = this.data.run || {}; const g = this.game; const r = g && g.r;
    const selO = this.sel >= 0 ? this.offers[this.sel] : null;
    // ---- the shade: the world stays, dimmed; the head and the foot of the screen go dark for the words
    if (this.inWorld) {
      ui.rect(0, 0, W, H, 'rgba(3,4,7,0.3)');
      for (let i = 0; i < 12; i++) ui.rect(0, L.topH - 4 + i, W, 1, 'rgba(3,4,7,' + (0.6 * (1 - i / 12)).toFixed(3) + ')'); ui.rect(0, 0, W, L.topH - 4, 'rgba(3,4,7,0.6)');
      for (let i = 0; i < 16; i++) ui.rect(0, L.bandY - 16 + i, W, 1, 'rgba(3,4,7,' + (0.9 * i / 16).toFixed(3) + ')'); ui.rect(0, L.bandY, W, H - L.bandY, 'rgba(3,4,7,0.9)');
    } else backdrop(ui, t, { veil: this.data.veil || 0.82, tint: selO ? resOf(this.defOf(selO).res).lo : '#2a1418', cy: 0.4 });
    // ---- the head: what this is, what the run holds, embers and the reroll
    const title = this.data.title || 'CHOOSE A BOON'; // PROPOSAL
    ui.text(title, B.L, B.T + 4, { color: PAL.soft, shadow: false }); const sx = B.L + ui.measure(title) + 8; if ((run.boons || []).length) drawBoonStrip(ui, run, sx, B.T + 5, { t });
    const takeW = 96; const stTake = this.hit('take', B.R - takeW, L.footY, takeW, L.bh); // registered first: confirm lands on it, not on the reroll
    const rs = this.rerollState(); let rx = B.R;
    if (rs.show) { const rh = 16; const costTxt = rs.ad ? 'AD' : (rs.free > 0 ? (rs.free > 1 ? 'X' + rs.free : 'FREE') : String(rs.cost ?? '0')); const rw = ui.measure('REROLL') + ui.measure(costTxt) + 46; const st = this.hit('reroll', rx - rw, B.T, rw, rh, { disabled: !rs.can });
      button(ui, { x: rx - rw, y: B.T, w: rw, h: rh }, 'REROLL', st, { icon: (u, x, y) => icon(u, 'reroll', x, y, rs.can ? PAL.text : PAL.faint), cost: rs.ad ? { n: this.adWait ? '...' : 'AD', col: PAL.goldHi } : rs.free > 0 ? { n: rs.free > 1 ? 'X' + rs.free : 'FREE', col: PAL.ok } : (rs.cost !== null ? { icon: COST_ICON.embers, n: rs.cost, ok: (run.embers ?? 0) >= rs.cost } : { n: '0', ok: false }) }); rx -= rw + 6; }
    icon(ui, 'ember', rx - ui.measure(String(run.embers ?? 0)) - 10, B.T + 5, PAL.ember); ui.text(String(run.embers ?? 0), rx, B.T + 5, { align: 'right', color: PAL.goldHi });
    const S = this.place(L); if (this.lights && r && this.lightsT !== this.t) this.setLights(S, dt); // (the camera hook has usually placed them already)
    // ---- the lights and their words
    for (let i = 0; i < n; i++) {
      const o = this.offers[i]; const def = this.defOf(o); const R = resOf(def.res); const RA = rarityOf(o.rarity); const C = L.cols[i]; const hot = this.hot[i] || 0;
      const { cx, cy, k, words, sc } = S[i]; const a = 1; const dim = this.phase === 'idle' && this.sel >= 0 && this.sel !== i ? 0.62 : 1;
      if (k > 0.02) this.medal(ui, cx, cy, Math.max(2, Math.round(L.r * (0.3 + 0.7 * k) * sc + hot * 2)), o, def, R, RA, { k, hot, t, i, a: a * (0.55 + 0.45 * k) * (dim < 1 ? 0.85 : 1), flat: !this.inWorld });
      // the words: name, slot and rarity, what it does
      if (words > 0.02) alpha(ui, words * dim, () => this.words(ui, o, def, R, RA, C.cx, L.bandY + 2 + Math.round((1 - words) * 4), L.cw - 6, L.bandH - 2, hot));
      if (this.phase === 'idle' || this.phase === 'pick') {
        const x = Math.round(C.cx - L.D / 2) + 1, y = C.cy - L.r - 5, w = L.D - 2, h = L.bandY + L.bandH - y;
        if (this.phase === 'idle') this.hit('card' + i, x, y, w, h, { tick: false, nav: false });
        if (this.phase === 'idle' && this.sel === i) brackets(ui, x + 2, y, w - 4, h + 2, PAL.gold, 6, Math.sin(t * 5) > 0 ? 1 : 0);
      }
    }
    // ---- the foot: the chosen one's chain, and TAKE
    const idle = this.phase === 'idle' || this.phase === 'deal';
    if (selO && this.phase !== 'out') alpha(ui, this.phase === 'pick' ? 1 - clamp(this.phaseT / 0.2) : clamp(this.selT / 0.15), () => this.chain(ui, selO, this.defOf(selO), B.L, L.footY + 4, B.R - takeW - 8 - B.L, run));
    else if (idle) ui.text(fit(ui, 'A VOICE OFFERS ITS STRENGTH. CHOOSE ONE.', B.R - takeW - 8 - B.L), B.L, L.footY + 5, { color: PAL.dim, shadow: false }); // PROPOSAL
    const canTake = this.phase === 'idle' && this.sel >= 0; const taking = this.phase === 'pick';
    alpha(ui, taking ? 1 - clamp(this.phaseT / 0.25) : (this.phase === 'out' ? 0.4 : 1), () => button(ui, { x: B.R - takeW, y: L.footY, w: takeW, h: L.bh }, canTake || taking ? (this.lastTouch ? 'TAP TO TAKE' : 'TAKE') : 'CHOOSE ONE', canTake ? stTake : { ...stTake, hover: false, focus: false, press: taking }, { primary: canTake || taking })); // PROPOSAL
    // the light lands: a breath of its colour over everything
    if (taking && this.landed) { const k = clamp((this.phaseT - FLY1) / 0.3); if (k < 1) alpha(ui, 0.15 * (1 - k), () => ui.rect(0, 0, W, H, resOf(this.defOf(this.offers[this.picked]).res).col)); }
  }

  // a boon's medallion: a dark disc ringed in its rarity, its Resonance sigil inside (two for a duo, crowned for a crown)
  medal(ui, cx, cy, r, o, def, R, RA, s) {
    const kind = def.kind || 'boon'; const duoR = kind === 'duo' && def.duo ? resOf(def.duo.find((x) => x !== def.res) || def.duo[1]) : null;
    alpha(ui, s.a, () => {
      if (RA.n >= 3 && s.k > 0.9) rays(ui, cx, cy, r * 2.2, RA.col, s.t, 14, 0.14 + s.hot * 0.1);
      if (s.flat) for (let i = 4; i >= 1; i--) alpha(ui, (0.16 + 0.2 * s.hot) / i, () => ui.ring(cx, cy, r + 1 + i * 2, R.col)); // no world behind to glow: rings of its colour
      for (let dy = -r; dy <= r; dy++) { const hw = Math.round(Math.sqrt(r * r - dy * dy)); ui.rect(cx - hw, cy + dy, hw * 2 + 1, 1, mix('#07080c', R.col, 0.1 + 0.08 * s.hot)); }
      const rc = RA.n > 0 ? RA.col : mix(R.col, '#000000', 0.25); ui.ring(cx, cy, r, rc); if (RA.n >= 2) ui.ring(cx, cy, r - 2, mix(RA.col, '#000000', 0.45));
      if (s.hot > 0.05) alpha(ui, s.hot, () => ui.ring(cx, cy, r + 2 + (Math.sin(s.t * 5) > 0 ? 1 : 0), PAL.goldHi));
      if (s.k < 0.6 || r < 8) return;
      const isz = iconSize(sigilName(def.res)).h; const sc = Math.max(1, Math.min(3, Math.floor((r * (duoR ? 0.85 : 1.5)) / isz)));
      if (duoR) { const off = Math.ceil(isz * sc / 2) + 1; sigil(ui, def.res, cx - off, cy, { scale: sc, center: true }); sigil(ui, duoR.id, cx + off, cy, { scale: sc, center: true }); }
      else sigil(ui, def.res, cx, cy + (kind === 'crown' ? 2 : 0), { scale: sc, center: true });
      if (kind === 'crown') icon(ui, 'crown', cx, cy - r + 4, PAL.gold, { center: true });
    });
  }
  // the words under a light, centred on cx from y down, at most h tall
  words(ui, o, def, R, RA, cx, y, w, h, hot) {
    const y0 = y; const kind = def.kind || 'boon';
    const nameL = lines(ui, def.name, w, 2); for (const l of nameL) { ui.text(l, cx, y, { align: 'center', color: '#ffffff', shadow: '#000' }); y += 9; }
    const rw = Math.round(12 + hot * (Math.min(w, ui.measure(nameL[0] || '')) - 8)); ui.rect(Math.round(cx - rw / 2), y, rw, 1, R.col); y += 3;
    // slot, rarity, tier on one line: [icon] SKILL  RARE  II
    let slot = kind === 'duo' ? 'DUO' : (kind === 'crown' ? 'CROWN' : (SLOT[def.slot] || 'PASSIVE')); const tier = ROMAN[def.tier || 1] || 'I'; const sp = 6;
    const wide = (sl) => 9 + (sl ? ui.measure(sl) + sp : 0) + ui.measure(RA.name) + sp + ui.measure(tier); if (wide(slot) > w) slot = ''; // a narrow column: the slot's icon alone
    const tw = wide(slot); let x = Math.round(cx - tw / 2);
    icon(ui, kind === 'crown' ? 'crown' : (def.slot in SLOT ? def.slot : 'passive'), x, y, kind === 'crown' ? PAL.gold : PAL.soft, { outline: false }); x += 9;
    if (slot) { ui.text(slot, x, y, { color: PAL.soft, shadow: false }); x += ui.measure(slot) + sp; } ui.text(RA.name, x, y, { color: RA.n > 0 ? RA.col : PAL.dim, shadow: false }); x += ui.measure(RA.name) + sp; ui.text(tier, x, y, { color: R.hi, shadow: false }); y += 10;
    const parts = boonParts(def, o.rarity); const statL = parts.stat ? lines(ui, parts.stat, w, 2) : []; const avail = y0 + h - y;
    const need = lines(ui, parts.desc, w).length + statL.length; const lh = need * 9 <= avail ? 9 : 8;
    const dl = lines(ui, parts.desc, w, Math.max(1, Math.floor(avail / lh) - statL.length));
    for (const l of dl) { ui.text(l, cx, y, { align: 'center', color: PAL.soft, shadow: false }); y += lh; }
    for (const l of statL) { ui.text(l, cx, y, { align: 'center', color: R.hi, shadow: false }); y += lh; }
  }
  // the chosen boon's chain on one line: its tier among three and the crown beyond, how many are held, what comes next
  chain(ui, o, def, x, y, w, run) {
    const R = resOf(def.res); const ch = o.chain || { res: def.res, tier: def.tier || 1, held: 0, nextUnlocks: [] }; const tier = ch.tier || def.tier || 1; const gap = 11; const x0 = x;
    sigil(ui, def.res, x, y - 1, { outline: false }); x += 12;
    ui.rect(x, y + 3, gap * 3, 1, mix(R.col, '#000000', 0.5));
    for (let k = 1; k <= 3; k++) { const px = x + (k - 1) * gap; const on = k === tier, below = k < tier; diamond(ui, px, y + 3, on ? 3 : 2, on ? R.col : (below ? mix(R.col, '#000000', 0.35) : '#0c0e13'), on ? '#ffffff' : (below ? null : mix(R.col, '#000000', 0.3))); }
    icon(ui, 'crown', x + gap * 3 - 2, y, def.kind === 'crown' ? PAL.gold : PAL.faint, { outline: false }); x += gap * 3 + 12;
    const held = ch.held ?? 0; const hl = 'HELD ' + held; ui.text(hl, x, y, { color: held > 0 ? R.hi : PAL.dim, shadow: false }); x += ui.measure(hl) + 10;
    const left = x0 + w - x; if (left < 40) return;
    const next = (ch.nextUnlocks || []).map((s) => String(s).toUpperCase()); const duo = duoHints(run, def.res).filter((d) => !next.includes(d.name));
    if (next.length) { ui.text('NEXT', x, y, { color: PAL.dim, shadow: false }); const more = next.length > 1 ? ' +' + (next.length - 1) : ''; ui.text(fit(ui, next[0], left - 28 - ui.measure(more)) + more, x + 28, y, { color: R.hi, shadow: false }); }
    else if (duo.length) { const d = duo[0]; const DR = resOf(d.res); sigil(ui, d.res, x, y - 1, { outline: false }); ui.text(fit(ui, d.name, left - 12), x + 11, y, { color: d.ready ? DR.col : mix(DR.col, '#000000', 0.3), shadow: false }); }
    else ui.text(fit(ui, def.kind === 'crown' ? 'THE CHAIN IS COMPLETE' : 'THE CHAIN CONTINUES', left), x, y, { color: PAL.faint, shadow: false }); // PROPOSAL
  }
}
