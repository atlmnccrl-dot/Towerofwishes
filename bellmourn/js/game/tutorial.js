// The Old Road: the first run's tutorial, played from start to finish as one night's walk to the gate. Nothing is
// explained that can be done instead: one word at the right beat, and a fight that asks for it.
//   road    a film: the warden walks out of the rain toward the dark gate
//   move    MOVE     walk on
//   strike  STRIKE   three of the Hushed climb out of the road
//   dash    DASH     an executioner comes over the wall: his axe is slow and enormous
//   swarm            ghouls pour over both walls; the skills go off by themselves
//   ult     ULTIMATE a whole graveyard rises and closes in: one press clears the road
//   boon    CHOOSE   the first boon
//   walk    the rain stops in the air, the crows gather over the gate
//   omen    a film: the Crow-Masked Warden falls out of the sky
//   fight   SURVIVE  the mini boss (crow.js), three stages. He is meant to win: a fall before the last stage is
//                    answered (GET UP), and at the end, however well it goes, he rings the last toll
//   toll, fall       the last blow, and the walk away. He spares the warden
//   title            BELLMOURN; then the three wardens meet at the gate and the run begins
// No lesson about timing, no slow motion (the owner, December 2026). A fall costs nothing: health and tonics are put back.
// The game calls update(dt, events, input), draw(ui), filter(input), camera(). PROPOSAL: every word shown here.
import * as THREE from '../../vendor/three.module.min.js';
import { drawNameCard } from './cutscene.js';
import { spawnCrow, Flock, STAGES } from './crow.js';
import { COL } from '../engine/ui.js';

const lerp = (a, b, k) => a + (b - a) * k, clamp01 = (k) => Math.max(0, Math.min(1, k));
const ease = (k) => { k = clamp01(k); return k * k * (3 - 2 * k); }, out = (k) => 1 - Math.pow(1 - clamp01(k), 3);
const V3 = THREE.Vector3;
const HINT = {
  MOVE: { key: 'W A S D', touch: 'LEFT THUMB', pad: 'LEFT STICK' }, STRIKE: { key: 'J / LEFT CLICK', touch: 'ATK', pad: 'X', btn: 'atk' }, DASH: { key: 'SPACE', touch: 'DASH', pad: 'A', btn: 'dsh' },
  HOLD: { key: 'STRIKE, AGAIN AND AGAIN', touch: 'TAP, AGAIN AND AGAIN', pad: 'X, AGAIN AND AGAIN', btn: 'atk' }, 'STRIKE THEM BACK': { key: 'SWING AT THE FEATHERS', touch: 'SWING AT THE FEATHERS', pad: 'SWING AT THE FEATHERS', btn: 'atk' }, 'LEAD IT TO HIM': { key: 'THE LIGHTNING FOLLOWS YOU', touch: 'THE LIGHTNING FOLLOWS YOU', pad: 'THE LIGHTNING FOLLOWS YOU' },
  ULTIMATE: { key: 'Q', touch: 'ULT', pad: 'RB', btn: 'ult' }, DRINK: { key: 'R', touch: 'TONIC', pad: 'LB', btn: 'heal' }, 'GET UP': { key: 'STRIKE, AGAIN AND AGAIN', touch: 'TAP, AGAIN AND AGAIN', pad: 'X, AGAIN AND AGAIN', btn: 'atk' },
};
const MOON = { moon: { yaw: 172, pitch: 17, r: 9, color: [1.5, 1.6, 1.95] } }; // over the city, up the road
const STORM = { moon: { yaw: 203, pitch: 36, r: 16, color: [1.9, 1.75, 1.75] }, horizon: [0.07, 0.085, 0.12], clouds: 0.8 }; // left of the belfry, huge
const LAND = { moon: { yaw: 127, pitch: 15, r: 15, color: [1.9, 1.75, 1.75] }, horizon: [0.09, 0.11, 0.155], clouds: 0.8 }; // his landing: the same moon, low behind him
const CLASH = { moon: { yaw: 232, pitch: 26, r: 14, color: [1.9, 1.7, 1.7] }, horizon: [0.08, 0.07, 0.09], clouds: 0.8 };
const FILMS = { road: 1, omen: 1, fall: 1, title: 1 };
export const BEATS = ['road', 'move', 'strike', 'dash', 'swarm', 'ult', 'boon', 'walk', 'omen', 'fight', 'toll', 'fall', 'title'];

export class Duel {
  constructor(game) {
    this.g = game; this.beat = 'road'; this.t = 0; this.bt = 0; this.done = false; this.word = null; this.line = null; this.music = 'title';
    this.crow = null; this.pack = []; this.drops = []; this.dashes = 0; this.falls = 0; this.down = null; this.black = 0; this.titleK = 0; this.names = 0;
    const w = game.world, h = w.hero; h.x = 0; h.z = 25; h.face = Math.PI; game.camFocus.set(0, 0, 24); game.r.focus.copy(game.camFocus);
    w.ents = w.ents.filter((e) => e === h || e.team !== 'foe'); this.tonics = h.tonics;
    w.onFall = (e) => this.onFall(e);
    this.flock = new Flock(game.level && game.level.group ? game.level.group : game.r.scene);
  }
  get hero() { return this.g.world.hero; }
  // two lamps for his films: a cold rim from behind and above, a low light on the mask (pool lights, no new shader)
  light(on) {
    const S = this.g.atmos.sources, c = this.crow; const L = this.lamps || (this.lamps = [{ x: 0, y: 3.4, z: 0, color: 0xa8c4ff, intensity: 0, dist: 9 }, { x: 0, y: 2.7, z: 0, color: 0xcfdcff, intensity: 0, dist: 8 }]);
    for (const l of L) { if (!on || !c || c.hidden) { l.intensity = 0; const i = S.indexOf(l); if (i >= 0) S.splice(i, 1); } else if (!S.includes(l)) S.push(l); }
    if (on && c && !c.hidden) { L[0].x = c.x - 1.4; L[0].z = c.z - 1.3; L[0].y = 3.4 + (c.leapH || 0); L[0].intensity = 26 * on; L[1].x = c.x + 1.5; L[1].z = c.z + 2.1; L[1].intensity = 20 * on; if (this.beat === 'omen' && this.bt > 3 && this.bt < 4.35) { L[1].x = c.x - 2; L[1].z = c.z + 1.7; L[1].y = 1.5; L[1].intensity = 34; } if (this.beat === 'fight' || (this.beat === 'toll' && !this.lock)) { L[1].x = c.x + 0.8; L[1].z = c.z + 0.8; L[1].y = 2.9 + (c.leapH || 0); L[1].intensity = 13; } if (this.lock) { L[1].x = c.x + 2; L[1].z = c.z + 1.2; L[1].y = 1.9; L[1].intensity = 22; } }
  }
  get boss() { return (this.beat === 'fight' || this.beat === 'toll') && this.crow ? this.crow : null; } // the plate at the foot of the screen
  hideHud() { return !!FILMS[this.beat]; }
  hideTouch() { return !!FILMS[this.beat] || this.beat === 'boon'; }

  say(word, o = {}) { this.word = { text: word, t: 0, hint: HINT[word], color: o.color || COL.white, life: o.life || 0 }; if (o.sound !== null) this.g.sound.play(o.sound || 'toll', { vol: 0.5 }); }
  ok() { if (this.word && !this.word.okT) { this.word.okT = 0.001; this.g.sound.play('uiOk'); } }
  tell(text, dur = 3, color = COL.ice) { this.line = { text, t: 0, dur, color }; } // a small line low on the screen
  go(beat) { this.beat = beat; this.bt = 0; this.step = 0; }
  // once(n, when): true on the frame the beat's clock passes `when`, in order
  at(n, when) { if (this.step === n && this.bt >= when) { this.step++; return true; } return false; }
  shake(a, t) { if (this.g.settings.shake !== false) this.g.r.shake(a, t); }
  flash(k = 0.5, t = 0.12) { this.g.r.post.flash = k; this.g.flashT = t; this.g.atmos.flash(k); }

  filter(inp) {
    const still = { ...inp, mx: 0, mz: 0, attackPressed: false, attackDown: false, attack: false, dashPressed: false, ultPressed: false, healPressed: false };
    if (this.beat === 'road') return { ...still, mz: -0.3 };
    if (FILMS[this.beat] || (this.beat === 'toll' && this.lock)) return still;
    if (this.beat !== 'ult' && this.beat !== 'fight') return { ...inp, ultPressed: false }; // the ultimate waits for its moment
    return inp;
  }

  // ---------------------------------------------------------------- foes
  foe(type, x, z, o = {}) {
    const w = this.g.world, f = w.spawnFoe(type, x, z, { aggro: true, rise: !o.over, passive: !!o.over }); f.maxHp = f.hp = o.hp || f.hp; f.dmgMul = o.dmg ?? 0.5; f.def = { ...f.def, drop: 0 };
    if (o.speed) f.speed = o.speed; if (o.over) { f.leapH = 4; f.anim = 'dash'; f.ai.pose = true; this.drops.push({ f, t: -(o.wait || 0), x0: o.over * 7.4, x1: x, z, big: !!o.big }); f.x = o.over * 7.4; }
    else this.g.fx.dust(x, z, 10);
    this.pack.push(f); return f;
  }
  // over the road's wall: up, across and down
  fall3(dt) {
    for (const D of this.drops) {
      D.t += dt; const k = clamp01(D.t / 0.6), f = D.f; if (f.dead) { D.done = true; continue; }
      f.x = lerp(D.x0, D.x1, k); f.z = D.z; f.leapH = D.t < 0 ? 0 : 3.2 * (1 - k) + Math.sin(k * Math.PI) * 1.6; f.hidden = D.t < 0; f.face = D.x0 > 0 ? -Math.PI / 2 : Math.PI / 2;
      if (k >= 1) { D.done = true; f.leapH = 0; f.ai.passive = false; f.ai.pose = false; f.ai.cd = D.big ? 0.8 : 0.4; this.g.fx.dust(f.x, f.z, D.big ? 30 : 8); if (D.big) { this.g.fx.shockRing(f.x, f.z, 5, [2.2, 2, 1.8], 0.6); this.g.sound.play('boom'); this.g.sound.play('roar', { vol: 0.8 }); this.shake(0.8, 0.6); f.anim = 'roar'; f.animT = 0; } else this.g.sound.play('step'); }
    }
    this.drops = this.drops.filter((D) => !D.done);
  }
  get left() { return this.pack.filter((f) => !f.dead).length; }
  clear() { this.pack = []; }

  // ---------------------------------------------------------------- the beats
  update(dt, evs, inp) {
    const g = this.g, w = g.world, h = this.hero; if (!h) return; this.t += dt; this.bt += dt; const bt = this.bt;
    if (g.ui.clearToasts) g.ui.clearToasts(); // the road's words are its own
    if (this.word) { const W = this.word; W.t += dt; if (W.life && W.t > W.life && !W.okT) W.okT = 0.001; if (W.okT && (W.okT += dt) > 0.5) this.word = null; }
    if (this.line && (this.line.t += dt) > this.line.dur) this.line = null;
    for (const ev of evs) {
      if (ev.type === 'dash' && ev.e === h) this.dashes++;
      if (ev.type === 'special' && this.beat === 'ult' && this.ultT === undefined) { this.ultT = 0; this.ok(); g.zoomPunch = 1.3; }
      if (ev.type === 'hit' && ev.dst === h && this.crow) { this.hurt = (this.hurt || 0) + 1; if (ev.src === this.crow) this.crow.mind.landed = true; }
    }
    for (const ev of evs) if (ev.type === 'leapBack') { g.sound.play('dash', { vol: 0.7 }); g.fx.dust(ev.e.x, ev.e.z, 16); g.fx.shockRing(ev.e.x, ev.e.z, 2.6, [1.4, 1.5, 1.9], 0.35); }
    this.fall3(dt); this.flock.update(dt); this.light(this.beat === 'omen' || this.beat === 'fall' ? 1 : this.beat === 'fight' || this.beat === 'toll' ? 0.75 : 0);
    if (g.atmos.heroLight && !FILMS[this.beat]) g.atmos.heroLight.intensity = 7; // the road is dark: the warden never sinks into it
    if (this.beat !== 'fight' && !h.dead) h.hp = Math.max(h.hp, h.maxHp * 0.35);
    switch (this.beat) {
      case 'road':
        if (this.at(0, 0)) this.flock.go({ x: 0, z: -19, r: 8, y: 9, tall: 6, v: 0.5 });
        if (bt > 3.0 || (bt > 0.8 && this.tapped)) { this.snap = true; this.go('move'); this.z0 = h.z; this.say('MOVE'); this.music = 'explore'; }
        break;
      case 'move':
        if (this.z0 - h.z > 2.5 || Math.abs(h.x) > 3) this.ok();
        if (this.z0 - h.z > 4.5) { this.ok(); this.go('strike'); this.music = 'combat'; for (const [x, z] of [[-1.9, -4.2], [0.3, -5.4], [2.3, -4], [-0.4, -7]]) this.foe('hushed', x, h.z + z, { hp: 62 }); g.sound.play('rise'); g.sound.play('toll', { vol: 0.6 }); this.shake(0.3, 0.4); }
        break;
      case 'strike':
        if (this.at(0, 0.7)) this.say('STRIKE');
        if (this.step === 1 && this.left < 4) { this.ok(); this.step = 2; }
        if (!this.left && bt > 1) { this.clear(); this.go('dash'); }
        break;
      case 'dash': {
        // the executioner: slow, huge, and it hurts. The word comes with his wind-up, never before
        if (this.at(0, 0.9)) { this.axe = this.foe('brute', -1.5, Math.max(-9, h.z - 5), { over: -1, big: true, hp: 360, dmg: 0.6 }); this.dashes = 0; this.swings = 0; g.sound.play('thunder', { vol: 0.8, big: true }); this.flash(0.4); }
        const a = this.axe; if (!a) break;
        if (a.state === 'windup' && !this.warned) { this.warned = true; this.d0 = this.dashes; if (this.swings < 3 || !this.dashes) this.say('DASH', { color: '#9adcf0', sound: 'tele' }); }
        if (this.warned && this.dashes > this.d0) this.ok();
        if (this.warned && a.state !== 'windup' && a.state !== 'attack') { this.warned = false; this.swings++; this.ok(); }
        if (!a.dead && !this.dashes && this.swings < 4) a.hp = Math.max(a.hp, a.maxHp * 0.3); // he waits for the lesson
        if (a.dead) { this.ok(); this.axe = null; this.clear(); this.go('swarm'); }
        break;
      }
      case 'swarm':
        if (this.at(0, 0.9)) { const z = Math.max(-8, Math.min(16, h.z)); for (let i = 0; i < 7; i++) this.foe('ghoul', (i % 2 ? 1 : -1) * (3 + (i % 3) * 0.5), z - 5 + i * 1.3, { over: i % 2 ? 1 : -1, wait: i * 0.28, hp: 30, dmg: 0.4 }); g.sound.play('roar', { vol: 0.5 }); this.tell('YOUR SKILLS STRIKE BY THEMSELVES AS YOU FIGHT', 5); }
        w.meter = Math.max(w.meter, Math.min(96, (7 - this.left) * 12 + 12));
        if (this.step > 0 && !this.left) { this.clear(); this.go('ult'); this.ultT = undefined; }
        break;
      case 'ult':
        // the graveyard empties onto the road
        if (this.at(0, 0.6)) { const z = Math.max(-9, Math.min(16, h.z)); h.z = z; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, r = 5 + (i % 2) * 1.3; this.foe('hushed', Math.max(-5, Math.min(5, h.x + Math.sin(a) * r)), z + Math.cos(a) * r * 1.15, { hp: 60, speed: 1.35, dmg: 0.35 }); } g.sound.play('bigBell'); g.sound.play('rise'); this.shake(0.6, 0.8); }
        if (this.at(1, 1.7)) this.say('ULTIMATE', { color: '#ff7060', sound: 'special' });
        if (this.ultT === undefined) { w.meter = 100; if (h.meter !== undefined) h.meter = 100; if (this.step > 1 && !this.left) this.ultT = 2; }
        else if ((this.ultT += dt) > 2.1) {
          for (const f of this.pack) if (!f.dead) { f.iframes = 0; if (f.state === 'spawn') f.state = 'idle'; w._kill(f, h, { special: true, heavy: true }); }
          if (!this.cleared) { this.cleared = true; g.sound.play('bigBell'); g.fx.shockRing(h.x, h.z, 11, [3, 2.4, 1.4], 0.9); g.fx.embers(h.x, 1, h.z, 70, [3, 1.7, 0.5]); this.flash(0.5); this.shake(0.7, 0.7); this.music = 'none'; this.word = null; }
          if (this.ultT > 3.6) { this.clear(); this.go('boon'); }
        }
        break;
      case 'boon':
        if (this.at(0, 0.2)) this.say('CHOOSE', { color: COL.gold });
        if (this.at(1, 0.8)) g.offerBoon('tutorial', () => { this.word = null; this.go('walk'); w.meter = 0; });
        break;
      case 'walk':
        // the night holds its breath: the rain hangs, the crows come down round the gate
        if (this.at(0, 0.1)) { this.music = 'none'; g.atmos.still = true; if (g.sound.setRain) g.sound.setRain(0.1); this.flock.go({ x: 0, z: -15, r: 5, y: 3, tall: 5, v: 1.3 }); g.sound.play('toll', { vol: 0.7 }); this.tell('THE RAIN HAS STOPPED.', 3.2, COL.dim); }
        if (this.at(1, 2.2)) this.say('WALK ON', { sound: null, color: COL.dim });
        if (this.step > 1) this.tollT = (this.tollT || 0) - dt; if (this.tollT < 0) { this.tollT = 2.6; g.sound.play('toll', { vol: 0.35 }); }
        if (bt > 1.2 && h.z < -4) { this.word = this.line = null; this.go('omen'); }
        break;
      case 'omen': this.omen(dt, h); break;
      case 'fight': this.fight(dt, inp, h); break;
      case 'toll': this.toll(dt, h, inp); break;
      case 'fall': this.fallen(dt, h); break;
      case 'title':
        this.black = 1; this.titleK = ease((bt - 0.9) / 1.2);
        if (this.at(0, 0.7)) { g.sound.play('bigBell'); this.music = 'title'; }
        if (bt > 6.5 || (bt > 2.6 && this.tapped)) this.end();
        break;
    }
    this.tapped = false;
  }

  // ------------------------------------------------------------ the mini boss arrives
  omen(dt, h) {
    const g = this.g, w = g.world;
    if (this.at(0, 0)) { h.x = 0; h.z = -6.5; h.face = Math.PI; h.vx = h.vz = 0; h.hp = h.maxHp; h.tonics = Math.max(2, this.tonics); this.flock.go({ x: 0, z: -13.5, r: 2.6, y: 0.5, tall: 13, v: 3.4 }, 2.2); g.sound.play('vanish', { vol: 1 }); }
    if (this.at(1, 1.9)) {
      this.crow = spawnCrow(w, 0, -13, { hp: 1150, dmg: 1.3, stage: (c, st) => this.stage(c, st), open: (why) => this.opened(why), back: (b) => this.sentBack(b), rest: (c) => this.breath(c), move: (c, id) => this.moved(c, id) });
      const c = this.crow; c.leapH = 26; c.ai.pose = true; c.anim = 'dash'; c.wing = 1; c.iframes = 99; g.sound.play('dash', { vol: 0.9 });
    }
    const c = this.crow;
    if (c && this.step === 2) { const k = clamp01((this.bt - 1.9) / 1.15); c.leapH = 26 * (1 - k * k); }
    if (this.at(2, 3.05)) {
      c.leapH = 0; c.anim = 'kneel'; c.animT = 0; c.wing = 1; g.fx.shockRing(c.x, c.z, 10, [2.4, 2.4, 2.9], 0.9); g.fx.shockRing(c.x, c.z, 4, [3, 3, 3.2], 0.5); g.fx.mist(c.x, 0.6, c.z, 60, [0.32, 0.34, 0.4]);
      if (g.fx.debris) g.fx.debris(c.x, 0.3, c.z, 26); this.flash(0.6, 0.1); g.sound.play('boom'); g.sound.play('thunder', { vol: 1, big: true }); this.shake(1, 0.9); g.atmos.still = false; if (g.sound.setRain) g.sound.setRain(1);
      this.flock.go({ x: 0, z: -13, r: 9, y: 5, tall: 6, v: 1.5 }, 5);
    }
    if (this.at(3, 4.35)) { c.anim = 'rise'; c.animT = 0; c.wing = 0.6; this.nameT = 0; g.sound.play('bigBell', { vol: 0.8 }); this.music = 'boss'; }
    if (this.at(4, 5.2)) { c.anim = 'roar'; c.animT = 0; c.wing = 1; g.sound.play('roar', { vol: 1 }); this.shake(0.5, 0.8); g.fx.shockRing(c.x, c.z, 6, [2.6, 1.2, 1.1], 0.6); }
    if (this.nameT !== undefined) this.nameT += dt;
    if (c && this.bt > 1.9) c.face = Math.atan2(h.x - c.x, h.z - c.z);
    if (this.bt > 7.1 || (this.tapped && this.bt > 3.6)) {
      if (this.step < 5) { this.music = 'boss'; c.leapH = 0; g.atmos.still = false; }
      this.nameT = undefined; c.ai.pose = false; c.anim = 'idle'; c.wing = 0.1; c.iframes = 0; c.think = (W, e, s) => c.mind.think(W, e, s); this.snap = true; this.hurt = 0; this.go('fight'); this.say('SURVIVE', { color: '#ff7060', life: 1.8, sound: null });
    }
  }

  // ------------------------------------------------------------ the fight
  fight(dt, inp, h) {
    const g = this.g, c = this.crow;
    if (this.down) { this.rise(dt, inp, h); return; }
    if (h.hp < h.maxHp * 0.45 && h.tonics > 0 && !this.drank && h.state !== 'heal') { if (!this.word) this.say('DRINK', { color: '#ff9a90', sound: null }); }
    if (this.word && this.word.text === 'DRINK' && (h.state === 'heal' || h.hp > h.maxHp * 0.6)) { this.drank = true; this.ok(); }
    if (c.phase === 3 && (this.boltT = (this.boltT ?? 2) - dt) < 0) { this.boltT = 3 + Math.random() * 3; g.atmos.flash(0.7); g.sound.play('thunder', { vol: 0.5 }); }
    c.mind.watch(g.world, c, dt);
    // the shield cracks as it is struck
    if (c.phase === 1 && !c.bare) { const k = Math.min(3, Math.floor((1 - (c.hp / c.maxHp - STAGES[0]) / (1 - STAGES[0])) * 4)); if (k > c.crack) { c.crack = k; g.sound.play('clang', { vol: 0.8 }); if (g.fx.debris) g.fx.debris(c.x, 1.1, c.z, 6 + k * 4); this.shake(0.25, 0.2); } }
    this.flock.go({ x: c.x, z: c.z, r: c.phase === 3 ? 6 : 9, y: c.phase === 3 ? 2.6 : 5.5, v: 0.9 + c.phase * 0.5 });
  }
  // the first of each kind of move is named by what to do about it
  moved(c, id) {
    const S = this.seen || (this.seen = {}), first = !S[id]; S[id] = 1; if (!first) return;
    if (id === 'feathers') this.say('STRIKE THEM BACK', { color: COL.gold, sound: null, life: 1.6 });
    else if (id === 'storm') this.say('LEAD IT TO HIM', { color: '#9adcf0', sound: null, life: 2.4 });
    else if (id === 'thrust' || id === 'dive') this.say('DASH', { color: '#9adcf0', sound: null, life: 1.1 });
  }
  sentBack(b) { const g = this.g; g.sound.play('clang', { vol: 0.6 }); g.fx.sparks(b.x, 1.1, b.z, b.face, 8); this.backs = (this.backs || 0) + 1; if (this.word && this.word.text === 'STRIKE THEM BACK') this.ok(); }
  breath() { if ((this.breaths = (this.breaths || 0) + 1) <= 2 && !this.word) this.say('NOW STRIKE', { color: COL.gold, sound: null, life: 1.1 }); }
  opened(why) {
    const c = this.crow, g = this.g; if (this.beat !== 'fight') return; this.opens = (this.opens || 0) + 1; c.wing = 0.3;
    this.say(why === 'shield' ? 'SHIELD BROKEN' : why === 'storm' ? 'THE STORM TAKES HIM' : "HE'S OPEN", { color: COL.gold, sound: 'clang', life: why === 'shield' || why === 'storm' ? 1.8 : 1.2 }); g.fx.shockRing(c.x, c.z, 3, [3, 2.4, 1], 0.4); if (g.fx.debris && why !== 'storm') g.fx.debris(c.x + Math.sin(c.face), 0.2, c.z + Math.cos(c.face), 8); this.shake(0.3, 0.25);
  }
  stage(c, st) {
    const g = this.g, h = this.hero; if (st >= 3) { this.go('toll'); return; }
    // the shield goes first: it bursts, and he is open for a good while before the wings come out
    if (st === 1 && !c.bare) { c.bare = true; c.hpFloor = Math.ceil(c.maxHp * 0.6); g.world._stagger(c, 2.3); if (g.fx.debris) g.fx.debris(c.x, 1, c.z, 34); g.fx.sparks(c.x, 1.1, c.z, c.face, 24); g.sound.play('clang', { vol: 1 }); g.sound.play('boom', { vol: 0.8 }); g.zoomPunch = 1.35; c.mind.q = []; c.mind.busy = false; c.mind.last = null; this.opened('shield'); return; }
    c.phase = st + 1; c.mind.rest(1.9, 'roar'); c.iframes = 1.9; c.wing = 1; c.poise = c.maxPoise; this.word = null;
    g.sound.play('roar', { vol: 1 }); g.sound.play('thunder', { vol: 0.9, big: true }); this.flash(0.5); this.shake(0.8, 0.8); g.zoomPunch = 1.35;
    g.fx.shockRing(c.x, c.z, 7, [2.8, 1.3, 1.1], 0.7); g.fx.mist(c.x, 1, c.z, 40, [0.1, 0.1, 0.14]);
    if (h && !h.dead) { const dx = h.x - c.x, dz = h.z - c.z, L = Math.hypot(dx, dz) || 1; h.kbx = dx / L * 13; h.kbz = dz / L * 13; h.iframes = Math.max(h.iframes, 0.8); }
    this.tell(st === 1 ? 'HE OPENS HIS WINGS' : 'THE STORM COMES TO HIM', 2.8, '#ff9a80');
  }
  // the warden falls before the last stage: on one knee, and up again. After that, a fall is the end of the fight
  onFall(e) {
    e.hp = 1; e.state = 'idle'; e.atk = null; e.status = {};
    if (this.beat !== 'fight') { e.hp = Math.round(e.maxHp * 0.4); e.iframes = 1.5; return true; }
    if (this.falls >= 2) { this.startFall(); return true; }
    this.falls++; this.down = { t: 0, n: 0 }; e.dead = true; e.deadT = 0; e.anim = 'kneel'; e.animT = 0; this.g.sound.play('heroHurt'); this.g.sound.play('toll', { vol: 0.9 }); this.shake(0.6, 0.5); this.say('GET UP', { color: '#ff7060', sound: null }); return true;
  }
  rise(dt, inp, h) {
    const g = this.g, D = this.down; D.t += dt; h.deadT = 0; g.r.post.desat = 0.7; g.r.post.hurt = Math.max(g.r.post.hurt, 0.4);
    if (D.t > 0.5 && inp && (inp.attackPressed || inp.confirm || (inp.taps && inp.taps.length))) { D.n++; g.sound.play('toll', { vol: 0.3 + D.n * 0.1 }); g.fx.embers(h.x, 0.6, h.z, 10, [3, 2, 0.8]); this.shake(0.15 * D.n, 0.2); if (this.word) this.word.hit = 0.08; }
    if (D.n < 5 && D.t < 4.5) return;
    this.down = null; h.dead = false; h.state = 'idle'; h.anim = 'idle'; h.hp = Math.round(h.maxHp * 0.8); h.iframes = 2; h.tonics = Math.max(h.tonics, 1); this.drank = false; g.r.post.desat = 0; this.ok();
    const c = this.crow, w = g.world; w.hazards.length = 0; w.projs.length = 0; const dx = c.x - h.x, dz = c.z - h.z, L = Math.hypot(dx, dz) || 1; if (c.state === 'idle') { c.mind.rest(1.1); } c.kbx = dx / L * 14; c.kbz = dz / L * 14;
    g.sound.play('bigBell'); this.flash(0.4); g.fx.shockRing(h.x, h.z, 6, [3, 2.5, 1.4], 0.6); g.fx.embers(h.x, 1, h.z, 50, [3, 2, 0.7]); w.meter = Math.min(100, w.meter + 40);
  }

  // ------------------------------------------------------------ the last toll: nobody walks away from this one
  toll(dt, h, inp) {
    const g = this.g, w = g.world, c = this.crow;
    if (this.at(0, 0)) {
      c.think = null; c.ai.passive = true; c.ai.pose = true; c.state = 'idle'; c.atk = null; c.tele = null; c.iframes = 99; c.anim = 'roar'; c.animT = 0; c.wing = 1; w.hazards.length = 0; w.projs.length = 0; this.word = this.line = null; this.music = 'none';
      g.sound.play('roar', { vol: 1 }); g.sound.play('bigBell'); this.shake(0.6, 1); this.say('THE LAST TOLL', { color: '#ff4a3a', sound: null });
    }
    h.iframes = 9; if (this.lock) { this.clash(dt, inp, h); return; }
    const up = clamp01((this.bt - 0.7) / 0.5), dn = clamp01((this.bt - 2.35) / 0.35); if (this.bt > 0.7) { c.anim = 'dash'; c.leapH = 20 * up * up * (1 - dn * dn); if (dn > 0) { c.x = h.x; c.z = h.z - 1.75; c.face = 0; } }
    if (this.at(1, 0.7)) { g.sound.play('dash', { vol: 1 }); g.fx.shockRing(c.x, c.z, 4, [2.4, 2.4, 3], 0.4); g.fx.dust(c.x, c.z, 24); w.addHazard({ shape: 'circle', x: h.x, z: h.z, r: 11, warn: 2.0, life: 0.3, dmg: 0, src: c, kind: 'toll' }); }
    this.flock.go({ x: h.x, z: h.z, r: lerp(6, 2.4, clamp01(this.bt / 2.6)), y: 0.2, tall: 5, v: 4.6 }, 4);
    if ((this.beatT = (this.beatT ?? 0.6) - dt) < 0) { this.beatT = Math.max(0.16, 0.6 - this.bt * 0.18); g.sound.play('toll', { vol: 0.5 + this.bt * 0.15 }); this.shake(0.12 + this.bt * 0.1, 0.2); }
    if (this.bt > 2.7) {
      h.x = Math.max(-3, Math.min(3, h.x)); c.x = h.x; c.z = h.z - 1.75; c.leapH = 0; h.face = Math.PI; h.vx = h.vz = 0; h.state = 'idle'; h.atk = null; this.lock = { t: 0, n: 0, p: 0.45 }; w.hazards.length = 0;
      this.flash(0.5); this.shake(0.9, 0.5); g.sound.play('clang', { vol: 1 }); g.sound.play('boom'); g.fx.shockRing(h.x, h.z, 7, [3, 2.4, 1.6], 0.6); g.zoomPunch = 1.5; this.say('HOLD', { color: '#ff7060', sound: null });
    }
  }
  // blade on blade: every tap pushes him back a little. He wins it whatever happens, but a warden who holds breaks his mask
  clash(dt, inp, h) {
    const g = this.g, c = this.crow, K = this.lock; K.t += dt; K.p = Math.max(0, K.p - dt * 0.3);
    if (inp && (inp.attackPressed || inp.confirm || (inp.taps && inp.taps.length))) { K.n++; K.p = Math.min(1, K.p + 0.13); g.fx.sparks(h.x, 1.25, h.z - 0.85, Math.random() * 6.28, 12); g.sound.play('clang', { vol: 0.35 + K.p * 0.4 }); this.shake(0.12 + K.p * 0.25, 0.15); if (this.word) this.word.hit = 0.08; }
    if ((K.s = (K.s || 0) - dt) < 0) { K.s = 0.09; g.fx.sparks(h.x, 1.25, h.z - 0.85, Math.random() * 6.28, 3); }
    h.state = 'idle'; h.anim = 'parry'; h.animT = 0.12 + Math.sin(this.t * 40) * 0.008; h.kbx = h.kbz = 0; c.anim = 'fslash'; c.animT = 0.55 + Math.sin(this.t * 37) * 0.01; c.wing = 1; c.x = h.x + Math.sin(this.t * 31) * 0.02; c.z = h.z - 1.55 - K.p * 0.45; g.r.post.hurt = Math.max(g.r.post.hurt, (1 - K.p) * 0.7);
    this.flock.go({ x: h.x, z: h.z - 0.8, r: 6.5, y: 3.2, tall: 6, v: 3 }, 6);
    if (!K.won && K.n >= 6 && K.t > 1.1) { K.won = K.t; c.cracked = true; if (g.fx.debris) g.fx.debris(c.x, 1.9, c.z + 0.4, 14); g.fx.sparks(c.x, 2, c.z + 0.4, 0, 26); g.sound.play('clang', { vol: 1 }); g.sound.play('roar', { vol: 0.7 }); this.flash(0.35); this.shake(0.8, 0.4); this.say('HIS MASK BREAKS', { color: COL.gold, sound: null }); }
    if (K.t > (K.won ? K.won + 1.0 : 2.8)) { this.lock = null; this.startFall(); }
  }
  startFall() {
    const g = this.g, w = g.world, h = this.hero, c = this.crow; this.down = null; this.word = this.line = null; this.music = 'none'; w.hazards.length = 0; w.projs.length = 0;
    c.think = null; c.ai.passive = true; c.ai.pose = true; c.state = 'idle'; c.atk = null; c.tele = null; c.iframes = 99; c.leapH = 0; c.status = {}; c.kbx = c.kbz = 0; c.phase = Math.max(2, c.phase); // the shield is long gone
    h.x = Math.max(-2, Math.min(2, h.x)); h.z = Math.max(-11, Math.min(12, h.z)); c.x = h.x; c.z = h.z - 2.5; c.face = 0; c.anim = 'idle'; c.animT = 0; c.wing = 1; c.vx = c.vz = 0;
    h.dead = true; h.deadT = 0; h.hp = 1; h.status = {}; h.atk = null; h.face = Math.PI; h.vx = h.vz = h.kbx = h.kbz = 0; h.anim = 'kneel'; h.animT = 0;
    this.go('fall'); this.flash(1, 0.16); this.shake(1, 1); g.sound.play('slashA', { vol: 1 }); g.sound.play('boom'); g.sound.play('bigBell');
    g.fx.shockRing(h.x, h.z, 10, [3, 1.4, 1.2], 0.9); g.fx.mist(h.x, 0.6, h.z, 50, [0.16, 0.16, 0.2]); this.flock.go({ x: h.x, z: c.z - 1, r: 6, y: 3.4, tall: 4, v: 0.8 }, 3);
  }
  fallen(dt, h) {
    const g = this.g, c = this.crow, bt = this.bt; h.deadT = 0; g.r.post.desat = 0.45; const lead = g.save.hero;
    if (this.at(0, 1.5)) c.wing = 0.25;
    if (this.at(1, 2.5)) this.voice = { t: 0, text: lead === 'warden' ? 'OATHBREAKER. YOU SWORE NEVER TO COME BACK.' : 'TURN BACK. THE BELL IS SILENT BY OATH.' }; // docs/STORY_BIBLE.md
    if (this.at(2, 5.3)) { this.voice = null; c.face = Math.PI; g.sound.play('equip'); }
    if (this.at(3, 6.0)) { c.hidden = true; g.sound.play('vanish', { vol: 1 }); g.fx.mist(c.x, 1, c.z, 60, [0.08, 0.08, 0.11]); this.flock.go({ x: c.x, z: c.z, r: 0.8, y: 0.3, tall: 2.4, v: 3 }, 30); }
    if (this.at(4, 6.2)) this.flock.go({ x: 0, z: c.z - 14, r: 7, y: 11, tall: 6, v: 1 }, 1.6);
    if (this.at(5, 6.7)) { h.anim = 'die'; h.animT = 0; g.sound.play('death'); }
    if (this.voice) this.voice.t += dt;
    this.black = clamp01((bt - 7.3) / 0.9);
    if (bt > 8.5 || (this.tapped && bt > 2.2)) { this.voice = null; this.fell = true; this.go('title'); }
  }

  tap() { this.tapped = true; }
  skip() { this.word = this.line = this.voice = null; this.end(); } // from the pause menu
  end() {
    if (this.done) return; this.done = true; const g = this.g, w = g.world, h = this.hero;
    if (g.atmos.heroLight) g.atmos.heroLight.intensity = 1; g.markSeen('tutorial'); g.markSeen('crow'); w.onFall = null; w.hazards.length = 0; w.projs.length = 0; w.ents = w.ents.filter((e) => e === h || e.team !== 'foe'); g.atmos.still = false; if (g.sound.setRain) g.sound.setRain(1); g.r.post.desat = 0; this.light(0);
    // the night costs nothing: whole again
    h.dead = false; h.state = 'idle'; h.anim = 'idle'; h.leapH = 0; h.hp = h.maxHp; h.tonics = Math.max(this.tonics, h.tonics); w.meter = 0; g.keepHero();
    const go = () => { g.leaving = true; g.fadeOut = 0; g.after(0.7, () => { g.leaving = false; g.duelOn = false; g.tutorial = null; g.openMap(); }); };
    // the first time: the three wardens meet at the gate (prologue.meet), then the map (docs/lore/CAMPAIGN.md)
    if (g.playScene && !g.seen('prologue.meet')) { g.pendingScene = 'meet'; g.after(0.4, () => g.playScene('prologue.meet', { fell: !!this.fell }, () => { g.pendingScene = null; this.black = 1; g.go('play'); go(); })); } else go();
  }

  // ---------------------------------------------------------------- the camera: films through the cinema's lens; the
  // waves on the game's own camera (null); the fight a little closer, between the two of them
  camera() {
    const h = this.hero, c = this.crow, t = this.bt; if (!h) return null; const snap = this.snap; this.snap = false;
    const film = (L) => ({ target: new V3(L.look[0], 0, L.look[2]), zoom: 1, snap: true, lens: { fog: [9, 85], sky: MOON, ...L } });
    if (this.beat === 'road') { const k = ease(t / 3.2); return film({ pos: [h.x + lerp(1.5, 0.9, k), lerp(0.35, 1.5, k), h.z + lerp(2.4, 4.2, k)], look: [h.x - 0.5, lerp(2.0, 1.9, k), h.z - 9], fov: lerp(44, 52, k), roll: lerp(-3, 0, k) }); }
    if (this.beat === 'omen') {
      if (t < 1.9) { const k = ease(t / 1.9); return film({ pos: [h.x + 1.1, lerp(0.5, 0.8, k), h.z + lerp(3.2, 2.0, k)], look: [-1.6, lerp(3.0, 5.4, k), -14], fov: 56, sky: STORM }); } // over the shoulder: a pillar of crows
      if (t < 3.05) { const k = (t - 1.9) / 1.15; return film({ pos: [0.6, 0.4, -9.2], look: [0, lerp(24, 3, k * k), -13], fov: 58, roll: lerp(14, 0, k), sky: STORM }); } // the sky opens: something falls out of it
      if (t < 4.35) { const k = out((t - 3.05) / 1.3); return film({ pos: [lerp(-4.2, -3.6, k), 0.45, lerp(-9.2, -9.8, k)], look: [0.2, 1.1, -13], fov: 50, roll: -4, sky: LAND }); }
      const k = ease((t - 4.35) / 2.6); return film({ pos: [lerp(1.7, 1.15, k), lerp(0.5, 0.32, k), lerp(-9.6, -10.3, k)], look: [lerp(0.75, 0.62, k), lerp(1.8, 2.25, k), -13], fov: 58, sky: STORM }); // he rises, the moon behind him
    }
    if (this.beat === 'fall') {
      if (t < 2.1) { const k = out(t / 2.1); return film({ pos: [h.x + lerp(3.4, 2.7, k), 0.4, h.z + lerp(1.0, 0.5, k)], look: [h.x, 1.15, h.z - 1.1], fov: 48, roll: lerp(7, 2, k), sky: STORM }); }
      if (t < 6.0) { const k = ease((t - 2.1) / 3.9); return film({ pos: [h.x + lerp(1.55, 1.4, k), lerp(0.7, 0.55, k), h.z + lerp(1.15, 0.95, k)], look: [h.x + 0.05, lerp(1.75, 1.95, k), c.z], fov: lerp(60, 54, k), sky: STORM }); } // from the knee, looking up at him
      const k = ease((t - 6.0) / 2.3); return film({ pos: [h.x + 0.4, lerp(3.2, 5.6, k), h.z + lerp(4.2, 3.4, k)], look: [h.x, 0.2, h.z + lerp(0.1, 0.7, k)], fov: 50, roll: lerp(0, 12, k), sky: STORM });
    }
    if (this.lock) { const K = this.lock, k = clamp01(K.t / 2.6); return film({ pos: [h.x + lerp(2.35, 2.0, k), lerp(0.75, 1.0, k), h.z + lerp(0.75, 0.35, k)], look: [h.x - 0.25, 1.45, h.z - 0.95], fov: 50, roll: 4 - 6 * K.p, sky: CLASH }); }
    if (this.beat === 'title') return film({ pos: [h.x, 2, h.z + 4], look: [h.x, 6, h.z - 9], fov: 50 });
    if (c && (this.beat === 'fight' || this.beat === 'toll')) { const d = Math.hypot(h.x - c.x, h.z - c.z); return { target: new V3(lerp(h.x, c.x, 0.45), 0.4, lerp(h.z, c.z, 0.45)), zoom: this.down ? 1.45 : Math.max(0.96, Math.min(1.22, 7 / Math.max(4, d))), snap }; }
    return snap ? { target: new V3(h.x, 0, h.z), zoom: 1, snap: true } : null;
  }

  // ---------------------------------------------------------------- the words: one at a time, always in the same place
  // (the low third, over the boss's plate, under the fight and between the thumbs), on a dark plate
  wordY(ui, h) { return Math.round(ui.h - (this.boss ? 34 : 20) - h - 4); }
  draw(ui, dt) {
    const g = this.g, W = ui.w, H = ui.h;
    if (FILMS[this.beat] && this.black < 1) ui.letterbox(1);
    if (this.beat === 'omen' && this.nameT !== undefined) drawNameCard(ui, 'THE CROW-MASKED WARDEN', 'KEEPER OF THE OLD ROAD', this.nameT, 2.8, 'right');
    const wd = this.word;
    if (wd && !FILMS[this.beat]) {
      const a = Math.min(1, wd.t * 5) * (wd.okT ? Math.max(0, 1 - wd.okT * 2.2) : 1);
      if (a > 0.01) {
        const sc = Math.max(2, Math.min(3, Math.floor(W * 0.4 / Math.max(1, ui.measure(wd.text)))));
        const mode = g.inputMode, hint0 = wd.hint && (wd.hint[mode] ?? wd.hint.key), hint = hint0 && hint0 !== wd.text ? hint0 : null; const hh = sc * 7 + (hint ? 13 : 0), y = this.wordY(ui, hh); const pop = wd.t < 0.1 || (wd.hit = Math.max(0, (wd.hit || 0) - dt)) > 0 ? (ui.measure(wd.text, sc + 1) < W * 0.5 ? 1 : 0) : 0; // a long word never grows into the buttons
        ui.plate(W / 2, y - 6, Math.max(ui.measure(wd.text, sc), hint ? ui.measure(hint) : 0) + 34, hh + 11, a * 0.8);
        ui.text(wd.text, W / 2, y - pop * 6, { align: 'center', scale: sc + pop, color: wd.okT ? COL.gold : wd.color, alpha: a });
        if (hint) ui.text(hint, W / 2, y + sc * 7 + 5, { align: 'center', color: COL.text, alpha: a * 0.85 });
        // on a phone the button itself calls: rings closing on it
        const b = wd.hint && wd.hint.btn && g.input.touchMode && !wd.okT && (g.input.layout || []).find((x) => x.id === wd.hint.btn);
        if (b && ui.ring) for (let i = 0; i < 2; i++) { const k = (this.t * 1.3 + i * 0.5) % 1; const a0 = ui.g.globalAlpha; ui.g.globalAlpha = a0 * k; ui.ring(b.x, b.y, Math.round(b.r + 2 + (1 - k) * 12), wd.color); ui.g.globalAlpha = a0; }
      }
    }
    if (this.line && !(wd && !FILMS[this.beat])) { const L = this.line, a = Math.min(1, L.t * 4, (L.dur - L.t) * 3); ui.wrapEven(L.text, Math.min(W - 160, 250)).forEach((l, i, A) => { const y = this.wordY(ui, A.length * 10); if (!i) ui.plate(W / 2, y - 4, Math.max(...A.map((x) => ui.measure(x))) + 20, A.length * 10 + 6, a * 0.75); ui.text(l, W / 2, y + i * 10, { align: 'center', color: L.color, alpha: a }); }); }
    if (this.voice) { const y = Math.round(H * 0.78); ui.text('THE CROW-MASKED WARDEN', W / 2, y, { align: 'center', color: '#b4bac4', alpha: Math.min(1, this.voice.t * 3) }); ui.text(this.voice.text, W / 2, y + 11, { align: 'center', color: COL.white, alpha: Math.min(1, this.voice.t * 3) }); }
    if (this.black > 0) ui.rect(0, 0, W, H, `rgba(0,0,0,${this.black.toFixed(2)})`);
    if (this.beat === 'title' && this.titleK > 0) {
      const a = this.titleK, sc = Math.max(3, Math.min(7, Math.floor((W - 40) / Math.max(1, ui.measure('BELLMOURN'))))), ly = Math.round(H * 0.42 - sc * 4);
      ui.logo(W / 2, ly, a, sc); ui.text('RING THE BELL. BRING THE DAWN.', W / 2, ly + sc * 9 + Math.max(10, sc * 3), { align: 'center', color: COL.gold, alpha: clamp01((this.titleK - 0.5) * 2) });
      if (this.bt > 2.8 && !this.done) ui.text(g.inputMode === 'touch' ? 'TAP TO GO ON' : 'ENTER TO GO ON', W / 2, H - 14, { align: 'center', color: '#6a6252', alpha: 0.5 + 0.3 * Math.sin(this.t * 3) });
    }
  }
}
