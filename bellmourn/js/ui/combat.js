// The fight's own instruments, cast like the rest of the menus (kit.js): the warden's medallion, framed gauges,
// iron ability slots, the round thumb buttons and the boss's name plate. engine/ui.js lays them out; every icon and
// number here is drawn in code. Nothing in this file knows the rules of the game.
import { PAL, mix, into, alpha } from './kit.js';
import { icon, iconSize, register } from './icons.js';
import { portrait, heroColour } from './portraits.js';
import { HEROES } from '../game/heroes.js';

// ------------------------------------------------------------------ the small type: 3x5, for numbers inside gauges and button labels
const ROWS = {
  0: '111101101101111', 1: '010110010010111', 2: '111001111100111', 3: '111001011001111', 4: '101101111001001', 5: '111100111001111', 6: '111100111101111', 7: '111001010010010', 8: '111101111101111', 9: '111101111001111',
  A: '010101111101101', B: '110101110101110', C: '011100100100011', D: '110101101101110', E: '111100110100111', F: '111100110100100', G: '011100101101011', H: '101101111101101', I: '111010010010111', J: '001001001101010',
  K: '101101110101101', L: '100100100100111', M: '101111111101101', N: '110101101101101', O: '010101101101010', P: '110101110100100', Q: '010101101110011', R: '110101110101101', S: '011100010001110', T: '111010010010010',
  U: '101101101101111', V: '101101101101010', W: '101101111111101', X: '101101010101101', Y: '101101010010010', Z: '111001010100111', '/': '001001010100100', '%': '101001010100101', '+': '000010111010000', '-': '000000111000000', '.': '000000000000010', ' ': '000000000000000', '!': '010010010000010',
};
const miniCache = new Map();
export const miniW = (s) => String(s).length * 4 - 1;
export function mini(ui, s, x, y, col = '#ffffff', o = {}) {
  s = String(s).toUpperCase(); const edge = o.edge === undefined ? '#07080b' : o.edge; const k = s + '|' + col + '|' + edge; let c = miniCache.get(k);
  if (!c) {
    const [cv, g] = canvasOf(miniW(s) + 2, 7);
    const put = (ox, oy, f) => { g.fillStyle = f; [...s].forEach((ch, i) => { const b = ROWS[ch] || ROWS['-']; for (let j = 0; j < 15; j++) if (b[j] === '1') g.fillRect(1 + ox + i * 4 + (j % 3), 1 + oy + ((j / 3) | 0), 1, 1); }); };
    if (edge) for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) put(a, b, edge);
    put(0, 0, col); c = cv; if (miniCache.size > 400) miniCache.clear(); miniCache.set(k, c);
  }
  const w = c.width - 2; const dx = o.align === 'center' ? x - Math.floor(w / 2) : o.align === 'right' ? x - w : x;
  ui.g.drawImage(c, Math.round(dx) - 1, Math.round(y) - 1); return w;
}
function canvasOf(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, w); c.height = Math.max(1, h); const g = c.getContext('2d'); g.imageSmoothingEnabled = false; return [c, g]; }

// ------------------------------------------------------------------ icons: one per ability (by what it does) and per weapon type, 9x9
register({
  'ab:wave': ['....##...', '..##++#..', '.#+..+#..', '#+....+#.', '#.....+#.', '......+#.', '.....+#..', '...++#...', '.###.....'],
  'ab:rush': ['.......##', '......#+#', '--...#+#.', '....#+#..', '---#+#...', '..#+#....', '-.##.....', '.##......', '#........'],
  'ab:whirl': ['..####...', '.#++++#..', '#+....+#.', '#+.##.+#.', '#+.#+.#+.', '.#..###+.', '..#...+..', '...++++..', '.........'],
  'ab:volley': ['#...#...#', '#...#...#', '.#..#..#.', '.#..#..#.', '..#.#.#..', '..#.#.#..', '...###...', '....#....', '....+....'],
  'ab:smoke': ['.....++..', '....+....', '..####...', '.#++++#..', '#++o+++#.', '#++++++#.', '#++++++#.', '.#++++#..', '..####...'],
  'ab:trap': ['.........', '#.......#', '##.....##', '.#.#.#.#.', '.#######.', '..#+++#..', '.#######.', '.#.#.#.#.', '##.....##'],
  'ab:shock': ['....#....', '...#+#...', '...#+#...', '..##+##..', '.........', '.#.###.#.', '#..+++..#', '.#.....#.', '..#####..'],
  'ab:charge': ['...##....', '..#+##...', '.#++++##.', '#+++o++##', '#++++++++', '#+++o++##', '.#++++##.', '..#+##...', '...##....'],
  'ab:ward': ['....#....', '..##+##..', '.#++o++#.', '.#+ooo+#.', '.#++o++#.', '.#+++++#.', '..#+++#..', '...#+#...', '....#....'],
  'ab:pillar': ['....#....', '...##....', '..#+#.#..', '..#++##..', '.##+++#..', '.#+oo+##.', '.#+oo++#.', '..#+++#..', '-#######-'],
  'ab:lantern': ['...###...', '...#.#...', '..#####..', '..#+++#..', '..#+o+#..', '..#ooo#..', '..#+o+#..', '..#####..', '...###...'],
  'ab:wisps': ['..#......', '.#+#..#..', '#+o+##+#.', '.#+##+o+#', '..#..#+#.', '...#..#..', '..#+#....', '.#+o+#...', '..#+#....'],
  'ab:fan': ['#...#...#', '#+..#..+#', '.#+.#.+#.', '.#+.#.+#.', '..#+#+#..', '...###...', '...-#-...', '...-#-...', '....-....'],
  'ab:shadow': ['...###...', '..#+++#..', '.#+.#.+#.', '.#+++++#.', '..#+++#..', '.#+++++#.', '#++#+#++#', '.#..#..#.', '#...#...#'],
  'ab:noose': ['....#....', '....#....', '...+#+...', '...+#+...', '..#...#..', '.#.....#.', '.#.....#.', '..#...#..', '...###...'],
  'ab:undertow': ['...###...', '...#.#...', '...###...', '.#######.', '....#....', '#...#...#', '#+..#..+#', '.#++#++#.', '..#####..'],
  'ab:tide': ['...####..', '..#+++##.', '.#++..+#.', '.#+..##..', '#++......', '#+++...##', '#++++###+', '#++++++++', '#########'],
  'ab:barnacle': ['....#....', '..#+#+#..', '.#+#+#+#.', '#+.#+#.+#', '#+.#+#.+#', '#+.#+#.+#', '.#+#+#+#.', '..#+#+#..', '...###...'],
  'ab:shatter': ['#...#...#', '.#..#..#.', '..#.+.#..', '....o....', '###+o+###', '....o....', '..#.+.#..', '.#..#..#.', '#...#...#'],
  'ab:lullaby': ['...#####.', '...#+++#.', '...#...#.', '...#...#.', '...#...#.', '.###.###.', '#++##++#.', '#++##++#.', '.##..##..'],
  'ab:penance': ['..#...#..', '.#+#.#+#.', '#+++#+++#', '#++o+o++#', '#+++++++#', '.#+++++#.', '..#+++#..', '...#+#...', '....#....'],
  'ab:chime': ['....#....', '...###...', '..#+++#..', '..#+++#..', '..#+++#..', '.#+++++#.', '.#######.', '....#....', '#..+++..#'],
  'ab:echo': ['..#...#..', '.#+#.#+#.', '..#...#..', '.###.###.', '#++###++#', '#+++#+++#', '#++###++#', '.#+#.#+#.', '.#.#.#.#.'],
  'wp:blade': ['........#', '.......#+', '......#+.', '.....#+..', '.#..#+...', '..##+....', '..-##....', '.--..#...', '--.......'],
  'wp:bow': ['..####...', '....+##..', '.....++#.', '#......##', '########o', '#......##', '.....++#.', '....+##..', '..####...'],
  'wp:hammer': ['..####...', '.#++++#..', '#++++++#.', '#+++##+#.', '.####-##.', '....--...', '...--....', '..--.....', '.--......'],
  'wp:focus': ['....o....', '...#+#...', '..#+o+#..', '..#ooo#..', '..#+o+#..', '...###...', '...-#-...', '....-....', '....-....'],
  'wp:knives': ['#.......#', '##.....##', '+##...##+', '.+##.##+.', '..+###+..', '...-#-...', '..--.--..', '.--...--.', '.-.....-.'],
  'wp:chain': ['...###...', '...#.#...', '...###...', '.#######.', '....#....', '#...#...#', '##..#..##', '.##+#+##.', '..#####..'],
  'wp:hymn': ['#.....#..', '#.....#..', '#.....#..', '#+...+#..', '.##+##..#', '...#...#.', '...#..#..', '...-.....', '...-.....'],
  'wp:flail': ['...#.#...', '..#####..', '.#++o++#.', '..#####..', '...#+#...', '....-....', '...-.....', '..-......', '--.......'],
  'wp:handbell': ['....-....', '....-....', '...###...', '..#+++#..', '..#+++#..', '..#+++#..', '.#+++++#.', '#########', '....#....'],
  'hud:dash': ['.........', '#...#....', '##..##...', '+##.+##..', '.+##.+##.', '+##.+##..', '##..##...', '#...#....', '.........'],
  'hud:flask': ['..-###-..', '...###...', '....#....', '...#.#...', '..#...#..', '.#++o++#.', '#+++++++#', '#+++++++#', '.#######.'],
  'hud:crown': ['#...#...#', '##.###.##', '#########', '#+++o+++#', '#+++++++#', '.#######.', '.........', '.#######.', '.........'],
  'hud:hand': ['..#.#....', '..#.#.#..', '..#.#.#..', '#.#####..', '##+++++#.', '.#+++++#.', '..#++++#.', '..#+++#..', '..#####..'],
});
const KIND_ICON = { wave: 'ab:wave', rush: 'ab:rush', whirl: 'ab:whirl', volley: 'ab:volley', smoke: 'ab:smoke', trap: 'ab:trap', shock: 'ab:shock', charge: 'ab:charge', ward: 'ab:ward', pillar: 'ab:pillar', lantern: 'ab:lantern', wisps: 'ab:wisps', fan: 'ab:fan', shadow: 'ab:shadow', noose: 'ab:noose', undertow: 'ab:undertow', tide: 'ab:tide', barnacle: 'ab:barnacle', shatter: 'ab:shatter', lullaby: 'ab:lullaby', penance: 'ab:penance', chime: 'ab:chime', echo: 'ab:echo' };
export const abilityIcon = (def) => (def && KIND_ICON[def.kind]) || 'skill';
export const weaponIcon = (heroId) => 'wp:' + ((HEROES[heroId] && HEROES[heroId].weapon) || 'blade');

// ------------------------------------------------------------------ the medallion and the gauges
const bust = new Map();
// the warden's face in a cast frame (24x24), the corner bosses in their colour; `hurt` 0..1 reddens it
export function medallion(ui, id, x, y, o = {}) {
  const S = 24, sig = heroColour(id); let c = bust.get(id);
  if (!c) { const [cv, g] = canvasOf(18, 18); c = cv; into(ui, g, () => portrait(ui, id, -11, -9, 40, 46)); bust.set(id, c); }
  ui.rect(x + 1, y, S - 2, S, PAL.ironK); ui.rect(x, y + 1, S, S - 2, PAL.ironK);
  ui.rect(x + 1, y + 1, S - 2, S - 2, PAL.bronze1); ui.rect(x + 1, y + 1, S - 2, 1, PAL.bronze3); ui.rect(x + 1, y + 1, 1, S - 2, PAL.bronze3); ui.rect(x + 2, y + 2, S - 4, S - 4, PAL.ironK);
  ui.g.drawImage(c, x + 3, y + 3);
  if (o.hurt > 0) alpha(ui, Math.min(0.75, o.hurt), () => ui.rect(x + 3, y + 3, 18, 18, '#d01818'));
  for (const [a, b] of [[0, 0], [S - 3, 0], [0, S - 3], [S - 3, S - 3]]) { ui.rect(x + a, y + b, 3, 3, PAL.ironK); ui.rect(x + a + 1, y + b + 1, 1, 1, o.full ? '#ffffff' : sig); }
}
// a gauge in a bronze frame: a lit top edge, a dark lower one, a pale ghost of what was just lost, ticks, a bright
// head where it ends. h is the fill's height.
export function gauge(ui, x, y, w, h, k, col, o = {}) {
  k = Math.max(0, Math.min(1, k)); const fw = Math.round(w * k);
  ui.rect(x - 2, y - 1, w + 4, h + 2, PAL.ironK); ui.rect(x - 1, y - 2, w + 2, h + 4, PAL.ironK);
  ui.rect(x - 1, y - 1, w + 2, 1, o.metal || PAL.bronze2); ui.rect(x - 1, y + h, w + 2, 1, PAL.bronze0); ui.rect(x - 1, y - 1, 1, h + 2, o.metal || PAL.bronze2); ui.rect(x + w, y - 1, 1, h + 2, PAL.bronze1);
  ui.rect(x, y, w, h, o.back || '#140a0c');
  if (o.ghost > k) ui.rect(x, y, Math.round(w * Math.min(1, o.ghost)), h, o.ghostCol || '#f0dcb8');
  if (fw > 0) {
    ui.rect(x, y, fw, h, col); ui.rect(x, y, fw, 1, mix(col, '#ffffff', 0.38)); if (h > 2) ui.rect(x, y + h - 1, fw, 1, mix(col, '#000000', 0.42));
    if (k < 1) ui.rect(x + fw - 1, y, 1, h, mix(col, '#ffffff', 0.6));
  }
  for (const t of o.ticks || []) { const tx = x + Math.round(w * t); ui.rect(tx, y - 1, 1, h + 2, k > t ? PAL.ironK : '#4a3a2c'); if (o.diamonds) { ui.rect(tx - 1, y - 3, 3, 1, k > t ? PAL.bronze4 : '#4a3a2c'); ui.rect(tx, y - 4, 1, 3, k > t ? PAL.bronze4 : '#4a3a2c'); } }
}
// an ability's slot: a 15x15 iron frame round its icon. Cooling: the icon is dim and its colour climbs back from below;
// ready: a breathing rim. pop 1 -> 0 it just came ready, flash 1 -> 0 it just fired.
export const SLOT = 15;
export function slot(ui, x, y, name, o = {}) {
  const S = SLOT, on = !(o.frac > 0) && o.ready !== false, acc = o.accent || PAL.gold;
  if (o.pop > 0) { const e = 1 + Math.round((1 - o.pop) * 3); alpha(ui, o.pop, () => ui.outline(x - e, y - e, S + e * 2, S + e * 2, acc)); }
  ui.rect(x + 1, y, S - 2, S, PAL.ironK); ui.rect(x, y + 1, S, S - 2, PAL.ironK); ui.rect(x + 1, y + 1, S - 2, S - 2, on ? mix(acc, '#000000', 0.55) : PAL.iron2); ui.rect(x + 2, y + 2, S - 4, S - 4, '#0b0c10');
  if (on) alpha(ui, 0.55 + 0.45 * Math.sin((o.t || 0) * 4.2 + x * 0.37), () => { ui.rect(x + 1, y + 1, S - 2, 1, acc); ui.rect(x + 1, y + S - 2, S - 2, 1, acc); ui.rect(x + 1, y + 1, 1, S - 2, acc); ui.rect(x + S - 2, y + 1, 1, S - 2, acc); });
  cooled(ui, name, x + 3, y + 3, acc, on ? 0 : (o.ready === false && !(o.frac > 0) ? 1 : o.frac));
  if (o.flash > 0) alpha(ui, o.flash * 0.8, () => ui.rect(x + 2, y + 2, S - 4, S - 4, '#fff2d8'));
  if (o.key) mini(ui, o.key, x + S / 2, y + S + 1, PAL.dim, { align: 'center' });
}
// an icon with its colour risen to 1 - frac of its height, grey above that
function cooled(ui, name, x, y, col, frac, sc = 1) {
  if (!(frac > 0)) { icon(ui, name, x, y, col, { scale: sc }); return; }
  icon(ui, name, x, y, '#4c4a48', { scale: sc }); const { w, h } = iconSize(name); const up = Math.round(h * sc * (1 - Math.min(1, frac))); if (up < 1) return;
  const g = ui.g; g.save(); g.beginPath(); g.rect(x - 1, y + h * sc - up, w * sc + 2, up + 1); g.clip(); icon(ui, name, x, y, mix(col, '#000000', 0.25), { scale: sc }); g.restore();
}

// ------------------------------------------------------------------ the thumb buttons
const discs = new Map();
// a dark round plate in a bronze rim (cached): it carries its own black, so it reads on snow and on white halls alike
function disc(r, down, rim) {
  const k = r + '|' + down + '|' + rim; let c = discs.get(k); if (c) return c;
  const R = r + 2, S = R * 2 + 1; const [cv, g] = canvasOf(S, S); const hi = mix(rim, '#ffffff', 0.35), lo = mix(rim, '#000000', 0.5);
  for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) {
    const d = Math.hypot(x, y); if (d > R + 0.3) continue;
    g.fillStyle = d > r + 0.5 ? 'rgba(4,5,6,0.72)' : d > r - 0.6 ? (x + y < -r * 0.5 ? hi : x + y > r * 0.6 ? lo : rim) : d > r - 1.7 ? 'rgba(4,5,6,0.85)' : down ? 'rgba(122,28,30,0.86)' : `rgba(${14 + Math.max(0, -y)},${16 + Math.max(0, -y)},${22 + Math.max(0, -y)},0.62)`;
    g.fillRect(x + R, y + R, 1, 1);
  }
  if (discs.size > 80) discs.clear(); discs.set(k, cv); return cv;
}
// an arc of the rim lit clockwise from the top: a gauge (the ultimate) or a cooldown (the dash's skill)
function arc(ui, cx, cy, r, k, col) { if (!(k > 0)) return; const n = Math.ceil(r * 7 * Math.min(1, k)); let lx = 1e9, ly = 1e9; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + (i / Math.ceil(r * 7)) * Math.PI * 2; const x = Math.round(cx + Math.cos(a) * r), y = Math.round(cy + Math.sin(a) * r); if (x !== lx || y !== ly) ui.rect(x, y, 1, 1, col); lx = x; ly = y; } }
// b: { x, y, r, icon, tag, col, dim, glow, gauge, gaugeCol, cd, count, pips }
export function thumb(ui, b, down, t) {
  const R = b.r + 2; const rim = b.glow ? (Math.floor(t * 6) % 2 ? '#ff6a5a' : '#ffe8c0') : b.dim ? '#4a4640' : PAL.bronze2;
  if (b.glow) alpha(ui, 0.35 + 0.25 * Math.sin(t * 6), () => { ui.ring(b.x, b.y, b.r + 3, '#ff5040'); ui.ring(b.x, b.y, b.r + 4, '#c02820'); });
  alpha(ui, b.dim ? 0.72 : 1, () => ui.g.drawImage(disc(b.r, !!down, rim), b.x - R, b.y - R));
  if (b.gauge !== undefined && !b.glow) arc(ui, b.x, b.y, b.r, b.gauge, b.gaugeCol || '#e04050');
  if (b.cd !== undefined) { if (b.cd > 0) arc(ui, b.x, b.y, b.r, 1 - b.cd, '#5a8aa8'); else alpha(ui, 0.6 + 0.4 * Math.sin(t * 4.2), () => { ui.ring(b.x, b.y, b.r, '#9cc8e8'); ui.ring(b.x, b.y, b.r - 1, '#4a7a98'); }); }
  const S = b.icon ? iconSize(b.icon) : { w: 0, h: 0 }; const sc = b.r >= 17 && b.big ? 2 : 1; const hasTag = b.tag && b.r >= 10;
  if (b.icon) alpha(ui, b.dim ? 0.55 : 1, () => cooled(ui, b.icon, b.x - Math.floor(S.w * sc / 2), b.y - Math.floor(S.h * sc / 2) - (hasTag ? 3 : 0), down ? '#ffffff' : b.col || PAL.text, b.cd || 0, sc));
  if (hasTag) mini(ui, b.tag, b.x, b.y + (sc === 2 ? 8 : Math.min(4, b.r - 7)), b.dim ? '#7a746a' : '#d8cfbc', { align: 'center' });
  if (b.count !== undefined) { const n = b.of || b.count; for (let i = 0; i < n; i++) { const x = Math.round(b.x - (n * 5 - 1) / 2) + i * 5; ui.rect(x - 1, b.y + b.r + 1, 6, 4, '#050608'); ui.rect(x, b.y + b.r + 2, 4, 2, i < b.count ? '#9cc8e8' : '#2a3038'); } }
  if (b.badge !== undefined) { const w = miniW(b.badge); ui.rect(b.x + b.r - w, b.y + b.r - 6, w + 4, 8, '#050608'); mini(ui, b.badge, b.x + b.r - w + 2, b.y + b.r - 4, b.dim ? '#8a8378' : '#ffffff', { edge: null }); }
}

// ------------------------------------------------------------------ the numbers of the fight
// a number in the 5x7 type with a full dark outline, so it reads over flame, snow and other numbers
export function bold(ui, s, x, y, col, sc, a) {
  const g = ui.g, a0 = g.globalAlpha; g.globalAlpha = a0 * a; const o = { align: 'center', scale: sc, shadow: false };
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1]]) ui.text(s, x + dx, y + dy, { ...o, color: '#0a0608' });
  ui.text(s, x, y, { ...o, color: col }); g.globalAlpha = a0;
}
