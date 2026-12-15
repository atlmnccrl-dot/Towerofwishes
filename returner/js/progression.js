/* Progression between fights: experience and levels, skill points and the skill trees,
 * gold and the Merchant's prices. Pure: no DOM, runs in Node (test/progression-test.js).
 * The saved record (G.save.prog) is plain JSON; everything else is derived from it. */
(function (root) {
  'use strict';
  const need = (g, f) => root[g] || (typeof globalThis !== 'undefined' && globalThis[g]) || (typeof require !== 'undefined' ? require(f) : null);
  const B = need('Battle', './battle.js'), W = need('World', './world.js'), Roster = need('Roster', './roster.js');
  const BASE_LV = 12, TEAM_MAX = 4;
  // the first four, then the roster in the order its regions are met
  const HEROES = ['ronan', 'lys', 'baird', 'selene'].concat(Object.keys(Roster.UNITS));
  const STARTERS = ['ronan', 'lys', 'baird'];
  /* Star ranks (the author's Last Horizon plan, 2026-12-14: the three starters begin at one star and
   * heroes rank up). A hero's rank is where they start plus their Awakenings, up to five. The
   * starting ranks beyond the three starters are proposals (docs/PROPOSALS.md, "Star ranks"). */
  const STARS = {
    ronan: 1, lys: 1, baird: 1, selene: 4, varric: 5,
    isolde: 3, fenn: 2, odile: 2, corin: 3, wren: 2, sable: 2, quill: 3, thessaly: 3, bram: 2,
    hale: 3, cindra: 3, ottoline: 3, garrick: 2, pip: 2, dagny: 4, nettle: 3, liesel: 3, moss: 3, brannoch: 2,
    edda: 4, lumi: 4, anwen: 3, tolliver: 3, osk: 3, marisol: 4, pearl: 4, jory: 3, tam: 3, kit: 3,
    asha: 4, temur: 4, ilsabet: 4, goran: 4, bao: 3, lume: 4, aubrey: 4,
    vael: 4, soren: 4, astrid: 4, seraphine: 4, aerion: 4, iona: 4,
  };
  const baseStars = id => STARS[id] || 3;
  const awakeMax = id => Math.min(4, 5 - baseStars(id));
  // a hero's rank now, and what it does to their strength (a three-star hero fights at the reference values)
  const rankStars = (p, id) => Math.min(5, baseStars(id) + ((p && p.heroes[id] && p.heroes[id].awake) || 0));
  const RANK_STAT = r => 1 + 0.06 * (r - 3);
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

  // the roster's trees, by role: the same two short branches as the first four's (labels and numbers are proposals)
  const ROLE_TREE = {
    blade:    [['Edge', [['Attack +6%', { atk: 0.06 }], ['Attack +6%', { atk: 0.06 }], ['Break power +15%', { brk: 0.15 }]]], ['Footwork', [['Speed +0.6', { spd: 0.6 }], ['Health +8%', { hp: 0.08 }], ['Max SP +15', { sp: 15 }]]]],
    vanguard: [['Bulwark', [['Defence +10%', { def: 0.10 }], ['Health +10%', { hp: 0.10 }], ['Health +10%', { hp: 0.10 }]]], ['Breaker', [['Attack +6%', { atk: 0.06 }], ['Break power +20%', { brk: 0.20 }], ['Defence +8%', { def: 0.08 }]]]],
    seer:     [['Sight', [['Magic +6%', { mag: 0.06 }], ['Magic +6%', { mag: 0.06 }], ['Break power +15%', { brk: 0.15 }]]], ['Grace', [['Max SP +20', { sp: 20 }], ['Health +8%', { hp: 0.08 }], ['Speed +0.5', { spd: 0.5 }]]]],
    warden:   [['Care', [['Magic +6%', { mag: 0.06 }], ['Max SP +20', { sp: 20 }], ['Magic +6%', { mag: 0.06 }]]], ['Resolve', [['Health +8%', { hp: 0.08 }], ['Defence +8%', { def: 0.08 }], ['Speed +0.5', { spd: 0.5 }]]]],
    shade:    [['Knife', [['Attack +6%', { atk: 0.06 }], ['Attack +6%', { atk: 0.06 }], ['Break power +15%', { brk: 0.15 }]]], ['Step', [['Speed +0.6', { spd: 0.6 }], ['Health +8%', { hp: 0.08 }], ['Max SP +15', { sp: 15 }]]]],
    ranger:   [['Aim', [['Attack +6%', { atk: 0.06 }], ['Attack +6%', { atk: 0.06 }], ['Break power +15%', { brk: 0.15 }]]], ['Fieldcraft', [['Speed +0.6', { spd: 0.6 }], ['Max SP +15', { sp: 15 }], ['Health +8%', { hp: 0.08 }]]]],
  };
  for (const id of Object.keys(Roster.UNITS))
    TREES[id] = ROLE_TREE[Roster.UNITS[id].unitRole].map(([branch, nodes], bi) => ({ branch, nodes: nodes.map(([label, f], i) => Object.assign({ id: id + '_' + 'ab'[bi] + (i + 1), label }, f)) }));

  // the Merchant's prices (items from the fight's own list)
  const SHOP = { tonic: 60, ether: 90, phoenix: 220 };

  // a new game: one starter, chosen by the player (no starter given: the three of a save from before)
  function fresh(starter) {
    const heroes = {};
    for (const id of HEROES) heroes[id] = { lv: BASE_LV, xp: 0, points: 0, nodes: [], uses: {}, awake: 0, gear: { weapon: null, armour: null, charm1: null, charm2: null } };
    const first = STARTERS.includes(starter) ? [starter] : STARTERS.slice();
    return { heroes, starter: STARTERS.includes(starter) ? starter : null, joined: first.slice(), team: first.slice(), stars: {}, memories: 0, bonds: {}, gold: 0, items: { tonic: 3, ether: 2, phoenix: 1 }, cleared: {},
      bag: [], uid: 1, echoes: 0, echo: {}, depth: { floor: 1, best: 0 }, sigils: 0, moons: 0, train: { on: true, at: 0 } };
  }
  // fill in anything missing from an older save
  function normalize(p) {
    const f = fresh();
    if (!p || typeof p !== 'object') return f;
    p.heroes = p.heroes || {};
    for (const id of HEROES) { p.heroes[id] = Object.assign({}, f.heroes[id], p.heroes[id]); p.heroes[id].gear = Object.assign({ weapon: null, armour: null, charm1: null, charm2: null }, p.heroes[id].gear); }
    p.joined = Array.isArray(p.joined) ? p.joined.filter(id => HEROES.includes(id)) : STARTERS.slice();
    if (!STARTERS.includes(p.starter)) p.starter = null;
    for (const id of p.starter ? [p.starter] : STARTERS) if (!p.joined.includes(id)) p.joined.unshift(id);
    p.gold = p.gold | 0; p.items = Object.assign({}, f.items, p.items); p.cleared = p.cleared || {};
    p.bag = Array.isArray(p.bag) ? p.bag.filter(it => it && GEAR[it.base] && RARITY[it.rarity]) : [];
    p.uid = Math.max(p.uid | 0, 1, ...p.bag.map(it => it.uid + 1));
    for (const id of HEROES) for (const sl of SLOTS) if (p.heroes[id].gear[sl] != null && !p.bag.some(it => it.uid === p.heroes[id].gear[sl])) p.heroes[id].gear[sl] = null;
    p.echoes = p.echoes | 0; p.echo = Object.assign({}, p.echo);
    p.depth = Object.assign({ floor: 1, best: 0 }, p.depth); p.sigils = p.sigils | 0; p.moons = p.moons | 0;
    p.train = Object.assign({ on: true, at: 0 }, p.train);
    // a save from before the regions: each ruler already beaten counts as its region's last mission
    for (const [boss, mid] of Object.entries(LEGACY)) if (p.cleared[boss] && !p.cleared[mid]) p.cleared[mid] = p.cleared[boss];
    // a save from before the Frontier (Chapter One's first region): anything already cleared walked it
    if (!p.starter && Object.keys(p.cleared).some(id => !/^frontier_/.test(id) && p.cleared[id])) for (const id of W.REGION.frontier.missions) p.cleared[id] = p.cleared[id] || 1;
    // a save from before the Jungle: a road already walked past it counts it as walked
    const ji = W.REGIONS.findIndex(R => R.id === 'jungle');
    if (ji >= 0 && W.REGIONS.some((R, i) => i > ji && R.missions.some(m => p.cleared[m]))) for (const id of W.REGION.jungle.missions) p.cleared[id] = p.cleared[id] || 1;
    p.stars = Object.assign({}, p.stars);
    p.memories = p.memories | 0; p.bonds = Object.assign({}, p.bonds);
    for (const id of HEROES) { p.heroes[id].uses = Object.assign({}, p.heroes[id].uses); p.heroes[id].awake = Math.max(0, Math.min(awakeMax(id), p.heroes[id].awake | 0)); }
    p.team = (Array.isArray(p.team) ? p.team : []).filter((id, i, a) => p.joined.includes(id) && a.indexOf(id) === i).slice(0, TEAM_MAX);
    if (!p.team.length) p.team = members(p).slice(0, TEAM_MAX);
    sync(p);
    titles(p);
    return p;
  }
  // the starters' shown titles follow their rank
  function titles(p) { if (B.setRank) for (const id of STARTERS) B.setRank(id, rankStars(p, id)); }
  const LEGACY = { varric: 'courtyard_6', guardian: 'ruins_6', archivist: 'archive_6', collector: 'throne_6', unreturned: 'moon_6' };
  // everyone the story has brought this far: who arrives with an opened region, who joined after a cleared mission
  function sync(p) {
    const out = [];
    for (const R of W.REGIONS) {
      if (W.regionOpen(p, R.id)) for (const id of R.arrives || []) if (join(p, id)) out.push(id);
      for (const mid of R.missions) { const M = W.MISSIONS[mid]; if (M.joins && p.cleared[mid]) for (const id of joinsOf(p, M)) if (join(p, id)) out.push(id); }
    }
    return out;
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

  // ===================================================================================
  // Mastery, Awakening, Bonds (structure approved 2026-12-13; costs and sizes are proposals)
  // ===================================================================================
  const AWAKE = { cost: [1, 2, 3, 4], stat: 0.08, spd: 0.4, replay: 0.5 };
  const RANK = ['', 'I', 'II', 'III'];
  const rankOf = n => B.GROWTH.rank.filter(t => (n || 0) >= t).length;
  const mastery = (p, id) => { const o = {}, u = p.heroes[id].uses || {}; for (const k in u) { const r = rankOf(u[k]); if (r) o[k] = r; } return o; };
  const bondKey = (a, b) => a < b ? a + '|' + b : b + '|' + a;
  // pairs who already have a combination of their own (the story's four) keep it
  const hasCombo = (a, b) => Object.values(B.ACTIONS).some(A => A.combo && ((A.owner === a && A.partner === b) || (A.owner === b && A.partner === a)));
  const bonded = (p, a, b) => (p.bonds[bondKey(a, b)] || 0) >= B.GROWTH.bond.at && !hasCombo(a, b);
  // what a fight needs to know of all this, for the heroes in it
  /* Skills and Techniques are learned on the road (proposal points: Skills when the Gatekeeper falls,
   * Techniques when the Courtyard is cleared). A save already past them keeps both. */
  const UNLOCK = { skills: 'courtyard_3', techniques: 'courtyard_6' };
  function learned(p, menu) {
    const mid = UNLOCK[menu]; if (!mid || p.cleared[mid]) return true;
    const at = W.REGIONS.findIndex(R => R.missions.includes(mid));
    return W.REGIONS.some((R, i) => i > at && R.missions.some(m => p.cleared[m]));
  }
  function locks(p) { const o = {}; for (const k in UNLOCK) if (!learned(p, k)) o[k] = true; return o; }
  function fightOpts(p, ids) {
    const hs = ids.filter(id => p.heroes[id]), o = { mastery: {}, awake: {}, bonds: [], locked: locks(p) };
    for (const id of hs) { o.mastery[id] = mastery(p, id); o.awake[id] = p.heroes[id].awake; }
    for (let i = 0; i < hs.length; i++) for (let j = i + 1; j < hs.length; j++) if (bonded(p, hs[i], hs[j])) o.bonds.push([hs[i], hs[j]]);
    return o;
  }
  function canAwaken(p, id) {
    const h = p.heroes[id]; if (!h || !p.joined.includes(id)) return 'unknown';
    if (h.awake >= awakeMax(id)) return 'full';
    return p.memories >= AWAKE.cost[h.awake] ? true : 'no memories';
  }
  function awaken(p, id) {
    if (canAwaken(p, id) !== true) return false;
    p.memories -= AWAKE.cost[p.heroes[id].awake]; p.heroes[id].awake++; titles(p); return true;
  }
  // after a won mission: the skills used grow, the team grows closer, a boss leaves a Memory
  function growth(p, id, run, rand, out, first) {
    const M = W.MISSIONS[id], ids = missionParty(p, id).filter(h => p.heroes[h]);
    out.mastered = []; out.bonded = []; out.memories = 0;
    for (const h of ids) { const u = (run.used || {})[h] || {}, H = p.heroes[h]; H.uses = H.uses || {};
      for (const k in u) { const r0 = rankOf(H.uses[k]); H.uses[k] = (H.uses[k] || 0) + u[k]; const r1 = rankOf(H.uses[k]); if (r1 > r0) out.mastered.push([h, k, r1]); } }
    for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
      const k = bondKey(ids[i], ids[j]), was = bonded(p, ids[i], ids[j]); p.bonds[k] = (p.bonds[k] || 0) + 1;
      if (!was && bonded(p, ids[i], ids[j])) out.bonded.push([ids[i], ids[j]]);
    }
    if (M.boss) { out.memories = first ? (M.ruler ? 2 : 1) : rand && rand() < AWAKE.replay ? 1 : 0; p.memories += out.memories; }
  }

  // the stats a hero fights with: reference values, grown by level, then the tree
  function heroStats(p, id) {
    const base = B.PARTY[id], h = p.heroes[id], n = h.lv - BASE_LV;
    const mod = { atk: 0, mag: 0, def: 0, hp: 0, sp: 0, spd: 0, brk: 0 };
    for (const nid of h.nodes) { const f = findNode(id, nid); if (f) for (const k in mod) if (f.node[k]) mod[k] += f.node[k]; }
    // gear: flat stats from the pieces, then the set bonuses (percent, like the tree)
    const g = gearStats(p, id);
    for (const k of ['atk', 'mag', 'def', 'hp', 'spd', 'brk']) mod[k] += g.pct[k] || 0;
    mod.sp += g.pct.sp || 0;
    // the Depths' Echoes and the New Moon's Sigils: permanent percent for the whole party
    const perm = k => 1 + 0.01 * ((p.echo && p.echo[k]) || 0) + SIGIL.stat * (p.sigils || 0);
    const maxSp = base.maxSp + 3 * n + mod.sp + Math.round(g.flat.sp || 0);
    // Awakening: the first rank is better stats; the second, a passive (a gauge pip in hand and a quicker step)
    if (h.awake >= 1) for (const k of ['hp', 'atk', 'mag', 'def']) mod[k] += AWAKE.stat;
    // the star rank: each star above three is a little stronger, each below a little weaker
    const rk = RANK_STAT(rankStars(p, id));
    if (h.awake >= 2) mod.spd += AWAKE.spd;
    return {
      lv: h.lv, pips: h.awake >= 2 ? Math.max(1, base.pips || 0) : base.pips || 0,
      hp: Math.round((base.hp * (1 + 0.055 * n) + (g.flat.hp || 0)) * (1 + mod.hp) * perm('hp') * rk),
      maxSp, sp: Math.min(maxSp, base.sp + 2 * n),
      atk: Math.round((base.atk * (1 + 0.04 * n) + (g.flat.atk || 0)) * (1 + mod.atk) * perm('atk') * rk),
      mag: Math.round((base.mag * (1 + 0.04 * n) + (g.flat.mag || 0)) * (1 + mod.mag) * perm('mag') * rk),
      def: Math.round((base.def * (1 + 0.04 * n) + (g.flat.def || 0)) * (1 + mod.def) * perm('def') * rk),
      spd: +(base.spd + 0.08 * n + mod.spd + (g.flat.spd || 0)).toFixed(2),
      brkMul: +(1 + mod.brk + (g.flat.brk || 0)).toFixed(3),
    };
  }
  // a guest (Varric in Act IV) fights at the party's level, with no tree and no experience of his own
  function guestStats(p, id) {
    const lv = Math.round(partyLv(p));
    const base = B.PARTY[id], n = lv - BASE_LV;
    return { lv, hp: Math.round(base.hp * (1 + 0.055 * n)), maxSp: base.maxSp + 3 * n, sp: Math.min(base.maxSp + 3 * n, base.sp + 2 * n),
      atk: Math.round(base.atk * (1 + 0.04 * n)), mag: Math.round(base.mag * (1 + 0.04 * n)), def: Math.round(base.def * (1 + 0.04 * n)),
      spd: +(base.spd + 0.08 * n).toFixed(2), brkMul: 1 };
  }
  function partyStats(p) { const o = {}; for (const id of HEROES) o[id] = heroStats(p, id); o.varric = guestStats(p, 'varric'); return o; }
  // everyone who has joined (the roster), and the four chosen to fight (the team)
  const members = p => HEROES.filter(id => p.joined.includes(id));
  function team(p) {
    const t = (p.team || []).filter(id => p.joined.includes(id)).slice(0, TEAM_MAX);
    return t.length ? t : members(p).slice(0, TEAM_MAX);
  }
  function setTeam(p, ids) {
    const t = ids.filter((id, i) => p.joined.includes(id) && ids.indexOf(id) === i).slice(0, TEAM_MAX);
    if (!t.length) return false;
    p.team = t; return true;
  }
  // a hero who joins mid-journey arrives at the team's level, with that level's skill points to spend,
  // and takes a place in the team if one is free
  // who a mission brings: 'starter' is one of the two starters not chosen, the first such mission the
  // first of them, the second the other
  function joinsOf(p, M) {
    const others = STARTERS.filter(h => h !== p.starter);
    const nth = W.ORDER.slice(0, W.ORDER.indexOf(M.id)).filter(id => W.MISSIONS[id].joins === 'starter').length;
    return [].concat(M.joins || []).map(id => id === 'starter' ? others[nth] : id).filter(Boolean);
  }
  function join(p, id) {
    if (p.joined.includes(id) || !B.PARTY[id]) return false;
    const lv = Math.round(partyLv(p));
    p.heroes[id] = { lv, xp: 0, points: lv - BASE_LV, nodes: [], uses: {}, awake: 0, gear: (p.heroes[id] && p.heroes[id].gear) || { weapon: null, armour: null, charm1: null, charm2: null } };
    p.joined.push(id);
    p.team = team(p); if (p.team.length < TEAM_MAX) p.team.push(id);
    return true;
  }

  // ===================================================================================
  // Gear (approved outline: a weapon, armour and two charms per hero; rarity tiers, upgrades, set
  // bonuses, loot). The names, sets and numbers are proposals.
  // ===================================================================================
  const SLOTS = ['weapon', 'armour', 'charm1', 'charm2'];
  const SLOT_NAME = { weapon: 'Weapon', armour: 'Armour', charm1: 'Charm I', charm2: 'Charm II' };
  const RARITY = {
    common:    { name: 'Common', mul: 1, color: '#d9cfe2', w: 64 },
    rare:      { name: 'Rare', mul: 1.35, color: '#59d4ff', w: 26 },
    epic:      { name: 'Epic', mul: 1.75, color: '#b49cff', w: 8.5 },
    legendary: { name: 'Legendary', mul: 2.3, color: '#ffc04a', w: 1.5 },
  };
  const RARITIES = ['common', 'rare', 'epic', 'legendary'];
  // per item level: each base gives these stats (flat; brk is break power, spd speed)
  const GEAR = {
    oath_blade:    { name: 'Oath Blade', slot: 'weapon', set: 'oath', per: { atk: 0.42, mag: 0.12 } },
    tide_staff:    { name: 'Tide Staff', slot: 'weapon', set: 'tide', per: { mag: 0.42, atk: 0.12 } },
    lantern_maul:  { name: 'Lantern Maul', slot: 'weapon', set: 'lantern', per: { atk: 0.32, def: 0.12 } },
    oath_mail:     { name: 'Oath Mail', slot: 'armour', set: 'oath', per: { hp: 2.6, def: 0.2, atk: 0.08 } },
    tide_robe:     { name: 'Tide Robe', slot: 'armour', set: 'tide', per: { hp: 2.2, def: 0.16, sp: 0.5 } },
    lantern_plate: { name: 'Lantern Plate', slot: 'armour', set: 'lantern', per: { hp: 3.6, def: 0.3 } },
    oath_sigil:    { name: 'Oath Sigil', slot: 'charm', set: 'oath', per: { brk: 0.006, atk: 0.12 } },
    tide_pearl:    { name: 'Tide Pearl', slot: 'charm', set: 'tide', per: { sp: 0.8, mag: 0.12 } },
    moon_feather:  { name: 'Moon Feather', slot: 'charm', set: 'tide', per: { spd: 0.022 } },
    lantern_ember: { name: 'Lantern Ember', slot: 'charm', set: 'lantern', per: { hp: 2.2, def: 0.08 } },
  };
  const GEAR_KEYS = Object.keys(GEAR);
  // two and four pieces of one set (percent, added to the tree's)
  const SETS = {
    oath:    { name: 'Crimson Oath', two: { atk: 0.08 }, four: { brk: 0.25, atk: 0.06 }, desc: ['2: Attack +8%', '4: Break power +25%, Attack +6%'] },
    tide:    { name: 'Silver Tide', two: { mag: 0.08 }, four: { sp: 25, spd: 0.6 }, desc: ['2: Magic +8%', '4: Max SP +25, Speed +0.6'] },
    lantern: { name: 'Hollow Lantern', two: { hp: 0.1 }, four: { def: 0.15, hp: 0.06 }, desc: ['2: Health +10%', '4: Defence +15%, Health +6%'] },
  };
  const MAX_UP = 10, BAG_MAX = 60;
  const slotOf = it => GEAR[it.base].slot;
  const fits = (it, sl) => slotOf(it) === (sl === 'charm1' || sl === 'charm2' ? 'charm' : sl);
  function itemStats(it) {
    const g = GEAR[it.base], k = it.ilvl * RARITY[it.rarity].mul * (1 + 0.1 * (it.up || 0)), o = {};
    for (const [s, v] of Object.entries(g.per)) o[s] = s === 'spd' || s === 'brk' ? +(v * k).toFixed(3) : Math.round(v * k);
    return o;
  }
  const itemName = it => (it.up ? '+' + it.up + ' ' : '') + GEAR[it.base].name;
  const byUid = (p, uid) => p.bag.find(it => it.uid === uid) || null;
  const owner = (p, uid) => { for (const id of HEROES) for (const sl of SLOTS) if (p.heroes[id].gear && p.heroes[id].gear[sl] === uid) return { id, sl }; return null; };
  function gearStats(p, id) {
    const flat = {}, pct = {}, sets = {};
    const gear = p.heroes[id].gear || {};
    for (const sl of SLOTS) {
      const it = gear[sl] != null && byUid(p, gear[sl]); if (!it) continue;
      for (const [k, v] of Object.entries(itemStats(it))) flat[k] = (flat[k] || 0) + v;
      const st = GEAR[it.base].set; sets[st] = (sets[st] || 0) + 1;
    }
    for (const [st, n] of Object.entries(sets)) {
      const S = SETS[st];
      for (const b of [n >= 2 && S.two, n >= 4 && S.four]) if (b) for (const [k, v] of Object.entries(b)) pct[k] = (pct[k] || 0) + v;
    }
    return { flat, pct, sets };
  }
  // a new piece: its base, rarity and item level (luck shifts the odds toward the rare end)
  function rollItem(p, rand, ilvl, luck, base) {
    luck = luck || 0;
    const w = RARITIES.map((r, i) => RARITY[r].w * Math.pow(1 + luck, i));
    let x = rand() * w.reduce((a, b) => a + b, 0), ri = 0;
    while (x > w[ri] && ri < 3) { x -= w[ri]; ri++; }
    const it = { uid: p.uid++, base: base || GEAR_KEYS[Math.floor(rand() * GEAR_KEYS.length)], rarity: RARITIES[ri], ilvl: Math.max(1, Math.round(ilvl)), up: 0 };
    p.bag.push(it);
    // a full bag sells its weakest unequipped piece
    if (p.bag.length > BAG_MAX) { const w0 = p.bag.filter(x => !owner(p, x.uid) && x !== it).sort((a, b) => power(a) - power(b))[0]; if (w0) salvage(p, w0.uid); }
    return it;
  }
  const power = it => it.ilvl * RARITY[it.rarity].mul * (1 + 0.1 * (it.up || 0));
  function equip(p, id, sl, uid) {
    const h = p.heroes[id]; if (!h || !SLOTS.includes(sl)) return false;
    if (uid == null) { h.gear[sl] = null; return true; }
    const it = byUid(p, uid); if (!it || !fits(it, sl)) return false;
    const o = owner(p, uid); if (o) p.heroes[o.id].gear[o.sl] = null;   // a piece is worn by one hero at a time
    h.gear[sl] = uid; return true;
  }
  const upgradeCost = it => it.up >= MAX_UP ? null : Math.round(30 * (it.ilvl / 12) * RARITY[it.rarity].mul * Math.pow(it.up + 1, 1.4));
  function upgrade(p, uid) {
    const it = byUid(p, uid), c = it && upgradeCost(it);
    if (!c || p.gold < c) return false;
    p.gold -= c; it.up++; return true;
  }
  const salvageValue = it => Math.round(12 * (it.ilvl / 12) * RARITY[it.rarity].mul * (1 + 0.5 * (it.up || 0)));
  function salvage(p, uid) {
    const i = p.bag.findIndex(it => it.uid === uid); if (i < 0 || owner(p, uid)) return 0;
    const v = salvageValue(p.bag[i]); p.bag.splice(i, 1); p.gold += v; return v;
  }
  // sell every unworn piece of a rarity (and below, if asked)
  function salvageAll(p, rarity) {
    const top = RARITIES.indexOf(rarity); let g = 0, n = 0;
    for (const it of p.bag.slice()) if (RARITIES.indexOf(it.rarity) <= top && !owner(p, it.uid)) { g += salvage(p, it.uid); n++; }
    return { gold: g, count: n };
  }
  function partyLv(p) { const cur = team(p); return cur.reduce((n, k) => n + p.heroes[k].lv, 0) / cur.length; }

  // ===================================================================================
  // The Moonwell Depths (approved outline: an endless dungeon that pays Echoes for permanent
  // upgrades with no cap). Floors, line-ups, Echo prices and numbers are proposals.
  // ===================================================================================
  const DEPTH_KINDS = ['page_wraith', 'ink_hound', 'chained_reader', 'bookbound_sentinel', 'lantern_bearer', 'moon_moth', 'hollow_knight', 'collector_mask'];
  const depthOpen = p => !!p.cleared.guardian;
  // each floor is stronger by a fixed factor: the party keeps up with Echoes, gear and levels until it cannot
  const DEPTH = { hp0: 0.42, hpG: 1.09, atk0: 0.52, atkG: 1.06 };
  function depthFight(p, floor) {
    floor = floor || p.depth.floor;
    let x = floor * 9301 + 49297; const r = () => (x = (x * 233280 + 12345) % 2147483647) / 2147483647;
    // the Moon-Throne's own come up once the Collector has fallen
    const pool = DEPTH_KINDS.slice(0, p.cleared.collector ? 8 : 4);
    const n = floor % 5 === 0 ? 3 : floor < 3 ? 2 : 2 + (r() < 0.5 ? 1 : 0);
    const foes = []; for (let i = 0; i < n; i++) foes.push(pool[Math.floor(r() * pool.length)]);
    const party = team(p);
    return { foes, party, joins: [], act: p.cleared.collector ? 4 : 3, depth: floor, stage: 'depths',
      foeScale: { hp: +(DEPTH.hp0 * Math.pow(DEPTH.hpG, floor - 1)).toFixed(3), atk: +(DEPTH.atk0 * Math.pow(DEPTH.atkG, floor - 1)).toFixed(3), lv: 18 + floor } };
  }
  const ECHO_STATS = { atk: 'Attack', mag: 'Magic', hp: 'Health', def: 'Defence' };
  const echoCost = (p, k) => Math.round(20 * Math.pow(1.16, (p.echo[k] || 0)));
  function buyEcho(p, k) {
    if (!ECHO_STATS[k]) return false;
    const c = echoCost(p, k); if (p.echoes < c) return false;
    p.echoes -= c; p.echo[k] = (p.echo[k] || 0) + 1; return true;
  }

  // ===================================================================================
  // New Moon (approved outline: a reset that pays Moon Sigils, permanent multipliers). What it
  // keeps and the numbers are proposals: it keeps gear, Echoes and Sigils; the story starts over.
  // ===================================================================================
  const SIGIL = { stat: 0.02, gain: 0.05 };
  const newMoonOpen = p => !!p.cleared.unreturned;
  function sigilsFor(p) {
    if (!newMoonOpen(p)) return 0;
    const lv = team(p).reduce((n, id) => n + p.heroes[id].lv - BASE_LV, 0);
    return 3 + Math.floor(p.depth.best / 5) + Math.floor(lv / 15);
  }
  function newMoon(p) {
    const n = sigilsFor(p); if (!n) return 0;
    const f = fresh();
    for (const id of HEROES) p.heroes[id] = Object.assign(f.heroes[id], { gear: p.heroes[id].gear });
    const first = p.starter ? [p.starter] : STARTERS.slice();
    p.joined = first.slice(); p.team = first.slice(); p.stars = {}; p.gold = 0; p.items = f.items; p.cleared = {};
    p.depth = { floor: 1, best: 0 };
    p.sigils += n; p.moons++; titles(p);
    return n;
  }

  // ===================================================================================
  // Training while away (approved outline, optional): the party trains while the game is closed
  // ===================================================================================
  const TRAIN = { perMin: 3, capMin: 8 * 60, minMin: 10 };
  function trainAway(p, now) {
    const t = p.train; if (!t.on) { t.at = now; return null; }
    if (!t.at) { t.at = now; return null; }
    const min = Math.min(TRAIN.capMin, Math.floor((now - t.at) / 60000));
    if (min < TRAIN.minMin) return null;
    t.at = now;
    const xp = Math.round(min * TRAIN.perMin * (1 + 0.15 * (partyLv(p) - BASE_LV)));
    const levels = {};
    for (const id of members(p)) {
      const h = p.heroes[id], lv0 = h.lv; h.xp += xp;
      while (h.xp >= xpToNext(h.lv)) { h.xp -= xpToNext(h.lv); h.lv++; h.points++; }
      if (h.lv > lv0) levels[id] = [lv0, h.lv];
    }
    return { min, xp, levels };
  }

  // rewards for a fight; fallen heroes learn half as much
  const REWARDS = { varric: { xp: 900, gold: 600 }, guardian: { xp: 1400, gold: 900 }, archive_1: { xp: 700, gold: 450 }, archive_2: { xp: 800, gold: 500 }, archivist: { xp: 2000, gold: 1300 },
    throne_1: { xp: 1100, gold: 650 }, throne_2: { xp: 1250, gold: 700 }, collector: { xp: 2600, gold: 1600 }, unreturned: { xp: 4000, gold: 2500 } };
  // depth floors pay a little experience and gold, and Echoes
  const depthReward = f => ({ xp: 160 + 25 * f, gold: 100 + 20 * f, echoes: 8 + 3 * f });
  function grant(p, fightId, koIds, ids, rand) {
    // 'depths' is the next floor down; 'depths_farm' fights the deepest cleared floor again (half the Echoes)
    const farm = fightId === 'depths_farm', isDepth = fightId === 'depths' || farm, f = farm ? Math.max(1, p.depth.best) : isDepth ? p.depth.floor : 0;
    const r0 = isDepth ? depthReward(f) : REWARDS[fightId] || { xp: 300, gold: 150 };
    if (farm) r0.echoes = Math.ceil(r0.echoes / 2);
    const k = 1 + SIGIL.gain * (p.sigils || 0);
    const r = { xp: Math.round(r0.xp * k), gold: Math.round(r0.gold * k) };
    const out = { xp: r.xp, gold: r.gold, levels: {}, drops: [], echoes: 0 };
    p.gold += r.gold;
    if (rand) {
      // loot: one piece a fight, two from a boss or every fifth floor; deeper and later is luckier
      const D = FIGHTS[fightId], boss = isDepth ? f % 5 === 0 : !!(D && D.boss);
      const ilvl = isDepth ? 14 + f * 1.2 : partyLv(p) + 1, luck = isDepth ? Math.min(1.5, f / 25) : (D && D.act || 1) * 0.08 + (boss ? 0.25 : 0);
      for (let i = 0; i < (boss ? 2 : 1); i++) out.drops.push(rollItem(p, rand, ilvl, luck));
    }
    if (isDepth) {
      out.echoes = Math.round(r0.echoes * k); p.echoes += out.echoes; out.floor = f;
      if (!farm) { p.depth.best = Math.max(p.depth.best, f); p.depth.floor = f + 1; }
    }
    share(p, r.xp, koIds, ids || team(p), out);
    if (!isDepth) p.cleared[fightId] = (p.cleared[fightId] || 0) + 1;
    return out;
  }
  // experience for a won fight: those who fought take it all (half if they fell); everyone else who
  // has joined takes half, so the roster keeps up. Guests take none.
  function share(p, xp, koIds, ids, out) {
    const fought = ids.filter(id => p.heroes[id] && p.joined.includes(id));
    for (const id of members(p)) {
      const h = p.heroes[id], in_ = fought.includes(id);
      // (the first four are the story's own party: they are always there, so they always learn in full)
      h.xp += (in_ || W.STORY.includes(id)) && !(koIds || []).includes(id) ? xp : Math.round(xp / 2);
      const lv0 = h.lv;
      while (h.xp >= xpToNext(h.lv)) { h.xp -= xpToNext(h.lv); h.lv++; h.points++; }
      if (h.lv > lv0 && in_) out.levels[id] = [lv0, h.lv];
      else if (h.lv > lv0) (out.bench = out.bench || {})[id] = [lv0, h.lv];
    }
  }

  // ===================================================================================
  // Missions (approved 2026-12-13: stages back to back, three goals, replays). What a mission pays,
  // what a replay pays and what the goals pay are proposals.
  // ===================================================================================
  const MISSION = { pairShare: 0.55, gold: 0.65, replayXp: 0.3, replayGold: 0.5, starGold: 0.25 };
  function missionReward(id) {
    const M = W.MISSIONS[id], R = W.REGION[M.region];
    let tot = 0; for (let l = R.lv[0]; l < R.next; l++) tot += xpToNext(l);
    const xp = Math.round(tot * (R.pair ? MISSION.pairShare : 1) * M.share / 10) * 10;
    return { xp, gold: Math.round(xp * MISSION.gold / 10) * 10 };
  }
  // who fights a mission: the team, or the story's own party for a ruler built before the expansion; plus the region's guest
  function missionParty(p, id) {
    const M = W.MISSIONS[id];
    const ids = M.party ? M.party.filter(h => p.joined.includes(h)) : team(p);
    return M.guest ? ids.concat(M.guest) : ids.slice();
  }
  // one stage of a mission, as the fight it is (carry: what the last stage left of the party)
  function missionFight(p, id, i, carry) {
    const M = W.MISSIONS[id], st = M.stages[i];
    return Object.assign({ mission: id, stageIndex: i, stages: M.stages.length, party: missionParty(p, id), joins: [], act: M.act, level: M.lv, ease: M.ease, bossEase: M.bossEase, plate: M.plate, carry: carry || null },
      st.boss ? { boss: st.boss } : { foes: st.foes.slice() });
  }
  // the three goals, from how the run went: { ko: ids that fell at any point, turns: all stages together }
  const goals = (id, run) => [true, !(run.ko || []).length, run.turns <= W.MISSIONS[id].turns];
  function grantMission(p, id, run, rand) {
    const M = W.MISSIONS[id], r0 = missionReward(id), first = !p.cleared[id];
    const k = 1 + SIGIL.gain * (p.sigils || 0);
    const out = { mission: id, first, xp: Math.round(r0.xp * k * (first ? 1 : MISSION.replayXp)), gold: Math.round(r0.gold * k * (first ? 1 : MISSION.replayGold)),
      levels: {}, drops: [], echoes: 0, stars: goals(id, run), newStars: 0, joined: [] };
    // each goal met for the first time pays a little more; the third, a piece of gear
    const had = p.stars[id] || [false, false, false];
    out.stars.forEach((s, i) => { if (s && !had[i]) out.newStars++; });
    p.stars[id] = out.stars.map((s, i) => s || had[i]);
    out.bonus = Math.round(r0.gold * MISSION.starGold * out.newStars * k); p.gold += out.gold + out.bonus;
    if (rand) {
      const ri = W.REGIONS.indexOf(W.REGION[M.region]), luck = ri * 0.05 + (M.boss ? 0.25 : 0);
      const n = (first ? 1 + (M.boss ? 1 : 0) : rand() < 0.5 ? 1 : 0) + (p.stars[id].every(Boolean) && !had.every(Boolean) ? 1 : 0);
      for (let i = 0; i < n; i++) out.drops.push(rollItem(p, rand, M.lv + 1, luck));
    }
    share(p, out.xp, run.lastKo || [], missionParty(p, id), out);
    growth(p, id, run, rand, out, first);
    p.cleared[id] = (p.cleared[id] || 0) + 1;
    for (const [boss, mid] of Object.entries(LEGACY)) if (mid === id) p.cleared[boss] = (p.cleared[boss] || 0) + 1;   // what the older rules read
    out.joined = sync(p);
    return out;
  }

  function buy(p, item, n) {
    n = n || 1; const cost = SHOP[item] * n;
    if (!SHOP[item] || p.gold < cost) return false;
    p.gold -= cost; p.items[item] = (p.items[item] || 0) + n; return true;
  }

  const api = { UNLOCK, learned, locks, hasCombo, AWAKE, RANK, rankOf, mastery, bonded, bondKey, fightOpts, canAwaken, awaken, TEAM_MAX, team, setTeam, sync, MISSION, missionReward, missionParty, missionFight, goals, grantMission, ROLE_TREE,
    BASE_LV, HEROES, STARTERS, STARS, baseStars, awakeMax, rankStars, RANK_STAT, FIGHTS, members, join, joinsOf, titles, TREES, SHOP, REWARDS, xpToNext, fresh, normalize, canLearn, learn, heroStats, guestStats, partyStats, grant, buy, findNode,
    SLOTS, SLOT_NAME, RARITY, RARITIES, GEAR, SETS, MAX_UP, BAG_MAX, fits, itemStats, itemName, byUid, owner, gearStats, rollItem, power, equip, upgradeCost, upgrade, salvageValue, salvage, salvageAll,
    DEPTH_KINDS, DEPTH, depthOpen, depthFight, depthReward, ECHO_STATS, echoCost, buyEcho, SIGIL, newMoonOpen, sigilsFor, newMoon, TRAIN, trainAway, partyLv };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Prog = api;
})(typeof window !== 'undefined' ? window : globalThis);
