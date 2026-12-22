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
  F.prologue = G => run(G, async () => {
    const X = root.Shots; set('frontier', 0);
    await E.loadUnits(X.PROLOGUE_UNITS.filter(n => E.unitIndex.includes(n)));
    await X.play(X.prologue());
  }, 'warfare');

  // ======================================================================================
  // A first character makes an entrance (after the choice)
  // ======================================================================================
  F.hero = (G, id, why) => run(G, async () => {
    const X = root.Shots, D = root.Battle.PARTY[id]; set('frontier', 0);
    E.ctx.font = '600 46px "Playfair Display", Georgia, serif';
    await X.play(X.hero(id, D.trueName || D.name, HUD.fitLines(E.ctx, why, 640, 46)));
  }, null);
  function wrapText(ctx, s, x, y, w, lh) {
    let cur = '';
    for (const word of String(s || '').split(/\s+/)) { const t = cur ? cur + ' ' + word : word; if (cur && ctx.measureText(t).width > w) { ctx.fillText(cur, x, y); y += lh; cur = word; } else cur = t; }
    if (cur) ctx.fillText(cur, x, y);
  }
})(window);
