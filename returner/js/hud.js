/* The interface, laid out exactly where the reference has it, drawn from the frames cut
 * out of the reference (assets/ui). Live values are drawn into the cleaned frames. */
(function (root) {
  'use strict';
  const E = root.E, W = E.W, H = E.H;
  const FONT = '"Chakra Petch"';
  const COL = { text: '#efe6ee', dim: '#a99fb8', pink: '#ff5f97', crimson: '#f0457a', gold: '#ffd27a', cyan: '#8fe6ff', shadow: '#120d20' };

  const U = root.HUD = {
    show: { top: 1, menu: 0, info: 0, cards: 1, context: 0, defense: 0, turn: 1 },
    menu: { items: [], sel: 0, title: null, mode: 'root' },
    info: null, context: null, contextQueue: [], cards: {}, active: null, targetPick: null,
    turnSlots: [], defense: { cue: 0, label: '', btn: null }, hover: null, boss: { name: ((root.Battle && root.Battle.VARRIC.name) || 'Varric') + ' — The Returner', wields: 'Skybreaker', tags: [] },
  };

  function img(k) { return E.img['ui_' + k]; }

  /* A skill's icon (assets/icons/skills.png, tools/pack_vfx.py): which of the packs' icons fits what the
   * action does (heals, guards, hides, a shot, a sweep, a blow, fire or frost by its name...), drawn in
   * its owner's colour family. U.skillIcon(act, rgb) -> { row, col } in the atlas, or null. */
  const ICON_FAMS = { gold: 0, crimson: 1, cyan: 2, violet: 3, silver: 4 };
  function iconFam(rgb) {
    if (!rgb) return 'silver';
    const [r, g, b] = rgb, mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    if (mx - mn < 50) return 'silver';
    if (r === mx) return g > 150 ? 'gold' : 'crimson';
    if (b === mx) return r > 140 ? 'violet' : 'cyan';
    return 'cyan';
  }
  function iconName(act) {
    const n = act.name.toLowerCase(), el = root.Hints && root.Hints.elementOf(act.name, act);
    if (act.combo) return 'warrior_7';
    if (act.kind === 'support' || act.target !== 'enemy') {
      if (act.heal || act.healParty || act.healSelf || act.revive || act.reviveAll) return 'warlock_4';
      if (act.buff || act.haste) return 'psi_10';
      if (act.moonstep || /veil|vanish|mist|smoke|step|slip|rigging|sea legs|squat/.test(n)) return 'rogue_8';
      if (act.barrier || act.guard || act.intercept || act.bulwark || act.barrierSelf || /guard|shield|line|hide|sanctuary|place|fast|lee|reflect|riposte/.test(n)) return act.barrier ? 'warlock_1' : 'warrior_3';
      return act.ult ? 'psi_5' : 'psi_8';
    }
    if (el === 'fire') return act.kind === 'mag' ? 'warlock_2' : 'warrior_2';
    if (el === 'frost') return 'psi_2';
    if (act.kind === 'mag') {
      if (/tide|sea|riptide|drown|pearl|undertow|flood/.test(n)) return 'warlock_3';
      if (act.delay || act.weaken || /hex|curse|draught|redact|blot/.test(n)) return 'warlock_6';
      if (/glass|mirror|shatter|face|read|note|draft|eye/.test(n)) return 'psi_3';
      if (/coil|spark|gear|clock/.test(n)) return 'psi_1';
      return act.ult ? 'psi_5' : 'psi_4';
    }
    if (act.ranged) return act.sweep || /volley|hail|grapeshot|broadside|string|box|nine/.test(n) ? 'rogue_6' : 'warrior_10';
    if (/\bnet\b|chain|snare|reel|trip|gaff|pull|undertow|\blash|whirl|line/.test(n)) return 'warlock_5';
    if (act.sweep || /sweep|whirl|arc|wind|devil|circling|moonfall/.test(n)) return 'warrior_5';
    if (/slam|smash|crush|break|leap|flop|fall|bash|hammer|anvil|weight|ride down|hooves|push/.test(n)) return 'warrior_4';
    if (act.pierces || /thrust|pierc|lunge|spear|point|stab|mark|shot|head/.test(n)) return 'warrior_6';
    if (/seams|cross|twin|moons|feint|pick|trick|tails|echo/.test(n)) return 'rogue_5';
    if (/cut|thread|edge|slash|verdict/.test(n)) return 'rogue_3';
    return act.ult ? 'warrior_9' : 'warrior_8';
  }
  U.skillIcon = function (act, rgb) {
    const m = E.iconm; if (!m || !act || !E.img.icons_skills) return null;
    const row = m.icons.indexOf(iconName(act)), col = ICON_FAMS[iconFam(rgb)];
    return row < 0 ? null : { row, col, name: iconName(act) };
  };
  function drawSkillIcon(ctx, si, x, y, size, dim) {
    const im = E.img.icons_skills, s = (E.iconm && E.iconm.size) || 32; if (!im || !si) return;
    ctx.save(); ctx.imageSmoothingEnabled = false; if (dim) ctx.globalAlpha *= 0.45;
    ctx.drawImage(im, si.col * s, si.row * s, s, s, Math.round(x), Math.round(y), size, size);
    ctx.strokeStyle = 'rgba(20,12,32,0.9)'; ctx.lineWidth = 2; ctx.strokeRect(Math.round(x) + 1, Math.round(y) + 1, size - 2, size - 2);
    ctx.restore();
  }
  function txt(ctx, s, x, y, size, color, opt) {
    opt = opt || {};
    ctx.font = `${opt.weight || 500} ${size}px ${opt.font || FONT}`;
    // a long name shrinks to fit its room (down to two thirds), rather than running out of it
    if (opt.maxW) { const w0 = ctx.measureText(s).width; if (w0 > opt.maxW) { size = Math.max(size * 0.66, size * opt.maxW / w0); ctx.font = `${opt.weight || 500} ${size}px ${opt.font || FONT}`; } }
    ctx.textAlign = opt.align || 'left'; ctx.textBaseline = opt.base || 'middle';
    if (opt.shadow !== false) { ctx.fillStyle = 'rgba(10,6,20,0.85)'; ctx.fillText(s, x + 2, y + 2); }
    ctx.fillStyle = color; ctx.fillText(s, x, y);
  }
  function fitLines(ctx, s, maxW, size) {
    ctx.font = `500 ${size}px ${FONT}`;
    const out = []; let cur = '';
    for (const w of s.split(/\s+/).filter(Boolean)) {
      const t = cur ? cur + ' ' + w : w;
      if (cur && ctx.measureText(t).width > maxW) { out.push(cur); cur = w; } else cur = t;
    }
    if (cur) out.push(cur);
    return out;
  }
  // text with {highlighted} words
  function rich(ctx, s, x, y, size, base, hi) {
    ctx.font = `500 ${size}px ${FONT}`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    const parts = s.split(/(\{[^}]+\})/);
    for (const p of parts) {
      if (!p) continue;
      const isHi = p[0] === '{';
      const t = isHi ? p.slice(1, -1) : p;
      ctx.fillStyle = 'rgba(10,6,20,0.85)'; ctx.fillText(t, x + 2, y + 2);
      ctx.fillStyle = isHi ? hi : base; ctx.fillText(t, x, y);
      x += ctx.measureText(t).width;
    }
  }
  U.txt = txt; U.rich = rich; U.COL = COL; U.fitLines = fitLines; U.FONT = FONT;

  // Stretch a frame cut from the reference without smearing it: corners stay at an even
  // scale, edges and centre stretch from a thin strip in the middle of each side.
  function nine(ctx, im, x, y, w, h, b, bs) {
    if (!im) return;
    const sw = im.width, sh = im.height, B = b * bs, mx = Math.floor(sw / 2) - 1, my = Math.floor(sh / 2) - 1;
    ctx.drawImage(im, 0, 0, b, b, x, y, B, B);
    ctx.drawImage(im, sw - b, 0, b, b, x + w - B, y, B, B);
    ctx.drawImage(im, 0, sh - b, b, b, x, y + h - B, B, B);
    ctx.drawImage(im, sw - b, sh - b, b, b, x + w - B, y + h - B, B, B);
    ctx.drawImage(im, mx, 0, 2, b, x + B, y, w - 2 * B, B);
    ctx.drawImage(im, mx, sh - b, 2, b, x + B, y + h - B, w - 2 * B, B);
    ctx.drawImage(im, 0, my, b, 2, x, y + B, B, h - 2 * B);
    ctx.drawImage(im, sw - b, my, b, 2, x + w - B, y + B, B, h - 2 * B);
    ctx.drawImage(im, mx, my, 2, 2, x + B, y + B, w - 2 * B, h - 2 * B);
  }
  // the pointed highlight bar at any length: ends keep their shape, the middle stretches
  function hbar(ctx, im, x, y, w, h) {
    if (!im) return;
    const e = 22, k = h / im.height, ew = Math.round(e * k);
    ctx.drawImage(im, 0, 0, e, im.height, x, y, ew, h);
    ctx.drawImage(im, im.width - e, 0, e, im.height, x + w - ew, y, ew, h);
    ctx.drawImage(im, e, 0, im.width - 2 * e, im.height, x + ew, y, w - 2 * ew, h);
  }
  U.nine = nine; U.hbar = hbar;

  // ---- the author's interface kit (assets/ui/kit.png + kit.json, tools/pack_ui.py) ------------------
  // kit(ctx, name, x, y, w, h, o): a piece at a whole-number pixel scale (o.k, or the largest that fits,
  // at most 3). Sliced pieces stretch their edges between the corners; an ornament in the middle of an
  // edge (sx/sy) is drawn once at its own size. o.alpha dims it (locked rows). Unsliced pieces fill the box.
  function kitPiece(name) { const m = E.kitm && E.kitm[name]; return m && E.img.ui_kit ? m : null; }
  function kitK(m, w, h, want) {
    const bw = (m.l || 0) + (m.r || 0) + 2 * (m.sx || 0), bh = (m.t || 0) + (m.b || 0) + 2 * (m.sy || 0);
    let k = want || 3;
    while (k > 1 && ((bw && bw * k > w) || (bh && bh * k > h))) k--;
    return k;
  }
  function kit(ctx, name, x, y, w, h, o) {
    const m = kitPiece(name); if (!m) return false;
    o = o || {};
    const im = E.img.ui_kit, sm = ctx.imageSmoothingEnabled;
    x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h);
    ctx.save(); ctx.imageSmoothingEnabled = false;
    if (o.alpha != null) ctx.globalAlpha *= o.alpha;
    const d = (sx, sy, sw, sh, dx, dy, dw, dh) => { if (sw > 0 && sh > 0 && dw > 0 && dh > 0) ctx.drawImage(im, m.x + sx, m.y + sy, sw, sh, dx, dy, dw, dh); };
    const L = m.l || 0, T = m.t || 0, R = m.r || 0, Bm = m.b || 0;
    if (!L && !T && !R && !Bm) {
      // a whole piece: a three-part strip when it has a middle ornament (the divider), else stretched
      if (m.sx) {
        const k = Math.max(1, Math.min(o.k || 3, Math.floor(h / m.h) || 1)), dh = m.h * k, dy = y + Math.round((h - dh) / 2);
        const cx = Math.floor(m.w / 2), sw = 2 * m.sx, dcx = x + Math.round(w / 2);
        d(0, 0, cx - m.sx, m.h, x, dy, dcx - m.sx * k - x, dh);
        d(cx + m.sx, 0, m.w - cx - m.sx, m.h, dcx + m.sx * k, dy, x + w - dcx - m.sx * k, dh);
        d(cx - m.sx, 0, sw, m.h, dcx - m.sx * k, dy, sw * k, dh);
      } else d(0, 0, m.w, m.h, x, y, w, h);
      ctx.restore(); ctx.imageSmoothingEnabled = sm; return true;
    }
    if (!T && !Bm) {
      // horizontal-only pieces (bars, pills): the ends at the bar's height, the middle stretched
      const kk = h / m.h, le = Math.round(L * kk), re = Math.round(R * kk);
      if (!o.capsOnly) d(L, 0, m.w - L - R, m.h, x + le, y, w - le - re, h);
      d(0, 0, L, m.h, x, y, le, h); d(m.w - R, 0, R, m.h, x + w - re, y, re, h);
      ctx.restore(); ctx.imageSmoothingEnabled = sm; return true;
    }
    const k = kitK(m, w, h, o.k);
    const l = L * k, t = T * k, r = R * k, b = Bm * k, iw = m.w - L - R, ih = m.h - T - Bm;
    // the centre, then the four edges, then the corners over them
    d(L, T, iw, ih, x + l, y + t, w - l - r, h - t - b);
    const edgeH = (sy0, sh, dy, dh) => {           // a top or bottom edge, ornament kept whole
      if (m.sx && T) {
        const cx = Math.floor(m.w / 2), dcx = x + Math.round(w / 2), s = m.sx;
        d(L, sy0, cx - s - L, sh, x + l, dy, dcx - s * k - x - l, dh);
        d(cx + s, sy0, m.w - R - cx - s, sh, dcx + s * k, dy, x + w - r - dcx - s * k, dh);
        d(cx - s, sy0, 2 * s, sh, dcx - s * k, dy, 2 * s * k, dh);
      } else d(L, sy0, iw, sh, x + l, dy, w - l - r, dh);
    };
    const edgeV = (sx0, sw, dx, dw) => {
      if (m.sy && L) {
        const cy = Math.floor(m.h / 2), dcy = y + Math.round(h / 2), s = m.sy;
        d(sx0, T, sw, cy - s - T, dx, y + t, dw, dcy - s * k - y - t);
        d(sx0, cy + s, sw, m.h - Bm - cy - s, dx, dcy + s * k, dw, y + h - b - dcy - s * k);
        d(sx0, cy - s, sw, 2 * s, dx, dcy - s * k, dw, 2 * s * k);
      } else d(sx0, T, sw, ih, dx, y + t, dw, h - t - b);
    };
    if (T) edgeH(0, T, y, t);
    if (Bm) edgeH(m.h - Bm, Bm, y + h - b, b);
    if (L) edgeV(0, L, x, l);
    if (R) edgeV(m.w - R, R, x + w - r, r);
    if (L && T) d(0, 0, L, T, x, y, l, t);
    if (R && T) d(m.w - R, 0, R, T, x + w - r, y, r, t);
    if (L && Bm) d(0, m.h - Bm, L, Bm, x, y + h - b, l, b);
    if (R && Bm) d(m.w - R, m.h - Bm, R, Bm, x + w - r, y + h - b, r, b);
    ctx.restore(); ctx.imageSmoothingEnabled = sm; return true;
  }
  // a whole piece at an integer scale, centred on (cx, cy)
  function kitAt(ctx, name, cx, cy, k, o) {
    const m = kitPiece(name); if (!m) return false;
    return kit(ctx, name, Math.round(cx - m.w * k / 2), Math.round(cy - m.h * k / 2), m.w * k, m.h * k, o);
  }
  // a framed row in its state: normal, picked, bright, locked
  const FRAME = { normal: 'frame', sel: 'frame_sel', hi: 'frame_hi', lock: 'frame_lock' };
  function kitFrame(ctx, state, x, y, w, h, o) {
    const n = FRAME[state] || 'frame', m = kitPiece(n); if (!m) return false;
    // the halo frame's glow sits outside the row: grow it to match
    if (n === 'frame_sel') { const k = kitK(m, w, h, o && o.k), g = 4 * k; return kit(ctx, n, x - g, y - g, w + 2 * g, h + 2 * g, Object.assign({}, o, { k })); }
    return kit(ctx, n, x, y, w, h, Object.assign({}, o, state === 'lock' ? { alpha: 0.75 } : null));
  }
  // a bar in the kit's frame: the fill (a colour or a gradient) inside the trough, then the frame over it
  function kitBar(ctx, x, y, w, h, frac, fill, o) {
    const m = kitPiece('bar'); if (!m) return false;
    o = o || {};
    const kk = h / m.h, le = Math.round((m.l || 16) * kk), re = Math.round((m.r || 10) * kk);
    // the trough runs from just inside the left cap to just inside the right one
    const ix = Math.round(x + le - 2 * kk), iy = Math.round(y + 4 * kk), iw = Math.round(w - le - re + 3 * kk), ih = Math.max(2, Math.round(h - 8 * kk));
    kit(ctx, 'bar', x, y, w, h);
    const fw = Math.round(iw * Math.max(0, Math.min(1, frac)));
    if (fw > 0) {
      if (fill && fill.width) ctx.drawImage(fill, 0, 0, Math.min(fill.width, Math.max(1, Math.round(fill.width * fw / iw))), fill.height, ix, iy, fw, ih);
      else { ctx.fillStyle = fill; ctx.fillRect(ix, iy, fw, ih); }
    }
    if (o.ghost != null && o.ghost > frac) { ctx.fillStyle = o.ghostCol || 'rgba(255,240,220,0.55)'; ctx.fillRect(Math.round(ix + iw * frac), iy, Math.round(iw * (Math.min(1, o.ghost) - frac)), ih); }
    kit(ctx, 'bar', x, y, w, h, { capsOnly: true });
    return { ix, iy, iw, ih };
  }
  U.kit = kit; U.kitAt = kitAt; U.kitFrame = kitFrame; U.kitBar = kitBar; U.kitPiece = kitPiece;

  // ---- large interface (phones): a column of big buttons on the right edge --------------------
  const LG = { rowH: 78, w: 430, pad: 20 };
  U.LG = LG;
  // the big list is used on phones for every menu, and everywhere for the journey screens
  // ('list' mode: any number of rows, wider); f shrinks it on large screens
  U.bigMenu = () => E.large || U.menu.mode === 'list';
  function menuLayout() {
    const f = E.large ? 1 : 0.74, list = U.menu.mode === 'list';
    const n = U.menu.items.length, rh = Math.round(LG.rowH * f), pad = Math.round(LG.pad * f);
    // a long list scrolls: a window of rows around the selection (rows outside it are null)
    const max = Math.max(3, Math.floor((H - 40 - pad * 2) / rh)), vis = Math.min(n, max);
    const first = n > max ? Math.max(0, Math.min(n - max, U.menu.sel - Math.floor(max / 2))) : 0;
    const w = Math.round((list ? 600 : LG.w) * f), h = vis * rh + pad * 2;
    const x = W + E.OX - 16 - w, y = H - 14 - h;
    return { x, y, w, h, f, rh, first, more: { up: first > 0, down: first + vis < n },
      rows: U.menu.items.map((_, i) => i >= first && i < first + vis ? y + pad + (i - first) * rh : null) };
  }
  U.menuLayout = menuLayout;

  // ---- boss panel ------------------------------------------------------------------
  function drawBoss(ctx, st) {
    const k = U.show.top; if (k <= 0) return;
    ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * -40);
    if (!kit(ctx, 'frame', 18, 12, 414, 88, { k: 2 })) ctx.drawImage(img('boss_panel'), 18, 12);
    const por = E.img['por_' + (U.boss.portrait || st.boss || 'varric') + '_panel']; if (por) ctx.drawImage(por, 30, 20);
    if (st.phase >= 2) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.25 + 0.15 * Math.sin(E.t / 300); ctx.fillStyle = st.phase >= 3 ? '#ffc04a' : '#ff3d8a'; ctx.fillRect(30, 20, 81, 72); ctx.restore(); }
    txt(ctx, U.boss.name, 129, 43, U.boss.name.length > 24 ? 23 : 26, COL.text);
    ctx.font = `500 22px ${FONT}`;
    const v = st.actors[U.boss.id] || st.actors[st.boss || 'varric'] || st.actors[st.enemies[0]];
    if (!v) { ctx.restore(); return; }
    if (U._hpFor !== v.id) { U._hpFor = v.id; U._hpShow = null; }   // the strip follows whichever enemy is in focus
    const lab = U.boss.wields ? 'Wields:' : 'Lv ' + v.lv;
    txt(ctx, lab, 129, 75, 22, COL.dim);
    const wx = 129 + ctx.measureText(lab + ' ').width + 2;
    txt(ctx, U.boss.wields || U.boss.sub || '', wx, 75, 22, COL.crimson);
    // HP and Break: slim strips just under the panel
    const hpK = v.hp / v.maxHp;
    U._hpShow = U._hpShow == null ? hpK : U._hpShow + (hpK - U._hpShow) * 0.06;
    ctx.fillStyle = 'rgba(10,6,20,0.85)'; ctx.fillRect(28, 104, 394, 6);
    ctx.fillStyle = '#ffd6e4'; ctx.fillRect(28, 104, 394 * U._hpShow, 6);
    ctx.fillStyle = '#c32f63'; ctx.fillRect(28, 104, 394 * hpK, 6);
    const bk = v.broken ? 1 : v.brk / v.brkMax;
    ctx.fillStyle = 'rgba(10,6,20,0.85)'; ctx.fillRect(28, 111, 394, 3);
    ctx.fillStyle = v.broken ? (Math.floor(E.t / 120) % 2 ? '#fff4c0' : '#ffb03a') : '#e8b45a'; ctx.fillRect(28, 111, 394 * bk, 3);
    // status tags under the panel
    let x = 24;
    const extra = v.burn ? [{ t: (v.burn.name || 'Burning').toUpperCase() + ' ' + v.burn.turns, c: '#ff8a5a' }] : [];
    for (const tag of U.boss.tags.concat(extra)) {
      ctx.font = `600 17px ${FONT}`;
      const w = ctx.measureText(tag.t).width + 26;
      ctx.fillStyle = 'rgba(22,20,42,0.88)'; ctx.fillRect(x, 122, w, 26);
      ctx.strokeStyle = tag.c; ctx.lineWidth = 2; ctx.strokeRect(x + 1, 123, w - 2, 24);
      ctx.fillStyle = tag.c; ctx.save(); ctx.translate(x + 11, 135); ctx.rotate(Math.PI / 4); ctx.fillRect(-3.5, -3.5, 7, 7); ctx.restore();
      txt(ctx, tag.t, x + 20, 135, 17, tag.c, { weight: 600, shadow: false });
      x += w + 8;
    }
    ctx.restore();
  }

  // ---- turn order -----------------------------------------------------------------------
  const SLOT_X4 = [1306, 1381, 1464, 1551], SLOT_X5 = [1221, 1306, 1381, 1464, 1551];
  let SLOT_X = SLOT_X4;
  const DIAMONDS = [1335, 1418, 1503, 1590, 1635];
  U.setTurnOrder = function (ids) {
    // keep existing entries so they slide; new ones enter from the right
    const old = U.turnSlots;
    // a party of four shows five slots (the boss stays in view)
    SLOT_X = U._party.length > 3 ? SLOT_X5 : SLOT_X4;
    const next = ids.slice(0, SLOT_X.length).map((id, i) => {
      const prev = old.find(o => o.id === id && !o.used);
      if (prev) { prev.used = true; return { id, x: prev.x, y: prev.y, a: 1, target: SLOT_X[i] }; }
      return { id, x: SLOT_X[i] + 70, y: 51, a: 0, target: SLOT_X[i] };
    });
    for (const o of old) o.used = false;
    U.turnSlots = next;
  };
  function drawTurn(ctx, st) {
    const k = U.show.turn; if (k <= 0) return;
    ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * -40);
    const tl = img('timeline');
    if (SLOT_X.length > 4) ctx.drawImage(tl, 0, 0, 40, tl.height, 1203, 92, 85, tl.height);
    ctx.drawImage(tl, 1288, 92);
    for (let i = 0; i < U.turnSlots.length; i++) {
      const s = U.turnSlots[i];
      s.x += (s.target - s.x) * Math.min(1, E.dt / 90); s.a = Math.min(1, s.a + E.dt / 250);
      const who = st.actors[s.id];
      const p = E.img['por_' + ((who && who.kind) || s.id) + '_turn']; if (!p) continue;
      const ko = who && who.ko;
      ctx.save(); ctx.globalAlpha = k * s.a * (ko ? 0.4 : 1);
      ctx.drawImage(p, Math.round(s.x), 14);
      if (i === 0) {   // current turn: bright parallelogram frame
        const x0 = Math.round(s.x), w = p.width - 1, h = p.height - 1;
        ctx.strokeStyle = '#f6f2ff'; ctx.lineWidth = 3; ctx.shadowColor = 'rgba(255,255,255,0.8)'; ctx.shadowBlur = 8;
        ctx.beginPath(); ctx.moveTo(x0 + 13, 15); ctx.lineTo(x0 + w, 15); ctx.lineTo(x0 + w - 12, 14 + h); ctx.lineTo(x0 + 1, 14 + h); ctx.closePath(); ctx.stroke();
      }
      // two of a kind: the letter tells them apart
      if (who && who.side === 'enemy' && st.group && / [A-D]$/.test(who.name)) {
        ctx.shadowBlur = 0; txt(ctx, who.name.slice(-1), Math.round(s.x) + p.width - 24, 72, 18, '#fff4f8', { weight: 700 });
      }
      ctx.restore();
    }
    // the diamond under the current slot is white (as in the reference)
    ctx.save(); ctx.translate(DIAMONDS[0], 102); ctx.rotate(Math.PI / 4);
    ctx.fillStyle = '#ffffff'; ctx.shadowColor = '#fff'; ctx.shadowBlur = 6; ctx.fillRect(-5, -5, 10, 10); ctx.restore();
    ctx.restore();
  }

  // ---- action menu --------------------------------------------------------------------------
  const ROWS = [568, 609, 648, 689, 727];
  U.ROWS = ROWS;
  U.setMenu = function (items, mode, sel) {
    U.menu.items = items; U.menu.mode = mode; U.menu.sel = Math.min(sel || 0, items.length - 1);
  };
  function drawMenu(ctx) {
    const k = U.show.menu; if (k <= 0.01) return;
    ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.3); ctx.translate((1 - k) * -320, 0);
    const items = U.menu.items;
    const sub = U.menu.mode !== 'root';
    const rows = sub ? items.map((_, i) => 563 + i * 38) : ROWS;
    const mp = img('menu_panel');
    if (kitPiece('frame')) {
      const hp = !sub && items.length < ROWS.length ? Math.round(rows[items.length - 1] - 528 + 24) + 18 : sub ? Math.max(232, rows[items.length - 1] - 528 + 42) : 232;
      kit(ctx, 'frame', 40, 528, 265, hp, { k: 2 });
    } else if (!sub && items.length < ROWS.length) {
      // shorter list: the panel's top down to the last row, then its bottom edge
      const hTop = Math.round(rows[items.length - 1] - 528 + 24), edge = 18;
      ctx.drawImage(mp, 0, 0, mp.width, hTop, 40, 528, mp.width, hTop);
      ctx.drawImage(mp, 0, mp.height - edge, mp.width, edge, 40, 528 + hTop, mp.width, edge);
    } else ctx.drawImage(mp, 40, 528);
    for (let i = 0; i < items.length; i++) {
      const it = items[i], y = rows[i];
      const on = i === U.menu.sel;
      if (on) {
        if (!kitFrame(ctx, 'sel', 56, y - 20, 230, 40, { k: 1 })) ctx.drawImage(img('menu_highlight'), 56, y - 20);
        const bob = Math.sin(E.realT / 180) * 3;
        ctx.drawImage(img('menu_arrow'), 24 + bob, y - 15);
      }
      const col = it.ok === false ? '#6f6680' : COL.text;
      if (!sub) {
        const ic = img('icon_' + it.icon); if (ic) ctx.drawImage(ic, 68, y - 16);
        txt(ctx, it.label, 115, y, 24, col);
      } else {
        if (it.si) drawSkillIcon(ctx, it.si, 64, y - 14, 28, it.ok === false);
        txt(ctx, it.label, it.si ? 98 : 72, y, it.label.length > 20 || (it.si && it.label.length > 16) ? 17 : 20, col);
        if (it.cost) txt(ctx, it.cost, 282, y, 16, it.ok === false ? '#6f6680' : (it.costCol || COL.cyan), { align: 'right' });
      }
    }
    ctx.restore();
  }

  function drawMenuLarge(ctx) {
    const k = U.show.menu; if (k <= 0.01) return;
    const L = menuLayout(), items = U.menu.items, sub = U.menu.mode !== 'root', rh = L.rh, f = L.f;
    ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.3); ctx.translate((1 - k) * 480, 0);
    if (!kit(ctx, 'frame', L.x, L.y, L.w, L.h, { k: 3 })) nine(ctx, img('menu_panel'), L.x, L.y, L.w, L.h, 18, 2);
    if (L.more.up || L.more.down) {
      ctx.fillStyle = COL.dim;
      const tri = (cx, cy, d) => { ctx.beginPath(); ctx.moveTo(cx - 12 * f, cy); ctx.lineTo(cx + 12 * f, cy); ctx.lineTo(cx, cy + d * 12 * f); ctx.fill(); };
      if (L.more.up) tri(L.x + L.w / 2, L.y + 14 * f, -1);
      if (L.more.down) tri(L.x + L.w / 2, L.y + L.h - 14 * f, 1);
    }
    for (let i = 0; i < items.length; i++) {
      if (L.rows[i] == null) continue;
      const it = items[i], y = L.rows[i], on = i === U.menu.sel, cy = y + rh / 2;
      if (on) {
        if (!kitFrame(ctx, 'sel', L.x + 14 * f, y + 5 * f, L.w - 28 * f, rh - 10 * f, { k: 2 })) hbar(ctx, img('menu_highlight'), L.x + 14 * f, y + 5 * f, L.w - 28 * f, rh - 10 * f);
        const bob = Math.sin(E.realT / 180) * 4, ar = img('menu_arrow');
        if (ar) ctx.drawImage(ar, L.x - 44 * f + bob, cy - 23 * f, 57 * f, 45 * f);
      } else if (i < items.length - 1 && !(i + 1 === U.menu.sel)) {
        ctx.fillStyle = 'rgba(200,180,220,0.13)'; ctx.fillRect(L.x + 34 * f, y + rh - 1, L.w - 68 * f, 2);
      }
      const col = it.ok === false ? '#6f6680' : COL.text;
      if (!sub) {
        const ic = img('icon_' + it.icon); if (ic) ctx.drawImage(ic, L.x + 40 * f, cy - 24 * f, 51 * f, 48 * f);
        txt(ctx, it.label, L.x + 112 * f, cy + 1, 36 * f, col, { weight: 600 });
      } else {
        if (it.si) drawSkillIcon(ctx, it.si, L.x + 34 * f, cy - 20 * f, Math.round(40 * f), it.ok === false);
        txt(ctx, it.label, L.x + (it.si ? 84 : 40) * f, cy + 1, (it.label.length > 22 ? 26 : it.label.length > 18 ? 28 : 31) * f * (it.si && it.label.length > 16 ? 0.9 : 1), col, { weight: 600 });
        if (it.cost) txt(ctx, it.cost, L.x + L.w - 46 * f, cy + 1, 25 * f, it.ok === false && !it.costCol ? '#6f6680' : (it.costCol || COL.cyan), { align: 'right', weight: 600 });
      }
    }
    ctx.restore();
  }

  // ---- the action ring: round commands around the hero whose turn it is ------------------------------
  // U.ring = { id, mode, root (ROOT items), rootSel, key }: set by the game while a hero chooses.
  // Root mode: the buttons are the menu (U.menu.items). In a category the buttons stay (that one lit) and
  // the category's cards stand beside them; the cards are then the menu.
  const RING_ANG = [180, 232, 292, 98, 138];          // Attack, Skills, Techniques, Items, Defend (degrees, screen y down)
  const ringOn = () => !!(U.ring && root.G && root.G.screen === 'battle');
  U.ringOn = ringOn;
  const ringF = () => (E.large ? 1.45 : 1);
  function ringCentre() {
    const S = root.Scene, a = S && U.ring && S.actors[U.ring.id];
    if (!a) return { x: 520, y: 520 };
    const c = a.center(), p = S.toScreen(c.x, c.y);
    return { x: p.x, y: p.y };
  }
  // which way the foes stand from the hero on screen: the buttons go behind, the cards towards them
  function foeSide(c) {
    const S = root.Scene, st = root.G && root.G.st; if (!S || !st) return 1;
    let sx = 0, n = 0;
    for (const id of st.enemies) { const a = S.actors[id]; if (!a || st.actors[id].ko) continue; const q = a.center(); sx += S.toScreen(q.x, q.y).x; n++; }
    return n && sx / n < c.x ? -1 : 1;
  }
  function ringLayout() {
    const f = ringF(), c = ringCentre(), R = 178 * f, r = 44 * f, side = foeSide(c);
    const btns = RING_ANG.map((deg, i) => {
      const t = deg * Math.PI / 180;
      let x = c.x + side * Math.cos(t) * R, y = c.y + Math.sin(t) * R * 0.95;
      x = Math.max(-E.OX + r + 14, Math.min(W + E.OX - r - 14, x));
      y = Math.max(150 + r, Math.min(760 - r, y));
      return { x, y, r };
    });
    // the cards: a column on the foe's side of the hero
    const cw = 320 * f, ch = 58 * f, gap = 8 * f;
    const cx = side > 0 ? Math.min(W + E.OX - cw - 16, c.x + 100 * f) : Math.max(-E.OX + 16, c.x - 100 * f - cw);
    return { c, f, btns, cw, ch, gap, cx, side };
  }
  // the cards' rows (y of each, the selected one taller for its description)
  function cardRows(L, items, sel, descH) {
    const n = items.length, tot = n * L.ch + (n - 1) * L.gap + descH;
    let y = Math.max(150, Math.min(760 - tot, L.c.y - tot / 2));
    return items.map((_, i) => { const r = { y, h: L.ch + (i === sel ? descH : 0) }; y += r.h + L.gap; return r; });
  }
  function selDesc(ctx, L) {
    const inf = U.info; if (!inf || !inf.desc) return [];
    const words = inf.desc.join(' ').replace(/[{}]/g, '');
    return fitLines(ctx, words, L.cw - 30 * L.f, Math.round(16 * L.f)).slice(0, 4);
  }
  function drawRing(ctx) {
    const k = U.show.menu; if (k <= 0.01 || !U.ring) return;
    const L = ringLayout(), f = L.f, R = U.ring, inRoot = R.mode === 'root';
    ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.3);
    // a faint circle on the ground under the hero, in their colour
    const col = R.color || [255, 210, 122], cs = `rgba(${col[0]},${col[1]},${col[2]},`;
    ctx.strokeStyle = cs + '0.22)'; ctx.lineWidth = 2 * f; ctx.setLineDash([6 * f, 8 * f]);
    ctx.beginPath(); if (L.side > 0) ctx.ellipse(L.c.x, L.c.y, 178 * f, 169 * f, 0, Math.PI * 0.45, Math.PI * 1.75); else ctx.ellipse(L.c.x, L.c.y, 178 * f, 169 * f, 0, -Math.PI * 0.75, Math.PI * 0.55); ctx.stroke(); ctx.setLineDash([]);
    const sel = inRoot ? U.menu.sel : R.rootSel;
    for (let i = 0; i < R.root.length; i++) {
      const b = L.btns[i], it = R.root[i], on = i === sel;
      const grow = on ? 1 + 0.22 * Math.min(1, k) : 1, rr = b.r * grow, dim = !inRoot && !on;
      const shut = root.G && root.G.st && root.G.st.locked && root.G.st.locked[it.cat];
      ctx.globalAlpha = Math.min(1, k * 1.3) * (shut ? 0.3 : dim ? 0.55 : 1);
      ctx.save();
      if (on) { ctx.shadowColor = 'rgba(255,200,90,0.75)'; ctx.shadowBlur = 18 * f; }
      const kb = kitPiece('btn_round');
      if (kb) {
        // the kit's round frame at a whole-number scale near the button's size
        const kk = Math.max(2, Math.round(2 * rr / kb.w)), d = kb.w * kk;
        ctx.fillStyle = 'rgba(16,10,28,0.92)'; ctx.beginPath(); ctx.arc(b.x, b.y, d * 0.42, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
        kitAt(ctx, on ? 'btn_round_sel' : 'btn_round', b.x, b.y, kk);
      } else {
      ctx.fillStyle = 'rgba(16,10,28,0.92)'; ctx.beginPath(); ctx.arc(b.x, b.y, rr, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      ctx.lineWidth = (on ? 4 : 2) * f; ctx.strokeStyle = on ? '#ffd27a' : 'rgba(150,130,190,0.75)';
      ctx.beginPath(); ctx.arc(b.x, b.y, rr - ctx.lineWidth / 2, 0, Math.PI * 2); ctx.stroke();
      }
      if (on) { ctx.lineWidth = 1.5 * f; ctx.strokeStyle = 'rgba(255,210,122,0.35)'; ctx.beginPath(); ctx.arc(b.x, b.y, rr + 7 * f + Math.sin(E.realT / 220) * 2 * f, 0, Math.PI * 2); ctx.stroke(); }
      const ic = img('icon_' + it.icon), is = 1.25 * f * grow;
      if (ic) { ctx.imageSmoothingEnabled = false; ctx.drawImage(ic, b.x - 17 * is, b.y - 26 * is, 34 * is, 32 * is); }
      txt(ctx, it.label, b.x, b.y + 22 * f * grow, Math.round((it.label.length > 8 ? 13 : 15) * f * (on ? 1.1 : 1)), on ? '#fff4dc' : COL.text, { align: 'center', weight: 600 });
    }
    ctx.globalAlpha = Math.min(1, k * 1.3);
    // the cards: in a category its list; at the root the one action the selected button would take
    // (at the root, an action aimed at a foe needs no card: the preview over the foe names it)
    const aimed = inRoot && U.aim(root.G && root.G.st);
    const items = inRoot ? (U.info && U.info.name && !aimed ? [{ label: U.info.name, cost: R.rootCost || '', info: true }] : []) : U.menu.items;
    if (items.length) {
      const desc = selDesc(ctx, L), descH = (desc.length * 20 + (U.info && U.info.meta ? 24 : 4)) * f;
      const csel = inRoot ? 0 : U.menu.sel, rows = cardRows(L, items, csel, descH);
      const slide = (1 - k) * 60 * L.side;
      for (let i = 0; i < items.length; i++) {
        const it = items[i], r = rows[i], on = i === csel, x = L.cx + slide;
        const off = it.ok === false;
        if (!kitFrame(ctx, on ? 'sel' : off ? 'lock' : 'normal', x, r.y, L.cw, r.h, { k: f > 1.2 ? 2 : 1 })) {
        ctx.fillStyle = on ? 'rgba(30,18,44,0.95)' : 'rgba(16,10,28,0.88)'; ctx.fillRect(x, r.y, L.cw, r.h);
        ctx.lineWidth = (on ? 3 : 1.5) * f; ctx.strokeStyle = on ? '#ffd27a' : 'rgba(150,130,190,0.6)';
        ctx.strokeRect(x + ctx.lineWidth / 2, r.y + ctx.lineWidth / 2, L.cw - ctx.lineWidth, r.h - ctx.lineWidth);
        }
        const ty = r.y + L.ch / 2, tc = off ? '#6f6680' : on ? '#fff4dc' : COL.text;
        const label = it.back ? '‹  Back' : it.label;
        const si = it.si || (it.info && U.info && U.info.si), isz = Math.round(36 * f);
        if (si) drawSkillIcon(ctx, si, x + 10 * f, ty - isz / 2, isz, off);
        txt(ctx, label, x + (si ? 54 : 16) * f, ty, Math.round((label.length > 20 ? 17 : 20) * f * (si && label.length > 18 ? 0.9 : 1)), tc, { weight: 600 });
        if (it.cost) txt(ctx, it.cost, x + L.cw - 16 * f, ty, Math.round(17 * f), off && !it.costCol ? '#6f6680' : (it.costCol || COL.cyan), { align: 'right', weight: 600 });
        if (on && (desc.length || (U.info && U.info.meta))) {
          let y = r.y + L.ch - 4 * f;
          for (const line of desc) { txt(ctx, line, x + 16 * f, y, Math.round(16 * f), '#d9cfe2'); y += 20 * f; }
          if (U.info && U.info.meta) txt(ctx, U.info.meta, x + 16 * f, y + 4 * f, Math.round(14 * f), off ? '#a06a80' : '#bba9d6', { weight: 600 });
          if (off && it.why) txt(ctx, it.why, x + L.cw - 16 * f, y + 4 * f, Math.round(14 * f), '#ff8aa8', { align: 'right', weight: 600 });
        }
      }
    }
    ctx.restore();
  }
  // which foe the ring's current action would strike, and what it would do there
  U.aim = function (st) {
    const R = U.ring; if (!ringOn() || !R.key || !st || U.show.menu < 0.5) return null;
    const B = root.Battle, act = B.actOf(st, R.key);
    if (!act || act.target !== 'enemy' || B.canUse(st, R.id, R.key) !== true) return null;
    const live = id => st.actors[id] && !st.actors[id].ko;
    const tp = U.targetPick && U.targetPick.foes ? U.targetPick.sel : null;
    const lt = root.G && root.G.lastTarget;
    const t = [tp, U.hoverFoe, st.group ? lt : null, st.boss].find(x => x && live(x) && st.enemies.includes(x)) || st.enemies.find(live);
    if (!t) return null;
    const est = B.estimate(st, R.id, R.key, t);
    return est && { target: t, est, act };
  };
  function drawAim(ctx, st) {
    const A = U.aim(st), S = root.Scene; if (!A || !S) return;
    const k = Math.min(1, U.show.menu * 1.3), f = ringF();
    const targets = A.est.sweep ? st.enemies.filter(id => !st.actors[id].ko) : [A.target];
    ctx.save(); ctx.globalAlpha = k;
    // a pulsing ring of light on the ground under each foe it would strike, and a glow rising from it
    const pulse = 0.5 + 0.5 * Math.sin(E.realT / 170);
    let main = null;
    for (const id of targets) {
      const a = S.actors[id]; if (!a || a.hidden) continue;
      const b = foeBox(a), rx = Math.max(60, Math.min(220, b.w * 0.55)), ry = rx * 0.28, fy = b.bottom - 4;
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const g = ctx.createRadialGradient(b.x, fy, 0, b.x, fy, rx * 1.2);
      g.addColorStop(0, `rgba(255,196,90,${0.34 + 0.2 * pulse})`); g.addColorStop(1, 'rgba(255,150,60,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(b.x, fy, rx * 1.2, ry * 1.5, 0, 0, Math.PI * 2); ctx.fill();
      // a soft column of light up the foe's body
      const h = b.bottom - b.top, cy = fy - h * 0.3;
      ctx.translate(b.x, cy); ctx.scale(1, (h * 0.55) / (rx * 0.8));
      const cg = ctx.createRadialGradient(0, 0, 0, 0, 0, rx * 0.8);
      cg.addColorStop(0, `rgba(255,200,110,${0.13 + 0.09 * pulse})`); cg.addColorStop(1, 'rgba(255,200,110,0)');
      ctx.fillStyle = cg; ctx.beginPath(); ctx.arc(0, 0, rx * 0.8, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      ctx.strokeStyle = `rgba(255,214,130,${0.65 + 0.35 * pulse})`; ctx.lineWidth = 3 * f;
      ctx.beginPath(); ctx.ellipse(b.x, fy, rx, ry, 0, 0, Math.PI * 2); ctx.stroke();
      const rr = rx * (1.05 + 0.25 * ((E.realT / 900) % 1));   // a ripple spreading outward
      ctx.strokeStyle = `rgba(255,214,130,${0.5 * (1 - ((E.realT / 900) % 1))})`; ctx.lineWidth = 2 * f;
      ctx.beginPath(); ctx.ellipse(b.x, fy, rr, rr * 0.28, 0, 0, Math.PI * 2); ctx.stroke();
      if (id === A.target) main = b;
    }
    if (main) {
      const e = A.est, big = Math.round(24 * f), sm = Math.round(15 * f);
      const line1 = e.countered ? 'It will catch this blow' : '≈ ' + e.dmg + ' damage' + (A.est.sweep ? ' each' : '');
      const line2 = e.countered ? 'Reversal stance: use magic or a ranged art' : (E.large ? 'Tap the foe to strike' : 'Tap the foe or press Enter to strike');
      const nm = U.info && U.info.name, line2b = nm ? nm + '  ·  ' + line2 : line2;
      ctx.font = `600 ${big}px ${FONT}`; const w1 = ctx.measureText(line1).width;
      const brkTxt = !e.countered && e.brk > 0 ? '  +' + e.brk + ' Break' : e.broken && !e.countered ? '  Broken ×1.5' : '';
      const wb = brkTxt ? ctx.measureText(brkTxt).width : 0;
      ctx.font = `500 ${sm}px ${FONT}`; const w2 = ctx.measureText(line2b).width;
      const bw = Math.max(w1 + wb, w2) + 32 * f, bh = 64 * f;
      let bx = Math.round(main.x - bw / 2), by = Math.round(main.top - bh - 18 * f);
      bx = Math.max(-E.OX + 12, Math.min(W + E.OX - bw - 12, bx)); by = Math.max(120, by);
      if (!kit(ctx, 'frame', bx, by, bw, bh, { k: 1 })) { ctx.fillStyle = 'rgba(16,10,28,0.92)'; ctx.fillRect(bx, by, bw, bh); }
      ctx.fillStyle = e.countered ? '#ff5f97' : '#ffd27a'; ctx.fillRect(bx, by, 4 * f, bh);
      txt(ctx, line1, bx + 18 * f, by + 22 * f, big, e.countered ? '#ff8aa8' : '#fff4dc', { weight: 600 });
      if (brkTxt) txt(ctx, brkTxt, bx + 18 * f + w1, by + 22 * f, big, '#ffd27a', { weight: 600 });
      txt(ctx, line2b, bx + 18 * f, by + 48 * f, sm, COL.dim);
    }
    ctx.restore();
  }
  // a foe under the pointer, in any fight (the single boss too)
  U.foeAt = function (p) {
    const st = root.G && root.G.st; if (!st || !root.Scene) return null;
    let best = null, bd = 1e9;
    for (const id of st.enemies) {
      const v = st.actors[id], a = root.Scene.actors[id]; if (!a || v.ko || a.hidden) continue;
      const b = foeBox(a);
      if (p.x >= b.x - b.w / 2 - 20 && p.x <= b.x + b.w / 2 + 20 && p.y >= b.top - 60 && p.y <= b.bottom + 30) {
        const d = Math.abs(p.x - b.x) + Math.abs(p.y - (b.top + b.bottom) / 2) * 0.5;
        if (d < bd) { bd = d; best = id; }
      }
    }
    return best;
  };
  // for the browser checks: the layout, and the middle of a card
  U.ringLayoutForTest = () => ringLayout();
  U.cardPointForTest = (i) => {
    const L = ringLayout(), desc = selDesc(E.ctx, L), descH = (desc.length * 20 + (U.info && U.info.meta ? 24 : 4)) * L.f;
    const r = cardRows(L, U.menu.items, U.menu.sel, descH)[i]; return r && { x: L.cx + L.cw / 2, y: r.y + L.ch / 2 };
  };
  // ring hit tests: a button (index into the root list) or a card (index into the menu)
  U.hitRingBtn = function (p) {
    if (!ringOn() || U.show.menu < 0.9) return -1;
    const L = ringLayout();
    for (let i = 0; i < L.btns.length; i++) { const b = L.btns[i]; if (Math.hypot(p.x - b.x, p.y - b.y) <= b.r * 1.2) return i; }
    return -1;
  };
  function hitRingCard(p) {
    if (U.ring.mode === 'root') return -1;
    const L = ringLayout(), ctx = E.ctx || (root.document && root.document.createElement('canvas').getContext('2d'));
    const desc = selDesc(ctx, L), descH = (desc.length * 20 + (U.info && U.info.meta ? 24 : 4)) * L.f;
    const rows = cardRows(L, U.menu.items, U.menu.sel, descH);
    if (p.x < L.cx || p.x > L.cx + L.cw) return -1;
    for (let i = 0; i < rows.length; i++) if (p.y >= rows[i].y - L.gap / 2 && p.y < rows[i].y + rows[i].h + L.gap / 2) return i;
    return -1;
  }

  // ---- ability info + diamond -------------------------------------------------------------------
  function drawInfo(ctx, st) {
    const k = U.show.info; if (k <= 0.01 || !U.info) return;
    const inf = U.info;
    ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.3); ctx.translate(0, (1 - k) * 200);
    if (!kit(ctx, 'frame', 868, 584, 468, 174, { k: 2 })) ctx.drawImage(img('info_panel'), 868, 584);
    const ic = img('icon_' + (inf.icon || 'attack'));
    if (inf.si) drawSkillIcon(ctx, inf.si, 898, 610, 34); else if (ic) ctx.drawImage(ic, 898, 612);
    txt(ctx, inf.name, 944, 627, inf.name.length > 18 ? 20 : 24, COL.text);
    // a thin rule under the name, as in the reference
    ctx.fillStyle = 'rgba(200,180,220,0.35)'; ctx.fillRect(904, 646, 250, 2);
    let y = 664;
    for (const line of inf.desc || []) { rich(ctx, line, 904, y, 20, '#d9cfe2', COL.pink); y += 23.5; }
    // diamond illustration
    ctx.save();
    ctx.beginPath(); ctx.moveTo(1245, 607); ctx.lineTo(1309, 671); ctx.lineTo(1245, 735); ctx.lineTo(1181, 671); ctx.closePath(); ctx.clip();
    drawDiamondArt(ctx, inf);
    ctx.restore();
    ctx.restore();
  }

  function drawDiamondArt(ctx, inf) {
    const t = E.realT;
    if (inf.key === 'lunge' && img('lunge_art')) { ctx.drawImage(img('lunge_art'), 1187, 611); return; }
    // backdrop: soft streak in the action's colour
    const c = inf.color || [200, 120, 255];
    const g = ctx.createRadialGradient(1245, 671, 4, 1245, 671, 80);
    g.addColorStop(0, `rgba(${c[0]},${c[1]},${c[2]},0.35)`); g.addColorStop(1, 'rgba(20,14,40,0)');
    ctx.fillStyle = g; ctx.fillRect(1180, 606, 130, 130);
    // the actor, small, mid-motion
    const who = inf.owner;
    if (who) {
      const sheet = E.img['ch_' + who + '_idle'], a = E.anims[who + '_idle'], r = E.rigs[who];
      const un = E.units[who], ui = E.img['unit_' + who];
      if (un && ui) {
        // a unit: its dash frame, small
        const fr = un.frames[(un.clips.dash || un.clips.idle)[0]], sc = 0.42 * 2;
        const slide = Math.sin(t / 500) * 6;
        ctx.save(); ctx.translate(1228 + slide, 712); ctx.scale(sc / 2 * un.scale, sc / 2 * un.scale);
        ctx.beginPath(); ctx.rect(-60, -160, 180, 170); ctx.clip();
        ctx.drawImage(ui, fr[0], fr[1], fr[2], fr[3], fr[4], fr[5], fr[2], fr[3]);
        ctx.restore();
      } else if (sheet && a) {
        const sc = who === 'varric' ? 0.3 : who === 'selene' ? 0.62 : 0.42;
        const f = Math.floor(t / 140) % a.frames;
        const slide = Math.sin(t / 500) * 6;
        ctx.save(); ctx.translate(1228 + slide, 712); ctx.scale(sc, sc);
        ctx.drawImage(sheet, f * a.w, 0, a.w, a.h, -(r.foot[0] + a.pad), -(r.foot[1] + a.pad), a.w, a.h);
        ctx.restore();
      }
    }
    if (inf.fx) {
      const m = E.fxm[inf.fx], fi = E.img['fx_' + inf.fx], gi = E.img['fxg_' + inf.fx];
      if (m && fi) {
        const f = Math.floor(t / 1000 * m.fps) % m.frames;
        const sc = Math.min(2, 110 / Math.max(m.w, m.h));
        const w = m.w * sc, h = m.h * sc;
        ctx.drawImage(fi, f * m.w, 0, m.w, m.h, 1262 - w / 2, 666 - h / 2, w, h);
        if (gi) { ctx.globalCompositeOperation = 'lighter'; ctx.imageSmoothingEnabled = true; ctx.drawImage(gi, f * m.w, 0, m.w, m.h, 1262 - w / 2, 666 - h / 2, w, h); ctx.imageSmoothingEnabled = false; ctx.globalCompositeOperation = 'source-over'; }
      }
    }
  }

  // ---- party cards --------------------------------------------------------------------------------
  // one card per hero in the fight, 390 apart (three in Act I, four once Selene joins)
  U._party = ['ronan', 'lys', 'baird'];
  const cardX = id => 390 * Math.max(0, U._party.indexOf(id)) - (U._party.length === 3 && id === 'baird' ? 20 : 0);
  const CARD_Y0 = H - 24;   // cards grow (or shrink) from the bottom-left corner, as far as the panels on the right allow
  const cardScale = () => {
    const n = U._party.length, need = n * 390 + 2;
    return E.large ? Math.min(1.12, (W + E.OX - 16 - LG.w - 14 + E.OX) / need) : Math.min(1, (1266 + 2 * E.OX) / (need + 20));
  };
  function bar(ctx, imgK, x, y, w, k, ghost) {
    // the kit's bar: a little taller than the old 12 px strip, centred on it
    if (kitBar(ctx, x - 4, y - 3, w + 8, 18, Math.max(0, Math.min(1, k)), img(imgK), { ghost, ghostCol: 'rgba(255,226,234,0.6)' })) return;
    ctx.drawImage(img('bar_track'), x, y, w, 12);
    if (ghost != null && ghost > k) { ctx.globalAlpha *= 0.6; ctx.fillStyle = '#ffe2ea'; ctx.fillRect(x, y + 2, Math.round(w * ghost), 8); ctx.globalAlpha /= 0.6; }
    const fw = Math.round(w * Math.max(0, Math.min(1, k)));
    if (fw > 0) ctx.drawImage(img(imgK), 0, 0, Math.min(img(imgK).width, fw), 12, x, y, fw, 12);
    if (fw > img(imgK).width) ctx.drawImage(img(imgK), img(imgK).width - 20, 0, 20, 12, x + img(imgK).width - 20, y, fw - img(imgK).width + 20, 12);
  }
  function drawCards(ctx, st) {
    const k = U.show.cards; if (k <= 0.01) return;
    ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.2); ctx.translate(0, (1 - k) * 170);
    U._party = st.party || U._party;
    for (const id of U._party) {
      const a = st.actors[id], dx = cardX(id);
      const c = U.cards[id] || (U.cards[id] = { lift: 0, hp: a.hp, flash: 0 });
      const act = U.active === id, pick = U.targetPick && U.targetPick.ids.includes(id);
      c.lift += ((pick && U.targetPick.sel === id ? 1 : 0) - c.lift) * Math.min(1, E.dt / 80);
      c.hp += (a.hp - c.hp) * Math.min(1, E.dt / 500);
      if (c.flash > 0) c.flash -= E.dt / 400;
      ctx.save(); ctx.translate(0, -c.lift * 10);
      if (!kit(ctx, 'frame', 150 + dx, 778, 262, 119, { k: 2 })) ctx.drawImage(img('card_panel'), 150 + dx, 778);
      const por = E.img['por_' + id + '_card'];
      if (por) ctx.drawImage(por, 40 + dx, 775);
      if (a.ko) { ctx.fillStyle = 'rgba(16,10,26,0.72)'; ctx.fillRect(40 + dx, 775, 110, 110); txt(ctx, 'FALLEN', 95 + dx, 830, 20, COL.crimson, { align: 'center', weight: 700 }); }
      if (c.flash > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = c.flash; ctx.fillStyle = '#ff4f7f'; ctx.fillRect(40 + dx, 775, 110, 110); ctx.restore(); }
      if (act || (pick && U.targetPick.sel === id)) {
        ctx.strokeStyle = pick ? COL.cyan : '#ff6f9f'; ctx.lineWidth = 3; ctx.shadowColor = ctx.strokeStyle; ctx.shadowBlur = 10;
        ctx.strokeRect(39 + dx, 774, 112, 112); ctx.shadowBlur = 0;
      }
      txt(ctx, 'Lv ' + a.lv, 171 + dx, 801, 22, COL.text);
      txt(ctx, 'HP', 171 + dx, 828, 22, COL.text);
      ctx.font = `500 15px ${FONT}`;
      const hpS = Math.round(c.hp) + ' / ' + a.maxHp;
      txt(ctx, hpS, 357 + dx, 828, 23, a.hp < a.maxHp * 0.25 ? COL.crimson : COL.text, { align: 'right' });
      ctx.font = `500 23px ${FONT}`; const hw = ctx.measureText(hpS).width;
      txt(ctx, 'HP', 357 + dx - hw - 5, 830, 16, COL.dim, { align: 'right' });
      bar(ctx, 'bar_hp_full', 172 + dx, 838, 196, a.hp / a.maxHp, c.hp / a.maxHp);
      if (a.barrier > 0) { ctx.fillStyle = 'rgba(143,230,255,0.85)'; ctx.fillRect(172 + dx, 836, Math.min(196, 196 * a.barrier / a.maxHp), 3); }
      txt(ctx, 'SP', 171 + dx, 866, 22, COL.text);
      const spS = a.sp + ' / ' + a.maxSp;
      txt(ctx, spS, 357 + dx, 866, 23, COL.text, { align: 'right' });
      ctx.font = `500 23px ${FONT}`; const sw = ctx.measureText(spS).width;
      txt(ctx, 'SP', 357 + dx - sw - 5, 868, 16, COL.dim, { align: 'right' });
      bar(ctx, 'bar_sp_full', 172 + dx, 877, 196, a.sp / a.maxSp);
      // stamina for dodging and parrying: a thin bar under SP, dim when too low to defend
      if (a.maxSta) {
        const sk = a.sta / a.maxSta, low = a.sta < (root.Battle ? root.Battle.STA.parry : 18);
        ctx.fillStyle = 'rgba(10,6,18,0.8)'; ctx.fillRect(172 + dx, 893, 196, 6);
        ctx.fillStyle = low ? '#7a6a86' : '#9fe28a'; ctx.fillRect(173 + dx, 894, Math.round(194 * Math.max(0, Math.min(1, sk))), 4);
        txt(ctx, low ? 'WINDED' : 'STAMINA', 368 + dx, 910, 12, low ? '#c9b8d8' : COL.dim, { align: 'right' });
      }
      // special-resource diamonds
      for (let i = 0; i < 3; i++) {
        // filled = white, the one building = blue outline, the rest empty
        const pi = img(i < a.pips ? 'pip_full' : i === a.pips ? 'pip_dim' : 'pip_empty');
        if (pi) ctx.drawImage(pi, 52 + dx + i * 22, 890);
        if (a.pips >= 3 && pi) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.35 + 0.3 * Math.sin(E.realT / 180 + i); ctx.drawImage(pi, 52 + dx + i * 22, 890); ctx.restore(); }
      }
      // stance tags above the card
      const tags = [];
      if (a.guard) tags.push(['GUARD', COL.cyan]);
      if (a.intercept) tags.push(['INTERCEPT', COL.gold]);
      if (a.bulwark) tags.push(['BULWARK', COL.gold]);
      if (a.barrier > 0) tags.push(['WARD ' + a.barrier, COL.cyan]);
      if (a.sealed > 0) tags.push(['UNWRITTEN ' + a.sealed, '#8ff0ff']);
      if (a.inked > 0) tags.push(['INKED ' + a.inked, '#b49cff']);
      if (a.buff) tags.push(['BOOST ' + a.buff.turns, COL.gold]);
      if (a.burn) tags.push([(a.burn.name || 'Burning').toUpperCase() + ' ' + a.burn.turns, '#ff8a5a']);
      let tx = 160 + dx;
      for (const [t, col] of tags) { txt(ctx, t, tx, 768, 14, col, { weight: 700 }); ctx.font = `700 14px ${FONT}`; tx += ctx.measureText(t).width + 12; }
      ctx.restore();
    }
    ctx.restore();
  }

  // ---- context panel (lower right) ------------------------------------------------------------------
  U.setContext = function (c) { U.context = c; U._ctxT = E.realT; };
  function drawContext(ctx) {
    const c = U.context;
    U.show.context += ((c ? 1 : 0) - U.show.context) * Math.min(1, (E.dt || 16) / 120);
    const k = U.show.context; if (k <= 0.01 || !c) return;
    ctx.save(); ctx.globalAlpha = k; ctx.translate((1 - k) * 380, E.large ? 128 - 766 : 0);
    if (!kit(ctx, 'frame', 1296, 766, 366, 148, { k: 2 })) ctx.drawImage(img('context_panel'), 1296, 766);
    const ic = c.icon === 'skybreaker' ? img('icon_skybreaker') : img('icon_' + c.icon);
    if (ic) {
      if (c.icon === 'skybreaker') {
        ctx.drawImage(ic, 1314, 778);
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.35 + 0.25 * Math.sin(E.realT / 260); ctx.drawImage(ic, 1314, 778); ctx.restore();
      } else ctx.drawImage(ic, 1340, 812, 40, 40);
    }
    txt(ctx, c.title, 1414, 793, 24, COL.text, { maxW: 1296 + 366 - 22 - 1414 });
    if (c.sub) txt(ctx, c.sub, 1414, 820, 18, COL.dim, { maxW: 1296 + 366 - 22 - 1414 });
    // the lines are re-wrapped to the panel's real width; a long hint drops to a smaller size and a third line
    const maxW = 1296 + 366 - 16 - 1420;
    let size = 22, lines = fitLines(ctx, (c.lines || []).join(' '), maxW, size);
    if (lines.length > 2) { size = 19; lines = fitLines(ctx, (c.lines || []).join(' '), maxW, size); }
    if (lines.length > 3) { size = 16; lines = fitLines(ctx, (c.lines || []).join(' '), maxW, size).slice(0, 4); }
    const step = size === 22 ? 25 : size === 19 ? 21 : 18;
    let y = (c.sub ? 857 : 840) - (lines.length > 3 ? 14 : lines.length > 2 ? 6 : 0);
    for (const l of lines) { txt(ctx, l, 1420, y, size, c.lineColor || COL.crimson); y += step; }
    ctx.restore();
  }

  // ---- reactive defence prompt ------------------------------------------------------------------------
  U.DEF_BTNS = { dodge: { x: 980, y: 640, w: 210, h: 64 }, parry: { x: 1210, y: 640, w: 210, h: 64 } };
  // large interface: two tall buttons stacked on the right edge, parry at the bottom
  U.defBtns = function () {
    if (!E.large) return U.DEF_BTNS;
    const w = LG.w, h = 150, x = W + E.OX - 16 - w;
    return { dodge: { x, y: H - 14 - 2 * h - 16, w, h }, parry: { x, y: H - 14 - h, w, h } };
  };
  function drawDefenseLarge(ctx) {
    const d = U.defense, k = U.show.defense, B = U.defBtns();
    for (const [key, b] of Object.entries(B)) {
      const lit = d.pressed === key && E.realT - d.pressedAt < 200;
      const off = (key === 'parry' && d.noParry) || (key === 'dodge' && d.noDodge);
      ctx.save(); ctx.globalAlpha = k * (off ? 0.35 : 1);
      if (kitPiece('frame')) {
        kitFrame(ctx, key === 'parry' || lit ? 'hi' : 'normal', b.x, b.y, b.w, b.h, { k: 3 });
        if (lit) { ctx.globalCompositeOperation = 'lighter'; kitFrame(ctx, 'hi', b.x, b.y, b.w, b.h, { k: 3 }); ctx.globalCompositeOperation = 'source-over'; }
      } else {
        nine(ctx, img('menu_panel'), b.x, b.y, b.w, b.h, 18, 2);
        if (key === 'parry' || lit) hbar(ctx, img('menu_highlight'), b.x + 14, b.y + 14, b.w - 28, b.h - 28);
        if (lit) { ctx.globalCompositeOperation = 'lighter'; hbar(ctx, img('menu_highlight'), b.x + 14, b.y + 14, b.w - 28, b.h - 28); ctx.globalCompositeOperation = 'source-over'; }
      }
      const ic = img(key === 'parry' ? 'icon_defend' : 'icon_skills');
      if (ic) ctx.drawImage(ic, b.x + 46, b.y + b.h / 2 - 32, 68, 64);
      txt(ctx, key === 'parry' ? 'PARRY' : 'DODGE', b.x + 138, b.y + b.h / 2 + 2, 54, key === 'parry' ? COL.text : COL.cyan, { weight: 700 });
      ctx.restore();
    }
    if (d.label) txt(ctx, d.label, B.dodge.x + B.dodge.w, B.dodge.y - 28, 26, d.label === 'WINDED' ? '#c9b8d8' : '#ff9a9a', { align: 'right', weight: 600 });
  }
  function drawDefense(ctx) {
    const k = U.show.defense; if (k <= 0.01) return;
    const d = U.defense;
    ctx.save(); ctx.globalAlpha = k;
    if (E.large) { drawDefenseLarge(ctx); ctx.restore(); return; }
    for (const [key, b] of Object.entries(U.DEF_BTNS)) {
      const lit = d.pressed === key && E.realT - d.pressedAt < 200;
      const off = (key === 'parry' && d.noParry) || (key === 'dodge' && d.noDodge);
      ctx.save(); ctx.globalAlpha = k * (off ? 0.35 : 1);
      if (!kitFrame(ctx, key === 'parry' ? 'hi' : 'normal', b.x, b.y, b.w, b.h, { k: 1 })) ctx.drawImage(img('menu_highlight'), b.x, b.y, b.w, b.h);
      if (lit) { ctx.globalCompositeOperation = 'lighter'; if (!kitFrame(ctx, 'hi', b.x, b.y, b.w, b.h, { k: 1 })) ctx.drawImage(img('menu_highlight'), b.x, b.y, b.w, b.h); ctx.globalCompositeOperation = 'source-over'; }
      const ic = img(key === 'parry' ? 'icon_defend' : 'icon_skills');
      if (ic) ctx.drawImage(ic, b.x + 14, b.y + b.h / 2 - 16);
      txt(ctx, key === 'parry' ? 'PARRY' : 'DODGE', b.x + 56, b.y + b.h / 2, 26, COL.text, { weight: 700 });
      txt(ctx, key === 'parry' ? '[J / Space]' : '[K / Shift]', b.x + b.w - 10, b.y + b.h / 2 + 1, 13, '#ffd6e4', { align: 'right' });
      ctx.restore();
    }
    if (d.label) txt(ctx, d.label, 1200, 610, 18, COL.dim, { align: 'center' });
    ctx.restore();
  }

  // timing assist: a ring that closes on the target at the moment of impact
  U.cues = [];
  U.cue = function (x, y, impactAt, lead, color) { U.cues.push({ x, y, at: impactAt, lead, color: color || '#ffffff' }); };
  function drawCues(ctx) {
    const v = root.Scene && root.Scene.view;
    ctx.save();
    if (v) { if (v.mirror) { ctx.translate(W, 0); ctx.scale(-1, 1); } ctx.translate(W / 2, H / 2); ctx.scale(v.z, v.z); ctx.translate(-v.cx, -v.cy); }
    for (let i = U.cues.length - 1; i >= 0; i--) {
      const c = U.cues[i]; const left = c.at - E.t;
      if (left < -120) { U.cues.splice(i, 1); continue; }
      const k = Math.max(0, left / c.lead);
      ctx.save(); ctx.translate(c.x, c.y);
      ctx.globalAlpha = 0.85 * (left < 0 ? 1 + left / 120 : 1);
      ctx.strokeStyle = c.color; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.ellipse(0, 0, 40 + 120 * k, (40 + 120 * k) * 0.42, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.lineWidth = 2; ctx.globalAlpha *= 0.6; ctx.beginPath(); ctx.ellipse(0, 0, 40, 17, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }

  // group fights: a slim life bar over each enemy, its name and a pointer while it is being picked,
  // and a pale shield while a Sentinel guards it
  function foeBox(a) {
    const S = root.Scene, r = a.rig, z = (S.view && S.view.z) || 1;
    const top = S.toScreen(a.x + a.ox, a.y + a.oy - a.air - r.foot[1] * a.sc), foot = S.toScreen(a.x + a.ox, a.y + a.oy - a.air);
    const w = Math.min(r.size[0] * a.sc * z, 300);
    return { x: foot.x, top: top.y, bottom: foot.y, w };
  }
  function drawFoeMarks(ctx, st) {
    const k = Math.min(U.show.top, U.show.cards); if (!st.group || k <= 0.01 || !root.Scene) return;
    const tp = U.targetPick && U.targetPick.foes ? U.targetPick : null;
    ctx.save(); ctx.globalAlpha = k;
    for (const id of st.enemies) {
      const v = st.actors[id], a = root.Scene.actors[id]; if (!a || v.ko || a.hidden) continue;
      const b = foeBox(a), y = Math.max(150, b.top - 18), bw = 110, x = Math.round(b.x - bw / 2);
      ctx.fillStyle = 'rgba(10,6,20,0.85)'; ctx.fillRect(x - 2, y - 2, bw + 4, 10);
      ctx.fillStyle = '#c32f63'; ctx.fillRect(x, y, bw * v.hp / v.maxHp, 6);
      const bk = v.broken ? 1 : v.brk / v.brkMax;
      ctx.fillStyle = v.broken ? '#ffb03a' : '#e8b45a'; ctx.fillRect(x, y + 6, bw * bk, 2);
      if (root.Battle.guarded(st, v)) {           // a small shield mark beside the bar
        ctx.fillStyle = '#c9c3d6'; ctx.beginPath(); const sx = x + bw + 12, sy = y - 4;
        ctx.moveTo(sx - 7, sy); ctx.lineTo(sx + 7, sy); ctx.lineTo(sx + 7, sy + 8); ctx.lineTo(sx, sy + 14); ctx.lineTo(sx - 7, sy + 8); ctx.closePath(); ctx.fill();
      }
      // what lies on it: a wound, a mark, a weakness (one short line under the bar)
      const ft = [];
      if (v.burn) ft.push([(v.burn.name || 'Burning').toUpperCase() + ' ' + v.burn.turns, '#ff8a5a']);
      if (v.mark > 0) ft.push(['MARKED', '#8fe6ff']);
      if (v.weaken > 0) ft.push(['WEAK', '#c9a8ff']);
      if (v.broken) ft.push(['BREAK', '#ffb03a']);
      if (ft.length) { let fx = x; for (const [t, col] of ft) { txt(ctx, t, fx, y + 22, 13, col, { weight: 700 }); ctx.font = `700 13px ${FONT}`; fx += ctx.measureText(t).width + 8; } }
      if (tp && tp.sel === id) {
        const bob = Math.sin(E.realT / 160) * 5;
        ctx.fillStyle = '#fff4f8'; ctx.shadowColor = 'rgba(255,90,150,0.9)'; ctx.shadowBlur = 12;
        ctx.beginPath(); ctx.moveTo(b.x - 16, y - 38 + bob); ctx.lineTo(b.x + 16, y - 38 + bob); ctx.lineTo(b.x, y - 16 + bob); ctx.closePath(); ctx.fill();
        ctx.shadowBlur = 0;
        txt(ctx, v.name, b.x, y - 54 + bob, 24, '#fff4f8', { align: 'center', weight: 700 });
      }
    }
    ctx.restore();
  }
  U.hitFoe = function (p) {
    const st = root.G && root.G.st; if (!st || !st.group || !root.Scene) return null;
    let best = null, bd = 1e9;
    for (const id of st.enemies) {
      const v = st.actors[id], a = root.Scene.actors[id]; if (!a || v.ko) continue;
      const b = foeBox(a);
      if (p.x >= b.x - b.w / 2 - 20 && p.x <= b.x + b.w / 2 + 20 && p.y >= b.top - 60 && p.y <= b.bottom + 30) {
        const d = Math.abs(p.x - b.x) + Math.abs(p.y - (b.top + b.bottom) / 2) * 0.5;
        if (d < bd) { bd = d; best = id; }
      }
    }
    return best;
  };

  U.draw = function (ctx, st) {
    if (!st) return;
    drawCues(ctx);
    drawFoeMarks(ctx, st);
    // panels hug the real screen edges on wide screens: left ones move left by E.OX, right ones right
    const L = -E.OX, R = E.OX;
    ctx.save(); ctx.translate(L, 0); drawBoss(ctx, st);
    U._party = st.party || U._party;
    ctx.save(); { const cs = cardScale(); if (cs !== 1) { ctx.translate(0, CARD_Y0); ctx.scale(cs, cs); ctx.translate(0, -CARD_Y0); } } drawCards(ctx, st); ctx.restore();
    if (!U.bigMenu() && !ringOn()) drawMenu(ctx); ctx.restore();
    ctx.save(); ctx.translate(R, 0); drawTurn(ctx, st); drawContext(ctx); ctx.restore();
    // the info panel sits right of centre; with the large menu it keeps clear of the button column
    let ix = E.large ? Math.min(Math.round(R * 0.5), W + E.OX - 16 - LG.w - 16 - 1336) : Math.round(R * 0.5);
    // in the drowned ruins Ronan stands where the panel sits: it moves left onto the open water
    if (root.Scene && root.Scene.stage === 'ruins') ix = Math.max(-E.OX + 330 - 868, ix - 540);
    if (ringOn()) { drawAim(ctx, st); drawRing(ctx); }
    else { ctx.save(); ctx.translate(ix, 0); drawInfo(ctx, st); ctx.restore(); }
    if (U.bigMenu() && !ringOn()) drawMenuLarge(ctx);
    drawDefense(ctx);
  };

  // hit testing (canvas coords)
  U.hitMenu = function (p) {
    if (U.show.menu < 0.9) return -1;
    if (ringOn()) return U.ring.mode === 'root' ? U.hitRingBtn(p) : hitRingCard(p);
    if (U.bigMenu()) {
      const L = menuLayout();
      if (p.x < L.x - 30 || p.x > L.x + L.w + 20) return -1;
      for (let i = 0; i < L.rows.length; i++) if (L.rows[i] != null && p.y >= L.rows[i] - (i === L.first ? 20 : 0) && p.y < L.rows[i] + L.rh + (L.rows[i + 1] == null ? 20 : 0)) return i;
      return -1;
    }
    p = { x: p.x + E.OX, y: p.y };            // the menu is drawn E.OX further left
    const sub = U.menu.mode !== 'root';
    const rows = sub ? U.menu.items.map((_, i) => 563 + i * 38) : ROWS;
    if (p.x < 48 || p.x > 298) return -1;
    for (let i = 0; i < rows.length; i++) if (Math.abs(p.y - rows[i]) < (sub ? 19 : 20)) return i;
    return -1;
  };
  U.hitCard = function (p) {
    p = { x: p.x + E.OX, y: p.y };
    { const cs = cardScale(); p = { x: p.x / cs, y: (p.y - CARD_Y0) / cs + CARD_Y0 }; }
    for (const id of U._party) if (p.x >= 40 + cardX(id) && p.x <= 412 + cardX(id) && p.y >= 770 && p.y <= 912) return id;
    return null;
  };
  U.hitDefense = function (p) {
    if (U.show.defense < 0.5) return null;
    for (const [k, b] of Object.entries(U.defBtns())) if (p.x >= b.x - 10 && p.x <= b.x + b.w + 10 && p.y >= b.y - 14 && p.y <= b.y + b.h + 14) return k;
    return null;
  };
})(window);
