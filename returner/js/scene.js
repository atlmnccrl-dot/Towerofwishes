/* The battlefield: courtyard plate, ambience, actors (puppets on baked frames),
 * reflections, light, effects, popups and screen-space cinema effects. */
(function (root) {
  'use strict';
  const E = root.E, W = E.W, H = E.H;
  const S = root.Scene = {
    cam: { cx: W / 2, cy: H / 2, z: 1, shake: 0, shakeT: 0, rot: 0 },
    actors: {}, fx: [], pops: [], lights: [], leaves: [], motes: [], rubble: [], props: [],
    scr: { flash: 0, flashColor: '#ffffff', dark: 0, darkColor: '#05040c', letterbox: 0, speed: 0, speedAng: 0, speedRadial: false,
      impact: 0, impactStyle: 0, moon: 0, gold: 0, grade: 0, gradeColor: 'rgba(195,47,99,1)', vignette: 0.55, sepia: 0, mono: 0, uiFade: 1, bars: 0 },
    settings: { flashes: true, shake: 1 },
    floorY: 600,
    // the place: 'courtyard' (Act I) or 'ruins' (Act II). mirror: the ruins are drawn as a mirror image
    // of the logical field, so the fight keeps Act I's layout (party left, boss right) while the
    // screen shows the second reference as painted (the Guardian on the left)
    stage: 'courtyard', mirror: false,
  };

  // ---- actors ---------------------------------------------------------------
  const LIGHTCOL = { gold: [255, 196, 90], crimson: [235, 50, 110], cyan: [70, 210, 255], violet: [150, 100, 255], white: [255, 255, 255], magenta: [230, 100, 220] };
  S.LIGHTCOL = LIGHTCOL;

  function Actor(id, opt) {
    Object.assign(this, {
      id, sheet: opt.sheet, weapon: opt.weapon || null, rig: E.rigs[opt.rig || id], x: 0, y: 0, ox: 0, oy: 0, air: 0, rot: 0, sx: 1, sc: 1,
      wRot: 0, wOx: 0, wOy: 0, alpha: 1, flash: 0, flashColor: '#ffffff', sil: null, trail: false, trailColor: opt.trailColor || '#c32f63',
      hidden: false, fps: opt.fps || 7, phase: Math.random() * 10, ghosts: [], lastGhost: 0, glowColor: null, glow: 0, weaponGlow: opt.weaponGlow || null,
      shadow: opt.shadow || 1, hurt: 0, hx: 0, hy: 0, stx: 0, sq: 0, mir: opt.mir || 1, baseSc: opt.baseSc || 1,
    });
    this.anim = E.anims[this.sheet];
    // a frame-animated unit (assets/units): its sheet holds every pose, weapon included
    if (opt.unit) {
      this.unitName = opt.unit; this.unit = E.units[opt.unit]; this.rig = unitRig(this.unit, opt);
      this.fps = opt.fps || this.unit.fps || 7; this.wPrev = 0; this.wVel = 0; this.smearT = -1e9; this.clip = null; this.down = 0; this.casting = 0; this.guarding = false;
      if (opt.trailColor == null && this.unit.glow) this.trailColor = this.unit.glow;
    }
  }
  // a rig in the puppets' terms (screen pixels), so the choreography's questions (where is its top,
  // its centre, how wide is its shadow, where does a hero stop in front of it) have answers
  function unitRig(u, opt) {
    const k = u.scale, b = u.body, w = b.w * k, h = b.top * k;
    return Object.assign({ unit: true, foot: [w / 2 - b.cx * k, h], size: [w, h], home: opt.home || [0, 0], front: opt.front != null ? opt.front : (u.front != null ? u.front : 46), grip: null },
      u.rigPoints ? unitPoints(u, w / 2 - b.cx * k, h) : null);
  }
  // named points of a unit (face, chest, lamps ...) in the puppet rig's coordinates
  function unitPoints(u, fx, fy) {
    const o = {}, k = u.scale;
    for (const n in u.rigPoints) { const p = u.rigPoints[n]; o[n] = Array.isArray(p[0]) ? p.map(q => [fx + q[0] * k, fy + q[1] * k]) : [fx + p[0] * k, fy + p[1] * k]; }
    return o;
  }
  // swap a unit's sheet (a second phase, another weapon) without moving it
  Actor.prototype.setUnit = function (name) {
    if (!E.units[name]) return;
    const home = this.rig.home, front = this.rig.front;
    this.unitName = name; this.unit = E.units[name]; this.rig = unitRig(this.unit, { home, front });
  };
  // play a clip of the unit's own (cast, block ...): hold > 0 keeps its last frame that long
  Actor.prototype.play = function (name, opt) {
    if (!this.unit || !this.unit.clips[name]) return;
    this.clip = Object.assign({ name, t0: E.t, fps: 9, loop: false }, opt);
  };
  Actor.prototype.stopClip = function () { this.clip = null; };
  function nearest(list, v) { let bi = 0, bd = 1e9; for (let i = 0; i < list.length; i++) { const d = Math.abs(list[i] - v); if (d < bd) { bd = d; bi = i; } } return bi; }
  // which frame of a unit shows now: a clip that was asked for; fallen; hurt; the swing strip, driven
  // by the weapon turn the choreography sets (wRot), with smear frames while it turns fast; casting;
  // dashing; guarding; else the idle loop
  Actor.prototype.unitFrame = function () {
    const u = this.unit, c = u.clips;
    if (this.clip) {
      const cl = this.clip, fr = c[cl.name]; let i = Math.floor((E.t - cl.t0) / 1000 * cl.fps);
      if (cl.loop) return fr[i % fr.length];
      if (i < fr.length || cl.hold == null || E.t - cl.t0 < fr.length / cl.fps * 1000 + cl.hold) return fr[Math.min(fr.length - 1, i)];
      this.clip = null;
    }
    if (this.down && c.down) {
      // the fall, a step at a time: hurt, half-kneel, kneel (a kneel stops there), half-down, down
      if (c.ko && this.downT) {
        const i = Math.floor((E.t - this.downT) / 95), stop = this.down >= 1 ? c.ko.length - 1 : 2;
        return c.ko[Math.min(stop, i)];
      }
      return this.down >= 1 ? c.down[0] : (c.kneel || c.down)[0];
    }
    if (this.hurt > 0.35 && c.hurt) return c.hurt[0];
    if (this.hurt > 0.1 && c.recover) return c.recover[0];
    // on the move: a run cycle paced by the ground covered (a dash with its trail keeps the dash pose)
    if (c.run && Math.abs(this.speed || 0) > 90 && this.air < 2 && !(this.trail && this.stx > 0.05)) return c.run[Math.floor(this.stride / 26) % c.run.length];
    if (c.hold && u.holdRot) {
      const w = this.wRot;
      if (c.swing && E.t - this.smearT < 80) return u.swingRot ? c.swing[nearest(u.swingRot, w)] : w < -0.3 ? c.swing[0] : c.swing[c.swing.length - 1];
      if (Math.abs(w) > 0.1) {
        const i = nearest(u.holdRot, Math.max(-1.3, Math.min(0.9, w)));
        // holdRot runs from the wind-up to the hit; its 0 is the guard, which is the idle loop
        if (u.holdRot[i] !== 0) return c.hold[u.holdRot[i] > 0 ? i - 1 : i];
      }
    }
    if (this.casting && c.cast) { const i = Math.floor((E.t - this.casting) / 110); return c.cast[Math.min(c.cast.length - 1, i < c.cast.length ? i : c.cast.length - 2 + (Math.floor(i / 2) % 2))]; }
    if (this.trail && this.stx > 0.05 && c.dash) return c.dash[0];
    if (this.guarding && c.block) return c.block[0];
    const idle = c.idle; return idle[Math.floor(E.t / 1000 * this.fps + this.phase) % idle.length];
  };
  // homePos: a place of its own (several enemies of one kind share a rig but not a spot)
  Actor.prototype.home = function () { const h = this.homePos || this.rig.home; return { x: h[0], y: h[1] }; };
  Actor.prototype.frame = function () {
    if (this.unit) return this.unitFrame();
    const a = this.anim; const n = a.frames;
    return Math.floor((E.t / 1000 * this.fps + this.phase)) % n;
  };
  Actor.prototype.top = function () { return this.y + this.oy - this.air - this.rig.foot[1] * this.sc; };
  Actor.prototype.center = function () { return { x: this.x + this.ox + (this.rig.size[0] / 2 - this.rig.foot[0]) * this.sc * this.sx * this.mir, y: this.y + this.oy - this.air - this.rig.size[1] * 0.5 * this.sc }; };
  Actor.prototype.weaponTip = function () {
    if (this.unit) {
      const fr = this.unit.frames[this.frame()], k = this.unit.scale * this.sc;
      return { x: this.x + this.ox + fr[6] * k * this.sx * this.mir, y: this.y + this.oy - this.air + fr[7] * k };
    }
    if (!this.weapon) return this.center();
    const r = this.rig, wr = r.weapon;
    const gx = (r.grip[0] - r.foot[0]) * this.sc * this.sx * this.mir, gy = (r.grip[1] - r.foot[1]) * this.sc;
    const tx = (wr.tip[0] - wr.grip[0]) * this.sc, ty = (wr.tip[1] - wr.grip[1]) * this.sc;
    const c = Math.cos(this.wRot + this.rot), s = Math.sin(this.wRot + this.rot);
    return { x: this.x + this.ox + gx + (tx * c - ty * s) * this.sx * this.mir, y: this.y + this.oy - this.air + gy + (tx * s + ty * c) };
  };

  // draw the puppet into ctx with the current transform (foot at origin)
  Actor.prototype.drawPuppet = function (ctx, frame) {
    if (this.unit) {
      const img = E.img['unit_' + this.unitName], fr = this.unit.frames[frame], k = this.unit.scale; if (!img || !fr) return;
      ctx.drawImage(img, fr[0], fr[1], fr[2], fr[3], fr[4] * k, fr[5] * k, fr[2] * k, fr[3] * k);
      return;
    }
    const a = this.anim, r = this.rig, img = E.img['ch_' + this.sheet];
    if (!img) return;
    const pad = a.pad;
    ctx.drawImage(img, frame * a.w, 0, a.w, a.h, -(r.foot[0] + pad), -(r.foot[1] + pad), a.w, a.h);
    if (this.weapon && r.weapon) {
      const wimg = E.img['ch_' + this.weapon]; if (!wimg) return;
      const wr = r.weapon;
      const sc = this.weapon === 'ronan_weapon_skybreaker' ? 1 : 1;
      ctx.save();
      ctx.translate(r.grip[0] - r.foot[0] + this.wOx, r.grip[1] - r.foot[1] + this.wOy);
      ctx.rotate(this.wRot);
      if (this.weapon === 'ronan_weapon_skybreaker') {
        // Skybreaker rescaled for Ronan: grip near the guard, blade along Ronan's sword line
        const g = [206 * 0.62, 45 * 0.62];
        ctx.rotate(-0.42 - 2.62);
        ctx.drawImage(wimg, -g[0], -g[1]);
      } else ctx.drawImage(wimg, -wr.grip[0] * sc, -wr.grip[1] * sc);
      ctx.restore();
    }
  };

  // squash and stretch, about the feet: stx > 0 stretches along the ground (dashes),
  // sq > 0 squashes (landing, anticipation, taking a hit), sq < 0 stretches upward (in the air)
  Actor.prototype.squash = function () {
    const sq = this.sq + 0.12 * this.hurt * this.hurt * this.hurt - Math.min(0.07, this.air / 700);
    return [(1 + this.stx) * (1 + sq * 0.6), (1 - this.stx * 0.45) * (1 - sq)];
  };
  Actor.prototype.transform = function (ctx, reflect) {
    const x = Math.round(this.x + this.ox + this.hx), y = Math.round(this.y + this.oy + this.hy);
    const [kx, ky] = this.squash();
    if (reflect) {
      ctx.translate(x, y + this.air * 0.9);
      ctx.scale(this.sx * this.mir * this.sc * kx, -this.sc * 0.82 * ky);
    } else {
      ctx.translate(x, y - this.air);
      ctx.rotate(this.rot);
      ctx.scale(this.sx * this.mir * this.sc * kx, this.sc * ky);
    }
  };

  // tinted copy of the current frame via the offscreen buffer
  function tinted(actor, frame, color, alpha, ctx, reflect) {
    const o = E.off, oc = E.octx;
    let bw = 520, bh = 520, ox = 260, oy = 400, rx = 0, ry = 0, rw = 520, rh = 520;
    if (actor.unit) {
      // a unit's frame can reach far (a glaive, a swing's trail): a larger buffer, but only the frame's
      // own rectangle is cleared and filled
      const fr = actor.unit.frames[frame], k = actor.unit.scale;
      bw = 1100; bh = 760; ox = 520; oy = 640;
      rx = Math.max(0, ox + fr[4] * k - 2); ry = Math.max(0, oy + fr[5] * k - 2); rw = Math.min(bw - rx, fr[2] * k + 4); rh = Math.min(bh - ry, fr[3] * k + 4);
    }
    if (o.width < bw || o.height < bh) { o.width = Math.max(o.width, bw); o.height = Math.max(o.height, bh); oc.imageSmoothingEnabled = false; }
    oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'source-over'; oc.clearRect(rx, ry, rw, rh);
    oc.translate(ox, oy);
    actor.drawPuppet(oc, frame);
    oc.setTransform(1, 0, 0, 1, 0, 0);
    oc.globalCompositeOperation = 'source-atop'; oc.fillStyle = color; oc.fillRect(rx, ry, rw, rh);
    oc.globalCompositeOperation = 'source-over';
    ctx.save();
    actor.transform(ctx, reflect);
    ctx.globalAlpha = alpha;
    ctx.drawImage(o, rx, ry, rw, rh, rx - ox, ry - oy, rw, rh);
    ctx.restore();
  }

  Actor.prototype.draw = function (ctx, mode) {
    if (this.hidden || this.alpha <= 0) return;
    const f = this.frame();
    // afterimages
    if (mode !== 'reflect') {
      for (const g of this.ghosts) {
        const k = 1 - (E.t - g.t) / 260; if (k <= 0) continue;
        const save = { x: this.x, y: this.y, ox: this.ox, oy: this.oy, air: this.air, rot: this.rot };
        Object.assign(this, g.p);
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        tinted(this, f, this.trailColor, 0.45 * k, ctx, false);
        ctx.restore();
        Object.assign(this, save);
      }
    }
    if (this.sil) { tinted(this, f, this.sil, this.alpha, ctx, mode === 'reflect'); return; }
    ctx.save();
    this.transform(ctx, mode === 'reflect');
    ctx.globalAlpha = this.alpha * (this.fade == null ? 1 : this.fade) * (mode === 'reflect' ? 0.34 : 1);
    this.drawPuppet(ctx, f);
    ctx.restore();
    if (mode === 'reflect') return;
    // light from nearby effects (rim/fill), additive
    let best = null, bi = 0;
    const c = this.center();
    for (const L of S.lights) {
      const d = Math.hypot(L.x - c.x, L.y - c.y); const i = L.i * (L.amb ? 0.2 : 1) * Math.max(0, 1 - d / L.r);
      if (i > bi) { bi = i; best = L; }
    }
    if (best && bi > 0.04 && !(this.fade < 0.9)) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const col = best.c; tinted(this, f, `rgb(${col[0]},${col[1]},${col[2]})`, Math.min(0.55, bi * 0.6), ctx, false);
      ctx.restore();
    }
    if (this.glow > 0 && this.glowColor) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; tinted(this, f, this.glowColor, this.glow, ctx, false); ctx.restore(); }
    // the flash of a blow is short in real time, whatever slow motion or hit-stop is doing
    if (this.flash > 0) {
      if (!this._flR || this.flash > this._fl) this._flR = E.realT;   // a new blow starts it again
      this._fl = this.flash;
      const k = 1 - (E.realT - this._flR) / 150;
      if (k > 0) tinted(this, f, this.flashColor, Math.min(0.7, this.flash) * k, ctx, false);
    } else this._flR = 0;
  };

  Actor.prototype.update = function () {
    if (this.unit) {
      // how fast the weapon turns (radians a second): a quick rising turn is a swing, and shows its trail
      const dt = Math.max(1, E.dt);
      this.wVel = (this.wRot - this.wPrev) / dt * 1000; this.wPrev = this.wRot;
      if (this.wVel > 4) this.smearT = E.t;
      // ground speed (px a second, smoothed) and the stride walked, for the run cycle
      const px = this.x + this.ox, vx = this.lastPx == null ? 0 : (px - this.lastPx) / dt * 1000;
      this.lastPx = px; this.speed = (this.speed || 0) * 0.6 + vx * 0.4; this.stride = (this.stride || 0) + Math.abs(vx) * dt / 1000;
      if (this.down && !this.wasDown) this.downT = E.t;
      if (!this.down) this.downT = 0;
      this.wasDown = !!this.down;
    }
    if (this.depth !== false) this.sc = (this.baseSc || 1) * (1 + (this.y - this.home().y) * 0.0009);
    if (this.trail && E.t - this.lastGhost > 34) {
      this.lastGhost = E.t;
      this.ghosts.push({ t: E.t, p: { x: this.x, y: this.y, ox: this.ox, oy: this.oy, air: this.air, rot: this.rot } });
    }
    while (this.ghosts.length && E.t - this.ghosts[0].t > 260) this.ghosts.shift();
    if (this.flash > 0) this.flash = Math.max(0, this.flash - E.dt / 140);
    if (this.hurt > 0) { this.hurt = Math.max(0, this.hurt - E.dt / 300); this.hx = (Math.random() - 0.5) * 8 * this.hurt; this.hy = 0; }
    else { this.hx = 0; this.hy = 0; }
  };

  // a point on the field to the screen (the HUD's space), through the camera and the mirror
  S.toScreen = function (x, y) {
    const v = S.view || { cx: W / 2, cy: H / 2, z: 1, mirror: S.mirror };
    let sx = W / 2 + (x - v.cx) * v.z; const sy = H / 2 + (y - v.cy) * v.z;
    if (v.mirror) sx = W - sx;
    return { x: sx, y: sy };
  };

  S.addActor = function (id, opt) { const a = new Actor(id, opt); const h = a.home(); a.x = h.x; a.y = h.y; S.actors[id] = a; return a; };

  // ---- effects ----------------------------------------------------------------
  /* Alternates: when an effect plays, about half the time one of these takes its place, so repeated
   * blows don't all look the same. Every alternate is of the same element and role as its original
   * (fx.json `el`; a fire move never shows lightning, a crimson spark never blood); a move of one
   * element varies only in that element (S.elemKey below). An alternate replaces only an effect of
   * the same looping kind, and a play with { exact: true } always shows the original. The alternates come from tools/pack_vfx.py. */
  const ALT = {
    spark_gold: ['imp_star_gold', 'imp_burst_gold'], spark_crimson: ['imp_star_crimson', 'imp_burst_crimson'],
    spark_cyan: ['imp_star_cyan', 'imp_burst_cyan'], spark_white: ['imp_star_white', 'imp_burst_white'], parry_star: ['imp_burst_gold'],
    slash_silver: ['arc_silver', 'rise_silver'], slash_gold: ['arc_gold', 'rise_gold'], slash_crimson: ['arc_crimson', 'rise_crimson'],
    cross_slash: ['xcut_silver'], cross_crimson: ['xcut_crimson'],
    explosion_gold: ['blast_gold', 'blast_gold_b'],
    lightning_cyan: ['bolt_cyan', 'bolt_cyan_b'], lightning_violet: ['bolt_violet', 'bolt_violet_b'],
    smoke: ['dust_burst'],
  };
  S.ALT = ALT;
  // an element's own name for a family effect: the same sheets, alternating only with that element's
  // effects (a fire move's crimson spark may burst as fire; a plain crimson foe's spark never does)
  S.elemKey = function (name, el, alts) {
    const k = name + '~' + el;
    if (!E.fxm[k] && E.fxm[name]) {
      E.fxm[k] = Object.assign({}, E.fxm[name], { el });
      E.img['fx_' + k] = E.img['fx_' + name]; E.img['fxg_' + k] = E.img['fxg_' + name];
      ALT[k] = alts;
    }
    return E.fxm[k] ? k : name;
  };
  S.altOf = function (name, opt) {
    const alts = ALT[name]; if (!alts || (opt && opt.exact) || Math.random() < 0.5) return name;
    const m = E.fxm[name], loop = opt && opt.loop != null ? opt.loop : m.loop;
    const ok = alts.filter(k => E.fxm[k] && E.img['fx_' + k] && !!E.fxm[k].loop === !!loop && E.fxm[k].el === (E.fxm[name].el || E.fxm[k].el));
    return ok.length ? ok[Math.floor(Math.random() * ok.length)] : name;
  };
  S.play = function (name, x, y, opt) {
    opt = opt || {};
    if (!E.fxm[name]) { console.warn('fx?', name); return null; }
    name = S.altOf(name, opt);
    const m = E.fxm[name];
    const inst = Object.assign({ name, m, x, y, t0: E.t, scale: 1, rot: 0, flip: 1, alpha: 1, glow: 1, ax: 0.5, ay: 0.5, loop: m.loop, fps: m.fps,
      layer: 'front', light: null, life: null, follow: null, vx: 0, vy: 0, done: false, tint: null }, opt);
    // a looping sheet played as a passing effect (no loop asked for, nothing to end it) lasts about one round
    if (m.loop && opt.loop == null && opt.life == null && !opt.follow) inst.life = Math.max(450, m.frames / inst.fps * 1000);
    S.fx.push(inst);
    return inst;
  };
  S.kill = function (inst) { if (inst) inst.done = true; };

  function drawFx(ctx, inst) {
    const m = inst.m; const el = E.t - inst.t0;
    let f = Math.floor(el / 1000 * inst.fps);
    if (inst.loop) f = f % m.frames; else if (f >= m.frames) { inst.done = true; return; }
    if (inst.life && el > inst.life) { inst.done = true; return; }
    let x = inst.x, y = inst.y;
    if (inst.follow) { const p = inst.follow(); x = p.x + (inst.fx || 0); y = p.y + (inst.fy || 0); inst.x = x; inst.y = y; }
    const sc = m.scale * inst.scale;
    const w = m.w * sc * (inst.sx || 1), h = m.h * sc;
    const img = E.img['fx_' + inst.name], glow = E.img['fxg_' + inst.name];
    ctx.save();
    ctx.translate(Math.round(x), Math.round(y)); ctx.rotate(inst.rot); ctx.scale(inst.flip, 1);
    let fade = 1;
    if (inst.life) fade = Math.min(1, (inst.life - el) / 250);
    if (inst.fadeIn) fade *= Math.min(1, el / inst.fadeIn);
    ctx.globalAlpha = inst.alpha * fade;
    if (img) ctx.drawImage(img, f * m.w, 0, m.w, m.h, -w * inst.ax, -h * inst.ay, w, h);
    if (glow && inst.glow > 0) {
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = inst.alpha * fade * inst.glow;
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(glow, f * m.w, 0, m.w, m.h, -w * inst.ax, -h * inst.ay, w, h);
      ctx.imageSmoothingEnabled = false;
    }
    ctx.restore();
    if (inst.light) S.lights.push({ x, y: y + (inst.light.dy || 0), r: inst.light.r || 300, i: (inst.light.i || 0.8) * fade * inst.alpha * (inst.loop ? 1 : Math.max(0, 1 - f / m.frames)), c: LIGHTCOL[inst.light.c] || inst.light.c, floor: inst.light.floor });
  }

  // ---- popups (damage numbers, words) -----------------------------------------
  S.pop = function (text, x, y, opt) {
    opt = opt || {};
    // never on top of another: a new number clears an older one away, and sits below a word
    for (const o of S.pops) {
      const t = E.t - o.t0; if (t > o.life - 160 || Math.abs(o.x - x) > 130 || Math.abs(o.y - o.rise * 0.6 - y) > 90) continue;
      if (/^\d+$/.test(o.text) && /^\d+$/.test(String(text))) { if (t > 40) o.life = t + 140; else x += 70; }
      else y = Math.max(y, o.y + (o.size + (opt.size || 40)) * 0.55);
    }
    S.pops.push(Object.assign({ text: String(text), x, y, t0: E.t, life: 1100, size: 40, color: '#fff4f8', stroke: '#1a1026', rise: 70, shake: 0 }, opt));
  };
  function drawPops(ctx) {
    for (let i = S.pops.length - 1; i >= 0; i--) {
      const p = S.pops[i]; const k = (E.t - p.t0) / p.life;
      if (k >= 1) { S.pops.splice(i, 1); continue; }
      const pop = k < 0.12 ? 1 + (1 - k / 0.12) * 0.6 : 1;
      const y = p.y - p.rise * E.EASE.out(Math.min(1, k * 1.4));
      ctx.save();
      ctx.globalAlpha = k > 0.75 ? (1 - k) / 0.25 : 1;
      // a word near the edge of the picture is kept inside it
      ctx.font = `${p.weight || 700} ${p.size}px "${p.font || 'Chakra Petch'}"`;
      let px = p.x; const v = S.view; if (v) { const hw = (W / 2 + E.OX) / v.z - ctx.measureText(p.text).width / 2 - 14; if (hw > 0) px = Math.max(v.cx - hw, Math.min(v.cx + hw, px)); }
      ctx.translate(px + (p.shake ? (Math.random() - 0.5) * p.shake * (1 - k) : 0), y);
      ctx.scale(pop * (S.mirror ? -1 : 1), pop);
      ctx.font = `${p.weight || 700} ${p.size}px "${p.font || 'Chakra Petch'}"`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 7; ctx.strokeStyle = p.stroke; ctx.lineJoin = 'round';
      ctx.strokeText(p.text, 0, 0);
      ctx.fillStyle = p.color; ctx.fillText(p.text, 0, 0);
      ctx.restore();
    }
  }

  // ---- ambience -----------------------------------------------------------------
  const FALLS = [[174, 198, 192, 426], [384, 186, 393, 408], [1566, 120, 1581, 426]];   // the courtyard's three falls (tools/make_plate8a.py)
  function initAmbience() {
    for (let i = 0; i < 20; i++) S.leaves.push(newLeaf(true));
    S.pages = [];
    for (let i = 0; i < 16; i++) S.pages.push({ x: -E.OX + Math.random() * (W + 2 * E.OX), y: Math.random() * 600, vy: 10 + Math.random() * 16, p: Math.random() * 10, wob: 0.6 + Math.random(), sc: Math.random() < 0.3 ? 2.4 : 1.8 });
    for (let i = 0; i < 40; i++) S.motes.push({ x: Math.random() * W, y: 120 + Math.random() * 600, s: Math.random() * 0.4 + 0.2, p: Math.random() * 10 });
  }
  function newLeaf(anywhere) {
    // leaves come from the crimson tree (upper left) and drift right/down
    return { x: anywhere ? -E.OX + Math.random() * (W + 2 * E.OX) : -E.OX - 20 + Math.random() * 600, y: anywhere ? Math.random() * H * 0.8 : 40 + Math.random() * 250,
      vx: 18 + Math.random() * 30, vy: 22 + Math.random() * 26, p: Math.random() * 10, f: Math.random() * 8 | 0, sc: Math.random() < 0.3 ? 2 : 1.5, wob: 1 + Math.random() };
  }
  // the drowned ruins (plate coordinates): the fall inside the great arch, the red banners' glow,
  // mist drifting over the water
  const RUIN_FALLS = [[1089, 190, 1134, 546]];
  const RUIN_GLOWS = [[990, 246, 90], [1230, 246, 90], [294, 414, 70], [1536, 396, 70], [150, 220, 80]];   // the crimson banners (tools/make_plate8b.py)
  function drawRuinsBack(ctx) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    // the cold light through the arches breathes
    const ag = ctx.createRadialGradient(1140, 162, 40, 1140, 162, 520);
    ag.addColorStop(0, `rgba(120,240,230,${0.07 + 0.03 * Math.sin(E.t / 2100) + S.scr.moon * 0.3})`); ag.addColorStop(1, 'rgba(120,240,230,0)');
    ctx.fillStyle = ag; ctx.fillRect(560, -100, 1200, 760);
    for (const [x, y, r] of RUIN_GLOWS) {
      const k = 0.16 + 0.07 * Math.sin(E.t / 900 + x * 0.01) + (Math.random() < 0.01 ? 0.12 : 0);
      const g = ctx.createRadialGradient(x, y, 4, x, y, r);
      g.addColorStop(0, `rgba(255,60,110,${k})`); g.addColorStop(1, 'rgba(255,60,110,0)');
      ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    const wi = E.img.amb_water;
    if (wi) {
      ctx.globalAlpha = 0.28;
      for (const [x0, y0, x1, y1] of RUIN_FALLS) {
        ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, x1 - x0, y1 - y0); ctx.clip();
        const off = (E.t / 11) % (wi.height * 2);
        for (let x = x0; x < x1; x += wi.width * 2) for (let y = y0 - wi.height * 2 + off; y < y1; y += wi.height * 2) ctx.drawImage(wi, x, y, wi.width * 2, wi.height * 2);
        ctx.restore();
      }
    }
    ctx.restore();
    // low mist banks drifting across the water line
    ctx.save();
    for (let i = 0; i < 5; i++) {
      const y = 470 + i * 34, sp = 6 + i * 3, w = 520 + i * 60;
      const x = ((E.t / 1000 * sp + i * 431) % (W + 2 * E.PAD + w)) - E.PAD - w / 2;
      const g = ctx.createRadialGradient(x, y, 10, x, y, w / 2);
      g.addColorStop(0, `rgba(170,215,220,${0.07 + 0.02 * Math.sin(E.t / 1300 + i)})`); g.addColorStop(1, 'rgba(170,215,220,0)');
      ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.18); ctx.translate(-x, -y);
      ctx.fillStyle = g; ctx.fillRect(x - w / 2, y - w / 2, w, w); ctx.restore();
    }
    ctx.restore();
  }
  // the Moonwell Depths: the shaft of moonlight breathes where it meets the floor
  function drawDepthsBack(ctx) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const k = 0.10 + 0.05 * Math.sin(E.t / 1700) + S.scr.moon * 0.3;
    const g = ctx.createRadialGradient(820, 570, 10, 820, 570, 300);
    g.addColorStop(0, `rgba(180,218,214,${k})`); g.addColorStop(1, 'rgba(180,218,214,0)');
    ctx.fillStyle = g; ctx.save(); ctx.translate(820, 570); ctx.scale(1, 0.4); ctx.translate(-820, -570); ctx.fillRect(520, 270, 600, 600); ctx.restore();
    ctx.restore();
  }
  // the Hollow Archive: candles flicker along the shelves, the glowing books breathe, pages drift
  // down out of the dark, a violet haze lies on the floor
  const ARCH_GLOWS = [[1010, 250, 70], [1190, 250, 70]];   // the crimson curtains at the cyan door
  const ARCH_LAMPS = [[150, 192], [378, 336], [654, 222], [876, 360], [1344, 270], [1548, 180]];
  function drawArchiveBack(ctx, dt) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const ag = ctx.createRadialGradient(1100, 300, 40, 1100, 300, 560);
    ag.addColorStop(0, `rgba(80,200,240,${0.05 + 0.025 * Math.sin(E.t / 2300) + S.scr.moon * 0.25})`); ag.addColorStop(1, 'rgba(80,200,240,0)');
    ctx.fillStyle = ag; ctx.fillRect(500, -100, 1300, 800);
    for (const [x, y, r] of ARCH_GLOWS) {
      const k = 0.13 + 0.06 * Math.sin(E.t / 1000 + x * 0.01);
      const g = ctx.createRadialGradient(x, y, 4, x, y, r);
      g.addColorStop(0, `rgba(255,60,110,${k})`); g.addColorStop(1, 'rgba(255,60,110,0)');
      ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    // candlelight: a few warm pools that flicker on their own
    for (let i = 0; i < ARCH_LAMPS.length; i++) {
      const [x, y] = ARCH_LAMPS[i];
      const k = 0.05 + 0.04 * Math.abs(Math.sin(E.t / (170 + i * 23) + i)) + (Math.random() < 0.02 ? 0.04 : 0);
      const g = ctx.createRadialGradient(x, y, 2, x, y, 70);
      g.addColorStop(0, `rgba(255,190,90,${k})`); g.addColorStop(1, 'rgba(255,190,90,0)');
      ctx.fillStyle = g; ctx.fillRect(x - 70, y - 70, 140, 140);
    }
    ctx.restore();
    // pages drifting down
    const pi = E.img.amb_page;
    if (pi) for (const p of S.pages) {
      p.y += p.vy * (dt || 16) / 1000; p.x += Math.sin(E.t / 900 * p.wob + p.p) * 0.4;
      if (p.y > 620) { p.y = -20; p.x = -E.OX + Math.random() * (W + 2 * E.OX); }
      const fr = Math.floor(E.t / 140 + p.p) % 8;
      ctx.globalAlpha = 0.8;
      ctx.drawImage(pi, fr * 10, 0, 10, 8, Math.round(p.x), Math.round(p.y), Math.round(10 * p.sc), Math.round(8 * p.sc));
      ctx.globalAlpha = 1;
    }
    ctx.save();
    for (let i = 0; i < 5; i++) {
      const y = 500 + i * 34, sp = 5 + i * 3, w = 540 + i * 60;
      const x = ((E.t / 1000 * sp + i * 431) % (W + 2 * E.PAD + w)) - E.PAD - w / 2;
      const g = ctx.createRadialGradient(x, y, 10, x, y, w / 2);
      g.addColorStop(0, `rgba(150,130,210,${0.07 + 0.02 * Math.sin(E.t / 1300 + i)})`); g.addColorStop(1, 'rgba(150,130,210,0)');
      ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.18); ctx.translate(-x, -y);
      ctx.fillStyle = g; ctx.fillRect(x - w / 2, y - w / 2, w, w); ctx.restore();
    }
    ctx.restore();
  }
  // the Moon-Throne: the crimson Moon breathes behind the court, pale motes rise through the
  // light, a crimson mist lies on the floor
  function drawThroneBack(ctx) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const mx = 640, my = 300;
    const mg = ctx.createRadialGradient(mx, my, 200, mx, my, 560 + S.scr.moon * 220);
    mg.addColorStop(0, `rgba(255,70,110,${0.09 + 0.04 * Math.sin(E.t / 1900) + S.scr.moon * 0.3})`); mg.addColorStop(1, 'rgba(255,70,110,0)');
    ctx.fillStyle = mg; ctx.fillRect(mx - 800, -100, 1600, 900);
    for (let i = 0; i < 26; i++) {
      const sp = 9 + (i * 7) % 13, x = (i * 211) % (W + 200) - 100 + Math.sin(E.t / 1500 + i) * 14;
      const y = 640 - ((E.t / 1000 * sp + i * 97) % 640);
      const k = 0.35 * Math.min(1, (640 - y) / 120) * Math.min(1, y / 120);
      ctx.fillStyle = i % 3 ? `rgba(255,210,225,${k})` : `rgba(255,120,150,${k})`;
      ctx.fillRect(Math.round(x / 3) * 3, Math.round(y / 3) * 3, 3, 3);
    }
    ctx.restore();
    ctx.save();
    for (let i = 0; i < 5; i++) {
      const y = 500 + i * 34, sp = 5 + i * 3, w = 540 + i * 60;
      const x = ((E.t / 1000 * sp + i * 431) % (W + 2 * E.PAD + w)) - E.PAD - w / 2;
      const g = ctx.createRadialGradient(x, y, 10, x, y, w / 2);
      g.addColorStop(0, `rgba(200,80,120,${0.06 + 0.02 * Math.sin(E.t / 1300 + i)})`); g.addColorStop(1, 'rgba(200,80,120,0)');
      ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.18); ctx.translate(-x, -y);
      ctx.fillStyle = g; ctx.fillRect(x - w / 2, y - w / 2, w, w); ctx.restore();
    }
    ctx.restore();
  }
  // inside the Moon: a pale glow on the drowned horizon, bubbles of light rising from the sea, slow
  // bright bands on the water; once Skybreaker's light breaks through (scr.gold) the glow turns gold
  function drawMoonBack(ctx) {
    const gold = S.scr.gold || 0;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const hx = 760, hy = 420;
    const hg = ctx.createRadialGradient(hx, hy, 120, hx, hy, 700 + S.scr.moon * 260);
    const a0 = 0.08 + 0.03 * Math.sin(E.t / 2300) + S.scr.moon * 0.3;
    hg.addColorStop(0, `rgba(${200 + 55 * gold | 0},${205 + 10 * gold | 0},${235 - 135 * gold | 0},${a0 + gold * 0.08})`);
    hg.addColorStop(1, 'rgba(200,205,235,0)');
    ctx.fillStyle = hg; ctx.fillRect(hx - 900, -100, 1800, 1000);
    for (let i = 0; i < 30; i++) {
      const sp = 7 + (i * 5) % 11, x = (i * 197) % (W + 200) - 100 + Math.sin(E.t / 1700 + i * 1.3) * 18;
      const y = 700 - ((E.t / 1000 * sp + i * 83) % 700);
      const k = 0.32 * Math.min(1, (700 - y) / 140) * Math.min(1, y / 140);
      ctx.fillStyle = (i % 4 === 0 && gold > 0) ? `rgba(255,210,120,${k})` : i % 3 ? `rgba(225,228,245,${k})` : `rgba(190,180,230,${k})`;
      ctx.fillRect(Math.round(x / 3) * 3, Math.round(y / 3) * 3, 3, 3);
    }
    for (let i = 0; i < 6; i++) {
      const y = 470 + i * 26, ph = E.t / (2600 + i * 300) + i * 2.1;
      const x = W / 2 + Math.sin(ph) * 380 - 260 + i * 70, w = 220 + i * 40;
      const g = ctx.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
      const k = 0.05 + 0.03 * Math.sin(ph * 1.7);
      g.addColorStop(0, 'rgba(230,230,255,0)'); g.addColorStop(0.5, `rgba(230,230,255,${k})`); g.addColorStop(1, 'rgba(230,230,255,0)');
      ctx.fillStyle = g; ctx.fillRect(x - w / 2, y, w, 3);
    }
    ctx.restore();
  }
  const MOTE = { emberfall: '255,150,70', marsh: '150,240,255', abbey: '235,240,255', vesper: '255,200,130', steppe: '255,110,110', crown: '230,190,110', isles: '160,245,230', worldsend: '220,210,255', frontier: '255,190,110', jungle: '190,255,150' };
  function drawAmbienceBack(ctx, dt) {
    if (S.stage === 'ruins') return drawRuinsBack(ctx);
    if (S.stage === 'throne') return drawThroneBack(ctx);
    if (S.stage === 'moon') return drawMoonBack(ctx);
    if (S.stage === 'depths') return drawDepthsBack(ctx);
    if (S.stage === 'archive') return drawArchiveBack(ctx, dt);
    if (MOTE[S.stage]) return;   // the five new lands: the picture carries its own light
    // moon breathing glow
    const mx = 1040, my = 64;
    const mg = ctx.createRadialGradient(mx, my, 60, mx, my, 420 + S.scr.moon * 200);
    const a = 0.10 + 0.04 * Math.sin(E.t / 1700) + S.scr.moon * 0.35;
    mg.addColorStop(0, `rgba(255,140,190,${a})`); mg.addColorStop(1, 'rgba(255,120,180,0)');
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = mg; ctx.fillRect(mx - 650, 0, 1300, 520);
    // falling water: baked streak texture scrolled down inside each fall
    const wi = E.img.amb_water;
    if (wi) {
      ctx.globalAlpha = 0.33;
      for (const [x0, y0, x1, y1] of FALLS) {
        ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, x1 - x0, y1 - y0); ctx.clip();
        const off = (E.t / 9) % (wi.height * 2);
        for (let x = x0; x < x1; x += wi.width * 2) for (let y = y0 - wi.height * 2 + off; y < y1; y += wi.height * 2) ctx.drawImage(wi, x, y, wi.width * 2, wi.height * 2);
        ctx.restore();
      }
    }
    ctx.restore();
  }
  function drawLeaves(ctx, dt) {
    if (S.stage !== 'courtyard') return;
    const li = E.img.amb_leaf;
    for (const l of S.leaves) {
      l.x += (l.vx + Math.sin(E.t / 700 * l.wob + l.p) * 26) * dt / 1000;
      l.y += l.vy * dt / 1000;
      if (l.x > W + E.OX + 30 || l.y > H + 30) Object.assign(l, newLeaf(false));
      if (!li) continue;
      const fr = Math.floor(E.t / 120 + l.p) % 8;
      ctx.drawImage(li, fr * 8, 0, 8, 8, Math.round(l.x), Math.round(l.y), Math.round(8 * l.sc), Math.round(8 * l.sc));
    }
  }
  function drawMotes(ctx) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const m of S.motes) {
      const y = (m.y - E.t / 1000 * 8 * m.s) % H; const x = m.x + Math.sin(E.t / 1500 + m.p) * 14;
      const k = 0.35 + 0.35 * Math.sin(E.t / 600 + m.p * 3);
      ctx.fillStyle = MOTE[S.stage] ? `rgba(${MOTE[S.stage]},${k * 0.45})` : S.stage === 'ruins' ? `rgba(140,255,230,${k * 0.5})` : S.stage === 'archive' ? `rgba(255,210,140,${k * 0.45})` : S.stage === 'throne' ? `rgba(255,150,180,${k * 0.45})` : S.stage === 'moon' ? `rgba(225,225,250,${k * 0.45})` : S.stage === 'depths' ? `rgba(150,255,235,${k * 0.4})` : `rgba(150,200,255,${k * 0.6})`;
      ctx.fillRect(Math.round(x), Math.round(y < 0 ? y + H : y), 3, 3);
    }
    ctx.restore();
  }

  // ---- floor light pools (reflected light on the wet stone) --------------------
  function drawFloorLight(ctx) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const L of S.lights) {
      if (L.i < 0.05) continue;
      const fy = L.floor || L.y + 40;
      const r = L.r * 0.8;
      const g = ctx.createRadialGradient(L.x, fy, 0, L.x, fy, r);
      g.addColorStop(0, `rgba(${L.c[0]},${L.c[1]},${L.c[2]},${0.30 * L.i})`); g.addColorStop(1, `rgba(${L.c[0]},${L.c[1]},${L.c[2]},0)`);
      ctx.fillStyle = g;
      ctx.save(); ctx.translate(L.x, fy); ctx.scale(1, 0.32); ctx.translate(-L.x, -fy);
      ctx.fillRect(L.x - r, fy - r, r * 2, r * 2); ctx.restore();
      // tall reflected streak, like the gold sword's reflection in the reference
      const sg = ctx.createLinearGradient(0, fy, 0, fy + r * 0.9);
      sg.addColorStop(0, `rgba(${L.c[0]},${L.c[1]},${L.c[2]},${0.16 * L.i})`); sg.addColorStop(1, `rgba(${L.c[0]},${L.c[1]},${L.c[2]},0)`);
      ctx.fillStyle = sg; ctx.fillRect(L.x - r * 0.18, fy, r * 0.36, r * 0.9);
    }
    ctx.restore();
  }

  // ---- frame ----------------------------------------------------------------------
  S.persistentLights = [];
  S.update = function (dt) {
    for (const a of Object.values(S.actors)) a.update();
    for (const r of S.rubble) {
      r.y += r.vy * dt / 1000; r.rot += r.vr * dt / 1000; r.vy *= 0.995;
      // thrown debris (r.g): falls back, lands, fades
      if (r.g) { r.vy += r.g * dt / 1000; if (r.y >= r.floor && r.vy > 0) { r.y = r.floor; r.vy = 0; r.vr = 0; r.g = 0; r.fade = true; } }
      if (r.fade) r.a -= dt / 1800;
    }
    if (S.rubble.some(r => r.a <= 0)) S.rubble = S.rubble.filter(r => r.a > 0);
    const c = S.cam;
    if (c.shake > 0) c.shake = Math.max(0, c.shake - dt / 260);
    if (c.punch > 0) c.punch = Math.max(0, c.punch - dt / 1000 * 0.35);
    if (S.scr.flash > 0) S.scr.flash = Math.max(0, S.scr.flash - dt / (S.scr.flashDecay || 160));
    if (S.scr.impact > 0) S.scr.impact = Math.max(0, S.scr.impact - dt);
  };

  // a shockwave ring on the floor where a heavy blow lands (drawn flat, with the floor light)
  S.rings = [];
  S.ring = function (x, y, color, size) { if (S.rings.length < 10) S.rings.push({ x, y, c: color || '255,230,190', t: E.t, r: size || 1 }); };
  S.punch = function (amt) { S.cam.punch = Math.max(S.cam.punch || 0, amt); };
  function drawRings(ctx) {
    for (let i = S.rings.length - 1; i >= 0; i--) {
      const g = S.rings[i], k = (E.t - g.t) / 520; if (k >= 1) { S.rings.splice(i, 1); continue; }
      const e = 1 - (1 - k) * (1 - k), rx = (30 + 230 * e) * g.r;
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = `rgba(${g.c},${0.55 * (1 - k)})`; ctx.lineWidth = 6 * (1 - k) + 1;
      ctx.beginPath(); ctx.ellipse(g.x, g.y, rx, rx * 0.26, 0, 0, 6.29); ctx.stroke();
      ctx.strokeStyle = `rgba(${g.c},${0.25 * (1 - k)})`; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(g.x, g.y, rx * 0.62, rx * 0.16, 0, 0, 6.29); ctx.stroke();
      ctx.restore();
    }
  }
  S.shake = function (amt) { S.cam.shake = Math.max(S.cam.shake, amt * S.settings.shake); };
  S.flash = function (color, amt, decay) {
    if (!S.settings.flashes) { amt *= 0.25; }
    S.scr.flash = amt; S.scr.flashColor = color || '#fff'; S.scr.flashDecay = decay || 160;
  };
  // posterised impact frame (black/white/red): turned off at the author's word (2026-12-15: "no
  // impact frame, like it flashing black and white"). Callers stay; it does nothing now.
  S.impactFrame = function () {};

  S.draw = function (ctx, dt) {
    S.lights.length = 0;
    for (const L of S.persistentLights) { const l = L(); if (l) { l.amb = true; S.lights.push(l); } }
    const c = S.cam;
    ctx.save();
    ctx.fillStyle = '#0b0a16'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    if (S.mirror) { ctx.translate(W, 0); ctx.scale(-1, 1); }
    const pk = S.stage && S.stage !== 'courtyard' && E.img['bg_' + S.stage + '_wide'] ? 'bg_' + S.stage : 'bg';
    const plate = E.img[pk + '_wide'], plateN = E.img[pk];
    // camera (clamped to the plate)
    // S.baseZoom brings the camera closer on phones (the large interface); S.baseDy lowers it
    // a little so the fighters, not the sky, fill the frame
    let view = { cx: c.cx + (S.baseDx || 0), cy: c.cy + (S.baseDy || 0), z: Math.max(1, c.z) * (S.baseZoom || 1) };
    if (root.Director) view = root.Director.view(c, view);   // in a fight: js/combat.js frames the fighters
    const z = view.z * (1 + (c.punch || 0));
    // clamp to the widened plate: the view reaches E.OX past the reference on each side
    const hw = (W / 2 + E.OX) / z, hh = H / 2 / z, px = plate ? E.PAD : E.OX;
    const cx = Math.min(W + px - hw, Math.max(hw - px, view.cx)), cy = Math.min(H - hh, Math.max(hh, view.cy));
    const sh = c.shake * 14;
    ctx.translate(W / 2 + (Math.random() - 0.5) * sh, H / 2 + (Math.random() - 0.5) * sh);
    if (c.rot) ctx.rotate(c.rot);
    ctx.scale(z, z); ctx.translate(-cx, -cy);
    S.view = { cx, cy, z, mirror: S.mirror };

    const impact = S.scr.impact > 0;
    if (!impact) {
      // the plate (and its ambience) is painted the right way round: undo the field's mirror
      ctx.save(); if (S.mirror) { ctx.translate(W, 0); ctx.scale(-1, 1); }
      if (plate) ctx.drawImage(plate, -E.PAD, 0); else if (plateN) ctx.drawImage(plateN, 0, 0);
      drawAmbienceBack(ctx, dt);
      if (root.Weather) root.Weather.back(ctx, dt);
      ctx.restore();
      for (const r of S.rubble) drawRubble(ctx, r);
    } else {
      ctx.fillStyle = S.scr.impactStyle === 1 ? '#f4f0ff' : '#06050a'; ctx.fillRect(-E.PAD - 50, -50, W + 2 * E.PAD + 100, H + 100);
    }
    // collect lights from effects before drawing actors (positions known)
    for (const inst of S.fx) if (inst.light && !inst.done) { /* lights pushed while drawing; pre-pass for actors */ }
    const sorted = Object.values(S.actors).sort((a, b) => a.y - b.y);
    if (!impact) {
      drawFloorLight(ctx);
      drawRings(ctx);
      for (const a of sorted) a.draw(ctx, 'reflect');
      for (const a of sorted) drawShadow(ctx, a);
    }
    for (const inst of S.fx) if (inst.layer === 'back' && !impact) drawFx(ctx, inst);
    if (!impact) for (const p of S.props) if (p.back) drawProp(ctx, p);
    if (impact) {
      const col = S.scr.impactStyle === 1 ? '#06050a' : '#f4f0ff';
      for (const a of sorted) { const s0 = a.sil; a.sil = col; a.draw(ctx); a.sil = s0; }
      ctx.save(); ctx.globalCompositeOperation = S.scr.impactStyle === 1 ? 'source-over' : 'lighter';
      for (const inst of S.fx) if (inst.layer !== 'back') drawFx(ctx, inst);
      ctx.restore();
    } else {
      for (const a of sorted) a.draw(ctx);
      for (const inst of S.fx) if (inst.layer === 'front') drawFx(ctx, inst);
      for (const p of S.props) if (!p.back) drawProp(ctx, p);
      for (const inst of S.fx) if (inst.layer === 'top') drawFx(ctx, inst);
      drawMotes(ctx);
      drawLeaves(ctx, dt);
      if (root.Weather) { ctx.save(); if (S.mirror) { ctx.translate(W, 0); ctx.scale(-1, 1); } root.Weather.front(ctx, dt); ctx.restore(); }
    }
    if (S.drawBits) S.drawBits(ctx, dt);
    drawPops(ctx);
    S.fx = S.fx.filter(f => !f.done);
    ctx.restore();

    // ---- screen space -----------------------------------------------------------
    const scr = S.scr;
    if (scr.grade > 0) { ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha = scr.grade; ctx.fillStyle = scr.gradeColor; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); ctx.restore(); }
    if (scr.vignette > 0) {
      const g = ctx.createRadialGradient(W / 2, H * 0.48, H * 0.35, W / 2, H * 0.5, H * 1.0);
      g.addColorStop(0, 'rgba(8,6,20,0)'); g.addColorStop(1, `rgba(8,6,20,${scr.vignette})`);
      ctx.fillStyle = g; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    }
    if (scr.mono > 0) { ctx.save(); ctx.globalCompositeOperation = 'saturation'; ctx.globalAlpha = scr.mono; ctx.fillStyle = '#000'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); ctx.restore(); }
    if (scr.dark > 0) { ctx.fillStyle = scr.darkColor; ctx.globalAlpha = scr.dark; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); ctx.globalAlpha = 1; }
    if (root.Weather) root.Weather.screen(ctx);
    if (scr.speed > 0) drawSpeedLines(ctx, scr);
    if (scr.letterbox > 0) {
      const h = Math.round(scr.letterbox * 92);
      ctx.fillStyle = '#000'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, h); ctx.fillRect(-E.OX, H - h, W + 2 * E.OX, h);
    }
    if (scr.flash > 0) { ctx.globalAlpha = Math.min(1, scr.flash); ctx.fillStyle = scr.flashColor; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H); ctx.globalAlpha = 1; }
  };

  function drawShadow(ctx, a) {
    if (a.hidden || a.alpha <= 0) return;
    const w = a.rig.size[0] * 0.36 * a.sc * a.shadow, k = Math.max(0.25, 1 - a.air / 400);
    ctx.save();
    ctx.globalAlpha = 0.42 * k * a.alpha * (a.fade == null ? 1 : a.fade);
    const g = ctx.createRadialGradient(a.x + a.ox, a.y + a.oy, 0, a.x + a.ox, a.y + a.oy, w);
    g.addColorStop(0, 'rgba(10,6,24,1)'); g.addColorStop(1, 'rgba(10,6,24,0)');
    ctx.translate(a.x + a.ox, a.y + a.oy); ctx.scale(1, 0.22); ctx.translate(-(a.x + a.ox), -(a.y + a.oy));
    ctx.fillStyle = g; ctx.fillRect(a.x + a.ox - w, a.y + a.oy - w, w * 2, w * 2);
    ctx.restore();
  }

  // props: free sprites (spectral blades, the echo), with optional additive glow
  S.prop = function (o) { const p = Object.assign({ x: 0, y: 0, rot: 0, sc: 1, alpha: 1, glow: 0, glowColor: '#ffc04a', ax: 0.5, ay: 0.5, trail: [] }, o); S.props.push(p); return p; };
  S.unprop = function (p) { S.props = S.props.filter(q => q !== p); };
  function drawProp(ctx, p) {
    const img = E.img[p.img]; if (!img || p.alpha <= 0) return;
    const w = img.width * p.sc, h = img.height * p.sc;
    ctx.save(); ctx.translate(Math.round(p.x), Math.round(p.y)); ctx.rotate(p.rot); ctx.scale(p.sx || 1, 1); ctx.globalAlpha = p.alpha;
    ctx.drawImage(img, -w * p.ax, -h * p.ay, w, h);
    if (p.glow > 0) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = p.alpha * p.glow; ctx.drawImage(img, -w * p.ax, -h * p.ay, w, h); }
    ctx.restore();
    if (p.light) S.lights.push({ x: p.x, y: p.y, r: p.lightR || 220, i: (p.lightI || 0.5) * p.alpha, c: LIGHTCOL[p.lightC || 'gold'] });
  }

  function drawRubble(ctx, r) {
    const img = E.img['rubble_' + r.k]; if (!img) return;
    ctx.save(); ctx.translate(Math.round(r.x), Math.round(r.y)); ctx.rotate(r.rot); ctx.globalAlpha = r.a;
    ctx.drawImage(img, -img.width * r.s / 2, -img.height * r.s / 2, img.width * r.s, img.height * r.s);
    if (r.glow) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = r.glow; ctx.fillStyle = 'rgba(255,190,90,0.0)'; }
    ctx.restore();
  }

  function drawSpeedLines(ctx, scr) {
    ctx.save();
    ctx.globalAlpha = Math.min(1, scr.speed);
    const seed = Math.floor(E.t / 40);
    let r = seed * 9301 + 49297;
    const rnd = () => ((r = (r * 9301 + 49297) % 233280) / 233280);
    ctx.fillStyle = scr.speedColor || 'rgba(255,255,255,0.85)';
    if (scr.speedRadial) {
      const cx = scr.speedX || W / 2, cy = scr.speedY || H / 2;
      for (let i = 0; i < 90; i++) {
        const a = rnd() * Math.PI * 2, r0 = 260 + rnd() * 260, r1 = r0 + 300 + rnd() * 500, w = 1 + rnd() * 3;
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(a);
        ctx.beginPath(); ctx.moveTo(r0, -w * 0.2); ctx.lineTo(r1, -w); ctx.lineTo(r1, w); ctx.lineTo(r0, w * 0.2); ctx.fill();
        ctx.restore();
      }
    } else {
      ctx.translate(W / 2, H / 2); ctx.rotate(scr.speedAng || 0);
      for (let i = 0; i < 60; i++) {
        const y = (rnd() - 0.5) * H * 1.6, x = (rnd() - 0.5) * W * 1.4, len = 200 + rnd() * 600, h = rnd() < 0.2 ? 4 : 2;
        ctx.fillRect(x, Math.round(y / 3) * 3, len, h);
      }
    }
    ctx.restore();
  }

  S.init = function () { initAmbience(); };
  S.Actor = Actor;
})(window);
