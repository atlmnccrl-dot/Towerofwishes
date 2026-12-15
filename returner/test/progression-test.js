// Progression rules: levels, skill points, the tree, rewards, the shop, and battles using the stats.
// node test/progression-test.js
const B = require('../js/battle.js');
const P = require('../js/progression.js');
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };

const p = P.fresh();
const s0 = P.heroStats(p, 'ronan');
ok(s0.lv === 12 && s0.hp === Math.round(B.PARTY.ronan.hp * P.RANK_STAT(1)) && s0.atk === Math.round(B.PARTY.ronan.atk * P.RANK_STAT(1)), 'a fresh save: a one-star Ronan fights at the reference stats less his rank');
// star ranks: one starter chosen, ranks climb with Awakening up to five
{ const q = P.fresh('lys');
  ok(q.starter === 'lys' && q.joined.join() === 'lys' && q.team.join() === 'lys', 'a new game begins with the chosen starter alone');
  ok(P.normalize(JSON.parse(JSON.stringify(q))).joined.join() === 'lys', 'a saved one-starter game stays one starter');
  ok(P.rankStars(q, 'lys') === 1 && P.awakeMax('lys') === 4 && P.awakeMax('selene') === 1 && P.awakeMax('varric') === 0, 'starters at one star can rank up four times; Selene once; Varric not at all');
  q.memories = 99; let n = 0; while (P.awaken(q, 'lys')) n++;
  ok(n === 4 && P.rankStars(q, 'lys') === 5, 'Lys ranks up to five stars (' + n + ' steps)');
  ok(P.heroStats(q, 'lys').mag > P.heroStats(P.fresh('lys'), 'lys').mag * 1.2, 'a five-star Lys is clearly stronger than a one-star Lys');
  const old = P.normalize({ heroes: {}, joined: ['ronan'] });
  ok(['ronan', 'lys', 'baird'].every(id => old.joined.includes(id)), 'a save from before keeps all three starters'); }
const r = P.grant(p, 'varric', ['lys']);
ok(p.heroes.ronan.lv === 15 && p.heroes.ronan.points === 3, 'Varric win: Ronan 12 → 15, 3 points (' + p.heroes.ronan.lv + ')');
ok(p.heroes.lys.lv < p.heroes.ronan.lv, 'a fallen hero learns less (Lys ' + p.heroes.lys.lv + ')');
ok(p.gold === 600 && r.levels.ronan, 'gold and level-up report');
ok(P.canLearn(p, 'ronan', 'r_atk2') === 'locked', 'second node needs the first');
ok(P.learn(p, 'ronan', 'r_atk1') && P.learn(p, 'ronan', 'r_atk2') && P.learn(p, 'ronan', 'r_brk'), 'learn a branch');
ok(P.canLearn(p, 'ronan', 'r_spd') === 'no points', 'out of points');
const s1 = P.heroStats(p, 'ronan');
ok(s1.atk > s0.atk * 1.2 && s1.brkMul === 1.15 && s1.hp > s0.hp, 'stats grow: atk ' + s0.atk + ' → ' + s1.atk);
ok(P.buy(p, 'tonic', 2) && p.items.tonic === 5 && p.gold === 480, 'buy two tonics');
ok(!P.buy(p, 'phoenix', 3), 'cannot overspend');
const old = P.normalize({ gold: 5 });
ok(old.heroes.baird.lv === 12 && old.items.ether === 2, 'older saves are filled in');
// a battle built from the stats uses them
const st = B.create({ seed: 3, party: P.partyStats(p), items: p.items });
ok(st.actors.ronan.atk === s1.atk && st.actors.ronan.brkMul === 1.15 && st.items.tonic === 5, 'battle takes party stats and items');
// stronger party wins more (auto play, no defence)
function winRate(party) {
  let w = 0;
  for (let seed = 1; seed <= 120; seed++) {
    const s = B.create({ seed, party });
    let g = 0;
    while (!s.over && g++ < 600) {
      const a = B.nextActor(s); B.beginTurn(s, a);
      if (a.side === 'party') {
        const c = B.autoChoice(s, a.id); if (B.canUse(s, a.id, c.key) !== true) c.key = 'defend';
        const plan = B.planPlayer(s, a.id, c.key, c.target);
        for (let i = 0; i < plan.hits.length; i++) { const res = B.applyPlayerHit(s, plan, i); if (res.phaseShift) { B.finishPlayerAction(s, plan); B.enterPhase2(s); plan.done = true; break; } if (s.over) break; }
        if (!plan.done && !s.over) B.finishPlayerAction(s, plan);
      } else {
        const plan = B.planEnemy(s);
        for (let i = 0; i < plan.hits.length; i++) { B.applyEnemyHit(s, plan, i, 'none'); if (s.over) break; }
        if (!s.over) B.finishEnemyAction(s, plan);
      }
    }
    if (s.over === 'win') w++;
  }
  return w / 120;
}
const base = winRate(undefined), lv15 = winRate(P.partyStats(p));
ok(lv15 > base, 'levelled party wins more with no defence: ' + Math.round(base * 100) + '% → ' + Math.round(lv15 * 100) + '%');

// gear: loot, equip, sets, upgrades, salvage
{
  const q = P.fresh(); let x = 3; const rand = () => (x = (x * 16807) % 2147483647) / 2147483647;
  const st0 = P.heroStats(q, 'ronan');
  const blade = P.rollItem(q, rand, 20, 0, 'oath_blade');
  ok(q.bag.length === 1 && blade.ilvl === 20 && P.RARITY[blade.rarity], 'a drop goes in the bag (' + blade.rarity + ')');
  ok(!P.equip(q, 'ronan', 'armour', blade.uid) && P.equip(q, 'ronan', 'weapon', blade.uid), 'a blade fits the weapon slot only');
  const st1 = P.heroStats(q, 'ronan');
  ok(st1.atk > st0.atk, 'the blade adds attack: ' + st0.atk + ' → ' + st1.atk);
  ok(P.equip(q, 'lys', 'weapon', blade.uid) && q.heroes.ronan.gear.weapon === null, 'one hero wears a piece at a time');
  const mail = P.rollItem(q, rand, 20, 0, 'oath_mail');
  P.equip(q, 'lys', 'armour', mail.uid);
  ok(P.gearStats(q, 'lys').pct.atk === 0.08, 'two Crimson Oath pieces: Attack +8%');
  const c1 = P.rollItem(q, rand, 20, 0, 'oath_sigil'), c2 = P.rollItem(q, rand, 20, 0, 'oath_sigil');
  ok(P.equip(q, 'lys', 'charm1', c1.uid) && P.equip(q, 'lys', 'charm2', c2.uid), 'two charms');
  const g4 = P.gearStats(q, 'lys');
  ok(g4.pct.brk === 0.25 && Math.abs(g4.pct.atk - 0.14) < 1e-9, 'four pieces: Break +25%, Attack +14% in all');
  q.gold = 0; ok(!P.upgrade(q, blade.uid), 'no gold, no upgrade');
  q.gold = 10000; const a0 = P.itemStats(blade).atk;
  ok(P.upgrade(q, blade.uid) && blade.up === 1 && P.itemStats(blade).atk > a0, 'an upgrade adds 10%');
  for (let i = 0; i < 20; i++) P.upgrade(q, blade.uid);
  ok(blade.up === P.MAX_UP, 'upgrades stop at +' + P.MAX_UP);
  ok(P.salvage(q, blade.uid) === 0, 'a worn piece cannot be sold');
  const spare = P.rollItem(q, rand, 20, 0); const g0 = q.gold;
  ok(P.salvage(q, spare.uid) > 0 && q.gold > g0 && !P.byUid(q, spare.uid), 'salvage sells a spare piece');
  for (let i = 0; i < P.BAG_MAX + 5; i++) P.rollItem(q, rand, 10, 0);
  ok(q.bag.length <= P.BAG_MAX && P.byUid(q, blade.uid), 'a full bag sells its weakest spare, never a worn piece');
  const n = P.normalize(JSON.parse(JSON.stringify(q)));
  ok(n.heroes.lys.gear.weapon === blade.uid && n.bag.length === q.bag.length, 'gear survives a save and load');
  // loot luck: legendary pieces are rare at no luck, common with a lot
  const count = luck => { const z = P.fresh(); let k = 0; for (let i = 0; i < 2000; i++) { if (P.rollItem(z, rand, 10, luck).rarity === 'legendary') k++; z.bag.length = 0; } return k; };
  const l0 = count(0), l2 = count(1.5);
  ok(l0 < 60 && l2 > l0 * 3, 'luck shifts the odds: ' + l0 + ' → ' + l2 + ' legendaries in 2000');
}

// the Moonwell Depths: floors, Echoes, farming
{
  const q = P.fresh(); let x = 5; const rand = () => (x = (x * 16807) % 2147483647) / 2147483647;
  ok(!P.depthOpen(q), 'the Depths are sealed at first');
  P.grant(q, 'varric', []); P.join(q, 'selene'); P.grant(q, 'guardian', []);
  ok(P.depthOpen(q), 'open once the Guardian falls');
  const f1 = P.depthFight(q), f9 = P.depthFight(q, 9);
  ok(f1.foes.length >= 2 && f1.foes.every(k => P.DEPTH_KINDS.slice(0, 4).includes(k)), 'floor 1: the Archive’s own (' + f1.foes.join(', ') + ')');
  ok(f9.foeScale.hp > f1.foeScale.hp && f9.foeScale.atk > f1.foeScale.atk, 'deeper floors are stronger');
  ok(JSON.stringify(P.depthFight(q, 4)) === JSON.stringify(P.depthFight(q, 4)), 'a floor is always the same line-up');
  const r = P.grant(q, 'depths', [], P.members(q), rand);
  ok(r.echoes > 0 && q.echoes === r.echoes && q.depth.floor === 2 && q.depth.best === 1 && r.drops.length === 1, 'a floor pays Echoes and a piece; the next floor opens');
  const fr = P.grant(q, 'depths_farm', [], P.members(q), rand);
  ok(q.depth.floor === 2 && fr.echoes === Math.ceil(r.echoes / 2), 'farming the deepest floor pays half the Echoes and goes no deeper');
  ok(!q.cleared.depths, 'the Depths are not a story fight');
  q.echoes = 1000; const a0 = P.heroStats(q, 'ronan').atk;
  ok(P.buyEcho(q, 'atk') && q.echo.atk === 1 && P.heroStats(q, 'ronan').atk >= a0, 'an Echo of Attack');
  const c1 = P.echoCost(q, 'atk'); ok(c1 > 20, 'each Echo costs more (' + c1 + ')');
  q.echoes = 0; ok(!P.buyEcho(q, 'atk'), 'no Echoes, no upgrade');
}

// New Moon: a reset that pays Moon Sigils; gear, Echoes and Sigils stay
{
  const q = P.fresh(); let x = 9; const rand = () => (x = (x * 16807) % 2147483647) / 2147483647;
  ok(P.sigilsFor(q) === 0 && P.newMoon(q) === 0, 'no New Moon before the ending');
  P.grant(q, 'varric', []); P.join(q, 'selene');
  for (const f of ['guardian', 'archive_1', 'archive_2', 'archivist', 'throne_1', 'throne_2', 'collector', 'unreturned']) P.grant(q, f, [], P.members(q), rand);
  const it = q.bag[0]; P.equip(q, 'ronan', P.GEAR[it.base].slot === 'charm' ? 'charm1' : P.GEAR[it.base].slot, it.uid);
  q.echo.hp = 3; q.depth.best = 12;
  const n = P.sigilsFor(q);
  ok(n >= 5, 'Sigils for a finished story and 12 floors: ' + n);
  const got = P.newMoon(q);
  ok(got === n && q.sigils === n && q.moons === 1, 'the New Moon pays them');
  ok(q.heroes.ronan.lv === P.BASE_LV && !q.cleared.varric && q.gold === 0 && q.joined.length === 3 && q.depth.floor === 1, 'the story starts over');
  ok(q.bag.length > 0 && Object.values(q.heroes.ronan.gear).includes(it.uid) && q.echo.hp === 3, 'gear and Echoes stay');
  const st = P.heroStats(q, 'ronan'), f = P.fresh(), st0 = P.heroStats(f, 'ronan');
  ok(st.hp > st0.hp, 'Sigils and gear make the new start stronger (HP ' + st0.hp + ' → ' + st.hp + ')');
  const r = P.grant(q, 'varric', []), r0 = P.grant(P.fresh(), 'varric', []);
  ok(r.xp > r0.xp && r.gold > r0.gold, 'Sigils add experience and gold (' + r0.xp + ' → ' + r.xp + ')');
}

// training while away
{
  const q = P.fresh();
  ok(P.trainAway(q, 1e12) === null && q.train.at === 1e12, 'the first visit only starts the clock');
  ok(P.trainAway(q, 1e12 + 5 * 60000) === null, 'under ten minutes: nothing');
  const t = P.trainAway(q, 1e12 + 3 * 3600000);
  ok(t && t.min === 180 && t.xp > 0 && q.heroes.ronan.xp + q.heroes.ronan.lv > 12, 'three hours away: ' + (t && t.xp) + ' XP each');
  const t2 = P.trainAway(q, 1e12 + 3 * 3600000 + 48 * 3600000);
  ok(t2.min === P.TRAIN.capMin, 'capped at eight hours');
  q.train.on = false; ok(P.trainAway(q, 1e13) === null, 'it can be turned off');
}
// ---- Mastery, Awakening, Bonds ----
{
  const p = P.fresh(); P.normalize(p);
  const W = require('../js/world.js');
  // Skills and Techniques are learned on the road
  ok(P.locks(p).skills && P.locks(p).techniques, 'a new journey starts without Skills or Techniques');
  p.cleared.courtyard_3 = 1; ok(!P.locks(p).skills && P.locks(p).techniques, 'the Gatekeeper teaches Skills');
  p.cleared.courtyard_6 = 1; ok(!Object.keys(P.locks(p)).length, 'the cleared Courtyard teaches Techniques');
  const old = P.fresh(); P.normalize(old); old.cleared.ruins_1 = 1; ok(!Object.keys(P.locks(old)).length, 'a save past the Courtyard keeps both');
  // play the first courtyard mission's stages on auto until it is won, counting the skills used
  let id = W.REGIONS[0].missions[0], carry = null, used = {}, turns = 0;
  for (let i = 0; i < W.MISSIONS[id].stages.length; i++) {
    const F = P.missionFight(p, id, i, carry);
    const s = B.create(Object.assign(P.fightOpts(p, F.party), { seed: 7 + i, boss: F.boss, foes: F.foes, partyIds: F.party, party: P.partyStats(p), act: F.act, level: F.level, ease: F.ease, bossEase: F.bossEase, carry }));
    for (let n = 0; n < 900 && !s.over; n++) {
      const a = B.nextActor(s); B.beginTurn(s, a); if (a.ko || s.over) continue;
      if (a.side === 'party') { const c = B.autoChoice(s, a.id); if (B.canUse(s, a.id, c.key) !== true) c.key = 'defend';
        const plan = B.planPlayer(s, a.id, c.key, c.target); let sh = false;
        for (let h = 0; h < plan.hits.length; h++) { const res = B.applyPlayerHit(s, plan, h); if (res.phaseShift) { B.finishPlayerAction(s, plan); B.enterPhase2(s); sh = true; break; } if (s.over) break; }
        if (!sh && !s.over) B.finishPlayerAction(s, plan);
      } else { const plan = B.planEnemy(s, a.id); for (let h = 0; h < plan.hits.length; h++) B.applyEnemyHit(s, plan, h, 'dodge'); B.finishEnemyAction(s, plan); }
    }
    if (!s.used) throw new Error('a fight keeps no count of skills used');
    for (const h in s.used) for (const k in s.used[h]) (used[h] = used[h] || {})[k] = (used[h][k] || 0) + s.used[h][k];
    carry = B.carryOut(s); turns += s.turn;
  }
  ok(Object.values(used).some(u => Object.keys(u).length), 'a fight counts the skills its heroes use');
  // mastery: ranks from uses
  ok(P.rankOf(5) === 0 && P.rankOf(6) === 1 && P.rankOf(18) === 2 && P.rankOf(40) === 3, 'mastery ranks at 6, 18 and 40 uses');
  const hero = P.team(p)[0], skill = B.OWN[hero][1];
  p.heroes[hero].uses[skill] = 40;
  const s3 = B.create(Object.assign(P.fightOpts(p, [hero]), { partyIds: [hero], party: P.partyStats(p), boss: 'varric' }));
  const A0 = B.ACTIONS[skill], A3 = B.actOf(s3, skill);
  ok(A3.rank === 3 && (A0.pow ? A3.pow > A0.pow : true) && (A0.sp ? A3.sp < A0.sp : true), 'a skill at rank III hits harder and costs less (' + A0.sp + ' → ' + A3.sp + ' SP)');
  ok(B.ACTIONS[skill].rank === undefined, 'the shared table is not changed');
  // awakening
  ok(P.awaken(p, hero) === false, 'no Memory, no Awakening');
  p.memories = 6; const st0 = P.heroStats(p, hero);
  ok(P.awaken(p, hero) && P.awaken(p, hero) && P.awaken(p, hero) && p.memories === 0 && p.heroes[hero].awake === 3, 'three Awakenings cost 1, 2 and 3 Memories');
  const st3 = P.heroStats(p, hero);
  ok(st3.atk > st0.atk && st3.spd > st0.spd && st3.pips >= 1, 'awakened: better stats, a quicker step, a pip in hand');
  const sA = B.create(Object.assign(P.fightOpts(p, [hero]), { partyIds: [hero], party: P.partyStats(p), boss: 'varric' }));
  const tech = B.OWN[hero][B.OWN[hero].length - 1];
  ok(B.actOf(sA, tech).awakened, 'the third Awakening strengthens the technique');
  // bonds
  const RO = require('../js/roster.js'); const uIds = Object.keys(RO.UNITS).filter(x => !['ronan', 'lys', 'baird', 'selene'].includes(x)).slice(0, 2);
  uIds.forEach(x => P.join(p, x));
  const t = [hero].concat(uIds), q = t.find(x => x !== hero && !Object.values(B.ACTIONS).some(A => A.combo && ((A.owner === hero && A.partner === x) || (A.owner === x && A.partner === hero))));
  ok(!!q, 'a pair without a combination of its own can bond');
  if (q) {
    p.bonds[P.bondKey(hero, q)] = B.GROWTH.bond.at;
    const sb = B.create(Object.assign(P.fightOpts(p, [hero, q]), { partyIds: [hero, q], party: P.partyStats(p), boss: 'varric' }));
    const keys = sb.bondKeys;
    ok(keys.length === 2 && keys.every(k => B.available(sb, sb.acts[k].owner).some(x => x.id === k)), 'a bonded pair each has a combination in the menu');
  }
  // a whole mission grant: memories from a boss, bonds grow, uses carried
  const p2 = P.fresh(); P.normalize(p2);
  const boss = W.REGION.courtyard.missions.find(m => W.MISSIONS[m].boss);
  const before = Object.keys(p2.bonds).length;
  const r = P.grantMission(p2, boss, { ko: [], turns: 1, used }, () => 0.1);
  ok(r.memories >= 1 && p2.memories === r.memories, 'a boss leaves a Memory (' + r.memories + ')');
  ok(Object.keys(p2.bonds).length > before, 'fighting together grows a bond');
}

process.exit(fails ? 1 : 0);

