/* How a fight is seen and felt (the rules stay in battle.js; nothing here changes a number).
 *   Director  the battle camera: frames whoever matters now, as large as the screen allows, clear of the HUD
 *   bits      sparks thrown off by a blow, along its direction
 *   COMBO     a single blow told as a short combination, one way per class; the plan's hit is the last of it
 *   glint     a flash on the enemy's weapon a moment before its blow lands: the tell to dodge or parry */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, M = root.Moves, X = M.x, B = root.Battle, W = E.W, H = E.H;
  const A = id => S.actors[id];
  const snd = (n, o) => E.audio.play(n, o), wait = ms => E.wait(ms), tw = (o, p, ms, e) => E.tween(o, p, ms, e);

  // ---- the camera -----------------------------------------------------------------------------
  const D = root.Director = { k: 0, v: null, act: null, last: 0 };
  // ids: who the shot is about. hand: a scene staged with its own camera (the bosses' set pieces) keeps half its say
  D.begin = (ids, side, hand) => { D.act = { ids, side, hand }; };
  D.end = () => { D.act = null; };
  const shown = a => a && !a.hidden && a.alpha > 0.05;
  D.view = function (c, base) {
    const G = root.G, now = E.realT || 0, dt = Math.min(60, now - (D.last || now)); D.last = now;
    const on = G && G.st && G.screen === 'battle' && !G.cine && !G.st.over;
    const want = on ? (D.act && D.act.hand ? 0.5 : 1) : G && G.screen === 'battle' && !G.cine && D.v ? D.k : 0;
    D.k += (want - D.k) * Math.min(1, dt / 260);
    // whoever has no part in the action steps back into the dark, so nobody hides the blow
    if (G && G.st) for (const id in S.actors) {
      const a = S.actors[id], out = on && D.act && G.st.actors[id] && !D.act.ids.includes(id);
      a.fade = (a.fade == null ? 1 : a.fade) + ((out ? 0.3 : 1) - (a.fade == null ? 1 : a.fade)) * Math.min(1, dt / 130); if (a.fade > 0.995) a.fade = 1;
    }
    if (!on && D.k < 0.01) { D.v = null; D.k = 0; return base; }
    if (on) {
      const st = G.st, act = D.act, live = id => st.actors[id] && (!st.actors[id].ko || (act && act.ids.includes(id)));
      let who = act ? act.ids.map(A).filter(shown) : [];
      if (!who.length) who = st.party.concat(st.enemies).filter(live).map(A).filter(shown);
      if (who.length) {
        let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
        for (const a of who) {
          const w = Math.min(a.rig.size[0], 300) * a.sc * 0.42, x = a.x + a.ox;
          x0 = Math.min(x0, x - w); x1 = Math.max(x1, x + w); y0 = Math.min(y0, a.top() - 20); y1 = Math.max(y1, a.y + 16);
        }
        // the part of the screen the HUD leaves free
        const thumb = !act || act.side === 'enemy' ? (E.large ? 450 : 330) : 90;
        let l = -E.OX + 60, r = W + E.OX - thumb; const t = E.large ? 175 : 140, b = E.large ? 800 : 790;
        if (S.mirror) { const q = l; l = W - r; r = W - q; }
        const solo = who.length === 1, zMax = !act ? 1.4 : solo ? 1.55 : 1.75;
        const z = Math.max(1.02, Math.min(zMax, (r - l) / (x1 - x0), (b - t) / (y1 - y0)));
        const idle = act ? 0 : 1, sway = idle * Math.sin(now / 2600);
        const to = { z: z * (1 + 0.008 * sway), cx: (x0 + x1) / 2 - ((l + r) / 2 - W / 2) / z + 7 * sway, cy: (y0 + y1) / 2 - ((t + b) / 2 - H / 2) / z };
        if (!D.v) D.v = Object.assign({}, base);
        // pulls back quicker than it closes in, so nobody runs out of the picture
        const e = 1 - Math.exp(-dt / (to.z < D.v.z - 0.02 ? 95 : act ? 190 : 300));
        for (const p in to) D.v[p] += (to[p] - D.v[p]) * e;
      }
    }
    if (!D.v) return base;
    const k = D.k; return { cx: base.cx + (D.v.cx - base.cx) * k, cy: base.cy + (D.v.cy - base.cy) * k, z: base.z + (D.v.z - base.z) * k };
  };

  const player0 = M.player, enemy0 = M.enemy, counter0 = M.counter;
  M.player = async function (plan) {
    const st = root.G.st, act = plan.act || {}, foes = act.target === 'enemy';
    const ids = foes ? [plan.actor].concat(plan.sweep ? st.enemies.filter(e => !st.actors[e].ko) : [plan.target]) : act.target === 'party' ? st.party.slice() : [...new Set([plan.actor, plan.target].filter(Boolean))];
    if (act.partner) ids.push(act.partner);
    D.begin(ids, 'party', !!M.x.PLAYER[plan.key] && !M.PLAIN[plan.key]);
    try { await player0(plan); } finally { D.end(); }
  };
  M.enemy = async function (plan) {
    const st = root.G.st, hit = plan.hits.map(h => h.target), all = st.party.concat(st.enemies).filter(i => !st.actors[i].ko);
    D.begin(hit.length ? [...new Set([plan.actor || st.boss].concat(hit))].filter(Boolean) : all, 'enemy', !!M.x.ENEMY[plan.key]);
    try { await enemy0(plan); } finally { D.end(); }
  };
  M.counter = async function (id) {
    const old = D.act; D.begin([id, root.G.tgt || root.G.st.boss], 'enemy', false);
    try { return await counter0(id); } finally { D.act = old; }
  };
  // moves whose old staging the class combinations replace
  M.PLAIN = { lunge: 1, shield_bash: 1, defend: 1 };
  for (const k of ['lunge', 'shield_bash']) { const old = X.PLAYER[k]; X.PLAYER[k] = plan => { const a = A(plan.actor); return a && a.unit && !plan.sweep ? M.genericPlayer(plan) : old(plan); }; }

  // ---- sparks -----------------------------------------------------------------------------------
  const COL = { gold: ['#fff3c4', '#ffcf6b', '#ff9a3c'], crimson: ['#ffe1ea', '#ff6f9f', '#c32f63'], cyan: ['#eaffff', '#8fe6ff', '#4fb6e6'], violet: ['#f4eaff', '#c3a2ff', '#8d62e0'], white: ['#ffffff', '#f6e7d2', '#cbb7e0'] };
  S.bits = [];
  S.burst = function (x, y, dir, n, col) {
    const c = COL[col] || COL.white;
    for (let i = 0; i < n && S.bits.length < 140; i++) {
      const an = (Math.random() - 0.5) * 1.7, v = 260 + Math.random() * 620;
      S.bits.push({ x, y, vx: Math.cos(an) * v * dir, vy: Math.sin(an) * v - 130, t: 0, life: 240 + Math.random() * 320, s: Math.random() < 0.25 ? 6 : 4, c: c[i % 3] });
    }
  };
  S.drawBits = function (ctx, dt) {
    if (!S.bits.length) return;
    const d = dt / 1000; ctx.save();
    for (const b of S.bits) {
      b.t += dt; b.vy += 1500 * d; b.vx *= 1 - 2.2 * d; const px = b.x, py = b.y; b.x += b.vx * d; b.y += b.vy * d;
      ctx.globalAlpha = Math.max(0, 1 - b.t / b.life); ctx.fillStyle = b.c;
      for (let k = 0; k < 3; k++) { const q = b.s - k; ctx.fillRect(Math.round((b.x + (px - b.x) * k) / 2) * 2, Math.round((b.y + (py - b.y) * k) / 2) * 2, q, q); }
    }
    S.bits = S.bits.filter(b => b.t < b.life); ctx.restore();
  };

  // ---- class combinations --------------------------------------------------------------------------
  // a lighter blow on the way to the one that counts: the foe reels, no number
  function chip(v, F, i, o) {
    o = o || {}; const c = v.center(), side = o.side || 1;
    if (o.fx !== false) S.play(o.fx || F.slash, c.x - 24 * side, c.y - 14 + (i % 2 ? 22 : 0), { scale: o.scale || 1.05, rot: i % 2 ? 0.5 : -0.35, flip: (i % 2 ? -1 : 1) * side });
    S.burst(c.x, c.y, side, 7, F.c); snd('slash', { vary: 0.15, rate: 1.1 + i * 0.08, vol: 0.8 }); snd('impact', { vary: 0.2, vol: 0.45, rate: 1.2 });
    v.flash = 0.6; v.hurt = 0.8; tw(v, { ox: 16 * side }, 50, 'out').then(() => tw(v, { ox: 0 }, 150));
    E.stop(38); S.shake(0.16); return wait(o.gap || 95);
  }
  M.chip = chip;
  const up = (a, ms) => tw(a, { wRot: -1.25 }, ms, 'out'), through = a => tw(a, { wRot: 0.8 }, 60, 'out');
  // the blow that counts
  async function finish(plan, a, v, F, h, o) {
    o = o || {}; const act = plan.act, skill = act.menu !== 'attack', c = v.center(), side = o.side || 1;
    if (!o.ready) { tw(a, { ox: -20 * side, sq: 0.07 }, 130, 'out'); if (skill) { a.glowColor = F.hex; a.glow = 0.5; snd('ting', { vol: 0.5 }); } await up(a, skill ? 230 : 140); }
    through(a); tw(a, { ox: 34 * side, sq: -0.03 }, 60, 'out');
    S.play(skill || act.ult ? F.cross : F.slash, c.x - 20 * side, c.y, { scale: skill ? 1.9 : 1.7, flip: side, light: h.light(F, 340, 1) });
    if (skill) S.play(F.big, c.x, c.y, { scale: 1.1 });
    snd('slash_heavy', { vary: 0.1 });
    M.hitVarric(plan, 0, Object.assign(h.hitOpt(true), { heavy: true, stop: skill ? 130 : 95, shake: skill ? 0.65 : 0.45, dir: side }));
    tw(a, { glow: 0 }, 260); await wait(skill ? 300 : 230);
  }
  const COMBO = M.COMBO = {};
  // blade: two quick cuts from either hand, a breath, then the whole body behind the third
  COMBO.blade = async function (plan, a, v, F, h) {
    const f = X.front(150);
    await h.wind(a, 130); await X.dashTo(a, f.x, f.y, 150);
    through(a); await chip(v, F, 0);
    await up(a, 60); through(a); a.x += 12; await chip(v, F, 1);
    await finish(plan, a, v, F, h);
  };
  // vanguard: shoulders in, leaps, and comes down with the weapon
  COMBO.vanguard = async function (plan, a, v, F, h) {
    const f = X.front(165);
    await h.wind(a, 170); await X.dashTo(a, f.x, f.y, 190);
    a.play && a.play('block', { hold: 90 }); await chip(v, F, 0, { fx: 'impact_ring', scale: 1, gap: 90 });
    if (a.stopClip) a.stopClip();
    snd('whoosh', { rate: 0.8 }); up(a, 200); a.trail = true;
    await tw(a, { air: 130, x: f.x - 46 }, 230, 'out'); await wait(60);
    tw(a, { x: f.x + 20 }, 110, 'in'); await tw(a, { air: 0 }, 110, 'in'); a.trail = false;
    S.play('dust_ring', a.x + 60, a.y + 4, { scale: 1.6, layer: 'back' }); S.ring(v.x, v.y, '255,225,170', 1); snd('impact_big', { vol: 0.6 });
    await finish(plan, a, v, F, h, { ready: true });
  };
  // shade: gone before the first cut is felt; ends from behind
  COMBO.shade = async function (plan, a, v, F, h) {
    const f = X.front(150), y0 = a.y;
    await h.wind(a, 90); await X.dashTo(a, f.x, f.y, 110); through(a); await chip(v, F, 0, { gap: 60 });
    S.play('smoke', a.x, a.y - 60, { scale: 1 }); a.alpha = 0; snd('whoosh', { rate: 1.4 }); await wait(110);
    a.x = v.x + 140 + (v.rig.front || 0) * v.sc * 0.4; a.sx = -1; a.alpha = 1; await up(a, 90);
    await finish(plan, a, v, F, h, { side: -1, ready: plan.act.menu === 'attack' });
    a.alpha = 0; S.play('smoke', a.x, a.y - 60, { scale: 0.9 }); await wait(70); a.sx = 1; a.x = f.x; a.y = f.y || y0; a.alpha = 1;
  };
  // warden: a shove that opens the guard, then one measured blow through it
  COMBO.warden = async function (plan, a, v, F, h) {
    const f = X.front(155);
    await h.wind(a, 170); await X.dashTo(a, f.x, f.y, 190);
    through(a); await chip(v, F, 0, { fx: 'impact_ring', scale: 1.1, gap: 150 });
    await finish(plan, a, v, F, h);
  };

  // ---- the enemy's tell --------------------------------------------------------------------------------
  const defend0 = M.defend;
  M.defend = async function (hit, lead, at) {
    // early enough to answer: seen, then tapped, falls inside the window (moves.js, M.defend)
    if (hit.dodge || hit.parry) wait(Math.max(0, lead - (hit.tight ? 330 : 420))).then(() => {
      const a = M.BOSS(); if (!a || !shown(a) || root.G.st.over) return;
      const p = a.unit ? a.weaponTip() : a.center();
      S.play('parry_star', p.x, p.y, { scale: 0.75, exact: true, layer: 'top', light: { c: !hit.dodge ? 'crimson' : 'gold', r: 200, i: 0.8 } });
      snd('ting', { vol: 0.35, rate: hit.parry ? 1.5 : 0.9 });
    });
    return defend0(hit, lead, at);
  };
})(window);
