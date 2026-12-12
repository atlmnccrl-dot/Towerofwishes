/* The journey between fights (approved outline, docs/STORY.md): the act map, the party's skill
 * trees and the Merchant's shop. Uses the big list menu on the right; the left side shows the
 * acts, a hero's tree, or the goods. All rules live in progression.js. */
(function (root) {
  'use strict';
  const E = root.E, U = root.HUD, C = root.Cine, P = root.Prog, B = root.Battle;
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

  const prog = () => J.G.save.prog;
  const save = () => J.G.store();
  const isOpen = a => !a.needs || prog().cleared[a.needs];
  // an act with steps plays them in order: its next fight is the first not yet won (the boss once all are)
  const nextFight = a => (a.steps || [a.id]).find(f => !prog().cleared[f]) || a.id;
  const stepNo = a => a.steps ? a.steps.indexOf(nextFight(a)) + 1 : 0;
  const actSub = a => {
    if (a.id === 'unreturned' && J.G.save.ending) return 'Ending: ' + (J.G.save.ending === 'remembered' ? 'Remembered' : 'Unreturned');
    if (!a.steps || prog().cleared[a.id]) return a.sub;
    const k = stepNo(a); return k < a.steps.length ? 'Battle ' + k + ' of ' + a.steps.length : a.sub;
  };

  J.open = function (G, view, hero) {
    J.G = G; J.view = view || 'map'; J.hero = hero || null;
    if (G.endCard) { C.drop(G.endCard); G.endCard = null; }
    G.screen = 'journey'; G.st = null; U.info = null; U.setContext(null);
    U.show.top = 0; U.show.turn = 0; U.show.cards = 0;
    build();
    E.tween(U.show, { menu: 1 }, 300, 'out');
  };

  function build() {
    const p = prog(), sel = J.sel[J.view + (J.hero || '')] || 0;
    let items;
    if (J.view === 'map') {
      const pts = P.members(p).reduce((n, id) => n + p.heroes[id].points, 0);
      items = ACTS.map(a => ({ label: 'Act ' + a.num + ' · ' + a.short, act: a.id, ok: isOpen(a) && a.ready,
        cost: !isOpen(a) ? 'Sealed' : !a.ready ? 'Soon' : p.cleared[a.id] ? 'Cleared' : a.steps ? 'Fight ' + stepNo(a) + '/' + a.steps.length : 'Fight', costCol: p.cleared[a.id] ? '#8fe6ff' : isOpen(a) && a.ready ? '#ff5f97' : '#6f6680' }));
      items.push({ label: 'Party', go: 'party', cost: pts ? pts + ' point' + (pts > 1 ? 's' : '') : '', costCol: '#ffd27a' });
      items.push({ label: 'The Merchant', go: 'shop', cost: p.gold + ' g', costCol: '#ffd27a' });
      items.push({ label: 'Title', go: 'title' });
    } else if (J.view === 'party') {
      items = P.members(p).map(id => ({ label: B.PARTY[id].name + '  ·  Lv ' + p.heroes[id].lv, hero: id, cost: p.heroes[id].points ? p.heroes[id].points + ' pt' : '', costCol: '#ffd27a' }));
      items.push({ label: 'Back', back: true });
    } else if (J.view === 'tree') {
      items = [];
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

  function back() {
    E.audio.play('ui_back', { vol: 0.5 });
    if (J.view === 'tree') { J.view = 'party'; J.hero = null; }
    else if (J.view === 'party' || J.view === 'shop') J.view = 'map';
    else { E.tween(U.show, { menu: 0 }, 200); return J.G.toTitle(); }
    build();
  }

  function confirm() {
    const it = U.menu.items[U.menu.sel], p = prog();
    J.sel[J.view + (J.hero || '')] = U.menu.sel;
    if (it.back) return back();
    if (J.view === 'map') {
      if (it.act) {
        if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
        E.audio.play('ui_ok', { vol: 0.6 });
        E.tween(U.show, { menu: 0 }, 200);
        J.G.screen = 'battle-wait'; J.G.startBattle(nextFight(ACTS.find(a => a.id === it.act)));
        return;
      }
      E.audio.play('ui_ok', { vol: 0.6 });
      if (it.go === 'title') { E.tween(U.show, { menu: 0 }, 200); return J.G.toTitle(); }
      J.view = it.go; build(); return;
    }
    if (J.view === 'party') { E.audio.play('ui_ok', { vol: 0.6 }); J.view = 'tree'; J.hero = it.hero; build(); return; }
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

  function drawMap(ctx) {
    const p = prog(), { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    title(ctx, 'THE JOURNEY', 'Gold ' + p.gold + '   ·   Skybreaker: ' + (J.G.save.skybreakerOwner === 'player' ? 'yours' : J.G.save.skybreakerOwner === 'varric' ? 'Varric’s' : 'at the Merchant'));
    const selAct = U.menu.items[U.menu.sel] && U.menu.items[U.menu.sel].act;
    // five acts in a column of compact cards, the party below
    const step = 104, ch = 94;
    ACTS.forEach((a, i) => {
      const y = 194 + i * step, open = isOpen(a), on = selAct === a.id;
      ctx.save(); ctx.globalAlpha = open ? 1 : 0.55;
      frame(ctx, x0, y, w, ch, on);
      diamond(ctx, x0 + 56, y + ch / 2, 22, p.cleared[a.id] ? '#8fe6ff' : open && a.ready ? '#c32f63' : '#2a2140', '#f4e6ff');
      txt(ctx, a.num, x0 + 56, y + ch / 2 + 2, a.num.length > 2 ? 20 : 24, '#fff', { align: 'center', weight: 700, font: 'Cinzel' });
      txt(ctx, a.name, x0 + 104, y + 34, 32, COL.text, { weight: 600 });
      txt(ctx, open ? actSub(a) : 'Sealed until Act ' + ACTS[i - 1].num + ' is cleared', x0 + 104, y + 66, 22, open ? '#d9cfe2' : COL.dim);
      const status = p.cleared[a.id] ? 'CLEARED' : !open ? 'SEALED' : !a.ready ? 'IN PROGRESS' : '';
      if (status) txt(ctx, status, x0 + w - 30, y + 34, 20, p.cleared[a.id] ? COL.cyan : COL.dim, { align: 'right', weight: 700 });
      ctx.restore();
    });
    drawParty(ctx, x0, 726, w);
  }
  function drawParty(ctx, x0, y, w) {
    const p = prog(), ids = P.members(p), n = ids.length, cw = Math.min(290, (w - 10 * (n - 1)) / n);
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
      if (h.points) txt(ctx, h.points + ' pt', x + cw - 22, y + 80, 22, COL.gold, { align: 'right', weight: 700 });
    });
  }

  function drawTreeView(ctx) {
    const p = prog(), id = J.hero, h = p.heroes[id], st = P.heroStats(p, id), { x0, x1 } = leftArea(), w = Math.min(900, x1 - x0);
    title(ctx, B.PARTY[id].name.toUpperCase(), 'Lv ' + h.lv + '   ·   ' + h.points + ' skill point' + (h.points === 1 ? '' : 's') + '   ·   ' + h.xp + ' / ' + P.xpToNext(h.lv) + ' XP');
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

  J.draw = function (ctx) {
    ctx.save();
    ctx.translate(0, 0);
    const g = ctx.createLinearGradient(-E.OX, 0, W + E.OX, 0);
    g.addColorStop(0, 'rgba(6,5,14,0.9)'); g.addColorStop(0.6, 'rgba(6,5,14,0.72)'); g.addColorStop(1, 'rgba(6,5,14,0.55)');
    ctx.fillStyle = g; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    if (J.view === 'map') drawMap(ctx);
    else if (J.view === 'party') { const { x0, x1 } = leftArea(); title(ctx, 'THE PARTY', 'Spend skill points on each hero’s tree'); drawParty(ctx, x0, 210, Math.min(900, x1 - x0)); }
    else if (J.view === 'tree') drawTreeView(ctx);
    else if (J.view === 'shop') drawShop(ctx);
    ctx.restore();
  };
})(window);
