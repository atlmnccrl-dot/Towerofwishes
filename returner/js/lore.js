/* The story told on screen, and the first fight taught.
 *
 * Every story sentence here is the author's own, from "The Last Horizon"
 * (docs/source/last_horizon.md, 2026-12-14), quoted or put in the second person
 * ("the player simply wants to..." -> "You simply want to..."). Nothing is invented.
 *   - Lore.prologue: the world before the game, over the painted lands (a new journey, or
 *     "The story so far" on the map). A tap shows the rest of a page, then turns it.
 *   - Lore.whoYouAre: after the starter is chosen: who you are and what you want.
 *   - Lore.GOAL: what the story asks of you at each step (shown before a mission's fights).
 *   - Lore.tip: the first fight's lessons, one panel at a time, each shown once. */
(function (root) {
  'use strict';
  const E = root.E, W = E.W, H = E.H;
  const SERIF = '"Playfair Display", Georgia, serif', CAPS = 'Cinzel, Georgia, serif';
  const L = root.Lore = {};

  // ---- the world before (the author's opening, section 1) -------------------------------------
  const PROLOGUE = [
    { plate: 'worldsend', lines: ['A thousand years ago, seven great civilizations united against an enemy known only as The Unreturned.', 'The war lasted seventeen years.'] },
    { plate: 'steppe', lines: ['Entire kingdoms disappeared, oceans changed, mountains collapsed, and some of the greatest warriors in history were killed.', 'Humanity eventually won.', 'Or so the history books say.'] },
    { plate: 'throne', lines: ['In reality, the seven rulers abandoned their own armies during the final battle, sealing hundreds of thousands of soldiers alongside the enemy beyond the boundaries of the known world.', 'Their descendants still rule today.'] },
    { plate: 'ruins', lines: ['Now, a thousand years later, something is breaking the ancient seals.', 'Forgotten warriors are returning. Ruined civilizations are reappearing.'] },
    { plate: 'frontier', lines: ['A small frontier town, during the annual Adventurer’s Gathering.', 'Hundreds of travelers arrive looking for work, wealth, companions and opportunities to explore the world.', 'You simply want to become an adventurer, earn money, travel the world and make a name for yourself.'] },
  ];
  L.PROLOGUE = PROLOGUE;

  // ---- what the story asks of you (the author's chapter summaries, section 2 and 4) -----------
  L.GOAL = {
    frontier_1: 'Festivals, merchants, taverns, rival adventurers, small contracts. Take your first contracts and make a name for yourself.',
    frontier_2: 'Small contracts, and rumors about distant lands.',
    frontier_3: 'Your first major contract: accompany a group of adventurers to an abandoned fortress and retrieve an old royal banner.',
    courtyard_1: 'Find the old royal banner inside the abandoned fortress.',
    courtyard_2: 'Inside the fortress: a battlefield that looks as though the fighting ended minutes ago, despite being abandoned for centuries.',
    courtyard_3: 'Royal soldiers arrive and demand that the knight be executed and everything inside the fortress be destroyed. Your expedition leader refuses. The royal soldiers turn against your group.',
    courtyard_4: 'Escape the fortress, find the surviving expedition members, and discover why the kingdom will kill its own people to conceal an old battlefield.',
    courtyard_5: 'Varric tells you to travel to the Hollow Archive and find someone named Quill. Reaching it requires crossing several regions.',
    jungle_1: 'The road to the Hollow Archive crosses several regions.',
    ruins_1: 'The party crosses a flooded kingdom whose royal capital disappeared during the ancient war.',
    archive_1: 'Reach Quill, who has spent his life investigating contradictions in recorded history.',
    emberfall_1: 'Emberfall’s people are being forced to supply an increasingly aggressive royal military. Cindra leads a rebellion.',
    marsh_1: 'In Mirror Marsh, the boundary separating the modern world from the forgotten world is unusually thin.',
    abbey_1: 'Winter Abbey has stood untouched for a thousand years. Its Abbot claims his order is responsible for keeping the world safe.',
    vesper_1: 'The royal navy is blockading Port Vesper. Captain Marisol assembles a fleet to break through.',
    steppe_1: 'The ancient armies return in overwhelming numbers. The current kingdoms declare war against them.',
    crown_1: 'A hidden kingdom, ruled by one of the seven original rulers, who survived the centuries by retreating underground.',
    isles_1: 'An isolated civilization refused to take part in the original betrayal and was erased from history. Earn their cooperation.',
    throne_1: 'With the truth exposed, the royal capital collapses into civil war.',
    moon_1: 'Beyond the final gateway lies the forgotten world.',
  };

  // ---- a full-screen story page: painted land, slow pan, lines fading in --------------------
  let book = null;           // { pages, i, t0, shown, done, skip }
  function wrap(ctx, s, maxW, font) {
    ctx.font = font; const out = []; let cur = '';
    for (const w of s.split(/\s+/)) { const t = cur ? cur + ' ' + w : w; if (cur && ctx.measureText(t).width > maxW) { out.push(cur); cur = w; } else cur = t; }
    if (cur) out.push(cur); return out;
  }
  const PER_LINE = 1700;
  function skipRect() { return { x: W - 230, y: 40, w: 180, h: 64 }; }
  L.drawBook = function (ctx) {
    const b = book; if (!b) return;
    const pg = b.pages[b.i], t = E.realT - b.t0;
    ctx.save();
    ctx.fillStyle = '#05040a'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    const im = E.img['bg_' + pg.plate + '_wide'];
    if (im) {
      // the land drifts slowly across, as if seen from a moving cart
      const k = Math.min(1, t / 16000), sc = Math.max((W + 2 * E.OX) / im.width, H / im.height) * 1.06;
      const dw = im.width * sc, dh = im.height * sc, x = -E.OX - (dw - (W + 2 * E.OX)) * (0.15 + 0.7 * k), y = (H - dh) / 2;
      ctx.globalAlpha = Math.min(1, t / 900); ctx.drawImage(im, x, y, dw, dh); ctx.globalAlpha = 1;
    }
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, 'rgba(5,4,10,0.55)'); g.addColorStop(0.45, 'rgba(5,4,10,0.35)'); g.addColorStop(1, 'rgba(5,4,10,0.92)');
    ctx.fillStyle = g; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    // the lines, one after another, low on the page
    const font = `italic 500 40px ${SERIF}`, maxW = Math.min(1300, W - 160);
    const blocks = pg.lines.map(s => wrap(ctx, s, maxW, font));
    let total = blocks.reduce((n, bl) => n + bl.length, 0) * 54 + (blocks.length - 1) * 22;
    let y = H - 90 - total;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = font;
    blocks.forEach((bl, i) => {
      const a = b.shown > i ? 1 : Math.max(0, Math.min(1, (t - i * PER_LINE) / 700));
      for (const ln of bl) {
        ctx.globalAlpha = a; ctx.shadowColor = '#000'; ctx.shadowBlur = 14;
        ctx.fillStyle = i === blocks.length - 1 && blocks.length > 1 ? '#ffe2a8' : '#f4f0ff';
        ctx.fillText(ln, W / 2, y); y += 54;
      }
      y += 22;
    });
    ctx.shadowBlur = 0; ctx.globalAlpha = 1;
    // where we are in the book, and how to go on
    for (let i = 0; i < b.pages.length; i++) { ctx.fillStyle = i === b.i ? '#ffd27a' : 'rgba(255,255,255,0.3)'; ctx.fillRect(W / 2 - b.pages.length * 14 + i * 28, H - 40, 16, 4); }
    if (pageDone(b)) { ctx.globalAlpha = 0.5 + 0.4 * Math.sin(E.realT / 260); ctx.font = `700 22px ${CAPS}`; ctx.fillStyle = '#d9cfe2'; ctx.textAlign = 'right'; ctx.fillText('TAP TO CONTINUE', W - 60, H - 40); ctx.globalAlpha = 1; }
    if (b.skip) {
      const r = skipRect(); ctx.fillStyle = 'rgba(10,8,20,0.6)'; ctx.fillRect(r.x, r.y, r.w, r.h);
      ctx.strokeStyle = 'rgba(255,210,122,0.6)'; ctx.lineWidth = 2; ctx.strokeRect(r.x, r.y, r.w, r.h);
      ctx.font = `700 24px ${CAPS}`; ctx.fillStyle = '#efe6ee'; ctx.textAlign = 'center'; ctx.fillText('SKIP  ▸', r.x + r.w / 2, r.y + r.h / 2 + 1);
    }
    if (pg.title) { C().caText(ctx, pg.title.toUpperCase(), W / 2, 200, 70, '#f4f0ff', { spread: 2, glow: '#ffc04a', alpha: Math.min(1, t / 700) }); }
    if (pg.sub) { ctx.font = `700 26px ${CAPS}`; ctx.fillStyle = '#c9a96a'; ctx.textAlign = 'center'; ctx.globalAlpha = Math.min(1, t / 700); ctx.fillText(pg.sub.toUpperCase(), W / 2, 270); ctx.globalAlpha = 1; }
    ctx.restore();
  };
  const C = () => root.Cine;
  const pageDone = b => b.shown >= b.pages[b.i].lines.length || E.realT - b.t0 > (b.pages[b.i].lines.length - 1) * PER_LINE + 800;

  // plays pages on their own screen; resolves when the last is turned (or skipped)
  L.play = function (G, pages, opt) {
    opt = opt || {};
    return new Promise(res => {
      const prev = G.screen;
      G.screen = 'lore';
      book = { pages, i: 0, t0: E.realT, shown: 0, skip: opt.skip !== false };
      if (E.audio.playMusic && opt.music) E.audio.playMusic(opt.music);
      const end = () => { off(); book = null; G.screen = prev === 'lore' ? 'title' : prev; res(); };
      const turn = () => {
        const b = book;
        if (!pageDone(b)) { b.shown = b.pages[b.i].lines.length; return; }
        E.audio.play('ui_move', { vol: 0.4 });
        if (b.i + 1 >= b.pages.length) return end();
        b.i++; b.t0 = E.realT; b.shown = 0;
      };
      const fn = (type, p) => {
        if (type === 'down') {
          const r = skipRect();
          if (book.skip && p && p.x >= r.x && p.x <= r.x + r.w && p.y >= r.y && p.y <= r.y + r.h) { E.audio.play('ui_back', { vol: 0.5 }); end(); return true; }
          turn(); return true;
        }
        if (type === 'key') { if (p === 'Escape') { end(); return true; } if (p === 'Enter' || p === ' ' || p === 'ArrowRight') { turn(); return true; } return true; }
        return type !== 'move';
      };
      E.input.handlers.unshift(fn);
      const off = () => { E.input.handlers = E.input.handlers.filter(h => h !== fn); };
    });
  };
  L.prologue = G => L.play(G, PROLOGUE, { music: 'awakening' });

  // after the starter is chosen: who you are (their motive is the author's, section 2)
  L.whoYouAre = function (G, id, why) {
    const B = root.Battle, D = B.PARTY[id], name = D.trueName || D.name;
    return L.play(G, [{ plate: 'frontier', title: name, sub: (D.trueName ? D.name + '  ·  ' : '') + 'Your first character', lines: [why, 'The other two are still out there: people you may meet and recruit on your journey.', 'Your first goal: take small contracts at the Gathering, and make a name for yourself.'] }], { skip: false });
  };

  // ---- the goal before a mission's fights: a panel, gone on a tap or after a while ----------
  L.goal = async function (text) {
    if (!text) return;
    let done = false; const t0 = E.realT;
    const fn = (type) => { if ((type === 'down' || type === 'key') && E.realT - t0 > 450) done = true; return type === 'down' || type === 'key'; };
    E.input.handlers.unshift(fn);
    const lay = C().layer((ctx) => {
      const a = Math.min(1, (E.realT - t0) / 350);
      const font = `500 32px ${SERIF}`, lines = wrap(ctx, text, 1040, font), h = 96 + lines.length * 44;
      const x = W / 2 - 580, y = H - 170 - h;
      ctx.globalAlpha = a * 0.86; ctx.fillStyle = '#0a0814'; ctx.fillRect(x, y, 1160, h);
      ctx.globalAlpha = a; ctx.fillStyle = '#ffc04a'; ctx.fillRect(x, y, 6, h);
      ctx.font = `700 24px ${CAPS}`; ctx.fillStyle = '#ffc04a'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('YOUR GOAL', x + 40, y + 40);
      ctx.font = font; ctx.fillStyle = '#f4f0ff'; lines.forEach((l, i) => ctx.fillText(l, x + 40, y + 88 + i * 44));
      ctx.globalAlpha = a * (0.45 + 0.35 * Math.sin(E.realT / 260)); ctx.font = `700 18px ${CAPS}`; ctx.fillStyle = '#d9cfe2'; ctx.textAlign = 'right'; ctx.fillText('TAP', x + 1130, y + 40);
    });
    while (!done && E.realT - t0 < 9000) await new Promise(r => setTimeout(r, 50));
    E.input.handlers = E.input.handlers.filter(h => h !== fn);
    C().drop(lay);
  };

  // ---- the first fight's lessons ------------------------------------------------------------
  // (how the game plays: rules text, not story)
  const TIPS = {
    turn: { title: 'Your turn', lines: ['Fighters act in the order shown at the top right.', 'When the ring opens around your hero, choose what they do.', 'ATTACK costs nothing and fills your hero’s ◆ gauge.'] },
    defend: { title: 'An enemy attacks', lines: ['Watch the ring close on your hero. As it lands:', 'PARRY (tap Parry, or J / Space) blocks the blow and wears down the enemy.', 'DODGE (tap Dodge, or K / Shift) avoids it completely.', 'Each costs stamina. Too early and you are hit.'] },
    defendAuto: { title: 'An enemy attacks', lines: ['Your heroes parry and dodge on their own: "Automatic" defence is on.', 'For full control, choose "Ring cue" under Settings → Defence timing.'] },
    skills: { title: 'Skills', lines: ['SKILLS are stronger arts that cost SP (the blue bar).', 'SP comes back a little every turn.'] },
    techniques: { title: 'Techniques', lines: ['Your ◆ gauge is full.', 'TECHNIQUES spend it on a hero’s most powerful move.'] },
    brk: { title: 'Break', lines: ['The bar under an enemy’s health is its guard.', 'Empty it and the enemy is BROKEN: it loses its turn and takes far more damage.'] },
    win: { title: 'Between fights', lines: ['Missions have several stages. Health and SP carry over, a little restored.', 'Losing costs nothing: try again, or level up first on the map.'] },
  };
  L.TIPS = TIPS;
  let tip = null;
  L.tipOpen = () => !!tip;
  // shows a lesson once per save; resolves when it is dismissed
  L.tip = function (G, key) {
    const seen = G.save.tips = G.save.tips || {};
    if (seen[key] || G.settings.tutorial === false || !TIPS[key]) return Promise.resolve();
    seen[key] = true; G.store && G.store();
    return new Promise(res => {
      const t0 = E.realT;
      tip = { key, t0, d: TIPS[key] };
      const fn = (type, p) => {
        if ((type === 'down' || (type === 'key' && p !== 'Shift')) && E.realT - t0 > 500) { E.audio.play('ui_ok', { vol: 0.5 }); E.input.handlers = E.input.handlers.filter(h => h !== fn); tip = null; res(); }
        return type !== 'move';
      };
      E.input.handlers.unshift(fn);
    });
  };
  L.drawTip = function (ctx) {
    if (!tip) return;
    const a = Math.min(1, (E.realT - tip.t0) / 300), d = tip.d;
    const font = `500 30px ${SERIF}`;
    const rows = []; for (const s of d.lines) rows.push(...wrap(ctx, s, 820, font));
    const w = 920, h = 130 + rows.length * 42, x = W / 2 - w / 2, y = H * 0.42 - h / 2;
    ctx.save();
    ctx.globalAlpha = a * 0.5; ctx.fillStyle = '#000'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    ctx.globalAlpha = a * 0.95; ctx.fillStyle = '#0c0a18'; ctx.fillRect(x, y, w, h);
    ctx.globalAlpha = a; ctx.strokeStyle = '#c9a96a'; ctx.lineWidth = 3; ctx.strokeRect(x + 6, y + 6, w - 12, h - 12);
    ctx.font = `700 22px ${CAPS}`; ctx.fillStyle = '#c9a96a'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('HOW TO PLAY', x + 44, y + 40);
    ctx.font = `700 36px ${SERIF}`; ctx.fillStyle = '#ffe2a8'; ctx.fillText(d.title, x + 44, y + 82);
    ctx.font = font; ctx.fillStyle = '#efe6ee'; rows.forEach((l, i) => ctx.fillText(l, x + 44, y + 128 + i * 42));
    ctx.globalAlpha = a * (0.5 + 0.4 * Math.sin(E.realT / 260)); ctx.font = `700 20px ${CAPS}`; ctx.fillStyle = '#d9cfe2'; ctx.textAlign = 'right'; ctx.fillText('TAP TO CONTINUE', x + w - 40, y + 40);
    ctx.restore();
  };
})(window);
