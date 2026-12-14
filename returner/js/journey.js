/* The journey between fights (approved outline, docs/STORY.md): the act map, the party's skill
 * trees and the Merchant's shop. Uses the big list menu on the right; the left side shows the
 * acts, a hero's tree, or the goods. All rules live in progression.js. */
(function (root) {
  'use strict';
  const E = root.E, U = root.HUD, C = root.Cine, P = root.Prog, B = root.Battle, WD = root.World, RO = root.Roster;
  const W = E.W, H = E.H;
  const J = root.Journey = { G: null, view: 'map', hero: null, sel: {} };
  const COL = U.COL;

  const ACTS = [
    { id: 'varric', num: 'I', name: 'The Courtyard', short: 'The Courtyard', sub: 'Varric — The Returner', ready: true },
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
    J.G = G; J.view = view || 'map'; J.hero = hero || null; G.mission = null;
    if (J.view === 'map' && J.region && G.fightId && WD.MISSIONS[G.fightId]) J.view = 'region';   // back from a mission: its region
    if (G.endCard) { C.drop(G.endCard); G.endCard = null; }
    G.screen = 'journey'; G.st = null; U.info = null; U.setContext(null);
    U.show.top = 0; U.show.turn = 0; U.show.cards = 0;
    // training while away (optional): the party trained while the game was closed
    const tr = P.trainAway(prog(), Date.now());
    if (tr) {
      save();
      const lv = Object.entries(tr.levels).map(([id, [a, b]]) => B.PARTY[id].name + ' reached Lv ' + b + '!');
      notice({ title: 'While you were away', sub: 'Trained ' + (tr.min >= 60 ? Math.floor(tr.min / 60) + ' h ' : '') + (tr.min % 60) + ' min  ·  +' + tr.xp + ' XP each', lines: lv.length ? lv.slice(0, 2) : ['The party kept training.'], color: '#ffd27a' });
    } else save();
    build();
    E.tween(U.show, { menu: 1 }, 300, 'out');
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
      items.push({ label: 'Team', go: 'team', cost: P.team(p).length + ' / ' + P.TEAM_MAX, costCol: '#d9cfe2' });
      items.push({ label: 'Party', go: 'party', cost: pts ? pts + ' point' + (pts > 1 ? 's' : '') : '', costCol: '#ffd27a' });
      items.push({ label: 'Gear', go: 'gear', cost: p.bag.length + ' / ' + P.BAG_MAX, costCol: '#d9cfe2' });
      items.push({ label: 'The Merchant', go: 'shop', cost: p.gold + ' g', costCol: '#ffd27a' });
      if (P.newMoonOpen(p) || p.moons) items.push({ label: 'New Moon', go: 'newmoon', cost: P.sigilsFor(p) ? '+' + P.sigilsFor(p) + ' Sigils' : '', costCol: '#e6d2ff' });
      items.push({ label: 'Title', go: 'title' });
    } else if (J.view === 'region') {
      items = WD.REGION[J.region].missions.map(id => { const M = WD.MISSIONS[id], open = WD.missionOpen(p, id), st = p.stars[id] || [];
        return { label: 'Mission ' + M.n + (M.ruler && M.boss ? '  ·  ' + B.BOSSES[M.boss].name.replace(/ —.*/, '') : ''), mission: id, ok: open,
          cost: !open ? 'Sealed' : p.cleared[id] ? [0, 1, 2].map(i => st[i] ? '\u25c6' : '\u25c7').join('') : 'Lv ' + M.lv, costCol: !open ? '#6f6680' : p.cleared[id] ? '#ffd27a' : '#ff5f97' }; });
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
  }
  J.build = build;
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
    else if (J.view === 'team' && J.pending) { J.pending = null; J.view = 'region'; }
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
      J.view = 'map'; J.sel = {}; save(); build(); return;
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
      J.view = it.go; build(); return;
    }
    if (J.view === 'region') {
      if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
      E.audio.play('ui_ok', { vol: 0.6 });
      // a ruler built before the expansion is fought by the story's own party; every other mission by the team
      if (WD.MISSIONS[it.mission].party) return begin(it.mission);
      J.pending = it.mission; J.view = 'team'; J.sel.team = 0; build(); return;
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
      if (it.wear) { P.equip(p, J.hero, J.slot, it.wear); save(); E.audio.play('clang', { vol: 0.5 }); E.audio.play('ui_ok', { vol: 0.6 }); J.view = 'kit'; J.slot = null; build(); return; }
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
      if (P.buy(p, it.item, 1)) { E.audio.play('ting', { vol: 0.7 }); J.flash = { item: it.item, t: E.realT }; save(); }
      else E.audio.play('ui_back', { vol: 0.5 });
      build();
    }
  }

  function begin(id) {
    E.tween(U.show, { menu: 0 }, 200);
    J.G.mission = null; J.G.screen = 'battle-wait'; J.G.startBattle(id);
  }

  J.input = function (type, p) {
    const n = U.menu.items.length;
    if (type === 'key') {
      if (p === 'ArrowUp' || p === 'w') { U.menu.sel = (U.menu.sel - 1 + n) % n; E.audio.play('ui_move', { vol: 0.35 }); }
      else if (p === 'ArrowDown' || p === 's') { U.menu.sel = (U.menu.sel + 1) % n; E.audio.play('ui_move', { vol: 0.35 }); }
      else if (p === 'Enter' || p === ' ' || p === 'z') confirm();
      else if (p === 'Escape' || p === 'Backspace' || p === 'x') back();
      return true;
    }
    if (type === 'move' && root.matchMedia && root.matchMedia('(hover: hover)').matches) { const i = U.hitMenu(p); if (i >= 0) U.menu.sel = i; }
    if (type === 'down') {
      const i = U.hitMenu(p);
      if (i >= 0) { if (i === U.menu.sel) confirm(); else { U.menu.sel = i; E.audio.play('ui_move', { vol: 0.35 }); } }
    }
    return true;
  };

  // ---- drawing ------------------------------------------------------------------------------
  const txt = (...a) => U.txt(...a);
  function frame(ctx, x, y, w, h, lit) {
    U.nine(ctx, E.img.ui_menu_panel, x, y, w, h, 18, 2);
    if (lit) { ctx.save(); ctx.strokeStyle = '#ff5f97'; ctx.lineWidth = 3; ctx.shadowColor = '#ff5f97'; ctx.shadowBlur = 14; ctx.strokeRect(x + 10, y + 10, w - 20, h - 20); ctx.restore(); }
  }
  // how much room the left side has (up to the menu)
  function leftArea() {
    const L = U.menuLayout();
    return { x0: -E.OX + 40, x1: L.x - 40 };
  }
  function title(ctx, s, sub) {
    const { x0 } = leftArea();
    C.caText(ctx, s, x0 + 10, 92, 78, '#f4f0ff', { align: 'left', spread: 2, glow: 'rgba(255,90,140,0.35)' });
    if (sub) txt(ctx, sub, x0 + 14, 156, 28, COL.dim);
  }
  function diamond(ctx, x, y, r, fill, stroke) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4);
    if (fill) { ctx.fillStyle = fill; ctx.fillRect(-r, -r, 2 * r, 2 * r); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 3; ctx.strokeRect(-r, -r, 2 * r, 2 * r); }
    ctx.restore();
  }

  // ---- the world: ten regions on one road, the five lands between the Archive and the Throne ----
  const NODE = { frontier: [0.0, 0.5], courtyard: [0.07, 0.86], ruins: [0.19, 0.6], archive: [0.31, 0.32], emberfall: [0.47, 0.14], marsh: [0.47, 0.68],
    abbey: [0.63, 0.14], vesper: [0.63, 0.68], steppe: [0.77, 0.41], throne: [0.91, 0.68], moon: [0.91, 0.14] };
  const ROADS = [['frontier', 'courtyard'], ['courtyard', 'ruins'], ['ruins', 'archive'], ['archive', 'emberfall'], ['archive', 'marsh'], ['emberfall', 'abbey'], ['marsh', 'vesper'],
    ['abbey', 'steppe'], ['vesper', 'steppe'], ['steppe', 'throne'], ['throne', 'moon']];
  function drawMap(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(980, x1 - x0);
    const done = WD.ORDER.filter(id => p.cleared[id]).length, stars = Object.values(p.stars || {}).reduce((n, st) => n + st.filter(Boolean).length, 0);
    title(ctx, 'THE JOURNEY', 'Gold ' + p.gold + '   ·   Missions ' + done + ' / ' + WD.ORDER.length + '   ·   Goals ' + stars + ' / ' + WD.ORDER.length * 3);
    const my = 186, mh = 520, sel = U.menu.items[U.menu.sel] && U.menu.items[U.menu.sel].region, next = WD.nextMission(p);
    frame(ctx, x0, my, w, mh);
    const at = id => [x0 + 50 + NODE[id][0] * (w - 100), my + 44 + NODE[id][1] * (mh - 130)];
    ctx.save(); ctx.lineWidth = 4; ctx.setLineDash([10, 9]);
    for (const [a, b] of ROADS) {
      const [ax, ay] = at(a), [bx, by] = at(b), lit = WD.regionOpen(p, b) && WD.regionOpen(p, a);
      ctx.strokeStyle = lit ? 'rgba(255,214,228,0.6)' : 'rgba(120,105,150,0.3)';
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    }
    ctx.restore();
    for (const R of WD.REGIONS) {
      const [x, y] = at(R.id), open = WD.regionOpen(p, R.id), n = WD.regionProgress(p, R.id), on = sel === R.id, here = next && WD.MISSIONS[next].region === R.id;
      ctx.save(); ctx.globalAlpha = open ? 1 : 0.5;
      if (here) { const k = 0.5 + 0.5 * Math.sin(E.realT / 300); diamond(ctx, x, y, 30 + k * 6, null, `rgba(255,95,151,${0.7 - k * 0.4})`); }
      const all = n >= R.missions.length;
      diamond(ctx, x, y, on ? 26 : 21, all ? '#8fe6ff' : open ? '#c32f63' : '#2a2140', on ? '#ffffff' : '#f4e6ff');
      txt(ctx, open ? (all ? '✓' : String(n)) : '', x, y + 2, 22, all ? '#10202a' : '#fff', { align: 'center', weight: 700 });
      const nm = R.name.replace(/^The /, '');
      txt(ctx, nm, x, y + 54, on ? 24 : 21, on ? '#fff' : open ? COL.text : COL.dim, { align: 'center', weight: on ? 700 : 600 });
      txt(ctx, 'Lv ' + R.lv[0] + '–' + R.lv[1], x, y + 80, 17, open ? '#d9cfe2' : COL.dim, { align: 'center' });
      ctx.restore();
    }
    drawParty(ctx, x0, 726, w, P.team(p));
  }

  // ---- a region: its six missions; the one picked shows its stages, its pay and its goals ----
  const face = (ctx, kind, x, y, h) => { const im = E.img['por_' + kind + '_turn']; if (im) ctx.drawImage(im, x, y, im.width * h / im.height, h); return im ? im.width * h / im.height : 0; };
  function drawRegion(ctx) {
    const p = prog(), R = WD.REGION[J.region], { x0, x1 } = leftArea(), w = Math.min(980, x1 - x0);
    title(ctx, R.name.toUpperCase(), 'Levels ' + R.lv[0] + '–' + R.lv[1] + '   ·   ' + WD.regionProgress(p, R.id) + ' / 6 cleared   ·   your team: Lv ' + Math.round(P.partyLv(p)));
    const it = U.menu.items[U.menu.sel], id = it && it.mission;
    if (!id) return;
    const M = WD.MISSIONS[id], open = WD.missionOpen(p, id), rw = P.missionReward(id), first = !p.cleared[id], st = p.stars[id] || [];
    frame(ctx, x0, 186, w, 392, open);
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
    frame(ctx, x0, 590, w, 124);
    txt(ctx, (first ? 'First clear: ' : 'Again: ') + '+' + Math.round(rw.xp * (first ? 1 : P.MISSION.replayXp)) + ' XP  ·  +' + Math.round(rw.gold * (first ? 1 : P.MISSION.replayGold)) + ' gold  ·  gear', x0 + 30, 630, 24, COL.gold, { weight: 600 });
    const nj = [].concat(M.joins || []).filter(h => !p.joined.includes(h)), who = nj.length ? nj.map(h => B.PARTY[h].name).join(' and ') + (nj.length > 1 ? ' join' : ' joins') + ' when it is cleared.' : M.party ? 'Fought by the story’s own party.' : '';
    if (who) txt(ctx, who, x0 + w - 30, 630, 22, '#8fffe8', { align: 'right', weight: 600 });
    const GOALS = ['Clear it', 'Nobody falls', 'Within ' + M.turns + ' turns'];
    GOALS.forEach((g, i) => { const x = x0 + 44 + i * (w - 60) / 3;
      diamond(ctx, x, 676, 10, st[i] ? '#ffd27a' : '#1c1730', '#f4e6ff'); txt(ctx, g, x + 26, 684, 22, st[i] ? COL.gold : '#d9cfe2', { weight: 600 }); });
    drawParty(ctx, x0, 726, w, P.missionParty(p, id).filter(h => p.heroes[h]));
  }

  // ---- the team: four of everyone who has joined; the one under the cursor shows who they are ----
  function heroPage(ctx, id, x0, y, w) {
    const p = prog(), D = B.PARTY[id], st = P.heroStats(p, id);
    frame(ctx, x0, y, w, 330);
    const por = E.img['por_' + id + '_card']; if (por) ctx.drawImage(por, x0 + 20, y + 18, 110, 110);
    txt(ctx, D.name, x0 + 150, y + 50, 36, COL.text, { weight: 700 });
    txt(ctx, roleName(id) + '   ·   Lv ' + p.heroes[id].lv, x0 + 150, y + 88, 24, '#ffd6e4', { weight: 600 });
    const rule = D.pipOn && RO.PIP_RULE[D.pipOn];
    if (D.pipName) txt(ctx, D.pipName + ' ◆◆◆: from the basic attack' + (rule ? ' and ' + rule : ''), x0 + 150, y + 120, 20, '#d9cfe2');
    // bonds: the three closest partners, and how near each is to a combination
    const near = P.members(p).filter(o => o !== id && !P.hasCombo(id, o)).map(o => [o, (p.bonds || {})[P.bondKey(id, o)] || 0]).filter(x => x[1] > 0).sort((u, v) => v[1] - u[1]).slice(0, 3);
    if (near.length) txt(ctx, 'Bonds: ' + near.map(([o, n]) => B.PARTY[o].name + (P.bonded(p, id, o) ? ' \u2726' : ' ' + Math.min(n, B.GROWTH.bond.at) + '/' + B.GROWTH.bond.at)).join('   '), x0 + 150, y + 146, 19, '#e6d2ff');
    const stats = [['HP', st.hp], ['SP', st.maxSp], ['ATK', st.atk], ['MAG', st.mag], ['DEF', st.def], ['SPD', st.spd]];
    stats.forEach(([k, v], i) => { const x = x0 + w - 330 + (i % 3) * 108, yy = y + 44 + Math.floor(i / 3) * 46; txt(ctx, k, x, yy, 18, COL.dim, { weight: 600 }); txt(ctx, String(v), x + 46, yy, 24, COL.text, { weight: 600 }); });
    // what they can do
    (B.OWN[id] || []).slice(0, 5).forEach((k, i) => {
      const a = B.ACTIONS[k], yy = y + 166 + i * 32;
      const rk = P.rankOf((p.heroes[id].uses || {})[k]);
      txt(ctx, a.name + (rk ? ' ' + P.RANK[rk] : ''), x0 + 30, yy, 23, a.pipCost ? COL.gold : rk ? '#e6d2ff' : COL.text, { weight: 600 });
      txt(ctx, a.pipCost ? '◆◆◆' : a.sp ? a.sp + ' SP' : '', x0 + 300, yy, 20, a.pipCost ? COL.gold : '#8fe6ff');
      U.rich(ctx, (a.desc || [])[0] || '', x0 + 380, yy, 20, '#d9cfe2', COL.pink);
    });
  }
  function drawTeam(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(980, x1 - x0), t = P.team(p);
    title(ctx, 'THE TEAM', J.pending ? WD.REGION[WD.MISSIONS[J.pending].region].name + '   ·   Mission ' + WD.MISSIONS[J.pending].n + '   ·   Lv ' + WD.MISSIONS[J.pending].lv : P.members(p).length + ' have joined   ·   four fight at a time');
    drawParty(ctx, x0, 190, w, t);
    const it = U.menu.items[U.menu.sel], id = it && it.pick || t[0];
    if (id) heroPage(ctx, id, x0, 360, w);
    txt(ctx, 'Those who stay behind earn half the experience.', x0 + 6, 724, 22, COL.dim);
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
      txt(ctx, B.PARTY[id].name, x + tx, y + 44, 28, COL.text, { weight: 600 });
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
    const stats = [['HP', st.hp], ['SP', st.maxSp], ['ATK', st.atk], ['MAG', st.mag], ['DEF', st.def], ['SPD', st.spd], ['BRK', Math.round(st.brkMul * 100) + '%']];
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
      const m = E.fxm[ITEM_IC[it.item]], fi = E.img['fx_' + ITEM_IC[it.item]];
      if (m && fi) { const f = Math.floor(E.realT / 1000 * m.fps) % m.frames, sc = 150 / Math.max(m.w, m.h); ctx.drawImage(fi, f * m.w, 0, m.w, m.h, x0 + 40, 270, m.w * sc, m.h * sc); }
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
    const stats = [['HP', st.hp], ['SP', st.maxSp], ['ATK', st.atk], ['MAG', st.mag], ['DEF', st.def], ['SPD', st.spd], ['BRK', Math.round(st.brkMul * 100) + '%']];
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
    const above = L.y - 96 >= h, w = above ? L.w : Math.min(900, leftArea().x1 - leftArea().x0);
    const x = above ? L.x : leftArea().x0, y = above ? L.y - 16 - h : 194;
    ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * -20);
    frame(ctx, x, y, w, h, false);
    ctx.fillStyle = n.color; ctx.fillRect(x + 22, y + 24, 5, h - 48);
    txt(ctx, n.title, x + 44, y + 50, 32, COL.text, { weight: 700 });
    txt(ctx, n.sub, x + 44, y + 88, 22, '#d9cfe2');
    n.lines.forEach((l, i) => txt(ctx, l, x + 44, y + 126 + i * 32, 24, n.color, { weight: 600 }));
    ctx.restore();
  }

  // the choice of a first hero: the three side by side, the chosen one lit, why they set out
  function drawStarter(ctx) {
    const { x0, x1 } = leftArea(), w = Math.min(980, x1 - x0), it = U.menu.items[U.menu.sel], on = it && it.starter;
    title(ctx, 'THE ADVENTURER\u2019S GATHERING', 'Choose who sets out. The other two may cross your path later.');
    const cw = (w - 20) / 3, y = 200, ch = 380;
    P.STARTERS.forEach((id, i) => {
      const x = x0 + i * (cw + 10), lit = id === on;
      ctx.save(); if (!lit) ctx.globalAlpha = 0.55;
      frame(ctx, x, y, cw, ch, lit);
      const u = E.units[id], idle = u && u.clips && u.clips.idle, fr = idle && u.frames[idle[Math.floor(E.realT / 1000 * (u.fps || 8)) % idle.length]];
      if (u && fr) { const k = Math.min(u.scale * 1.3, (ch - 140) / fr[3]) * (lit ? 1 : 0.92);
        ctx.imageSmoothingEnabled = false; ctx.drawImage(E.img['unit_' + id], fr[0], fr[1], fr[2], fr[3], x + cw / 2 + fr[4] * k, y + ch - 110 + fr[5] * k, fr[2] * k, fr[3] * k); }
      else { const por = E.img['por_' + id + '_card']; if (por) ctx.drawImage(por, x + cw / 2 - 80, y + 40, 160, 160); }
      txt(ctx, B.PARTY[id].name, x + cw / 2, y + ch - 76, 34, COL.text, { align: 'center', weight: 600 });
      txt(ctx, stars(P.baseStars(id)) + '   ' + roleName(id), x + cw / 2, y + ch - 36, 24, '#ffd27a', { align: 'center' });
      ctx.restore();
    });
    if (on) { const lines = U.fitLines(ctx, WHY[on], w - 40, 28); lines.forEach((l, i) => txt(ctx, l, x0 + 20, y + ch + 50 + i * 36, 28, '#e6dcef')); }
  }

  J.draw = function (ctx) {
    ctx.save();
    ctx.translate(0, 0);
    const g = ctx.createLinearGradient(-E.OX, 0, W + E.OX, 0);
    g.addColorStop(0, 'rgba(6,5,14,0.9)'); g.addColorStop(0.6, 'rgba(6,5,14,0.72)'); g.addColorStop(1, 'rgba(6,5,14,0.55)');
    ctx.fillStyle = g; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    if (J.view === 'starter') drawStarter(ctx);
    else if (J.view === 'map') drawMap(ctx);
    else if (J.view === 'region') drawRegion(ctx);
    else if (J.view === 'team') drawTeam(ctx);
    else if (J.view === 'party') { const { x0, x1 } = leftArea(), w = Math.min(980, x1 - x0), it = U.menu.items[U.menu.sel], id = it && it.hero;
      title(ctx, 'THE PARTY', P.members(prog()).length + ' have joined   ·   spend skill points on each hero’s tree');
      const y = drawFaces(ctx, x0, 196, w, id); if (id && y + 340 < H - 10) heroPage(ctx, id, x0, y + 12, w); }
    else if (J.view === 'tree') drawTreeView(ctx);
    else if (J.view === 'shop') drawShop(ctx);
    else if (J.view === 'gear') drawGear(ctx);
    else if (J.view === 'kit') drawKit(ctx);
    else if (J.view === 'slot') drawSlot(ctx);
    else if (J.view === 'depths') drawDepths(ctx);
    else if (J.view === 'newmoon') drawNewMoon(ctx);
    drawNotice(ctx);
    ctx.restore();
  };
})(window);
