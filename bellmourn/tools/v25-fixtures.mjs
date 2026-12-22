// Profiles written by version 25's own code, for the transition's save tests (docs/transition/LEGACY_MIGRATION.md).
//   node tools/v25-fixtures.mjs          -> writes test/fixtures/v25.mjs   (run it at the v25 checkpoint only)
//   node tools/v25-fixtures.mjs check    -> loads each one with the current code and reports anything lost
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'); const J = (p) => import(path.join(ROOT, 'js', p)); const FILE = path.join(ROOT, 'test/fixtures/v25.mjs');
await J('game/content.js'); const RU = await J('game/run.js'), H = await J('game/heroes.js'), CH = await J('game/challenges.js'); const L = (await J('world/levels/index.js')).default; RU.setPlayable((id) => !!L[id]);
if (process.argv[2] !== 'check') {
  const all = {}; const put = (n, o) => { all[n] = JSON.parse(JSON.stringify(o)); };
  // walk a run node by node, as the game does, until `stop(run)`
  const walk = (meta, hero, seed, stop) => { const run = RU.newRun(meta, hero, seed); run.hp = 180; run.maxHp = 220; run.tonics = 2; for (let i = 0; i < 60 && !stop(run); i++) { if (RU.actOver(run)) { if (!RU.advanceAct(run, meta)) break; continue; } const nx = RU.nextNodes(run); if (!nx.length) break; const n = nx[i % nx.length]; RU.enterNode(run, n.id); if (stop(run)) break; RU.completeNode(run, n.kind === 'area' || n.kind === 'boss' ? { boss: RU.AREA_BOSS[n.area] || null } : {}); } return run; };
  const tut = (m) => { m.story.seen.tutorial = true; m.story.seen.crow = true; m.story.seen.opening = true; return m; };
  put('fresh', { meta: RU.freshMeta(), run: null });
  { const m = tut(RU.freshMeta()); put('city-in-progress', { meta: m, run: walk(m, 'warden', 101, (r) => r.stats.areas.length >= 2) }); }
  { const m = tut(RU.freshMeta()); m.runs = 9; m.best = { act: 3, depth: 11 }; for (const b of ['gaoler', 'tallow', 'silence', 'archon', 'frostgiant']) m.codex.bosses[b] = 2; put('act3-in-progress', { meta: m, run: walk(m, 'huntress', 202, (r) => r.act >= 3 && !!r.at) }); }
  { const m = tut(RU.freshMeta()); m.runs = 40; m.unlocked = [...H.HERO_ORDER]; for (const h of H.HERO_ORDER) m.mastery[h] = { xp: 1500, level: RU.masteryLevel(1500), talents: [RU.TALENTS[h][0].id] }; m.done = CH.CHALLENGES.slice(0, 20).map((c) => c.id); for (const c of m.done) m.challenges[c] = (CH.CHALLENGES.find((x) => x.id === c).need || 1); m.friends = ['huntress', 'bellbreaker']; put('all-wardens', { meta: m, run: null }); }
  { const m = tut(RU.freshMeta()); m.runs = 22; m.codex.bosses = { silence: 3, regent: 2, carillonneur: 1, chancellor: 1 }; m.expedition = { carillon: { tries: 4, cleared: 1 }, vault: { tries: 2, cleared: 1 } }; put('expeditions', { meta: m, run: null }); }
  { const m = tut(RU.freshMeta()); m.runs = 90; m.unlocked = [...H.HERO_ORDER]; m.best = { act: 6, depth: 17 }; for (const b of Object.values(RU.AREA_BOSS)) if (b) m.codex.bosses[b] = 4; for (const e of H.ECHO_ORDER) m.codex.echoes[e] = true; m.codex.endings = ['dawn', 'silence', 'song']; m.tolls = { max: 7, clear: 6 }; m.toll = 5; for (const s of ['recruit.kestrel', 'recruit.ash', 'recruit.hollis', 'recruit.wren', 'belfry.bell', 'act1.end', 'archon.post', 'wheel.post', 'seraph.post', 'firstfounder.post', 'road.short', 'ngplus']) m.story.seen[s] = true; m.done = CH.CHALLENGES.map((c) => c.id); put('everything', { meta: m, run: null }); }
  put('old-v2-save', { v2: { unlocked: ['warden', 'huntress', 'kestrel'], heroes: { warden: { level: 9 }, huntress: { level: 4 } }, bosses: { gate: true, market: true, belfry: true }, seen: { 'recruit.kestrel': 1 }, echoes: ['gaoler', 'silence'], endings: ['dawn'], embers: 900, bestiary: { hushed: 40 }, tutorial: true } });
  fs.mkdirSync(path.dirname(FILE), { recursive: true }); fs.writeFileSync(FILE, '// Written by tools/v25-fixtures.mjs with version 25\'s own code. Do not edit by hand, and do not regenerate with a later build.\nexport default ' + JSON.stringify(all, null, 1) + ';\n');
}
const SAVED = (await import(FILE)).default;
// every field of a profile must come back from the loader; fields the loader does not know must survive too
let bad = 0; const has = (a, b, at) => { for (const k of Object.keys(a || {})) { const x = a[k], y = b && b[k]; if (x && typeof x === 'object' && !Array.isArray(x)) has(x, y, at + '.' + k); else if (JSON.stringify(x) !== JSON.stringify(y)) { bad++; console.log('LOST', at + '.' + k, JSON.stringify(x), '->', JSON.stringify(y)); } } };
for (const n of Object.keys(SAVED).sort()) {
  const o = SAVED[n]; if (o.v2) { const m = RU.migrateSave(o.v2); const ok = m.unlocked.includes('kestrel') && m.codex.bosses.silence && m.codex.endings.includes('dawn') && m.migrated === 2; if (!ok) bad++; console.log(ok ? 'ok  ' : 'BAD ', n); continue; }
  const before = bad; const m = RU.upgradeMeta(JSON.parse(JSON.stringify({ ...o.meta, firmament: { athoth: 1 } }))); has({ ...o.meta, firmament: { athoth: 1 } }, m, n); if (o.run) { if (o.run.v !== RU.RUN_VERSION || !RU.currentNode(o.run)) { bad++; console.log('BAD run', n); } else for (const x of o.run.map.nodes) if (x.area && !L[x.area]) { bad++; console.log('BAD map', x.area); } }
  console.log(bad === before ? 'ok  ' : 'BAD ', n, o.run ? 'act ' + o.run.act + ', at ' + o.run.at : '');
}
console.log(bad ? bad + ' LOST' : 'nothing lost'); process.exit(bad ? 1 : 0);
