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
  // (every strip sits in one atlas, assets/units/portraits.png, made by tools/pack_portraits.py; a unit
  // missing from it falls back to its own file)
  let porAtlas = null;
  const atlas = () => porAtlas || (porAtlas = Promise.all([json('assets/units/portraits.json'), loadImage('assets/units/portraits.png')]).catch(() => [{}, null]));
  E.loadPortraits = async function (name, as) {
    try {
      const [map, sheet] = await atlas();
      let img = sheet, ox = 0, oy = 0;
      if (sheet && map[name]) [ox, oy] = map[name]; else img = await loadImage('assets/units/' + name + '_por.png');
      const cut = (x, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(img, ox + x, oy, w, h, 0, 0, w, h); return c; };
      const k = as || name;
      E.img['por_' + k + '_card'] = cut(0, 110, 110); E.img['por_' + k + '_turn'] = cut(110, 92, 75); E.img['por_' + k + '_panel'] = cut(202, 81, 72);
    } catch (e) { console.warn('missing portrait', name); }
  };

  E.PLATES = ['ruins', 'archive', 'throne', 'moon', 'depths', 'emberfall', 'marsh', 'abbey', 'vesper', 'steppe', 'frontier', 'jungle', 'crown', 'isles', 'worldsend'];
  E.load = async function (onProgress) {
    const list = [];
    const add = (key, src) => list.push([key, src]);
    // the places: every plate is painted in code (tools/make_plate7.py, make_plate8a.py, make_plate8b.py)
    // (only the wide plates are drawn; the 1672-wide ones are their middles, kept in the repository)
    for (const n of E.PLATES) add('bg_' + n + '_wide', 'assets/bg/' + n + '_wide.png');
    add('bg_wide', 'assets/bg/courtyard_wide.png');
    // the kingdom map under the journey screen (tools/make_kingdom.py) and its places and road
    add('kingdom', 'assets/bg/kingdom.png');
    json('assets/bg/kingdom.json').then(k => { E.kingdom = k; }, () => console.warn('missing asset', 'assets/bg/kingdom.json'));
    // loose props (tools/forge/props.py): swords set down or thrown, halos, the throne, the book, rubble.
    // The characters themselves are the forge's units (assets/units), loaded below
    for (const n of ['varric_weapon', 'varric_weapon_p2', 'varric_weapon_iron', 'varric_weapon_mask', 'ronan_weapon', 'ronan_weapon_skybreaker', 'guardian_halo']) add('ch_' + n, 'assets/chars/' + n + '.png');
    for (const n of ['collector_halo', 'collector_throne']) add('ch_' + n, 'assets/chars/act4/' + n + '.png');
    add('ch_archivist_book', 'assets/chars/act3/archivist_book.png');
    for (const f of ['boss_panel', 'menu_panel', 'menu_highlight', 'menu_arrow', 'info_panel', 'card_panel', 'bar_hp_full', 'bar_sp_full',
      'bar_track', 'pip_dim', 'pip_full', 'pip_empty', 'timeline', 'context_panel', 'icon_attack', 'icon_skills', 'icon_techniques',
      'icon_items', 'icon_defend', 'icon_skybreaker', 'lunge_art']) add('ui_' + f, 'assets/ui/' + f + '.png');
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
    // (an entry with glow: false has no additive layer: tools/pack_vfx.py's dust)
    for (const k of Object.keys(fxm)) { add('fx_' + k, 'assets/fx/' + k + '.png'); if (fxm[k].glow !== false) add('fxg_' + k, 'assets/fx/' + k + '_glow.png'); }
    // the skill icons (tools/pack_vfx.py): one atlas, a row per icon and a column per colour family;
    // and the mission hints (assets/ui/hints, js/hints.js), drawn as E.img['hint_' + tag]
    add('icons_skills', 'assets/icons/skills.png');
    try { E.iconm = await json('assets/icons/skills.json'); } catch (e) { E.iconm = null; }
    // (the hints are one strip, assets/ui/hints.png, a 32 px square per tag in Hints.TAGS order)
    add('hints_atlas', 'assets/ui/hints.png');
    // the author's interface kit, one atlas (tools/pack_ui.py): frames, bars, buttons, the divider, the torch
    add('ui_kit', 'assets/ui/kit.png');
    try { E.kitm = await json('assets/ui/kit.json'); } catch (e) { E.kitm = null; }
    let done = 0;
    await Promise.all(list.map(async ([k, src]) => {
      try { E.img[k] = await loadImage(src); } catch (e) { console.warn('missing asset', src); }
      done++; onProgress && onProgress(done / list.length);
    }));
    const ha = E.img.hints_atlas;
    if (ha) ((root.Hints && root.Hints.TAGS) || []).forEach((t, i) => {
      const c = document.createElement('canvas'); c.width = c.height = ha.height;
      c.getContext('2d').drawImage(ha, i * ha.height, 0, ha.height, ha.height, 0, 0, ha.height, ha.height); E.img['hint_' + t] = c;
    });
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
    // a press ends anywhere (the journey map pans by drag and taps on release)
    const up = ev => { if (!I.held) return; I.held = false; I.emit('up', toCanvas(ev), ev); };
    E.cv.addEventListener('pointerdown', () => { I.held = true; });
    window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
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
  // every effect sits in one file (assets/sfx/pack.mp3) and every battle voice in another: both are cut
  // into separate buffers on load, so a name plays as before. The single files stay as a fallback.
  const slice = (buf, start, dur) => {
    const a = Math.max(0, Math.floor((start - 0.02) * buf.sampleRate)), n = Math.min(buf.length - a, Math.ceil((dur + 0.05) * buf.sampleRate));
    const out = A.ctx.createBuffer(buf.numberOfChannels, n, buf.sampleRate);
    for (let c = 0; c < buf.numberOfChannels; c++) out.copyToChannel(buf.getChannelData(c).subarray(a, a + n), c);
    return out;
  };
  const getBuf = async url => { const r = await fetch(url); if (!r.ok) throw new Error(url); return A.ctx.decodeAudioData(await r.arrayBuffer()); };
  const getJson = async url => { const r = await fetch(url); if (!r.ok) throw new Error(url); return r.json(); };
  async function sprite(base, into) {
    const [map, buf] = await Promise.all([getJson(base + '.json'), getBuf(base + '.mp3')]);
    for (const [name, takes] of Object.entries(map)) into(name, takes.map(t => slice(buf, t[0], t[1])));
  }
  A.voices = {};
  A.load = async function () {
    try { A.ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
    A.master = A.ctx.createGain(); A.master.connect(A.ctx.destination);
    A.mus = A.ctx.createGain(); A.mus.connect(A.master);
    A.fxg = A.ctx.createGain(); A.fxg.connect(A.master);
    A.vog = A.ctx.createGain(); A.vog.connect(A.master);
    A.setVol();
    let packed = false;
    try { await sprite('assets/sfx/pack', (n, bs) => { A.buf[n] = bs[0]; if (bs.length > 1) A.alts[n] = bs; }); packed = true; } catch (e) {}
    sprite('assets/voice/voice', (n, bs) => { A.voices[n] = bs; }).catch(() => {});
    await Promise.all((packed ? LOOPS : SFX.concat(LOOPS)).map(async n => {
      try {
        // mp3 first: every browser plays it (the published build carries only the mp3s)
        A.buf[n] = await getBuf('assets/sfx/' + n + '.mp3');
      } catch (e) {
        try { A.buf[n] = await getBuf('assets/sfx/' + n + '.ogg'); } catch (e2) {}
      }
    }));
  };
  A.alts = {};
  // the long music tracks stream from their files (decoded, each would hold ~70 MB on a phone)
  A.TRACKS = { awakening: 'assets/music/awakening.mp3', warfare: 'assets/music/warfare.mp3', commander: 'assets/music/commander.mp3', deep: 'assets/music/deep.mp3' };
  A.els = {};
  function stream(name) {
    let e = A.els[name];
    if (!e) {
      const el = new Audio(A.TRACKS[name]); el.loop = true; el.preload = 'auto';
      let node = null; try { node = A.ctx.createMediaElementSource(el); } catch (x) {}
      e = A.els[name] = { el, node };
    }
    const g = A.ctx.createGain(); g.gain.value = 0;
    if (e.node) { try { e.node.disconnect(); } catch (x) {} e.node.connect(g); g.connect(A.mus); }
    else e.el.volume = Math.min(1, A.vol.music * A.vol.master);
    e.el.currentTime = 0;
    const p = e.el.play(); if (p && p.catch) p.catch(() => {});
    const h = { g, el: e.el, src: { stop() { if (e.cur === h) e.el.pause(); } } };
    return (e.cur = h);
  }
  // a battle voice: one actor per character. A character never talks over themself, and a line is
  // skipped while two others are already speaking.
  A.speaking = {};
  A.voice = function (who, cue, opt) {
    opt = opt || {};
    const takes = A.voices[who + '.' + cue];
    if (!A.ctx || !takes || !takes.length) return false;
    const now = A.ctx.currentTime;
    if (A.speaking[who] > now) return false;
    if (Object.values(A.speaking).filter(t => t > now).length >= 2) return false;
    if (opt.chance != null && Math.random() > opt.chance) return false;
    let i = Math.floor(Math.random() * takes.length);
    const last = A.speaking[who + ':' + cue];
    if (takes.length > 1 && i === last) i = (i + 1) % takes.length;
    A.speaking[who + ':' + cue] = i;
    const src = A.ctx.createBufferSource(); src.buffer = takes[i];
    const g = A.ctx.createGain(); g.gain.value = opt.vol == null ? 0.9 : opt.vol;
    src.connect(g); g.connect(A.vog); src.start(0);
    A.speaking[who] = now + takes[i].duration - 0.08;
    return true;
  };
  A.setVol = function () {
    if (!A.ctx) return;
    A.master.gain.value = A.vol.master; A.mus.gain.value = A.vol.music; A.fxg.gain.value = A.vol.sfx;
    if (A.vog) A.vog.gain.value = A.vol.voice == null ? A.vol.sfx : A.vol.voice;
  };
  A.unlock = function () {
    if (A.ctx && A.ctx.state === 'suspended') A.ctx.resume();
    // a streamed track the browser held back until the first touch
    if (A.music && A.music.h.el && A.music.h.el.paused) { const p = A.music.h.el.play(); if (p && p.catch) p.catch(() => {}); }
  };
  A.play = function (name, opt) {
    opt = opt || {};
    if (!A.ctx || !A.buf[name]) return null;
    const alts = !opt.loop && A.alts[name];
    const src = A.ctx.createBufferSource(); src.buffer = alts ? alts[Math.floor(Math.random() * alts.length)] : A.buf[name];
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
    const h = A.TRACKS[name] ? stream(name) : A.play(name, { loop: true, music: true, vol: 0 });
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
