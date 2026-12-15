/* Living backdrops: weather and depth over the painted plates.
   Each land has a recipe: particles behind the fighters (small, slow, drawn with the plate) and in
   front of them (larger, quicker, moving more than the floor as the camera pans, so the picture
   has depth); drifting fog bands over the floor; cloud shadows sweeping the open-air floors; heat
   shimmer; an occasional lightning sheet. Nothing here is an image file: all drawn each frame, kept
   cheap for phones (a few hundred rectangles). Settings → "Weather" can turn it off. */
(function (root) {
  const E = root.E, S = root.Scene;
  const W = 1672, H = 941, FLOOR = 546;

  // kinds: rain, snow, ember (rises), ash, leaf, petal, firefly, dust, bubble, drip, mote
  const R = {
    courtyard: { back: [['mote', 26, '255,170,200']], front: [['petal', 10, '200,40,80']], fog: ['120,60,110', 0.10], wind: 30 },
    frontier: { back: [['dust', 30, '255,205,150']], front: [['dust', 12, '255,215,170']], fog: ['90,70,90', 0.07], shadows: 0.10, wind: 20 },
    jungle: { back: [['firefly', 34, '200,255,140'], ['rain', 70, '170,220,200']], front: [['leaf', 9, '70,130,50'], ['rain', 26, '190,235,215']], fog: ['80,140,110', 0.12], wind: -40 },
    emberfall: { back: [['ember', 46, '255,150,60'], ['ash', 26, '120,110,110']], front: [['ember', 16, '255,190,90'], ['ash', 10, '90,84,84']], fog: ['130,60,30', 0.10], heat: 1, wind: 50 },
    marsh: { back: [['firefly', 40, '150,240,255']], front: [['mote', 10, '170,255,240']], fog: ['120,200,200', 0.20], fogBands: 7, wind: 15 },
    abbey: { back: [['snow', 90, '235,242,255']], front: [['snow', 34, '245,248,255']], fog: ['220,230,250', 0.14], shadows: 0.08, wind: 70 },
    vesper: { back: [['rain', 90, '200,190,230']], front: [['rain', 30, '220,210,245']], fog: ['150,110,150', 0.10], lightning: 1, wind: -60 },
    steppe: { back: [['dust', 50, '210,90,90']], front: [['ash', 18, '80,30,40'], ['dust', 14, '230,110,110']], fog: ['140,40,50', 0.12], shadows: 0.12, wind: 140 },
    ruins: { back: [['drip', 24, '150,255,235']], front: [['mote', 10, '150,255,230']], fog: ['120,230,210', 0.12], wind: 0 },
    archive: { back: [['mote', 40, '255,215,150']], front: [['dust', 8, '255,220,170']], fog: ['140,110,70', 0.06], wind: 6 },
    throne: { back: [['petal', 22, '235,70,110']], front: [['petal', 9, '250,90,130']], fog: ['230,80,120', 0.10], wind: 40 },
    crown: { back: [['ash', 30, '90,70,60'], ['drip', 14, '220,180,110']], front: [['ember', 8, '230,180,90'], ['dust', 8, '150,120,90']], fog: ['80,40,40', 0.14], fogBands: 5, wind: 8 },
    isles: { back: [['mote', 30, '200,255,245'], ['petal', 14, '255,250,235']], front: [['petal', 8, '255,252,240']], fog: ['200,240,240', 0.10], shadows: 0.10, wind: 50 },
    worldsend: { back: [['ash', 36, '200,190,230']], front: [['mote', 14, '235,225,255'], ['ash', 8, '150,140,180']], fog: ['170,150,220', 0.12], wind: -30 },
    moon: { back: [], front: [['mote', 12, '235,235,255']], fog: ['230,230,255', 0.10], wind: 10 },
    depths: { back: [['bubble', 34, '170,255,240']], front: [['bubble', 8, '190,255,245']], fog: ['120,230,210', 0.10], wind: 0 },
  };
  const Wx = root.Weather = { R };

  let land = null, back = [], front = [], flashT = -1e9, nextBolt = 0;
  function rnd(a, b) { return a + Math.random() * (b - a); }
  function spawn(kind, col, fg, first) {
    const p = { kind, col, fg, x: rnd(-E.PAD - 100, W + E.PAD + 100), y: first ? rnd(-40, H) : -20, s: fg ? rnd(1.6, 2.6) : rnd(0.7, 1.3), ph: rnd(0, 6.28), life: 0 };
    if (kind === 'ember' || kind === 'bubble') p.y = first ? rnd(200, H + 20) : H + 20;
    if (kind === 'firefly' || kind === 'mote' || kind === 'dust') p.y = rnd(fg ? 300 : 160, H - 30);
    if (kind === 'drip') p.y = first ? rnd(0, FLOOR) : rnd(-20, 40);
    return p;
  }
  function setup(st) {
    land = st; back = []; front = [];
    const r = R[st]; if (!r) return;
    for (const [k, n, c] of r.back) for (let i = 0; i < n; i++) back.push(spawn(k, c, false, true));
    for (const [k, n, c] of r.front) for (let i = 0; i < n; i++) front.push(spawn(k, c, true, true));
    nextBolt = E.t + rnd(5000, 11000);
  }
  function on() { return !(S.settings && S.settings.weather === false); }

  function step(p, dt, wind) {
    const s = dt / 1000, k = p.kind, sc = p.s;
    if (k === 'rain') { p.x += (wind * 3) * s * sc; p.y += 900 * s * sc; }
    else if (k === 'snow') { p.x += (wind + Math.sin(E.t / 900 + p.ph) * 30) * s * sc; p.y += 55 * s * sc; }
    else if (k === 'ember') { p.x += (wind * 0.6 + Math.sin(E.t / 500 + p.ph) * 40) * s; p.y -= 70 * s * sc; }
    else if (k === 'ash') { p.x += (wind + Math.sin(E.t / 1100 + p.ph) * 20) * s * sc; p.y += 30 * s * sc; }
    else if (k === 'leaf' || k === 'petal') { p.x += (wind + Math.sin(E.t / 700 + p.ph) * 60) * s * sc; p.y += 60 * s * sc; }
    else if (k === 'bubble') { p.x += Math.sin(E.t / 600 + p.ph) * 18 * s; p.y -= 45 * s * sc; }
    else if (k === 'drip') { p.vy = (p.vy || 0) + 900 * s; p.y += p.vy * s; }
    else { p.x += (wind * 0.4 + Math.sin(E.t / 1500 + p.ph) * 16) * s; p.y += Math.cos(E.t / 1800 + p.ph) * 8 * s; }
    const off = p.y > H + 30 || p.y < -60 || p.x > W + E.PAD + 140 || p.x < -E.PAD - 140 || (k === 'drip' && p.y > FLOOR + 40 + p.ph * 50);
    if (off) {
      if (k === 'drip') { splash(p); }
      Object.assign(p, spawn(k, p.col, p.fg, false));
      if (k !== 'ember' && k !== 'bubble' && k !== 'rain' && k !== 'drip' && Math.random() < 0.5) { p.y = rnd(-30, H * 0.6); p.x = wind >= 0 ? -E.PAD - 120 : W + E.PAD + 120; }
    }
  }
  const rings = [];
  function splash(p) { if (rings.length < 12) rings.push({ x: p.x, y: FLOOR + 40 + p.ph * 50, t: E.t, col: p.col }); }

  function drawSet(ctx, list, dx) {
    for (const p of list) {
      const k = p.kind, x = Math.round(p.x + dx), y = Math.round(p.y), sc = p.s;
      if (k === 'rain') continue;
      let a, sz = Math.max(2, Math.round(2 * sc));
      if (k === 'firefly') { a = Math.max(0, Math.sin(E.t / 400 + p.ph * 3)) * 0.9; sz = Math.round(3 * sc); }
      else if (k === 'mote') a = 0.25 + 0.25 * Math.sin(E.t / 600 + p.ph * 3);
      else if (k === 'dust') a = 0.22;
      else if (k === 'ember') a = 0.6 + 0.4 * Math.sin(E.t / 120 + p.ph * 5);
      else if (k === 'ash') a = 0.55;
      else if (k === 'snow') a = 0.85;
      else if (k === 'bubble') { a = 0.45; ctx.strokeStyle = `rgba(${p.col},${a})`; ctx.lineWidth = 1.5; ctx.strokeRect(x, y, sz + 2, sz + 2); continue; }
      else if (k === 'drip') { ctx.fillStyle = `rgba(${p.col},0.6)`; ctx.fillRect(x, y, 2, 6); continue; }
      else if (k === 'leaf' || k === 'petal') {
        const w = Math.round((k === 'leaf' ? 7 : 5) * sc), h = Math.max(2, Math.round(w * (0.35 + 0.3 * Math.abs(Math.sin(E.t / 300 + p.ph)))));
        ctx.fillStyle = `rgba(${p.col},0.95)`; ctx.fillRect(x, y, w, h); continue;
      }
      ctx.fillStyle = `rgba(${p.col},${a})`; ctx.fillRect(x, y, sz, sz);
      if (k === 'firefly' && a > 0.4) { ctx.fillStyle = `rgba(${p.col},${a * 0.18})`; ctx.fillRect(x - sz, y - sz, sz * 3, sz * 3); }
    }
    // rain in one stroke
    let any = false;
    for (const p of list) if (p.kind === 'rain') {
      if (!any) { ctx.beginPath(); any = true; ctx.strokeStyle = `rgba(${p.col},${p.fg ? 0.35 : 0.22})`; ctx.lineWidth = p.fg ? 2 : 1; }
      const x = p.x + dx, l = 22 * p.s; ctx.moveTo(x, p.y); ctx.lineTo(x - (R[land].wind || 0) * 0.07 * p.s, p.y - l);
    }
    if (any) ctx.stroke();
  }

  function fog(ctx, r) {
    const [c, a0] = r.fog || ['200,200,220', 0.08], n = r.fogBands || 4;
    for (let i = 0; i < n; i++) {
      const y = FLOOR - 40 + i * 34, ph = E.t / (5200 + i * 900) + i * 1.9;
      const x = W / 2 + Math.sin(ph) * 700 + (i % 2 ? 300 : -300), w = 900 + i * 120;
      const a = a0 * (0.6 + 0.4 * Math.sin(ph * 1.3));
      const g = ctx.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
      g.addColorStop(0, `rgba(${c},0)`); g.addColorStop(0.5, `rgba(${c},${a})`); g.addColorStop(1, `rgba(${c},0)`);
      ctx.fillStyle = g; ctx.fillRect(x - w / 2, y, w, 26 + i * 6);
    }
  }
  function shadows(ctx, k) {
    for (let i = 0; i < 3; i++) {
      const sp = 0.018 + i * 0.006, x = ((E.t * sp + i * 1100) % (W + 2 * E.PAD + 1400)) - E.PAD - 700, y = FLOOR + 60 + i * 110;
      const g = ctx.createRadialGradient(x, y, 20, x, y, 520);
      g.addColorStop(0, `rgba(0,0,10,${k})`); g.addColorStop(1, 'rgba(0,0,10,0)');
      ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.28); ctx.translate(-x, -y); ctx.fillStyle = g; ctx.fillRect(x - 520, y - 520, 1040, 1040); ctx.restore();
    }
  }

  // behind the fighters: called in the plate's own (unmirrored) space after the plate is drawn
  Wx.back = function (ctx, dt) {
    if (!on()) return;
    if (land !== S.stage) setup(S.stage);
    const r = R[land]; if (!r) return;
    for (const p of back) step(p, dt, r.wind || 0);
    ctx.save();
    if (r.shadows) shadows(ctx, r.shadows);
    fog(ctx, r);
    if (r.heat) {        // heat shimmer: faint bright ripples rising off the floor
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < 5; i++) { const y = FLOOR - 10 - ((E.t / 40 + i * 30) % 150), a = 0.04 * (1 - (FLOOR - y) / 160); ctx.fillStyle = `rgba(255,140,60,${a})`; ctx.fillRect(-E.PAD, y, W + 2 * E.PAD, 3); }
      ctx.globalCompositeOperation = 'source-over';
    }
    drawSet(ctx, back, 0);
    for (let i = rings.length - 1; i >= 0; i--) {
      const g = rings[i], k = (E.t - g.t) / 500; if (k > 1) { rings.splice(i, 1); continue; }
      ctx.strokeStyle = `rgba(${g.col},${0.5 * (1 - k)})`; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.ellipse(g.x, g.y, 4 + 18 * k, 1.5 + 5 * k, 0, 0, 6.29); ctx.stroke();
    }
    ctx.restore();
  };
  // in front of the fighters: moves a quarter more than the floor when the camera pans (depth)
  Wx.front = function (ctx, dt) {
    if (!on()) return;
    const r = R[land]; if (!r) return;
    for (const p of front) step(p, dt, r.wind || 0);
    const v = S.view || { cx: W / 2 }, dx = -(v.cx - W / 2) * 0.25;
    ctx.save(); drawSet(ctx, front, dx); ctx.restore();
  };
  // screen space: a lightning sheet now and then (Vesper's storm)
  Wx.screen = function (ctx) {
    if (!on()) return;
    const r = R[land]; if (!r || !r.lightning) return;
    if (E.t > nextBolt) { flashT = E.t; nextBolt = E.t + rnd(7000, 15000); if (E.audio && E.audio.play && Math.random() < 0.7) setTimeout(() => E.audio.play('thud', { vol: 0.25, rate: 0.5 }), 400); }
    const k = (E.t - flashT) / 380;
    if (k >= 0 && k < 1) {
      const a = (k < 0.15 ? 0.22 : k < 0.3 ? 0.05 : 0.16) * (1 - k);
      ctx.fillStyle = `rgba(220,215,255,${a})`; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    }
  };
})(window);
