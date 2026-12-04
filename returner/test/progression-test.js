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
process.exit(fails ? 1 : 0);
