// Progression rules: levels, skill points, the tree, rewards, the shop, and battles using the stats.
// node test/progression-test.js
const B = require('../js/battle.js');
const P = require('../js/progression.js');
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };

const p = P.fresh();
const s0 = P.heroStats(p, 'ronan');
ok(s0.lv === 12 && s0.hp === B.PARTY.ronan.hp && s0.atk === B.PARTY.ronan.atk, 'a fresh save fights with the reference stats');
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
process.exit(fails ? 1 : 0);
