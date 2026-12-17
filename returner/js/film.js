/* Animated cutscenes, told in pictures: armies, light, the camera and the voices; only a few words on
 * screen, each the author's own (The Last Horizon, docs/source/last_horizon.md).
 *   Film.prologue  the world before the game: the old war, the betrayal, the seals breaking, the Gathering
 *   Film.hero      a new journey's first character makes an entrance
 * Voices: each character keeps the one performer cast in tools/pack_audio.py; the seven rulers are the
 * mage pack, the Unreturned's roar the orc pack taken far down, the armies a crowd layered from it.
 * A tap shows "tap again to skip"; a second tap skips to the end. Staging is a PROPOSAL. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, C = root.Cine, HUD = root.HUD;
  const W = E.W, H = E.H;
  const F = root.Film = {};
  let skip = false, askT = -1e9;
  const wait = ms => skip ? Promise.resolve() : E.wait(ms);
  const T = (o, p, ms, e) => skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
  const snd = (n, o) => { if (!skip) E.audio.play(n, o); };
  const vo = (w, c) => { if (!skip) E.audio.voice(w, c, {}); };
  const fx = (n, x, y, o) => skip ? null : S.play(n, x, y, o);

  // ---- a set: an empty stage on a painted land ---------------------------------------------------
  function set(stage, dark) {
    S.actors = {}; S.fx = []; S.props = []; S.rubble = []; S.pops = []; if (S.rings) S.rings.length = 0;
    S.stage = stage; S.mirror = false; S.persistentLights = [];
    Object.assign(S.scr, { gold: 0, moon: 0, grade: 0, mono: 0, dark: dark || 0, letterbox: 1, flash: 0 });
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1, punch: 0 });
  }
  function put(id, unit, x, y, mir, sc, o) {
    if (!E.units[unit]) return null;
    const a = S.addActor(id, { unit, home: [x, y], mir, baseSc: sc || 0.88 });
    a.homePos = [x, y]; a.phase = Math.random() * 6;
    return Object.assign(a, o || {});
  }
  const all = pre => Object.keys(S.actors).filter(k => k.startsWith(pre)).map(k => S.actors[k]);

  // ---- words: few, large, the author's ------------------------------------------------------------
  function card(text, o) {
    o = o || {};
    return C.layer((ctx, t) => {
      const ms = o.ms || 2600, k = Math.min(1, t / 500), out = Math.max(0, (t - (ms - 500)) / 500), a = k * (1 - out);
      if (o.black) { ctx.fillStyle = `rgba(3,2,8,${o.black})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); }
      C.caText(ctx, text, W / 2, o.y || H * 0.5, o.size || 64, o.color || '#f4f0ff', { spread: 6 * (1 - k) + 1.5, alpha: a, glow: o.glow || 'rgba(255,190,90,0.5)' });
      if (o.sub) C.caText(ctx, o.sub, W / 2, (o.y || H * 0.5) + (o.size || 64) * 0.9, 26, '#d9cfe2', { font: 'Cinzel', weight: 700, spread: 0, alpha: a * Math.min(1, Math.max(0, (t - 400) / 500)) });
    }, o.ms || 2600);
  }
  async function words(text, o) { const c = card(text, o); await wait((o && o.ms) || 2600); C.drop(c); }

  // the skip control: one tap asks, a second skips
  function skipLayer() {
    return C.layer(ctx => {
      const since = E.realT - askT; if (since > 2200) return;
      ctx.globalAlpha = Math.min(1, (2200 - since) / 300); ctx.font = '700 24px Cinzel, Georgia, serif'; ctx.textAlign = 'right'; ctx.fillStyle = '#efe6ee';
      ctx.fillText('TAP AGAIN TO SKIP  ▸', W - 50, 60); ctx.globalAlpha = 1;
    });
  }
  async function run(G, body, music) {
    const prev = G.screen;
    G.screen = 'film'; skip = false; askT = -1e9;
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0; HUD.setContext && HUD.setContext(null);
    const fn = (type, p) => {
      if (type === 'down' || (type === 'key' && p !== 'Shift')) { if (E.realT - askT < 2200 || p === 'Escape') { skip = true; C.skip = true; } else askT = E.realT; return true; }
      return type !== 'move';
    };
    E.input.handlers.unshift(fn);
    const sk = skipLayer();
    if (music) E.audio.playMusic(music);
    try { await body(); } finally {
      E.input.handlers = E.input.handlers.filter(h => h !== fn);
      C.drop(sk); C.layers = []; C.skip = false; skip = false; E.slowmo = 1;
      G.screen = prev === 'film' ? 'title' : prev;
      if (G.setupTitleScene) G.setupTitleScene();
    }
  }

  // ======================================================================================
  // The prologue
  // ======================================================================================
  const ARMY = ['hollow_knight', 'crownless_knight', 'exiled_guardian', 'banner_ghoul', 'erased_knight', 'hollow_knight', 'crownless_knight', 'exiled_guardian', 'banner_ghoul'];
  const RULERS = ['king_malrec', 'roderic', 'severin', 'echo_king', 'aldren', 'hespera', 'maren'];
  F.UNITS = ARMY.concat(RULERS, ['unreturned', 'pale_echo', 'wounded_knight', 'ronan', 'lys', 'baird']);

  function army() {
    // three ranks, the far one smaller: a line of soldiers, not a heap
    ARMY.forEach((u, i) => { const r = i % 3, c = Math.floor(i / 3); put('army' + i, u, 110 + c * 175 + r * 55, [620, 690, 760][r], 1, [0.52, 0.58, 0.64][r]); });
  }
  function horde() {
    const un = put('foe_un', 'unreturned', 1470, 690, -1, 0.78);
    for (let i = 0; i < 4; i++) put('foe_e' + i, 'pale_echo', 1130 + (i % 2) * 140, i < 2 ? 640 : 740, -1, 0.6);
    return un;
  }

  F.prologue = G => run(G, async () => {
    await E.loadUnits(F.UNITS.filter(n => E.unitIndex.includes(n)));

    // ---- a thousand years ago ------------------------------------------------------------------
    set('steppe', 1);
    army(); const un = horde();
    for (const a of all('foe_')) { a.alpha = 0; }
    snd('rumble', { vol: 0.6 });
    await words('A THOUSAND YEARS AGO', { black: 1, ms: 2800, size: 58 });
    // the drums, and the line of seven civilizations' soldiers
    Object.assign(S.cam, { cx: 380, cy: 540, z: 1.4 });
    T(S.scr, { dark: 0.35 }, 1200);
    for (let i = 0; i < 3; i++) { snd('boom', { vol: 0.55, rate: 0.7 }); S.shake(0.25); await wait(520); }
    const c1 = card('SEVEN GREAT CIVILIZATIONS', { y: H * 0.24, size: 46, ms: 2600 });
    await T(S.cam, { cx: 560, cy: 520, z: 1.12 }, 2400, 'inout');
    C.drop(c1);
    // the enemy: its light first, then the shape in it
    await T(S.cam, { cx: 1200, cy: 480, z: 1.15 }, 1200, 'inout');
    snd('riser', { vol: 0.7 });
    fx('gravity_well', un.x, un.y - 120, { scale: 3, layer: 'back', life: 2600, light: { c: 'violet', r: 600, i: 1, floor: un.y } });
    for (const a of all('foe_')) { a.sil = '#05040c'; a.glowColor = '#b49cff'; a.glow = 0.8; T(a, { alpha: 1 }, 900); }
    await wait(900);
    vo('beast', 'roar'); snd('boom'); S.shake(1.1); S.flash('#b49cff', 0.3, 300);
    for (const a of all('foe_')) { a.sil = null; T(a, { glow: 0.15 }, 900); }
    un.casting = E.t;
    await words('THE UNRETURNED', { y: H * 0.78, size: 84, ms: 2400, glow: 'rgba(180,156,255,0.7)' });
    un.casting = 0;

    // the charge
    Object.assign(S.cam, { cx: W / 2, cy: 490, z: 1.0 });
    snd('crowd_roar', { vol: 0.8 });
    const runners = all('army').concat(all('foe_e'));
    for (const a of runners) a.play('run', { loop: true, fps: 12 });
    await Promise.all(all('army').map((a, i) => T(a, { x: a.x + 250 }, 1100 + i * 40, 'in'))
      .concat(all('foe_e').map(a => T(a, { x: a.x - 170 }, 1000, 'in'))));
    for (const a of runners) a.stopClip();
    // the clash, slowed
    // (no screen flash: sparks and the slowed moment carry the clash)
    if (!skip) { E.slowmo = 0.3; S.shake(1.2); snd('clang'); snd('impact_big'); S.punch && S.punch(0.08); }
    for (const [i, a] of runners.entries()) { a.play('swing', { fps: 10 }); if (i % 2) fx('slash_silver', a.x + 60 * a.mir, a.y - 90, { scale: 1.3 }); }
    for (let i = 0; i < 5; i++) fx(i % 2 ? 'spark_gold' : 'spark_white', 900 + i * 45, 620 + (i % 3) * 50, { scale: 1.2, light: { c: 'gold', r: 240, i: 0.8 } });
    await wait(350);
    E.slowmo = 1;
    T(S.cam, { cx: 900, cy: 520, z: 1.2 }, 1800, 'out');
    const c2 = card('SEVENTEEN YEARS OF WAR', { y: H * 0.22, size: 50, ms: 3000 });
    for (let k = 0; k < 4; k++) {
      const a = runners[(k * 3) % runners.length]; a.play('swing', { fps: 11 }); snd(k % 2 ? 'slash' : 'clang', { vary: 0.2 });
      fx(k % 2 ? 'cross_slash' : 'slash_crimson', a.x + 70 * a.mir, a.y - 100, { scale: 1.2 }); S.shake(0.4);
      if (k === 2) { snd('crowd_fall', { vol: 0.6 }); for (const f of all('army').slice(5, 8)) f.down = 1; }
      await wait(650);
    }
    un.play('cast', { fps: 8 }); vo('beast', 'roar');
    fx('lightning_violet', 900, 700, { ay: 1, scale: 1.4, light: { c: 'violet', r: 520, i: 1 } }); snd('boom'); S.shake(0.9);
    await wait(700); C.drop(c2);

    // ---- humanity won. Or so the history books say -------------------------------------------------
    set('throne', 0.2);
    RULERS.forEach((u, i) => put('ruler' + i, u, 236 + i * 200, 700, i < 3 ? 1 : -1, 0.56, { sil: '#05040c', glowColor: '#ffd27a', glow: 0.35 }));
    Object.assign(S.cam, { cx: W / 2, cy: 540, z: 1.12 });
    snd('bell', { vol: 0.6 });
    T(S.cam, { z: 1.0, cy: 480 }, 5200, 'inout');
    await words('HUMANITY EVENTUALLY WON.', { y: H * 0.2, size: 56, ms: 2600 });
    vo('rulers', 'laugh');
    await words('OR SO THE HISTORY BOOKS SAY.', { y: H * 0.2, size: 44, ms: 2600, color: '#ffe2a8' });

    // ---- the betrayal: the seven seal their own armies beyond the world, with the enemy ---------
    set('steppe', 0.45);
    army(); horde();
    all('army').forEach((a, i) => { a.x += 250; if (i % 3 === 0) a.play('swing', { fps: 6, loop: true }); });
    all('foe_e').forEach(a => { a.x -= 170; });
    const kn = put('knight', 'wounded_knight', 560, 780, 1, 0.74);
    Object.assign(S.cam, { cx: W / 2, cy: 500, z: 1.0 });
    await wait(500);
    // the rulers' light, from above
    vo('rulers', 'cast'); snd('riser', { vol: 0.9 }); snd('charge');
    const seals = [];
    for (let i = 0; i < 6; i++) { const s2 = fx('sigil_gold', 200 + i * 260, 700, { scale: 2.6, layer: 'back', loop: true, light: { c: 'gold', r: 380, i: 1, floor: 700 } }); if (s2) seals.push(s2); await wait(160); }
    const c3 = card('THE SEVEN RULERS ABANDONED THEIR OWN ARMIES', { y: H * 0.18, size: 40, ms: 4200, sub: 'SEALED BEYOND THE KNOWN WORLD, ALONGSIDE THE ENEMY' });
    await wait(900);
    for (let i = 0; i < 6; i++) { fx('pillar_gold', 200 + i * 260, 712, { ay: 1, scale: 1.5, light: { c: 'gold', r: 520, i: 1 } }); }
    snd('boom'); snd('shatter', { vol: 0.6 }); S.flash('#ffd27a', 0.35, 600); S.shake(1.4);
    snd('crowd_fall', { vol: 0.7 }); vo('beast', 'roar');
    // everyone in the field is taken: dark shapes, then nothing; one knight reaches for the light
    for (const a of all('army').concat(all('foe_'))) { a.sil = '#0b0814'; a.glowColor = '#ffd27a'; a.glow = 0.5; T(a, { alpha: 0 }, 1600, 'in'); }
    T(S.cam, { cx: kn.x + 60, cy: kn.y - 140, z: 1.6 }, 1500, 'inout');
    kn.play('cast', { fps: 6, hold: 4000 });
    await wait(1600);
    kn.sil = '#0b0814'; kn.glowColor = '#ffd27a'; kn.glow = 0.7;
    await T(kn, { alpha: 0 }, 1400, 'in');
    seals.forEach(s2 => S.kill(s2));
    await wait(1200 - 0); C.drop(c3);

    // ---- their descendants still rule today ---------------------------------------------------------
    set('throne', 0);
    RULERS.forEach((u, i) => put('ruler' + i, u, 236 + i * 200, 700, i < 3 ? 1 : -1, 0.56, { glowColor: '#ffd27a', glow: 0.2 }));
    Object.assign(S.cam, { cx: W / 2, cy: 500, z: 1.0 });
    snd('bell'); vo('rulers', 'laugh');
    for (let i = 0; i < 7; i++) fx('motes_gold', 236 + i * 200, 580, { scale: 1.4, light: { c: 'gold', r: 240, i: 0.7 } });
    T(S.cam, { z: 1.1 }, 3000, 'inout');
    await words('THEIR DESCENDANTS STILL RULE TODAY.', { y: H * 0.2, size: 48, ms: 3000 });

    // ---- a thousand years later: the seals break ---------------------------------------------------
    set('worldsend', 0.5);
    const rk = put('knight', 'wounded_knight', W / 2, 720, 1, 0.8);
    rk.down = 1; rk.alpha = 0;
    await words('A THOUSAND YEARS LATER', { black: 1, ms: 2400, size: 58 });
    Object.assign(S.cam, { cx: W / 2, cy: 560, z: 1.6 });
    const seal = fx('sigil_gold', W / 2, 712, { scale: 3, layer: 'back', loop: true, light: { c: 'gold', r: 420, i: 0.9, floor: 712 } });
    for (let i = 0; i < 3; i++) { snd('crack', { vol: 0.5 + i * 0.2 }); S.shake(0.3 + i * 0.35); fx('cracks_gold', W / 2 + (i - 1) * 70, 705, { scale: 1.2 + i * 0.3 }); await wait(650); }
    snd('shatter'); snd('boom'); S.flash('#ffd27a', 0.3, 400); S.shake(1.2); if (seal) S.kill(seal);
    fx('explosion_gold', W / 2, 690, { scale: 1.8, light: { c: 'gold', r: 520, i: 1 } });
    rk.alpha = 1;
    const c4 = card('SOMETHING IS BREAKING THE ANCIENT SEALS', { y: H * 0.18, size: 42, ms: 4200, sub: 'FORGOTTEN WARRIORS ARE RETURNING' });
    await wait(700);
    rk.glowColor = '#8fe6ff'; rk.glow = 0.6;
    rk.down = 0; snd('thud', { vol: 0.4 });
    await T(S.cam, { cy: 520, z: 1.9 }, 2200, 'inout');
    await wait(1200); C.drop(c4);

    // ---- the Gathering: where your story begins ----------------------------------------------------
    set('frontier', 0);
    const heroes = [['ronan', 760], ['lys', 600], ['baird', 920]].map(([u, x], i) => put('h_' + u, u, x, 690 + (i === 1 ? -30 : i === 2 ? 25 : 0), 1, 0.9));
    Object.assign(S.cam, { cx: W / 2, cy: 300, z: 1.2 });
    snd('bell', { vol: 0.5 });
    const fw = async () => { for (let i = 0; i < 9; i++) { if (skip) return; const x = 300 + Math.random() * 1100, y = 120 + Math.random() * 200; fx(['spark_gold', 'spark_crimson', 'spark_cyan'][i % 3], x, y, { scale: 2 + Math.random(), light: { c: ['gold', 'crimson', 'cyan'][i % 3], r: 300, i: 0.8 } }); snd('ting', { vol: 0.3, vary: 0.4 }); await wait(420); } };
    fw();
    const c5 = card('THE ADVENTURER’S GATHERING', { y: H * 0.2, size: 52, ms: 3600, sub: 'A SMALL FRONTIER TOWN' });
    await T(S.cam, { cx: 760, cy: 520, z: 1.35 }, 3400, 'inout');
    C.drop(c5);
    heroes.forEach((a, i) => setTimeout(() => { if (!skip) a.play('win', { fps: 7, hold: 3000 }); }, i * 200));
    vo('ronan', 'hey'); setTimeout(() => vo('baird', 'cheer'), 500);
    await words('CHOOSE YOUR FIRST CHARACTER', { y: H * 0.2, size: 46, ms: 2600 });
  }, 'warfare');

  // ======================================================================================
  // A first character makes an entrance (after the choice)
  // ======================================================================================
  F.hero = (G, id, why) => run(G, async () => {
    await E.loadUnits([id]);
    set('frontier', 0.15);
    const a = put('hero', id, 300, 700, 1, 1);
    Object.assign(S.cam, { cx: 760, cy: 520, z: 1.3 });
    a.play('run', { loop: true, fps: 12 });
    snd('dash');
    await T(a, { x: 760 }, 900, 'out'); a.stopClip();
    a.play('swing', { fps: 11 }); vo(id, 'attack'); snd('slash_heavy');
    fx('cross_slash', a.x + 90, a.y - 110, { scale: 1.6 }); S.shake(0.6);
    T(S.cam, { cx: a.x + 160, cy: a.y - 160, z: 1.7 }, 700, 'out');
    const D = root.Battle.PARTY[id];
    const nm = C.layer((ctx, t) => {
      const k = Math.min(1, t / 400);
      C.caText(ctx, (D.trueName || D.name).toUpperCase(), 1040, H * 0.42, 120, '#f4f0ff', { align: 'left', spread: 10 * (1 - k) + 2, alpha: k, glow: 'rgba(255,190,90,0.6)' });
      if (D.trueName) C.caText(ctx, D.name.toUpperCase(), 1046, H * 0.42 + 76, 28, '#c9a96a', { font: 'Cinzel', weight: 700, spread: 0, align: 'left', alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 700) / 500));
      ctx.globalAlpha = k2; ctx.font = 'italic 500 34px "Playfair Display", Georgia, serif'; ctx.textAlign = 'left'; ctx.fillStyle = '#efe6ee';
      ctx.shadowColor = '#000'; ctx.shadowBlur = 10; wrapText(ctx, why, 1046, H * 0.42 + 140, 560, 44);
    });
    a.play('win', { fps: 7, hold: 4000 });
    await wait(3600); C.drop(nm);
  }, null);
  function wrapText(ctx, s, x, y, w, lh) {
    let cur = '';
    for (const word of String(s || '').split(/\s+/)) { const t = cur ? cur + ' ' + word : word; if (cur && ctx.measureText(t).width > w) { ctx.fillText(cur, x, y); y += lh; cur = word; } else cur = t; }
    if (cur) ctx.fillText(cur, x, y);
  }
})(window);
