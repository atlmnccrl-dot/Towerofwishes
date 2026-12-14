/* Cinematics, built from the techniques in the reference edits:
 *  - silhouette on a white void with a red horizontal lens streak, red serif name with
 *    chromatic fringing (the Frieren "slayer" edit)
 *  - monochrome line-art callout of a weapon with a leader line and annotation
 *  - extreme pixel close-up of the eyes, kinetic words appearing beside the face with one
 *    word in red (the HxH edit), posterised black/white impact frames, white-outs
 *  - giant condensed title words behind the action ("WINGS")
 *  - cut-in panels with speed lines for techniques
 */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, W = E.W, H = E.H;
  const C = root.Cine = { layers: [], skip: false };
  const snd = (n, o) => E.audio.play(n, o);
  const SERIF = '"Playfair Display"', PIX = '"Pixelify Sans"', CAPS = 'Cinzel';

  function layer(draw, ms) { const l = { draw, t0: E.t, until: ms ? E.t + ms : Infinity }; C.layers.push(l); return l; }
  function drop(l) { C.layers = C.layers.filter(x => x !== l); }
  C.draw = function (ctx) {
    for (const l of C.layers.slice()) {
      if (E.t > l.until) { drop(l); continue; }
      ctx.save(); l.draw(ctx, E.t - l.t0, l); ctx.restore();
    }
  };
  const wait = ms => C.skip ? Promise.resolve() : E.wait(ms);

  // ---- text with chromatic fringing --------------------------------------------------
  function caText(ctx, s, x, y, size, color, opt) {
    opt = opt || {};
    ctx.font = `${opt.weight || 900} ${size}px ${opt.font || SERIF}`;
    ctx.textAlign = opt.align || 'center'; ctx.textBaseline = 'middle';
    const sp = opt.spread == null ? 4 : opt.spread;
    ctx.save();
    if (opt.scaleX) { ctx.translate(x, y); ctx.scale(opt.scaleX, 1); x = 0; y = 0; }
    if (sp > 0) {
      ctx.globalCompositeOperation = opt.dark ? 'source-over' : 'lighter';
      ctx.globalAlpha = (opt.alpha == null ? 1 : opt.alpha) * 0.7;
      ctx.fillStyle = 'rgba(255,40,60,0.9)'; ctx.fillText(s, x - sp, y);
      ctx.fillStyle = 'rgba(40,220,255,0.75)'; ctx.fillText(s, x + sp, y);
      ctx.globalCompositeOperation = 'source-over';
    }
    ctx.globalAlpha = opt.alpha == null ? 1 : opt.alpha;
    if (opt.glow) { ctx.shadowColor = opt.glow; ctx.shadowBlur = 24; }
    ctx.fillStyle = color; ctx.fillText(s, x, y);
    ctx.restore();
  }
  C.caText = caText;

  // draw one character's frame as a flat silhouette (or outline) at screen coords
  function charImage(id, p2) {
    const name = id === 'varric' ? (p2 ? 'varric_p2' : (G.varricUnit ? G.varricUnit() : 'varric')) : id;
    return { u: E.units[name], img: E.img['unit_' + name] };
  }
  // a unit's idle frame as a flat silhouette (or outlined), its feet at (x, y); sc is the size on screen
  // relative to how the unit stands in a fight
  function silhouette(ctx, id, x, y, sc, color, p2, outline) {
    const { u, img } = charImage(id, p2); if (!u || !img) return;
    const idle = u.clips.idle || [0], fr = u.frames[idle[Math.floor(E.t / 160) % idle.length]];
    const o = document.createElement('canvas'); o.width = fr[2]; o.height = fr[3];
    const oc = o.getContext('2d'); oc.imageSmoothingEnabled = false;
    oc.drawImage(img, fr[0], fr[1], fr[2], fr[3], 0, 0, fr[2], fr[3]);
    oc.globalCompositeOperation = 'source-atop'; oc.fillStyle = color; oc.fillRect(0, 0, fr[2], fr[3]);
    // the forge draws everyone facing right; a boss faces the party, to the left
    const k = sc * u.scale, dx = fr[4] * k, dy = fr[5] * k;
    ctx.save(); ctx.translate(x, y); ctx.scale(-1, 1); ctx.imageSmoothingEnabled = false;
    if (outline) {
      for (const [ox, oy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) ctx.drawImage(o, dx + ox * sc * 2, dy + oy * sc * 2, fr[2] * k, fr[3] * k);
      oc.globalCompositeOperation = 'source-atop'; oc.fillStyle = outline; oc.fillRect(0, 0, fr[2], fr[3]);
      ctx.drawImage(o, dx, dy, fr[2] * k, fr[3] * k);
    } else ctx.drawImage(o, dx, dy, fr[2] * k, fr[3] * k);
    ctx.restore();
  }
  // weapon line-art: white outline, black fill
  function lineArt(ctx, imgKey, x, y, sc, rot) {
    const img = E.img[imgKey]; if (!img) return;
    const o = document.createElement('canvas'); o.width = img.width + 4; o.height = img.height + 4;
    const oc = o.getContext('2d'); oc.imageSmoothingEnabled = false;
    for (const [ox, oy] of [[0, 2], [4, 2], [2, 0], [2, 4]]) oc.drawImage(img, ox, oy);
    oc.globalCompositeOperation = 'source-in'; oc.fillStyle = '#f4f0ff'; oc.fillRect(0, 0, o.width, o.height);
    oc.globalCompositeOperation = 'destination-out'; oc.drawImage(img, 2, 2);
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.imageSmoothingEnabled = false;
    ctx.drawImage(o, -o.width * sc / 2, -o.height * sc / 2, o.width * sc, o.height * sc);
    ctx.restore();
  }
  // extreme close-up of a portrait's eyes (pixel-chunky, like the anime eye shots)
  function eyes(ctx, key, crop, x, y, w, h, tint) {
    const img = E.img[key]; if (!img) return;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(img, crop[0], crop[1], crop[2], crop[3], x, y, w, h);
    if (tint) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = tint; ctx.fillStyle = '#ff2050'; ctx.fillRect(x, y, w, h); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; }
  }
  const VARRIC_EYES = [42, 38, 36, 22];   // the face in the shadow of the hood, in the forge's 81x72 panel portrait

  // red horizontal lens streak
  function streak(ctx, y, k, color) {
    const g = ctx.createLinearGradient(0, 0, W, 0);
    g.addColorStop(0, 'rgba(255,20,40,0)'); g.addColorStop(0.5, color || `rgba(255,30,50,${0.9 * k})`); g.addColorStop(1, 'rgba(255,20,40,0)');
    ctx.fillStyle = g; ctx.fillRect(-E.OX, y - 2, W + 2 * E.OX, 4);
    ctx.globalAlpha = 0.35 * k; ctx.fillRect(-E.OX, y - 9, W + 2 * E.OX, 18); ctx.globalAlpha = 1;
    const c = ctx.createRadialGradient(W / 2, y, 0, W / 2, y, 60);
    c.addColorStop(0, `rgba(255,120,120,${k})`); c.addColorStop(1, 'rgba(255,30,50,0)');
    ctx.fillStyle = c; ctx.fillRect(W / 2 - 60, y - 60, 120, 120);
  }

  // ---- technique cut-in -------------------------------------------------------------------
  const EYE_CROPS = { ronan: [20, 30, 80, 34], lys: [25, 34, 75, 30], baird: [22, 34, 80, 30], selene: [22, 40, 68, 26], varric: [14, 38, 84, 30] };
  // a unit's portrait says where its eyes are; the old portraits have theirs listed above
  const eyeCrop = id => (E.units[id] && E.units[id].eyes) || EYE_CROPS[id] || [15, 30, 80, 30];
  C.cutIn = async function (id, title, sub, color, partner) {
    snd('riser', { vol: 0.8 }); snd('ting', { vol: 0.6 });
    const l = layer((ctx, t) => {
      const k = Math.min(1, t / 160), out = Math.max(0, (t - 980) / 200);
      const a = 1 - out;
      ctx.globalAlpha = a * 0.75; ctx.fillStyle = '#05040c'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      ctx.globalAlpha = a;
      // diagonal band
      ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(-0.12);
      const bh = 300 * E.EASE.out(k);
      ctx.fillStyle = color; ctx.fillRect(-W, -bh / 2, W * 2, bh);
      ctx.fillStyle = '#05040c'; ctx.fillRect(-W, -bh / 2 + 10, W * 2, bh - 20);
      // speed lines inside the band
      ctx.beginPath(); ctx.rect(-W, -bh / 2 + 10, W * 2, bh - 20); ctx.clip();
      ctx.fillStyle = 'rgba(255,255,255,0.18)';
      for (let i = 0; i < 40; i++) { const y = ((i * 97) % 280) - 140, x = ((i * 331 + t * 3.2) % (W * 2)) - W; ctx.fillRect(x, y, 260, 2); }
      // the portrait: eyes, enormous
      const crop = eyeCrop(id), img = E.img['por_' + id + '_card'];
      const slide = (1 - E.EASE.out(Math.min(1, t / 260))) * -500 + t * 0.04;
      if (img) { ctx.imageSmoothingEnabled = false; ctx.drawImage(img, crop[0], crop[1], crop[2], crop[3], -W / 2 + 40 + slide, -bh / 2 + 10, 840, (bh - 20)); }
      if (partner) {
        const c2 = eyeCrop(partner), i2 = E.img['por_' + partner + '_card'];
        const s2 = (1 - E.EASE.out(Math.min(1, Math.max(0, t - 120) / 260))) * 500 - t * 0.04;
        if (i2) { ctx.save(); ctx.translate(W / 2 - 40 + s2, 0); ctx.scale(-1, 1); ctx.drawImage(i2, c2[0], c2[1], c2[2], c2[3], 0, -bh / 2 + 10, 620, bh - 20); ctx.restore(); }
      }
      ctx.restore();
      const tk = Math.min(1, Math.max(0, (t - 180) / 220));
      caText(ctx, title, W / 2 + 120, H / 2 - 20, 92, '#fff4f8', { alpha: tk * a, spread: 6 * (1 - tk) + 2, glow: color });
      caText(ctx, sub, W / 2 + 120, H / 2 + 56, 26, '#ffd6e4', { font: CAPS, weight: 700, alpha: tk * a, spread: 0 });
    }, 1200);
    await E.wait(1050);
    S.flash('#ffffff', 0.5, 160);
    await E.wait(150);
  };

  // ---- giant word behind the action --------------------------------------------------------
  C.bigWord = function (word, color, ms) {
    layer((ctx, t) => {
      const k = t / ms; const a = k < 0.15 ? k / 0.15 : Math.max(0, 1 - (k - 0.6) / 0.4);
      const sc = 1 + k * 0.08;
      ctx.globalAlpha = a * 0.9;
      ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(sc * 0.55, sc * 1.25);
      ctx.font = `900 ${word.length > 6 ? 300 : 380}px ${SERIF}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = 'rgba(255,40,60,0.6)'; ctx.fillText(word, -8, 0);
      ctx.fillStyle = 'rgba(40,220,255,0.5)'; ctx.fillText(word, 8, 0);
      ctx.fillStyle = '#f4f0ff'; ctx.fillText(word, 0, 0);
      ctx.globalCompositeOperation = 'source-atop'; ctx.fillStyle = color; ctx.globalAlpha = a * 0.35; ctx.fillRect(-W * 2, -H, W * 4, H * 2);
      ctx.restore();
    }, ms);
  };

  // ---- kinetic words beside a close-up (one at a time, chosen words in red) ------------------
  async function kinetic(lines, opt) {
    opt = opt || {};
    const shown = [];
    const l = layer((ctx, t) => {
      ctx.fillStyle = '#000'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      if (opt.bg) opt.bg(ctx, t);
      for (const w of shown) {
        const k = Math.min(1, (E.t - w.t0) / 220);
        const blur = (1 - k) * 18;
        caText(ctx, w.s, w.x, w.y, w.size, w.red ? '#ff2a3d' : '#f4f0ff', { font: SERIF, weight: 700, spread: blur * 0.6 + (w.red ? 3 : 0), alpha: k, align: 'left' });
      }
    });
    for (const line of lines) {
      for (const w of line.words) {
        shown.push(Object.assign({ t0: E.t }, w));
        snd('drone_hit', { vol: 0.25, rate: 1.6 });
        await wait(w.hold || 300);
      }
      await wait(line.pause || 500);
      if (line.clear) shown.length = 0;
    }
    return l;
  }

  // ---- boss introduction ---------------------------------------------------------------------
  // Filmed in the courtyard first (crane down, over the shoulder, a glimpse in the lightning,
  // the drop, the rise), then the graphic cards (the name, Skybreaker), then back to him.
  // A tap skips: every step jumps to its end state.
  C.bossIntro = async function (G) {
    C.skip = false;
    const M = root.Moves, owner = G.st.skybreakerOwner;
    const v = S.actors.varric, ro = S.actors.ronan, ly = S.actors.lys, ba = S.actors.baird, vh = v.home();
    const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
    const cam = (cx, cy, z, ms, e) => T(S.cam, { cx, cy, z }, ms, e || 'inout');
    const cut = (cx, cy, z) => Object.assign(S.cam, { cx, cy, z });
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    const fxs = [];
    // 1. from the blood moon down to the courtyard; he is not here yet
    v.hidden = true;
    S.scr.dark = 1; S.scr.letterbox = 1;
    cut(1060, 150, 1.75);
    snd('wind', { vol: 0.6 });
    T(S.scr, { dark: 0 }, 1500);
    await cam(W / 2 - 60, H / 2 - 10, 1.12, 3200, 'inout');
    // 2. over Ronan's shoulder: the empty courtyard, a bell, mist gathering where he will stand
    cut(ro.x + 250, ro.y - 190, 1.55);
    const mist = S.play('smoke', vh.x - 30, vh.y + 10, { scale: 3.8, ay: 1, loop: true, alpha: 0, layer: 'back', light: { c: 'crimson', r: 620, i: 0.9, floor: vh.y } });
    fxs.push(mist);
    T(mist, { alpha: 0.95 }, 1400);
    snd('bell', { vol: 0.9 });
    T(ro, { sx: ro.sx, oy: 4 }, 300);
    await cam(ro.x + 290, ro.y - 200, 1.68, 1700, 'out');
    // 3. lightning: for two frames he is standing in the mist, then gone
    snd('crack', { vol: 0.8 });
    v.hidden = false; v.sil = '#06050c'; v.x = vh.x; v.y = vh.y;
    S.flash('#f4f0ff', 0.9, 120); S.impactFrame(110, 1);
    await wait(140);
    v.hidden = true; v.sil = null;
    await wait(650);
    // 4. the drop: wide, he falls out of the sky onto the stone
    cut(W / 2 + 40, H / 2 - 30, 1.04);
    v.hidden = false; v.air = 1150; v.sq = -0.18; v.stx = 0;
    snd('whoosh', { rate: 0.55, vol: 0.9 });
    S.scr.speedAng = Math.PI / 2; S.scr.speed = 0.8;
    await T(v, { air: 0 }, 420, 'in');
    S.scr.speed = 0;
    v.sq = 0.22; v.oy = 28; v.wRot = 0.35;
    snd('impact_big'); snd('boom', { vol: 0.8 }); snd('crack', { vol: 0.6 });
    S.shake(1); if (!C.skip) E.stop(140);
    S.flash('#ffffff', 0.85, 220); S.impactFrame(90, 0);
    fxs.push(S.play('cracks_gold', vh.x - 30, vh.y + 12, { scale: 2.8, layer: 'back', light: { c: 'gold', r: 620, i: 0.9, floor: vh.y + 10 } }));
    S.play('shockwave_gold', vh.x - 30, vh.y + 8, { scale: 2.9, layer: 'back' });
    S.play('smoke', vh.x - 200, vh.y + 20, { scale: 2.2, ay: 1, alpha: 0.8 });
    S.play('smoke', vh.x + 140, vh.y + 20, { scale: 2.0, ay: 1, alpha: 0.7, flip: -1 });
    for (let i = 0; i < 6; i++) S.rubble.push({ k: i, x: vh.x - 260 + i * 95 + Math.random() * 30, y: vh.y + 10, vy: -520 - Math.random() * 380, g: 1500, floor: vh.y + 30 + Math.random() * 40, rot: 0, vr: (Math.random() - 0.5) * 6, s: 0.55 + Math.random() * 0.4, a: 1 });
    T(mist, { alpha: 0 }, 900).then(() => S.kill(mist));
    // the party flinches: Ronan braces, Baird raises the shield, Lys steadies her staff
    for (const a of [ro, ly, ba]) { a.hurt = 0.9; T(a, { hurt: 0 }, 700, 'out'); }
    T(ro, { sq: 0.1, oy: 8 }, 160).then(() => T(ro, { sq: 0, oy: 0 }, 500));
    T(ba, { rot: -0.05, sq: 0.08 }, 160).then(() => T(ba, { rot: 0, sq: 0 }, 600));
    T(ly, { rot: -0.06 }, 160).then(() => T(ly, { rot: 0 }, 700));
    await wait(700);
    // 5. low and close: he rises out of the crouch, the cape lifting
    cut(vh.x - 40, vh.y - 150, 1.5);
    T(v, { sq: 0, oy: 0, wRot: 0 }, 1500, 'inout');
    snd('riser', { vol: 0.7 });
    await cam(vh.x - 30, vh.y - 250, 1.7, 1700, 'inout');
    // 6. the name, on a white void with his silhouette
    let streakK = 0;
    const void1 = layer((ctx, t) => {
      const g = ctx.createRadialGradient(W / 2, H * 0.45, 80, W / 2, H * 0.5, W * 0.7);
      g.addColorStop(0, '#f6f3fa'); g.addColorStop(0.6, '#b9b4c4'); g.addColorStop(1, '#2a2834');
      ctx.fillStyle = g; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      const sc = 2.3 + t / 9000;
      silhouette(ctx, 'varric', W / 2 + 40, H + 260, sc, '#07060b');
      streak(ctx, H + 260 - 318 * sc, streakK * (0.75 + 0.25 * Math.sin(t / 60)));
    });
    S.flash('#ffffff', 0.8, 160);
    snd('drone_hit', { vol: 0.9 });
    streakK = 1;
    await wait(350);
    const name = layer((ctx, t) => {
      const k = Math.min(1, t / 450);
      caText(ctx, 'VARRIC', W / 2, H * 0.19, 170, '#d9142c', { spread: 18 * (1 - k) + 3, alpha: k, glow: 'rgba(255,0,30,0.6)' });
      const k2 = Math.min(1, Math.max(0, (t - 500) / 400));
      caText(ctx, 'THE RETURNER', W / 2, H * 0.19 + 112, 44, '#2a0a12', { font: CAPS, weight: 700, spread: 0, alpha: k2, dark: true });
    });
    snd('impact_big', { vol: 0.6 });
    await wait(1700);
    drop(void1); drop(name);
    // 7. Skybreaker, as a line drawing with its note (the world remembers the Merchant)
    S.flash('#ffffff', 0.7, 200);
    const lines = owner === 'player'
      ? ['Now in Ronan’s hands.', 'He came for it anyway.', 'He carries grave-iron instead.']
      : ['Previously at the Merchant.', 'You didn’t buy it…', 'now he has it.'];
    const call = layer((ctx, t) => {
      ctx.fillStyle = '#08070c'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      const k = Math.min(1, t / 600);
      lineArt(ctx, 'ch_varric_weapon_mask', 470 + (1 - k) * -60, H / 2 + 10, 2.6, -0.5);
      ctx.strokeStyle = 'rgba(244,240,255,0.85)'; ctx.lineWidth = 2;
      const lk = Math.min(1, Math.max(0, (t - 300) / 400));
      ctx.beginPath(); ctx.moveTo(640, 360); ctx.lineTo(640 + 140 * lk, 300); ctx.lineTo(640 + 140 * lk + 120 * lk, 300); ctx.stroke();
      const tk = Math.min(1, Math.max(0, (t - 500) / 400));
      caText(ctx, 'SKYBREAKER', 930, 300, 64, '#f4f0ff', { align: 'left', spread: 3 * (1 - tk), alpha: tk });
      ctx.globalAlpha = tk;
      ctx.font = `italic 400 28px ${SERIF}`; ctx.textAlign = 'left'; ctx.fillStyle = '#d8d2e6';
      lines.forEach((s, i) => { const kk = Math.min(1, Math.max(0, (t - 800 - i * 450) / 300)); ctx.globalAlpha = kk; ctx.fillStyle = i === 2 && owner !== 'player' ? '#ff4f7a' : '#d8d2e6'; ctx.fillText(s, 932, 360 + i * 40); });
      ctx.globalAlpha = 1;
    });
    snd('ting');
    await wait(2600);
    drop(call);
    // 8. back in the courtyard, on the blade: he lifts it and it flares
    cut(vh.x - 150, vh.y - 190, 1.85);
    S.flash('#ffffff', 0.5, 160);
    snd('blade_hum', { vol: 0.6 });
    await T(v, { wRot: -0.5, oy: -4 }, 520, 'out');
    const tip = v.weaponTip();
    S.play('spark_gold', tip.x, tip.y, { scale: 2.2, light: { c: owner === 'player' ? 'violet' : 'gold', r: 420, i: 1 } });
    S.play('impact_ring_gold', tip.x, tip.y, { scale: 1.6 });
    snd('ting', { vol: 0.8 });
    await cam(vh.x - 120, vh.y - 210, 2.0, 500, 'out');
    // 9. the eyes, then white
    const eye = layer((ctx, t) => {
      ctx.fillStyle = '#000'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      const z = 1 + t / 3000;
      const w = 1400 * z, h = w * VARRIC_EYES[3] / VARRIC_EYES[2];
      eyes(ctx, 'por_varric_panel', VARRIC_EYES, W / 2 - w / 2, H / 2 - h / 2, w, h, 0.15 + 0.15 * Math.sin(t / 80));
      if (t > 450) { ctx.globalCompositeOperation = 'difference'; ctx.fillStyle = '#fff'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); }
    });
    snd('drone_hit');
    await wait(620);
    drop(eye);
    // end state, whether it played or was skipped
    for (const f of fxs) S.kill(f);
    Object.assign(v, { hidden: false, sil: null, x: vh.x, y: vh.y, air: 0, oy: 0, sq: 0, stx: 0, wRot: 0, rot: 0 });
    for (const a of [ro, ly, ba]) { const h = a.home(); Object.assign(a, { x: h.x, y: h.y, oy: 0, sq: 0, rot: 0, hurt: 0 }); }
    S.scr.speed = 0;
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    S.flash('#ffffff', 1, 420);
    S.scr.dark = 0;
    E.tween(S.scr, { letterbox: 0 }, 500, 'out');
    C.skip = false;
  };

  // ---- phase two ---------------------------------------------------------------------------------
  C.phaseTwo = async function (G) {
    const v = S.actors.varric, M = root.Moves;
    HUD.show.menu = 0; HUD.show.info = 0;
    E.audio.stopMusic(400);
    // he staggers, then drives Skybreaker into the courtyard
    await E.tween(v, { oy: 18, rot: 0.08, wRot: 0.4 }, 500, 'out');
    M.cam(v.x - 40, v.y - 160, 1.25, 900);
    await wait(500);
    snd('whoosh', { rate: 0.6 });
    await E.tween(v, { wRot: -1.0, oy: 26 }, 260, 'in');
    snd('crack'); snd('impact_big'); S.shake(0.9); E.stop(150);
    const cracks = S.play('cracks_gold', v.x - 60, v.y + 14, { scale: 3.2, layer: 'back', light: { c: 'gold', r: 700, i: 1, floor: v.y + 10 } });
    S.play('shockwave_gold', v.x - 60, v.y + 10, { scale: 2.6, layer: 'back' });
    // silence; the wind rises; stone lifts
    await wait(900);
    snd('wind', { vol: 0.9 }); snd('riser');
    for (let i = 0; i < 6; i++) S.rubble.push({ k: i, x: v.x - 420 + i * 150 + Math.random() * 40, y: v.y + 20 - Math.random() * 40, vy: -40 - Math.random() * 40, rot: 0, vr: (Math.random() - 0.5) * 0.8, s: 1.1 + Math.random() * 0.6, a: 1 });
    E.tween(S.scr, { moon: 1, grade: 0.35 }, 1600);
    const aura = S.play('flame_aura', v.x - 30, v.y + 14, { scale: 1.7, ay: 1, loop: true, alpha: 0, layer: 'back', glow: 1.6, light: { c: 'magenta', r: 520, i: 0.65, floor: v.y } });
    E.tween(aura, { alpha: 0.32 }, 1200);
    await wait(1300);
    // the eyes and the name, as words in the dark
    const kl = await kinetic([
      { words: [{ s: 'THE', x: 1000, y: 360, size: 72 }, { s: 'UNRETURNED', x: 1000, y: 450, size: 72, red: true, hold: 500 }, { s: 'KING', x: 1000, y: 540, size: 72, hold: 500 }], pause: 500 },
    ], { bg: (ctx, t) => { const w = 900, h = w * VARRIC_EYES[3] / VARRIC_EYES[2]; eyes(ctx, 'por_varric_panel', VARRIC_EYES, 40, H / 2 - h / 2, w, h, 0.25); } });
    drop(kl);
    // armour fractures: the reveal
    S.flash('#ffffff', 1, 500); S.impactFrame(110, 0); snd('shatter'); snd('boom');
    if (v.unit && v.unitName !== 'varric_iron') { v.setUnit('varric_p2'); v.weapon = 'varric_weapon_p2'; }
    await E.tween(v, { oy: 0, rot: 0, wRot: 0 }, 300);
    const title = layer((ctx, t) => {
      const k = Math.min(1, t / 400), out = Math.max(0, (t - 1900) / 400);
      ctx.globalAlpha = (1 - out);
      ctx.fillStyle = 'rgba(5,4,12,0.45)'; ctx.fillRect(-E.OX, H * 0.32, W + 2 * E.OX, 230);
      streak(ctx, H * 0.32 + 115, k * (1 - out));
      caText(ctx, 'THE UNRETURNED KING', W / 2, H * 0.32 + 92, 96, '#ff2a3d', { spread: 14 * (1 - k) + 3, alpha: k * (1 - out), glow: 'rgba(255,0,40,0.6)' });
      caText(ctx, 'VARRIC', W / 2, H * 0.32 + 172, 30, '#f4f0ff', { font: CAPS, weight: 700, spread: 0, alpha: k * (1 - out) });
    }, 2400);
    snd('drone_hit');
    // three spectral blades take their orbit
    G.blades = [];
    for (let i = 0; i < 3; i++) {
      const b = S.prop({ img: 'ch_varric_weapon_p2', x: v.x, y: v.y - 160, rot: -2.2, sc: 0.42, alpha: 0, glow: 0.5, orbit: true, k: i, light: true });
      G.blades.push(b); E.tween(b, { alpha: 0.85 }, 500);
      snd('blade_hum', { vol: 0.4 });
      await wait(200);
    }
    await wait(1700);
    M.camHome(700);
    HUD.boss.name = 'Varric — The Unreturned King';
    HUD.boss.wields = G.st.skybreakerOwner === 'varric' ? 'Skybreaker (Unstable)' : 'Grave-Iron (Unstable)';
    G.setContext({ icon: 'skybreaker', title: 'Phase Two', sub: 'The Unreturned King', lines: ['Blades halve your Break.', 'Sever them or shatter them.'] }, 4200);
    await wait(500);
    E.tween(aura, { alpha: 0.22 }, 800);
    G.phaseAura = aura;
  };

  // ---- The King Returns (his ultimate) -----------------------------------------------------------
  C.kingReturns = async function () {
    const l = await kinetic([
      { words: [{ s: 'THE', x: 220, y: 440, size: 84 }, { s: 'KING', x: 430, y: 440, size: 84 }, { s: 'RETURNS', x: 690, y: 440, size: 84, red: true, hold: 700 }], pause: 400 },
    ], { bg: (ctx, t) => { const w = 700, h = w * VARRIC_EYES[3] / VARRIC_EYES[2]; eyes(ctx, 'por_varric_panel', VARRIC_EYES, W - w - 40, 80, w, h, 0.4); } });
    drop(l);
    S.flash('#ffffff', 1, 300);
  };

  // ---- victory / defeat ---------------------------------------------------------------------------
  C.victory = async function (G) {
    if (G.st.boss === 'guardian') return guardianVictory(G);
    if (G.st.boss === 'archivist') return archivistVictory(G);
    if (G.st.boss === 'collector') return collectorVictory(G);
    if (G.st.boss === 'unreturned') return unreturnedVictory(G);
    if (G.st.group) return groupVictory(G);
    const v = S.actors.varric;
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    S.impactFrame(140, 1); S.flash('#ffffff', 1, 600); snd('boom');
    await wait(300);
    root.Moves.cam(v.x - 40, v.y - 160, 1.25, 900);
    await E.tween(v, { oy: 24, rot: 0.12 }, 900, 'inout');
    // Skybreaker leaves his hand and stands in the stone
    const wkey = v.weapon; v.weapon = null;
    const blade = S.prop({ img: 'ch_' + wkey, x: v.x - 120, y: v.y - 150, rot: 0, sc: 1, alpha: 1, glow: 0.3, ax: 0.98, ay: 0.13 });
    snd('whoosh', { rate: 0.7 });
    await E.tween(blade, { y: v.y - 40, x: v.x - 230, rot: -1.0 }, 420, 'in');
    snd('clang'); S.play('spark_gold', v.x - 230, v.y + 20, { scale: 1.4, light: { c: 'gold', r: 360, i: 1 } });
    (G.blades || []).forEach(b => E.tween(b, { alpha: 0 }, 600));
    if (G.phaseAura) E.tween(G.phaseAura, { alpha: 0 }, 900);
    E.tween(S.scr, { moon: 0, grade: 0 }, 1500);
    await E.tween(v, { alpha: 0 }, 1400, 'in');
    snd('bell');
    const owner = G.st.skybreakerOwner;
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 700);
      ctx.fillStyle = `rgba(5,4,12,${0.55 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      streak(ctx, H * 0.36, k * 0.8);
      caText(ctx, 'VICTORY', W / 2, H * 0.36 - 10, 140, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 700) / 500));
      ctx.globalAlpha = k2; ctx.font = `italic 400 30px ${SERIF}`; ctx.textAlign = 'center'; ctx.fillStyle = '#d8d2e6';
      ctx.fillText(owner === 'varric' ? 'Skybreaker recovered.' : 'Skybreaker stays with Ronan.', W / 2, H * 0.36 + 90);
      ctx.globalAlpha = 1;
    });
    if (owner === 'varric') G.setContext({ icon: 'skybreaker', title: 'Skybreaker', sub: '(Recovered)', lines: ['You didn’t buy it…', 'you took it back.'] }, 0);
    await E.wait(1600);
    return card;
  };

  C.defeat = async function (G) {
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    await E.tween(S.scr, { mono: 1, dark: 0.35 }, 900);
    snd('drone_hit');
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 900);
      ctx.fillStyle = `rgba(0,0,0,${0.55 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      caText(ctx, 'FALLEN', W / 2, H * 0.38, 130, '#d9142c', { spread: 8 * (1 - k) + 2, alpha: k });
      ctx.globalAlpha = k; ctx.font = `italic 400 28px ${SERIF}`; ctx.textAlign = 'center'; ctx.fillStyle = '#cfc8dc';
      ctx.fillText('Nothing is lost.', W / 2, H * 0.38 + 86);
      ctx.globalAlpha = 1;
    });
    await E.wait(1200);
    return card;
  };

  // ---- Act II: the Ancient Guardian -----------------------------------------------------------------
  // Filmed in the drowned ruins: low over the water behind the party, a shape in the mist, the halo
  // flickering, the red eye opening in close-up, the rise out of the water, the roar; the name on a
  // white void; then Selene drops in among the party. A tap skips to the end state.
  C.guardianIntro = async function (G) {
    C.skip = false;
    const M = root.Moves;
    const g = S.actors.guardian, se = S.actors.selene, ro = S.actors.ronan, ly = S.actors.lys, ba = S.actors.baird;
    const gh = g.home(), sh = se.home(), halo = G.halo;
    const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
    const cam = (cx, cy, z, ms, e) => T(S.cam, { cx, cy, z }, ms, e || 'inout');
    const cut = (cx, cy, z) => Object.assign(S.cam, { cx, cy, z });
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    const fxs = [];
    // 1. dark water; low behind Ronan, the ripples running out toward the ruins
    se.hidden = true;
    g.sil = '#0a171b'; g.oy = 150; if (halo) halo.alpha = 0;
    S.scr.dark = 1; S.scr.letterbox = 1;
    cut(ro.x - 60, ro.y - 70, 2.0);
    snd('wind', { vol: 0.45 });
    T(S.scr, { dark: 0 }, 1500);
    S.play('shockwave_cyan', ro.x + 140, ro.y + 16, { scale: 0.7, layer: 'back', alpha: 0.6 });
    await cam(ro.x + 80, ro.y - 130, 1.65, 2300, 'inout');
    // 2. across the water: a shape in the mist; above it the halo flickers and dies
    cut(gh.x - 200, gh.y - 230, 1.25);
    const pan = cam(gh.x - 80, gh.y - 260, 1.38, 1900, 'inout');
    for (let k = 0; k < 3 && !C.skip; k++) {
      await wait(300 + k * 160);
      if (halo) { halo.alpha = 0.7; halo.glow = 1; }
      snd('ting', { vol: 0.35, rate: 0.55 + k * 0.08 });
      await wait(90);
      if (halo) { halo.alpha = 0.06; halo.glow = 0; }
    }
    await pan;
    // 3. the eye opens
    let c = M.core();
    cut(c.x, c.y + 10, 3.0);
    S.scr.dark = 0.65;
    g.sil = null;
    snd('drone_hit');
    const eye = S.play('well_crimson', 0, 0, { scale: 1.3, loop: true, layer: 'top', glow: 2, follow: M.core, alpha: 0, light: { c: 'crimson', r: 420, i: 1 } });
    fxs.push(eye);
    T(eye, { alpha: 1 }, 500);
    await wait(650);
    S.flash('#ff2050', 0.32, 220); S.impactFrame(90, 0); snd('impact_big', { vol: 0.6 });
    T(S.scr, { dark: 0 }, 700);
    await cam(c.x, c.y + 10, 3.4, 600, 'out');
    if (eye.light) T(eye.light, { i: 0.3, r: 260 }, 900);   // the eye keeps burning, but it no longer floods the whole body
    // 4. it rises out of the water
    cut(W / 2 - 20, H / 2 - 20, 1.0);
    snd('rumble'); snd('riser', { vol: 0.8 });
    for (const i of [0, 1]) { const cl = M.claw(i); S.play('splash_cyan', cl.x, cl.y - 40, { scale: 1.9, ay: 0.85 }); }
    const rise = T(g, { oy: 0 }, 1700, 'out');
    for (let k = 0; k < 4 && !C.skip; k++) { await wait(380); S.shake(0.6); snd('rumble', { vol: 0.5 }); S.play('splash_cyan', g.x - 340 + k * 210, g.y + 4, { scale: 1.2, ay: 0.85 }); }
    await rise;
    S.play('shockwave_cyan', gh.x - 120, gh.y + 10, { scale: 3.6, layer: 'back' });
    // 5. the roar: the frame shudders, the party braces
    S.scr.speedRadial = true; S.scr.speed = 1;
    snd('boom'); snd('impact_big'); S.shake(1.6);
    if (halo) halo.alpha = 0.4;
    for (const a of [ro, ly, ba]) { a.hurt = 0.9; T(a, { hurt: 0 }, 700, 'out'); }
    T(ro, { sq: 0.1, oy: 6 }, 160).then(() => T(ro, { sq: 0, oy: 0 }, 500));
    for (let k = 0; k < 3 && !C.skip; k++) { S.impactFrame(60, k % 2); await wait(90); }
    await wait(650);
    S.scr.speed = 0; S.scr.speedRadial = false;
    // 6. the name, on a white void with its silhouette
    let streakK = 0;
    const void1 = layer((ctx, t) => {
      const gr = ctx.createRadialGradient(W / 2, H * 0.45, 80, W / 2, H * 0.5, W * 0.7);
      gr.addColorStop(0, '#f2f8f8'); gr.addColorStop(0.6, '#aebcbf'); gr.addColorStop(1, '#1f2a2e');
      ctx.fillStyle = gr; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      const sc = 1.45 + t / 12000;
      silhouette(ctx, 'guardian', W / 2 + 30, H + 150, sc, '#07060b');
      streak(ctx, H * 0.6, streakK * (0.75 + 0.25 * Math.sin(t / 60)));
    });
    S.flash('#ffffff', 0.8, 160); snd('drone_hit', { vol: 0.9 });
    streakK = 1;
    await wait(350);
    const name = layer((ctx, t) => {
      const k = Math.min(1, t / 450);
      caText(ctx, 'ANCIENT GUARDIAN', W / 2, H * 0.17, 128, '#d9142c', { spread: 18 * (1 - k) + 3, alpha: k, glow: 'rgba(255,0,30,0.6)' });
      const k2 = Math.min(1, Math.max(0, (t - 450) / 400));
      caText(ctx, 'Ω', W / 2, H * 0.17 + 118, 96, '#2a0a12', { spread: 6 * (1 - k2), alpha: k2, dark: true });
      const k3 = Math.min(1, Math.max(0, (t - 800) / 400));
      caText(ctx, 'THE DROWNED RUINS', W / 2, H * 0.17 + 196, 34, '#2a0a12', { font: CAPS, weight: 700, spread: 0, alpha: k3, dark: true });
    });
    snd('impact_big', { vol: 0.6 });
    await wait(1900);
    drop(void1); drop(name);
    // 7. Selene: moonlight, and she lands among them
    cut((ro.x + sh.x) / 2, sh.y - 150, 1.35);
    S.flash('#e6d2ff', 0.6, 300);
    se.hidden = false; se.air = 720; se.sq = -0.15;
    snd('whoosh', { rate: 1.2 });
    S.scr.speedAng = Math.PI / 2; S.scr.speed = 0.6;
    await T(se, { air: 0 }, 380, 'in');
    S.scr.speed = 0; se.sq = 0.2; T(se, { sq: 0 }, 400, 'out');
    snd('thud'); snd('ting');
    S.play('shockwave_violet', sh.x, sh.y + 4, { scale: 1.2, layer: 'back' });
    S.play('motes_cyan', sh.x, sh.y - 60, { scale: 2 });
    S.play('splash_cyan', sh.x, sh.y + 6, { scale: 0.8, ay: 0.85 });
    await cam(sh.x + 40, sh.y - 140, 1.55, 700, 'out');
    if (!C.skip) await C.cutIn('selene', 'SELENE', 'JOINS THE PARTY', '#8a5cf0');
    // end state, whether it played or was skipped
    for (const f of fxs) S.kill(f);
    Object.assign(g, { hidden: false, sil: null, oy: 0, air: 0, sq: 0, rot: 0, glow: 0 });
    for (const a of [ro, ly, ba, se]) { const h = a.home(); Object.assign(a, { hidden: false, x: h.x, y: h.y, air: 0, oy: 0, sq: 0, rot: 0, hurt: 0 }); }
    if (halo) { halo.alpha = 0.4; halo.glow = 0; }
    S.scr.speed = 0; S.scr.speedRadial = false;
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    S.flash('#ffffff', 1, 420);
    S.scr.dark = 0;
    E.tween(S.scr, { letterbox: 0 }, 500, 'out');
    C.skip = false;
  };

  // the halo relights
  C.guardianPhaseTwo = async function (G) {
    const g = S.actors.guardian, M = root.Moves, halo = G.halo;
    HUD.show.menu = 0; HUD.show.info = 0;
    E.audio.stopMusic(400);
    // it buckles into the water
    await E.tween(g, { oy: 40, rot: 0.06, sq: 0.08 }, 600, 'out');
    const cl = M.claw(1);
    S.play('splash_cyan', cl.x, cl.y, { scale: 1.6, ay: 0.85 });
    snd('thud'); S.shake(0.6);
    if (halo) M.cam(halo.x, halo.y + 90, 1.6, 900);
    await wait(950);
    // the halo stutters, then catches
    for (let k = 0; k < 4; k++) {
      if (halo) { halo.alpha = 1; halo.glow = 1.5; }
      snd('ting', { rate: 0.7 + k * 0.12, vol: 0.6 });
      await wait(80);
      if (halo) { halo.alpha = 0.3; halo.glow = 0; }
      await wait(240 - k * 45);
    }
    if (halo) { halo.alpha = 1; halo.glow = 1.6; halo.light = true; }
    S.flash('#bffff4', 0.9, 400); S.impactFrame(100, 1); snd('shatter'); snd('boom');
    if (halo) {
      S.play('shockwave_cyan', halo.x, halo.y + 50, { scale: 3, layer: 'top' });
      S.play('spark_cyan', halo.x, halo.y, { scale: 3, light: { c: 'cyan', r: 700, i: 1 } });
    }
    E.tween(S.scr, { moon: 1 }, 1400);
    C.bigWord('Ω', '#59ffe0', 1600);
    await wait(600);
    // it rises again, and roars
    M.cam(W / 2 + 80, H / 2 - 40, 1.05, 900);
    await E.tween(g, { oy: 0, rot: 0, sq: -0.05 }, 900, 'out');
    S.scr.speedRadial = true; S.scr.speed = 1;
    snd('boom'); snd('impact_big'); S.shake(1.4);
    for (let k = 0; k < 3; k++) { S.impactFrame(60, k % 2); await wait(90); }
    await wait(500);
    S.scr.speed = 0; S.scr.speedRadial = false;
    E.tween(g, { sq: 0 }, 300);
    E.tween(S.scr, { moon: 0.35 }, 1200);
    M.camHome(700);
    G.setContext({ icon: 'skybreaker', title: 'Phase Two', sub: 'The halo relights', lines: ['Halo Fall: rings drop', 'out of rhythm. Faster now.'] }, 4200);
    await wait(700);
  };

  async function guardianVictory(G) {
    const g = S.actors.guardian, M = root.Moves, halo = G.halo;
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    S.impactFrame(140, 1); S.flash('#ffffff', 1, 600); snd('boom');
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    await wait(300);
    const c = M.core();
    M.cam(c.x, c.y + 60, 1.5, 900);
    await wait(500);
    // the eye goes out
    g.glowColor = '#ff3050'; g.glow = 0.7;
    snd('drone_hit', { rate: 0.6 });
    await E.tween(g, { glow: 0 }, 1000);
    // the halo goes dark and breaks
    if (halo) { halo.light = false; S.play('spark_cyan', halo.x, halo.y, { scale: 2.4 }); snd('shatter'); E.tween(halo, { glow: 0, alpha: 0 }, 900); }
    M.cam(W / 2, H / 2 - 20, 1.02, 900);
    // it sinks back under the ruins
    snd('rumble');
    E.tween(g, { oy: 230, rot: 0.08 }, 2400, 'in');
    for (let k = 0; k < 4; k++) { S.play('splash_cyan', g.x - 320 + k * 190, g.y + 6, { scale: 1.6, ay: 0.85 }); S.shake(0.5); await wait(450); }
    await E.tween(g, { alpha: 0 }, 700);
    E.tween(S.scr, { moon: 0, grade: 0 }, 1500);
    snd('bell');
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 700);
      ctx.fillStyle = `rgba(5,4,12,${0.55 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      streak(ctx, H * 0.36, k * 0.8, `rgba(90,240,220,${0.9 * k})`);
      caText(ctx, 'VICTORY', W / 2, H * 0.36 - 10, 140, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 700) / 500));
      ctx.globalAlpha = k2; ctx.font = `italic 400 30px ${SERIF}`; ctx.textAlign = 'center'; ctx.fillStyle = '#d8d2e6';
      ctx.fillText('Ancient Guardian Ω has fallen.', W / 2, H * 0.36 + 90);
      ctx.globalAlpha = 1;
    });
    await E.wait(1600);
    return card;
  }
  // ---- Act III: the Archivist --------------------------------------------------------------------
  // Filmed in the Hollow Archive: pages falling in the dark, low past the party along the shelves,
  // the chains, the blank face in close-up catching the candles, the quill lifting; the name on a
  // parchment void with its silhouette. A tap skips to the end state.
  C.archivistIntro = async function (G) {
    C.skip = false;
    const M = root.Moves;
    const ar = S.actors.archivist, ro = S.actors.ronan, ly = S.actors.lys, ba = S.actors.baird, se = S.actors.selene;
    const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
    const cam = (cx, cy, z, ms, e) => T(S.cam, { cx, cy, z }, ms, e || 'inout');
    const cut = (cx, cy, z) => Object.assign(S.cam, { cx, cy, z });
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    const fxs = [];
    // 1. the dark: low behind the party, pages coming down past the shelves
    ar.sil = '#0a0814'; ar.alpha = 0.0;
    S.scr.dark = 1; S.scr.letterbox = 1;
    cut(ro.x - 40, ro.y - 120, 1.9);
    T(S.scr, { dark: 0.55 }, 1400);
    snd('wind', { vol: 0.5 });
    fxs.push(S.play('pages_burst', ro.x + 200, ro.y - 300, { scale: 1.6 }));
    await cam(ar.x - 220, ar.y - 220, 1.35, 1800, 'inout');
    // 2. a shape among the shelves, and the chains
    T(ar, { alpha: 1 }, 900);
    for (let k = 0; k < 3 && !C.skip; k++) { snd('clang', { rate: 0.5 + k * 0.1, vol: 0.4 }); await wait(320); }
    // 3. the blank face in close-up; the candlelight finds it
    const f = M.arFace();
    cut(f.x, f.y + 30, 3.0);
    ar.sil = null;
    S.scr.dark = 0.6;
    snd('drone_hit', { vol: 0.8 });
    await cam(f.x, f.y + 30, 3.3, 1100, 'out');
    T(S.scr, { dark: 0 }, 700);
    // 4. it lifts the quill; the pages burst out of the cape
    cut(W / 2 - 20, H / 2 - 30, 1.05);
    snd('whoosh', { rate: 0.6 }); snd('riser', { vol: 0.8 });
    const tip = ar.weaponTip();
    fxs.push(S.play('pages_burst', ar.x + 60, ar.y - 220, { scale: 2.6 }));
    await T(ar, { wRot: -0.9, sq: -0.06, oy: -10 }, 800, 'out');
    S.play('slash_silver', tip.x, tip.y - 40, { scale: 2.2, light: { c: 'white', r: 300, i: 0.8 } });
    snd('slash_heavy'); S.shake(0.8);
    for (const a of [ro, ly, ba, se]) { if (!a) continue; a.hurt = 0.7; T(a, { hurt: 0 }, 600, 'out'); }
    await wait(500);
    // 5. the name, on a parchment void with its silhouette
    const void1 = layer((ctx, t) => {
      const gr = ctx.createRadialGradient(W / 2, H * 0.45, 80, W / 2, H * 0.5, W * 0.7);
      gr.addColorStop(0, '#f3ead6'); gr.addColorStop(0.6, '#bfae8e'); gr.addColorStop(1, '#2a2218');
      ctx.fillStyle = gr; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      silhouette(ctx, 'archivist', W / 2 + 10, H + 60, 1.7 + t / 12000, '#0b0910');
      streak(ctx, H * 0.6, 0.75 + 0.25 * Math.sin(t / 60));
    });
    S.flash('#ffffff', 0.8, 160); snd('drone_hit', { vol: 0.9 });
    await wait(350);
    const name = layer((ctx, t) => {
      const k = Math.min(1, t / 450);
      caText(ctx, 'THE ARCHIVIST', W / 2, H * 0.17, 128, '#d9142c', { spread: 18 * (1 - k) + 3, alpha: k, glow: 'rgba(255,0,30,0.6)' });
      const k3 = Math.min(1, Math.max(0, (t - 600) / 400));
      caText(ctx, 'THE HOLLOW ARCHIVE', W / 2, H * 0.17 + 110, 34, '#2a0a12', { font: CAPS, weight: 700, spread: 0, alpha: k3, dark: true });
    });
    snd('impact_big', { vol: 0.6 });
    if (!C.skip) await wait(1900);
    drop(void1); drop(name);
    // end state, whether it played or was skipped
    for (const x of fxs) S.kill(x);
    Object.assign(ar, { hidden: false, sil: null, alpha: 1, oy: 0, air: 0, sq: 0, rot: 0, glow: 0, wRot: 0 });
    for (const a of [ro, ly, ba, se]) { if (!a) continue; const h = a.home(); Object.assign(a, { hidden: false, x: h.x, y: h.y, air: 0, oy: 0, sq: 0, rot: 0, hurt: 0 }); }
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    S.flash('#ffffff', 1, 420);
    S.scr.dark = 0;
    E.tween(S.scr, { letterbox: 0 }, 500, 'out');
    C.skip = false;
  };

  // phase two: the book in its chest opens
  C.archivistPhaseTwo = async function (G) {
    const ar = S.actors.archivist, M = root.Moves, bk = G.book;
    HUD.show.menu = 0; HUD.show.info = 0;
    E.audio.stopMusic(400);
    await E.tween(ar, { oy: 20, rot: 0.04, sq: 0.06, wRot: 0.6 }, 600, 'out');
    snd('thud'); S.shake(0.5);
    const c = M.arChest();
    M.cam(c.x, c.y + 40, 1.8, 900);
    await wait(950);
    // the chains around it snap one by one
    for (let k = 0; k < 3; k++) {
      snd('clang', { rate: 0.8 + k * 0.15 });
      S.play('spark_white', c.x + (k - 1) * 50, c.y + (k % 2 ? -30 : 30), { scale: 1.2 });
      await wait(260);
    }
    if (bk) { bk.alpha = 1; bk.glow = 1.6; bk.light = true; }
    S.flash('#d8fbff', 0.9, 400); S.impactFrame(100, 1); snd('shatter'); snd('boom');
    S.play('pages_burst', c.x, c.y, { scale: 3 });
    S.play('sigil_ink', c.x, c.y, { scale: 2.4, light: { c: 'cyan', r: 600, i: 1 } });
    S.play('shockwave_cyan', c.x, c.y + 40, { scale: 3, layer: 'top' });
    E.tween(S.scr, { moon: 1 }, 1400);
    await wait(600);
    M.cam(W / 2 + 60, H / 2 - 30, 1.05, 900);
    await E.tween(ar, { oy: 0, rot: 0, sq: -0.05, wRot: 0 }, 900, 'out');
    S.scr.speedRadial = true; S.scr.speed = 1;
    snd('impact_big'); S.shake(1.2);
    for (let k = 0; k < 3; k++) { S.impactFrame(60, k % 2); await wait(90); }
    await wait(400);
    S.scr.speed = 0; S.scr.speedRadial = false;
    E.tween(ar, { sq: 0 }, 300);
    E.tween(S.scr, { moon: 0.35 }, 1200);
    M.camHome(700);
    G.setContext({ icon: 'skybreaker', title: 'Phase Two', sub: 'The book opens', lines: ['Unwrite: dodge it late,', 'or that hero’s skills are sealed.'] }, 4200);
    await wait(700);
  };

  async function archivistVictory(G) {
    const ar = S.actors.archivist, M = root.Moves, bk = G.book;
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    S.impactFrame(140, 1); S.flash('#ffffff', 1, 600); snd('boom');
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    await wait(300);
    const c = M.arChest();
    M.cam(c.x, c.y + 40, 1.5, 900);
    await wait(500);
    // the book shuts and its light goes out
    if (bk) { bk.light = false; snd('thud'); E.tween(bk, { glow: 0, alpha: 0 }, 700); }
    snd('drone_hit', { rate: 0.6 });
    M.cam(W / 2, H / 2 - 20, 1.02, 900);
    // it comes apart into pages from the hem up
    snd('wind');
    E.tween(ar, { oy: 30, rot: 0.06 }, 2000, 'in');
    for (let k = 0; k < 5; k++) { S.play('pages_burst', ar.x - 60 + k * 30, ar.y - 40 - k * 70, { scale: 1.8 }); await wait(380); }
    await E.tween(ar, { alpha: 0 }, 700);
    E.tween(S.scr, { moon: 0, grade: 0 }, 1500);
    snd('bell');
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 700);
      ctx.fillStyle = `rgba(5,4,12,${0.55 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      streak(ctx, H * 0.36, k * 0.8, `rgba(232,220,192,${0.9 * k})`);
      caText(ctx, 'VICTORY', W / 2, H * 0.36 - 10, 140, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 700) / 500));
      ctx.globalAlpha = k2; ctx.font = `italic 400 30px ${SERIF}`; ctx.textAlign = 'center'; ctx.fillStyle = '#d8d2e6';
      ctx.fillText('The Archivist has fallen.', W / 2, H * 0.36 + 90);
      ctx.globalAlpha = 1;
    });
    await E.wait(1600);
    return card;
  }
  // ---- Act III group fights ------------------------------------------------------------------------
  // a short entrance: low behind the party, then across to the enemies as each one comes out of the
  // dark (pages for the paper ones, a splash for the hounds). A tap skips to the end state.
  C.groupIntro = async function (G) {
    C.skip = false;
    const M = root.Moves, ids = G.st.enemies, as = ids.map(id => S.actors[id]);
    const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
    const ro = S.actors.ronan;
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    for (const a of as) a.alpha = 0;
    S.scr.letterbox = 1;
    Object.assign(S.cam, { cx: ro.x - 40, cy: ro.y - 110, z: 1.6 });
    snd('wind', { vol: 0.4 });
    await T(S.cam, { cx: 1180, cy: 470, z: 1.15 }, 1100, 'inout');
    for (const a of as) {
      if (C.skip) break;
      const kind = G.st.actors[a.id].kind, c = a.center();
      const ENTER = { ink_hound: ['splash_ink', 'whoosh'], lantern_bearer: ['spark_crimson', 'ting'], moon_moth: ['motes_cyan', 'whoosh'],
        hollow_knight: ['smoke', 'thud'], collector_mask: ['spark_crimson', 'ting'], bookbound_sentinel: ['pages_burst', 'thud'] }[kind] || ['pages_burst', 'whoosh'];
      if (kind === 'ink_hound') S.play('splash_ink', a.x, a.y, { scale: 1.6, ay: 0.85 });
      else S.play(ENTER[0], c.x, c.y, { scale: 1.6, light: kind === 'lantern_bearer' || kind === 'collector_mask' ? { c: 'crimson', r: 220, i: 0.7 } : null });
      snd(ENTER[1], { vol: 0.6, rate: kind === 'ink_hound' ? 0.7 : 1 });
      a.sq = -0.12; T(a, { alpha: 1, sq: 0 }, 380, 'out');
      await wait(320);
    }
    if (!C.skip) await wait(450);
    for (const a of as) Object.assign(a, { alpha: 1, sq: 0 });
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    E.tween(S.scr, { letterbox: 0 }, 450, 'out');
    C.skip = false;
  };

  async function groupVictory(G) {
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    S.flash('#ffffff', 0.7, 500); snd('boom', { vol: 0.6 });
    await wait(900);
    snd('bell');
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 700);
      ctx.fillStyle = `rgba(5,4,12,${0.5 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      streak(ctx, H * 0.36, k * 0.8, `rgba(232,220,192,${0.9 * k})`);
      caText(ctx, 'VICTORY', W / 2, H * 0.36 - 10, 140, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
    });
    await E.wait(1300);
    return card;
  }
  // ---- Act IV: the Collector ------------------------------------------------------------------------
  // a point of a rig on screen (logical field coordinates)
  function rigPt(a, p) { const r = a.rig; return { x: a.x + a.ox + (p[0] - r.foot[0]) * a.sc * a.mir, y: a.y + a.oy - a.air + (p[1] - r.foot[1]) * a.sc }; }
  C.rigPt = rigPt;
  const LAMP_FX = { gold: 'spark_gold', cyan: 'spark_cyan', violet: 'spark_white', crimson: 'spark_crimson' };
  // Filmed on the Moon-Throne: low behind the party under the crimson Moon, across to a dark
  // shape; its four lanterns light one by one; the mask in close-up; the halo flares; the name on
  // a crimson void with its silhouette; Varric draws his blade among the party. A tap skips.
  C.collectorIntro = async function (G) {
    C.skip = false;
    const co = S.actors.collector, ro = S.actors.ronan, vr = S.actors.varric;
    const party = ['ronan', 'lys', 'baird', 'selene', 'varric'].map(id => S.actors[id]).filter(Boolean);
    const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
    const cam = (cx, cy, z, ms, e) => T(S.cam, { cx, cy, z }, ms, e || 'inout');
    const cut = (cx, cy, z) => Object.assign(S.cam, { cx, cy, z });
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    const fxs = [];
    // 1. under the Moon, behind the party; the court is dark
    co.sil = '#0a0510'; co.alpha = 0;
    const halo = G.halo; if (halo) halo.light = false;
    S.scr.dark = 1; S.scr.letterbox = 1;
    cut(ro.x - 40, ro.y - 140, 1.8);
    T(S.scr, { dark: 0.5, moon: 0.4 }, 1600);
    snd('wind', { vol: 0.5 }); snd('rumble', { vol: 0.4 });
    await cam(co.x - 160, co.y - 200, 1.3, 1900, 'inout');
    T(co, { alpha: 1 }, 900);
    // 2. its lanterns light one by one
    const r = co.rig;
    for (let i = 0; i < r.lamps.length && !C.skip; i++) {
      const p = rigPt(co, r.lamps[i]), kind = r.lampKinds[i];
      fxs.push(S.play(LAMP_FX[kind] || 'spark_crimson', p.x, p.y, { scale: 1.2, light: { c: kind, r: 260, i: 0.9 } }));
      snd('ting', { rate: 0.7 + i * 0.12, vol: 0.6 });
      await wait(360);
    }
    // 3. the mask in close-up; the halo flares behind it
    const f = rigPt(co, r.face);
    cut(f.x, f.y + 30, 3.0);
    co.sil = null; S.scr.dark = 0.55;
    snd('drone_hit', { vol: 0.8 });
    if (halo) { halo.light = true; halo.glow = 1.2; T(halo, { glow: 0.2 }, 1400); }
    await cam(f.x, f.y + 30, 3.3, 1100, 'out');
    T(S.scr, { dark: 0 }, 700);
    // 4. it spreads its arms; the lanterns swing
    cut(W / 2 - 20, H / 2 - 30, 1.05);
    snd('whoosh', { rate: 0.6 }); snd('riser', { vol: 0.8 });
    await T(co, { sq: -0.07, oy: -14 }, 800, 'out');
    S.play('shockwave_violet', co.x, co.y - 120, { scale: 2.6, layer: 'top' });
    snd('impact_big', { vol: 0.6 }); S.shake(0.8);
    for (const a of party) { a.hurt = 0.7; T(a, { hurt: 0 }, 600, 'out'); }
    await wait(450);
    // 5. the name, on a crimson void with its silhouette
    const void1 = layer((ctx, t) => {
      const gr = ctx.createRadialGradient(W / 2, H * 0.5, 80, W / 2, H * 0.5, W * 0.7);
      gr.addColorStop(0, '#ff4a6e'); gr.addColorStop(0.45, '#8a0f30'); gr.addColorStop(1, '#14040c');
      ctx.fillStyle = gr; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      silhouette(ctx, 'collector', W / 2 + 10, H + 40, 1.6 + t / 12000, '#0b0910');
      streak(ctx, H * 0.6, 0.75 + 0.25 * Math.sin(t / 60));
    });
    S.flash('#ffffff', 0.8, 160); snd('drone_hit', { vol: 0.9 });
    await wait(350);
    const name = layer((ctx, t) => {
      const k = Math.min(1, t / 450);
      caText(ctx, 'THE COLLECTOR', W / 2, H * 0.17, 128, '#f4f0ff', { spread: 18 * (1 - k) + 3, alpha: k, glow: 'rgba(255,0,60,0.7)' });
      const k3 = Math.min(1, Math.max(0, (t - 600) / 400));
      caText(ctx, 'THE MOON-THRONE', W / 2, H * 0.17 + 110, 34, '#ffd6e4', { font: CAPS, weight: 700, spread: 0, alpha: k3 });
    });
    snd('impact_big', { vol: 0.6 });
    if (!C.skip) await wait(1900);
    drop(void1); drop(name);
    // 6. Varric draws his blade among the party
    if (vr && !C.skip) {
      const c = vr.center();
      cut(c.x - 30, c.y - 20, 1.9);
      snd('blade_hum', { vol: 0.6 });
      await T(vr, { wRot: -0.5, sq: -0.05 }, 500, 'out');
      S.play('spark_gold', vr.weaponTip().x, vr.weaponTip().y, { scale: 1.4, light: { c: 'gold', r: 300, i: 1 } });
      snd('ting');
      await wait(650);
    }
    // end state, whether it played or was skipped
    for (const x of fxs) S.kill(x);
    Object.assign(co, { hidden: false, sil: null, alpha: 1, oy: 0, air: 0, sq: 0, rot: 0, glow: 0 });
    if (halo) { halo.light = true; halo.glow = 0.2; }
    for (const a of party) { const h = a.home(); Object.assign(a, { hidden: false, x: h.x, y: h.y, air: 0, oy: 0, sq: 0, rot: 0, hurt: 0, wRot: 0 }); }
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    S.flash('#ffffff', 1, 420);
    S.scr.dark = 0; S.scr.moon = 0.2;
    E.tween(S.scr, { letterbox: 0 }, 500, 'out');
    C.skip = false;
  };

  // phase two: the throne rises behind him; Varric gives his life to break the lanterns' ward
  // ("Last Return", approved outline). Played before Battle.enterPhase2 applies it.
  C.collectorPhaseTwo = async function (G) {
    const co = S.actors.collector, vr = S.actors.varric, M = root.Moves, th = G.throne, halo = G.halo;
    HUD.show.menu = 0; HUD.show.info = 0;
    E.audio.stopMusic(400);
    if (G.markFx) { S.kill(G.markFx); G.markFx = null; }
    // 1. he reels; the floor shakes and the throne comes up out of it
    await E.tween(co, { oy: 16, rot: 0.04, sq: 0.06 }, 500, 'out');
    M.cam(co.x, co.y - 200, 1.15, 900);
    snd('rumble'); S.shake(0.9);
    if (th) {
      th.alpha = 1; th.rise = 0;
      for (let k = 0; k < 4; k++) S.play('smoke', co.x + (k - 1.5) * 90, co.y - 10, { scale: 1.6 });
      await E.tween(th, { rise: 1 }, 1500, 'out');
      th.light = true; th.glow = 0.8; E.tween(th, { glow: 0.15 }, 1200);
    }
    snd('boom'); S.impactFrame(80, 1); S.flash('#ff7a9a', 0.6, 300);
    if (halo) { halo.glow = 1.4; }
    E.tween(S.scr, { moon: 1 }, 1200);
    await E.tween(co, { oy: 0, rot: 0, sq: -0.05 }, 500, 'out');
    await wait(400);
    // 2. Varric (if he has fallen, he rises once more) steps out of the line
    if (vr) {
      const st = G.st.actors.varric;
      Object.assign(vr, { hidden: false, alpha: 1, rot: 0, oy: 0 });
      const c = vr.center();
      M.cam(c.x - 40, c.y - 10, 1.8, 700);
      await wait(700);
      S.play('pillar_gold', vr.x, vr.y, { scale: 1.6, light: { c: 'gold', r: 420, i: 1 } });
      S.play('motes_gold', c.x, c.y, { scale: 2 });
      snd('charge'); snd('blade_hum');
      vr.glowColor = '#ffc04a'; E.tween(vr, { glow: 0.35 }, 500);
      await wait(700);
      await C.cutIn('varric', 'Last Return', 'Varric · gives everything to break the ward', '#ffc04a');
      // 3. one stroke across the court
      const f = M.front(170);
      vr.trail = true; snd('dash');
      S.scr.speedAng = Math.PI; E.tween(S.scr, { speed: 0.7 }, 80);
      await E.tween(vr, { x: f.x, y: f.y, wRot: -0.8 }, 260, 'in');
      M.cam(co.x - 80, co.y - 160, 1.3, 300);
      await E.tween(vr, { wRot: 1.1 }, 120, 'in');
      E.tween(S.scr, { speed: 0 }, 200);
      const p = co.center();
      S.play('slash_gold', p.x, p.y, { scale: 3, flip: -1, light: { c: 'gold', r: 600, i: 1 } });
      S.play('shockwave_gold', p.x, p.y, { scale: 3, layer: 'top' });
      S.play('cracks_gold', p.x, p.y - 40, { scale: 2.4 });
      snd('slash_heavy'); snd('shatter'); snd('impact_big');
      S.impactFrame(120, 1); S.shake(1.3); E.stop(260);
      S.pop('WARD BROKEN', p.x, p.y - 160, { size: 60, color: '#ffd27a', font: 'Playfair Display', weight: 900, life: 1800, shake: 16, stroke: '#3a0f22' });
      if (halo) { halo.glow = 0; halo.light = false; }
      co.flash = 1; co.hurt = 1;
      E.tween(co, { oy: 20, sq: 0.08 }, 300, 'out');
      await wait(900);
      // 4. he does not come back: he goes out like a lantern, into gold motes
      vr.trail = false;
      M.cam(vr.x, vr.y - 120, 1.6, 900);
      await E.tween(vr, { rot: -0.2, oy: 10, wRot: 1.6 }, 700, 'inout');
      snd('bell', { rate: 0.8 });
      for (let k = 0; k < 4; k++) { S.play('motes_gold', vr.x - 30 + k * 20, vr.y - 40 - k * 50, { scale: 1.6, light: { c: 'gold', r: 200, i: 0.6 } }); await wait(260); }
      await E.tween(vr, { alpha: 0, glow: 0 }, 1100, 'in');
      vr.hidden = true;
      if (st) st.ko = true;
    }
    E.tween(co, { oy: 0, sq: 0 }, 400);
    E.tween(S.scr, { moon: 0.45 }, 1200);
    M.camHome(800);
    G.setContext({ icon: 'skybreaker', title: 'Phase Two', sub: 'Varric is gone', lines: ['His ward is broken and he is open:', 'strike now. Watch the Moon Tithe.'] }, 5200);
    await wait(900);
  };

  async function collectorVictory(G) {
    const co = S.actors.collector, M = root.Moves, th = G.throne, halo = G.halo;
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    S.impactFrame(140, 1); S.flash('#ffffff', 1, 600); snd('boom');
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    await wait(300);
    M.cam(co.x - 40, co.y - 180, 1.25, 900);
    await wait(500);
    // the lanterns go out one by one; what they held rises free
    const r = co.rig;
    for (let i = 0; i < r.lamps.length; i++) {
      const p = rigPt(co, r.lamps[i]), kind = r.lampKinds[i];
      S.play(kind === 'cyan' ? 'motes_cyan' : 'motes_gold', p.x, p.y, { scale: 1.8, light: { c: kind, r: 240, i: 0.8 } });
      snd('ting', { rate: 1.1 - i * 0.1, vol: 0.6 });
      await wait(420);
    }
    // the mask cracks; he sinks into the throne and the halo fades
    const f = rigPt(co, r.face);
    S.play('cracks_gold', f.x, f.y, { scale: 1.6 }); snd('shatter');
    await wait(400);
    snd('wind');
    if (halo) E.tween(halo, { alpha: 0, glow: 0 }, 1400);
    if (th) { th.light = false; E.tween(th, { glow: 0 }, 800); }
    E.tween(co, { oy: 30, rot: 0.05 }, 1800, 'in');
    for (let k = 0; k < 4; k++) { S.play('spark_crimson', co.x - 60 + k * 40, co.y - 40 - k * 70, { scale: 1.6 }); await wait(360); }
    await E.tween(co, { alpha: 0 }, 700);
    if (halo) halo.alpha = 0;
    E.tween(S.scr, { moon: 0.1, grade: 0 }, 1500);
    M.cam(W / 2, H / 2 - 20, 1.02, 900);
    snd('bell');
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 700);
      ctx.fillStyle = `rgba(5,4,12,${0.55 * k})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      streak(ctx, H * 0.36, k * 0.8, `rgba(255,120,150,${0.9 * k})`);
      caText(ctx, 'VICTORY', W / 2, H * 0.36 - 10, 140, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 700) / 500));
      ctx.globalAlpha = k2; ctx.font = `italic 400 30px ${SERIF}`; ctx.textAlign = 'center'; ctx.fillStyle = '#d8d2e6';
      ctx.fillText('The Collector has fallen. Varric is not coming back.', W / 2, H * 0.36 + 90);
      ctx.globalAlpha = 1;
    });
    await E.wait(1600);
    return card;
  }
  // ===================================================================================
  // Act V: inside the Moon, the Unreturned (approved outline; staging and text are proposals)
  // ===================================================================================
  const PEARL_VOID = (ctx, inner, mid, outer) => {
    const gr = ctx.createRadialGradient(W / 2, H * 0.5, 80, W / 2, H * 0.5, W * 0.7);
    gr.addColorStop(0, inner); gr.addColorStop(0.45, mid); gr.addColorStop(1, outer);
    ctx.fillStyle = gr; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
  };
  C.unreturnedIntro = async function (G) {
    C.skip = false;
    const un = S.actors.unreturned, ro = S.actors.ronan;
    const party = ['ronan', 'lys', 'baird', 'selene'].map(id => S.actors[id]).filter(Boolean);
    const T = (o, p, ms, e) => C.skip ? (Object.assign(o, p), Promise.resolve()) : E.tween(o, p, ms, e);
    const cam = (cx, cy, z, ms, e) => T(S.cam, { cx, cy, z }, ms, e || 'inout');
    const cut = (cx, cy, z) => Object.assign(S.cam, { cx, cy, z });
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0;
    // 1. the pale sea, behind the party; nothing stands on it yet
    un.alpha = 0; un.oy = 160;
    S.scr.dark = 1; S.scr.letterbox = 1;
    cut(ro.x - 40, ro.y - 160, 1.7);
    T(S.scr, { dark: 0.35, moon: 0.4 }, 1800);
    snd('wind', { vol: 0.5 });
    await cam(W / 2 + 120, H / 2 - 120, 1.25, 2000, 'inout');
    // 2. it rises out of the sea, the water running off it
    snd('rumble', { vol: 0.5 }); S.shake(0.4);
    S.play('splash_cyan', un.x, un.y + 6, { scale: 2.2, ay: 0.85 });
    T(un, { alpha: 1 }, 900);
    await T(un, { oy: 0 }, 1600, 'out');
    S.play('splash_cyan', un.x - 40, un.y + 6, { scale: 1.4, ay: 0.85 });
    await wait(300);
    // 3. the face: Ronan's own; the party sees it
    const f = root.Moves.urFace();
    cut(f.x, f.y + 20, 3.2);
    snd('drone_hit', { vol: 0.8 });
    S.play('spark_crimson', f.x, f.y, { scale: 0.8 });
    await cam(f.x, f.y + 20, 3.5, 1200, 'out');
    const rc = ro.center();
    cut(rc.x, rc.y - 60, 2.2);
    ro.hurt = 0.6; T(ro, { hurt: 0, ox: -10 }, 700, 'out');
    await wait(900);
    // 4. Varric's crown, on it
    const cr = root.Moves.urCrown();
    cut(cr.x, cr.y + 30, 2.8);
    S.play('spark_gold', cr.x, cr.y, { scale: 1.3, light: { c: 'gold', r: 260, i: 1 } });
    snd('ting', { rate: 0.7 }); snd('bell', { vol: 0.5 });
    await wait(1000);
    // 5. the name on a pale void, with its shape
    const void1 = layer((ctx, t) => {
      PEARL_VOID(ctx, '#e8e4f4', '#7d7896', '#0c0a14');
      silhouette(ctx, 'unreturned', W / 2 + 10, H + 40, 1.6 + t / 12000, '#0b0910');
      streak(ctx, H * 0.6, 0.75 + 0.25 * Math.sin(t / 60), 'rgba(255,230,180,0.9)');
    });
    S.flash('#ffffff', 0.8, 160); snd('drone_hit', { vol: 0.9 });
    await wait(350);
    const name = layer((ctx, t) => {
      const k = Math.min(1, t / 450);
      caText(ctx, 'THE UNRETURNED', W / 2, H * 0.17, 120, '#f4f0ff', { spread: 18 * (1 - k) + 3, alpha: k, glow: 'rgba(200,190,255,0.7)' });
      const k3 = Math.min(1, Math.max(0, (t - 600) / 400));
      caText(ctx, 'INSIDE THE MOON', W / 2, H * 0.17 + 106, 34, '#2a2540', { font: CAPS, weight: 700, spread: 0, alpha: k3 });
    });
    snd('impact_big', { vol: 0.6 });
    if (!C.skip) await wait(1900);
    drop(void1); drop(name);
    // 6. Ronan raises his blade against his own face
    if (!C.skip) {
      cut(rc.x - 30, rc.y - 20, 1.9);
      snd('blade_hum', { vol: 0.6 });
      await T(ro, { wRot: -0.5, sq: -0.05 }, 500, 'out');
      await wait(600);
    }
    Object.assign(un, { hidden: false, sil: null, alpha: 1, oy: 0, air: 0, sq: 0, rot: 0, glow: 0 });
    for (const a of party) { const h = a.home(); Object.assign(a, { hidden: false, x: h.x, y: h.y, air: 0, oy: 0, ox: 0, sq: 0, rot: 0, hurt: 0, wRot: 0 }); }
    Object.assign(S.cam, { cx: W / 2, cy: H / 2, z: 1 });
    S.flash('#ffffff', 1, 420);
    S.scr.dark = 0; S.scr.moon = 0.15;
    E.tween(S.scr, { letterbox: 0 }, 500, 'out');
    C.skip = false;
  };

  // phase two: the crown drowns; what the party fought rises behind it as echoes
  C.unreturnedPhaseTwo = async function (G) {
    const un = S.actors.unreturned, M = root.Moves;
    HUD.show.menu = 0; HUD.show.info = 0;
    E.audio.stopMusic(400);
    if (G.markFx) { S.kill(G.markFx); G.markFx = null; }
    await E.tween(un, { oy: 16, rot: 0.04 }, 500, 'out');
    M.cam(un.x, un.y - 180, 1.15, 900);
    snd('rumble'); S.shake(0.8);
    S.play('splash_cyan', un.x, un.y + 6, { scale: 2.4, ay: 0.85 });
    await E.tween(un, { oy: 220, alpha: 0.2 }, 900, 'in');
    // the echoes, on a pale void: the Guardian, the Archivist, the Collector
    const echoes = layer((ctx, t) => {
      const k = Math.min(1, t / 500);
      ctx.globalAlpha = k; PEARL_VOID(ctx, '#d6d2ea', '#545072', '#08070e'); ctx.globalAlpha = 1;
      const ids = ['guardian', 'archivist', 'collector'];
      ids.forEach((id, i) => {
        const ki = Math.min(1, Math.max(0, (t - 250 - i * 380) / 400));
        if (ki <= 0) return;
        ctx.globalAlpha = ki * 0.85;
        silhouette(ctx, id, W / 2 + (i - 1) * 470, H - 40, id === 'guardian' ? 0.55 : 0.85, '#1a1626');
        ctx.globalAlpha = 1;
      });
      const k2 = Math.min(1, Math.max(0, (t - 1400) / 400));
      caText(ctx, 'THE DROWNED CROWN', W / 2, H * 0.17, 96, '#f4f0ff', { spread: 14 * (1 - k2) + 3, alpha: k2, glow: 'rgba(200,190,255,0.7)' });
      caText(ctx, 'IT REMEMBERS WHAT YOU FOUGHT', W / 2, H * 0.17 + 92, 30, '#2a2540', { font: CAPS, weight: 700, spread: 0, alpha: k2 });
    });
    for (let i = 0; i < 3; i++) { await wait(380); snd('drone_hit', { vol: 0.5, rate: 0.8 + i * 0.15 }); }
    await wait(1700);
    drop(echoes);
    S.flash('#ffffff', 0.7, 240);
    // it comes back up, with the echoes' marks on it
    S.play('splash_ink', un.x, un.y + 6, { scale: 2.0, ay: 0.85 });
    await E.tween(un, { oy: 0, alpha: 1, rot: 0 }, 900, 'out');
    un.glowColor = '#b49cff'; un.glow = 0.4; E.tween(un, { glow: 0 }, 1200);
    snd('impact_big', { vol: 0.6 }); S.shake(0.6);
    E.tween(S.scr, { moon: 0.4 }, 1200);
    M.camHome(800);
    G.setContext({ icon: 'skybreaker', title: 'Phase Two', sub: 'The Drowned Crown', lines: ['It uses the bosses you beat:', 'ink, the red eye, the price.'] }, 5200);
    await wait(900);
  };

  // phase three: Skybreaker's light cracks it open, and the party takes the Skybreaker form
  C.unreturnedPhaseThree = async function (G) {
    const un = S.actors.unreturned, M = root.Moves, ro = S.actors.ronan;
    HUD.show.menu = 0; HUD.show.info = 0;
    E.audio.stopMusic(400);
    if (G.markFx) { S.kill(G.markFx); G.markFx = null; }
    await E.tween(un, { oy: 16, rot: 0.05, sq: 0.06 }, 500, 'out');
    const c = un.center();
    M.cam(c.x, c.y, 1.4, 700);
    for (let k = 0; k < 4; k++) {
      S.play('cracks_gold', c.x + (k - 1.5) * 40, c.y - 60 + k * 50, { scale: 1.2 });
      snd('shatter', { vol: 0.5, rate: 1 + k * 0.1 }); S.shake(0.4);
      await wait(260);
    }
    // the light gets out: the cracked body
    S.flash('#fff3c8', 0.9, 300); S.impactFrame(100, 1);
    if (un.unit) un.setUnit('unreturned_p3');
    else { un.sheet = 'unreturned_p3_idle'; un.anim = E.anims.unreturned_p3_idle; un.rig = E.rigs.unreturned_p3; }
    un.glowColor = '#ffc04a'; un.glow = 0.6; E.tween(un, { glow: 0.12 }, 1400);
    E.tween(S.scr, { gold: 1, moon: 0.5 }, 1400);
    await wait(600);
    // every hero stands in it (the fallen rise)
    const party = G.st.party.map(id => S.actors[id]).filter(Boolean);
    const rc = ro.center();
    M.cam(W / 2 - 300, H / 2 + 40, 1.15, 700);
    await wait(500);
    for (const a of party) {
      Object.assign(a, { hidden: false, alpha: 1, rot: 0, oy: 0 });
      S.play('pillar_gold', a.x, a.y + 6, { ay: 1, scale: 1.2, light: { c: 'gold', r: 300, i: 1, floor: a.y } });
      snd('ting', { rate: 0.8 + 0.1 * party.indexOf(a) });
      await wait(260);
    }
    G.skyform = true; G.skyformAuras();
    await C.cutIn('ronan', 'THE SKYBREAKER FORM', 'EVERY HERO  ·  ONE BLADE', '#ffc04a');
    E.tween(un, { oy: 0, rot: 0, sq: 0 }, 400);
    M.camHome(800);
    G.setContext({ icon: 'skybreaker', title: 'Phase Three', sub: 'The Skybreaker form', lines: ['Every hero can use Skybreaker', '(Techniques). The fallen stand.'] }, 6000);
    await wait(900);
  };

  async function unreturnedVictory(G) {
    const un = S.actors.unreturned, M = root.Moves;
    E.audio.stopMusic(600);
    HUD.show.menu = 0; HUD.show.info = 0; HUD.show.defense = 0;
    S.impactFrame(140, 1); S.flash('#ffffff', 1, 600); snd('boom');
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    await wait(300);
    const f = M.urFace(), cr = M.urCrown();
    M.cam(f.x, f.y + 40, 2.0, 900);
    await wait(700);
    // the crown falls; the face it borrowed goes back
    const crown = S.play('spark_gold', cr.x, cr.y, { scale: 1.4, loop: true, light: { c: 'gold', r: 240, i: 1 } });
    snd('ting', { rate: 0.6 });
    E.tween(crown, { y: un.y - 10, x: cr.x - 40 }, 900, 'in').then(() => { snd('clang', { vol: 0.6 }); S.kill(crown); S.play('spark_gold', cr.x - 40, un.y - 10, { scale: 1.6 }); });
    S.play('cracks_gold', f.x, f.y, { scale: 1.4 }); snd('shatter');
    await wait(1000);
    M.cam(un.x - 40, un.y - 180, 1.2, 800);
    // it comes apart into everything it was made of
    for (let k = 0; k < 6; k++) { S.play(k % 2 ? 'motes_gold' : 'motes_cyan', un.x - 80 + k * 30, un.y - 40 - k * 60, { scale: 1.6, light: { c: k % 2 ? 'gold' : 'white', r: 200, i: 0.6 } }); await wait(220); }
    snd('wind');
    await E.tween(un, { alpha: 0, glow: 0 }, 1200, 'in');
    un.hidden = true;
    M.cam(W / 2, H / 2 - 20, 1.02, 900);
    await wait(600);
  }

  // ---- the endings ---------------------------------------------------------------------------
  // the field beat: the one who pays stands in the light and goes out like a lantern
  async function fadeOut(id) {
    const a = S.actors[id], M = root.Moves; if (!a) return;
    const c = a.center();
    M.cam(c.x, c.y - 40, 1.7, 900);
    await wait(700);
    S.play('pillar_gold', a.x, a.y + 6, { ay: 1, scale: 1.3, light: { c: 'gold', r: 360, i: 1, floor: a.y } });
    snd('bell', { rate: 0.8 });
    a.glowColor = '#ffc04a'; E.tween(a, { glow: 0.6 }, 600);
    for (let k = 0; k < 4; k++) { S.play('motes_gold', a.x - 30 + k * 20, a.y - 40 - k * 50, { scale: 1.6, light: { c: 'gold', r: 200, i: 0.6 } }); await wait(260); }
    await E.tween(a, { alpha: 0, glow: 0 }, 1300, 'in');
    a.hidden = true;
  }
  // lines one by one on black (no narration voice; centred, serif)
  async function storyLines(lines, bg) {
    const shown = [];
    const l = layer((ctx, t) => {
      ctx.fillStyle = '#05040a'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      if (bg) bg(ctx, t);
      shown.forEach((w, i) => {
        const k = Math.min(1, (E.t - w.t0) / 700);
        ctx.globalAlpha = k * (w.dim ? 0.55 : 1); ctx.font = `italic 400 ${w.size || 44}px ${SERIF}`; ctx.textAlign = 'center';
        ctx.fillStyle = w.color || '#ece6f4';
        ctx.fillText(w.s, W / 2, H * 0.28 + i * 72);
        ctx.globalAlpha = 1;
      });
    });
    for (const w of lines) {
      if (w.clear) { shown.length = 0; await wait(300); continue; }
      shown.push(Object.assign({ t0: E.t }, w));
      await wait(w.hold || 1900);
    }
    await wait(1200);
    return l;
  }
  C.ending = async function (G, which) {
    C.skip = false;
    HUD.show.top = 0; HUD.show.turn = 0; HUD.show.cards = 0; HUD.show.menu = 0;
    G.skyform = false; (G.skyAuras || []).forEach(S.kill); G.skyAuras = [];
    E.tween(S.scr, { letterbox: 1 }, 500);
    // Skybreaker breaks
    const ro = S.actors.ronan, rc = ro.center();
    root.Moves.cam(rc.x, rc.y - 20, 1.8, 800);
    await wait(900);
    S.play('cracks_gold', rc.x + 30, rc.y - 20, { scale: 1.2 }); snd('shatter');
    S.flash('#ffffff', 1, 700); S.impactFrame(160, 1);
    E.tween(S.scr, { gold: 0, moon: 0 }, 1500);
    await wait(900);
    let l;
    if (which === 'unreturned') {
      await fadeOut('ronan');
      l = await storyLines([
        { s: 'Skybreaker breaks.' }, { s: 'Every return is undone.' },
        { s: 'In the courtyard, Ronan’s death becomes real.' },
        { s: 'The world forgets he was ever there.', color: '#ff9fbf' },
        { clear: true },
        { s: 'Lys finds a sword she cannot place.' },
        { s: 'She cries over it, and cannot say why.', color: '#8fe6ff', hold: 2600 },
      ]);
    } else {
      await fadeOut('selene');
      l = await storyLines([
        { s: 'Skybreaker breaks.' }, { s: 'Every return is undone.' },
        { s: 'Selene takes Ronan’s place.', color: '#e6d2ff' },
        { clear: true },
        { s: 'Ronan wakes in the courtyard, alive.' },
        { s: 'He remembers her.', color: '#ffd27a', hold: 2600 },
      ]);
    }
    drop(l);
    snd('bell');
    const card = layer((ctx, t) => {
      const k = Math.min(1, t / 900);
      ctx.fillStyle = '#05040a'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
      streak(ctx, H * 0.4, k * 0.8, `rgba(255,220,160,${0.9 * k})`);
      caText(ctx, which === 'unreturned' ? 'UNRETURNED' : 'REMEMBERED', W / 2, H * 0.4 - 14, 120, '#f4f0ff', { spread: 10 * (1 - k) + 2, alpha: k });
      const k2 = Math.min(1, Math.max(0, (t - 800) / 600));
      caText(ctx, 'THE END', W / 2, H * 0.4 + 86, 36, '#ffd27a', { font: CAPS, weight: 700, spread: 2, alpha: k2 });
    });
    await E.wait(1800);
    C.skip = false;
    return card;
  };
  C.drop = drop; C.layer = layer;
})(window);
