/* Choreography: how every action plays out on the battlefield.
 * Each function is async and drives actors, camera, effects and sound on game time.
 * Hits are applied (Battle.applyPlayerHit / applyEnemyHit) at the frame of impact. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, B = root.Battle;
  const M = root.Moves = {};
  const A = id => S.actors[id];
  const snd = (n, o) => E.audio.play(n, o);
  const wait = ms => E.wait(ms);
  const tw = (o, p, ms, e) => E.tween(o, p, ms, e);
  let G = null;
  M.bind = g => { G = g; };

  // ---- camera ------------------------------------------------------------------
  M.cam = (cx, cy, z, ms, ease) => tw(S.cam, { cx, cy, z }, ms, ease || 'inout');
  M.camHome = ms => M.cam(E.W / 2, E.H / 2, 1, ms || 450);
  const scr = (p, ms, e) => tw(S.scr, p, ms, e);

  // ---- helpers ---------------------------------------------------------------------
  function hitPoint(a) { const c = a.center(); return { x: c.x, y: c.y }; }
  // the enemy in play: the boss, or in a group fight the one an action is aimed at (or that is acting)
  const BOSS = () => A(G.tgt && S.actors[G.tgt] ? G.tgt : G.st.boss);
  M.BOSS = BOSS;
  function varricFront(dist) { const v = BOSS(); return { x: v.x - (dist || 150) - (v.rig.front || 0) * v.sc, y: v.y + 18 }; }
  M.front = varricFront;
  // where Lys's sigil hangs: above her staff (Act I), or above her head (the back view in Act II)
  const lysTip = a => a.unit ? a.weaponTip() : a.rig === E.rigs.lys ? { x: a.x + 40, y: a.y - 205 } : { x: a.x + 18, y: a.top() - 26 };
  // a hero falls (and gets back up): a unit has its own fallen frames; a puppet tips over and dims
  M.fall = function (a) {
    if (a.unit) { a.down = 0.5; a.rot = 0; wait(260).then(() => { if (a.down) a.down = 1; }); return tw(a, { oy: 0 }, 300); }
    return tw(a, { rot: -0.25, oy: 8, alpha: 0.55 }, 500);
  };
  M.rise = function (a) { a.down = 0; a.alpha = 1; a.rot = 0; a.oy = 0; };

  async function goHome(a, ms, hop) {
    const h = a.home();
    a.trail = true;
    if (hop) tw(a, { air: 40 }, ms / 2, 'out').then(() => tw(a, { air: 0 }, ms / 2, 'in'));
    a.stx = 0.12; tw(a, { stx: 0 }, ms, 'in');
    await tw(a, { x: h.x, y: h.y, ox: 0, oy: 0, rot: 0, wRot: 0 }, ms, 'inout');
    a.sq = 0.08; tw(a, { sq: 0 }, 180, 'out');
    a.trail = false;
  }

  // impact on Varric: damage number, reaction, sparks, hit-stop
  M.hitVarric = function (plan, i, opt) {
    opt = opt || {};
    // a sweep (Earthbreaker in a group) lands on every enemy at its one moment of impact
    if (plan.sweep && i === 0) { let r0; for (let k = plan.hits.length - 1; k >= 0; k--) r0 = M.hitVarric(Object.assign({}, plan, { sweep: false }), k, opt); return r0; }
    const st = G.st, h = plan.hits[i], v = (h && h.target && A(h.target)) || BOSS();
    const res = B.applyPlayerHit(st, plan, i);
    if (res.wasted) return res;          // the target already fell: the blow cuts air
    const vid = (h && h.target) || st.boss;
    if (res.ko) G.voice(vid, 'ko'); else G.voice(vid, 'hurt', { chance: 0.3 });
    const p = hitPoint(v);
    const crit = res.dmg > 260;
    S.pop(res.dmg, p.x + (Math.random() - 0.5) * 60, p.y - 40, { size: crit ? 58 : opt.heavy ? 52 : 42, color: crit ? '#ffd27a' : '#fff4f8', shake: crit ? 12 : 0 });
    v.flash = 0.9; v.hurt = 1;
    if (opt.fx !== false) S.play(opt.spark || 'spark_white', p.x + (opt.dx || 0), p.y + (opt.dy || 0), { scale: opt.sparkScale || 1.2, light: { c: opt.light || 'white', r: 260, i: 0.8 } });
    snd(opt.sfx || 'impact', { vary: 0.12, vol: 0.9 });
    E.stop(opt.stop || (crit ? 110 : 60));
    S.shake(opt.shake || (crit ? 0.6 : 0.3));
    if (S.burst) S.burst(p.x, p.y, opt.dir || 1, crit || res.ko ? 26 : opt.heavy ? 18 : 9, opt.light);
    M.juice(v, { crit, heavy: opt.heavy, dir: opt.dir, ko: res.ko, last: st.over === 'win', color: opt.light });
    if (res.broke) M.breakFx(v);
    if (res.phaseShift) G.pendingPhase = true;
    if (res.ko && st.group) M.foeFalls(v.id);
    if (res.returned) M.foeReturns(v.id);
    // the Collector's lantern ward turns most blows (not Varric's, not a combo that pierces)
    const fo = st.actors[v.id];
    if (fo && fo.ward && !(plan.act && plan.act.pierces) && plan.actor !== 'varric' && (!M._wardT || E.t - M._wardT > 700)) {
      M._wardT = E.t;
      S.play('barrier_cyan', v.x, v.y - 30, { scale: 2.4 * v.sc, ay: 1, life: 420, alpha: 0.55 });
      S.pop('WARDED', p.x, v.top() - 20, { size: 26, color: '#ff9fbf' });
    } else if (fo && fo.ward && plan.act && plan.act.pierces) {
      if (!M._pierceT || E.t - M._pierceT > 700) { M._pierceT = E.t; S.pop('PIERCE', p.x, v.top() - 20, { size: 26, color: '#ffd27a' }); }
    }
    G.refresh();
    return res;
  };

  // the weight of a blow: the foe is knocked back; a heavy blow slows time for a breath, the camera
  // leans in and a ring runs over the floor; the blow that wins the fight is held in slow motion
  const RINGC = { gold: '255,214,130', crimson: '255,90,140', cyan: '120,230,255', violet: '190,150,255', white: '255,240,225' };
  let slowTok = 0;
  M.slow = function (k, ms) {
    const tok = ++slowTok; E.slowmo = k;
    setTimeout(() => { if (tok === slowTok) E.tween ? E.tween(E, { slowmo: 1 }, 260) : (E.slowmo = 1); }, ms);
  };
  M.juice = function (v, o) {
    if (!v) return;
    const push = (o.dir || 1) * (o.ko ? 60 : o.crit ? 46 : o.heavy ? 38 : 18) * (v.rig && v.rig.size && v.rig.size[1] > 330 ? 0.4 : 1);
    if (!v._kb) { v._kb = true; if (o.heavy || o.crit) { S.play('dust_ring', v.x, v.y + 4, { scale: 0.8 * v.sc, layer: 'back', alpha: 0.7 }); if (!o.ko) tw(v, { rot: 0.09 * (o.dir || 1) }, 70, 'out').then(() => tw(v, { rot: 0 }, 300, 'inout')); }
      tw(v, { ox: push }, 80, 'out').then(() => wait(o.heavy || o.crit ? 90 : 0)).then(() => tw(v, { ox: 0 }, 320, 'inout')).then(() => { v._kb = false; }); }
    const col = RINGC[o.color] || RINGC.white;
    if (o.crit || o.ko) { S.ring(v.x, v.y, col, o.ko ? 1.3 : 0.9); S.punch(o.ko ? 0.06 : 0.035); }
    if (o.last) { M.slow(0.28, 620); S.punch(0.12); S.ring(v.x, v.y, col, 1.8); setTimeout(() => S.ring(v.x, v.y, col, 1.2), 160); }
    else if (o.ko) M.slow(0.45, 260);
    else if (o.crit) M.slow(0.5, 180);
  };

  // a Hollow Knight gets up again, once
  M.foeReturns = function (id) {
    const a = A(id); if (!a) return;
    const c = a.center();
    snd('thud'); snd('drone_hit', { vol: 0.5, rate: 1.2 });
    S.play('smoke', a.x, a.y - 20, { scale: 1.8 });
    tw(a, { rot: 0.3, oy: 10, alpha: 0.6 }, 380, 'out').then(() => wait(380)).then(() => {
      S.play('motes_cyan', c.x, c.y, { scale: 1.6, light: { c: 'cyan', r: 220, i: 0.7 } });
      a.glowColor = '#8fffe8'; a.glow = 0.6; tw(a, { glow: 0 }, 900);
      return tw(a, { rot: 0, oy: 0, alpha: 1 }, 500, 'out');
    });
    S.pop('IT RISES AGAIN', c.x, a.top() - 30, { size: 30, color: '#8fffe8', font: 'Cinzel', weight: 900, life: 1500 });
  };

  // one of the Archive's own falls: it comes apart into pages (or ink) and is gone
  M.foeFalls = function (id) {
    const a = A(id); if (!a || a._falling) return;
    a._falling = true;
    const c = a.center(), kind = G.st.actors[id].kind;
    if (a.unit && M.unitFalls) return M.unitFalls(a, kind);
    const FALL4 = { lantern_bearer: ['spark_crimson', 'smoke'], moon_moth: ['motes_cyan', 'motes_gold'], hollow_knight: ['smoke', 'motes_cyan'], collector_mask: ['cracks_gold', 'spark_crimson'] }[kind];
    if (FALL4) {
      snd(kind === 'collector_mask' ? 'shatter' : 'thud'); snd('wind', { vol: 0.4, rate: 1.3 });
      S.play(FALL4[0], c.x, c.y, { scale: 1.8 }); S.play(FALL4[1], c.x, c.y - 40, { scale: 1.4 });
      a.glowColor = kind === 'moon_moth' ? '#e6d2ff' : '#ff9fbf'; a.glow = 0.5;
      tw(a, { glow: 0, oy: kind === 'moon_moth' ? 30 : 14, sq: 0.15, alpha: 0 }, 900, 'in').then(() => { a.hidden = true; });
      return;
    }
    snd('thud'); snd('wind', { vol: 0.4, rate: 1.3 });
    S.play(kind === 'ink_hound' ? 'splash_ink' : 'pages_burst', c.x, kind === 'ink_hound' ? a.y : c.y, { scale: 1.8, ay: kind === 'ink_hound' ? 0.85 : 0.5 });
    if (kind !== 'ink_hound') S.play('pages_burst', c.x, c.y - 60, { scale: 1.3 });
    a.glowColor = '#e8dcc0'; a.glow = 0.5;
    tw(a, { glow: 0, oy: 14, sq: 0.15, alpha: 0 }, 900, 'in').then(() => { a.hidden = true; });
  };

  // a lasting wound shows its own element (tools/pack_vfx.py): a burn in fire, a bleed in blood,
  // frostbite as ice out of the floor; ink (and anything else) as the Archive's ink
  M.woundFx = function (name, a, sc) {
    const c = a.center(), n = String(name || '').toUpperCase();
    if (n === 'BURNING') S.play('fire_burst', c.x, c.y, { scale: 1.1 * sc, light: { c: 'gold', r: 220, i: 0.7 } });
    else if (n === 'BLEEDING') S.play('blood_burst', c.x, c.y, { scale: 1.2 * sc });
    else if (n === 'FROSTBITTEN') S.play('ice_spikes', c.x, a.y, { scale: 0.8 * sc, layer: 'back', light: { c: 'cyan', r: 200, i: 0.6, floor: a.y } });
    else S.play('splash_ink', c.x, a.y, { scale: 0.9 * sc, ay: 0.85 });
  };

  // ink eats at a hero at the start of its turn
  M.inkTick = async function (id, info) {
    const a = A(id); if (!a) return;
    const c = a.center();
    M.woundFx(info.inkName, a, 1);
    a.flash = 0.7; a.flashColor = '#3c3358'; a.hurt = 0.6;
    S.pop(info.ink, c.x, c.y - 40, { color: '#b49cff', size: 34 });
    S.pop('INKED', c.x, a.top() - 30, { size: 22, color: '#b49cff' });
    if (HUD.cards[id]) HUD.cards[id].flash = 1;
    snd('impact', { vol: 0.5, rate: 0.7 });
    if (info.ko) { snd('thud'); M.fall(a); G.voice(id, 'ko'); }
    await wait(600);
    a.flashColor = '#ffffff';
  };

  M.breakFx = function (who) {
    const v = who || BOSS(); const p = hitPoint(v);
    S.play('impact_ring_gold', p.x, p.y, { scale: 3 });
    S.play('spark_gold', p.x, p.y, { scale: 2.4, light: { c: 'gold', r: 420, i: 1 } });
    S.pop('BREAK', p.x, p.y - 120, { size: 64, color: '#ffd27a', font: 'Cinzel', weight: 900, life: 1500, shake: 16, stroke: '#3a0f22' });
    snd('shatter'); snd('impact_big', { vol: 0.8 });
    S.impactFrame(70); S.shake(0.8); E.stop(140);
    if (G.sigilStance) { S.kill(G.sigilStance); G.sigilStance = null; }
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    const foe = G.st.actors[v.id] || B.bossOf(G.st);
    G.setContext({ icon: 'skybreaker', title: 'Break', sub: (G.st.boss ? B.BOSSES[G.st.boss].name.split(' ').slice(-2).join(' ') : foe.name) + ' is open',
      lines: [G.st.boss === 'varric' ? 'He loses his next turn.' : 'It loses its next turn.', 'Every blow lands harder.'], lineColor: '#ffd27a' }, 2600);
  };

  // simple anticipation -> dash -> strike rhythm used by melee moves
  async function dashTo(a, x, y, ms, opt) {
    opt = opt || {};
    snd('dash', { vary: 0.1, vol: 0.7 });
    a.trail = true;
    if (opt.lines !== false) { S.scr.speedAng = Math.atan2(y - a.y, x - a.x); scr({ speed: 0.55 }, 80); }
    // anticipation squash, stretch through the dash, squash on the plant, settle
    // (a puff of dust where the feet push off and where they plant: tools/pack_vfx.py's dust_ring)
    const dust = (px, py, sc) => { if (!a.air) S.play('dust_ring', px, py + 4, { scale: sc * (a.sc || 1), layer: 'back', alpha: 0.75 }); };
    await tw(a, { sq: 0.1 }, 60, 'out');
    dust(a.x, a.y, 0.7);
    tw(a, { sq: 0, stx: 0.24 }, ms * 0.35, 'out');
    await tw(a, { x, y, ox: 0 }, ms, opt.ease || 'in');
    a.stx = 0; a.sq = 0.13;
    dust(x, y, 0.9);
    tw(a, { sq: -0.03 }, 90, 'out').then(() => tw(a, { sq: 0 }, 140, 'inout'));
    scr({ speed: 0 }, 160);
    a.trail = false;
  }

  // ===================================================================================
  // Party actions
  // ===================================================================================
  M.player = async function (plan) {
    const fn = PLAYER[plan.key] || M.genericPlayer || PLAYER.lunge;
    if (plan.act.target === 'enemy') G.tgt = plan.target;
    if (plan.countered) return counteredBy(plan);
    // a unit raises its weapon to cast while a spell or a support action plays
    const a = A(plan.actor), casts = a && a.unit && (plan.act.kind === 'mag' || plan.act.kind === 'support') && !plan.act.guard;
    if (casts) a.casting = E.t;
    // the hero calls out as they act: the big techniques always, the rest now and then
    const act = plan.act || {};
    const cue = act.ult ? 'ult' : act.heal || act.healParty || act.reviveAll ? 'heal' : act.kind === 'support' ? 'guard' : act.menu === 'attack' ? 'attack' : 'skill';
    if (!G.voice(plan.actor, cue, { chance: act.ult ? 1 : cue === 'attack' ? 0.5 : 0.8 }) && cue === 'heal') G.voice(plan.actor, 'skill', { chance: 0.6 });
    try { await fn(plan); } finally { if (a) a.casting = 0; }
  };

  async function counteredBy(plan) {
    // Silent Reversal: he catches the strike and answers it
    const a = A(plan.actor), v = BOSS();
    const f = varricFront(160);
    await tw(a, { ox: -16, rot: -0.05 }, 160, 'out');
    await dashTo(a, f.x, f.y, 170);
    snd('clang'); S.play('parry_star', a.weaponTip().x + 40, a.weaponTip().y, { scale: 1.6, light: { c: 'gold', r: 300, i: 1 } });
    tw(v, { wRot: -0.6 }, 90, 'out');
    E.stop(160); S.impactFrame(90, 1);
    S.pop('REVERSAL', v.center().x, v.top() - 10, { size: 40, color: '#ffd27a', font: 'Cinzel', weight: 900 });
    await wait(180);
    await tw(v, { wRot: 0.5, ox: -40 }, 110, 'in');
    S.play('slash_gold', a.center().x, a.center().y, { flip: -1, scale: 1.2, light: { c: 'gold', r: 300, i: 1 } });
    snd('slash_heavy');
    const t = G.st.actors[plan.actor];
    S.pop(plan.counterDmg, a.center().x, a.center().y - 30, { color: '#ff6f9f' });
    a.flash = 1; a.hurt = 1; E.stop(100); S.shake(0.6);
    await tw(a, { x: a.x - 140, air: 30 }, 220, 'out');
    tw(v, { wRot: 0, ox: 0 }, 300);
    await goHome(a, 380);
    if (G.sigilStance) { S.kill(G.sigilStance); G.sigilStance = null; }
  }

  const PLAYER = {};

  PLAYER.lunge = async function (plan) {
    const a = A('ronan'), f = varricFront(140);
    const gold = G.st.skybreakerOwner === 'player';
    M.cam(900, 560, 1.1, 380);
    await tw(a, { ox: -18, rot: -0.06, wRot: -0.25 }, 170, 'out');
    await dashTo(a, f.x, f.y, 160);
    tw(a, { rot: 0.1, wRot: 0.35 }, 60, 'out');
    S.play(gold ? 'slash_gold' : 'slash_silver', f.x + 90, f.y - 110, { scale: 1.1, light: { c: gold ? 'gold' : 'crimson', r: 260, i: 0.7 } });
    snd('slash', { vary: 0.1 });
    M.hitVarric(plan, 0, { spark: gold ? 'spark_gold' : 'spark_white' });
    await wait(200);
    M.camHome(450);
    await goHome(a, 330, true);
  };

  PLAYER.severing_arc = async function (plan) {
    const a = A('ronan'), f = varricFront(150);
    M.cam(920, 540, 1.14, 360);
    await tw(a, { ox: -20, rot: -0.08, wRot: -1.1 }, 200, 'out');
    await dashTo(a, f.x, f.y, 150);
    tw(a, { wRot: 0.7, rot: 0.08 }, 80, 'out');
    S.play('slash_silver', f.x + 110, f.y - 120, { scale: 1.5, light: { c: 'crimson', r: 300, i: 0.8 } });
    snd('slash');
    M.hitVarric(plan, 0);
    await wait(150);
    await tw(a, { air: 50, x: a.x + 30 }, 120, 'out');
    tw(a, { wRot: -1.4, rot: -0.15 }, 90, 'out');
    S.play('cross_crimson', f.x + 120, f.y - 130, { scale: 2.4, light: { c: 'crimson', r: 320, i: 0.9 } });
    snd('slash_heavy');
    M.hitVarric(plan, 1, { spark: 'spark_crimson', light: 'crimson' });
    await tw(a, { air: 0 }, 120, 'in');
    await wait(160);
    M.camHome(450);
    await goHome(a, 340, true);
  };

  PLAYER.thread_cut = async function (plan) {
    const a = A('ronan'), v = BOSS();
    M.cam(a.x + 40, a.y - 120, 1.35, 420);
    scr({ dark: 0.45 }, 300);
    await tw(a, { ox: -10, wRot: -0.6 }, 300, 'inout');
    snd('ting', { vol: 0.8 });
    await wait(260);
    // one cut, faster than the eye: he is simply past Varric
    S.scr.speedAng = -0.25; S.scr.speed = 1; snd('slash_heavy');
    S.flash('#ffffff', 0.5, 120);
    a.alpha = 0; const vx = v.x + 170;
    a.x = vx; a.y = v.y + 30;
    M.cam(v.x, v.y - 150, 1.2, 160);
    await wait(60); a.alpha = 1; S.scr.speed = 0;
    tw(a, { wRot: 0.8 }, 80, 'out');
    await wait(420);   // the beat before the threads give
    const p = hitPoint(v);
    S.play('cross_slash', p.x, p.y, { scale: 3, light: { c: 'cyan', r: 400, i: 1 } });
    S.play('spark_cyan', p.x, p.y, { scale: 2 });
    M.hitVarric(plan, 0, { spark: 'spark_cyan', light: 'cyan', sfx: 'shatter' });
    scr({ dark: 0 }, 300);
    await wait(250);
    a.sx = -1; await wait(120); a.sx = 1;
    M.camHome(500);
    await goHome(a, 420, true);
  };

  PLAYER.hundred_seams = async function (plan) {
    const a = A('ronan'), v = BOSS();
    await root.Cine.cutIn('ronan', 'SEVERANCE', 'HUNDRED SEAMS', '#c32f63');
    scr({ letterbox: 1, dark: 0.55 }, 260);
    M.cam(v.x - 60, v.y - 140, 1.25, 300);
    const p0 = hitPoint(v);
    const spots = [[-170, 30], [160, -10], [-120, -150], [190, -170], [-200, -60], [120, 40]];
    for (let i = 0; i < 6; i++) {
      const [dx, dy] = spots[i];
      a.trail = true; snd('dash', { vary: 0.2, vol: 0.6 });
      await tw(a, { x: p0.x + dx, y: v.y + 20 + (dy > 0 ? dy : 0), air: dy < 0 ? -dy : 0 }, 70, 'in');
      a.sx = dx > 0 ? -1 : 1; a.wRot = i % 2 ? 0.9 : -0.9;
      S.play(i % 2 ? 'cross_slash' : 'cross_crimson', p0.x + dx * 0.25, p0.y + dy * 0.2, { scale: 2.2, rot: i * 0.6, light: { c: 'crimson', r: 300, i: 0.8 } });
      snd(i % 2 ? 'slash' : 'slash_heavy', { vary: 0.15 });
      if (i % 2 === 1) S.impactFrame(50, i % 4 === 1 ? 0 : 1);
      M.hitVarric(plan, i, { spark: 'spark_white', stop: 40, shake: 0.35 });
      if (G.pendingPhase || G.st.over) break;
      await wait(40);
    }
    a.trail = false;
    // he reappears at home, sheathing; a breath of silence; then every seam opens
    a.sx = 1; a.air = 0; const h = a.home(); a.x = h.x; a.y = h.y; a.wRot = -0.4;
    M.cam(E.W / 2, E.H / 2 - 20, 1.04, 300);
    await wait(520);
    if (!G.pendingPhase && !G.st.over && plan.hits[6]) {
      tw(a, { wRot: 0 }, 140);
      snd('ting', { vol: 1 });
      await wait(160);
      S.flash('#ffffff', 0.9, 260); S.impactFrame(110, 0);
      root.Cine.bigWord('SEVERANCE', '#c32f63', 900);
      for (let k = 0; k < 5; k++) S.play('cross_slash', p0.x + (Math.random() - 0.5) * 160, p0.y + (Math.random() - 0.5) * 160, { scale: 2.5 + Math.random(), rot: Math.random() * 3 });
      S.play('spark_white', p0.x, p0.y, { scale: 3, light: { c: 'white', r: 500, i: 1 } });
      M.hitVarric(plan, 6, { sfx: 'impact_big', stop: 180, shake: 1 });
    }
    scr({ letterbox: 0, dark: 0 }, 400);
    M.camHome(500);
    await wait(400);
  };

  PLAYER.sigil_bolt = async function (plan) {
    const a = A('lys'), v = BOSS();
    const tip = lysTip(a);
    const sig = S.play('sigil_cyan', tip.x, tip.y, { scale: 0.9, loop: true, light: { c: 'cyan', r: 260, i: 0.9 }, fadeIn: 150 });
    snd('magic', { vary: 0.1 });
    a.glowColor = '#59d4ff'; tw(a, { glow: 0.25 }, 200);
    await wait(420);
    const bolt = S.play('spark_cyan', tip.x, tip.y, { scale: 0.7, loop: true, light: { c: 'cyan', r: 220, i: 1 } });
    bolt.loop = true; bolt.fps = 30;
    const trail = S.play('motes_cyan', tip.x, tip.y, { follow: () => ({ x: bolt.x, y: bolt.y }), loop: true });
    const p = hitPoint(v);
    await tw(bolt, { x: p.x, y: p.y }, 330, 'in');
    S.kill(bolt); S.kill(trail); S.kill(sig);
    S.play('impact_ring', p.x, p.y, { scale: 2.2 });
    M.hitVarric(plan, 0, { spark: 'spark_cyan', light: 'cyan', sfx: 'impact' });
    if (G.blades && G.blades.length) M.shatterBlade();
    tw(a, { glow: 0 }, 300);
    await wait(380);
  };

  PLAYER.ward = async function (plan) {
    const a = A('lys');
    M.cam(500, 560, 1.1, 400);
    S.play('sigil_cyan', lysTip(a).x, lysTip(a).y, { scale: 1.4, life: 1200, loop: true, light: { c: 'cyan', r: 400, i: 1 } });
    snd('ward');
    await wait(450);
    for (const id of G.st.party) {
      const t = A(id); if (!t || G.st.actors[id].ko) continue;
      S.play('barrier_cyan', t.x, t.y - 40, { scale: 1.4 * t.sc, life: 1400, ay: 1, alpha: 0.9, light: { c: 'cyan', r: 220, i: 0.6 } });
      S.play('motes_cyan', t.x, t.y - 80, { scale: 1.5 });
      await wait(120);
    }
    await wait(700); M.camHome(400); await wait(300);
  };

  PLAYER.hex_stillness = async function (plan) {
    const a = A('lys'), v = BOSS();
    S.play('sigil_cyan', lysTip(a).x, lysTip(a).y, { scale: 1, life: 900, loop: true });
    snd('magic');
    await wait(380);
    const ground = S.play('sigil_cyan', v.x, v.y, { scale: 3.2, loop: true, layer: 'back', life: 1500, light: { c: 'cyan', r: 380, i: 0.9, floor: v.y } });
    ground.rot = 0;
    await wait(300);
    S.play('lightning_cyan', v.x - 10, v.y - 280, { scale: 1.6, light: { c: 'cyan', r: 400, i: 1 } });
    snd('crack'); S.flash('#bff4ff', 0.35);
    M.hitVarric(plan, 0, { spark: 'spark_cyan', light: 'cyan' });
    v.glowColor = '#59d4ff'; v.glow = 0.35; tw(v, { glow: 0 }, 1200);
    S.pop('DELAYED', v.center().x, v.top() + 20, { size: 30, color: '#8fe6ff' });
    await wait(700);
  };

  PLAYER.mend = async function (plan) {
    const a = A('lys'), t = A(plan.target);
    S.play('sigil_cyan', lysTip(a).x, lysTip(a).y, { scale: 0.9, life: 800, loop: true });
    snd('heal');
    await wait(300);
    S.play('motes_cyan', t.x, t.y - 60, { scale: 2 });
    S.play('impact_ring', t.x, t.y - 90, { scale: 1.6 });
    t.glowColor = '#8fffd8'; t.glow = 0.5; tw(t, { glow: 0 }, 900);
    await wait(250);
    S.pop('+' + B.ACTIONS.mend.heal, t.center().x, t.center().y - 40, { color: '#8fffc8' });
    await wait(500);
  };

  PLAYER.echo_burial = async function (plan) {
    const lys = A('lys'), v = BOSS();
    await root.Cine.cutIn('lys', 'ECHO BURIAL', 'WHAT WAS BURIED RETURNS', '#359ae2');
    scr({ mono: 1, letterbox: 1 }, 300);
    M.cam(700, 480, 1.0, 300);
    // a cyan echo of Varric rises beside Lys and performs his own strike back at him
    // the echo is the foe's own figure (the forge's sheet it stands in now), in cyan light
    const gu = G.st.boss === 'guardian';
    const echo = new S.Actor('echo', { unit: v.unitName || G.varricUnit(), home: [v.x, v.y], mir: 1, trailColor: '#59d4ff' });
    const esc = gu ? 0.6 : 0.85;
    echo.x = lys.x + (gu ? 300 : 260); echo.y = lys.y + 10; echo.sx = -1; echo.sil = '#7fe8ff'; echo.alpha = 0; echo.baseSc = esc; echo.depth = false; echo.sc = esc;
    S.actors.echo = echo;
    snd('riser');
    await tw(echo, { alpha: 0.8 }, 400);
    await wait(250);
    echo.trail = true;
    await tw(echo, { wRot: -1.0 }, 260, 'out');
    snd('slash_heavy');
    const p = hitPoint(v);
    tw(echo, { x: v.x - 260, wRot: 0.6 }, 160, 'in');
    S.play('wave_gold', echo.x + 80, echo.y - 160, { scale: 1.6, loop: true, life: 600, light: { c: 'cyan', r: 400, i: 1 }, vx: 0 });
    await wait(160);
    S.flash('#bff4ff', 0.6); S.impactFrame(90, 1);
    S.play('spark_cyan', p.x, p.y, { scale: 3, light: { c: 'cyan', r: 500, i: 1 } });
    S.play('shockwave_violet', v.x, v.y, { scale: 1.6, layer: 'back' });
    M.hitVarric(plan, 0, { spark: 'spark_cyan', light: 'cyan', sfx: 'impact_big', stop: 160, shake: 0.9 });
    await tw(echo, { alpha: 0 }, 300);
    delete S.actors.echo;
    scr({ mono: 0, letterbox: 0 }, 400);
    M.camHome(400);
    await wait(300);
  };

  PLAYER.shield_bash = async function (plan) {
    const a = A('baird'), v = BOSS(), f = varricFront(150);
    M.cam(820, 520, 1.08, 400);
    await tw(a, { ox: -14, rot: -0.04 }, 220, 'out');
    snd('dash', { rate: 0.8 });
    a.trail = true;
    await tw(a, { x: f.x - 20, y: f.y, rot: 0.08 }, 260, 'in');
    a.trail = false;
    snd('clang'); snd('thud');
    const p = hitPoint(v);
    S.play('impact_ring', p.x - 60, p.y + 20, { scale: 2.2 });
    S.play('shockwave_violet', v.x - 40, v.y, { scale: 0.8, layer: 'back' });
    tw(v, { ox: 34 }, 90, 'out').then(() => tw(v, { ox: 0 }, 380, 'inout'));
    M.hitVarric(plan, 0, { spark: 'spark_white', stop: 90, shake: 0.5 });
    await wait(220); M.camHome(450);
    await goHome(a, 420);
  };

  PLAYER.intercept = async function () {
    const a = A('baird');
    snd('thud');
    await tw(a, { x: a.x + 70, rot: 0.04 }, 260, 'out');
    a.glowColor = '#ffd27a'; a.glow = 0.5; tw(a, { glow: 0.12 }, 500);
    S.play('impact_ring_gold', a.x, a.y - 100, { scale: 2 });
    S.pop('INTERCEPT', a.center().x, a.top(), { size: 32, color: '#ffd27a' });
    await wait(500);
    await tw(a, { x: a.home().x, rot: 0 }, 300);
  };

  PLAYER.earthbreaker = async function (plan) {
    const a = A('baird'), v = BOSS();
    M.cam(700, 520, 1.05, 400);
    snd('whoosh', { rate: 0.8 });
    await tw(a, { air: 140, oy: -10 }, 280, 'out');
    await tw(a, { air: 0, oy: 0 }, 130, 'in');
    snd('boom'); S.shake(0.7); E.stop(70);
    S.play('shockwave_violet', a.x + 40, a.y, { scale: 1.4, layer: 'back', light: { c: 'violet', r: 300, i: 0.8 } });
    S.play('smoke', a.x + 60, a.y - 20, { scale: 1.6 });
    // the fault runs along the stone to him
    const n = 6;
    for (let i = 1; i <= n; i++) {
      const x = a.x + (v.x - a.x) * i / n, y = a.y + (v.y - a.y) * i / n;
      S.play('smoke', x, y - 10, { scale: 1.2 });
      S.play('spark_gold', x, y - 10, { scale: 0.7 });
      snd('crack', { vol: 0.4, vary: 0.2 });
      await wait(55);
    }
    S.play('cracks_gold', v.x, v.y + 6, { scale: 1.3, layer: 'back', light: { c: 'gold', r: 320, i: 0.8, floor: v.y } });
    S.play('explosion_gold', v.x - 20, v.y - 60, { scale: 1.1, light: { c: 'gold', r: 420, i: 1 } });
    M.hitVarric(plan, 0, { spark: 'spark_gold', light: 'gold', sfx: 'impact_big', shake: 0.8 });
    if (G.sigilStance) { S.kill(G.sigilStance); G.sigilStance = null; S.pop('STANCE BROKEN', v.center().x, v.top() + 10, { size: 30, color: '#ffd27a' }); }
    await wait(500); M.camHome(450); await wait(300);
  };

  PLAYER.debt_of_flesh = async function (plan) {
    const a = A('baird'), v = BOSS();
    await root.Cine.cutIn('baird', 'DEBT OF FLESH', 'A QUARTER OF HIS LIFE, PAID', '#96154b');
    scr({ letterbox: 1, dark: 0.5 }, 300);
    M.cam(a.x + 40, a.y - 120, 1.3, 400);
    const aura = S.play('flame_aura', a.x, a.y + 10, { scale: 1.4, ay: 1, loop: true, layer: 'back', alpha: 0.85, light: { c: 'crimson', r: 380, i: 1 }, follow: () => ({ x: a.x + a.ox, y: a.y + 10 - a.air }) });
    S.play('blood_spray', a.x + 20, a.y - 120, { scale: 1.6 });
    snd('drone_hit'); snd('riser');
    const t = G.st.actors.baird;
    S.pop('-' + Math.round(t.hp * 0.25), a.center().x, a.top(), { color: '#ff4f7f', size: 36 });
    a.glowColor = '#ff2f6f'; tw(a, { glow: 0.45, baseSc: 1.12 }, 600);
    await wait(700);
    const f = varricFront(160);
    M.cam(950, 500, 1.15, 300);
    a.trailColor = '#ff2f6f'; a.trail = true;
    snd('dash', { rate: 0.7 });
    await tw(a, { x: f.x - 10, y: f.y, rot: 0.1 }, 220, 'in');
    a.trail = false;
    S.flash('#ffffff', 0.8, 220); S.impactFrame(120, 0);
    const p = hitPoint(v);
    S.play('spark_crimson', p.x, p.y, { scale: 3.2, light: { c: 'crimson', r: 520, i: 1 } });
    S.play('shockwave_violet', v.x, v.y, { scale: 2.2, layer: 'back' });
    S.play('cracks_gold', v.x, v.y + 6, { scale: 1.8, layer: 'back' });
    tw(v, { ox: 60 }, 110, 'out').then(() => tw(v, { ox: 0 }, 500));
    root.Cine.bigWord('DEBT', '#96154b', 800);
    M.hitVarric(plan, 0, { spark: 'spark_crimson', light: 'crimson', sfx: 'impact_big', stop: 200, shake: 1.1 });
    await wait(500);
    S.kill(aura); tw(a, { glow: 0.15, baseSc: 1 }, 500);
    scr({ letterbox: 0, dark: 0 }, 400); M.camHome(450);
    await goHome(a, 450);
  };

  PLAYER.rising_verdict = async function (plan) {
    const b = A('baird'), r = A('ronan'), v = BOSS();
    await root.Cine.cutIn('baird', 'RISING VERDICT', B.PARTY.baird.name.toUpperCase() + '  ×  ' + B.PARTY.ronan.name.toUpperCase(), '#c32f63', 'ronan');
    const f = varricFront(150);
    M.cam(950, 470, 1.08, 400);
    snd('dash', { rate: 0.8 }); b.trail = true;
    await tw(b, { x: f.x - 20, y: f.y }, 240, 'in'); b.trail = false;
    // the launch
    snd('clang'); snd('boom');
    tw(b, { rot: -0.12, oy: -10 }, 90, 'out');
    S.play('shockwave_violet', v.x, v.y, { scale: 1.3, layer: 'back' });
    M.hitVarric(plan, 0, { spark: 'spark_white' });
    v.depth = false;
    tw(v, { air: 260 }, 380, 'out');
    M.cam(v.x - 80, v.y - 300, 1.15, 380);
    await wait(120);
    // Ronan meets him in the air
    r.trail = true; snd('whoosh');
    await tw(r, { x: v.x - 170, y: v.y + 10, air: 290 }, 260, 'out');
    for (let k = 0; k < 2; k++) {
      tw(r, { wRot: k ? -1.2 : 1.0 }, 70);
      S.play(k ? 'cross_crimson' : 'slash_silver', v.x, v.y - 260 - 120, { scale: 2, light: { c: 'crimson', r: 320, i: 1 } });
      snd('slash_heavy'); S.impactFrame(50, k);
      if (k === 1) M.hitVarric(plan, 1, { spark: 'spark_crimson', light: 'crimson' });
      await wait(150);
    }
    // the drive down
    tw(r, { air: 120, x: r.x - 60 }, 250, 'out');
    await tw(v, { air: 0 }, 160, 'in');
    v.depth = true;
    S.flash('#fff', 0.6); S.shake(1); snd('impact_big');
    S.play('cracks_gold', v.x, v.y + 6, { scale: 1.6, layer: 'back', light: { c: 'gold', r: 400, i: 1, floor: v.y } });
    S.play('smoke', v.x, v.y - 20, { scale: 2.2 });
    M.hitVarric(plan, 2, { spark: 'spark_gold', light: 'gold', stop: 160 });
    r.trail = false;
    await wait(300); M.camHome(500);
    goHome(r, 450, true); await goHome(b, 450);
  };

  PLAYER.prism_lock = async function (plan) {
    const l = A('lys'), b = A('baird'), v = BOSS();
    await root.Cine.cutIn('lys', 'PRISM LOCK', B.PARTY.lys.name.toUpperCase() + '  ×  ' + B.PARTY.baird.name.toUpperCase(), '#359ae2', 'baird');
    M.cam(v.x - 120, v.y - 140, 1.15, 400);
    const cage = [];
    for (let k = 0; k < 4; k++) {
      const ang = k / 4 * Math.PI * 2;
      cage.push(S.play('sigil_cyan', v.x + Math.cos(ang) * 120, v.y - 160 + Math.sin(ang) * 90, { scale: 0.9, loop: true, light: { c: 'cyan', r: 200, i: 0.6 } }));
      snd('magic', { rate: 1 + k * 0.1, vol: 0.5 }); await wait(120);
    }
    const dome = S.play('barrier_cyan', v.x, v.y + 10, { scale: 2.6, ay: 1, loop: true, light: { c: 'cyan', r: 380, i: 0.9 } });
    v.glowColor = '#59d4ff'; v.glow = 0.4;
    M.hitVarric(plan, 0, { spark: 'spark_cyan', light: 'cyan' });
    await wait(300);
    const f = varricFront(170);
    snd('dash', { rate: 0.8 }); b.trail = true;
    await tw(b, { x: f.x - 10, y: f.y }, 240, 'in'); b.trail = false;
    cage.forEach(S.kill); S.kill(dome); v.glow = 0;
    S.flash('#bff4ff', 0.8, 200); S.impactFrame(90, 1); snd('shatter'); snd('impact_big');
    for (let k = 0; k < 4; k++) S.play('spark_cyan', v.x + (Math.random() - 0.5) * 180, v.y - 160 + (Math.random() - 0.5) * 160, { scale: 1.8 });
    M.hitVarric(plan, 1, { spark: 'spark_cyan', light: 'cyan', stop: 150, shake: 0.9 });
    await wait(400); M.camHome(450); await goHome(b, 420);
  };

  PLAYER.defend = async function (plan) {
    const a = A(plan.actor);
    snd('ward', { rate: 1.2, vol: 0.6 });
    await tw(a, { oy: 4 }, 160);
    a.glowColor = '#8fe6ff'; a.glow = 0.4; tw(a, { glow: 0 }, 600);
    S.play('impact_ring', a.x, a.y - 90, { scale: 1.5 });
    S.pop('GUARD', a.center().x, a.top(), { size: 30, color: '#8fe6ff' });
    await wait(400); await tw(a, { oy: 0 }, 200);
  };

  M.item = async function (user, item, target) {
    const t = A(target), it = B.ITEMS[item];
    snd('heal');
    S.play(it.sp ? 'motes_cyan' : 'motes_gold', t.x, t.y - 60, { scale: 2 });
    if (it.revive) { S.play('pillar_gold', t.x, t.y + 6, { ay: 1, scale: 1, light: { c: 'gold', r: 300, i: 1 } }); }
    t.glowColor = it.sp ? '#8fe6ff' : '#ffd27a'; t.glow = 0.5; tw(t, { glow: 0 }, 900);
    await wait(300);
    S.pop(it.revive ? 'RETURNED' : '+' + (it.heal || it.sp) + (it.sp ? ' SP' : ''), t.center().x, t.center().y - 40, { color: it.sp ? '#8fe6ff' : '#8fffc8' });
    if (it.revive) M.rise(t);
    await wait(500);
  };

  // ===================================================================================
  // Reactive defence
  // ===================================================================================
  /* Opens a window that closes at the moment of impact (lead ms from now). The player's
   * press decides: parry inside the last parryWin ms, dodge inside the last dodgeWin ms.
   * Pressing before the window locks you out of that hit. */
  M.defend = async function (hit, lead, at) {
    const set = G.settings;
    const t = A(hit.target);
    const st = G.st.actors[hit.target];
    const guard = st.guard ? 50 : 0;
    const wide = set.assist === 'wide' ? 1.7 : 1;
    // a quicker hero has longer to dodge; a tight blow halves both windows
    const quick = Math.max(0.75, Math.min(1.3, (st.spd || 10) / 10));
    // (the tell on the weapon, js/combat.js, comes early enough that a tap in answer to it falls inside)
    const tight2 = hit.tight ? 0.65 : 1, parryWin = (260 + guard) * wide * tight2;
    const dodgeWin = (hit.narrow || hit.late ? 240 : 380) * wide * quick * tight2;
    const impact = E.t + lead;
    const w = { impact, parry: parryWin, dodge: dodgeWin, wait: 0, press: null, pressT: 0, hit };
    G.defWin = w;
    const S2 = B.STA;
    HUD.defense.noParry = !hit.parry || st.sta < S2.parry;
    HUD.defense.noDodge = !hit.dodge || st.sta < S2.dodge;
    HUD.defense.label = hit.sure ? 'SURE STRIKE — it cannot be avoided' : !hit.parry && !hit.dodge ? '' : st.sta < Math.min(S2.parry, S2.dodge) ? 'WINDED' : hit.tight ? 'Hard to read' : '';
    if (set.assist !== 'off' && set.assist !== 'auto' && (hit.parry || hit.dodge)) HUD.cue(t.x, t.y - 4, impact, Math.min(lead, 700), !hit.dodge ? '#ff8a8a' : hit.parry ? '#ffffff' : '#ffd27a');
    await E.wait(lead);
    // a tap a hair after the blow still counts: a touch screen is never quite on time
    if (set.assist !== 'auto') for (let k = 0; k < 4 && !w.press && (hit.parry || hit.dodge); k++) await E.wait(LATE / 4);
    G.defWin = null;
    if (set.assist === 'auto') {
      const r = Math.random();
      return hit.parry && (r < 0.45 || !hit.dodge) ? (r < 0.8 ? 'parry' : 'none') : (r < 0.8 ? 'dodge' : 'none');
    }
    return w.press === 'parry' || w.press === 'dodge' ? w.press : 'none';
  };
  // what a press was worth, said over the hero at once
  const LATE = 80;                       // a tap this long after the blow still counts
  function tell(w, text, col) {
    const t = A(w.hit.target); if (!t || E.realT - (w.told || 0) < 350) return; w.told = E.realT;
    S.pop(text, t.center().x, t.top() - 14, { size: 30, color: col || '#ffb0c4', weight: 700, life: 750, rise: 30 });
  }
  M.press = function (kind) {
    const w = G.defWin;
    HUD.defense.pressed = kind; HUD.defense.pressedAt = E.realT;
    if (!w || w.press) return;
    const h = w.hit, other = kind === 'parry' ? 'dodge' : 'parry', st = G.st.actors[h.target];
    // a button that cannot answer this blow says so, and costs nothing: the other can still be pressed
    if (!h.parry && !h.dodge) return tell(w, "CAN'T AVOID THIS ONE", '#ff8a8a');
    if (!h[kind]) return tell(w, other.toUpperCase() + ' THIS ONE', other === 'dodge' ? '#8fe6ff' : '#ffd27a');
    if (st.sta < B.STA[kind]) return tell(w, 'OUT OF BREATH', '#c9b8d8');
    if (E.t < w.wait) return;
    const early = w.impact - E.t;
    if (early <= w[kind]) { w.press = kind; w.pressT = E.t; return; }
    // too early: once is forgiven, a second early tap gives the blow away (no hammering the button)
    if (early > 900) return;             // the enemy has barely begun
    tell(w, 'TOO EARLY');
    if (w.early) w.press = 'early'; else { w.early = true; w.wait = E.t + 130; }
  };

  // the visible outcome of one enemy hit on one party member
  async function land(plan, hi, defence, opt) {
    opt = opt || {};
    const h = plan.hits[hi], t = A(h.target);
    const res = B.applyEnemyHit(G.st, plan, hi, defence);
    const c = t.center();
    if (res.result === 'parry') {
      snd('parry'); snd('clang', { vol: 0.7 });
      G.voice(h.target, 'guard', { chance: 0.3 });
      if (t.unit) t.play('block', { hold: 240 });
      const tp = (t.weapon || t.unit) ? t.weaponTip() : { x: c.x + 50, y: c.y - 20 };
      S.play('parry_star', tp.x + 20, tp.y, { scale: 1.8, light: { c: 'gold', r: 320, i: 1 } });
      S.play('spark_gold', tp.x + 20, tp.y, { scale: 1 });
      S.pop('PARRY', c.x, t.top() - 10, { size: 34, color: '#ffd27a', font: 'Cinzel', weight: 900 });
      tw(t, { ox: -16, wRot: -0.4 }, 70, 'out').then(() => tw(t, { ox: 0, wRot: 0 }, 220));
      E.stop(110); S.shake(0.4); S.punch(0.05); S.burst(tp.x + 20, tp.y, 1, 20, 'gold'); M.slow(0.4, 150);
      // the blow is thrown back: whoever struck it reels
      { const f = A(plan.actor || G.st.boss); if (f && Math.abs(f.x - t.x) < 360) { f.hurt = 0.7; tw(f, { ox: 54, rot: 0.1 }, 90, 'out').then(() => wait(120)).then(() => tw(f, { ox: 0, rot: 0 }, 220, 'inout')); } }
      if (res.broke) M.breakFx();
    } else if (res.result === 'dodge') {
      snd('whoosh', { vary: 0.2, vol: 0.7 });
      G.voice(h.target, 'dodge', { chance: 0.4 });
      t.trail = true;
      S.pop(res.moonstep ? 'MOONSTEP' : 'DODGE', c.x, t.top() - 10, { size: res.moonstep ? 34 : 30, color: res.moonstep ? '#e6d2ff' : '#8fe6ff', font: res.moonstep ? 'Playfair Display' : undefined, weight: res.moonstep ? 900 : undefined });
      if (res.moonstep) { S.play('motes_cyan', c.x, c.y, { scale: 1.6 }); if (!B.foeOf(G.st, plan.actor).ko) G.queueCounter = h.target; }
      S.play('dust_ring', t.x, t.y + 4, { scale: 0.9, layer: 'back', alpha: 0.8 }); M.slow(0.5, 130);
      await tw(t, { ox: -92, air: 40 }, 120, 'out');
      tw(t, { ox: 0, air: 0 }, 260, 'inout').then(() => { t.trail = false; });
    } else if (res.result === 'hit') {
      if (res.winded) S.pop('WINDED', c.x, t.top() - 50, { size: 26, color: '#c9b8d8' });
      else if (h.sure && hi === plan.hits.findIndex(x => x.target === h.target)) S.pop('SURE STRIKE', c.x, t.top() - 50, { size: 26, color: '#ff8a8a' });
      t.flash = 1; t.hurt = 1;
      if (res.ko) G.voice(h.target, 'ko'); else if (res.dmg) G.voice(h.target, 'hurt', { chance: 0.6 });
      HUD.cards[h.target] && (HUD.cards[h.target].flash = 1);
      S.play(opt.spark || 'spark_gold', c.x, c.y, { scale: 1.2, light: { c: 'gold', r: 260, i: 0.8 } });
      if (res.absorbed) S.play('barrier_cyan', t.x, t.y - 40, { scale: 1.3 * t.sc, ay: 1, life: 400, alpha: 0.9 });
      S.pop(res.dmg || (res.absorbed ? 'WARDED' : 0), c.x + (Math.random() - 0.5) * 40, c.y - 50, { color: res.dmg ? '#ff7fa6' : '#8fe6ff', size: 40 });
      snd(opt.sfx || 'impact', { vary: 0.15 });
      E.stop(80); S.shake(0.5); if (res.dmg) S.burst(c.x, c.y, -1, 14, 'crimson'); S.punch(0.03);
      tw(t, { ox: -46, rot: -0.08 }, 80, 'out').then(() => wait(90)).then(() => tw(t, { ox: 0, rot: 0 }, 300));
      if (res.ko) { snd('thud'); M.fall(t); S.ring(t.x, t.y, '255,120,150', 1); S.punch(0.04); M.slow(0.45, 320); }
      if (res.undertow) { S.play('wave_cyan', c.x, t.y - 10, { scale: 0.8, life: 500, layer: 'back' }); S.pop('SLOWED', c.x, t.top() - 40, { size: 24, color: '#8fe6ff' }); }
      if (res.sealed) { S.play('sigil_ink', c.x, c.y, { scale: 1.2, life: 700 }); S.play('pages_burst', c.x, c.y, { scale: 1.0 }); S.pop(res.sealName ? res.sealName.toUpperCase() : G.st.boss === 'unreturned' ? 'FORGOTTEN' : 'UNWRITTEN', c.x, t.top() - 40, { size: 26, color: '#8ff0ff' }); }
      if (res.inked) { M.woundFx(res.inkName, t, 1.2); S.pop((res.inkName || 'INKED').toUpperCase(), c.x, t.top() - 40, { size: 24, color: '#b49cff' }); }
      if (res.slowed) { S.pop(String(res.slowed).toUpperCase(), c.x, t.top() - 40, { size: 24, color: '#8fe6ff' }); }
      if (res.bound) { S.pop('BOUND', c.x, t.top() - 40, { size: 24, color: '#c9c3d6' }); }
      if (res.dusted) { S.play('motes_cyan', c.x, c.y - 20, { scale: 1.3 }); S.pop('SLOWED', c.x, t.top() - 40, { size: 24, color: '#e6d2ff' }); }
      if (res.taken && (res.taken.pips || res.taken.sp)) {
        const what = [res.taken.pips ? res.taken.pips + ' ' + (B.PARTY[h.target].pipName || 'pip') : null, res.taken.sp ? res.taken.sp + ' SP' : null].filter(Boolean).join(' · ');
        S.pop('TAKEN: ' + what, c.x, t.top() - 70, { size: 24, color: '#ff9fbf' });
        const lp = S.play('motes_gold', c.x, c.y, { scale: 1.1, loop: true, glow: 0.8 }), src = A(plan.actor);
        if (src) { const to = src.center(); tw(lp, { x: to.x, y: to.y }, 700, 'in').then(() => S.kill(lp)); } else S.kill(lp);
      }
      if (res.counter && !B.foeOf(G.st, plan.actor).ko) G.queueCounter = h.target;
    }
    G.refresh();
    return res;
  }

  // ===================================================================================
  // Varric
  // ===================================================================================
  M.enemy = async function (plan) {
    const fn = ENEMY[plan.key] || M.genericEnemy;
    G.tgt = plan.actor || G.st.boss;
    const D = G.st.boss ? B.BOSSES[G.st.boss] : null;
    const sub = D ? (G.st.phase >= 3 && D.title3 ? D.title3 : G.st.phase >= 2 ? D.title2 : D.name) : G.st.actors[plan.actor].name;
    G.setContext({ icon: plan.move.unblockable ? 'skybreaker' : 'attack', title: plan.move.name, sub, lines: [plan.move.tell || ''], lineColor: '#d9cfe2' }, 2600);
    HUD.show.defense = plan.hits.length ? 1 : 0;
    G.voice(plan.actor || G.st.boss, plan.move.ult ? 'ult' : 'attack', { chance: plan.move.ult ? 1 : 0.55 });
    await fn(plan);
    HUD.show.defense = 0;
    // a full parried chain earns a counter
    if (plan.hits.length >= 2) {
      const byTarget = {};
      for (const h of plan.hits) (byTarget[h.target] = byTarget[h.target] || []).push(h._res);
      for (const [id, rs] of Object.entries(byTarget)) {
        if (rs.length >= 2 && rs.every(r => r && r.result === 'parry') && !G.st.actors[id].ko && !G.st.over) await M.counter(id);
      }
    }
    if (G.queueCounter && !G.st.over) { const id = G.queueCounter; G.queueCounter = null; await M.counter(id); }
  };


  M.counter = async function (id) {
    const a = A(id), v = BOSS();
    S.pop('COUNTER', a.center().x, a.top() - 20, { size: 36, color: '#ffd27a', font: 'Cinzel', weight: 900 });
    snd('ting');
    await wait(200);
    const res = B.counterHit(G.st, id, G.tgt);
    if (res.wasted) return;
    const far = id === 'lys' || ['seer', 'warden', 'ranger'].includes(B.PARTY[id].unitRole);
    if (far) {
      S.play('lightning_cyan', v.x, v.y - 280, { scale: 1.4, light: { c: 'cyan', r: 380, i: 1 } });
    } else {
      const f = varricFront(150);
      await dashTo(a, f.x, f.y, 140);
      S.play('cross_slash', v.center().x, v.center().y, { scale: 2, light: { c: 'white', r: 300, i: 0.8 } });
      snd('slash_heavy');
    }
    const p = hitPoint(v);
    S.pop(res.dmg, p.x, p.y - 40, { size: 44 });
    v.flash = 1; v.hurt = 1; E.stop(90); S.shake(0.5); snd('impact');
    if (res.broke) M.breakFx(v);
    if (res.phaseShift) G.pendingPhase = true;
    if (res.ko && G.st.group) M.foeFalls(v.id);
    G.refresh();
    await wait(200);
    if (!far) await goHome(a, 360, true);
  };

  const ENEMY = {};
  // the Unreturned is built on Varric's frame and fights with his sweeps and Ronan's seams
  const V = () => A(G.st && G.st.boss === 'unreturned' ? 'unreturned' : 'varric');

  async function windup(v, ms, wRot) {
    snd('charge', { vol: 0.5, vary: 0.1 });
    tw(v, { rot: 0.05, ox: 10 }, ms, 'out');
    await tw(v, { wRot: wRot == null ? -0.9 : wRot }, ms, 'out');
    const tip = v.weaponTip();
    S.play('parry_star', tip.x, tip.y, { scale: 0.9, light: { c: 'gold', r: 180, i: 0.8 } });
  }

  ENEMY.royal_severance = plan => severance(plan);
  async function severance(plan, opt) {
    opt = opt || {};
    const v = V();
    M.cam(900, 520, 1.04, 500);
    await windup(v, 620, -1.1);
    await wait(180);
    snd('slash_heavy');
    tw(v, { wRot: 0.55, rot: -0.04, ox: -30 }, 130, 'in');
    S.play(opt.slash || 'slash_gold', v.x - 170, v.y - 120, { flip: -1, scale: 1.5, light: { c: opt.light || 'gold', r: 360, i: 1 } });
    // the crescent runs along the floor to the left
    const wave = S.play(opt.wave || 'wave_gold', v.x - 200, v.y - 60, { scale: 1.7, loop: true, flip: -1, light: { c: opt.light || 'gold', r: 360, i: 1, dy: 60 } });
    snd('blade_hum', { vol: 0.8 });
    const speed = 1.05; // px per ms
    const order = plan.hits.map((h, i) => i).sort((a, b) => A(plan.hits[b].target).x - A(plan.hits[a].target).x);
    let x0 = wave.x, t0 = E.t;
    const move = { stop: false };
    (async () => { while (!move.stop) { wave.x = x0 - (E.t - t0) * speed; wave.y = v.y - 60 + (x0 - wave.x) * 0.12; await E.frame(); } })();
    for (const hi of order) {
      const t = A(plan.hits[hi].target);
      const arrive = (x0 - t.x) / speed - (E.t - t0);
      const def = await M.defend(plan.hits[hi], Math.max(120, arrive));
      plan.hits[hi]._res = await land(plan, hi, def, { spark: opt.spark || 'spark_gold', sfx: 'slash' });
    }
    await wait(400); move.stop = true; S.kill(wave);
    M.camHome(500);
    await tw(v, { wRot: 0, rot: 0, ox: 0 }, 400);
  }

  ENEMY.falling_heavens = async function (plan) {
    const v = V(), h = plan.hits[0], t = A(h.target);
    M.cam(800, 450, 1.0, 400);
    await tw(v, { oy: 10, wRot: -0.4 }, 300, 'out');
    snd('whoosh', { rate: 0.7 }); S.shake(0.4);
    S.play('smoke', v.x, v.y - 10, { scale: 1.8 });
    v.depth = false;
    await tw(v, { air: 1000, oy: 0 }, 260, 'in');
    v.x = t.x + 40; v.y = t.y - 6;
    // his shadow gathers under the target; the drop is delayed so you must read it
    const lead = 1050 + Math.random() * 500;
    const def = M.defend(h, lead);
    await tw(v, { air: 520 }, lead - 170, 'out');
    snd('whoosh', { rate: 1.3 });
    S.play('pillar_gold', t.x + 30, t.y + 8, { ay: 1, scale: 1.4, light: { c: 'gold', r: 420, i: 1, floor: t.y } });
    await tw(v, { air: 0 }, 170, 'in');
    const d = await def;
    S.flash('#fff6d0', 0.5); S.impactFrame(60, 0);
    S.play('shockwave_gold', t.x, t.y, { scale: 1.6, layer: 'back' });
    S.play('cracks_gold', t.x + 20, t.y + 4, { scale: 1.2, layer: 'back' });
    snd('boom'); S.shake(1);
    h._res = plan.hits[0]._res = await land(plan, 0, d, { sfx: 'impact_big' });
    await wait(500);
    v.depth = true;
    const home = v.home();
    snd('whoosh');
    await tw(v, { air: 220, x: (v.x + home.x) / 2, y: (v.y + home.y) / 2 }, 280, 'out');
    await tw(v, { air: 0, x: home.x, y: home.y, wRot: 0 }, 280, 'in');
    snd('thud'); S.play('smoke', v.x, v.y - 10, { scale: 1.4 });
    M.camHome(400);
  };

  async function procession(plan, opt) {
    opt = opt || {};
    const v = V(), first = A(plan.hits[0].target);
    M.cam((v.x + first.x) / 2, first.y - 120, 1.12, 500);
    snd('dash', { rate: 0.7 });
    v.trail = true; v.trailColor = '#ffc04a';
    await tw(v, { x: first.x + 230, y: first.y - 8 }, 360, 'inout');
    v.trail = false;
    const rhythm = plan.move.rhythm || plan.hits.map(() => 800);
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target);
      const lead = rhythm[i] || 700;
      if (t.x + 230 !== v.x) tw(v, { x: t.x + 230, y: t.y - 8 }, Math.min(260, lead * 0.4));
      const def = M.defend(h, lead);
      // the wind-up spans the lead: raise, hold, glint, cut
      tw(v, { wRot: i % 2 ? 0.9 : -1.0, rot: 0.04 }, lead * 0.6, 'out');
      await wait(lead * 0.6);
      const tip = v.weaponTip(); S.play('parry_star', tip.x, tip.y, { scale: 0.7 });
      await wait(lead * 0.4 - 80);
      snd('slash_heavy', { vary: 0.1 });
      tw(v, { wRot: i % 2 ? -0.7 : 0.7, rot: -0.03 }, 80, 'in');
      S.play(opt.slash || 'slash_gold', t.center().x + 30, t.center().y - 30, { flip: -1, scale: 1.1, rot: i % 2 ? 0.6 : -0.2, light: { c: opt.light || 'gold', r: 300, i: 0.9 } });
      const d = await def;
      h._res = await land(plan, i, d, { spark: opt.spark || 'spark_gold', sfx: 'slash' });
    }
    await wait(300);
    const home = v.home();
    v.trail = true;
    await tw(v, { x: home.x, y: home.y, wRot: 0, rot: 0 }, 420, 'inout');
    v.trail = false;
    M.camHome(400);
  }
  ENEMY.kings_procession = plan => procession(plan);
  ENEMY.grave_cleave = plan => procession(plan, { slash: 'slash_crimson', spark: 'spark_crimson', light: 'crimson' });

  ENEMY.silent_reversal = async function () {
    const v = V();
    M.cam(v.x - 60, v.y - 160, 1.22, 500);
    await tw(v, { wRot: 0.45, oy: 4 }, 600, 'inout');
    snd('bell', { vol: 0.8 });
    G.sigilStance = S.play('sigil_gold', v.x, v.y + 4, { scale: 2.8, loop: true, layer: 'back', alpha: 0.8, light: { c: 'gold', r: 260, i: 0.6, floor: v.y } });
    S.pop('SILENT REVERSAL', v.center().x, v.top() - 10, { size: 32, color: '#ffd27a', font: 'Cinzel', weight: 900, life: 1600 });
    await wait(900); M.camHome(400); await wait(200);
  };

  ENEMY.skybreak_charge = async function () {
    const v = V();
    M.cam(v.x - 40, v.y - 200, 1.18, 600);
    snd('charge'); snd('riser');
    await tw(v, { wRot: -2.35, rot: 0.03, oy: -4 }, 800, 'inout');
    G.chargeFx = [
      S.play('flame_gold', v.x - 30, v.y + 14, { scale: 1.7, ay: 1, loop: true, layer: 'back', alpha: 0.35, glow: 1.6, light: { c: 'gold', r: 480, i: 0.85, floor: v.y } }),
      S.play('embers', v.x - 10, v.y - 120, { scale: 2, loop: true }),
    ];
    tw(S.scr, { moon: 0.6 }, 800);
    S.pop('SKYBREAK', v.center().x, v.top() - 20, { size: 46, color: '#ffd27a', font: 'Cinzel', weight: 900, life: 1800 });
    G.setContext({ icon: 'skybreaker', title: 'Skybreak', sub: 'Charging', lines: ['Break him or sever it,', 'or brace for the courtyard.'] }, 0);
    await wait(900); M.camHome(500); await wait(300);
  };

  ENEMY.skybreak = async function (plan) {
    const v = V();
    E.audio.stopMusic(300);
    S.scr.letterbox = 0; tw(S.scr, { letterbox: 1, dark: 0.3 }, 300);
    M.cam(v.x - 30, v.y - 220, 1.35, 500);
    await wait(700);   // silence before the fall
    const lead = 650;
    const defs = [];
    // one window for everyone (it is a single blow)
    const shared = M.defend(plan.hits[0], lead);
    await tw(v, { air: 60 }, 300, 'out');
    tw(v, { wRot: 0.15, air: 0 }, 300, 'in');
    await wait(lead - 300);
    const d = await shared;
    S.flash('#ffffff', 1, 380); S.impactFrame(120, 0); E.stop(200);
    snd('boom'); snd('crack'); snd('impact_big');
    M.cam(E.W / 2, E.H / 2, 1, 200);
    S.play('explosion_gold', v.x - 60, v.y - 40, { scale: 2.4, light: { c: 'gold', r: 900, i: 1 } });
    S.play('cracks_gold', v.x - 300, v.y + 30, { scale: 4.2, layer: 'back', light: { c: 'gold', r: 700, i: 1, floor: v.y + 40 } });
    S.play('shockwave_gold', v.x - 200, v.y + 20, { scale: 4.5, layer: 'back' });
    S.shake(1.6);
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('pillar_gold', t.x, t.y + 6, { ay: 1, scale: 1.2 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big' });
      await wait(70);
    }
    tw(S.scr, { letterbox: 0, dark: 0, moon: 0 }, 600);
    await wait(500);
    await tw(v, { wRot: 0, rot: 0, oy: 0 }, 500);
    G.music();
  };

  // ---- phase two --------------------------------------------------------------------------
  M.shatterBlade = function () {
    const b = G.blades.pop(); if (!b) return;
    S.play('spark_gold', b.x, b.y, { scale: 1.6 }); snd('shatter', { vol: 0.7 });
    S.unprop(b);
  };

  ENEMY.spectral_procession = async function (plan) {
    const v = V();
    M.cam(820, 480, 1.03, 500);
    snd('blade_hum');
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target);
      const b = G.blades[i % Math.max(1, G.blades.length)];
      const lead = (plan.move.rhythm || [])[i] || 900;
      const def = M.defend(h, lead);
      if (b) {
        b.orbit = false;
        const c = t.center();
        const ang = Math.atan2(c.y - b.y, c.x - b.x);
        await tw(b, { rot: ang + 2.6, x: b.x + 40, y: b.y - 40 }, lead - 150, 'out');
        snd('whoosh', { rate: 1.4 });
        await tw(b, { x: c.x + 30, y: c.y - 10 }, 150, 'in');
      } else await wait(lead);
      const d = await def;
      h._res = await land(plan, i, d, { spark: 'spark_gold' });
      if (b) { b.orbit = true; }
    }
    await wait(300); M.camHome(400);
  };

  ENEMY.gravity_rend = async function (plan) {
    const v = V(), h = plan.hits[0], t = A(h.target);
    M.cam((v.x + t.x) / 2, t.y - 140, 1.08, 500);
    snd('drone_hit'); snd('riser');
    const well = S.play('gravity_well', v.x - 120, v.y - 140, { scale: 2.4, loop: true, light: { c: 'violet', r: 380, i: 1 } });
    tw(t, { ox: 140 }, 1300, 'in');
    const lead = 1500;
    const def = M.defend(h, lead);
    await tw(v, { wRot: -1.3 }, lead - 160, 'inout');
    snd('slash_heavy');
    tw(v, { wRot: 0.8 }, 100, 'in');
    S.play('slash_crimson', t.center().x + 40, t.center().y - 40, { flip: -1, scale: 1.6, light: { c: 'violet', r: 320, i: 1 } });
    const d = await def;
    S.kill(well);
    h._res = await land(plan, 0, d, { spark: 'spark_crimson', sfx: 'impact_big' });
    tw(t, { ox: 0 }, 400);
    await wait(300); await tw(v, { wRot: 0 }, 300); M.camHome(400);
  };

  ENEMY.heavens_rain = async function (plan) {
    const v = V();
    M.cam(E.W / 2, E.H / 2 - 30, 1.0, 400);
    await tw(v, { wRot: -2.3 }, 500, 'out');
    snd('riser');
    const waves = {};
    for (let i = 0; i < plan.hits.length; i++) (waves[plan.hits[i].index] = waves[plan.hits[i].index] || []).push(i);
    for (const idxs of Object.values(waves)) {
      const lead = 760;
      const def = M.defend(plan.hits[idxs[0]], lead);
      const drops = [];
      for (const i of idxs) {
        const t = A(plan.hits[i].target);
        for (let k = 0; k < 3; k++) {
          const p = S.prop({ img: 'ch_varric_weapon_p2', x: t.x + (k - 1) * 40, y: -200 - k * 60, rot: -2.2, sc: 0.45, alpha: 0.85, glow: 0.6 });
          drops.push([p, t, k]);
        }
      }
      for (const [p, t, k] of drops) tw(p, { y: t.y - 120 + k * 6 }, lead - k * 30, 'in');
      const d = await def;
      for (const [p, t] of drops) { S.play('spark_gold', p.x, t.y - 60, { scale: 0.9 }); }
      snd('impact_big', { vol: 0.8 }); S.shake(0.6);
      for (const i of idxs) plan.hits[i]._res = await land(plan, i, d, { spark: 'spark_gold' });
      await wait(150);
      drops.forEach(([p]) => S.unprop(p));
      await wait(250);
    }
    await tw(v, { wRot: 0 }, 300);
  };

  ENEMY.sudden_descent = async function (plan) {
    const v = V(), h = plan.hits[0], t = A(h.target);
    snd('whoosh', { rate: 1.6 });
    S.play('spark_gold', v.center().x, v.center().y, { scale: 1.6 });
    v.alpha = 0; v.depth = false;
    await wait(200);
    v.x = t.x + 60; v.y = t.y - 4; v.air = 420; v.wRot = -1.6;
    v.alpha = 1; S.play('spark_gold', v.center().x, v.center().y, { scale: 1.4 });
    M.cam(t.x, t.y - 220, 1.1, 200);
    const lead = 480;
    const def = M.defend(h, lead);
    await wait(lead - 130);
    snd('slash_heavy');
    tw(v, { air: 0, wRot: 0.7 }, 130, 'in');
    await wait(130);
    S.play('slash_gold', t.center().x, t.center().y, { flip: -1, scale: 1.4, rot: 0.8, light: { c: 'gold', r: 300, i: 1 } });
    const d = await def;
    h._res = await land(plan, 0, d, { sfx: 'impact_big' });
    await wait(300);
    v.depth = true;
    snd('whoosh'); v.alpha = 0;
    const home = v.home(); v.x = home.x; v.y = home.y; v.wRot = 0;
    await wait(150); v.alpha = 1; S.play('spark_gold', v.center().x, v.center().y, { scale: 1.2 });
    M.camHome(400);
  };

  ENEMY.king_returns_tell = async function () {
    const v = V();
    M.cam(v.x - 60, v.y - 200, 1.2, 600);
    snd('riser'); snd('drone_hit');
    tw(S.scr, { moon: 1, grade: 0.4 }, 1200);
    tw(v, { air: 70 }, 1000, 'inout');
    G.chargeFx = [S.play('flame_aura', v.x - 30, v.y + 14, { scale: 1.8, ay: 1, loop: true, layer: 'back', alpha: 0.3, glow: 1.6, light: { c: 'magenta', r: 520, i: 0.8, floor: v.y } })];
    for (let i = 0; i < 6; i++) S.rubble.push({ k: i, x: v.x - 380 + i * 130, y: v.y + 20, vy: -60 - Math.random() * 30, rot: 0, vr: (Math.random() - 0.5), s: 1.3, a: 1 });
    G.setContext({ icon: 'skybreaker', title: 'The King Returns', sub: 'Next turn', lines: ['Ward, brace, or break him.', 'The moon answers him.'] }, 0);
    await wait(1300); M.camHome(600); await wait(300);
  };

  ENEMY.king_returns = async function (plan) {
    const v = V();
    E.audio.stopMusic(200);
    await root.Cine.kingReturns();
    const lead = 700;
    const shared = M.defend(plan.hits[0], lead);
    tw(v, { wRot: 0.3 }, lead, 'in');
    await wait(lead);
    const d = await shared;
    S.flash('#ffffff', 1, 500); E.stop(220);
    for (let k = 0; k < 3; k++) { S.impactFrame(70, k % 2); await wait(80); }
    snd('boom'); snd('impact_big'); snd('shatter');
    S.play('explosion_gold', 600, 560, { scale: 3.4, light: { c: 'magenta', r: 1000, i: 1 } });
    S.play('cracks_gold', 700, 620, { scale: 5, layer: 'back', light: { c: 'gold', r: 900, i: 1, floor: 620 } });
    for (const id of ['ronan', 'lys', 'baird']) { const t = A(id); S.play('pillar_crimson', t.x, t.y + 6, { ay: 1, scale: 1.4 }); }
    S.shake(2);
    for (let i = 0; i < plan.hits.length; i++) plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big' });
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    tw(v, { air: 0, wRot: 0 }, 600);
    tw(S.scr, { moon: 0.5, grade: 0.25 }, 800);
    await wait(700);
    G.music();
  };

  // ===================================================================================
  // Selene (Act II): quick cuts, a slipping stance, a silver mark, Eclipse
  // ===================================================================================
  PLAYER.crescent_cut = async function (plan) {
    const a = A('selene'), f = varricFront(120);
    M.cam((a.x + f.x) / 2 + 60, f.y - 140, 1.12, 360);
    await tw(a, { ox: -14, sq: 0.1 }, 140, 'out');
    await dashTo(a, f.x, f.y, 150);
    tw(a, { rot: 0.12 }, 70, 'out');
    S.play('slash_silver', f.x + 80, f.y - 90, { scale: 1.2, rot: -0.3, light: { c: 'violet', r: 260, i: 0.8 } });
    snd('slash', { vary: 0.15, rate: 1.15 });
    M.hitVarric(plan, 0, { spark: 'spark_white', light: 'violet' });
    await wait(140);
    // a back-flip out of reach
    tw(a, { rot: -0.5 }, 220, 'out').then(() => tw(a, { rot: 0 }, 160));
    M.camHome(420);
    await goHome(a, 360, true);
  };

  PLAYER.moonstep = async function (plan) {
    const a = A('selene');
    snd('ward', { rate: 1.4, vol: 0.6 }); snd('ting', { vol: 0.5 });
    await tw(a, { sq: 0.12, oy: 4 }, 180, 'out');
    a.glowColor = '#d9c4ff'; a.glow = 0.55; tw(a, { glow: 0.12 }, 700);
    S.play('motes_cyan', a.x, a.y - 60, { scale: 1.8 });
    S.play('impact_ring', a.x, a.y - 4, { scale: 1.3, layer: 'back' });
    // three afterimages slide out and back: she is already somewhere else
    a.trail = true; a.trailColor = '#c9a6ff';
    await tw(a, { ox: -36 }, 110, 'out'); await tw(a, { ox: 30 }, 140, 'inout'); await tw(a, { ox: 0 }, 120, 'in');
    a.trail = false;
    S.pop('MOONSTEP', a.center().x, a.top() - 10, { size: 32, color: '#e6d2ff', font: 'Cinzel', weight: 900 });
    await tw(a, { sq: 0, oy: 0 }, 220);
  };

  PLAYER.silver_mark = async function (plan) {
    const a = A('selene'), v = BOSS();
    await tw(a, { ox: -10, rot: -0.08 }, 200, 'out');
    snd('whoosh', { rate: 1.4 });
    tw(a, { ox: 8, rot: 0.06 }, 90, 'in');
    const c = a.center(), p = hitPoint(v);
    const knife = S.play('spark_white', c.x, c.y - 10, { scale: 0.6, loop: true, light: { c: 'violet', r: 200, i: 0.9 } });
    const trail = S.play('motes_cyan', c.x, c.y, { follow: () => ({ x: knife.x, y: knife.y }), loop: true });
    await tw(knife, { x: p.x, y: p.y }, 260, 'in');
    S.kill(knife); S.kill(trail);
    snd('ting'); S.play('impact_ring', p.x, p.y, { scale: 2 });
    M.hitVarric(plan, 0, { spark: 'spark_white', light: 'violet', stop: 50 });
    if (G.markFx) S.kill(G.markFx);
    // the reticle fits the one marked: full size on a boss, smaller on one of a group
    const vh = v.rig.size[1] * v.sc, ms = G.st.group ? Math.max(1.6, Math.min(4, vh / 95)) : 4;
    G.markFx = S.play('reticle_cyan', 0, 0, { scale: ms, loop: true, layer: 'top', glow: G.st.group ? 0.8 : 1.8, follow: () => hitPoint(v), light: { c: 'violet', r: 50 * ms, i: 0.6 } });
    S.pop('MARKED', p.x, p.y - 120, { size: 36, color: '#e6d2ff', font: 'Cinzel', weight: 900 });
    await tw(a, { ox: 0, rot: 0 }, 260);
  };

  PLAYER.eclipse = async function (plan) {
    const a = A('selene'), v = BOSS();
    await root.Cine.cutIn('selene', 'ECLIPSE', 'FIVE CUTS OUT OF THE DARK', '#8a5cf0');
    scr({ letterbox: 1, dark: 0.75 }, 260);
    S.scr.gradeColor = 'rgba(110,70,220,1)'; tw(S.scr, { grade: 0.45 }, 300);
    const p0 = hitPoint(v);
    M.cam(p0.x - 40, p0.y + 40, 1.22, 300);
    a.alpha = 0;
    const spots = [[-180, 40, -0.4], [170, -60, 0.5], [-120, -170, 1.2], [200, 60, -1.0], [0, -120, 2.4]];
    for (let i = 0; i < plan.hits.length; i++) {
      const [dx, dy, rot] = spots[i % spots.length];
      await wait(i ? 170 : 260);
      a.alpha = 1; a.x = p0.x + dx; a.y = v.y + 20; a.air = Math.max(0, -dy); a.sx = dx > 0 ? -1 : 1;
      a.flash = 1; a.flashColor = '#e6d2ff';
      S.play(i % 2 ? 'cross_slash' : 'slash_silver', p0.x + dx * 0.2, p0.y + dy * 0.2, { scale: 2.6, rot, light: { c: 'violet', r: 360, i: 1 } });
      snd(i % 2 ? 'slash_heavy' : 'slash', { vary: 0.15 });
      if (i % 2) S.impactFrame(50, 1);
      M.hitVarric(plan, i, { spark: 'spark_white', light: 'violet', stop: 50, shake: 0.4 });
      await wait(60); a.alpha = 0;
      if (G.pendingPhase || G.st.over) break;
    }
    // the moon comes back: one white flash, every cut shows at once
    const h = a.home(); Object.assign(a, { x: h.x, y: h.y, air: 0, sx: 1, alpha: 1 });
    S.flash('#f4ecff', 0.9, 300); snd('ting', { vol: 1 });
    if (!G.st.over) root.Cine.bigWord('ECLIPSE', '#8a5cf0', 900);
    for (let k = 0; k < 4; k++) S.play('cross_slash', p0.x + (Math.random() - 0.5) * 220, p0.y + (Math.random() - 0.5) * 200, { scale: 2 + Math.random(), rot: Math.random() * 3 });
    await wait(500);
    tw(S.scr, { grade: 0 }, 400).then(() => { S.scr.gradeColor = 'rgba(195,47,99,1)'; });
    scr({ letterbox: 0, dark: 0 }, 400);
    M.camHome(500);
    await wait(400);
  };

  // ===================================================================================
  // The Ancient Guardian (Act II). One painted body: it heaves, lunges, rises and slams; the
  // claws, water, beam and halo are effects and props around it
  // ===================================================================================
  const GU = () => A('guardian');
  // a point on its body, from the rig (sprite pixels), in field coordinates
  function guPoint(px, py) {
    const g = GU(), r = g.rig;
    return { x: g.x + g.ox + (px - r.foot[0]) * g.sc * g.mir, y: g.y + g.oy - g.air + (py - r.foot[1]) * g.sc };
  }
  // rig.core and rig.claws are sprite pixels (from the sprite's top-left, like rig.foot)
  M.core = () => { const r = GU().rig; return guPoint(r.core[0], r.core[1]); };
  M.claw = i => { const r = GU().rig; return guPoint(r.claws[i][0], r.claws[i][1]); };
  async function heave(g, ms, back) {
    snd('rumble', { vol: 0.5, vary: 0.1 });
    tw(g, { rot: back ? 0.035 : -0.02, sq: 0.06, ox: back ? 26 : -10 }, ms, 'out');
    await tw(g, { oy: -10 }, ms, 'out');
  }
  async function settle(g, ms) { await tw(g, { rot: 0, sq: 0, ox: 0, oy: 0, air: 0, stx: 0 }, ms || 500, 'inout'); }

  ENEMY.claw_sweep = async function (plan) {
    const g = GU();
    M.cam(760, 470, 1.02, 500);
    await heave(g, 620, true);
    await wait(160);
    snd('slash_heavy', { rate: 0.7 }); snd('whoosh', { rate: 0.6 });
    tw(g, { rot: -0.06, ox: -70, sq: -0.04 }, 160, 'in');
    const cl = M.claw(1);
    S.play('slash_crimson', cl.x - 60, cl.y - 40, { flip: -1, scale: 2.2, light: { c: 'crimson', r: 380, i: 1 } });
    S.play('splash_cyan', cl.x, cl.y + 10, { scale: 1.2, layer: 'back' });
    // the rake runs along the water toward the party, catching each of them in turn
    const wave = S.play('wave_cyan', cl.x - 40, cl.y - 50, { scale: 1.8, loop: true, flip: -1, light: { c: 'cyan', r: 340, i: 0.9, dy: 60 } });
    snd('blade_hum', { vol: 0.6, rate: 0.7 });
    const speed = 0.95, x0 = wave.x, y0 = wave.y, t0 = E.t, mv = { stop: false };
    (async () => { while (!mv.stop) { wave.x = x0 - (E.t - t0) * speed; wave.y = y0 + (x0 - wave.x) * 0.16; await E.frame(); } })();
    const order = plan.hits.map((h, i) => i).sort((a, b) => A(plan.hits[b].target).x - A(plan.hits[a].target).x);
    for (const hi of order) {
      const t = A(plan.hits[hi].target);
      const arrive = (x0 - t.x) / speed - (E.t - t0);
      const def = await M.defend(plan.hits[hi], Math.max(140, arrive));
      plan.hits[hi]._res = await land(plan, hi, def, { spark: 'spark_cyan', sfx: 'slash' });
    }
    await wait(350); mv.stop = true; S.kill(wave);
    M.camHome(500);
    await settle(g, 520);
  };

  ENEMY.ruin_slam = async function (plan) {
    const g = GU(), h = plan.hits[0], t = A(h.target);
    M.cam((g.x + t.x) / 2 - 60, 430, 1.0, 500);
    // it rears up out of the water, both arms high; a red shadow gathers under the target
    snd('rumble'); snd('riser', { vol: 0.6 });
    S.play('splash_cyan', M.claw(0).x, M.claw(0).y, { scale: 1.1, layer: 'back' });
    S.play('splash_cyan', M.claw(1).x, M.claw(1).y, { scale: 1.1, layer: 'back' });
    tw(g, { sq: -0.12, rot: 0.05, ox: 30 }, 700, 'out');
    await tw(g, { air: 70 }, 700, 'out');
    const lead = 900 + Math.random() * 450;
    const mark = S.play('well_crimson', t.x, t.y - 6, { scale: 1.6, loop: true, layer: 'back', light: { c: 'crimson', r: 240, i: 0.8, floor: t.y } });
    const def = M.defend(h, lead);
    await wait(lead - 200);
    snd('whoosh', { rate: 0.5 });
    tw(g, { air: 0, sq: 0.18, rot: -0.07, ox: Math.max(-300, (t.x + 200) - g.x) }, 200, 'in');
    await wait(200);
    const d = await def;
    S.kill(mark);
    S.flash('#d8fbff', 0.55); S.impactFrame(70, 0);
    S.play('shockwave_cyan', t.x, t.y, { scale: 2.2, layer: 'back' });
    S.play('splash_cyan', t.x, t.y + 6, { scale: 1.8, ay: 0.85 });
    S.play('cracks_gold', t.x + 10, t.y + 4, { scale: 1.3, layer: 'back' });
    snd('boom'); snd('impact_big'); S.shake(1.2);
    h._res = await land(plan, 0, d, { sfx: 'impact_big', spark: 'spark_cyan' });
    await wait(450);
    M.camHome(500);
    await settle(g, 700);
  };

  ENEMY.core_charge = async function () {
    const g = GU(), c = M.core();
    M.cam(c.x, c.y + 40, 1.6, 600);
    snd('charge'); snd('riser');
    await heave(g, 700, true);
    G.chargeFx = [
      S.play('well_crimson', 0, 0, { scale: 1.8, loop: true, layer: 'top', glow: 1.8, follow: M.core, light: { c: 'crimson', r: 520, i: 0.9 } }),
      S.play('embers', 0, 0, { scale: 1.6, loop: true, follow: () => { const p = M.core(); return { x: p.x, y: p.y + 60 }; } }),
    ];
    g.glowColor = '#ff3050'; tw(g, { glow: 0.22 }, 800);
    S.pop('CORE CHARGE', c.x, c.y - 90, { size: 44, color: '#ff6f9f', font: 'Cinzel', weight: 900, life: 1800 });
    G.setContext({ icon: 'skybreaker', title: 'Core Charge', sub: 'Charging', lines: ['Break him or sever it,', 'or ward the party.'] }, 0);
    await wait(900); M.camHome(500); await settle(g, 400);
  };

  ENEMY.core_beam = async function (plan) {
    const g = GU();
    E.audio.stopMusic(300);
    tw(S.scr, { letterbox: 1, dark: 0.35 }, 300);
    const c0 = M.core();
    M.cam(c0.x - 120, c0.y + 30, 1.5, 500);
    await heave(g, 600, true);
    await wait(500);   // the eye goes white before it fires
    g.flash = 1; g.flashColor = '#ffffff';
    snd('drone_hit'); snd('charge', { rate: 1.6 });
    const lead = 650;
    const shared = M.defend(plan.hits[0], lead);
    M.cam(E.W / 2 - 80, E.H / 2 - 30, 1.0, lead, 'in');
    await wait(lead);
    const d = await shared;
    // the beam lands on the near water and sweeps through the party
    const ts = plan.hits.map(h => A(h.target)).sort((a, b) => b.x - a.x);
    const c = M.core();
    const aim = p => Math.atan2(p.y - 10 - c.y, p.x - c.x) - Math.PI;
    const first = ts[0] || { x: c.x - 500, y: 640 }, last = ts[ts.length - 1] || first;
    const len = Math.hypot(first.x - c.x, first.y - c.y) + 260;
    const beam = S.play('beam_crimson', c.x, c.y, { ax: 1, ay: 0.5, scale: 1.6, sx: len / (120 * 1.6 * (E.fxm.beam_crimson.scale || 1)), loop: true, layer: 'top', glow: 2, rot: aim(first), light: { c: 'crimson', r: 700, i: 1 } });
    S.flash('#ffd0e4', 0.9, 260); S.impactFrame(90, 0); E.stop(160);
    snd('boom'); snd('blade_hum', { rate: 0.5 });
    S.shake(1.4);
    tw(g, { ox: 22, rot: 0.04 }, 200, 'out');
    tw(beam, { rot: aim(last) }, 200 + 120 * ts.length, 'linear');
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('splash_cyan', t.x, t.y + 6, { scale: 1.4, ay: 0.85 });
      S.play('spark_crimson', t.center().x, t.center().y, { scale: 2 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big', spark: 'spark_crimson' });
      await wait(110);
    }
    await wait(250);
    tw(beam, { alpha: 0 }, 300).then(() => S.kill(beam));
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    tw(g, { glow: 0 }, 600);
    tw(S.scr, { letterbox: 0, dark: 0 }, 600);
    M.camHome(600);
    await settle(g, 600);
    G.music();
  };

  ENEMY.undertow = async function (plan) {
    const g = GU();
    M.cam(700, 520, 1.0, 500);
    // it drags its arms back through the water: the current pulls toward it
    await heave(g, 500, false);
    snd('rumble', { vol: 0.9 }); snd('whoosh', { rate: 0.45 });
    tw(g, { ox: 40, rot: 0.05 }, 900, 'inout');
    const waves = [];
    for (let k = 0; k < 3; k++) waves.push(S.play('wave_cyan', 260 + k * 160, 640 + k * 12, { scale: 1.5, loop: true, alpha: 0.85, light: { c: 'cyan', r: 260, i: 0.6, dy: 50 } }));
    const lead = 700;
    const shared = M.defend(plan.hits[0], lead);
    for (const w of waves) tw(w, { x: w.x + 380 }, lead + 200, 'in');
    await wait(lead);
    const d = await shared;
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('shockwave_cyan', t.x, t.y, { scale: 1.1, layer: 'back' });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_cyan' });
    }
    await wait(300);
    for (const w of waves) tw(w, { alpha: 0 }, 300).then(() => S.kill(w));
    M.camHome(500);
    await settle(g, 600);
  };

  ENEMY.halo_fall = async function (plan) {
    const g = GU();
    M.cam(640, 460, 1.0, 500);
    snd('blade_hum', { rate: 0.8 });
    if (G.halo) { G.halo.glow = 1.2; tw(G.halo, { glow: 0.5 }, 700); }
    await heave(g, 500, true);
    const rhythm = plan.move.rhythm || [];
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target);
      const lead = rhythm[i] || 900;
      const def = M.defend(h, lead);
      // a ring of the halo breaks off and falls on the target
      const ring = S.prop({ img: 'ch_guardian_halo', x: t.x + 30, y: -120, sc: 0.32, rot: Math.random() * 0.6 - 0.3, alpha: 0.95, glow: 0.8, sx: -1, light: true, lightC: 'cyan', lightR: 260, lightI: 0.9 });
      snd('whoosh', { rate: 1.6, vol: 0.6 });
      await tw(ring, { y: t.y - 30, rot: ring.rot + 1.6 }, lead, 'in');
      const d = await def;
      S.unprop(ring);
      S.play('shockwave_cyan', t.x, t.y, { scale: 1.3, layer: 'back' });
      S.play('spark_cyan', t.x, t.y - 40, { scale: 1.8, light: { c: 'cyan', r: 320, i: 1 } });
      snd('shatter', { vol: 0.7 }); S.shake(0.6);
      h._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_cyan' });
    }
    await wait(300);
    M.camHome(500);
    await settle(g, 500);
  };

  // ===================================================================================
  // The Archivist (Act III). Varric's frame under pages and chains: the quill blade on his weapon
  // rig, chains and pages as effects, the ink charge, and the chest book that unwrites
  // ===================================================================================
  const AR = () => A('archivist');
  function arPoint(px, py) {
    const a = AR(), r = a.rig;
    return { x: a.x + a.ox + (px - r.foot[0]) * a.sc * a.mir, y: a.y + a.oy - a.air + (py - r.foot[1]) * a.sc };
  }
  M.arFace = () => arPoint(AR().rig.face[0], AR().rig.face[1]);
  M.arChest = () => arPoint(AR().rig.chest[0], AR().rig.chest[1]);
  async function arRise(a, ms) { snd('whoosh', { rate: 0.6, vol: 0.5 }); tw(a, { sq: -0.06, wRot: -0.5 }, ms, 'out'); await tw(a, { oy: -12 }, ms, 'out'); }
  async function arSettle(a, ms) { await tw(a, { rot: 0, sq: 0, ox: 0, oy: 0, air: 0, stx: 0, wRot: 0 }, ms || 500, 'inout'); }
  // a chain drawn from one point to another (a stretched strip), that fades after
  const CHAIN_SC = 1.7;   // chains drawn thick enough to read at the battle camera
  function chainLine(x0, y0, x1, y1, life) {
    const len = Math.hypot(x1 - x0, y1 - y0), m = E.fxm.chain_iron;
    const c = S.play('chain_iron', x0, y0, { ax: 0, ay: 0.5, scale: CHAIN_SC, sx: len / (m.w * (m.scale || 1) * CHAIN_SC), loop: true, rot: Math.atan2(y1 - y0, x1 - x0), glow: 0.6 });
    if (life) wait(life).then(() => tw(c, { alpha: 0 }, 200).then(() => S.kill(c)));
    return c;
  }

  ENEMY.quill_strike = async function (plan) {
    const a = AR(), h0 = plan.hits[0], t = A(h0.target);
    M.cam((a.x + t.x) / 2, 470, 1.05, 450);
    await arRise(a, 420);
    // it glides across the floor, pages trailing, and stops in front of the target
    const dest = t.x - 170;
    a.trail = true; snd('dash', { rate: 0.8 });
    S.play('pages_burst', a.x, a.y - 120, { scale: 1.2, layer: 'back' });
    await tw(a, { ox: dest - a.x, stx: 0.12 }, 360, 'in');
    tw(a, { stx: 0 }, 200);
    const rhythm = plan.move.rhythm || [700, 520];
    for (let i = 0; i < plan.hits.length; i++) {
      const lead = rhythm[i] || 600;
      const def = M.defend(plan.hits[i], lead);
      tw(a, { wRot: -1.1, sq: -0.05 }, lead * 0.75, 'out');
      await wait(lead * 0.75);
      snd('slash_heavy', { rate: 1.1 });
      tw(a, { wRot: 0.65, sq: 0.06 }, lead * 0.25, 'in');
      await wait(lead * 0.25);
      const d = await def;
      const tip = a.weaponTip();
      S.play('slash_silver', tip.x, tip.y - 30, { scale: 2.0, flip: i % 2 ? -1 : 1, light: { c: 'white', r: 260, i: 0.8 } });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'slash', spark: 'spark_white' });
    }
    a.trail = false;
    await wait(250);
    tw(a, { ox: 0 }, 520, 'inout');
    M.camHome(500);
    await arSettle(a, 560);
  };

  ENEMY.chain_lash = async function (plan) {
    const a = AR();
    M.cam(820, 500, 0.98, 450);
    await arRise(a, 520);
    snd('clang', { rate: 0.6 }); snd('whoosh', { rate: 0.5 });
    const lead = 750;
    const shared = M.defend(plan.hits[0], lead);
    const hand = arPoint(a.rig.grip[0], a.rig.grip[1]);
    tw(a, { rot: 0.05, ox: -26 }, lead, 'in');
    // chains fan out from its hand toward each of them, landing on the beat
    const ts = plan.hits.map(h => A(h.target));
    const chains = ts.map(t => chainLine(hand.x, hand.y, hand.x, hand.y, 0));
    const t0 = E.t;
    while (E.t - t0 < lead) {
      const k = Math.min(1, (E.t - t0) / lead) ** 2;
      chains.forEach((c, i) => {
        const t = ts[i], ex = hand.x + (t.x - hand.x) * k, ey = hand.y + (t.y - 60 - hand.y) * k;
        const len = Math.hypot(ex - hand.x, ey - hand.y), m = E.fxm.chain_iron;
        c.sx = Math.max(0.05, len / (m.w * (m.scale || 1) * CHAIN_SC)); c.rot = Math.atan2(ey - hand.y, ex - hand.x);
      });
      await E.frame();
    }
    const d = await shared;
    S.shake(0.8);
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('impact_ring', t.x, t.y - 60, { scale: 1.4 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'clang', spark: 'spark_white' });
    }
    await wait(300);
    chains.forEach(c => tw(c, { alpha: 0 }, 250).then(() => S.kill(c)));
    M.camHome(500);
    await arSettle(a, 500);
  };

  ENEMY.page_storm = async function (plan) {
    const a = AR();
    M.cam(800, 460, 1.0, 450);
    snd('whoosh', { rate: 0.7 }); snd('blade_hum', { rate: 1.2, vol: 0.5 });
    tw(a, { wRot: -0.9, sq: -0.08 }, 500, 'out');
    // the torn cape lifts and comes apart into pages
    const storm = S.play('pages_burst', a.x + 120 * a.mir, a.y - 200, { scale: 2.4 });
    await wait(500);
    const rhythm = plan.move.rhythm || [];
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target);
      const lead = rhythm[i] || 800;
      const def = M.defend(h, lead);
      // a sheaf of pages flies at the target edge-on, like a blade
      const src = arPoint(a.rig.chest[0] + 80, a.rig.chest[1] - 40);
      const p = S.play('pages_burst', src.x, src.y, { scale: 1.0, loop: true });
      snd('whoosh', { rate: 1.5, vol: 0.6 });
      await tw(p, { x: t.center().x, y: t.center().y }, lead, 'in');
      S.kill(p);
      const d = await def;
      S.play('pages_burst', t.center().x, t.center().y, { scale: 1.4 });
      h._res = await land(plan, i, d, { sfx: 'slash', spark: 'spark_white' });
    }
    await wait(250);
    M.camHome(500);
    await arSettle(a, 500);
  };

  ENEMY.ink_well = async function () {
    const a = AR();
    const f = M.arFace();
    M.cam(f.x, f.y + 90, 1.5, 600);
    snd('charge'); snd('riser');
    // the quill goes down into the dark at its feet; ink climbs it
    tw(a, { wRot: 0.9, sq: 0.08, oy: 8 }, 700, 'inout');
    await wait(700);
    G.chargeFx = [
      S.play('well_crimson', a.x - 60 * a.mir, a.y - 4, { scale: 1.6, loop: true, layer: 'back', glow: 0.6, light: { c: 'violet', r: 380, i: 0.9, floor: a.y } }),
      S.play('sigil_ink', 0, 0, { scale: 1.5, loop: true, glow: 1, follow: M.arChest, light: { c: 'violet', r: 420, i: 0.8 } }),
    ];
    a.glowColor = '#8d86c0'; tw(a, { glow: 0.25 }, 800);
    S.pop('INK TIDE', f.x, f.y - 70, { size: 44, color: '#c9a6ff', font: 'Cinzel', weight: 900, life: 1800 });
    G.setContext({ icon: 'skybreaker', title: 'Ink Tide', sub: 'Charging', lines: ['Break it or sever it,', 'or ward the party.'] }, 0);
    await wait(900); M.camHome(500); await arSettle(a, 400);
  };

  ENEMY.ink_tide = async function (plan) {
    const a = AR();
    E.audio.stopMusic(300);
    tw(S.scr, { letterbox: 1, dark: 0.35 }, 300);
    M.cam(a.x - 100, a.y - 150, 1.35, 500);
    tw(a, { wRot: -1.3, sq: -0.1, oy: -20 }, 600, 'out');
    await wait(650);
    snd('drone_hit'); snd('rumble');
    const lead = 700;
    const shared = M.defend(plan.hits[0], lead);
    M.cam(E.W / 2 - 60, E.H / 2 - 20, 1.0, lead, 'in');
    // the ink rises as a wave and rolls across the floor toward the party
    tw(a, { wRot: 0.7, sq: 0.1, oy: 0 }, 220, 'in');
    const waves = [];
    for (let k = 0; k < 4; k++) waves.push(S.play('wave_ink', a.x - 120 - k * 30, a.y - 60 + k * 30, { scale: 2.2 + k * 0.2, loop: true, flip: -1, light: { c: 'violet', r: 300, i: 0.7, dy: 60 } }));
    for (const w of waves) tw(w, { x: 220 }, lead + 300, 'in');
    await wait(lead);
    const d = await shared;
    S.flash('#c9a6ff', 0.5, 220); S.impactFrame(80, 0); S.shake(1.2); snd('boom');
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('splash_ink', t.x, t.y + 6, { scale: 1.5, ay: 0.85 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big', spark: 'spark_white' });
      await wait(90);
    }
    await wait(300);
    for (const w of waves) tw(w, { alpha: 0 }, 300).then(() => S.kill(w));
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    tw(a, { glow: 0 }, 600);
    tw(S.scr, { letterbox: 0, dark: 0 }, 600);
    M.camHome(600);
    await arSettle(a, 600);
    G.music();
  };

  ENEMY.unwrite = async function (plan) {
    const a = AR(), h = plan.hits[0], t = A(h.target);
    const ch = M.arChest();
    M.cam((ch.x + t.x) / 2, 440, 1.15, 500);
    snd('bell', { rate: 0.6 }); snd('magic', { rate: 0.6 });
    // the chest book flares; its writing lifts off the page toward the hero, then pulls back
    if (G.book) { G.book.glow = 1.4; tw(G.book, { glow: 0.5 }, 900); }
    tw(a, { sq: -0.08, oy: -10 }, 500, 'out');
    const glyph = S.play('sigil_ink', ch.x, ch.y, { scale: 1.6, loop: true, glow: 1.2, light: { c: 'cyan', r: 360, i: 1 } });
    S.play('pages_burst', ch.x, ch.y, { scale: 1.6 });
    const lead = 1050;     // a late hit: the dodge window comes after the glyph arrives
    const def = M.defend(h, lead);
    await tw(glyph, { x: t.center().x, y: t.center().y }, lead - 200, 'inout');
    await wait(200);
    const d = await def;
    S.kill(glyph);
    S.flash('#d8fbff', 0.35, 160);
    h._res = await land(plan, 0, d, { sfx: 'magic', spark: 'spark_cyan' });
    await wait(400);
    M.camHome(500);
    await arSettle(a, 500);
  };

  // ===================================================================================
  // The Archive's own (Act III group fights). Their moves and names are proposals.
  // ===================================================================================
  const FOE = () => A(G.tgt);
  function foePt(a, key) {
    const r = a.rig, p = r[key] || r.chest;
    return { x: a.x + a.ox + (p[0] - r.foot[0]) * a.sc * a.mir, y: a.y + a.oy - a.air + (p[1] - r.foot[1]) * a.sc };
  }
  const before = (t, d) => ({ x: t.x + d, y: t.y + 4 });      // in front of a hero, on the enemies' side
  async function foeGo(a, x, y, ms, hop) {
    a.trail = true;
    if (hop) tw(a, { air: hop }, ms / 2, 'out').then(() => tw(a, { air: 0 }, ms / 2, 'in'));
    await tw(a, { x, y }, ms, 'inout');
    a.trail = false;
  }
  async function foeHome(a, ms) {
    const h = a.home(); a.trail = true;
    await tw(a, { x: h.x, y: h.y, ox: 0, oy: 0, rot: 0, sq: 0, air: 0, stx: 0 }, ms || 420, 'inout');
    a.trail = false;
  }
  // close-in blows: for each hit a wind-up away from the hero, then the strike on the beat
  async function foeStrikes(plan, a, rhythm, fx, opt) {
    opt = opt || {};
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target), lead = rhythm[i] || 650;
      const def = M.defend(h, lead);
      tw(a, { rot: -0.07, ox: 16, sq: 0.06 }, lead * 0.72, 'out');
      await wait(lead * 0.72);
      snd(opt.sfx || 'slash', { vary: 0.12 });
      tw(a, { rot: 0.1, ox: -28, sq: -0.04 }, lead * 0.28, 'in');
      await wait(lead * 0.28);
      const d = await def, c = t.center();
      S.play(fx, c.x, c.y - 10, { scale: opt.scale || 1.4, flip: i % 2 ? -1 : 1, light: opt.light || { c: 'white', r: 240, i: 0.7 } });
      h._res = await land(plan, i, d, { sfx: opt.hit || 'impact', spark: opt.spark || 'spark_white' });
    }
  }

  // Page Wraith: glides in, two quick swipes of torn paper
  ENEMY.rake = async function (plan) {
    const a = FOE(), t = A(plan.hits[0].target), d = before(t, 150);
    M.cam((a.x + t.x) / 2, 480, 1.06, 450);
    snd('whoosh', { rate: 0.8 });
    S.play('pages_burst', a.center().x, a.center().y, { scale: 1.1 });
    await foeGo(a, d.x, d.y, 420);
    await foeStrikes(plan, a, plan.move.rhythm || [620, 400], 'slash_silver', { scale: 1.5 });
    await wait(220);
    M.camHome(450);
    await foeHome(a, 440);
  };
  // Page Wraith: one page turns edge-on and flies; it comes late
  ENEMY.paper_cut = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target);
    M.cam((a.x + t.x) / 2, 470, 1.04, 450);
    tw(a, { sq: -0.06, oy: -10 }, 400, 'out');
    snd('whoosh', { rate: 1.3, vol: 0.6 });
    const src = foePt(a, 'chest');
    const page = S.play('pages_burst', src.x, src.y, { scale: 0.7, loop: true, glow: 0.6 });
    const lead = 1000, def = M.defend(h, lead);
    await wait(300);
    const c = t.center();
    await tw(page, { x: c.x, y: c.y }, lead - 300, 'in');
    S.kill(page);
    const dd = await def;
    S.play('slash_silver', c.x, c.y, { scale: 1.8, rot: 0.6 });
    h._res = await land(plan, 0, dd, { sfx: 'slash', spark: 'spark_white' });
    await wait(250);
    M.camHome(450);
    await tw(a, { sq: 0, oy: 0 }, 400, 'inout');
  };
  // Ink Hound: crouches, leaps, bites; the ink stays
  ENEMY.bite = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target), d = before(t, 190);
    M.cam((a.x + t.x) / 2, 520, 1.08, 400);
    const lead = 950, def = M.defend(h, lead);
    snd('rumble', { vol: 0.4, rate: 1.6 });
    await tw(a, { sq: 0.16, ox: 14 }, 330, 'out');
    snd('dash', { rate: 0.8 });
    a.sq = -0.12; a.trail = true;
    tw(a, { air: 90 }, 230, 'out').then(() => tw(a, { air: 0 }, 230, 'in'));
    await tw(a, { x: d.x, y: d.y, ox: 0 }, 460, 'inout');
    a.trail = false; a.sq = 0.12; tw(a, { sq: 0 }, 200);
    await wait(Math.max(0, lead - 330 - 460));
    const dd = await def, c = t.center();
    S.play('slash_crimson', c.x, c.y - 10, { scale: 1.3, rot: -0.4 });
    h._res = await land(plan, 0, dd, { sfx: 'slash_heavy', spark: 'spark_crimson' });
    await wait(260);
    M.camHome(450);
    await foeHome(a, 420);
  };
  // Ink Hound: no wind-up at all
  ENEMY.pounce = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target), d = before(t, 180);
    M.cam((a.x + t.x) / 2, 520, 1.06, 300);
    const lead = 560, def = M.defend(h, lead);
    snd('dash');
    a.sq = -0.15; a.trail = true;
    tw(a, { air: 120 }, lead / 2, 'out').then(() => tw(a, { air: 0 }, lead / 2, 'in'));
    await tw(a, { x: d.x, y: d.y }, lead, 'in');
    a.trail = false; a.sq = 0.18; tw(a, { sq: 0 }, 240);
    const dd = await def, c = t.center();
    S.play('impact_ring', c.x, c.y + 20, { scale: 1.6 }); S.play('splash_ink', t.x, t.y, { scale: 1.2, ay: 0.85 });
    S.shake(0.5);
    h._res = await land(plan, 0, dd, { sfx: 'impact_big', spark: 'spark_white' });
    await wait(260);
    M.camHome(450);
    await foeHome(a, 460);
  };
  // Chained Reader: reads from the book; the words fly at all of them at once
  ENEMY.read_aloud = async function (plan) {
    const a = FOE();
    const b = foePt(a, 'book');
    M.cam(800, 480, 0.98, 450);
    snd('magic', { rate: 0.8 }); snd('riser', { vol: 0.5 });
    const glyph = S.play('sigil_ink', b.x, b.y - 10, { scale: 1.2, loop: true, glow: 1.2, light: { c: 'cyan', r: 300, i: 0.9 } });
    tw(a, { sq: -0.05 }, 500, 'out');
    const lead = 1050, def = M.defend(plan.hits[0], lead);
    await wait(450);
    const words = plan.hits.map(h => { const p = S.play('pages_burst', b.x, b.y, { scale: 0.8, loop: true, glow: 0.8 }); const c = A(h.target).center(); tw(p, { x: c.x, y: c.y }, lead - 450, 'in'); return p; });
    await wait(lead - 450);
    words.forEach(S.kill); S.kill(glyph);
    const dd = await def;
    S.flash('#bff4ff', 0.25, 140);
    for (let i = 0; i < plan.hits.length; i++) {
      const c = A(plan.hits[i].target).center();
      S.play('sigil_ink', c.x, c.y, { scale: 0.9, life: 500 });
      plan.hits[i]._res = await land(plan, i, dd, { sfx: 'magic', spark: 'spark_cyan' });
    }
    await wait(300);
    M.camHome(450);
    await tw(a, { sq: 0 }, 300);
  };
  // Chained Reader: the chain whips out and holds
  ENEMY.bind = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target);
    M.cam((a.x + t.x) / 2, 470, 1.02, 450);
    const hand = foePt(a, 'chest');
    tw(a, { rot: -0.05, ox: 10 }, 300, 'out');
    snd('clang', { rate: 0.7, vol: 0.6 }); snd('whoosh', { rate: 0.6 });
    const lead = 820, def = M.defend(h, lead);
    const ch = chainLine(hand.x, hand.y, hand.x + 1, hand.y, 0);
    const t0 = E.t, m = E.fxm.chain_iron;
    while (E.t - t0 < lead) {
      const k = Math.min(1, (E.t - t0) / lead) ** 1.6, c = t.center();
      const ex = hand.x + (c.x - hand.x) * k, ey = hand.y + (c.y - hand.y) * k;
      ch.sx = Math.max(0.05, Math.hypot(ex - hand.x, ey - hand.y) / (m.w * (m.scale || 1) * CHAIN_SC)); ch.rot = Math.atan2(ey - hand.y, ex - hand.x);
      await E.frame();
    }
    const dd = await def;
    h._res = await land(plan, 0, dd, { sfx: 'clang', spark: 'spark_white' });
    await wait(350);
    tw(ch, { alpha: 0 }, 250).then(() => S.kill(ch));
    M.camHome(450);
    await tw(a, { rot: 0, ox: 0 }, 300, 'inout');
  };
  // Bookbound Sentinel: walks in, lifts the great book, brings it down
  ENEMY.shield_slam = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target), d = before(t, 170);
    M.cam((a.x + t.x) / 2, 480, 1.06, 500);
    for (let k = 0; k < 2; k++) { snd('thud', { vol: 0.5 }); S.shake(0.2); await wait(140); }
    await foeGo(a, d.x, d.y, 520);
    const lead = 900, def = M.defend(h, lead);
    snd('riser', { vol: 0.5 });
    await tw(a, { oy: -26, sq: -0.1, rot: -0.06 }, lead * 0.75, 'out');
    tw(a, { oy: 6, sq: 0.14, rot: 0.05 }, lead * 0.25, 'in');
    await wait(lead * 0.25);
    const dd = await def, c = t.center();
    S.play('impact_ring', t.x, t.y, { scale: 2.2, ay: 0.5 }); S.play('shockwave_violet', t.x, t.y + 4, { scale: 1.2, layer: 'back' });
    S.shake(0.8);
    h._res = await land(plan, 0, dd, { sfx: 'impact_big', spark: 'spark_white' });
    await wait(300);
    M.camHome(450);
    await foeHome(a, 560);
  };
  // Bookbound Sentinel: stands over an ally; a pale ward holds round it
  ENEMY.stand_guard = async function (plan) {
    const a = FOE(), w = plan.ward && A(plan.ward);
    snd('clang', { rate: 0.5 }); snd('bell', { vol: 0.4, rate: 0.8 });
    await tw(a, { sq: 0.08, oy: 4 }, 260, 'out');
    if (w) {
      const c = w.center();
      S.play('barrier_cyan', w.x, w.y - 20, { scale: 1.6 * w.sc, ay: 1, life: 900, alpha: 0.9 });
      S.play('pages_burst', c.x, c.y, { scale: 1.2 });
      S.pop('GUARDED', c.x, w.top() - 30, { size: 30, color: '#c9c3d6', font: 'Cinzel', weight: 900 });
    }
    await tw(a, { sq: 0, oy: 0 }, 300, 'inout');
    await wait(400);
  };
  // ===================================================================================
  // Act IV: Varric beside the party, the two-hero combos, the Collector and his court.
  // Their names and moves are proposals (docs/STORY.md).
  // ===================================================================================
  const VG = () => A('varric');
  const partyOf = () => G.st.party.map(id => A(id)).filter((a, i) => a && !G.st.actors[G.st.party[i]].ko);

  // Varric: one low sweep that runs along the stone
  PLAYER.v_severance = async function (plan) {
    const a = VG(), f = varricFront(150);
    M.cam((a.x + f.x) / 2, f.y - 130, 1.1, 380);
    await tw(a, { ox: -16, rot: -0.05, wRot: -1.0 }, 200, 'out');
    await dashTo(a, f.x, f.y, 170);
    tw(a, { wRot: 0.6, rot: 0.06 }, 90, 'in');
    S.play('slash_gold', f.x + 100, f.y - 80, { scale: 1.4, rot: 0.2, light: { c: 'gold', r: 320, i: 0.9 } });
    S.play('wave_gold', f.x + 70, f.y - 30, { scale: 1.1, life: 400 });
    snd('slash_heavy', { vary: 0.1 });
    M.hitVarric(plan, 0, { spark: 'spark_gold', light: 'gold' });
    await wait(220);
    M.camHome(450);
    await goHome(a, 360, true);
  };
  // Varric: four cuts walking forward, the King's Procession as he once walked it
  PLAYER.v_procession = async function (plan) {
    const a = VG(), v = BOSS(), f = varricFront(160);
    M.cam(v.x - 140, v.y - 140, 1.15, 400);
    await tw(a, { ox: -12, wRot: -0.9 }, 180, 'out');
    await dashTo(a, f.x, f.y, 180);
    for (let i = 0; i < plan.hits.length; i++) {
      tw(a, { wRot: i % 2 ? -1.0 : 0.9, rot: i % 2 ? -0.05 : 0.06, x: a.x + 18 }, 90, 'in');
      const p = hitPoint(v);
      S.play(i % 2 ? 'slash_gold' : 'cross_slash', p.x + (i % 2 ? 30 : -20), p.y - 20 + i * 12, { scale: 1.6, rot: i * 0.5, flip: i % 2 ? -1 : 1, light: { c: 'gold', r: 300, i: 0.9 } });
      snd(i % 2 ? 'slash' : 'slash_heavy', { vary: 0.12 });
      M.hitVarric(plan, i, { spark: 'spark_gold', light: 'gold', stop: 50, shake: 0.35 });
      if (G.pendingPhase || G.st.over) break;
      await wait(150);
    }
    await wait(200);
    M.camHome(450);
    await goHome(a, 380, true);
  };
  // Varric: up, and down through it, and up again
  PLAYER.v_cleave = async function (plan) {
    const a = VG(), v = BOSS(), f = varricFront(140);
    M.cam(v.x - 120, v.y - 200, 1.08, 400);
    await tw(a, { sq: 0.12, wRot: -1.3 }, 160, 'out');
    snd('whoosh', { rate: 0.8 }); a.trail = true;
    tw(a, { sq: -0.08 }, 120);
    await tw(a, { x: f.x, y: f.y, air: 170 }, 300, 'out');
    tw(a, { wRot: 1.2 }, 140, 'in');
    await tw(a, { air: 0 }, 140, 'in');
    a.trail = false;
    S.play('slash_crimson', f.x + 100, f.y - 120, { scale: 2, rot: 1.2, light: { c: 'crimson', r: 360, i: 1 } });
    S.play('cracks_gold', v.x, v.y + 6, { scale: 1.2, layer: 'back' });
    snd('slash_heavy'); snd('boom', { vol: 0.5 }); S.shake(0.7);
    M.hitVarric(plan, 0, { spark: 'spark_crimson', light: 'crimson', stop: 110 });
    if (!G.pendingPhase && !G.st.over && plan.hits[1]) {
      await wait(200);
      tw(a, { wRot: -1.2, rot: -0.08 }, 120, 'in');
      S.play('slash_gold', f.x + 100, f.y - 150, { scale: 1.8, rot: -1.1, flip: -1, light: { c: 'gold', r: 320, i: 1 } });
      snd('slash');
      M.hitVarric(plan, 1, { spark: 'spark_gold', light: 'gold' });
    }
    await wait(260);
    M.camHome(450);
    await goHome(a, 380, true);
  };
  // Varric's crown: The King Returns, from his own side of the field this time
  PLAYER.v_king = async function (plan) {
    const a = VG(), v = BOSS();
    await root.Cine.cutIn('varric', 'THE KING RETURNS', B.PARTY.varric.name.toUpperCase() + '  ·  ALL THREE CROWNS', '#ffc04a');
    scr({ letterbox: 1, dark: 0.55 }, 260);
    M.cam(a.x, a.y - 200, 1.2, 400);
    const aura = S.play('flame_aura', a.x, a.y + 10, { scale: 1.2, ay: 1, loop: true, layer: 'back', alpha: 0.85, light: { c: 'gold', r: 380, i: 1 }, follow: () => ({ x: a.x + a.ox, y: a.y + 10 - a.air }) });
    snd('charge'); snd('riser');
    a.glowColor = '#ffc04a'; tw(a, { glow: 0.5 }, 500);
    await tw(a, { air: 260, wRot: -1.6 }, 600, 'out');
    S.kill(aura);
    const p = G.st.group ? { x: v.x, y: v.y } : hitPoint(v);
    M.cam(p.x - 60, p.y - 160, 1.05, 300);
    a.trail = true; snd('whoosh', { rate: 0.7 });
    S.scr.speedAng = 0.6; S.scr.speed = 1;
    await tw(a, { x: v.x - 160, y: v.y + 20, air: 0, wRot: 1.4 }, 260, 'in');
    a.trail = false; S.scr.speed = 0;
    S.flash('#fff3c8', 0.9, 260); S.impactFrame(120, 0); S.shake(1.3);
    S.play('pillar_gold', v.x, v.y + 6, { ay: 1, scale: 1.8, light: { c: 'gold', r: 600, i: 1, floor: v.y } });
    S.play('explosion_gold', v.x - 20, v.y - 80, { scale: 1.6, light: { c: 'gold', r: 520, i: 1 } });
    S.play('cracks_gold', v.x, v.y + 6, { scale: 2.2, layer: 'back' });
    root.Cine.bigWord('CROWN', '#ffc04a', 900);
    M.hitVarric(plan, 0, { spark: 'spark_gold', light: 'gold', sfx: 'impact_big', stop: 220, shake: 1.2 });
    await wait(600);
    tw(a, { glow: 0 }, 500);
    scr({ letterbox: 0, dark: 0 }, 400); M.camHome(500);
    await goHome(a, 450, true);
  };

  // ---- two-hero combos --------------------------------------------------------------
  // Ronan × Lys: her sigil on his blade; two cuts that pass through wards
  PLAYER.sigil_edge = async function (plan) {
    const r = A('ronan'), l = A('lys'), v = BOSS();
    await root.Cine.cutIn('ronan', 'SIGIL EDGE', B.PARTY.ronan.name.toUpperCase() + '  ×  ' + B.PARTY.lys.name.toUpperCase(), '#359ae2', 'lys');
    const t = lysTip(l);
    S.play('sigil_cyan', t.x, t.y, { scale: 1, life: 700, loop: true, light: { c: 'cyan', r: 260, i: 0.9 } });
    snd('magic');
    const bolt = S.play('spark_cyan', t.x, t.y, { scale: 0.8, loop: true, light: { c: 'cyan', r: 200, i: 1 } });
    const rc = r.center();
    await tw(bolt, { x: rc.x, y: rc.y }, 260, 'in'); S.kill(bolt);
    r.glowColor = '#59d4ff'; r.glow = 0.6; r.trailColor = '#59d4ff';
    const f = varricFront(150);
    M.cam((r.x + f.x) / 2, f.y - 130, 1.12, 360);
    await dashTo(r, f.x, f.y, 160);
    for (let i = 0; i < plan.hits.length; i++) {
      tw(r, { wRot: i ? -1.1 : 0.9, rot: i ? -0.06 : 0.08 }, 80, 'in');
      const p = hitPoint(v);
      S.play(i ? 'cross_slash' : 'slash_silver', p.x, p.y - 10, { scale: 2, rot: i ? 0.8 : -0.3, light: { c: 'cyan', r: 340, i: 1 } });
      S.play('lightning_cyan', p.x, p.y - 200, { scale: 0.9 });
      snd(i ? 'slash_heavy' : 'slash'); snd('crack', { vol: 0.5 });
      M.hitVarric(plan, i, { spark: 'spark_cyan', light: 'cyan', stop: 70 });
      if (G.pendingPhase || G.st.over) break;
      await wait(200);
    }
    tw(r, { glow: 0 }, 500); r.trailColor = '#c32f63';
    M.camHome(450);
    await goHome(r, 380, true);
  };
  // Selene × Ronan: a crescent and a blade crossing, four times
  PLAYER.crossing_moons = async function (plan) {
    const se = A('selene'), r = A('ronan'), v = BOSS();
    await root.Cine.cutIn('selene', 'CROSSING MOONS', B.PARTY.selene.name.toUpperCase() + '  ×  ' + B.PARTY.ronan.name.toUpperCase(), '#8a5cf0', 'ronan');
    scr({ letterbox: 1, dark: 0.45 }, 260);
    const p0 = hitPoint(v);
    M.cam(p0.x - 60, p0.y, 1.18, 300);
    const sides = [[-170, 20], [150, -30]];
    for (let i = 0; i < plan.hits.length; i++) {
      const who = i % 2 ? r : se, [dx, dy] = sides[(i >> 1) % 2 ? 1 - (i % 2) : i % 2];
      who.trail = true; snd('dash', { vary: 0.2, vol: 0.6 });
      await tw(who, { x: p0.x + dx, y: v.y + 20 + Math.max(0, dy), air: Math.max(0, -dy) }, 110, 'in');
      who.trail = false; who.sx = dx > 0 ? -1 : 1;
      S.play(i % 2 ? 'cross_crimson' : 'slash_silver', p0.x, p0.y, { scale: 2.2, rot: i * 0.9, light: { c: i % 2 ? 'crimson' : 'violet', r: 320, i: 1 } });
      snd(i % 2 ? 'slash_heavy' : 'slash', { vary: 0.15 });
      if (i === plan.hits.length - 1) S.impactFrame(70, 1);
      M.hitVarric(plan, i, { spark: 'spark_white', light: i % 2 ? 'crimson' : 'violet', stop: 50, shake: 0.4 });
      if (G.pendingPhase || G.st.over) break;
      await wait(90);
    }
    for (const a of [se, r]) { a.sx = 1; a.air = 0; }
    scr({ letterbox: 0, dark: 0 }, 400);
    M.camHome(450);
    goHome(se, 400, true); await goHome(r, 420, true);
  };
  // Lys × Selene: the knife marks it, the sigil answers twice
  PLAYER.silver_echo = async function (plan) {
    const l = A('lys'), se = A('selene'), v = BOSS();
    await root.Cine.cutIn('lys', 'SILVER ECHO', B.PARTY.lys.name.toUpperCase() + '  ×  ' + B.PARTY.selene.name.toUpperCase(), '#a98cff', 'selene');
    const c = se.center(), p = hitPoint(v);
    tw(se, { ox: 8, rot: 0.06 }, 90, 'in');
    const knife = S.play('spark_white', c.x, c.y - 10, { scale: 0.6, loop: true, light: { c: 'violet', r: 200, i: 0.9 } });
    snd('whoosh', { rate: 1.4 });
    await tw(knife, { x: p.x, y: p.y }, 240, 'in'); S.kill(knife);
    snd('ting'); S.play('impact_ring', p.x, p.y, { scale: 2 });
    if (G.markFx) S.kill(G.markFx);
    const vh = v.rig.size[1] * v.sc, ms = G.st.group ? Math.max(1.6, Math.min(4, vh / 95)) : 4;
    G.markFx = S.play('reticle_cyan', 0, 0, { scale: ms, loop: true, layer: 'top', glow: G.st.group ? 0.8 : 1.8, follow: () => hitPoint(v), light: { c: 'violet', r: 50 * ms, i: 0.6 } });
    const t = lysTip(l);
    S.play('sigil_cyan', t.x, t.y, { scale: 1.3, life: 900, loop: true, light: { c: 'cyan', r: 300, i: 1 } });
    snd('magic');
    for (let i = 0; i < plan.hits.length; i++) {
      await wait(i ? 220 : 320);
      S.play('lightning_violet', v.x, v.y - 260, { scale: 1.4, light: { c: 'violet', r: 400, i: 1 } });
      snd('crack'); S.flash('#e6d2ff', 0.3);
      M.hitVarric(plan, i, { spark: 'spark_cyan', light: 'violet' });
      if (G.pendingPhase || G.st.over) break;
    }
    S.pop('MARKED', p.x, p.y - 120, { size: 36, color: '#e6d2ff', font: 'Cinzel', weight: 900 });
    tw(se, { ox: 0, rot: 0 }, 260);
    await wait(500);
  };
  // Baird × Selene: he holds the line (a ward for everyone) while she goes over him
  PLAYER.moonward = async function (plan) {
    const b = A('baird'), se = A('selene'), v = BOSS();
    await root.Cine.cutIn('baird', 'MOONWARD', B.PARTY.baird.name.toUpperCase() + '  ×  ' + B.PARTY.selene.name.toUpperCase(), '#59d4ff', 'selene');
    M.cam(b.x - 80, b.y - 140, 1.12, 380);
    snd('ward'); snd('clang', { rate: 0.6 });
    await tw(b, { sq: 0.1, oy: 6 }, 200, 'out');
    S.play('shockwave_cyan', b.x, b.y, { scale: 1.6, layer: 'back' });
    for (const a of partyOf()) {
      S.play('barrier_cyan', a.x, a.y - 40, { scale: 1.4 * a.sc, life: 1200, ay: 1, alpha: 0.9, light: { c: 'cyan', r: 200, i: 0.5 } });
      S.pop('+' + (plan.act.barrier || 90), a.center().x, a.top() - 10, { size: 26, color: '#8fe6ff' });
    }
    await wait(300);
    const f = varricFront(120);
    se.trail = true; snd('whoosh', { rate: 1.2 });
    M.cam(f.x, f.y - 180, 1.08, 300);
    tw(se, { air: 220 }, 200, 'out').then(() => tw(se, { air: 0 }, 220, 'in'));
    await tw(se, { x: f.x, y: f.y, rot: -0.6 }, 420, 'inout');
    se.trail = false;
    S.play('slash_silver', f.x + 90, f.y - 100, { scale: 2, rot: 1.1, light: { c: 'violet', r: 340, i: 1 } });
    S.play('shockwave_violet', v.x, v.y, { scale: 1.2, layer: 'back' });
    snd('slash_heavy'); S.impactFrame(60, 1);
    M.hitVarric(plan, 0, { spark: 'spark_white', light: 'violet', sfx: 'impact_big', stop: 120, shake: 0.7 });
    await wait(260);
    tw(b, { sq: 0, oy: 0 }, 300);
    M.camHome(450);
    await goHome(se, 400, true);
  };
  // Varric × Selene: the old king and the new moon, three strikes, the last together
  PLAYER.moon_and_crown = async function (plan) {
    const a = VG(), se = A('selene'), v = BOSS();
    await root.Cine.cutIn('varric', 'MOON AND CROWN', B.PARTY.varric.name.toUpperCase() + '  ×  ' + B.PARTY.selene.name.toUpperCase(), '#ffc04a', 'selene');
    scr({ letterbox: 1, dark: 0.45 }, 260);
    const f = varricFront(160), p = hitPoint(v);
    M.cam(p.x - 100, p.y - 40, 1.12, 360);
    dashTo(a, f.x, f.y, 200);
    se.trail = true; snd('whoosh', { rate: 1.2 });
    await tw(se, { x: f.x + 40, y: f.y + 30, air: 180 }, 260, 'out');
    se.trail = false;
    for (let i = 0; i < plan.hits.length; i++) {
      const last = i === plan.hits.length - 1;
      if (i === 0) { tw(a, { wRot: 1.0 }, 90, 'in'); S.play('slash_gold', p.x, p.y, { scale: 2, light: { c: 'gold', r: 320, i: 1 } }); snd('slash_heavy'); }
      else if (i === 1) { tw(se, { air: 0, rot: 0.8 }, 120, 'in'); S.play('slash_silver', p.x, p.y - 40, { scale: 2, rot: 1.2, light: { c: 'violet', r: 320, i: 1 } }); snd('slash'); }
      else {
        tw(a, { wRot: -1.2 }, 90, 'in'); tw(se, { rot: -0.6 }, 90, 'in');
        S.play('cross_slash', p.x, p.y, { scale: 3, light: { c: 'gold', r: 520, i: 1 } });
        S.play('shockwave_gold', p.x, p.y, { scale: 2, layer: 'top' });
        S.flash('#fff3c8', 0.6, 200); S.impactFrame(90, 0); snd('impact_big');
      }
      M.hitVarric(plan, i, { spark: i === 1 ? 'spark_white' : 'spark_gold', light: i === 1 ? 'violet' : 'gold', stop: last ? 160 : 60, shake: last ? 1 : 0.4 });
      if (G.pendingPhase || G.st.over) break;
      await wait(last ? 0 : 200);
    }
    await wait(350);
    se.rot = 0; se.air = 0;
    scr({ letterbox: 0, dark: 0 }, 400);
    M.camHome(450);
    goHome(se, 420, true); await goHome(a, 420, true);
  };

  // ---- the Collector --------------------------------------------------------------------
  const CO = () => A('collector');
  const coPt = p => { const a = CO(), r = a.rig; return { x: a.x + a.ox + (p[0] - r.foot[0]) * a.sc * a.mir, y: a.y + a.oy - a.air + (p[1] - r.foot[1]) * a.sc }; };
  M.coFace = () => coPt(CO().rig.face);
  M.coChest = () => coPt(CO().rig.chest);
  const lampAt = i => coPt(CO().rig.lamps[i % 4]);
  const lampKind = i => CO().rig.lampKinds[i % 4];
  const LAMP_SPARK = { gold: 'spark_gold', cyan: 'spark_cyan', violet: 'spark_white', crimson: 'spark_crimson' };
  async function coLift(a, ms) { snd('whoosh', { rate: 0.6, vol: 0.5 }); await tw(a, { sq: -0.05, oy: -14 }, ms, 'out'); }
  async function coSettle(a, ms) { await tw(a, { rot: 0, sq: 0, ox: 0, oy: 0, air: 0, stx: 0 }, ms || 500, 'inout'); }

  // he glides to one of them and swings two lanterns on their chains
  ENEMY.lantern_lash = async function (plan) {
    const a = CO(), t = A(plan.hits[0].target);
    M.cam((a.x + t.x) / 2, 460, 1.02, 450);
    await coLift(a, 380);
    a.trail = true; snd('dash', { rate: 0.7 });
    await tw(a, { ox: (t.x + 260) - a.x, stx: 0.1 }, 380, 'in');
    tw(a, { stx: 0 }, 200); a.trail = false;
    const rhythm = plan.move.rhythm || [650, 480];
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], tt = A(h.target), lead = rhythm[i] || 600;
      const def = M.defend(h, lead);
      const lp = lampAt(i ? 2 : 0), c = tt.center();
      tw(a, { rot: i ? 0.05 : -0.05, sq: -0.04 }, lead * 0.7, 'out');
      const lamp = S.play(LAMP_SPARK[lampKind(i ? 2 : 0)], lp.x, lp.y, { scale: 1, loop: true, light: { c: lampKind(i ? 2 : 0), r: 220, i: 0.9 } });
      const ch = chainLine(lp.x, lp.y, lp.x + 1, lp.y, 0);
      const t0 = E.t, m = E.fxm.chain_iron;
      while (E.t - t0 < lead) {
        const k = Math.min(1, (E.t - t0) / lead) ** 2, ex = lp.x + (c.x - lp.x) * k, ey = lp.y + (c.y - lp.y) * k - Math.sin(k * Math.PI) * 120;
        lamp.x = ex; lamp.y = ey;
        ch.sx = Math.max(0.05, Math.hypot(ex - lp.x, ey - lp.y) / (m.w * (m.scale || 1) * CHAIN_SC)); ch.rot = Math.atan2(ey - lp.y, ex - lp.x);
        await E.frame();
      }
      snd('slash_heavy'); S.kill(lamp);
      tw(ch, { alpha: 0 }, 200).then(() => S.kill(ch));
      const d = await def;
      S.play('slash_crimson', c.x, c.y - 10, { scale: 1.6, flip: i ? -1 : 1, light: { c: 'crimson', r: 280, i: 0.9 } });
      h._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_crimson' });
    }
    await wait(250);
    M.camHome(500);
    await coSettle(a, 560);
  };
  // every hand at once: four lanterns, four chains, four of them (or one of them four times)
  ENEMY.many_hands = async function (plan) {
    const a = CO();
    M.cam(820, 470, 0.98, 450);
    await coLift(a, 420);
    snd('clang', { rate: 0.6 }); snd('riser', { vol: 0.4 });
    const rhythm = plan.move.rhythm || [700, 420, 900, 380];
    for (let i = 0; i < plan.hits.length; i++) {
      const h = plan.hits[i], t = A(h.target), lead = rhythm[i] || 600;
      const def = M.defend(h, lead);
      const lp = lampAt(i), c = t.center(), kind = lampKind(i);
      const lamp = S.play(LAMP_SPARK[kind], lp.x, lp.y, { scale: 0.9, loop: true, light: { c: kind, r: 200, i: 0.9 } });
      const ch = chainLine(lp.x, lp.y, lp.x + 1, lp.y, 0);
      tw(a, { rot: i % 2 ? 0.04 : -0.04 }, lead * 0.5, 'out');
      const t0 = E.t, m = E.fxm.chain_iron;
      while (E.t - t0 < lead) {
        const k = Math.min(1, (E.t - t0) / lead) ** 1.8, ex = lp.x + (c.x - lp.x) * k, ey = lp.y + (c.y - lp.y) * k - Math.sin(k * Math.PI) * 90;
        lamp.x = ex; lamp.y = ey;
        ch.sx = Math.max(0.05, Math.hypot(ex - lp.x, ey - lp.y) / (m.w * (m.scale || 1) * CHAIN_SC)); ch.rot = Math.atan2(ey - lp.y, ex - lp.x);
        await E.frame();
      }
      S.kill(lamp); tw(ch, { alpha: 0 }, 160).then(() => S.kill(ch));
      snd('impact', { vary: 0.15 });
      const d = await def;
      h._res = await land(plan, i, d, { sfx: 'impact', spark: LAMP_SPARK[kind] });
    }
    await wait(250);
    M.camHome(500);
    await coSettle(a, 500);
  };
  // the price: every lantern raised; what it hits, it takes
  ENEMY.price_of_return = async function (plan) {
    const a = CO(), f = M.coFace();
    M.cam(f.x, f.y + 120, 1.3, 500);
    await coLift(a, 500);
    snd('drone_hit', { vol: 0.6 }); snd('riser', { vol: 0.6 });
    for (let i = 0; i < 4; i++) { const lp = lampAt(i); S.play(LAMP_SPARK[lampKind(i)], lp.x, lp.y, { scale: 1.3, light: { c: lampKind(i), r: 260, i: 1 } }); }
    await wait(350);
    M.cam(E.W / 2 - 60, E.H / 2, 1.0, 500);
    const lead = 1000, shared = M.defend(plan.hits[0], lead);
    const wells = plan.hits.map(h => { const t = A(h.target); return S.play('well_crimson', t.x, t.y - 4, { scale: 0.9, loop: true, layer: 'back', glow: 0.6, light: { c: 'crimson', r: 200, i: 0.7, floor: t.y } }); });
    await wait(lead);
    const d = await shared;
    S.flash('#ff7a9a', 0.35, 160); snd('boom', { vol: 0.6 });
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('pillar_crimson', t.x, t.y + 4, { ay: 1, scale: 0.9, life: 500 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_crimson' });
    }
    await wait(500);
    wells.forEach(w => tw(w, { alpha: 0 }, 300).then(() => S.kill(w)));
    M.camHome(500);
    await coSettle(a, 500);
  };
  // the Collection: the lanterns drink the light (the charge)
  ENEMY.collection = async function () {
    const a = CO(), c = M.coChest();
    M.cam(c.x, c.y + 60, 1.4, 600);
    snd('charge'); snd('riser');
    await tw(a, { sq: -0.08, oy: -20 }, 700, 'out');
    G.chargeFx = [
      S.play('gravity_well', 0, 0, { scale: 1.8, loop: true, glow: 0.8, follow: M.coChest, light: { c: 'crimson', r: 460, i: 1 } }),
      S.play('well_crimson', a.x, a.y - 4, { scale: 2, loop: true, layer: 'back', glow: 0.6, light: { c: 'crimson', r: 380, i: 0.9, floor: a.y } }),
    ];
    for (let i = 0; i < 4; i++) { const lp = lampAt(i); S.play('motes_gold', lp.x, lp.y, { scale: 1.2 }); }
    tw(S.scr, { moon: 0.8 }, 900);
    a.glowColor = '#ff5f97'; tw(a, { glow: 0.25 }, 800);
    S.pop('THE COLLECTION', c.x, c.y - 200, { size: 44, color: '#ff9fbf', font: 'Cinzel', weight: 900, life: 1800 });
    G.setContext({ icon: 'skybreaker', title: 'The Collection', sub: 'Charging', lines: ['Break him before it lands,', 'or dodge it at the very last.'] }, 0);
    await wait(900); M.camHome(500);
  };
  ENEMY.collected = async function (plan) {
    const a = CO(), c = M.coChest();
    E.audio.stopMusic(300);
    tw(S.scr, { letterbox: 1, dark: 0.35 }, 300);
    M.cam(c.x - 120, c.y + 60, 1.25, 500);
    snd('drone_hit'); snd('rumble');
    // it pulls: every hero slides a little toward him
    for (const h of plan.hits) { const t = A(h.target); tw(t, { ox: 40 }, 700, 'in'); }
    await wait(500);
    const lead = 750, shared = M.defend(plan.hits[0], lead);
    M.cam(E.W / 2 - 60, E.H / 2 - 20, 1.0, lead, 'in');
    await wait(lead - 200);
    tw(a, { sq: 0.1, oy: 0 }, 200, 'in');
    await wait(200);
    const d = await shared;
    S.flash('#ff7a9a', 0.6, 240); S.impactFrame(90, 0); S.shake(1.3); snd('boom');
    const waves = [];
    for (let k = 0; k < 3; k++) waves.push(S.play('wave_crimson', a.x - 120 - k * 30, a.y - 60 + k * 30, { scale: 2.2 + k * 0.2, loop: true, flip: -1, light: { c: 'crimson', r: 300, i: 0.7, dy: 60 } }));
    for (const w of waves) tw(w, { x: 200 }, 500, 'in');
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('spark_crimson', t.center().x, t.center().y, { scale: 1.6 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big', spark: 'spark_crimson' });
      tw(t, { ox: 0 }, 400);
      await wait(80);
    }
    await wait(300);
    for (const w of waves) tw(w, { alpha: 0 }, 300).then(() => S.kill(w));
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    tw(a, { glow: 0 }, 600);
    tw(S.scr, { letterbox: 0, dark: 0, moon: G.st.phase === 2 ? 0.45 : 0.2 }, 600);
    M.camHome(600);
    await coSettle(a, 600);
    G.music();
  };
  // on the throne: the Moon itself comes down on one of them, late
  ENEMY.moon_tithe = async function (plan) {
    const a = CO(), h = plan.hits[0], t = A(h.target);
    M.cam(t.x + 60, t.y - 200, 1.12, 500);
    snd('riser', { vol: 0.7 });
    tw(S.scr, { moon: 1 }, 800);
    await coLift(a, 500);
    const lead = 1250, def = M.defend(h, lead);
    const mark = S.play('sigil_gold', t.x, t.y, { scale: 1.6, loop: true, layer: 'back', light: { c: 'crimson', r: 260, i: 0.8, floor: t.y } });
    // it gathers, holds (the false moment), then falls
    await wait(lead - 260);
    snd('whoosh', { rate: 1.3 });
    S.play('beam_crimson', t.x, t.y, { ay: 1, scale: 1.6, life: 500, light: { c: 'crimson', r: 480, i: 1, floor: t.y } });
    await wait(260);
    S.kill(mark);
    const d = await def;
    S.flash('#ff9fbf', 0.5, 200); S.shake(1); snd('boom');
    S.play('shockwave_violet', t.x, t.y, { scale: 1.6, layer: 'back' });
    h._res = await land(plan, 0, d, { sfx: 'impact_big', spark: 'spark_crimson' });
    await wait(400);
    tw(S.scr, { moon: 0.45 }, 800);
    M.camHome(500);
    await coSettle(a, 500);
  };
  // the halo goes out from him in two rings
  ENEMY.halo_of_debts = async function (plan) {
    const a = CO(), f = M.coFace();
    M.cam(E.W / 2 - 40, E.H / 2 - 20, 1.0, 450);
    snd('charge', { vol: 0.6 });
    if (G.halo) { G.halo.glow = 1.4; }
    await coLift(a, 420);
    const n = Math.max(1, ...plan.hits.map(h => h.index + 1));
    for (let k = 0; k < n; k++) {
      const hs = plan.hits.map((h, i) => i).filter(i => plan.hits[i].index === k);
      if (!hs.length) continue;
      const lead = k ? 560 : 800, shared = M.defend(plan.hits[hs[0]], lead);
      const ring = S.play('shockwave_violet', f.x, f.y, { scale: 0.5, loop: true, layer: 'top', light: { c: 'crimson', r: 360, i: 0.9 } });
      tw(ring, { scale: 4, x: 400, y: 560 }, lead, 'in');
      snd('whoosh', { rate: 0.8 + k * 0.2 });
      await wait(lead);
      S.kill(ring);
      const d = await shared;
      for (const i of hs) plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_crimson' });
      if (G.halo) G.halo.glow = 1.2;
    }
    await wait(300);
    M.camHome(500);
    await coSettle(a, 500);
  };

  // ---- the Collector's court ------------------------------------------------------------
  // Lantern Bearer: one heavy swing of the crook
  ENEMY.lantern_swing = async function (plan) {
    const a = FOE(), t = A(plan.hits[0].target), d = before(t, 160);
    M.cam((a.x + t.x) / 2, 480, 1.06, 450);
    await foeGo(a, d.x, d.y, 460);
    await foeStrikes(plan, a, [760], 'slash_crimson', { scale: 1.6, light: { c: 'crimson', r: 280, i: 0.9 }, spark: 'spark_crimson', hit: 'impact' });
    await wait(220);
    M.camHome(450);
    await foeHome(a, 460);
  };
  // Lantern Bearer: the lantern opens and draws a thread out of one of them (it comes late)
  ENEMY.gather = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target), lp = foePt(a, 'lamp');
    M.cam((a.x + t.x) / 2, 460, 1.04, 450);
    snd('magic', { rate: 0.7 });
    tw(a, { sq: -0.06, oy: -8 }, 400, 'out');
    const glow = S.play('spark_crimson', lp.x, lp.y, { scale: 1.3, loop: true, light: { c: 'crimson', r: 260, i: 1 } });
    const lead = 1150, def = M.defend(h, lead);
    const c = t.center();
    const thread = S.play('motes_gold', c.x, c.y, { scale: 1, loop: true, glow: 0.8 });
    await wait(lead - 200);
    tw(thread, { x: lp.x, y: lp.y }, 400, 'in').then(() => S.kill(thread));
    await wait(200);
    const dd = await def;
    S.play('spark_crimson', c.x, c.y, { scale: 1.6 });
    h._res = await land(plan, 0, dd, { sfx: 'magic', spark: 'spark_crimson' });
    await wait(400);
    S.kill(glow);
    M.camHome(450);
    await tw(a, { sq: 0, oy: 0 }, 300, 'inout');
  };
  // Moon Moth: its wings beat once, hard; the gust crosses the whole line
  ENEMY.wing_gust = async function (plan) {
    const a = FOE();
    M.cam(820, 470, 0.98, 450);
    for (let k = 0; k < 2; k++) { snd('whoosh', { rate: 0.7, vol: 0.5 }); await tw(a, { sq: -0.12, air: 20 }, 160, 'out'); await tw(a, { sq: 0.08, air: 0 }, 160, 'in'); }
    const lead = 900, shared = M.defend(plan.hits[0], lead);
    const c = a.center();
    const gust = S.play('wave_cyan', c.x - 80, c.y + 40, { scale: 2, loop: true, flip: -1, light: { c: 'violet', r: 260, i: 0.6 } });
    tw(gust, { x: 260, y: c.y + 120 }, lead, 'in');
    S.play('motes_cyan', c.x, c.y, { scale: 1.6 });
    await wait(lead);
    const d = await shared;
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('motes_cyan', t.center().x, t.center().y, { scale: 1.2 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_white' });
    }
    tw(gust, { alpha: 0 }, 300).then(() => S.kill(gust));
    tw(a, { sq: 0 }, 200);
    await wait(300);
    M.camHome(450);
  };
  // Moon Moth: over one of them, dust falling, then the strike
  ENEMY.moon_dust = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target), d = before(t, 120);
    M.cam((a.x + t.x) / 2, 450, 1.06, 450);
    await foeGo(a, d.x, d.y - 10, 480, 80);
    const dust = S.play('motes_cyan', t.center().x, t.top() - 40, { scale: 1.8, loop: true, light: { c: 'violet', r: 200, i: 0.6 } });
    await foeStrikes(plan, a, [820], 'slash_silver', { scale: 1.4, light: { c: 'violet', r: 260, i: 0.8 }, spark: 'spark_white' });
    S.kill(dust);
    await wait(220);
    M.camHome(450);
    await foeHome(a, 480);
  };
  // Hollow Knight: two cuts of the broken blade
  ENEMY.hollow_cut = async function (plan) {
    const a = FOE(), t = A(plan.hits[0].target), d = before(t, 170);
    M.cam((a.x + t.x) / 2, 480, 1.06, 450);
    for (let k = 0; k < 2; k++) { snd('thud', { vol: 0.4 }); await wait(120); }
    await foeGo(a, d.x, d.y, 480);
    await foeStrikes(plan, a, plan.move.rhythm || [700, 520], 'slash_silver', { scale: 1.6, light: { c: 'cyan', r: 240, i: 0.7 }, spark: 'spark_white', sfx: 'slash_heavy' });
    await wait(220);
    M.camHome(450);
    await foeHome(a, 480);
  };
  // Hollow Knight: draws all the way back and holds, then the thrust (late)
  ENEMY.grave_thrust = async function (plan) {
    const a = FOE(), h = plan.hits[0], t = A(h.target), d = before(t, 210);
    M.cam((a.x + t.x) / 2, 480, 1.08, 450);
    await foeGo(a, d.x, d.y, 460);
    const lead = 1250, def = M.defend(h, lead);
    snd('charge', { vol: 0.5 });
    await tw(a, { ox: 40, rot: -0.08, sq: 0.08 }, lead * 0.55, 'out');
    const p = foePt(a, 'face'); S.play('spark_cyan', p.x, p.y, { scale: 0.8, light: { c: 'cyan', r: 160, i: 0.9 } });
    await wait(lead * 0.3);
    snd('slash_heavy');
    await tw(a, { ox: -60, rot: 0.06, sq: -0.06 }, lead * 0.15, 'in');
    const dd = await def, c = t.center();
    S.play('slash_silver', c.x, c.y, { scale: 2, rot: 0, light: { c: 'cyan', r: 300, i: 0.9 } });
    S.play('impact_ring', c.x, c.y, { scale: 1.6 });
    h._res = await land(plan, 0, dd, { sfx: 'impact_big', spark: 'spark_white' });
    await wait(300);
    M.camHome(450);
    await foeHome(a, 500);
  };
  // Collector's Mask: it weeps and looks at all of them (late)
  ENEMY.mourning_gaze = async function (plan) {
    const a = FOE(), f = foePt(a, 'face');
    M.cam(820, 470, 0.98, 450);
    snd('drone_hit', { vol: 0.5, rate: 1.3 });
    await tw(a, { sq: -0.05, oy: -12 }, 400, 'out');
    const eye = S.play('spark_crimson', f.x, f.y, { scale: 1.1, loop: true, light: { c: 'crimson', r: 240, i: 1 } });
    const lead = 1150, shared = M.defend(plan.hits[0], lead);
    await wait(lead - 220);
    S.play('shockwave_violet', f.x, f.y, { scale: 1.5, layer: 'top' });
    snd('magic', { rate: 0.6 });
    await wait(220);
    S.kill(eye);
    const d = await shared;
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target), c = t.center();
      S.play('sigil_ink', c.x, c.y, { scale: 0.8, life: 500 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_crimson' });
    }
    await wait(300);
    M.camHome(450);
    await tw(a, { sq: 0, oy: 0 }, 300, 'inout');
  };
  // Collector's Mask: its tears mend one of its own
  ENEMY.weep = async function (plan) {
    const a = FOE(), f = foePt(a, 'face');
    snd('heal', { rate: 0.8 });
    await tw(a, { rot: 0.12, oy: 6 }, 380, 'out');
    S.play('splash_cyan', f.x, f.y + 40, { scale: 0.9 });
    const h = plan.heal, t = h && A(h.target);
    if (t) {
      const c = t.center();
      S.play('motes_cyan', c.x, c.y, { scale: 1.8, light: { c: 'cyan', r: 220, i: 0.7 } });
      t.glowColor = '#8fffd8'; t.glow = 0.5; tw(t, { glow: 0 }, 900);
      S.pop('+' + h.amount, c.x, c.y - 40, { color: '#8fffc8', size: 36 });
    }
    await wait(500);
    await tw(a, { rot: 0, oy: 0 }, 300, 'inout');
  };
  // ---- the Unreturned (Act V) ---------------------------------------------------------------
  const UR = () => A('unreturned');
  const urPt = p => { const a = UR(), r = a.rig; return { x: a.x + a.ox + (p[0] - r.foot[0]) * a.sc * a.mir, y: a.y + a.oy - a.air + (p[1] - r.foot[1]) * a.sc }; };
  M.urFace = () => urPt(UR().rig.face);
  M.urChest = () => urPt(UR().rig.chest);
  M.urCrown = () => urPt(UR().rig.crown);
  async function urSettle(a, ms) { await tw(a, { rot: 0, sq: 0, ox: 0, oy: 0, air: 0, wRot: 0 }, ms || 500, 'inout'); }
  const PALE = { slash: 'slash_silver', wave: 'wave_cyan', spark: 'spark_white', light: 'white' };
  // Varric's sweep, in a pale blade; Ronan's five seams, turned on him
  ENEMY.crown_sweep = plan => severance(plan, PALE);
  ENEMY.borrowed_seams = plan => procession(plan, PALE);
  // it says a hero's name, and the world forgets it
  ENEMY.forgotten_name = async function (plan) {
    const a = UR(), h = plan.hits[0], t = A(h.target), f = M.urFace(), c = t.center();
    M.cam((f.x + c.x) / 2, 430, 1.08, 450);
    snd('bell', { vol: 0.7 });
    a.glowColor = '#b49cff'; tw(a, { glow: 0.3, oy: -8 }, 500, 'out');
    S.play('sigil_ink', f.x, f.y, { scale: 0.8, life: 900, light: { c: 'violet', r: 200, i: 0.8 } });
    S.pop(B.PARTY[h.target].name.toUpperCase(), c.x, t.top() - 60, { size: 38, color: '#e6d2ff', font: 'Cinzel', weight: 900, life: 1400 });
    const ring = S.play('sigil_ink', t.x, t.y - 2, { scale: 1.1, loop: true, layer: 'back', glow: 0.6, light: { c: 'violet', r: 220, i: 0.8, floor: t.y } });
    const lead = 1100, def = M.defend(h, lead);
    await wait(lead - 120);
    snd('magic', { rate: 0.7 });
    const d = await def;
    S.play('lightning_violet', c.x, c.y - 160, { scale: 1.4, light: { c: 'violet', r: 340, i: 1 } });
    S.flash('#c9a6ff', 0.35, 160);
    h._res = await land(plan, 0, d, { sfx: 'impact_big', spark: 'spark_white' });
    tw(ring, { alpha: 0 }, 300).then(() => S.kill(ring));
    await wait(350);
    tw(a, { glow: 0 }, 500); M.camHome(500); await urSettle(a, 500);
  };
  // the Last Return: every return there ever was gathers in it (the charge)
  ENEMY.last_return = async function () {
    const a = UR(), c = M.urChest();
    M.cam(c.x, c.y + 60, 1.35, 600);
    snd('charge'); snd('riser');
    await tw(a, { wRot: -2.2, oy: -12 }, 700, 'out');
    G.chargeFx = [
      S.play('gravity_well', 0, 0, { scale: 1.7, loop: true, glow: 0.8, follow: M.urChest, light: { c: 'white', r: 460, i: 0.9 } }),
      S.play('flame_gold', a.x, a.y + 14, { scale: 1.7, ay: 1, loop: true, layer: 'back', alpha: 0.35, glow: 1.2, light: { c: 'gold', r: 420, i: 0.8, floor: a.y } }),
    ];
    for (let i = 0; i < 6; i++) S.play('motes_gold', c.x + (i - 2.5) * 60, c.y + 120 - (i % 2) * 80, { scale: 1.1 });
    tw(S.scr, { moon: 0.7 }, 900);
    a.glowColor = '#fff1c8'; tw(a, { glow: 0.3 }, 800);
    S.pop('THE LAST RETURN', c.x, c.y - 220, { size: 44, color: '#fff1c8', font: 'Cinzel', weight: 900, life: 1800 });
    G.setContext({ icon: 'skybreaker', title: 'The Last Return', sub: 'Charging', lines: ['Break it before it lands,', 'or dodge it at the very last.'] }, 0);
    await wait(900); M.camHome(500);
  };
  ENEMY.returned_all = async function (plan) {
    const a = UR(), c = M.urChest();
    E.audio.stopMusic(300);
    tw(S.scr, { letterbox: 1, dark: 0.35 }, 300);
    M.cam(c.x - 120, c.y + 60, 1.25, 500);
    snd('drone_hit'); snd('rumble');
    const lead = 800, shared = M.defend(plan.hits[0], lead);
    M.cam(E.W / 2 - 60, E.H / 2 - 20, 1.0, lead, 'in');
    tw(a, { wRot: 1.2, oy: 0 }, lead, 'in');
    // a column of light under each of them, then everything comes back at once
    const wells = plan.hits.map(h => { const t = A(h.target); return S.play('sigil_gold', t.x, t.y - 2, { scale: 1.0, loop: true, layer: 'back', glow: 0.8, light: { c: 'gold', r: 200, i: 0.8, floor: t.y } }); });
    await wait(lead);
    const d = await shared;
    S.flash('#fff3c8', 0.7, 260); S.impactFrame(100, 0); S.shake(1.4); snd('boom');
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('pillar_gold', t.x, t.y + 6, { ay: 1, scale: 1.2, light: { c: 'gold', r: 360, i: 1, floor: t.y } });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big', spark: 'spark_gold' });
      await wait(80);
    }
    await wait(350);
    wells.forEach(w => tw(w, { alpha: 0 }, 300).then(() => S.kill(w)));
    if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
    tw(a, { glow: 0 }, 600);
    tw(S.scr, { letterbox: 0, dark: 0, moon: G.st.phase >= 2 ? 0.35 : 0.1 }, 600);
    M.camHome(600);
    await urSettle(a, 600);
    G.music();
  };
  // phase two: the echoes of what the party fought
  ENEMY.echo_tide = async function (plan) {
    const a = UR();
    tw(S.scr, { letterbox: 1, dark: 0.3 }, 300);
    M.cam(a.x - 100, a.y - 150, 1.3, 500);
    tw(a, { wRot: -1.3, oy: -16 }, 600, 'out');
    S.play('sigil_ink', a.x - 40, a.y - 4, { scale: 1.6, life: 1200, layer: 'back', light: { c: 'violet', r: 300, i: 0.8, floor: a.y } });
    await wait(600);
    snd('drone_hit'); snd('rumble');
    const lead = 700, shared = M.defend(plan.hits[0], lead);
    M.cam(E.W / 2 - 60, E.H / 2 - 20, 1.0, lead, 'in');
    tw(a, { wRot: 0.7, oy: 0 }, 220, 'in');
    const waves = [];
    for (let k = 0; k < 3; k++) waves.push(S.play('wave_ink', a.x - 120 - k * 30, a.y - 60 + k * 30, { scale: 2.1 + k * 0.2, loop: true, flip: -1, light: { c: 'violet', r: 300, i: 0.7, dy: 60 } }));
    for (const w of waves) tw(w, { x: 220 }, lead + 300, 'in');
    await wait(lead);
    const d = await shared;
    S.flash('#c9a6ff', 0.45, 220); S.impactFrame(70, 0); S.shake(1.0); snd('boom');
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('splash_ink', t.x, t.y + 6, { scale: 1.4, ay: 0.85 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big', spark: 'spark_white' });
      await wait(80);
    }
    await wait(300);
    for (const w of waves) tw(w, { alpha: 0 }, 300).then(() => S.kill(w));
    tw(S.scr, { letterbox: 0, dark: 0 }, 600);
    M.camHome(600);
    await urSettle(a, 600);
  };
  ENEMY.echo_beam = async function (plan) {
    const a = UR(), h = plan.hits[0], t = A(h.target);
    tw(S.scr, { letterbox: 1, dark: 0.35 }, 300);
    const f0 = M.urFace();
    M.cam(f0.x - 100, f0.y + 40, 1.45, 500);
    a.glowColor = '#ff5f97'; tw(a, { glow: 0.35 }, 500);
    const eye = S.play('spark_crimson', 0, 0, { scale: 1.4, loop: true, follow: M.urFace, light: { c: 'crimson', r: 260, i: 1 } });
    snd('charge', { rate: 1.4 });
    await wait(800);
    const lead = 650, def = M.defend(h, lead);
    M.cam(E.W / 2 - 80, E.H / 2 - 30, 1.0, lead, 'in');
    await wait(lead);
    const d = await def;
    const f = M.urFace(), c = t.center();
    const len = Math.hypot(c.x - f.x, c.y - f.y) + 120;
    const beam = S.play('beam_crimson', f.x, f.y, { ax: 1, ay: 0.5, scale: 1.3, sx: len / (120 * 1.3 * (E.fxm.beam_crimson.scale || 1)), loop: true, layer: 'top', glow: 2,
      rot: Math.atan2(c.y - f.y, c.x - f.x) - Math.PI, light: { c: 'crimson', r: 600, i: 1 } });
    S.flash('#ffd0e4', 0.8, 240); S.impactFrame(80, 0); E.stop(140); snd('boom'); snd('blade_hum', { rate: 0.5 }); S.shake(1.2);
    S.play('spark_crimson', c.x, c.y, { scale: 2 });
    h._res = await land(plan, 0, d, { sfx: 'impact_big', spark: 'spark_crimson' });
    await wait(350);
    tw(beam, { alpha: 0 }, 300).then(() => S.kill(beam)); S.kill(eye);
    tw(a, { glow: 0 }, 600);
    tw(S.scr, { letterbox: 0, dark: 0 }, 600);
    M.camHome(600);
    await urSettle(a, 500);
  };
  ENEMY.echo_price = async function (plan) {
    const a = UR(), cr = M.urCrown();
    M.cam(cr.x, cr.y + 140, 1.25, 500);
    snd('drone_hit', { vol: 0.6 }); snd('riser', { vol: 0.6 });
    await tw(a, { oy: -12 }, 450, 'out');
    for (let i = 0; i < 4; i++) S.play('spark_crimson', cr.x + (i - 1.5) * 40, cr.y - 10, { scale: 1.1, light: { c: 'crimson', r: 220, i: 1 } });
    await wait(300);
    M.cam(E.W / 2 - 60, E.H / 2, 1.0, 500);
    const lead = 1000, shared = M.defend(plan.hits[0], lead);
    const wells = plan.hits.map(h => { const t = A(h.target); return S.play('well_crimson', t.x, t.y - 4, { scale: 0.9, loop: true, layer: 'back', glow: 0.6, light: { c: 'crimson', r: 200, i: 0.7, floor: t.y } }); });
    await wait(lead);
    const d = await shared;
    S.flash('#ff7a9a', 0.35, 160); snd('boom', { vol: 0.6 });
    for (let i = 0; i < plan.hits.length; i++) {
      const t = A(plan.hits[i].target);
      S.play('pillar_crimson', t.x, t.y + 4, { ay: 1, scale: 0.9, life: 500 });
      plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact', spark: 'spark_crimson' });
    }
    await wait(500);
    wells.forEach(w => tw(w, { alpha: 0 }, 300).then(() => S.kill(w)));
    M.camHome(500);
    await urSettle(a, 500);
  };
  // phase three: cracked with Skybreaker's light
  ENEMY.skyfall = async function (plan) {
    const a = UR();
    M.cam(E.W / 2 - 40, E.H / 2 - 60, 0.98, 500);
    snd('riser'); await tw(a, { wRot: -2.3, oy: -14 }, 600, 'out');
    S.play('explosion_gold', a.x - 30, a.top() - 40, { scale: 1.2, light: { c: 'gold', r: 400, i: 1 } });
    const n = plan.hits.length, per = Math.max(1, Math.round(n / 2));
    for (let wv = 0; wv * per < n; wv++) {
      const idx = []; for (let i = wv * per; i < Math.min(n, (wv + 1) * per); i++) idx.push(i);
      const lead = wv ? 650 : 900, shared = M.defend(plan.hits[idx[0]], lead);
      const marks = idx.map(i => { const t = A(plan.hits[i].target); return S.play('sigil_gold', t.x, t.y - 2, { scale: 0.8, loop: true, layer: 'back', glow: 0.6, light: { c: 'gold', r: 160, i: 0.6, floor: t.y } }); });
      snd('whoosh', { rate: 0.6 });
      await wait(lead);
      const d = await shared;
      S.flash('#fff3c8', 0.4, 180); S.shake(1.0); snd('boom');
      marks.forEach(S.kill);
      for (const i of idx) {
        const t = A(plan.hits[i].target);
        S.play('pillar_gold', t.x, t.y + 6, { ay: 1, scale: 1.1, light: { c: 'gold', r: 320, i: 1, floor: t.y } });
        S.play('cracks_gold', t.x, t.y + 4, { scale: 0.9, layer: 'back' });
        plan.hits[i]._res = await land(plan, i, d, { sfx: 'impact_big', spark: 'spark_gold' });
      }
      await wait(200);
    }
    await wait(300);
    M.camHome(500);
    await urSettle(a, 500);
  };
  ENEMY.unmaking = async function (plan) {
    const a = UR(), h = plan.hits[0], t = A(h.target), c = t.center();
    M.cam((a.x + t.x) / 2, 430, 1.1, 450);
    snd('dash', { rate: 0.6 }); a.trail = true; a.trailColor = '#fff1c8';
    await tw(a, { ox: (t.x + 260) - a.x }, 420, 'inout');
    a.trail = false;
    const well = S.play('gravity_well', c.x, c.y, { scale: 1.1, loop: true, glow: 0.8, light: { c: 'white', r: 280, i: 0.9 } });
    tw(a, { wRot: -1.4, rot: 0.04 }, 600, 'out');
    const lead = 1050, def = M.defend(h, lead);
    await wait(lead - 90);
    snd('slash_heavy'); tw(a, { wRot: 0.9, rot: -0.04 }, 90, 'in');
    const d = await def;
    S.play('cross_slash', c.x, c.y, { scale: 1.8, light: { c: 'white', r: 340, i: 1 } });
    S.flash('#ffffff', 0.4, 160); S.impactFrame(80, 0);
    h._res = await land(plan, 0, d, { sfx: 'impact_big', spark: 'spark_white' });
    S.kill(well);
    await wait(350);
    M.camHome(500);
    await urSettle(a, 520);
  };

  // ---- the Skybreaker form (Act V, phase three): any hero can call Skybreaker's light ---------
  M.x = { PLAYER, ENEMY, land, dashTo, goHome, hitPoint, foeGo, foeHome, before, scr, front: varricFront };
  const SKY_COL = { ronan: '#ffc04a', lys: '#ffd27a', baird: '#ffc04a', selene: '#ffe2a0' };
  PLAYER.skybreaker = async function (plan) {
    const a = A(plan.actor), v = BOSS();
    await root.Cine.cutIn(plan.actor, 'SKYBREAKER', B.PARTY[plan.actor].name.toUpperCase() + '  ·  THE SKYBREAKER FORM', SKY_COL[plan.actor] || '#ffc04a');
    scr({ letterbox: 1, dark: 0.5 }, 260);
    M.cam(a.x, a.y - 200, 1.18, 400);
    const aura = S.play('flame_gold', a.x, a.y + 10, { scale: 1.3, ay: 1, loop: true, layer: 'back', alpha: 0.7, light: { c: 'gold', r: 380, i: 1 }, follow: () => ({ x: a.x + a.ox, y: a.y + 10 - a.air }) });
    snd('charge'); snd('riser');
    a.glowColor = '#ffc04a'; tw(a, { glow: 0.55 }, 500);
    await tw(a, { air: 240, wRot: -1.6 }, 600, 'out');
    S.kill(aura);
    const p = hitPoint(v);
    M.cam(p.x - 60, p.y - 160, 1.05, 300);
    a.trail = true; a.trailColor = '#ffc04a'; snd('whoosh', { rate: 0.7 });
    S.scr.speedAng = 0.6; S.scr.speed = 1;
    await tw(a, { x: v.x - 170, y: v.y + 20, air: 0, wRot: 1.4 }, 260, 'in');
    a.trail = false; S.scr.speed = 0;
    S.flash('#fff3c8', 0.9, 260); S.impactFrame(120, 0); S.shake(1.3);
    S.play('pillar_gold', v.x, v.y + 6, { ay: 1, scale: 1.8, light: { c: 'gold', r: 600, i: 1, floor: v.y } });
    S.play('explosion_gold', v.x - 20, v.y - 100, { scale: 1.6, light: { c: 'gold', r: 520, i: 1 } });
    S.play('cracks_gold', v.x, v.y + 6, { scale: 2.0, layer: 'back' });
    root.Cine.bigWord('SKYBREAKER', '#ffc04a', 900);
    for (let i = 0; i < plan.hits.length; i++) M.hitVarric(plan, i, { spark: 'spark_gold', light: 'gold', sfx: 'impact_big', stop: 200, shake: 1.1 });
    await wait(600);
    tw(a, { glow: G.skyform ? 0.18 : 0 }, 500);
    scr({ letterbox: 0, dark: 0 }, 400); M.camHome(500);
    await goHome(a, 450, true);
  };
})(window);
