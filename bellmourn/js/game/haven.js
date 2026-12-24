// A shrine on the route: the solitary Haven. The warden walks in out of the rain, alone, to the bell's
// forge-flame (world/haven.js builds the place), kneels, and the ShrineScreen opens beside them: one free choice,
// REST (health and a tonic) or GROW (one element gains a level). The flame, the sound and the warden answer it;
// LEAVE and they rise and walk out into the rain, back to the route map. No other wardens are here: the Haven is a
// lonely place, and a still one: its light swells and sinks slowly, nothing in it flashes.
// It changes as the seven doors open: once Athoth has fallen, a few of the people the register had filed sit by the
// fire, and each can be read by name.
import * as THREE from '../../vendor/three.module.min.js';
import { COL } from '../engine/ui.js';
import { puppet } from './cutscene.js';
import { FILED } from './athoth.js';
import { authorityBeaten } from './firmament.js';
import { RES } from './boons.js';

const WALK = 1.75;             // m/s, walking in and out
const KNEEL = 0.6, RISE = 0.7; // the clips' lengths (anims.js)
const TAU = Math.PI * 2;
const ease = (k) => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); };
const angTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
const turnTo = (a, b, max) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return a + Math.max(-max, Math.min(max, d)); };
const ACT_SUP = { 1: 'A SHRINE IN THE CITY', 2: 'A SHRINE BEYOND THE WALLS', 3: 'A SHRINE ON THE WHEEL' }; // PROPOSAL

// the freed: plain clothes, no blade, their hoods down (PROPOSAL)
const FREED = [
  { x: -2.95, z: -0.2, tunic: 0xa08058, cloak: 0xb0764a, hair: 0x7a4a2c },
  { x: -1.7, z: -3.25, tunic: 0x8a987a, cloak: 0x829a78, hair: 0xc8b8a0 },
  { x: 0.15, z: -1.0, tunic: 0x9a7c90, cloak: 0xa87894, hair: 0xa85a34 },
];
const freedLook = (F) => ({ eyes: null, cloak: true, colors: { skin: 0xd8b090, hair: F.hair, tunic: F.tunic, pants: 0x6a5c54, boots: 0x4a3a30, cloak: F.cloak, cloakDark: 0x6a5648, glove: 0x8a6a54, trim: 0x8a7650 } });

export class Haven {
  // opts: resume (start already kneeling), act (for the card), onLeave (called once the warden has walked out)
  constructor(game, L, opts = {}) {
    this.g = game; this.L = L; this.D = L.def; this.fire = L.fire; this.onLeave = opts.onLeave; this.act = opts.act || 1;
    this.t = 0; this.phaseT = 0; this.menuK = 0; this.closeT = 0; this.emberT = 0; this.handFx = 0; this.cardT = opts.resume ? 9 : 0;
    this.fireSrc = game.atmos.sources.find((s) => s.tag === 'havenFire'); this.fireBase = this.fireSrc ? this.fireSrc.intensity : 0;
    if (this.fireSrc) this.fireSrc.flicker = 0.05; game.atmos.lightning = false; // a quiet flame, and no lightning over the one place of rest
    this.sw = null; this.driftT = 0; this.driftN = 0; this.driftCol = null;
    const D = this.D; const w = game.world;
    if (opts.resume) {
      const h = w.spawnHero(D.kneel.x, D.kneel.z, { ...game.heroStats(), face: angTo(D.kneel, D.fire) });
      this.pose(h, 'rest'); this.phase = 'rest'; this.closeT = 2.5; this.menuK = 0.01;
    } else {
      const p0 = D.enter[0]; const h = w.spawnHero(p0.x, p0.z, { ...game.heroStats(), face: angTo(p0, D.enter[1]) });
      this.pose(h, 'walk'); this.phase = 'arrive'; this.path = [...D.enter.slice(1), D.kneel];
    }
    this.panel = null; this.folk = [];
    if (authorityBeaten(game.meta, 'athoth')) {
      const n0 = ((game.run && game.run.seed) >>> 0) + ((game.run && game.run.depth) | 0) * 5;
      FREED.forEach((F, i) => {
        const name = FILED[(n0 + i * 5) % FILED.length]; const e = puppet(game, 'freed' + i, { look: freedLook(F), name, scale: name === 'A CHILD' ? 0.7 : 1 });
        e.tintHex = F.cloak; e.x = F.x; e.z = F.z; e.face = angTo(e, D.fire); e.anim = i === 1 ? 'idle' : 'rest'; e.animT = i * 0.7; w.ents.push(e); this.folk.push({ e, name, sit: i !== 1, t: 0 });
      });
    }
  }

  get hero() { return this.g.world.hero; }
  pose(h, anim) { h.state = 'haven'; h.anim = anim; h.animT = 0; h.t = 0; h.vx = h.vz = 0; h.mx = h.mz = 0; h.moveSpeed = 0; }
  setPhase(p) { this.phase = p; this.phaseT = 0; }
  ready() { return this.phase === 'rest' && this.menuK > 0.9 && !!this.panel; }

  // the ShrineScreen, opened beside the kneeling warden (the game's state stays 'haven')
  openPanel() {
    const g = this.g; const handlers = g.shrineHandlers(); const data = g.shrineData();
    this.panel = g.makeScreen('ShrineScreen', data, handlers);
    g.screenName = 'ShrineScreen'; g.screenH = handlers; g.screenData = data;
  }

  // LEAVE: rise, walk out into the rain, fade, back to the map
  onward() {
    if (this.phase !== 'rest') return;
    const h = this.hero; this.pose(h, 'rise'); this.setPhase('rise');
    this.swell(0.5); this.g.sound.play('lamp');
    if (this.panel && this.panel.close) { try { this.panel.close(); } catch (e) { /* */ } }
    this.panel = null; this.g.screenName = null;
  }

  // the flame rises over half a second and then sinks by itself (a jump in its light would be a flash)
  swell(k) { this.sw = { k, t: 0 }; }

  // The flame answers a choice: it swells, embers drift up from it and round the warden, and a bell rings.
  // kind: 'rest' or 'grow' ('skill' and 'temper' are their old names); res: the element that grew: its colour is in
  // the embers, and the warden's weapon catches it.
  react(kind, ok, res) {
    if (!ok) return; const grow = kind === 'grow' || kind === 'temper';
    this.swell(grow ? 1.2 : 1); this.g.sound.play(grow ? 'upgrade' : 'lamp');
    this.driftT = 1.8; this.driftCol = grow && RES[res] ? RES[res].rgb : [3, 2, 0.7];
    if (grow) this.handFx = 0.4; // a moment later: the warden may be rebuilt first (game.refreshHero)
  }

  // game.refreshHero() rebuilt the warden (a boon changed): keep them kneeling where they are
  adopt(old, h) { h.hp = old.hp; h.tonics = old.tonics; h.x = old.x; h.z = old.z; h.face = old.face; h.state = 'haven'; h.anim = old.anim; h.animT = old.animT; }

  update(dt, inp) {
    const g = this.g, h = this.hero, D = this.D; if (!h) return;
    this.t += dt; this.phaseT += dt;
    g.sound.setMusic('haven');
    if (inp.pausePressed && !inp.back) { g.go('pause'); return; }
    for (const tp of inp.taps) if (this.pauseRect && tp.x >= this.pauseRect.x && tp.x <= this.pauseRect.x + this.pauseRect.w && tp.y >= this.pauseRect.y && tp.y <= this.pauseRect.y + this.pauseRect.h) { g.sound.play('ui'); g.go('pause'); return; }
    // the flame: sparks drift up and away on the wind, now and then a curl of smoke; its light breathes
    if ((this.emberT -= dt) <= 0) { this.emberT = 0.05 + Math.random() * 0.08; g.fx.embers(this.fire.x + (Math.random() - 0.5) * 0.5, this.fire.y + 0.5, this.fire.z + (Math.random() - 0.5) * 0.5, 1, [3, 1.3 + Math.random() * 0.6, 0.35]); if (Math.random() < 0.1) g.fx.mist(this.fire.x, this.fire.y + 1.8, this.fire.z, 1, [0.16, 0.15, 0.15]); }
    if (this.sw) { this.sw.t += dt; this.fire.flare(this.sw.k * ease(this.sw.t / 0.5)); if (this.sw.t >= 0.5) this.sw = null; }
    if (this.driftT > 0) { // after a choice: embers well up from the fire and round the warden, thinning out
      this.driftN += dt * 30 * Math.min(1, this.driftT); this.driftT -= dt;
      for (; this.driftN >= 1; this.driftN--) { g.fx.embers(this.fire.x, this.fire.y + 0.6, this.fire.z, 1, [3, 1.5, 0.4]); g.fx.embers(h.x, 0.5, h.z, 1, this.driftCol); }
    }
    if (this.fireSrc) this.fireSrc.intensity = this.fireBase * (1 + this.fire.boost * 0.7);
    const hl = g.atmos.heroLight; hl.color.setHex(0xffa060); hl.intensity = 3.2 * (1 + this.fire.boost * 0.5) * (1 + Math.sin(this.t * 2.6) * 0.05 + Math.sin(this.t * 6.1) * 0.03);
    if (this.handFx > 0 && (this.handFx -= dt) <= 0) { const rig = g.view.get(h); if (rig && rig.handWorld) { const v = new THREE.Vector3(); rig.handWorld(v); g.fx.embers(v.x, v.y, v.z, 14, this.driftCol || [3, 2.6, 1.2]); } }
    if (h.anim === 'kneel' && h.animT >= KNEEL) { h.anim = 'rest'; h.animT = 0; }
    this.cardT += dt;
    switch (this.phase) {
      case 'arrive': case 'leave': {
        if (this.phase === 'arrive' && this.phaseT > 0.4 && (inp.confirm || inp.taps.length)) { h.x = D.kneel.x; h.z = D.kneel.z; this.path = []; }
        const p = this.path[0];
        if (!p) { if (this.phase === 'arrive') { h.anim = 'idle'; h.animT = 0; this.setPhase('turn'); } break; }
        const dx = p.x - h.x, dz = p.z - h.z, d = Math.hypot(dx, dz); const step = WALK * dt;
        h.face = turnTo(h.face, Math.atan2(dx, dz), dt * 7);
        if (d <= step) { h.x = p.x; h.z = p.z; this.path.shift(); } else { h.x += dx / d * step; h.z += dz / d * step; }
        if (h.anim !== 'walk') { h.anim = 'walk'; h.animT = 0; }
        if (this.phase === 'leave') {
          if (this.phaseT > 1.5 && !g.leaving) { g.leaving = true; g.fadeOut = 0; }
          if (this.phaseT > 2.15) { g.leaving = false; const f = this.onLeave; this.onLeave = null; if (f) f(); return; }
        }
        break;
      }
      case 'turn': {
        const want = angTo(h, D.fire); h.face = turnTo(h.face, want, dt * 5);
        if (Math.abs(want - h.face) % TAU < 0.05 || this.phaseT > 0.6) { h.face = want; this.pose(h, 'kneel'); this.setPhase('kneel'); this.swell(0.8); g.sound.play('lamp'); this.driftT = 1.2; this.driftCol = [3, 1.5, 0.4]; }
        break;
      }
      case 'kneel': if (this.phaseT >= KNEEL + 0.25) this.setPhase('rest'); break;
      case 'rest': {
        this.menuK = Math.min(1, this.menuK + dt * 2.6); this.closeT += dt;
        if (!this.panel && this.menuK > 0.3 && this.g.state === 'haven') this.openPanel(); // not under a scene (Sister Ash)
        if (this.panel && this.menuK > 0.5) { try { this.panel.update(dt, inp); } catch (err) { console.error('bellmourn: shrine screen', err); } }
        break;
      }
      case 'rise': {
        this.menuK = Math.max(0, this.menuK - dt * 3);
        if (this.phaseT >= RISE) { h.state = 'haven'; this.path = D.leave.map((p) => ({ ...p })); this.setPhase('leave'); h.anim = 'walk'; h.animT = 0; }
        break;
      }
    }
  }

  // where the screen leaves room for the scene (the ShrineScreen may say: layout(ui) -> { freeX0, freeX1 })
  free(ui) { const P = this.panel; if (P && typeof P.layout === 'function') { try { const l = P.layout(ui); if (l && l.freeX1 > l.freeX0) return l; } catch (e) { /* */ } } return { freeX0: Math.round(ui.safe.l), freeX1: Math.round(ui.w * 0.47) }; }

  // The camera follows the warden in, then frames the flame and the kneeling warden in the part of the screen the
  // panel leaves free, slowly closing in.
  camera() {
    const g = this.g, ui = g.ui, r = g.r, h = this.hero, D = this.D;
    const lay = this.free(ui); const freeW = Math.max(60, lay.freeX1 - lay.freeX0); const freeC = (lay.freeX0 + lay.freeX1) / 2;
    const zEnd = Math.max(0.9, Math.min(2.0, freeW / 74, ui.h / 88)), z0 = Math.min(zEnd, 1.3);
    let follow = 0;
    if (this.phase === 'arrive') { const left = this.pathLeft(); follow = Math.min(0.42, left / 7); }
    else if (this.phase === 'leave') follow = ease(this.phaseT / 1.4);
    const zoomRest = z0 + (zEnd - z0) * ease(this.closeT / 10);
    const zoom = this.phase === 'arrive' ? 1.1 + (z0 - 1.1) * (1 - follow) : (this.phase === 'leave' ? zoomRest + (1.1 - zoomRest) * follow : zoomRest);
    const offPx = (ui.w / 2 - freeC) * ease(Math.max(this.menuK, this.phase === 'kneel' || this.phase === 'turn' ? 0.6 : 0)) * (1 - follow);
    const zNow = Math.max(0.5, g.zoom || zoom);
    const tgt = new THREE.Vector3(D.frame.x, D.frame.y, D.frame.z).addScaledVector(r.right, offPx / (16 * zNow));
    tgt.lerp(new THREE.Vector3(h.x, 0.8, h.z), follow);
    return { target: tgt, zoom };
  }
  pathLeft() { const h = this.hero; let d = 0, px = h.x, pz = h.z; for (const p of this.path || []) { d += Math.hypot(p.x - px, p.z - pz); px = p.x; pz = p.z; } return d; }

  // the names of the freed, one after another, over their heads
  drawNames(ui, dt) {
    const g = this.g;
    this.folk.forEach((f, i) => {
      if (this.phase === 'arrive' ? this.phaseT < 1.2 + i * 0.7 : false) return; f.t = Math.min(1, f.t + dt * 1.4);
      const p = g.r.project(new THREE.Vector3(f.e.x, (f.sit ? 1.35 : 2.05) * (f.e.def.scale || 1), f.e.z)); const w = ui.measure(f.name) / 2 + 3; if (p.y < 4) return;
      const x1 = this.menuK > 0.2 ? this.free(ui).freeX1 : ui.w; p.x = Math.max(ui.safe.l + w, Math.min(x1 - w, p.x)); // never under the shrine's screen
      ui.text(f.name, Math.round(p.x), Math.round(p.y - 6), { align: 'center', color: '#f2dcb4', alpha: 0.85 * ease(f.t) });
    });
  }

  draw(ui, dt, active) {
    const g = this.g, W = ui.w;
    if (this.folk.length && active) this.drawNames(ui, dt);
    const lay = this.free(ui); const freeW = lay.freeX1 - lay.freeX0, freeC = Math.round((lay.freeX0 + lay.freeX1) / 2);
    if (this.cardT < 6) {
      const a = Math.min(1, this.cardT * 1.2, Math.max(0, (5.5 - this.cardT) * 1.2)); const cx = this.phase === 'arrive' ? Math.round(W / 2) : freeC;
      const big = this.phase === 'arrive' || ui.measure('THE HAVEN', 2) <= freeW + 16;
      if (a > 0) { ui.text(ACT_SUP[this.act] || ACT_SUP[1], cx, 14, { align: 'center', color: COL.red, alpha: a }); ui.text('THE HAVEN', cx, 25, { align: 'center', color: COL.white, scale: big ? 2 : 1, alpha: a }); }
    }
    if (!active) { this.pauseRect = null; return; }
    if (this.panel && this.menuK > 0.01) { const a0 = ui.g.globalAlpha; ui.g.globalAlpha = a0 * ease(this.menuK); try { this.panel.draw(ui, dt); } catch (err) { console.error('bellmourn: shrine draw', err); } ui.g.globalAlpha = a0; }
    if (g.inputMode === 'touch' && this.phase === 'rest' && this.cardT > 5.5) {
      const r = 9, cx = lay.freeX0 + 3 + r, cy = 6 + r; const a0 = ui.g.globalAlpha; ui.g.globalAlpha = 0.6; ui.circle(cx, cy, r, '#101418'); ui.ring(cx, cy, r, '#8a8070'); ui.g.globalAlpha = 0.95; ui.text('II', cx, cy - 3, { align: 'center', shadow: false }); ui.g.globalAlpha = a0;
      this.pauseRect = { x: cx - r - 3, y: cy - r - 4, w: 2 * r + 6, h: 2 * r + 8 };
    } else this.pauseRect = null;
  }
}
