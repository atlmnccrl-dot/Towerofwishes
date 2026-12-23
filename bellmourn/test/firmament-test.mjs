// THE SEVENFOLD PRISON's rules (js/game/firmament.js, run.js): the new road, its doors, hunts, clues and gifts; and
// the old campaign, which must build exactly the maps and offers version 25 built.
// node bellmourn/test/firmament-test.mjs            (add `digest <js folder>` to print another version's digest)
import { createHash } from 'crypto';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
const JS = process.argv[2] === 'digest' && process.argv[3] ? path.resolve(process.argv[3]) : path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../js');
const J = (p) => import(pathToFileURL(path.join(JS, p)).href);
await J('game/content.js');
const RU = await J('game/run.js'), BO = await J('game/boons.js'), H = await J('game/heroes.js'); const { mulberry } = await J('game/sim.js'); const LEVELS = (await J('world/levels/index.js')).default;
RU.setPlayable((id) => !!LEVELS[id]);
let fails = 0, checks = 0; const ok = (c, m) => { checks++; if (!c) { fails++; if (fails < 20) console.log('FAIL', m); } };

// ---- the old campaign: every map of every act for 60 seeds, and 14 boon offers each, as one digest
const NOW = 1.76e12; const realNow = Date.now; Date.now = () => NOW; // (anything dated must not move the digest)
function oldRoad() {
  const h = createHash('sha256');
  for (let seed = 1; seed <= 60; seed++) {
    const meta = RU.freshMeta(); if (seed % 3) { meta.best = { act: 6, depth: 17 }; meta.allActs = true; for (const b of ['silence', 'archon', 'wheel', 'hollowmother', 'regent']) meta.codex.bosses[b] = 1; } if (seed % 4 === 0) meta.unlocked = [...H.HERO_ORDER];
    const run = RU.newRun(meta, H.HERO_ORDER[seed % H.HERO_ORDER.length], seed * 7919);
    for (let a = 0; a < 6; a++) { h.update(JSON.stringify([run.act, run.map])); if (!RU.advanceAct(run, meta)) break; }
    const R = { hero: run.hero, boons: [] }; const rng = mulberry(seed);
    for (let i = 0; i < 14; i++) { const o = BO.offerBoons(R, rng, 3); h.update(o.map((x) => x.id + x.rarity).join()); if (o[0]) BO.addBoon(R, o[i % o.length].id, o[i % o.length].rarity); }
  }
  return h.digest('hex').slice(0, 24);
}
const V25 = '85b7b304ead8b80c2437bfca';
const got = oldRoad(); if (process.argv[2] === 'digest') { console.log(got); process.exit(0); }
ok(got === V25, `the old campaign's maps and offers are not version 25's (${got})`);
Date.now = realNow;

const F = await J('game/firmament.js'); const { SEVEN } = F;
const walk = (meta, run, at) => { for (let i = 0; i < 40; i++) { if (RU.actOver(run)) return true; const nx = RU.nextNodes(run); if (!nx.length) return false; const n = nx[(at + i) % nx.length]; RU.enterNode(run, n.id); RU.completeNode(run, n.boss ? { boss: n.boss } : {}); } return false; };

// ---- the first visit: an area shows its own keeper until that keeper has fallen once
{
  let hunts = 0, duels = 0, maps = 0;
  for (let seed = 1; seed <= 300; seed++) {
    const meta = RU.freshMeta(); if (seed % 2) F.firmament(meta).seen.docks = true; const run = RU.newRun(meta, 'warden', seed * 104729, { road: SEVEN }); maps++;
    ok(run.road === SEVEN && Array.isArray(run.doors) && !run.doors.length && Array.isArray(run.gifts) && !run.gifts.length, 'a new run on the new road starts with no doors and no gifts');
    for (const n of run.map.nodes) {
      if (n.kind === 'area' || n.kind === 'boss') ok(!n.boss || n.boss === RU.AREA_BOSS[n.area], `seed ${seed}: ${n.area} shows ${n.boss}, not its own ${RU.AREA_BOSS[n.area]}, on a first visit`);
      if (n.kind === 'hunt') hunts++; if (n.kind === 'duel') duels++;
    }
    ok(run.map.nodes.some((n) => n.kind === 'hunt') === !!(seed % 2), `seed ${seed}: the hunt is on the map exactly when the Docks have been seen`);
    // every node can be reached, and every node leads to the end
    const seen = new Set(run.map.start); const q = [...seen]; while (q.length) { const id = q.pop(); const n = run.map.nodes.find((x) => x.id === id); for (const k of n.next) if (!seen.has(k)) { seen.add(k); q.push(k); } }
    ok(seen.size === run.map.nodes.length, `seed ${seed}: ${run.map.nodes.length - seen.size} nodes cannot be reached`); ok(run.map.nodes.every((n) => n.kind === 'boss' || n.next.length), `seed ${seed}: a dead end`);
    ok(walk(meta, run, seed), `seed ${seed}: the city can be walked to its end`);
    // the first door nobody has opened is the one that lights
    ok(RU.advanceAct(run, meta) && run.doors[0] === 'firstname' && run.map.seven, `seed ${seed}: the first door opens`); const last = run.map.nodes.filter((n) => n.kind === 'boss'); ok(last.length === 1 && last[0].area === 'firstname' && last[0].boss === 'athoth', `seed ${seed}: Athoth stands behind it`);
    ok(walk(meta, run, seed + 1), `seed ${seed}: the door's road can be walked`); ok(!RU.advanceAct(run, meta) && RU.roadEnd(run, meta) === SEVEN, `seed ${seed}: with one door built, the road ends there and says so`);
  }
  ok(duels > maps * 0.3 && duels < maps * 0.7, `the duel comes on about half of the maps (${duels}/${maps})`); console.log(`new road: ${maps} maps, ${hunts} hunts, ${duels} duels`);
}
// ---- the keepers and those who wait behind them
{
  const meta = RU.freshMeta(); const run = RU.newRun(meta, 'warden', 5, { road: SEVEN });
  ok(F.roadBoss('gaoler', ['ronin', 'kingcrab'], meta, run, 3) === 'gaoler', 'own keeper first'); meta.codex.bosses.gaoler = 1;
  ok(F.roadBoss('gaoler', ['tallow'], meta, run, 0) === 'tallow', 'then others may turn up'); ok(F.roadBoss('gaoler', ['ronin', 'kingcrab', 'chancellor'], meta, run, 1) === 'gaoler', 'those with a place of their own never stand in');
  ok(!F.unmet(meta, run, 'gaoler') && F.unmet(meta, run, 'harbormaster'), 'the map marks only who has not been met');
}
// ---- the name is hidden until it is won; the gift comes with it; nothing is lost with the run
{
  const meta = RU.freshMeta(); const D = { type: 'athoth' }; const run = RU.newRun(meta, 'warden', 9, { road: SEVEN });
  ok(F.bossName(meta, D).name === 'THE FIRST SHEPHERD' && !/ATHOTH/.test(JSON.stringify(F.bossName(meta, D))), 'before the win only the title is shown'); ok(!F.giftsOf(meta).length, 'no gift before the win');
  ok(F.bankFall(meta, 'athoth') === true && F.bankFall(meta, 'athoth') === false, 'only the first fall is the first'); ok(F.bossName(meta, D).name === 'ATHOTH', 'after the win, the name');
  ok(RU.newRun(meta, 'warden', 10, { road: SEVEN }).gifts.join() === 'voice', 'the next run on the new road carries First Voice'); ok(!('gifts' in RU.newRun(meta, 'warden', 10)), 'the old campaign never carries it');
  const kept = RU.upgradeMeta(JSON.parse(JSON.stringify(meta))); ok(F.authorityBeaten(kept, 'athoth'), 'a fallen Authority survives saving and loading');
  ok(F.nextDoor(run, meta) === 'firstname', 'a door once opened may be walked again');
}
// ---- clues: each is found once, each points at someone, each can be found
{
  const meta = RU.freshMeta(); const EV = (await J('game/events.js')).EVENTS; const evs = new Set(Object.values(EV).map((e) => e.id));
  for (const id of F.CLUE_ORDER) { const c = F.CLUES[id]; ok(F.AUTHORITIES[c.for] && F.CLUE_KIND[c.kind] && c.title && c.text, `clue ${id} is whole`); ok(!/ATHOTH/.test(c.title + c.text), `clue ${id} gives the name away`);
    ok(c.at.boss ? !!Object.values(RU.AREA_BOSS).includes(c.at.boss) || Object.values(F.HUNTS).some((h) => h.boss === c.at.boss) : c.at.area ? !!LEVELS[c.at.area] : evs.has(c.at.event), `clue ${id} can be found somewhere`);
    ok(F.findClues(meta, c.at).includes(id) && !F.findClues(meta, c.at).length && F.clueKnown(meta, id), `clue ${id} is found once`); }
}
// ---- old places met early: every room, gate and kind of foe, without the crowd
{
  const count = (d) => d.encounters.reduce((n, e) => n + e.waves.reduce((m, w) => m + w.foes.length, 0), 0);
  for (const D of Object.values(F.DOORS)) for (const a of D.pool) { const L = LEVELS[a], own = L.tier ?? RU.AREA_TIER[a]; for (const tier of D.tiers.rows) { const d = F.thinned({ ...L, tier }, own);
    ok(d.encounters.length === L.encounters.length && d.encounters.every((e, i) => e.id === L.encounters[i].id && e.gates === L.encounters[i].gates && e.opens === L.encounters[i].opens && e.waves.length && e.waves.every((w) => w.foes.length)), `${a}: every room keeps its fight and its gates`);
    ok(count(d) >= 24 && count(d) <= 42, `${a}: ${count(d)} foes in its rooms (${count(L)} as built)`); const kinds = (x) => new Set(x.encounters.flatMap((e) => e.waves.flatMap((w) => w.foes.map((f) => f.t)))); ok(kinds(d).size >= kinds(L).size - 1, `${a}: its kinds of foe are still met`); console.log(`${a}: ${count(L)} foes in its rooms, ${count(d)} behind this door`); } ok(F.thinned(L, own) === L && !L.early, `${a}: untouched at its own depth`); { const d = F.thinned({ ...L, tier: 9 }, own); ok(d.early && d.minibosses.length <= 2 && !d.minibosses.some((m) => m.from === 'act3') && (L.minibosses || []).every((m) => m), `${a}: fewer returning bosses`); } }
  ok(F.thinned({ ...LEVELS.frostmarch, tier: 8 }, 8).encounters === LEVELS.frostmarch.encounters, 'an area of Act II is not thinned');
}
// ---- the hunts
for (const Hn of Object.values(F.HUNTS)) { const L = LEVELS[Hn.area]; ok(L, `${Hn.id}: its place is built`); const d = F.huntDef(L, { hunt: Hn.id }); ok(d.boss && d.start, `${Hn.id}: a boss and somewhere to stand`); ok(L.foes === LEVELS[Hn.area].foes, `${Hn.id}: the area itself is untouched`); }
console.log(fails ? `${fails} of ${checks} checks FAIL` : `all ${checks} checks pass`); process.exit(fails ? 1 : 0);
