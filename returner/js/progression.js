/* Progression between fights: experience and levels, skill points and the skill trees,
 * gold and the Merchant's prices. Pure: no DOM, runs in Node (test/progression-test.js).
 * The saved record (G.save.prog) is plain JSON; everything else is derived from it. */
(function (root) {
  'use strict';
  const B = root.Battle || (typeof require !== 'undefined' ? require('./battle.js') : null);
  const BASE_LV = 12;
  const HEROES = ['ronan', 'lys', 'baird', 'selene'];
  const STARTERS = ['ronan', 'lys', 'baird'];
  // the fights of the approved outline: who you face, who fights, who joins first
  const FIGHTS = {
    varric:   { boss: 'varric',   party: ['ronan', 'lys', 'baird'] },
    guardian: { boss: 'guardian', party: ['ronan', 'lys', 'baird', 'selene'], joins: ['selene'] },
    // Act III: through the Archive (groups of its own: the kinds are approved, the line-ups are proposals)
    archive_1:{ foes: ['ink_hound', 'page_wraith', 'ink_hound'], party: ['ronan', 'lys', 'baird', 'selene'], joins: ['selene'] },
    archive_2:{ foes: ['chained_reader', 'bookbound_sentinel', 'chained_reader'], party: ['ronan', 'lys', 'baird', 'selene'], joins: ['selene'] },
    archivist:{ boss: 'archivist', party: ['ronan', 'lys', 'baird', 'selene'], joins: ['selene'] },
    // Act IV: the Moon-Throne. Varric fights beside the party as a guest (approved outline); the
    // line-ups are proposals
    throne_1: { foes: ['lantern_bearer', 'moon_moth', 'lantern_bearer'], party: ['ronan', 'lys', 'baird', 'selene', 'varric'], joins: ['selene'], act: 4 },
    throne_2: { foes: ['hollow_knight', 'collector_mask', 'hollow_knight'], party: ['ronan', 'lys', 'baird', 'selene', 'varric'], joins: ['selene'], act: 4 },
    collector:{ boss: 'collector', party: ['ronan', 'lys', 'baird', 'selene', 'varric'], joins: ['selene'], act: 4 },
    unreturned:{ boss: 'unreturned', party: ['ronan', 'lys', 'baird', 'selene'], joins: ['selene'], act: 5 },
  };

  // experience needed to go from lv to lv + 1
  function xpToNext(lv) { return 200 + 100 * (lv - BASE_LV); }

  // Skill trees: two branches per hero, each node needs the one before it. One point each.
  // Only passive nodes for now; nodes that teach new skills wait for the author's approval.
  const TREES = {
    ronan: [
      { branch: 'Edge', nodes: [{ id: 'r_atk1', label: 'Attack +6%', atk: 0.06 }, { id: 'r_atk2', label: 'Attack +6%', atk: 0.06 }, { id: 'r_brk', label: 'Break power +15%', brk: 0.15 }] },
      { branch: 'Footwork', nodes: [{ id: 'r_spd', label: 'Speed +0.6', spd: 0.6 }, { id: 'r_hp', label: 'Health +8%', hp: 0.08 }, { id: 'r_sp', label: 'Max SP +15', sp: 15 }] },
    ],
    lys: [
      { branch: 'Sigil', nodes: [{ id: 'l_mag1', label: 'Magic +6%', mag: 0.06 }, { id: 'l_mag2', label: 'Magic +6%', mag: 0.06 }, { id: 'l_brk', label: 'Break power +15%', brk: 0.15 }] },
      { branch: 'Grace', nodes: [{ id: 'l_sp', label: 'Max SP +20', sp: 20 }, { id: 'l_hp', label: 'Health +8%', hp: 0.08 }, { id: 'l_spd', label: 'Speed +0.5', spd: 0.5 }] },
    ],
    baird: [
      { branch: 'Bulwark', nodes: [{ id: 'b_def', label: 'Defence +10%', def: 0.10 }, { id: 'b_hp1', label: 'Health +10%', hp: 0.10 }, { id: 'b_hp2', label: 'Health +10%', hp: 0.10 }] },
      { branch: 'Breaker', nodes: [{ id: 'b_atk', label: 'Attack +6%', atk: 0.06 }, { id: 'b_brk', label: 'Break power +20%', brk: 0.20 }, { id: 'b_def2', label: 'Defence +8%', def: 0.08 }] },
    ],
    selene: [
      { branch: 'Moon', nodes: [{ id: 's_atk1', label: 'Attack +6%', atk: 0.06 }, { id: 's_atk2', label: 'Attack +6%', atk: 0.06 }, { id: 's_brk', label: 'Break power +15%', brk: 0.15 }] },
      { branch: 'Step', nodes: [{ id: 's_spd', label: 'Speed +0.6', spd: 0.6 }, { id: 's_hp', label: 'Health +8%', hp: 0.08 }, { id: 's_sp', label: 'Max SP +15', sp: 15 }] },
    ],
  };

  // the Merchant's prices (items from the fight's own list)
  const SHOP = { tonic: 60, ether: 90, phoenix: 220 };

  function fresh() {
    const heroes = {};
    for (const id of HEROES) heroes[id] = { lv: BASE_LV, xp: 0, points: 0, nodes: [] };
    return { heroes, joined: STARTERS.slice(), gold: 0, items: { tonic: 3, ether: 2, phoenix: 1 }, cleared: {} };
  }
  // fill in anything missing from an older save
  function normalize(p) {
    const f = fresh();
    if (!p || typeof p !== 'object') return f;
    p.heroes = p.heroes || {};
    for (const id of HEROES) p.heroes[id] = Object.assign({}, f.heroes[id], p.heroes[id]);
    p.joined = Array.isArray(p.joined) ? p.joined.filter(id => HEROES.includes(id)) : STARTERS.slice();
    for (const id of STARTERS) if (!p.joined.includes(id)) p.joined.unshift(id);
    p.gold = p.gold | 0; p.items = Object.assign({}, f.items, p.items); p.cleared = p.cleared || {};
    return p;
  }

  function findNode(id, nodeId) {
    for (const br of TREES[id]) { const i = br.nodes.findIndex(n => n.id === nodeId); if (i >= 0) return { br, i, node: br.nodes[i] }; }
    return null;
  }
  // can this node be bought now? true or a reason
  function canLearn(p, id, nodeId) {
    const h = p.heroes[id], f = findNode(id, nodeId);
    if (!f) return 'unknown';
    if (h.nodes.includes(nodeId)) return 'learned';
    if (f.i > 0 && !h.nodes.includes(f.br.nodes[f.i - 1].id)) return 'locked';
    if (h.points < 1) return 'no points';
    return true;
  }
  function learn(p, id, nodeId) {
    if (canLearn(p, id, nodeId) !== true) return false;
    p.heroes[id].points -= 1; p.heroes[id].nodes.push(nodeId); return true;
  }

  // the stats a hero fights with: reference values, grown by level, then the tree
  function heroStats(p, id) {
    const base = B.PARTY[id], h = p.heroes[id], n = h.lv - BASE_LV;
    const mod = { atk: 0, mag: 0, def: 0, hp: 0, sp: 0, spd: 0, brk: 0 };
    for (const nid of h.nodes) { const f = findNode(id, nid); if (f) for (const k in mod) if (f.node[k]) mod[k] += f.node[k]; }
    const maxSp = base.maxSp + 3 * n + mod.sp;
    return {
      lv: h.lv,
      hp: Math.round(base.hp * (1 + 0.055 * n) * (1 + mod.hp)),
      maxSp, sp: Math.min(maxSp, base.sp + 2 * n),
      atk: Math.round(base.atk * (1 + 0.04 * n) * (1 + mod.atk)),
      mag: Math.round(base.mag * (1 + 0.04 * n) * (1 + mod.mag)),
      def: Math.round(base.def * (1 + 0.04 * n) * (1 + mod.def)),
      spd: +(base.spd + 0.08 * n + mod.spd).toFixed(2),
      brkMul: 1 + mod.brk,
    };
  }
  // a guest (Varric in Act IV) fights at the party's level, with no tree and no experience of his own
  function guestStats(p, id) {
    const cur = members(p), lv = Math.round(cur.reduce((n, k) => n + p.heroes[k].lv, 0) / cur.length);
    const base = B.PARTY[id], n = lv - BASE_LV;
    return { lv, hp: Math.round(base.hp * (1 + 0.055 * n)), maxSp: base.maxSp + 3 * n, sp: Math.min(base.maxSp + 3 * n, base.sp + 2 * n),
      atk: Math.round(base.atk * (1 + 0.04 * n)), mag: Math.round(base.mag * (1 + 0.04 * n)), def: Math.round(base.def * (1 + 0.04 * n)),
      spd: +(base.spd + 0.08 * n).toFixed(2), brkMul: 1 };
  }
  function partyStats(p) { const o = {}; for (const id of HEROES) o[id] = heroStats(p, id); o.varric = guestStats(p, 'varric'); return o; }
  const members = p => HEROES.filter(id => p.joined.includes(id));
  // a hero who joins mid-journey arrives at the party's level, with that level's skill points to spend
  function join(p, id) {
    if (p.joined.includes(id)) return false;
    const cur = members(p), lv = Math.round(cur.reduce((n, k) => n + p.heroes[k].lv, 0) / cur.length);
    p.heroes[id] = { lv, xp: 0, points: lv - BASE_LV, nodes: [] };
    p.joined.push(id); return true;
  }

  // rewards for a fight; fallen heroes learn half as much
  const REWARDS = { varric: { xp: 900, gold: 600 }, guardian: { xp: 1400, gold: 900 }, archive_1: { xp: 700, gold: 450 }, archive_2: { xp: 800, gold: 500 }, archivist: { xp: 2000, gold: 1300 },
    throne_1: { xp: 1100, gold: 650 }, throne_2: { xp: 1250, gold: 700 }, collector: { xp: 2600, gold: 1600 }, unreturned: { xp: 4000, gold: 2500 } };
  function grant(p, fightId, koIds, ids) {
    const r = REWARDS[fightId] || { xp: 300, gold: 150 };
    const out = { xp: r.xp, gold: r.gold, levels: {} };
    p.gold += r.gold;
    for (const id of (ids || members(p)).filter(id => p.heroes[id])) {   // guests take no experience
      const h = p.heroes[id];
      h.xp += (koIds || []).includes(id) ? Math.round(r.xp / 2) : r.xp;
      const lv0 = h.lv;
      while (h.xp >= xpToNext(h.lv)) { h.xp -= xpToNext(h.lv); h.lv++; h.points++; }
      if (h.lv > lv0) out.levels[id] = [lv0, h.lv];
    }
    p.cleared[fightId] = (p.cleared[fightId] || 0) + 1;
    return out;
  }

  function buy(p, item, n) {
    n = n || 1; const cost = SHOP[item] * n;
    if (!SHOP[item] || p.gold < cost) return false;
    p.gold -= cost; p.items[item] = (p.items[item] || 0) + n; return true;
  }

  const api = { BASE_LV, HEROES, STARTERS, FIGHTS, members, join, TREES, SHOP, REWARDS, xpToNext, fresh, normalize, canLearn, learn, heroStats, guestStats, partyStats, grant, buy, findNode };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Prog = api;
})(typeof window !== 'undefined' ? window : globalThis);
