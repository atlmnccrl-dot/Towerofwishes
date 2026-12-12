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
    for (const id of HEROES) heroes[id] = { lv: BASE_LV, xp: 0, points: 0, nodes: [], gear: { weapon: null, armour: null, charm1: null, charm2: null } };
    return { heroes, joined: STARTERS.slice(), gold: 0, items: { tonic: 3, ether: 2, phoenix: 1 }, cleared: {},
      bag: [], uid: 1, echoes: 0, echo: {}, depth: { floor: 1, best: 0 }, sigils: 0, moons: 0, train: { on: true, at: 0 } };
  }
  // fill in anything missing from an older save
  function normalize(p) {
    const f = fresh();
    if (!p || typeof p !== 'object') return f;
    p.heroes = p.heroes || {};
    for (const id of HEROES) { p.heroes[id] = Object.assign({}, f.heroes[id], p.heroes[id]); p.heroes[id].gear = Object.assign({ weapon: null, armour: null, charm1: null, charm2: null }, p.heroes[id].gear); }
    p.joined = Array.isArray(p.joined) ? p.joined.filter(id => HEROES.includes(id)) : STARTERS.slice();
    for (const id of STARTERS) if (!p.joined.includes(id)) p.joined.unshift(id);
    p.gold = p.gold | 0; p.items = Object.assign({}, f.items, p.items); p.cleared = p.cleared || {};
    p.bag = Array.isArray(p.bag) ? p.bag.filter(it => it && GEAR[it.base] && RARITY[it.rarity]) : [];
    p.uid = Math.max(p.uid | 0, 1, ...p.bag.map(it => it.uid + 1));
    for (const id of HEROES) for (const sl of SLOTS) if (p.heroes[id].gear[sl] != null && !p.bag.some(it => it.uid === p.heroes[id].gear[sl])) p.heroes[id].gear[sl] = null;
    p.echoes = p.echoes | 0; p.echo = Object.assign({}, p.echo);
    p.depth = Object.assign({ floor: 1, best: 0 }, p.depth); p.sigils = p.sigils | 0; p.moons = p.moons | 0;
    p.train = Object.assign({ on: true, at: 0 }, p.train);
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
    // gear: flat stats from the pieces, then the set bonuses (percent, like the tree)
    const g = gearStats(p, id);
    for (const k of ['atk', 'mag', 'def', 'hp', 'spd', 'brk']) mod[k] += g.pct[k] || 0;
    mod.sp += g.pct.sp || 0;
    // the Depths' Echoes and the New Moon's Sigils: permanent percent for the whole party
    const perm = k => 1 + 0.01 * ((p.echo && p.echo[k]) || 0) + SIGIL.stat * (p.sigils || 0);
    const maxSp = base.maxSp + 3 * n + mod.sp + Math.round(g.flat.sp || 0);
    return {
      lv: h.lv,
      hp: Math.round((base.hp * (1 + 0.055 * n) + (g.flat.hp || 0)) * (1 + mod.hp) * perm('hp')),
      maxSp, sp: Math.min(maxSp, base.sp + 2 * n),
      atk: Math.round((base.atk * (1 + 0.04 * n) + (g.flat.atk || 0)) * (1 + mod.atk) * perm('atk')),
      mag: Math.round((base.mag * (1 + 0.04 * n) + (g.flat.mag || 0)) * (1 + mod.mag) * perm('mag')),
      def: Math.round((base.def * (1 + 0.04 * n) + (g.flat.def || 0)) * (1 + mod.def) * perm('def')),
      spd: +(base.spd + 0.08 * n + mod.spd + (g.flat.spd || 0)).toFixed(2),
      brkMul: +(1 + mod.brk + (g.flat.brk || 0)).toFixed(3),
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
    p.heroes[id] = { lv, xp: 0, points: lv - BASE_LV, nodes: [], gear: (p.heroes[id] && p.heroes[id].gear) || { weapon: null, armour: null, charm1: null, charm2: null } };
    p.joined.push(id); return true;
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
  const partyLv = p => { const cur = members(p); return cur.reduce((n, k) => n + p.heroes[k].lv, 0) / cur.length; };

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
    const party = members(p);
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
    const lv = members(p).reduce((n, id) => n + p.heroes[id].lv - BASE_LV, 0);
    return 3 + Math.floor(p.depth.best / 5) + Math.floor(lv / 15);
  }
  function newMoon(p) {
    const n = sigilsFor(p); if (!n) return 0;
    const f = fresh();
    for (const id of HEROES) p.heroes[id] = Object.assign(f.heroes[id], { gear: p.heroes[id].gear });
    p.joined = STARTERS.slice(); p.gold = 0; p.items = f.items; p.cleared = {};
    p.depth = { floor: 1, best: 0 };
    p.sigils += n; p.moons++;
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
    for (const id of (ids || members(p)).filter(id => p.heroes[id])) {   // guests take no experience
      const h = p.heroes[id];
      h.xp += (koIds || []).includes(id) ? Math.round(r.xp / 2) : r.xp;
      const lv0 = h.lv;
      while (h.xp >= xpToNext(h.lv)) { h.xp -= xpToNext(h.lv); h.lv++; h.points++; }
      if (h.lv > lv0) out.levels[id] = [lv0, h.lv];
    }
    if (!isDepth) p.cleared[fightId] = (p.cleared[fightId] || 0) + 1;
    return out;
  }

  function buy(p, item, n) {
    n = n || 1; const cost = SHOP[item] * n;
    if (!SHOP[item] || p.gold < cost) return false;
    p.gold -= cost; p.items[item] = (p.items[item] || 0) + n; return true;
  }

  const api = { BASE_LV, HEROES, STARTERS, FIGHTS, members, join, TREES, SHOP, REWARDS, xpToNext, fresh, normalize, canLearn, learn, heroStats, guestStats, partyStats, grant, buy, findNode,
    SLOTS, SLOT_NAME, RARITY, RARITIES, GEAR, SETS, MAX_UP, BAG_MAX, fits, itemStats, itemName, byUid, owner, gearStats, rollItem, power, equip, upgradeCost, upgrade, salvageValue, salvage, salvageAll,
    DEPTH_KINDS, DEPTH, depthOpen, depthFight, depthReward, ECHO_STATS, echoCost, buyEcho, SIGIL, newMoonOpen, sigilsFor, newMoon, TRAIN, trainAway, partyLv };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Prog = api;
})(typeof window !== 'undefined' ? window : globalThis);
