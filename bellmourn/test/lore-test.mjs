// The content preservation and lore coverage check (docs/lore/): nothing the 15 December 2026 audit counted may
// go missing, and every creature, boss, warden and codex link must have its story.   node test/lore-test.mjs
import path from 'path';
import { fileURLToPath } from 'url';
import { inventory } from '../tools/inventory.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const base = (await import(path.join(ROOT, 'docs/lore/baseline-2026-12-15.mjs'))).default;
const I = await inventory(); const now = I.ids;
const L = await import('../js/game/lore.js');
const Q = await import('../js/game/quests.js');
const { ROAD_PAGES } = await import('../js/game/firmament.js');
let fails = 0, checks = 0; const ok = (c, m) => { checks++; if (!c) { fails++; console.log('FAIL', m); } };

// 1. preservation: every baseline id is still registered
for (const k of ['heroes', 'foes', 'bosses', 'levels', 'events', 'quests', 'questSteps', 'boons', 'resonances', 'weapons', 'abilities', 'ults', 'relics', 'echoes', 'curses', 'lore', 'memories', 'challenges', 'scenes', 'allies'])
  for (const id of base[k]) ok(now[k].includes(id), `${k}: ${id} is missing`);
for (const k of ['variants', 'talents', 'looks', 'miniPools']) for (const [g, list] of Object.entries(base[k])) for (const id of list) ok((now[k][g] || []).includes(id), `${k}.${g}: ${id} is missing`);
for (const [a, b] of Object.entries(base.areaBoss)) ok(now.areaBoss[a] === b, `area ${a} no longer ends with ${b}`);
ok(now.tolls >= base.tolls, 'fewer tolls'); ok(now.rival.maxRank === base.rival.maxRank, 'rival ranks changed');
ok(I.H.ECHO_ORDER.length >= 14, 'fewer than 14 echoes');

// 2. coverage: every creature has an origin, every boss a story, every warden a memory, armour names and a quest
for (const f of now.foes) ok(L.ORIGINS[f], `foe ${f} has no origin`);
for (const b of now.bosses) ok(L.BOSS_LORE[b], `boss ${b} has no story`);
for (const h of now.heroes) {
  ok(I.EV.MEMORIES[h], `warden ${h} has no memory`);
  ok(I.H.ARMOR_NAMES[h] && I.H.ARMOR_NAMES[h].length >= 4, `warden ${h} has no armour names`);
  ok(Object.values(Q.QUESTS).some((q) => q.hero === h), `warden ${h} has no quest`);
}
// 3. links: every page a boss, event or the rival adds exists; every id named exists
const LORE = I.EV.LORE;
for (const [e, pg] of Object.entries(L.EVENT_LORE)) { ok(I.EV.EVENTS[e], `EVENT_LORE: no event ${e}`); ok(LORE[pg], `EVENT_LORE: no page ${pg}`); }
for (const [b, pgs] of Object.entries(L.BOSS_PAGES)) { ok(now.bosses.includes(b), `BOSS_PAGES: no boss ${b}`); for (const pg of pgs) ok(LORE[pg], `BOSS_PAGES: no page ${pg}`); }
ok(LORE[L.RIVAL_PAGE], 'the rival page is missing');
for (const b of Object.keys(L.RETURN_LINES)) ok(now.bosses.includes(b), `RETURN_LINES: no boss ${b}`);
ok(L.RIVAL_LINES.length === I.RV.RIVAL.maxRank, 'one rival line per rank');
// every page can be found somewhere (an event, a boss, the rival, or a random lore event)
const fromChoices = Object.values(I.EV.EVENTS).flatMap((e) => e.choices.flatMap((c) => [c.do, ...(c.roll || [])].map((o) => o && o.changes && o.changes.lore))).filter((x) => x && x !== 'random');
const reach = new Set([...Object.values(L.EVENT_LORE), ...Object.values(L.BOSS_PAGES).flat(), L.RIVAL_PAGE, ...ROAD_PAGES, ...fromChoices]);
for (const pg of Object.keys(LORE)) ok(reach.has(pg) || base.lore.includes(pg), `page ${pg} cannot be found`);
// 4. text fits the 5x7 font
for (const [id, p] of Object.entries(LORE)) ok(String(p.text).length <= 200 && String(p.title).length <= 30, `page ${id} is too long`);
for (const [id, o] of Object.entries(L.ORIGINS)) ok(o.text.length <= 110, `origin ${id} is too long`);
for (const [id, t] of Object.entries(L.BOSS_LORE)) ok(t.length <= 150, `boss story ${id} is too long`);
for (const t of [...Object.values(L.RETURN_LINES), ...L.RIVAL_LINES]) ok(t.length <= 80 && t === t.toUpperCase(), `line too long or not upper case: ${t}`);

// the Gilded Vault (an expedition): its route ends at the Chancellor, its keepers are registered and told of
{
  const R = await import('../js/game/run.js'); const U = await import('../js/game/units.js'); const B2 = await import('../js/game/bosses2.js'); const L = await import('../js/game/lore.js');
  const X = R.EXPEDITIONS.vault; ok(X && X.act === 8 && R.ACTS[8], 'the vault is an expedition with its own act');
  const m = R.buildMap(7, 8, {}, { seed: 7 }); const boss = m.nodes.find((n) => n.kind === 'boss');
  ok(m.nodes[0].area === 'counting' && boss && boss.area === 'treasury' && boss.boss === 'chancellor', 'the vault runs from the Counting Halls to the Chancellor');
  ok(B2.BOSSES2.chancellor && R.AREA_NAMES.counting && R.AREA_NAMES.treasury, 'the vault\'s names and boss are registered');
  for (const t of ['collector', 'tallyclerk']) ok(U.UNITS[t] && L.ORIGINS[t], `${t}: registered, with an origin`);
  ok(R.EXPEDITIONS.carillon.act === R.EXPEDITION_ACT, 'the Carillon keeps act 7');
}
console.log(fails ? `${fails} of ${checks} lore checks FAIL` : `all ${checks} lore checks pass`);
process.exit(fails ? 1 : 0);
