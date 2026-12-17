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
      C.caText(ctx, title.toUpperCase(), W / 2, H * 0.42 + 92, Math.min(88, Math.floor(1900 / Math.max(1, title.length))), '#f4f0ff', { spread: 8 * (1 - k) + 3, alpha: a, glow: '#ffc04a' });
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
  const EXTRA = { frontier_3: ['veteran'], courtyard_2: ['wounded_knight', 'ashen_squire', 'fallen_adventurer', 'banner_shade'], courtyard_3: ['wounded_knight', 'veteran', 'royal_soldier', 'royal_inquisitor'], courtyard_4: ['royal_soldier'] };
  C.beatUnits = id => EXTRA[id] || [];
  const party = G => G.st.party.filter(id => !G.st.actors[id].guest).map(id => S.actors[id]).filter(Boolean);
  const foes = G => G.st.enemies.map(id => S.actors[id]).filter(Boolean);

  // a hero's voice for a moment, from the cues their own performer recorded (the first they have)
  const SAY = { gasp: ['gasp', 'whoa', 'hurt'], no: ['no', 'angry', 'gasp'] };
  function say(id, what) { if (C.skip) return; for (const c of SAY[what] || [what]) if (E.audio.voice(id, c, {}) !== false && E.audio.voices[id + '.' + c]) return; }
  async function walkIn(as, dx, ms) {
    for (const a of as) { a.x -= dx; a.play(a.unit && a.unit.clips.run ? 'run' : 'dash', { loop: true, fps: 11 }); }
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
      // a battlefield that looks minutes old: the fallen where they dropped, smoke still rising;
      // among them a knight in the armour of a lost civilization stirs, and gets up
      const lead = party(G)[0], extra = [];
      const dead = [['ashen_squire', 960, 610], ['fallen_adventurer', 1180, 700], ['banner_shade', 1350, 620], ['ashen_squire', 1460, 735], ['fallen_adventurer', 900, 745]];
      dead.forEach(([u, x, y], i) => { if (!E.units[u]) return; const d = S.addActor('dead' + i, { unit: u, home: [x, y], mir: i % 2 ? -1 : 1, baseSc: 0.86 }); d.down = 1; d.alpha = 0.92; extra.push(d); });
      const k = S.addActor('wounded_knight_npc', { unit: 'wounded_knight', home: [1100, 650], mir: -1, baseSc: 0.92 });
      k.down = 1;
      S.scr.dark = 0.3;
      Object.assign(S.cam, { cx: 1150, cy: 560, z: 1.5 });
      snd('wind', { vol: 0.5 });
      if (!C.skip) for (const [x, y] of [[980, 600], [1250, 690], [1420, 620]]) S.play('smoke', x, y - 30, { scale: 1.6, alpha: 0.6, layer: 'back' });
      const pc = placeCard('The Battlefield', 'The Forgotten Courtyard', '#d9cfe2', 2800);
      walkIn(party(G), 200, 1400);
      await T(S.cam, { cx: 980, cy: 560, z: 1.25 }, 2600, 'inout');
      C.drop(pc);
      // something moves among the dead
      snd('thud', { vol: 0.5 }); S.shake(0.3);
      await wait(500);
      say(lead.id, 'gasp');
      k.glowColor = '#8fe6ff'; k.glow = 0.5;
      await T(S.cam, { cx: k.x, cy: k.y - 140, z: 1.8 }, 900, 'inout');
      k.down = 0; snd('clang', { vol: 0.3, rate: 0.6 });
      await wait(1300);
      const l = spoken(k, 'Wounded knight', 'Did we win?', '#c9a96a', 3200);
      await wait(3200); C.drop(l);
      await T(S.cam, { cx: 900, cy: 480, z: 1.2 }, 900, 'inout');
      await Promise.all([T(k, { alpha: 0 }, 700)].concat(extra.map(d => T(d, { alpha: 0 }, 700))));
      delete S.actors.wounded_knight_npc; extra.forEach(d => delete S.actors[d.id]);
      S.scr.dark = 0;
    },
    async courtyard_3(G) {
      // royal soldiers march in and demand the knight's death; the expedition's leader stands in their way
      const ps = party(G), lead = ps[0], tmp = [];
      const k = S.addActor('wounded_knight_npc', { unit: 'wounded_knight', home: [820, 700], mir: -1, baseSc: 0.9 }); tmp.push(k);
      k.play('kneel', { hold: 60000 });
      const vet = S.addActor('veteran_npc', { unit: 'veteran', home: [lead.x - 160, lead.y - 60], mir: 1, baseSc: 0.92 }); tmp.push(vet);
      const sol = [[1330, 630], [1450, 700], [1330, 760], [1560, 640]].map(([x, y], i) => { const a = S.addActor('rs' + i, { unit: 'royal_soldier', home: [x, y], mir: -1, baseSc: 0.86 }); a.x += 520; tmp.push(a); return a; });
      const inq = S.addActor('rs_inq', { unit: 'royal_inquisitor', home: [1470, 580], mir: -1, baseSc: 0.9 }); inq.x += 520; tmp.push(inq);
      const marchers = sol.concat([inq]);
      Object.assign(S.cam, { cx: 900, cy: 500, z: 1.15 });
      const pc = placeCard('The Order', 'The Forgotten Courtyard', '#ffc04a', 2600);
      // in step: a drum, a tramp, the floor shaking a little more each time
      for (const a of marchers) a.play('run', { loop: true, fps: 6 });
      const march = Promise.all(marchers.map(a => T(a, { x: a.x - 520 }, 2600, 'linear')));
      for (let i = 0; i < 5 && !C.skip; i++) { snd('boom', { vol: 0.35 + i * 0.06, rate: 0.75 }); S.shake(0.15 + i * 0.06); await wait(520); }
      await march; for (const a of marchers) a.stopClip();
      C.drop(pc);
      // the order: the inquisitor points at the knight
      await T(S.cam, { cx: inq.x - 60, cy: inq.y - 160, z: 1.7 }, 700, 'inout');
      inq.play('swing', { fps: 8, hold: 900 }); snd('whoosh', { vol: 0.6 });
      await wait(900);
      // the leader refuses: steps between them and the knight, sword up
      await T(S.cam, { cx: 900, cy: 520, z: 1.3 }, 700, 'inout');
      vet.play('run', { loop: true, fps: 12 }); snd('dash');
      await T(vet, { x: 1000, y: 690 }, 700, 'out'); vet.stopClip(); vet.mir = 1;
      vet.play('block', { hold: 4000 }); snd('clang', { vol: 0.6 }); S.shake(0.3);
      await wait(800);
      // the soldiers turn on the expedition
      inq.play('cast', { fps: 8 });
      for (const a of sol) a.play('swing', { fps: 10 });
      snd('slash'); snd('clang');
      say(lead.id, 'no');
      await T(S.cam, { cx: 760, cy: 470, z: 1.12 }, 900, 'inout');
      await Promise.all(tmp.map(a => T(a, { alpha: 0 }, 500)));
      for (const a of tmp) delete S.actors[a.id];
    },
    async courtyard_4(G) {
      // cornered on the way out; Varric falls out of the sky among the soldiers
      const v = S.actors.varric, ps = party(G), tmp = [];
      if (v) v.alpha = 0;
      const sol = [[1000, 640], [1120, 720], [1240, 650]].map(([x, y], i) => { const a = S.addActor('rs' + i, { unit: 'royal_soldier', home: [x, y], mir: -1, baseSc: 0.86 }); tmp.push(a); return a; });
      const pc = placeCard('Escape', 'The Forgotten Courtyard', '#d9cfe2', 2400);
      Object.assign(S.cam, { cx: 760, cy: 470, z: 1.15 });
      await walkIn(ps, 200, 900);
      for (const a of sol) a.play('run', { loop: true, fps: 10 });
      await Promise.all(sol.map(a => T(a, { x: a.x - 140 }, 900, 'in')));
      for (const a of sol) a.play('swing', { fps: 9, hold: 400 });
      C.drop(pc);
      if (!v) { for (const a of tmp) delete S.actors[a.id]; return; }
      const c = { x: (sol[0].x + sol[2].x) / 2, y: sol[1].y };
      v.x = c.x; v.y = c.y;
      await T(S.cam, { cx: c.x, cy: c.y - 120, z: 1.45 }, 500, 'inout');
      if (!C.skip) { E.slowmo = 0.3; S.flash('#ffc04a', 0.3, 300); snd('boom'); snd('impact_big'); S.shake(1.3); S.punch && S.punch(0.1);
        S.play('pillar_gold', c.x, c.y + 6, { ay: 1, scale: 1.4, light: { c: 'gold', r: 420, i: 1, floor: c.y } }); S.play('shockwave_gold', c.x, c.y, { scale: 2.6, layer: 'back' }); }
      v.alpha = 1;
      // the soldiers thrown back
      sol.forEach((a, i) => { T(a, { ox: (i - 1 || 0.6) * 170, air: 60 }, 380, 'out').then(() => T(a, { air: 0 }, 260, 'in')).then(() => { a.down = 1; }); a.hurt = 1; });
      await wait(450); E.slowmo = 1;
      v.play('swing', { fps: 9 }); snd('whoosh');
      if (!C.skip) E.audio.voice('varric', 'taunt', {});
      const pc2 = placeCard(root.Battle.PARTY.varric.trueName || root.Battle.PARTY.varric.name, 'The Returner', '#ffc04a', 2400);
      await wait(1300);
      await Promise.all(tmp.map(a => T(a, { alpha: 0 }, 600)));
      for (const a of tmp) delete S.actors[a.id];
      v.x = v.home().x; v.y = v.home().y;
      await wait(500); C.drop(pc2);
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
  // ---- Chapters Two to Twelve -------------------------------------------------------------------
  // Silent as Chapter One: the chapter's card (the plan's chapter names), then a place card with the
  // mission's title over the land, the party walking in. The mission titles are PROPOSALS taken from
  // the plan's chapter summaries (docs/HORIZON.md); a few missions stage what the plan says happens
  // there (the waters receding, the future self, the frozen legion, Varric's return).
  const NUM = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve'];
  const TITLES = {
    ruins: ['The Flooded Kingdom', 'Voices Beneath the Water', 'The Bell in the Deep', 'The Secret Routes', 'The Waters Recede', 'The Palace Beneath'],
    archive: ['Quill', 'The Altered Records', 'The Index', 'The Original Documents', 'The Erased Knight', 'The Archivist'],
    emberfall: ['The Foundry City', 'The Uprising', 'Beneath the Foundries', 'The Royal Levy', 'The Siege', 'The Last Forge'],
    marsh: ['The Thin Boundary', 'Those Who Died Before', 'The Other Self', 'The Settlement', 'The Reflection', 'Beyond the Reflection'],
    abbey: ['The Abbey That Never Fell', 'The Order', 'Beneath the Abbey', 'The Frozen Legion', 'The Abbot', 'The Thaw'],
    vesper: ['The Blockade', 'The Fleet Assembles', 'The Breakthrough', 'Ships Beneath the Sea', 'The Journals', 'The Last Voyage'],
    steppe: ['The Armies Return', 'Two Sides', 'The Massacre', 'An Old Sword Returns', 'The Marshal', 'The Starless War'],
    crown: ['The Hidden Kingdom', 'The Captured', 'The Crownless', 'The Executioner', 'The First Returner', 'King Malrec'],
    isles: ['The Erased Isles', 'Earning Trust', 'The Wingless Seraph', 'The Old Knowledge', 'What the Unreturned Is', 'The Ivory Dragon'],
    throne: ['The Capital Burns', 'The Thief', 'The Tithe-Taker', 'The Moth Queen', 'Everyone Converges', 'The Fall of the Moon-Throne'],
    moon: ['Beyond the Final Gateway', 'Lives Without the Sun', 'The First Returner', 'Two Worlds', 'The Returner', 'The Unreturned'],
  };
  const HEX = { ruins: '#8fffe8', archive: '#ffd27a', emberfall: '#ff9a4a', marsh: '#8fe6ff', abbey: '#e6f0ff', vesper: '#ffc04a', steppe: '#ff6b7a', crown: '#d8b46a', isles: '#9ff2e6', throne: '#ff5f97', moon: '#e6d2ff', worldsend: '#e6d2ff' };
  // what a few missions stage after the walk-in
  const MOMENT = {
    async ruins_5(G) {           // a rare celestial event: the water draws back
      if (C.skip) return;
      S.flash('#8fffe8', 0.35, 600); snd('wind', { vol: 0.5, rate: 0.7 });
      for (let i = 0; i < 6; i++) S.play('motes_cyan', 300 + i * 220, 620, { scale: 1.8, light: { c: 'cyan', r: 260, i: 0.6 } });
      await T(S.cam, { cx: 900, cy: 380, z: 1.05 }, 1800, 'inout');
    },
    async marsh_3(G) {           // the starter meets a version of themselves that never existed
      const me = party(G)[0]; if (!me || !me.unit) return;
      const o = S.addActor('other_self_npc', { unit: me.unitName, home: [me.x + 360, me.y], mir: -1, baseSc: me.baseSc || 1 });
      o.alpha = 0; o.glowColor = '#8a70ff'; o.glow = 0.55;
      await T(S.cam, { cx: me.x + 180, cy: me.y - 150, z: 1.55 }, 900, 'inout');
      snd('magic', { rate: 0.6, vol: 0.6 });
      await T(o, { alpha: 0.85 }, 900);
      await wait(1300);
      await T(o, { alpha: 0 }, 700);
      delete S.actors.other_self_npc;
    },
    async abbey_4(G) {           // the imprisoned army beneath the abbey, frozen and awake
      if (C.skip) return;
      S.flash('#e6f0ff', 0.4, 700); snd('crack', { vol: 0.6, rate: 0.7 });
      for (let i = 0; i < 8; i++) S.play('motes_cyan', 200 + i * 180, 560 + (i % 2) * 40, { scale: 1.4 });
      await T(S.cam, { cx: 1050, cy: 450, z: 1.3 }, 1500, 'inout');
    },
    async steppe_4(G) {          // Varric returns
      const lead = party(G)[0]; if (!lead || !E.units.varric) return;
      const v = S.addActor('varric_npc', { unit: 'varric', home: [lead.x + 260, lead.y + 30], mir: 1, baseSc: 0.95 });
      v.alpha = 0;
      await T(S.cam, { cx: v.x, cy: v.y - 160, z: 1.5 }, 900, 'inout');
      if (!C.skip) { S.flash('#ffc04a', 0.5, 300); snd('boom', { vol: 0.6 }); S.play('pillar_gold', v.x, v.y + 6, { ay: 1, scale: 1.2, light: { c: 'gold', r: 360, i: 1, floor: v.y } }); }
      await T(v, { alpha: 1 }, 600);
      v.play('swing', { fps: 9 }); snd('whoosh');
      const pc = placeCard(root.Battle.PARTY.varric.name, 'The Returner', '#ffc04a', 2400);
      await wait(2400); C.drop(pc);
      await T(v, { alpha: 0 }, 600);
      delete S.actors.varric_npc;
    },
  };
  EXTRA.steppe_4 = ['varric'];
  for (const rid in TITLES) {
    const R = root.World && root.World.REGION[rid]; if (!R) continue;
    const titles = TITLES[rid], hex = HEX[rid] || '#d9cfe2';
    R.missions.forEach((mid, i) => {
      if (BEATS[mid]) return;
      BEATS[mid] = async function (G) {
        const first = i === 0 && R.chapter;
        if (first) {
          const card = chapterCard('Chapter ' + NUM[R.chapter], root.World.CHAPTERS[R.chapter], 3000);
          await wait(2600);
          Object.assign(S.cam, { cx: 1100, cy: 330, z: 1.3 });
          await wait(400); C.drop(card);
        } else Object.assign(S.cam, { cx: 980, cy: 400, z: 1.25 });
        snd('bell', { vol: 0.35 });
        const pc = placeCard(titles[i] || R.name, R.name, hex, first ? 3200 : 2600);
        const pan = T(S.cam, { cx: 700, cy: 470, z: 1.12 }, first ? 2800 : 2000, 'inout');
        await walkIn(party(G), 220, 1100);
        await pan; C.drop(pc);
        if (MOMENT[mid]) await MOMENT[mid](G);
      };
    });
  }

  C.hasBeat = id => !!BEATS[id] || !!(root.Lore && root.Lore.GOAL[id]);
  // plays mission id's beat (quick: straight to its end state)
  C.storyBeat = async function (G, id, quick) {
    const f = BEATS[id], goal = root.Lore && root.Lore.GOAL[id]; if (!f && !goal) return;
    C.skip = !!quick;
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    hideFoes(G);
    S.scr.letterbox = 1;
    // a tap hurries the beat to its end
    const off = E.input.on(type => { if (type === 'down' || type === 'key') { C.skip = true; return true; } });
    try { if (f) await f(G); } finally { off(); }
    // what the story asks now (the author's words): stays until a tap
    if (goal && !quick) { C.skip = false; await root.Lore.goal(goal); }
    for (const id2 of Object.keys(S.actors)) if (/^(veteran_npc|wounded_knight_npc|other_self_npc|varric_npc|dead\d|rs\d|rs_inq)$/.test(id2)) delete S.actors[id2];
    E.slowmo = 1;
    for (const a of party(G)) { a.stopClip(); const h = a.home(); a.x = h.x; a.y = h.y; a.alpha = 1; }
    if (S.actors.varric) S.actors.varric.alpha = 1;
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    C.skip = false;
  };
})(window);
