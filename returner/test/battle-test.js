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
  return { win: s.over === 'win', turns: s.turn, timeout: !s.over, phase2: phase2At, phase: s.phase };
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
const ROAD = ['varric', 'guardian', 'archive_1', 'archive_2', 'archivist', 'throne_1', 'throne_2', 'collector', 'unreturned'];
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

// Act V: the Unreturned (three phases; the party in the Skybreaker form in the last)
{
  const o = partyBefore('unreturned');
  for (const skill of [0, 0.35, 0.6, 0.85]) {
    let w = 0, t = 0, to = 0, p3 = 0;
    for (let i = 1; i <= runs; i++) { const r = play(i, skill, 'player', o); w += r.win; t += r.turns; to += r.timeout; p3 += r.phase === 3 ? 1 : 0; }
    console.log(`unreturned Lv ${o.lv} defence=${skill.toFixed(2)}  win ${(100 * w / runs).toFixed(0).padStart(3)}%  avg turns ${(t / runs).toFixed(1)}  reached phase 3 ${(100 * p3 / runs).toFixed(0)}%  timeouts ${to}`);
    if (to) process.exitCode = 1;
  }
}

// group rules: targets, guards, ink, a win only when every enemy is down
{
  const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
  const s = B.create({ seed: 3, foes: ['ink_hound', 'bookbound_sentinel', 'ink_hound'], partyIds: ['ronan', 'lys', 'baird', 'selene'] });
  ok(s.enemies.join() === 'ink_hound_1,bookbound_sentinel_1,ink_hound_2' && s.actors.ink_hound_2.name === 'Cursed Hound B', 'group: ids and names');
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

// Act V rules: three phases; the boss only falls in the last; the Skybreaker form raises the fallen,
// fills the pips and opens Skybreaker to every hero
{
  const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
  const IDS = ['ronan', 'lys', 'baird', 'selene'];
  const s = B.create({ seed: 3, boss: 'unreturned', partyIds: IDS, act: 5 });
  const u = s.actors.unreturned;
  ok(!B.available(s, 'lys').some(x => x.id === 'skybreaker') && B.canUse(s, 'ronan', 'skybreaker') !== true, 'no Skybreaker before the last phase');
  u.hp = Math.round(u.maxHp * 0.67);
  const h1 = B.applyPlayerHit(s, { hits: [{ dmg: 900, brk: 0, target: u.id }], act: {}, target: u.id }, 0);
  ok(h1.phaseShift && !s.over, 'phase one ends at two thirds');
  B.enterPhase2(s);
  ok(s.phase === 2 && !s.skyform, 'phase two: the drowned crown');
  s.actors.lys.ko = true; s.actors.lys.hp = 0; s.actors.baird.pips = 0;
  u.hp = Math.round(u.maxHp * 0.34);
  const h2 = B.applyPlayerHit(s, { hits: [{ dmg: 900, brk: 0, target: u.id }], act: {}, target: u.id }, 0);
  ok(h2.phaseShift && !s.over && u.hp > 0, 'phase two ends at one third, the boss stands');
  B.enterPhase2(s);
  ok(s.phase === 3 && s.skyform, 'phase three: the Skybreaker form');
  ok(!s.actors.lys.ko && s.actors.lys.hp >= s.actors.lys.maxHp * 0.5 && s.actors.baird.pips === s.actors.baird.maxPips, 'the fallen rise, the pips fill');
  ok(IDS.every(id => B.available(s, id).some(x => x.id === 'skybreaker')), 'every hero can use Skybreaker');
  u.hp = 5;
  const h3 = B.applyPlayerHit(s, { hits: [{ dmg: 50, brk: 0, target: u.id }], act: {}, target: u.id }, 0);
  ok(s.over === 'win' && !h3.phaseShift, 'it falls in the last phase');
}

// Defence stamina, the Sure Strike, undodgeable and tight blows, the learned menus
{
  const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
  const s = B.create({ seed: 5, foes: ['royal_inquisitor'], partyIds: ['ronan', 'baird'], locked: { skills: true, techniques: true } });
  const r = s.actors.ronan, b = s.actors.baird, v = s.actors.royal_inquisitor_1;
  ok(r.maxSta > b.maxSta, 'a quicker hero has more stamina (' + r.maxSta + ' vs ' + b.maxSta + ')');
  const plan = { actor: v.id, key: 'x', move: {}, hits: [{ target: 'ronan', parry: true, dodge: true, dmg: 10 }] };
  let n = 0; while (B.applyEnemyHit(s, plan, 0, 'dodge').result === 'dodge') n++;
  ok(n === Math.floor(r.maxSta / B.STA.dodge), 'dodges run out with stamina (' + n + ')');
  const w = B.applyEnemyHit(s, plan, 0, 'dodge');
  ok(w.result === 'hit' && w.winded, 'a winded hero is hit');
  const before = r.sta; B.beginTurn(s, r); ok(r.sta > before, 'a little comes back at the hero\'s turn');
  ok(B.canUse(s, 'ronan', B.actEntries(s).find(([k, a]) => a.owner === 'ronan' && a.menu === 'skills')[0]) === 'Unlocks later', 'locked skills cannot be used');
  ok(B.canUse(s, 'ronan', 'defend') === true, 'Defend still can');
  // the Inquisitor's Judgement: its next blows cannot be dodged or parried
  v.sure = true;
  let p2; for (let i = 0; i < 20; i++) { p2 = B.planEnemy(s, v.id); if (p2.hits.length) break; }
  ok(p2.sure && p2.hits.every(h => !h.parry && !h.dodge) && !v.sure, 'a Sure Strike cannot be avoided, and is spent');
  ok(B.MOVES.red_charge.hits[0].dodge === false && B.MOVES.red_charge.hits[0].parry === true, 'the Crimson Stag\'s charge must be parried');
  ok(B.MOVES.crimson_bloom.hits[0].tight, 'Crimson Bloom is hard to dodge');
}
