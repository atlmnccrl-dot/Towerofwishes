// Plays the whole campaign the way a steady player would (missions in order, points spent, the best
// gear worn, some of it upgraded) and reports, mission by mission, how often the auto party wins and
// how long it takes. Used to fit the enemies' growth per level and the turn limits.
//   node test/tune.js [runs] [defence skill] [team: story | new | mixed]
const B = require('../js/battle.js'), P = require('../js/progression.js'), W = require('../js/world.js');
const runs = +process.argv[2] || 40, skill = process.argv[3] != null ? +process.argv[3] : 0.8, policy = process.argv[4] || 'mixed';
const only = process.argv[5] || null;

function playStage(opts, seed, fell) {
  const s = B.create(Object.assign({ seed }, opts));
  const r = B.rng(seed * 7 + 1);
  let guard = 0;
  const note = () => { for (const id of s.party) if (s.actors[id].ko && !s.actors[id].gone) fell.add(id); };
  while (!s.over && guard++ < 900) {
    const a = B.nextActor(s);
    const info = B.beginTurn(s, a);
    note();
    if (a.ko || s.over) continue;
    if (a.side === 'party') {
      const c = B.autoChoice(s, a.id);
      if (B.canUse(s, a.id, c.key) !== true) c.key = 'defend';
      const plan = B.planPlayer(s, a.id, c.key, c.target);
      let shifted = false;
      for (let i = 0; i < plan.hits.length; i++) {
        const res = B.applyPlayerHit(s, plan, i);
        if (res.phaseShift) { B.finishPlayerAction(s, plan); B.enterPhase2(s); shifted = true; break; }
        if (s.over) break;
      }
      if (!shifted && !s.over) B.finishPlayerAction(s, plan);
    } else {
      const plan = B.planEnemy(s, a.id);
      for (let i = 0; i < plan.hits.length; i++) {
        const h = plan.hits[i];
        let d = 'none';
        if (r() < (h.narrow ? skill * 0.6 : skill)) d = h.parry && r() < 0.55 ? 'parry' : 'dodge';
        const res = B.applyEnemyHit(s, plan, i, d);
        if (res.counter && !s.over) B.counterHit(s, res.target, plan.actor);
      }
      B.finishEnemyAction(s, plan);
    }
    note();
    for (const k of Object.keys(s.actors)) { const x = s.actors[k]; if (Number.isNaN(x.hp) || Number.isNaN(x.ct)) throw new Error('NaN ' + k + ' in ' + JSON.stringify(opts.foes || opts.boss)); }
  }
  return { s, win: s.over === 'win', timeout: !s.over };
}
const toOpts = (p, F) => Object.assign(P.fightOpts(p, F.party || []), { boss: F.boss, foes: F.foes, partyIds: F.party, party: P.partyStats(p), act: F.act, level: F.level, ease: F.ease, bossEase: F.bossEase, carry: F.carry, skybreakerOwner: 'varric' });

function playMission(p, id, seed) {
  const M = W.MISSIONS[id], fell = new Set();
  let carry = null, turns = 0, at = 0;
  const per = [];
  for (let i = 0; i < M.stages.length; i++) {
    const r = playStage(toOpts(p, P.missionFight(p, id, i, carry)), seed * 31 + i, fell);
    turns += r.s.turn; per.push(r.s.turn); at = i;
    if (r.timeout) return { win: false, timeout: true, at, turns, per, fell };
    if (!r.win) return { win: false, at, turns, per, fell };
    carry = B.carryOut(r.s);
  }
  return { win: true, turns, per, fell, at };
}

// how the steady player keeps the party: every point spent, the best piece in every slot, half the gold into upgrades
function tend(p) {
  for (const id of P.members(p)) {
    for (let k = 0; k < 8; k++) for (const br of P.TREES[id]) { const n = br.nodes.find(n => !p.heroes[id].nodes.includes(n.id)); if (n) P.learn(p, id, n.id); }
  }
  const want = id => { const role = (B.PARTY[id].unitRole || ''); return role === 'seer' || role === 'warden' ? 'mag' : role === 'vanguard' ? 'hp' : 'atk'; };
  for (const id of P.team(p)) for (const sl of P.SLOTS) {
    const w = want(id);
    const best = p.bag.filter(it => P.fits(it, sl) && (!P.owner(p, it.uid) || P.owner(p, it.uid).id === id && P.owner(p, it.uid).sl === sl))
      .sort((a, b) => (P.itemStats(b)[w] || 0) * 3 + P.power(b) - (P.itemStats(a)[w] || 0) * 3 - P.power(a))[0];
    if (best) P.equip(p, id, sl, best.uid);
  }
  let budget = p.gold * 0.5;
  for (let k = 0; k < 40; k++) {
    const worn = p.bag.filter(it => { const o = P.owner(p, it.uid); return o && P.team(p).includes(o.id) && P.upgradeCost(it) != null; }).sort((a, b) => P.upgradeCost(a) - P.upgradeCost(b))[0];
    if (!worn || P.upgradeCost(worn) > budget) break;
    budget -= P.upgradeCost(worn); P.upgrade(p, worn.uid);
  }
}
// who the steady player fields
function pick(p) {
  if (policy === 'story') return;
  const J = P.members(p), role = id => B.PARTY[id].unitRole, newest = J.slice().reverse();
  const first = (roles, not) => newest.find(id => roles.includes(role(id)) && !not.includes(id));
  if (policy === 'new') {
    const t = []; for (const rs of [['vanguard'], ['warden'], ['blade', 'ranger', 'shade'], ['seer', 'blade', 'ranger', 'shade']]) { const id = first(rs, t) || newest.find(x => !t.includes(x)); if (id) t.push(id); }
    P.setTeam(p, t);
  } else {
    // mixed: Ronan and Lys stay; the two newest others take the other places (a vanguard or warden among them when there is one)
    const t = ['ronan', 'lys']; const g = first(['vanguard', 'warden'], t); if (g) t.push(g);
    while (t.length < 4) { const id = newest.find(x => !t.includes(x)); if (!id) break; t.push(id); }
    P.setTeam(p, t);
  }
}

for (const kv of (process.env.EASE || '').split(',').filter(Boolean)) { const [r, v] = kv.split('='); for (const id of W.REGION[r].missions) W.MISSIONS[id].ease = +v; }
for (const kv of (process.env.BEASE || '').split(',').filter(Boolean)) { const [r, v] = kv.split('='); const vs = v.split('/').map(Number); [3, 5, 6].forEach((m, i) => { W.MISSIONS[r + '_' + m].bossEase = vs[i] || 1; }); }
const p = P.fresh(); let seedBase = 1;
const rand = B.rng(4242);
console.log('runs ' + runs + '  defence ' + skill + '  team ' + policy + '  growth per level: hp +' + B.GROW.hp + ' atk +' + B.GROW.atk);
const pace = { foe: [], 3: [], 5: [], 6: [] };
for (const id of W.ORDER) {
  const M = W.MISSIONS[id];
  tend(p); pick(p); tend(p);
  if (only && !id.startsWith(only)) { P.grantMission(p, id, { ko: [], turns: M.turns }, rand); continue; }
  let w = 0, t = 0, to = 0, clean = 0, fast = 0, lostAt = {};
  for (let i = 0; i < runs; i++) {
    const r = playMission(p, id, seedBase++);
    w += r.win; to += r.timeout ? 1 : 0;
    if (r.win) { t += r.turns; clean += r.fell.size === 0; fast += r.turns <= M.turns;
      r.per.forEach((n, k) => { const st = M.stages[k]; (st.boss ? pace[B.BOSSES[st.boss].cls || 6] : pace.foe).push(st.boss ? n : n / st.foes.length); }); }
    else lostAt[r.at] = (lostAt[r.at] || 0) + 1;
  }
  const team = P.missionParty(p, id), lv = (team.filter(x => p.heroes[x]).reduce((n, x) => n + p.heroes[x].lv, 0) / team.filter(x => p.heroes[x]).length).toFixed(1);
  console.log(id.padEnd(12) + ' L' + M.lv + ' party ' + lv + ' [' + team.map(x => x.slice(0, 4)).join(' ') + ']  win ' + String(Math.round(100 * w / runs)).padStart(3) + '%  turns ' + (w ? (t / w).toFixed(0) : '-').padStart(3) + '/' + M.turns +
    '  clean ' + String(w ? Math.round(100 * clean / w) : 0).padStart(3) + '%  fast ' + String(w ? Math.round(100 * fast / w) : 0).padStart(3) + '%' + (to ? '  TIMEOUTS ' + to : '') +
    (Object.keys(lostAt).length ? '  lost at stage ' + Object.entries(lostAt).map(([k, n]) => (+k + 1) + ':' + n).join(' ') : '') + (M.boss ? '  <' + M.boss + '>' : ''));
  if (to) process.exitCode = 1;
  P.grantMission(p, id, { ko: [], turns: M.turns }, rand);
}
const med = a => a.length ? a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)].toFixed(1) : '-';
console.log('median turns: per foe in a group ' + med(pace.foe) + ', class-3 boss ' + med(pace[3]) + ', class-5 boss ' + med(pace[5]) + ', ruler ' + med(pace[6]));
