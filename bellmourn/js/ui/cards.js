// Boons on paper: how a boon is worded (one short sentence with its number in it), its level as four pips, and
// the card itself. Every card reads the same way from top to bottom: the element, the boon's name, the move it
// changes, what it does, its level. A GROW card has the same head and lists the boons that gain a level. A duo
// wears both its elements, a crown wears gold: seen, not explained. The boon screen and the codex use these.
import { PAL, resOf, mix, lines, iron, alpha, rays, dots, ease, clamp } from './kit.js';
import { icon, sigil, sigilName, iconSize, SLOT } from './icons.js';
import { mini, miniW } from './combat.js';
import { boonDef, boonList } from './data.js';

// ------------------------------------------------------------------ the words
// PROPOSAL: every line. Said after the name of the move it changes (ATTACK, DASH...), so it starts with the verb.
// {n}: the boon's number at its level; {s}: an S when that number is not one. A second line is what the card
// leaves out and the codex adds. A boon without a line here is told by its own desc and stat (boons.js).
const SAY = {
  ember_edge: ['{n} CHANCE TO SET FOES ON FIRE.'],
  ember_wake: ['LEAVES A TRAIL OF FIRE. {n} DAMAGE A SECOND.'],
  ember_rite: ['BURSTS INTO FLAME FOR {n} DAMAGE.'],
  ember_pyre: ['BURNING FOES TAKE {n} MORE DAMAGE.'],
  ember_fall: ['FIRE RAINS ON THE FOES AROUND YOU. {n} DAMAGE A HIT.'],
  ember_flash: ['A COMBO\'S LAST HIT, OR FOURTH SHOT, EXPLODES FOR {n}.'],
  ember_funeral: ['BURNING FOES EXPLODE FOR {n} DAMAGE WHEN THEY FALL.'],
  ember_wildfire: ['FIRE BURNS HARDER, WITH A {n} CHANCE TO SPREAD.'],
  ember_comet: ['ENDS IN AN EXPLOSION FOR {n} DAMAGE.'],
  ember_crown: ['FOES NEAR YOU BURN FOR {n} A SECOND. ALL FIRE HURTS MORE.'],
  rime_edge: ['{n} CHANCE TO CHILL. THREE CHILLS FREEZE.'],
  rime_step: ['LEAVES ICE THAT BURSTS FOR {n} DAMAGE.'],
  rime_rite: ['PUTS {n} CHILL{s} ON FOES. THREE CHILLS FREEZE.'],
  rime_bite: ['COLD FOES TAKE {n} MORE DAMAGE. FROZEN, DOUBLE.'],
  rime_blizzard: ['A BLIZZARD FOLLOWS YOU. {n} DAMAGE A HIT.'],
  rime_shatter: ['SHATTERS FROZEN FOES. {n} DAMAGE TO ALL NEAR.'],
  rime_mail: ['YOU TAKE {n} LESS DAMAGE. FOES THAT HIT YOU ARE CHILLED.'],
  rime_tomb: ['FREEZES FOES FOR {n} SECOND{s}.'],
  rime_still: ['DASH OUT OF A BLOW TO FREEZE ALL WITHIN {n} METRES.'],
  rime_crown: ['TWO CHILLS FREEZE. FROZEN FOES BURST FOR {n} WHEN THEY FALL.', 'FOES NEAR YOU ARE SLOWED.'],
  blight_edge: ['{n} CHANCE TO POISON. POISON STACKS.'],
  blight_step: ['LEAVES A POISON CLOUD. {n} DAMAGE A SECOND.'],
  blight_rite: ['LEAVES A POISON CLOUD. {n} DAMAGE A SECOND.'],
  blight_wither: ['POISONED FOES HURT YOU {n} LESS.'],
  blight_pest: ['A POISON CLOUD FOLLOWS YOU. {n} DAMAGE A SECOND.'],
  blight_virul: ['POISON HURTS MORE AND STACKS {n} HIGHER.'],
  blight_contagion: ['POISONED FOES LEAVE A CLOUD WHEN THEY FALL. {n} A SECOND.'],
  blight_bloom: ['HITS FOES WITH {n} OF THEIR POISON AT ONCE.'],
  blight_necro: ['FOES TAKE {n} MORE DAMAGE FOR EACH POISON STACK.'],
  blight_crown: ['POISONS FOES NEAR YOU. EACH POISON HIT HEALS YOU {n}.'],
  thunder_edge: ['{n} CHANCE OF LIGHTNING THAT LEAPS TO TWO MORE FOES.'],
  thunder_step: ['LEAVES A LINE OF LIGHTNING FOR {n} DAMAGE.'],
  thunder_rite: ['BOLTS STRIKE THE TWO NEAREST FOES FOR {n}.'],
  thunder_charge: ['SHOCKED FOES TAKE {n} MORE DAMAGE.'],
  thunder_tempest: ['BOLTS FALL ON FOES NEAR YOU. {n} DAMAGE EACH.'],
  thunder_fork: ['LIGHTNING LEAPS FURTHER, TO {n} MORE FOES.', 'IT COMES MORE OFTEN.'],
  thunder_over: ['EVERY KILL SETS OFF LIGHTNING FOR {n} DAMAGE.'],
  thunder_head: ['LEAVES A STORM CLOUD. {n} DAMAGE A STRIKE.'],
  thunder_bolt: ['A MOVING SKILL STRIKES ALL IN ITS PATH FOR {n}.'],
  thunder_crown: ['EVERY SECOND A BOLT HITS A FOE FOR {n}. ALL HITS SHOCK.'],
  crimson_edge: ['{n} CHANCE TO MAKE FOES BLEED.'],
  crimson_rush: ['CUTS FOES YOU PASS FOR {n}. THEY BLEED.'],
  crimson_rite: ['HEALS YOU FOR {n} OF ITS DAMAGE.'],
  crimson_thirst: ['EVERY HIT HEALS YOU FOR {n} OF ITS DAMAGE.'],
  crimson_requiem: ['EACH HIT HEALS {n} OF YOUR HEALTH. FOES BLEED.'],
  crimson_hemo: ['A COMBO\'S LAST HIT BURSTS EVERY BLEED FOR {n}.'],
  crimson_motes: ['EVERY FOE THAT FALLS HEALS YOU {n}.'],
  crimson_price: ['BELOW HALF HEALTH YOU HIT {n} HARDER AND STEAL MORE LIFE.'],
  crimson_bound: ['EXTRA HEALING BECOMES A SHIELD, UP TO {n} OF YOUR HEALTH.'],
  crimson_crown: ['BLEEDS STACK TO FIVE, AND EACH DROP HEALS YOU {n}.'],
  dawn_edge: ['{n} CHANCE TO CALL DOWN A STRIKE OF LIGHT.'],
  dawn_step: ['GIVES YOU A SHIELD OF {n}.'],
  dawn_rite: ['GIVES YOU A SHIELD OF {n}.'],
  dawn_halo: ['A SHIELD OF {n} GROWS BACK WHILE NOTHING HITS YOU.'],
  dawn_sunrise: ['LIGHT STRIKES ALL FOES NEAR FOR {n} AND FILLS YOUR SHIELD.'],
  dawn_judge: ['EVERY FIFTH HIT CALLS LIGHT FOR {n} AND STUNS.'],
  dawn_radiance: ['WHEN YOUR SHIELD BREAKS IT BURSTS FOR {n} DAMAGE.'],
  dawn_sanct: ['LEAVES A CIRCLE OF LIGHT. IN IT YOU TAKE {n} LESS DAMAGE.', 'IT HURTS FOES INSIDE.'],
  dawn_aegis: ['WHILE SHIELDED YOU HIT {n} HARDER. YOUR SHIELD IS BIGGER.'],
  dawn_crown: ['WHILE SHIELDED, EVERY HIT CALLS LIGHT FOR {n}.', 'YOUR SHIELD GROWS BACK SOONER.'],
  silence_edge: ['{n} CHANCE TO MARK A FOE. THE MARKED TAKE 10% MORE DAMAGE.'],
  silence_veil: ['HIT WITHIN {n} SECOND{s} FOR DOUBLE DAMAGE AND A MARK.'],
  silence_rite: ['PUTS {n} MARK{s} ON FOES. THE MARKED TAKE 10% MORE DAMAGE.'],
  silence_quiet: ['MARKED FOES BELOW HALF HEALTH TAKE {n} MORE DAMAGE.'],
  silence_hush: ['ENDS IN A RIFT THAT KILLS FOES BELOW {n} HEALTH.', 'IT DRAGS THEM IN. BOSSES ARE ONLY HURT.'],
  silence_exec: ['HITS {n} HARDER ON MARKED FOES BELOW A THIRD HEALTH.'],
  silence_unmake: ['A FOE MARKED THREE TIMES EXPLODES FOR {n} DAMAGE.'],
  silence_gate: ['OPENS A RIFT THAT PULLS FOES IN, THEN HITS FOR {n}.'],
  silence_shadow: ['CUTS FOES YOU PASS FOR {n} AND MARKS THEM.'],
  silence_crown: ['YOUR HITS KILL FOES BELOW {n} HEALTH.', 'BOSSES NEAR THEIR END TAKE FAR MORE.'],
  voice_edge: ['{n} CHANCE TO NAME A FOE. SLAIN, IT STRIKES ANOTHER.'],
  voice_step: ['NAMES THE FOES YOU PASS AND HITS THEM FOR {n}.'],
  voice_rite: ['NAMES FOES. NAMED FOES TAKE {n} MORE FROM SKILLS.'],
  voice_known: ['NAMED FOES HURT YOU {n} LESS.'],
  voice_choir: ['NAMES ALL FOES. A VOICE HITS EACH FOR {n}.'],
  voice_roll: ['A COMBO\'S LAST HIT, OR FOURTH SHOT, HITS ALL NAMED FOR {n}.'],
  voice_chorus: ['FREED VOICES DEAL {n} MORE AND NAME WHAT THEY HIT.'],
  voice_refuse: ['EVERY EIGHTH HIT ON A NAMED BOSS STRIKES AGAIN FOR {n}.'],
  voice_call: ['A VOICE HITS EACH NAMED FOE NEAR YOU FOR {n}.'],
  voice_crown: ['FOES NEAR YOU ARE NAMED. EACH FREED VOICE HEALS YOU {n}.'],
  duo_steam: ['FIRE AND FROST ON ONE FOE BURST INTO STEAM FOR {n}.', 'THE STEAM BLINDS.'],
  duo_firedamp: ['FIRE MAKES POISONED FOES EXPLODE FOR {n}.'],
  duo_plasma: ['LIGHTNING SETS FOES ON FIRE AT {n} POWER.', 'IT LEAPS ONCE MORE FROM THE BURNING.'],
  duo_boil: ['FOES THAT BURN AND BLEED TAKE {n} MORE FROM BOTH.'],
  duo_solar: ['STRIKES OF LIGHT EXPLODE IN FIRE FOR {n}.'],
  duo_blackflame: ['FIRE HURTS {n} MORE FOR EACH MARK ON A FOE.'],
  duo_supercon: ['LIGHTNING SHATTERS FROZEN FOES FOR {n} MORE.'],
  duo_cryotox: ['POISON HAS A {n} CHANCE TO CHILL.'],
  duo_frostbite: ['FROZEN FOES BLEED, {n} TIMES OVER.'],
  duo_zero: ['FROZEN FOES BELOW {n} HEALTH SHATTER AT ONCE.'],
  duo_wrath: ['STRIKES OF LIGHT SEND LIGHTNING TO {n} MORE FOES.'],
  duo_acid: ['LIGHTNING POISONS FOES. {n} STACK{s} A STRIKE.'],
  duo_exsang: ['KILLING A MARKED OR BLEEDING FOE HEALS YOU {n}.'],
  duo_eclipse: ['STRIKES OF LIGHT PUT {n} MARK{s} ON FOES.', 'WHEN YOUR SHIELD BREAKS, ALL NEAR ARE MARKED.'],
  duo_sepsis: ['YOU HEAL FOR {n} OF YOUR POISON DAMAGE.'],
  duo_consecrate: ['{n} OF HEALING PAST FULL HEALTH BECOMES A SHIELD.', 'WHILE SHIELDED YOU STEAL MORE LIFE.'],
  duo_nullstorm: ['LIGHTNING PUTS {n} MARK{s} ON FOES AND SEEKS THE MARKED.'],
};
const LEVELS = ['common', 'rare', 'epic', 'legendary'];
// a boon's level, 1 to 4, from the name it is saved under
export const levelOf = (rarity) => Math.max(0, LEVELS.indexOf(rarity)) + 1;
// its number at a level, as it is written: 30% where the boon counts in parts of a hundred, else 7 or 1.5 (as boons.js boonNum)
export function boonNumber(def, rarity) {
  const v = def && def.values ? (def.values[rarity] ?? def.values.common) : undefined; if (v === undefined) return '';
  if (String(def.stat || '').includes('{p}')) return (v < 0.1 ? Math.round(v * 1000) / 10 : Math.round(v * 100)) + '%';
  return Number.isInteger(v) ? String(v) : String(Math.round(v * 10) / 10);
}
// what a boon does at a level, in one short sentence
export function boonText(def, rarity) {
  if (!def) return ''; const n = boonNumber(def, rarity); const say = SAY[def.id];
  if (say) return say[0].replace('{n}', n).replace('{s}', n === '1' ? '' : 'S');
  const fill = (t) => String(t || '').replace(/\{(p|v|value)\}|#/g, n).toUpperCase(); const stat = fill(def.stat); return fill(def.desc) + (stat ? ' ' + stat + '.' : '');
}
export const boonMore = (def) => (def && SAY[def.id] && SAY[def.id][1]) || ''; // what the short sentence leaves out

// a line of words with its number picked out: gold and struck twice, so the eye lands on it first. A bold figure is a
// pixel wider than a plain one: numberedW is the width it takes
const NUM = /([+-]?\d[\d.]*\d%?|\d%?)/; const figures = (s) => { const m = s.match(NUM); return m ? m[0].length : 0; };
export const numberedW = (ui, s) => ui.measure(s) + figures(s);
export function numbered(ui, s, x, y, o = {}) {
  let tx = o.align === 'center' ? x - Math.floor(numberedW(ui, s) / 2) : x; const col = o.color || PAL.soft, hot = o.hot || PAL.candle;
  for (const part of s.split(NUM)) {
    if (!part) continue; if (!/\d/.test(part)) { ui.text(part, tx, y, { color: col, shadow: false }); tx += part.length * 6; continue; }
    for (const ch of part) { ui.text(ch, tx + 1, y, { color: hot }); ui.text(ch, tx, y, { color: hot, shadow: false }); tx += 7; }
  }
}

// ------------------------------------------------------------------ the level: four pips, filled as far as it goes
// (x, y): the left end and the top; r: 3 (7 px diamonds) or 1 (3 px squares, for a table). o.to: the level it rises to: the pips it gains
// are a bold bright plus until they are won (o.won 0..1 fills them). Returns the width.
export const pipsW = (r = 3) => 4 * (r * 2 + 1) + 3 * (r > 1 ? 3 : 1);
export function pips(ui, x, y, n, o = {}) {
  const r = o.r || 3, d = r * 2 + 1, step = d + (r > 1 ? 3 : 1); const to = o.to || n; x = Math.round(x); y = Math.round(y);
  for (let i = 0; i < 4; i++) {
    const px = x + i * step, on = i < n, up = !on && i < to; const won = up ? clamp(o.won || 0) : 0;
    if (r < 2) { ui.rect(px, y, d, d, on ? PAL.candle : '#2c323e'); continue; }
    const gem = (q, c) => { for (let j = -q; j <= q; j++) { const hw = q - Math.abs(j); ui.rect(px + r - hw, y + r + j, hw * 2 + 1, 1, c); } };
    const lit = () => { gem(r, PAL.candle); gem(r - 2, PAL.candleHi); };
    if (on || won >= 1) lit();
    else if (up) { alpha(ui, 1 - won, () => { ui.rect(px, y + r - 1, d, 3, '#ffffff'); ui.rect(px + r - 1, y, 3, d, '#ffffff'); }); if (won > 0) alpha(ui, won, lit); }
    else { gem(r, '#454d5c'); gem(r - 1, '#0b0d12'); }
  }
  return pipsW(r);
}

// ------------------------------------------------------------------ the card
const CROWN = PAL.gold;
export const defOf = (o) => o.def || boonDef(o.id) || { id: o.id, name: String(o.id), res: 'ember', slot: 'passive', tier: 1, kind: 'boon', desc: '' };
// what taking a card opens, when that is something stronger of its own element (a duo it might lead to is not worth a line)
export function opensNext(o) {
  const next = (o.chain && o.chain.nextUnlocks) || []; if (!next.length) return ''; const names = new Set(next.map((s) => String(s).toUpperCase()));
  const L = boonList().filter((d) => d.kind !== 'duo' && names.has(String(d.name).toUpperCase())); if (!L.length) return '';
  return L.some((d) => d.kind === 'crown') ? 'OPENS A CROWN' : 'OPENS NEW BOONS'; // PROPOSAL
}
// the sentence, wrapped so that a line with a bold figure in it still fits
const sayLines = (ui, o, w, max) => { const s = boonText(defOf(o), o.rarity); return lines(ui, s, w - figures(s), max); };
// one layout for the cards of a hand, so their lines stand level: { w, h, band, sc, stack, lh, nameN, y... }
export function cardLayout(ui, offers, w, h) {
  const iw = w - (w < 110 ? 6 : 10); const boons = offers.filter((o) => !o.grow); let lh = 9;
  const nameN = Math.max(1, ...boons.map((o) => lines(ui, defOf(o).name, iw).length));
  const textN = Math.max(1, ...boons.map((o) => sayLines(ui, o, iw).length));
  const next = boons.some((o) => opensNext(o)); const foot = 7 + 4 + (next ? 10 : 0);
  const rows = Math.max(0, ...offers.map((o) => (o.grow ? growNeed((o.list || []).length) : 0)));
  const need = () => Math.max(rows, boons.length ? 3 + nameN * 9 + 10 + 2 + textN * lh + foot : 0); // everything under the head, packed tight
  if (h - need() < 27) lh = 8;
  const left = h - need(); const stack = left >= 27; const top = stack ? (left >= 45 ? 38 : 27) : clamp(left, 17, 20); // the sigil over its name, or beside it where the screen is low
  const air = Math.max(0, left - top); const g1 = Math.min(4, Math.floor(air / 4)), g2 = Math.min(6, Math.floor(air / 3)); // what is left goes between the blocks
  const yName = top + 4 + g1, ySlot = yName + nameN * 9 + 1, yText = ySlot + 9 + 2 + g2;
  return { w, h, iw, lh, stack, band: top, sc: top >= 38 ? 3 : 2, nameN, yName, ySlot, yText, yFoot: h - 11, yNext: h - 21, textMax: Math.max(1, Math.floor((h - foot - yText + 1) / lh)), fits: left >= top };
}
// the head of a card: its element's colour, sigil and plain name; two of each for a duo; a crown over it; an arrow up when it grows
function head(ui, def, x, y, w, L, o) {
  const R = resOf(def.res), kind = def.kind || 'boon'; const D = kind === 'duo' && def.duo ? resOf(def.duo.find((r) => r !== def.res) || def.duo[1]) : null; const h = L.band, cx = x + Math.floor(w / 2);
  const isz = (r) => iconSize(sigilName(r)).h; const sc = clamp(Math.floor((h - (L.stack ? 11 : 2)) / isz(def.res)), 1, L.sc); const sz = isz(def.res) * sc;
  const tone = (c, k) => mix(mix(c, '#000000', 0.62), '#0d0f15', k * 0.8);
  // a duo's names, each in its own half: the head is split where they meet
  const n1 = R.name, n2 = D ? D.name : ''; const w1 = ui.measure(n1), w2 = D ? ui.measure(n2) : 0; const gap = Math.min(12, w - 4 - w1 - w2); const tw = w1 + gap + w2; const small = D ? gap < 3 : w1 > w - 4; const nx = cx - Math.floor(tw / 2); const cut = D && !small ? nx + w1 + Math.floor(gap / 2) : cx;
  for (let i = 0; i < h; i++) { const k = i / h; if (D) { const s = cut + Math.round((h / 2 - i) * 0.25); ui.rect(x, y + i, s - x, 1, tone(R.col, k)); ui.rect(s, y + i, x + w - s, 1, tone(D.col, k)); } else ui.rect(x, y + i, w, 1, tone(R.col, k)); }
  if (kind === 'crown') { const g = ui.g; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); rays(ui, cx, y + Math.floor(h / 2), w * 0.7, CROWN, (o.t || 0) * 0.5, 12, 0.16); g.restore(); }
  ui.rect(x, y + h - 1, D ? cut - x : w, 1, kind === 'crown' ? CROWN : R.col); if (D) ui.rect(cut, y + h - 1, x + w - cut, 1, D.col);
  if (!L.stack) { // a low screen: the sigil and the name on one line
    const label = kind === 'grow' ? def.name : D ? '' : n1; const fitsIn = ui.measure(label) + sz + 4 <= w - 6; const lw = label && fitsIn ? ui.measure(label) + 4 : 0; const total = (D ? sz * 2 + 10 : sz) + lw; let px = cx - Math.floor(total / 2); const my = y + Math.floor((h - 1 - sz) / 2);
    sigil(ui, def.res, px, my, { scale: sc }); px += sz; if (D) { ui.text('+', px + 3, y + Math.floor(h / 2) - 4, { color: PAL.text }); sigil(ui, D.id, px + 11, my, { scale: sc }); px += sz + 11; }
    if (lw) ui.text(label, px + 4, y + Math.floor((h - 8) / 2), { color: R.hi }); if (kind === 'crown') icon(ui, 'crown', cx - Math.floor(total / 2) + Math.floor(sz / 2), y + 1, CROWN, { center: true });
    return;
  }
  const ty = y + h - 10, sy = y + Math.max(2, Math.floor((h - 10 - sz) / 2));
  if (D) {
    const c1 = small ? cx - sz : clamp(nx + Math.floor(w1 / 2), x + sz / 2 + 3, cut - sz / 2 - 4), c2 = small ? cx + sz : clamp(nx + w1 + gap + Math.floor(w2 / 2), cut + sz / 2 + 5, x + w - sz / 2 - 3);
    sigil(ui, def.res, Math.round(c1 - sz / 2), sy, { scale: sc }); sigil(ui, D.id, Math.round(c2 - sz / 2), sy, { scale: sc }); ui.text('+', Math.round((c1 + c2) / 2) - 2, sy + Math.floor(sz / 2) - 3, { color: '#ffffff' });
    if (small) { const mw = miniW(n1) + 5 + miniW(n2); mini(ui, n1, cx - Math.floor(mw / 2), ty + 1, R.hi); mini(ui, n2, cx - Math.floor(mw / 2) + miniW(n1) + 5, ty + 1, D.hi); }
    else { ui.text(n1, nx, ty, { color: R.hi }); ui.text(n2, nx + w1 + gap, ty, { color: D.hi }); }
    return;
  }
  const label = kind === 'grow' ? String(def.name).toUpperCase() : n1; const sx = cx - Math.floor(sz / 2);
  sigil(ui, def.res, sx, sy, { scale: sc });
  if (kind === 'crown') for (const s of [-1, 1]) icon(ui, 'crown', cx + s * (Math.floor(sz / 2) + 11), sy + Math.floor(sz / 2), CROWN, { center: true });
  if (kind === 'grow') for (const s of [-1, 1]) arrowUp(ui, cx + s * (Math.floor(sz / 2) + 10), sy + Math.floor(sz / 2) - 5, R.hi, o.t || 0, o.calm);
  if (ui.measure(label) <= w - 4) ui.text(label, cx, ty, { align: 'center', color: R.hi }); else mini(ui, label, cx, ty + 1, R.hi, { align: 'center' });
}
// two chevrons that climb, slowly: this one makes what you hold stronger
function arrowUp(ui, cx, y, col, t, calm) {
  const p = calm ? 0 : Math.floor(t * 2.4) % 3; for (let k = 0; k < 2; k++) for (let i = 0; i < 4; i++) { const c = mix(col, '#000000', k ? 0.45 : 0.1); ui.rect(cx - i, y + k * 5 + i + 1 - (p === 1 ? 1 : 0), 1, 2, c); ui.rect(cx + i, y + k * 5 + i + 1 - (p === 1 ? 1 : 0), 1, 2, c); }
}
// The card of an offer at (x, y), laid out by cardLayout. o: { t, hot 0..1 (chosen), won 0..1 (a GROW card taken: its pips fill in), calm }
export function drawBoonCard(ui, offer, x, y, L, o = {}) {
  const def = defOf(offer); const { w, h } = L; const kind = offer.grow ? 'grow' : def.kind || 'boon'; const R = resOf(def.res); const hot = o.hot || 0; const cx = x + Math.floor(w / 2);
  const D = kind === 'duo' && def.duo ? resOf(def.duo.find((r) => r !== def.res) || def.duo[1]) : null;
  iron(ui, x, y, w, h, { fill: kind === 'grow' ? mix('#10131a', R.col, 0.1) : '#10131a', edge: PAL.iron3, sheen: false });
  head(ui, { ...def, kind }, x + 1, y + 1, w - 2, L, o);
  // the frame says what is special: gold for a crown, both colours for a duo; chosen: a second, bright line
  const frame = (i, a, b) => { const X = x - i, Y = y - i, W = w + i * 2, H = h + i * 2, m = Math.floor(W / 2); ui.rect(X + 1, Y, m - 1, 1, a); ui.rect(X + m, Y, W - m - 1, 1, b); ui.rect(X + 1, Y + H - 1, m - 1, 1, a); ui.rect(X + m, Y + H - 1, W - m - 1, 1, b); ui.rect(X, Y + 1, 1, H - 2, a); ui.rect(X + W - 1, Y + 1, 1, H - 2, b); };
  if (kind === 'crown') frame(0, CROWN, CROWN); else if (D) frame(0, R.col, D.col);
  if (hot > 0.05) alpha(ui, hot, () => { frame(0, PAL.candleHi, PAL.candleHi); frame(1, PAL.candle, PAL.candle); });
  if (kind === 'grow') { growRows(ui, offer, x, y, L, o); return; }
  // ---- the name, and the move it changes
  const nameL = lines(ui, def.name, L.iw, L.nameN); let ty = y + L.yName + Math.floor((L.nameN - nameL.length) * 4.5); for (const l of nameL) { ui.text(l, cx, ty, { align: 'center', color: kind === 'crown' ? PAL.goldHi : '#ffffff' }); ty += 9; }
  const slot = SLOT[def.slot] || SLOT.passive; const sx = cx - Math.floor((ui.measure(slot) + 10) / 2); ty = y + L.ySlot; icon(ui, def.slot in SLOT ? def.slot : 'passive', sx, ty, R.hi, { outline: false }); ui.text(slot, sx + 10, ty, { color: R.hi, shadow: false });
  // ---- what it does
  ty = y + L.yText; for (const l of sayLines(ui, offer, L.iw, L.textMax)) { numbered(ui, l, cx, ty, { align: 'center', color: PAL.text }); ty += L.lh; }
  // ---- what it opens, and its level
  const nx = opensNext(offer); if (nx) ui.text(nx, cx, y + L.yNext, { align: 'center', color: R.hi, shadow: false });
  const lw = ui.measure('LEVEL') + 6 + pipsW(); const lx = cx - Math.floor(lw / 2); ui.text('LEVEL', lx, y + L.yFoot, { color: PAL.dim, shadow: false }); pips(ui, lx + lw - pipsW(), y + L.yFoot, levelOf(offer.rarity));
}
// a GROW card's body: each boon that rises, with the pips it has and the ones it gains; at most four, then how many more
const growNeed = (n) => 2 + (n > 4 ? 10 : 0) + Math.min(4, n) * 17;
function growRows(ui, offer, x, y, L, o) {
  const list = offer.list || []; const cx = x + Math.floor(L.w / 2); const more = list.length > 4 ? list.length - 4 : 0; const show = list.slice(0, 4);
  const y0 = y + L.band + 2, H = L.h - L.band - 3, foot = more ? 10 : 0; const step = clamp(Math.floor((H - foot) / Math.max(1, show.length)), 16, 27); let ty = y0 + Math.floor((H - foot - step * show.length) / 2) + Math.floor((step - 16) / 2);
  show.forEach((b, i) => {
    const nm = String(b.name).toUpperCase(); ui.text(ui.measure(nm) <= L.w - 4 ? nm : dots(ui, nm, L.w - 4), cx, ty, { align: 'center', color: '#ffffff', shadow: false });
    pips(ui, cx - Math.floor(pipsW() / 2), ty + 9, levelOf(b.from), { to: levelOf(b.to), won: ease.out(clamp((o.won || 0) * 1.6 - i * 0.15)) }); ty += step;
  });
  if (more) ui.text('+' + more + ' MORE', cx, y + L.h - 10, { align: 'center', color: PAL.soft, shadow: false }); // PROPOSAL
}
