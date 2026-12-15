/* Signature techniques: every role's ultimate is staged as its own scene (moves2.js stages the rest).
 *   blade    — blinks round the foe, cutting from every side, and the cuts land together
 *   vanguard — leaps out of the frame and comes down like a falling star
 *   seer     — rises on light; a sigil opens under each foe and a pillar falls through it
 *   shade    — is gone; the blows come out of the dark; it stands behind the foe as it falls
 *   ranger   — looses one arrow at the sky; a rain of light comes back down
 *   warden   — (a support technique) raises a dome of light over the whole party first
 * Each lands every hit of the plan exactly once (M.hitVarric), as the generic scenes do. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, M = root.Moves, X = M.x;
  let G; const bind0 = M.bind; M.bind = g => { G = g; bind0(g); };
  const A = id => S.actors[id];
  const snd = (n, o) => E.audio.play(n, o);
  const wait = ms => E.wait(ms);
  const tw = (o, p, ms, e) => E.tween(o, p, ms, e);
  const targetOf = (plan, i) => A(plan.hits[i] && plan.hits[i].target) || M.BOSS();

  // land the plan's hits: fx(t, i, last) dresses each one; a sweep lands once on every foe
  async function landAll(plan, h, fx, gap) {
    if (plan.sweep) {
      const fs = h.liveFoes(); fs.forEach((t, i) => fx(t, i, true));
      M.hitVarric(plan, 0, h.hitOpt(true)); return;
    }
    const n = plan.hits.length;
    for (let i = 0; i < n; i++) {
      const t = targetOf(plan, i), last = i === n - 1;
      fx(t, i, last);
      M.hitVarric(plan, i, h.hitOpt(last));
      if (!last) await wait(gap);
    }
  }

  const SIG = M.SIGNATURE = {};

  SIG.blade = async function (plan, a, F, h) {
    const v = M.BOSS(), f = X.front(150), n = plan.sweep ? 4 : Math.max(3, plan.hits.length);
    M.cam(v.x - 60, 520, 1.22, 320);
    await h.wind(a, 160);
    await X.dashTo(a, f.x, f.y, 120);
    // the blink: a cut from every side, too fast to follow
    const c = v.center();
    for (let i = 0; i < n; i++) {
      const side = i % 2 ? 1 : -1, ang = (i * 2.1) % 3.14 - 1.57;
      a.alpha = 0.25; await wait(30);
      a.x = v.x + side * (130 + (v.rig.front || 0) * v.sc * 0.5); a.sx = side > 0 ? -1 : 1; a.alpha = 1; a.trail = true;
      h.cut(a); snd('slash', { vary: 0.2, rate: 1.2 });
      S.play(F.slash, c.x, c.y - 20 + (i % 3 - 1) * 30, { scale: 1.2, rot: ang, flip: side, light: h.light(F, 240, 0.7) });
      await wait(75);
    }
    // stillness, then every cut lands at once
    a.sx = -1; a.trail = false; await tw(a, { wRot: 0.9 }, 120, 'out');
    S.punch(0.05); await wait(260);
    snd('slash_heavy');
    await landAll(plan, h, (t, i, last) => { const tc = t.center(); S.play(last ? F.cross : F.slash, tc.x, tc.y, { scale: last ? 2 : 1.3, rot: i * 0.7, light: h.light(F, 380, 1) }); if (last) S.ring(t.x, t.y, '255,240,220', 1.2); }, 70);
    await wait(260);
    a.sx = 1; M.camHome(420); h.rest(a, 260); await X.goHome(a, 360, true);
  };

  SIG.vanguard = async function (plan, a, F, h) {
    const v = M.BOSS(), f = X.front(170);
    M.cam((a.x + v.x) / 2, 500, 1.05, 340);
    await X.dashTo(a, f.x, f.y, 200);
    // crouch, then up out of the frame
    a.sq = 0.2; await tw(a, { sq: 0.25 }, 140, 'out');
    snd('whoosh', { rate: 0.7 }); a.trail = true;
    a.sq = -0.15; await tw(a, { air: 620, sq: 0 }, 300, 'out');
    M.cam(v.x - 40, 470, 1.0, 260);
    await wait(320);
    // the fall: a streak of its own light
    a.glowColor = F.hex; a.glow = 0.8; tw(a, { wRot: -1.25 }, 120);
    await tw(a, { air: 0, x: v.x - (v.rig.front || 0) * v.sc - 60 }, 170, 'in');
    a.trail = false; a.sq = 0.3; tw(a, { sq: 0, wRot: 0.8 }, 240, 'out');
    S.shake(1); S.punch(0.08); snd('impact_big'); snd('boom', { vol: 0.7 });
    S.play(F.wave, a.x + 60, a.y - 40, { scale: 2.2, light: h.light(F, 520, 1) });
    S.play('smoke', a.x + 40, a.y - 10, { scale: 2.4 });
    S.ring(a.x + 60, a.y, '255,230,190', 2); setTimeout(() => S.ring(a.x + 60, a.y, '255,230,190', 1.3), 140);
    await landAll(plan, h, (t, i, last) => { const tc = t.center(); S.play(F.spark, tc.x, tc.y, { scale: 1.6 }); if (last) S.play(F.big, tc.x, tc.y, { scale: 1.3, light: h.light(F, 420, 1) }); }, 60);
    tw(a, { glow: 0 }, 600);
    await wait(380);
    M.camHome(420); h.rest(a, 260); await X.goHome(a, 380, true);
  };

  SIG.seer = async function (plan, a, F, h) {
    M.cam(E.W / 2 + 80, 500, 0.98, 400);
    a.casting = E.t; a.glowColor = F.hex;
    tw(a, { air: 56, glow: 0.6 }, 500, 'out');
    const tip = h.tipOf(a);
    const own = S.play(F.sigil, a.x, a.y - 4, { scale: 2.4, layer: 'back', loop: true, life: 3000, light: { c: F.c, r: 360, i: 0.9, floor: a.y } });
    snd('magic', { rate: 0.8 }); await wait(420);
    // a sigil under every foe it will strike
    const ts = plan.sweep ? h.liveFoes() : [...new Set(plan.hits.map(x => x.target))].map(A).filter(Boolean);
    for (const t of ts) { S.play(F.sigil, t.x, t.y, { scale: 2.6, layer: 'back', life: 1500, light: { c: F.c, r: 340, i: 0.9, floor: t.y } }); snd('ward', { rate: 1.3, vol: 0.5 }); await wait(90); }
    S.play(F.motes, tip.x, tip.y, { scale: 1.8 });
    await wait(340);
    S.flash(F.hex, 0.35, 180); snd('crack');
    await landAll(plan, h, (t, i, last) => {
      S.play(F.pillar, t.x, F.pillar.startsWith('lightning') ? t.y - 280 : t.y + 6, { ay: F.pillar.startsWith('lightning') ? 0.5 : 1, scale: 1.6, light: h.light(F, 460, 1) });
      S.ring(t.x, t.y, '230,230,255', last ? 1.4 : 0.8);
    }, 120);
    await wait(420); S.kill(own);
    a.casting = 0; tw(a, { air: 0, glow: 0 }, 400, 'inout');
    M.camHome(420); await wait(300);
  };

  SIG.shade = async function (plan, a, F, h) {
    const v = M.BOSS();
    M.cam(v.x - 40, 520, 1.18, 320);
    // gone: a puff of its own light where it stood
    S.play('smoke', a.x, a.y - 30, { scale: 1.4 }); S.play(F.motes, a.x, a.y - 60, { scale: 1.4 });
    snd('whoosh', { rate: 1.5 });
    await tw(a, { alpha: 0 }, 120);
    X.scr({ dark: 0.6 }, 200);
    await wait(240);
    // the blows from the dark
    await landAll(plan, h, (t, i, last) => {
      const tc = t.center();
      S.play(F.slash, tc.x + (Math.random() - 0.5) * 60, tc.y + (Math.random() - 0.5) * 60, { scale: last ? 1.8 : 1.2, rot: Math.random() * 3 - 1.5, flip: i % 2 ? -1 : 1, light: h.light(F, 260, 0.9) });
      snd('slash', { vary: 0.25, rate: 1.3 });
    }, 110);
    // and there it stands, behind the foe, back turned
    a.x = v.x + 140 + (v.rig.front || 0) * v.sc * 0.4; a.sx = -1; a.wRot = 0.8;
    S.play('smoke', a.x, a.y - 30, { scale: 1.2 });
    await tw(a, { alpha: 1 }, 160);
    X.scr({ dark: 0 }, 300);
    S.punch(0.04); await wait(420);
    await tw(a, { alpha: 0 }, 120);
    const hm = a.home(); a.x = hm.x; a.sx = 1; a.wRot = 0;
    M.camHome(420);
    await tw(a, { alpha: 1 }, 200);
  };

  SIG.ranger = async function (plan, a, F, h) {
    M.cam(E.W / 2 + 60, 470, 0.98, 360);
    // a hop back, and one arrow straight up
    await tw(a, { ox: -60, air: 30 }, 160, 'out'); tw(a, { air: 0 }, 160, 'in');
    a.casting = E.t; await wait(180);
    const tip = h.tipOf(a); snd('whoosh', { rate: 1.6 });
    await h.bolt(F, tip, { x: tip.x + 120, y: -80 }, 260, 0.9);
    await wait(320);
    // the rain: a lattice of light coming back down on every target
    const ts = plan.sweep ? h.liveFoes() : [...new Set(plan.hits.map(x => x.target))].map(A).filter(Boolean);
    for (let k = 0; k < 14; k++) {
      const t = ts[k % ts.length]; if (!t) break;
      const tx = t.x + (Math.random() - 0.5) * 220, ty = t.y - Math.random() * 30;
      h.bolt(F, { x: tx - 90, y: -60 }, { x: tx, y: ty }, 220 + Math.random() * 80, 0.5).then(() => { S.play(F.spark, tx, ty - 10, { scale: 0.8 }); if (k % 3 === 0) snd('impact', { vol: 0.35, vary: 0.3 }); });
      await wait(40);
    }
    await wait(160);
    await landAll(plan, h, (t, i, last) => { const tc = t.center(); S.play('impact_ring', tc.x, tc.y, { scale: last ? 2 : 1.3 }); if (last) S.ring(t.x, t.y, '255,235,200', 1.3); }, 80);
    a.casting = 0;
    await wait(300);
    M.camHome(420); await tw(a, { ox: 0 }, 300, 'inout');
  };

  // a warden's technique holds up the whole party: a dome of light first, then the support scene
  SIG.dome = async function (plan, a, F) {
    const role = root.Battle.PARTY[plan.actor] && root.Battle.PARTY[plan.actor].unitRole;
    if (role !== 'warden' && role !== 'seer') return;
    const st = G.st, ps = st.party.map(A).filter(Boolean);
    M.cam(a.x + 160, 540, 1.0, 360);
    a.casting = E.t; a.glowColor = F.hex; tw(a, { glow: 0.6, air: 30 }, 400, 'out');
    snd('ward', { rate: 0.8 });
    const xs = ps.map(p => p.x), mid = (Math.min(...xs) + Math.max(...xs)) / 2, y = Math.max(...ps.map(p => p.y));
    S.play(F.sigil, mid, y, { scale: 4.2, layer: 'back', life: 1800, light: { c: F.c, r: 620, i: 1, floor: y } });
    S.ring(mid, y, '210,240,255', 2.2);
    await wait(380);
    for (const p of ps) { S.play('pillar_gold', p.x, p.y + 6, { ay: 1, scale: 1.1, light: { c: 'gold', r: 300, i: 0.9 } }); await wait(70); }
    S.flash(F.hex, 0.25, 200);
    await wait(260);
    tw(a, { glow: 0, air: 0 }, 400);
  };
})(window);
