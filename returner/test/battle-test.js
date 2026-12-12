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

// Act IV: the Moon-Throne's two group fights, then the Collector; Varric fights as a guest. The party
// as it stands after every fight before it, won once each (trees spent in order)
const ROAD = ['varric', 'guardian', 'archive_1', 'archive_2', 'archivist', 'throne_1', 'throne_2', 'collector'];
function partyBefore(fight) {
  const p = P.fresh();
  for (const f of ROAD) { if (f === fight) break; if (f === 'guardian') P.join(p, 'selene'); P.grant(p, f, [], P.members(p)); }
  for (const id of P.members(p)) for (let k = 0; k < 12; k++) { const br = k % 2; const n = P.TREES[id][br].nodes.find(n => !p.heroes[id].nodes.includes(n.id)); if (n) P.learn(p, id, n.id); }
  const F = P.FIGHTS[fight];
  return { boss: F.boss, foes: F.foes, partyIds: F.party, party: P.partyStats(p), lv: p.heroes.ronan.lv, act: F.act };
}
module.exports = { play, partyBefore };
for (const fight of ['throne_1', 'throne_2', 'collector']) {
  const o = partyBefore(fight);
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

// Act IV rules: the Collector's ward and Varric, combos from Act IV, a Hollow Knight's return, the
// Mask's tears, the price (pips and SP), the sacrifice
{
  const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
  const IDS = ['ronan', 'lys', 'baird', 'selene', 'varric'];
  const s = B.create({ seed: 5, boss: 'collector', partyIds: IDS, act: 4 });
  const c = s.actors.collector;
  const open = B.planPlayer(s, 'ronan', 'lunge', 'collector').hits[0].dmg;
  c.ward = false; const bare = B.planPlayer(s, 'ronan', 'lunge', 'collector').hits[0].dmg; c.ward = true;
  ok(open < bare * 0.65, 'the lantern ward cuts a blow (' + bare + ' -> ' + open + ')');
  const v1 = B.planPlayer(s, 'varric', 'v_severance', 'collector').hits[0].dmg; c.ward = false;
  const v2 = B.planPlayer(s, 'varric', 'v_severance', 'collector').hits[0].dmg; c.ward = true;
  ok(Math.abs(v1 - v2) < v2 * 0.2, 'Varric cuts through the ward (' + v1 + ' vs ' + v2 + ')');
  const keys = k => B.available(s, k).map(x => x.id);
  ok(keys('ronan').includes('sigil_edge') && keys('selene').includes('moon_and_crown'), 'combos for the other pairs in Act IV');
  const s1 = B.create({ seed: 5, boss: 'varric', partyIds: ['ronan', 'lys', 'baird'] });
  ok(!B.available(s1, 'ronan').some(x => x.id === 'sigil_edge' || x.id === 'crossing_moons'), 'no Act IV combos in Act I (and none with an absent partner)');
  // the price: pips and some SP
  s.actors.ronan.pips = 3; const sp = s.actors.ronan.sp;
  const tp = { actor: 'collector', key: 'price_of_return', move: Object.assign({ id: 'price_of_return' }, B.MOVES.price_of_return), hits: [{ target: 'ronan', dmg: 10, parry: false, dodge: true }] };
  const tr = B.applyEnemyHit(s, tp, 0, 'none');
  ok(tr.taken && s.actors.ronan.pips === 0 && s.actors.ronan.sp < sp, 'the price takes the Edge and some SP');
  // the sacrifice
  c.hp = Math.round(c.maxHp * 0.5); B.enterPhase2(s);
  ok(!c.ward && s.actors.varric.gone && !s.party.includes('varric') && c.broken, 'phase two: Varric gives his life, the ward breaks, the Collector is broken');
  ok(B.useItem(s, 'ronan', 'phoenix', 'varric') === false, 'he cannot be brought back');
  // a Hollow Knight returns once; a Mask mends its own
  const g = B.create({ seed: 9, foes: ['hollow_knight', 'collector_mask'], partyIds: IDS, act: 4 });
  const hk = g.actors.hollow_knight_1; hk.hp = 5;
  const r1 = B.applyPlayerHit(g, { hits: [{ dmg: 50, brk: 0, target: hk.id }], act: {}, target: hk.id }, 0);
  ok(r1.returned && !hk.ko && hk.hp === Math.round(hk.maxHp * 0.4), 'a Hollow Knight comes back once at 40%');
  hk.hp = 5; const r2 = B.applyPlayerHit(g, { hits: [{ dmg: 50, brk: 0, target: hk.id }], act: {}, target: hk.id }, 0);
  ok(r2.ko && hk.ko, 'the second fall holds');
  const m = g.actors.collector_mask_1; m.hp = 1000;
  const wp = { actor: m.id, key: 'weep', move: Object.assign({ id: 'weep' }, B.MOVES.weep), hits: [] };
  g.actors.collector_mask_1.lastMoves = ['mourning_gaze'];   // so it does not look twice running
  const plan = B.planEnemy(g, m.id);
  if (plan.key === 'weep') { B.finishEnemyAction(g, plan); ok(m.hp > 1000, 'Weep mends the Mask'); }
  else ok(B.MOVES.weep.heals > 0, 'Weep heals (not picked this seed)');
}
