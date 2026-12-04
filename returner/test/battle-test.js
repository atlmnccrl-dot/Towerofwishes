// Simulates the Varric fight with the auto party and a given defence skill.
// node test/battle-test.js [runs]
const B = require('../js/battle.js');
const runs = +process.argv[2] || 200;

function play(seed, skill, owner, opts) {
  const s = B.create(Object.assign({ seed, skybreakerOwner: owner }, opts));
  const r = B.rng(seed * 7 + 1);
  let guard = 0, phase2At = null;
  while (!s.over && guard++ < 600) {
    const a = B.nextActor(s);
    B.beginTurn(s, a);
    if (a.side === 'party') {
      const c = B.autoChoice(s, a.id);
      if (B.canUse(s, a.id, c.key) !== true) c.key = 'defend';
      const plan = B.planPlayer(s, a.id, c.key, c.target);
      for (let i = 0; i < plan.hits.length; i++) {
        const res = B.applyPlayerHit(s, plan, i);
        if (res.phaseShift) { B.finishPlayerAction(s, plan); B.enterPhase2(s); phase2At = s.turn; plan.done = true; break; }
        if (s.over) break;
      }
      if (!plan.done && !s.over) B.finishPlayerAction(s, plan);
    } else {
      const plan = B.planEnemy(s);
      let parried = 0;
      for (let i = 0; i < plan.hits.length; i++) {
        const h = plan.hits[i];
        let d = 'none';
        const p = h.narrow ? skill * 0.6 : skill;
        if (r() < p) d = h.parry && r() < 0.5 ? 'parry' : 'dodge';
        const res = B.applyEnemyHit(s, plan, i, d);
        if (res.result === 'parry') parried++;
      }
      B.finishEnemyAction(s, plan);
    }
    for (const k of Object.keys(s.actors)) { const x = s.actors[k]; if (Number.isNaN(x.hp) || Number.isNaN(x.ct)) throw new Error('NaN ' + k); }
  }
  return { win: s.over === 'win', turns: s.turn, timeout: !s.over, phase2: phase2At };
}

for (const owner of ['varric', 'player']) {
  for (const skill of [0, 0.35, 0.6, 0.85]) {
    let w = 0, t = 0, to = 0, p2 = 0;
    for (let i = 1; i <= runs; i++) { const r = play(i, skill, owner); w += r.win; t += r.turns; to += r.timeout; p2 += r.phase2 ? 1 : 0; }
    console.log(`owner=${owner.padEnd(6)} defence=${skill.toFixed(2)}  win ${(100 * w / runs).toFixed(0).padStart(3)}%  avg turns ${(t / runs).toFixed(1)}  reached phase 2 ${(100 * p2 / runs).toFixed(0)}%  timeouts ${to}`);
    if (to) process.exitCode = 1;
  }
}

// Act II: the Ancient Guardian, with the party as it stands after one Varric win (points spent
// down each tree in order) and Selene joined at their level
const P = require('../js/progression.js');
function actTwoParty(wins) {
  const p = P.fresh();
  for (let i = 0; i < wins; i++) P.grant(p, 'varric', []);
  P.join(p, 'selene');
  for (const id of P.members(p)) for (const br of [0, 1, 0, 1, 0, 1]) { const n = P.TREES[id][br].nodes.find(n => !p.heroes[id].nodes.includes(n.id)); if (n) P.learn(p, id, n.id); }
  return { boss: 'guardian', partyIds: P.FIGHTS.guardian.party, party: P.partyStats(p), lv: p.heroes.ronan.lv };
}
for (const wins of [1, 2]) {
  const o = actTwoParty(wins);
  for (const skill of [0, 0.35, 0.6, 0.85]) {
    let w = 0, t = 0, to = 0, p2 = 0;
    for (let i = 1; i <= runs; i++) { const r = play(i, skill, 'player', o); w += r.win; t += r.turns; to += r.timeout; p2 += r.phase2 ? 1 : 0; }
    console.log(`guardian Lv ${o.lv} defence=${skill.toFixed(2)}  win ${(100 * w / runs).toFixed(0).padStart(3)}%  avg turns ${(t / runs).toFixed(1)}  reached phase 2 ${(100 * p2 / runs).toFixed(0)}%  timeouts ${to}`);
    if (to) process.exitCode = 1;
  }
}

// Act III: the Archivist, with the party after one Varric and one Guardian win (trees spent in order)
function actThreeParty() {
  const p = P.fresh();
  P.grant(p, 'varric', []); P.join(p, 'selene'); P.grant(p, 'guardian', [], P.members(p));
  for (const id of P.members(p)) for (const br of [0, 1, 0, 1, 0, 1]) { const n = P.TREES[id][br].nodes.find(n => !p.heroes[id].nodes.includes(n.id)); if (n) P.learn(p, id, n.id); }
  return { boss: 'archivist', partyIds: P.FIGHTS.archivist.party, party: P.partyStats(p), lv: p.heroes.ronan.lv };
}
{
  const o = actThreeParty();
  for (const skill of [0, 0.35, 0.6, 0.85]) {
    let w = 0, t = 0, to = 0, p2 = 0;
    for (let i = 1; i <= runs; i++) { const r = play(i, skill, 'player', o); w += r.win; t += r.turns; to += r.timeout; p2 += r.phase2 ? 1 : 0; }
    console.log(`archivist Lv ${o.lv} defence=${skill.toFixed(2)}  win ${(100 * w / runs).toFixed(0).padStart(3)}%  avg turns ${(t / runs).toFixed(1)}  reached phase 2 ${(100 * p2 / runs).toFixed(0)}%  timeouts ${to}`);
    if (to) process.exitCode = 1;
  }
}
