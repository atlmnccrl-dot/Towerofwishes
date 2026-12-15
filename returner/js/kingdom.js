/* The kingdom map under the journey screen: assets/bg/kingdom.png (tools/make_kingdom.py) drawn large,
 * a camera that pans by drag and glides along the road, the cleared road in gold, the fog of war over
 * every place past the furthest one reached (drifting pixel cloud that lifts when a region opens), and
 * small teasers inside the fog drawn from what each place already is on the map.
 * Reads the rules from world.js; changes nothing in them. Drawing only (journey.js owns the input). */
(function (root) {
  'use strict';
  const E = root.E, WD = root.World;
  const W = E.W, H = E.H;
  const SC = 2;                       // screen pixels per kingdom.png pixel: only part of the land fits
  const AP = 3;                       // kingdom.png pixels per art pixel (the map's own pixel grid)
  const K = root.Kingdom = { SC, cam: { x: 0, y: 0 }, glide: null, lift: null, ready: false };

  // a region of the world drawn at another place's stop when it has none of its own
  const FALLBACK = { moon: 'worldsend', crown: 'blackcrown' };
  // places on the map the world does not have as regions yet: they stay under fog
  const PENDING = ['jungle'];

  let D = null, AW = 0, AH = 0;
  function init() {
    if (K.ready) return true;
    const im = E.img.kingdom, js = E.kingdom; if (!im || !js) return false;
    D = { stop: {}, center: {}, seq: [], legs: [] };
    for (const r of js.regions) { D.stop[r.id] = r.stop; D.center[r.id] = r.center; }
    D.seq = [js.legs[0].from].concat(js.legs.map(l => l.to));
    D.legs = js.legs.map(l => ({ from: l.from, to: l.to, sea: l.sea, pts: l.points }));
    K.IW = js.size[0]; K.IH = js.size[1]; AW = Math.ceil(K.IW / AP); AH = Math.ceil(K.IH / AP);
    K.mask = new Uint8Array(AW * AH); K.maskKey = '';
    K.T1 = cloudTile(11); K.T2 = cloudTile(29);
    K.fogCv = document.createElement('canvas'); K.fogCx = K.fogCv.getContext('2d');
    K.ready = true; return true;
  }
  K.init = init;

  // ---- places, the road and what the player has reached --------------------------------------------
  // the map id of a world region (its own stop, or the fallback's), and the region at a map id
  const mapId = rid => D.stop[rid] ? rid : FALLBACK[rid] && !WD.REGION[FALLBACK[rid]] ? FALLBACK[rid] : null;
  const regionAt = jid => WD.REGION[jid] ? jid : Object.keys(FALLBACK).find(r => FALLBACK[r] === jid && WD.REGION[r] && !WD.REGION[jid]) || null;
  K.mapId = rid => init() ? mapId(rid) : null;
  K.regionAt = jid => init() ? regionAt(jid) : null;
  K.stopOf = rid => { const j = init() && mapId(rid); return j ? D.stop[j] : null; };
  K.centerOf = rid => { const j = init() && mapId(rid); return j ? D.center[j] : null; };
  // reached: its region is open; a place with no region is passed once a place after it is reached
  function reached(p, jid) {
    const r = regionAt(jid);
    if (r) return WD.regionOpen(p, r);
    if (PENDING.includes(jid)) return false;
    const i = D.seq.indexOf(jid);
    return D.seq.slice(i + 1).some(j => regionAt(j) && WD.regionOpen(p, regionAt(j)));
  }
  function passed(p, jid) { const r = regionAt(jid); return r ? WD.regionCleared(p, r) : reached(p, jid); }
  K.reached = (p, jid) => reached(p, jid);
  // where the party stands: the region of the next mission (the last open one once all are done)
  K.current = function (p) {
    const n = WD.nextMission(p); if (n) return WD.MISSIONS[n].region;
    const open = WD.REGIONS.filter(R => WD.regionOpen(p, R.id)); return open.length ? open[open.length - 1].id : WD.REGIONS[0].id;
  };
  K.revealed = p => D.seq.filter(j => reached(p, j));

  // ---- the camera -------------------------------------------------------------------------------
  // the screen area the map shows through (journey.js sets it: left of the panel, above the bar)
  K.area = { x0: -E.OX, x1: W + E.OX, y0: 0, y1: H };
  K.toScreen = (ix, iy) => [-E.OX + (ix - K.cam.x) * SC, (iy - K.cam.y) * SC];
  K.toImage = (sx, sy) => [(sx + E.OX) / SC + K.cam.x, sy / SC + K.cam.y];
  function clampCam() {
    const vw = (W + 2 * E.OX) / SC, vh = H / SC, A = K.area;
    // the panel and the bar may cover the east and the south edge: let the map slide out from under them
    const padR = (W + E.OX - A.x1) / SC, padB = (H - A.y1) / SC, padT = A.y0 / SC;
    K.cam.x = Math.max(0, Math.min(K.IW - vw + padR, K.cam.x));
    K.cam.y = Math.max(-padT, Math.min(K.IH - vh + padB, K.cam.y));
  }
  K.clampCam = clampCam;
  function centreOn(ix, iy) {
    const A = K.area, fx = (A.x0 + A.x1) / 2, fy = (A.y0 + A.y1) / 2;
    K.cam.x = ix - (fx + E.OX) / SC; K.cam.y = iy - fy / SC; clampCam();
  }
  K.centreOn = (ix, iy) => { if (init()) { K.glide = null; centreOn(ix, iy); } };
  K.pan = function (cx, cy) { K.glide = null; K.cam.x = cx; K.cam.y = cy; clampCam(); };

  // the road from one place to another, as points (either way along it)
  function roadBetween(a, b) {
    const ia = D.seq.indexOf(a), ib = D.seq.indexOf(b);
    if (ia < 0 || ib < 0 || ia === ib) return null;
    let pts = [];
    if (ia < ib) for (let i = ia; i < ib; i++) pts = pts.concat(D.legs[i].pts);
    else { for (let i = ia - 1; i >= ib; i--) pts = pts.concat(D.legs[i].pts.slice().reverse()); }
    return pts;
  }
  // glide along the road to a region's stop: from another region's stop, or a stretch back along the road
  K.glideTo = function (rid, fromRid, then) {
    if (!init()) { then && then(); return; }
    const to = mapId(rid); if (!to) { then && then(); return; }
    const from = fromRid && mapId(fromRid);
    let pts = from && from !== to ? roadBetween(from, to) : null;
    if (!pts) {
      // a short run in along the road before the stop (or out of it, for the first place)
      const i = D.seq.indexOf(to), leg = i > 0 ? D.legs[i - 1].pts : D.legs[0].pts.slice().reverse();
      pts = leg.slice(Math.floor(leg.length * 0.45));
    }
    pts = pts.concat([D.stop[to]]);
    const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const len = cum[cum.length - 1];
    K.glide = { pts, cum, len, t0: E.realT, ms: Math.max(900, Math.min(2800, 700 + len * 1.6)), then };
    stepGlide();
  };
  function stepGlide() {
    const g = K.glide; if (!g) return;
    const k = Math.min(1, (E.realT - g.t0) / g.ms), u = E.EASE.inout(k) * g.len;
    let i = 1; while (i < g.cum.length - 1 && g.cum[i] < u) i++;
    const s = g.cum[i] - g.cum[i - 1] || 1, f = Math.max(0, Math.min(1, (u - g.cum[i - 1]) / s));
    centreOn(g.pts[i - 1][0] + (g.pts[i][0] - g.pts[i - 1][0]) * f, g.pts[i - 1][1] + (g.pts[i][1] - g.pts[i - 1][1]) * f);
    if (k >= 1) { const t = g.then; K.glide = null; t && t(); }
  }
  // dragging stops a glide where it is, but still lets the fog lift
  K.stopGlide = function () { const g = K.glide; if (!g) return; K.glide = null; g.then && g.then(); };

  // ---- the fog of war ---------------------------------------------------------------------------
  // a tileable cloud texture (value noise on a periodic lattice, a few octaves)
  function hash(s, i, j) { let h = (i * 374761393 + j * 668265263 + s * 2147483647) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  function cloudTile(seed) {
    const N = 256, out = new Float32Array(N * N);
    const oct = [[4, 0.52], [8, 0.26], [16, 0.14], [32, 0.08]];
    for (const [P, w] of oct) {
      const c = N / P;
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const gx = x / c, gy = y / c, i0 = Math.floor(gx), j0 = Math.floor(gy), fx = gx - i0, fy = gy - j0;
        const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
        const a = hash(seed + P, i0 % P, j0 % P), b = hash(seed + P, (i0 + 1) % P, j0 % P), cc = hash(seed + P, i0 % P, (j0 + 1) % P), d = hash(seed + P, (i0 + 1) % P, (j0 + 1) % P);
        out[y * N + x] += w * (a + (b - a) * sx + (cc - a) * sy + (a - b - cc + d) * sx * sy);
      }
    }
    return out;
  }
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + 0.5) / 16);
  const FOG = [[16, 14, 27], [23, 21, 37], [31, 29, 49], [40, 38, 61], [52, 49, 75], [67, 64, 92], [86, 82, 114]];

  // how far each place's clearing has opened (0 under fog, 1 clear); newly reached places lift slowly
  function amounts(p) {
    const a = {}, L = K.lift, now = E.realT;
    for (const j of D.seq) {
      if (!reached(p, j)) { a[j] = 0; continue; }
      if (L && L.ids.includes(j)) a[j] = L.t0 == null ? 0 : Math.max(0, Math.min(1, (now - L.t0) / L.ms));
      else a[j] = 1;
    }
    if (L && L.t0 != null && now - L.t0 > L.ms) K.lift = null;
    return a;
  }
  const easeOut = t => 1 - Math.pow(1 - t, 3);
  // the fog density per art pixel (255 = thick), rebuilt only when a clearing changes
  function buildMask(a) {
    const key = D.seq.map(j => Math.round(a[j] * 60)).join(',');
    if (key === K.maskKey) return; K.maskKey = key;
    const M = K.mask; M.fill(255);
    const clear = (cx, cy, rx, ry, soft) => {
      if (rx <= 0.5 || ry <= 0.5) return;
      const x0 = Math.max(0, Math.floor(cx - rx)), x1 = Math.min(AW - 1, Math.ceil(cx + rx)), y0 = Math.max(0, Math.floor(cy - ry)), y1 = Math.min(AH - 1, Math.ceil(cy + ry));
      for (let y = y0; y <= y1; y++) { const dy = (y - cy) / ry;
        for (let x = x0; x <= x1; x++) { const dx = (x - cx) / rx, d = Math.sqrt(dx * dx + dy * dy); if (d >= 1) continue;
          const f = Math.round(255 * Math.min(1, Math.max(0, (d - (1 - soft)) / soft))), i = y * AW + x; if (f < M[i]) M[i] = f; } }
    };
    for (const j of D.seq) {
      const k = easeOut(a[j]); if (k <= 0) continue;
      const c = D.center[j], s = D.stop[j];
      clear(c[0] / AP, c[1] / AP, 76 * k, 58 * k, 0.3);
      clear(s[0] / AP, s[1] / AP, 44 * k, 36 * k, 0.35);
    }
    // the road: whole between two places reached, a short stretch ahead (and behind) of each one
    for (const L of D.legs) {
      const af = easeOut(a[L.from]), at = easeOut(a[L.to]), n = L.pts.length;
      if (af <= 0 && at <= 0) continue;
      const both = af > 0 && at > 0, ahead = 150 / AP;
      let run = 0;
      const lenTo = []; for (let i = 0; i < n; i++) { if (i) run += Math.hypot(L.pts[i][0] - L.pts[i - 1][0], L.pts[i][1] - L.pts[i - 1][1]) / AP; lenTo.push(run); }
      for (let i = 0; i < n; i++) {
        let k = 0;
        if (both) k = Math.min(af, at);
        else if (af > 0 && lenTo[i] < ahead * af) k = 1 - lenTo[i] / (ahead * af) * 0.6;
        else if (at > 0 && run - lenTo[i] < ahead * at) k = 1 - (run - lenTo[i]) / (ahead * at) * 0.6;
        if (k > 0) clear(L.pts[i][0] / AP, L.pts[i][1] / AP, 20 * k, 17 * k, 0.6);
      }
    }
  }

  // the fog over the screen: built at the map's art-pixel size for the part on screen, then drawn up
  function drawFog(ctx, p, a) {
    buildMask(a);
    const ax0 = Math.floor(K.cam.x / AP), ay0 = Math.floor(K.cam.y / AP);
    const aw = Math.ceil((W + 2 * E.OX) / SC / AP) + 2, ah = Math.ceil(H / SC / AP) + 2;
    const cv = K.fogCv, fx = K.fogCx;
    if (cv.width !== aw || cv.height !== ah) { cv.width = aw; cv.height = ah; K.fogImg = fx.createImageData(aw, ah); }
    const img = K.fogImg, px = img.data, M = K.mask, T1 = K.T1, T2 = K.T2, t = E.realT / 1000;
    const o1x = Math.floor(t * 1.2), o1y = Math.floor(t * 0.4), o2x = Math.floor(t * 3.2), o2y = Math.floor(-t * 0.8);
    for (let y = 0; y < ah; y++) {
      const ay = ay0 + y;
      for (let x = 0; x < aw; x++) {
        const ax = ax0 + x, o = (y * aw + x) * 4;
        const m = ax < 0 || ay < 0 || ax >= AW || ay >= AH ? 255 : M[ay * AW + ax];
        if (m === 0) { px[o + 3] = 0; continue; }
        const u1 = (ax + o1x) & 255, v1 = (ay + o1y) & 255, u2 = (ax + o2x) & 255, v2 = (ay + o2y) & 255;
        const c1 = T1[u1 + (v1 << 8)], c2 = T2[u2 + (v2 << 8)];
        const b = BAYER[(ax & 3) + ((ay & 3) << 2)], e = (b - 0.5) * 0.03;
        // the edge of a clearing billows with the cloud
        const thick = m / 255 + (c1 - 0.5) * 0.6 + (c2 - 0.5) * 0.3;
        if (thick < b * 0.22 + 0.34) { px[o + 3] = 0; continue; }
        // a dark bank below, banded in three tones; puffs of lighter cloud drift over it,
        // lit along their tops and shaded underneath (hard bands, a little dither where they meet)
        let tone = c1 + e < 0.43 ? 1 : c1 + e < 0.53 ? 2 : 3;
        if (c2 + e > 0.56) {
          const above = T2[u2 + (((v2 - 2) & 255) << 8)], below = T2[u2 + (((v2 + 2) & 255) << 8)];
          tone = above <= 0.56 ? 6 : below <= 0.56 ? 3 : c2 > 0.62 ? 5 : 4;
        }
        if (thick < b * 0.22 + 0.44) tone = Math.min(6, tone + 2);      // a lit rim where the cloud thins
        const C = FOG[tone]; px[o] = C[0]; px[o + 1] = C[1]; px[o + 2] = C[2]; px[o + 3] = 255;
      }
    }
    fx.putImageData(img, 0, 0);
    // the teasers live inside the cloud (drawn only where there is fog)
    fx.save(); fx.globalCompositeOperation = 'source-atop'; fx.translate(-ax0, -ay0);
    drawHints(fx, p, a);
    fx.restore();
    const sx = -E.OX + (ax0 * AP - K.cam.x) * SC, sy = (ay0 * AP - K.cam.y) * SC;
    ctx.save(); ctx.imageSmoothingEnabled = false;
    ctx.drawImage(cv, Math.round(sx), Math.round(sy), aw * AP * SC, ah * AP * SC);
    ctx.restore();
  }

  // ---- teasers in the fog (art-pixel coordinates; only over places still under fog) ----------------
  const at = j => D.center[j] ? [Math.round(D.center[j][0] / AP), Math.round(D.center[j][1] / AP)] : null;
  function fogged(a, j) { return D.center[j] && !(a[j] >= 1); }
  function px1(c, x, y, w, h, col) { c.fillStyle = col; c.fillRect(Math.round(x), Math.round(y), w || 1, h || 1); }
  function blob(c, x, y, r, col) { c.fillStyle = col; for (let dy = -r; dy <= r; dy++) { const w = Math.round(Math.sqrt(r * r - dy * dy)); c.fillRect(Math.round(x - w), Math.round(y + dy), 2 * w + 1, 1); } }
  function glowAt(c, x, y, r, col, k) {
    const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col.replace('A', k.toFixed(3))); g.addColorStop(1, col.replace('A', '0'));
    c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  function peaks(c, x, by, list, dark, rim, snow) {
    for (const [dx, h, w] of list) {
      for (let r = 0; r < h; r++) { const half = Math.round(w * r / h); c.fillStyle = dark; c.fillRect(x + dx - half, by - h + r, 2 * half + 1, 1);
        if (snow && r < h * 0.3) { c.fillStyle = snow; c.fillRect(x + dx - half, by - h + r, half + 1, 1); }
        c.fillStyle = rim; c.fillRect(x + dx - half, by - h + r, 1, 1); }
    }
  }
  function drawHints(c, p, a) {
    const t = E.realT / 1000;
    // Emberfall: a red-orange glow flickering inside the cloud, a few sparks
    if (fogged(a, 'emberfall')) { const [x, y] = at('emberfall');
      const k = 0.55 + 0.25 * Math.sin(t * 7.3) * Math.sin(t * 2.1) + 0.2 * Math.sin(t * 13.7);
      glowAt(c, x + 4, y - 8, 44, 'rgba(255,96,36,A)', 0.42 * k); glowAt(c, x + 10, y - 14, 18, 'rgba(255,170,70,A)', 0.4 * k);
      for (let i = 0; i < 7; i++) { const ph = (t * 0.6 + i * 0.37) % 1, sx = x - 20 + ((i * 13) % 40) + Math.sin(t + i) * 2, sy = y - 4 - ph * 34;
        if (hash(5, i, Math.floor(t * 6)) > 0.35) px1(c, sx, sy, 1, 1, ph < 0.5 ? '#ffb45a' : '#ff6a2a'); } }
    // the Black Crown: a crown of black spires through the cloud
    if (fogged(a, 'blackcrown')) { const [x, y] = at('blackcrown');
      peaks(c, x, y - 2, [[-14, 14, 3], [-7, 20, 3], [0, 26, 3], [7, 20, 3], [14, 14, 3]], '#14121e', '#3b3757');
      c.fillStyle = '#14121e'; c.fillRect(x - 17, y - 4, 35, 5);
      if (Math.sin(t * 1.3) > 0.6) px1(c, x, y - 18, 1, 1, '#c0425a'); }
    // the Moon-Throne: its towers standing out of the fog
    if (fogged(a, 'throne')) { const [x, y] = at('throne');
      for (const [dx, h, w] of [[-18, 18, 3], [-9, 26, 4], [0, 36, 5], [9, 26, 4], [18, 18, 3]]) {
        c.fillStyle = '#16131f'; c.fillRect(x + dx - w, y - h, 2 * w + 1, h); peaks(c, x + dx, y - h, [[0, 7, w]], '#16131f', '#45405f');
        if (h > 20) px1(c, x + dx, y - h + 8, 1, 2, 'rgba(255,214,150,' + (0.4 + 0.3 * Math.sin(t * 2 + dx)).toFixed(2) + ')'); } }
    // World's End: the moon glowing faintly above the cloud
    if (fogged(a, 'worldsend')) { const [x, y] = at('worldsend'), my = y - 46, k = 0.75 + 0.25 * Math.sin(t * 0.8);
      glowAt(c, x, my, 40, 'rgba(230,210,255,A)', 0.22 * k); blob(c, x, my, 8, 'rgba(232,222,250,' + (0.55 * k).toFixed(2) + ')'); blob(c, x + 3, my - 2, 6, 'rgba(160,150,190,' + (0.3 * k).toFixed(2) + ')'); }
    // the Mirror Marsh: low mist drifting and reeds standing in it
    if (fogged(a, 'marsh')) { const [x, y] = at('marsh');
      for (let i = 0; i < 4; i++) { const yy = y - 10 + i * 6, off = Math.round(Math.sin(t * 0.5 + i * 1.7) * 8);
        c.fillStyle = 'rgba(176,196,200,' + (0.18 + 0.06 * Math.sin(t + i)).toFixed(2) + ')'; c.fillRect(x - 40 + off + i * 3, yy, 70 - i * 8, 2); }
      for (let i = 0; i < 18; i++) { const rx = x - 34 + ((i * 29) % 68), h = 3 + ((i * 7) % 5), sw = Math.sin(t * 1.4 + i) > 0.7 ? 1 : 0;
        c.fillStyle = '#1f2a24'; c.fillRect(rx, y + 6 - h + ((i * 11) % 9), 1, h); px1(c, rx + sw, y + 5 - h + ((i * 11) % 9), 1, 1, '#3a4a38'); } }
    // the Winter Abbey: snow peaks through the cloud
    if (fogged(a, 'abbey')) { const [x, y] = at('abbey');
      peaks(c, x, y - 6, [[-26, 18, 14], [-8, 28, 18], [14, 22, 15], [30, 14, 10]], '#1c1b2a', '#5a5878', '#b9bdd6'); }
    // Port Vesper: harbour lights blinking low in the fog
    if (fogged(a, 'vesper')) { const [x, y] = at('vesper');
      for (let i = 0; i < 6; i++) { const on = hash(9, i, Math.floor(t * 1.5 + i * 0.4)) > 0.3; if (on) px1(c, x - 26 + i * 10, y + 2 + ((i * 5) % 7), 1, 1, '#ffd27a'); }
      glowAt(c, x + 26, y - 14, 14, 'rgba(255,220,140,A)', 0.25 + 0.2 * Math.max(0, Math.sin(t * 2.2))); }
    // the Jungle: a canopy pushing up through the cloud; it shivers when something roars in it
    if (fogged(a, 'jungle')) { const [x, y] = at('jungle'), sh = K.roarAt && E.realT - K.roarAt < 900 ? Math.round(Math.sin(E.realT / 30)) : 0;
      const T = [[-40, 2, 9], [-26, -8, 11], [-10, -14, 12], [8, -10, 11], [24, -4, 10], [38, 4, 8], [-30, 10, 7], [0, 4, 9], [20, 10, 7]];
      c.globalAlpha = 0.8;
      T.forEach(([dx, dy, r], i) => { blob(c, x + dx + (i % 2 ? sh : -sh), y + dy, r, '#0a140d'); blob(c, x + dx - 2 + (i % 2 ? sh : -sh), y + dy - 3, Math.max(2, r - 5), '#10200f'); });
      c.globalAlpha = 1;
      if (sh) for (let i = 0; i < 5; i++) { const k = (E.realT - K.roarAt) / 900; px1(c, x - 10 + i * 6 + k * 14, y - 22 - k * 20 - (i % 2) * 3, 1, 1, '#0a120c'); } }
  }

  // ---- the map, the road, the clearings -----------------------------------------------------------
  K.draw = function (ctx, p, opt) {
    opt = opt || {};
    if (!init()) { ctx.fillStyle = '#07060d'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); return false; }
    stepGlide(); clampCam();
    ctx.fillStyle = '#07060d'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    const vw = (W + 2 * E.OX) / SC, vh = H / SC, im = E.img.kingdom;
    // the part of the picture on screen (and where it lands, when the camera looks past an edge)
    const sx = Math.max(0, K.cam.x), sy = Math.max(0, K.cam.y), ex = Math.min(K.IW, K.cam.x + vw), ey = Math.min(K.IH, K.cam.y + vh);
    if (ex > sx && ey > sy) {
      const [dx, dy] = K.toScreen(sx, sy);
      ctx.save(); ctx.imageSmoothingEnabled = false;
      ctx.drawImage(im, sx, sy, ex - sx, ey - sy, Math.round(dx), Math.round(dy), Math.round((ex - sx) * SC), Math.round((ey - sy) * SC));
      ctx.restore();
    }
    const a = amounts(p);
    drawRoad(ctx, p, a);
    drawFog(ctx, p, a);
    roar(p, a, opt.quiet);
    return true;
  };
  // the cleared road glows gold; the next leg is a dotted line (where the fog lets it show)
  function drawRoad(ctx, p, a) {
    const path = pts => { ctx.beginPath(); pts.forEach((q, i) => { const [x, y] = K.toScreen(q[0], q[1]); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); };
    ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    const lit = D.legs.filter(L => passed(p, L.from) && reached(p, L.to) && a[L.to] >= 1);
    const pulse = 0.75 + 0.25 * Math.sin(E.realT / 500);
    ctx.globalCompositeOperation = 'lighter';
    for (const L of lit) { path(L.pts); ctx.strokeStyle = 'rgba(255,170,60,' + (0.22 * pulse).toFixed(3) + ')'; ctx.lineWidth = 9 * SC; ctx.stroke(); ctx.lineWidth = 4.5 * SC; ctx.strokeStyle = 'rgba(255,190,80,0.3)'; ctx.stroke(); }
    ctx.globalCompositeOperation = 'source-over';
    for (const L of lit) { path(L.pts); ctx.strokeStyle = '#ffcc5a'; ctx.lineWidth = 1.5 * SC; ctx.stroke(); }
    // the way on: dotted from each place reached toward the next
    ctx.fillStyle = 'rgba(240,228,210,0.8)';
    for (const L of D.legs) if (reached(p, L.from) && a[L.from] >= 1 && !(passed(p, L.from) && reached(p, L.to))) {
      L.pts.forEach((q, i) => { if (i % 2) return; const [x, y] = K.toScreen(q[0], q[1]); ctx.fillRect(Math.round(x) - SC, Math.round(y) - SC, 2 * SC, 2 * SC); });
    }
    ctx.restore();
  }
  // something roars in the jungle while it is under fog and on screen (an existing low rumble, slowed)
  function roar(p, a, quiet) {
    if (quiet || !fogged(a, 'jungle')) return;
    const c = D.center.jungle, [x, y] = K.toScreen(c[0], c[1]);
    const on = x > -E.OX - 100 && x < W + E.OX + 100 && y > -100 && y < H + 100;
    if (!on) { K.roarNext = null; return; }
    if (K.roarNext == null) K.roarNext = E.realT + 3500 + Math.random() * 4000;
    if (E.realT >= K.roarNext) {
      K.roarAt = E.realT; K.roarNext = E.realT + 16000 + Math.random() * 10000;
      E.audio.play('rumble', { vol: 0.22, rate: 0.62, pan: Math.max(-0.8, Math.min(0.8, (x - W / 2) / W)) });
    }
  }

  // ---- the fog lifting -------------------------------------------------------------------------------
  // places reached since the map last saw them: held under fog until start() (after the camera arrives)
  K.prepareLift = function (p, seen) {
    if (!init()) return [];
    const now = K.revealed(p), fresh = seen ? now.filter(j => !seen.includes(j)) : [];
    K.lift = fresh.length ? { ids: fresh, t0: null, ms: 1900 } : null;
    return now;
  };
  K.startLift = function () {
    if (!K.lift || K.lift.t0 != null) return;
    K.lift.t0 = E.realT; E.audio.play('wind', { vol: 0.35, rate: 0.9 });
  };
})(window);
