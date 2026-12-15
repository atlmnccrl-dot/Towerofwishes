/* Chapter One's story beats: a short silent scene before the first stage of each mission.
 * The Last Horizon (the author's plan, 2026-12-14): characters speak only lines the author wrote
 * (in this chapter, the wounded knight's "Did we win?"); everything else is shown, with title cards
 * for places. The card titles are the chapter flow the author approved on 2026-12-14.
 * Each beat plays once (a replay goes straight to the fight); a tap hurries it to its end. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, C = root.Cine, HUD = root.HUD;
  const W = E.W, H = E.H;
  const snd = (n, o) => E.audio.play(n, o);
  const wait = ms => C.skip ? Promise.resolve() : E.wait(ms);
  const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
  const SERIF = "'Cormorant Garamond', Georgia, serif";

  // a place card: the name large, a rule, a small line under it
  function placeCard(name, sub, hex, ms) {
    return C.layer((ctx, t) => {
      const k = Math.min(1, t / 420), out = Math.max(0, (t - (ms - 420)) / 420), a = k * (1 - out);
      ctx.save(); ctx.globalAlpha = a * 0.6; ctx.fillStyle = '#05040c'; ctx.fillRect(-E.OX, H * 0.62, W + 2 * E.OX, 170); ctx.restore();
      C.caText(ctx, name.toUpperCase(), 110 - (1 - E.EASE.out(k)) * 60, H * 0.62 + 82, name.length > 18 ? 64 : 84, '#f4f0ff', { align: 'left', spread: 6 * (1 - k) + 2, alpha: a, glow: hex });
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = hex; ctx.fillRect(114, H * 0.62 + 110, 380 * E.EASE.out(k), 3); ctx.restore();
      if (sub) C.caText(ctx, sub.toUpperCase(), 116, H * 0.62 + 146, 26, '#d9cfe2', { align: 'left', font: 'Cinzel', weight: 700, spread: 0, alpha: a });
    }, ms);
  }
  // the chapter's opening card, on black
  function chapterCard(n, title, ms) {
    return C.layer((ctx, t) => {
      const k = Math.min(1, t / 700), out = Math.max(0, (t - (ms - 600)) / 600), a = k * (1 - out);
      ctx.fillStyle = `rgba(5,4,10,${1 - out})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      C.caText(ctx, n.toUpperCase(), W / 2, H * 0.42, 34, '#c9a96a', { font: 'Cinzel', weight: 700, spread: 0, alpha: a });
      C.caText(ctx, title.toUpperCase(), W / 2, H * 0.42 + 92, 88, '#f4f0ff', { spread: 8 * (1 - k) + 3, alpha: a, glow: '#ffc04a' });
    }, ms);
  }
  // a spoken line beside the speaker's head: a thin bar in their colour, their name above it
  function spoken(a, who, line, hex, ms) {
    return C.layer((ctx, t) => {
      const k = Math.min(1, t / 500), out = Math.max(0, (t - (ms - 500)) / 500), al = k * (1 - out);
      const S2 = S.toScreen ? S.toScreen(a.x, a.y - a.rig.size[1] * a.sc * 0.95) : { x: a.x, y: a.y - 200 };
      const x = Math.min(W - 520, S2.x + 120), y = Math.max(120, S2.y - 10);
      ctx.save(); ctx.globalAlpha = al;
      ctx.fillStyle = hex; ctx.fillRect(x - 16, y - 52, 4, 96);
      ctx.font = `700 26px Cinzel, ${SERIF}`; ctx.textAlign = 'left'; ctx.fillStyle = hex; ctx.fillText(who.toUpperCase(), x, y - 26);
      ctx.font = `italic 600 72px ${SERIF}`; ctx.fillStyle = '#f4f0ff'; ctx.shadowColor = '#000'; ctx.shadowBlur = 12; ctx.fillText(line, x, y + 22);
      ctx.restore();
    }, ms);
  }

  // who appears in a beat besides the party (their sheets are loaded with the fight)
  const EXTRA = { frontier_3: ['veteran'], courtyard_2: ['wounded_knight'] };
  C.beatUnits = id => EXTRA[id] || [];
  const party = G => G.st.party.filter(id => !G.st.actors[id].guest).map(id => S.actors[id]).filter(Boolean);
  const foes = G => G.st.enemies.map(id => S.actors[id]).filter(Boolean);

  async function walkIn(as, dx, ms) {
    for (const a of as) { a.x -= dx; a.play('dash', { loop: true, fps: 10 }); }
    await Promise.all(as.map((a, i) => T(a, { x: a.x + dx }, ms + i * 120, 'out')));
    for (const a of as) a.stopClip();
  }
  async function hideFoes(G) { for (const a of foes(G)) a.alpha = 0; }

  const BEATS = {
    async frontier_1(G) {
      const card = chapterCard('Chapter One', 'The Forgotten Courtyard', 3000);
      await wait(2600);
      Object.assign(S.cam, { cx: 1000, cy: 330, z: 1.25 });
      await wait(400); C.drop(card);
      snd('bell', { vol: 0.5 });
      const pc = placeCard('The Frontier', 'The Adventurer’s Gathering', '#ffc04a', 3200);
      await T(S.cam, { cx: 640, cy: 470, z: 1.15 }, 3000, 'inout');
      C.drop(pc);
      await walkIn(party(G), 260, 1100);
    },
    async frontier_2(G) {
      const pc = placeCard('The Frontier', 'Small contracts', '#ffc04a', 2600);
      Object.assign(S.cam, { cx: 700, cy: 480, z: 1.2 });
      await walkIn(party(G), 200, 1000);
      await wait(1400); C.drop(pc);
    },
    async frontier_3(G) {
      const ps = party(G), lead = ps[0];
      const v = S.addActor('veteran_npc', { unit: 'veteran', home: [lead.x - 230 > 40 ? lead.x - 230 : 60, lead.y - 40], mir: 1, baseSc: 0.92 });
      v.alpha = 0;
      Object.assign(S.cam, { cx: lead.x - 80, cy: lead.y - 150, z: 1.45 });
      const pc = placeCard('The Expedition Forms', 'The Frontier', '#ffc04a', 3000);
      T(v, { alpha: 1 }, 500);
      await walkIn([v], 220, 1300);
      v.play('swing', { fps: 9 }); snd('whoosh', { vol: 0.5 });
      await wait(900);
      await T(S.cam, { cx: 700, cy: 470, z: 1.1 }, 1200, 'inout');
      C.drop(pc);
      await T(v, { alpha: 0 }, 600);
      delete S.actors.veteran_npc;
    },
    async courtyard_1(G) {
      Object.assign(S.cam, { cx: 1100, cy: 330, z: 1.3 });
      const pc = placeCard('The Forgotten Courtyard', 'Into the fortress', '#d9cfe2', 3000);
      await T(S.cam, { cx: 700, cy: 470, z: 1.12 }, 2800, 'inout');
      C.drop(pc);
      await walkIn(party(G), 220, 1000);
    },
    async courtyard_2(G) {
      // the battlefield looks minutes old; a knight in the armour of a lost civilization kneels in it
      const k = S.addActor('wounded_knight_npc', { unit: 'wounded_knight', home: [1080, 650], mir: -1, baseSc: 0.92 });
      k.alpha = 0;
      const pc = placeCard('The Battlefield', 'The Forgotten Courtyard', '#d9cfe2', 2600);
      Object.assign(S.cam, { cx: 760, cy: 460, z: 1.15 });
      await walkIn(party(G), 200, 1000);
      await wait(600); C.drop(pc);
      T(k, { alpha: 1 }, 900);
      await T(S.cam, { cx: 1000, cy: 520, z: 1.7 }, 1600, 'inout');
      snd('wind', { vol: 0.4 });
      await wait(500);
      const l = spoken(k, 'Wounded knight', 'Did we win?', '#c9a96a', 3200);
      await wait(3200); C.drop(l);
      await T(S.cam, { cx: 900, cy: 480, z: 1.2 }, 900, 'inout');
      await T(k, { alpha: 0 }, 700);
      delete S.actors.wounded_knight_npc;
    },
    async courtyard_3(G) {
      const pc = placeCard('The Order', 'The Forgotten Courtyard', '#ffc04a', 2600);
      Object.assign(S.cam, { cx: 1100, cy: 450, z: 1.35 });
      await T(S.cam, { cx: 760, cy: 470, z: 1.12 }, 2200, 'inout');
      C.drop(pc);
    },
    async courtyard_4(G) {
      const v = S.actors.varric, ps = party(G);
      if (v) v.alpha = 0;
      const pc = placeCard('Escape', 'The Forgotten Courtyard', '#d9cfe2', 2400);
      Object.assign(S.cam, { cx: 700, cy: 470, z: 1.15 });
      await walkIn(ps, 200, 900);
      await wait(900); C.drop(pc);
      if (!v) return;
      const c = v.center();
      await T(S.cam, { cx: c.x, cy: c.y - 40, z: 1.6 }, 1000, 'inout');
      if (!C.skip) { S.flash('#ffc04a', 0.6, 300); snd('boom', { vol: 0.6 }); S.play('pillar_gold', v.x, v.y + 6, { ay: 1, scale: 1.2, light: { c: 'gold', r: 360, i: 1, floor: v.y } }); }
      await T(v, { alpha: 1 }, 600);
      v.play('swing', { fps: 9 }); snd('whoosh');
      const pc2 = placeCard(root.Battle.PARTY.varric.name, 'The Returner', '#ffc04a', 2400);
      await wait(2400); C.drop(pc2);
    },
    async courtyard_5(G) {
      const pc = placeCard('The Way Out', 'The Forgotten Courtyard', '#d9cfe2', 2400);
      Object.assign(S.cam, { cx: 700, cy: 470, z: 1.15 });
      await walkIn(party(G), 220, 1000);
      await wait(1200); C.drop(pc);
    },
    async courtyard_6(G) {
      const pc = placeCard('The Heart of the Fortress', 'The Forgotten Courtyard', '#ff5f97', 2600);
      Object.assign(S.cam, { cx: 700, cy: 470, z: 1.15 });
      await walkIn(party(G), 200, 1000);
      await wait(1400); C.drop(pc);
    },
  };
  C.hasBeat = id => !!BEATS[id];
  // plays mission id's beat (quick: straight to its end state)
  C.storyBeat = async function (G, id, quick) {
    const f = BEATS[id]; if (!f) return;
    C.skip = !!quick;
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    hideFoes(G);
    S.scr.letterbox = 1;
    // a tap hurries the beat to its end
    const off = E.input.on(type => { if (type === 'down' || type === 'key') { C.skip = true; return true; } });
    try { await f(G); } finally { off(); }
    for (const id2 of ['veteran_npc', 'wounded_knight_npc']) delete S.actors[id2];
    for (const a of party(G)) { a.stopClip(); const h = a.home(); a.x = h.x; a.y = h.y; a.alpha = 1; }
    if (S.actors.varric) S.actors.varric.alpha = 1;
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    C.skip = false;
  };
})(window);
