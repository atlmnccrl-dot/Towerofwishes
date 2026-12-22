/* Scenes for everything the forge drew: a boss's entrance, its second phase, its fall, and the card
 * between a mission's stages. No dialogue: a name, the light, the action (lines are drafted for the
 * author's approval before any are added). A tap skips to the end state. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, B = root.Battle, C = root.Cine, HUD = root.HUD;
  const W = E.W, H = E.H;
  const snd = (n, o) => E.audio.play(n, o);
  const wait = ms => C.skip ? Promise.resolve() : E.wait(ms);
  const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
  const M = () => root.Moves;

  // a name card over the picture: the name, a rule, a small line (the region, or the title it takes)
  function nameCard(name, sub, hex, ms) {
    return C.layer((ctx, t) => {
      const k = Math.min(1, t / 320), out = ms ? Math.max(0, (t - (ms - 380)) / 380) : 0, a = k * (1 - out);
      ctx.save(); ctx.globalAlpha = a * 0.55; ctx.fillStyle = '#05040c'; ctx.fillRect(-E.OX, H * 0.6, W + 2 * E.OX, 190); ctx.restore();
      C.caText(ctx, name.toUpperCase(), 110 - (1 - E.EASE.out(k)) * 80, H * 0.6 + 86, name.length > 16 ? 76 : 96, '#f4f0ff', { align: 'left', spread: 8 * (1 - k) + 2, alpha: a, glow: hex });
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = hex; ctx.fillRect(114, H * 0.6 + 118, 420 * E.EASE.out(k), 3); ctx.restore();
      if (sub) C.caText(ctx, sub.toUpperCase(), 116, H * 0.6 + 156, 26, '#d9cfe2', { align: 'left', font: 'Cinzel', weight: 700, spread: 0, alpha: a });
    }, ms);
  }

  // ---- a boss arrives ------------------------------------------------------------------------
  C.unitBossIntro = async function (G, quick) {
    C.skip = !!quick;
    const st = G.st, a = S.actors[st.boss], D = B.BOSSES[st.boss], F = M().fam(a), lead = S.actors[st.party[0]];
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    const home = a.home();
    a.alpha = 0; a.y = home.y;
    S.scr.letterbox = 1; S.scr.dark = 0.5;
    // behind the party, low; the far side of the field is empty
    Object.assign(S.cam, { cx: lead.x + 60, cy: lead.y - 120, z: 1.55 });
    snd('wind', { vol: 0.4 });
    await T(S.cam, { cx: home.x - 160, cy: home.y - 150, z: 1.2 }, 1500, 'inout');
    // its light first, then the shape in it
    const c = { x: home.x, y: home.y - a.rig.size[1] * 0.45 * a.sc };
    if (!C.skip) {
      snd('riser', { vol: 0.7 }); snd('rumble', { vol: 0.5 });
      S.play(F.sigil, home.x, home.y, { scale: 3, layer: 'back', life: 2200, loop: true, light: { c: F.c, r: 480, i: 1, floor: home.y } });
      S.play(F.motes, c.x, c.y, { scale: 2.4 });
    }
    await wait(700);
    a.sil = '#05040c'; a.glowColor = F.hex; a.glow = 0.8;
    await T(a, { alpha: 1 }, 700, 'out');
    await wait(350);
    if (!C.skip) { S.flash(F.hex, 0.7, 260); S.impactFrame(90, 0); snd('boom'); S.shake(0.9); S.play(F.ring, home.x, home.y, { scale: 2.4, layer: 'back' }); S.play(F.spark, c.x, c.y, { scale: 2.6, light: { c: F.c, r: 520, i: 1 } }); }
    a.sil = null; T(a, { glow: 0 }, 900);
    a.casting = E.t;
    T(S.cam, { cx: home.x - 120, cy: home.y - 170, z: 1.32 }, 1600, 'out');
    const card = nameCard(D.name, G.stageName(), F.hex, 2300);
    if (!C.skip) snd('bell');
    await wait(2300);
    C.drop(card);
    a.casting = 0; a.alpha = 1; a.sil = null; a.glow = 0;
    await T(S.cam, { cx: W / 2, cy: H / 2, z: 1 }, 700, 'inout');
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    E.tween(S.scr, { letterbox: 0, dark: 0 }, 450, 'out');
    C.skip = false;
  };

  // ---- its second phase: the light takes it, the field darkens, the new title ------------------
  C.unitPhaseTwo = async function (G) {
    C.skip = false;
    const st = G.st, a = S.actors[st.boss], D = B.BOSSES[st.boss], F = M().fam(a), c = a.center();
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    E.audio.stopMusic(500);
    S.scr.letterbox = 1;
    T(S.scr, { dark: 0.55 }, 500);
    await T(S.cam, { cx: c.x - 60, cy: c.y - 20, z: 1.4 }, 700, 'inout');
    a.down = 0.5; snd('thud'); S.shake(0.4);
    await wait(700);
    if (!C.skip) { snd('charge'); snd('riser'); }
    const aura = S.play(F.sigil, a.x, a.y, { scale: 3, loop: true, layer: 'back', light: { c: F.c, r: 520, i: 1, floor: a.y } });
    a.glowColor = F.hex; await T(a, { glow: 0.9 }, 800, 'in');
    a.down = 0; a.casting = E.t;
    if (!C.skip) { S.flash(F.hex, 0.9, 320); S.impactFrame(120, 0); snd('boom'); snd('shatter', { vol: 0.6 }); S.shake(1.2);
      S.play(F.big, c.x, c.y, { scale: 2, light: { c: F.c, r: 600, i: 1 } }); S.play(F.ring, a.x, a.y, { scale: 3, layer: 'back' }); C.bigWord('II', F.hex, 900); }
    const card = nameCard(D.title2 || D.name, D.title2 && D.title2 !== D.name ? D.name : 'Second phase', F.hex, 2000);
    T(S.cam, { z: 1.25 }, 1800, 'out');
    await wait(2000);
    C.drop(card); S.kill(aura);
    a.casting = 0; a.down = 0; T(a, { glow: 0.12 }, 600);
    G.phaseAura = S.play(F.motes, c.x, c.y, { scale: 1.6, loop: true, layer: 'back', alpha: 0.7, follow: () => a.center() });
    await T(S.cam, { cx: W / 2, cy: H / 2, z: 1 }, 600, 'inout');
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    E.tween(S.scr, { letterbox: 0, dark: 0.12 }, 450, 'out');
    C.skip = false;
  };

  // ---- it falls ---------------------------------------------------------------------------------
  async function unitBossFalls(G) {
    const st = G.st, a = S.actors[st.boss], F = M().fam(a), c = a.center();
    S.impactFrame(140, 1); S.flash('#ffffff', 1, 500); snd('boom');
    S.scr.letterbox = 1;
    M().cam(c.x - 40, c.y - 20, 1.3, 800);
    if (G.phaseAura) E.tween(G.phaseAura, { alpha: 0 }, 600);
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    if (G.sigilStance) { S.kill(G.sigilStance); G.sigilStance = null; }
    a.down = 0.5; await E.wait(900);
    a.down = 1; snd('thud'); S.shake(0.6); S.play('smoke', a.x, a.y - 10, { scale: 2 });
    await E.wait(700);
    a.glowColor = F.hex; a.glow = 0.6;
    S.play(F.motes, c.x, a.y - 40, { scale: 2.4, light: { c: F.c, r: 360, i: 0.8 } });
    E.tween(S.scr, { dark: 0, letterbox: 0 }, 900);
    await E.tween(a, { alpha: 0, glow: 0 }, 1100, 'in');
    a.hidden = true;
    M().camHome(600);
  }
  const victory0 = C.victory;
  C.victory = async function (G) {
    const st = G.st;
    if (!(st.boss && B.BOSSES[st.boss].unit)) return victory0(G);
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    await unitBossFalls(G);
    snd('bell');
    const name = B.BOSSES[st.boss].name;
    const card = C.layer((ctx, t) => {
      const k = Math.min(1, t / 700);
      ctx.fillStyle = `rgba(5,4,12,${0.5 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      C.caText(ctx, 'VICTORY', W / 2, H * 0.36 - 10, 140, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 700) / 500));
      C.caText(ctx, name.toUpperCase() + '  ·  FALLEN', W / 2, H * 0.36 + 84, 28, '#d8d2e6', { font: 'Cinzel', weight: 700, spread: 0, alpha: k2 });
    });
    await E.wait(1500);
    return card;
  };

  // ---- between a mission's stages ---------------------------------------------------------------
  C.stageClear = async function (G, next, total) {
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    // a boss that was only this stage's end falls first
    if (G.st.boss && B.BOSSES[G.st.boss].unit) await unitBossFalls(G);
    snd('ting'); snd('whoosh', { rate: 0.7, vol: 0.5 });
    const R = B.REST, ms = 1400;
    const card = C.layer((ctx, t) => {
      const k = Math.min(1, t / 300), out = Math.max(0, (t - (ms - 300)) / 300);
      ctx.fillStyle = `rgba(5,4,12,${Math.min(1, 0.6 * k + out)})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      const a = k * (1 - out);
      C.caText(ctx, 'STAGE ' + next + ' CLEARED', W / 2, H * 0.4, 84, '#f4f0ff', { spread: 8 * (1 - k) + 2, alpha: a });
      // one diamond per stage
      for (let i = 0; i < total; i++) {
        ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2 + (i - (total - 1) / 2) * 56, H * 0.4 + 70); ctx.rotate(Math.PI / 4);
        ctx.fillStyle = i < next ? '#ffd27a' : '#1c1730'; ctx.fillRect(-11, -11, 22, 22); ctx.strokeStyle = '#f4e6ff'; ctx.lineWidth = 2; ctx.strokeRect(-11, -11, 22, 22); ctx.restore();
      }
      C.caText(ctx, 'THE PARTY CATCHES ITS BREATH  ·  +' + Math.round(R.hp * 100) + '% HEALTH  ·  +' + Math.round(R.sp * 100) + '% SP', W / 2, H * 0.4 + 140, 34, '#d9cfe2', { font: 'Cinzel', weight: 700, spread: 0, alpha: a });
    }, ms + 400);
    await E.wait(ms);
    E.tween(HUD.show, { top: 0, turn: 0, cards: 0 }, 200);
    setTimeout(() => C.drop(card), 500);
  };

  // the group entrance was staged on Ronan; any party's first hero leads it now
  const groupIntro0 = C.groupIntro;
  C.groupIntro = async function (G) {
    if (S.actors.ronan && !G.st.enemies.some(id => S.actors[id].unit)) return groupIntro0(G);
    C.skip = false;
    const ids = G.st.enemies, as = ids.map(id => S.actors[id]), lead = S.actors[G.st.party[0]];
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    for (const a of as) a.alpha = 0;
    S.scr.letterbox = 1;
    Object.assign(S.cam, { cx: lead.x - 40, cy: lead.y - 110, z: 1.6 });
    snd('wind', { vol: 0.4 });
    await T(S.cam, { cx: 1180, cy: 470, z: 1.15 }, 1100, 'inout');
    for (const a of as) {
      if (C.skip) break;
      const c = a.center(), F = a.unit ? M().fam(a) : M().FAM.white;
      S.play(F.spark, c.x, c.y, { scale: 1.6, light: { c: F.c, r: 220, i: 0.7 } }); S.play('smoke', a.x, a.y - 10, { scale: 1.2 });
      snd('whoosh', { vol: 0.6, vary: 0.2 });
      a.sq = -0.12; T(a, { alpha: 1, sq: 0 }, 380, 'out');
      await wait(320);
    }
    if (!C.skip) await wait(450);
    for (const a of as) Object.assign(a, { alpha: 1, sq: 0 });
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    E.tween(S.scr, { letterbox: 0 }, 450, 'out');
    C.skip = false;
  };
})(window);
