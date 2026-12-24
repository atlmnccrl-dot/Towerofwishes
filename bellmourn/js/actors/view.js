// Keeps a rig for every entity in the simulation and poses it each frame, with short crossfades
// between clips, cloak physics, hit flashes, corpses that linger and sink, weapon trails, elite auras
// and status tints (burning, chilled, shielded). healGlow(id, dur) pulses an actor warm green (a tonic),
// and while a hero drinks ('heal') the flask shows in the free hand.
//
// Bodies that are not people come from beasts.js: makeBeast(look) returns an object with the same
// surface as Rig (root, flash, updateCloak, tip, handWorld, tipWorld) plus animate(e, t, dt), which
// poses it itself; the view then skips poseFor/apply for it.
import { CALM } from '../engine/calm.js';
import * as THREE from '../../vendor/three.module.min.js';
import { Rig } from './rig.js';
import { poseFor, mix, FLASK_T } from './anims.js';
import { makeBeast } from './beasts.js';
import { bake } from './bake.js';
import { HEROES, WEAPONS } from '../game/heroes.js';
import { WEAPON_FX, ARMOR_STYLE } from './arms.js';
import { applyLook } from '../game/looks.js';
import { AFFIXES } from '../game/heroes.js';
import * as T from '../engine/textures.js';
import { installElements } from '../engine/fx_elements.js';

const SWING = { slash1: [0.06, 0.2], slash2: [0.06, 0.2], slash3: [0.12, 0.3], thrust: [0.05, 0.22], special: [0.25, 1.4], hsmash1: [0.18, 0.34], hsmash2: [0.26, 0.48], whirl: [0.05, 0.75],
  kslash1: [0.04, 0.15], kcross: [0.08, 0.28], kstab: [0.04, 0.22], kstorm: [0.15, 1.6], asweep1: [0.17, 0.38], asweep2: [0.17, 0.38], aslam: [0.3, 0.5] };
// clips where the left-hand knife cuts (its own trail)
const SWING_L = { kslash2: [0.04, 0.15], kcross: [0.08, 0.28], kstab: [0.04, 0.22], kstorm: [0.15, 1.6] };
// the wardens' own projectiles and areas (fx.js draws a plain shape for kinds it does not know; the view
// dresses them once): colours in the renderer's bright-additive range
const ZONE_TINT = { splash: [0.6, 1.8, 1.7], noose: [2.2, 0.5, 0.4], tidepool: [0.4, 1.6, 1.5], tidering: [0.5, 1.9, 1.8], hymn: [1.9, 0.9, 2.8], lull: [1.4, 1.1, 2.4], sandtrail: [1.8, 1.4, 0.8], void: [1.2, 0.3, 1.9] };
const TRAIL_COL = { kestrel: [2.6, 2.4, 2.4], hollis: [0.7, 2.0, 1.8] };
const TAU = Math.PI * 2;
const HEAL_TINT = 0x8cff5a; // warm green
// elemental foes (sim.js spawnFoe opts.element): a tint over the body and an aura in the element's colour
const EL_HEX = { fire: 0xff6a20, frost: 0x70d0ff, poison: 0x80e040, storm: 0xffe070, blood: 0xff2030, holy: 0xfff0b0, void: 0xb050ff };
const ICE_TINT = 0x4aa8ff;
const WINDUP_TINT = 0xff2a14;
// how far a foe is through an attack's wind-up (0..1), or -1 when it is not winding up (a chained second blow counts)
export function windupK(e) {
  if (!e || e.dead || e.team !== 'foe' || e.state !== 'windup' || !e.atk) return -1;
  const a = e.atk, c = e.chainDone && (a.chain || a.chained);
  if (c && c.windup > c.at) return Math.max(0, Math.min(1, (e.t - c.at) / (c.windup - c.at)));
  return Math.max(0, Math.min(1, e.t / Math.max(0.05, a.windup)));
}
const hexRgb = (h) => [((h >> 16) & 255) / 255 * 2.6, ((h >> 8) & 255) / 255 * 2.6, (h & 255) / 255 * 2.6];

// A blow is felt as light thrown on the body from the side it came from, never as a white body: what a foe is doing must
// stay readable while it is struck. HIT_GAP: the least time between two such lights on one body (a flurry does not
// flicker; the squash, the sparks and the numbers tell every blow). While an attack winds up its own colour has the body.
const HIT_LEN = 0.17, HIT_GAP = 0.36, HIT_GAP_BOSS = 0.5;
const HIT_COL = { foe: [0.3, 0.25, 0.19], boss: [0.2, 0.17, 0.13], hero: [0.5, 0.12, 0.09] };
// the lit side of a baked body (bake.js): `hitC` the light's colour, `hitD` where it comes from (world); `selfK` how
// much of its own colour it keeps in the dark, `selfC` a faint light from above: bodies stand off the ground, the warden
// most of all. Two sums in the shader, no pass and no draw call.
function litBody(m) {
  const u = { hitC: { value: new THREE.Color(0, 0, 0) }, hitD: { value: new THREE.Vector3(0, 1, 0) }, selfC: { value: new THREE.Color(0.012, 0.013, 0.017) }, selfK: { value: 0.25 } }; const base = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => { base(s, r); Object.assign(s.uniforms, u); s.fragmentShader = 'uniform vec3 hitC, hitD, selfC; uniform float selfK;\n' + s.fragmentShader.replace('#include <lights_lambert_fragment>', '  totalEmissiveRadiance += hitC * (0.1 + 0.9 * max(0.0, dot(normal, normalize((viewMatrix * vec4(hitD, 0.0)).xyz)))) + (selfC + diffuseColor.rgb * selfK) * (0.35 + 0.65 * max(0.0, normal.y));\n#include <lights_lambert_fragment>'); };
  m.customProgramCacheKey = () => 'bake1hit'; return u;
}

const STRIKE = /^(slash|thrust|heavy|hsmash|whirl|kslash|kstab|kcross|asweep|aslam|fslash|fthrust|pounce|slam|sweep|bash|spin|leap)/;
export class ActorView {
  constructor(scene, fx) {
    this.scene = scene; this.fx = fx; this.map = new Map(); this.glows = new Map(); this.tmpA = new THREE.Vector3(); this.tmpB = new THREE.Vector3();
    // the elements' looks (fx_elements.js) on this FX, whether or not fx.js has imported them itself
    if (fx) installElements(Object.getPrototypeOf(fx).constructor);
  }

  lookFor(e) {
    if (e.team === 'hero') {
      // the warden as equipped: the weapon's own model (arms.js) and the armor tier over their clothes
      const H = HEROES[e.heroId] || HEROES.warden; const wid = e.stats && e.stats.weapon; const W = WEAPONS[wid]; const at = (e.stats && e.stats.armorTier) | 0;
      // the look they wear (the wardrobe, looks.js) over their own colours
      const base = { ...H.look, ...(W && W.look ? W.look : {}), model: wid, armor: at ? { tier: at, style: ARMOR_STYLE[e.heroId] } : null };
      return applyLook(base, e.heroId, e.stats && e.stats.lookId);
    }
    return { ...e.def.look, scale: (e.def.scale || e.def.look.scale || 1) * (e.elite ? 1.15 : 1) };
  }

  rigFor(e) {
    let v = this.map.get(e.id);
    const key = e.team === 'hero' ? e.heroId + ':' + (e.stats && e.stats.weapon) + ':' + ((e.stats && e.stats.armorTier) | 0) + ':' + ((e.stats && e.stats.lookId) || '') : e.type + (e.elite || '') + (e.element || '');
    if (v && v.key === key) return v;
    if (v) { this.scene.remove(v.rig.root); this._dropAura(v); if (v.rig.baked) v.rig.baked.dispose(); }
    const look = this.lookFor(e);
    const rig = (look.rig && makeBeast(look)) || new Rig(look);
    rig.root.position.set(e.x, 0, e.z); rig.root.rotation.y = e.face;
    // a warden's weapon is cast a size larger than life: at 200 pixels tall it has to read at a glance (the silhouette)
    if ((e.team === 'hero' || e.heroId) && rig.weapon && !rig.animate) rig.weapon.scale.setScalar(1.15);
    bake(rig); // its parts poured into one mesh: one draw call instead of thirty (bake.js)
    this.scene.add(rig.root);
    const lit = rig.baked ? litBody(rig.baked.mesh.material) : null; if (lit && e.team === 'hero') { lit.selfK.value = 0.6; lit.selfC.value.setRGB(0.012, 0.012, 0.016); }
    v = { rig, e, key, lit, hitT: 9, hitF: 0, pose: null, from: null, blend: 1, anim: null, lastX: e.x, lastZ: e.z };
    if (e.team === 'hero' && look.aura) { this._aura(v, look.aura); v.look = { trail: look.trail || null, motes: look.motes ? hexRgb(look.motes) : null }; } // a regalia's glow at the feet
    if (e.elite) this._aura(v, AFFIXES[e.elite].color);
    if (e.element && EL_HEX[e.element]) this._aura(v, EL_HEX[e.element], true);
    this.map.set(e.id, v); return v;
  }

  // a ring of the affix colour under an elite and a soft glow around it
  _aura(v, color, element = false) {
    const c = new THREE.Color(color); const R = element ? (v.e.r || 0.5) + 0.25 : 0.55;
    const ring = new THREE.Mesh(new THREE.RingGeometry(R, R + 0.15, 20), new THREE.MeshBasicMaterial({ color: c.clone().multiplyScalar(2), transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    ring.rotation.x = -Math.PI / 2; ring.position.y = 0.04; v.rig.root.add(ring);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: T.glow('#ffffff', 32, 1.4), color: c.clone().multiplyScalar(element ? 0.22 : 0.5), blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    halo.scale.set(2.2, 2.6, 1); halo.position.y = 1.0; v.rig.root.add(halo);
    v.auraParts = [...(v.auraParts || []), ring, halo]; if (element) v.elRing = ring;
  }
  _dropAura(v) { for (const p of v.auraParts || []) { p.geometry && p.geometry.dispose(); p.material.dispose(); } v.auraParts = null; }

  update(world, dt) {
    const alive = new Set();
    for (const e of world.ents) {
      alive.add(e.id); const v = this.rigFor(e); const rig = v.rig;
      // position and facing (shortest way round)
      rig.root.position.set(e.x, (e.leapH || 0), e.z);
      let df = (e.face - rig.root.rotation.y) % TAU; if (df > Math.PI) df -= TAU; else if (df < -Math.PI) df += TAU;
      rig.root.rotation.y += df * Math.min(1, dt * 30);
      if (rig.animate) rig.animate(e, e.animT, dt);
      else {
        // clip crossfade
        if (e.anim !== v.anim) { v.from = v.pose; v.blend = 0; v.anim = e.anim; v.fade = /slash|thrust|dash|fslash|slam|sweep|pounce|hsmash|whirl/.test(e.anim) ? 0.035 : 0.09; }
        let p = poseFor(e, e.animT);
        if (v.blend < 1 && v.from) { v.blend = Math.min(1, v.blend + dt / v.fade); p = mix(v.from, p, v.blend); }
        v.pose = p; rig.apply(p);
        // squash and stretch: a body squashes for a blink when a blow lands on it and stretches into a strike
        // as it begins (on top of the clip; the rig's own scale is kept as the rest size)
        if (rig.body && !e.dead) {
          if (v.s0 === undefined) v.s0 = rig.body.scale.x;
          const fl = e.flash > 0; if (fl && !v.wasFlash) v.sq = 1; v.wasFlash = fl;
          if (e.anim !== v.sqAnim) { v.sqAnim = e.anim; if (STRIKE.test(e.anim)) v.st = 1; }
          v.sq = Math.max(0, (v.sq || 0) - dt * 7); v.st = Math.max(0, (v.st || 0) - dt * 4.5);
          const q = v.sq * v.sq * (e.boss ? 0.05 : 0.12), s = Math.sin(Math.PI * (1 - v.st)) * v.st * 0.12;
          if (q > 0 || s > 0 || v.sqOn) { v.sqOn = q > 0 || s > 0; const sy = 1 - q + s, sx = 1 + q * 0.8 - s * 0.45; rig.body.scale.set(v.s0 * sx, v.s0 * sy, v.s0 * sx); }
        }
      }
      if (rig.silhouette && !!e.silhouette !== !!v.sil) { v.sil = !!e.silhouette; rig.silhouette(v.sil); } // a locked warden on the select screen
      if (rig.onEnt) rig.onEnt(e, dt); // a boss's stage looks (bosses2.js stageLook): parts shown by stage
      // a boss's later forms (the Ascent): bigger, ringed and haloed in its colour; embers rise in the third
      if (e.form > 1 && !e.dead && v.formShown !== e.form) { v.formShown = e.form; rig.root.scale.setScalar(1 + 0.08 * (e.form - 1)); this._aura(v, e.formColor || 0xffd070, true); this.fx.emit && this.fx.emit(e.x, 1.2, e.z, { n: 40, speed: 4, up: 0.6, life: 0.8, grav: 0, color: [2.6, 2.2, 1.4], size: 2 }); }
      if (e.form >= 3 && !e.dead && !e.hidden && Math.random() < dt * 12) { const c = new THREE.Color(e.formColor || 0xffd070); this.fx.emit(e.x + (Math.random() - 0.5) * (e.r || 1) * 2, 0.3 + Math.random() * 2.2 * (e.def?.scale || 1), e.z + (Math.random() - 0.5) * (e.r || 1) * 2, { n: 1, speed: 0.2, up: 1, vy: 1.6, life: 0.7, grav: -1.5, color: [c.r * 2.6, c.g * 2.6, c.b * 2.6], size: 1 }); }
      // the tonic: the flask in the free hand while a hero drinks (dimmer once drunk)
      if (rig.showFlask) rig.showFlask(e.anim === 'heal' && !e.dead && (e.team === 'hero' || !!e.heroId) && e.animT >= FLASK_T[0] && e.animT <= FLASK_T[1], e.animT < 0.5 ? 1 : 0);
      this._glow(e, rig, dt);
      // elemental foes wear their element; a frozen body goes ice-pale (the heal glow, when it shows, wins)
      // a foe winding up an attack heats red through the wind-up (it wins over the element's colour while it lasts)
      const wu = windupK(e);
      if (rig.tint && !this.glows.has(e.id)) {
        let tc = e.dead ? null : (e.status && e.status.freeze ? ICE_TINT : (e.tintHex ?? (e.element ? EL_HEX[e.element] : null))); let tk = tc ? (e.tintHex && !(e.status && e.status.freeze) ? 0.42 : 0.5) : 0;
        if (wu >= 0) { tc = WINDUP_TINT; tk = 0.2 + 0.5 * wu; }
        if (v.tintC !== tc || v.tintK !== tk) { v.tintC = tc; v.tintK = tk; rig.tint(tc, tk); }
      }
      if (v.elRing && !e.dead) { const p = 0.5 + 0.5 * Math.sin(performance.now() * 0.006 + e.id); v.elRing.material.opacity = 0.45 + 0.4 * p; }
      // the veil (VANISH): violet afterimages trail the warden
      if (e.buffs && e.buffs.veil > 0 && !e.dead && (v.veilT = (v.veilT || 0) - dt) <= 0 && this.fx.ghost) { v.veilT = 0.09; this.fx.ghost(rig, [0.7, 0.18, 1.3], 0.3); }
      // cloak follows motion
      const sp = Math.hypot(e.x - v.lastX, e.z - v.lastZ) / Math.max(dt, 1e-4); v.lastX = e.x; v.lastZ = e.z;
      rig.updateCloak(dt, Math.min(sp, 14), df, e.wind || 0);
      this._struck(e, v, wu, dt);
      // statuses show as particles (burning, poisoned, bleeding) and a tint (chilled)
      if (!e.dead && e.status) {
        const s = e.status;
        if (s.burn && Math.random() < dt * 14) this.fx.emit(e.x + (Math.random() - 0.5) * 0.5, 0.6 + Math.random() * 1.0, e.z + (Math.random() - 0.5) * 0.5, { n: 1, speed: 0.3, up: 1, vy: 1.5, life: 0.5, grav: -2, color: [3, 1.2, 0.2], size: 1 });
        if (s.poison && Math.random() < dt * 10) this.fx.emit(e.x, 0.6 + Math.random(), e.z, { n: 1, speed: 0.2, up: 1, vy: 0.8, life: 0.6, grav: -1, color: [0.6, 1.8, 0.3], size: 1 });
        if (s.bleed && Math.random() < dt * 8) this.fx.emit(e.x, 1.0, e.z, { n: 1, speed: 0.5, up: 0.2, life: 0.5, grav: 8, color: [0.5, 0.03, 0.04], size: 1, kind: 1 });
        if (s.frost && Math.random() < dt * 8) this.fx.emit(e.x + (Math.random() - 0.5) * 0.6, 0.3 + Math.random() * 1.4, e.z + (Math.random() - 0.5) * 0.6, { n: 1, speed: 0.1, up: 0.1, life: 0.6, grav: 0.5, color: [1.2, 2, 2.6], size: 1 });
        if ((s.stun || s.root) && Math.random() < dt * 6) this.fx.emit(e.x, 2.0 * (e.def?.scale || 1), e.z, { n: 1, speed: 0.6, up: 0.3, life: 0.4, grav: 0, color: [2.6, 2.4, 1.2], size: 1 });
        // Mother Wren's resonance: violet motes that ring outward, more with each stack
        if (s.resonate && Math.random() < dt * 5 * s.resonate.stacks) { const a = Math.random() * TAU; this.fx.emit(e.x + Math.sin(a) * 0.45, 1.0 + Math.random() * 0.8 * (e.def?.scale || 1), e.z + Math.cos(a) * 0.45, { n: 1, speed: 0.9, up: 0.2, life: 0.45, grav: 0, color: [1.8, 0.8, 2.8], size: 1 }); }
        if (e.shield > 0 && Math.random() < dt * 6) this.fx.emit(e.x + (Math.random() - 0.5) * 1.0, 0.3 + Math.random() * 1.6, e.z + (Math.random() - 0.5) * 1.0, { n: 1, speed: 0.1, life: 0.4, grav: 0, color: [2.2, 2.1, 1.6], size: 1, alpha: 0.7 });
      }
      // visibility: hidden foes, the Requiem blur, corpses sinking away
      let vis = !e.hidden;
      if (e.state === 'special' && e.ultDef && !e.dead) this._ult(e, v, dt); else v.ultT = 0;
      if (e.dead && e.deadT > 14) { rig.root.position.y = -(e.deadT - 14) * 0.25; if (e.deadT > 20) vis = false; }
      if (e.dead && v.auraParts) this._dropAura(v);
      rig.root.visible = vis;
      // weapon trails
      const sw = SWING[e.anim];
      const swL = SWING_L[e.anim];
      // a warden's weapon lights its own swing: its trail colour, sparks of its element off the blade (arms.js)
      const WF0 = e.heroId && e.stats ? WEAPON_FX[e.stats.weapon] : null; const WF = v.look && v.look.trail ? { ...(WF0 || {}), trail: v.look.trail } : WF0; // a regalia's own trail
      if (v.look && v.look.motes && vis && !e.dead && Math.random() < dt * 7) this.fx.emit(e.x + (Math.random() - 0.5) * 0.7, 0.08, e.z + (Math.random() - 0.5) * 0.7, { n: 1, speed: 0.15, up: 0.2, vy: 1.1, life: 1.0, grav: -0.6, color: v.look.motes, size: 1 });
      if (swL && e.team === 'hero' && rig.tipL && e.animT >= swL[0] && e.animT <= swL[1] && vis) {
        rig.j.haL.getWorldPosition(this.tmpA); rig.tipL.getWorldPosition(this.tmpB); this.fx.trail(e.id + 0.5, this.tmpA, this.tmpB, WF ? WF.trail : [2.8, 0.5, 0.5], e.anim === 'kstorm' ? 0.4 : 1);
      }
      if (sw && e.team === 'hero' && e.animT >= sw[0] && e.animT <= sw[1] && rig.tip && vis && !(e.anim === 'kslash2')) {
        rig.handWorld(this.tmpA); rig.tipWorld(this.tmpB);
        this.fx.trail(e.id, this.tmpA, this.tmpB, WF ? WF.trail : (TRAIL_COL[e.heroId] || [2.4, 2.3, 2.5]), e.anim === 'kstorm' ? 0.4 : 1);
        if (WF && WF.swing && Math.random() < dt * 40) { const k = Math.random(); this.fx.emit(this.tmpA.x + (this.tmpB.x - this.tmpA.x) * k, this.tmpA.y + (this.tmpB.y - this.tmpA.y) * k, this.tmpA.z + (this.tmpB.z - this.tmpA.z) * k, { n: 2, speed: 1.6, life: 0.35, grav: 2, color: WF.swing, size: 1 }); }
      }
      // what drifts off the weapon while it is held: embers off a burning blade, frost off a cold one
      if (WF && WF.aura && vis && !e.dead && rig.tip && Math.random() < dt * WF.aura.rate) {
        rig.tipWorld(this.tmpB); const a = WF.aura; this.fx.emit(this.tmpB.x + (Math.random() - 0.5) * 0.15, this.tmpB.y + (Math.random() - 0.5) * 0.15, this.tmpB.z + (Math.random() - 0.5) * 0.15, { n: 1, speed: 0.25, life: 0.6, grav: a.grav, color: a.c, size: a.size || 1 });
        if (rig.tipL && Math.random() < 0.5) { rig.tipL.getWorldPosition(this.tmpA); this.fx.emit(this.tmpA.x, this.tmpA.y, this.tmpA.z, { n: 1, speed: 0.25, life: 0.6, grav: a.grav, color: a.c, size: a.size || 1 }); }
      } else if ((e.state === 'rush' || e.state === 'charging') && rig.tip && vis) {
        rig.handWorld(this.tmpA); rig.tipWorld(this.tmpB); this.fx.trail(e.id, this.tmpA, this.tmpB, [2.6, 0.5, 0.4]);
      } else if (e.team === 'foe' && e.state === 'attack' && rig.tip && vis) {
        rig.handWorld(this.tmpA); rig.tipWorld(this.tmpB); this.fx.trail(e.id, this.tmpA, this.tmpB, [1.8, 0.35, 0.3]);
      }
    }
    this._heroBuffs(world.hero, dt); this._foot(world, dt);
    this._dress(world);
    if (this.fx.elemFrame && world.fxq) this.fx.elemFrame(world, dt);
    for (const [id, g] of this.glows) if (!alive.has(id) && (g.t += dt) >= g.dur) this._endGlow(id, this.map.get(id)?.rig);
    for (const [id, v] of this.map) if (!alive.has(id)) { this._endGlow(id, v.rig); this.scene.remove(v.rig.root); this._dropAura(v); if (v.rig.baked) v.rig.baked.dispose(); this.map.delete(id); this.fx.dropTrail(id); }
  }

  // a thin pale ring at the warden's feet while foes are near: in a crowd, or standing in a red warning, it says which
  // body is yours (several wardens are as dark as what they fight). It goes when the fight does. PROPOSAL
  _foot(world, dt) {
    const h = world.hero; let m = this.foot; const on = h && !h.dead && !h.hidden && world.zones && world.ents.includes(h) && world.ents.some((f) => f.team === 'foe' && !f.dead && !f.hidden && Math.abs(f.x - h.x) < 9 && Math.abs(f.z - h.z) < 9);
    if (!m) { if (!on) return; m = this.foot = new THREE.Mesh(new THREE.RingGeometry(0.52, 0.62, 28), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.95, 0.9, 0.8), transparent: true, opacity: 0, depthWrite: false, fog: false })); m.rotation.x = -Math.PI / 2; m.renderOrder = 5; this.scene.add(m); }
    m.material.opacity += ((on ? 0.5 : 0) - m.material.opacity) * Math.min(1, dt * 6); m.visible = m.material.opacity > 0.02; if (h) m.position.set(h.x, 0.045, h.z);
  }

  // struck: the side the blow came from lights up and fades; the instant before its own blow a foe burns hot all over
  _struck(e, v, wu, dt) {
    v.hitT += dt; const fresh = e.flash > (v.hitF || 0) + 1e-4; v.hitF = Math.max(0, e.flash || 0);
    if (fresh && wu < 0 && v.hitT >= (e.boss ? HIT_GAP_BOSS : HIT_GAP) * (CALM.on ? 2 : 1)) { v.hitT = 0; const l = Math.hypot(e.kbx || 0, e.kbz || 0); if (v.lit) { if (l > 0.05) v.lit.hitD.value.set(-e.kbx / l, 0.7, -e.kbz / l); else v.lit.hitD.value.set(0.4, 0.9, 0.6); } }
    const u = v.hitT / HIT_LEN; const k = u < 1 && wu < 0 ? (1 - u) * (1 - u) * (CALM.on ? 0.35 : 1) : 0; const hot = wu > 0.8 ? Math.min(1, (wu - 0.8) / 0.12) : 0;
    if (!v.lit) { v.rig.flash(hot > 0 ? 0.25 : k > 0.4 ? 0.13 : 0); return; } // (a body with too few parts to bake)
    const c = v.lit.hitC.value;
    if (hot > 0) { c.setRGB(0.85 * hot, 0.2 * hot, 0.05 * hot); v.lit.hitD.value.set(0.5, 0.6, 0.6); }
    else { const h = HIT_COL[e.team === 'hero' ? 'hero' : e.boss ? 'boss' : 'foe']; c.setRGB(h[0] * k, h[1] * k, h[2] * k); }
  }

  // what the warden carries for a while: Barnacle Guard's shells, the two Echo Choir voices, the Stilled
  // Hand's hush, the bone wards of Ten Thousand Names
  _heroBuffs(h, dt) {
    if (!h || h.dead || !h.buffs) return; const fx = this.fx; const r = Math.random;
    if (h.buffs.barnacle > 0 && r() < dt * 16) { const a = r() * TAU; fx.emit(h.x + Math.sin(a) * 0.5, 0.3 + r() * 1.3, h.z + Math.cos(a) * 0.5, { n: 1, speed: 0.15, life: 0.5, grav: 1, color: [1.6, 1.55, 1.3], size: 1 }); }
    if (h.buffs.echo > 0) for (const sd of [-1, 1]) { const a = h.face + sd * 1.6 + Math.sin(performance.now() * 0.003) * 0.2; if (r() < dt * 30) fx.emit(h.x + Math.sin(a) * 0.9, 1.7 + Math.sin(performance.now() * 0.004 + sd) * 0.12, h.z + Math.cos(a) * 0.9, { n: 1, speed: 0.12, life: 0.35, grav: -0.5, color: [1.8, 0.9, 2.8], size: 2 }); }
    if (h.buffs.hush > 0 && r() < dt * 20) fx.emit(h.x + (r() - 0.5) * 0.6, 0.2 + r() * 1.8, h.z + (r() - 0.5) * 0.6, { n: 1, speed: 0.05, life: 0.6, grav: -0.4, color: [2.2, 2.3, 2.6], size: 1, alpha: 0.8 });
    for (let i = 0; i < (h.boneWard || 0); i++) if (r() < dt * 12) { const a = performance.now() * 0.004 + i * Math.PI; fx.emit(h.x + Math.sin(a) * 0.7, 1.1 + i * 0.3, h.z + Math.cos(a) * 0.7, { n: 1, speed: 0.05, life: 0.3, grav: 0, color: [2.4, 2.3, 2.0], size: 2 }); }
  }

  // The ultimates that strike all around: the warden never blinks out. Where he moves too fast for the eye still copies of
  // him stand and fade, and a cut from one place to the next stays drawn for half a second. The ground he strikes over is
  // one steady dark disc with a pale rim (never red: red ground is a foe's blow).
  _ult(e, v, dt) {
    const fx = this.fx, k = e.ultDef.kind; if (!fx.ultGround || (k !== 'requiem' && k !== 'cutstorm')) return; const T = e.state === 'special' ? e.t : 0;
    if (!v.ultT) { v.ultX = e.x; v.ultZ = e.z; v.gho = 0.12; v.ghi = 0; } v.ultT = (v.ultT || 0) + dt; const G = [0.5, 0.05, 0.06], cut = [1.9, 0.24, 0.2];
    if (T < (e.ultDef.dur || 1.6)) fx.ultGround(e, e.stormAt || e, e.ultDef.radius || 6.5);
    if (k === 'cutstorm') { if (Math.hypot(e.x - v.ultX, e.z - v.ultZ) > 0.7) { fx.cutLine(v.ultX, v.ultZ, e.x, e.z, cut); fx.ghost(v.rig, G, 0.5); } v.ultX = e.x; v.ultZ = e.z; }
    else if (T > 0.2 && T < 1.35 && (v.gho -= dt) <= 0) { // he stands; his copies strike round him, one after another
      v.gho += 0.15; const a = v.ghi * 2.4 + e.face, d = 2.1 + v.ghi % 3 * 1.2, x = e.x + Math.sin(a) * d, z = e.z + Math.cos(a) * d; v.ghi++;
      fx.ghost(v.rig, G, 0.55, { x0: e.x, z0: e.z, x, z, ry: a + 2.2 }); fx.cutLine(v.ultX, v.ultZ, x, z, cut, 0.5); v.ultX = x; v.ultZ = z;
    }
  }

  // the wardens' own projectiles and areas, dressed once fx.js has made them (it draws kinds it does not know
  // as a plain red cube or a white ring)
  _dress(world) {
    const fx = this.fx;
    if (fx.projs) for (const p of world.projs) {
      if (p.team !== 'hero' || !DRESS[p.kind]) continue; const v = fx.projs.get(p.id); if (!v || v.userData.dressed) continue;
      for (const c of [...v.children]) { v.remove(c); c.geometry && !c.geometry.userData.keep && c.geometry.dispose(); c.material && !c.material.userData.keep && c.material.dispose(); }
      const o = DRESS[p.kind](v, p); v.userData = { ...v.userData, ...o, dressed: true, team: 'hero' };
    }
    if (fx.zv) for (const z of world.zones) {
      const c = ZONE_TINT[z.kind]; if (!c) continue; const v = fx.zv.get(z); if (!v || v.userData.dressed) continue;
      v.userData.dressed = true; { const m = Math.max(1, Math.max(...c) / 1.5); v.material.color.setRGB(c[0] / m, c[1] / m, c[2] / m); }
      if (z.shape !== 'ring' && z.kind !== 'sandtrail') { const f = new THREE.Mesh(new THREE.CircleGeometry(z.r, 24), v.material.clone()); f.material.opacity = 0.16; v.add(f); v.userData.fill = f; }
      if (!z.warn) this._burst(z, c);
      else z._dressBurst = true;
    }
    for (const z of world.zones) if (z._dressBurst && z.t >= z.warn) { z._dressBurst = false; this._burst(z, ZONE_TINT[z.kind]); }
    // a warden's own shots take their weapon's light: an ember repeater's bolts burn, a pale longbow's shine
    if (fx.projs) for (const p of world.projs) {
      if (p.team !== 'hero' || !p.basic || !p.src || !p.src.stats) continue; const WF = WEAPON_FX[p.src.stats.weapon]; if (!WF || !WF.swing) continue;
      const v = fx.projs.get(p.id); if (!v || v.userData.tinted) continue; v.userData.tinted = true; v.userData.trail = WF.swing.map((c) => c * 0.7); v.userData.rich = true;
      const c = new THREE.Color(...WF.swing); v.traverse((o) => { if (o.material && o.material.color && o.material.isMeshBasicMaterial) { o.material = o.material.clone(); o.material.color.lerp(c, 0.6); } });
    }
  }
  _burst(z, c) {
    if (z.shape === 'ring' || z.tick || z.visual) return;
    if (z.kind === 'sandtrail') { this.fx.emit(z.x, 0.1, z.z, { n: 10, speed: 1.6, up: 2.5, vy: 3, life: 0.6, grav: 10, color: [1.6, 1.2, 0.7], colorVar: 0.3, size: 2, jit: 0.5 }); return; }
    if (z.kind === 'hymn' || z.kind === 'lull') { for (let i = 0; i < 3; i++) this.fx.emit(z.x, 0.3 + i * 0.6, z.z, { n: 8, speed: 2.2, up: 0.1, life: 0.4, grav: 0, color: c, size: 1, jit: 0.1 }); }
  }

  // A warm green pulse over an actor for dur seconds (a tonic): an emissive tint on the rig and a soft
  // halo around the body, rising fast, beating twice a second, fading out over the last third.
  healGlow(id, dur = 1) { const g = this.glows.get(id); if (g) { g.t = 0; g.dur = Math.max(0.2, dur); } else this.glows.set(id, { t: 0, dur: Math.max(0.2, dur), halo: null }); }
  _glow(e, rig, dt) {
    const g = this.glows.get(e.id); if (!g) return;
    g.t += dt; const u = g.t / g.dur;
    if (u >= 1 || e.dead) { this._endGlow(e.id, rig); return; }
    const env = Math.min(1, g.t / 0.12) * (u < 0.66 ? 1 : 1 - (u - 0.66) / 0.34);
    const k = env * (0.5 + 0.5 * Math.cos(g.t * Math.PI * 4));
    if (rig.tint) rig.tint(HEAL_TINT, k);
    if (!g.halo) {
      g.halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: T.glow('#ffffff', 32, 1.3), color: new THREE.Color(0.3, 0.9, 0.35), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }));
      this.scene.add(g.halo);
    }
    const s = (e.def?.scale || 1);
    g.halo.position.set(e.x, (e.leapH || 0) + 1.0 * s, e.z); g.halo.scale.set(1.7 * s, 2.4 * s, 1); g.halo.material.opacity = 0.3 * k; g.halo.visible = rig.root.visible;
  }
  _endGlow(id, rig) {
    const g = this.glows.get(id); if (!g) return;
    if (rig && rig.tint) rig.tint(null, 0); const v = this.map.get(id); if (v) v.tintC = undefined;
    if (g.halo) { this.scene.remove(g.halo); g.halo.material.dispose(); }
    this.glows.delete(id);
  }

  get(e) { return this.map.get(e.id)?.rig; }
  clear() { if (this.foot) { this.foot.material.opacity = 0; this.foot.visible = false; } for (const id of [...this.glows.keys()]) this._endGlow(id, this.map.get(id)?.rig); for (const [id, v] of this.map) { this.scene.remove(v.rig.root); this._dropAura(v); this.fx.dropTrail(id); } this.map.clear(); }
}

// ------------------------------------------------------------------ the wardens' projectiles, dressed
// (keep: shared geometry, not freed by fx.js when the projectile ends)
const G = {}; const geo = (k, f) => { if (!G[k]) { G[k] = f(); G[k].userData.keep = true; } return G[k]; };
const glowSprite = (col, s) => { const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: T.glow('#ffffff', 32, 1.5), color: new THREE.Color(col[0] * 0.3, col[1] * 0.3, col[2] * 0.3), blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); h.scale.set(s, s, 1); return h; };
const basic = (col, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(...col), fog: false, ...o });
const DRESS = {
  knife: (g) => { // a thrown knife: steel blade, dark grip, flying point first
    g.add(new THREE.Mesh(geo('knB', () => new THREE.BoxGeometry(0.06, 0.03, 0.36)), basic([2.6, 2.6, 2.7])));
    const grip = new THREE.Mesh(geo('knG', () => new THREE.BoxGeometry(0.07, 0.05, 0.14)), basic([0.5, 0.15, 0.15])); grip.position.z = -0.24; g.add(grip);
    return { trail: [1.4, 0.3, 0.3] };
  },
  note: (g, p) => { // a sung note: a violet diamond inside a glow
    const m = new THREE.Mesh(geo('ntD', () => new THREE.BoxGeometry(0.2, 0.2, 0.2)), basic([2.2, 1.2, 3.2])); m.rotation.set(0.6, 0, 0.785); g.add(m);
    const c = new THREE.Mesh(geo('ntC', () => new THREE.BoxGeometry(0.1, 0.1, 0.1)), basic([3.2, 3, 3.4])); g.add(c);
    g.add(glowSprite([1.8, 0.8, 2.8], 1.4));
    return { trail: [1.2, 0.5, 1.8], spin: 6, rich: true };
  },
  tide: (g) => { // a crescent of black water rolling out
    const m = new THREE.Mesh(geo('tdR', () => new THREE.RingGeometry(1.0, 1.5, 22, 1, Math.PI * 0.12, Math.PI * 0.76)), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 1.9, 1.8), transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    m.rotation.x = -Math.PI / 2; m.position.y = -0.5; g.add(m);
    const crest = new THREE.Mesh(geo('tdC', () => new THREE.RingGeometry(1.35, 1.5, 22, 1, Math.PI * 0.12, Math.PI * 0.76)), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.8, 2.8), transparent: true, opacity: 0.9, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    crest.rotation.x = -Math.PI / 2; crest.position.y = -0.3; g.add(crest);
    return { trail: [0.3, 1.2, 1.1], rich: true };
  },
};
