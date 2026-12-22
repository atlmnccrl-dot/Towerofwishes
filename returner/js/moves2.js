/* Choreography for everyone the forge drew: the 36 units' actions and the new creatures' moves.
 * One action is staged from what it does (a blow, a shot, a sweep, a spell, a support art, a
 * technique) and from its owner's colour; one enemy move from how it is thrown (bestiary `anim`).
 * The hand-made scenes in moves.js keep their own; anything without one comes here. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, B = root.Battle, M = root.Moves, X = M.x;
  let G; const bind0 = M.bind; M.bind = g => { G = g; bind0(g); };
  const A = id => S.actors[id];
  const snd = (n, o) => E.audio.play(n, o);
  const wait = ms => E.wait(ms);
  const tw = (o, p, ms, e) => E.tween(o, p, ms, e);

  // ---- colour families: which baked effects a hero or a creature throws -------------------------
  const FAM = {
    gold:    { c: 'gold',    hex: '#ffd27a', slash: 'slash_gold',    spark: 'spark_gold',    wave: 'wave_gold',    ring: 'shockwave_gold',   sigil: 'sigil_gold', pillar: 'pillar_gold',    motes: 'motes_gold', big: 'explosion_gold', cross: 'cross_slash' },
    crimson: { c: 'crimson', hex: '#ff5f97', slash: 'slash_crimson', spark: 'spark_crimson', wave: 'wave_crimson', ring: 'impact_ring',      sigil: 'well_crimson', pillar: 'pillar_crimson', motes: 'embers',     big: 'flame_aura',     cross: 'cross_crimson' },
    cyan:    { c: 'cyan',    hex: '#8fe6ff', slash: 'slash_silver',  spark: 'spark_cyan',    wave: 'wave_cyan',    ring: 'shockwave_cyan',   sigil: 'sigil_cyan', pillar: 'lightning_cyan', motes: 'motes_cyan', big: 'splash_cyan',    cross: 'cross_slash' },
    violet:  { c: 'violet',  hex: '#b49cff', slash: 'slash_silver',  spark: 'spark_white',   wave: 'wave_ink',     ring: 'shockwave_violet', sigil: 'sigil_ink',  pillar: 'lightning_violet', motes: 'motes_cyan', big: 'gravity_well',   cross: 'cross_slash' },
    white:   { c: 'white',   hex: '#f4f0ff', slash: 'slash_silver',  spark: 'spark_white',   wave: 'wave_cyan',    ring: 'impact_ring',      sigil: 'sigil_cyan', pillar: 'lightning_cyan', motes: 'motes_cyan', big: 'smoke',          cross: 'cross_slash' },
  };
  // a unit's own light (its manifest's glow) decides its family
  function famOfHex(hex) {
    if (!hex || hex[0] !== '#') return FAM.white;
    const r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    if (mx - mn < 50) return FAM.white;
    if (r === mx) return g > 150 ? FAM.gold : FAM.crimson;
    if (b === mx) return r > 140 ? FAM.violet : FAM.cyan;
    return FAM.cyan;                                  // the green lights use the cyan effects
  }
  const famOf = a => (a && a.unit && famOfHex(a.unit.glow)) || FAM.white;
  M.fam = famOf; M.FAM = FAM;
  // a move of one element (fire, blood or frost, read from its name: js/hints.js) keeps its family's
  // effects and gains alternates of that element only, in the roles where the packs have one
  // (js/scene.js S.elemKey; tools/pack_vfx.py)
  const ELEM = { fire: { spark: ['fire_burst', 'fire_burst_b'] }, blood: { spark: ['blood_burst'], sigil: ['blood_swirl'] }, frost: { ring: ['ice_spikes'] } };
  function elemFam(F, name, m) {
    const el = root.Hints && root.Hints.elementOf(name, m), roles = el && ELEM[el];
    if (!roles) return F;
    const o = Object.assign({}, F);
    for (const r in roles) o[r] = S.elemKey(F[r], el, roles[r]);
    return o;
  }
  M.elemFam = elemFam;
  const light = (F, r, i) => ({ c: F.c, r: r || 280, i: i || 0.85 });
  const foeOf = id => G.st.actors[id];
  const liveFoes = () => G.st.enemies.filter(id => !foeOf(id).ko).map(A).filter(Boolean);
  const liveParty = () => G.st.party.filter(id => !G.st.actors[id].ko).map(A).filter(Boolean);
  const tipOf = a => a.unit ? a.weaponTip() : a.center();

  // a bolt of light from one point to another
  async function bolt(F, from, to, ms, scale) {
    const b = S.play(F.spark, from.x, from.y, { scale: scale || 0.7, loop: true, light: light(F, 220, 1) });
    if (!b) return wait(ms);
    b.fps = 30;
    const tr = S.play(F.motes, from.x, from.y, { loop: true, follow: () => ({ x: b.x, y: b.y }) });
    await tw(b, { x: to.x, y: to.y }, ms, 'in');
    S.kill(b); S.kill(tr);
  }
  // a hero's weapon: wind back, then through (the sheet shows the smear while it turns fast)
  async function wind(a, ms) { await tw(a, { wRot: -1.2, ox: -14 * a.mir }, ms, 'out'); }
  function cut(a) { return tw(a, { wRot: 0.8, ox: 10 * a.mir }, 70, 'out'); }
  function rest(a, ms) { return tw(a, { wRot: 0, ox: 0, rot: 0, sq: 0, oy: 0 }, ms || 260, 'inout'); }

  // ===================================================================================
  // The party
  // ===================================================================================
  M.genericPlayer = async function (plan) {
    const a = A(plan.actor), act = plan.act, F = elemFam(famOf(a), act.name, act);
    if (!a) return;
    if (act.ult) await root.Cine.cutIn(plan.actor, act.name.toUpperCase(), B.PARTY[plan.actor].name.toUpperCase() + (B.PARTY[plan.actor].roleName ? '  ·  ' + B.PARTY[plan.actor].roleName.toUpperCase() : ''), F.hex);
    const role = B.PARTY[plan.actor] && B.PARTY[plan.actor].unitRole, sig = act.ult && M.SIGNATURE && M.SIGNATURE[role];
    if (act.target !== 'enemy') { if (act.ult && M.SIGNATURE && M.SIGNATURE.dome) await M.SIGNATURE.dome(plan, a, F); return support(plan, a, F); }
    if (act.bond) await bondOpen(plan, a, F);
    if (act.ult) { X.scr({ letterbox: 1, dark: 0.4 }, 240); a.glowColor = F.hex; tw(a, { glow: 0.5 }, 300); }
    try {
      if (sig) await sig(plan, a, F, { hitOpt: last => hitOpt(F, act, last), liveFoes, light, bolt, wind, cut, rest, tipOf });
      else if (act.kind === 'mag') await spell(plan, a, F);
      else if (act.ranged) await shot(plan, a, F);
      else await melee(plan, a, F);
    } finally {
      if (act.ult) { X.scr({ letterbox: 0, dark: 0 }, 400); tw(a, { glow: 0 }, 500); }
    }
  };

  // a bonded pair: the partner opens (a bolt of their own light at the foe), then the hero strikes
  async function bondOpen(plan, a, F) {
    const b = A(plan.act.partner), t = A(plan.target) || M.BOSS(); if (!b || !t) return;
    const G2 = famOf(b);
    S.pop('BOND', (a.center().x + b.center().x) / 2, Math.min(a.top(), b.top()) - 20, { size: 34, color: G2.hex, font: 'Cinzel', weight: 900, life: 1100 });
    a.glowColor = F.hex; b.glowColor = G2.hex; tw(a, { glow: 0.45 }, 200); tw(b, { glow: 0.45 }, 200);
    await wind(b, 180); cut(b); snd('whoosh', { rate: 1.2 });
    await bolt(G2, tipOf(b), t.center(), 220, 0.8);
    S.play('impact_ring', t.center().x, t.center().y, { scale: 1.4 });
    rest(b, 260); tw(b, { glow: 0 }, 700); tw(a, { glow: 0 }, 900);
  }
  // what a blow leaves on the foe: shown once, after the last hit
  function marks(plan, F) {
    const act = plan.act, seen = {};
    for (const h of plan.hits) {
      const v = A(h.target); if (!v || seen[h.target] || foeOf(h.target).ko) continue; seen[h.target] = 1;
      const c = v.center(), tag = act.burn ? (act.burnName || 'Burning') : act.delay ? 'Delayed' : act.weaken ? 'Weakened' : act.mark ? 'Marked' : null;
      if (tag) { S.pop(tag.toUpperCase(), c.x, v.top() + 10, { size: 26, color: F.hex }); v.glowColor = F.hex; v.glow = 0.35; tw(v, { glow: 0 }, 900); }
    }
  }
  const hitOpt = (F, act, last) => ({ spark: F.spark, light: F.c, sfx: act.ult && last ? 'impact_big' : 'impact', stop: act.ult && last ? 180 : undefined, shake: act.ult && last ? 1 : undefined });

  async function melee(plan, a, F) {
    const act = plan.act, n = plan.hits.length, big = act.ult ? 1.5 : 1;
    const role = B.PARTY[plan.actor] && B.PARTY[plan.actor].unitRole, combo = n === 1 && !plan.sweep && !act.ult && M.COMBO && (M.COMBO[role] || M.COMBO.blade);
    if (combo) {
      await combo(plan, a, M.BOSS(), F, { hitOpt: last => hitOpt(F, act, last), light, wind, cut, rest });
      marks(plan, F); rest(a, 260); await X.goHome(a, 330, true); return;
    }
    const v = M.BOSS(), f = X.front(act.sweep && plan.sweep ? 190 : 150);
    M.cam((a.x + v.x) / 2 + 120, 540, 1.1, 360);
    await wind(a, 190);
    await X.dashTo(a, f.x, f.y, 160);
    if (plan.sweep) {
      // one wide cut across the whole line
      await tw(a, { wRot: -1.25 }, 120, 'out'); cut(a);
      const xs = liveFoes().map(e => e.x), mid = xs.length ? (Math.min(...xs) + Math.max(...xs)) / 2 : v.x;
      S.play(F.wave, mid, f.y - 90, { scale: 1.5 * big, light: light(F, 420, 1) });
      S.play(F.slash, f.x + 110, f.y - 110, { scale: 1.6 * big });
      snd('slash_heavy');
      M.hitVarric(plan, 0, hitOpt(F, act, true));
      await wait(260);
    } else {
      for (let i = 0; i < n; i++) {
        const last = i === n - 1;
        await tw(a, { wRot: -1.25 }, n > 2 ? 70 : 110, 'out');
        cut(a);
        const t = A(plan.hits[i].target) || v, c = t.center();
        S.play(last && (n > 1 || act.ult) ? F.cross : F.slash, c.x - 30, c.y, { scale: (last ? 1.5 : 1.1) * big, flip: i % 2 ? -1 : 1, rot: (i % 3 - 1) * 0.4, light: light(F, 280, 0.8) });
        snd(last && n > 1 ? 'slash_heavy' : 'slash', { vary: 0.12 });
        if (last && act.ult) { S.impactFrame(90, 1); S.play(F.big, c.x, c.y, { scale: 1.4 }); }
        M.hitVarric(plan, i, hitOpt(F, act, last));
        await wait(n > 3 ? 110 : 170);
      }
    }
    marks(plan, F);
    await wait(140);
    M.camHome(450);
    rest(a, 300);
    await X.goHome(a, 340, true);
  }

  // a bolt, an arrow, a thrown thing: from where the hero stands
  async function shot(plan, a, F) {
    const act = plan.act, n = plan.hits.length, big = act.ult ? 1.5 : 1;
    M.cam(E.W / 2 + 60, 520, 1.04, 360);
    await wind(a, 240);
    if (plan.sweep) {
      cut(a); snd('whoosh', { rate: 1.3 });
      await Promise.all(liveFoes().map((e, i) => wait(i * 60).then(() => bolt(F, tipOf(a), e.center(), 260))));
      for (const e of liveFoes()) S.play('impact_ring', e.center().x, e.center().y, { scale: 1.6 });
      M.hitVarric(plan, 0, hitOpt(F, act, true));
    } else {
      for (let i = 0; i < n; i++) {
        const t = A(plan.hits[i].target) || M.BOSS(), last = i === n - 1;
        // one arrow is loosed as three: two quick, then a full draw
        if (n === 1 && !act.ult && M.chip) {
          for (let q = 0; q < 2; q++) { cut(a); snd('whoosh', { rate: 1.6, vol: 0.5 }); await bolt(F, tipOf(a), t.center(), 130, 0.45); await M.chip(t, F, q, { fx: false, gap: 30 }); await tw(a, { wRot: -1.2 }, 70, 'out'); }
          tw(a, { ox: -16 }, 200, 'out'); await wait(200);
        }
        if (i) await tw(a, { wRot: -1.2 }, 90, 'out');
        cut(a); snd('whoosh', { rate: 1.4, vol: 0.6, vary: 0.1 });
        await bolt(F, tipOf(a), t.center(), n > 2 ? 170 : 250, 0.7 * big);
        const c = t.center();
        S.play('impact_ring', c.x, c.y, { scale: 1.5 * big });
        if (last && act.ult) { S.impactFrame(90, 1); S.play(F.pillar, t.x, t.y + 6, { ay: 1, scale: 1.3, light: light(F, 480, 1) }); }
        M.hitVarric(plan, i, hitOpt(F, act, last));
        await wait(n > 3 ? 70 : 120);
      }
    }
    marks(plan, F);
    await wait(240);
    M.camHome(420);
    await rest(a, 280);
  }

  // a spell: a sigil at the staff, the answer falls on the foe (M.player already has the hero casting)
  async function spell(plan, a, F) {
    const act = plan.act, n = plan.hits.length, big = act.ult ? 1.5 : 1, tip = tipOf(a);
    const sig = S.play(F.sigil, tip.x, tip.y, { scale: 0.9, loop: true, life: 2400, light: light(F, 260, 0.9), fadeIn: 150 });
    snd('magic', { vary: 0.1 });
    a.glowColor = F.hex; tw(a, { glow: 0.3 }, 200);
    await wait(420);
    const targets = plan.sweep ? liveFoes() : null;
    if (targets) {
      for (const e of targets) { S.play(F.sigil, e.x, e.y, { scale: 2.2, layer: 'back', life: 800, light: { c: F.c, r: 300, i: 0.8, floor: e.y } }); }
      await wait(260);
      for (const e of targets) S.play(F.pillar, e.x, F.pillar.startsWith('lightning') ? e.y - 280 : e.y + 6, { ay: F.pillar.startsWith('lightning') ? 0.5 : 1, scale: 1.3 * big, light: light(F, 380, 1) });
      snd('crack'); S.flash(F.hex, 0.3, 140);
      M.hitVarric(plan, 0, hitOpt(F, act, true));
    } else {
      for (let i = 0; i < n; i++) {
        const t = A(plan.hits[i].target) || M.BOSS(), last = i === n - 1;
        if (n === 1 && !act.ult && M.chip) for (let q = 0; q < 2; q++) { await bolt(F, tipOf(a), t.center(), 170, 0.5); await M.chip(t, F, q, { fx: false, gap: 40 }); }
        await bolt(F, tipOf(a), t.center(), n > 2 ? 190 : 300, (n === 1 ? 1.15 : 0.8) * big);
        const c = t.center();
        S.play('impact_ring', c.x, c.y, { scale: 1.8 * big });
        if (last && (act.ult || n === 1)) S.play(F.big, c.x, c.y, { scale: 1.1 * big, light: light(F, 360, 1) });
        if (last && act.ult) { S.impactFrame(90, 1); S.flash(F.hex, 0.4, 160); }
        M.hitVarric(plan, i, hitOpt(F, act, last));
        await wait(n > 3 ? 80 : 150);
      }
    }
    S.kill(sig);
    marks(plan, F);
    tw(a, { glow: 0 }, 300);
    await wait(320);
  }

  // support: the rules are applied first, so the scene shows exactly what changed
  async function support(plan, a, F) {
    const act = plan.act, st = G.st, before = {};
    for (const id of st.party) { const p = st.actors[id]; before[id] = { hp: p.hp, sp: p.sp, barrier: p.barrier, ko: p.ko }; }
    const tip = tipOf(a);
    M.cam(a.x + 120, 560, 1.06, 380);
    const sig = S.play(F.sigil, tip.x, tip.y, { scale: 1.1, loop: true, life: 1500, light: light(F, 320, 0.9) });
    snd(act.heal || act.healParty || act.revive || act.reviveAll ? 'heal' : 'ward');
    a.glowColor = F.hex; tw(a, { glow: 0.35 }, 200);
    await wait(380);
    B.finishPlayerAction(st, plan); plan._finished = true;
    let shown = 0;
    for (const id of st.party) {
      const p = st.actors[id], t = A(id), b = before[id]; if (!t) continue;
      const c = t.center(), lines = [];
      if (b.ko && !p.ko) { M.rise(t); S.play('pillar_gold', t.x, t.y + 6, { ay: 1, scale: 1, light: { c: 'gold', r: 300, i: 1 } }); lines.push(['RETURNED', '#ffd27a']); }
      if (p.hp > b.hp && !b.ko) lines.push(['+' + (p.hp - b.hp), '#8fffc8']);
      if (p.barrier > b.barrier) { S.play('barrier_cyan', t.x, t.y - 40, { scale: 1.4 * t.sc, life: 1200, ay: 1, alpha: 0.9 }); lines.push(['WARD ' + p.barrier, '#8fe6ff']); }
      if (p.sp > b.sp && id !== plan.actor) lines.push(['+' + (p.sp - b.sp) + ' SP', '#8fe6ff']);
      const hit = id === plan.actor ? act.target === 'self' || act.target === 'party' : act.target === 'party' || id === plan.target;
      if (hit && !p.ko) {
        if (act.buff) lines.push(['+' + Math.round(act.buff.atk * 100) + '% DAMAGE', '#ffd27a']);
        if (act.haste) lines.push(['SOONER', '#e6d2ff']);
        if (act.cleanse && lines.length < 2) lines.push(['CLEANSED', '#8fffc8']);
        if (act.intercept) lines.push(['HOLDS THE LINE', '#ffd27a']);
        if (act.bulwark) lines.push(['BRACED', '#ffd27a']);
        if (act.moonstep) lines.push(['READY', '#e6d2ff']);
      }
      if (!lines.length) continue;
      S.play(F.motes, t.x, t.y - 70, { scale: 1.6 });
      t.glowColor = lines[0][1]; t.glow = 0.5; tw(t, { glow: 0 }, 900);
      lines.slice(0, 2).forEach(([s, col], i) => S.pop(s, c.x, c.y - 40 - i * 34, { color: col, size: i ? 24 : 34 }));
      if (root.HUD.cards[id]) root.HUD.cards[id].hp = p.hp;
      shown++; await wait(110);
    }
    if (!shown) S.pop(act.name.toUpperCase(), a.center().x, a.top() - 10, { size: 28, color: F.hex });
    await wait(620);
    S.kill(sig); tw(a, { glow: 0 }, 300);
    M.camHome(400);
    await wait(200);
    G.refresh();
  }

  // ===================================================================================
  // The new creatures
  // ===================================================================================
  // one of the forge's creatures falls: it sinks into its own light
  M.unitFalls = function (a, kind) {
    const F = FAM[(B.FOES[kind] || {}).fx] || famOf(a), c = a.center();
    snd('thud'); snd('wind', { vol: 0.4, rate: 1.3 });
    S.play(F.spark, c.x, c.y, { scale: 1.8, light: light(F, 260, 0.8) }); S.play('smoke', c.x, a.y - 20, { scale: 1.5 });
    a.down = 0.5; a.glowColor = F.hex; a.glow = 0.5;
    wait(240).then(() => { a.down = 1; });
    tw(a, { glow: 0 }, 700).then(() => wait(250)).then(() => tw(a, { alpha: 0 }, 600, 'in')).then(() => { a.hidden = true; });
  };

  const groupsOf = plan => { const g = []; for (const h of plan.hits) (g[h.index] = g[h.index] || []).push(h); return g.filter(Boolean); };
  const idx = (plan, h) => plan.hits.indexOf(h);
  const mid = list => ({ x: list.reduce((s, t) => s + t.x, 0) / list.length, y: list.reduce((s, t) => s + t.y, 0) / list.length });

  M.genericEnemy = async function (plan) {
    const a = A(plan.actor), mv = plan.move, F = elemFam(FAM[mv.fx] || famOf(a), mv.name, mv);
    if (!a) return;
    const fn = THROWN[mv.anim] || THROWN.strikes;
    await fn(plan, a, F, mv);
    G.refresh();
  };
  const THROWN = {};

  // walks in; each blow winds away from the hero and comes through on the beat
  THROWN.strikes = async function (plan, a, F, mv) {
    const t0 = A(plan.hits[0].target), d = X.before(t0, 150 + a.rig.front * a.sc * 0.5);
    M.cam((a.x + t0.x) / 2, 500, 1.07, 420);
    snd('whoosh', { rate: 0.8 });
    await X.foeGo(a, d.x, d.y, 400);
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target), lead = (mv.rhythm && mv.rhythm[i]) || (h.fast ? 420 : 650);
      const def = M.defend(h, lead);
      // steps back and coils, then comes through with its weight
      tw(a, { wRot: -1.25, sq: 0.08, ox: 34 }, lead * 0.6, 'out');
      await wait(lead - 90);
      snd('slash', { vary: 0.12 }); a.trail = true;
      tw(a, { wRot: 0.8, sq: -0.04, ox: -30 }, 90, 'in').then(() => { a.trail = false; });
      const dd = await def, c = t.center();
      S.play(F.slash, c.x, c.y - 10, { scale: 1.4, flip: i % 2 ? 1 : -1, light: light(F, 240, 0.7) });
      h._res = await X.land(plan, i, dd, { spark: F.spark });
    }
    await wait(220);
    M.camHome(450);
    tw(a, { wRot: 0, sq: 0, ox: 0 }, 300);
    await X.foeHome(a, 440);
  };

  // one great blow from above: it cannot be parried
  THROWN.slam = async function (plan, a, F) {
    const h = plan.hits[0], t = A(h.target), d = X.before(t, 160 + a.rig.front * a.sc * 0.5);
    M.cam((a.x + t.x) / 2, 490, 1.07, 480);
    snd('thud', { vol: 0.5 }); S.shake(0.2);
    await X.foeGo(a, d.x, d.y, 480);
    const lead = 900, def = M.defend(h, lead);
    snd('riser', { vol: 0.5 });
    tw(a, { wRot: -1.25 }, lead * 0.6, 'out');
    await tw(a, { air: 70, sq: -0.08 }, lead * 0.72, 'out');
    tw(a, { wRot: 0.8 }, 80, 'in');
    await tw(a, { air: 0, sq: 0.14 }, lead * 0.28, 'in');
    const dd = await def;
    S.play('impact_ring', t.x, t.y, { scale: 2.2, ay: 0.5 }); S.play(F.ring, t.x, t.y + 4, { scale: 1.2, layer: 'back', light: light(F, 340, 0.9) });
    S.shake(0.8);
    h._res = await X.land(plan, 0, dd, { sfx: 'impact_big', spark: F.spark });
    await wait(300);
    M.camHome(450);
    tw(a, { wRot: 0, sq: 0 }, 300);
    await X.foeHome(a, 520);
  };

  // every hero at once, one group of hits per beat: a single read of the timing answers for all
  async function onAll(plan, a, F, lead, show, opt) {
    for (const g of groupsOf(plan)) {
      const def = M.defend(g[0], lead);
      await show(g, lead);
      const dd = await def;
      for (const h of g) h._res = await X.land(plan, idx(plan, h), dd, Object.assign({ spark: F.spark }, opt));
      await wait(160);
    }
  }
  THROWN.sweep = async function (plan, a, F) {
    const ts = liveParty(), m = mid(ts);
    M.cam(E.W / 2 - 40, 520, 1.0, 420);
    await X.foeGo(a, Math.max(...ts.map(t => t.x)) + 230, m.y, 420);
    await onAll(plan, a, F, 780, async (g, lead) => {
      tw(a, { wRot: -1.25, sq: 0.06 }, lead * 0.75, 'out');
      await wait(lead - 80);
      snd('slash_heavy'); tw(a, { wRot: 0.8 }, 80, 'in');
      await wait(80);
      S.play(F.wave, m.x + 60, m.y - 90, { scale: 1.6, flip: -1, light: light(F, 460, 1) });
      S.shake(0.5);
    });
    await wait(200);
    M.camHome(450);
    tw(a, { wRot: 0, sq: 0 }, 300);
    await X.foeHome(a, 460);
  };
  THROWN.cast = async function (plan, a, F) {
    const tip = tipOf(a);
    M.cam(E.W / 2 - 40, 500, 0.99, 420);
    a.casting = E.t; snd('magic', { rate: 0.8 }); snd('riser', { vol: 0.5 });
    const sig = S.play(F.sigil, tip.x, tip.y, { scale: 1.3, loop: true, light: light(F, 320, 0.9) });
    await onAll(plan, a, F, 1050, async (g, lead) => {
      await wait(380);
      const marksOn = g.map(h => { const t = A(h.target); return S.play(F.sigil, t.x, t.y, { scale: 1.6, layer: 'back', loop: true, alpha: 0.8, light: { c: F.c, r: 220, i: 0.6, floor: t.y } }); });
      await wait(lead - 380);
      marksOn.forEach(S.kill);
      S.flash(F.hex, 0.25, 140); snd('crack');
      for (const h of g) { const t = A(h.target), up = F.pillar.startsWith('lightning'); S.play(F.pillar, t.x, up ? t.y - 280 : t.y + 6, { ay: up ? 0.5 : 1, scale: 1.1, light: light(F, 320, 1) }); }
    }, { sfx: 'magic' });
    S.kill(sig); a.casting = 0;
    await wait(260);
    M.camHome(450);
  };
  // the charged attack let go: nothing blocks it
  THROWN.release = async function (plan, a, F) {
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    const c0 = a.center();
    X.scr({ letterbox: 1, dark: 0.45 }, 260);
    M.cam(c0.x - 120, c0.y - 40, 1.2, 420);
    a.casting = E.t; a.glowColor = F.hex; tw(a, { glow: 0.7 }, 400);
    snd('charge'); snd('riser');
    S.play(F.ring, a.x, a.y, { scale: 2.2, layer: 'back', light: light(F, 520, 1) });
    await wait(520);
    M.cam(E.W / 2 - 60, 500, 0.97, 300);
    await onAll(plan, a, F, 820, async (g, lead) => {
      await wait(lead - 120);
      S.impactFrame(110, 0); S.flash(F.hex, 0.8, 260); snd('boom'); S.shake(1.2);
      await wait(120);
      for (const h of g) { const t = A(h.target); S.play(F.big, t.x, t.y - 80, { scale: 1.5, light: light(F, 460, 1) }); S.play(F.ring, t.x, t.y, { scale: 1.6, layer: 'back' }); }
    }, { sfx: 'impact_big' });
    a.casting = 0; tw(a, { glow: 0 }, 500);
    X.scr({ letterbox: 0, dark: 0 }, 400);
    await wait(300);
    M.camHome(500);
  };
  // one shot that comes late
  THROWN.shot = async function (plan, a, F) {
    const h = plan.hits[0], t = A(h.target);
    M.cam((a.x + t.x) / 2, 480, 1.03, 420);
    const lead = 1000, def = M.defend(h, lead);
    tw(a, { wRot: -1.25 }, 420, 'out'); snd('whoosh', { rate: 1.3, vol: 0.6 });
    await wait(lead - 380);
    tw(a, { wRot: 0.8 }, 70, 'in');
    await bolt(F, tipOf(a), t.center(), 380, 0.9);
    const dd = await def;
    h._res = await X.land(plan, 0, dd, { spark: F.spark });
    await wait(240);
    M.camHome(420); tw(a, { wRot: 0 }, 300);
  };
  // several, out of rhythm, at anyone
  THROWN.volley = async function (plan, a, F, mv) {
    M.cam(E.W / 2 - 20, 500, 1.0, 420);
    a.casting = E.t; snd('magic', { rate: 1.1 });
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target), lead = (mv.rhythm && mv.rhythm[i]) || 600;
      const def = M.defend(h, lead);
      await wait(Math.max(0, lead - 300));
      snd('whoosh', { rate: 1.4, vol: 0.5, vary: 0.2 });
      await bolt(F, tipOf(a), t.center(), 300, 0.7);
      const dd = await def;
      h._res = await X.land(plan, i, dd, { spark: F.spark });
    }
    a.casting = 0;
    await wait(240);
    M.camHome(420);
  };
  THROWN.charge = async function (plan, a, F) {
    const c = a.center();
    M.cam(c.x - 100, c.y - 30, 1.15, 500);
    a.casting = E.t; snd('charge'); snd('riser', { vol: 0.6 });
    const aura = S.play(F.sigil, a.x, a.y, { scale: 2.6, loop: true, layer: 'back', light: { c: F.c, r: 420, i: 0.9, floor: a.y } });
    const m = S.play(F.motes, c.x, c.y, { scale: 1.8, loop: true, follow: () => a.center() });
    if (G.chargeFx) G.chargeFx.forEach(S.kill);
    G.chargeFx = [aura, m].filter(Boolean);
    a.glowColor = F.hex; a.glow = 0.4; tw(a, { glow: 0.15 }, 900);
    S.pop('CHARGING', c.x, a.top() - 20, { size: 32, color: F.hex, font: 'Cinzel', weight: 900, life: 1400 });
    await wait(900);
    a.casting = 0;
    M.camHome(450);
    G.setContext({ icon: 'skybreaker', title: plan.move.name, sub: B.MOVES[plan.move.releases] ? B.MOVES[plan.move.releases].name + ' is coming' : '', lines: ['Break it or sever the charge,', 'or dodge at the last moment.'], lineColor: '#ff9fbf' }, 4200);
  };
  THROWN.stance = async function (plan, a, F) {
    const c = a.center();
    snd('ting'); snd('ward', { rate: 0.7, vol: 0.5 });
    a.guarding = true; wait(1400).then(() => { a.guarding = false; });
    if (G.sigilStance) S.kill(G.sigilStance);
    G.sigilStance = S.play(F.sigil, a.x, a.y, { scale: 2.2, loop: true, layer: 'back', alpha: 0.8, light: { c: F.c, r: 300, i: 0.6, floor: a.y } });
    S.pop('IT WAITS', c.x, a.top() - 20, { size: 30, color: F.hex, font: 'Cinzel', weight: 900, life: 1300 });
    await wait(800);
  };
  // a Sure Strike readied: the next move's blows cannot be dodged or parried
  THROWN.focus = async function (plan, a, F) {
    const c = a.center();
    snd('ward', { rate: 0.6, vol: 0.6 }); snd('riser', { vol: 0.4 });
    a.glowColor = '#ff6a6a'; a.glow = 0.9; a.casting = E.t;
    S.play(F.sigil, a.x, a.y, { scale: 1.8, layer: 'back', alpha: 0.85, life: 1100, light: { c: 'crimson', r: 280, i: 0.7, floor: a.y } });
    S.pop('SURE STRIKE', c.x, a.top() - 20, { size: 30, color: '#ff8a8a', font: 'Cinzel', weight: 900, life: 1300 });
    await wait(900);
    tw(a, { glow: 0.35 }, 400);
  };
  THROWN.mend = async function (plan, a, F) {
    a.casting = E.t; snd('heal');
    await wait(320);
    const h = plan.heal, t = h && A(h.target);
    if (t) {
      const c = t.center();
      S.play(F.motes, c.x, c.y, { scale: 1.8, light: light(F, 240, 0.7) }); S.play('impact_ring', c.x, c.y, { scale: 1.5 });
      t.glowColor = '#8fffd8'; t.glow = 0.5; tw(t, { glow: 0 }, 900);
      S.pop('+' + h.amount, c.x, c.y - 40, { color: '#8fffc8' });
    }
    await wait(620); a.casting = 0;
  };
  THROWN.guard = async function (plan, a, F) {
    const w = plan.ward && A(plan.ward);
    snd('clang', { rate: 0.5 }); a.guarding = true; wait(1200).then(() => { a.guarding = false; });
    await wait(260);
    if (w) {
      const c = w.center();
      S.play('barrier_cyan', w.x, w.y - 20, { scale: 1.6 * w.sc, ay: 1, life: 900, alpha: 0.9 });
      S.pop('GUARDED', c.x, w.top() - 30, { size: 30, color: '#c9c3d6', font: 'Cinzel', weight: 900 });
    }
    await wait(640);
  };

  // a wound that eats at a foe when its turn comes (Burning, Bleeding, Poisoned)
  M.burnTick = async function (id, info) {
    const a = A(id); if (!a || !info.dmg) return;
    const c = a.center();
    // a bleed bleeds (it used to show the fire's embers); a burn keeps its embers and bursts in fire
    const nm = String(info.name || 'Burning').toUpperCase();
    if (nm === 'BLEEDING') S.play('blood_burst', c.x, c.y, { scale: 1.4 });
    else { S.play('embers', c.x, c.y, { scale: 1.3 }); if (nm === 'BURNING') S.play('fire_burst', c.x, c.y, { scale: 1.1, light: { c: 'gold', r: 220, i: 0.7 } }); }
    a.flash = 0.6; a.hurt = 0.6;
    S.pop(info.dmg, c.x, c.y - 40, { color: '#ffb86b', size: 34 });
    S.pop(String(info.name || 'Burning').toUpperCase(), c.x, a.top() - 10, { size: 22, color: '#ffb86b' });
    snd('impact', { vol: 0.5, rate: 1.3 });
    if (info.returned) M.foeReturns(id); else if (info.ko) M.foeFalls(id);
    await wait(info.ko ? 800 : 520);
  };
})(window);
