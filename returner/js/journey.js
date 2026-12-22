/* The journey between fights (approved outline, docs/STORY.md): the act map, the party's skill
 * trees and the Merchant's shop. Uses the big list menu on the right; the left side shows the
 * acts, a hero's tree, or the goods. All rules live in progression.js. */
(function (root) {
  'use strict';
  const E = root.E, U = root.HUD, C = root.Cine, P = root.Prog, B = root.Battle, WD = root.World, RO = root.Roster, KM = root.Kingdom;
  const W = E.W, H = E.H;
  const J = root.Journey = { G: null, view: 'map', hero: null, sel: {} };
  const COL = U.COL;

  const ACTS = [
    { id: 'varric', num: 'I', name: 'The Courtyard', short: 'The Courtyard', sub: B.VARRIC.name + ' — The Returner', ready: true },
    { id: 'guardian', num: 'II', name: 'The Drowned Ruins', short: 'Drowned Ruins', sub: 'Ancient Guardian Ω · Selene joins', ready: true, needs: 'varric' },
    { id: 'archivist', num: 'III', name: 'The Hollow Archive', short: 'Hollow Archive', sub: 'The Archivist', ready: true, needs: 'guardian',
      steps: ['archive_1', 'archive_2', 'archivist'] },
    { id: 'collector', num: 'IV', name: 'The Moon-Throne', short: 'Moon-Throne', sub: 'The Collector · Varric fights beside you', ready: true, needs: 'archivist',
      steps: ['throne_1', 'throne_2', 'collector'] },
    { id: 'unreturned', num: 'V', name: 'The Unreturned', short: 'The Unreturned', sub: 'Inside the Moon · the last battle', ready: true, needs: 'collector' },
  ];
  J.ACTS = ACTS;
  const ITEM_IC = { tonic: 'motes_gold', ether: 'motes_cyan', phoenix: 'flame_gold' };
  // a short notice on the journey (training while away, the New Moon): above the menu when there is room
  const notice = n => { n.t = E.realT; J.notice = n; };
  const S_FLASH = () => root.Scene && root.Scene.flash && root.Scene.flash('#e6d2ff', 0.8, 600);

  const prog = () => J.G.save.prog;
  const save = () => J.G.store();
  const isOpen = a => !a.needs || !!prog().cleared[a.needs];
  // an act with steps plays them in order: its next fight is the first not yet won (the boss once all are)
  const nextFight = a => (a.steps || [a.id]).find(f => !prog().cleared[f]) || a.id;
  const stepNo = a => a.steps ? a.steps.indexOf(nextFight(a)) + 1 : 0;
  const actSub = a => {
    if (a.id === 'unreturned' && J.G.save.ending) return 'Ending: ' + (J.G.save.ending === 'remembered' ? 'Remembered' : 'Unreturned');
    if (!a.steps || prog().cleared[a.id]) return a.sub;
    const k = stepNo(a); return k < a.steps.length ? 'Battle ' + k + ' of ' + a.steps.length : a.sub;
  };

  J.open = function (G, view, hero) {
    J.G = G; J.view = view || 'map'; J.hero = hero || null; G.mission = null; J.drag = null;
    // back from a mission: the map, with its region picked
    // (once that region is cleared, the region the party moves on to)
    if (J.view === 'map' && G.fightId && WD.MISSIONS[G.fightId]) {
      J.region = WD.MISSIONS[G.fightId].region;
      const rid = WD.regionCleared(prog(), J.region) ? KM.current(prog()) : J.region;
      J.sel.map = WD.REGIONS.findIndex(R => R.id === rid);
    }
    if (G.endCard) { C.drop(G.endCard); G.endCard = null; }
    G.screen = 'journey'; G.st = null; U.info = null; U.setContext(null);
    E.audio.playMusic('awakening', 1500);
    U.show.top = 0; U.show.turn = 0; U.show.cards = 0;
    // training while away (optional): the party trained while the game was closed
    const tr = P.trainAway(prog(), Date.now());
    if (tr) {
      save();
      const lv = Object.entries(tr.levels).map(([id, [a, b]]) => B.PARTY[id].name + ' reached Lv ' + b + '!');
      notice({ title: 'While you were away', sub: 'Trained ' + (tr.min >= 60 ? Math.floor(tr.min / 60) + ' h ' : '') + (tr.min % 60) + ' min  ·  +' + tr.xp + ' XP each', lines: lv.length ? lv.slice(0, 2) : ['The party kept training.'], color: '#ffd27a' });
    }
    // the map: the camera glides along the road to where the party stands; places reached since the
    // map last saw them come out of the fog once it arrives
    const cur = KM.current(prog());
    if (KM.init()) {
      G.save.mapSeen = KM.prepareLift(prog(), G.save.mapSeen);
      KM.glideTo(cur, J.camAt && J.camAt !== cur ? J.camAt : null, () => KM.startLift());
      J.camAt = cur; J.focus = null;
    }
    if (J.sel.map == null) J.sel.map = Math.max(0, WD.REGIONS.findIndex(R => R.id === cur));
    save();
    build();
  };

  function build() {
    const p = prog(), sel = J.sel[J.view + (J.hero || '')] || 0;
    let items;
    if (J.view === 'starter') {
      items = P.STARTERS.map(id => ({ label: B.PARTY[id].name, starter: id, cost: stars(P.baseStars(id)) + '  ' + roleName(id), costCol: '#ffd27a' }));
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'map') {
      const pts = P.members(p).reduce((n, id) => n + p.heroes[id].points, 0);
      items = WD.REGIONS.map(R => { const open = WD.regionOpen(p, R.id), n = WD.regionProgress(p, R.id);
        return { label: R.name, region: R.id, ok: open, cost: !open ? 'Sealed' : n >= R.missions.length ? 'Cleared' : n + ' / ' + R.missions.length, costCol: !open ? '#6f6680' : n >= R.missions.length ? '#8fe6ff' : '#ff5f97' }; });
      const dOpen = P.depthOpen(p);
      items.push({ label: 'Moonwell Depths', go: 'depths', ok: dOpen, cost: dOpen ? 'Floor ' + p.depth.floor : 'Sealed', costCol: dOpen ? '#8fffe8' : '#6f6680' });
      items.push({ label: 'The story so far', go: 'story' });
      items.push({ label: 'Team', go: 'team', cost: P.team(p).length + ' / ' + P.TEAM_MAX, costCol: '#d9cfe2' });
      items.push({ label: 'Party', go: 'party', cost: pts ? pts + ' point' + (pts > 1 ? 's' : '') : '', costCol: '#ffd27a' });
      items.push({ label: 'Gear', go: 'gear', cost: p.bag.length + ' / ' + P.BAG_MAX, costCol: '#d9cfe2' });
      items.push({ label: 'The Merchant', go: 'shop', cost: p.gold + ' g', costCol: '#ffd27a' });
      if (P.newMoonOpen(p) || p.moons) items.push({ label: 'New Moon', go: 'newmoon', cost: P.sigilsFor(p) ? '+' + P.sigilsFor(p) + ' Sigils' : '', costCol: '#e6d2ff' });
      items.push({ label: 'Title', go: 'title' });
    } else if (J.view === 'region') {
      items = WD.REGION[J.region].missions.map(id => missionItem(p, id));
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'team') {
      const t = P.team(p);
      items = J.pending ? [{ label: 'Begin the mission', begin: true, cost: 'Lv ' + WD.MISSIONS[J.pending].lv, costCol: '#ff5f97' }] : [];
      for (const id of P.members(p)) { const k = t.indexOf(id);
        items.push({ label: B.PARTY[id].name + '  ·  Lv ' + p.heroes[id].lv, pick: id, cost: k >= 0 ? 'In team · ' + (k + 1) : roleName(id), costCol: k >= 0 ? '#8fe6ff' : '#a99fb8' }); }
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'party') {
      items = P.members(p).map(id => ({ label: B.PARTY[id].name + '  ·  Lv ' + p.heroes[id].lv, hero: id, cost: p.heroes[id].points ? p.heroes[id].points + ' pt' : '', costCol: '#ffd27a' }));
      items.push({ label: 'Train while away', train: true, cost: p.train.on ? 'On' : 'Off', costCol: p.train.on ? '#8fe6ff' : '#6f6680' });
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'depths') {
      items = [{ label: 'Descend · Floor ' + p.depth.floor, fight: 'depths', cost: 'Fight', costCol: '#ff5f97' }];
      if (p.depth.best) items.push({ label: 'Farm · Floor ' + p.depth.best, fight: 'depths_farm', cost: '½ Echoes', costCol: '#8fffe8' });
      for (const k of Object.keys(P.ECHO_STATS)) {
        const c = P.echoCost(p, k);
        items.push({ label: 'Echo of ' + P.ECHO_STATS[k] + '  ·  ' + (p.echo[k] || 0), echo: k, ok: p.echoes >= c, cost: c + ' Echoes', costCol: p.echoes >= c ? '#8fffe8' : '#6f6680' });
      }
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'gear') {
      items = P.members(p).map(id => ({ label: B.PARTY[id].name, hero: id, cost: P.SLOTS.filter(sl => p.heroes[id].gear[sl] != null).length + ' / 4 worn', costCol: '#d9cfe2' }));
      for (const r of ['common', 'rare']) {
        const n = p.bag.filter(it => P.RARITIES.indexOf(it.rarity) <= P.RARITIES.indexOf(r) && !P.owner(p, it.uid)).length;
        items.push({ label: 'Sell spare ' + (r === 'common' ? 'Common' : 'Common & Rare'), sell: r, ok: n > 0, cost: n + ' piece' + (n === 1 ? '' : 's'), costCol: n ? '#ffd27a' : '#6f6680' });
      }
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'kit') {
      items = P.SLOTS.map(sl => { const it = P.byUid(p, p.heroes[J.hero].gear[sl]);
        return { label: P.SLOT_NAME[sl] + ' · ' + (it ? P.itemName(it) : 'empty'), slot: sl, cost: it ? P.RARITY[it.rarity].name : '', costCol: it ? P.RARITY[it.rarity].color : '#6f6680' }; });
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'slot') {
      const cur = P.byUid(p, p.heroes[J.hero].gear[J.slot]);
      items = [];
      if (cur) {
        const c = P.upgradeCost(cur);
        items.push({ label: 'Upgrade ' + P.itemName(cur), up: cur.uid, ok: !!c && p.gold >= c, cost: c ? c + ' g' : 'Max', costCol: c && p.gold >= c ? '#ffd27a' : '#6f6680' });
        items.push({ label: 'Take it off', off: true });
      }
      const pool = p.bag.filter(it => P.fits(it, J.slot) && it.uid !== (cur && cur.uid)).sort((a, b) => P.power(b) - P.power(a));
      for (const it of pool) {
        const o = P.owner(p, it.uid);
        items.push({ label: P.itemName(it) + (o ? '  (' + B.PARTY[o.id].name + ')' : ''), wear: it.uid, cost: P.RARITY[it.rarity].name + ' ' + it.ilvl, costCol: P.RARITY[it.rarity].color });
      }
      if (!pool.length && !cur) items.push({ label: 'Nothing for this slot yet', ok: false });
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'newmoon') {
      const n = P.sigilsFor(p);
      items = [{ label: J.sure ? 'Yes: begin the New Moon' : 'Begin the New Moon', moon: true, ok: n > 0, cost: n ? '+' + n + ' Sigils' : 'Finish the story', costCol: n ? '#e6d2ff' : '#6f6680' },
        { label: 'Back', back: true }];
    } else if (J.view === 'tree') {
      const h = p.heroes[J.hero], ca = P.canAwaken(p, J.hero);
      const rk = P.rankStars(p, J.hero);
      items = [{ label: ca === 'full' ? 'Rank ' + stars(rk) : 'Rank up to ' + stars(rk + 1), awaken: true, ok: ca === true,
        cost: ca === 'full' ? 'Done' : P.AWAKE.cost[h.awake] + ' Memor' + (P.AWAKE.cost[h.awake] > 1 ? 'ies' : 'y') + ' (' + p.memories + ')', costCol: ca === true ? '#e6d2ff' : '#6f6680' }];
      for (const br of P.TREES[J.hero]) br.nodes.forEach((n, i) => {
        const c = P.canLearn(p, J.hero, n.id);
        items.push({ label: br.branch + ' ' + 'I'.repeat(i + 1) + ' · ' + n.label, node: n.id, ok: c === true || c === 'learned',
          cost: c === 'learned' ? 'Learned' : c === 'locked' ? 'Locked' : '1 pt', costCol: c === 'learned' ? '#8fe6ff' : c === true ? '#ffd27a' : '#6f6680' });
      });
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'shop') {
      items = Object.keys(P.SHOP).map(k => ({ label: B.ITEMS[k].name + '  ×' + (p.items[k] || 0), item: k, ok: p.gold >= P.SHOP[k], cost: P.SHOP[k] + ' g', costCol: p.gold >= P.SHOP[k] ? '#ffd27a' : '#6f6680' }));
      items.push({ label: 'Back', back: true });
    }
    U.setMenu(items, 'list', Math.min(sel, items.length - 1));
    // the map has its own panel and bar: the list menu steps aside
    E.tween(U.show, { menu: J.view === 'map' ? 0 : 1 }, J.view === 'map' ? 150 : 300, 'out');
  }
  J.build = build;
  // one mission as a row: the region view's list and the map's panel
  function missionItem(p, id) {
    const M = WD.MISSIONS[id], open = WD.missionOpen(p, id), st = p.stars[id] || [];
    return { label: 'Mission ' + M.n + (M.ruler && M.boss ? '  ·  ' + B.BOSSES[M.boss].name.replace(/ —.*/, '') : ''), mission: id, ok: open,
      cost: !open ? 'Sealed' : p.cleared[id] ? [0, 1, 2].map(i => st[i] ? '\u25c6' : '\u25c7').join('') : 'Lv ' + M.lv, costCol: !open ? '#6f6680' : p.cleared[id] ? '#ffd27a' : '#ff5f97' };
  }
  // who joins when a mission is cleared (or that the story's party fights it)
  function joinsText(p, M) {
    const nj = P.joinsOf(p, M).filter(h => !p.joined.includes(h));
    return nj.length ? nj.map(h => B.PARTY[h].name).join(' and ') + (nj.length > 1 ? ' join' : ' joins') + ' when it is cleared.' : M.party ? 'Fought by the story’s own party.' : '';
  }
  // a mission chosen: the team first (a ruler built before the expansion goes straight in)
  function chooseMission(id, from) {
    E.audio.play('ui_ok', { vol: 0.6 });
    if (WD.MISSIONS[id].party) return begin(id);
    J.pending = id; J.pendFrom = from; J.view = 'team'; J.sel.team = 0; build();
  }
  const ROLE0 = { ronan: 'Blade', lys: 'Seer', baird: 'Vanguard', selene: 'Shade' };
  const stars = n => '\u2605'.repeat(n);
  // the three starters' reasons for setting out (the author's Last Horizon plan, 2026-12-14)
  const WHY = {
    ronan: 'Wants to become a legendary warrior and escape an ordinary life.',
    lys: 'Wants to discover the origins of magic and explore forbidden civilizations.',
    baird: 'Wants to travel beyond the known borders and find his missing family.',
  };
  // a new game asks for a starter first; a save from before (or with progress) goes straight on
  J.needsStarter = p => !p.starter && !Object.keys(p.cleared || {}).length && P.members(p).every(id => p.heroes[id].lv === P.BASE_LV && !p.heroes[id].xp);
  const roleName = id => B.PARTY[id].roleName || ROLE0[id] || '';

  function back() {
    E.audio.play('ui_back', { vol: 0.5 });
    J.sure = false;
    if (J.view === 'tree') { J.view = 'party'; J.hero = null; }
    else if (J.view === 'team' && J.pending) { J.pending = null; J.view = J.pendFrom || 'region'; }
    else if (J.view === 'region' || J.view === 'team') { J.view = 'map'; }
    else if (J.view === 'slot') { J.view = 'kit'; J.slot = null; }
    else if (J.view === 'kit') { J.view = 'gear'; J.hero = null; }
    else if (J.view === 'party' || J.view === 'shop' || J.view === 'depths' || J.view === 'gear' || J.view === 'newmoon') J.view = 'map';
    else { E.tween(U.show, { menu: 0 }, 200); return J.G.toTitle(); }
    build();
  }

  function confirm() {
    const it = U.menu.items[U.menu.sel], p = prog();
    J.sel[J.view + (J.hero || '')] = U.menu.sel;
    if (it.back) return back();
    if (J.view === 'starter') {
      E.audio.play('ui_ok', { vol: 0.6 });
      const keep = p.train; J.G.save.prog = P.fresh(it.starter); J.G.save.prog.train = keep;
      J.view = 'map'; J.sel = {}; save();
      // who you are and what you want (the author's words), then the map
      root.Film.hero(J.G, it.starter, WHY[it.starter]).then(() => { J.G.screen = 'journey'; build(); });
      return;
    }
    if (J.view === 'map') {
      if (it.region) {
        if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
        E.audio.play('ui_ok', { vol: 0.6 });
        J.region = it.region; J.view = 'region';
        const nx = WD.REGION[it.region].missions.findIndex(id => WD.missionOpen(p, id) && !p.cleared[id]);
        J.sel.region = nx < 0 ? 0 : nx; build(); return;
      }
      if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
      E.audio.play('ui_ok', { vol: 0.6 });
      if (it.go === 'title') { E.tween(U.show, { menu: 0 }, 200); return J.G.toTitle(); }
      if (it.go === 'story') { root.Film.prologue(J.G).then(() => { J.G.screen = 'journey'; build(); }); return; }
      J.view = it.go; build(); return;
    }
    if (J.view === 'region') {
      if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
      // a ruler built before the expansion is fought by the story's own party; every other mission by the team
      return chooseMission(it.mission, 'region');
    }
    if (J.view === 'team') {
      if (it.begin) { E.audio.play('ui_ok', { vol: 0.6 }); const id = J.pending; J.pending = null; return begin(id); }
      const t = P.team(p).slice(), k = t.indexOf(it.pick);
      if (k >= 0) { if (t.length < 2) { E.audio.play('ui_back', { vol: 0.5 }); return; } t.splice(k, 1); }
      else if (t.length >= P.TEAM_MAX) { E.audio.play('ui_back', { vol: 0.5 }); notice({ title: 'The team is full', sub: 'Four fight at a time', lines: ['Take someone out first.'], color: '#ff9fbf' }); return; }
      else t.push(it.pick);
      P.setTeam(p, t); save(); E.audio.play('ui_ok', { vol: 0.6 }); build(); return;
    }
    if (J.view === 'party') {
      if (it.train) { p.train.on = !p.train.on; p.train.at = Date.now(); save(); E.audio.play('ui_ok', { vol: 0.6 }); build(); return; }
      E.audio.play('ui_ok', { vol: 0.6 }); J.view = 'tree'; J.hero = it.hero; build(); return;
    }
    if (J.view === 'depths') {
      if (it.fight) {
        E.audio.play('ui_ok', { vol: 0.6 }); E.tween(U.show, { menu: 0 }, 200);
        J.G.screen = 'battle-wait'; J.G.startBattle(it.fight); return;
      }
      if (P.buyEcho(p, it.echo)) { E.audio.play('heal', { vol: 0.6 }); E.audio.play('ting', { vol: 0.5 }); J.flash = { echo: it.echo, t: E.realT }; save(); }
      else E.audio.play('ui_back', { vol: 0.5 });
      build(); return;
    }
    if (J.view === 'gear') {
      if (it.sell) {
        if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
        const r = P.salvageAll(p, it.sell); save(); E.audio.play('ting', { vol: 0.7 });
        J.flash = { sold: r.gold, t: E.realT }; build(); return;
      }
      E.audio.play('ui_ok', { vol: 0.6 }); J.view = 'kit'; J.hero = it.hero; build(); return;
    }
    if (J.view === 'kit') { E.audio.play('ui_ok', { vol: 0.6 }); J.view = 'slot'; J.slot = it.slot; J.sel['slot' + J.hero] = 0; build(); return; }
    if (J.view === 'slot') {
      if (it.ok === false && !it.wear) { E.audio.play('ui_back', { vol: 0.5 }); return; }
      if (it.up) { if (P.upgrade(p, it.up)) { E.audio.play('ting', { vol: 0.7 }); E.audio.play('heal', { vol: 0.5 }); J.flash = { up: it.up, t: E.realT }; save(); } else E.audio.play('ui_back', { vol: 0.5 }); build(); return; }
      if (it.off) { P.equip(p, J.hero, J.slot, null); save(); E.audio.play('ui_ok', { vol: 0.6 }); build(); return; }
      if (it.wear) { P.equip(p, J.hero, J.slot, it.wear); save(); E.audio.play('equip', { vol: 0.7 }); E.audio.play('ui_ok', { vol: 0.4 }); J.view = 'kit'; J.slot = null; build(); return; }
    }
    if (J.view === 'newmoon') {
      if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
      if (!J.sure) { J.sure = true; E.audio.play('ui_move', { vol: 0.6 }); build(); return; }
      J.sure = false;
      const n = P.newMoon(p);
      // the world forgets: the Merchant's choice and the ending go with the story
      J.G.save.skybreakerOwner = null; J.G.save.ending = null; J.G.save.seen = {};
      save(); E.audio.play('bell'); S_FLASH();
      notice({ title: 'The New Moon', sub: '+' + n + ' Moon Sigils  ·  ' + p.sigils + ' in all', lines: ['The story begins again.', 'Gear, Echoes and Sigils stay with you.'], color: '#e6d2ff' });
      J.view = 'map'; build(); return;
    }
    if (J.view === 'tree' && it.awaken) {
      if (P.awaken(p, J.hero)) { E.audio.play('heal', { vol: 0.7 }); E.audio.play('ting', { vol: 0.6 }); J.flash = { awake: true, t: E.realT }; save(); }
      else E.audio.play('ui_back', { vol: 0.5 });
      build(); return;
    }
    if (J.view === 'tree') {
      if (P.learn(p, J.hero, it.node)) { E.audio.play('heal', { vol: 0.6 }); E.audio.play('ting', { vol: 0.5 }); J.flash = { node: it.node, t: E.realT }; save(); }
      else E.audio.play('ui_back', { vol: 0.5 });
      build(); return;
    }
    if (J.view === 'shop') {
      if (P.buy(p, it.item, 1)) { E.audio.play('buy', { vol: 0.8 }); J.flash = { item: it.item, t: E.realT }; save(); }
      else E.audio.play('ui_back', { vol: 0.5 });
      build();
    }
  }

  function begin(id) {
    E.tween(U.show, { menu: 0 }, 200);
    J.G.mission = null; J.G.screen = 'battle-wait'; J.G.startBattle(id);
  }

  J.input = function (type, p) {
    if (J.view === 'map') return mapInput(type, p);
    if (type === 'up') return true;
    const n = U.menu.items.length;
    if (type === 'key' && (p === 'i' || p === 'I')) { J.info = !J.info; return true; }
    if (type === 'key') {
      if (J.stands() && (p === 'ArrowLeft' || p === 'ArrowRight')) p = p === 'ArrowLeft' ? 'ArrowUp' : 'ArrowDown';
      if (p === 'ArrowUp' || p === 'w') { U.menu.sel = (U.menu.sel - 1 + n) % n; E.audio.play('ui_move', { vol: 0.35 }); }
      else if (p === 'ArrowDown' || p === 's') { U.menu.sel = (U.menu.sel + 1) % n; E.audio.play('ui_move', { vol: 0.35 }); }
      else if (p === 'Enter' || p === ' ' || p === 'z') confirm();
      else if (p === 'Escape' || p === 'Backspace' || p === 'x') back();
      return true;
    }
    if (J.stands()) { const r = standInput(type, p); if (r) return true; }
    if (type === 'move' && root.matchMedia && root.matchMedia('(hover: hover)').matches) { const i = U.hitMenu(p); if (i >= 0) U.menu.sel = i; }
    if (type === 'key' && (p === 'i' || p === 'I')) { J.info = !J.info; return true; }
    if (type === 'down' && J.infoHit && Math.hypot(p.x - J.infoHit.x, p.y - J.infoHit.y) < J.infoHit.r + 10) { J.info = !J.info; E.audio.play('ui_move', { vol: 0.35 }); return true; }
    if (type === 'down') {
      const i = U.hitMenu(p);
      if (i >= 0) { if (i === U.menu.sel) confirm(); else { U.menu.sel = i; E.audio.play('ui_move', { vol: 0.35 }); } }
    }
    return true;
  };

  // ---- drawing ------------------------------------------------------------------------------
  const txt = (...a) => U.txt(...a);
  function frame(ctx, x, y, w, h, lit) {
    if (U.kit && U.kit(ctx, 'panel_orn', x, y, w, h, { k: 3 })) {
      if (lit) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; U.kit(ctx, 'frame_sel', x - 8, y - 8, w + 16, h + 16, { k: 2, alpha: 0.55 }); ctx.restore(); }
      return;
    }
    U.nine(ctx, E.img.ui_menu_panel, x, y, w, h, 18, 2);
    if (lit) { ctx.save(); ctx.strokeStyle = '#ff5f97'; ctx.lineWidth = 3; ctx.shadowColor = '#ff5f97'; ctx.shadowBlur = 14; ctx.strokeRect(x + 10, y + 10, w - 20, h - 20); ctx.restore(); }
  }
  // how much room the left side has (up to the menu)
  function leftArea() {
    const L = U.menuLayout();
    return { x0: -E.OX + 40, x1: -E.OX + 40 + (L.x - 80 + E.OX) / (J.zoom || 1) };
  }
  function title(ctx, s, sub) {
    const { x0 } = leftArea();
    C.caText(ctx, s, x0 + 10, 88, 62, '#f4f0ff', { align: 'left', spread: 0, weight: 700 });
    if (sub) txt(ctx, sub, x0 + 14, 156, 28, COL.dim);
  }
  function diamond(ctx, x, y, r, fill, stroke) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4);
    if (fill) { ctx.fillStyle = fill; ctx.fillRect(-r, -r, 2 * r, 2 * r); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 3; ctx.strokeRect(-r, -r, 2 * r, 2 * r); }
    ctx.restore();
  }

  // ---- the map: the kingdom drawn large, a stop for every region, a panel for the one picked -----------
  const PX = '"Chakra Petch"';
  const GOLD = '#ffcc5a', GOLD_D = '#aa6e28', INK = 'rgba(14,10,22,0.9)', CREAM = '#f0e4d2', DIMC = '#968caa', LOCKC = '#5a5070';
  const ptxt = (ctx, s, x, y, size, col, opt) => txt(ctx, s, x, y, size, col, Object.assign({ font: PX, weight: 500 }, opt || {}));
  const fitSize = (ctx, s, size, maxW, weight) => { for (let k = size; k > 12; k -= 2) { ctx.font = (weight || 500) + ' ' + k + 'px ' + PX; if (ctx.measureText(s).width <= maxW) return k; } return 12; };
  function wrap(ctx, s, maxW, size) {
    ctx.font = '500 ' + size + 'px ' + PX; const out = []; let cur = '';
    for (const w of s.split(/\s+/).filter(Boolean)) { const t = cur ? cur + ' ' + w : w; if (cur && ctx.measureText(t).width > maxW) { out.push(cur); cur = w; } else cur = t; }
    if (cur) out.push(cur); return out;
  }
  // a flat pixel panel: dark ink, a gold (or dim) edge and an inner line, clipped corners
  function box(ctx, x, y, w, h, edge, fill, lw) {
    x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h); const c = lw || 3;
    ctx.fillStyle = fill || INK; ctx.fillRect(x + c, y, w - 2 * c, h); ctx.fillRect(x, y + c, w, h - 2 * c);
    ctx.fillStyle = edge || GOLD_D;
    ctx.fillRect(x + c, y, w - 2 * c, c); ctx.fillRect(x + c, y + h - c, w - 2 * c, c); ctx.fillRect(x, y + c, c, h - 2 * c); ctx.fillRect(x + w - c, y + c, c, h - 2 * c);
  }
  const ICONS = {
    story: ['##.....##', '####.####', '####.####', '####.####', '####.####', '####.####', '.###.###.'],
    check: ['.......#', '......##', '#....##.', '##..##..', '.####...', '..##....'],
    lock: ['..###..', '.#...#.', '.#...#.', '#######', '###.###', '###.###', '#######'],
    team: ['..##...##..', '.####.####.', '.####.####.', '..##...##..', '.####.####.', '###########', '###########'],
    party: ['....#....', '...###...', '#########', '.#######.', '..#####..', '.###.###.', '##.....##'],
    gear: ['.......##', '......###', '.....###.', '#...###..', '##.###...', '.####....', '..##.....', '.#.##....', '#...#....'],
    shop: ['..###..', '...#...', '.#####.', '##.#.##', '#.###.#', '#..#..#', '##.#.##', '.#####.'],
    depths: ['#######', '.#####.', '..###..', '...#...', '#######', '.#####.', '..###..', '...#...'],
    newmoon: ['..####.', '.##....', '##.....', '##.....', '##.....', '.##....', '..####.'],
    back: ['....#', '...##', '..###', '.####', '..###', '...##', '....#'],
  };
  function icon(ctx, name, x, y, col, k) {
    const rows = ICONS[name]; if (!rows) return; ctx.fillStyle = col;
    rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) if (r[i] === '#') ctx.fillRect(Math.round(x + i * k), Math.round(y + j * k), Math.ceil(k), Math.ceil(k)); });
  }
  const BAR = { story: ['Story', 'story'], team: ['Team', 'team'], party: ['Party', 'party'], gear: ['Gear', 'gear'], shop: ['Merchant', 'shop'], depths: ['Depths', 'depths'], newmoon: ['New Moon', 'newmoon'] };

  // where everything on the map screen sits (logical coordinates; larger on phones)
  function mapLayout() {
    const s = E.large ? 1.45 : 1, right = W + E.OX - 18, left = -E.OX + 18;
    const barH = Math.round(76 * s), barY = H - barH;
    const pw = Math.round(500 * s), px = right - pw, py = Math.round(18 * s), ph = barY - 12 - py;
    const pad = Math.round(22 * s), btnH = Math.round(58 * s), btnY = py + ph - pad - btnH;
    const detW = Math.round(150 * s);
    const L = { s, left, right, barY, barH, panel: { x: px, y: py, w: pw, h: ph }, pad,
      back: { x: left, y: Math.round(16 * s), w: Math.round(54 * s), h: Math.round(54 * s) },
      details: { x: px + pad, y: btnY, w: detW, h: btnH }, setout: { x: px + pad + detW + 12, y: btnY, w: pw - 2 * pad - detW - 12, h: btnH } };
    // the bar: one button for each place the old list reached (but the map's regions and the title)
    const go = U.menu.items.map((it, i) => [it, i]).filter(([it]) => it.go && BAR[it.go]);
    const bw = Math.round(196 * s), gap = Math.round(10 * s), tot = go.length * bw + (go.length - 1) * gap;
    const bx0 = Math.max(left, Math.min((W - tot) / 2, px - 16 - tot));
    L.bar = go.map(([it, i], k) => ({ it, i, x: bx0 + k * (bw + gap), y: barY + Math.round(10 * s), w: bw, h: barH - Math.round(18 * s) }));
    return L;
  }
  J.mapLayout = mapLayout;
  // the part of the screen the map shows through (left of the panel, above the bar)
  function mapArea() { const L = mapLayout(); KM.area = { x0: -E.OX, x1: L.panel.x - 10, y0: 0, y1: L.barY }; }
  const inR = (p, r, m) => r && p.x >= r.x - (m || 0) && p.x <= r.x + r.w + (m || 0) && p.y >= r.y - (m || 0) && p.y <= r.y + r.h + (m || 0);

  // the regions on the map: their stop, label state and label box
  const regionItem = () => { const it = U.menu.items[U.menu.sel]; return it && it.region ? it : null; };
  function stops(ctx) {
    const p = prog(), L = mapLayout(), s = L.s, cur = KM.current(p), out = [];
    WD.REGIONS.forEach((R, i) => {
      const st = KM.stopOf(R.id); if (!st) return;
      const open = WD.regionOpen(p, R.id), done = WD.regionCleared(p, R.id);
      // a sealed region shows once every region it needs has been reached; further ones stay hidden in the fog
      const near = open || R.needs.every(r => WD.regionOpen(p, r));
      if (!near) return;
      const state = done ? 'done' : !open ? 'locked' : R.id === cur ? 'current' : 'open';
      const [sx, sy] = KM.toScreen(st[0], st[1]), name = R.name.replace(/^The /, ''), fs = Math.round(24 * s);
      ctx.font = '500 ' + fs + 'px ' + PX;
      const iw = state === 'open' || state === 'current' ? 0 : Math.round(22 * s), tw = ctx.measureText(name).width, pad = Math.round(10 * s);
      const w = tw + iw + 2 * pad, h = Math.round(38 * s), y = sy + Math.round(22 * s);
      out.push({ R, i, state, sx, sy, fs, name, iw, pad, box: { x: sx - w / 2, y, w, h } });
    });
    return out;
  }
  // the panel's mission rows and the hint icons for the one picked
  const pickOf = rid => { const p = prog(), ms = WD.REGION[rid].missions;
    if (J.pick && J.pick[rid] && ms.includes(J.pick[rid])) return J.pick[rid];
    return ms.find(id => WD.missionOpen(p, id) && !p.cleared[id]) || ms.filter(id => p.cleared[id]).pop() || ms[0]; };
  function hintsFor(id) {
    try { const H = root.Hints; if (!H || typeof H.forMission !== 'function') return [];
      const list = H.forMission(id); return Array.isArray(list) ? list.filter(h => h && h.tag && E.img['hint_' + h.tag]) : []; }
    catch (e) { return []; }
  }
  // the line under the rows: why a region or a mission is sealed, or who joins when it is cleared
  function noteFor(rid) {
    const p = prog(), R = WD.REGION[rid], pick = pickOf(rid);
    if (!WD.regionOpen(p, rid)) return 'Opens when ' + R.needs.filter(r => !WD.regionCleared(p, r)).map(r => WD.REGION[r].name).join(' and ') + ' is cleared.';
    return !WD.missionOpen(p, pick) ? 'Sealed until the mission before it is cleared.' : joinsText(p, WD.MISSIONS[pick]);
  }
  function panelRows(rid, ctx) {
    const L = mapLayout(), P0 = L.panel, s = L.s, pad = L.pad, ms = WD.REGION[rid].missions;
    const nfs = Math.round(21 * s), icons0 = hintsFor(pickOf(rid)).slice(0, 8), hs = Math.round(38 * s);
    // the note, or the name of the hint picked in its place (room for the longer of the two)
    const tipK = J.hintTip && J.hintTip.mission === pickOf(rid) && E.realT - J.hintTip.t < 2600 ? J.hintTip.k : -1, tipH = icons0[tipK];
    const note = ctx ? wrap(ctx, noteFor(rid), P0.w - 2 * pad, nfs).slice(0, 2) : [''];
    const tipL = ctx && tipH && tipH.label ? wrap(ctx, String(tipH.label), P0.w - 2 * pad, nfs).slice(0, 2) : null;
    const lines = tipL || note, room = Math.max(1, note.length, icons0.some(h => h.label && String(h.label).length > 30) ? 2 : 1);
    const top = P0.y + pad + Math.round(74 * s), hintH = icons0.length ? hs + Math.round(12 * s) : 0, noteH = Math.round(room * nfs * 1.25 + 8 * s);
    const bottom = L.setout.y - 8 - noteH - hintH;
    const rh = Math.min(Math.round(54 * s), Math.floor((bottom - top) / ms.length));
    const rows = ms.map((id, k) => ({ id, x: P0.x + pad - 6, y: top + k * rh, w: P0.w - 2 * pad + 12, h: rh }));
    const hy = top + ms.length * rh + Math.round(6 * s);
    const icons = icons0.map((h, k) => ({ h, x: P0.x + pad + k * (hs + Math.round(8 * s)), y: hy, w: hs, h2: hs }));
    return { rows, rh, icons, lines, tip: tipL ? icons[tipK] : null, nfs, noteY: hy + hintH };
  }

  function drawMap(ctx) {
    const p = prog(), L = mapLayout(), s = L.s, t = E.realT;
    // the camera eases toward a region picked by key or by a tap near the edge
    if (J.focus && !KM.glide && !J.drag) {
      const A = KM.area, fx = (A.x0 + A.x1) / 2, fy = (A.y0 + A.y1) / 2, tx = J.focus[0] - (fx + E.OX) / KM.SC, ty = J.focus[1] - fy / KM.SC;
      KM.cam.x += (tx - KM.cam.x) * 0.14; KM.cam.y += (ty - KM.cam.y) * 0.14; KM.clampCam();
      if (Math.abs(tx - KM.cam.x) + Math.abs(ty - KM.cam.y) < 1) J.focus = null;
    }
    const sel = regionItem(), selId = sel && sel.region, cur = KM.current(p);
    const list = stops(ctx);
    // the current place: rings on the ground and a pin above it
    for (const S of list) {
      if (S.state !== 'current') continue;
      ctx.save(); ctx.strokeStyle = GOLD;
      for (let r = 0; r < 3; r++) { const k = ((t / 1400) + r / 3) % 1; ctx.globalAlpha = (1 - k) * 0.9; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.ellipse(S.sx, S.sy, (14 + k * 46) * s, (6 + k * 21) * s, 0, 0, Math.PI * 2); ctx.stroke(); }
      ctx.restore();
    }
    for (const S of list) {
      const col = S.state === 'locked' ? LOCKC : S.state === 'done' ? GOLD : CREAM, r = Math.round(7 * s);
      ctx.save(); ctx.translate(Math.round(S.sx), Math.round(S.sy)); ctx.rotate(Math.PI / 4);
      ctx.fillStyle = '#0e0a16'; ctx.fillRect(-r - 3, -r - 3, 2 * r + 6, 2 * r + 6); ctx.fillStyle = col; ctx.fillRect(-r, -r, 2 * r, 2 * r); ctx.restore();
      if (S.state === 'current') {
        const by = S.sy - Math.round(58 * s) + Math.round(Math.sin(t / 260) * 5 * s), pr = Math.round(15 * s);
        ctx.save(); ctx.translate(Math.round(S.sx), by);
        ctx.fillStyle = '#0e0a16'; ctx.beginPath(); ctx.moveTo(0, -pr - 4); ctx.lineTo(pr + 3, 0); ctx.lineTo(0, pr * 1.4 + 4); ctx.lineTo(-pr - 3, 0); ctx.closePath(); ctx.fill();
        ctx.fillStyle = GOLD; ctx.beginPath(); ctx.moveTo(0, -pr); ctx.lineTo(pr, 0); ctx.lineTo(0, pr * 1.4); ctx.lineTo(-pr, 0); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#fff8d2'; ctx.fillRect(-3 * s, -4 * s, 6 * s, 8 * s); ctx.restore();
      }
    }
    // labels: cleared (a tick, gold), open (cream), the current one (gold edge), sealed (a lock, dim)
    for (const S of list) {
      const b = S.box, on = S.R.id === selId;
      const edge = on ? '#ffffff' : S.state === 'current' ? GOLD : S.state === 'done' ? GOLD_D : S.state === 'locked' ? '#463e5a' : '#6e6482';
      if (!U.kit(ctx, on || S.state === 'current' ? 'pill_hi' : 'pill', b.x, b.y, b.w, b.h, { k: 2, alpha: S.state === 'locked' ? 0.8 : 1 }))
        box(ctx, b.x, b.y, b.w, b.h, edge, 'rgba(14,10,22,0.86)', on ? 4 : 3);
      const tc = S.state === 'locked' ? DIMC : S.state === 'open' ? CREAM : GOLD;
      if (S.state === 'done') icon(ctx, 'check', b.x + S.pad, b.y + b.h / 2 - 3 * 2 * s, GOLD, 2 * s);
      if (S.state === 'locked') icon(ctx, 'lock', b.x + S.pad, b.y + b.h / 2 - 3.5 * 2 * s, DIMC, 2 * s);
      ptxt(ctx, S.name, b.x + S.pad + S.iw, b.y + b.h / 2 + 1, S.fs, tc, { shadow: false });
    }
    J.stopsCache = list;
    // the top: back to the title, the journey's count; the gold on the right
    const done = WD.ORDER.filter(id => p.cleared[id]).length, stars = Object.values(p.stars || {}).reduce((n, st) => n + st.filter(Boolean).length, 0);
    const bk = L.back; if (!U.kit(ctx, 'slot', bk.x, bk.y, bk.w, bk.h, { k: 2 })) box(ctx, bk.x, bk.y, bk.w, bk.h, '#463e5a', 'rgba(14,10,22,0.86)'); icon(ctx, 'back', bk.x + bk.w / 2 - 6 * s, bk.y + bk.h / 2 - 10 * s, CREAM, 3 * s);
    ptxt(ctx, 'The Journey', bk.x + bk.w + 16 * s, bk.y + 18 * s, Math.round(32 * s), CREAM, { weight: 700, font: 'Cinzel' });
    ptxt(ctx, 'Gold ' + p.gold + '   ·   Missions ' + done + ' / ' + WD.ORDER.length + '   ·   Goals ' + stars + ' / ' + WD.ORDER.length * 3, bk.x + bk.w + 16 * s, bk.y + 50 * s, Math.round(20 * s), GOLD, {});
    if (sel) drawPanel(ctx, L, sel.region);
    // the bar
    ctx.fillStyle = 'rgba(14,10,22,0.9)'; ctx.fillRect(-E.OX, L.barY, W + 2 * E.OX, L.barH);
    if (!U.kit(ctx, 'bar_knobs', -E.OX, L.barY - Math.round(6 * s), W + 2 * E.OX, Math.round(12 * s))) { ctx.fillStyle = GOLD_D; ctx.fillRect(-E.OX, L.barY, W + 2 * E.OX, 3); ctx.fillStyle = '#2e2442'; ctx.fillRect(-E.OX, L.barY + 3, W + 2 * E.OX, 2); }
    for (const b of L.bar) {
      const [lab, ic] = BAR[b.it.go], hov = J.hover && inR(J.hover, b);
      if (!U.kit(ctx, hov ? 'btn_gilt' : 'btn_dark', b.x, b.y, b.w, b.h, { k: 3, alpha: b.it.ok === false ? 0.7 : 1 })) box(ctx, b.x, b.y, b.w, b.h, hov ? GOLD : '#463e5a', '#1a1428');
      icon(ctx, ic, b.x + 16 * s, b.y + b.h / 2 - 4 * 2.2 * s, b.it.ok === false ? LOCKC : GOLD, 2.2 * s);
      ptxt(ctx, lab, b.x + 50 * s, b.y + b.h / 2 + 1, Math.round(24 * s), b.it.ok === false ? DIMC : CREAM, { shadow: false });
      // unspent skill points: a gold badge on the Party button
      if (b.it.go === 'party' && b.it.cost) { const n = String(parseInt(b.it.cost, 10) || ''), r = 12 * s;
        ctx.fillStyle = GOLD; ctx.beginPath(); ctx.arc(b.x + b.w - 4 * s, b.y + 4 * s, r, 0, Math.PI * 2); ctx.fill();
        ptxt(ctx, n, b.x + b.w - 4 * s, b.y + 5 * s, Math.round(18 * s), '#2a1830', { align: 'center', weight: 700, shadow: false }); }
    }
  }
  function drawPanel(ctx, L, rid) {
    const p = prog(), R = WD.REGION[rid], P0 = L.panel, s = L.s, pad = L.pad, open = WD.regionOpen(p, rid);
    if (!U.kit(ctx, 'panel_orn', P0.x, P0.y, P0.w, P0.h, { k: 3 })) {
      box(ctx, P0.x, P0.y, P0.w, P0.h, GOLD_D, 'rgba(14,10,22,0.93)');
      ctx.fillStyle = '#2e2442'; ctx.fillRect(P0.x + 3, P0.y + 3, P0.w - 6, 2);
    }
    const n = WD.regionProgress(p, rid), m = R.missions.length;
    const nm = R.name, ns = fitSize(ctx, nm, Math.round(36 * s), P0.w - 2 * pad, 700);
    ptxt(ctx, nm, P0.x + pad, P0.y + pad + 18 * s, ns, CREAM, { weight: 700, font: 'Cinzel', maxW: P0.w - 2 * pad });
    ptxt(ctx, 'LV ' + R.lv[0] + '–' + R.lv[1] + '   ·   ' + n + ' / ' + m + ' CLEARED', P0.x + pad, P0.y + pad + 50 * s, Math.round(19 * s), GOLD, { weight: 600, shadow: false });
    if (!U.kit(ctx, 'bar_caps', P0.x + pad - 4 * s, P0.y + pad + 62 * s, P0.w - 2 * pad + 8 * s, Math.round(10 * s))) { ctx.fillStyle = '#3c3054'; ctx.fillRect(P0.x + pad, P0.y + pad + 66 * s, P0.w - 2 * pad, 2); }
    const G0 = panelRows(rid, ctx), pick = pickOf(rid), fs = Math.min(Math.round(24 * s), Math.round(G0.rh * 0.56));
    for (const r of G0.rows) {
      const it = missionItem(p, r.id), on = r.id === pick;
      if (on && !U.kitFrame(ctx, open && it.ok ? 'sel' : 'lock', r.x, r.y + 2, r.w, r.h - 4, { k: 1 })) box(ctx, r.x, r.y + 2, r.w, r.h - 4, open && it.ok ? GOLD : '#6e6482', 'rgba(60,44,80,0.55)', 2);
      ptxt(ctx, it.label, r.x + 12 * s, r.y + r.h / 2 + 1, fitSize(ctx, it.label, fs, r.w * 0.68, 600), it.ok ? CREAM : DIMC, { weight: 600, shadow: false });
      ptxt(ctx, it.cost, r.x + r.w - 12 * s, r.y + r.h / 2 + 1, fs, it.costCol, { align: 'right', weight: 600, shadow: false });
    }
    // what waits in the picked mission: small symbols, the name on a tap or under the pointer
    for (const ic of G0.icons) {
      const im = E.img['hint_' + ic.h.tag]; if (!im) continue;
      if (!U.kit(ctx, 'slot', ic.x, ic.y, ic.w, ic.h2, { k: 2 })) box(ctx, ic.x, ic.y, ic.w, ic.h2, '#463e5a', '#1a1428', 2);
      ctx.save(); ctx.imageSmoothingEnabled = false; const q = Math.round(ic.w * 0.12); ctx.drawImage(im, ic.x + q, ic.y + q, ic.w - 2 * q, ic.h2 - 2 * q); ctx.restore();
    }
    const tip = G0.tip;
    const nfs = G0.nfs;
    G0.lines.forEach((l, i) => ptxt(ctx, l, P0.x + pad, G0.noteY + nfs * 0.6 + i * nfs * 1.25, nfs, tip ? CREAM : '#8fffe8', { weight: 600 }));
    if (tip) { ctx.strokeStyle = GOLD; ctx.lineWidth = 2; ctx.strokeRect(Math.round(tip.x) - 1, Math.round(tip.y) - 1, tip.w + 2, tip.h2 + 2); }
    // the room left: what the mission asks, and the faces that wait there
    { const M = WD.MISSIONS[pick], goal = root.Lore && root.Lore.GOAL[pick], end = L.setout.y - 12 * s, seen = [...new Set([].concat(...M.stages.map(q => q.boss ? [q.boss] : q.foes)))].filter(k => E.img['por_' + k + '_turn']);
      let y = G0.noteY + (G0.lines.length && G0.lines[0] ? G0.lines.length * nfs * 1.25 : 0) + 14 * s; const fsz = Math.round(23 * s), ls = goal ? wrap(ctx, goal, P0.w - 2 * pad, fsz) : [];
      if (ls.length && y + ls.length * fsz * 1.3 < end) { ls.forEach((l, i) => ptxt(ctx, l, P0.x + pad, y + fsz * 0.6 + i * fsz * 1.3, fsz, '#fff1d8')); y += ls.length * fsz * 1.3 + 12 * s; }
      const fh = 62 * s; if (open && seen.length && y + fh < end) { let x = P0.x + pad; for (const k of seen) { if (x + fh * 1.2 > P0.x + P0.w - pad) break; x += face(ctx, k, x, y, fh) + 8 * s; } } }
    // Details (the region's own page) and SET OUT
    const d = L.details, go = L.setout, ok = open && WD.missionOpen(p, pick);
    if (!U.kit(ctx, 'btn_dark', d.x, d.y, d.w, d.h, { k: 3 })) box(ctx, d.x, d.y, d.w, d.h, '#6e6482', '#1a1428');
    ptxt(ctx, 'Details', d.x + d.w / 2, d.y + d.h / 2 + 1, Math.round(22 * s), CREAM, { align: 'center', shadow: false });
    if (!U.kit(ctx, ok ? 'btn_gold' : 'btn_dark', go.x, go.y, go.w, go.h, { k: 3, alpha: ok ? 1 : 0.7 })) {
      ctx.fillStyle = ok ? '#5a3414' : '#241c30'; ctx.fillRect(go.x, go.y + 4, go.w, go.h);
      box(ctx, go.x, go.y, go.w, go.h, ok ? '#5a3414' : '#3c3054', ok ? '#e8a83c' : '#2a2238');
      if (ok) { ctx.fillStyle = '#ffe28c'; ctx.fillRect(go.x + 4, go.y + 4, go.w - 8, 3); }
    }
    ptxt(ctx, ok ? 'SET OUT' : 'SEALED', go.x + go.w / 2, go.y + go.h / 2 + 2, Math.round(32 * s), ok ? '#2a140a' : DIMC, { align: 'center', weight: 700, shadow: false });
  }

  // ---- the map's input: drag to pan, tap a stop to pick it, the panel and the bar --------------------
  function pickRegion(i, sound) {
    if (i === U.menu.sel && !sound) return;
    U.menu.sel = i; J.sel.map = i; J.hintTip = null;
    const st = KM.stopOf(U.menu.items[i].region);
    if (st) { const [x, y] = KM.toScreen(st[0], st[1]), A = KM.area, m = 120; if (x < A.x0 + m || x > A.x1 - m || y < A.y0 + m || y > A.y1 - m) J.focus = st; }
    if (sound !== false) E.audio.play('ui_move', { vol: 0.4 });
  }
  function mapInput(type, p) {
    if (type === 'key') {
      const vis = (J.stopsCache || []).map(S => S.i).sort((a, b) => a - b);
      if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 's', 'a', 'd'].includes(p) && vis.length) {
        const d = p === 'ArrowUp' || p === 'ArrowLeft' || p === 'w' || p === 'a' ? -1 : 1, k = vis.indexOf(U.menu.sel);
        pickRegion(vis[((k < 0 ? 0 : k + d) + vis.length) % vis.length]);
        const st = KM.stopOf(U.menu.items[U.menu.sel].region); if (st) J.focus = st;
      }
      else if (p === 'Enter' || p === ' ' || p === 'z') confirm();
      else if (p === 'Escape' || p === 'Backspace' || p === 'x') back();
      return true;
    }
    const L = mapLayout(), rid = regionItem() && regionItem().region;
    if (type === 'move') {
      J.hover = p;
      if (J.drag) {
        const dx = p.x - J.drag.x, dy = p.y - J.drag.y;
        if (!J.drag.moved && Math.hypot(dx, dy) > 14) { J.drag.moved = true; KM.stopGlide(); J.focus = null; }
        if (J.drag.moved) KM.pan(J.drag.cx - dx / KM.SC, J.drag.cy - dy / KM.SC);
      } else if (rid) {
        const k = panelRows(rid, E.ctx).icons.findIndex(ic => inR(p, { x: ic.x, y: ic.y, w: ic.w, h: ic.h2 }));
        if (k >= 0 && root.matchMedia && root.matchMedia('(hover: hover)').matches) J.hintTip = { mission: pickOf(rid), k, t: E.realT };
      }
      return true;
    }
    if (type === 'up') {
      const d = J.drag; J.drag = null;
      if (d && !d.moved) {
        // a tap on the map: the nearest stop (or its label) picks that region
        let best = null, bd = 70 * L.s;
        for (const S of J.stopsCache || []) { const dd = inR(p, S.box, 6) ? 0 : Math.hypot(p.x - S.sx, p.y - S.sy); if (dd < bd) { bd = dd; best = S; } }
        if (best) pickRegion(best.i, true);
      }
      return true;
    }
    if (type !== 'down') return true;
    if (inR(p, L.back, 8)) return back(), true;
    const b = L.bar.find(q => inR(p, q, 4));
    if (b) { const keep = U.menu.sel; U.menu.sel = b.i; confirm(); J.sel.map = keep; return true; }
    if (rid && inR(p, L.panel)) {
      const G0 = panelRows(rid, E.ctx), ms = WD.REGION[rid].missions;
      const r = G0.rows.find(q => inR(p, q));
      if (r) {
        if (pickOf(rid) === r.id) return details(rid, r.id), true;
        (J.pick = J.pick || {})[rid] = r.id; J.hintTip = null; E.audio.play('ui_move', { vol: 0.4 }); return true;
      }
      const k = G0.icons.findIndex(ic => inR(p, { x: ic.x, y: ic.y, w: ic.w, h: ic.h2 }, 4));
      if (k >= 0) { J.hintTip = { mission: pickOf(rid), k, t: E.realT }; E.audio.play('ui_move', { vol: 0.3 }); return true; }
      if (inR(p, L.details)) return details(rid, pickOf(rid)), true;
      if (inR(p, L.setout)) {
        const id = pickOf(rid);
        if (!WD.regionOpen(prog(), rid) || !WD.missionOpen(prog(), id) || !ms.includes(id)) { E.audio.play('ui_back', { vol: 0.5 }); return true; }
        chooseMission(id, 'map'); return true;
      }
      return true;
    }
    J.drag = { x: p.x, y: p.y, cx: KM.cam.x, cy: KM.cam.y, moved: false };
    return true;
  }
  // the region's own page (stages, pay, goals) with a mission picked
  function details(rid, id) {
    const p = prog();
    if (!WD.regionOpen(p, rid)) { E.audio.play('ui_back', { vol: 0.5 }); return; }
    E.audio.play('ui_ok', { vol: 0.6 });
    J.region = rid; J.view = 'region'; J.sel.region = Math.max(0, WD.REGION[rid].missions.indexOf(id)); build();
  }

  // ---- a region: its six missions; the one picked shows its stages, its pay and its goals ----
  const face = (ctx, kind, x, y, h) => { const im = E.img['por_' + kind + '_turn']; if (im) ctx.drawImage(im, x, y, im.width * h / im.height, h); return im ? im.width * h / im.height : 0; };
  function drawRegion(ctx) {
    const p = prog(), R = WD.REGION[J.region], { x0, x1 } = leftArea(), w = Math.min(1300, x1 - x0);
    title(ctx, R.name.toUpperCase(), 'Levels ' + R.lv[0] + '–' + R.lv[1] + '   ·   ' + WD.regionProgress(p, R.id) + ' / ' + R.missions.length + ' cleared   ·   your team: Lv ' + Math.round(P.partyLv(p)));
    const it = U.menu.items[U.menu.sel], id = it && it.mission;
    if (!id) return;
    const M = WD.MISSIONS[id], open = WD.missionOpen(p, id), rw = P.missionReward(id), first = !p.cleared[id], st = p.stars[id] || [];
    const D = (3 - Math.min(3, M.stages.length)) * 76 + 60;
    frame(ctx, x0, 186, w, 392 - D, open);
    txt(ctx, 'MISSION ' + M.n + (M.ruler ? '  ·  THE RULER' : M.boss ? '  ·  A BOSS WAITS' : ''), x0 + 30, 228, 28, COL.text, { weight: 700, font: 'Cinzel' });
    txt(ctx, 'Lv ' + M.lv, x0 + w - 30, 228, 28, M.lv > P.partyLv(p) + 2 ? '#ff7fa6' : '#ffd6e4', { align: 'right', weight: 700 });
    if (!open) txt(ctx, 'Sealed until the mission before it is cleared.', x0 + 30, 270, 22, COL.dim);
    M.stages.forEach((sg, i) => {
      const y = 262 + i * 76;
      txt(ctx, 'STAGE ' + (i + 1), x0 + 30, y + 40, 20, COL.dim, { weight: 700 });
      let x = x0 + 150;
      if (sg.boss) { x += face(ctx, sg.boss, x, y, 64) + 14; txt(ctx, B.BOSSES[sg.boss].name, x, y + 42, 28, '#ffd27a', { weight: 700 }); }
      else { const names = []; for (const k of sg.foes) { x += face(ctx, k, x, y, 64) + 6; if (!names.includes(B.FOES[k].name)) names.push(B.FOES[k].name); }
        txt(ctx, names.join('  ·  '), x + 10, y + 42, 22, '#d9cfe2'); }
    });
    // the pay and the goals
    ctx.save(); ctx.translate(0, -D);
    frame(ctx, x0, 590, w, 124);
    txt(ctx, (first ? 'First clear: ' : 'Again: ') + '+' + Math.round(rw.xp * (first ? 1 : P.MISSION.replayXp)) + ' XP  ·  +' + Math.round(rw.gold * (first ? 1 : P.MISSION.replayGold)) + ' gold  ·  gear', x0 + 30, 630, 24, COL.gold, { weight: 600 });
    const who = joinsText(p, M);
    if (who) txt(ctx, who, x0 + w - 30, 630, 22, '#8fffe8', { align: 'right', weight: 600 });
    const GOALS = ['Clear it', 'Nobody falls', 'Within ' + M.turns + ' turns'];
    GOALS.forEach((g, i) => { const x = x0 + 44 + i * (w - 60) / 3;
      diamond(ctx, x, 676, 10, st[i] ? '#ffd27a' : '#1c1730', '#f4e6ff'); txt(ctx, g, x + 26, 684, 22, st[i] ? COL.gold : '#d9cfe2', { weight: 600 }); });
    drawParty(ctx, x0, 726, w, P.missionParty(p, id).filter(h => p.heroes[h])); ctx.restore();
  }

  // ---- the info button: who a hero really is (their name, what they are, where they come from) ----
  function infoBtn(ctx, x, y) {
    const r = 18; J.infoHit = { x, y, r };
    ctx.save(); ctx.fillStyle = J.info ? '#ffd27a' : 'rgba(20,14,34,0.92)'; ctx.strokeStyle = '#ffd27a'; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.restore();
    txt(ctx, 'i', x, y + 1, 20, J.info ? '#2a1830' : '#ffd27a', { align: 'center', weight: 800, font: 'Cinzel', shadow: false });
  }
  function homeOf(id) {
    if (P.STARTERS.includes(id)) return 'The Frontier';
    for (const R of WD.REGIONS) { if ((R.arrives || []).includes(id)) return R.name; for (const m of R.missions) if ([].concat(WD.MISSIONS[m].joins || []).includes(id)) return R.name; }
    return '';
  }
  function heroInfo(ctx, id, x, y, w) {
    const D = B.PARTY[id], rows = [];
    rows.push(['Name', D.trueName || D.name]);
    const home = homeOf(id);
    if (D.role) rows.push(['Class', D.role.replace(/ — .*/, '') + (D.role.includes(' — ') ? '  ·  signature: ' + D.role.replace(/.* — /, '') : '') + (home ? '  ·  from ' + home : '')]);
    if (B.EVOLVE && B.EVOLVE[id]) rows.push(['Titles', B.EVOLVE[id].join('  →  ')]);
    if (WHY[id]) rows.push(['Why', WHY[id]]);
    let yy = y;
    for (const [k, v] of rows) {
      txt(ctx, k.toUpperCase(), x, yy, 18, COL.dim, { weight: 700 });
      const lines = U.fitLines(ctx, v, w - 120, 21);
      lines.slice(0, 2).forEach((l, i) => txt(ctx, l, x + 110, yy + i * 25, 21, k === 'Name' ? '#ffd27a' : '#e6dcef', { weight: k === 'Name' ? 700 : 500 }));
      yy += 25 * Math.min(2, lines.length) + 8;
    }
  }

  // ---- the team: four of everyone who has joined; the one under the cursor shows who they are ----
  function heroPage(ctx, id, x0, y, w) {
    const p = prog(), D = B.PARTY[id], st = P.heroStats(p, id);
    frame(ctx, x0, y, w, 330);
    const por = E.img['por_' + id + '_card']; if (por) ctx.drawImage(por, x0 + 20, y + 18, 110, 110);
    txt(ctx, D.name, x0 + 150, y + 50, 36, COL.text, { weight: 700, maxW: w - 540 });
    infoBtn(ctx, x0 + 122, y + 26);
    txt(ctx, roleName(id) + '   ·   Lv ' + p.heroes[id].lv, x0 + 150, y + 88, 24, '#ffd6e4', { weight: 600 });
    const rule = D.pipOn && RO.PIP_RULE[D.pipOn];
    if (D.pipName) txt(ctx, D.pipName + ' ◆◆◆: from the basic attack' + (rule ? ' and ' + rule : ''), x0 + 150, y + 120, 20, '#d9cfe2');
    // bonds: the three closest partners, and how near each is to a combination
    const near = P.members(p).filter(o => o !== id && !P.hasCombo(id, o)).map(o => [o, (p.bonds || {})[P.bondKey(id, o)] || 0]).filter(x => x[1] > 0).sort((u, v) => v[1] - u[1]).slice(0, 3);
    if (near.length) txt(ctx, 'Bonds: ' + near.map(([o, n]) => B.PARTY[o].name + (P.bonded(p, id, o) ? ' \u2726' : ' ' + Math.min(n, B.GROWTH.bond.at) + '/' + B.GROWTH.bond.at)).join('   '), x0 + 150, y + 146, 19, '#e6d2ff');
    const stats = [['HP', st.hp], ['SP', st.maxSp], ['ATK', st.atk], ['MAG', st.mag], ['DEF', st.def], ['SPD', Math.round(st.spd * 10) / 10]];
    stats.forEach(([k, v], i) => { const x = x0 + w - 350 + (i % 3) * 108, yy = y + 44 + Math.floor(i / 3) * 46; txt(ctx, k, x, yy, 18, COL.dim, { weight: 600 }); txt(ctx, String(v), x + 46, yy, 24, COL.text, { weight: 600 }); });
    if (J.info) { heroInfo(ctx, id, x0 + 30, y + 176, w - 60); return; }
    // what they can do
    (B.OWN[id] || []).slice(0, 5).forEach((k, i) => {
      const a = B.ACTIONS[k], yy = y + 166 + i * 32;
      const rk = P.rankOf((p.heroes[id].uses || {})[k]);
      txt(ctx, a.name + (rk ? ' ' + P.RANK[rk] : ''), x0 + 30, yy, 23, a.pipCost ? COL.gold : rk ? '#e6d2ff' : COL.text, { weight: 600, maxW: 260 });
      txt(ctx, a.pipCost ? '◆◆◆' : a.sp ? a.sp + ' SP' : '', x0 + 300, yy, 20, a.pipCost ? COL.gold : '#8fe6ff');
      U.rich(ctx, (a.desc || [])[0] || '', x0 + 380, yy, 20, '#d9cfe2', COL.pink);
    });
  }
  // ---- the heroes themselves, standing large in the land they set out from --------------------------
  // (the choice of the first hero, and the team before a mission): faces and buttons along the bottom
  J.stands = () => J.view === 'starter' || J.view === 'team';
  let hits = [];
  const shades = {};   // a dimmed copy of a sheet (phones have no canvas filters)
  function shade(id, im) { const q = shades[id]; if (q && q.im === im) return q.c; const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); x.globalCompositeOperation = 'source-atop'; x.fillStyle = 'rgba(12,8,28,0.62)'; x.fillRect(0, 0, c.width, c.height); shades[id] = { im, c }; return c; }
  function bigUnit(ctx, id, x, y, k, dark, flip) {
    const u = E.units[id], im = E.img['unit_' + id], idle = u && u.clips && u.clips.idle; if (!u || !im || !idle) return false;
    const fr = u.frames[idle[Math.floor(E.realT / 1000 * (u.fps || 8)) % idle.length]];
    ctx.save(); ctx.translate(Math.round(x), Math.round(y)); ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = 'rgba(4,2,10,0.5)'; ctx.beginPath(); ctx.ellipse(0, 4, 70 * k / 2, 14 * k / 2, 0, 0, Math.PI * 2); ctx.fill();
    if (flip) ctx.scale(-1, 1); const src = dark ? shade(id, im) : im;
    ctx.drawImage(src, fr[0], fr[1], fr[2], fr[3], fr[4] * k, fr[5] * k, fr[2] * k, fr[3] * k); ctx.restore(); return true;
  }
  function button(ctx, i, x, y, w, h, label, gold) {
    if (!U.kit(ctx, gold ? 'btn_gold' : 'btn_dark', x, y, w, h, { k: 3 })) box(ctx, x, y, w, h, GOLD, gold ? '#e8a83c' : '#1a1428');
    txt(ctx, label, x + w / 2, y + h / 2 + 2, Math.round(h * 0.42), gold ? '#2a140a' : CREAM, { align: 'center', weight: 700, shadow: false, font: gold ? 'Cinzel' : undefined, maxW: w - 40 });
    hits.push({ i, x, y, w, h, go: true });
  }
  function land(ctx, key, foot) {
    const im = E.img['bg_' + key + '_wide'] || (key === 'courtyard' && E.img.bg_wide) || E.img['bg_frontier_wide'] || E.img.bg_wide;
    if (im) ctx.drawImage(im, -E.PAD, 0);
    const x = -E.OX, w = W + 2 * E.OX; let g = ctx.createLinearGradient(0, 0, 0, 240); g.addColorStop(0, 'rgba(6,4,14,0.86)'); g.addColorStop(1, 'rgba(6,4,14,0)'); ctx.fillStyle = g; ctx.fillRect(x, 0, w, 240);
    g = ctx.createLinearGradient(0, foot - 130, 0, H); g.addColorStop(0, 'rgba(6,4,14,0)'); g.addColorStop(0.45, 'rgba(6,4,14,0.9)'); g.addColorStop(1, 'rgba(6,4,14,0.97)'); ctx.fillStyle = g; ctx.fillRect(x, foot - 130, w, H - foot + 130);
  }
  const mid = s => ({ align: 'center', weight: 700, font: 'Cinzel', shadow: true, maxW: s });
  function drawStarter(ctx) {
    const L = -E.OX, w = W + 2 * E.OX, on = U.menu.items[U.menu.sel] && U.menu.items[U.menu.sel].starter || P.STARTERS[0], foot = 690; hits = []; land(ctx, 'frontier', foot);
    txt(ctx, 'THE ADVENTURER\u2019S GATHERING', W / 2, 62, 54, '#fff1d8', mid(w - 80)); txt(ctx, 'Choose who sets out. The other two may cross your path later.', W / 2, 112, 28, '#e6dcef', { align: 'center' });
    P.STARTERS.map((id, i) => ({ id, i, lit: id === on })).sort((a, b) => a.lit - b.lit).forEach(({ id, i, lit }) => {
      const x = L + w * (0.2 + 0.3 * i); bigUnit(ctx, id, x, foot + (lit ? 14 : -22), lit ? 3 : 2.4, lit ? 0 : 0.42); hits.push({ i, x: x - 190, y: 150, w: 380, h: foot - 110 });
      txt(ctx, B.PARTY[id].name, x, foot + 52, lit ? 40 : 28, lit ? '#ffd98a' : '#a99fb8', mid(w * 0.28));
    });
    const fs = 32, b = 420;
    txt(ctx, stars(P.baseStars(on)) + '  ' + roleName(on), W / 2, foot + 104, 28, '#ffd27a', { align: 'center', weight: 600 });
    if (J.info) txt(ctx, 'Name: ' + (B.PARTY[on].trueName || B.PARTY[on].name), W / 2, foot + 104, 28, '#ffd27a', { align: 'center' });
    const lines = U.fitLines(ctx, WHY[on], w - 2 * b - 40, fs); lines.slice(0, 3).forEach((l, i) => txt(ctx, l, W / 2, foot + 146 + i * 40, fs, '#fff6ee', { align: 'center' }));
    button(ctx, 3, L + 30, H - 112, 240, 84, 'Back'); button(ctx, U.menu.sel < 3 ? U.menu.sel : 0, L + w - 30 - 380, H - 124, 380, 100, 'SET OUT', true);
  }
  function drawTeam(ctx) {
    const p = prog(), L = -E.OX, w = W + 2 * E.OX, t = P.team(p), M = J.pending && WD.MISSIONS[J.pending], foot = 610, it = U.menu.items[U.menu.sel], cur = it && it.pick || J.lastPick || t[0]; hits = [];
    if (it && it.pick) J.lastPick = it.pick;
    const rid = M ? M.region : 'frontier'; land(ctx, rid, foot);
    txt(ctx, M ? WD.REGION[rid].name : 'The team', W / 2, 60, 54, '#fff1d8', mid(w - 80));
    txt(ctx, M ? 'Mission ' + M.n + '   \u00b7   Lv ' + M.lv + '   \u00b7   your team Lv ' + Math.round(P.partyLv(p)) : 'Up to four fight at a time', W / 2, 110, 28, '#e6dcef', { align: 'center' });
    t.forEach((id, k) => {
      const x = L + w * ((k + 1) / (t.length + 1)), idx = U.menu.items.findIndex(q => q.pick === id), lit = id === cur;
      if (!bigUnit(ctx, id, x, foot, lit ? 2.6 : 2.4, 0)) { const po = E.img['por_' + id + '_card']; if (po) ctx.drawImage(po, x - 130, foot - 270, 260, 260); }
      txt(ctx, B.PARTY[id].name, x, foot + 36, 30, lit ? '#ffd98a' : '#fff1d8', mid(w / (t.length + 1) - 16)); txt(ctx, roleName(id) + '  \u00b7  Lv ' + p.heroes[id].lv, x, foot + 72, 24, '#d9cfe2', { align: 'center', weight: 600 });
    });
    // everyone who has joined: a tap puts them in or takes them out
    const all = P.members(p), s = Math.min(110, (w - 760) / Math.max(1, all.length) - 10), rows = s < 62 ? 2 : 1, sz = rows > 1 ? 68 : s, per = Math.ceil(all.length / rows), x0 = W / 2 - (per * (sz + 10) - 10) / 2, y0 = H - 24 - rows * (sz + 10) + (rows > 1 ? 10 : -8);
    if (all.length > 1) all.forEach((id, k) => { const x = x0 + (k % per) * (sz + 10), y = y0 + Math.floor(k / per) * (sz + 10), inT = t.includes(id), po = E.img['por_' + id + '_card'];
      ctx.save(); if (!inT) ctx.globalAlpha = 0.45; if (po) ctx.drawImage(po, x, y, sz, sz); ctx.restore(); ctx.strokeStyle = inT ? '#ffd27a' : '#5a5070'; ctx.lineWidth = inT ? 4 : 2; ctx.strokeRect(x, y, sz, sz);
      hits.push({ i: U.menu.items.findIndex(q => q.pick === id), x, y, w: sz, h: sz, go: true }); });
    button(ctx, U.menu.items.length - 1, L + 30, H - 112, 240, 84, 'Back'); if (J.pending) button(ctx, 0, L + w - 30 - 380, H - 124, 380, 100, 'BEGIN', true);
  }
  // a tap: a button acts at once, a hero is picked
  function standInput(type, p) {
    if (type !== 'down') return type === 'move';
    const h = hits.slice().reverse().find(q => inR(p, q)); if (!h || h.i < 0) return true;
    U.menu.sel = h.i; if (h.go) confirm(); else E.audio.play('ui_move', { vol: 0.35 }); return true;
  }
  // everyone who has joined, as a wall of faces (the party and gear screens)
  function drawFaces(ctx, x0, y, w, selId) {
    const p = prog(), ids = P.members(p), per = Math.max(6, Math.floor(w / 96)), s = Math.min(88, (w - (per - 1) * 8) / per);
    ids.forEach((id, i) => {
      const x = x0 + (i % per) * (s + 8), yy = y + Math.floor(i / per) * (s + 8), por = E.img['por_' + id + '_card'], h = p.heroes[id];
      if (por) ctx.drawImage(por, x, yy, s, s);
      if (id === selId) { ctx.save(); ctx.strokeStyle = '#ff5f97'; ctx.lineWidth = 3; ctx.shadowColor = '#ff5f97'; ctx.shadowBlur = 12; ctx.strokeRect(x - 1, yy - 1, s + 2, s + 2); ctx.restore(); }
      if (h.points) { ctx.save(); ctx.fillStyle = '#ffd27a'; ctx.beginPath(); ctx.arc(x + 10, yy + 10, 9, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
    });
    return y + Math.ceil(ids.length / per) * (s + 8);
  }
  function drawParty(ctx, x0, y, w, list) {
    const p = prog(), ids = (list || P.team(p)).slice(0, 5), n = Math.max(3, ids.length), cw = Math.min(290, (w - 10 * (n - 1)) / n);
    const ps = cw < 260 ? 84 : 110, tx = ps + 28;   // four heroes: smaller portraits
    ids.forEach((id, i) => {
      const x = x0 + i * (cw + 10), h = p.heroes[id];
      frame(ctx, x, y, cw, 150);
      const por = E.img['por_' + id + '_card'];
      if (por) ctx.drawImage(por, x + 16, y + 20 + (110 - ps) / 2, ps, ps);
      // a long title takes two smaller lines rather than running out of the card
      { const nm = B.PARTY[id].name, room = cw - tx - 14; ctx.font = '600 28px ' + U.FONT;
        if (ctx.measureText(nm).width <= room) txt(ctx, nm, x + tx, y + 44, 28, COL.text, { weight: 600 });
        else { let fs = 20, ls = U.fitLines(ctx, nm, room, fs); if (ls.length > 2) { fs = 17; ls = U.fitLines(ctx, nm, room, fs); if (ls.length > 2) ls = [ls[0], ls.slice(1).join(' ')]; }
          ls.slice(0, 2).forEach((l, k) => txt(ctx, l, x + tx, y + (ls.length > 1 ? 30 : 44) + k * (fs + 4), fs, COL.text, { weight: 600, maxW: room })); } }
      txt(ctx, 'Lv ' + h.lv, x + tx, y + 80, 26, '#ffd6e4');
      // experience bar
      const k = h.xp / P.xpToNext(h.lv), bw = cw - tx - 18;
      ctx.fillStyle = 'rgba(10,6,20,0.85)'; ctx.fillRect(x + tx, y + 104, bw, 8);
      ctx.fillStyle = '#c32f63'; ctx.fillRect(x + tx, y + 104, bw * k, 8);
      // unspent skill points: a gold badge on the portrait's corner
      if (h.points) {
        const bx = x + 18, by = y + 20 + (110 - ps) / 2 + 6, s = String(h.points), r = s.length > 1 ? 17 : 14;
        ctx.save(); ctx.fillStyle = '#ffd27a'; ctx.strokeStyle = '#2a1830'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(bx, by, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); ctx.restore();
        txt(ctx, s, bx, by + 1, s.length > 1 ? 18 : 20, '#2a1830', { align: 'center', weight: 800, shadow: false });
      }
    });
  }

  function drawTreeView(ctx) {
    const p = prog(), id = J.hero, h = p.heroes[id], st = P.heroStats(p, id), { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    title(ctx, B.PARTY[id].name.toUpperCase(), 'Lv ' + h.lv + '   ·   ' + h.points + ' skill point' + (h.points === 1 ? '' : 's') + '   ·   ' + h.xp + ' / ' + P.xpToNext(h.lv) + ' XP' + '   ·   ' + stars(P.rankStars(p, id)));
    // stats
    frame(ctx, x0, 196, w, 120);
    const por = E.img['por_' + id + '_card']; if (por) ctx.drawImage(por, x0 + 16, 201, 110, 110);
    const stats = [['HP', st.hp], ['SP', st.maxSp], ['ATK', st.atk], ['MAG', st.mag], ['DEF', st.def], ['SPD', Math.round(st.spd * 10) / 10], ['BRK', Math.round(st.brkMul * 100) + '%']];
    const sw = (w - 160) / stats.length;
    stats.forEach(([k, v], i) => { txt(ctx, k, x0 + 146 + i * sw, 236, 20, COL.dim, { weight: 600 }); txt(ctx, String(v), x0 + 146 + i * sw, 276, 28, COL.text, { weight: 600 }); });
    // the tree: two branches, nodes as diamonds
    frame(ctx, x0, 336, w, 520);
    const selNode = U.menu.items[U.menu.sel] && U.menu.items[U.menu.sel].node;
    P.TREES[id].forEach((br, bi) => {
      const cx = x0 + w * (bi === 0 ? 0.28 : 0.72);
      txt(ctx, br.branch.toUpperCase(), cx, 380, 30, '#ffd6e4', { align: 'center', weight: 700, font: 'Cinzel' });
      br.nodes.forEach((n, i) => {
        const y = 470 + i * 132, c = P.canLearn(p, id, n.id), learned = c === 'learned';
        if (i > 0) { ctx.fillStyle = learned ? '#ffd27a' : 'rgba(200,180,220,0.25)'; ctx.fillRect(cx - 2, y - 104, 4, 76); }
        const lit = J.flash && J.flash.node === n.id ? Math.max(0, 1 - (E.realT - J.flash.t) / 700) : 0;
        diamond(ctx, cx, y, 26 + lit * 10, learned ? '#ffd27a' : '#1c1730', c === true ? '#ff5f97' : learned ? '#fff4c0' : '#4a3c62');
        if (selNode === n.id) diamond(ctx, cx, y, 38, null, 'rgba(255,255,255,0.85)');
        txt(ctx, n.label, cx, y + 54, 24, learned ? COL.gold : c === true ? COL.text : COL.dim, { align: 'center', weight: 600 });
      });
    });
  }

  function drawShop(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(860, x1 - x0);
    title(ctx, 'THE MERCHANT', 'Gold ' + p.gold);
    const it = U.menu.items[U.menu.sel];
    frame(ctx, x0, 200, w, 300);
    if (it && it.item) {
      const im = B.ITEMS[it.item];
      const ic = E.img.ui_icon_items || E.img.icon_items; if (ic) { ctx.save(); ctx.imageSmoothingEnabled = false; ctx.drawImage(ic, x0 + 44, 270, ic.width * 4, ic.height * 4); ctx.restore(); }
      txt(ctx, im.name, x0 + 220, 262, 40, COL.text, { weight: 600 });
      let y = 318; for (const l of im.desc) { U.rich(ctx, l, x0 + 220, y, 28, '#d9cfe2', COL.pink); y += 34; }
      txt(ctx, 'Held: ' + (p.items[it.item] || 0) + '   ·   ' + P.SHOP[it.item] + ' gold each', x0 + 220, y + 20, 24, COL.gold);
      const lit = J.flash && J.flash.item === it.item ? Math.max(0, 1 - (E.realT - J.flash.t) / 600) : 0;
      if (lit) txt(ctx, '+1', x0 + 160, 260 - 40 * (1 - lit), 40, COL.gold, { weight: 700 });
    } else txt(ctx, 'Tonics and ethers carry into every fight.', x0 + 40, 350, 28, '#d9cfe2');
    txt(ctx, 'Items you use are spent when you win. Lose, and you keep them.', x0 + 4, 540, 24, COL.dim);
  }

  // ---- gear, the Depths, the New Moon --------------------------------------------------------
  const STAT_NAME = { atk: 'Attack', mag: 'Magic', def: 'Defence', hp: 'Health', sp: 'Max SP', spd: 'Speed', brk: 'Break' };
  const fmtStat = (k, v) => k === 'brk' ? '+' + Math.round(v * 100) + '%' : k === 'spd' ? '+' + v.toFixed(2) : '+' + v;
  // one piece: its name in its rarity's colour, level, set, stats (and the difference to another)
  function itemCard(ctx, it, x, y, w, other, label) {
    frame(ctx, x, y, w, 250);
    const R = P.RARITY[it.rarity], G0 = P.GEAR[it.base], st = P.itemStats(it), os = other ? P.itemStats(other) : null;
    if (label) txt(ctx, label, x + 30, y + 38, 20, COL.dim, { weight: 700 });
    txt(ctx, P.itemName(it), x + 30, y + (label ? 76 : 50), 34, R.color, { weight: 700 });
    txt(ctx, R.name + '  ·  item level ' + it.ilvl + '  ·  ' + P.SETS[G0.set].name, x + 30, y + (label ? 110 : 86), 22, '#d9cfe2');
    let yy = y + (label ? 150 : 130);
    for (const [k, v] of Object.entries(st)) {
      txt(ctx, STAT_NAME[k], x + 30, yy, 26, COL.text, { weight: 600 });
      txt(ctx, fmtStat(k, v), x + 250, yy, 26, COL.gold, { weight: 700 });
      if (os) {
        const d = v - (os[k] || 0);
        if (Math.abs(d) > 1e-6) txt(ctx, (d > 0 ? '▲ ' : '▼ ') + (k === 'brk' ? Math.round(Math.abs(d) * 100) + '%' : k === 'spd' ? Math.abs(d).toFixed(2) : Math.abs(d)), x + 400, yy, 24, d > 0 ? '#8fffc8' : '#ff7fa6', { weight: 700 });
      }
      yy += 34;
    }
    if (os) for (const k of Object.keys(os)) if (!(k in st)) { txt(ctx, STAT_NAME[k], x + 30, yy, 26, COL.dim); txt(ctx, '▼ ' + fmtStat(k, os[k]).slice(1), x + 400, yy, 24, '#ff7fa6', { weight: 700 }); yy += 34; }
  }
  function statsStrip(ctx, id, x0, y, w) {
    const p = prog(), st = P.heroStats(p, id);
    frame(ctx, x0, y, w, 120);
    const por = E.img['por_' + id + '_card']; if (por) ctx.drawImage(por, x0 + 16, y + 5, 110, 110);
    const stats = [['HP', st.hp], ['SP', st.maxSp], ['ATK', st.atk], ['MAG', st.mag], ['DEF', st.def], ['SPD', Math.round(st.spd * 10) / 10], ['BRK', Math.round(st.brkMul * 100) + '%']];
    const sw = (w - 160) / stats.length;
    stats.forEach(([k, v], i) => { txt(ctx, k, x0 + 146 + i * sw, y + 40, 20, COL.dim, { weight: 600 }); txt(ctx, String(v), x0 + 146 + i * sw, y + 80, 28, COL.text, { weight: 600 }); });
  }
  function setLines(ctx, id, x, y) {
    const g = P.gearStats(prog(), id);
    const on = Object.entries(g.sets).filter(([, n]) => n >= 2);
    if (!on.length) { txt(ctx, 'No set bonus yet: wear two pieces of one set.', x, y, 22, COL.dim); return; }
    on.forEach(([st, n], i) => {
      const S = P.SETS[st];
      txt(ctx, S.name + ' (' + n + ')', x, y + i * 64, 26, COL.gold, { weight: 700 });
      txt(ctx, S.desc.filter((_, k) => (k === 0 && n >= 2) || (k === 1 && n >= 4)).join('   ·   '), x, y + 30 + i * 64, 22, '#d9cfe2');
    });
  }
  function drawGear(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    title(ctx, 'GEAR', p.bag.length + ' / ' + P.BAG_MAX + ' pieces   ·   Gold ' + p.gold);
    const all = P.members(p), si = Math.max(0, all.indexOf(U.menu.items[U.menu.sel] && U.menu.items[U.menu.sel].hero));
    const from = Math.max(0, Math.min(all.length - 4, si - 1)), ids = all.slice(from, from + 4);
    ids.forEach((id, i) => {
      const y = 196 + i * 150;
      frame(ctx, x0, y, w, 138, U.menu.items[U.menu.sel] && U.menu.items[U.menu.sel].hero === id);
      const por = E.img['por_' + id + '_card']; if (por) ctx.drawImage(por, x0 + 16, y + 14, 110, 110);
      txt(ctx, B.PARTY[id].name, x0 + 146, y + 40, 30, COL.text, { weight: 600 });
      P.SLOTS.forEach((sl, k) => {
        const it = P.byUid(p, p.heroes[id].gear[sl]), cx = x0 + 146 + (k % 2) * ((w - 170) / 2), cy = y + 78 + Math.floor(k / 2) * 34;
        txt(ctx, it ? P.itemName(it) : P.SLOT_NAME[sl] + ': —', cx, cy, 22, it ? P.RARITY[it.rarity].color : COL.dim, { weight: it ? 600 : 400 });
      });
    });
    const lit = J.flash && J.flash.sold != null ? Math.max(0, 1 - (E.realT - J.flash.t) / 1400) : 0;
    if (lit) { ctx.save(); ctx.globalAlpha = lit; txt(ctx, 'Sold for ' + J.flash.sold + ' gold', x0 + 10, 196 + ids.length * 150 + 30, 30, COL.gold, { weight: 700 }); ctx.restore(); }
    else txt(ctx, 'Every fight drops gear; bosses and every fifth floor drop two.', x0 + 10, 196 + ids.length * 150 + 30, 22, COL.dim);
  }
  function drawKit(ctx) {
    const p = prog(), id = J.hero, { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    title(ctx, B.PARTY[id].name.toUpperCase(), 'Weapon, armour and two charms');
    statsStrip(ctx, id, x0, 196, w);
    const sel = U.menu.items[U.menu.sel], it = sel && sel.slot && P.byUid(p, p.heroes[id].gear[sel.slot]);
    if (it) itemCard(ctx, it, x0, 336, w, null, P.SLOT_NAME[sel.slot].toUpperCase());
    else { frame(ctx, x0, 336, w, 250); txt(ctx, sel && sel.slot ? 'Nothing worn here.' : '', x0 + 30, 420, 28, COL.dim); }
    frame(ctx, x0, 606, w, 160); txt(ctx, 'SETS', x0 + 30, 646, 22, COL.dim, { weight: 700 }); setLines(ctx, id, x0 + 30, 686);
  }
  function drawSlot(ctx) {
    const p = prog(), id = J.hero, { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    const cur = P.byUid(p, p.heroes[id].gear[J.slot]), sel = U.menu.items[U.menu.sel];
    title(ctx, P.SLOT_NAME[J.slot].toUpperCase(), B.PARTY[id].name + '   ·   Gold ' + p.gold);
    const pick = sel && (sel.wear ? P.byUid(p, sel.wear) : sel.up ? cur : null);
    if (pick) itemCard(ctx, pick, x0, 196, w, sel.wear ? cur : null, sel.wear ? 'COMPARED WITH WHAT IS WORN' : 'WORN');
    else if (cur) itemCard(ctx, cur, x0, 196, w, null, 'WORN');
    if (sel && sel.up && cur) {
      const c = P.upgradeCost(cur);
      const lit = J.flash && J.flash.up === cur.uid ? Math.max(0, 1 - (E.realT - J.flash.t) / 800) : 0;
      txt(ctx, c ? 'Each upgrade adds 10% to every stat (up to +' + P.MAX_UP + ').' : 'Fully upgraded.', x0 + 10, 490, 24, '#d9cfe2');
      if (lit) txt(ctx, '+' + cur.up, x0 + w - 60, 250 - 30 * (1 - lit), 44, COL.gold, { weight: 700, align: 'right' });
    }
    if (sel && sel.wear) { const it = P.byUid(p, sel.wear); txt(ctx, 'Sells for ' + P.salvageValue(it) + ' gold if left spare.', x0 + 10, 490, 22, COL.dim); }
  }
  function drawDepths(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    title(ctx, 'MOONWELL DEPTHS', 'Echoes ' + p.echoes + '   ·   Deepest floor ' + p.depth.best);
    const sel = U.menu.items[U.menu.sel];
    const fl = sel && sel.fight === 'depths_farm' ? Math.max(1, p.depth.best) : p.depth.floor;
    const F = P.depthFight(p, fl), rw = P.depthReward(fl), k = 1 + P.SIGIL.gain * p.sigils;
    frame(ctx, x0, 196, w, 250, sel && !!sel.fight);
    txt(ctx, 'FLOOR ' + fl, x0 + 30, 240, 30, COL.text, { weight: 700, font: 'Cinzel' });
    const names = F.foes.map(kd => B.FOES[kd].name);
    txt(ctx, names.join('  ·  '), x0 + 30, 284, 24, '#d9cfe2');
    txt(ctx, 'Foes at ' + Math.round(F.foeScale.hp * 100) + '% health and ' + Math.round(F.foeScale.atk * 100) + '% attack', x0 + 30, 322, 22, COL.dim);
    txt(ctx, 'Win: +' + Math.round(rw.xp * k) + ' XP  ·  +' + Math.round(rw.gold * k) + ' gold  ·  +' + Math.round((sel && sel.fight === 'depths_farm' ? Math.ceil(rw.echoes / 2) : rw.echoes) * k) + ' Echoes', x0 + 30, 366, 24, COL.gold, { weight: 600 });
    txt(ctx, (fl % 5 === 0 ? 'A fifth floor: two pieces of gear.' : 'One piece of gear.') + '  Losing costs nothing.', x0 + 30, 404, 22, '#d9cfe2');
    // the Echoes bought so far (permanent, for the whole party, no cap)
    frame(ctx, x0, 466, w, 210);
    txt(ctx, 'ECHOES  ·  permanent, for the whole party, no cap', x0 + 30, 508, 22, COL.dim, { weight: 700 });
    Object.keys(P.ECHO_STATS).forEach((kk, i) => {
      const x = x0 + 30 + (i % 2) * (w / 2), y = 560 + Math.floor(i / 2) * 60;
      const lit = J.flash && J.flash.echo === kk ? Math.max(0, 1 - (E.realT - J.flash.t) / 700) : 0;
      diamond(ctx, x + 14, y - 8, 12 + lit * 8, (p.echo[kk] || 0) ? '#8fffe8' : '#1c1730', '#d8fff6');
      txt(ctx, P.ECHO_STATS[kk] + ' +' + (p.echo[kk] || 0) + '%', x + 44, y, 28, COL.text, { weight: 600 });
    });
    if (p.sigils) txt(ctx, 'Moon Sigils: ' + p.sigils + '  (+' + Math.round(p.sigils * P.SIGIL.stat * 100) + '% to every stat)', x0 + 10, 710, 22, '#e6d2ff');
  }
  function drawNewMoon(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0), n = P.sigilsFor(p), open = P.newMoonOpen(p);
    title(ctx, 'THE NEW MOON', 'Moon Sigils ' + p.sigils + '   ·   New Moons ' + p.moons);
    frame(ctx, x0, 196, w, 470, true);
    const L = [
      ['The story starts over from the Courtyard.', COL.text],
      ['Kept: gear, Echoes and Moon Sigils.', '#8fffe8'],
      ['Lost: levels, skill points, gold, items, the acts', '#ff9fbf'],
      ['cleared and the Depths’ floors.', '#ff9fbf'],
      ['', ''],
      ['Each Sigil: +' + Math.round(P.SIGIL.stat * 100) + '% to every stat, +' + Math.round(P.SIGIL.gain * 100) + '% experience and gold.', COL.gold],
      [open ? 'This New Moon pays ' + n + ' Sigils (3, +1 for every five' : 'Finish the story to begin a New Moon.', '#e6d2ff'], [open ? 'floors of the Depths, +1 for every 15 levels).' : '', '#e6d2ff'],
    ];
    L.forEach(([t, c], i) => { if (t) txt(ctx, t, x0 + 30, 250 + i * 48, 26, c, { weight: 600 }); });
    if (J.sure) txt(ctx, 'Press again to begin. This cannot be undone.', x0 + 10, 706, 26, '#ff5f97', { weight: 700 });
  }

  function drawNotice(ctx) {
    const n = J.notice; if (!n) return;
    const age = E.realT - n.t; if (age > 7000) { J.notice = null; return; }
    const k = Math.min(1, age / 250, (7000 - age) / 500), L = U.menuLayout(), h = 70 + 60 + n.lines.length * 32;
    const above = J.view !== 'map' && L.y - 96 >= h, w = above ? L.w : Math.min(900, leftArea().x1 - leftArea().x0);
    const x = above ? L.x : leftArea().x0, y = above ? L.y - 16 - h : J.view === 'map' ? Math.round(120 * (E.large ? 1.3 : 1)) : 194;
    ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * -20);
    frame(ctx, x, y, w, h, false);
    ctx.fillStyle = n.color; ctx.fillRect(x + 22, y + 24, 5, h - 48);
    txt(ctx, n.title, x + 44, y + 50, 32, COL.text, { weight: 700 });
    txt(ctx, n.sub, x + 44, y + 88, 22, '#d9cfe2');
    n.lines.forEach((l, i) => txt(ctx, l, x + 44, y + 126 + i * 32, 24, n.color, { weight: 600 }));
    ctx.restore();
  }

  J.draw = function (ctx) {
    J.infoHit = null;
    ctx.save();
    // the kingdom under every journey screen; the map screen shows it clear, the others dim it
    const mapUp = J.view === 'map';
    if (mapUp) mapArea();
    KM.draw(ctx, prog(), { quiet: !mapUp });
    if (!mapUp && !J.stands()) {
      const it = U.menu.items[U.menu.sel] || {}, M = it.mission && WD.MISSIONS[it.mission], rid = J.view === 'region' ? J.region : J.view === 'depths' ? 'ruins' : 'frontier', L = U.menuLayout();
      const im = E.img['bg_' + rid + '_wide'] || (rid === 'courtyard' ? E.img.bg_wide : null) || E.img.bg_frontier_wide; if (im) ctx.drawImage(im, -E.PAD, 0);
      const g = ctx.createLinearGradient(-E.OX, 0, W + E.OX, 0);
      g.addColorStop(0, 'rgba(6,5,14,0.93)'); g.addColorStop(0.55, 'rgba(6,5,14,0.82)'); g.addColorStop(0.78, 'rgba(6,5,14,0.35)'); g.addColorStop(1, 'rgba(6,5,14,0.45)');
      ctx.fillStyle = g; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      const last = M && M.stages[M.stages.length - 1], who = J.hero || it.hero || (last && (last.boss || last.foes[last.foes.length - 1])), u = who && E.units[who];
      if (u && E.img['unit_' + who]) { const room = L.y - 30, k = Math.min(3, room / Math.max(90, u.body ? u.body.top * 1.12 : 180)); if (room > 170) bigUnit(ctx, who, L.x + L.w / 2, L.y - 14, k, 0, !!last); }
    }
    const big = E.large && (J.view === 'region' || J.view === 'party' || J.view === 'shop' || (J.view === 'gear' && P.members(prog()).length < 4)) ? 1.2 : 1;
    J.zoom = big; if (big > 1) { ctx.translate((-E.OX + 40) * (1 - big), 170 * (1 - big)); ctx.scale(big, big); }
    if (J.view === 'starter') drawStarter(ctx);
    else if (J.view === 'map') drawMap(ctx);
    else if (J.view === 'region') drawRegion(ctx);
    else if (J.view === 'team') drawTeam(ctx);
    else if (J.view === 'party') { const { x0, x1 } = leftArea(), w = Math.min(1300, x1 - x0), it = U.menu.items[U.menu.sel], id = it && it.hero;
      title(ctx, 'THE PARTY', P.members(prog()).length + ' have joined   ·   spend skill points on each hero’s tree');
      const y = drawFaces(ctx, x0, 196, w, id); if (id && y + 340 < H - 10) heroPage(ctx, id, x0, y + 12, w); }
    else if (J.view === 'tree') drawTreeView(ctx);
    else if (J.view === 'shop') drawShop(ctx);
    else if (J.view === 'gear') drawGear(ctx);
    else if (J.view === 'kit') drawKit(ctx);
    else if (J.view === 'slot') drawSlot(ctx);
    else if (J.view === 'depths') drawDepths(ctx);
    else if (J.view === 'newmoon') drawNewMoon(ctx);
    if (big > 1) { if (J.infoHit) { const q = J.infoHit; q.x = -E.OX + 40 + (q.x + E.OX - 40) * big; q.y = 170 + (q.y - 170) * big; q.r *= big; } }
    ctx.restore(); ctx.save(); J.zoom = 1;
    drawNotice(ctx);
    ctx.restore();
  };
})(window);
