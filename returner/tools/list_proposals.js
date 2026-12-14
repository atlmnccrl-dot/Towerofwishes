// Writes docs/PROPOSALS.md: everything built for the expansion that the author has not yet approved
// by name or number, read straight from the game's own tables.   node tools/list_proposals.js
const fs = require('fs'), path = require('path');
const B = require('../js/battle.js'), R = require('../js/roster.js'), Be = require('../js/bestiary.js'), W = require('../js/world.js'), P = require('../js/progression.js');
const L = [];
const say = s => L.push(s);
say('# Skybreaker — proposals awaiting the author');
say('');
say('Approved on 2026-12-13 (docs/EXPANSION.md): the ten regions, the 30 bosses, the 40 units with their roles and regions, the enemy kinds, six multistage missions a region, and Mastery, Awakening and Bonds.');
say('');
say('**Everything below was built so the game can be played, and is a proposal until the author says yes**: every action, technique and gauge name, every enemy move name, every number, every line-up and the rules listed first. Nothing here is story canon. No dialogue has been written into the game: scenes show names and action only.');
say('');
say('## Rules proposed');
for (const r of [
  'A mission is 2 to 4 stages fought back to back. Between stages the living recover ' + B.REST.hp * 100 + '% health and ' + B.REST.sp * 100 + '% SP; the fallen get up at ' + B.REST.risen * 100 + '%; gauges are kept. Losing costs nothing: retry the stage as you arrived at it.',
  'Four fight at a time (the team). Those left behind earn half experience; Ronan, Lys, Baird and Selene always earn it in full, because the rulers built before the expansion (Varric, the Guardian, the Archivist, the Collector, the Unreturned) are fought by the story’s own party.',
  'Varric fights beside the party through the whole Moon-Throne.',
  'A mission opens when the one before it is cleared. The Ruins open after the Courtyard, the Archive after the Ruins, the five lands after the Archive (in any order), the Moon-Throne after all five, Inside the Moon after the Throne.',
  'Three goals a mission: clear it; nobody falls; within a number of turns. Each goal first met pays ' + P.MISSION.starGold * 100 + '% of the mission’s gold; the third also pays a piece of gear. A replay pays ' + P.MISSION.replayXp * 100 + '% experience and ' + P.MISSION.replayGold * 100 + '% gold.',
  'Missions have numbers, not names (names would be new story text).',
  'Six roles, each filling its gauge its own way: ' + Object.entries(R.ROLE).map(([k, v]) => v.name + ' (' + R.PIP_RULE[v.pipOn] + ')').join(', ') + '.',
  'A wound (Burning, Bleeding, Poisoned) can fell a regular enemy but never ends a boss’s phase or life.',
  'Heals and barriers grow with the caster. Enemies grow with the mission’s level.',
  'The Merchant’s choice about Skybreaker is asked at Varric’s mission (Courtyard, mission 6).',
  'Mastery: a skill or technique reaches rank I, II and III after ' + B.GROWTH.rank.join(', ') + ' uses in won missions. I: +' + Math.round((B.GROWTH.pow - 1) * 100) + '% power; II: ' + Math.round((1 - B.GROWTH.cost) * 100) + '% less SP; III: +' + Math.round((B.GROWTH.brk - 1) * 100) + '% Break (or +' + Math.round((B.GROWTH.aid - 1) * 100) + '% healing and shields).',
  'Awakening: a boss leaves a Memory (a region’s ruler two, the first time; a replay, one half the time). Awakening a hero costs ' + P.AWAKE.cost.join(', ') + ' Memories. I: +' + P.AWAKE.stat * 100 + '% health, attack, magic and defence; II: +' + P.AWAKE.spd + ' speed and a gauge pip at the start of each fight; III: the technique +' + Math.round((B.GROWTH.awakeTech - 1) * 100) + '%.',
  'Bonds: two heroes who win ' + B.GROWTH.bond.at + ' missions together bond and get a combination: the partner opens with a bolt, the hero strikes twice (' + B.GROWTH.bond.sp + ' SP and ' + B.GROWTH.bond.partnerSp + ' SP from the partner). Its name is “Bond: <partner>”. Pairs that already have a combination of their own (the story’s four) keep theirs.',
]) say('- ' + r);
say('');
say('## The regions and their missions');
for (const Rg of W.REGIONS) {
  say(''); say('### ' + Rg.name + '  (levels ' + Rg.lv[0] + '–' + Rg.lv[1] + ')');
  say(''); say('| Mission | Lv | Stages | Joins after | Turn goal | XP / gold |'); say('|---|---|---|---|---|---|');
  for (const id of Rg.missions) { const M = W.MISSIONS[id], rw = P.missionReward(id);
    say('| ' + M.n + ' | ' + M.lv + ' | ' + M.stages.map(s => s.boss ? '**' + B.BOSSES[s.boss].name + '**' : s.foes.map(k => B.FOES[k].name).join(', ')).join(' → ') + ' | ' + (M.joins ? B.PARTY[M.joins].name : '') + ' | ' + M.turns + ' | ' + rw.xp + ' / ' + rw.gold + ' |'); }
}
say(''); say('## The units: gauge names and actions');
for (const [id, u] of Object.entries(R.UNITS)) {
  say(''); say('### ' + u.name + ' — ' + u.roleName + ' (' + W.REGION[u.region].name + ')');
  say('Gauge: **' + u.pipName + '**. HP ' + u.hp + ', SP ' + u.maxSp + ', ATK ' + u.atk + ', MAG ' + u.mag + ', DEF ' + u.def + ', SPD ' + u.spd + ' at level 12.');
  say('');
  for (const k of B.OWN[id]) { const a = B.ACTIONS[k]; say('- **' + a.name + '**' + (a.pipCost ? ' (technique)' : a.sp ? ' (' + a.sp + ' SP)' : '') + ': ' + (a.desc || []).join(' ').replace(/[{}]/g, '')); }
}
say(''); say('## The new bosses and their moves');
for (const [id, D] of Object.entries(Be.BOSSES)) {
  say(''); say('### ' + D.name + (D.title2 && D.title2 !== D.name ? ' → ' + D.title2 : '') + '  (' + W.REGION[D.region].name + ')');
  const ms = Object.entries(Be.MOVES).filter(([, m]) => m.boss === id);
  for (const [, m] of ms) say('- **' + m.name + '**' + (m.phase === 2 ? ' (second phase)' : '') + ': ' + (m.tell || ''));
}
say(''); say('## The new enemies and their moves');
for (const [id, D] of Object.entries(Be.FOES)) {
  say(''); say('### ' + D.name);
  for (const [, m] of Object.entries(Be.MOVES).filter(([, m]) => m.foe === id)) say('- **' + m.name + '**: ' + (m.tell || ''));
}
say(''); say('## Art notes for the author');
say('- Every unit, enemy and boss is drawn by the forge (tools/forge) as real PNG sheets in assets/units. No image generator was used.');
say('- The Echo of the King’s face, the Banner Shade’s mark, the Ashen Squire’s shield and other small motifs are the artists’ own designs: proposals.');
fs.writeFileSync(path.join(__dirname, '..', 'docs', 'PROPOSALS.md'), L.join('\n') + '\n');
console.log('wrote docs/PROPOSALS.md, ' + L.length + ' lines');
