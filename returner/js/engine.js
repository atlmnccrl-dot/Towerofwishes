/* Engine core: canvas, assets, game clock, tweens/sequencing, input, audio. */
(function (root) {
  'use strict';
  const W = 1672, H = 941;          // the reference composition, 1:1
  const PAD = 300;                  // extra plate on each side (assets/bg/courtyard_wide.png)
  const E = root.E = { W, H, VW: W, OX: 0, PAD, t: 0, dt: 0, speed: 1, paused: false, img: {}, fx: {}, anims: {}, rigs: {}, snd: {} };

  // ---- canvas -------------------------------------------------------------
  E.init = function (canvas) {
    E.cv = canvas; canvas.width = W; canvas.height = H;
    E.ctx = canvas.getContext('2d');
    E.ctx.imageSmoothingEnabled = false;
    E.off = document.createElement('canvas'); E.off.width = 512; E.off.height = 512;
    E.octx = E.off.getContext('2d'); E.octx.imageSmoothingEnabled = false;
    // The canvas takes the screen's shape: height stays 941, width grows with the screen
    // (16:9 up to about 2.4:1). Game coordinates keep the reference's 1672 px in the middle;
    // E.OX is how far the screen reaches past them on each side.
    const fit = () => {
      const vw = window.innerWidth, vh = window.innerHeight;
      const VW = Math.round(Math.max(W, Math.min(W + 2 * PAD, H * vw / vh)) / 2) * 2;
      if (VW !== E.VW || canvas.width !== VW) { E.VW = VW; E.OX = (VW - W) / 2; canvas.width = VW; canvas.height = H; E.ctx.imageSmoothingEnabled = false; }
      const k = Math.min(vw / VW, vh / H);
      canvas.style.width = Math.floor(VW * k) + 'px'; canvas.style.height = Math.floor(H * k) + 'px';
      E.viewScale = k;
      // large interface: phones and other short screens (the canvas shows under ~600 css px tall)
      const pref = E.uiPref || 'auto';
      E.large = pref === 'large' || (pref === 'auto' && H * k < 600);
    };
    window.addEventListener('resize', fit); window.addEventListener('orientationchange', () => setTimeout(fit, 250)); fit();
    E.fit = fit;
  };

  // ---- assets ----------------------------------------------------------------
  function loadImage(src) {
    return new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error(src)); i.src = src; });
  }
  async function json(src) { const r = await fetch(src); return r.json(); }

  // ---- units (frame-animated characters baked by tools/forge): one atlas, one manifest and one
  // portrait strip each. Portraits of everyone load at the start (they are small); a unit's sheet
  // loads when a fight needs it.
  E.units = {}; E.unitIndex = [];
  const unitJobs = {};
  E.loadUnit = function (name) {
    if (unitJobs[name]) return unitJobs[name];
    return unitJobs[name] = (async () => {
      try {
        const bundled = E.unitBundle && E.unitBundle[name];
        const [man, img] = await Promise.all([bundled ? Promise.resolve(JSON.parse(JSON.stringify(bundled))) : json('assets/units/' + name + '.json'), loadImage('assets/units/' + name + '.png')]);
        // the forge's named points, under the names the older fights use (face, chest, grip, crown, lamp)
        if (!man.rigPoints && man.points) { const q = man.points; man.rigPoints = { face: q.eye || q.head, chest: q.chest, grip: q.hand, crown: q.head, lamp: q.tip, tip: q.tip }; }
        E.units[name] = man; E.img['unit_' + name] = img;
      } catch (e) { console.warn('missing unit', name); delete unitJobs[name]; }
    })();
  };
  E.loadUnits = names => Promise.all(names.filter(Boolean).map(E.loadUnit));
  // a portrait strip holds the card (110x110), the turn-order face (92x75) and the panel face (81x72)
  E.loadPortraits = async function (name, as) {
    try {
      const img = await loadImage('assets/units/' + name + '_por.png');
      const cut = (x, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(img, x, 0, w, h, 0, 0, w, h); return c; };
      const k = as || name;
      E.img['por_' + k + '_card'] = cut(0, 110, 110); E.img['por_' + k + '_turn'] = cut(110, 92, 75); E.img['por_' + k + '_panel'] = cut(202, 81, 72);
    } catch (e) { console.warn('missing portrait', name); }
  };

  E.load = async function (onProgress) {
    const list = [];
    const add = (key, src) => list.push([key, src]);
    add('bg', 'assets/bg/courtyard.png'); add('bg_wide', 'assets/bg/courtyard_wide.png');
    add('bg_ruins', 'assets/bg/ruins.png'); add('bg_ruins_wide', 'assets/bg/ruins_wide.png'); add('ch_guardian_halo', 'assets/chars/guardian_halo.png');
    for (const n of ['selene', 'guardian']) add('por_' + n + '_turn', 'assets/portraits/' + n + '_turn.png');
    add('por_selene_card', 'assets/portraits/selene_card.png'); add('por_guardian_panel', 'assets/portraits/guardian_panel.png');
    // Act III: the Hollow Archive and the Archivist
    add('bg_archive', 'assets/bg/archive.png'); add('bg_archive_wide', 'assets/bg/archive_wide.png');
    add('por_archivist_turn', 'assets/portraits/archivist_turn.png'); add('por_archivist_panel', 'assets/portraits/archivist_panel.png');
    for (const n of ['archivist_idle', 'archivist_body', 'archivist_weapon', 'archivist_book']) add('ch_' + n, 'assets/chars/act3/' + n + '.png');
    // the Archive's own (group fights)
    for (const k of ['page_wraith', 'ink_hound', 'chained_reader', 'bookbound_sentinel']) {
      add('ch_' + k + '_idle', 'assets/chars/act3/' + k + '_idle.png');
      add('por_' + k + '_turn', 'assets/portraits/' + k + '_turn.png'); add('por_' + k + '_panel', 'assets/portraits/' + k + '_panel.png');
    }
    // Act IV: the Moon-Throne, the Collector and his court; Varric fights beside the party
    add('bg_throne', 'assets/bg/throne.png'); add('bg_throne_wide', 'assets/bg/throne_wide.png');
    for (const n of ['collector_idle', 'collector_body', 'collector_halo', 'collector_throne']) add('ch_' + n, 'assets/chars/act4/' + n + '.png');
    add('por_collector_turn', 'assets/portraits/collector_turn.png'); add('por_collector_panel', 'assets/portraits/collector_panel.png');
    for (const k of ['lantern_bearer', 'moon_moth', 'hollow_knight', 'collector_mask']) {
      add('ch_' + k + '_idle', 'assets/chars/act4/' + k + '_idle.png');
      add('por_' + k + '_turn', 'assets/portraits/' + k + '_turn.png'); add('por_' + k + '_panel', 'assets/portraits/' + k + '_panel.png');
    }
    add('por_varric_card', 'assets/portraits/varric_card.png');
    // Act V: inside the Moon, the Unreturned
    add('bg_moon', 'assets/bg/moon.png'); add('bg_moon_wide', 'assets/bg/moon_wide.png');
    add('bg_depths', 'assets/bg/depths.png'); add('bg_depths_wide', 'assets/bg/depths_wide.png');
    for (const n of ['emberfall', 'marsh', 'abbey', 'vesper', 'steppe']) { add('bg_' + n, 'assets/bg/' + n + '.png'); add('bg_' + n + '_wide', 'assets/bg/' + n + '_wide.png'); }
    for (const n of ['unreturned_idle', 'unreturned_body', 'unreturned_p3_idle', 'unreturned_p3_body', 'unreturned_weapon']) add('ch_' + n, 'assets/chars/act5/' + n + '.png');
    add('por_unreturned_turn', 'assets/portraits/unreturned_turn.png'); add('por_unreturned_panel', 'assets/portraits/unreturned_panel.png');
    for (const n of ['guardian', 'ronan_b', 'lys_b', 'baird_b', 'selene']) { add('ch_' + n + '_idle', 'assets/chars/act2/' + n + '_idle.png'); add('ch_' + n + '_body', 'assets/chars/act2/' + n + '_body.png'); }
    for (const f of ['boss_panel', 'menu_panel', 'menu_highlight', 'menu_arrow', 'info_panel', 'card_panel', 'bar_hp_full', 'bar_sp_full',
      'bar_track', 'pip_dim', 'pip_full', 'pip_empty', 'timeline', 'context_panel', 'icon_attack', 'icon_skills', 'icon_techniques',
      'icon_items', 'icon_defend', 'icon_skybreaker', 'lunge_art']) add('ui_' + f, 'assets/ui/' + f + '.png');
    for (const n of ['ronan', 'lys', 'baird']) { add('por_' + n + '_card', 'assets/portraits/' + n + '_card.png'); add('por_' + n + '_turn', 'assets/portraits/' + n + '_turn.png'); }
    add('por_varric_turn', 'assets/portraits/varric_turn.png'); add('por_varric_panel', 'assets/portraits/varric_panel.png');
    for (const n of ['varric_idle', 'varric_p2_idle', 'ronan_idle', 'lys_idle', 'baird_idle', 'varric_weapon', 'varric_weapon_p2', 'varric_weapon_iron',
      'ronan_weapon', 'ronan_weapon_skybreaker', 'varric_weapon_mask', 'varric_body', 'ronan_body', 'lys_body', 'baird_body']) add('ch_' + n, 'assets/chars/' + n + '.png');
    for (let i = 0; i < 6; i++) add('rubble_' + i, 'assets/chars/rubble_' + i + '.png');
    for (const f of ['leaf', 'water', 'page']) add('amb_' + f, 'assets/fx/amb_' + f + '.png');
    const [fxm, anims, rigs, anims2, rigs2, anims3, rigs3, anims4, rigs4, anims5, rigs5] = await Promise.all([json('assets/fx/fx.json'), json('assets/chars/anims.json'), json('assets/chars/rigs.json'),
      json('assets/chars/act2/anims.json'), json('assets/chars/act2/rigs.json'), json('assets/chars/act3/anims.json'), json('assets/chars/act3/rigs.json'),
      json('assets/chars/act4/anims.json'), json('assets/chars/act4/rigs.json'), json('assets/chars/act5/anims.json'), json('assets/chars/act5/rigs.json')]);
    // Act II rigs: 'home' is where each stands in the second reference; the field is the mirror image
    // of that picture (Scene.mirror), so the logical home is mirrored too
    for (const k in rigs2) rigs2[k].home = [W - rigs2[k].home[0], rigs2[k].home[1]];
    if (rigs2.guardian) rigs2.guardian.front = rigs2.guardian.front || 230;   // heroes stop short of its claws
    // Act III: the Archive is laid out like the ruins (the same mirrored field); the Archivist stands
    // where the Guardian rose, on the far side of the water (logical coordinates)
    if (rigs3.archivist) { rigs3.archivist.home = [1176, 566]; rigs3.archivist.front = 110; }
    // where a hero stops in front of each (rig pixels from the foot, toward the party) and a default home
    const FRONT = { page_wraith: 70, ink_hound: 150, chained_reader: 40, bookbound_sentinel: 40 };
    for (const k in FRONT) if (rigs3[k]) { rigs3[k].front = FRONT[k]; rigs3[k].home = [1176, 566]; }
    // Act IV: the throne room is the same mirrored field; the Collector stands where the Archivist stood
    if (rigs4.collector) { rigs4.collector.home = [1190, 520]; rigs4.collector.front = 150; }
    const FRONT4 = { lantern_bearer: 50, moon_moth: 80, hollow_knight: 60, collector_mask: 30 };
    for (const k in FRONT4) if (rigs4[k]) { rigs4[k].front = FRONT4[k]; rigs4[k].home = [1176, 566]; }
    // Varric on the party's side (a guest): his own rig, a home among the heroes (logical, mirrored field)
    if (rigs.varric) rigs.varric_guest = Object.assign({}, rigs.varric, { home: [820, 596] });   // ahead of the party, nearest the enemy
    // Act V: the Unreturned stands on the pale sea where the Collector sat
    for (const k of ['unreturned', 'unreturned_p3']) if (rigs5[k]) { rigs5[k].home = [1190, 530]; rigs5[k].front = 130; }
    E.fxm = fxm; E.anims = Object.assign(anims, anims2, anims3, anims4, anims5); E.rigs = Object.assign(rigs, rigs2, rigs3, rigs4, rigs5);
    for (const k of Object.keys(fxm)) { add('fx_' + k, 'assets/fx/' + k + '.png'); add('fxg_' + k, 'assets/fx/' + k + '_glow.png'); }
    let done = 0;
    await Promise.all(list.map(async ([k, src]) => {
      try { E.img[k] = await loadImage(src); } catch (e) { console.warn('missing asset', src); }
      done++; onProgress && onProgress(done / list.length);
    }));
    // the units' index (who exists), everyone's portraits, and the party's own sheets
    try { const all = await json('assets/units/all.json'); E.unitIndex = all.index; E.unitBundle = all.units; }
    catch (e) { try { E.unitIndex = await json('assets/units/index.json'); } catch (e2) { E.unitIndex = []; } }
    await Promise.all(E.unitIndex.map(n => E.loadPortraits(n)));
    await E.loadUnits((E.unitCore || []).filter(n => E.unitIndex.includes(n)));
    await E.audio.load(onProgress);
  };

  // ---- clock + sequencing ------------------------------------------------------
  // Everything time-based runs on game time (E.t, ms) so speed settings and pauses apply.
  const waits = [];
  E.wait = function (ms) { return new Promise(res => waits.push({ at: E.t + ms * (E.seqScale || 1), res })); };
  E.frame = function () { return E.wait(1); };
  E.tweens = [];
  const EASE = {
    linear: t => t, in: t => t * t * t, out: t => 1 - Math.pow(1 - t, 3), inout: t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
    back: t => { const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
    expo: t => t === 1 ? 1 : 1 - Math.pow(2, -10 * t),
  };
  E.EASE = EASE;
  E.tween = function (obj, props, ms, ease) {
    ms = ms * (E.seqScale || 1);
    const from = {}; for (const k in props) from[k] = obj[k] || 0;
    // the newest tween owns a property: older tweens on the same object let go of it
    // (they still run to their end time, so code awaiting them keeps its timing)
    for (const tw of E.tweens) if (tw.obj === obj) for (const k in props) if (k in tw.props) { if (tw.props === props) continue; tw.props = Object.assign({}, tw.props); delete tw.props[k]; }
    return new Promise(res => E.tweens.push({ obj, props, from, t0: E.t, ms: Math.max(1, ms), ease: EASE[ease || 'inout'], res }));
  };
  function stepTweens() {
    for (let i = E.tweens.length - 1; i >= 0; i--) {
      const tw = E.tweens[i];
      const k = Math.min(1, (E.t - tw.t0) / tw.ms), e = tw.ease(k);
      for (const p in tw.props) tw.obj[p] = tw.from[p] + (tw.props[p] - tw.from[p]) * e;
      if (k >= 1) { E.tweens.splice(i, 1); tw.res(); }
    }
    for (let i = waits.length - 1; i >= 0; i--) if (E.t >= waits[i].at) { const w = waits.splice(i, 1)[0]; w.res(); }
  }

  // hit-stop: freezes game time briefly (impact weight)
  E.hitstop = 0;
  E.stop = function (ms) { E.hitstop = Math.max(E.hitstop, ms); };
  E.slowmo = 1;

  // ---- loop --------------------------------------------------------------------
  let last = 0;
  E.start = function (update, draw) {
    const tick = (now) => {
      const real = Math.min(50, now - (last || now)); last = now;
      requestAnimationFrame(tick);
      try {
        if (!E.paused) {
          if (E.hitstop > 0) { E.hitstop -= real; E.dt = 0; }
          else { E.dt = real * E.speed * E.slowmo; E.t += E.dt; stepTweens(); update(E.dt); }
        }
        E.realT = now;
        draw();
      } catch (e) { if (!E.errored) { E.errored = true; console.error(e); } }
    };
    requestAnimationFrame(tick);
  };

  // ---- input -------------------------------------------------------------------
  const I = E.input = { handlers: [], keys: {} };
  function toCanvas(ev) {
    const r = E.cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) / r.width * E.VW - E.OX, y: (ev.clientY - r.top) / r.height * H };   // game coordinates
  }
  E.bindInput = function () {
    E.cv.addEventListener('pointerdown', ev => { ev.preventDefault(); E.audio.unlock(); const p = toCanvas(ev); I.emit('down', p, ev); });
    E.cv.addEventListener('pointermove', ev => { const p = toCanvas(ev); I.mouse = p; I.emit('move', p, ev); });
    window.addEventListener('keydown', ev => {
      if (ev.repeat) return; E.audio.unlock(); I.keys[ev.key] = true; I.emit('key', ev.key, ev);
      if ([' ', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(ev.key)) ev.preventDefault();
    });
    window.addEventListener('keyup', ev => { I.keys[ev.key] = false; });
  };
  I.on = function (fn) { I.handlers.push(fn); return () => { I.handlers = I.handlers.filter(h => h !== fn); }; };
  I.emit = function (type, a, ev) { for (const h of I.handlers.slice()) if (h(type, a, ev) === true) break; };

  // ---- audio -------------------------------------------------------------------
  const A = E.audio = { ctx: null, buf: {}, vol: { master: 0.9, music: 0.55, sfx: 0.9 }, music: null };
  const SFX = ['slash', 'slash_heavy', 'clang', 'parry', 'impact', 'impact_big', 'whoosh', 'dash', 'magic', 'charge', 'shatter', 'crack',
    'heal', 'ward', 'ui_move', 'ui_ok', 'ui_back', 'thud', 'boom', 'rumble', 'ting', 'drone_hit', 'bell', 'wind', 'riser', 'blade_hum'];
  const LOOPS = ['amb_wind', 'music_p1', 'music_p2'];
  A.load = async function () {
    try { A.ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
    A.master = A.ctx.createGain(); A.master.connect(A.ctx.destination);
    A.mus = A.ctx.createGain(); A.mus.connect(A.master);
    A.fxg = A.ctx.createGain(); A.fxg.connect(A.master);
    A.setVol();
    await Promise.all(SFX.concat(LOOPS).map(async n => {
      try {
        const r = await fetch('assets/sfx/' + n + '.ogg');
        if (!r.ok) return;
        A.buf[n] = await A.ctx.decodeAudioData(await r.arrayBuffer());
      } catch (e) { /* Safari without ogg: try mp3 */
        try { const r = await fetch('assets/sfx/' + n + '.mp3'); if (r.ok) A.buf[n] = await A.ctx.decodeAudioData(await r.arrayBuffer()); } catch (e2) {}
      }
    }));
  };
  A.setVol = function () {
    if (!A.ctx) return;
    A.master.gain.value = A.vol.master; A.mus.gain.value = A.vol.music; A.fxg.gain.value = A.vol.sfx;
  };
  A.unlock = function () { if (A.ctx && A.ctx.state === 'suspended') A.ctx.resume(); };
  A.play = function (name, opt) {
    opt = opt || {};
    if (!A.ctx || !A.buf[name]) return null;
    const src = A.ctx.createBufferSource(); src.buffer = A.buf[name];
    src.playbackRate.value = (opt.rate || 1) * (opt.vary ? 1 + (Math.random() - 0.5) * opt.vary : 1);
    const g = A.ctx.createGain(); g.gain.value = opt.vol == null ? 1 : opt.vol;
    let node = g;
    if (opt.pan && A.ctx.createStereoPanner) { const p = A.ctx.createStereoPanner(); p.pan.value = opt.pan; g.connect(p); node = p; }
    src.connect(g); node.connect(opt.music ? A.mus : A.fxg);
    src.loop = !!opt.loop; src.start(0, opt.offset || 0);
    return { src, g };
  };
  A.playMusic = function (name, fade) {
    if (!A.ctx) return;
    if (A.music && A.music.name === name) return;
    A.stopMusic(fade || 800);
    const h = A.play(name, { loop: true, music: true, vol: 0 });
    if (!h) return;
    h.g.gain.linearRampToValueAtTime(0, A.ctx.currentTime);
    h.g.gain.linearRampToValueAtTime(1, A.ctx.currentTime + (fade || 800) / 1000);
    A.music = { name, h };
  };
  A.stopMusic = function (fade) {
    if (!A.music || !A.ctx) return;
    const h = A.music.h, t = A.ctx.currentTime;
    h.g.gain.cancelScheduledValues(t); h.g.gain.setValueAtTime(h.g.gain.value, t);
    h.g.gain.linearRampToValueAtTime(0, t + (fade || 600) / 1000);
    setTimeout(() => { try { h.src.stop(); } catch (e) {} }, (fade || 600) + 50);
    A.music = null;
  };
  A.ambient = function (name, vol) {
    if (!A.ctx || A.amb) return;
    A.amb = A.play(name, { loop: true, vol: vol || 0.5 });
  };
})(window);
