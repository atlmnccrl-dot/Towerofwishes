// THE BLEEDING MOON — the loading screen (2026-11-12, the author: "a far cleaner, better, more epic loading screen with
// epic cutscenes and animations"). A small film in the game's own isometric view that needs nothing but her sheet (the
// first thing the game loads): she walks toward us through the dark under the red moon, mirrored in a wet black floor
// that slides past beneath her; ash falls, embers rise, fog drifts, lightning lights the whole scene now and then, and
// every few steps she stops and cuts the air. Before her sheet is in, the scene plays without her. One line of lore or
// advice at a time, and a thin red line for the progress. The menu plays it too until its own film is ready.
(function () {
  const VS = window.VS, R = VS.R, A = VS.A, D = VS.DATA;
  const L = VS.LOADSCENE = { t: 0, p: null };
  const RED = '#ff2a44';
  const hash = (a, b) => { let h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const LINES = [
    'The red light of the wounded Moon wakes the dead.',
    'Each king you free climbs beside you as a Bound Soul.',
    'Attack right after a dodge for a dash-cut.',
    'When three foes crowd you, your next blow lands heavy.',
    'Your skills join your combo by themselves. Keep attacking.',
    'A moon art strikes hardest when your health is low.',
    'If she falls, the Moon turns the night back, and she climbs again.',
    'Dawn is six hours away. The First Cut waits at the top.',
  ];
  L.LINES = LINES;
  const tr = (s) => (VS.I18N ? VS.I18N.t(s) : s);
  function hero() { const P = VS.PROG || (VS.main && VS.main.save); const H = D.HEROES[(P && P.hero) || 'vesper'] || D.HERO; return H && A.hasSet(H.set) ? H : null; }

  // The red moon: a shaded sphere with a halo, faint seas, and its wound glowing across it, slow drops falling from it;
  // fog drifts across its face.
  L.moon = function (ctx, x, y, r, t) {
    let g = ctx.createRadialGradient(x, y, r * 0.8, x, y, r * 3.2); g.addColorStop(0, 'rgba(255,40,70,0.34)'); g.addColorStop(0.35, 'rgba(160,14,40,0.14)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(x - r * 3.2, y - r * 3.2, r * 6.4, r * 6.4);
    g = ctx.createRadialGradient(x - r * 0.38, y - r * 0.4, r * 0.05, x, y, r); g.addColorStop(0, '#ff8a94'); g.addColorStop(0.45, '#e8304a'); g.addColorStop(0.85, '#a00e26'); g.addColorStop(1, '#600818');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip();
    for (let i = 0; i < 7; i++) { const cx = x + (hash(i, 11) - 0.5) * r * 1.3, cy = y + (hash(i, 12) - 0.5) * r * 1.3, cr = r * (0.12 + hash(i, 13) * 0.22); g = ctx.createRadialGradient(cx, cy, 0, cx, cy, cr); g.addColorStop(0, 'rgba(90,0,20,0.22)'); g.addColorStop(1, 'rgba(90,0,20,0)'); ctx.fillStyle = g; ctx.fillRect(cx - cr, cy - cr, cr * 2, cr * 2); }
    // The wound: a gentle curve, dark around a hot core, pulsing.
    const pu = 0.75 + 0.25 * Math.sin(t * 1.7), x0 = x - r * 1.05, y0 = y + r * 0.32, x1 = x + r * 1.05, y1 = y - r * 0.28, qx = x + r * 0.05, qy = y + r * 0.08;
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(40,0,10,0.75)'; ctx.lineWidth = r * 0.075; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(qx, qy, x1, y1); ctx.stroke();
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = `rgba(255,60,90,${0.35 * pu})`; ctx.lineWidth = r * 0.06; ctx.stroke();
    ctx.strokeStyle = `rgba(255,215,215,${0.75 * pu})`; ctx.lineWidth = Math.max(1, r * 0.014); ctx.stroke();
    ctx.globalCompositeOperation = 'source-over'; ctx.restore();
    // Drops from the wound, falling slowly and fading.
    for (let i = 0; i < 3; i++) {
      const u = 0.3 + i * 0.2, px = (1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * qx + u * u * x1, py = (1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * qy + u * u * y1, k = ((t * 0.18 + i * 0.37) % 1);
      ctx.fillStyle = `rgba(200,10,36,${0.8 * (1 - k)})`; ctx.fillRect(Math.round(px), Math.round(py + k * r * 1.4), Math.max(2, r * 0.025), Math.max(3, r * 0.06));
    }
    // Fog across its face.
    for (let i = 0; i < 2; i++) { const fx2 = x + ((t * (6 + i * 4) + i * 140) % (r * 5)) - r * 2.5, fy2 = y + r * (0.15 + i * 0.4); g = ctx.createRadialGradient(fx2, fy2, 0, fx2, fy2, r * 1.3); g.addColorStop(0, 'rgba(10,4,10,0.55)'); g.addColorStop(1, 'rgba(10,4,10,0)');
      ctx.save(); ctx.translate(0, fy2); ctx.scale(1, 0.28); ctx.translate(0, -fy2); ctx.fillStyle = g; ctx.fillRect(fx2 - r * 1.3, fy2 - r * 1.3, r * 2.6, r * 2.6); ctx.restore(); }
  };
  // Ash drifting down and embers rising (the menu's film wears them too).
  L.air = function (ctx, t, cx, a) {
    const W = R.W, H = R.H, k = R.k || 1; a = a == null ? 1 : a;
    for (let i = 0; i < 70; i++) {
      const sp = 14 + hash(i, 1) * 26, x = ((hash(i, 2) * (W + 80) - t * (10 + hash(i, 5) * 14) * k) % (W + 80) + W + 80) % (W + 80) - 40, y = ((hash(i, 3) * H + t * sp * k) % H + H) % H;
      ctx.fillStyle = `rgba(190,170,175,${(0.12 + hash(i, 4) * 0.3) * a})`; ctx.fillRect(Math.round(x), Math.round(y), Math.max(1, k * (hash(i, 6) < 0.8 ? 1.4 : 2.2)), Math.max(1, k * 1.4));
    }
    for (let i = 0; i < 26; i++) {
      const x = cx + (hash(i, 7) - 0.5) * W * 0.8 + Math.sin(t * 0.8 + i) * 14 * k, y = H - ((hash(i, 8) * H + t * (22 + hash(i, 9) * 30) * k) % H), f = Math.min(1, (H - y) / (H * 0.3)) * (1 - y / H * 0.2);
      ctx.fillStyle = `rgba(255,${80 + (i % 3) * 40},70,${0.55 * f * a})`; ctx.fillRect(Math.round(x), Math.round(y), Math.max(1, 2 * k), Math.max(1, 2 * k));
    }
  };
  // ---- the climb (2026-11-28: the loading screen redrawn; the author: "cleaner and better and not so lame") ----------
  // One image, drawn on the game's pixel grid: the Spire in black against the wounded Moon, its five kingdoms stacked up
  // its side, and one small light climbing it. The light IS the progress: it climbs as the game loads, and each kingdom's
  // windows kindle in that kingdom's colour as it passes. The knight stands on a ledge in the foreground, watching.
  const SW = 200, SH = 150, CX = 100;
  const TIERS = [118, 90, 64, 40, 18];   // the ledges, from the lowest kingdom up (rows of the Spire's sheet)
  const TCOL = ['#ffb060', '#9ad8ff', '#c9a0ff', '#ff9a4a', '#b8f0d0', '#ff4a60'];   // gate, frost, umbral, ashen, wind, summit
  const vn = (x, sd) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hash(i, sd) * (1 - u) + hash(i + 1, sd) * u; };
  const half = (y, side) => {   // the Spire's half-width on a row: a spike at the summit, widening, a step out at every ledge
    if (y < 7) return 1 + (y > 4 ? 1 : 0);
    let w = 2 + 0.2 * y; for (const yb of TIERS) if (y >= yb) w += 4;
    return Math.round(w + (vn(y * 0.22, side ? 71 : 72) - 0.5) * 5);
  };
  let spire = null, PATH = null, WIN = null;
  function build() {
    const c = document.createElement('canvas'); c.width = SW; c.height = SH; const g = c.getContext('2d');
    // the mass
    g.fillStyle = '#060308'; for (let y = 0; y < SH; y++) { const l = half(y, 0), r = half(y, 1); g.fillRect(CX - l, y, l + r, 1); }
    // battlements and towers on every ledge, a gate at the foot
    TIERS.forEach((yb, i) => {
      for (const sd of [0, 1]) { const w = half(yb, sd), s = sd ? 1 : -1, x0 = CX + s * (w - 2);
        for (let k = 0; k < 4; k++) g.fillRect(x0 - s * k * 4 - (s > 0 ? 2 : 0), yb - 3, 2, 3);          // crenels
        const tx = CX + s * Math.round(w * (0.45 + 0.2 * hash(i, 80 + sd))), th = 7 + Math.floor(hash(i, 90 + sd) * 8);
        g.fillRect(tx - 2, yb - th, 5, th); g.fillRect(tx - 3, yb - th - 2, 7, 2); g.fillRect(tx, yb - th - 5, 1, 3);   // a tower, its cap, its spike
      }
    });
    g.fillRect(CX - 1, 0, 2, 8);
    // a thin rim of moonlight down its right-hand edge
    g.fillStyle = '#4a0c1a'; for (let y = 8; y < SH; y += 1) if (hash(y, 60) < 0.7) g.fillRect(CX + half(y, 1) - 1, y, 1, 1);
    spire = c;
    // the path: along each ledge to its far end, then up to the next, to the summit
    const pts = [[CX - half(SH - 1, 0) + 6, SH - 1]]; let s = 1;
    for (const yb of TIERS) { pts.push([CX + s * (half(yb, s > 0 ? 1 : 0) - 4), yb]); s = -s; }
    pts.push([CX, 6]);
    let len = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); len += d; }
    PATH = { pts, seg, len };
    // windows: a few in every kingdom, lit when the light has passed
    WIN = []; const rows = [SH - 1].concat(TIERS).concat([8]);
    for (let i = 0; i < 6; i++) { const y0 = rows[i + 1] + 3, y1 = rows[i] - 5; for (let k = 0; k < (i < 5 ? 5 : 1); k++) { const y = Math.round(y0 + (y1 - y0) * hash(i * 9 + k, 101)), w = Math.min(half(y, 0), half(y, 1)) - 3; if (w > 1) WIN.push({ x: CX + Math.round((hash(i * 9 + k, 102) - 0.5) * 2 * w), y, tier: i }); } }
  }
  const along = (f) => { let d = f * PATH.len; for (let i = 0; i < PATH.seg.length; i++) { if (d <= PATH.seg[i]) { const a = PATH.pts[i], b = PATH.pts[i + 1], k = d / PATH.seg[i]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, i]; } d -= PATH.seg[i]; } const e = PATH.pts[PATH.pts.length - 1]; return [e[0], e[1], PATH.seg.length - 1]; };
  let shown = 0;   // the light's place eases toward the true progress, so it climbs and never jumps
  L.draw = function (ctx, dt, p) {
    const W = R.W, H = R.H, k = R.k || 1, t = (L.t += Math.min(dt, 0.05));
    if (!spire) build();
    const u = Math.max(1, Math.round(H / 230));   // one pixel of the picture, in screen pixels
    const S = (v) => Math.round(v / u) * u;
    ctx.save(); ctx.imageSmoothingEnabled = false;
    // the night: black above, a deep red rising from the horizon
    let g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#030205'); g.addColorStop(0.55, '#0a0410'); g.addColorStop(0.85, '#200814'); g.addColorStop(1, '#3a0c1a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 70; i++) { const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * (0.4 + hash(i, 41)) + i)); ctx.fillStyle = `rgba(255,${200 + (i % 3) * 20},${210 + (i % 2) * 30},${0.5 * tw * (0.3 + hash(i, 42) * 0.7)})`; ctx.fillRect(S(hash(i, 43) * W), S(hash(i, 44) * H * 0.7), u, u); }
    // the Moon, vast behind the summit
    const sx = S(W * 0.5 - CX * u), sy = S(H * 0.8) - SH * u, mr = H * 0.29, mx = W * 0.5 + mr * 0.2, my = sy + mr * 0.78;
    L.moon(ctx, mx, my, mr, t);
    // far ridges under it, then the Spire
    const ridgeY = (j, x) => S(H * (0.8 + j * 0.1) - (vn(x / u * (0.02 + j * 0.012) + j * 7, 31 + j) * 0.7 + vn(x / u * 0.09, 33 + j) * 0.3) * H * (j ? 0.1 : 0.2));
    const ridge = (j) => { ctx.fillStyle = j ? '#060308' : '#16070f'; for (let x = 0; x < W; x += u) ctx.fillRect(x, ridgeY(j, x), u, H); };
    ridge(0);
    ctx.drawImage(spire, 0, 0, SW, SH, sx, sy, SW * u, SH * u);
    ridge(1);
    // the climb
    const idle = p == null, target = idle ? (t * 0.045) % 1 : Math.max(0, Math.min(1, p));
    shown = idle ? target : shown > target + 0.02 ? target : Math.min(target, shown + Math.min(dt, 0.05) * Math.max(0.12, (target - shown) * 2.5));
    const at = along(shown), tierNow = at[2];
    for (const wd of WIN) { const lit = idle || wd.tier < tierNow || (wd.tier === tierNow && wd.tier === 5 && shown > 0.98); if (!lit) continue; const fl = 0.65 + 0.35 * Math.sin(t * (2 + hash(wd.x, wd.y) * 3) + wd.x); ctx.globalAlpha = fl; ctx.fillStyle = TCOL[wd.tier]; ctx.fillRect(sx + wd.x * u, sy + wd.y * u, u, u); ctx.globalAlpha = 1; R.glowAt(ctx, TCOL[wd.tier], sx + wd.x * u + u / 2, sy + wd.y * u + u / 2, u * 5, 0.22 * fl); }
    for (let f = 0; f < shown; f += 1.6 / PATH.len) { const q = along(f); if ((Math.round(q[0]) + Math.round(q[1])) % 2) continue; ctx.fillStyle = 'rgba(255,70,96,0.55)'; ctx.fillRect(sx + Math.round(q[0]) * u, sy + (Math.round(q[1]) - 1) * u, u, u); }
    { const x = sx + Math.round(at[0]) * u, y = sy + (Math.round(at[1]) - 2) * u, pu = 0.8 + 0.2 * Math.sin(t * 6);
      R.glowAt(ctx, RED, x + u / 2, y + u / 2, u * 14 * pu, 0.6); R.glowAt(ctx, '#ffd8dc', x + u / 2, y + u / 2, u * 5, 0.8);
      ctx.fillStyle = '#ffffff'; ctx.fillRect(x, y, u, u * 2); ctx.fillStyle = '#ff5a70'; ctx.fillRect(x - u, y + u, u, u); ctx.fillRect(x + u, y + u, u, u); }
    // the knight on the near ridge, small before the mountain: black, rimmed in the Moon's red
    { const Hd = hero(), hx = S(W * 0.5 - 86 * u), hy = ridgeY(1, hx) + u;
      R.glowAt(ctx, '#ff2a44', hx, hy - 20 * u, 46 * u, 0.22);
      if (Hd) A.actor(ctx, Hd.set, 'Idle', Math.floor(t * 6) % 15, 0, hx, hy, u * (Hd.scale || 1), { shade: '#040206', outline: '#d02440', outlineA: 0.9 }); }
    // mist along the foot of the mountain, ash in the air
    for (let i = 0; i < 3; i++) {
      const y = H * (0.78 + i * 0.08), x = ((t * (7 + i * 4) * k + i * 420) % (W * 1.7)) - W * 0.35;
      g = ctx.createRadialGradient(x, y, 0, x, y, W * 0.4); g.addColorStop(0, 'rgba(90,24,40,0.22)'); g.addColorStop(1, 'rgba(90,24,40,0)');
      ctx.save(); ctx.translate(0, y); ctx.scale(1, 0.22); ctx.translate(0, -y); ctx.fillStyle = g; ctx.fillRect(x - W * 0.4, y - W * 0.4, W * 0.8, W * 0.8); ctx.restore();
    }
    L.air(ctx, t, W * 0.5, 0.7);
    g = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.35, W / 2, H * 0.45, W * 0.72); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.72)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // the words, centred on the mountain's dark foot: the name, one line at a time, the climb as a thin line
    if (p != null) {
      const cx = W / 2, li = Math.floor(t / 5.5) % LINES.length, lk = (t % 5.5) / 5.5, la = Math.min(1, lk * 8, (1 - lk) * 8), pp = Math.max(0, Math.min(1, p));
      g = ctx.createLinearGradient(0, H - 120 * k, 0, H); g.addColorStop(0, 'rgba(4,2,6,0)'); g.addColorStop(0.5, 'rgba(4,2,6,0.78)'); g.addColorStop(1, 'rgba(4,2,6,0.92)'); ctx.fillStyle = g; ctx.fillRect(0, H - 120 * k, W, 120 * k);
      R.label(ctx, tr('THE BLEEDING MOON'), cx, H - 76 * k, 11 * k, '#ff5a70', 'center', 7, 700);
      ctx.globalAlpha = la; ctx.font = R.fb(15 * k, 500); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = '#e6dde0';
      ctx.fillText(tr(LINES[li]), cx, H - 50 * k); ctx.globalAlpha = 1;
      const bw = Math.min(W * 0.5, 380 * k), bx = cx - bw / 2, by = H - 30 * k, bh = Math.max(2, Math.round(2 * k));
      ctx.fillStyle = 'rgba(255,255,255,0.1)'; ctx.fillRect(bx, by, bw, bh);
      ctx.fillStyle = RED; ctx.fillRect(bx, by, bw * pp, bh); R.glowAt(ctx, RED, bx + bw * pp, by + bh / 2, 9 * k, 0.6);
      R.label(ctx, Math.round(pp * 100) + '%', bx + bw + 10 * k, by + 4 * k, 9 * k, 'rgba(230,220,224,0.55)', 'left', 2, 600);
    }
    ctx.restore();
  };
})();
