// The game: the roguelite run (docs/RUN_DESIGN.md). Title, the warden select and talents, the Old Road (the
// tutorial duel on the first run), the route map, and each node: an area (its variant, its boss), an event, a
// shrine (the solitary Haven), the merchant, a trial, a quest; a boon of three after each cleared fight; death
// ends the run, then its summary. Owns the World (simulation) and turns its events into effects. The run's
// rules are pure (run.js); the menus are screen objects (E's js/ui, plain stand-ins until they land).
import { CALM } from '../engine/calm.js';
import { VERSION, TEST_BUILD } from '../version.js';
import * as THREE from '../../vendor/three.module.min.js';
import { World, angTo } from './sim.js';
import { buildLevel, K } from '../world/level.js';
import { CREDITS, ACT_OF, ROAD_GOES_ON } from './story.js';
import { Cutscene, drawLineBox, drawNameCard } from './cutscene.js';
import { buildVista, STAND } from '../world/vista.js';
import { takePortrait, takeBossPortrait } from '../actors/photo.js';
import { CAMERA } from '../ui/portraits.js';
import { SCENES, AFTER_BOSS, BEFORE_BOSS, ON_ENTER, STAGE } from './scenes/index.js';
const RECRUIT_OF = { 'recruit.kestrel': 'kestrel', 'recruit.hollis': 'hollis', 'recruit.wren': 'wren' }; // a meeting is skipped when its warden is the lead
import { BOSS_LINES } from './scenes/lines.js';
import { RETURN_LINES } from './lore.js';
import { SPEAKERS, WARDENS } from './scenes/cast.js';
import * as B4 from './bosses4.js'; // bossEntrance(type): the bosses' entrances
import { shared } from '../engine/materials.js';
import { COL } from '../engine/ui.js';
import { setTargetHeight, setDetail } from '../engine/renderer.js';
import LEVELS from '../world/levels/index.js';
import { makeAutoplay } from './autoplay.js';
import { BOSS_AI } from './ai.js';
import { BOSS_AI2, BOSSES2 } from './bosses2.js';
import { regFrame, regEvent } from '../engine/fx_register.js'; // the First Shepherd's register: names, rows, the weight, the fold
import './content.js'; // add-on content (Acts IV-VI, interludes): self-registering modules
import { FOES, BOSSES } from './defs.js';
import { UNITS } from './units.js';
import { HEROES, HERO_ORDER, heroStats, AFFIX_LIST, RELICS, ECHOES, WEAPONS, armorName, ARMOR_DESC } from './heroes.js';
import { noteKill, noteSeen, trueEndingReady } from './progress.js';
import {
  freshMeta, upgradeMeta, migrateSave, newRun, nextNodes, enterNode, completeNode, advanceAct, actOver, currentNode, endRun, statSave, applyRunStats,
  merchantStock, buyItem, healRun, roadRes, shrineHeal, priceK, towerLevel, buyTower, toggleTalent, availableTalents, masteryOf, matchXp, talentsOf, towerAffordable,
  rngOf, hashSeed, AREA_NAMES, AREA_BOSS, AREA_TIER, RUN_VERSION, TOWER, curseMod,
  ACTS, actRoman, setPlayable, roadEnd, actUnlocked, actPlayable, foeScale, bossScale, crowdChance, bossHealFrac, lampHealFrac, arrivalFloor, emberMul, eliteChance, notePace, paceMul,
  boonChoices, tollMods, runToll, DIFF, TOLLS, miniPlan, miniScale, buildMap, EXPEDITION_ACT, EXPEDITIONS, expeditionOf, placeName, isActBoss, openHunt,
} from './run.js';
import { SEVEN, onSeven, roadBoss, HUNTS, isSide, huntDef, findClues, CLUES, CLUE_KIND, AUTHORITIES, authorityBeaten, bankFall, bossName, firmament, ROAD_PAGES, thinned } from './firmament.js'; // the new road: THE SEVENFOLD PRISON
import { Duel } from './tutorial.js';
import { WEAPON_FX } from '../actors/arms.js';
import { Haven } from './haven.js';
import { Platform } from '../platform/index.js';
import { planReminders, openTarget, titleCase, CATEGORIES as REMIND_CATS } from './reminders.js';
import { rewardedOffer } from '../platform/policy.js';
import { ADS } from '../platform/config.js';
import { wornLook, looksFor } from './looks.js';
import { productById, regaliaProduct } from '../platform/catalog.js';
import { challengeUnlocks, CHALLENGES } from './challenges.js';
import { masteryLevel } from './run.js';
import { TRAIT_ALIAS } from './sim_traits.js';
import { CoopSession } from '../net/session.js';
import { dailyKey, dailySeed, dailyCurse, dailyScore, dailyInfo, recordDaily } from './daily.js';
import { CURSES } from './events.js';
import { RIVAL, rivalComes, rivalScale, rivalStyle, rivalLine, rivalWon, rivalFell, rivalMet, rivalLearn, rivalOf } from './rival.js';
import { makeTransport } from '../net/transport.js';
import { apply as netApply, interp as netInterp } from '../net/codec.js';
import { heroColour as heroColourOf } from '../ui/portraits.js';
const COOP_LEVEL = 'market'; // the co-op expedition's area (Lantern Row and Mother Tallow): PROPOSAL
import { buildHaven } from '../world/haven.js';

// PIXELS: how fine the place is drawn (detail 2: twice as fine as the menus), how tall the picture is, how often the moon's shadows are redrawn
const QUALITY = [{ label: 'SHARP', h: 200, detail: 2, shadow: 1 }, { label: 'BALANCED', h: 200, detail: 1, shadow: 2 }, { label: 'FAST', h: 150, detail: 1, shadow: 0 }];
const BUTTONS = [1.15, 1.3, 1.5]; // touch button sizes (ui.touchScale)
const BUTTON_LABEL = { 1.15: 'SMALL', 1.3: 'MEDIUM', 1.5: 'LARGE' };
const ABILITY_MODES = [{ id: 'attack', label: 'ON ATTACK' }, { id: 'auto', label: 'AUTO' }];
const PRIVACY_URL = ''; // the game's privacy policy (a public web page): set it before the store listing goes public
const OWN = TEST_BUILD ? 'bellmourn-test' : 'bellmourn'; // (the test page never touches the real game's save)
const SAVE_KEY = OWN + '.save.v2', SET_KEY = OWN + '.settings.v1', META_KEY = OWN + '.meta.v3', RUN_KEY = OWN + '.run.v3';
const RUN_KEY7 = OWN + '.run.v4'; // a run on the new road: version 25 and before do not know its maps, so the two never share a key
const runKey = (run) => (onSeven(run) ? RUN_KEY7 : RUN_KEY);
function load(key) { try { return JSON.parse(localStorage.getItem(key)); } catch (e) { return null; } }
function store(key, v) { try { localStorage.setItem(key, JSON.stringify(v)); } catch (e) { /* private mode */ } }
const loadRun = (r) => (r && r.v === RUN_VERSION && r.map && Array.isArray(r.map.nodes) && HEROES[r.hero] && !r.over ? r : null);
const hit = (r, p) => r && p.x >= r.x && p.x <= r.x + r.w && p.y >= r.y && p.y <= r.y + r.h;
const inZone = (e, z) => e && e.x >= z[0] && e.x <= z[2] && e.z >= z[1] && e.z <= z[3];
const NO_INPUT = { mx: 0, mz: 0 };
const RAR = ['common', 'rare', 'epic', 'legendary']; const rarN = (r) => Math.max(0, RAR.indexOf(r));
const elName = (res) => { const R = OPT.boons && OPT.boons.RES && OPT.boons.RES[res]; return R ? R.name : String(res || '').toUpperCase(); };
function fit(ui, s, w) { s = String(s); if (ui.measure(s) <= w) return s; while (s.length > 1 && ui.measure(s + '.') > w) s = s.slice(0, -1); return s + '.'; }
// a foe or boss type the simulation knows (a region may name units still being built: those are skipped,
// with a warning, rather than stopping the game)
const knownFoe = (t) => !!(FOES[t] || UNITS[t]);
const knownBoss = (t) => !!(BOSSES[t] || BOSSES2[t]);
const warned = new Set();
const knownOrWarn = (f) => { if (knownFoe(f.t)) return true; if (!warned.has(f.t)) { warned.add(f.t); console.warn('bellmourn: unknown foe type skipped: ' + f.t); } return false; };
const D_SOUNDS = { iai: ['slashA', 1], sheathe: ['clang', 0.5], stillness: ['toll', 0.35], counter: ['parry', 1], stutter: ['vanish', 0.5], laugh: ['roar', 0.4], lightsOut: ['vanish', 0.9], lightsOn: ['lamp', 0.8],
  masquerade: ['vanish', 0.8], unmasked: ['clang', 0.9], mimic: ['vanish', 0.6], scare: ['roar', 0.8], climb: ['step', 0.6], dropWarn: ['tele', 1.2], flicker: ['lamp', 0.4], tide: ['splash', 1], shellBreak: ['hitHeavy', 1],
  shellUp: ['clang', 0.8], clawStuck: ['boom', 0.8], brood: ['rise', 0.7], cageFall: ['gate', 1], chains: ['clang', 0.6], gibbet: ['gate', 0.7], harden: ['clang', 0.7], snuff: ['vanish', 0.6], relight: ['fire', 0.8],
  pyreRings: ['fire', 1], crucify: ['clang', 1], nova: ['boom', 1], pillar: ['fire', 0.9], pillarEnd: ['fire', 0.4], gust: ['dash', 0.8], allyArrive: ['bigBell', 0.6], choir: ['toll', 0.6], pin: ['clang', 0.8] };
const LAMP_REACH = 3.5, LAMP_CLEAR = 12, LAMP_HEAL = 0.2; // metres; an old lamp heals this much of the max health, once

// ------------------------------------------------------------------ the other owners' modules
// Loaded when present; every use is guarded, so the run plays (with stand-ins) while they are being built.
// B: boons.js (offerBoons, addBoon, upgradeBoon, boonMods); C: events.js, variants.js, quests.js; D: bosses5.js
// (bossPool), allies.js (allyEntrance), challenges.js (trackChallenges); E: the screens in js/ui.
const OPT = {};
const OPTIONAL = { boons: './boons.js', events: './events.js', variants: './variants.js', quests: './quests.js', bosses5: './bosses5.js', allies: './allies.js', challenges: './challenges.js', screens: '../ui/index.js' };
async function loadOptional() {
  await Promise.all(Object.entries(OPTIONAL).map(async ([k, p]) => { try { OPT[k] = await import(p); } catch (e) { OPT[k] = null; if (!/Failed to fetch|Importing a module script failed|find module/i.test(String(e && e.message))) console.error('bellmourn: ' + p + ' failed to load', e); } }));
}
const bossLines = (t) => BOSS_LINES[t] || (OPT.bosses5 && OPT.bosses5.BOSS_LINES5 && OPT.bosses5.BOSS_LINES5[t]) || null;
// a boss tied to the Bell or the Wheel, felled in an earlier run of this save, half-remembers it (lore.js)
const introLine = (t, meta) => { const BL = bossLines(t); const back = RETURN_LINES[t] && meta && meta.codex && meta.codex.bosses && (meta.codex.bosses[t] | 0) > 0; return back ? { ...(BL || {}), intro: RETURN_LINES[t] } : BL; };
const speaker = (t) => SPEAKERS[t] || (OPT.bosses5 && OPT.bosses5.SPEAKERS5 && OPT.bosses5.SPEAKERS5[t]) || {};
const lockedOf = (meta) => { const f = OPT.challenges && OPT.challenges.lockedBoons; try { return f ? f(meta) || [] : []; } catch (e) { return []; } };
const opt = (mod, name) => (OPT[mod] && typeof OPT[mod][name] === 'function' ? OPT[mod][name] : null);
// E's screen class by name (from js/ui/index.js), else the plain stand-in
function screenClass(name) { const S = OPT.screens; const C = S && (S[name] || (S.SCREENS && S.SCREENS[name])); return typeof C === 'function' ? C : MiniScreen; }

// ------------------------------------------------------------------ stand-in screens
// A plain menu for any screen E has not delivered: a title, a few lines and big buttons. Same interface as
// E's screens. PROPOSAL: every text in SPECS.
const SPECS = {
  SelectScreen: (g, d, h) => ({ title: 'CHOOSE YOUR WARDEN', lines: ['A RUN IS ONE WARDEN, TO THE END.', 'SHARDS: ' + (d.meta.shards | 0) + '   RUNS: ' + (d.meta.runs | 0)],
    items: [...Object.keys(HEROES).map((id) => { const ok = (d.meta.unlocked || []).includes(id); return { label: HEROES[id].name, sub: ok ? 'MASTERY ' + masteryOf(d.meta, id).level : 'LOCKED', disabled: !ok, on: () => h.choose(id), hover: () => h.preview && h.preview(id) }; }),
      { label: 'BELL TOWER', on: () => h.tower() }, { label: 'CHALLENGES', on: () => h.challenges() }, { label: 'CODEX', on: () => h.codex() }, { label: '< BACK', on: () => h.back && h.back() }] }),
  TalentScreen: (g, d, h) => { const M = masteryOf(d.meta, d.hero); return { title: HEROES[d.hero].name + ': TRAITS', lines: ['MASTERY ' + M.level + '. PICK UP TO ' + (M.level >= 6 ? 3 : (M.level >= 2 ? 2 : 1)) + '.'],
    items: [...availableTalents(d.meta, d.hero).map((t) => ({ label: (M.talents.includes(t.id) ? '* ' : '') + t.name, sub: t.locked ? 'MASTERY ' + t.level : t.desc, disabled: t.locked, on: () => h.pick(t.id) })), { label: 'BEGIN THE RUN', on: () => h.start() }, { label: '< BACK', on: () => h.back && h.back() }] }; },
  TowerScreen: (g, d, h) => ({ title: 'THE BELL TOWER', lines: ['BELL SHARDS: ' + (d.meta.shards | 0)],
    items: [...TOWER_LIST().map((t) => ({ label: t.name + ' ' + towerLevel(d.meta, t.id) + '/' + t.max, sub: towerLevel(d.meta, t.id) >= t.max ? 'BUILT' : t.desc + ' ' + t.cost[towerLevel(d.meta, t.id)] + ' SHARDS', on: () => h.buy(t.id) })), { label: '< BACK', on: () => h.back() }] }),
  ChallengesScreen: (g, d, h) => { const CH = (OPT.challenges && OPT.challenges.CHALLENGES) || []; const list = Array.isArray(CH) ? CH : Object.values(CH); return { title: 'CHALLENGES', lines: list.length ? list.slice(0, 8).map((c) => ((d.meta.done || []).includes(c.id) ? 'DONE  ' : '      ') + String(c.title || c.id).toUpperCase()) : ['NO CHALLENGES YET.'], items: [{ label: '< BACK', on: () => h.back() }] }; },
  CodexScreen: (g, d, h) => ({ title: 'THE CODEX', lines: ['FOES MET: ' + Object.keys(d.meta.codex.foes || {}).length, 'BOSSES FELLED: ' + Object.keys(d.meta.codex.bosses || {}).length, 'BOONS FOUND: ' + Object.keys(d.meta.codex.boons || {}).length, 'ECHOES HEARD: ' + Object.keys(d.meta.codex.echoes || {}).length, 'ENDINGS: ' + ((d.meta.codex.endings || []).join(', ') || 'NONE').toUpperCase()], items: [{ label: '< BACK', on: () => h.back() }] }),
  MapScreen: (g, d, h) => { const run = d.run; const nx = nextNodes(run); return { title: (d.map.head || 'ACT ' + actRoman(run.act)) + ': ' + (d.map.name || ''), lines: ['HEALTH ' + (run.hp ?? '-') + '/' + (run.maxHp ?? '-') + '   EMBERS ' + run.embers + '   TONICS ' + (run.tonics ?? '-') + '   BOONS ' + run.boons.length, 'WHERE NEXT?'],
    items: nx.map((n) => ({ label: n.label + (n.cond ? ' (' + n.cond + ')' : ''), sub: n.kind === 'area' || n.kind === 'boss' ? (n.kind === 'boss' ? 'THE ACT\'S END' : 'AN AREA') : n.kind.toUpperCase(), on: () => h.pick(n.id) })) }; },
  BoonScreen: (g, d, h) => ({ title: 'CHOOSE A BOON', lines: ['TAKE ONE.'], items: [...(d.offers || []).map((o) => ({ label: ((o.def && o.def.name) || o.id) + (o.grow ? '' : ' (LEVEL ' + (rarN(o.rarity) + 1) + ')'), sub: (o.def && o.def.desc) || '', on: () => h.pick(o.id) })), (d.run.rerolls | 0) > 0 ? { label: 'REROLL (' + d.run.rerolls + ')', on: () => h.reroll() } : null].filter(Boolean) }),
  EventScreen: (g, d, h) => ({ title: String(d.event.title || 'AN EVENT').toUpperCase(), lines: [String(d.event.text || '').toUpperCase()], items: (d.event.choices || []).map((c, i) => ({ label: String(c.label).toUpperCase(), sub: [c.cost && Object.entries(c.cost).map(([k, v]) => '-' + v + ' ' + k.toUpperCase()).join(' '), c.risk ? String(c.risk).toUpperCase() : ''].filter(Boolean).join('  '), disabled: !!c.disabled, on: () => h.choose(i) })) }),
  ShrineScreen: (g, d, h) => { const run = d.run; const done = !!d.done; return { title: 'A PLACE TO REST', lines: ['CHOOSE ONE.', 'HEALTH ' + run.hp + '/' + run.maxHp], items: [{ label: 'REST', sub: '+' + (d.heal | 0) + ' HEALTH AND A TONIC', disabled: done, on: () => h.rest() },
    ...(d.grow || []).slice(0, 4).map((x) => ({ label: 'GROW ' + elName(x.res), sub: x.n + (x.n === 1 ? ' BOON GETS' : ' BOONS GET') + ' STRONGER', disabled: done, on: () => h.grow(x.res) })), { label: 'LEAVE', on: () => h.leave() }] }; },
  MerchantScreen: (g, d, h) => ({ title: 'THE MERCHANT', lines: ['EMBERS: ' + d.run.embers], items: [...d.stock.map((it) => ({ label: it.name, sub: it.price + ' EMBERS  ' + it.desc, disabled: (d.run.bought || []).includes(it.id) && it.kind !== 'tonic', on: () => h.buy(it) })), { label: 'LEAVE', on: () => h.leave() }] }),
  SummaryScreen: (g, d, h) => ({ title: 'THE RUN IS OVER', lines: (d.summary.lines || []), items: [{ label: 'BACK TO THE TITLE', on: () => h.done() }] }),
};
const TOWER_LIST = () => TOWER;
export { finishResult };
export class MiniScreen {
  constructor(game, name) { this.g = game; this.name = name; this.sel = 0; this.t = 0; this.rects = []; this.scroll = 0; }
  open(data, handlers) { this.data = data; this.h = handlers; this.result = null; this.t = 0; }
  spec() { const f = SPECS[this.name]; try { return f ? f(this.g, this.data || {}, this.h || {}) : { title: this.name, lines: [], items: [{ label: 'BACK', on: () => (this.h.back || this.h.done || this.h.leave || (() => {}))() }] }; } catch (e) { console.error(e); return { title: this.name, lines: [], items: [] }; } }
  showResult(lines, onDone) { this.result = { lines: lines || [], done: onDone }; this.t = 0; }
  update(dt, inp) {
    this.t += dt; const g = this.g;
    if (this.result) { if (this.t > 0.4 && (inp.confirm || inp.taps.length || inp.attackPressed)) { const r = this.result; this.result = null; g.sound.play('uiOk'); if (r.done) r.done(); } return; }
    const items = this.spec().items || []; const n = items.length; if (!n) return;
    if (inp.up) { this.sel = (this.sel + n - 1) % n; g.sound.play('ui'); }
    if (inp.down) { this.sel = (this.sel + 1) % n; g.sound.play('ui'); }
    let pick = inp.confirm && this.t > 0.2 ? this.sel : -1;
    for (const tp of inp.taps) for (const r of this.rects) if (hit(r, tp)) { this.sel = r.i; pick = r.i; }
    this.sel = Math.min(this.sel, n - 1); const it = items[this.sel]; if (it && it.hover && this.lastHover !== this.sel) { this.lastHover = this.sel; it.hover(); }
    if (pick >= 0 && items[pick] && !items[pick].disabled && this.t > 0.15) { const f = items[pick].on; if (f) f(); }
    if (inp.back && this.t > 0.2) { const b = this.h && (this.h.back || this.h.leave); if (b) b(); }
  }
  // the shrine's stand-in sits on the right half, beside the kneeling warden; the others cover the screen
  layout(ui) { return this.name === 'ShrineScreen' ? { freeX0: Math.round(ui.safe.l), freeX1: Math.round(ui.w * 0.5) } : { freeX0: 0, freeX1: ui.w }; }
  draw(ui) {
    const half = this.name === 'ShrineScreen'; const H = ui.h; const sl0 = Math.round(ui.safe.l), sr = Math.round(ui.safe.r);
    const X0 = half ? Math.round(ui.w * 0.5) : 0; const W = ui.w - X0; const cxm = X0 + W / 2; const sl = half ? 0 : sl0;
    if (half) ui.rect(X0, 0, W, H, 'rgba(6,7,10,0.72)'); else ui.veil(0.78);
    const sp = this.spec(); let y = 6;
    ui.text(fit(ui, sp.title || '', W - 20), cxm, y, { align: 'center', scale: ui.measure(sp.title || '', 2) < W - 30 ? 2 : 1, color: COL.gold }); y += 17;
    if (this.result) { for (const l of this.result.lines) for (const w of ui.wrap(String(l).toUpperCase(), W - 40)) { ui.text(w, cxm, y, { align: 'center', color: COL.text }); y += 10; } if (this.t > 0.4) ui.text(g_tap(this.g), cxm, H - 14, { align: 'center', color: COL.dim }); this.rects = []; return; }
    for (const l of sp.lines || []) for (const w of ui.wrap(String(l), W - 40).slice(0, 3)) { ui.text(w, cxm, y, { align: 'center', color: COL.dim, shadow: false }); y += 9; }
    y += 3; const items = sp.items || []; const n = items.length; const cols = n > 6 && !half ? 2 : 1; const per = Math.ceil(n / cols);
    const gap = 3; const bh = Math.max(14, Math.min(24, Math.floor((H - y - 4 - gap * (per - 1)) / per))); const use = W - sl - sr - 16; const bw = cols === 1 ? Math.min(300, use) : Math.floor((use - 6) / 2);
    const x0 = Math.round(X0 + sl + 8 + (use - (bw * cols + (cols - 1) * 6)) / 2); this.rects = [];
    items.forEach((it, i) => { const c = Math.floor(i / per), k = i % per; const x = x0 + c * (bw + 6), yy = y + k * (bh + gap);
      const r = ui.button(x, yy, bw, bh, fit(ui, it.label, bw - 12), { sel: i === this.sel, align: 'left', disabled: it.disabled, sub: bh >= 19 && it.sub ? fit(ui, it.sub, bw - 12) : undefined, color: it.disabled ? '#7a7266' : undefined }); this.rects.push({ ...r, i }); });
  }
  close() {}
}
// a screen showing an outcome (EventScreen.showResult): go on as CONTINUE would (E keeps onDone, the stand-in done)
function finishResult(scr) {
  const r = scr && scr.result; if (!r) return false;
  const f = typeof r.onDone === 'function' ? r.onDone : (typeof r.done === 'function' ? r.done : null); if (!f) return false;
  if (typeof r.onDone === 'function') { r.onDone = null; r.done = true; } else scr.result = null;
  f(); return true;
}
const g_tap = (g) => (g.inputMode === 'touch' ? 'TAP TO GO ON' : 'ENTER TO GO ON');
// an event when C's events are not in yet: a stranger by a fire (PROPOSAL)
function fallbackEvent(run) {
  return { id: 'fallback.fire', fallback: true, title: 'A STRANGER BY A FIRE', text: 'A HOODED FIGURE WARMS ITS HANDS. IT OFFERS YOU THE FIRE, OR A FEW EMBERS FOR THE ROAD.',
    choices: [{ label: 'SIT BY THE FIRE', risk: 'HEAL 20%' }, { label: 'TAKE THE EMBERS', risk: '+30 EMBERS' }],
    resolve: (r, i) => (i === 0 ? { lines: ['THE WARMTH STAYS WITH YOU.'], changes: { hp: Math.round((r.maxHp || 100) * 0.2) } } : { lines: ['THE EMBERS ARE STILL WARM.'], changes: { embers: 30 } }) };
}

export class Game {
  constructor(sys) {
    Object.assign(this, sys); // r, atmos, fx, view, ui, input, sound
    // the permanent save (meta v3; the old v2 save migrates once) and the run in progress, if any
    this.meta = upgradeMeta(load(META_KEY)) || (load(SAVE_KEY) ? migrateSave(load(SAVE_KEY)) : freshMeta()); store(META_KEY, this.meta);
    this.run = this.storedRun();
    this.settings = { sound: true, music: 0.55, shake: true, quality: 0, touchScale: 1.3, abilityMode: 'attack', numbers: true, haptics: true, ...(load(SET_KEY) || {}), ...(this.meta.settings || {}) }; CALM.on = !!this.settings.calm;
    if (!BUTTONS.includes(this.settings.touchScale)) this.settings.touchScale = 1.3;
    if (!ABILITY_MODES.some((m) => m.id === this.settings.abilityMode)) this.settings.abilityMode = 'attack';
    this.applyQuality();
    this.ui.touchScale = this.settings.touchScale;
    this.sound.on = this.settings.sound; this.sound.musicVol = this.settings.music;
    this.state = 'boot'; this.t = 0; this.stateT = 0; this.sel = 0; this.camFocus = new THREE.Vector3(); this.zoom = 1;
    this.level = null; this.world = null; this.card = null; this.timers = []; this.token = 0;
    this.syncSave(); this.embersShown = this.run ? this.run.embers : 0;
    this.rand = Math.random; this.flares = []; this.inHaven = false; this.haven = null; this.groundAt = null; this.screen = null;
    this.atmos.onThunder = (k) => this.sound.play('thunder', { delay: 0.3 + Math.random() * 0.9, vol: k, big: k > 0.9 });
  }

  // timers run on the frame clock and die with the level they were made in
  after(sec, fn) { this.timers.push({ t: sec, fn, token: this.token }); }
  _timers(dt) { const due = []; for (const tm of this.timers) { tm.t -= dt; if (tm.t <= 0) due.push(tm); } this.timers = this.timers.filter((tm) => tm.t > 0); for (const tm of due) if (tm.token === this.token) tm.fn(); }

  // ------------------------------------------------------------------ levels
  // ------------------------------------------------------------------ the run's warden
  // The warden's stats in this run: the level and weapon for the depth reached (run.js statSave), talents and
  // the Bell Tower (applyRunStats), the boons (B's boonMods, handed to the sim as stats.boons).
  heroStats(heroId) {
    const run = this.run || this.titleRun(heroId); const id = heroId || run.hero;
    const base = heroStats(statSave(run.hero === id ? run : { ...run, hero: id }, this.meta), id);
    const s = applyRunStats(base, run.hero === id ? run : { ...run, hero: id, talents: [] }, this.meta);
    const bm = opt('boons', 'boonMods'); if (bm && this.run && run.hero === id) { try { s.boons = bm(this.run); } catch (e) { console.error('bellmourn: boonMods', e); } }
    s.lookId = this.previewLook && this.previewLook.hero === id ? this.previewLook.id : this.lookOf(id); // the wardrobe (looks.js)
    return s;
  }
  // the wardrobe: the colours the challenges have given a warden, and the look they wear (owned, else their own)
  freeLooks(heroId) { try { return (challengeUnlocks(this.meta).colours || {})[heroId] || []; } catch (e) { return []; } }
  owns(ent) { return !!(Platform.store && Platform.store.owns(ent)); }
  lookOf(heroId) { return wornLook(heroId, (this.meta.looks || {})[heroId], this.freeLooks(heroId), (e) => this.owns(e)); }
  setLook(heroId, lookId) { this.meta.looks = { ...(this.meta.looks || {}), [heroId]: lookId }; this.persistMeta(); }
  // what the store owns changed (a purchase, a restore, a refund): the warden on screen is dressed again
  onPlatformChange() {
    const w = this.world, h = w && w.hero; if (!h || !h.stats) return; const want = this.heroStats(h.heroId).lookId; if (h.stats.lookId === want) return;
    if (this.state === 'play' && this.run) this.refreshHero(); else if (this.levelId === 'gate') this.titleScene(h.heroId, w.ents.length <= 1);
  }
  // a run-shaped stand-in for the title and the select screen (no run in progress)
  titleRun(heroId) { const id = heroId || (this.meta && this.meta.lastHero) || 'warden'; return { hero: HEROES[id] ? id : 'warden', tier: 0, talents: [], boons: [], echoes: [], relics: [], curses: [], weapon: null, flags: {}, embers: 0, mercy: 0 }; }
  // the old-style save the cutscenes, the HUD and heroes.heroStats read (built from the run and meta)
  syncSave() {
    const run = this.run || this.titleRun();
    const s = statSave(run, this.meta); const prev = this.save || {};
    s.flags = run.flags || (run.flags = {}); s.choice = run.choice || prev.choice || null; s.ending = prev.ending;
    this.save = s; return s;
  }

  // opts.def: the level as this run plays it (its variant applied, the run's tier, the boss drawn for it)
  async loadLevel(id, opts = {}) {
    const def = opts.def || LEVELS[id]; if (!def) throw new Error('no level ' + id);
    this.loading = true; this.token++; this.timers = [];
    if (this.level) { this.r.scene.remove(this.level.group); }
    this.view.clear(); this.fx.clear(); this.leaveHaven(); this.clearNotes(); this.groundAt = null; this.wheelWakes = false; this.bark = null; this.pendingScene = null;
    try { if (this.sound.setPalette) this.sound.setPalette((LEVELS[id] && LEVELS[id].palette) || ACT_OF(id) || 1); } catch (e) { /* */ } // the act's key and colour
    const L = await buildLevel(def);
    // lamps (a small heal, once) and chests are built by the game so they can change state
    const ctx = K.makeCtx(); L.lamps = (def.lamps || []).map((l) => ({ ...l, h: K.shrineLamp(ctx, l.x, l.z) }));
    L.chests = (def.items || []).map((it) => ({ ...it, h: K.chest(ctx, it.x, it.z, it.ry || 0) }));
    await K.finishCtx(ctx); L.group.add(ctx.group); L.solids.push(...ctx.solids); L.lights.push(...ctx.lights); L.anims.push(...L.chests.map((c) => c.h));
    const prog = this.nodeProg();
    for (const c of L.chests) if (prog.chests.includes(c.id)) { c.h.open = true; c.h.t = 1; c.h.lidPivot.rotation.x = -1.9; c.h.lock.visible = false; }
    for (const l of L.lamps) l.h.set(prog.lamps.includes(l.id)); // before setLevel: the light pool copies the lamps' state
    if (this.level && this.level !== L) this.r.scene.remove(this.level.group);
    this.r.scene.add(L.group); this.level = L; this.levelId = id;
    this.atmos.setLevel(def.ambience || {}, L.lights);
    this.sound.setRain(def.ambience?.rain ?? 1);
    this.r.post.dawn = 0;
    this.loading = false;
    if (opts.visualOnly) { // a co-op guest: the place without its people (the host's snapshots bring them)
      this.world = new World({ solids: L.solids, bounds: def.bounds, seed: 5 }); this.encs = []; this.boss = null; this.bossState = 'done'; this.hints = []; this.touches = []; this.tutorial = null; this.flares = [];
      for (const [name, g] of Object.entries(L.marks)) if (g && g.set) { const o = (def.gatesOpen || []).includes(name); g.set(o); g.t = o ? 1 : 0; g.update(0.0001); }
      return;
    }
    this.spawnWorld(opts);
  }

  // elites appear more often deeper in
  _elite(tier, type) { if (type === 'rat' || this.levelId === 'prologue') return undefined; return Math.random() < 0.035 + tier * 0.022 ? AFFIX_LIST[Math.floor(Math.random() * AFFIX_LIST.length)] : undefined; }
  // how deep the run is: areas cleared so far. The road starts with plain foes; elites, elements and wanderers come later.
  runDepth() { const r = this.run; return r && r.stats && Array.isArray(r.stats.areas) ? r.stats.areas.length : 0; }
  // elites: none in the first two areas, then a chance that grows with depth (a level's own elite only once the run is under way)
  eliteFor(f, tier) { const d = this.runDepth(); if (this.levelId === 'prologue' || f.t === 'rat') return undefined; const c = eliteChance(this.run, d); if (c <= 0) return undefined; if (f.elite && Math.random() < Math.min(1, c * 5.5)) return f.elite; return Math.random() < c ? AFFIX_LIST[Math.floor(Math.random() * AFFIX_LIST.length)] : undefined; }
  // elemental foes: none at first, then more as the run goes on
  elementFor(f) { if (!f.element) return undefined; return Math.random() < Math.min(1, this.runDepth() * 0.18) ? f.element : undefined; }
  // loose foes spread out: no knot of three or more on one spot; moved within their own open space, clear of fights, the boss floor and the start
  spreadFoes(list) {
    const w = this.world, def = this.level.def; const [x0, z0, x1, z1] = def.bounds; const st = def.start;
    const zones = [...(this.encs || []).map((e) => e.zone), def.boss && def.boss.zone].filter(Boolean);
    const inZone = (x, z) => zones.some((q) => x >= Math.min(q[0], q[2]) - 1 && x <= Math.max(q[0], q[2]) + 1 && z >= Math.min(q[1], q[3]) - 1 && z <= Math.max(q[1], q[3]) + 1);
    for (const f of list) {
      if (!f || f.dead || f.boss) continue;
      if (list.filter((o) => o !== f && !o.dead && Math.hypot(o.x - f.x, o.z - f.z) < 2.2).length < 2) continue;
      for (let k = 0; k < 18; k++) {
        const a = Math.random() * Math.PI * 2, r = 3 + Math.random() * 8; const x = f.x + Math.sin(a) * r, z = f.z + Math.cos(a) * r;
        if (x < x0 + 1 || x > x1 - 1 || z < z0 + 1 || z > z1 - 1 || inZone(x, z) || Math.hypot(x - st.x, z - st.z) < 8) continue;
        if (w._blocked(x, z, (f.r || 0.5) + 0.2) || !w.clear(f, { x, z })) continue;
        if (list.some((o) => o !== f && !o.dead && Math.hypot(o.x - x, o.z - z) < 2.6)) continue;
        f.x = x; f.z = z; if (f.ai && f.ai.home) { f.ai.home.x = x; f.ai.home.z = z; } break;
      }
    }
  }
  // what this node has already done (kept in the run, so closing the app mid-area loses nothing won)
  nodeProg() { const run = this.run; const empty = { node: null, encs: [], boss: false, chests: [], lamps: [], touched: [] }; if (!run) return empty; if (!run.prog || run.prog.node !== run.at) run.prog = { ...empty, node: run.at }; if (!run.prog.touched) run.prog.touched = []; return run.prog; }

  // (Re)populate the level: the warden at the start with the run's health and tonics, foes, encounters
  // (those this node already won stay won).
  spawnWorld(opts = {}) {
    const def = this.level.def; const L = this.level; const run = this.run; const prog = this.nodeProg();
    this.view.clear(); this.fx.clear();
    const w = this.world = new World({ solids: L.solids, bounds: def.bounds, seed: run ? hashSeed(run.seed, run.at || 'road') % 100000 : 11, abilityMode: this.settings.abilityMode });
    w.abilityMode = this.settings.abilityMode; this.flares = [];
    // the base challenge and the depth (run.js foeScale): every foe is tougher, and every area cleared makes the
    // next ones tougher still; waves and summons too. The Tolls stack on it.
    if (run && this.levelId !== 'prologue') { const F = foeScale(run, this.runDepth()); const E = this.level.def.early; if (E) { F.hp *= E.hp; F.dmg *= E.dmg; } /* a last act's area met early (firmament.js thinned) */ const spawn = w.spawnFoe.bind(w); w.spawnFoe = (...a) => { const m = spawn(...a); if (m && !m.boss) { m.maxHp = Math.round(m.maxHp * F.hp); m.hp = Math.round(m.hp * F.hp); m.dmgMul = (m.dmgMul || 1) * F.dmg; } return m; }; }
    for (const [name, g] of Object.entries(L.marks)) if (g && g.set) { const startOpen = (def.gatesOpen || []).includes(name); g.set(startOpen); g.t = startOpen ? 1 : 0; g.update(0.0001); }
    let sx = def.start.x, sz = def.start.z, face = def.start.face ?? Math.PI;
    if (opts.at) { sx = opts.at.x; sz = opts.at.z; face = opts.at.face ?? face; }
    const hero = w.spawnHero(sx, sz, { ...this.heroStats(), face });
    this.fitRunHero(hero); this.gearCheck(hero);
    if (this.coop && this.coop.isHost && this.run && this.run.coop) this.coopSpawnPartners(w, hero);
    const tier = def.tier || 0;
    const loose = []; for (const f of (def.foes || []).filter(knownOrWarn)) { const m = w.spawnFoe(f.t, f.x, f.z, { tier: f.tier ?? tier, rise: false, face: f.face, elite: this.eliteFor(f, tier), element: this.elementFor(f), aggro: !!(f.wander && this.runDepth() >= 3) }); if (f.wander && this.runDepth() >= 3) { m.wander = true; m.ai.aggro = true; } loose.push(m); } // a wandering elite (C) comes looking for the warden
    this.encs = (def.encounters || []).map((e) => ({ ...e, state: prog.encs.includes(e.id) ? 'done' : 'idle', wave: -1, mine: [], delay: 0 }));
    for (const e of this.encs) {
      if (e.state === 'done') { for (const g of e.opens || []) this.gate(g, true, true); for (const g of e.gates || []) this.gate(g, true, true); continue; }
      if (e.waves[0] && e.waves[0].pre) { e.mine = e.waves[0].foes.filter(knownOrWarn).map((f) => w.spawnFoe(f.t, f.x, f.z, { tier: f.tier ?? tier, rise: false, face: f.face, elite: this.eliteFor(f, tier), element: this.elementFor(f) })); e.wave = 0; e.preSpawned = true; }
    }
    this.spreadFoes(loose);
    this.boss = null; this.bossState = prog.boss || !def.boss ? 'done' : 'idle';
    if (this.bossState === 'done' && def.boss) for (const g of def.boss.opens || []) this.gate(g, true, true);
    this.hints = (def.hints || []).map((h) => ({ ...h, shown: false }));
    // the variant's touches (C): a quest hint, a chained survivor, a cursed lamp: walked into, onHint() runs them
    this.touches = (def.touches || []).filter((t) => !(this.meta.hints || {})[t.id] && !this.nodeProg().touched.includes(t.id)).map((t) => ({ ...t, used: false }));
    this.tutorial = def.tutorial && this.duelOn ? new Duel(this) : null;
    // arrival grace: two seconds untouchable, and no foe strikes before the warden has found their feet
    hero.iframes = Math.max(hero.iframes || 0, 2.0); for (const f of w.foes()) if (f.ai) f.ai.cd = Math.max(f.ai.cd || 0, 2.5);
    this.camFocus.set(hero.x, 0, hero.z); this.r.focus.copy(this.camFocus);
    this.prompt = null; this.leaving = false; this.alliesCalled = false; this.allyEnts = [];
    this.planMinis();
  }
  // ---- the echoes of old bosses (ASCENT_DESIGN §5): from Act II on an area may field a returning boss with its
  // real moves, one stage and about 45% health (run.js miniPlan / miniScale). A level def's own stand where it
  // says (they wake when the warden comes near); the automatic ones join one of the area's fights.
  planMinis() {
    this.minis = []; this.miniLive = [];
    const run = this.run, n = this.node, def = this.level && this.level.def; if (!run || !n || !def || this.levelId === 'prologue' || !(n.kind === 'area' || n.kind === 'boss') || this.duelOn) return;
    const prog = this.nodeProg(); prog.minis = prog.minis || [];
    let plan = []; try { plan = miniPlan(run, this.meta, n, { encs: (this.encs || []).filter((e) => e.state !== 'done').map((e) => e.id), defMinis: def.minibosses || [], known: knownBoss, exclude: [def.boss && def.boss.type].filter(Boolean) }); } catch (err) { console.error('bellmourn: miniPlan', err); plan = []; }
    this.minis = plan.map((m, i) => ({ ...m, id: 'mini' + i, done: prog.minis.includes('mini' + i) })).filter((m) => !m.done);
    // the Hollow Warden (rival.js): he may join one of this area's fights, once a run
    try {
      const open = (this.encs || []).filter((e) => e.state !== 'done').map((e) => e.id).filter((id) => !this.minis.some((m) => m.enc === id));
      if (open.length && !prog.minis.includes('rival') && knownBoss(RIVAL.type) && !(def.boss && def.boss.type === RIVAL.type) && rivalComes(this.meta, run, n, rngOf(hashSeed(run.seed, n.id || n.area, 'rival')))) this.minis.push({ type: RIVAL.type, enc: open[open.length - 1], rival: true, id: 'rival' });
    } catch (err) { console.error('bellmourn: rival', err); }
  }
  minisStep() {
    const h = this.world && this.world.hero;
    // a safety net: an echo that stays hidden (burrowed, in the dark, in its shell) comes up after 10 s, and one
    // still standing after three minutes falls, so no fight (and no exit) can hang on an echo
    for (const b of this.miniLive || []) { if (b.dead) continue; const dt = 1 / 60; b.miniT = (b.miniT || 0) + dt; b.miniHid = (b.hidden || b.away) ? (b.miniHid || 0) + dt : 0;
      if (b.miniHid > 10) { b.hidden = false; b.away = false; b.iframes = 0; b.miniHid = 0; if (b.ai) { b.ai.dig = null; b.ai.chan = null; } b.state = 'idle'; }
      if (b.miniT > 180 && this.world) { b.hp = 0; this.world._kill(b, h || b, {}); }
      // what the Hollow Warden learnt: he waits out a dodge, or holds his blow against a raised guard
      if (b.rival && h && b.ai && ((b.rivalStyle === 'dash' && h.state === 'dash') || (b.rivalStyle === 'parry' && h.state === 'parry'))) b.ai.cd = Math.max(b.ai.cd || 0, 0.45); }
    if (!h || !this.minis || !this.minis.length) return;
    for (const m of this.minis) {
      if (m.spawned || m.done) continue;
      if (m.enc) { const e = (this.encs || []).find((x) => x.id === m.enc); if (e && e.state === 'active') { const z = e.zone; const p = this.miniSpot(h, z ? (z[0] + z[2]) / 2 : h.x, z ? (z[1] + z[3]) / 2 : h.z); const b = this.spawnMini(m, p.x, p.z); if (b) e.mine.push(b); } else if (e && e.state === 'done') m.done = true; }
      else if (m.x !== undefined && Math.hypot(h.x - m.x, h.z - m.z) < 9) this.spawnMini(m, m.x, m.z);
    }
  }
  // a clear spot for an echo: near the fight's heart, a few metres from the warden
  miniSpot(h, cx, cz) {
    const w = this.world; for (let k = 0; k < 24; k++) { const a = Math.random() * Math.PI * 2, r = 4.5 + Math.random() * 3; const x = (k < 12 ? cx : h.x) + Math.sin(a) * r, z = (k < 12 ? cz : h.z) + Math.cos(a) * r; if (Math.hypot(x - h.x, z - h.z) > 3.5 && !w._blocked(x, z, 1.2) && w.clear(h, { x, z })) return { x, z }; }
    return { x: cx, z: cz };
  }
  spawnMini(m, x, z) {
    m.spawned = true; const w = this.world; const tier = this.level.def.tier || 0; let b = null;
    try { const S = miniScale(this.run, m.type, tier); const RS = m.rival ? rivalScale(this.meta) : { hp: 1, dmg: 1 }; b = w.spawnBoss(m.type, x, z, { hpMul: S.hp * RS.hp, dmgMul: S.dmg * RS.dmg, mini: true }); } catch (err) { console.error('bellmourn: echo ' + m.type, err); m.done = true; return null; }
    b.mini = true; b.miniId = m.id; b.face = angTo(b, w.hero); b.iframes = 1.4; b.ai.cd = 1.8; b.ai.aggro = true; this.miniLive.push(b);
    if (m.rival) { // the Hollow Warden: his own name and colour, what he has learnt, his line
      const line = rivalLine(this.meta); b.rival = true; b.def = { ...b.def, name: RIVAL.name, title: 'RANK ' + ((rivalOf(this.meta).rank | 0) + 1) }; b.tintHex = RIVAL.tint; b.rivalStyle = rivalStyle(this.meta);
      if (this.run) this.run.flags.rivalMet = true; rivalMet(this.meta); this.persistMeta();
      this.ui.toast(line, { color: '#b890ff', big: true, life: 3.2 }); this.sound.play('bigBell', { vol: 0.7 }); this.sound.play('toll', { delay: 0.4 });
      this.fx.shockRing(x, z, 6, [1.4, 0.8, 2.8], 0.8); this.fx.mist(x, 1.2, z, 50, [0.3, 0.2, 0.5]); this.r.shake(0.5, 0.6); return b;
    }
    // a short entrance: it rises out of a ring of old light, its name as a banner (PROPOSAL)
    const nm = String((b.def && b.def.name) || m.type).toUpperCase().replace(/^THE /, '');
    this.ui.toast('ECHO OF THE ' + nm, { color: COL.red, big: true, life: 2.6 }); this.sound.play('bigBell', { vol: 0.55 }); this.sound.play('roar', { delay: 0.5, vol: 0.7 });
    this.fx.shockRing(x, z, 5, [1.6, 1.2, 2.4], 0.7); this.fx.mist(x, 1.2, z, 40, [0.4, 0.36, 0.5]); this.r.shake(0.4, 0.6);
    return b;
  }
  // an echo falls: it pays like a trial (embers, a rare boon of three); the area goes on
  miniDown(b) {
    const run = this.run; this.miniLive = (this.miniLive || []).filter((x) => x !== b); if (b.noPay) return;
    const m = (this.minis || []).find((x) => x.id === b.miniId); if (m) m.done = true; const prog = this.nodeProg(); prog.minis = prog.minis || []; if (b.miniId && !prog.minis.includes(b.miniId)) prog.minis.push(b.miniId);
    if (!run) return; run.stats.minis = (run.stats.minis | 0) + 1;
    if (b.rival) { // the Hollow Warden falls: twice an echo's embers, an epic boon of three; he will be back (PROPOSAL)
      rivalFell(this.meta); run.flags.rivalGone = true; this.persistMeta(); const emb2 = Math.round(90 * priceK(run) + (this.level.def.tier || 0) * 6); run.embers += emb2;
      this.ui.toast('THE HOLLOW WARDEN FALLS. HE WILL BE BACK', { color: '#b890ff', big: true, life: 3.2 }); this.after(0.7, () => this.ui.toast('+' + emb2 + ' EMBERS', { color: COL.text, life: 3 }));
      this.sound.play('bigBell', { delay: 0.3, vol: 0.7 }); this.keepHero(); this.persist(); this.track({ type: 'miniDown', boss: b.type, area: this.levelId, rival: true });
      const offerR = () => { if (this.state === 'play' && !(this.encs || []).some((e) => e.state === 'active' && e.mine.some((f) => !f.dead))) this.offerBoon('trial', () => {}, { minRarity: 'epic' }); else this.after(1.2, offerR); };
      this.after(1.6, offerR); return;
    }
    const emb = Math.round(40 * priceK(run) + (this.level.def.tier || 0) * 3); run.embers += emb;
    const nm = String((b.def && b.def.name) || b.type).toUpperCase().replace(/^THE /, '');
    this.ui.toast('THE ECHO OF THE ' + nm + ' FADES', { color: COL.gold, big: true, life: 3 }); this.after(0.7, () => this.ui.toast('+' + emb + ' EMBERS', { color: COL.text, life: 3 })); // PROPOSAL
    this.sound.play('bigBell', { delay: 0.3, vol: 0.6 }); this.keepHero(); this.persist(); this.track({ type: 'miniDown', boss: b.type, area: this.levelId });
    const offer = () => { if (this.state === 'play' && !(this.encs || []).some((e) => e.state === 'active' && e.mine.some((f) => !f.dead))) this.offerBoon('trial', () => {}, { minRarity: 'rare' }); else this.after(1.2, offer); };
    this.after(1.6, offer);
  }
  // the run's health and tonics on a freshly spawned warden (a deeper level may raise the max: the gain is added)
  fitRunHero(hero) {
    const run = this.run; if (!run || !hero) return;
    if (run.maxHp === null || run.hp === null) { run.maxHp = hero.maxHp; run.hp = hero.maxHp; }
    else if (hero.maxHp !== run.maxHp) { run.hp = Math.max(1, run.hp + (hero.maxHp - run.maxHp)); run.maxHp = hero.maxHp; }
    // arriving in a new area the warden has caught their breath: never fewer than 30% of their health
    run.hp = Math.max(run.hp, Math.round(run.maxHp * arrivalFloor(this.meta)));
    hero.hp = Math.max(1, Math.min(hero.maxHp, run.hp));
    if (run.tonics === null || run.tonics === undefined) run.tonics = hero.stats.maxTonics;
    hero.tonics = Math.min(hero.stats.maxTonics, run.tonics);
  }
  // the warden's health and tonics back into the run (after a fight, on leaving, before saving)
  keepHero() { const h = this.world && this.world.hero; const run = this.run; if (!h || !run || h.dead || h.cut) return; run.hp = Math.max(1, Math.round(h.hp)); run.maxHp = h.maxHp; run.tonics = h.tonics; }

  // the hero changed (a boon, a relic, a weapon): respawn them in place with new stats
  // (the same entity id, so the view keeps the rig unless the weapon changed)
  refreshHero() {
    const w = this.world; const old = w && w.hero; if (!old || old.cut) return;
    const frac = old.hp / old.maxHp; w.ents = w.ents.filter((e) => e !== old);
    const h = w.spawnHero(old.x, old.z, { ...this.heroStats(), face: old.face }); h.id = old.id;
    h.hp = Math.max(1, Math.round(h.maxHp * frac)); h.tonics = Math.min(h.stats.maxTonics, old.tonics + Math.max(0, h.stats.maxTonics - old.stats.maxTonics)); h.revives = Math.min(h.revives, old.revives ?? h.revives);
    if (this.inHaven && this.haven) this.haven.adopt(old, h);
    if (this.run) { this.run.hp = Math.round(h.hp); this.run.maxHp = h.maxHp; }
  }

  gate(name, open, instant = false) {
    const g = this.level.marks[name]; if (!g) return;
    if (g.solid.open === open && !instant) return;
    g.set(open); if (instant) { g.t = open ? 1 : 0; g.update(0.0001); } else this.sound.play('gate');
  }

  // the meta and the run are saved separately: closing the app mid-run resumes it (RUN_KEY), dying clears it
  storedRun() { return loadRun(load(RUN_KEY7)) || loadRun(load(RUN_KEY)); }
  persist() { this.keepHero(); if (this.run && !this.run.coop) store(runKey(this.run), this.run); store(META_KEY, this.meta); this.planReminders(); } // a co-op run never touches the single-player save
  // the alerts the phone may send while the game is closed (Android only; reminders.js, platform/notify.js)
  planReminders() { try { const N = Platform.notify; if (!N || !N.on) return; const run = this.run && !this.run.coop ? this.run : null;
    N.plan(planReminders(this.meta, run, Date.now(), { curseName: (k) => { const c = dailyCurse(k, CURSES); return c && CURSES[c] ? CURSES[c].name : null; }, where: (r) => (onSeven(r) ? titleCase(placeName(r)) : 'Act ' + actRoman(r.act || 1) + ', ' + titleCase((ACTS[r.act] || {}).name || '')) })); } catch (e) { console.error('bellmourn: reminders', e); } }
  persistMeta() { store(META_KEY, this.meta); }
  clearRun() { const coop = this.run && this.run.coop, key = runKey(this.run); this.run = null; if (!coop) { try { localStorage.removeItem(key); } catch (e) { /* */ } } this.syncSave(); this.planReminders(); }
  // a buzz on a blow that matters (HAPTICS setting): never more than one every 90 ms, a heavy one wins
  buzz(kind = 'light') { if (this.settings.haptics === false) return; const now = performance.now(); if (now - (this.buzzAt || 0) < (kind === 'heavy' ? 60 : 90)) return; this.buzzAt = now; Platform.haptic(kind); }
  saveSettings() { store(SET_KEY, this.settings); this.meta.settings = { ...this.settings }; this.persistMeta(); }

  // ------------------------------------------------------------------ state machine
  go(state) { this.state = state; this.stateT = 0; this.sel = 0; this.menuRects = []; if (this.world && state !== 'play') this.world.idle(); }

  async start() {
    CAMERA.take = (id, w, h) => takePortrait(this.r.gl, id, w, h); CAMERA.boss = (type, w, h) => takeBossPortrait(this.r.gl, type, w, h);
    await loadOptional();
    // an area plays when its level is built and, for an act's last area, its boss exists (the new acts arrive
    // over time: a missing area is left off the map, a missing act ends the run at the one before)
    setPlayable((id) => { const L = LEVELS[id]; if (!L) return false; const bossArea = isActBoss(id); return !bossArea || knownBoss((L.boss && L.boss.type) || AREA_BOSS[id]); });
    const q = new URLSearchParams(location.search);
    if (q.get('auto') && !this.auto) { this.auto = makeAutoplay(+q.get('auto') || 3); this.timeScale = +(q.get('speed') || 1); this.debug = { god: q.get('god') === '1' }; this.autoHero = q.get('hero') || null; this.autoRoad = q.get('road') === SEVEN ? SEVEN : null; this.autoRuns = +(q.get('runs') || 1); this.turbo = Math.max(1, Math.min(30, +(q.get('turbo') || 1))); }
    if (q.get('scene') && !this.debugDone) { this.debugDone = true; this.debug = { god: true }; if (!this.run) { this.run = newRun(this.meta, q.get('hero') || 'warden', 7); this.syncSave(); } await this.debugScene(q.get('scene'), { party: q.get('party') !== '0', auto: q.get('fast') === '1', speed: +(q.get('speed') || 1) }); return; }
    if (q.get('level') && !this.debugDone) {
      // debug: ?level=id [&boss=1] [&god=1] [&hero=id] [&variant=id] — straight into an area of a fresh run
      this.debugDone = true; this.debug = { god: q.get('god') === '1' };
      this.noScenes = q.get('scenes') !== '1'; // straight into an area for tests: no cutscenes unless ?scenes=1
      const hero = q.get('hero') && HEROES[q.get('hero')] ? q.get('hero') : 'warden';
      this.run = newRun(this.meta, hero, +(q.get('seed') || 7), { road: q.get('road') === SEVEN ? SEVEN : null }); this.syncSave(); // &road=seven: a run on the new road
      if (onSeven(this.run) && q.get('door')) { this.run.doors = [q.get('door')]; this.run.act = 2; this.run.map = buildMap(this.run.seed, 2, this.meta, this.run); }
      if (q.get('level') === 'haven' || q.get('level') === 'shrine') { await this.enterShrine({ id: 'debug-shrine', kind: 'shrine', act: 1 }); return; }
      if (q.get('level') === 'map') { this.openMap(); return; }
      const id = q.get('level'); const T = AREA_TIER[id] ?? 0; this.run.tier = T;
      const node = { id: 'debug-' + id, kind: id === 'prologue' ? 'road' : (isActBoss(id) ? 'boss' : 'area'), act: ACT_OF(id) || 1, area: id, tier: T, boss: AREA_BOSS[id], variant: q.get('variant') || undefined, short: q.get('short') === '1' };
      this.run.at = node.id; this.duelOn = id === 'prologue' && q.get('duel') === '1';
      await this.enterArea(node);
      if (q.get('boss') === '1' && this.level.def.boss) { const B = this.level.def.boss; const h = this.world.hero; h.x = (B.zone[0] + B.zone[2]) / 2; h.z = B.zone[3] - 0.5; }
      return;
    }
    await this.loadLevel('gate', { fromStart: true });
    this.titleScene();
    this.go('title');
  }

  // the title stands on a rooftop over the city (world/vista.js); the gate waits behind it for the screens that show the
  // warden up close. Built the first time the title is drawn, then kept.
  vistaFrame(dt) {
    const V = this.vista; if (!V) { if (!this.vistaMaking) { this.vistaMaking = true; buildVista().then((v) => { this.vista = v; this.vistaT = 0; v.show(false); v.onToll = () => { if (this.state === 'title' && this.stateT > 1) this.sound.play('toll', { f: 55, vol: 0.4 }); }; this.r.scene.add(v.group); }).catch((err) => console.error('bellmourn: the vista', err)); } return null; }
    this.vistaT = (this.vistaT || 0) + dt; V.update(dt); if (!this.atmos.sources.includes(V.light)) this.atmos.sources.push(V.light);
    const w = this.world, h = w && w.hero; const list = { ents: [], projs: [], hazards: [], zones: [] };
    if (h) { const e = this.vistaHero && Object.getPrototypeOf(this.vistaHero) === h ? this.vistaHero : (this.vistaHero = Object.create(h)); e.x = STAND.x; e.z = STAND.z; e.face = Math.PI * 0.965; e.wind = 0.75; e.silhouette = false; h.animT += dt; list.ents.push(e); }
    this.view.update(list, dt);
    return V.lens(this.vistaT / 6.5);
  }

  // The title: the courtyard as it was first seen, the warden among the hushed in the rain.
  // alone: the warden by themselves (the select screen's figure: no Hushed round them)
  titleScene(heroId = (this.run && this.run.hero) || this.meta.lastHero || 'warden', alone = false) {
    const w = this.world; w.ents = []; w.hero = null;
    const hero = w.spawnHero(-0.6, 1.6, { ...this.heroStats(heroId), face: Math.PI * 0.82 });
    if (alone) { hero.face = Math.PI / 4; if (this.fx) { this.fx.mist(hero.x, 0.6, hero.z, 18, [0.3, 0.32, 0.4]); this.fx.emit(hero.x, 1.0, hero.z, { n: 20, speed: 2, life: 0.5, grav: -1, color: [2.4, 2.2, 2.0], size: 1 }); } this.titleCam = this.titleCam || 0; return; }
    for (const [x, z] of [[1.4, -2.6], [3.6, -0.6], [4.9, -4.6]]) { const f = w.spawnFoe('hushed', x, z, { rise: false }); f.face = angTo(f, hero); }
    this.titleCam = this.titleCam || 0;
  }

  // turbo (autoplay tests only, ?turbo=N): N game frames per browser frame, drawn once (the balance check)
  update(dt) {
    const n = this.auto && this.turbo > 1 ? this.turbo : 1;
    for (let i = 0; i < n; i++) { this.skipDraw = i < n - 1; this.update1(dt); }
    this.skipDraw = false;
  }
  update1(dt) {
    this.t += dt; this.stateT += dt;
    const inp = this.input.frame();
    if (this.auto) this.autoInput(inp, dt);
    this.input.playing = this.state === 'play' || this.state === 'coopc';
    this.ui.touchMode = inp.touch;
    this.inputMode = inp.touch ? 'touch' : (this.input.padUsed ? 'pad' : 'key');
    if (inp.taps.length || inp.confirm || inp.attackPressed) this.sound.unlock();
    shared.time.value = this.t;
    this._timers(dt);
    if (this.run && this.state === 'play') this.run.time = (this.run.time || 0) + dt;
    const S = this.state;
    if (S === 'title') this.title(dt, inp);
    else if (S === 'screen') this.screenUpdate(dt, inp);
    else if (S === 'story') this.story(dt, inp);
    else if (S === 'play') this.play(dt, inp);
    else if (S === 'coopc') this.coopGuest(dt, inp);
    else if (S === 'pause') this.pauseMenu(dt, inp);
    else if (S === 'haven') this.haven.update(dt, inp);
    else if (S === 'dead') this.dead(dt, inp);
    else if (S === 'bossIntro') this.bossIntro(dt, inp);
    else if (S === 'controls') this.controls(dt, inp);
    else if (S === 'settings') this.settingsMenu(dt, inp);
    else if (S === 'credits') this.credits(dt, inp);
    else if (S === 'cutscene') this.cutUpdate(dt, inp);
    // co-op host: the world to each guest, 20 times a second, whatever the state (an entrance, a fall, a pause)
    if (this.coop && this.coop.isHost && this.world && this.run && this.run.coop) this.coop.hostTick(dt, this.world, { st: S, boss: this.boss && !this.boss.dead ? this.boss.id : null });
    this.renderFrame(dt);
  }

  // test autoplay: plays whole runs: picks the warden, map nodes, boons, event choices, shrine and merchant
  // wares, fights with the bot, and goes through death and the summary (game.autoRunsDone counts the runs)
  autoInput(inp, dt) {
    const S = this.state;
    if (S === 'title' && this.stateT > 0.5) { if ((this.autoRunsDone | 0) >= (this.autoRuns || 1)) return; if (this.run) this.resumeRun(); else { this.roadNext = this.autoRoad || null; this.newRunFlow(); } }
    else if (S === 'screen' && this.screen && this.stateT > 0.35) { if (this.autoScr !== this.screen) { this.autoScr = this.screen; this.autoScrT = 0; } this.autoScrT += dt; if (!this.autoNoScreens && this.autoScrT >= (this.autoPace || 0)) this.autoScreen(); } // autoPace: hold each screen this long first (footage)
    else if (S === 'story') this.storyIdx = (this.storyLines || []).length;
    else if (S === 'haven' && this.haven && this.haven.ready() && this.stateT > Math.max(0.3, this.autoPace || 0)) this.autoShrine();
    else if (S === 'play' && this.world && !this.loading) Object.assign(inp, this.auto(this, dt), { pausePressed: false });
    else if (S === 'cutscene' && this.cut && !this.autoFilm) { const c = this.cut; if (c.pick) { if (c.pick.t > 0.3) { const want = this.autoChoice(c.pick.key, c.pick.options.map((o) => o.id)); c.choose(Math.max(0, c.pick.options.findIndex((o) => o.id === want))); } } else if (c.strikeS) Object.assign(inp, { attackPressed: true }); else if (c.t > 0.3 && !c.skipping && !(c.outT >= 0)) c.skip(); }
    else if (S === 'credits' && this.stateT > 1.5) Object.assign(inp, { confirm: true });
    else if (S === 'bossIntro' && this.stateT > 0.6 && !this.autoFilm) Object.assign(inp, { confirm: true }); // autoFilm: entrances and scenes play out (footage)
    else if (S === 'dead' && this.stateT > 1.4) Object.assign(inp, { confirm: true });
  }
  // what a sensible player picks on each screen (calls the screen's handlers, as a tap would)
  autoScreen() {
    const n = this.screenName, d = this.screenData || {}, h = this.screenH || {}; const run = this.run; this.autoT = (this.autoT || 0) + 1;
    if (this.screen && this.screen.result) { if (finishResult(this.screen)) return; }
    if (this.screen && typeof this.screen.autoDone === 'function' && this.screen.autoDone()) return;
    if (n === 'SelectScreen') { const ids = (this.meta.unlocked || []).filter((id) => HEROES[id]); h.choose(this.autoHero && ids.includes(this.autoHero) ? this.autoHero : ids[(this.meta.runs | 0) % ids.length]); }
    else if (n === 'TalentScreen') { const av = availableTalents(this.meta, d.hero).filter((t) => !t.locked); if (av.length && !masteryOf(this.meta, d.hero).talents.length) h.pick(av[0].id); h.start(); }
    else if (n === 'MapScreen') { const nx = nextNodes(run); if (!nx.length) return; const want = (k) => nx.find((x) => x.kind === k); const low = run.hp !== null && run.maxHp && run.hp < run.maxHp * 0.5; const pick = (low && (want('shrine') || want('merchant'))) || want('quest') || want('area') || want('boss') || want('event') || want('shrine') || want('merchant') || nx[0]; h.pick(pick.id); }
    else if (n === 'BoonScreen') { const worth = (o) => (o.grow ? (o.list || []).length * (o.by || 1) * 0.6 : rarN(o.rarity) + 1); const o = (d.offers || []).slice().sort((a, b) => worth(b) - worth(a))[0]; const scr = this.screen;
      if (o && this.autoFilm && scr && scr.take && scr.offers && scr.phase) { if (scr.phase === 'idle') scr.take(Math.max(0, scr.offers.findIndex((x) => x.id === o.id))); } // footage: taken as a player takes it, so its light is seen landing
      else if (o) h.pick(o.id); else if (h.skip) h.skip(); }
    else if (n === 'EventScreen') { const ch = (d.event && d.event.choices) || []; let best = 0, bs = -1e9; ch.forEach((c, i) => { if (c.disabled) return; const cost = c.cost || {}; const hpLeft = run && run.hp !== null ? run.hp - (cost.hp || 0) : 99; const ok = (!cost.embers || run.embers >= cost.embers) && (!cost.tonic || run.tonics >= cost.tonic) && hpLeft > (run ? run.maxHp * 0.3 : 0); const s = (ok ? 10 : -10) - i * 0.1 + (c.risk ? -1 : 0); if (s > bs) { bs = s; best = i; } }); h.choose(best); }
    else if (n === 'ShrineScreen') this.autoShrine();
    else if (n === 'MerchantScreen') { const st = d.stock || []; const cand = st.filter((it) => it.price <= run.embers && !(run.bought || []).includes(it.id) && !(it.kind === 'tonic' && run.tonics >= this.maxTonics())); const pick = cand.find((it) => it.kind === 'heal' && run.hp < run.maxHp * 0.6) || cand.find((it) => it.kind === 'relic') || cand.find((it) => it.kind === 'boon') || cand.find((it) => it.kind === 'weapon'); if (pick && (this.autoBuys = (this.autoBuys | 0) + 1) < 4) h.buy(pick); else { this.autoBuys = 0; h.leave(); } }
    else if (n === 'SummaryScreen') h.done();
    else if (h.back) h.back(); else if (h.done) h.done(); else if (h.leave) h.leave();
  }
  autoShrine() {
    const h = this.screenH || {}; if (this.screenName !== 'ShrineScreen') return;
    const run = this.run; const D = this.screenData || {}; const G = (D.grow || [])[0]; const low = run.hp !== null && run.maxHp && run.hp < run.maxHp * 0.7;
    if (run.rested !== this.restKey() && (this.shrineAuto = (this.shrineAuto | 0) + 1) < 3) { if (!low && G && h.grow) { h.grow(G.res); return; } if (h.rest) { h.rest(); return; } }
    this.shrineAuto = 0; h.leave();
  }
  // what the autoplay (and a scene played with cutAuto) picks: at the end SING if the New Song can be sung, else RING
  autoChoice(key, ids) {
    if (key === 'final') { let ready = false; try { ready = !!trueEndingReady(this.save); } catch (e) { /* */ } return ready && ids.includes('sing') ? 'sing' : 'ring'; }
    return ids[0];
  }


  // ------------------------------------------------------------------ title and menus
  menuInput(inp, items) {
    const n = items.length; let picked = -1;
    if (inp.up) { this.sel = (this.sel + n - 1) % n; this.sound.play('ui'); }
    if (inp.down) { this.sel = (this.sel + 1) % n; this.sound.play('ui'); }
    for (const tp of inp.taps) for (const r of this.menuRects || []) if (tp.x >= r.x && tp.x <= r.x + r.w && tp.y >= r.y && tp.y <= r.y + r.h) { this.sel = r.i; picked = r.i; }
    if (inp.confirm) picked = this.sel;
    if (picked >= 0 && items[picked] && items[picked].disabled) picked = -1;
    if (picked >= 0) this.sound.play('uiOk');
    return picked;
  }

  title(dt, inp) {
    this.sound.setMusic('title');
    // PROPOSAL: the title's items
    if (!this.run) this.run = this.storedRun(); // the other road's run, if one was left open there
    const oldOpen = this.run && !onSeven(this.run) && !this.run.daily && !this.run.rush && !this.run.expedition;
    this.titleItems = [this.run ? { label: 'CONTINUE RUN', id: 'cont', note: onSeven(this.run) ? placeName(this.run) : (oldOpen ? 'THE OLD CAMPAIGN' : '') } : null, { label: 'NEW RUN', id: 'new' }, TEST_BUILD ? { label: 'STRAIGHT TO THE FIRST DOOR', id: 'door1', note: 'TEST' } : null, this.dailyItem(), (this.meta.runs | 0) > 0 ? { label: 'BOSS RUSH', id: 'rush', note: this.meta.rush && this.meta.rush.best ? 'BEST ' + this.meta.rush.best : '' } : null, this.carillonOpen() ? { label: 'THE DROWNED CARILLON', id: 'carillon', note: this.carillonNote() } : null, this.expOpen('vault') ? { label: 'THE GILDED VAULT', id: 'vault', note: this.expNote('vault') } : null, oldOpen ? null : { label: 'THE OLD CAMPAIGN', id: 'classic', note: 'ACTS I TO VI' }, { label: 'CONTROLS', id: 'controls' }, { label: 'SETTINGS', id: 'settings' }, this.coopOffered() ? { label: 'CO-OP', id: 'coop' } : null, Platform.mode !== 'none' ? { label: 'SHOP', id: 'shop' } : null, { label: 'CREDITS', id: 'credits' }, Platform.dev.on ? { label: 'DEVELOPER', id: 'dev' } : null].filter(Boolean);
    // a tapped notification: its item, if it is still there (otherwise the title as usual); nothing starts by itself
    if (Platform.notify && Platform.notify.wantOpen) { const t = openTarget(Platform.notify.take(), !!this.run); const i = t ? this.titleItems.findIndex((it) => it.id === t) : -1; if (i >= 0) { this.sel = i; this.ui.logoKick(); } }
    const s0 = this.sel; const p = this.menuInput(inp, this.titleItems); if (this.sel !== s0 || p >= 0) this.ui.logoKick(); // the bell under the name swings as the menu moves
    if (p >= 0) {
      const id = this.titleItems[p].id;
      if (id === 'shop') { this.openShop(); return; }
      if (id === 'coop') { this.openCoop(); return; }
      if (id === 'dev') { this.openDev(); return; }
      if (id === 'new' || id === 'door1' || id === 'classic' || id === 'daily' || id === 'rush' || EXPEDITIONS[id]) { this.roadNext = id === 'new' || id === 'door1' ? SEVEN : null; this.doorNext = id === 'door1'; /* NEW RUN is the new road; the old campaign has its own entry */ this.dailyNext = id === 'daily' ? dailyKey() : null; this.rushNext = id === 'rush'; this.expNext = EXPEDITIONS[id] ? id : null; if (this.run) { const again = () => { this.run = this.run || this.storedRun(); if (this.run) this.finishRun('quit', again); else this.newRunFlow(); }; again(); return; } this.newRunFlow(); }
      else if (id === 'cont') this.resumeRun();
      else { this.back = 'title'; this.go(id); }
    }
  }

  // ------------------------------------------------------------------ screens
  // Every menu of the run is a screen object (E's js/ui screens when present, a plain stand-in otherwise):
  // new XScreen(game).open(data, handlers), update(dt, inp), draw(ui), close(). The world stays frozen beneath.
  openScreen(name, data = {}, handlers = {}) {
    if (this.screen && this.screen.close) { try { this.screen.close(); } catch (e) { /* */ } }
    const Cls = screenClass(name); let s;
    try { s = new Cls(this, name); s.open(data, handlers); } catch (err) { console.error('bellmourn: screen ' + name + ' failed, using the stand-in', err); s = new MiniScreen(this, name); s.open(data, handlers); }
    this.screen = s; this.screenName = name; this.screenData = data; this.screenH = handlers;
    if (this.world) this.world.idle();
    this.go('screen'); return s;
  }
  // a screen object without changing the state (the shrine's panel inside the Haven)
  makeScreen(name, data, handlers) { const Cls = screenClass(name); let s; try { s = new Cls(this, name); s.open(data, handlers); } catch (err) { console.error('bellmourn: screen ' + name, err); s = new MiniScreen(this, name); s.open(data, handlers); } return s; }
  // What the last place taught is told over the road, one thing at a time: a trait learned, then a clue found. A tap reads
  // on, and only when all is read do the road's cards answer.
  mapNews(inp) {
    if (this.screenName !== 'MapScreen' || this.auto) return inp; const X = this.xpNews, C = this.clueNews; const go = inp.taps.length || inp.confirm || inp.back;
    if (X) { if (!(X.learned || []).length) return inp; const k = X.t - 3.0, at = k % 3.2; if (go && X.t > 0.4 && (k < 0 || at > 0.4)) { X.t = k < 0 ? 3.001 : X.t + 3.2 - at; this.sound.play('ui'); } }
    else if (C) { if (go && C.t > 0.4) { C.i++; C.t = -0.15; this.sound.play('ui'); if (!CLUES[C.ids[C.i]]) this.clueNews = null; } }
    else return inp;
    return { ...inp, taps: [], confirm: false, back: false, left: false, right: false, up: false, down: false };
  }
  // a full-screen menu with its own background (screen.covers) once it has settled: there is nothing to see behind it
  covered() { const s = this.screen; return this.state === 'screen' && !!s && s.covers === true && (s.t || 0) > 0.5; }
  closeScreen() { const s = this.screen; this.screen = null; this.screenName = null; this.screenH = null; this.screenData = null; if (s && s.close) { try { s.close(); } catch (e) { /* */ } } }
  screenUpdate(dt, inp) {
    if (!this.screen) { this.go(this.world && this.world.hero && this.level && this.level.def && !this.inHaven ? 'play' : 'title'); return; }
    try { this.screen.update(dt, this.mapNews(inp)); } catch (err) { console.error('bellmourn: screen error', err); }
  }

  // ------------------------------------------------------------------ the run's flow
  // title -> SelectScreen -> TalentScreen -> the Old Road -> the MapScreen -> a node -> ... -> death or an ending
  // -> the SummaryScreen -> the title. No warden changes anywhere once the run has begun.
  newRunFlow() {
    const meta = this.meta;
    this.openScreen('SelectScreen', { meta }, {
      choose: (heroId) => { if (!HEROES[heroId] || !(meta.unlocked || []).includes(heroId)) { this.sound.play('ui'); return; } this.sound.play('uiOk'); meta.lastHero = heroId; this.persistMeta(); this.talentFlow(heroId); },
      preview: (heroId) => { if (HEROES[heroId] && this.world && this.levelId === 'gate' && (!this.world.hero || this.world.hero.heroId !== heroId || this.world.ents.length > 1 || this.world.hero.stats.lookId !== this.lookOf(heroId))) this.titleScene(heroId, true); },
      // the wardrobe: a warden's looks (their own, the challenge colours, the regalia), worn here for every run
      looks: (heroId) => looksFor(heroId, this.freeLooks(heroId), (e) => this.owns(e)).map((L) => ({ ...L, product: L.premium ? regaliaProduct(heroId) : null, worn: this.lookOf(heroId) === L.id, challenge: L.premium ? null : ((CHALLENGES.find((c) => c.reward && c.reward.colour && c.reward.colour.hero === heroId && c.reward.colour.id === L.id) || {}).title || null) })),
      wear: (heroId, lookId) => { this.setLook(heroId, lookId); if (this.world && this.levelId === 'gate') this.titleScene(heroId, true); },
      shop: Platform.mode !== 'none' ? (productId) => this.openShop(productId, () => this.newRunFlow()) : null,
      challenges: () => this.openScreen('ChallengesScreen', { meta }, { back: () => this.newRunFlow() }),
      codex: () => this.openScreen('CodexScreen', { meta }, { back: () => this.newRunFlow() }),
      back: () => { this.closeScreen(); if (this.levelId === 'gate' && this.world) this.titleScene(); this.go('title'); },
    });
  }
  // ------------------------------------------------------------------ co-op (js/net): two wardens, two phones
  // The host's phone runs the one real game; the guest's shows the host's snapshots and sends its hands. The
  // expedition: Lantern Row with its fights and Mother Tallow (COOP_LEVEL), both wardens at full strength,
  // raises between them (sim.js _coopStep), its own rewards. The single-player run waits, untouched and saved.
  coopOffered() { if (this.coopTr === undefined) { try { this.coopTr = makeTransport(Platform); } catch (e) { this.coopTr = null; } } return !!this.coopTr; }
  coopName() { return HEROES[this.meta.lastHero] ? HEROES[this.meta.lastHero].name : 'WARDEN'; }
  openCoop() {
    if (!this.coopOffered()) return; const meta = this.meta;
    if (!this.coopTr || this.coopTr.closedOnce) this.coopTr = makeTransport(Platform);
    const hero = (meta.unlocked || []).includes(meta.lastHero) ? meta.lastHero : (meta.unlocked || ['warden'])[0];
    const me = () => ({ name: this.coopName(), hero: this.coopHero || hero, look: this.lookOf(this.coopHero || hero), mastery: masteryOf(meta, this.coopHero || hero).level });
    this.coopHero = this.coopHero || hero;
    this.openScreen('CoopScreen', { session: () => this.coop, transportKind: this.coopTr.kind }, {
      host: () => { this.coop = new CoopSession(this, this.coopTr, 'host', me()); this.coop.startHosting(); },
      find: () => { this.coop = new CoopSession(this, this.coopTr, 'guest', me()); this.coop.find(); },
      join: (g) => this.coop && this.coop.join(g),
      hero: (d) => { const U = HERO_ORDER.filter((id) => (meta.unlocked || []).includes(id)); const i = Math.max(0, U.indexOf(this.coopHero)); this.coopHero = U[(i + d + U.length) % U.length]; if (this.coop) this.coop.setHero(this.coopHero, this.lookOf(this.coopHero)); },
      ready: (on) => this.coop && this.coop.setReady(on),
      start: () => this.coopHostStart(),
      back: () => this.coopLeave(),
    });
  }
  // the host begins the expedition
  async coopHostStart() {
    const S = this.coop; if (!S || !S.isHost || !S.allReady()) return;
    this.soloRun = this.run; // the single-player run waits (it stays saved: persist() never writes a co-op run)
    const run = newRun(this.meta, S.me.hero, (Date.now() >>> 0)); run.coop = true; run.at = 'coop:' + COOP_LEVEL; this.run = run; this.syncSave();
    this.noScenesWas = this.noScenes; this.noScenes = true; // the story's scenes are single-player moments
    S.sendStart(); this.closeScreen(); this.go('loading');
    await this.loadLevel(COOP_LEVEL);
    this.ui.toast('THE LANTERN WATCH', { color: COL.gold, big: true, life: 3 }); this.go('play'); // PROPOSAL: the expedition's name
  }
  // each guest's warden: their own warden and look, the run's gear tier (as the host's), full strength
  partnerStats(heroId, lookId) { const run = this.run; const r2 = { ...run, hero: heroId, talents: [], boons: [], weapon: null }; const s = applyRunStats(heroStats(statSave(r2, this.meta), heroId), r2, this.meta); s.lookId = lookId || null; return s; }
  coopSpawnPartners(w, hero) {
    const S = this.coop; w.coop = { raises: 2 }; let i = 0;
    for (const P of S.peers.values()) { if (!P.hero || !HEROES[P.hero]) continue; i++; const e = w.spawnPartner(P.hero, hero.x + 1.4 * i, hero.z + 0.8, { ...this.partnerStats(P.hero, P.look), face: hero.face }); e.iframes = 2.5; e.netName = P.name; P.ent = e; }
    S.sendLevel(this.levelId, hero);
  }
  coopPeerLost(P) {
    const w = this.world; if (P && P.ent && w) { w.ents = w.ents.filter((e) => e !== P.ent); w.allies = w.allies.filter((e) => e !== P.ent); }
    if (this.run && this.run.coop) this.ui.toast('YOUR PARTNER IS GONE. THE WATCH GOES ON', { color: COL.dim, big: true, life: 3 }); // PROPOSAL
  }
  // the end of the expedition (the area cleared, or both wardens down): rewards, the summary, home
  coopEnd(outcome) {
    const run = this.run, S = this.coop; if (!run || this.coopEnding) return; this.coopEnding = true;
    const won = outcome === 'victory'; const kills = (this.world && this.world.stats.kills) | 0;
    const xp = Math.round(kills * 1.5 + (this.bossState === 'done' ? 80 : 0) + (won ? 60 : 0)); // each warden earns it on their own phone
    const m = this.meta.mastery[run.hero] = this.meta.mastery[run.hero] || { xp: 0, level: 0, talents: [] }; m.xp = (m.xp | 0) + xp; m.level = masteryLevel(m.xp); this.persistMeta();
    const bosses = this.bossState === 'done' && this.level && this.level.def.boss ? [this.level.def.boss.type] : [];
    if (S) S.sendEnd(outcome, xp, { kills, bosses, won });
    this.openScreen('SummaryScreen', { summary: this.coopSummary(won, xp, run.hero, kills, bosses), meta: this.meta }, { done: () => this.coopLeave() });
  }
  // the summary's shape for an expedition (the screen reads a run's stats)
  coopSummary(won, xp, hero, kills, bosses) {
    const run = { hero, boons: [], stats: { kills, freed: kills, areas: won ? [COOP_LEVEL] : [], bosses, boons: 0 } };
    return { title: won ? 'THE WATCH HOLDS' : 'THE WATCH HAS FALLEN', outcome: won ? 'victory' : 'death', lines: [won ? 'THE LANTERN WATCH HOLDS' : 'THE WATCH HAS FALLEN', '+' + xp + ' MASTERY'], masteryXp: xp, hero, act: 1, depth: 1, run, stats: run.stats }; // PROPOSAL
  }
  // leave co-op (either side, any time): close the session, give back the single-player run, the title
  coopLeave() {
    const S = this.coop; this.coop = null; this.coopEnding = false; if (S) S.close(); this.coopTr = undefined;
    const wasCoop = this.run && this.run.coop; if (wasCoop) { this.run = this.soloRun || null; this.soloRun = null; this.syncSave(); this.noScenes = this.noScenesWas; }
    this.closeScreen(); this.toTitle();
  }
  // ---- the guest
  coopGuestStart() { this.closeScreen(); this.go('loading'); this.r.post.fade = 1; }
  async coopGuestLevel(m) { this.coopYou = m.you; this.coopHostEnt = m.host; await this.loadLevel(m.id, { visualOnly: true }); this.world.hero = null; this.go('coopc'); this.ui.toast('THE LANTERN WATCH', { color: COL.gold, big: true, life: 3 }); } // PROPOSAL
  coopGuest(dt, inp) {
    const S = this.coop, w = this.world; if (!S || !w) return;
    if (inp.pausePressed) { this.go('pause'); return; }
    S.sendInput(inp);
    const now = performance.now() / 1000;
    if (S.snaps.length > 40) S.snaps.splice(0, S.snaps.length - 40);
    while (S.snaps.length) { const snap = S.snaps.shift(); const evs = netApply(w, snap, now); this.coopVisuals(evs); this.coopHostState = snap.st; this.coopBossId = snap.boss; }
    netInterp(w, dt, now, 0.055);
    if (w.byId) { const me = w.byId.get(this.coopYou); if (me && w.hero !== me) w.hero = me; }
    this.boss = this.coopBossId && w.byId ? w.byId.get(this.coopBossId) || null : null; this.bossState = this.boss && !this.boss.dead ? 'fight' : 'done';
    this.sound.setMusic(this.boss && !this.boss.dead ? 'boss' : 'explore');
  }
  // what the guest sees and hears of the host's events (looks and sounds only: the game itself is the host's)
  coopVisuals(evs) {
    const fx = this.fx, snd = this.sound, me = this.world.hero;
    for (const ev of evs) {
      switch (ev.type) {
        case 'hit': if (ev.x !== undefined) { fx.sparks(ev.x, 1, ev.z, ev.ang || 0, ev.heavy ? 14 : 8); snd.play(ev.heavy ? 'hitHeavy' : 'hit', { vol: ev.src === me ? 1 : 0.6 }); if (ev.dst === me) { this.r.post.hurt = Math.min(1, (this.r.post.hurt || 0) + 0.5); snd.play('heroHurt', { vol: 0.7 }); } if (this.ui.floatText && ev.dmg) { const p = this.r.project(new THREE.Vector3(ev.x, 1.8, ev.z)); this.ui.floatText(String(Math.round(ev.dmg)), p.x, p.y, ev.dst && ev.dst.team === 'hero' ? '#ff6a5a' : '#ffe0a0'); } } break;
        case 'kill': snd.play('foeDie', { vol: 0.7 }); if (ev.e) fx.mist(ev.e.x, 0.8, ev.e.z, 14, [0.4, 0.42, 0.5]); break;
        case 'swing': snd.play('swing', { vol: ev.e === me ? 0.9 : 0.5 }); break;
        case 'shoot': snd.play('bolt', { vol: 0.5 }); break;
        case 'dash': if (ev.e === me) snd.play('dash'); break;
        case 'perfect': snd.play('perfect'); break;
        case 'special': snd.play('special', { vol: 0.8 }); break;
        case 'projHit': if (ev.x !== undefined) fx.sparks(ev.x, 1, ev.z, 0, 5); break;
        case 'wardenDown': snd.play('death', { vol: 0.7 }); this.ui.toast(ev.e === me ? 'YOU ARE DOWN: YOUR PARTNER CAN RAISE YOU' : 'YOUR PARTNER IS DOWN: STAND BESIDE THEM', { color: COL.red, big: true, life: 3 }); break; // PROPOSAL
        case 'wardenRaised': snd.play('bigBell', { vol: 0.6 }); if (ev.e) fx.embers(ev.e.x, 1, ev.e.z, 40, [3, 2.6, 1.6]); this.ui.toast(ev.e === me ? 'YOU RISE' : 'YOUR PARTNER RISES', { color: COL.gold, big: true, life: 2 }); break; // PROPOSAL
        case 'heroDeath': snd.play('death'); break;
        case 'bossDown': case 'phase': snd.play('bigBell', { vol: 0.7 }); break;
      }
    }
  }
  coopGuestEnd(m) {
    const S = this.coop; const hero = (S && S.me.hero) || this.meta.lastHero; const xp = m.xp | 0;
    const mm = this.meta.mastery[hero] = this.meta.mastery[hero] || { xp: 0, level: 0, talents: [] }; mm.xp = (mm.xp | 0) + xp; mm.level = masteryLevel(mm.xp); this.persistMeta();
    const won = m.outcome === 'victory';
    this.openScreen('SummaryScreen', { summary: this.coopSummary(won, xp, hero, m.kills | 0, m.bosses || []), meta: this.meta }, { done: () => this.coopLeave() });
  }
  coopHostLost() { if (this.state === 'coopc' || this.state === 'pause') { this.ui.toast('THE HOST IS GONE', { color: COL.red, big: true, life: 2.5 }); this.after(2.2, () => this.coopLeave()); } } // PROPOSAL

  // the shop (js/ui/store.js), from the title: the warden at the gate wears what is looked at
  openShop(focus = null, onBack = null) {
    const back = () => { this.previewLook = null; if (onBack) { onBack(); return; } this.closeScreen(); if (this.levelId === 'gate' && this.world) this.titleScene(); this.go('title'); };
    this.openScreen('StoreScreen', { platform: Platform, focus }, {
      preview: (heroId, lookId) => { this.previewLook = lookId ? { hero: heroId, id: lookId } : null; if (HEROES[heroId] && this.world && this.levelId === 'gate') this.titleScene(heroId, true); },
      buy: async (id) => { const r = await Platform.store.buy(id); if (r.status === 'purchased') { const p = productById(id); if (p && p.hero && p.look) this.setLook(p.hero, p.look); } return r; },
      restore: () => Platform.store.restore(),
      wear: (heroId, lookId) => this.setLook(heroId, lookId),
      back,
    });
  }
  // the developer tools (js/ui/dev.js): developer builds only
  openDev() {
    if (!Platform.dev.on) return;
    this.openScreen('DevScreen', { platform: Platform }, {
      back: () => { this.closeScreen(); this.go('title'); },
      jump: (levelId, boss) => { try { this.persist(); } catch (e) { /* */ } location.href = 'index.html?level=' + levelId + '&god=1&hero=' + (this.meta.lastHero || 'warden') + (boss ? '&boss=1' : ''); },
    });
  }
  // the Bell Tower: what the shards build for every run to come. From the title, the select screen and the end
  // of a run (when the shards can raise a floor); back() is where it returns.
  openTower(back) {
    const meta = this.meta;
    this.openScreen('TowerScreen', { meta }, { buy: (id) => { const m = buyTower(meta, id); this.persistMeta(); this.ui.toast(m, { color: m.startsWith('NOT') || m.startsWith('FULLY') ? COL.dim : COL.gold }); this.sound.play(m.startsWith('NOT') ? 'ui' : 'upgrade'); return m; }, back });
  }
  talentFlow(heroId) {
    const meta = this.meta;
    this.openScreen('TalentScreen', { meta, hero: heroId }, {
      pick: (id) => { const m = toggleTalent(meta, heroId, id); this.persistMeta(); this.sound.play(m === 'TALENT CHOSEN' ? 'uiOk' : 'ui'); return m; },
      start: () => this.beginRun(heroId),
      back: () => this.newRunFlow(),
    });
  }
  // the title's Tolling item: today's best, or NEW when today has no run yet (PROPOSAL)
  dailyItem() { const I = dailyInfo(this.meta, dailyKey()); return { label: 'THE TOLLING', id: 'daily', note: I.best !== null ? 'BEST ' + I.best : (I.streak > 0 ? I.streak + ' DAY' + (I.streak > 1 ? 'S' : '') : 'TODAY') }; }
  // the Drowned Carillon (PROPOSAL): an expedition from the title once the Belfry has fallen; three areas and the Carillonneur
  carillonOpen() { const b = this.meta && this.meta.codex && this.meta.codex.bosses; return !!(LEVELS.carillon && knownBoss('carillonneur') && ((b && b.silence) || this.meta.allActs || Platform.dev.on)); }
  carillonNote() { return this.expNote('carillon'); }
  // any expedition (run.js EXPEDITIONS): open once its boss's level is built and the boss it waits for has fallen
  expOpen(id) { const X = EXPEDITIONS[id]; if (!X) return false; if (id === 'carillon') return this.carillonOpen(); const b = this.meta && this.meta.codex && this.meta.codex.bosses; return !!(LEVELS[X.level] && knownBoss(X.boss) && ((b && b[X.opensAfter]) || this.meta.allActs || Platform.dev.on)); }
  expNote(id) { const R = this.meta.expedition && this.meta.expedition[id]; return R && R.cleared ? 'CLEARED ' + R.cleared : 'NEW'; }
  beginRun(heroId) {
    this.closeScreen();
    const dk = this.dailyNext; this.dailyNext = null; const rush = !!this.rushNext; this.rushNext = false; const exp = this.expNext; this.expNext = null; const road = dk || rush || exp ? null : this.roadNext;
    this.run = newRun(this.meta, heroId, dk ? dailySeed(dk) : (Date.now() ^ Math.floor(Math.random() * 1e9)) >>> 0, { road });
    // The Tolling: the day's seed (set above) and the day's curse on top of any the toll brings
    if (dk) { this.run.daily = dk; const c = dailyCurse(dk, CURSES); if (c && !this.run.curses.includes(c)) this.run.curses.push(c); this.ui.toast('THE TOLLING  ' + dk + (c ? '  ' + CURSES[c].name : ''), { color: COL.gold, life: 3.2, big: true }); }
    this.syncSave(); const st = this.heroStats(); this.run.maxHp = st.maxHp; this.run.hp = st.maxHp; this.run.tonics = Math.max(1, st.maxTonics - (DIFF.baseTonics - DIFF.startTonics)); // the flask starts short of full
    this.embersShown = this.run.embers; this.persist();
    this.track({ type: 'runStart', hero: heroId });
    if (this.doorNext && TEST_BUILD) { this.doorNext = false; this.testDoor(); this.openMap(); return; }
    // Boss Rush (1.2): no road, no map, no rooms between: the warden is set down before one boss after another,
    // with a boon after each and the boss's mending; how many fall before the warden does is the score (PROPOSAL)
    if (rush) { this.run.rush = { t0: 0 }; this.run.flags.rush = true; this.openMap(); return; }
    if (exp) { const R = this.run; const X = expeditionOf(exp); R.expedition = exp; R.act = X.act || EXPEDITION_ACT; R.map = buildMap(R.seed, R.act, this.meta, R); R.at = null; R.blessed = true; this.ui.toast(X.name, { color: X.color, life: 3, big: true }); this.openMap(); return; }
    this.oldRoad();
  }
  // The test page's shortcut: a warden as they would stand after the city (its depth, seven boons, its embers), at the
  // first door. The city's bosses are not marked as beaten: nothing here writes to the record.
  testDoor() {
    const run = this.run; const T = Math.max(...run.map.nodes.map((n) => n.tier || 0)); run.tier = T; run.embers += 400;
    { let at = run.map.nodes.find((n) => n.area === 'gate'); while (at) { if (at.area && (at.kind === 'area' || at.kind === 'boss')) run.stats.areas.push(at.area); at = run.map.nodes.find((n) => (at.next || []).includes(n.id) && !isSide(n)); } } // the city's areas count towards the depth, as on foot
    const ob = opt('boons', 'offerBoons'), ab = opt('boons', 'addBoon');
    for (let i = 0; ob && ab && i < 7; i++) { const o = ob(run, rngOf(hashSeed(run.seed, 'door' + i)), 3, { locked: lockedOf(this.meta), act: 1, noDuo: true })[0]; if (o) ab(run, o.id, o.rarity); }
    run.doors = ['firstname']; run.act = 2; run.map = buildMap(run.seed, 2, this.meta, run); run.at = null; run.blessed = true;
    this.syncSave(); const st = this.heroStats(); run.maxHp = st.maxHp; run.hp = st.maxHp; run.tonics = st.maxTonics; this.embersShown = run.embers;
    const h = this.world && this.world.hero; if (h) { h.maxHp = h.hp = st.maxHp; h.tonics = st.maxTonics; } this.persist(); // (what is saved is read off the warden who stands there)
  }
  // New gear since the last area (the weapon and the armor follow the depth; the merchant sells them early): a moment
  // to see it, once the area's title has gone: a burst of the weapon's light at the warden, the name.
  gearCheck(hero) {
    const run = this.run; if (!run || !hero || !hero.stats || this.levelId === 'prologue' || this.duelOn) return;
    const st = hero.stats; const at = st.armorTier | 0; const g = run.gear; run.gear = { weapon: st.weapon, armor: at };
    if (!g) return; const items = [];
    if (st.weapon !== g.weapon && WEAPONS[st.weapon]) items.push({ kind: 'NEW WEAPON', name: WEAPONS[st.weapon].name, desc: WEAPONS[st.weapon].desc, col: (WEAPON_FX[st.weapon] || {}).trail });
    if (at > (g.armor | 0)) items.push({ kind: 'NEW ARMOR', name: armorName(run.hero, at), desc: ARMOR_DESC[at], col: [2.6, 2.2, 1.4] });
    if (items.length) this.gearNews = { items, i: 0, t: this.card ? -3.4 : -0.8, fired: -1 };
  }
  gearStep(dt, ui, W, H) {
    const N = this.gearNews; if (!N) return; N.t += dt * (this.world && this.world.combat ? 3 : 1); if (N.t < 0) return;
    const it = N.items[N.i]; if (!it) { this.gearNews = null; return; }
    const hero = this.world && this.world.hero;
    if (N.fired !== N.i && hero) { // the moment: light bursts off the warden
      N.fired = N.i; const c = it.col || [2.6, 2.4, 2]; this.fx.shockRing(hero.x, hero.z, 3.2, c, 0.6); this.fx.embers(hero.x, 1, hero.z, 40, c); this.fx.emit(hero.x, 1.2, hero.z, { n: 30, speed: 2.4, life: 0.6, grav: -1, color: c, size: 1 });
      this.sound.play('special', { vol: 0.5 }); this.sound.play('bigBell', { vol: 0.4, delay: 0.1 }); this.zoomPunch = 1.45;
    }
    const D = 3.2, t = N.t; const a = Math.max(0, Math.min(1, t * 4, (D - t) * 2.5));
    const y = Math.round(H * 0.2); const sc = ui.measure(it.name, 2) <= W - 40 ? 2 : 1;
    ui.plate(W / 2, y - 5, Math.max(ui.measure(it.name, sc), it.desc ? ui.measure(it.desc) : 0) + 24, sc * 7 + (it.desc ? 32 : 20), a * 0.75);
    ui.text(it.kind, W / 2, y, { align: 'center', color: COL.gold, alpha: a });
    ui.text(it.name, W / 2, y + 11, { align: 'center', scale: sc, color: COL.white, alpha: a });
    const bw = Math.round(ui.measure(it.name, sc) * Math.min(1, t * 3)); ui.rect(Math.round(W / 2 - bw / 2), y + 11 + sc * 7 + 3, bw, 1, '#c8a040');
    if (it.desc) ui.text(it.desc, W / 2, y + 11 + sc * 7 + 8, { align: 'center', color: COL.dim, alpha: a });
    if (t > D) { N.i++; N.t = -0.3; }
  }
  // the mastery a match earned: a strip at the top (the warden's name, the bar filling, +XP), then, for each trait it
  // taught, the trait's name slammed in with what it does
  drawXp(ui, dt) {
    const N = this.xpNews; N.t += dt; if (N.t < 0) return; const W = ui.w, H = ui.h; const col = COL.gold;
    const L = N.learned || []; const D = 3.0 + L.length * 3.2; if (N.t > D) { this.xpNews = null; return; }
    const a = Math.max(0, Math.min(1, N.t * 4, (D - N.t) * 3));
    const bw = Math.min(200, W - 40), bx = Math.round(W / 2 - bw / 2), bh = (ui.safe.t | 0) + 25, by = (ui.safe.t | 0) + 5 - Math.round((1 - a) * bh); // a band that comes down over the header and leaves again
    ui.rect(0, by - 5 - (ui.safe.t | 0), W, bh, '#0b0d12'); ui.rect(0, by + 19, W, 1, col);
    const name = (HEROES[N.hero] || {}).name || ''; ui.text(name + '  MASTERY ' + (N.t > 1.2 ? N.levelAfter : N.level), bx, by, { color: COL.white, alpha: a });
    ui.text('+' + N.xp + ' XP', bx + bw, by, { align: 'right', color: col, alpha: a });
    const k = Math.min(1, Math.max(0, (N.t - 0.3) / 0.9)); const lvUp = N.levelAfter > N.level;
    const fill = lvUp ? (k < 0.6 ? N.frac0 + (1 - N.frac0) * (k / 0.6) : N.frac1 * ((k - 0.6) / 0.4)) : N.frac0 + (N.frac1 - N.frac0) * k;
    ui.rect(bx, by + 11, bw, 4, 'rgba(60,50,30,' + a.toFixed(2) + ')'); ui.rect(bx, by + 11, Math.round(bw * Math.max(0, Math.min(1, fill))), 4, col);
    if (lvUp && N.t > 1.2 && !N.rang) { N.rang = true; this.sound.play('bigBell', { vol: 0.5 }); }
    const i = Math.floor((N.t - 3.0) / 3.2); const T = L[i];
    if (T && N.t > 3.0) {
      const tt = N.t - 3.0 - i * 3.2; if (N.shown !== i) { N.shown = i; this.sound.play('special', { vol: 0.6 }); this.sound.play('perfect', { delay: 0.15 }); }
      const b = Math.max(0, Math.min(1, tt * 5, (3.2 - tt) * 3)); ui.veil(0.9 * b);
      const sc = ui.measure(T.name, 3) <= W - 30 ? 3 : 2; const y = Math.round(H * 0.42) + (tt < 0.1 ? -2 : 0);
      ui.text('NEW TRAIT', W / 2, y - 14, { align: 'center', color: col, alpha: b });
      ui.text(T.name, W / 2, y, { align: 'center', scale: sc + (tt < 0.1 ? 1 : 0), color: COL.white, alpha: b });
      const lw = Math.round(ui.measure(T.name, sc) * Math.min(1, tt * 4)); ui.rect(Math.round(W / 2 - lw / 2), y + sc * 7 + 3, lw, 2, '#c02028');
      ui.wrap(T.desc || '', W - 60).forEach((l, j) => ui.text(l, W / 2, y + sc * 7 + 10 + j * 10, { align: 'center', color: COL.text, alpha: b }));
      ui.text((N.equipped || []).includes(T.id) ? 'ACTIVE NOW' : 'CHOOSE IT AT THE START OF A RUN', W / 2, y + sc * 7 + 34, { align: 'center', color: COL.dim, alpha: b });
    }
  }
  // The Old Road: the first run's tutorial; later runs a short cinematic walk to the gate. A save from before the
  // Crow-Masked Warden's tutorial ('crow' not seen) plays it once; SETTINGS > TUTORIAL asks for it again.
  async oldRoad() {
    const first = !this.meta.story.seen.tutorial;
    this.run.at = null; this.node = { id: 'road', kind: 'road', area: 'prologue', tier: 0 };
    // the very first time: the opening cinematic (the bell, the night, every great enemy ahead, God), then the duel
    if (first && !this.seen('opening') && SCENES.opening && !this.noScenes) {
      this.duelOn = false; await this.enterArea(this.node, { road: true });
      this.playScene('opening', { run: this.run }, () => this.oldRoad(), { always: true }); return;
    }
    const teach = this.duelOn = first || (!this.seen('crow') && !(this.run.rush || this.run.daily));
    await this.enterArea(this.node, { road: true });
    if (!teach) this.playScene('road.short', { run: this.run }, () => this.openMap(), { always: true });
  }
  resumeRun() {
    const run = this.run; if (!run) { this.newRunFlow(); return; }
    this.syncSave(); this.embersShown = run.embers;
    const n = currentNode(run);
    if (n && !run.cleared.includes(n.id)) this.runNode(n, { resume: true }); else this.openMap();
  }
  openMap() {
    const run = this.run; if (!run) { this.go('title'); return; }
    this.node = null; this.leaveHaven();
    if (run.expedition && actOver(run)) { this.finishRun('victory'); return; }
    if (actOver(run)) { if (!advanceAct(run, this.meta)) { this.roadGoesOn(); return; } this.track({ type: 'actEnter', act: run.act }); if (towerLevel(this.meta, 'vow') > 0) run.tonics = this.maxTonics(); }
    this.persist();
    // A BLESSING (the Bell Tower's FAITH): the run begins with a boon of three
    if (run.blessing && !run.blessed && run.act === 1 && !run.at) { run.blessed = true; this.offerBoon('start', () => this.openMap(), { minRarity: run.blessing === 'rare' ? 'rare' : undefined }); return; }
    if (run.rush) { const nx = nextNodes(run); const pick = nx.find((x) => x.kind === 'boss') || nx.find((x) => x.kind === 'area') || nx[0]; if (pick) { this.goNode(pick.id); return; } }
    this.closeScreen(); this.toRoad();
    this.openScreen('MapScreen', { run, map: run.map, meta: this.meta, tonics: run.tonics ?? this.maxTonics() }, { pick: (id) => this.goNode(id) });
  }
  // Between places the warden is on the road: nothing of the last place is kept, drawn or updated behind the road's own
  // screens (the choice of the next stop, a merchant, a meeting), so they are quiet, quick and easy on the phone.
  toRoad() {
    const run = this.run; this.token++; this.timers = []; if (this.level) this.r.scene.remove(this.level.group);
    this.view.clear(); this.fx.clear(); this.clearNotes(); this.groundAt = () => 0;
    const def = { id: 'map', name: 'The Road', bounds: [-10, -10, 10, 10], ambience: { fog: 0x0a0c12, rain: 0.45 }, start: { x: 0, z: 0, face: Math.PI } };
    const L = this.road || (this.road = { group: new THREE.Group(), def, solids: [], lights: [], anims: [], marks: {}, lamps: [], chests: [] });
    this.r.scene.add(L.group); this.level = L; this.levelId = 'map'; this.atmos.setLevel(def.ambience, L.lights); this.sound.setRain(0.45); this.r.post.dawn = 0; this.sound.setMusic('haven');
    this.world = new World({ solids: [], bounds: def.bounds, seed: 5 }); this.boss = null; this.encs = []; this.hints = []; this.tutorial = null; this.card = null; this.bossState = 'idle'; this.miniLive = [];
    const h = this.world.spawnHero(0, 0, { ...this.heroStats(), face: Math.PI * 0.75 }); h.anim = 'idle'; h.state = 'idle'; if (run && run.hp !== null) h.hp = Math.min(h.maxHp, run.hp);
    this.camFocus.set(0, 0.8, 0); this.r.focus.copy(this.camFocus);
  }
  // the run stops at the last act this save has opened (or that is built): a card, then a victorious summary
  roadGoesOn() {
    const run = this.run; const why = roadEnd(run, this.meta) || 'locked';
    if (why === 'end') { this.finishRun('ending:' + (run.choice === 'sing' ? 'song' : 'dawn')); return; }
    this.closeScreen(); this.leaveHaven();
    this.storyLines = (ROAD_GOES_ON[why] || ROAD_GOES_ON.locked).slice(); if (why === SEVEN && authorityBeaten(this.meta, 'athoth')) this.storyLines.unshift('ONE DOOR STANDS OPEN.'); this.storyNext = () => this.finishRun('victory');
    this.sound.play('bigBell', { vol: 0.6 }); this.go('story');
  }
  // the final choice and the ending belong to God's fight at the Throne; until the Throne is built (and while the
  // run cannot go past Act III) they stay with the Wheel at the Empyrean, as before
  finaleReady() { return !!LEVELS.throne && knownBoss('god'); }
  finalBoss(type) {
    if (type === 'god') return true;
    if (type !== 'wheel') return false;
    return !this.finaleReady() && !(actUnlocked(this.meta, 4) && actPlayable(4));
  }
  goNode(id) {
    const run = this.run; const n = enterNode(run, id); if (!n) { this.sound.play('ui'); return; }
    this.sound.play('uiOk'); run.prog = null; this.persist(); this.track({ type: 'node', kind: n.kind, node: n });
    this.closeScreen(); this.runNode(n);
  }
  runNode(n, o = {}) {
    this.node = n; this.variant = null;
    if (n.kind === 'area' || n.kind === 'boss' || isSide(n)) this.enterArea(n, o);
    else if (n.kind === 'event') this.doEvent(n);
    else if (n.kind === 'shrine') this.enterShrine(n);
    else if (n.kind === 'merchant') this.doMerchant(n);
    else if (n.kind === 'trial') this.doTrial(n);
    else if (n.kind === 'quest') this.doQuest(n);
    else this.nodeDone();
  }
  // the node is done: on to the map (an act's boss: the next act's map; the last one ends the run elsewhere)
  nodeDone(extra = {}) {
    const run = this.run; if (!run) return;
    // a match won: mastery at once (run.js matchXp), shown over the map; a trait learned shows its name
    const cn = currentNode(run); if (cn && (cn.kind === 'area' || cn.kind === 'boss' || isSide(cn)) && !run.cleared.includes(cn.id) && !this.duelOn) {
      try { const ws = this.world && this.world.stats; const r = matchXp(this.meta, run, { boss: cn.kind === 'boss' || isSide(cn), kills: ws ? ws.kills : 0, perfects: ws ? ws.perfects : 0 }); this.xpNews = { ...r, hero: run.hero, t: -0.5 }; } catch (err) { console.error('bellmourn: matchXp', err); }
    }
    this.keepHero(); completeNode(run, extra); run.prog = null; this.persist();
    this.closeScreen(); this.openMap();
  }

  // ---- areas: the level as this run plays it
  levelFor(n) {
    const base = isSide(n) ? huntDef(LEVELS[n.area], n) : LEVELS[n.area]; if (!base) return null;
    let def = base; let variant = null;
    if (n.variant) { variant = (base.variants || []).find((v) => v.id === n.variant) || null; const gv = opt('variants', 'getVariant'); if (!variant && gv) { try { variant = gv(n.area, n.variant); } catch (e) { /* */ } } }
    const av = opt('variants', 'applyVariant'); if (variant && av) { try { def = av(base, variant, { short: n.short === true, seed: hashSeed((this.run && this.run.seed) || 1, n.id) % 100000, meta: this.meta, run: this.run }) || base; } catch (err) { console.error('bellmourn: applyVariant', err); def = base; } }
    def = { ...def, tier: n.tier ?? def.tier ?? 0 }; if (onSeven(this.run) && !isSide(n)) def = thinned(def, base.tier ?? AREA_TIER[n.area] ?? 0); // a place of the last acts, met early: its rooms, without the crowd
    // the boss: the variant's pool (D's bossPool), seeded per node; the level's own if the drawn one is unknown
    if (def.boss && n.kind !== 'trial') {
      let type = def.boss.type; const bp = opt('bosses5', 'bossPool'); let pool = null;
      if (bp) { try { pool = bp(n.area, variant); } catch (e) { pool = null; } } if ((!pool || !pool.length) && variant && Array.isArray(variant.bossPool)) pool = variant.bossPool;
      if (pool && pool.length) { const t = pool[hashSeed((this.run && this.run.seed) || 1, n.id, 'boss') % pool.length]; if (knownBoss(t)) type = t; }
      // the new road: an area shows its own keeper until they have fallen once; hunts and duels have theirs (firmament.js)
      if (onSeven(this.run)) type = isSide(n) ? HUNTS[n.hunt].boss : roadBoss(def.boss.type, (pool || []).filter(knownBoss), this.meta, this.run, hashSeed(this.run.seed, n.id, 'boss'));
      { const fq = new URLSearchParams(location.search).get('bossType'); if (fq && knownBoss(fq)) type = fq; } // debug: ?bossType=<type> fields that boss (tests, trailers)
      def.boss = { ...def.boss, type, baseTier: base.tier ?? 0 };
    }
    this.variant = variant; const nv = opt('variants', 'noteVariant'); if (nv && variant && this.run) { try { nv(this.run, variant); } catch (e) { /* */ } }
    return def;
  }
  async enterArea(n, o = {}) {
    if (!LEVELS[n.area]) { console.warn('bellmourn: level not built: ' + n.area); this.nodeDone(); return; }
    this.closeScreen(); this.node = n;
    this.go('loading'); this.r.post.fade = 1;
    const def = this.levelFor(n) || LEVELS[n.area];
    await this.loadLevel(n.area, { fromStart: true, def });
    this.persist();
    const a = ACT_OF(n.area); const cond = def.conditionName || n.cond || (this.variant && (this.variant.name || this.variant.condition)) || '';
    this.card = { t: 0, sup: n.kind === 'road' || n.area === 'prologue' ? 'PROLOGUE' : onSeven(this.run) ? this.placeLine(n, cond) : (n.kind === 'boss' ? 'ACT ' + actRoman(a || 1) + '  THE LAST OF IT' : 'ACT ' + actRoman(a || 1) + (cond ? '  ' + String(cond).toUpperCase() : '')), title: def.name.toUpperCase(), line: (def.variantName ? String(def.variantName).toUpperCase() + '. ' : '') + (def.tagline || '') };
    if (this.duelOn) this.card = null;
    this.go('play'); this.fadeIn = 0;
    // a scene on the way in, the first time only
    if (this.run && this.run.rush && this.level.def.boss && this.world && this.world.hero) { const BZ = this.level.def.boss.zone; const h = this.world.hero; h.x = (BZ[0] + BZ[2]) / 2; h.z = BZ[3] - 0.5; this.camFocus.set(h.x, 0.8, h.z); if (this.card) this.card.sup = 'BOSS RUSH  ' + ((this.run.stats.bosses || []).length + 1); }
    const sid = this.noAutoScenes || o.road || (this.run && this.run.rush) ? null : (ON_ENTER[n.area] && !this.seen(ON_ENTER[n.area]) ? ON_ENTER[n.area] : null);
    if (sid) this.playScene(sid, {}, () => { this.go('play'); this.fadeIn = 1; if (this.card) this.card.t = 0; });
    if (n.kind !== 'road') this.track({ type: 'areaEnter', area: n.area, node: n });
    if (onSeven(this.run) && n.kind !== 'road') this.sevenSeen(n.area);
  }
  // ---- the new road (firmament.js)
  // the small line over an area's name: where on the road it stands, and its condition
  placeLine(n, cond = '') { const A = n.kind === 'boss' && AUTHORITIES[n.boss]; return (A ? placeName(this.run, n.act) + '  THE KEEPER OF ' + A.keeps : n.kind === 'hunt' ? 'A HUNT' : n.kind === 'duel' ? 'A DUEL' : n.kind === 'boss' ? placeName(this.run, n.act) + '  THE LAST OF IT' : placeName(this.run, n.act)) + (cond && !A ? '  ' + String(cond).toUpperCase() : ''); }
  // an area looked at for the first time may open a hunt, on this run's map if there is still a row ahead for it
  sevenSeen(area) {
    const F = firmament(this.meta); if (F.seen[area]) return; F.seen[area] = true;
    for (const H of Object.values(HUNTS)) if (H.opens === area) { const nd = openHunt(this.run, this.meta, H.id); if (nd) this.after(5, () => { this.ui.toast(H.news, { color: COL.gold, life: 5 }); this.sound.play('bigBell', { vol: 0.4 }); }); }
    this.persist();
  }
  // a clue found: saved at once, read out over the map (drawClue)
  clue(where) {
    if (!onSeven(this.run)) return; const got = findClues(this.meta, where); if (!got.length) return;
    this.run.clues = [...(this.run.clues || []), ...got]; this.clueNews = { ids: [...((this.clueNews && this.clueNews.ids.slice(this.clueNews.i)) || []), ...got], i: 0, t: -0.4 }; this.persist();
  }
  // the clue as a slip of paper over the road, until it is tapped away: what kind it is (proof, rumour, opinion), its title, its words
  drawClue(ui, dt) {
    const N = this.clueNews; if (!N) return; const C = CLUES[N.ids[N.i]]; if (!C) { this.clueNews = null; return; }
    N.t += dt; if (N.t < 0) return; const K = CLUE_KIND[C.kind]; const D = 9; if (this.auto && N.t > D) { N.i++; N.t = -0.3; return; }
    if (!N.rang || N.rang !== N.i + 1) { N.rang = N.i + 1; this.sound.play('pen', { vol: 0.7 }); }
    const a = Math.max(0, Math.min(1, N.t * 4)); const W = ui.w; ui.veil(0.82 * a); const w = Math.min(W - 24, 300), ls = ui.wrap(C.text, w - 16).slice(0, 5), h = 24 + ls.length * 9; const x = Math.round(W / 2 - w / 2), y = Math.round((ui.h - h) / 2) - 8 - Math.round((1 - Math.min(1, N.t * 4)) * 8);
    ui.rect(x, y, w, h, 'rgba(18,16,14,' + a.toFixed(2) + ')'); ui.rect(x, y, 2, h, K.col); if (N.t > 0.8) ui.text('TAP TO GO ON', W / 2, y + h + 8, { align: 'center', color: COL.dim, alpha: a }); // PROPOSAL
    ui.text(C.title, x + 8, y + 5, { color: '#ffe9c8', alpha: a }); ui.text(K.name, x + w - 6, y + 5, { align: 'right', color: K.col, alpha: a });
    ls.forEach((l, i) => ui.text(l, x + 8, y + 18 + i * 9, { color: COL.text, alpha: a, shadow: false }));
  }
  // out through the exit after the boss: health and tonics kept, the node done
  finishArea() {
    if (this.run && this.run.coop) { this.coopEnd('victory'); return; } // co-op: the expedition's one area
    if (this.leaving) return; this.leaving = true; this.fadeOut = 0; this.keepHero();
    const n = this.node; this.track({ type: 'areaClear', area: n && n.area, node: n }); if (n && !isSide(n)) this.clue({ area: n.area });
    this.after(0.65, () => { this.leaving = false; if (!n || n.kind === 'road') { this.openMap(); return; } this.nodeDone({ boss: this.areaBoss, echo: this.areaBoss }); this.areaBoss = null; });
  }

  // ---- boons (B): after each cleared fight, a trial, some events, a boss
  offerBoon(source, then, o = {}) {
    if (this.run && this.run.coop) { then(); return; } // co-op: no boon screens yet (they would stop both players)
    const run = this.run; const ob = opt('boons', 'offerBoons');
    let offers = [];
    // the element this place promised on the road (two of the three are of it); else a gift the run carries shows itself once
    const show = o.res ? undefined : (source !== 'merchant' && source !== 'start' && roadRes(run, currentNode(run))) || (!(run.stats.boons | 0) && (run.gifts || [])[0]) || undefined;
    const roll = () => { const rng = rngOf(hashSeed(run.seed, run.at || 'road', source, (run.stats.boons | 0), this.rerollN | 0)); try { offers = ob ? (ob(run, rng, Math.max(2, Math.round(curseMod(run, 'boonChoicesAdd', boonChoices(run, this.meta)))), { source, luck: towerLevel(this.meta, 'luck'), minRarity: o.minRarity, res: o.res, rarityBoost: 0.15 * towerLevel(this.meta, 'luck'), locked: lockedOf(this.meta), show, showN: 2, act: run.act, hero: run.hero, heroId: run.hero, abilities: (HEROES[run.hero].abilities || []).slice(0, 2) }) || []) : []; } catch (err) { console.error('bellmourn: offerBoons', err); offers = []; } };
    this.rerollN = 0; roll();
    if (!offers.length) { if (!ob) this.ui.toast('A VOICE ANSWERS, BUT FINDS NO SHAPE YET', { color: COL.dim, life: 2 }); then(); return; } // PROPOSAL
    const back = this.state === 'play' ? 'play' : null;
    const handlers = {
      pick: (id) => {
        const it = offers.find((x) => x.id === id) || offers[0]; const ab = opt('boons', 'addBoon');
        try { if (ab) ab(run, it.id, it.rarity, it.by); else run.boons.push({ id: it.id, rarity: it.rarity }); } catch (err) { console.error('bellmourn: addBoon', err); }
        run.stats.boons = (run.stats.boons | 0) + 1; this.sound.play('upgrade');
        this.track(it.grow ? { type: 'grow', res: it.grow } : { type: 'boon', id: it.id, rarity: it.rarity, res: it.def && it.def.res });
        this.closeScreen(); if (back) this.go('play'); this.refreshHero(); this.persist(); then(it);
      },
      reroll: () => {
        if ((run.rerolls | 0) <= 0) { this.sound.play('ui'); return false; }
        run.rerolls--; this.rerollN++; roll(); this.sound.play('uiOk'); if (this.screen && this.screen.open) this.screen.open(data(), handlers); this.screenData = data(); return true;
      },
      // a rewarded ad for one more reroll (once an offer): true when it was earned (the screen then rerolls)
      adReroll: async () => { const r = await Platform.ads.showRewarded('boonReroll'); if (!r.ok) { this.ui.toast(r.reason === 'not-ready' ? 'THE AD IS STILL ON ITS WAY' : 'NO AD COULD BE SHOWN', { color: COL.dim, life: 1.6 }); return false; } adUsed++; run.rerolls = (run.rerolls | 0) + 1; return true; }, // PROPOSAL
    };
    let adUsed = 0; const data = () => ({ run, offers, source, show, rerolls: run.rerolls | 0, adReroll: () => !this.auto && rewardedOffer('boonReroll', adUsed) && Platform.ads.offerable() }); // asked each frame (consent may answer late)
    if (Platform.ads.offerable()) Platform.ads.preload('rewarded');
    this.openScreen('BoonScreen', data(), handlers);
  }
  maxTonics() { const h = this.world && this.world.hero; return h && h.stats ? h.stats.maxTonics : this.heroStats().maxTonics; }

  // ---- events (C)
  doEvent(n, o = {}) {
    const run = this.run, meta = this.meta; const rng = rngOf(hashSeed(run.seed, n.id, 'event'));
    let ev = null; const pe = opt('events', 'pickEvent'), E = OPT.events && OPT.events.EVENTS;
    try { const de = opt('events', 'dealEvent'); if (o.eventId && de) ev = de(run, o.eventId); if (!ev && o.eventId && E) ev = Array.isArray(E) ? E.find((x) => x.id === o.eventId) : E[o.eventId]; if (!ev && pe) ev = pe(run, meta, rng, { node: n, act: run.act, quest: o.quest }); } catch (err) { console.error('bellmourn: pickEvent', err); }
    if (!ev) ev = fallbackEvent(run); else { const ne = opt('events', 'noteEvent'); if (ne) { try { ne(run, ev.id); } catch (e) { /* */ } } }
    const re = opt('events', 'resolveEvent');
    this.openScreen('EventScreen', { run, event: ev, meta }, {
      choose: (i) => {
        let res = null;
        try { res = ev.fallback ? ev.resolve(run, i) : (re ? re(run, meta, ev.id, i, rng) : null); } catch (err) { console.error('bellmourn: resolveEvent', err); }
        res = res || { lines: ['NOTHING HAPPENS.'], changes: {} };
        const after = this.applyChanges(res.changes || {}, n); this.clue({ event: ev.id }); this.persist(); this.track({ type: 'event', id: ev.id, choice: i, changes: res.changes });
        const done = () => {
          if (after.fight) { this.doTrial({ ...n, area: after.fight.area || n.area || this.questArea(), tier: n.tier ?? run.tier ?? 0 }, { ambush: true, encounter: after.fight.foes ? after.fight : null, elite: after.fight.elite, then: after.boon ? 'boon' : null }); return; }
          if (after.boon) this.eventBoon(after.boon, () => this.nodeDone()); else this.nodeDone();
        };
        const lines = [...(res.lines || []), ...(after.lines || [])];
        if (this.screen && typeof this.screen.showResult === 'function') this.screen.showResult(lines, done, res.changes || {}); else done();
      },
    });
  }
  // what an event's choice changes (C's resolveEvent returns them; C's applyChanges applies them to the run and
  // meta when present, else the game does). Returns what only the game can do: { boon, fight, lines }.
  applyChanges(ch, n) {
    const run = this.run, meta = this.meta; const out = { lines: [] }; if (!ch) return out;
    if (ch.rerolls) { run.rerolls = (run.rerolls | 0) + ch.rerolls; ch = { ...ch }; delete ch.rerolls; }
    const friends0 = (meta.friends || []).slice();
    const ac = opt('events', 'applyChanges');
    if (ac) {
      let r = null; try { r = ac(run, meta, ch); } catch (err) { console.error('bellmourn: applyChanges', err); }
      const pd = (r && r.pending) || {}; out.lines = (r && r.lines) || []; if (pd.boon) out.boon = pd.boon; if (pd.fight) out.fight = pd.fight;
    } else {
      if (typeof ch.hp === 'number' && run.maxHp) run.hp = Math.max(1, Math.min(run.maxHp, (run.hp ?? run.maxHp) + ch.hp));
      if (typeof ch.hpPct === 'number' && run.maxHp) run.hp = Math.max(1, Math.min(run.maxHp, (run.hp ?? run.maxHp) + Math.round(run.maxHp * ch.hpPct)));
      if (typeof ch.maxHp === 'number' && run.maxHp) { run.maxHp = Math.max(10, run.maxHp + ch.maxHp); run.hp = Math.min(run.maxHp, run.hp); }
      if (typeof ch.embers === 'number') run.embers = Math.max(0, (run.embers | 0) + ch.embers);
      if (typeof ch.tonics === 'number') run.tonics = Math.max(0, (run.tonics ?? 0) + ch.tonics);
      if (ch.curse && !run.curses.includes(ch.curse)) run.curses.push(ch.curse);
      if (ch.relic && !run.relics.includes(ch.relic)) run.relics.push(ch.relic);
      if (ch.hint) meta.hints[ch.hint] = true;
      if (ch.boon) out.boon = ch.boon; if (ch.fight) out.fight = ch.fight;
    }
    if (run.tonics !== null) run.tonics = Math.min(this.maxTonics(), run.tonics);
    if (ch.hp > 0 || ch.hpPct > 0) this.track({ type: 'heal', amt: ch.hp || Math.round((run.maxHp || 0) * ch.hpPct), source: 'event' });
    if (ch.hint) this.track({ type: 'hint', id: ch.hint });
    for (const f of meta.friends || []) if (!friends0.includes(f) && HEROES[f]) { this.ui.toast(HEROES[f].name + ' WILL STAND WITH YOU', { color: COL.gold, big: true, life: 3 }); this.track({ type: 'friend', hero: f }); } // PROPOSAL
    this.syncSave(); this.persistMeta(); return out;
  }
  // the element held most of gains a level (a gift of an event, the merchant's whetstone); returns its key, or null
  growBest(by = 1) {
    const run = this.run, G = opt('boons', 'growable'), gr = opt('boons', 'growRes'); if (!G || !gr) return null; const g = G(run)[0]; if (!g) return null;
    gr(run, g.res, by); this.track({ type: 'grow', res: g.res }); this.ui.toast(elName(g.res) + ' GROWS', { color: COL.gold, big: true, life: 2 }); this.refreshHero(); return g.res; // PROPOSAL
  }
  // a boon an event asked for: an offer (of one element), or the fullest element growing
  eventBoon(b, then) {
    const run = this.run;
    if (b === 'upgrade') { this.growBest(); then(); return; }
    this.offerBoon('event', then, { res: b && typeof b === 'object' ? b.res : undefined, minRarity: b === 'rare' ? 'rare' : undefined });
  }
  // ---- the merchant
  doMerchant(n) {
    // his shelf is laid out once and kept with the run: the same wares after a boon is chosen or the app reopened; what
    // was bought from the last merchant is not sold out at this one
    const run = this.run; if (!run.shop || run.shop.at !== n.id) { run.shop = { at: n.id, stock: merchantStock(run, n.id) }; run.bought = []; }
    const stock = run.shop.stock; const G = OPT.boons && OPT.boons.growable ? OPT.boons.growable(run)[0] : null; for (const it of stock) if (it.kind === 'upgrade') it.res = G ? G.res : null;
    const handlers = {
      buy: (item) => {
        const r = buyItem(run, item, this.maxTonics());
        this.sound.play(r.ok ? 'upgrade' : 'ui'); this.ui.toast(r.msg, { color: r.ok ? COL.gold : COL.dim, life: 1.6 });
        if (r.ok && r.then === 'heal') this.healTo(0.4);
        if (r.ok && r.then === 'upgrade') this.growBest();
        this.syncSave(); this.persist(); this.track({ type: 'buy', item: item.kind, id: item.id, ok: r.ok });
        if (r.ok && r.then === 'boon') { this.offerBoon('merchant', () => this.doMerchant(n)); return r; }
        return r;
      },
      leave: () => this.nodeDone(),
    };
    this.openScreen('MerchantScreen', { run, stock, maxTonics: this.maxTonics() }, handlers);
  }
  healTo(frac) { const run = this.run; const got = healRun(run, frac); if (got > 0) this.track({ type: 'heal', amt: got, source: this.node && this.node.kind }); const h = this.world && this.world.hero; if (h && !h.cut && run.hp !== null && this.levelId !== 'haven') h.hp = Math.min(h.maxHp, run.hp); return got; }

  // ---- trials: an elite arena (an area's boss arena, its boss away, elites in waves)
  async doTrial(n, o = {}) {
    const area = LEVELS[n.area] ? n.area : 'gate'; const run = this.run;
    this.closeScreen(); this.go('loading'); this.r.post.fade = 1;
    const base = LEVELS[area]; const B = base.boss;
    const def = { ...base, tier: n.tier ?? run.tier ?? 0, foes: [], encounters: [], boss: null, exit: null, items: [], lamps: [], hints: [] };
    await this.loadLevel(area, { fromStart: true, def });
    const w = this.world, h = w.hero;
    if (B) { h.x = (B.zone[0] + B.zone[2]) / 2; h.z = B.zone[3] - 1.5; h.face = Math.PI; for (const g of B.gates || []) this.gate(g, false, true); }
    // the foes: the area's own kinds, every one elite (an ambush from an event: a little fewer)
    let types = [...new Set((base.encounters || []).flatMap((e) => e.waves.flatMap((wv) => wv.foes.map((f) => f.t))).filter(knownFoe))]; if (!types.length) types.push('hushed', 'warden');
    const QE = o.encounter; if (QE && Array.isArray(QE.foes)) types = QE.foes.filter(knownFoe).length ? QE.foes.filter(knownFoe) : types;
    const rng = rngOf(hashSeed(run.seed, n.id, 'trial')); const cx = B ? B.x : h.x, cz = B ? B.z : h.z - 5; const waves = o.ambush || o.quest ? 1 : 2;
    const mk = (k) => ({ foes: new Array(k).fill(0).map((_, i) => { const a = (i / k) * Math.PI * 2 + rng() * 0.5; return { t: QE ? types[i % types.length] : types[Math.floor(rng() * types.length)], x: cx + Math.sin(a) * 2.6, z: cz + Math.cos(a) * 2.2, element: QE && QE.element, elite: QE ? (i === 0 ? QE.elite : undefined) : (o.elite === false ? undefined : AFFIX_LIST[Math.floor(rng() * AFFIX_LIST.length)]) }; }) });
    const enc = { id: 'trial', zone: B ? B.zone : [h.x - 20, h.z - 20, h.x + 20, h.z + 20], waves: Array.from({ length: waves }, (_, i) => mk(QE ? types.length : (o.ambush ? 3 : 3 + i))), gates: [], opens: [], msg: o.ambush ? 'AMBUSH!' : 'THE TRIAL', done: o.ambush ? 'THE AMBUSH IS BROKEN' : 'TRIAL WON', trial: true, state: 'idle', wave: -1, mine: [], delay: 0 }; // PROPOSAL
    this.encs = [enc]; this.trial = { node: n, ambush: !!o.ambush, quest: !!o.quest }; this.bossState = 'done';
    this.card = { t: 0, sup: o.ambush ? 'AN AMBUSH' : 'A TRIAL', title: (o.ambush ? 'AMBUSH' : 'THE TRIAL OF ' + (AREA_NAMES[area] || '').replace(/^THE /, '')), line: o.ambush ? '' : 'ELITES ONLY. THE PRIZE IS A RARE BOON.' }; // PROPOSAL
    this.go('play'); this.fadeIn = 0;
  }
  trialWon() {
    const t = this.trial; this.trial = null; for (const g of (this.level.def && LEVELS[this.levelId] && LEVELS[this.levelId].boss ? LEVELS[this.levelId].boss.gates : []) || []) this.gate(g, true);
    this.track({ type: 'trial', ambush: t && t.ambush, quest: t && t.quest });
    if (t && t.quest) { this.run.prog = { ...(this.run.prog || {}), node: this.run.at, questFought: t.node.id }; this.keepHero(); this.persist(); this.after(1.4, () => { this.leaving = true; this.fadeOut = 0; this.after(0.6, () => { this.leaving = false; this.doEvent(t.node, { eventId: t.node.event, quest: t.node.quest }); }); }); return; }
    this.after(1.2, () => this.offerBoon('trial', () => { this.keepHero(); this.leaving = true; this.fadeOut = 0; this.after(0.6, () => { this.leaving = false; this.nodeDone(); }); }, { minRarity: t && t.ambush ? undefined : 'rare' }));
  }

  // ---- quests (C): a quest node runs its step (an event of its own, or an area)
  doQuest(n) {
    if (n.encounter && !(this.run.prog && this.run.prog.questFought === n.id)) { this.doTrial({ ...n, area: n.area || this.questArea(), tier: n.tier ?? this.run.tier ?? 0 }, { quest: true, encounter: n.encounter }); return; }
    this.doEvent(n, { eventId: n.event, quest: n.quest });
  }
  questArea() { const run = this.run; const a = (run.stats.areas || []).slice(-1)[0]; return LEVELS[a] ? a : (run.act === 2 ? 'frostmarch' : (run.act === 3 ? 'marsh' : 'gate')); }
  // an event opened from inside an area (a cursed lamp's touch): the card over the frozen fight, then back to it
  openEvent(id) {
    const run = this.run, meta = this.meta; const E = OPT.events && OPT.events.EVENTS; let ev = null; try { const de = opt('events', 'dealEvent'); ev = de ? de(run, id) : null; if (!ev) ev = E ? (Array.isArray(E) ? E.find((x) => x.id === id) : E[id]) : null; } catch (e) { ev = null; } const ne = opt('events', 'noteEvent'); if (ev && ne) { try { ne(run, ev.id); } catch (e) { /* */ } }
    if (!ev) return false; const rng = rngOf(hashSeed(run.seed, run.at || 'x', id)); const re = opt('events', 'resolveEvent');
    this.after(0.4, () => this.openScreen('EventScreen', { run, event: ev, meta }, { choose: (i) => {
      let res = null; try { res = re ? re(run, meta, ev.id, i, rng) : null; } catch (err) { console.error('bellmourn: resolveEvent', err); } res = res || { lines: [], changes: {} };
      this.keepHero(); const after = this.applyChanges(res.changes || {}); this.refreshHero(); const h = this.world && this.world.hero; if (h && run.hp !== null) { h.hp = Math.max(1, Math.min(h.maxHp, run.hp)); h.tonics = Math.min(h.stats.maxTonics, run.tonics ?? h.tonics); }
      this.persist(); this.track({ type: 'event', id: ev.id, choice: i, changes: res.changes });
      const back = () => { this.closeScreen(); this.go('play'); if (after.boon) this.eventBoon(after.boon, () => {}); };
      const lines = [...(res.lines || []), ...(after.lines || [])];
      if (this.screen && this.screen.showResult) this.screen.showResult(lines, back, res.changes || {}); else back();
    } }));
    return true;
  }

  // ---- the end of a run: the summary, then the title (the run is gone; meta keeps what it earned)
  finishRun(outcome, then = null) {
    if (this.run && this.run.coop) { this.coopEnd(outcome); return; }
    const run = this.run; if (!run) { if (then) then(); else this.go('title'); return; }
    this.keepHero();
    if (String(outcome).startsWith('ending:')) { const n = currentNode(run); if (n && !run.cleared.includes(n.id)) completeNode(run, { boss: this.areaBoss || n.boss, echo: this.areaBoss || n.boss }); } // the last area counts
    let summary; try { summary = endRun(this.meta, run, outcome); } catch (err) { console.error('bellmourn: endRun', err); summary = { lines: ['THE RUN IS OVER.'], outcome }; }
    // the Hollow Warden: he climbs a rank when his was the last blow; he learns the warden's habits from every run
    try { if (!run.coop && !run.rush) { if (outcome === 'death' && this.lastHurtByRival && run.flags.rivalMet) { const R = rivalWon(this.meta); (summary.lines = summary.lines || []).unshift('THE HOLLOW WARDEN RISES TO RANK ' + (R.rank + 1)); } rivalLearn(this.meta, { dashes: run.stats.dashes | 0, parries: run.stats.perfects | 0 }); } } catch (err) { console.error('bellmourn: rival', err); }
    this.lastHurtByRival = false;
    // The Tolling: the run's score against the day's best (an abandoned run does not count)
    if (run.daily && outcome !== 'quit') { try { const sc = dailyScore(summary, run); const R = recordDaily(this.meta, run.daily, sc); summary.title = 'THE TOLLING'; summary.daily = { score: sc, ...R, key: run.daily };
      (summary.lines = summary.lines || []).unshift('SCORE ' + sc + (R.isBest ? (R.firstToday ? '' : '  A NEW BEST TODAY') : '  BEST TODAY ' + R.best) + '  ' + R.streak + ' DAY' + (R.streak > 1 ? 'S' : '') + ' IN A ROW'); } catch (err) { console.error('bellmourn: daily', err); } } // PROPOSAL
    if (run.rush && outcome !== 'quit') { const nb = (run.stats.bosses || []).length; const R = this.meta.rush = this.meta.rush || { best: 0, time: 0 }; const isBest = nb > (R.best | 0) || (nb === R.best && nb > 0 && (run.time || 0) < (R.time || 1e9)); if (isBest) { R.best = nb; R.time = Math.round(run.time || 0); }
      const mm = (s) => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0'); summary.title = 'BOSS RUSH'; (summary.lines = summary.lines || []).unshift(nb + ' BOSS' + (nb === 1 ? '' : 'ES') + ' IN ' + mm(run.time || 0) + (isBest ? '  A NEW BEST' : '  BEST ' + R.best)); } // PROPOSAL
    if (run.expedition && outcome !== 'quit') { const X = expeditionOf(run.expedition); summary.title = X.name; (summary.lines = summary.lines || []).unshift(outcome === 'victory' ? X.won : X.lost + (AREA_NAMES[(run.stats.areas || []).slice(-1)[0]] || X.name)); } // PROPOSAL
    this.meta.lastHero = run.hero; this.persistMeta(); this.clearRun();
    this.autoRunsDone = (this.autoRunsDone | 0) + 1; this.lastSummary = summary;
    if (outcome === 'quit' && then) { then(); return; }
    this.r.post.desat = 0; this.r.post.dawn = 0;
    try { Platform.ads.runFinished(outcome); } catch (e) { /* */ }
    // the optional double: the whole run's mastery experience again, for a rewarded ad (once, on this summary)
    const runXp = (summary.masteryXp | 0) + (run.xpGiven | 0); const hero = run.hero; let doubled = false;
    const adDouble = () => !doubled && runXp > 0 && !this.auto && rewardedOffer('masteryDouble', 0) && Platform.ads.offerable(); // asked each frame
    if (adDouble()) Platform.ads.preload('rewarded');
    // the notification offer, in context: on a Tolling run's summary (the player now knows a new one comes each day)
    const N = Platform.notify; const remind = !!(run.daily && outcome !== 'quit' && N && N.canOffer(this.meta)); if (remind) { N.offered(this.meta); this.persistMeta(); }
    this.openScreen('SummaryScreen', { summary, meta: this.meta, adDouble, runXp, remind }, {
      remind: async (yes) => { if (!yes) { N.decline(this.meta); this.persistMeta(); return 'no'; } const r = await N.accept(this.meta); this.persistMeta(); this.planReminders(); return r; },
      done: async () => { this.closeScreen(); this.go('loading'); this.r.post.fade = 1; try { await Platform.ads.maybeInterstitial(); } catch (e) { /* */ } this.toTitle(); },
      adDouble: async () => {
        if (doubled) return 0; const r = await Platform.ads.showRewarded('masteryDouble'); if (!r.ok) { this.ui.toast(r.reason === 'not-ready' ? 'THE AD IS STILL ON ITS WAY' : 'NO AD COULD BE SHOWN', { color: COL.dim, life: 1.6 }); return 0; } // PROPOSAL
        doubled = true; const m = this.meta.mastery[hero] = this.meta.mastery[hero] || { xp: 0, level: 0, talents: [] }; m.xp = (m.xp | 0) + runXp; m.level = masteryLevel(m.xp); this.persistMeta(); return runXp;
      },
    });
  }
  async toTitle() { this.token++; this.timers = []; this.leaveHaven(); this.go('loading'); await this.loadLevel('gate', { fromStart: true }); this.titleScene(); this.go('title'); }

  // ---- challenges (D): game events and the run's end feed them; a newly done one says so
  track(ev) {
    const tc = opt('challenges', 'trackChallenges'); if (!tc || !this.run) return;
    const before = (this.meta.done || []).length;
    try { tc(this.meta, this.run, ev); } catch (err) { console.error('bellmourn: trackChallenges', err); return; }
    const done = this.meta.done || [];
    if (done.length > before) {
      const CH = (OPT.challenges && OPT.challenges.CHALLENGES) || [];
      for (const id of done.slice(before)) { const c = Array.isArray(CH) ? CH.find((x) => x.id === id) : CH[id]; this.ui.toast('CHALLENGE: ' + String((c && c.title) || id).toUpperCase(), { color: COL.gold, life: 3.5 }); } // small: several can land on a boss's fall, and that moment is the camera's // PROPOSAL
      this.sound.play('bigBell', { vol: 0.5 }); this.persistMeta();
    }
  }

  story(dt, inp) {
    this.sound.setMusic('title');
    if (this.stateT === dt) { this.storyIdx = 0; this.lineT = 0; }
    const adv = inp.confirm || inp.taps.length || inp.attackPressed;
    if (inp.back) this.storyIdx = this.storyLines.length;
    else if (adv) { if (this.lineT < 0.6) this.lineT = 0.6; else { this.storyIdx = (this.storyIdx || 0) + 1; this.lineT = 0; } }
    this.lineT = (this.lineT || 0) + dt;
    if ((this.storyIdx || 0) >= this.storyLines.length) { const f = this.storyNext; this.storyNext = null; if (typeof f === 'function') f(); else this.toTitle(); }
  }


  // ------------------------------------------------------------------ cutscenes
  // ------------------------------------------------------------------ cutscenes
  // A scene plays in full once (meta.story.seen); after that it is cut short at once (its flags, kept calls and
  // choices still happen). o.always: a scene written to be short (the road on later runs) plays every time.
  seen(id) { return !!(this.meta.story && this.meta.story.seen && this.meta.story.seen[id]); }
  markSeen(id) { const st = this.meta.story = this.meta.story || { seen: {} }; st.seen = st.seen || {}; st.seen[id] = true; this.persistMeta(); }
  // Play a scene by id; onEnd(result) runs when it is over (default: back to where the game was).
  playScene(id, ctx = {}, onEnd = null, o = {}) {
    const sc = SCENES[id]; const back = this.state === 'cutscene' ? (this.cutBack || 'play') : this.state;
    if (this.noScenes && !this.forceScene) { this.markSeen(id); if (onEnd) onEnd({}); return false; }
    if (!sc) { console.warn('bellmourn: no scene ' + id); if (onEnd) onEnd({}); return false; }
    const short = this.seen(id) && !o.always && !this.forceScene;
    if (this.world) this.world.idle();
    this.markSeen(id); this.cutBack = back; this.bark = null;
    this.killCam = null; if (this.cine) { this.cine.on = false; this.cine.y = 45; this.cine.p = 40; } if (this.r.setView) this.r.setView(); // a scene starts from the plain angle (its own angle() steps turn it)
    try {
      this.cut = new Cutscene(this, sc, ctx, { onEnd: (res) => { this.cut = null; this.persist(); if (onEnd) onEnd(res); else this.go(back === 'cutscene' ? 'play' : back); } });
    } catch (err) { console.error('bellmourn: scene ' + id + ' failed', err); this.cut = null; if (onEnd) onEnd({}); return false; }
    this.go('cutscene');
    if (short) { try { this.cut.skip(); } catch (e) { /* */ } }
    return true;
  }
  cutUpdate(dt, inp) {
    if (!this.cut) { this.go('play'); return; }
    try { this.cut.update(dt, inp); } catch (err) { console.error('bellmourn: scene error', err); const c = this.cut; if (c) { c.skipping = false; c.i = c.queue.length; c.active = []; c.finish(); } }
  }
  // The stage a scene moves to (an ending in the Belfry, the New Game+ offer at the Haven fire): the place
  // without its foes or its game (the scene hides what is there and brings its own actors).
  async stageAt(id, o = {}) {
    this.leaveHaven(); this.haven = null;
    if (id === 'haven') {
      this.token++; this.timers = []; if (this.level) this.r.scene.remove(this.level.group);
      this.view.clear(); this.fx.clear(); this.clearNotes();
      const L = this.havenSet || (this.havenSet = await buildHaven());
      this.r.scene.add(L.group); this.level = L; this.levelId = 'haven-stage';
      this.atmos.setLevel(L.def.ambience, L.lights); this.groundAt = L.roofAt; this.atmos.heroLight.intensity = 1.2;
      this.sound.setRain(0.55); this.r.post.dawn = 0;
      this.world = new World({ solids: L.solids, bounds: L.def.bounds, seed: 5 }); this.boss = null; this.encs = []; this.hints = []; this.tutorial = null; this.card = null; this.bossState = 'idle';
      this.camFocus.set(L.def.frame.x, L.def.frame.y, L.def.frame.z); this.r.focus.copy(this.camFocus);
      return;
    }
    const lid = LEVELS[id] ? id : (o.fallback && LEVELS[o.fallback] ? o.fallback : 'belfry');
    await this.loadLevel(lid, { fromStart: true }); this.boss = null; this.tutorial = null; this.card = null;
  }
  // for tests and ?scene=<id>: set the stage a scene expects, then play it
  async debugScene(id, opts = {}) {
    const st = STAGE[id] || {}; this.forceScene = true; this.cutAuto = !!opts.auto; this.cutSpeed = opts.speed || 1; this.noAutoScenes = true;
    if (opts.party !== false) for (const h of WARDENS) if (HEROES[h] && h !== this.run.hero && !this.meta.friends.includes(h)) this.meta.friends.push(h);
    this.syncSave();
    if (this.state === 'cutscene' && this.cut) { const c = this.cut; this.cut = null; c.onEnd = null; c.finish(); }
    if (st.haven) {
      await this.enterShrine({ id: 'scene', kind: 'shrine', act: id === 'act3.open' ? 3 : 2 }, { noScene: true, resume: true });
    } else {
      const lid = LEVELS[st.level] ? st.level : (LEVELS[st.fallback] ? st.fallback : 'gate');
      await this.enterArea({ id: 'scene', kind: 'area', area: lid, tier: AREA_TIER[lid] || 0 }, { road: true }); this.card = null; this.tutorial = null;
      const def = this.level.def; const h = this.world.hero;
      if (st.at === 'exit' && def.exit) { const z = def.exit.zone; h.x = (z[0] + z[2]) / 2; h.z = z[3] + 0.6; h.face = Math.PI; }
      if (st.boss && def.boss) {
        const B = def.boss; h.x = (B.zone[0] + B.zone[2]) / 2; h.z = B.zone[3] - 2; h.face = Math.atan2(B.x - h.x, B.z - h.z);
        this.world.ents = this.world.ents.filter((e) => e === h);
        if (st.boss !== 'none' && knownBoss(B.type)) {
          const b = this.boss = this.world.spawnBoss(B.type, B.x, B.z, { face: B.face ?? 0 }); b.face = Math.atan2(h.x - b.x, h.z - b.z);
          if (st.boss === 'dead') { b.dead = true; b.hp = 0; b.anim = 'die'; b.animT = 3; this.bossState = 'done'; } else this.bossState = 'intro';
        }
        this.world.drain();
      }
      this.camFocus.set(h.x, 0, h.z);
    }
    this.noAutoScenes = false;
    this.playScene(id, {}, () => { this.go(this.inHaven && this.haven ? 'haven' : 'play'); });
  }

  // ------------------------------------------------------------------ the Haven
  // ------------------------------------------------------------------ the shrine (a small Haven)
  // A SHRINE node: the warden walks out of the rain to the bell's forge-flame, alone, and kneels; the
  // ShrineScreen sits beside them: one free choice, REST or let an element GROW, then leave. An act's first node
  // is a shrine too, where the act's opening scene plays the first time.
  async enterShrine(n, opts = {}) {
    this.closeScreen(); this.node = n;
    this.go('loading'); this.r.post.fade = 1; this.loading = true; this.token++; this.timers = [];
    if (this.level) this.r.scene.remove(this.level.group);
    this.view.clear(); this.fx.clear(); this.clearNotes();
    const L = this.havenSet || (this.havenSet = await buildHaven());
    this.r.scene.add(L.group); this.level = L; this.levelId = 'haven';
    this.atmos.setLevel(L.def.ambience, L.lights); this.groundAt = L.roofAt; this.atmos.heroLight.intensity = 1.2;
    this.sound.setRain(0.6); this.r.post.dawn = 0;
    const act = n.act || (this.run && this.run.act) || 1;
    const open = onSeven(this.run) ? 'seven.' + ((this.run.doors || [])[act - 2] || 'none') : 'act' + act + '.open'; const sid = opts.noScene ? null : (n.start && act >= 2 && SCENES[open] && !this.seen(open) ? open : (SCENES['haven.ash'] && !this.seen('haven.ash') && !(this.run && (this.run.rush || this.run.coop)) ? 'haven.ash' : null)); // Sister Ash at the first Haven
    const w = this.world = new World({ solids: L.solids, bounds: L.def.bounds, seed: 5, abilityMode: this.settings.abilityMode }); w.abilityMode = this.settings.abilityMode;
    this.encs = []; this.boss = null; this.bossState = 'idle'; this.hints = []; this.qhints = []; this.tutorial = null; this.prompt = null; this.leaving = false; this.card = null; this.flares = [];
    this.inHaven = true; this.shrineAuto = 0;
    this.haven = new Haven(this, L, { resume: !!opts.resume || !!sid, act, onLeave: () => this.nodeDone() });
    this.camFocus.set(w.hero.x, 0, w.hero.z); this.r.focus.copy(this.camFocus);
    this.loading = false; this.go('haven'); this.fadeIn = 0;
    this.track({ type: 'shrine' });
    const hp0 = this.run ? this.run.hp : null; // the scene's save must not change the run's health (as before the scene)
    if (sid) this.playScene(sid, {}, () => {
      if (this.run && hp0 != null) this.run.hp = hp0;
      const h = this.world.hero, D = L.def; if (h && this.haven) { h.x = D.kneel.x; h.z = D.kneel.z; h.face = Math.atan2(D.fire.x - h.x, D.fire.z - h.z); this.haven.pose(h, 'rest'); }
      if (this.haven && this.haven.panel && !this.screenH) { try { this.haven.panel.close && this.haven.panel.close(); } catch (e) { /* already gone */ } this.haven.panel = null; } // the scene closed the shrine's screen: open it again
      this.go('haven'); this.fadeIn = 1;
    });
  }
  // The resting place: one choice, and it is free. REST heals and fills a tonic; GROW gives every boon of one element a
  // level. The choice is kept with the run (run.rested), so closing the app does not give it twice. A handler returns
  // false when it refuses (the screen shakes the row), else a short line of what happened.
  restKey() { return (this.node && this.node.id) || (this.run && this.run.at) || 'fire'; }
  shrineData() {
    const run = this.run, meta = this.meta; const B = OPT.boons || {}; const max = run.maxHp || 100, hp = run.hp ?? max;
    return { run, meta, heal: Math.min(max - hp, Math.round(max * shrineHeal(meta, run))), tonic: (run.tonics ?? 0) < this.maxTonics(), grow: B.growable ? B.growable(run).map((g) => ({ ...g, list: B.growPlan(run, g.res) })) : [], done: run.rested && run.rested === this.restKey() ? run.restKind || 'rest' : null, veil: 0.42, inScene: true };
  }
  shrineHandlers() {
    const run = this.run, meta = this.meta; const no = (m) => { this.sound.play('ui'); if (m) this.ui.toast(m, { color: COL.dim, life: 1.4 }); return false; };
    const spent = () => !!run.rested && run.rested === this.restKey(); const take = (kind) => { run.rested = this.restKey(); run.restKind = kind; };
    return {
      rest: () => { if (spent()) return no('ONE CHOICE AT EACH FIRE'); take('rest'); const got = this.healTo(shrineHeal(meta, run)); const t = (run.tonics ?? 0) < this.maxTonics(); if (t) run.tonics = (run.tonics ?? 0) + 1; if (this.haven) this.haven.react('rest', true); this.syncSave(); this.persist(); return [got > 0 ? '+' + got + ' HEALTH' : '', t ? '+1 TONIC' : ''].filter(Boolean).join('  ') || 'RESTED'; }, // PROPOSAL
      grow: (res) => { if (spent()) return no('ONE CHOICE AT EACH FIRE'); const gr = opt('boons', 'growRes'); if (!gr || !gr(run, res)) return no('IT IS FULLY GROWN'); take('grow'); if (this.haven) this.haven.react('grow', true, res); this.refreshHero(); this.persist(); this.track({ type: 'grow', res }); return elName(res) + ' GROWS'; }, // PROPOSAL
      leave: () => { if (this.haven) this.haven.onward(); },
    };
  }
  // toasts and floating numbers age only while the HUD is drawn: drop them when the place changes, or a
  // district's last words (a boss's rewards) would turn up in the next one
  clearNotes() { const ui = this.ui; ui.toasts = []; if (ui.floats) ui.floats = []; ui.gain = null; }
  leaveHaven() { if (!this.inHaven) return; this.inHaven = false; this.haven = null; this.groundAt = null; this.atmos.heroLight.intensity = 5; this.atmos.heroLight.color.setHex(0xb8c8ec); }

  controls(dt, inp) { if (this.stateT > 0.2 && (inp.back || inp.confirm || inp.taps.length)) { this.sound.play('ui'); this.go(this.back || 'title'); } }
  applyQuality() { const q = QUALITY[this.settings.quality || 0] || QUALITY[0]; setTargetHeight(q.h); setDetail(this.settings.coarse ? 1 : q.detail); this.r.shadowEvery = q.shadow || 1; if (this.atmos) this.atmos.moon.castShadow = q.shadow > 0; this.r.resize(); }
  settingsMenu(dt, inp) {
    const s = this.settings;
    this.setItems = [{ label: 'SOUND', value: s.sound ? 'ON' : 'OFF' }, { label: 'MUSIC', value: String(Math.round(s.music * 10)) }, { label: 'SCREEN SHAKE', value: s.shake ? 'ON' : 'OFF' }, { label: 'PIXELS', value: QUALITY[s.quality || 0].label },
      { label: 'BUTTONS', value: BUTTON_LABEL[s.touchScale] || 'MEDIUM' }, { label: 'ABILITIES', value: (ABILITY_MODES.find((m) => m.id === s.abilityMode) || ABILITY_MODES[0]).label },
      { label: 'NUMBERS', value: s.numbers !== false ? 'ON' : 'OFF' }, { label: 'HAPTICS', value: s.haptics !== false ? 'ON' : 'OFF' },
      { label: 'REDUCE FLASHING', id: 'calm', value: s.calm ? 'ON' : 'OFF' }, // PROPOSAL
      { label: 'TUTORIAL', id: 'teach', value: this.seen('crow') ? 'DONE' : 'NEXT RUN' }, // PROPOSAL: play it again
      // notifications (Android): the master switch, then one switch per kind this game can send (reminders.js CATEGORIES)
      ...(Platform.notify && Platform.notify.on ? [{ label: 'NOTIFICATIONS', id: 'nmaster', value: Platform.notify.master ? 'ON' : 'OFF' },
        Platform.notify.master && REMIND_CATS.play.length ? { label: 'PLAY REMINDERS', id: 'nplay', value: Platform.notify.setting('play') ? 'ON' : 'OFF' } : null,
        Platform.notify.master && REMIND_CATS.progress.length ? { label: 'PROGRESS AND REWARDS', id: 'nprogress', value: Platform.notify.setting('progress') ? 'ON' : 'OFF' } : null] : []), // PROPOSAL
      // the store and privacy (Android): restore what was bought; the consent choices, where the law asks for them
      Platform.native ? { label: 'RESTORE PURCHASES', id: 'restore', value: this.restoring ? '...' : '' } : null, Platform.privacyRequired() ? { label: 'PRIVACY OPTIONS', id: 'privacy', value: '' } : null,
      PRIVACY_URL ? { label: 'PRIVACY POLICY', id: 'policy', value: '' } : null, { label: 'BACK' }].filter(Boolean); // PROPOSAL
    const extra = this.setItems.filter((it) => it.id);
    const n = this.setItems.length; let pick = -1, side = inp.left ? -1 : (inp.right ? 1 : 0);
    if (inp.up) { this.sel = (this.sel + n - 1) % n; this.sound.play('ui'); }
    if (inp.down) { this.sel = (this.sel + 1) % n; this.sound.play('ui'); }
    if (inp.confirm) pick = this.sel;
    for (const tp of inp.taps) for (const r of this.menuRects || []) if (hit(r, tp)) { this.sel = r.i; pick = r.i; side = r.i < n - 1 && tp.x < r.x + r.w * 0.35 ? -1 : 1; }
    if (pick < 0 && side && this.sel < n - 1) pick = this.sel;
    if (pick < 0) { if (inp.back) this.go(this.back || 'title'); return; }
    const d = side || 1; this.sound.play(pick === n - 1 ? 'ui' : 'uiOk');
    const it = this.setItems[pick];
    if (it && it.id === 'restore') { if (!this.restoring) { this.restoring = true; Platform.store.restore().then((r) => { this.restoring = false; this.ui.toast(r.ok ? (r.owned.length ? 'PURCHASES RESTORED' : 'NOTHING TO RESTORE ON THIS ACCOUNT') : 'THE STORE DID NOT ANSWER. TRY AGAIN LATER', { color: r.ok ? COL.gold : COL.dim, life: 2.4 }); }); } return; } // PROPOSAL
    if (it && ['nmaster', 'nplay', 'nprogress'].includes(it.id)) { Platform.notify.toggle(it.id.slice(1)).then((r) => { if (r === 'blocked') this.ui.toast('NOTIFICATIONS ARE OFF FOR BELLMOURN IN ANDROID. THEY CAN BE TURNED ON THERE', { color: COL.dim, life: 3 }); this.planReminders(); }); return; } // PROPOSAL
    if (it && it.id === 'privacy') { Platform.showPrivacyOptions(); return; }
    if (it && it.id === 'policy') { Platform.openUrl(PRIVACY_URL); return; }
    if (it && it.id === 'teach') { if (this.seen('crow')) { delete this.meta.story.seen.crow; this.persistMeta(); } else if (this.meta.story.seen.tutorial) this.markSeen('crow'); return; }
    if (it && it.id === 'calm') { s.calm = !s.calm; CALM.on = s.calm; this.saveSettings(); return; }
    if (extra.includes(it)) return;
    if (pick === 0) { s.sound = !s.sound; this.sound.setEnabled(s.sound); }
    if (pick === 1) { const was = s.music; s.music = side ? Math.max(0, Math.min(1, was + d * 0.1)) : (was >= 0.95 ? 0 : was + 0.1); s.music = Math.round(s.music * 10) / 10; this.sound.setMusicVol(s.music); }
    if (pick === 2) s.shake = !s.shake;
    if (pick === 3) { s.quality = ((s.quality || 0) + d + QUALITY.length) % QUALITY.length; s.coarse = false; this.applyQuality(); }
    // touch button size: small / medium / large (the stick grows with them)
    if (pick === 4) { const i = Math.max(0, BUTTONS.indexOf(s.touchScale)); s.touchScale = BUTTONS[(i + d + BUTTONS.length) % BUTTONS.length]; this.ui.touchScale = s.touchScale; }
    // abilities: fired by the attack when ready (default), or cast on their own during a fight
    if (pick === 6) s.numbers = s.numbers === false;
    if (pick === 7) { s.haptics = s.haptics === false; if (s.haptics) this.buzz('heavy'); }
    if (pick === 5) { const i = Math.max(0, ABILITY_MODES.findIndex((m) => m.id === s.abilityMode)); s.abilityMode = ABILITY_MODES[(i + 1) % ABILITY_MODES.length].id; if (this.world) this.world.abilityMode = s.abilityMode; }
    if (pick < n - 1) this.saveSettings();
    if (pick === n - 1 || inp.back) this.go(this.back || 'title');
  }
  credits(dt, inp) {
    // after an ending the credits roll (a tap after a moment moves on), then the run's summary
    if (this.back === 'ending') { if (this.stateT > 16 || (this.stateT > 1.2 && (inp.back || inp.confirm || inp.taps.length))) { this.back = null; this.finishRun('ending:' + (this.endingKind || 'dawn')); } return; }
    if (this.stateT > 0.5 && (inp.back || inp.confirm || inp.taps.length)) this.go('title');
  }

  pauseMenu(dt, inp) {
    // PROPOSAL: ABANDON RUN ends the run here (it counts as a run: its summary, its shards)
    this.pauseItems = this.coop ? [{ label: 'RESUME', id: 'resume' }, { label: 'SETTINGS', id: 'settings' }, { label: 'LEAVE CO-OP', id: 'leaveCoop' }] : [{ label: 'RESUME', id: 'resume' }, { label: 'CONTROLS', id: 'controls' }, { label: 'SETTINGS', id: 'settings' }, this.run && !this.duelOn ? { label: 'ABANDON RUN', id: 'abandon' } : null, this.duelOn && this.tutorial && !this.tutorial.done ? { label: 'SKIP TUTORIAL', id: 'skipduel' } : null, { label: 'QUIT TO TITLE', id: 'quit' }].filter(Boolean);
    const p = this.menuInput(inp, this.pauseItems); const id = p >= 0 ? this.pauseItems[p].id : null;
    if (inp.pausePressed || inp.back || id === 'resume') { this.go(this.inHaven ? 'haven' : (this.coop && !this.coop.isHost ? 'coopc' : 'play')); return; }
    if (id === 'leaveCoop') { this.coopLeave(); return; }
    if (id === 'controls') { this.back = 'pause'; this.go('controls'); }
    if (id === 'settings') { this.back = 'pause'; this.go('settings'); }
    if (id === 'skipduel') { this.go('play'); this.tutorial.skip(); return; }
    if (id === 'abandon') { this.token++; this.timers = []; this.finishRun('quit'); }
    if (id === 'quit') { this.persist(); this.toTitle(); } // the run is saved: CONTINUE RUN picks it up at this node
  }

  // Death ends the run: a moment of silence, then the summary.
  dead(dt, inp) {
    if (this.adBusy) return; // an ad is up (the revive): the world waits
    this.world.update(dt * 0.35, NO_INPUT); this.handleEvents(this.world.drain());
    this.r.post.desat = Math.min(0.85, this.stateT * 0.5);
    if (this.stateT > 1.0 && !this.deathSlow) { this.deathSlow = true; this.sound.setMusic('none'); }
    // the optional revive (a rewarded ad): offered once a run; the run waits for the choice instead of ending by itself
    this.reviveItems = this.reviveOffered() ? [{ label: Platform.ads.ready('rewarded') ? 'RISE AGAIN  (WATCH AN AD)' : 'RISE AGAIN  (AD LOADING...)', id: 'revive' }, { label: 'END THE RUN', id: 'end' }] : null; // PROPOSAL
    if (this.reviveItems) {
      if (this.stateT < 1.6) return; if (!this.reviveShown) { this.reviveShown = true; this.sel = 0; Platform.ads.preload('rewarded'); }
      const p = this.menuInput(inp, this.reviveItems); if (p < 0) return;
      if (this.reviveItems[p].id === 'revive') { this.adRevive(); return; }
      this.deathSlow = false; this.reviveShown = false; this.r.post.desat = 0; this.finishRun('death'); return;
    }
    if (this.stateT > 3.6 || (this.stateT > 1.6 && (inp.confirm || inp.taps.length))) {
      this.deathSlow = false; this.r.post.desat = 0;
      if (this.duelOn) { const h = this.world.hero; h.dead = false; h.hp = h.maxHp; h.state = 'idle'; h.anim = 'idle'; this.go('play'); return; } // the tutorial duel cannot be lost
      this.finishRun('death');
    }
  }
  // the revive ad: once a run, when an ad can be had at all (not in the tutorial duel, not in a browser)
  reviveOffered() { const run = this.run; return !!(run && !run.coop && !this.duelOn && !this.auto && rewardedOffer('revive', run.adRevives | 0) && Platform.ads && Platform.ads.offerable()); }
  async adRevive() {
    if (!Platform.ads.ready('rewarded')) { Platform.ads.preload('rewarded'); this.ui.toast('THE AD IS STILL ON ITS WAY. A MOMENT...', { color: COL.dim, life: 1.6 }); return; } // PROPOSAL
    this.adBusy = true; const r = await Platform.ads.showRewarded('revive'); this.adBusy = false;
    if (!r.ok || this.state !== 'dead' || !this.run) { if (!r.ok) this.ui.toast(r.reason === 'closed-early' ? 'THE BELL STAYS SILENT' : 'NO AD COULD BE SHOWN', { color: COL.dim, life: 1.8 }); return; } // PROPOSAL
    // the reward: rise where you fell, at half health, with a moment's grace and the foes thrown back
    const run = this.run; run.adRevives = (run.adRevives | 0) + 1; this.persist();
    const h = this.world.hero; h.dead = false; h.deadT = 0; h.hp = Math.max(1, Math.round(h.maxHp * ADS.rewarded.revive.hpFrac)); h.state = 'idle'; h.anim = 'idle'; h.iframes = 2.5;
    for (const f of this.world.ents) if (f.team === 'foe' && !f.dead) { const dx = f.x - h.x, dz = f.z - h.z, d = Math.hypot(dx, dz) || 1; if (d < 5) { f.vx = (f.vx || 0) + dx / d * 9; f.vz = (f.vz || 0) + dz / d * 9; } }
    this.deathSlow = false; this.reviveShown = false; this.r.post.desat = 0; this.sound.play('bigBell'); this.fx.shockRing(h.x, h.z, 5, [3, 2.6, 1.6], 0.7); this.fx.embers(h.x, 1, h.z, 50, [3, 2.6, 1.6]);
    this.ui.toast('THE BELL GIVES YOU BACK', { color: COL.gold, big: true, life: 2.5 }); this.sound.setMusic(this.boss && !this.boss.dead ? 'boss' : 'combat'); this.go('play'); // PROPOSAL
  }

  // ------------------------------------------------------------------ play
  // ------------------------------------------------------------------ play
  play(dt, inp) {
    const w = this.world; const hero = w.hero; const def = this.level.def;
    if (inp.pausePressed) { this.go('pause'); return; }
    if (!hero) return; // a staged set with no warden in it (a debug scene that has ended): nothing to play
    if (this.debug && this.debug.god && w.hero) { w.hero.hp = w.hero.maxHp; }
    if (this.tutorial && (inp.confirm || inp.taps.length) && this.tutorial.tap) this.tutorial.tap();
    const ts = (this.timeScale || 1) * (this.tutorial && this.tutorial.timeK ? this.tutorial.timeK() : 1);
    if (this.coop && this.coop.isHost) for (const P of this.coop.peers.values()) if (P.ent) P.ent.netInp = this.coop.takeInput(P); // co-op: each guest's own hands
    w.update(dt * ts, this.tutorial && this.tutorial.filter ? this.tutorial.filter(inp) : inp);
    const evs = w.drain();
    if (this.coop) this.coop.queueEvents(evs);
    this.handleEvents(evs);
    if (this.tutorial) this.tutorial.update(dt, evs, inp);
    this.allyStep(dt);
    if (this.state !== 'play') return;
    // the old lamps: a small heal, once each, when walked up to out of a fight
    this.lampsAuto(hero);
    this.prompt = null; let nearChest = null;
    for (const c of this.level.chests) if (!c.h.open && Math.hypot(hero.x - c.x, hero.z - c.z) < 1.7) nearChest = c;
    if (nearChest) this.prompt = 'OPEN';
    if (inp.interactPressed && nearChest) this.openChest(nearChest);
    if (!this.card && !this.tutorial) for (const h of this.hints) if (!h.shown && inZone(hero, h.zone)) { h.shown = true; this.ui.toast(inp.touch && h.touch ? h.touch : h.text, { life: h.life || 4, color: COL.ice }); }
    // a touch (C): a quest hint, a chained survivor, a cursed lamp; quests.onHint applies it (and may open an event)
    for (const t of this.touches || []) if (!t.used && Math.hypot(hero.x - t.x, hero.z - t.z) < (t.r || 1.1) + 0.4) {
      t.used = true; this.nodeProg().touched.push(t.id); this.sound.play('toll', { vol: 0.5 }); this.fx.embers(t.x, 1, t.z, 24, [2.4, 2.2, 3]);
      const oh = opt('quests', 'onHint'); let res = null;
      if (oh) { try { res = oh(this, t.id); } catch (err) { console.error('bellmourn: onHint', err); } }
      else { this.meta.hints[t.id] = true; this.ui.toast(t.text || 'A HINT', { color: COL.ice, life: 4 }); }
      const m = this.level.marks && this.level.marks['touch:' + t.id]; if (m && m.hide) { try { m.hide(); } catch (e) { /* */ } }
      this.persist(); this.track({ type: t.id.startsWith('ev:') ? 'touch' : 'hint', id: t.id, kind: t.kind, res });
    }
    for (const e of this.encs) this.runEncounter(e, dt);
    this.minisStep();
    const B = def.boss;
    if (B && this.bossState === 'idle' && inZone(hero, B.zone)) this.startBoss();
    // the exit opens after the boss; the Old Road's gate opens when the duel is over
    const exitOpen = def.exit && (!def.exit.requires || !def.boss || this.bossState === 'done') && (!this.tutorial || this.tutorial.done) && !this.pendingScene && !(this.encs || []).some((e) => e.state === 'active');
    if (exitOpen && inZone(hero, def.exit.zone) && !this.leaving) this.finishArea();
    this.sound.setMusic(this.tutorial ? this.tutorial.music : this.boss && !this.boss.dead ? 'boss' : (w.combat ? 'combat' : 'explore'));
    { let near = 0; for (const f of w.foes()) if (!f.dead && Math.hypot(f.x - hero.x, f.z - hero.z) < 9) near++; const hk = hero.maxHp ? hero.hp / hero.maxHp : 1; if (this.sound.setIntensity) this.sound.setIntensity(near / 7, hk < 0.35 ? (0.35 - hk) / 0.35 + 0.2 : 0); }
    if (hero.state === 'run' && (this.stepT = (this.stepT || 0) - dt) <= 0) { this.stepT = 0.27; this.sound.play('step'); if (Math.random() < 0.5) this.fx.splash(hero.x, hero.z, 3); }
  }


  // The old checkpoint lamps are small one-time heals in a run: walk within reach (LAMP_REACH) while the area is
  // clear (no foe hunting you within LAMP_CLEAR, no locked fight or boss under way) and it flares up and heals
  // a little, once. Nothing is kept: death ends the run.
  lampClear(hero) {
    if ((this.encs || []).some((e) => e.state === 'active')) return false;
    if (this.bossState === 'intro' || this.bossState === 'fight') return false;
    return !this.world.foes().some((f) => f.ai.aggro && !f.dead && Math.hypot(f.x - hero.x, f.z - hero.z) < LAMP_CLEAR);
  }
  lampsAuto(hero) {
    if (!hero || hero.dead || this.tutorial) return;
    let clear = null;
    for (const l of this.level.lamps) {
      if (l.h.lit) continue;
      if (Math.hypot(hero.x - l.x, hero.z - l.z) > LAMP_REACH) continue;
      if (clear === null) clear = this.lampClear(hero);
      if (clear) this.lightLamp(l);
    }
  }
  lightLamp(l) {
    const hero = this.world.hero; const prog = this.nodeProg();
    l.h.set(true); this.lampLight(l, true); if (!prog.lamps.includes(l.id)) prog.lamps.push(l.id);
    const amt = Math.round(hero.maxHp * (this.run ? lampHealFrac(this.run) : LAMP_HEAL)); const before = hero.hp; hero.hp = Math.min(hero.maxHp, hero.hp + amt); const got = Math.round(hero.hp - before);
    if (this.run) this.run.stats.healed += got; this.keepHero(); this.persist();
    this.ui.toast(got > 0 ? 'THE LAMP WARMS YOU  +' + got : 'LAMP LIT', { color: COL.gold, life: 1.8 }); // PROPOSAL
    if (got > 0) { if (this.ui.healGain) this.ui.healGain(got); this.track({ type: 'heal', amt: got, source: 'lamp' }); }
    this.sound.play('lamp'); this.sound.play('heal', { delay: 0.25 });
    this.fx.embers(l.x, 3.35, l.z, 36, [3, 1.8, 0.5]); this.fx.embers(hero.x, 0.6, hero.z, 14, [3, 2.2, 0.8]); this.flareLamp(l);
  }
  // the lamp's light in the light pool follows the lamp (the pool keeps its own copy of each light)
  lampSource(l) { const L = l.h.light; return this.atmos.sources.find((s) => s.x === L.x && s.y === L.y && s.z === L.z); }
  lampLight(l, on) { const s = this.lampSource(l); if (s) s.on = on; }
  flareLamp(l) { const s = this.lampSource(l); if (s) this.flares.push({ s, base: s.base ?? s.intensity, t: 0 }); }

  // a chest: embers, sometimes a tonic or a relic for this run
  openChest(c) {
    const run = this.run; c.h.open = true; const prog = this.nodeProg(); prog.chests.push(c.id); this.sound.play('uiOk'); this.fx.embers(c.x, 0.8, c.z, 30, [3, 2, 0.6]);
    const rng = rngOf(hashSeed(run ? run.seed : 1, run && run.at, c.id)); const lines = [];
    const amt = Math.round((c.amount || (25 + rng() * 25)) * (1 + 0.35 * ((this.level.def.tier || 0) / 3))); if (run) run.embers += amt; lines.push('+' + amt + ' EMBERS');
    if (c.kind === 'tonic' || rng() < 0.3) { const h = this.world.hero; if (h.tonics < h.stats.maxTonics) { h.tonics++; lines.push('A TONIC'); } }
    else if (rng() < 0.25 && run) { const pool = Object.keys(RELICS).filter((id) => !run.relics.includes(id)); if (pool.length) { const id = pool[Math.floor(rng() * pool.length)]; run.relics.push(id); lines.push('RELIC: ' + RELICS[id].name); this.refreshHero(); } }
    lines.forEach((l, i) => this.ui.toast(l, { color: COL.gold, life: 3 + i }));
    this.persist();
  }

  runEncounter(e, dt) {
    const w = this.world; const hero = w.hero;
    if (e.state === 'idle' && (inZone(hero, e.zone) || e.trial)) {
      e.state = 'active'; for (const g of e.gates || []) this.gate(g, false);
      if (e.msg) this.ui.toast(e.msg, { color: COL.red, big: !!e.trial });
      if (e.preSpawned) { for (const f of e.mine) { f.ai.aggro = true; f.ai.locked = true; } }
      else this.spawnWave(e, 0);
    }
    if (e.state !== 'active') return;
    if (e.mine.every((f) => f.dead)) {
      e.delay += dt; if (e.delay < 0.9) return; e.delay = 0;
      if (e.wave + 1 < e.waves.length) this.spawnWave(e, e.wave + 1);
      else {
        e.state = 'done'; if (!e.trial) { const prog = this.nodeProg(); if (!prog.encs.includes(e.id)) prog.encs.push(e.id); }
        for (const g of e.gates || []) this.gate(g, true); for (const g of e.opens || []) this.gate(g, true);
        this.ui.toast(e.done || 'THE WAY IS OPEN', { color: COL.gold });
        this.keepHero(); this.persist(); this.track({ type: 'fightClear', area: this.levelId, trial: !!e.trial });
        // a cleared fight: one boon of three (a trial gives its own, rarer, when it is won)
        if (e.trial) this.trialWon();
        else if (this.run && this.levelId !== 'prologue' && this.boonFight(e)) this.after(1.0, () => { if (this.state === 'play') this.offerBoon('fight', () => {}); else this.after(1.0, () => { if (this.state === 'play') this.offerBoon('fight', () => {}); }); });
      }
    }
  }
  // which cleared fights bring a boon: all of them in a short area; every other one (and always the last) in a long one,
  // so a build is a few choices that matter and not a card after every room
  boonFight(e) { const L = this.encs.filter((x) => !x.trial); return L.length < 5 || (L.length - 1 - L.indexOf(e)) % 2 === 0; }
  spawnWave(e, i) {
    e.wave = i; const tier = this.level.def.tier || 0; const W = e.waves[i];
    // the crowd (run.js crowdChance): a wave may bring one more of its own foes (two, deep in), beside one of them
    const list = W.foes.filter(knownOrWarn).slice();
    if (this.run && !e.trial && this.levelId !== 'prologue' && list.length) { const c = crowdChance(this.run, this.runDepth()); const n = Math.floor(c) + (Math.random() < c % 1 ? 1 : 0); for (let k = 0; k < n; k++) { const f = list[Math.floor(Math.random() * list.length)]; const a = Math.random() * Math.PI * 2; const x = f.x + Math.sin(a) * 1.4, z = f.z + Math.cos(a) * 1.4; list.push({ ...f, x: this.world._blocked(x, z, 0.6) ? f.x : x, z: this.world._blocked(x, z, 0.6) ? f.z : z, extra: true }); } }
    e.mine = list.map((f) => { const m = this.world.spawnFoe(f.t, f.x, f.z, { tier: f.tier ?? tier, aggro: true, elite: f.extra ? undefined : this.eliteFor(f, tier), element: this.elementFor(f) }); m.ai.locked = true; return m; });
  }

  startBoss() {
    const B = this.level.def.boss; const run = this.run;
    // the last fight: the Voice in the Bell speaks first, and the warden chooses (SILENCE ends the run here)
    if (this.finalBoss(B.type) && !(run && run.choice)) {
      this.bossState = 'intro';
      this.playScene('finale.choice', {}, (res) => {
        const c = res.final || this.save.choice || 'ring'; if (run) run.choice = c; this.save.choice = c; this.persist();
        if (c === 'silence') { this.playEnding('silence'); return; }
        this.bossState = 'idle'; this.go('play'); this.startBoss();
      });
      return;
    }
    if (!knownBoss(B.type)) { // a boss still being built: the arena stands empty and the way on opens
      console.warn('bellmourn: unknown boss type skipped: ' + B.type); this.bossState = 'done'; this.nodeProg().boss = true;
      for (const g of B.opens || []) this.gate(g, true); this.ui.toast('THE ARENA STANDS EMPTY', { color: COL.dim, life: 3 }); return;
    }
    this.bossState = 'intro'; this.card = null; // the area's name card never sits on the boss bar
    for (const g of B.gates || []) this.gate(g, false);
    // a boss fights to its row's strength against its district's own (bossOpts covers a boss from another district)
    const tier = this.level.def.tier ?? 0, own = B.baseTier ?? AREA_TIER[this.levelId] ?? tier; const hpK = (1 + tier * 0.32) / (1 + own * 0.32), dK = (1 + tier * 0.16) / (1 + own * 0.16);
    const bo = opt('bosses5', 'bossOpts'); let O = {}; if (bo) { try { O = bo(B.type, this.levelId) || {}; } catch (e) { O = {}; } }
    const BS = run ? bossScale(run) : { hp: 1, dmg: 1 }; const asc = !!B.ascended || !!(run && tollMods(runToll(run)).ascended && isActBoss(this.levelId));
    this.boss = this.world.spawnBoss(B.type, B.x, B.z, { ...O, face: B.face ?? 0, hpMul: (B.hpMul || 1) * (O.hpMul || 1) * Math.max(0.45, Math.min(1.6, hpK)) * BS.hp, dmgMul: (B.dmgMul || 1) * (O.dmgMul || 1) * Math.max(0.6, Math.min(1.3, dK)) * BS.dmg, ascended: asc, choice: run ? run.choice : null, trueForm: (B.type === 'wheel' || B.type === 'god') && run && run.choice === 'sing' });
    { const pm = paceMul(run, this.boss.maxHp, B.type === 'god' ? 'god' : isActBoss(this.levelId) ? 'act' : 'boss'); if (pm > 1) this.boss.hp = this.boss.maxHp = Math.round(this.boss.maxHp * pm); }
    if (B.rect) this.boss.rect = B.rect; // the floor a boss may write on (athoth.js)
    { const nm = AUTHORITIES[B.type] && bossName(this.meta, { type: B.type }); if (nm) this.boss.def = { ...this.boss.def, ...nm }; } // an Authority is known by its title until its name has been won
    this.boss.entry = (B.entries && B.entries[B.type]) || B.breakout || null; this.entCut = -1; this.entLook = null; // the level's own way in for this boss (props/sites.js; Gallows Gate: out of the gaol-house)
    if (typeof B4.ascendDef === 'function' && asc) { try { B4.ascendDef(this.boss); } catch (err) { console.error(err); } }
    this.bossTonics0 = run ? run.stats.tonics : 0; this.track({ type: 'bossStart', boss: B.type });
    const hold = () => { const b = this.boss; b.state = 'roar'; b.anim = 'idle'; b.t = -2; b.iframes = 99; };
    hold(); this.sound.setMusic('none'); this.entT = 0; this.entDoneT = 0; this.introNameT = 0;
    // a boss with words before its fight: after its entrance (or, with none, before the roar)
    const pre = BEFORE_BOSS[B.type]; this.preScene = pre && !this.seen(pre) ? pre : null;
    if (this.preScene && !this.entranceOf(this.boss)) { const sid = this.preScene; this.preScene = null; this.playScene(sid, {}, () => { hold(); this.go('bossIntro'); }); }
    else this.go('bossIntro');
  }

  // The boss's entrance (its def.entrance: crawling out, breaking through, slamming down...), then its
  // name and its line; the fight starts when the entrance is over. A tap jumps the entrance to its end.
  // Without an entrance: the old roar.
  bossIntro(dt, inp) {
    const b = this.boss; const hero = this.world.hero;
    hero.anim = 'idle'; hero.state = 'idle'; hero.vx = hero.vz = 0;
    const E = this.entranceOf(b);
    if (E) {
      const skip = this.stateT > 0.3 && (inp.confirm || inp.taps.length || inp.back || inp.attackPressed);
      if (!this.entDoneT) {
        this.entT = skip ? E.dur : Math.min(E.dur, (this.entT || 0) + dt);
        try { E.step(this.world, b, this.entT, this.fx); } catch (err) { console.error('bellmourn: entrance', err); this.entT = E.dur; }
        b.iframes = 99; b.animT += dt; this.handleEvents(this.world.drain());
        if (this.entT >= E.dur) { this.entDoneT = this.stateT; if (!E.ownRoar) this.sound.play('roar'); }
      }
      if (this.entDoneT && (this.stateT - this.entDoneT > 2.2 || (skip && this.stateT - this.entDoneT > 0.25))) {
        const fight = () => { b.state = 'idle'; b.anim = 'idle'; b.t = 0; b.iframes = 0; b.ai.cd = 1.2; this.bossState = 'fight'; this.entDoneT = 0; this.go('play'); this.sound.setMusic('boss'); };
        if (this.preScene) { const sid = this.preScene; this.preScene = null; this.entDoneT = 0; this.playScene(sid, {}, fight); } else fight();
      }
      return;
    }
    if (this.stateT > 1.0 && b.anim !== 'roar') { b.anim = 'roar'; b.animT = 0; this.sound.play('roar'); this.r.shake(0.5, 1.0); }
    b.animT += dt; hero.animT += dt;
    if (this.stateT > 4.4 || (this.stateT > 1.5 && (inp.confirm || inp.taps.length))) {
      b.state = 'idle'; b.anim = 'idle'; b.t = 0; b.iframes = 0; b.ai.cd = 1.2; this.bossState = 'fight';
      this.go('play'); this.sound.setMusic('boss');
    }
  }
  entranceOf(b) {
    if (!b) return null; if (b._entrance === undefined) { let E = b.def && b.def.entrance; if (!E && typeof B4.bossEntrance === 'function') { try { E = B4.bossEntrance(b.type, b); } catch (err) { E = null; } } b._entrance = E && typeof E.step === 'function' && E.dur > 0 ? E : null; }
    return b._entrance;
  }
  // how far the boss intro is: 0..1 for the name card (after an entrance, or the old roar)
  introK() { const E = this.entranceOf(this.boss); if (E && E.nameAt !== undefined && this.boss.entry) return this.entDoneT ? 1 : (this.entT >= E.nameAt ? 0.8 : 0); if (E) return this.entDoneT ? Math.min(1, (this.stateT - this.entDoneT) * 2.5 + 0.3) : Math.max(0, (this.entT / E.dur - 0.6) / 0.4) * 0.8; return this.stateT > 1.2 ? Math.min(1, (this.stateT - 1.2) * 2) : 0; }

  bossDown() {
    const B = this.level.def.boss; this.bossState = 'done'; this.nodeProg().boss = true;
    const w = this.world; const type = this.boss && this.boss.type; const run = this.run;
    if (this.boss && this.boss.struckAt !== undefined) notePace(run, this.boss.maxHp, w.t - this.boss.struckAt);
    for (const f of w.foes()) { if (f.ally || f.team !== 'foe') continue; if (f.mini) f.noPay = true; f.hp = 0; w._kill(f, w.hero, {}); }
    w.hazards.length = 0; w.projs = w.projs.filter((p) => p.team === 'hero');
    // the run's rewards: embers, the boss's Echo for this run, then a boon of three
    const lines = []; const k = priceK(run || { act: 1 }); const emb = Math.round(70 * k + (this.level.def.tier || 0) * 6);
    if (run) { run.embers += emb; lines.push('+' + emb + ' EMBERS'); if (ECHOES[type] && !run.echoes.includes(type)) { run.echoes.push(type); lines.push('ECHO: ' + ECHOES[type].name); } if (!run.stats.bosses.includes(type)) run.stats.bosses.push(type); }
    // the toll mends the warden: a boss down gives back 40% health and a tonic, so a close fight is not a death sentence in the next area
    if (run && w.hero && !w.hero.dead) { const h = w.hero; const before = h.hp; h.hp = Math.min(h.maxHp, h.hp + Math.round(h.maxHp * bossHealFrac(run, this.meta))); if (bossHealFrac(run, this.meta) > 0) h.tonics = Math.min(h.stats.maxTonics, (h.tonics || 0) + 1); const got = Math.round(h.hp - before); if (got > 0) { lines.push('THE TOLL MENDS YOU  +' + got); this.fx.tonicBurst && this.fx.tonicBurst(h.x, h.z, got); this.ui.healGain && this.ui.healGain(got); } }
    this.areaBoss = type; const firstFall = run && !run.rush && !run.coop && (onSeven(run) || AUTHORITIES[type]) ? bankFall(this.meta, type) : false; this.clue({ boss: type }); // an Authority once beaten stays beaten, whatever becomes of the run
    if (firstFall) this.authorityWon = type;
    const gift = run && onSeven(run) && AUTHORITIES[type] ? AUTHORITIES[type].gift : null; const giftNew = gift && !(run.gifts || []).includes(gift); if (giftNew) run.gifts = [...(run.gifts || []), gift]; // its boon family can answer from now on
    this.keepHero(); this.persist();
    this.track({ type: 'bossDown', boss: type, area: this.levelId, tonicsUsed: run ? run.stats.tonics - (this.bossTonics0 | 0) : 0, hp: w.hero ? w.hero.hp / w.hero.maxHp : 1 });
    // the boss's last words, then the scene this fall opens (a revelation, the bell, an ending)
    const BL = bossLines(type); if (BL && BL.fall) this.bark = { name: speaker(type).name || this.boss.def.name.toUpperCase(), color: speaker(type).color || COL.gold, text: BL.fall, t: 0, life: 3.6 };
    const after = AFTER_BOSS[type]; const sid = this.finalBoss(type) ? 'end' : (after && !this.seen(after) && !(after.startsWith('recruit.') && RECRUIT_OF[after] === (run && run.hero)) ? after : null); // the meetings play once a save (docs/lore/CAMPAIGN.md)
    this.pendingScene = 'boss';
    this.after(3.4, () => {
      if (this.state === 'dead') { this.pendingScene = null; return; }
      if (sid === 'end') { this.playEnding(run && run.choice === 'sing' ? 'song' : 'dawn'); return; }
      const over = () => { this.pendingScene = null; if (run && run.rush) { this.finishArea(); return; } this.afterBossScene(type); };
      const lastOne = run && onSeven(run) && this.node && this.node.kind === 'boss' && roadEnd(run, this.meta) === SEVEN; // the road ends here: another boon would be no use to anyone
      const next = () => (lastOne ? over() : this.offerBoon('boss', over, { minRarity: 'rare', res: giftNew ? gift : undefined }));
      if (sid && !(run && run.rush)) this.playScene(sid, {}, () => { this.go('play'); next(); }); else next();
    });
    this.sound.play('bigBell', { delay: 0.4 }); this.after(0.6, () => this.ui.bossFalls(this.boss.def.name));
    this.after(1.8, () => {
      for (const g of B.opens || []) this.gate(g, true);
      lines.forEach((l, i) => this.after(0.6 * (i + 1), () => this.ui.toast(l, { color: COL.text, life: 4 })));
      this.refreshHero();
    });
  }

  // ---- allies: when the Wheel enters its second stage, each befriended warden (meta.friends, at most three)
  // arrives with their entrance (D's allyEntrance) and fights beside the warden (B's world.spawnAlly)
  callAllies() {
    this.alliesCalled = true; const w = this.world; const h = w && w.hero; if (!h) return;
    const friends = ((this.meta && this.meta.friends) || []).filter((id) => id !== (this.run && this.run.hero) && HEROES[id]).slice(0, 3);
    if (!friends.length) return;
    if (typeof w.spawnAlly !== 'function') { console.warn('bellmourn: world.spawnAlly is not there yet: no allies'); return; }
    const ae = opt('allies', 'allyEntrance'); this.allyEnts = [];
    friends.forEach((id, i) => {
      const a = (i - (friends.length - 1) / 2) * 1.1 + Math.PI; const x = h.x + Math.sin(h.face + a) * 2.2, z = h.z + Math.cos(h.face + a) * 2.2;
      let ally = null; try { ally = w.spawnAlly(id, x, z, { tier: this.level.def.tier || 0, stats: this.heroStats(id) }); } catch (err) { console.error('bellmourn: spawnAlly ' + id, err); }
      if (!ally) return;
      let E = null; try { E = ae ? ae(id) : null; } catch (err) { E = null; }
      this.allyEnts.push({ e: ally, E: E && typeof E.step === 'function' ? E : null, t: 0, delay: 0 });
      const AL = OPT.allies && OPT.allies.ALLY_LINES; const line = (E && E.line) || (AL && AL[id]);
      this.after(i * 1.6, () => { this.ui.toast(HEROES[id].name + ' ANSWERS THE TOLL', { color: COL.gold, big: i === 0, life: 2.6 }); this.sound.play('bigBell', { vol: 0.6 }); if (line) this.bark = { name: HEROES[id].name, color: (SPEAKERS[id] || {}).color || COL.gold, text: line, t: 0, life: 3 }; }); // PROPOSAL
    });
    for (const id of friends) this.track({ type: 'ally', hero: id });
  }
  allyStep(dt) {
    for (const A of this.allyEnts || []) {
      if (!A.E || A.done) continue; if ((A.delay -= dt) > 0) { A.e.iframes = 9; continue; }
      A.t = Math.min(A.E.dur, A.t + dt); try { A.E.step(this.world, A.e, A.t, this.fx); } catch (err) { console.error('bellmourn: ally entrance', err); A.t = A.E.dur; }
      if (A.t >= A.E.dur) A.done = true;
    }
  }
  // what follows a boss's boon: an act's end (the bell after Saint Silence, the Wheel turning after the Archon:
  // the next act's map), else the walk to the area's exit
  afterBossScene(type) {
    const n = this.node, run7 = this.run;
    if (n && n.kind === 'boss') {
      const go = () => { this.r.post.dawn = 0; this.keepHero(); this.nodeDone({ boss: type, echo: type }); this.areaBoss = null; };
      if (type === 'silence' || n.area === 'belfry') { if (onSeven(run7)) { const cx = this.meta.codex = this.meta.codex || {}; cx.lore = cx.lore || {}; for (const pg of ROAD_PAGES) cx.lore[pg] = true; } this.playScene(onSeven(run7) ? 'seven.cross' : 'act1.end', {}, go); return; } // on the new road Orrin's fall always opens a door
      if (AUTHORITIES[type]) { go(); return; }
      // the end of a later act (Act III's Wheel when it is not the last fight, the Seraph, the First Founder)
      const end = 'act' + (n.act || (this.run && this.run.act) || 0) + '.end'; if (n.act > 1 && SCENES[end]) { this.playScene(end, {}, go); return; }
      go(); return;
    }
    this.go('play');
  }
  // an ending (dawn, silence, song), then the credits, then the run's summary
  playEnding(kind) {
    this.pendingScene = 'end'; if (this.run) this.run.choice = this.run.choice || kind;
    this.playScene('end.' + kind, {}, () => {
      this.pendingScene = null; this.endingKind = kind; this.back = 'ending'; this.r.post.fade = 1; this.go('credits');
    }, { always: true });
  }


  // ------------------------------------------------------------------ ending

  // ------------------------------------------------------------------ events -> effects
  handleEvents(evs) {
    const fx = this.fx, snd = this.sound, r = this.r; const hero = this.world.hero;
    for (const ev of evs) {
      switch (ev.type) {
        case 'swing': if (ev.e === hero) snd.play(ev.atk.heavy ? 'swingHeavy' : 'swing'); else snd.play('swing', { vol: 0.6 }); break;
        case 'shoot': snd.play(ev.kind === 'hfire' ? 'orb' : 'bolt', { vol: 0.5 }); break;
        case 'breach': { // the gaol's door (props/gaol.js): blows from inside, then the Gaoler comes through it
          const D = this.level && this.level.marks && this.level.marks[ev.mark]; if (!D) break;
          if (ev.hit) { D.hit(ev.hit); snd.play('boom', { vol: 0.5 + 0.2 * ev.hit }); snd.play('clang', { vol: 0.3 * ev.hit, delay: 0.03 }); }
          if (ev.burst && !D.broken) { D.burst(); if (!ev.quiet) { snd.play('boom'); snd.play('thunder', { vol: 0.8, big: true }); snd.play('hitHeavy', { delay: 0.05 }); r.post.flash = 0.45; this.flashT = 0.08; this.zoomPunch = 1.0; } }
          break;
        }
        case 'bossRoar': snd.play('roar'); break;
        case 'site': { // an arena's set piece in a boss's entrance (props/sites.js): do: its method; snd: [[name, vol, delay]]
          const D = this.level && this.level.marks && this.level.marks[ev.mark];
          if (D && ev.do && typeof D[ev.do] === 'function') { try { D[ev.do](ev.arg, fx); } catch (err) { console.error('bellmourn: site ' + ev.mark + '.' + ev.do, err); } }
          for (const sd of ev.snd || []) snd.play(sd[0], { vol: sd[1] ?? 1, delay: sd[2] || 0, big: sd[0] === 'thunder' });
          if (ev.flash) { r.post.flash = ev.flash; this.flashT = 0.08; } if (ev.shake && this.settings.shake !== false) r.shake(ev.shake, ev.shakeT || 0.4);
          break;
        }
        case 'trait': { // a warden's trait at work (sim_traits.js): its light, and its name the first times it fires
          const c = ev.col || [2.6, 2.6, 2.6];
          if (ev.r > 0) fx.shockRing(ev.x, ev.z, ev.r, c, 0.45); fx.emit(ev.x, 1.0, ev.z, { n: ev.r > 2 ? 26 : 12, speed: 2, life: 0.45, grav: -0.5, color: c, size: 1 });
          if (/From$/.test(ev.id)) { fx.mist(ev.x, 0.8, ev.z, 14, [0.2, 0.18, 0.22]); break; }
          const kind = TRAIT_ALIAS[ev.id] || ev.id; // a warden's own name for a shared trait looks and sounds the same
          if (['laststand', 'lasttoll', 'bellringer', 'aftershock', 'amen'].includes(kind)) { r.shake(kind === 'laststand' || kind === 'lasttoll' ? 0.7 : 0.35, 0.4); snd.play(kind === 'bellringer' || kind === 'lasttoll' ? 'bigBell' : 'boom', { vol: 0.6 }); }
          else if (ev.id === 'riposte' || ev.id === 'shadowstep' || ev.id === 'backstab') snd.play('perfect', { vol: 0.7 });
          const base = ev.id.replace(/(Ready|On|From)$/, ''); const T = this.run && talentsOf(this.run.hero).find((t) => t.id === base);
          const seen = this.traitSeen || (this.traitSeen = {}); seen[base] = (seen[base] || 0) + 1;
          if (T && seen[base] <= 3 && this.ui.floatText) { const p = r.project(new THREE.Vector3(ev.x, 2.4, ev.z)); this.ui.floatText(T.name, p.x, p.y, '#ffd070'); }
          break;
        }
        case 'hit': {
          const d = ev.dst; const y = 1.0 * (d.def?.scale || 1);
          // a warden's blows spark in their weapon's colour (arms.js WEAPON_FX): fire, frost, lightning, gold
          const WF = ev.src && ev.src.heroId && ev.src.stats ? WEAPON_FX[ev.src.stats.weapon] : null; const wc = WF && WF.swing ? WF.hit : null;
          fx.sparks(d.x, y, d.z, ev.ang, ev.heavy ? 14 : (ev.crit ? 16 : 8), ev.crit ? [3, 2.6, 0.8] : (wc || undefined));
          if (wc) fx.emit(d.x, y, d.z, { n: ev.heavy || ev.crit ? 12 : 6, speed: 2.2, life: 0.4, grav: WF.aura ? WF.aura.grav * 2 : 1, color: wc, size: 1 });
          if (d.def && d.def.target) { if (fx.debris) fx.debris(d.x, 1.3, d.z, 3, [0.85, 0.82, 0.74]); } // a hanging tablet does not bleed
          else { fx.blood(d.x, y, d.z, ev.ang, ev.heavy ? 26 : 12); if (Math.random() < 0.6) fx.bloodPool(d.x, d.z, ev.heavy ? 1.2 : 0.8); }
          if (ev.hero && d === hero) { snd.play('heroHurt'); r.post.hurt = 0.7; if (this.run && d === hero) { this.run.stats.damageTaken += ev.dmg || 0; this.track({ type: 'hit', hero: true, dst: d, dmg: ev.dmg }); } }
          else snd.play(ev.heavy || ev.crit ? 'hitHeavy' : 'hit', { vol: ev.kind === 'bolt' ? 0.5 : 1 });
          if (ev.special) fx.slashLine(d.x, 1.1, d.z, 2.6);
          // the numbers (NUMBERS setting): a warden's blows in bone white, a crit in gold with a pop (twice the size, two of those at a time),
          // a companion's dimmer, a blow taken in red; quick blows on one foe add up into one number
          const byHeroTeam = ev.src && ev.src.team === 'hero';
          if (this.settings.numbers !== false && ev.dmg >= 1 && this.ui.floatText && (byHeroTeam || (d && d.team === 'hero' && d.heroId))) {
            const p = r.project(new THREE.Vector3(d.x, 1.35 * (d.def?.scale || 1) + 0.2, d.z)); const taken = d.team === 'hero';
            const col = taken ? '#ff5a4a' : ev.crit ? '#ffd040' : (ev.src === hero ? (ev.heavy ? '#fff0c8' : '#e8dcc0') : '#9a9284');
            const side = Math.sin(ev.ang || 0) >= 0 ? 1 : -1;
            this.ui.floatText(String(Math.round(ev.dmg)) + (ev.crit ? '!' : ''), p.x + side * 3, p.y, col, { scale: ev.crit && this.ui.floats.filter((q) => q.scale > 1).length < 2 ? 2 : 1, pop: ev.crit || ev.heavy ? 1 : 0, drift: side * (ev.crit ? 10 : 6), key: ev.crit || taken ? null : d.id, add: Math.round(ev.dmg), life: ev.crit ? 1.2 : 0.95 });
          }
          // the camera jolts along a heavy blow or a crit of the warden's own; the phone buzzes
          if (ev.src === hero && (ev.heavy || ev.crit) && this.settings.shake !== false) r.kick(Math.sin(ev.ang || 0), Math.cos(ev.ang || 0), ev.crit ? 0.12 : 0.09);
          if (ev.src === hero && (ev.heavy || ev.crit)) this.buzz('light');
          if (d === hero && ev.dmg > 0) this.lastHurtByRival = !!(ev.src && ev.src.rival);
          if (d === hero && ev.dmg > 0) { this.buzz('heavy'); if (this.settings.shake !== false) r.kick(Math.sin(ev.ang || 0), Math.cos(ev.ang || 0), 0.14); }
          break;
        }
        case 'kill': {
          const e = ev.e; if (e.def && e.def.target) break; // a thing broken, not a foe slain (fx_register.js says the rest)
          snd.play('kill'); snd.play('foeDie', { delay: 0.05 });
          fx.blood(e.x, 1, e.z, Math.random() * 6, 30); fx.mist(e.x, 0.8, e.z, 10, [0.15, 0.16, 0.2]); for (let i = 0; i < 3; i++) fx.bloodPool(e.x, e.z, 1.3);
          if (ev.drop && this.run && this.levelId !== 'prologue' && e.team === 'foe') { const mul = hero && hero.stats.relics.includes('coin') ? 1.3 : 1; this.run.embers += Math.round(ev.drop * mul * 0.8 * curseMod(this.run, 'emberMul') * emberMul(this.run, this.meta)); this.emberFly(e.x, e.z, ev.drop); }
          if (this.run && e.team === 'foe' && !e.ally) { this.run.stats.kills++; this.run.stats.freed++; if (ev.elite) this.run.stats.elites++; this.track({ type: 'kill', e, foe: e.type, elite: !!ev.elite, boss: !!ev.boss, element: e.element }); }
          if (ev.elite) this.ui.toast('ELITE SLAIN', { color: COL.gold, life: 1.5 });
          if (e.type && e.team === 'foe' && noteKill(this.codexSave(), e.type)) this.ui.toast('NEW IN THE BESTIARY', { color: COL.ice, life: 2 });
          if (ev.boss && e.mini) { this.miniDown(e); r.shake(0.5, 0.8); fx.mist(e.x, 1.5, e.z, 40, [0.3, 0.3, 0.36]); fx.shockRing(e.x, e.z, 6, [2.0, 1.8, 2.6], 0.7); }
          else if (ev.boss) { this.bossDown(); this.buzz('heavy'); r.shake(0.8, 1.2); this.zoomPunch = 1.3; { const sc = (e.def && (e.def.scale || (e.def.look && e.def.look.scale))) || 1; this.killCam = { t: 0, dur: 2.6, x: e.x, z: e.z, h: Math.min(3, 0.8 * sc), zoom: e.def && e.def.colossal ? 0.8 : Math.max(1.05, 1.7 - 0.22 * sc), dir: hero && hero.x > e.x ? -1 : 1 }; } fx.mist(e.x, 1.5, e.z, 60, [0.3, 0.3, 0.36]); fx.embers(e.x, 1.5, e.z, 60, [3, 1.4, 0.4]); fx.bossFall(e.x, e.z, Math.min(4, 1.5 * ((e.def && (e.def.scale || (e.def.look && e.def.look.scale))) || 1))); r.post.flash = 0.35; this.flashT = 0.12; }
          break;
        }
        case 'perfect': if (this.run && ev.e === hero) { this.run.stats.perfects++; this.track({ type: 'perfect' }); } break; // no word, sound or ghost for it (the owner, December 2026); the traits and boons that count a close dodge still do
        case 'dash': if (this.run && ev.e === hero) this.run.stats.dashes = (this.run.stats.dashes | 0) + 1; snd.play('dash'); this.dashGhosts = 3; this.ghostT = 0; fx.dust(ev.e.x, ev.e.z, 5); break;
        case 'stagger': fx.shockRing(ev.e.x, ev.e.z, 1.6, [2.4, 2.2, 1.2], 0.35); snd.play('block'); break;
        // the tonic: the drink starts (cork, gulps, motes up the body, a green glow on the warden), then
        // the health lands (a chime, a burst, the bar's new part flashes, "+amt" over the head)
        case 'drink': if (this.run && ev.e === hero) { this.run.stats.tonics++; this.track({ type: 'drink' }); } snd.play('drink'); if (fx.tonicStart) fx.tonicStart(ev.e); if (this.view.healGlow) this.view.healGlow(ev.e.id, 1.5); break;
        case 'heal': {
          const e = ev.e, amt = Math.round(ev.amt || 0); snd.play('heal');
          if (fx.tonicBurst) fx.tonicBurst(e.x, e.z, amt);
          if (e === hero && amt > 0) { if (this.ui.healGain) this.ui.healGain(amt); const p = r.project(new THREE.Vector3(e.x, 2.05, e.z)); if (this.ui.floatText) this.ui.floatText('+' + amt, p.x, p.y, '#7dff9a'); }
          break;
        }
        case 'ability': {
          const k = ev.kind; snd.play({ wave: 'swingHeavy', rush: 'dash', whirl: 'swingHeavy', volley: 'bolt', smoke: 'vanish', trap: 'gate', shock: 'boom', charge: 'dash', ward: 'toll', pillar: 'fire', lantern: 'heal', wisps: 'orb', fan: 'slashA', shadow: 'vanish', noose: 'clang', undertow: 'splash', tide: 'splash', barnacle: 'clang', shatter: 'hitHeavy', lullaby: 'heal', echo: 'toll', penance: 'roar', chime: 'toll' }[k] || 'swing');
          if (k === 'penance') { fx.shockRing(ev.e.x, ev.e.z, 2.2, [2.8, 0.4, 0.3], 0.45); this.r.shake(0.25, 0.2); }
          if (k === 'chime') snd.play('bigBell', { vol: 0.35 });
          if (k === 'shadow') { this.dashGhosts = 4; this.ghostT = 0; }
          if (k === 'ward') fx.shockRing(ev.e.x, ev.e.z, 2.7, [2.4, 2, 1], 0.5);
          if (k === 'rush' || k === 'charge') { this.dashGhosts = 4; this.ghostT = 0; }
          break;
        }
        case 'whirlHit': snd.play('slashA'); break;
        case 'blinkHero': fx.mist(ev.fx, 0.8, ev.fz, 16, [0.5, 0.52, 0.56]); break;
        case 'zoneGo': { const k = ev.z.kind; if (k === 'pillar' || k === 'sun') { snd.play('fire'); r.shake(0.3, 0.2); } else if (k === 'smoke') snd.play('boom', { vol: 0.6 }); else if (k === 'trap') snd.play('clang'); else if (k === 'bolt') snd.play('bolt', { vol: 0.35 }); break; }
        case 'special': snd.play('special'); this.r.post.desat = 0.6; this.specialT = 1.6; this.zoomPunch = 1.2; fx.shockRing(ev.e.x, ev.e.z, 6.5, [3, 0.3, 0.25], 0.5); fx.embers(ev.e.x, 1, ev.e.z, 30, [3, 0.3, 0.25]); break;
        case 'specialHit': snd.play('slashA'); for (const f of this.world.foes()) if (Math.hypot(f.x - ev.e.x, f.z - ev.e.z) < 6.5) fx.slashLine(f.x, 1.1, f.z, 2.8); break;
        case 'chain': if (ev.boon) { if (this.t - (this.chainT || 0) < 0.12) break; this.chainT = this.t; }
          fx.slashLine((ev.from.x + ev.to.x) / 2, 1.2, (ev.from.z + ev.to.z) / 2, Math.hypot(ev.to.x - ev.from.x, ev.to.z - ev.from.z), [1.6, 1.8, 3], 0.15); snd.play('slashA', { vol: 0.5 }); break;
        case 'revive': { let second = false; if (this.run && ev.e === hero && this.run.mercy > 0 && (!hero.stats.relics.includes('bone') || hero.revives === 0)) { this.run.mercy = 0; second = true; ev.e.hp = Math.max(ev.e.hp, Math.round(ev.e.maxHp * 0.4)); this.persist(); } snd.play('bigBell'); fx.embers(ev.e.x, 1, ev.e.z, 40, [3, 2.6, 1.6]); this.ui.toast(second ? 'THE SECOND TOLL: YOU RISE' : "SAINT'S BONE: YOU RISE", { color: COL.gold, big: true, life: 2.5 }); break; }
        case 'crown': fx.embers(ev.x, 0.8, ev.z, 12, [2.6, 0.6, 0.6]); break;
        case 'shieldBreak': snd.play('clang'); fx.sparks(ev.e.x, 1.2, ev.e.z, 0, 20, [2.4, 2.2, 1.6]); break;
        case 'tele': if (ev.e.boss || Math.random() < 0.7) snd.play('tele', { vol: ev.e.boss ? 1.4 : 0.8 }); break;
        case 'aggro': if (ev.e && ev.e.type) noteSeen(this.codexSave(), ev.e.type); break;
        // the Act II units' moves (units2.js): sounds from the ones the city already has
        case 'burrow': snd.play('boom', { vol: 0.5 }); fx.dust(ev.e.x, ev.e.z, 10); break;
        case 'emerge': snd.play('boom', { vol: 0.8 }); fx.dust(ev.e.x, ev.e.z, 16); break;
        case 'split': snd.play('splash'); break;
        case 'collapse': snd.play('foeDie', { vol: 0.7 }); break;
        case 'interrupt': snd.play('clang'); fx.shockRing(ev.e.x, ev.e.z, 1.6, [2.4, 1.2, 0.6], 0.35); break;
        case 'breakFree': snd.play('dash', { vol: 0.8 }); if (ev.e) fx.shockRing(ev.e.x, ev.e.z, 1.2, [1.6, 1.8, 2.4], 0.3); break;
        case 'spawn': if (ev.e && ev.e.type && ev.e.team === 'foe') noteSeen(this.codexSave(), ev.e.type); if (ev.e.state === 'spawn') { fx.mist(ev.e.x, 0.3, ev.e.z, 14, [0.25, 0.27, 0.32]); snd.play('rise', { vol: 0.6 }); } break;
        case 'fire': snd.play(ev.kind === 'bolt' ? 'bolt' : 'orb', { vol: 0.7 }); break;
        case 'projHit': fx.sparks(ev.p.x, ev.p.y ?? 1.1, ev.p.z, Math.random() * 6, 8, ev.p.kind === 'soul' ? [0.5, 2.5, 2.4] : [3, 0.6, 0.4]); break;
        case 'shieldUp': fx.shockRing(ev.x ?? ev.e.x, ev.z ?? ev.e.z, 1.2, [2.4, 2.2, 1.4], 0.4); snd.play('heal', { vol: 0.5 }); break;
        case 'shield': fx.shockRing(ev.e.x, ev.e.z, 2.2, [2.2, 2.1, 1.8], 0.5); snd.play('clang'); break;
        case 'beam': r.shake(0.3, 0.4); snd.play('fire'); break;
        case 'hook': fx.slashLine((ev.e.x + ev.x) / 2, 1.4, (ev.e.z + ev.z) / 2, Math.hypot(ev.x - ev.e.x, ev.z - ev.e.z), [1.4, 1.5, 1.6], 0.3); snd.play(ev.hit ? 'clang' : 'swing'); break;
        case 'hazardGo': { if (this.hazSnd === this.t) break; this.hazSnd = this.t; const k = ev.h.kind; if (k === 'fire' || k === 'wax') snd.play('fire'); else if (k === 'water' || k === 'poison') snd.play('splash'); else if (k === 'toll') snd.play('toll'); else if (k === 'lightning') { snd.play('thunder', { vol: 0.8 }); this.atmos.flashT = 0.2; } else snd.play('boom', { vol: 0.8 }); if (k !== 'fire' && k !== 'poison') r.shake(0.25, 0.25); break; }
        case 'phase': if (ev.e && (ev.e.type === 'wheel' || ev.e.type === 'god') && !ev.e.mini && !this.alliesCalled) this.callAllies(); if (ev.e.def.authority) { r.shake(this.settings.shake !== false ? 0.4 : 0, 0.4); break; } /* it speaks for itself (athoth.js) */ snd.play('roar'); this.ui.toast(ev.e.def.name.toUpperCase() + ' RAGES', { color: COL.red, life: 2 }); fx.shockRing(ev.e.x, ev.e.z, 6, [2.4, 0.4, 0.3], 0.6); break;
        case 'blink': fx.mist(ev.fx, 1, ev.fz, 12, [0.6, 0.15, 0.2]); fx.mist(ev.x, 1, ev.z, 12, [0.6, 0.15, 0.2]); snd.play('vanish'); break;
        case 'vanish': fx.mist(ev.e.x, 1, ev.e.z, 30, [0.8, 0.8, 0.85]); snd.play('vanish'); break;
        case 'appear': fx.mist(ev.e.x, 1, ev.e.z, 20, [0.8, 0.8, 0.85]); snd.play('vanish'); break;
        case 'land': snd.play('boom'); fx.dust(ev.e.x, ev.e.z, 20); fx.shockRing(ev.e.x, ev.e.z, 3, [1.4, 1.4, 1.6], 0.35); break;
        // the allies (B's spawnAlly): their own moves and their fall, never the player's
        case 'ally': snd.play(ev.what === 'ult' ? 'special' : (ev.what === 'dash' ? 'dash' : 'swing'), { vol: 0.5 }); break;
        case 'allyDown': snd.play('foeDie', { vol: 0.6 }); if (ev.e) { fx.mist(ev.e.x, 0.8, ev.e.z, 16, [0.4, 0.4, 0.45]); if (HEROES[ev.e.heroId]) this.ui.toast(HEROES[ev.e.heroId].name + ' FALLS BACK', { color: COL.dim, life: 2 }); } break; // PROPOSAL
        case 'shake': if (this.settings.shake) r.shake(ev.amt * 0.5, 0.22); break;
        case 'bark': if (ev.e && ev.text) { const sp = speaker(ev.e.type); this.bark = { name: sp.name || (ev.e.name || '').toUpperCase(), color: sp.color || COL.gold, text: ev.text, t: 0, life: 3.2 }; } break; // a boss's line mid-fight (chancellor.js)
        case 'heroDeath': snd.play('death'); this.go('dead'); break;
        case 'wardenDown': snd.play('death', { vol: 0.7 }); this.ui.toast(ev.e === hero ? 'YOU ARE DOWN: YOUR PARTNER CAN RAISE YOU' : 'YOUR PARTNER IS DOWN: STAND BESIDE THEM', { color: COL.red, big: true, life: 3 }); break; // PROPOSAL
        case 'wardenRaised': snd.play('bigBell', { vol: 0.6 }); fx.embers(ev.e.x, 1, ev.e.z, 40, [3, 2.6, 1.6]); this.ui.toast(ev.e === hero ? 'YOU RISE' : 'YOUR PARTNER RISES', { color: COL.gold, big: true, life: 2 }); break; // PROPOSAL
        case 'block': fx.sparks(ev.x, 1.1, ev.z, Math.random() * 6, 10); snd.play('block'); break;
        case 'summon': snd.play('rise'); break;
        case 'storm': this.atmos.flash(1); break;
        case 'foeStrike': if (ev.e.boss) snd.play('swingHeavy', { vol: 0.8 }); break;
        // Act III's foes and bosses (units3.js, bosses4.js): sounds from the ones the game already has
        case 'latch': snd.play('clang', { vol: 0.7 }); break;
        case 'vent': snd.play('fire'); if (ev.e) fx.mist(ev.e.x, 1, ev.e.z, 18, [0.6, 0.6, 0.62]); break;
        case 'cool': snd.play('splash', { vol: 0.6 }); if (ev.e) fx.mist(ev.e.x, 1.2, ev.e.z, 10, [0.5, 0.55, 0.6]); break;
        case 'bubble': snd.play('splash'); break;
        case 'rewind': snd.play('vanish'); if (ev.e) { fx.shockRing(ev.e.x, ev.e.z, 2.5, [2.2, 2, 1.2], 0.5); this.ui.toast('TIME TURNS BACK', { color: COL.ice, life: 1.6 }); } break; // PROPOSAL
        case 'voice': snd.play('special'); this.ui.toast('STAND IN THE SONG.', { color: COL.gold, big: true, life: 3.2 }); break; // PROPOSAL (the Wheel's true form)
        case 'silence': snd.play('toll', { f: 73, vol: 0.7 }); break;
        case 'ascend': snd.play('bigBell'); snd.play('roar', { delay: 0.2 }); if (ev.e) { fx.shockRing(ev.e.x, ev.e.z, 7, [2.8, 2.4, 1.2], 0.7); this.ui.toast(ev.e.def.name.toUpperCase() + ' ASCENDS', { color: COL.gold, big: true, life: 2.4 }); } break; // PROPOSAL
        case 'musicStop': snd.setMusic('none'); break;
        // the new wardens' powers and the Echoes (sim.js)
        case 'toll': snd.play('toll'); if (ev.e) fx.shockRing(ev.e.x, ev.e.z, 3.2, [2.6, 2.2, 1.2], 0.5); break;
        case 'shatter': snd.play('clang'); if (ev.e) fx.sparks(ev.e.x, 1.1, ev.e.z, 0, 16, [1.6, 2.2, 2.8]); break;
        case 'hush': snd.play('vanish', { vol: 0.6 }); break;
        case 'boneWard': snd.play('block'); if (ev.e) fx.shockRing(ev.e.x, ev.e.z, 1.4, [2.2, 2.1, 1.8], 0.35); break;
        // the new bosses' moves (D's bosses5.js) and the allies' arrivals: sounds from the ones the game has
        default: { if (regEvent(this, ev)) break; const sd = D_SOUNDS[ev.type]; if (sd) { if (this.dSnd && this.dSnd[ev.type] === this.t) break; (this.dSnd = this.dSnd || {})[ev.type] = this.t; snd.play(sd[0], { vol: sd[1] }); if (ev.type === 'shellBreak') this.ui.toast('THE SHELL BREAKS', { color: COL.gold, life: 1.6 }); } } // PROPOSAL
      }
    }
  }

  // the bestiary lives in meta's codex
  codexSave() { const c = this.meta.codex = this.meta.codex || {}; c.foes = c.foes || {}; return { bestiary: c.foes }; }
  emberFly(x, z, n) { this.fx.embers(x, 0.8, z, Math.min(18, 4 + n), [3, 1.6, 0.4]); this.sound.play('ember', { delay: 0.25 }); }

  // ------------------------------------------------------------------ frame
  renderFrame(dt) {
    const r = this.r, w = this.world;
    let target = null; let zt = 1; let tView = null, wantLens = null, vistaOn = false; // tView: the tutorial's camera angle [yaw, pitch] in degrees, in its cinematic beats
    const titleish = this.state === 'title' || (this.state === 'screen' && (!this.run || this.screenName === 'StoreScreen' || this.screenName === 'DevScreen') && this.levelId === 'gate') || (this.state === 'controls' || this.state === 'settings') && this.back === 'title' || (this.state === 'credits' && this.back === 'title') || (this.state === 'story' && (this.storyNext === 'prologue' || this.storyNext === 'gate'));
    if (this.state === 'cutscene' && this.cut) {
      // a scene runs the camera; its puppets are drawn with the world (which stands still, breathing)
      const cs = this.cut; if (cs.lens) cs.camPos.set(cs.lens.look[0], 0, cs.lens.look[2]); target = cs.camPos.clone(); zt = cs.zoom; wantLens = cs.lens || null; this.camFocus.copy(target); this.zoom = zt;
      if (w) for (const e of w.ents) if (e.state !== 'cut') e.animT += dt;
      this.view.update(cs.viewList(w), dt);
    } else if (titleish && this.levelId === 'gate' && !['SelectScreen', 'StoreScreen', 'TalentScreen'].includes(this.state === 'screen' ? this.screenName : '') && this.state !== 'story' && (wantLens = this.vistaFrame(dt))) {
      vistaOn = true; this.titleCam = (this.titleCam || 0) + dt; target = new THREE.Vector3(STAND.x, 0, STAND.z); this.camFocus.copy(target); this.zoom = 1;
    } else if (titleish) {
      this.titleCam = (this.titleCam || 0) + dt; target = new THREE.Vector3(-0.8 + Math.sin(this.titleCam * 0.12) * 0.8, 0, -1.6 + Math.cos(this.titleCam * 0.1) * 0.5);
      // the select screen: close and low on the warden standing at the gate, turning slowly round them
      if (this.screenName === 'SelectScreen' && w && w.hero) { const h = w.hero; target = new THREE.Vector3(h.x, 0.95, h.z); zt = 2.9; tView = [45 + Math.sin(this.titleCam * 0.35) * 14, 16]; }
      if (this.screenName === 'StoreScreen' && w && w.hero) { const h = w.hero; target = new THREE.Vector3(h.x, 0.95, h.z).addScaledVector(r.right, -1.15); zt = 2.6; tView = [45 + Math.sin(this.titleCam * 0.3) * 12, 15]; } // the warden stands right of the list
      const key = this.keyLight || (this.keyLight = { x: 0, y: 1.9, z: 0, color: 0xffd2a8, intensity: 0, dist: 6 }); if (!this.atmos.sources.includes(key)) this.atmos.sources.push(key); key.intensity = 0;
      // the traits: the lens at the warden's shoulder height, close, on their left; the list has the rest of the screen
      if (this.screenName === 'TalentScreen' && this.state === 'screen' && w && w.hero) {
        const h = w.hero, a = h.face - 0.35 + Math.sin(this.titleCam * 0.3) * 0.16, d = 3.4; const s = Math.sin(a), c = Math.cos(a); key.x = h.x + s * 1.5 - c * 1.1; key.z = h.z + c * 1.5 + s * 1.1; key.intensity = 5.5; target = new THREE.Vector3(h.x, 0, h.z); const tall = ((HEROES[h.heroId] || {}).look || {}).scale || 1; // (c, -s): the lens's right
        wantLens = { pos: [h.x + s * d + c * 0.75, 1.3, h.z + c * d - s * 0.75], look: [h.x + c * 0.78, 1.3 * tall + Math.sin(this.titleCam * 0.5) * 0.02, h.z - s * 0.78], fov: 27, fog: [5, 34], sky: { moon: { yaw: (a * 180 / Math.PI + 196) % 360, pitch: 13, r: 8, color: [1.2, 1.28, 1.5] } } };
      }
      if (w) { this.view.update(w, dt); for (const e of w.ents) e.animT += dt; }
    } else if (this.inHaven && this.haven && w && w.hero) {
      // the Haven runs its own camera (and the warden breathes on while the game is paused there)
      const c = this.haven.camera(dt); target = c.target; zt = c.zoom;
      for (const e of w.ents) e.animT += dt; this.view.update(w, dt);
    } else if (w && w.hero) {
      const h = w.hero; target = new THREE.Vector3(h.x + h.vx * 0.18, 0, h.z + h.vz * 0.18);
      if (h.state === 'special' && h.stormAt && h.ultDef && h.ultDef.kind === 'cutstorm') target.set(h.stormAt.x, 0, h.stormAt.z); // the Storm of Cuts leaps about: the camera holds still on its middle (chasing every leap made the picture flash)
      // co-op: the camera frames every standing warden, drawing back as they part
      if (this.coop && w.humans) { const L = [...new Set(w.humans())].filter((o) => o && !o.dead); if (L.length > 1) { const mx = L.reduce((a, o) => a + o.x, 0) / L.length, mz = L.reduce((a, o) => a + o.z, 0) / L.length; const sp = Math.max(...L.map((o) => Math.hypot(o.x - mx, o.z - mz))); target.set(mx, 0, mz); zt = Math.min(zt, Math.max(0.74, 1 - Math.max(0, sp - 3) * 0.035)); } }
      const E = this.state === 'bossIntro' && this.entranceOf(this.boss); let entCam = null, entSnap = false;
      if (E) { // the entrance: the camera stays on the boss (entrance.cam: zoom and offset)
        const c = (typeof E.cam === 'function' ? E.cam(this.entDoneT ? E.dur : (this.entT || 0), this.boss) : E.cam) || {}; const o = c.off || c.offset || [0, 0, 0]; entCam = c; const ox = Array.isArray(o) ? o[0] : (o.x || 0), oy = (Array.isArray(o) ? (o.length > 2 ? o[1] : 0) : (o.y || 0)) + (c.lift || 0), oz = Array.isArray(o) ? (o.length > 2 ? o[2] : o[1]) : (o.z || 0);
        const k = Math.min(1, this.stateT / 0.6); target.lerp(new THREE.Vector3(this.boss.x + ox, 1.6 * (this.boss.def.scale || 1) * 0.6 + oy + (this.boss.leapH || 0) * 0.5, this.boss.z + oz), k * 0.9); zt = (1 + k * ((c.zoom || 1.25) - 1)) * (1 + 0.22 * Math.min(1, (this.introNameT || 0) * 1.5)); // a push in as its name lands
        if (c.at) target = new THREE.Vector3(c.at.x, c.at.y ?? 1.5, c.at.z); // the entrance points the camera itself (the gaol's door)
        if (c.zoomAbs) zt = c.zoomAbs * (1 + 0.12 * Math.min(1, (this.introNameT || 0) * 1.5));
        if (c.at && this.stateT < 0.15) { this.camFocus.copy(target); this.zoom = zt = c.zoom || zt; } // a hard cut to it
        this.entLook = (this.entLook || new THREE.Vector3()).copy(target); this.entClear = c.clear || 6;
        if (c.cut !== undefined && c.cut !== this.entCut) { this.entCut = c.cut; this.camFocus.copy(target); this.zoom = zt; entSnap = true; } // a shot list's cut (entrances.js shots)
      } else if (this.state === 'bossIntro' && this.boss) { const k = Math.min(1, this.stateT / 1.0) * (this.stateT < 3.8 ? 1 : Math.max(0, 1 - (this.stateT - 3.8) / 0.6)); target.lerp(new THREE.Vector3(this.boss.x, 1.6 * (this.boss.def.scale || 1) * 0.6, this.boss.z), k * 0.85); zt = 1 + k * 0.25; }
      if (this.boss && !this.boss.dead && this.state === 'play') target.lerp(new THREE.Vector3(this.boss.x, 0, this.boss.z), 0.2);
      // a colossal boss (God): the camera pulls back and frames the two of them, its eye at His height
      if (this.boss && !this.boss.dead && this.boss.def.colossal && (this.state === 'play' || this.state === 'bossIntro')) { target.lerp(new THREE.Vector3(this.boss.x, (this.boss.def.scale || 1) * 1.1 + (this.boss.leapH || 0) * 0.4, this.boss.z), 0.35); zt = Math.min(zt, this.boss.def.colossal); }
      // an Authority (def.pull): the camera stands a little further back, enough to see the floor it is changing
      if (this.boss && !this.boss.dead && this.boss.def.pull && this.state === 'play') { target.lerp(new THREE.Vector3(this.boss.x, 2.4, this.boss.z), 0.3); zt = Math.min(zt, 1 - this.boss.def.pull * 0.8); }
      // the fights' own film moments (the angle eases back up into the fight's when they end):
      // a boss arrives: a hard cut low under it, sweeping slowly round while it enters and its name lands;
      // a boss falls: in the slow motion the camera drops and swings round the body; the warden falls: it sinks and turns
      let want = null; const C = this.cine || (this.cine = { y: 45, p: 40, on: false });
      if (this.state === 'bossIntro' && this.boss) { const k = Math.min(1, this.stateT / 6); want = [24 + 42 * k, this.boss.def.colossal ? 12 : 19]; if (entCam && entCam.yaw !== undefined) want = [entCam.yaw, entCam.pitch ?? 19]; if (!C.on || entSnap) { C.y = want[0]; C.p = want[1]; } }
      else if (this.killCam) {
        const K = this.killCam; K.t += dt; const k = Math.min(1, K.t / K.dur); const e = k * k * (3 - 2 * k);
        if (K.t < K.dur) { want = [45 + K.dir * 55 * e, 40 - 23 * Math.min(1, K.t / 0.5)]; target = new THREE.Vector3(K.x, K.h, K.z); zt = K.zoom + 0.25 * e; }
        else this.killCam = null;
      } else if (this.state === 'dead' && !this.duelOn) { const k = Math.min(1, this.stateT / 5); want = [45 + 50 * k * (2 - k), 40 - 20 * Math.min(1, this.stateT / 1.2)]; target = new THREE.Vector3(h.x, 0.5, h.z); zt = 1.25 + 0.5 * k; }
      if (want) { const q = Math.min(1, dt * 7); C.y += (want[0] - C.y) * q; C.p += (want[1] - C.p) * q; C.on = true; }
      else if (C.on) { const q = Math.min(1, dt * 6); C.y += (45 - C.y) * q; C.p += (40 - C.p) * q; if (Math.abs(C.y - 45) < 0.4 && Math.abs(C.p - 40) < 0.4) { C.on = false; C.y = 45; C.p = 40; } }
      if (C.on) tView = [C.y, C.p];
      // the tutorial duel runs its own camera (close on the two of them, the gate at the end)
      const tc = this.tutorial && this.tutorial.camera && (this.state === 'play' || this.state === 'screen') ? this.tutorial.camera() : null; if (tc) { target = tc.target; zt = tc.zoom; tView = tc.view || null; if (tc.lens) wantLens = tc.lens; if (tc.snap) { this.camFocus.copy(target); this.zoom = zt; } }
      // a screen that stages itself in the world (the boon offering) points the camera; the warden breathes on
      const sc = this.state === 'screen' && this.screen && this.screen.worldCam ? this.screen.worldCam(dt) : null; if (sc && !tc) { target = sc.target; zt = sc.zoom; h.animT += dt; }
      this.view.update(w, dt);
    }
    if (target && !this.debugCamHold && this.state !== 'cutscene') this.camFocus.lerp(target, Math.min(1, dt * (this.state === 'play' || this.state === 'coopc' ? 6 : (this.inHaven ? 2 : (this.state === 'bossIntro' ? 5 : 2.5)))));
    if (this.zoomPunch) { zt = Math.max(zt, this.zoomPunch); this.zoomPunch = Math.max(1, this.zoomPunch - dt * 0.6); if (this.zoomPunch <= 1.001) this.zoomPunch = 0; }
    if (this.debugZoom) zt = this.debugZoom;
    if (this.state !== 'cutscene') this.zoom += (zt - this.zoom) * Math.min(1, dt * (this.inHaven ? 1.6 : 5)); r.setZoom(Math.abs(this.zoom - 1) < 0.004 ? 1 : this.zoom);
    if (this.state !== 'cutscene' && tView && r.setView) r.setView(tView[0] * Math.PI / 180, tView[1] * Math.PI / 180);
    else if (this.state !== 'cutscene' && r.viewIsDefault && !r.viewIsDefault()) r.setView(); // a cinematic's angle ends with it
    // the title's vista and the place: one is drawn, the other is not; the change is a blink of black
    if (vistaOn !== !!this.vistaOn) { this.vistaOn = vistaOn; r.post.veil = 1; this.camFocus.copy(target || this.camFocus); this.zoom = zt; if (this.vista) this.vista.show(vistaOn); this.atmos.heroLight.intensity = vistaOn ? 1.6 : 5; }
    if (this.level && this.level.group && this.level.group.visible === vistaOn) this.level.group.visible = !vistaOn;
    if (r.post.veil > 0) r.post.veil = Math.max(0, r.post.veil - dt * 2.2);
    r.setLens(wantLens); r.focus.copy(this.camFocus);
    if (this.dashGhosts > 0 && w && w.hero) { this.ghostT -= dt; if (this.ghostT <= 0) { this.dashGhosts--; this.ghostT = 0.05; const rig = this.view.get(w.hero); if (rig) this.fx.ghost(rig); } }
    const P = r.post; P.hurt = Math.max(0, P.hurt - dt * 1.6); if (this.state !== 'dead') P.desat = Math.max(0, P.desat - dt * (this.specialT > 0 ? 0.2 : 1.5)); this.specialT = (this.specialT || 0) - dt;
    if (this.flashT > 0) { this.flashT -= dt; if (this.flashT <= 0) P.flash = 0; }
    if (this.state === 'loading') P.fade = 1;
    else if (this.leaving) { this.fadeOut += dt; P.fade = Math.min(1, this.fadeOut / 0.6); }
    else if (this.state === 'cutscene' && this.cut) P.fade = this.cut.fade;
    else if (this.state === 'credits' && this.back === 'ending') P.fade = Math.max(P.fade, 0.85);
    else if (this.fadeIn !== undefined && this.fadeIn < 1) { this.fadeIn += dt * 1.5; P.fade = Math.max(0, 1 - this.fadeIn); }
    else P.fade = this.state === 'story' && this.storyNext === 'title' ? 1 : (this.state === 'story' ? 0.72 : 0);
    if (this.state === 'dead') P.fade = Math.min(0.6, this.stateT * 0.25);
    // what stands between the camera and the warden is cut away; in a boss's entrance film, what stands between it and its subject
    if (this.state === 'bossIntro' && this.entLook) { shared.cutFocus.value.copy(this.entLook); shared.cutDir.value.copy(r.fwd); shared.cutR.value = this.entClear || 6; }
    else if (w && w.hero) { shared.cutFocus.value.set(w.hero.x, 1, w.hero.z); shared.cutDir.value.copy(r.fwd); shared.cutR.value = 2.6; }
    if (wantLens) shared.cutR.value = 0; // the lens stands where it likes: nothing is cut away for it
    // a lamp that was just used leaps up for a moment
    for (const f of this.flares) { f.t += dt; f.s.intensity = f.base * (1 + 1.6 * Math.max(0, 1 - f.t / 0.9)); }
    this.flares = this.flares.filter((f) => { if (f.t < 0.9) return true; f.s.intensity = f.base; return false; });
    // the rain stops where a roof still holds (the Haven); elsewhere on the stones
    this.atmos.update(dt, r.focus, vistaOn ? this.vista.groundAt : this.groundAt || (() => 0));
    const hl = this.world && this.world.hero; if (hl && !hl.dead) this.atmos.heroLight.position.set(hl.x + 0.5, 2.6, hl.z + 0.8);
    if (this.level) for (const a of this.level.anims) a.update(dt);
    regFrame(this.fx, w, dt);
    if (w) { this.fx.updateTeles(w.ents, this.t); this.fx.updateHazards(w.hazards, dt, this.t); this.fx.updateProjs(w.projs, this.t); this.fx.updateZones(w.zones, dt); }
    this.fx.update(dt, this.t);
    this.embersShown += ((this.run ? this.run.embers : 0) - this.embersShown) * Math.min(1, dt * 6);
    if (this.skipDraw) return;
    if (!this.covered()) r.render(dt); // a full-screen menu hides the place entirely: it is not drawn behind it
    this.ui.clear();
    this.drawUI(dt);
    this.sound.update();
  }

  drawUI(dt) {
    const ui = this.ui, W = ui.w, H = ui.h, S = this.state;
    if (S === 'title') this.drawTitle();
    if (S === 'controls') this.drawControls();
    if (S === 'settings') this.drawSettings();
    if (S === 'credits' && this.back === 'ending') {
      // the credits roll up after an ending
      const n = CREDITS.length; const y0 = Math.round(H + 4 - this.stateT * 18); const end = Math.round(H / 2 - n * 6);
      const yy = Math.max(end, y0); CREDITS.forEach((l, i) => { if (l) ui.text(l, W / 2, yy + i * 12, { align: 'center', scale: i === 0 ? 2 : 1, color: i === 0 ? COL.white : (i === 1 ? COL.gold : COL.dim) }); });
      if (this.stateT > 1.2) ui.text(this.inputMode === 'touch' ? 'TAP TO GO ON' : 'ENTER TO GO ON', W / 2, H - 12, { align: 'center', color: '#6a6252', alpha: 0.6 });
    } else if (S === 'credits') {
      ui.veil(0.6); const n = CREDITS.length, y0 = Math.round(H / 2 - n * 6);
      CREDITS.forEach((l, i) => ui.text(l, W / 2, y0 + i * 12, { align: 'center', color: i === 0 ? COL.white : COL.dim }));
      if (this.stateT > 0.5) ui.text(this.inputMode === 'touch' ? 'TAP TO GO BACK' : 'ENTER TO GO BACK', W / 2, H - 14, { align: 'center', color: '#6a6252' });
    }
    if (S === 'story') {
      const lines = this.storyLines || []; const i = Math.min(lines.length - 1, this.storyIdx || 0); const a = Math.min(1, (this.lineT || 0) * 1.5);
      const wrapped = ui.wrap(lines[i] || '', Math.min(W - 40, 300));
      wrapped.forEach((l, k) => ui.text(l, W / 2, H / 2 - wrapped.length * 6 + k * 12, { align: 'center', color: COL.text, alpha: a }));
      ui.text('TAP / ENTER', W / 2, H - 16, { align: 'center', color: '#5a564e', alpha: 0.5 + Math.sin(this.t * 3) * 0.3 });
    }
    if (this.inHaven && this.haven && ['haven', 'pause', 'controls', 'settings'].includes(S)) this.haven.draw(ui, dt, S === 'haven');
    else if (['play', 'pause', 'bossIntro', 'dead', 'coopc'].includes(S) && this.world && this.world.hero) {
      const hs = this.hs || (this.hs = {}); if (hs.world !== this.world) { hs.hpGhost = undefined; hs.bossGhost = undefined; }
      const run = this.run; const lv = this.save.heroes[this.save.hero];
      const echo = !(this.boss && this.bossState === 'fight') && (this.miniLive || []).find((b) => !b.dead); const hb = this.boss && this.bossState === 'fight' ? this.boss : (echo || (this.tutorial && this.tutorial.boss) || null);
      Object.assign(hs, { world: this.world, boss: hb, bossPhases: hb && hb.ticks ? hb.ticks : hb && !hb.mini ? (BOSS_AI[hb.type] || BOSS_AI2[hb.type] || {}).phases : null, toll: run ? runToll(run) : 0, embersShown: this.embersShown, prompt: S === 'play' ? this.prompt : null, coopMeter: S === 'coopc' && this.world.hero ? this.world.hero.meter : null, padMode: this.inputMode === 'pad', noToasts: S === 'pause', holdToasts: !!(this.gearNews && this.gearNews.t >= 0), level: lv ? lv.level : 1, xpFrac: 0, points: 0, run, boons: run ? run.boons : [], act: run ? run.act : 0, duel: !!this.duelOn });
      ui.toastY = S === 'play' && this.tutorial && this.tutBottom ? this.tutBottom + 3 : (S === 'play' && this.bark && this.input.touchMode ? 62 : 0); // under the training panel, or under a spoken line
      if (S !== 'bossIntro' && !(this.tutorial && this.tutorial.hideHud && this.tutorial.hideHud())) ui.hud(hs, dt);
      if (this.coop) this.coopOverlay(ui, W, H);
      if (S === 'play' && this.gearNews) this.gearStep(dt, ui, W, H);
      if (this.card && S === 'play') {
        this.card.t += dt * (this.world.combat ? 4 : 1); const c = this.card; const a = Math.min(1, c.t * 1.5, Math.max(0, (4.5 - c.t) * 1.2));
        const y0 = Math.round(H * 0.62);
        // on touch the card keeps clear of the buttons (right) and, by symmetry, of the stick (left)
        let maxW = Math.min(W - 16, 260); if (!this.input.touchMode) maxW = Math.min(maxW, Math.max(140, 2 * (W - 90 - W / 2))); // clear of the ability badges
        if (this.input.touchMode) { const btns = (this.input.layout || []).filter((b) => !b.hidden && b.id !== 'pause' && b.id !== 'use'); const lim = btns.length ? Math.min(...btns.map((b) => b.x - b.r)) : W - 100; maxW = Math.min(maxW, Math.max(120, 2 * (lim - W / 2) - 6)); }
        if (a > 0) { const cw = Math.max(ui.measure(c.title, ui.measure(c.title, 2) > Math.min(W - 16, 260) + 8 ? 1 : 2), c.line ? Math.max(...ui.wrapEven(c.line, maxW).map((l) => ui.measure(l))) : 0); ui.plate(W / 2, y0 - 5, cw + 20, 34 + (c.line ? ui.wrapEven(c.line, maxW).length * 9 : 0), a * 0.7); ui.text(c.sup, W / 2, y0, { align: 'center', color: COL.red, alpha: a }); ui.text(c.title, W / 2, y0 + 11, { align: 'center', color: COL.white, scale: ui.measure(c.title, 2) > Math.min(W - 16, 260) + 8 ? 1 : 2, alpha: a }); if (c.line) ui.wrapEven(c.line, maxW).forEach((l, k) => ui.text(l, W / 2, y0 + 31 + k * 9, { align: 'center', color: COL.dim, alpha: a })); }
        if (c.t > 5) this.card = null;
      }
      if (S === 'play' && this.tutorial) this.tutorial.draw(ui, dt);
      if (S === 'play' && this.input.touchMode && !(this.tutorial && this.tutorial.hideTouch && this.tutorial.hideTouch())) ui.drawTouch({ world: this.world, prompt: this.prompt }, this.input);
      if (S === 'play' && !this.world.combat && !this.card && !this.tutorial) this.drawCompass();
    }
    if (S === 'bossIntro' && this.boss) {
      // the name sits inside the bottom bar so it never covers the fight
      const k = Math.min(1, this.stateT * 2) * (this.entranceOf(this.boss) || this.stateT <= 4.0 ? 1 : Math.max(0, 1 - (this.stateT - 4.0) * 2.5));
      const bh = Math.round(H * 0.13 * k); if (bh > 0) { ui.rect(0, 0, W, bh, '#000'); ui.rect(0, H - bh, W, bh, '#000'); } // film bars (the name lands in the picture)
      const ik = this.introK();
      // its name slams in on the lower third, as in the opening (cutscene.js drawNameCard): a bell, a jolt
      if (ik > 0) { if (!(this.introNameT > 0)) { this.introNameT = 0.0001; this.sound.play('bigBell', { vol: 0.7 }); if (this.settings.shake !== false) this.r.shake(0.6, 0.4); this.r.post.flash = 0.35; this.flashT = 0.08; } else this.introNameT += dt; drawNameCard(ui, this.boss.def.name.toUpperCase(), (this.boss.def.title || '').toUpperCase(), this.introNameT, 99); }
      // its line, in the top bar, in its own colour
      const BL = this.boss.rival ? bossLines(this.boss.type) : introLine(this.boss.type, this.meta); const la = Math.max(0, ik - 0.35) / 0.65 * k;
      if (BL && BL.intro && la > 0) { const sp = speaker(this.boss.type); const tw = Math.min(W - 24, 252); const ls = ui.wrap('"' + BL.intro + '"', tw).slice(0, 2); ls.forEach((l, i) => ui.text(l, W / 2, Math.max(3, Math.round(bh / 2) - ls.length * 5) + i * 10, { align: 'center', color: sp.color || COL.text, alpha: la, shadow: false })); }
      if (this.entranceOf(this.boss) && !this.entDoneT && this.stateT > 0.3 && !this.autoFilm) ui.text('TAP TO SKIP', W - Math.round(ui.safe.r) - 6, H - bh + 3, { align: 'right', color: '#6a6252', shadow: false });
    }
    if (S === 'cutscene' && this.cut) this.cut.draw(ui);
    if (S === 'screen' && this.screen) { try { this.screen.draw(ui, dt); } catch (err) { console.error('bellmourn: screen draw', err); } }
    if (this.xpNews && this.screenName === 'MapScreen') this.drawXp(ui, dt); // over the road only
    if (this.clueNews && !this.xpNews && this.screenName === 'MapScreen') this.drawClue(ui, dt);
    // a boss's last words as it falls
    if (this.bark && S === 'play') { const B = this.bark; B.t += dt; const a = Math.min(1, B.t * 3, Math.max(0, (B.life - B.t) * 2)); if (a > 0) drawLineBox(ui, B.name, B.color, B.text, a, this.input.touchMode ? 'top' : 'bottom'); if (B.t > B.life) this.bark = null; }
    if (S === 'pause') this.drawPause();
    if (S === 'dead') {
      // PROPOSAL: the run ends
      const a = Math.min(1, this.stateT * 0.8); ui.plate(W / 2, Math.round(H * 0.36) - 7, 190, 48, a * 0.8); ui.text('YOU FELL', W / 2, Math.round(H * 0.36), { align: 'center', scale: 3, color: '#b01c22', alpha: a }); ui.text(this.duelOn ? 'RISE, WARDEN' : 'THE RUN ENDS HERE', W / 2, Math.round(H * 0.36) + 28, { align: 'center', color: COL.dim, alpha: Math.max(0, a - 0.3) });
      if (this.stateT > 1.6 && this.reviveItems) { const w = 170, gap = 4, y0 = Math.round(H * 0.36) + 44; const h = this.menuHeight(2, H - 8 - y0, gap); this.menuRects = ui.buttons(this.reviveItems, this.sel, Math.round(W / 2 - w / 2), y0, w, h, gap); }
      else if (this.stateT > 1.6) ui.text(this.inputMode === 'touch' ? 'TAP TO GO ON' : 'ENTER TO GO ON', W / 2, Math.round(H * 0.36) + 46, { align: 'center', color: '#7a7262', alpha: Math.min(1, (this.stateT - 1.6) * 2) * (0.7 + 0.3 * Math.sin(this.t * 4)) });
    }
  }

  // co-op over the HUD: each other warden's name over their head, a fallen warden's raise bar, the host's pauses
  coopOverlay(ui, W, H) {
    const w = this.world; if (!w || !w.humans) return; const me = w.hero;
    for (const o of new Set(w.humans())) {
      if (!o) continue; const p = this.r.project(new THREE.Vector3(o.x, 2.35, o.z)); if (p.x < -20 || p.x > W + 20 || p.y < -20 || p.y > H + 20) continue;
      if (o !== me && !o.dead) { const nm = (HEROES[o.heroId] || {}).name || ''; ui.text(nm, Math.round(p.x), Math.round(p.y) - 6, { align: 'center', color: heroColourOf(o.heroId), shadow: '#000' }); }
      if (o.dead && o.downed) { const k = Math.min(1, (o.raiseT || 0) / 2.5); const bw = 30, x = Math.round(p.x - bw / 2), y = Math.round(p.y + 6);
        ui.text(o === me ? 'DOWN' : 'RAISE ME', Math.round(p.x), y - 9, { align: 'center', color: k > 0 ? COL.gold : COL.red, shadow: '#000' }); // PROPOSAL
        ui.rect(x - 1, y - 1, bw + 2, 5, '#000'); ui.rect(x, y, bw, 3, '#2a1014'); ui.rect(x, y, Math.round(bw * k), 3, COL.gold); }
    }
    if (!this.coop.isHost && this.coopHostState === 'pause') ui.text('THE HOST HAS PAUSED', W / 2, Math.round(H * 0.3), { align: 'center', scale: 2, color: COL.white }); // PROPOSAL
    if (this.world.coop && this.coop.isHost && (this.world.coop.raises | 0) < 2) ui.text('RAISES LEFT ' + (this.world.coop.raises | 0), W - 6, H - 30, { align: 'right', color: COL.dim }); // PROPOSAL
  }

  // ---- menus: one look everywhere (ui.button): framed buttons at least 18 px tall (about 40 points on a
  // phone), clear of the notch, a dim veil over the scene where a screen sits on top of it
  menuHeight(n, avail, gap) { return Math.max(16, Math.min(22, Math.floor((avail - gap * (n - 1)) / n))); }

  // The title: the wordmark and the ways to play stand on the left, words cut into the night with no boxes; the small
  // print (controls, settings, shop...) runs along the foot. The right of the screen belongs to the Belfry.
  drawTitle() {
    const ui = this.ui, W = ui.w, H = ui.h, g = ui.g; const a = Math.min(1, this.stateT * 1.2); const sl = Math.round(ui.safe.l), sr = Math.round(ui.safe.r); const x = sl + 14;
    const short = H < 170; const sc = W >= 360 && !short ? 4 : 3, lw = ui.measure('BELLMOURN', sc);
    const sh = Math.round(W * 0.56); for (let i = 0; i < 14; i++) ui.rect(0, 0, Math.round(sh * (1 - i / 14)), H, 'rgba(3,4,9,0.075)'); // the dark the words stand on
    for (let i = 0; i < 5; i++) ui.rect(0, H - 6 - i * 6, W, 6 + i * 6, 'rgba(3,4,9,0.13)');
    const ly = short ? 6 : Math.round(H * 0.075); const drop = Math.round(10 * Math.pow(1 - Math.min(1, this.stateT * 1.4), 3));
    ui.logo(x + Math.round(lw / 2), ly - drop, a, sc);
    if (!short) ui.text('THE SEVENFOLD PRISON', x + 1, ly + sc * 9 + 3, { color: COL.gold, alpha: a }); // PROPOSAL: the new road's name under the game's
    const items = this.titleItems || []; const SMALL = new Set(['controls', 'settings', 'coop', 'shop', 'credits', 'dev']);
    const main = [], foot = []; items.forEach((it, i) => (SMALL.has(it.id) ? foot : main).push({ it, i }));
    // the small print takes a second line where the screen is too narrow for one
    const ws = foot.map(({ it }) => ui.measure(it.label)), total = ws.reduce((p, q) => p + q, 0), room = W - x - sr - 6; const two = total + 8 * (foot.length - 1) > room, per = two ? Math.ceil(foot.length / 2) : foot.length;
    const footY = H - 17 - (two ? 13 : 0); const y0 = ly + sc * 9 + (short ? 10 : 22), avail = footY - 5 - y0; this.menuRects = [];
    if (this.titleSel !== this.sel) { this.titleSel = this.sel; this.titleSelT = this.stateT; } const st = Math.min(1, (this.stateT - (this.titleSelT || 0)) * 7);
    const lead = 1.45; const rh = Math.max(12, Math.min(20, Math.floor(avail / (main.length + lead - 1)))); let y = y0; const a0 = g.globalAlpha;
    main.forEach(({ it, i }, n) => {
      const on = i === this.sel, big = n === 0 && rh >= 13; const h = big ? Math.round(rh * lead) : rh, s = big ? 2 : 1; const k = Math.max(0, Math.min(1, this.stateT * 3 - 0.25 - n * 0.16)); const e = 1 - Math.pow(1 - k, 3);
      g.globalAlpha = a0 * e; const xx = x - Math.round((1 - e) * 14) + (on ? Math.round(5 * st) : 0), ty = y + Math.round((h - 7 * s) / 2);
      if (on) { const bw = Math.round((lw + 26) * st); for (let q = 0; q < 8; q++) ui.rect(0, y, Math.round((x + bw) * (1 - q / 8)), h - 1, 'rgba(150,20,28,0.10)'); ui.rect(sl + 6, y + 1, 2, h - 3, '#e8b060'); }
      ui.text(it.label, xx, ty, { scale: s, color: it.disabled ? '#5a564e' : (on ? '#ffffff' : (big ? COL.white : '#c9c2b2')) });
      if (it.note) ui.text(it.note, xx + ui.measure(it.label, s) + 8, ty + (big ? 4 : 0), { color: it.noteColor || COL.gold });
      g.globalAlpha = a0; this.menuRects.push({ x: 0, y, w: x + lw + 26, h, i }); y += h;
    });
    g.globalAlpha = a0 * a;
    for (let row = 0; row * per < foot.length; row++) {
      const L = foot.slice(row * per, row * per + per); const gap = Math.max(8, Math.min(18, Math.floor((room - L.reduce((p, q, n) => p + ws[row * per + n], 0)) / Math.max(1, L.length)))); let fx = x; const fy = footY + row * 13;
      L.forEach(({ it, i }, n) => { const on = i === this.sel, w = ws[row * per + n]; ui.text(it.label, fx, fy + 4, { color: on ? '#ffffff' : '#a39c8c' }); if (on) ui.rect(fx, fy + 12, Math.round((w - 1) * st), 1, '#e8b060'); this.menuRects.push({ x: fx - Math.floor(gap / 2), y: fy - (row ? 0 : 4), w: w + gap, h: two ? (row ? 17 : 17) : 21, i }); fx += w + gap; });
    }
    g.globalAlpha = a0; ui.text((TEST_BUILD ? 'TEST ' : 'V') + VERSION, W - 5 - sr, 5, { align: 'right', color: '#5a564e' });
  }

  drawPause() {
    const ui = this.ui, W = ui.w, H = ui.h; ui.veil(0.6);
    const short = H < 170; const ty = short ? 8 : Math.round(H * 0.1);
    ui.text('PAUSED', W / 2, ty, { align: 'center', scale: 2, color: COL.white });
    const where = this.inHaven ? 'THE HAVEN' : (this.level && this.level.def && this.level.def.name ? this.level.def.name.toUpperCase() : '');
    if (where) ui.text(where, W / 2, ty + 19, { align: 'center', color: COL.dim });
    const items = this.pauseItems || []; const gap = 4; const y0 = ty + 32; const h = this.menuHeight(items.length, H - 6 - y0, gap); const w = 156;
    this.menuRects = ui.buttons(items, this.sel, Math.round(W / 2 - w / 2), y0, w, h, gap);
  }

  drawSettings() {
    const ui = this.ui, W = ui.w, H = ui.h; ui.veil(0.66); const sl = Math.round(ui.safe.l), sr = Math.round(ui.safe.r);
    const items = this.setItems || []; const n = items.length; const short = H < 175;
    ui.text('SETTINGS', W / 2, 6, { align: 'center', scale: short ? 1 : 2, color: COL.white });
    const top = short ? 18 : 26; const tipH = 11; const gap = 3;
    // one column when it fits, two on a short screen or a long list (BACK under both)
    const cols = short || n * (16 + gap) - gap > H - top - tipH - 4 ? 2 : 1; const per = Math.ceil((n - 1) / cols);
    const h = this.menuHeight(per + 1, H - top - tipH - 4, gap);
    const use = W - sl - sr - 16; const cw = cols === 1 ? Math.min(250, use) : Math.min(200, Math.floor((use - 6) / 2));
    const x0 = Math.round(sl + 8 + (use - (cw * cols + (cols - 1) * 6)) / 2);
    this.menuRects = [];
    items.forEach((it, i) => {
      const back = i === n - 1; const c = back ? 0 : Math.floor(i / per), k = back ? per : i % per;
      const bw = back ? Math.min(120, cw) : cw; const bx = back ? Math.round(W / 2 - bw / 2) : x0 + c * (cw + 6), by = top + k * (h + gap);
      const r = ui.button(bx, by, bw, h, it.label, { sel: i === this.sel, align: back ? 'center' : 'left' });
      if (!back) { const vx = bx + bw - 8; ui.text('>', vx, by + Math.round((h - 7) / 2), { align: 'right', color: '#8a6a3a', shadow: false }); ui.text(it.value, vx - 10, by + Math.round((h - 7) / 2), { align: 'right', color: COL.gold, shadow: false }); if (bx + 8 + ui.measure(it.label) + 10 < vx - 16 - ui.measure(it.value) - 5) ui.text('<', vx - 16 - ui.measure(it.value), by + Math.round((h - 7) / 2), { align: 'right', color: '#8a6a3a', shadow: false }); }
      this.menuRects.push({ ...r, i });
    });
    const tip = ['SOUND EFFECTS AND MUSIC', 'MUSIC VOLUME, 0 TO 10', 'THE SCREEN SHAKES ON HEAVY BLOWS', 'BIGGER PIXELS RUN FASTER', 'THE SIZE OF THE TOUCH BUTTONS AND THE STICK', 'ON ATTACK: A READY SKILL FIRES FROM YOUR ATTACK. AUTO: ALSO ON ITS OWN', 'DAMAGE NUMBERS OVER EACH BLOW', 'THE PHONE BUZZES ON HEAVY BLOWS', 'SOFTER LIGHTNING, HITS AND BOSS FALLS', 'PLAY THE OLD ROAD AGAIN ON YOUR NEXT RUN'][this.sel] || '';
    if (tip) ui.text(fit(ui, tip, W - sl - sr - 12), W / 2, H - tipH, { align: 'center', color: COL.dim });
  }



  // Where to go next: the nearest fight not yet fought, the boss, or the way out once he falls.
  nextObjective() {
    const def = this.level.def; const h = this.world.hero; const c = (z) => ({ x: (z[0] + z[2]) / 2, z: (z[1] + z[3]) / 2 });
    const list = [];
    for (const e of this.encs || []) if (e.state === 'idle') list.push(c(e.zone));
    if (def.boss && this.bossState === 'idle') list.push(c(def.boss.zone));
    if (!list.length && def.exit && (!def.exit.requires || !def.boss || this.bossState === 'done')) list.push(c(def.exit.zone));
    let best = null, bd = 1e9; for (const p of list) { const d = Math.hypot(p.x - h.x, p.z - h.z); if (d < bd) { bd = d; best = p; } }
    return best && bd > 9 ? best : null;
  }
  drawCompass() {
    const t = this.nextObjective(); if (!t) return; const h = this.world.hero; const ui = this.ui;
    const hp = this.r.project(new THREE.Vector3(h.x, 1, h.z)), tp = this.r.project(new THREE.Vector3(t.x, 1, t.z));
    const dx = tp.x - hp.x, dy = tp.y - hp.y, d = Math.hypot(dx, dy); if (d < 1) return;
    const ux = dx / d, uy = dy / d; const cx = hp.x + ux * 20, cy = hp.y + uy * 20;
    const a = 0.35 + 0.25 * Math.sin(this.t * 4); const g = ui.g; const a0 = g.globalAlpha; g.globalAlpha = a;
    for (let k = 0; k < 4; k++) { const bx = cx - ux * k, by = cy - uy * k; ui.rect(bx - uy * k, by + ux * k, 1, 1, COL.gold); ui.rect(bx + uy * k, by - ux * k, 1, 1, COL.gold); }
    g.globalAlpha = a0;
  }

  drawControls() {
    const ui = this.ui, W = ui.w, H = ui.h; ui.veil(0.72); const sl = Math.round(ui.safe.l), sr = Math.round(ui.safe.r);
    const short = H < 175; ui.text('CONTROLS', W / 2, 6, { align: 'center', scale: short ? 1 : 2, color: COL.white });
    const rows = [['MOVE', 'WASD, ARROWS', 'LEFT THUMB', 'LEFT STICK'], ['ATTACK (HOLD)', 'J, LEFT CLICK', 'ATK', 'X'], ['DASH (MOVE SKILL)', 'SPACE, SHIFT', 'DASH', 'A'], ['ULTIMATE', 'Q, U', 'ULT', 'RB'], ['TONIC', 'R, H', 'TON', 'LB'], ['OPEN A CHEST', 'E', 'USE', 'BACK'], ['PAUSE', 'ESC, P', 'II', 'START']];
    const head = ['', 'KEYBOARD', 'TOUCH', 'GAMEPAD'];
    const widths = head.map((h, c) => Math.max(ui.measure(h), ...rows.map((r) => ui.measure(r[c]))));
    const use = W - sl - sr - 12; const gapC = Math.max(6, Math.min(16, Math.floor((use - widths.reduce((a, b) => a + b, 0)) / 3)));
    const total = widths.reduce((a, b) => a + b, 0) + gapC * 3; let x = Math.round(sl + 6 + (use - total) / 2); const xs = widths.map((w) => { const v = x; x += w + gapC; return v; });
    let y = short ? 20 : 30; const lh = short ? 10 : 11;
    head.forEach((h, c) => ui.text(h, xs[c], y, { color: COL.dim, shadow: false })); y += lh + 1;
    ui.rect(xs[0], y - 3, total, 1, '#3a2e20');
    rows.forEach((r) => { r.forEach((t, c) => ui.text(t, xs[c], y, { color: c === 0 ? COL.gold : COL.text, shadow: false })); y += lh; });
    y += 4;
    const notes = ['SKILLS FIRE FROM YOUR ATTACK WHEN THEIR BADGE GLOWS; MOVEMENT SKILLS FIRE FROM YOUR DASH.', 'LAMPS LIGHT THEMSELVES WHEN NO FOE IS NEAR.'];
    for (const n of notes) for (const l of ui.wrap(n, use)) { if (y + 7 < H - 4) ui.text(l, W / 2, y, { align: 'center', color: COL.ice, shadow: false }); y += 9; }
    if (this.stateT > 0.3 && y + 9 < H) ui.text(this.inputMode === 'touch' ? 'TAP TO GO BACK' : 'ENTER TO GO BACK', W / 2, H - 10, { align: 'center', color: '#6a6252' });
  }
}
