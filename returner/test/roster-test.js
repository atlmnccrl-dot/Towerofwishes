// The expansion's rules: the roster's actions and gauges, the bestiary's creatures, missions,
// teams and what they pay.   node test/roster-test.js [runs]
const B = require('../js/battle.js'), P = require('../js/progression.js'), W = require('../js/world.js'), R = require('../js/roster.js'), Bs = require('../js/bestiary.js');
const runs = +process.argv[2] || 20;
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) { fails++; process.exitCode = 1; } };

// ---- the tables ------------------------------------------------------------------------------
ok(Object.keys(B.PARTY).filter(id => !B.PARTY[id].guest).length === 40, '40 units');
ok(Object.keys(B.BOSSES).length === 30, '30 bosses');
ok(Object.keys(B.FOES).length === 28, '28 kinds of regular enemy');
ok(W.ORDER.length === 60 && W.REGIONS.length === 10, '10 regions, 60 missions');
{
  let bad = [];
  for (const id of W.ORDER) for (const st of W.MISSIONS[id].stages) { if (st.boss && !B.BOSSES[st.boss]) bad.push(st.boss); for (const k of st.foes || []) if (!B.FOES[k]) bad.push(k); }
  ok(!bad.length, 'every stage names creatures that exist' + (bad.length ? ': ' + bad.join(' ') : ''));
  const bosses = W.ORDER.map(id => W.MISSIONS[id].boss).filter(Boolean);
  ok(new Set(bosses).size === 30 && Object.keys(B.BOSSES).every(b => bosses.includes(b)), 'each of the 30 bosses ends exactly one mission');
  const kinds = new Set(); for (const id of W.ORDER) for (const st of W.MISSIONS[id].stages) for (const k of st.foes || []) kinds.add(k);
  ok(Object.keys(B.FOES).every(k => kinds.has(k)), 'every kind of enemy appears in a mission');
  const joins = W.ORDER.map(id => W.MISSIONS[id].joins).filter(Boolean).concat(...W.REGIONS.map(r => r.arrives || []));
  ok(new Set(joins).size === joins.length && joins.length === 37 && Object.keys(R.UNITS).every(u => joins.includes(u)), 'every unit joins once, through a mission');
  ok(Object.keys(R.UNITS).every(u => W.MISSIONS[W.ORDER.find(id => W.MISSIONS[id].joins === u)].region === R.UNITS[u].region), 'each joins in its own region');
  ok(W.ORDER.every(id => W.MISSIONS[id].stages.length >= 2 && W.MISSIONS[id].stages.length <= 4), 'every mission has 2 to 4 stages');
  for (const k in B.MOVES) { const m = B.MOVES[k]; if ((m.foe || m.boss) && Bs.MOVES[k] && !m.anim) bad.push(k); if (m.charge && !B.MOVES[m.releases]) bad.push(k + ' releases'); }
  ok(!bad.length, 'every new move has a shape; every charge releases something');
  ok(Object.keys(R.UNITS).every(u => B.OWN[u].length === 5 && B.ACTIONS[B.OWN[u][0]].menu === 'attack' && B.ACTIONS[B.OWN[u][4]].ult), 'each unit: an attack, three skills, a technique');
  ok(P.HEROES.every(h => P.TREES[h] && P.TREES[h].length === 2), 'every unit has a tree');
}

// ---- what the new effects do -------------------------------------------------------------------
const mk = (ids, o) => B.create(Object.assign({ seed: 5, foes: ['ashen_squire', 'ashen_squire'], partyIds: ids }, o));
const act = (s, id, key, target) => { const plan = B.planPlayer(s, id, key, target); let last; for (let i = 0; i < plan.hits.length; i++) last = B.applyPlayerHit(s, plan, i); const notes = B.finishPlayerAction(s, plan); return { plan, notes, last }; };
{
  let s = mk(['fenn', 'ronan', 'lys']); s.actors.ronan.hp = 100; s.actors.fenn.sp = 100;
  act(s, 'fenn', 'bandage', 'ronan'); ok(s.actors.ronan.hp === 290, 'a heal restores what it says at the reference level');
  ok(s.actors.fenn.pips === 1, 'a Warden earns a diamond by aiding');
  s.actors.ronan.inked = 2; s.actors.ronan.sealed = 2; act(s, 'fenn', 'bandage', 'ronan'); ok(!s.actors.ronan.inked && !s.actors.ronan.sealed, 'a cleanse clears ink and seals');
  s = mk(['fenn', 'ronan', 'lys']); s.actors.fenn.sp = 100;
  const d0 = B.planPlayer(s, 'ronan', 'lunge', 'ashen_squire_1').hits[0].dmg;
  act(s, 'fenn', 'rally'); const d1 = B.planPlayer(s, 'ronan', 'lunge', 'ashen_squire_1').hits[0].dmg;
  ok(d1 > d0 * 1.1 && s.actors.ronan.buff.turns === 2, 'a boost raises the party\'s damage');
  act(s, 'ronan', 'lunge', 'ashen_squire_1'); act(s, 'ronan', 'lunge', 'ashen_squire_1'); ok(!s.actors.ronan.buff, 'and wears off after its turns');
  s = mk(['bao', 'ronan', 'lys']); s.actors.bao.sp = 100; const ct0 = s.actors.ronan.ct - s.actors.lys.ct;
  for (const id of s.order) s.actors[id].ct += 50;
  const before = s.actors.ronan.ct - s.actors.ashen_squire_1.ct; act(s, 'bao', 'quick_march');
  ok(s.actors.ronan.ct - s.actors.ashen_squire_1.ct < before - 10, 'haste brings the party\'s turns sooner');
  s = mk(['odile', 'ronan']); s.actors.odile.sp = 100; act(s, 'odile', 'barbed_bolt', 'ashen_squire_1');
  const f = s.actors.ashen_squire_1, hp0 = f.hp; ok(f.burn && f.burn.name === 'Bleeding', 'a wound is left on the foe');
  const info = B.beginTurn(s, f); ok(info.burn && f.hp === hp0 - info.burn.dmg && info.burn.dmg > 0, 'and eats at it when its turn comes');
  B.beginTurn(s, f); B.beginTurn(s, f); ok(!f.burn, 'for as many turns as it says');
  s = mk(['ilsabet', 'ronan', 'lys']); s.actors.ilsabet.sp = 100; ok(B.canUse(s, 'ilsabet', 'smelling_salts') !== true, 'a revive needs someone fallen');
  s.actors.ronan.ko = true; s.actors.ronan.hp = 0; act(s, 'ilsabet', 'smelling_salts', 'ronan'); ok(!s.actors.ronan.ko && s.actors.ronan.hp > 0, 'a revive raises the fallen');
  s = mk(['kit', 'ronan']); s.actors.kit.sp = 20; act(s, 'kit', 'pickpocket', 'ashen_squire_1'); ok(s.actors.kit.sp === 38, 'Pickpocket takes SP for the user');
  s = B.create({ seed: 3, boss: 'gatekeeper', partyIds: ['odile', 'ronan', 'lys'], level: 13 });
  const g = s.actors.gatekeeper; g.burn = { turns: 2, dmg: 999999, name: 'Bleeding' }; B.beginTurn(s, g);
  ok(g.hp === Math.round(g.maxHp * 0.5) + 1 && s.phase === 1 && !s.over, 'a wound cannot end a boss\'s phase by itself');
}
// ---- the gauges ----------------------------------------------------------------------------------
{
  const hit = (s, t, d) => { const plan = { actor: s.enemies[0], key: 'x', move: {}, hits: [{ target: t, pow: 1, parry: true, dodge: true, dmg: 90 }] }; return B.applyEnemyHit(s, plan, 0, d); };
  let s = mk(['isolde', 'thessaly', 'corin', 'quill']);
  hit(s, 'isolde', 'parry'); ok(s.actors.isolde.pips === 1, 'a Blade earns on a parry');
  hit(s, 'thessaly', 'dodge'); ok(s.actors.thessaly.pips === 1, 'a Shade earns on a dodge');
  hit(s, 'corin', 'none'); ok(s.actors.corin.pips === 1, 'a Vanguard earns by being hit');
  ok(s.actors.quill.pips === 1, 'a Seer earns when a heavy blow lands on anyone');
  s = mk(['odile', 'ronan']); s.actors.ashen_squire_1.mark = 2; act(s, 'odile', 'bolt', 'ashen_squire_1'); ok(s.actors.odile.pips === 2, 'a Ranger earns more on a marked or broken foe');
  s = mk(['selene', 'ronan']); hit(s, 'selene', 'dodge'); ok(s.actors.selene.pips === 0, 'Selene\'s gauge is unchanged (her cuts alone)');
  s = mk(['corin', 'goran', 'lys']); s.actors.goran.intercept = true;
  const plan = B.planEnemy(s, 'ashen_squire_1'); ok(plan.hits.every(h => h.target === 'goran'), 'whoever steps in front takes the blows (any Vanguard)');
}
// ---- every creature fights ---------------------------------------------------------------------
const seen = new Set();
function fight(opts, seed, skill) {
  const s = B.create(Object.assign({ seed }, opts)), r = B.rng(seed * 7 + 1);
  let n = 0, p2 = false;
  while (!s.over && n++ < 900) {
    const a = B.nextActor(s); B.beginTurn(s, a); if (a.ko || s.over) continue;
    if (a.side === 'party') {
      const c = B.autoChoice(s, a.id); if (B.canUse(s, a.id, c.key) !== true) c.key = 'defend';
      const plan = B.planPlayer(s, a.id, c.key, c.target); let sh = false;
      for (let i = 0; i < plan.hits.length; i++) { const res = B.applyPlayerHit(s, plan, i); if (res.phaseShift) { B.finishPlayerAction(s, plan); B.enterPhase2(s); p2 = true; sh = true; break; } if (s.over) break; }
      if (!sh && !s.over) B.finishPlayerAction(s, plan);
    } else {
      const plan = B.planEnemy(s, a.id); seen.add(plan.key);
      for (let i = 0; i < plan.hits.length; i++) { const h = plan.hits[i]; B.applyEnemyHit(s, plan, i, r() < skill ? (h.parry && r() < 0.55 ? 'parry' : 'dodge') : 'none'); }
      B.finishEnemyAction(s, plan);
    }
    for (const x of Object.values(s.actors)) if (Number.isNaN(x.hp) || Number.isNaN(x.ct)) throw new Error('NaN');
  }
  return { s, win: s.over === 'win', timeout: !s.over, p2 };
}
{
  // a save at each mission's level, the steady way: points spent, loot worn
  const rand = B.rng(77); const p = P.fresh(); let used = new Set(), stuck = [], nop2 = [], never = [];
  for (const id of W.ORDER) {
    const M = W.MISSIONS[id];
    for (const h of P.members(p)) for (let k = 0; k < 6; k++) for (const br of P.TREES[h]) { const nd = br.nodes.find(x => !p.heroes[h].nodes.includes(x.id)); if (nd) P.learn(p, h, nd.id); }
    for (const h of P.missionParty(p, id).filter(x => p.heroes[x])) for (const sl of P.SLOTS) { const it = p.bag.filter(x => P.fits(x, sl) && !P.owner(p, x.uid)).sort((a, b) => P.power(b) - P.power(a))[0]; if (it && (!p.heroes[h].gear[sl] || P.power(it) > P.power(P.byUid(p, p.heroes[h].gear[sl])))) P.equip(p, h, sl, it.uid); }
    // the newest four take the field, so every unit is played
    P.setTeam(p, P.members(p).slice(-4));
    let wins = 0, tries = 0;
    for (let i = 0; i < M.stages.length; i++) {
      const F = P.missionFight(p, id, i);
      for (let k = 0; k < (F.boss ? runs : Math.max(2, runs >> 2)); k++) {
        const r = fight({ boss: F.boss, foes: F.foes, partyIds: F.party, party: P.partyStats(p), act: F.act, level: F.level, ease: F.ease, bossEase: F.bossEase }, k * 13 + i + 1, 0.8);
        tries++; wins += r.win; if (r.timeout) stuck.push(id + ':' + i);
        if (F.boss && k === 0) { let any = false; for (let q = 0; q < runs && !any; q++) any = fight({ boss: F.boss, partyIds: F.party, party: P.partyStats(p), act: F.act, level: F.level, bossEase: F.bossEase }, q + 500, 0.9).p2; if (!any) nop2.push(F.boss); }
      }
      F.party.forEach(h => used.add(h));
    }
    if (!wins) never.push(id);
    P.grantMission(p, id, { ko: [], turns: 1 }, rand);
  }
  ok(!stuck.length, 'no fight runs out of turns' + (stuck.length ? ': ' + [...new Set(stuck)].join(' ') : ''));
  ok(!never.length, 'every mission\'s stages can be won' + (never.length ? ': ' + never.join(' ') : ''));
  ok(!nop2.length, 'every boss reaches its second phase' + (nop2.length ? ': ' + nop2.join(' ') : ''));
  ok(P.HEROES.every(h => used.has(h)), 'all 40 units took the field');
  // every move can come up: ask each creature what it does, many times, in each phase (nobody strikes back)
  const reach = new Set();
  for (const b of Object.keys(Bs.BOSSES)) for (const ph of [1, 2]) {
    const s = B.create({ seed: 11 + ph, boss: b, partyIds: ['ronan', 'lys', 'baird', 'selene'], level: 19 });
    if (ph === 2) B.enterPhase2(s);
    for (let i = 0; i < 160; i++) { s.turn += 3; s.lastPlayerPhys = i % 2 === 0; s.actors[b].hp = s.actors[b].maxHp * 0.5; const plan = B.planEnemy(s, b); reach.add(plan.key); for (const h of Object.values(s.actors)) if (h.side === 'party') { h.sealed = 0; h.hp = h.maxHp; h.ko = false; } }
  }
  for (const k of Object.keys(Bs.FOES)) {
    const s = B.create({ seed: 5, foes: [k, k], partyIds: ['ronan', 'lys', 'baird', 'selene'], level: 19 });
    for (let i = 0; i < 60; i++) { s.actors[k + '_2'].hp = s.actors[k + '_2'].maxHp * 0.5; s.actors[k + '_2'].guardedBy = null; reach.add(B.planEnemy(s, k + '_1').key); }
  }
  const unused = Object.keys(Bs.MOVES).filter(k => !reach.has(k));
  ok(!unused.length, 'every move a creature has can come up' + (unused.length ? ' (never: ' + unused.join(' ') + ')' : ''));
  ok(p.joined.length === 40, 'by the end all 40 have joined');
  ok(p.cleared.varric && p.cleared.guardian && p.cleared.archivist && p.cleared.collector && p.cleared.unreturned, 'the rulers\' older flags are set (the Depths and the New Moon read them)');
}
// ---- missions, teams, rewards ---------------------------------------------------------------------
{
  const p = P.fresh(), rand = B.rng(9);
  ok(W.missionOpen(p, 'courtyard_1') && !W.missionOpen(p, 'courtyard_2') && !W.regionOpen(p, 'ruins'), 'a new game: only the first mission is open');
  const o = P.grantMission(p, 'courtyard_1', { ko: [], turns: 10 }, rand);
  ok(o.first && o.stars.every(Boolean) && o.newStars === 3 && o.joined[0] === 'isolde', 'the first clear: three goals, and Isolde joins');
  ok(P.team(p).includes('isolde') && p.heroes.isolde.lv === 12, 'she takes the free place in the team, at its level');
  ok(W.missionOpen(p, 'courtyard_2'), 'the next mission opens');
  const g1 = p.gold, o2 = P.grantMission(p, 'courtyard_1', { ko: ['ronan'], turns: 999 }, rand);
  ok(!o2.first && o2.xp < o.xp && o2.newStars === 0 && o2.stars[1] === false && p.stars.courtyard_1.every(Boolean), 'a replay pays less; goals once met stay met');
  for (const id of W.REGION.courtyard.missions.slice(1)) P.grantMission(p, id, { ko: [], turns: 1 }, rand);
  ok(W.regionOpen(p, 'ruins') && p.joined.includes('selene') && p.cleared.varric === 1, 'the Courtyard cleared: the Ruins open and Selene arrives');
  ok(p.joined.includes('fenn') && p.joined.includes('odile') && p.heroes.odile.lv >= 13, 'the Courtyard\'s units joined on the way');
  P.setTeam(p, ['ronan', 'isolde', 'fenn', 'odile']); const lysXp = p.heroes.lys.xp, lysLv = p.heroes.lys.lv, sel = p.heroes.selene.lv * 1e6 + p.heroes.selene.xp;
  const isoXp = p.heroes.isolde.lv * 1e6 + p.heroes.isolde.xp;
  const o3 = P.grantMission(p, 'ruins_1', { ko: [], turns: 1 }, rand);
  ok(p.joined.includes('corin') && !P.team(p).includes('corin'), 'a full team is left as it is when someone joins');
  ok(P.missionParty(p, 'ruins_6').join() === 'ronan,lys,baird,selene' && P.missionParty(p, 'ruins_5').join() === 'ronan,isolde,fenn,odile', 'a ruler built before the expansion is fought by the story\'s party; other missions by the team');
  ok(P.missionParty(p, 'throne_2').includes('varric') && P.missionParty(p, 'emberfall_6').join() === 'ronan,isolde,fenn,odile', 'Varric is a guest on the Throne; new rulers are fought by the team');
  ok(!W.regionOpen(p, 'emberfall') && !W.regionOpen(p, 'throne'), 'the five lands wait for the Archivist; the Throne for all five');
  // the bench
  const q = P.fresh(); P.grantMission(q, 'courtyard_1', { ko: [], turns: 1 }, null); P.grantMission(q, 'courtyard_2', { ko: [], turns: 1 }, null);
  P.setTeam(q, ['ronan', 'lys', 'baird', 'isolde']); const f0 = q.heroes.fenn.xp, i0 = q.heroes.isolde.xp;
  const o4 = P.grantMission(q, 'courtyard_3', { ko: [], turns: 1 }, null);
  ok(q.heroes.isolde.xp + (q.heroes.isolde.lv - 12) * 1000 > i0 && (q.heroes.fenn.xp - f0 === o4.xp / 2 || q.heroes.fenn.lv > 12), 'the bench learns half as much');
  // an older save
  const old = P.normalize({ heroes: { ronan: { lv: 19, xp: 0, points: 0, nodes: [] } }, joined: ['ronan', 'lys', 'baird', 'selene'], cleared: { varric: 1, guardian: 2, archive_1: 1 }, gold: 50 });
  ok(old.cleared.courtyard_6 === 1 && old.cleared.ruins_6 === 2 && W.regionOpen(old, 'archive') && W.missionOpen(old, 'courtyard_1') && old.team.length === 4, 'an older save: its rulers count, the regions behind them open, their missions wait to be played');
  ok(Object.keys(old.heroes).length === 40 && !old.joined.includes('isolde'), 'and nobody joins who has not been met');
  // carry-over
  const s = B.create({ seed: 1, foes: ['ashen_squire'], partyIds: ['ronan', 'lys', 'baird'] });
  s.actors.ronan.hp = 100; s.actors.lys.ko = true; s.actors.lys.hp = 0; s.actors.baird.pips = 2; s.actors.ronan.sp = 10;
  const c = B.carryOut(s);
  ok(c.ronan.hp === 100 + Math.round(387 * 0.15) && c.ronan.sp === 20 && c.lys.hp === Math.round(312 * 0.25) && c.baird.pips === 2, 'between stages: a little health and SP back, the fallen get up, the gauges stay');
  const s2 = B.create({ seed: 1, foes: ['ashen_squire'], partyIds: ['ronan', 'lys', 'baird'], carry: c });
  ok(s2.actors.ronan.hp === c.ronan.hp && !s2.actors.lys.ko && s2.actors.lys.hp === c.lys.hp && s2.actors.baird.pips === 2, 'and the next stage starts from there');
  const a = B.create({ seed: 1, foes: ['ashen_squire'], partyIds: ['ronan'], level: 12 }), b = B.create({ seed: 1, foes: ['ashen_squire'], partyIds: ['ronan'], level: 20 });
  ok(b.actors.ashen_squire_1.maxHp > a.actors.ashen_squire_1.maxHp * 1.4 && b.actors.ashen_squire_1.atk > a.actors.ashen_squire_1.atk * 1.3 && a.actors.ashen_squire_1.maxHp === 1150, 'an enemy grows with the mission\'s level, from the level it was tuned at');
}
console.log(fails ? fails + ' FAILED' : 'all passed');
