// The pixel UI: a 2D canvas at buffer resolution, scaled up like the 3D view. A 5x7 bitmap font,
// HUD (health, tonics, Requiem gauge, ability badges, embers, boss bar), toasts, floating texts,
// cards, menus and touch buttons.
import { ABILITIES } from '../game/heroes.js';
import { drawBoonStrip } from '../ui/hud.js';
import { medallion, gauge, slot, SLOT, thumb, mini, miniW, bold, abilityIcon, weaponIcon } from '../ui/combat.js';

const G = {
  A: [14, 17, 17, 31, 17, 17, 17], B: [30, 17, 17, 30, 17, 17, 30], C: [14, 17, 16, 16, 16, 17, 14], D: [30, 17, 17, 17, 17, 17, 30], E: [31, 16, 16, 30, 16, 16, 31],
  F: [31, 16, 16, 30, 16, 16, 16], G: [14, 17, 16, 23, 17, 17, 15], H: [17, 17, 17, 31, 17, 17, 17], I: [14, 4, 4, 4, 4, 4, 14], J: [7, 2, 2, 2, 2, 18, 12],
  K: [17, 18, 20, 24, 20, 18, 17], L: [16, 16, 16, 16, 16, 16, 31], M: [17, 27, 21, 21, 17, 17, 17], N: [17, 17, 25, 21, 19, 17, 17], O: [14, 17, 17, 17, 17, 17, 14],
  P: [30, 17, 17, 30, 16, 16, 16], Q: [14, 17, 17, 17, 21, 18, 13], R: [30, 17, 17, 30, 20, 18, 17], S: [15, 16, 16, 14, 1, 1, 30], T: [31, 4, 4, 4, 4, 4, 4],
  U: [17, 17, 17, 17, 17, 17, 14], V: [17, 17, 17, 17, 17, 10, 4], W: [17, 17, 17, 21, 21, 21, 10], X: [17, 17, 10, 4, 10, 17, 17], Y: [17, 17, 10, 4, 4, 4, 4], Z: [31, 1, 2, 4, 8, 16, 31],
  0: [14, 17, 19, 21, 25, 17, 14], 1: [4, 12, 4, 4, 4, 4, 14], 2: [14, 17, 1, 2, 4, 8, 31], 3: [31, 2, 4, 2, 1, 17, 14], 4: [2, 6, 10, 18, 31, 2, 2],
  5: [31, 16, 30, 1, 1, 17, 14], 6: [6, 8, 16, 30, 17, 17, 14], 7: [31, 1, 2, 4, 8, 8, 8], 8: [14, 17, 17, 14, 17, 17, 14], 9: [14, 17, 17, 15, 1, 2, 12],
  '.': [0, 0, 0, 0, 0, 12, 12], ',': [0, 0, 0, 0, 12, 4, 8], '!': [4, 4, 4, 4, 4, 0, 4], '?': [14, 17, 1, 2, 4, 0, 4], "'": [4, 4, 8, 0, 0, 0, 0], '"': [10, 10, 0, 0, 0, 0, 0],
  '-': [0, 0, 0, 14, 0, 0, 0], ':': [0, 12, 12, 0, 12, 12, 0], '/': [1, 1, 2, 4, 8, 16, 16], '(': [2, 4, 8, 8, 8, 4, 2], ')': [8, 4, 2, 2, 2, 4, 8], '+': [0, 4, 4, 31, 4, 4, 0],
  '%': [24, 25, 2, 4, 8, 19, 3], '&': [12, 18, 20, 8, 21, 18, 13], '>': [8, 4, 2, 1, 2, 4, 8], '<': [2, 4, 8, 16, 8, 4, 2], ' ': [0, 0, 0, 0, 0, 0, 0], '*': [0, 4, 21, 14, 21, 4, 0],
  '=': [0, 0, 31, 0, 31, 0, 0], '[': [14, 8, 8, 8, 8, 8, 14], ']': [14, 2, 2, 2, 2, 2, 14], '—': [0, 0, 0, 31, 0, 0, 0], '#': [10, 10, 31, 10, 31, 10, 10],
  // currency signs (store prices, localised by Google Play)
  '_': [0, 0, 0, 0, 0, 0, 31], '$': [4, 15, 20, 14, 5, 30, 4], '€': [7, 8, 30, 8, 30, 8, 7], '£': [6, 9, 8, 28, 8, 8, 31], '¥': [17, 10, 4, 31, 4, 31, 4], '₹': [31, 2, 31, 2, 28, 4, 2], '₩': [17, 17, 21, 31, 21, 10, 10], '\u00a0': [0, 0, 0, 0, 0, 0, 0], '\u202f': [0, 0, 0, 0, 0, 0, 0],
};

export { G as GLYPHS }; // the 5x7 font, for things that write on the world itself (fx_register.js)

// three-letter codes for the abilities on badges and buttons
const ABBR = { wave: 'WAV', rush: 'RSH', whirl: 'WRL', volley: 'VOL', smoke: 'SMK', snare: 'TRP', shockwave: 'SHK', charge: 'CHG', ward: 'WRD', pillar: 'PIL', lantern: 'LNT', wisps: 'WSP' };
// an ability's own badge label (ABILITIES[id].short) comes first
export const abbr = (id) => (ABILITIES[id] && ABILITIES[id].short) || ABBR[id] || String(id).slice(0, 3).toUpperCase();

export const COL = { text: '#d8cfbc', dim: '#8a8478', red: '#c8242a', blood: '#8a1418', gold: '#e8b860', ember: '#ff9a40', ice: '#9cc8e8', dark: '#0a0c10', panel: 'rgba(8,10,14,0.82)', white: '#f2ece0' };

const PALB = '#5a3c1c';
const cache = new Map();
// can the pixel font draw this text (after upper-casing)? A store price in a script it lacks falls back (store.js)
export function fontHas(text) { for (const ch of String(text).toUpperCase()) if (!G[ch]) return false; return true; }
function glyphCanvas(text, color, shadow) {
  const k = text + '|' + color + '|' + shadow; if (cache.has(k)) return cache.get(k);
  const s = text.toUpperCase(); const w = Math.max(1, s.length * 6 - 1 + (shadow ? 1 : 0)), h = 7 + (shadow ? 1 : 0);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const draw = (ox, oy, col) => {
    g.fillStyle = col; let x = 0;
    for (const ch of s) { const gl = G[ch] || G['?']; for (let r = 0; r < 7; r++) for (let b = 0; b < 5; b++) if (gl[r] & (16 >> b)) g.fillRect(ox + x + b, oy + r, 1, 1); x += 6; }
  };
  if (shadow) draw(1, 1, shadow); draw(0, 0, color);
  if (cache.size > 600) cache.clear();
  cache.set(k, c); return c;
}

// the wordmark's metal: the letters at scale sc, filled row by row from candlelight to dark bronze (cached)
const castCache = new Map();
const CAST = ['#fff1c8', '#ffd27a', '#f0c27a', '#c9924a', '#c9924a', '#8f6430', '#5a3c1c'];
function castWord(text, sc) {
  const k = text + '|' + sc; if (castCache.has(k)) return castCache.get(k);
  const src = glyphCanvas(text, '#ffffff', null); const c = document.createElement('canvas'); c.width = src.width * sc; c.height = src.height * sc;
  const g = c.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(src, 0, 0, c.width, c.height); g.globalCompositeOperation = 'source-atop'; // atop: each row's fill keeps the rows before it
  for (let r = 0; r < 7; r++) { g.fillStyle = CAST[r]; g.fillRect(0, r * sc, c.width, sc); }
  // a lit lip: the top pixel row of each glyph row is a touch brighter
  g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(0, 0, c.width, Math.max(1, sc >> 1));
  castCache.set(k, c); return c;
}
// the glint: a slanted band of light across the cast letters at k (0..1 along the word)
const glintC = document.createElement('canvas');
function glintWord(text, sc, k) {
  const base = castWord(text, sc); glintC.width = base.width; glintC.height = base.height; const g = glintC.getContext('2d');
  g.clearRect(0, 0, base.width, base.height); g.globalCompositeOperation = 'source-over';
  const bx = Math.round(-base.height + (base.width + base.height * 2) * k); g.fillStyle = 'rgba(255,248,220,0.85)';
  for (let r = 0; r < base.height; r++) g.fillRect(bx + (base.height - r), r, Math.max(2, sc * 2), 1);
  g.globalCompositeOperation = 'destination-in'; g.drawImage(base, 0, 0); g.globalCompositeOperation = 'source-over'; return glintC;
}

export class UI {
  constructor(canvas, renderer) {
    this.c = canvas; this.g = canvas.getContext('2d'); this.r = renderer; this.toasts = []; this.t = 0; this.safe = { l: 0, r: 0, b: 0 };
    this.touchScale = 1.3;        // touch buttons and the move stick, relative to the old sizes (settings: 1.15 / 1.3 / 1.5)
    this.floats = [];             // floatText(): rising texts in buffer pixels
    this.gain = null;             // healGain(): the green flash on the health bar
    this.abFx = [];               // per ability slot: ready pop and cast flash on the badges
    this.frameNo = 0; this.floatFrame = -1;
    this.resize(); renderer.onResize = () => this.resize();
  }
  resize() {
    const r = this.r; this.w = r.bw; this.h = r.bh; this.c.width = r.bw; this.c.height = r.bh;
    this.c.style.width = (r.bw * r.scale / r.dpr) + 'px'; this.c.style.height = (r.bh * r.scale / r.dpr) + 'px';
    this.g.imageSmoothingEnabled = false;
    const cs = getComputedStyle(document.documentElement);
    const px = (v) => (parseFloat(v) || 0) * r.dpr / r.scale;
    // all four insets from a hidden probe (the bottom one keeps buttons off the iPhone's home bar)
    let pb = null;
    try {
      if (!this.probe) { this.probe = document.createElement('div'); this.probe.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;pointer-events:none;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)'; document.body.appendChild(this.probe); }
      pb = getComputedStyle(this.probe);
    } catch (e) { pb = null; }
    this.safe = {
      l: Math.max(px(cs.getPropertyValue('--sal')), pb ? px(pb.paddingLeft) : 0),
      r: Math.max(px(cs.getPropertyValue('--sar')), pb ? px(pb.paddingRight) : 0),
      b: pb ? px(pb.paddingBottom) : 0,
    };
  }
  clear() { this.frameNo++; this.g.clearRect(0, 0, this.w, this.h); }

  text(str, x, y, o = {}) {
    const col = o.color || COL.text; const sc = o.scale || 1; const img = glyphCanvas(String(str), col, o.shadow === false ? null : (o.shadow || '#000000'));
    let dx = x; const w = img.width * sc;
    if (o.align === 'center') dx = x - Math.floor(w / 2); else if (o.align === 'right') dx = x - w;
    const g = this.g; const a = g.globalAlpha; if (o.alpha !== undefined) g.globalAlpha = a * o.alpha;
    g.drawImage(img, Math.round(dx), Math.round(y), w, img.height * sc); g.globalAlpha = a; return w;
  }
  measure(str, sc = 1) { return (String(str).length * 6 - 1) * sc; }
  // wrap into as few lines as wrap() would, but with their lengths evened out (no lone last word)
  wrapEven(str, maxW) { const n = this.wrap(str, maxW).length; if (n < 2) return this.wrap(str, maxW); let lo = 6, hi = maxW; while (lo < hi) { const mid = (lo + hi) >> 1; if (this.wrap(str, mid).length <= n) hi = mid; else lo = mid + 1; } return this.wrap(str, lo); }
  wrap(str, maxW) { const words = String(str).split(' '); const lines = []; let cur = ''; for (const w of words) { const t = cur ? cur + ' ' + w : w; if (this.measure(t) > maxW && cur) { lines.push(cur); cur = w; } else cur = t; } if (cur) lines.push(cur); return lines; }

  rect(x, y, w, h, c) { this.g.fillStyle = c; this.g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); }
  // a dark plate behind words over the picture: solid in the middle, stepping out to nothing at the sides
  plate(cx, y, w, h, alpha = 0.7) { const g = this.g, a0 = g.globalAlpha; if (!(alpha > 0)) return; g.globalAlpha = a0 * alpha * 0.36; for (const k of [0, 8, 16]) this.rect(cx - w / 2 - 14 + k, y + (k ? 0 : 1), w + 28 - k * 2, h - (k ? 0 : 2), '#050609'); g.globalAlpha = a0; }
  frame(x, y, w, h, fill = COL.panel, edge = '#3a3428') { this.rect(x, y, w, h, fill); this.rect(x, y, w, 1, edge); this.rect(x, y + h - 1, w, 1, edge); this.rect(x, y, 1, h, edge); this.rect(x + w - 1, y, 1, h, edge); }
  bar(x, y, w, h, k, col, back = '#1a1014', ghost = null, ghostCol = '#e8d8c0') {
    this.rect(x - 1, y - 1, w + 2, h + 2, '#000'); this.rect(x, y, w, h, back);
    if (ghost !== null && ghost > k) this.rect(x, y, Math.round(w * Math.min(1, ghost)), h, ghostCol);
    this.rect(x, y, Math.round(w * Math.max(0, Math.min(1, k))), h, col);
    this.rect(x, y, Math.round(w * Math.max(0, Math.min(1, k))), 1, 'rgba(255,255,255,0.25)');
  }
  flask(x, y, full) { const c = full ? '#c8303a' : '#2a2026'; this.rect(x + 1, y, 2, 1, '#8a7a5a'); this.rect(x + 1, y + 1, 2, 1, full ? '#e8d8c0' : '#4a4038'); this.rect(x, y + 2, 4, 4, c); this.rect(x, y + 2, 1, 1, full ? '#ff6a6a' : '#3a3036'); }
  emberIcon(x, y) { this.rect(x + 1, y, 1, 1, '#ffd070'); this.rect(x, y + 1, 3, 2, '#ff9a40'); this.rect(x + 1, y + 3, 1, 1, '#c85020'); }

  // messages: two on the screen at once, the rest wait their turn (a waiting one hurries those before it); the same words never twice
  toast(msg, o = {}) {
    const old = this.toasts.find((t) => t.msg === msg); if (old) { old.t = Math.min(old.t, 0.3); return; }
    this.toasts.push({ msg, t: 0, life: o.life || 2.8, color: o.color || COL.text, big: o.big }); if (this.toasts.length > 6) this.toasts.splice(2, 1);
  }
  outline(x, y, w, h, c) { this.rect(x, y, w, 1, c); this.rect(x, y + h - 1, w, 1, c); this.rect(x, y + 1, 1, h - 2, c); this.rect(x + w - 1, y + 1, 1, h - 2, c); }

  // A text at a point in buffer pixels (a projected head, say) that rises about 10 px and fades over a second.
  // o: scale (a crit is twice the size), drift (px sideways over its life), key + add (a number for the same foe
  // within a quarter second adds up instead of stacking a second one), pop (it starts larger and settles)
  floatText(text, sx, sy, color = COL.white, o = {}) {
    if (!isFinite(sx) || !isFinite(sy)) return;
    // quick blows on one foe run up into a single tally that jumps with each hit
    if (o.key && o.add) { const f = this.floats.find((q) => q.key === o.key && q.t < 0.4); if (f) { f.sum += o.add; f.text = String(f.sum) + (o.suffix || ''); f.t = Math.min(f.t, 0.06); f.hop = 1; f.scale = Math.max(f.scale, o.scale || 1); f.color = o.scale > 1 ? color : f.color; return; } }
    const f = { text: String(text), x: sx, y: sy, color, t: 0, life: o.life || 1.05, scale: o.scale || 1, drift: o.drift || 0, key: o.key, sum: o.add || 0, pop: o.pop || 0, hop: 0 };
    // find it a place of its own: the first free spot above (or beside) the numbers already in the air
    const box = (q, y = q.y) => { const w = this.measure(q.text, q.scale) / 2 + 2, h = 7 * q.scale + 1; const k = Math.min(1, q.t / q.life); const top = y - 9 - 10 * (1 - (1 - k) * (1 - k)) - (q.scale - 1) * 4; return [q.x - w, top, q.x + w, top + h]; };
    const y0 = f.y, x0 = f.x;
    for (const [dx, dy] of [[0, 0], [0, -9], [12, -4], [-12, -4], [0, -18], [16, -13], [-16, -13], [0, -27], [22, -22], [-22, -22], [0, -36]]) {
      f.x = x0 + dx; f.y = y0 + dy; const [l, t, r, b] = box(f);
      if (!this.floats.some((q) => { const [L, T, R, B] = box(q); return l < R && r > L && t < B && b > T; })) break;
    }
    this.floats.push(f);
    if (this.floats.length > 10) this.floats.shift(); // enough to feel a crowd being struck, few enough to see it
  }
  // drawn once per frame (hud() calls it; a screen without the HUD may call it itself)
  drawFloats(dt) {
    if (this.floatFrame === this.frameNo) return; this.floatFrame = this.frameNo;
    for (const f of this.floats) {
      f.t += dt; const k = Math.min(1, f.t / f.life); const rise = 10 * (1 - (1 - k) * (1 - k)); f.hop = Math.max(0, f.hop - dt * 7);
      const a = Math.max(0, Math.min(1, f.t * 14, (1 - k) * 3));
      const sc = (f.scale || 1) + (f.pop && f.t < 0.09 ? 1 : 0); const dx = (f.drift || 0) * k;
      if (a > 0) bold(this, f.text, f.x + dx, f.y - 9 - rise - (sc - 1) * 4 - Math.round(f.hop * 3), f.hop > 0.5 || (f.pop && f.t < 0.06) ? '#ffffff' : f.color, sc, a);
    }
    this.floats = this.floats.filter((f) => f.t < f.life);
  }
  // A heal landed: the part of the health bar it filled flashes green and "+amt" rises beside the bar.
  healGain(amt) {
    amt = Math.round(amt); if (!(amt > 0)) return;
    const g = this.gain;
    if (g && g.t < 0.5) { g.amt += amt; g.hi = null; g.t = Math.min(g.t, 0.1); g.textT = 0; }  // a second heal on top of the first adds up
    else this.gain = { amt, t: 0, textT: 0, life: 1.3, lo: null, hi: null };
  }

  // ---------------------------------------------------------------- HUD
  // ready pop and cast flash per ability slot, from how the cooldowns move between frames
  abilityFx(hero, dt) {
    const abs = hero.stats.abilities || []; const out = [];
    for (let i = 0; i < abs.length; i++) {
      const id = abs[i] && abs[i].id; const cd = Math.max(0, (hero.cds && hero.cds[i]) || 0); const cdm = (hero.cdMax && hero.cdMax[i]) || 1;
      let s = this.abFx[i];
      if (!s || s.id !== id || s.hero !== hero.id) s = this.abFx[i] = { id, hero: hero.id, cd, pop: 0, flash: 0 };
      if (cd <= 0 && s.cd > 0) s.pop = 1;
      if (cd > s.cd + 0.05) { s.flash = 1; s.pop = 0; }
      s.cd = cd; s.pop = Math.max(0, s.pop - dt * 2.6); s.flash = Math.max(0, s.flash - dt * 4);
      out.push({ id, icon: abilityIcon(ABILITIES[id]), frac: Math.min(1, cd / cdm), pop: s.pop, flash: s.flash, dash: !!(hero.dashAbility && hero.dashAbility.id === id) });
    }
    // a movement skill fires from the DASH (hero.dashAbility, set by the sim); one not among the slotted
    // skills gets its own badge
    const D = hero.dashAbility;
    if (D && D.id && !out.some((o) => o.id === D.id)) {
      let s = this.abFx.dash; const cd = Math.max(0, D.ready ? 0 : (D.cd || 0));
      if (!s || s.id !== D.id || s.hero !== hero.id) s = this.abFx.dash = { id: D.id, hero: hero.id, cd, pop: 0, flash: 0 };
      if (cd <= 0 && s.cd > 0) s.pop = 1; if (cd > s.cd + 0.05) { s.flash = 1; s.pop = 0; }
      s.cd = cd; s.pop = Math.max(0, s.pop - dt * 2.6); s.flash = Math.max(0, s.flash - dt * 4);
      out.push({ id: D.id, icon: abilityIcon(ABILITIES[D.id] || D), frac: Math.min(1, cd / (D.cdMax || 1)), pop: s.pop, flash: s.flash, dash: true });
    }
    return out;
  }

  hud(G, dt) {
    this.t += dt; const w = this.w, h = this.h; const L = 6 + this.safe.l, R = w - 6 - this.safe.r;
    const hero = G.world && G.world.hero; if (!hero) return;
    // the warden's plate, top left: the medallion with the level under it, then health, the ultimate and the tonics
    const X = L + 28, k = hero.hp / hero.maxHp, low = k < 0.3; const hpW = Math.round(Math.max(56, Math.min(w * 0.3, 74 + (hero.maxHp - 100) * 0.16)));
    G.hpGhost = G.hpGhost === undefined ? hero.hp : Math.max(hero.hp, G.hpGhost - dt * 30);
    if (this._hp !== undefined && hero.hp < this._hp - 0.5) this._hurt = 1; this._hp = hero.hp; this._hurt = Math.max(0, (this._hurt || 0) - dt * 2.6);
    const m = G.world.meter / 100; const full = m >= 1;
    this.rect(L - 2, 2, 30 + hpW + 2, 27, 'rgba(6,7,10,0.5)'); this.rect(L + hpW + 30, 3, 1, 25, 'rgba(6,7,10,0.3)');
    medallion(this, hero.heroId, L, 4, { hurt: Math.max(this._hurt, low ? 0.25 + 0.2 * Math.sin(this.t * 9) : 0), full });
    gauge(this, X, 6, hpW, 7, k, low && Math.floor(this.t * 4) % 2 ? '#ff4a44' : '#c8242a', { ghost: G.hpGhost / hero.maxHp, metal: hero.aegis > 0 ? '#ffe8a8' : undefined });
    this.drawGain(hero, X, 6, hpW, 7, X + hpW + 5, dt);
    mini(this, Math.max(0, Math.ceil(hero.hp)) + '/' + Math.round(hero.maxHp), X + 3, 7, '#fff4e4');
    // DAWN's shield of light (B: hero.aegis / aegisMax): a pale bar riding on top of the health bar
    if (hero.aegis > 0) { const ak = Math.min(1, hero.aegis / Math.max(1, hero.aegisMax || hero.maxHp)); this.rect(X, 4, Math.round(hpW * ak), 2, Math.floor(this.t * 3) % 2 ? '#fff4d0' : '#ffe8a8'); }
    // the ultimate, in five segments; the whole gauge burns when it is full
    gauge(this, X, 18, Math.round(hpW * 0.62), 3, m, full ? (Math.floor(this.t * 6) % 2 ? '#fff0d8' : '#ff5a4a') : '#8c4ad0', { ticks: [0.2, 0.4, 0.6, 0.8] });
    // the tonics: flasks at the end of the ultimate's gauge
    for (let i = 0; i < hero.stats.maxTonics; i++) this.flask(X + Math.round(hpW * 0.62) + 5 + i * 6, 16, i < hero.tonics);
    // level and experience: the tag under the medallion
    if (G.level) { gauge(this, X, 25, Math.round(hpW * 0.62), 1, G.xpFrac || 0, '#d8b860', { metal: PALB }); const lv = 'LV' + G.level; const tw = miniW(lv) + 4; const up = G.points && Math.floor(this.t * 3) % 2; this.rect(L + 12 - Math.ceil(tw / 2), 25, tw, 7, '#050608'); mini(this, lv, L + 12, 26, up ? '#ffffff' : COL.gold, { align: 'center', edge: null }); if (G.points) mini(this, '+', X + Math.round(hpW * 0.62) + 5, 24, up ? '#ffffff' : COL.gold); }
    // the boons of the run as Resonance pips (js/ui/hud.js), small, under the gauges
    if (G.run && G.run.boons && G.run.boons.length) { try { drawBoonStrip(this, G.run, L - 1, 34, { t: this.t, alpha: 0.9, fresh: G.freshBoon }); } catch (e) { /* the HUD never breaks on a boon it does not know */ } }
    // embers
    { const ew = this.measure(Math.round(G.embersShown ?? 0)); this.rect(R - ew - 13, 3, ew + 16, 11, 'rgba(6,7,10,0.5)'); this.emberIcon(R - 3 - ew - 5, 6); }
    this.text(String(Math.round(G.embersShown ?? 0)), R, 5, { align: 'right', color: COL.gold });
    // abilities: the two equipped skills fire from the attack when ready, so they show as badges without keys
    const abl = hero.stats.abilities ? this.abilityFx(hero, dt) : [];
    if (full && !this.ultFull) this.ultPop = 1; this.ultFull = full; this.ultPop = Math.max(0, (this.ultPop || 0) - dt * 2.6);
    const touchL = this.touchMode ? this.touchLayout(G) : null;
    if (touchL) {
      // touch: stacked under the pause button, clear of the thumb buttons (the ULT has its own button);
      // on a short buffer a row under the pause button, or at the shortest a row beside it
      // (a movement skill lives on the DASH button itself, so it has no slot here)
      const on = abl.filter((a) => !a.dash); const p = touchL.find((b) => b.id === 'pause'); const S = SLOT, n = on.length;
      const top = Math.min(...touchL.filter((b) => b.id !== 'pause').map((b) => b.y - b.r)); // USE counted even when hidden: slots never jump
      const col = p.y + p.r + 6 + n * (S + 4) + 2 <= top, under = !col && p.y + p.r + 5 + S + 3 <= top;
      let bx = col ? p.x + p.r - S : under ? p.x + p.r - n * (S + 4) + 4 : p.x - p.r - 5 - n * (S + 4) + 4;
      let by = col ? p.y + p.r + 6 : under ? p.y + p.r + 5 : Math.round(p.y - S / 2); this.badgeX = n ? bx : undefined;
      for (const a of on) { slot(this, bx, by, a.icon, { ...a, t: this.t, accent: '#e8b860' }); if (col) by += S + 4; else bx += S + 4; }
    } else if (hero.stats.abilities) {
      // keyboard and pad: bottom right, the two skills, the ultimate (Q) and the dash charges
      const S = SLOT, by = h - S - 11; let bx = R - (S + 5) * (abl.length + 1) + 5;
      // a movement skill shows the dash key (it fires from the dash, not from the attack)
      for (const a of abl) { slot(this, bx, by, a.icon, { ...a, t: this.t, key: a.dash ? (G.padMode ? 'A' : 'SPC') : null, accent: a.dash ? COL.ice : '#e8b860' }); bx += S + 5; }
      slot(this, bx, by, 'hud:crown', { frac: full ? 0 : 1 - m, t: this.t, key: G.padMode ? 'RB' : 'Q', accent: '#ff6050', pop: this.ultPop });
      for (let i = 0; i < hero.stats.dashCharges; i++) { this.rect(bx + i * 5 - 1, by - 6, 6, 4, '#050608'); this.rect(bx + i * 5, by - 5, 4, 2, i < hero.dashCharges ? COL.ice : '#2a3038'); }
    }
    // boss bar
    const boss = G.boss && !G.boss.dead ? G.boss : null;
    if (boss) {
      let bw = Math.round(w * 0.5), bx = Math.round((w - bw) / 2); const by = h - 12;
      if (touchL) {
        // on touch the bar stops short of the buttons that reach down to it
        const low = touchL.filter((b) => !b.hidden && b.y + b.r >= by - 10); const lim = low.length ? Math.min(...low.map((b) => b.x - b.r)) - 5 : w;
        if (bx + bw > lim) { const cw = Math.round(2 * (lim - w / 2)); if (cw >= w * 0.34) { bw = cw; bx = Math.round((w - bw) / 2); } else { bw = Math.round(Math.min(w * 0.5, lim - L)); bx = Math.round(lim - bw); } }
      }
      G.bossGhost = G.bossGhost === undefined ? boss.hp : Math.max(boss.hp, G.bossGhost - dt * 120);
      const IL = G.world && G.world.interlude && G.world.interlude.boss === boss ? G.world.interlude : null;
      if (IL && IL.phase === 'away') this.ilBar(IL, boss, bx, by, bw); // interlude.js: the objective in place of the bar
      else {
        // the plate: name, then the title if there is room; the bar pours in when the fight begins, its stages marked
        if (this._boss !== boss) { this._boss = boss; this._bossIn = 0; } this._bossIn = Math.min(1, this._bossIn + dt * 1.4); const pour = 1 - Math.pow(1 - this._bossIn, 3);
        const nm = String(boss.def.name).toUpperCase(), nw = this.measure(nm); const ti = boss.def.title ? String(boss.def.title).toUpperCase() : ''; const room = ti && nw + 10 + miniW(ti) <= bw; const mid = bx + Math.round(bw / 2); const tw = room ? nw + 8 + miniW(ti) : nw;
        this.rect(bx - 3, by - 14, bw + 6, 21, 'rgba(6,7,10,0.62)');
        this.text(nm, mid - Math.round(tw / 2), by - 13, { color: '#ffe9c8' }); if (room) mini(this, ti, mid - Math.round(tw / 2) + nw + 8, by - 11, '#e2c48e');
        if (boss.hp < (this._bossHp ?? boss.hp) - 0.5) this._bossHit = 1; this._bossHp = boss.hp; this._bossHit = Math.max(0, (this._bossHit || 0) - dt * 8);
        gauge(this, bx, by, bw, 5, boss.hp / boss.maxHp * pour, this._bossHit > 0.5 ? '#e8484a' : '#b01e28', { ghost: G.bossGhost / boss.maxHp * pour, ticks: G.bossPhases || [], diamonds: true });
      }
    }
    if (G.world && G.world.interlude) this.ilBanner(G.world.interlude, w, dt);
    this.drawFall(dt);
    // toasts (top centre); on touch they wrap short of the pause button and the badges under it
    let ty = this.toastY || 26, tw = w - 12; // below the training panel while it is up (game.js sets toastY)
    if (G.world && G.world.interlude && this.ilUp(G.world.interlude)) ty += 36; // under an interlude's banner
    if (touchL) { const p = touchL.find((b) => b.id === 'pause'); tw = Math.max(120, Math.min(tw, 2 * (Math.min(p.x - p.r, this.badgeX ?? p.x) - 5 - w / 2))); }
    const hurry = this.toasts.length > 2 ? 1.6 : 1;
    for (const t of G.noToasts || G.holdToasts ? [] : this.toasts.slice(0, 2)) {
      t.t += dt * hurry; const a = Math.min(1, t.t * 4, (t.life - t.t) * 2);
      if (a > 0) {
        const sc = t.big && this.measure(t.msg, 2) <= tw ? 2 : 1;
        // a dark strip behind the words: they have to read on white marble too
        const ls = this.wrap(t.msg, tw / sc), lw = Math.max(...ls.map((l) => this.measure(l, sc))), lh = ls.length * (sc === 2 ? 18 : 9); const a0 = this.g.globalAlpha; this.g.globalAlpha = a0 * a * 0.5; this.rect(w / 2 - lw / 2 - 4, ty - 2, lw + 9, lh + 1, '#06070a'); this.rect(w / 2 - lw / 2 - 7, ty, lw + 15, lh - 3, '#06070a'); this.g.globalAlpha = a0;
        for (const line of ls) { this.text(line, w / 2, ty, { align: 'center', color: t.color, alpha: a, scale: sc }); ty += sc === 2 ? 18 : 9; }
        ty += 1;
      }
    }
    this.toasts = this.toasts.filter((t) => t.t < t.life);
    if (G.prompt) { const key = this.touchMode ? '' : (G.padMode ? '[BACK] ' : '[E] '); this.text(key + G.prompt, w / 2, h - (boss ? 32 : 22), { align: 'center', color: COL.gold, alpha: 0.75 + Math.sin(this.t * 5) * 0.25 }); }
    this.drawFloats(dt);
  }

  // A boss is down: its name struck in bell metal across a dark band that opens from the middle, a glint running over it.
  bossFalls(name) { this.fall = { name: String(name).toUpperCase(), t: 0, life: 4 }; }
  drawFall(dt) {
    const F = this.fall; if (!F) return 0; F.t += dt; if (F.t >= F.life) { this.fall = null; return 0; }
    const w = this.w, y = Math.round(this.h * 0.68), sc = this.measure(F.name, 2) <= w - 40 ? 2 : 1, h = sc * 7 + 21; const open = 1 - Math.pow(1 - Math.min(1, F.t / 0.35), 3), out = Math.min(1, (F.life - F.t) / 0.6); const g = this.g, a0 = g.globalAlpha;
    const hw = Math.round(w / 2 * open); g.globalAlpha = a0 * 0.78 * out; this.rect(w / 2 - hw, y, hw * 2, h, '#050507');
    g.globalAlpha = a0 * out; const lw = Math.round(Math.min(w * 0.42, this.measure(F.name, sc) * 0.5 + 34) * open); for (const ly of [y + 1, y + h - 2]) { this.rect(w / 2 - lw, ly, lw * 2, 1, '#8f6430'); this.rect(w / 2 - lw * 0.55, ly, lw * 1.1, 1, '#f0c27a'); this.rect(w / 2 - 1, ly - 1, 3, 3, '#f0c27a'); }
    g.globalAlpha = a0 * out * Math.min(1, Math.max(0, (F.t - 0.15) * 4)); const c = castWord(F.name, sc); const x = Math.round(w / 2 - c.width / 2), ny = y + 5; g.drawImage(c, x, ny);
    const k = (F.t - 0.7) / 0.7; if (k > 0 && k < 1) g.drawImage(glintWord(F.name, sc, k), x, ny);
    mini(this, 'HAS FALLEN', w / 2, y + h - 10, '#c8b088', { align: 'center' }); // PROPOSAL
    g.globalAlpha = a0; return y + h;
  }

  // Interludes (game/interlude.js): while the boss is away its bar shows the objective, in gold, with the
  // time left as a thin line under it; a banner names the job at the top of the screen while it is new, then goes
  // (the bar goes on saying it: never the same words twice at once).
  ilBar(IL, boss, bx, by, bw) {
    const [n, of] = IL.progress || [0, 1]; const k = of ? n / of : 0;
    const label = IL.kind === 'gauntlet' ? IL.banner + '  ' + Math.max(0, Math.ceil(IL.dur - IL.t)) + 'S' : IL.banner + '  ' + n + '/' + of;
    const gone = boss.def.name + ' IS GONE', lw = this.measure(label), both = this.measure(gone) + lw + 8 <= bw; // no room on a narrow bar: the objective alone, ending where the bar ends (clear of the buttons)
    const pw = both ? bw : Math.max(bw, lw); this.plate(bx + bw - pw / 2, by - 13, pw + 14, 22, 0.7); if (both) this.text(gone, bx, by - 9, { color: COL.dim });
    this.bar(bx, by, bw, 3, IL.kind === 'gauntlet' ? IL.t / IL.dur : k, '#e8b860', '#18120a');
    this.rect(bx, by + 4, Math.round(bw * Math.max(0, 1 - IL.t / IL.dur)), 1, '#8a7a5a');
    if (IL.kind !== 'gauntlet') for (let i = 1; i < of && of <= 12; i++) this.rect(bx + Math.round(bw * i / of), by - 1, 1, 5, '#0a0806');
    this.text(label, bx + bw, by - 9, { align: 'right', color: COL.gold });
  }
  ilUp(IL) { return IL.phase === 'return' || (IL.phase !== 'done' && (IL !== this._ilLast || this._ilT < 3)); }
  ilBanner(IL, w, dt) {
    if (IL !== this._ilLast) { this._ilLast = IL; this._ilT = 0; } this._ilT += dt;
    if (IL.phase === 'done') return;
    const [n, of] = IL.progress || [0, 1]; const t = this._ilT; const y = (this.toastY || 26) + 6;
    if (!this.ilUp(IL)) return;
    const big = this.measure(IL.banner, 2) <= w - 24; const a = Math.min(1, t * 5, IL.phase === 'return' ? 1 : (3 - t) * 2.5);
    const txt = IL.phase === 'return' ? 'IT RETURNS' : IL.banner;
    const sub = IL.phase !== 'away' ? '' : (IL.kind === 'gauntlet' ? Math.max(0, Math.ceil(IL.dur - IL.t)) + 'S' : n + ' / ' + of);
    const col = IL.phase === 'return' ? COL.red : COL.gold;
    this.plate(w / 2, y - 5, this.measure(txt, big ? 2 : 1) + 30, big && sub ? 34 : big ? 24 : 17, a * 0.75);
    if (big) this.text(txt, w / 2, y, { align: 'center', color: col, alpha: a, scale: 2 }); else this.text(txt, w / 2, y, { align: 'center', color: col, alpha: a });
    if (big && sub) this.text(sub, w / 2, y + 17, { align: 'center', color: COL.white, alpha: a });
  }

  // the green part of the health bar a heal just filled, blinking then fading, and "+amt" rising at tx
  drawGain(hero, x, y, w, h, tx, dt) {
    const gn = this.gain; if (!gn) return;
    gn.t += dt; gn.textT += dt;
    if (gn.hi === null) { gn.hi = hero.hp; if (gn.lo === null) gn.lo = Math.max(0, hero.hp - gn.amt); }
    if (gn.t >= gn.life && gn.textT >= 1.1) { this.gain = null; return; }
    const g = this.g, a0 = g.globalAlpha; const k = Math.min(1, gn.t / gn.life);
    const x0 = x + Math.round(w * Math.min(1, gn.lo / hero.maxHp)), x1 = x + Math.round(w * Math.min(1, Math.min(gn.hi, hero.hp) / hero.maxHp));
    if (x1 > x0 && k < 1) {
      const blink = gn.t < 0.36 && Math.floor(gn.t / 0.09) % 2 === 0;
      g.globalAlpha = a0 * Math.pow(1 - k, 0.6); this.rect(x0, y, x1 - x0, h, blink ? '#c4ffcc' : '#7dff9a'); this.rect(x0, y, x1 - x0, 1, '#d8ffd8');
      g.globalAlpha = a0 * 0.5 * (1 - k); this.rect(x0, y - 2, x1 - x0, 1, '#7dff9a'); this.rect(x0, y + h + 1, x1 - x0, 1, '#7dff9a');
      g.globalAlpha = a0;
    }
    if (gn.textT < 1.1) {
      const tk = gn.textT / 1.1; const ty = y + 3 - Math.round(7 * (1 - (1 - tk) * (1 - tk)));
      this.text('+' + gn.amt, tx, Math.max(0, ty), { color: '#7dff9a', alpha: Math.max(0, Math.min(1, gn.textT * 8, (1 - tk) * 3)), shadow: '#06140a' });
    }
  }

  // ---------------------------------------------------------------- touch buttons
  // Right thumb: ATK, the biggest, in the corner; DASH and ULT on an arc around it (left, up-left); the
  // tonic a little further out in the notch between them; USE above ATK by a chest (lamps light themselves);
  // pause top right.
  // Sizes are today's times ui.touchScale; margins keep clear of the safe-area insets (notch, home bar).
  // effective button scale: ui.touchScale, eased down only on a buffer shorter than 180 px (the dynamic
  // resolution's bigger pixels), where the buttons still come out at least as big on the glass
  touchK() { return (this.touchScale || 1.3) * Math.min(1, this.h / 180); }
  touchLayout(G) {
    const s = this.touchK(), w = this.w, h = this.h;
    const hero = G && G.world && G.world.hero; const full = !!(G && G.world && G.world.meter >= 100);
    const rad = (v) => Math.max(6, Math.round(v * s));
    const ra = rad(16), rd = rad(11), ru = rad(9), rt = rad(8), rs = rad(9), rp = rad(7);
    const gap = Math.max(3, Math.round(3 * s)); const m = Math.round(4 + 3 * s);
    const rx = w - Math.max(m, this.safe.r + 3), by = h - Math.max(m, (this.safe.b || 0) + 2);
    const ax = rx - ra, ay = by - ra;
    const at = (deg, d) => { const a = deg * Math.PI / 180; return { x: ax - Math.cos(a) * d, y: ay - Math.sin(a) * d }; };
    // the nearest spot along the given bearings that clears the buttons already placed
    const place = (degs, r, others) => {
      let best = null;
      for (const deg of degs) for (let d = ra + r + gap; d < ra * 6; d += 0.5) {
        const p = at(deg, d);
        if (others.every((o) => Math.hypot(p.x - o.x, p.y - o.y) >= o.r + r + gap)) { if (!best || d < best.d) best = { ...p, d }; break; }
      }
      return { x: Math.round(best.x), y: Math.round(best.y), r };
    };
    const atk = { x: Math.round(ax), y: Math.round(ay), r: ra };
    const dsh = place([6], rd, [atk]); const ult = place([56], ru, [atk]);
    const ton = place([24, 28, 32, 36, 40, 44], rt, [atk, dsh, ult]);
    const use = place([102], rs, [atk, ult]);
    const px = w - Math.max(5, this.safe.r + 2) - rp, py = 21 + rp;
    const cd = (i) => (hero && hero.cds ? Math.max(0, hero.cds[i] || 0) / ((hero.cdMax && hero.cdMax[i]) || 1) : 0);
    const nab = hero && hero.stats.abilities ? hero.stats.abilities.length : 0;
    return [
      { id: 'atk', ...atk, label: 'ATK', icon: weaponIcon(hero && hero.heroId), big: true, pips: Array.from({ length: Math.min(2, nab) }, (_, i) => cd(i)) },
      // a movement skill rides on the DASH: its label, its cooldown filling the button, bright when ready
      (() => { const D = hero && hero.dashAbility; if (!D || !D.id) return { id: 'dsh', ...dsh, label: 'DASH', icon: 'hud:dash', col: COL.ice, count: hero ? hero.dashCharges : 0, of: hero ? hero.stats.dashCharges : 0 };
        return { id: 'dsh', ...dsh, label: 'DASH', icon: abilityIcon(ABILITIES[D.id] || D), col: COL.ice, count: hero.dashCharges, of: hero.stats.dashCharges, cd: D.ready ? 0 : Math.min(1, Math.max(0, (D.cd || 0) / (D.cdMax || 1))), ready: !!D.ready }; })(),
      { id: 'ult', ...ult, label: 'ULT', icon: 'hud:crown', col: full ? '#ffd0a0' : '#b088e0', gauge: G && G.world ? G.world.meter / 100 : 0, gaugeCol: '#a060f0', glow: full },
      { id: 'heal', ...ton, label: 'TON', icon: 'hud:flask', col: '#e05060', badge: hero ? hero.tonics : 0, dim: !hero || hero.tonics <= 0 },
      { id: 'use', ...use, label: 'USE', icon: 'hud:hand', col: COL.gold, hidden: !(G && G.prompt) },
      { id: 'pause', x: px, y: py, r: rp, label: 'II' },
    ];
  }
  drawTouch(G, input) {
    const L = this.touchLayout(G); input.layout = L; input.touchScale = this.touchK();
    const g = this.g, a0 = g.globalAlpha;
    // the buttons step back while a boss's fall has the screen (they still work)
    const F = this.fall; this.touchA = Math.max(0.12, Math.min(1, (this.touchA ?? 1) + (F && F.t < F.life - 0.8 ? -0.09 : 0.09))); g.globalAlpha = a0 * this.touchA;
    for (const b of L) {
      if (b.hidden) continue;
      const down = input.btnDown.has(b.id);
      thumb(this, { ...b, tag: b.id === 'pause' ? null : b.label }, down, this.t);
      if (b.id === 'pause') { this.rect(b.x - 3, b.y - 3, 2, 7, COL.text); this.rect(b.x + 1, b.y - 3, 2, 7, COL.text); }
    }
    g.globalAlpha = a0;
    // the floating move stick: base and knob grow with the buttons
    const ts = input.touchScale, sr = Math.round(22 * ts), kr = Math.round(8 * ts);
    const s = input.stick;
    if (s) { g.globalAlpha = 0.35; this.ring(s.ox, s.oy, sr, '#8a8070'); g.globalAlpha = 0.6; this.circle(s.x, s.y, kr, '#2a2428'); this.ring(s.x, s.y, kr, '#c8b890'); g.globalAlpha = 1; }
    else { g.globalAlpha = 0.3; this.ring(12 + sr + this.safe.l, this.h - Math.max(12, (this.safe.b || 0) + 4) - sr, sr + 1, '#0a0b0e'); g.globalAlpha = 0.22; this.ring(12 + sr + this.safe.l, this.h - Math.max(12, (this.safe.b || 0) + 4) - sr, sr, '#a89a84'); g.globalAlpha = 1; }
  }
  circle(cx, cy, r, col) { const g = this.g; g.fillStyle = col; for (let y = -r; y <= r; y++) { const hw = Math.floor(Math.sqrt(r * r - y * y)); g.fillRect(Math.round(cx - hw), Math.round(cy + y), hw * 2 + 1, 1); } }
  ring(cx, cy, r, col) { const g = this.g; g.fillStyle = col; let x = r, y = 0, err = 1 - r; while (x >= y) { for (const [a, b] of [[x, y], [y, x], [-y, x], [-x, y], [-x, -y], [-y, -x], [y, -x], [x, -y]]) g.fillRect(Math.round(cx + a), Math.round(cy + b), 1, 1); y++; if (err < 0) err += 2 * y + 1; else { x--; err += 2 * (y - x) + 1; } } }

  // ---------------------------------------------------------------- menus and cards
  // items: [{label, disabled}] — returns layout rects for tapping
  menu(items, sel, x, y, o = {}) {
    const rects = []; const lh = o.lh || 12;
    items.forEach((it, i) => {
      const yy = y + i * lh; const on = i === sel;
      const col = it.disabled ? '#5a564e' : (on ? COL.white : COL.dim);
      const wtxt = this.text(it.label, x, yy, { color: col, align: o.align, scale: o.scale || 1 });
      if (on) { const lx = o.align === 'center' ? x - wtxt / 2 - 9 : x - 9; this.text('>', lx + Math.round(Math.sin(this.t * 6)), yy, { color: COL.red }); }
      const rx = o.align === 'center' ? x - wtxt / 2 - 12 : x - 12;
      rects.push({ x: rx, y: yy - 3, w: wtxt + 24, h: lh, i });
      if (it.note) this.text(it.note, (o.align === 'center' ? x + wtxt / 2 : x + wtxt) + 8, yy, { color: it.noteColor || COL.gold });
    });
    return rects;
  }

  // A framed button, big enough for a thumb (callers give it at least 18 buffer px of height: on a phone
  // that is about 40 points). o: on (an open section: a gold bar on the left), sel (keyboard focus: a gold
  // edge), disabled, sub (a dim second line), align ('center' or 'left'), color, fill, edge, note (a short
  // text on the right), noteColor. Returns its rect for tapping.
  button(x, y, w, h, label, o = {}) {
    x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h);
    const on = !!o.on, sel = !!o.sel, dis = !!o.disabled;
    // cast and candle (kit.js PAL): a dark plate in a bronze rim with cast bosses at the corners; the chosen one
    // warms to candlelight, with a lit top edge and a bronze tongue on its left
    this.rect(x, y, w, h, o.fill || (on ? '#30231a' : (sel ? '#2a1d12' : 'rgba(14,12,11,0.9)')));
    this.outline(x, y, w, h, o.edge || (sel ? '#ffd27a' : (on ? '#8f6430' : '#40362a')));
    if (sel && !o.edge) { this.rect(x + 1, y + 1, w - 2, 1, '#5a3c1c'); this.rect(x + 1, y + h - 2, w - 2, 1, '#1a120a'); this.rect(x - 1, y + 2, 1, h - 4, 'rgba(255,210,122,0.35)'); this.rect(x + w, y + 2, 1, h - 4, 'rgba(255,210,122,0.35)'); }
    if (!o.edge && w > 24 && h > 10) for (const [bx, by] of [[x, y], [x + w - 1, y], [x, y + h - 1], [x + w - 1, y + h - 1]]) { this.rect(bx, by, 1, 1, sel ? '#f0c27a' : '#8f6430'); }
    if (on) { this.rect(x + 1, y + 1, 2, h - 2, COL.gold); this.rect(x + 3, y + 1, w - 4, 1, '#4a3a26'); }
    if (sel && !on) this.rect(x + 1, y + 2, 1, h - 4, '#c9924a');
    const col = o.color || (dis ? '#5e5a52' : (on || sel ? COL.white : COL.text));
    const left = o.align === 'left'; const tx = left ? x + 8 : x + Math.round(w / 2);
    const ty = o.sub ? y + Math.round((h - 16) / 2) : y + Math.round((h - 7) / 2);
    this.text(label, tx, ty, { align: left ? undefined : 'center', color: col, shadow: false });
    if (o.sub) this.text(o.sub, tx, ty + 9, { align: left ? undefined : 'center', color: dis ? '#4e4a44' : '#857d6e', shadow: false });
    if (o.note) this.text(o.note, x + w - 7, y + Math.round((h - 7) / 2), { align: 'right', color: o.noteColor || COL.gold, shadow: false });
    return { x, y, w, h };
  }
  // A column of buttons (the title, pause and settings menus): items [{label, note, disabled, sub}].
  // Returns the rects ({x, y, w, h, i}) for menuInput's taps.
  buttons(items, sel, x, y, w, h, gap = 4, o = {}) {
    return items.map((it, i) => ({ ...this.button(x, y + i * (h + gap), w, h, it.label, { sel: i === sel, disabled: it.disabled, note: it.note, noteColor: it.noteColor, sub: it.sub, align: o.align }), i }));
  }
  // a dim veil over the scene, for screens that sit on top of it
  veil(a = 0.55) { this.rect(0, 0, this.w, this.h, `rgba(4,5,8,${a})`); }

  letterbox(k) { const bh = Math.round(this.h * 0.12 * k); if (bh <= 0) return; this.rect(0, 0, this.w, bh, '#000'); this.rect(0, this.h - bh, this.w, bh, '#000'); }

  // The wordmark, cast in bell bronze (1.2): letters poured from candlelight at the top to dark bronze at the
  // foot, a black rim and a soot drop shadow, a glint that runs along them now and then, and the cracked bell
  // under them swinging on its rope (it swings harder for a moment when the menu moves: logoKick()).
  logo(cx, cy, alpha = 1, sc = 3) {
    const g = this.g; const a0 = g.globalAlpha; g.globalAlpha = alpha; const u = Math.max(1, Math.round(sc / 3)); // u: the size of one pixel of the bell
    const T = (typeof performance !== 'undefined' ? performance.now() : 0) / 1000;
    const c = castWord('BELLMOURN', sc); const x = Math.round(cx - c.width / 2), y0 = Math.round(cy);
    const rim = glyphCanvas('BELLMOURN', '#000000', null); const rw = rim.width * sc, rh = rim.height * sc;
    g.globalAlpha = alpha * 0.55; g.drawImage(glyphCanvas('BELLMOURN', '#1a0608', null), x + 2 * u, y0 + 2 * u, rw, rh); g.globalAlpha = alpha;
    for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) g.drawImage(rim, x + dx, y0 + dy, rw, rh);
    g.drawImage(c, x, y0);
    const gk = (T * 0.22) % 1; if (gk < 0.35) g.drawImage(glintWord('BELLMOURN', sc, gk / 0.35), x, y0);
    // a cracked bell between two lines, swinging
    const y = cy + sc * 9; const L = Math.round(sc * 18.7); this.rect(cx - L - 4 * u, y, L, u, '#6a1418'); this.rect(cx + 4 * u, y, L, u, '#6a1418');
    this.rect(cx - L - 4 * u, y + u, Math.round(L * 0.5), u, '#2a0a0c'); this.rect(cx + 4 * u + Math.round(L * 0.5), y + u, Math.round(L * 0.5), u, '#2a0a0c');
    this.logoSwing = (this.logoSwing || 0) * 0.97; const sw = Math.sin(T * 2.1) * (0.35 + this.logoSwing);
    const bell = ['..###..', '.#####.', '.#####.', '.#####.', '#######', '...#...'];
    bell.forEach((row, r) => { const off = Math.round(sw * r * 0.45) * u; [...row].forEach((ch, k) => { if (ch === '#') this.rect(cx + (k - 3) * u + off, y + (r - 3) * u, u, u, r === 4 ? '#c8242a' : (k < 3 && r < 4 ? '#f0c27a' : '#c9924a')); }); });
    g.globalAlpha = a0;
  }
  logoKick() { this.logoSwing = Math.min(1.4, (this.logoSwing || 0) + 0.6); }
}
