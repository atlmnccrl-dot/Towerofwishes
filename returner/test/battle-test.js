// Simulates the boss fights and the Archive's group fights with the auto party and a given defence skill.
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
    if (a.ko || s.over) continue;           // ink can fell a hero at the start of its turn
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
      const plan = B.planEnemy(s, a.id);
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

// Act III: the Archive's two group fights, then the Archivist, each with the party as it stands
// after the fights before it, won once each (trees spent in order)
function actThreeParty(fight) {
  const p = P.fresh();
  P.grant(p, 'varric', []); P.join(p, 'selene'); P.grant(p, 'guardian', [], P.members(p));
  for (const f of ['archive_1', 'archive_2']) { if (f === fight) break; P.grant(p, f, [], P.members(p)); }
  for (const id of P.members(p)) for (const br of [0, 1, 0, 1, 0, 1, 0, 1]) { const n = P.TREES[id][br].nodes.find(n => !p.heroes[id].nodes.includes(n.id)); if (n) P.learn(p, id, n.id); }
  const F = P.FIGHTS[fight];
  return { boss: F.boss, foes: F.foes, partyIds: F.party, party: P.partyStats(p), lv: p.heroes.ronan.lv };
}
for (const fight of ['archive_1', 'archive_2', 'archivist']) {
  const o = actThreeParty(fight);
  for (const skill of [0, 0.35, 0.6, 0.85]) {
    let w = 0, t = 0, to = 0, p2 = 0;
    for (let i = 1; i <= runs; i++) { const r = play(i, skill, 'player', o); w += r.win; t += r.turns; to += r.timeout; p2 += r.phase2 ? 1 : 0; }
    console.log(`${fight.padEnd(9)} Lv ${o.lv} defence=${skill.toFixed(2)}  win ${(100 * w / runs).toFixed(0).padStart(3)}%  avg turns ${(t / runs).toFixed(1)}` + (o.boss ? `  reached phase 2 ${(100 * p2 / runs).toFixed(0)}%` : '') + `  timeouts ${to}`);
    if (to) process.exitCode = 1;
  }
}

// group rules: targets, guards, ink, a win only when every enemy is down
{
  const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
  const s = B.create({ seed: 3, foes: ['ink_hound', 'bookbound_sentinel', 'ink_hound'], partyIds: ['ronan', 'lys', 'baird', 'selene'] });
  ok(s.enemies.join() === 'ink_hound_1,bookbound_sentinel_1,ink_hound_2' && s.actors.ink_hound_2.name === 'Ink Hound B', 'group: ids and names');
  const pl = B.planPlayer(s, 'ronan', 'lunge', 'ink_hound_2');
  ok(pl.target === 'ink_hound_2' && pl.hits[0].target === 'ink_hound_2', 'a chosen target is kept');
  const sw = B.planPlayer(s, 'baird', 'earthbreaker', 'ink_hound_1');
  ok(sw.hits.length === 3 && new Set(sw.hits.map(h => h.target)).size === 3, 'Earthbreaker sweeps every enemy in a group');
  const before = B.planPlayer(s, 'ronan', 'lunge', 'ink_hound_1').hits[0].dmg;
  s.actors.ink_hound_1.guardedBy = 'bookbound_sentinel_1';
  const after = B.planPlayer(s, 'ronan', 'lunge', 'ink_hound_1').hits[0].dmg;
  ok(after < before * 0.65, 'a guarded enemy takes about half (' + before + ' -> ' + after + ')');
  B.beginTurn(s, s.actors.bookbound_sentinel_1);
  ok(!s.actors.ink_hound_1.guardedBy, 'the guard ends when the Sentinel moves again');
  const r = s.actors.ronan; r.inked = 2; const hp = r.hp; B.beginTurn(s, r);
  ok(r.hp < hp && r.inked === 1, 'Inked costs HP at the start of the turn');
  const ml = B.planPlayer(s, 'lys', 'mend', 'ronan'); B.finishPlayerAction(s, ml);
  ok(r.inked === 0, 'Mend washes the ink out');
  for (const id of ['ink_hound_1', 'bookbound_sentinel_1']) { s.actors[id].hp = 1; B.applyPlayerHit(s, { hits: [{ dmg: 5, brk: 0, target: id }], act: {}, target: id }, 0); }
  ok(!s.over && s.actors.ink_hound_1.ko, 'not over while one stands');
  s.actors.ink_hound_2.hp = 1;
  const last = B.applyPlayerHit(s, { hits: [{ dmg: 5, brk: 0, target: 'ink_hound_2' }], act: {}, target: 'ink_hound_2' }, 0);
  ok(s.over === 'win' && last.last, 'won when the last one falls');
}
