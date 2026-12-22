/* Close shots for the cutscenes: large pictures of the characters (assets/shots, filmed from the same 3D
 * figures the fights use, tools/atelier/shots.py) over the painted lands, cut together like a film.
 * A shot: { bg, bx, by, bz, drift, dark, tint, ms, at: [layers], line, title, snd, shake, embers, fast, run }
 *   a layer: { s: picture, x, y (its bottom middle on the screen), k (screen px per art px), dx, dy (drift in
 *   px over the shot), seq (play its frames once over this many ms; else they loop), fps, tint, flip, from } */
(function (root) {
  'use strict';
  const E = root.E, C = root.Cine, W = E.W, H = E.H, SH = root.Shots = {};
  const store = {}, soft = {};
  SH.has = n => !!(store[n] && store[n].im);
  SH.load = names => Promise.all(names.map(n => store[n] ? store[n].p : (store[n] = {}).p = Promise.all([
    fetch('assets/shots/' + n + '.json').then(r => r.json()),
    new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = 'assets/shots/' + n + '.png'; })])
    .then(([m, im]) => { store[n].w = m[0]; store[n].h = m[1]; store[n].n = m[2]; store[n].im = im; }).catch(() => { delete store[n]; })));
  const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  // the land behind, out of focus: shrunk and drawn large again (no canvas filters: phones lack them)
  function land(key) {
    const im = E.img['bg_' + key + '_wide'] || E.img['bg_' + key] || E.img.bg_wide || E.img.bg; if (!im) return null;
    if (!soft[key] || soft[key].im !== im) { const c = canvas(Math.round(im.width / 5), Math.round(im.height / 5)), x = c.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height); soft[key] = { im, c }; }
    return soft[key].c;
  }
  function dye(s, tint) { const c = canvas(s.im.width, s.im.height), x = c.getContext('2d'); x.drawImage(s.im, 0, 0); x.globalCompositeOperation = 'source-atop'; x.fillStyle = tint; x.fillRect(0, 0, c.width, c.height); return c; }
  const ease = k => 1 - Math.pow(1 - k, 3);
  function draw(ctx, d, t) {
    const k = Math.min(1, t / d.ms), X0 = -E.OX, FW = W + 2 * E.OX;
    ctx.save();
    if (d.shake) { const q = d.shake * 16 * Math.max(0, 1 - t / 700); ctx.translate((Math.random() - 0.5) * q, (Math.random() - 0.5) * q); }
    ctx.fillStyle = '#07050e'; ctx.fillRect(X0 - 20, -20, FW + 40, H + 40);
    const b = d.bg && land(d.bg);
    if (b) { const z = (d.bz || 1.7) * Math.max(FW / b.width, H / b.height), w = b.width * z, h = b.height * z, px = (d.bx == null ? 0.5 : d.bx), py = (d.by == null ? 0.6 : d.by);
      ctx.imageSmoothingEnabled = true; ctx.drawImage(b, X0 - (w - FW) * px - (d.drift || 0) * 0.3 * (k - 0.5), -(h - H) * py, w, h); }
    ctx.fillStyle = `rgba(7,5,16,${d.dark == null ? 0.3 : d.dark})`; ctx.fillRect(X0 - 20, -20, FW + 40, H + 40);
    if (d.fast) { ctx.fillStyle = d.fastCol || 'rgba(255,220,190,0.16)'; for (let i = 0; i < 34; i++) { const u = (i * 0.618 + t / 420 * (0.7 + (i % 5) * 0.12)) % 1; ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(d.fast); ctx.fillRect(1500 - u * 3000, -900 + (i * 137) % 1800, 260 + (i % 4) * 120, 3 + i % 4); ctx.restore(); } }
    ctx.imageSmoothingEnabled = false;
    for (const l of d.at) {
      if (l.u) { const u = E.units[l.u], im = E.img['unit_' + l.u]; if (!u || !im) continue; const fr = u.frames[u.clips.idle[Math.floor(t / 125) % u.clips.idle.length]];
        if (!l._u) l._u = dye({ im }, l.tint || 'rgba(0,0,0,0)'); const z = l.k; ctx.save(); ctx.translate(Math.round(l.x + (l.dx || 0) * (k - 0.5)), Math.round(l.y + (l.dy || 0) * (k - 0.5))); if (l.flip) ctx.scale(-1, 1); ctx.globalAlpha = Math.min(1, t / (l.fade || 1));
        ctx.drawImage(l._u, fr[0], fr[1], fr[2], fr[3], fr[4] * z, fr[5] * z, fr[2] * z, fr[3] * z); ctx.restore(); continue; }
      const s = store[l.s]; if (!s || !s.im) continue; const age = t - (l.from || 0); if (age < 0) continue;
      const im = l.tint ? (l._c = l._c || dye(s, l.tint)) : s.im, z = l.k || 3;
      const f = l.f != null ? l.f : l.seq ? Math.min(s.n - 1, Math.floor(age / l.seq * s.n)) : Math.floor(age / 1000 * (l.fps || 5) + (l.off || 0)) % s.n;
      const q = l.slam ? 1 - ease(Math.min(1, age / l.slam)) : 0, x = l.x + (l.dx || 0) * (k - 0.5) + q * (l.sx || 0), y = l.y + (l.dy || 0) * (k - 0.5) + q * (l.sy || 0) + (l.bob ? Math.abs(Math.sin(age / l.bob)) * -10 : 0);
      ctx.save(); ctx.globalAlpha = Math.min(1, age / (l.fade || 1)); ctx.translate(Math.round(x), Math.round(y)); if (l.flip) ctx.scale(-1, 1);
      ctx.drawImage(im, f * s.w, 0, s.w, s.h, -s.w * z / 2, -s.h * z, s.w * z, s.h * z); ctx.restore();
    }
    if (d.embers) { ctx.fillStyle = d.embers; for (let i = 0; i < 26; i++) { const u = (i * 0.37 + t / (5200 + i * 130)) % 1, sz = 3 + (i % 3) * 3; ctx.globalAlpha = Math.sin(u * Math.PI) * 0.8; ctx.fillRect(Math.round((X0 + ((i * 0.618) % 1) * FW + Math.sin(t / 900 + i) * 30) / 3) * 3, Math.round((H - u * H * 1.1) / 3) * 3, sz, sz); } ctx.globalAlpha = 1; }
    if (d.wash) { ctx.fillStyle = d.wash; ctx.fillRect(X0 - 20, -20, FW + 40, H + 40); }
    ctx.restore();
    const bar = d.slit || 70; ctx.fillStyle = '#000'; ctx.fillRect(X0, 0, FW, bar); ctx.fillRect(X0, H - bar, FW, bar);
    if (d.title && d.bg && (d.title.y || H * 0.8) > H * 0.6) { const g = ctx.createLinearGradient(0, H * 0.58, 0, H - 70); g.addColorStop(0, 'rgba(4,2,10,0)'); g.addColorStop(1, 'rgba(4,2,10,0.92)'); ctx.fillStyle = g; ctx.fillRect(X0, H * 0.58, FW, H * 0.42 - 70); }
    if (d.title) { const a = Math.min(1, t / 500) * Math.min(1, Math.max(0, (d.ms - t) / 400)), T = d.title;
      C.caText(ctx, T.text, T.x == null ? W / 2 : T.x, T.y || H * 0.8, T.size || 64, T.color || '#fff1d8', { font: 'Cinzel', weight: 800, spread: 0, alpha: a, align: T.align || 'center', glow: 'rgba(0,0,0,0.9)' });
      if (T.sub) C.caText(ctx, T.sub, T.x == null ? W / 2 : T.x, (T.y || H * 0.8) + (T.size || 64) * 0.55 + 30, 36, '#d9cfe2', { font: 'Cinzel', weight: 700, spread: 0, alpha: a, align: T.align || 'center' }); }
    if (d.line) { const L = d.line, a = Math.min(1, Math.max(0, t - (L.from || 300)) / 350), x = L.x == null ? X0 + 90 : L.x, y = L.y || H * 0.42;
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = L.hex || '#ffd27a'; ctx.fillRect(x - 24, y - 56, 5, 50 + (L.lh || 78) * L.text.length); ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.shadowColor = '#000'; ctx.shadowBlur = 14; ctx.font = '700 28px Cinzel, serif'; ctx.fillText(L.who.toUpperCase(), x, y - 34);
      ctx.font = `italic 600 ${L.size || 72}px "Playfair Display", Georgia, serif`; ctx.fillStyle = '#fff8ee'; L.text.forEach((s, i) => ctx.fillText(s, x, y + 34 + i * (L.lh || 78))); ctx.restore(); }
  }
  const ALT = { gasp: ['gasp', 'whoa', 'hurt'], no: ['no', 'angry', 'gasp'] };
  function speak(id, what) { for (const c of ALT[what] || [what]) if (E.audio.voices && E.audio.voices[id + '.' + c]) return E.audio.voice(id, c, {}); }
  // plays shots one after another, a straight cut between them; a tap (C.skip) ends the lot
  SH.play = async function (list) {
    await SH.load([...new Set([].concat(...list.map(d => d.at.filter(l => l.s).map(l => l.s))))]);
    list = list.filter(d => !d.at.length || d.at.some(l => l.u ? E.units[l.u] : SH.has(l.s)));
    let cur = null, t0 = 0; const layer = C.layer(ctx => { if (cur) draw(ctx, cur, E.realT - t0); });
    try {
      for (const d of list) {
        if (C.skip) break;
        cur = d; t0 = E.realT;
        for (const s of d.snd || []) setTimeout(() => { if (!C.skip && cur === d) (s[2] ? speak(s[2], s[0]) : E.audio.play(s[0], { vol: s[3] || 0.7, rate: s[4] || 1 })); }, s[1] || 0);
        while (!C.skip && E.realT - t0 < d.ms) await new Promise(r => setTimeout(r, 30));
      }
    } finally { C.drop(layer); }
  };

  // ======================================================================================
  // Chapter One's shots. The pictures tell it; the one spoken line is the author's.
  // ======================================================================================
  const L = () => -E.OX, R = () => W + E.OX, WARM = '#ffb066', CY = '#8fe6ff';
  SH.road = lead => [
    { bg: 'frontier', bz: 1.15, by: 0.5, ms: 2600, dark: 0.35, drift: 160, embers: WARM, snd: [['bell', 0]], title: { text: 'The Forgotten Courtyard', sub: 'Chapter One', y: H * 0.46, size: 84 }, at: [] },
    { bg: 'frontier', bz: 2.2, bx: 0.7, ms: 1700, dark: 0.35, snd: [['whoosh', 200]], at: [{ s: 'bandit', x: W / 2 + 40, y: H, k: 3, dx: -50, flip: 1 }] },
    { bg: 'frontier', bz: 2, bx: 0.3, ms: 1400, dark: 0.2, fast: -0.12, snd: [['dash', 0], ['attack', 150, lead]], at: [{ s: lead + '_stand', x: W / 2, y: H + 10, k: 3, slam: 320, sx: -600, dx: 40 }] },
  ];
  SH.expedition = lead => [
    { bg: 'frontier', bz: 2.2, bx: 0.6, ms: 2400, dark: 0.2, drift: 40, title: { text: 'The Expedition Forms', y: H * 0.82, size: 58 }, at: [{ s: 'vet_face', x: W / 2, y: H, k: 3, dx: 40 }] },
    { bg: 'frontier', bz: 2.2, bx: 0.3, ms: 1500, dark: 0.2, drift: -40, snd: [['yes', 100, lead]], at: [{ s: lead + '_face', x: W / 2 + 60, y: H, k: 3, dx: -30 }] },
    { bg: 'frontier', bz: 1.8, bx: 0.5, ms: 1700, dark: 0.15, fast: 0.12, snd: [['whoosh', 200]], at: [{ s: 'vet_stand', x: W / 2 + 60, y: H + 10, k: 3, slam: 320, sx: -500, dx: 40 }] },
  ];
  SH.knight = lead => [
    { bg: 'courtyard', bz: 1.5, by: 0.7, ms: 3400, drift: 120, embers: WARM, snd: [['wind', 0, 0, 0.6]], title: { text: 'The Battlefield', sub: 'Abandoned for centuries. The fighting ended minutes ago.', y: 200 },
      at: [{ s: 'knight_bow', x: W / 2 + 160, y: 800, k: 1.6, dx: -30, tint: 'rgba(16,8,28,0.3)' }, { s: 'squire', x: W / 2 - 420, y: 1010, k: 3, dx: -110, tint: 'rgba(8,5,18,0.72)' }, { s: 'fallen', x: R() - 300, y: H + 150, k: 3.4, dx: -190, flip: 1, tint: 'rgba(6,4,14,0.86)' }] },
    { bg: 'courtyard', bz: 2.2, bx: 0.6, ms: 2300, drift: 60, embers: WARM, snd: [['clang', 900, 0, 0.35, 0.6]], at: [{ s: 'knight_bow', x: W / 2 + 60, y: H - 40, k: 3, dx: -50 }] },
    { bg: 'courtyard', bz: 2.6, bx: 0.3, ms: 1500, drift: -50, snd: [['gasp', 250, lead]], at: [{ s: lead + '_shock', x: W / 2 + 80, y: H, k: 3, dx: 36 }] },
    { bg: 'courtyard', bz: 2.8, bx: 0.7, ms: 2200, embers: WARM, at: [{ s: 'knight_rise', x: W / 2, y: H, k: 3, seq: 1500, dx: 18 }] },
    { bg: 'courtyard', bz: 3.2, bx: 0.7, ms: 4200, dark: 0.45, embers: CY, at: [{ s: 'knight_ask', x: R() - 640, y: H, k: 3, dx: -36 }], line: { who: 'Wounded knight', text: ['Did we win?'], hex: CY, from: 700, size: 88 } },
    { bg: 'courtyard', bz: 2.6, bx: 0.3, ms: 1700, drift: -40, at: [{ s: lead + '_face', x: W / 2 + 80, y: H, k: 3, dx: 30 }] },
  ];
  SH.soldiers = lead => [
    { bg: 'courtyard', bz: 3, by: 0.95, ms: 1800, shake: 0.5, snd: [0, 450, 900, 1350].map(t => ['boom', t, 0, 0.5, 0.75]), at: [{ s: 'march_feet', x: W / 2 - 520, y: H - 20, k: 3, fps: 6, off: 2, dx: 160 }, { s: 'march_feet', x: W / 2 + 330, y: H + 20, k: 3.4, fps: 6, dx: 220 }] },
    { bg: 'courtyard', bz: 1.8, ms: 2400, drift: -90, snd: [0, 450, 900, 1350, 1800].map(t => ['boom', t, 0, 0.45, 0.75]), title: { text: 'The Royal Soldiers', y: H * 0.82, size: 62 },
      at: [0, 1, 2, 3, 4].map(i => ({ s: 'march', x: L() + 160 + i * (R() - L()) / 5, y: 800, k: 2, fps: 6, off: i, dx: 90, tint: 'rgba(12,10,40,0.45)' })).concat([0, 1, 2, 3].map(i => ({ s: 'march', x: L() + 260 + i * (R() - L()) / 4, y: H + 20, k: 3, fps: 6, off: i + 1, dx: 170 }))) },
    { bg: 'courtyard', bz: 2.4, bx: 0.8, ms: 1700, snd: [['whoosh', 500]], at: [{ s: 'inq_point', x: W / 2 + 40, y: H, k: 3, seq: 900, flip: 1, dx: -40 }] },
    { bg: 'courtyard', bz: 3.4, ms: 1100, dark: 0.5, slit: 260, at: [{ s: 'inq_eyes', x: W / 2, y: H / 2 + 310, k: 3.8, dx: 50, flip: 1 }] },
    { bg: 'courtyard', bz: 2.6, bx: 0.4, ms: 1700, snd: [['thud', 0, 0, 0.4]], at: [{ s: 'vet_face', x: W / 2 + 60, y: H, k: 3, dx: 40 }] },
    { bg: 'courtyard', bz: 2, bx: 0.4, ms: 1900, shake: 0.5, fast: 0.25, snd: [['clang', 150], ['dash', 0]], at: [{ s: 'knight_bow', x: L() + 420, y: H + 30, k: 2.2, tint: 'rgba(10,6,22,0.6)' }, { s: 'vet_stand', x: W / 2 + 200, y: H + 10, k: 3, slam: 420, sx: -700, dx: 30 }] },
    { bg: 'courtyard', bz: 2.2, bx: 0.3, ms: 1500, fast: -0.15, snd: [['no', 100, lead], ['slash', 0]], at: [{ s: lead + '_stand', x: W / 2, y: H + 10, k: 3, slam: 320, sx: -500, dx: 40 }] },
  ];
  SH.varric = lead => [
    { bg: 'courtyard', bz: 1.8, ms: 1700, drift: -80, shake: 0.3, snd: [0, 420, 840, 1260].map(t => ['boom', t, 0, 0.45, 0.8]), at: [0, 1, 2, 3].map(i => ({ s: 'march', x: L() + 260 + i * (R() - L()) / 4, y: H + 20, k: 3, fps: 8, off: i, dx: 200, flip: 1 })) },
    { bg: 'courtyard', bz: 2.5, bx: 0.3, ms: 1200, snd: [['gasp', 100, lead]], at: [{ s: lead + '_shock', x: W / 2 + 40, y: H, k: 3, dx: 30 }] },
    { bg: 'courtyard', bz: 1.8, by: 0, ms: 1300, dark: 0.35, fast: 1.25, fastCol: 'rgba(255,90,110,0.25)', snd: [['riser', 0], ['whoosh', 500]], at: [{ s: 'varric_fall', x: W / 2 + 60, y: H + 10, k: 3, slam: 1300, sx: 500, sy: -900 }] },
    { bg: 'courtyard', bz: 2, by: 1, ms: 2100, shake: 2.2, embers: '#ff6a5a', snd: [['impact_big', 0], ['boom', 0], ['shatter', 90]], at: [{ s: 'march', x: L() + 200, y: H + 10, k: 2.6, f: 0, slam: 900, sx: 460, sy: 160, tint: 'rgba(12,10,40,0.4)' }, { s: 'march', x: R() - 180, y: H + 10, k: 2.6, f: 2, flip: 1, slam: 900, sx: -460, sy: 160, tint: 'rgba(12,10,40,0.4)' }, { s: 'varric_land', x: W / 2, y: H + 20, k: 3 }] },
    { bg: 'courtyard', bz: 2.8, bx: 0.6, ms: 2300, dark: 0.45, embers: '#ff6a5a', at: [{ s: 'varric_rise', x: W / 2 - 140, y: H, k: 3, seq: 1500, dx: 24 }] },
    { bg: 'courtyard', bz: 3.4, ms: 1300, dark: 0.6, slit: 260, snd: [['taunt', 100, 'varric']], at: [{ s: 'varric_eyes', x: W / 2, y: H / 2 + 310, k: 3.8, dx: -40 }] },
    { bg: 'courtyard', bz: 1.7, bx: 0.6, ms: 3000, dark: 0.3, embers: '#ff6a5a', title: { text: String(root.Battle.PARTY.varric.trueName || root.Battle.PARTY.varric.name).toUpperCase(), sub: 'THE RETURNER', x: L() + 90, y: H * 0.36, size: 130, align: 'left' }, at: [{ s: 'varric_rise', x: R() - 720, y: H, k: 3, f: 3, dx: -40 }] },
  ];
  // ---- the prologue: the author's own sentences, over the pictures --------------------------------
  const RUL = ['king_malrec', 'roderic', 'severin', 'echo_king', 'aldren', 'hespera', 'maren'];
  const say = (text, o) => Object.assign({ text, y: H * 0.8, size: 52 }, o || {});
  const rulers = (tint, dx) => RUL.map((u, i) => ({ u, k: i === 3 ? 2 : 1.6, x: L() + (i + 0.5) * (R() - L()) / 7, y: i === 3 ? 740 : 790 - Math.abs(i - 3) * 14, dx, flip: i > 3, tint }));
  SH.PROLOGUE_UNITS = RUL.concat(['unreturned']);
  SH.prologue = () => [
    { ms: 2300, dark: 1, at: [], title: say('A THOUSAND YEARS AGO', { y: H / 2, size: 64 }), snd: [['rumble', 0]] },
    { bg: 'steppe', bz: 3, by: 0.95, ms: 1700, shake: 0.4, snd: [0, 430, 860, 1290].map(t => ['boom', t, 0, 0.5, 0.75]), at: [{ s: 'march_feet', x: W / 2 - 480, y: H - 20, k: 3, fps: 6, off: 2, dx: 180, tint: 'rgba(120,50,10,0.25)' }, { s: 'march_feet', x: W / 2 + 380, y: H + 20, k: 3.4, fps: 6, dx: 220, tint: 'rgba(120,50,10,0.25)' }] },
    { bg: 'steppe', bz: 1.5, ms: 2800, drift: -110, embers: WARM, title: say('SEVEN GREAT CIVILIZATIONS', { size: 60 }), snd: [0, 430, 860, 1290, 1720, 2150].map(t => ['boom', t, 0, 0.45, 0.75]),
      at: [0, 1, 2, 3, 4, 5, 6].map(i => ({ s: 'march', x: L() + 90 + i * (R() - L()) / 7, y: 740, k: 1.5, fps: 6, off: i, dx: 60, tint: 'rgba(40,14,30,0.6)' })).concat([0, 1, 2, 3, 4].map(i => ({ s: 'march', x: L() + 150 + i * (R() - L()) / 5, y: H, k: 2.6, fps: 6, off: i + 1, dx: 140, tint: 'rgba(110,40,10,0.22)' }))) },
    { bg: 'moon', bz: 1.6, ms: 2600, dark: 0.62, shake: 1.2, embers: '#b49cff', title: say('THE UNRETURNED', { size: 92, color: '#e6dcff' }), snd: [['boom', 0], ['roar', 200, 'beast']], at: [{ u: 'unreturned', x: W / 2, y: H - 110, k: 2.5, dx: -30, flip: 1, tint: 'rgba(10,4,24,0.45)', fade: 500 }] },
    { bg: 'steppe', bz: 2.4, ms: 2600, dark: 0.3, fast: 0.2, embers: WARM, shake: 0.8, title: say('SEVENTEEN YEARS OF WAR', { size: 60 }), snd: [['crowd_roar', 0], ['clang', 300], ['slash', 800], ['clang', 1300], ['clang', 1800]], at: [{ s: 'march', x: L() + 240, y: H + 20, k: 3, fps: 9, dx: 260, tint: 'rgba(110,40,10,0.22)' }, { s: 'knight_reach', x: W / 2 + 240, y: H + 10, k: 3, dx: 120, slam: 500, sx: -500 }] },
    { bg: 'throne', bz: 1.3, ms: 2500, drift: 50, title: say('HUMANITY EVENTUALLY WON.'), snd: [['bell', 0]], at: rulers('rgba(8,5,16,0.55)', 30) },
    { bg: 'throne', bz: 1.3, ms: 2300, drift: -50, dark: 0.45, title: say('OR SO THE HISTORY BOOKS SAY.', { color: '#ffe2a8' }), snd: [['laugh', 200, 'rulers']], at: rulers('rgba(6,4,12,0.93)', -30) },
    { bg: 'steppe', bz: 2.2, ms: 3800, shake: 1, embers: '#ffd27a', wash: 'rgba(255,190,80,0.12)', title: say('THE SEVEN RULERS ABANDONED THEIR OWN ARMIES', { size: 44, y: H * 0.79, sub: 'Sealed beyond the known world, alongside the enemy' }), snd: [['shatter', 0], ['boom', 100], ['crowd_fall', 300]], at: [{ s: 'knight_reach', x: W / 2, y: H + 30, k: 3, dy: 40 }] },
    { ms: 2200, dark: 1, at: [], title: say('A THOUSAND YEARS LATER', { y: H / 2, size: 64 }) },
    { bg: 'worldsend', bz: 2.2, ms: 3600, embers: CY, title: say('SOMETHING IS BREAKING THE ANCIENT SEALS', { size: 46, sub: 'Forgotten warriors are returning' }), snd: [['crack', 0], ['crack', 600], ['shatter', 1200], ['thud', 1500]], at: [{ s: 'knight_rise', x: W / 2, y: H, k: 3, seq: 2600 }] },
    { bg: 'frontier', bz: 1.15, by: 0.5, ms: 2600, dark: 0.1, drift: 160, title: say('THE ADVENTURER\u2019S GATHERING', { sub: 'A small frontier town' }), snd: [['bell', 0]], at: [] },
  ].concat([['ronan', 'hey', 0.2], ['lys', 'hey', 0.5], ['baird', 'cheer', 0.8]].map(([id, cue, bx], i) => ({ bg: 'frontier', bz: 2.2, bx, ms: 1300, dark: 0.15, snd: [[cue, 100, id]], at: [{ s: id + '_face', x: W / 2 + (i - 1) * 180, y: H, k: 3, dx: 60 - 60 * i }] })));
  SH.hero = (id, name, why) => [
    { bg: 'frontier', bz: 2, bx: 0.3, ms: 1300, dark: 0.15, fast: -0.12, snd: [['dash', 0], ['attack', 150, id], ['slash_heavy', 250]], at: [{ s: id + '_stand', x: W / 2, y: H + 10, k: 3, slam: 320, sx: -600, dx: 40 }] },
    { bg: 'frontier', bz: 2.4, bx: 0.6, ms: 4200, dark: 0.3, embers: WARM, at: [{ s: id + '_face', x: L() + 520, y: H, k: 3, dx: 30 }], line: { who: name, text: why, x: L() + 960, y: H * 0.42, size: 46, hex: '#ffd27a', lh: 58 } },
  ];
  SH.LEADS = ['ronan', 'lys', 'baird'];
  SH.leadOf = G => { const p = G.st ? G.st.party : []; return p.find(id => SH.LEADS.includes(id)) || G.save.prog && G.save.prog.starter || 'ronan'; };
})(window);
