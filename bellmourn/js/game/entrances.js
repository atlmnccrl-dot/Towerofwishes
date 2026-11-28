// Every boss's way into its own arena, as a little film (the Gaoler's is in bosses4.js: out of his gaol). Each
// uses what stands in that arena (world/props/sites.js builds the pieces into the level; the level's
// boss.entries[type] names them and gives the places) and is shot as a list of camera shots: where the camera
// looks, from what angle, how close, cut by cut. Anywhere else (an echo of the boss in another arena) the plain
// entrance of bosses4.js / bosses5.js ENTRANCES plays instead.
//
// SITE[type] = { kind, dur, ownRoar, cam(t, e), script(w, e, t, F, st), finish(w, e, st) } as in bosses4.js
// (bossEntrance wraps it: st.home, st.put, st.anim, st.every; F(fn) runs fn with the fx when there is one).
// PROPOSAL: every entrance.

const TAU = Math.PI * 2, S = Math.sin, C = Math.cos;
const clamp01 = (k) => Math.max(0, Math.min(1, k));
const ease = (k) => k * k * (3 - 2 * k);
const easeOut = (k) => 1 - (1 - k) * (1 - k);
const lerp = (a, b, k) => a + (b - a) * k;
const once = (st, key, fn) => { if (!st.fired.has(key)) { st.fired.add(key); fn(); } };
const site = (w, e, what, arg, o = {}) => w.emit('site', { mark: e.entry.mark, do: what, arg, ...o });
const roar = (w, e, st, F, col = [2.6, 2.0, 1.2], r = 6, quiet = false) => once(st, 'roar', () => { if (!quiet) { w.emit('bossRoar', { e }); w.emit('shake', { amt: 1.2 }); } F((fx) => fx.shockRing(e.x, e.z, r, col, 0.6)); });

// A shot list: each entry is one shot, cut to at its time t: { t, at: [x, y, z] | (B, e) => [x, y, z] (omit: the
// boss), lift (with the boss: how far above its feet), yaw, pitch, zoom, to: { at, yaw, pitch, zoom, lift } (where
// the shot has drifted by the time the next begins), cut: false (no cut: it carries on from the last shot's end) }.
export function shots(list) {
  return (t, e) => {
    const B = e.entry || {}; let i = 0; while (i + 1 < list.length && t >= list[i + 1].t) i++;
    const s = list[i]; const end = i + 1 < list.length ? list[i + 1].t : (s.end ?? s.t + 2); const k = ease(clamp01((t - s.t) / Math.max(0.01, end - s.t)));
    const pt = (a) => (typeof a === 'function' ? a(B, e) : a); const T = s.to || {};
    const a0 = pt(s.at), a1 = pt(T.at) || a0; let cut = 0; for (let j = 0; j <= i; j++) if (list[j].cut !== false) cut = j;
    const y0 = pt(s.yaw) ?? 45, y1 = pt(T.yaw) ?? y0; // (an angle may be a function too: in front of the boss, whichever way its arena faces)
    const out = { cut, yaw: lerp(y0, y1, k), pitch: lerp(s.pitch ?? 18, T.pitch ?? s.pitch ?? 18, k), zoomAbs: lerp(s.zoom ?? 1.3, T.zoom ?? s.zoom ?? 1.3, k), clear: s.clear };
    if (a0) out.at = { x: lerp(a0[0], a1[0], k), y: lerp(a0[1], a1[1], k), z: lerp(a0[2], a1[2], k) }; else out.lift = lerp(s.lift ?? 0, T.lift ?? s.lift ?? 0, k);
    return out;
  };
}
const home = (y = 1.4) => (B, e) => { const h = (e.ai.entr && e.ai.entr.home) || e; return [h.x, y, h.z]; };
// the camera angle that looks the boss in the face (plus d degrees round)
const front = (d = 0) => (B, e) => { const h = (e.ai.entr && e.ai.entr.home) || e; return h.face * 180 / Math.PI + d; };

export const SITE = {
  // ------------------------------------------------------------------ Gallows Gate: the Gaoler
  // He breaks out of his gaol (props/gaol.js): the bricked-up door of the gaol-house shudders under three blows from
  // inside, light in its seams, blocks knocked clean out of it; then it bursts, its own blocks fly across the square,
  // and he charges out of the dark across the cobbles, skids to a stop where he fights, turns on the warden and roars.
  gaoler: { kind: 'wall', dur: 5.2, ownRoar: true, nameAt: 3.85,
    finish(w, e) { w.emit('breach', { mark: e.entry.mark, burst: true, quiet: true }); },
    cam(t, e) {
      const B = e.entry;
      // on the door while he pounds it (from the square's far side, low); then with him as he runs; then round to his face
      if (t < 1.9) return { zoom: 1.5 + 0.2 * (t / 1.9), yaw: 84 - 6 * (t / 1.9), pitch: 12, at: { x: B.door.x + 0.6, y: 2.1, z: B.door.z } }; // face on: the door, the warden's back below
      const k = ease(clamp01((t - 1.9) / 1.6)); return { zoom: lerp(1.6, 1.3, k), yaw: lerp(78, 40, ease(clamp01((t - 2.0) / 2.4))), pitch: lerp(12, 20, k) };
    },
    script(w, e, t, F, st) {
      const B = e.entry;
      const D = B.door, I = B.inside; const BURST = 1.9, RUN = 1.45, STOP = BURST + RUN;
      // three blows from inside, each harder: the brickwork jumps, mortar dust falls from the lintel
      for (const [key, at, k] of [['h1', 0.45, 0.7], ['h2', 1.0, 1.0], ['h3', 1.5, 1.5]]) if (t >= at) once(st, key, () => {
        w.emit('breach', { mark: B.mark, hit: k }); w.emit('shake', { amt: 0.35 * k });
        F((fx) => { fx.dust(D.x + 0.4, D.z, 10 + 8 * k); fx.emit(D.x + 0.2, 3.7, D.z, { n: Math.round(14 * k), speed: 1.2, life: 0.7, grav: 9, color: [0.5, 0.47, 0.44], size: 1 }); if (k > 1) fx.debris(D.x + 0.3, 2.6, D.z, 5, [0.3, 0.28, 0.32], { ang: Math.PI / 2, speed: 3, size: 0.12 }); });
      });
      if (t < BURST) { e.hidden = true; st.put(I.x, I.z); return; }
      // through: the door's own blocks fly; dust rolls out; he is already running
      once(st, 'burst', () => {
        w.emit('breach', { mark: B.mark, burst: true }); w.emit('shake', { amt: 1.6 });
        F((fx) => { fx.debris(D.x + 0.4, 1.6, D.z, 30, [0.3, 0.28, 0.32], { ang: Math.PI / 2, speed: 9, size: 0.16 }); fx.mist(D.x + 0.6, 1.2, D.z, 60, [0.42, 0.42, 0.46]); fx.mist(D.x + 2, 0.6, D.z, 30, [0.36, 0.36, 0.4]); fx.shockRing(D.x + 0.6, D.z, 5, [1.8, 1.6, 1.4], 0.5); fx.embers(D.x, 1.2, D.z, 24, [3, 1.4, 0.4]); });
      });
      e.hidden = false; const dirA = Math.atan2(st.home.x - I.x, st.home.z - I.z);
      if (t < STOP) {
        // the charge: flat out, slowing only at the end; cobbles jump under him
        const k = clamp01((t - BURST) / RUN); const kk = 1 - Math.pow(1 - k, 1.7);
        st.put(lerp(I.x, st.home.x, kk), lerp(I.z, st.home.z, kk)); e.face = dirA; st.anim('charge', (t - BURST) * 1.2 + 0.85);
        if (st.every(0.07, 'dust')) F((fx) => fx.dust(e.x, e.z, k > 0.7 ? 10 : 5));
        if (st.every(0.24, 'step')) w.emit('shake', { amt: 0.4 });
        if (k > 0.72) once(st, 'skid', () => F((fx) => { fx.mist(e.x, 0.4, e.z, 24, [0.4, 0.4, 0.44]); fx.debris(e.x, 0.3, e.z, 10, [0.34, 0.36, 0.42], { ang: dirA, speed: 5, size: 0.1 }); }));
        return;
      }
      // he stops, turns his lantern on the warden, and roars
      st.put(st.home.x, st.home.z); const tk = ease(clamp01((t - STOP) / 0.45)); let da = st.home.face - dirA; da = Math.atan2(Math.sin(da), Math.cos(da)); e.face = dirA + da * tk;
      if (t < STOP + 0.5) st.anim('idle', t - STOP);
      else { once(st, 'roar', () => { w.emit('bossRoar', { e }); w.emit('shake', { amt: 1.2 }); F((fx) => fx.shockRing(e.x, e.z, 6, [2.6, 1.8, 0.8], 0.6)); }); st.anim('roar', t - STOP - 0.5); }
    } },

  // ------------------------------------------------------------------ Lantern Row: Mother Tallow
  // She is the square's candles. The ring flares, candle after candle, round the stones; seen from above, wax runs
  // in from every one of them and draws a white wheel; in the middle it heaps up taller than a man; the heap splits
  // and slides away and she rises out of it, wax running off her, and the candles of her crown catch one by one.
  tallow: { kind: 'wax', dur: 6.4, ownRoar: true, nameAt: 5.0,
    cam: shots([
      { t: 0, at: home(0.9), yaw: 40, pitch: 11, zoom: 1.25, to: { yaw: 58, zoom: 1.35 } },                 // low across the ring: the candles flare
      { t: 1.5, at: home(0), yaw: 45, pitch: 74, zoom: 1.25, to: { zoom: 1.5, yaw: 60 } },                    // from above: the wheel of wax draws itself
      { t: 3.1, at: home(1.5), yaw: 104, pitch: 7, zoom: 1.9, to: { at: home(2.1), yaw: 84, zoom: 2.0 } },    // low, in front of her: the heap, and her out of it
      { t: 5.0, cut: false, at: home(2.1), yaw: 84, pitch: 7, zoom: 2.0, to: { yaw: 58, pitch: 18, zoom: 1.4, at: home(1.6) } }, // and back as she roars
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const n = B.n || 18, rad = B.R || 3.2; st.put(H.x, H.z);
      // the ring flares, one candle after another, twice round
      for (let i = 0; i < n; i++) if (t >= 0.15 + i * 0.065) once(st, 'c' + i, () => { const a = i / n * TAU; F((fx) => { fx.embers(H.x + C(a) * rad, 0.5, H.z + S(a) * rad, 10, [3, 2.0, 0.7]); fx.emit(H.x + C(a) * rad, 0.4, H.z + S(a) * rad, { n: 8, speed: 0.6, up: 1, vy: 3.2, life: 0.5, grav: 2, color: [3.2, 2.2, 0.8], size: 1 }); }); if (i % 3 === 0) w.emit('site', { snd: [['lamp', 0.5]] }); });
      if (t >= 1.5) once(st, 'flow', () => site(w, e, 'flow', null, { snd: [['fire', 0.6], ['toll', 0.4]] }));
      if (t >= 3.0) once(st, 'heap', () => { site(w, e, 'heap', null, { snd: [['rise', 0.8]] }); w.emit('shake', { amt: 0.5 }); });
      if (t < 4.0) { e.hidden = true; e.leapH = -3.4; if (t > 3.1 && st.every(0.06, 'drip')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 1.6, 2.4 * clamp01((t - 3.1) / 0.9), H.z + (Math.random() - 0.5) * 1.6, { n: 2, speed: 0.4, life: 0.6, grav: 9, color: [2.2, 2.0, 1.5], size: 1 })); return; }
      // the heap splits and she comes up out of it
      once(st, 'shed', () => { site(w, e, 'shed', null, { snd: [['boom', 0.7], ['splash', 0.8]], shake: 0.7 }); F((fx) => { fx.debris(H.x, 1.6, H.z, 26, [0.95, 0.9, 0.72], { speed: 5, size: 0.16 }); fx.shockRing(H.x, H.z, 4, [2.6, 2.2, 1.4], 0.5); }); });
      e.hidden = false; const k = easeOut(clamp01((t - 4.0) / 0.9)); e.leapH = -3.4 * (1 - k);
      if (st.every(0.05, 'run')) F((fx) => fx.emit(e.x + (Math.random() - 0.5) * 1.2, 1 + Math.random() * 2, e.z + (Math.random() - 0.5) * 1.2, { n: 2, speed: 0.3, life: 0.7, grav: 10, color: [2.2, 2.0, 1.5], size: 1 }));
      if (t < 5.0) { st.anim('cast', 0.3 + 0.25 * k); for (let i = 0; i < 5; i++) if (t >= 4.3 + i * 0.12) once(st, 'crown' + i, () => F((fx) => fx.embers(e.x + (i - 2) * 0.3, 3.4, e.z, 8, [3, 2.2, 0.8]))); return; }
      // every candle of the ring leaps as she roars
      once(st, 'jets', () => F((fx) => { for (let i = 0; i < n; i++) { const a = i / n * TAU; fx.emit(H.x + C(a) * rad, 0.4, H.z + S(a) * rad, { n: 14, speed: 0.5, up: 1, vy: 6, life: 0.7, grav: 3, color: [3.2, 1.9, 0.6], size: 1 }); } }));
      roar(w, e, st, F, [3, 2.2, 0.9], 7); st.anim('roar', t - 5.0);
    } },

  // ------------------------------------------------------------------ the Smiling Guest (Lantern Row, the Drowned Nave)
  // The lights of the place die. Far off in the dark a smile hangs. A cut: it is closer. A cut: closer. A cut: it
  // fills the frame, and laughs. The lights slam back: it is standing on its spot, and it bows.
  smiling: { kind: 'stutter', dur: 5.8, ownRoar: true, nameAt: 4.9,
    cam: shots([
      { t: 0, at: home(0.8), yaw: 45, pitch: 34, zoom: 1.0, to: { zoom: 1.12 } },      // the square, as its lights go out
      { t: 1.3, lift: 1.0, yaw: front(), pitch: 5, zoom: 1.5, clear: 4 },                // far off: a smile
      { t: 2.0, lift: 1.0, yaw: front(6), pitch: 5, zoom: 2.2, clear: 4 },               // closer
      { t: 2.7, lift: 1.0, yaw: front(-6), pitch: 5, zoom: 3.1, clear: 4 },              // closer
      { t: 3.4, lift: 1.05, yaw: front(), pitch: 4, zoom: 4.6, to: { zoom: 5.0 }, clear: 4 }, // in your face
      { t: 4.0, lift: 0.4, yaw: front(24), pitch: 13, zoom: 1.8, to: { zoom: 1.6 } },   // the lights: there it is, bowing
    ]),
    script(w, e, t, F, st) {
      const H = st.home; const far = st.at(-9);
      e.dark = t < 0.3 ? 0 : (t < 4.0 ? clamp01((t - 0.3) / 0.8) : 1 - clamp01((t - 4.0) / 0.12)); e.grin = t >= 1.3 && t < 4.0; e.hidden = t < 4.0;
      if (t >= 0.3) once(st, 'out', () => w.emit('lightsOut', { e }));
      const jumps = [2.0, 2.7, 3.4]; let k = 0; for (const j of jumps) if (t >= j) k++;
      const p = { x: lerp(far.x, H.x, k / 3), z: lerp(far.z, H.z, k / 3) }; st.put(p.x, p.z);
      jumps.forEach((j, i) => { if (t >= j) once(st, 'j' + i, () => { w.emit('stutter', { e, fx: p.x, fz: p.z, x: p.x, z: p.z }); w.emit('shake', { amt: 0.5 + i * 0.3 }); }); });
      if (t >= 3.5) once(st, 'laugh', () => w.emit('laugh', { e }));
      if (t < 4.0) { st.anim('held', 0); return; }
      once(st, 'on', () => { w.emit('lightsOn', { e }); w.emit('site', { flash: 0.7, shake: 0.8 }); F((fx) => fx.shockRing(H.x, H.z, 6, [2.6, 2.6, 2.8], 0.5)); });
      st.anim(t < 4.9 ? 'bow' : 'smile', t < 4.9 ? t - 4.0 : t - 4.9);
    } },

  // ------------------------------------------------------------------ Mirewater Docks: the Harbormaster
  // Out of the harbour itself. The water off the quay's edge boils. A hook on a chain flies up out of it and bites
  // the setts; the chain shudders taut. He hauls himself up it hand over hand, over the edge, the sea pouring off
  // him; he tears the hook free, walks to the middle of his quay, turns on the warden and roars.
  harbormaster: { kind: 'haul', dur: 7.0, ownRoar: true, nameAt: 6.0,
    cam: shots([
      { t: 0, at: (B) => [B.edge + 1.5, 0.2, B.z], yaw: 268, pitch: 9, zoom: 1.5, to: { zoom: 1.7 } },                          // from the quay, low, out over the water: it boils
      { t: 1.5, at: (B) => [B.hook - 0.2, 0.3, B.z], yaw: 300, pitch: 10, zoom: 2.6, to: { zoom: 2.4, yaw: 290 } },             // the hook bites
      { t: 2.4, at: (B) => [B.edge - 0.6, 1.3, B.z], yaw: 244, pitch: 14, zoom: 1.6, to: { zoom: 1.5, yaw: 232 } },             // he hauls himself over the edge
      { t: 4.4, cut: false, lift: 0.2, yaw: 232, pitch: 14, zoom: 1.5, to: { yaw: front(28), pitch: 17, zoom: 1.45 } },          // with him to his spot
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const sea = { x: B.edge + 1.6, z: B.z }; const top = { x: B.edge - 0.9, z: B.z };
      // the water boils off the edge
      if (t < 2.4 && st.every(0.09, 'boil')) F((fx) => { fx.splash(sea.x + (Math.random() - 0.5) * 2, sea.z + (Math.random() - 0.5) * 2.4, 5 + (t > 1.2 ? 8 : 0)); fx.emit(sea.x + (Math.random() - 0.5) * 1.6, -0.8, sea.z + (Math.random() - 0.5) * 2, { n: 3, speed: 0.6, up: 1, vy: 2.5 + t, life: 0.6, grav: 9, color: [0.5, 1.2, 1.3], size: 1 }); });
      if (t >= 1.5) once(st, 'cast', () => { site(w, e, 'cast', null, { snd: [['clang', 1], ['splash', 0.9], ['boom', 0.5, 0.04]], shake: 0.6 }); F((fx) => { fx.sparks(B.hook, 0.2, B.z, 0, 24, [3, 2.4, 1.2]); fx.debris(B.hook, 0.2, B.z, 8, [0.36, 0.38, 0.36], { speed: 3, size: 0.08 }); fx.splash(sea.x, sea.z, 40); }); });
      if (t < 2.4) { e.hidden = true; st.put(sea.x, sea.z); e.leapH = -3.6; return; }
      e.hidden = false;
      if (t < 4.4) {
        // four heaves: up out of the sea and over the edge
        const pulls = [2.5, 3.0, 3.5, 4.0]; let h = 0; pulls.forEach((p0, i) => { h += ease(clamp01((t - p0) / 0.34)) / pulls.length; if (t >= p0) once(st, 'p' + i, () => { w.emit('site', { snd: [['clang', 0.5], ['splash', 0.6]], shake: 0.25 }); F((fx) => { fx.splash(sea.x, sea.z, 20); fx.mist(e.x, 0.3, e.z, 8, [0.4, 0.55, 0.6]); }); }); });
        st.put(lerp(sea.x, top.x, ease(clamp01((h - 0.55) / 0.45))), B.z); e.leapH = lerp(-3.6, 0, clamp01(h / 0.8)); e.face = -Math.PI / 2;
        st.anim('aim', 0.6 + 0.2 * S(t * 9));
        if (st.every(0.05, 'pour')) F((fx) => fx.emit(e.x + (Math.random() - 0.5), 1 + Math.random() * 2 + e.leapH, e.z + (Math.random() - 0.5), { n: 2, speed: 0.4, life: 0.7, grav: 12, color: [0.5, 1.1, 1.2], size: 1 }));
        return;
      }
      once(st, 'free', () => { site(w, e, 'end', null, { snd: [['clang', 0.9], ['hitHeavy', 0.6]], shake: 0.5 }); F((fx) => fx.sparks(B.hook, 0.3, B.z, 0, 18, [3, 2.4, 1.2])); });
      e.leapH = 0;
      if (t < 5.7) { // across the quay to his spot, dripping
        const k = ease(clamp01((t - 4.5) / 1.2)); st.put(lerp(top.x, H.x, k), lerp(top.z, H.z, k)); e.face = Math.atan2(H.x - top.x, H.z - top.z); st.anim('walk', t);
        if (st.every(0.3, 'step')) { w.emit('shake', { amt: 0.3 }); F((fx) => fx.splash(e.x, e.z, 8)); }
        return;
      }
      st.put(H.x, H.z); const a0 = Math.atan2(H.x - top.x, H.z - top.z); let da = H.face - a0; da = Math.atan2(S(da), C(da)); e.face = a0 + da * ease(clamp01((t - 5.7) / 0.3));
      if (t < 6.0) st.anim('idle', t); else { roar(w, e, st, F, [0.6, 1.6, 1.7], 6); F((fx) => once(st, 'spl', () => fx.splash(H.x, H.z, 40))); st.anim('roar', t - 6.0); }
    } },

  // ------------------------------------------------------------------ Mirewater Docks: the Drowned King-Crab
  // It was inside the wreck. The hulk in the dry dock groans and heaves; a claw the size of a cart comes up through
  // its deck; the planks burst and the whole shell rises out of the hull. It hauls itself up out of the dock, over
  // the chains, comes sideways across the quay faster than it should, and brings both claws down.
  kingcrab: { kind: 'wreck', dur: 7.0, ownRoar: true, nameAt: 6.0,
    cam: shots([
      { t: 0, at: (B) => [B.wreck.x, B.pit + 1.6, B.wreck.z], yaw: 78, pitch: 30, zoom: 1.25, to: { zoom: 1.45, yaw: 70 }, clear: 7 },  // down into the dry dock: the hulk heaves
      { t: 2.0, at: (B) => [B.wreck.x, B.pit + 2.6, B.wreck.z], yaw: 60, pitch: 20, zoom: 1.2, to: { zoom: 1.05 }, clear: 7 },          // it comes up through the deck
      { t: 3.6, lift: 0.6, yaw: 36, pitch: 15, zoom: 1.0, to: { yaw: front(30), pitch: 17, zoom: 0.95 }, clear: 7 },                     // out of the dock and across the quay
    ]),
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const W = B.wreck, E2 = B.edge;
      // the hulk groans: dust and splinters off it, harder each time
      for (const [key, at, k] of [['g1', 0.4, 0.6], ['g2', 1.0, 1.0], ['g3', 1.5, 1.4]]) if (t >= at) once(st, key, () => { w.emit('site', { snd: [['boom', 0.4 + 0.2 * k], ['gate', 0.5]], shake: 0.3 * k }); F((fx) => { fx.debris(W.x, B.pit + 2.2, W.z + (Math.random() - 0.5) * 4, Math.round(6 * k), [0.3, 0.22, 0.16], { speed: 3, size: 0.14 }); fx.mist(W.x, B.pit + 1.5, W.z, 14, [0.3, 0.34, 0.36]); }); });
      if (t < 2.0) { e.hidden = true; st.put(W.x, W.z); e.leapH = B.pit - 4.2; return; }
      e.hidden = false;
      once(st, 'burst', () => { w.emit('site', { snd: [['boom', 1], ['hitHeavy', 0.9, 0.05], ['splash', 0.8, 0.1]], shake: 1.0, flash: 0.3 }); F((fx) => { fx.debris(W.x, B.pit + 2.4, W.z, 40, [0.32, 0.24, 0.17], { speed: 8, size: 0.22 }); fx.debris(W.x, B.pit + 2.4, W.z, 20, [0.2, 0.16, 0.12], { speed: 5, size: 0.34 }); fx.mist(W.x, B.pit + 2, W.z, 50, [0.3, 0.36, 0.38]); fx.shockRing(W.x, W.z, 5, [0.6, 1.6, 1.7], 0.5); }); });
      if (t < 3.6) { // the shell rises out of the hull
        const k = easeOut(clamp01((t - 2.0) / 1.4)); st.put(W.x, W.z); e.leapH = lerp(B.pit - 4.2, B.pit, k); e.face = Math.PI / 2; st.anim('rise', k * 0.9);
        if (st.every(0.08, 'pl')) F((fx) => fx.debris(W.x + (Math.random() - 0.5) * 3, B.pit + 1.5 + Math.random() * 2, W.z + (Math.random() - 0.5) * 5, 2, [0.3, 0.22, 0.16], { speed: 4, size: 0.16 }));
        return;
      }
      if (t < 4.6) { // up the dock's wall and over the chains
        const k = ease(clamp01((t - 3.6) / 1.0)); st.put(lerp(W.x, E2.x, k), lerp(W.z, E2.z, k)); e.leapH = lerp(B.pit, 0, easeOut(k)); e.face = Math.PI / 2; st.anim('walk', t * 1.4);
        if (k > 0.75) once(st, 'rail', () => { w.emit('site', { snd: [['clang', 0.9], ['hitHeavy', 0.6]], shake: 0.6 }); F((fx) => { fx.sparks(E2.x, 0.8, E2.z, Math.PI / 2, 26, [3, 2.4, 1.2]); fx.debris(E2.x, 0.6, E2.z, 12, [0.2, 0.22, 0.24], { ang: Math.PI / 2, speed: 6, size: 0.1 }); }); });
        return;
      }
      e.leapH = 0;
      if (t < 5.8) { // sideways across the quay
        const k = ease(clamp01((t - 4.6) / 1.2)); st.put(lerp(E2.x, H.x, k), lerp(E2.z, H.z, k)); let da = H.face - Math.PI / 2; da = Math.atan2(S(da), C(da)); e.face = Math.PI / 2 + da * k; st.anim('walk', t * 1.6);
        if (st.every(0.14, 'scut')) { w.emit('shake', { amt: 0.35 }); F((fx) => fx.dust(e.x + (Math.random() - 0.5) * 4, e.z + (Math.random() - 0.5) * 3, 6)); }
        return;
      }
      st.put(H.x, H.z); once(st, 'slam', () => { w.emit('site', { snd: [['boom', 1]], shake: 1.2 }); F((fx) => { fx.shockRing(H.x, H.z, 7, [0.6, 1.6, 1.7], 0.6); fx.dust(H.x, H.z, 40); }); });
      roar(w, e, st, F, [0.6, 1.6, 1.7], 8); st.anim('roar', t - 5.8);
    } },

  // ------------------------------------------------------------------ the Drowned Nave: the Drowned Deacon
  // He lies on his altar under a wet cloth, drowned these hundred nights. Water begins to run off the altar's edge.
  // The cloth heaves; he sits up and it slides from him. Black water spreads over the sanctuary as he steps down
  // and wades to the heart of the labyrinth; he lifts his staff and the flood rears up round him, and draws back.
  deacon: { kind: 'altar', dur: 7.2, ownRoar: true, nameAt: 6.2,
    cam: shots([
      { t: 0, at: (B) => [B.x, 1.5, B.z], yaw: front(-8), pitch: 9, zoom: 1.35, to: { zoom: 1.6, yaw: front(6) } },          // down the nave to the altar: something lies on it
      { t: 1.9, at: (B) => [B.x, B.top + 0.5, B.z], yaw: front(30), pitch: 12, zoom: 2.5, to: { zoom: 2.2 } },                // close: the cloth heaves; he sits up
      { t: 3.4, at: (B, e) => [B.x, 0.6, (B.z + ((e.ai.entr && e.ai.entr.home.z) || B.z)) / 2], yaw: front(0), pitch: 30, zoom: 1.0, to: { zoom: 1.08 } }, // from above: the flood, and him wading down through it
      { t: 5.6, lift: 0.3, yaw: front(22), pitch: 13, zoom: 1.6, to: { zoom: 1.45 } },                                         // the flood rears up round him
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const off = { x: B.x, z: B.z + 2.6 };
      if (t < 2.4 && st.every(0.07, 'run')) F((fx) => fx.emit(B.x + (Math.random() - 0.5) * 2.6, B.top - 0.1, B.z + 0.5, { n: 2, speed: 0.3, life: 0.6, grav: 10, color: [0.5, 1.3, 1.4], size: 1 }));
      if (t >= 1.2) once(st, 'flood', () => site(w, e, 'flood', null, { snd: [['splash', 0.7], ['toll', 0.4]] }));
      if (t < 2.4) { e.hidden = true; st.put(B.x, B.z); e.leapH = B.top; if (t > 1.9 && st.every(0.3, 'heave')) w.emit('shake', { amt: 0.25 }); return; }
      e.hidden = false;
      once(st, 'wake', () => { site(w, e, 'wake', null, { snd: [['rise', 0.9], ['splash', 0.6]], shake: 0.4 }); F((fx) => { fx.splash(B.x, B.z + 0.6, 30); fx.mist(B.x, B.top + 0.5, B.z, 16, [0.4, 0.6, 0.62]); }); });
      if (t < 3.4) { st.put(B.x, B.z); e.leapH = B.top; st.anim('rise', (t - 2.4) * 0.9); return; }
      if (t < 5.6) { // down from the altar and through the water
        const k = clamp01((t - 3.4) / 2.2); const k1 = ease(clamp01(k / 0.25)), k2 = ease(clamp01((k - 0.2) / 0.8));
        st.put(lerp(lerp(B.x, off.x, k1), H.x, k2), lerp(lerp(B.z, off.z, k1), H.z, k2)); e.leapH = B.top * (1 - k1); st.anim('walk', t);
        if (st.every(0.28, 'wade')) { F((fx) => fx.splash(e.x, e.z, 14)); w.emit('site', { snd: [['splash', 0.4]] }); }
        return;
      }
      st.put(H.x, H.z); e.leapH = 0;
      once(st, 'rear', () => { site(w, e, 'ebb', { x: H.x, z: H.z }, { snd: [['splash', 1], ['boom', 0.6]], shake: 0.8 }); F((fx) => { for (let i = 0; i < 10; i++) { const a = i / 10 * TAU; fx.emit(H.x + C(a) * 3.2, 0.1, H.z + S(a) * 3.2, { n: 22, speed: 0.6, up: 1, vy: 8, life: 0.9, grav: 12, color: [0.5, 1.3, 1.4], size: 1 }); } fx.shockRing(H.x, H.z, 5, [0.6, 1.8, 1.8], 0.5); }); });
      if (t < 6.2) st.anim('cast', 0.3 + (t - 5.6)); else { roar(w, e, st, F, [0.6, 1.8, 1.8], 7); st.anim('roar', t - 6.2); }
    } },

  // ------------------------------------------------------------------ the Undercroft: the Ossuary Knight
  // Every bone in the hall is his. They leave the piles along the walls, the mounds in the corners, the corona hung
  // over the ring of names, and fly to its middle and heap there. Last a skull leaves the shrine, turning, and comes
  // down upon the heap; green fire opens in its eyes; the heap stands up, and it is a knight.
  ossuary: { kind: 'bones', dur: 7.0, ownRoar: true, nameAt: 6.0,
    cam: shots([
      { t: 0, at: home(3.4), yaw: 35, pitch: 8, zoom: 0.95, to: { zoom: 1.1, yaw: 60 }, clear: 9 },                                    // up at the corona: the bones begin to leave it
      { t: 2.2, at: home(0.9), yaw: 45, pitch: 42, zoom: 1.2, to: { zoom: 1.45 }, clear: 5 },                                          // down on the ring: they heap in the middle
      { t: 3.6, at: (B) => [B.shrine[0], B.shrine[1], B.shrine[2]], yaw: 10, pitch: 8, zoom: 2.6, to: { at: home(2.3), zoom: 2.2, yaw: front(10) }, clear: 4 }, // the skull leaves the shrine: with it
      { t: 4.6, at: home(1.7), yaw: front(-18), pitch: 7, zoom: 1.9, to: { yaw: front(20), pitch: 15, zoom: 1.5 }, clear: 5 },         // in his face as he stands
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; st.put(H.x, H.z);
      if (t >= 0.3) once(st, 'gather', () => site(w, e, 'gather', null, { snd: [['rise', 0.7]] }));
      if (t > 0.4 && t < 3.4 && st.every(0.16, 'clack')) { w.emit('site', { snd: [['step', 0.5], ['clang', 0.12]] }); F((fx) => fx.dust(H.x + (Math.random() - 0.5), H.z + (Math.random() - 0.5), 3)); }
      if (t >= 3.6) once(st, 'skull', () => site(w, e, 'skull', null, { snd: [['vanish', 0.8]] }));
      if (t < 4.5) { e.hidden = true; return; }
      once(st, 'whole', () => { site(w, e, 'stand', null, { snd: [['boom', 0.9], ['clang', 0.7], ['toll', 0.5]], shake: 0.9, flash: 0.35 }); F((fx) => { fx.emit(H.x, 1.2, H.z, { n: 60, speed: 2.6, up: 1, vy: 2, life: 0.8, grav: -1, color: [0.8, 2.8, 0.9], size: 1, jit: 1 }); fx.shockRing(H.x, H.z, 4.5, [0.8, 2.6, 0.9], 0.5); fx.debris(H.x, 1, H.z, 16, [0.78, 0.74, 0.6], { speed: 5, size: 0.08 }); }); });
      e.hidden = false;
      if (t < 6.0) st.anim('rise', (t - 4.5) * 0.7); else { roar(w, e, st, F, [0.8, 2.6, 0.9], 7); st.anim('roar', t - 6.0); }
    } },

  // ------------------------------------------------------------------ the Undercroft: the Hollow Mother
  // The candles of the hall gutter. Up in the dark, in the corona of bones hung over the ring, something pale that
  // was folded among them unfolds: one long limb down through the ring, then another, then the head, upside down.
  // She lets go, lands without a sound, and stands up to her full, wrong height.
  hollowmother: { kind: 'ceiling', dur: 7.0, ownRoar: true, nameAt: 6.0,
    cam: shots([
      { t: 0, at: (B, e) => [e.x, B.corona - 1.2, e.z], yaw: 30, pitch: 4, zoom: 1.5, to: { zoom: 1.8, yaw: 50 }, clear: 9 },          // up at the corona in the dark: something in it moves
      { t: 2.0, at: (B, e) => [e.x, B.corona - 3.4, e.z], yaw: front(-30), pitch: 8, zoom: 1.25, to: { at: home(2.4), yaw: front(-12) }, clear: 9 }, // she comes down through it, head first
      { t: 4.6, at: home(1.2), yaw: front(14), pitch: 9, zoom: 1.7, to: { at: home(2.6), zoom: 1.35, pitch: 14 }, clear: 6 },           // landed: she rises, and rises
    ]),
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; st.put(H.x, H.z);
      e.flicker = t < 4.6 ? 1 : 0; e.dark = t < 4.4 ? 0.6 * clamp01(t / 0.8) : 0.6 * (1 - clamp01((t - 4.4) / 0.8));
      if (t >= 0.2) once(st, 'out', () => w.emit('site', { snd: [['vanish', 0.7]] }));
      // grit and old bone sift down out of the corona as she shifts in it
      if (t < 4.4 && st.every(0.1, 'sift')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 3.4, B.corona - 0.4, H.z + (Math.random() - 0.5) * 3.4, { n: 2, speed: 0.1, life: 1.5, grav: 6, color: [0.6, 0.57, 0.5], size: 1 }));
      for (const [key, at] of [['c1', 0.9], ['c2', 1.5]]) if (t >= at) once(st, key, () => { w.emit('site', { snd: [['step', 0.6], ['clang', 0.15]], shake: 0.2 }); F((fx) => fx.debris(H.x, B.corona - 0.5, H.z, 4, [0.78, 0.74, 0.6], { speed: 1.5, size: 0.08 })); });
      const k = clamp01((t - 2.0) / 2.5); e.leapH = (B.corona - 0.5) * (1 - ease(k)); e.hidden = t < 1.7;
      if (t < 4.5) { st.anim('hang', k); return; }
      once(st, 'land', () => { w.emit('site', { snd: [['step', 0.9]], shake: 0.4 }); F((fx) => { fx.dust(H.x, H.z, 30); fx.shockRing(H.x, H.z, 3, [1.6, 1.5, 1.4], 0.4); }); });
      e.leapH = 0;
      if (t < 6.0) st.anim('land', (t - 4.5) * 0.5); else { roar(w, e, st, F, [1.8, 1.7, 1.6], 6); st.anim('roar', t - 6.0); }
    } },

  // ------------------------------------------------------------------ the Bell Foundry: the Bellfounder
  // He is in his own furnace. Its mouth blazes; something pounds on the firebrick from inside, and the seams go
  // white; the furnace's face is blown out across the floor in a spray of bronze and he steps out of the fire.
  // Molten metal runs after him over the floor. Three strides, a leap, and his bell comes down where he will fight.
  founder: { kind: 'furnace', dur: 7.0, ownRoar: true, nameAt: 6.0,
    cam: shots([
      { t: 0, at: (B) => [B.x + 0.8, 1.9, B.z], yaw: 80, pitch: 10, zoom: 1.5, to: { zoom: 1.75, yaw: 72 }, clear: 5 },           // the furnace, face on
      { t: 2.05, lift: 0.4, yaw: 32, pitch: 14, zoom: 1.1, to: { yaw: 44, zoom: 1.05 }, clear: 7 },                                // wide and low: out of it, across the floor, the leap
      { t: 4.75, at: home(1.5), yaw: front(-20), pitch: 7, zoom: 1.9, to: { yaw: front(16), pitch: 15, zoom: 1.5, at: home(2.0) } }, // under him as he rises from the blow
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const out = { x: B.x + 1.4, z: B.z }; const mid = { x: lerp(out.x, H.x, 0.55), z: lerp(out.z, H.z, 0.55) };
      if (t < 1.9 && st.every(0.06, 'emb')) F((fx) => fx.embers(B.x + 0.4, 1.2 + Math.random(), B.z + (Math.random() - 0.5) * 1.4, 3 + Math.round(t * 3)));
      for (const [key, at, k] of [['h1', 0.6, 0.8], ['h2', 1.25, 1.3]]) if (t >= at) once(st, key, () => { site(w, e, 'hit', k, { snd: [['boom', 0.5 + 0.2 * k], ['clang', 0.5 * k, 0.03]], shake: 0.35 * k }); F((fx) => fx.emit(B.x + 0.4, 2.0, B.z, { n: Math.round(20 * k), speed: 3, up: 1, vy: 2, life: 0.7, grav: 9, color: [3.2, 1.5, 0.3], size: 1, jit: 1 })); });
      if (t < 1.9) { e.hidden = true; st.put(B.x - 0.6, B.z); return; }
      once(st, 'burst', () => { site(w, e, 'burst', null, { snd: [['boom', 1], ['fire', 1], ['hitHeavy', 0.8, 0.05]], shake: 1.3, flash: 0.5 }); site(w, e, 'pour'); F((fx) => { fx.emit(B.x + 0.6, 1.6, B.z, { n: 110, speed: 6, up: 1.5, vy: 3, life: 1.2, grav: 9, color: [3.2, 1.4, 0.3], size: 1, jit: 1 }); fx.mist(B.x + 1, 1.4, B.z, 30, [0.5, 0.3, 0.2]); fx.shockRing(B.x + 0.8, B.z, 4.5, [3, 1.4, 0.4], 0.5); }); });
      e.hidden = false; const dir = Math.atan2(H.x - out.x, H.z - out.z);
      if (t < 3.6) { // three strides out of the fire
        const k = clamp01((t - 1.9) / 1.7); st.put(lerp(B.x - 0.4, mid.x, k), lerp(B.z, mid.z, k)); e.face = dir; st.anim('walk', t * 1.1);
        if (st.every(0.5, 'stride')) { w.emit('site', { snd: [['step', 1], ['boom', 0.3]], shake: 0.45 }); F((fx) => { fx.dust(e.x, e.z, 10); fx.embers(e.x, 0.3, e.z, 10); }); }
        if (st.every(0.05, 'burn')) F((fx) => fx.emit(e.x + (Math.random() - 0.5), 1 + Math.random() * 2.4, e.z + (Math.random() - 0.5), { n: 1, speed: 0.3, up: 1, vy: 2.5, life: 0.5, grav: -2, color: [3.2, 1.3, 0.25], size: 1 }));
        return;
      }
      if (t < 4.6) { // the leap
        const k = clamp01((t - 3.6) / 1.0); st.put(lerp(mid.x, H.x, k), lerp(mid.z, H.z, k)); e.leapH = S(k * Math.PI) * 3.6; e.face = dir; st.anim('leap', 0.75 + k * 0.5, { windup: 0.75, active: 1.3, dur: 1.9 }); return;
      }
      st.put(H.x, H.z); e.leapH = 0; let da = H.face - dir; da = Math.atan2(S(da), C(da)); e.face = dir + da * ease(clamp01((t - 4.9) / 0.6));
      once(st, 'land', () => { w.emit('site', { snd: [['boom', 1], ['bigBell', 0.8, 0.05]], shake: 1.4, flash: 0.4 }); F((fx) => { fx.shockRing(H.x, H.z, 6, [3, 1.4, 0.4], 0.6); fx.emit(H.x, 0.2, H.z, { n: 70, speed: 5, up: 1.2, vy: 2, life: 0.9, grav: 10, color: [3.2, 1.3, 0.25], size: 1 }); fx.debris(H.x, 0.3, H.z, 14, [0.3, 0.28, 0.3], { speed: 5, size: 0.12 }); }); });
      if (t < 6.0) st.anim('slam', 1.0 + (t - 4.6) * 0.4, { windup: 0.9, active: 1.0, dur: 1.6 }); else { roar(w, e, st, F, [3, 1.4, 0.4], 7); st.anim('roar', t - 6.0); }
    } },

  // ------------------------------------------------------------------ the Bell Foundry: the Pyre Saint
  // A martyr's stake stands on the casting floor, a charred shape chained to it. Sparks cross the hall from both
  // furnaces and the faggots catch; the fire climbs into a column. Inside it the shape lifts its head. The chains
  // burst; the stake goes down into the fire and she floats up out of it, arms spread, and the floor catches in a
  // ring round her.
  pyresaint: { kind: 'pyre', dur: 7.2, ownRoar: true, nameAt: 6.0,
    cam: shots([
      { t: 0, at: home(1.8), yaw: 52, pitch: 15, zoom: 1.15, to: { yaw: 40, zoom: 1.3 }, clear: 6 },                                // the stake, and the sparks crossing the hall to it
      { t: 2.0, at: home(2.2), yaw: front(22), pitch: 6, zoom: 2.2, to: { yaw: front(8), zoom: 2.4 }, clear: 5 },                   // close: in the fire, a head lifts
      { t: 4.0, at: home(0.5), yaw: front(0), pitch: 66, zoom: 1.2, to: { zoom: 1.35 }, clear: 5 },                                  // from above: she rises; the floor catches in a ring
      { t: 5.4, at: home(2.6), yaw: front(-16), pitch: 8, zoom: 1.7, to: { yaw: front(14), zoom: 1.45, pitch: 14 }, clear: 6 },      // under her, arms spread
    ]),
    finish(w, e) { site(w, e, 'end'); e.crossed = false; e.pillar = false; e.leapH = 0; },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; st.put(H.x, H.z);
      // sparks from the two furnaces arc across to the stake
      if (t < 1.7 && st.every(0.05, 'arc')) F((fx) => { for (const f of B.furnaces) { const k = clamp01(t / 1.5); fx.emit(lerp(f[0], H.x, k), 1.6 + S(k * Math.PI) * 2.6, lerp(f[1], H.z, k), { n: 3, speed: 0.5, life: 0.4, grav: 3, color: [3.4, 1.8, 0.4], size: 1 }); } });
      if (t >= 1.5) once(st, 'light', () => site(w, e, 'light', null, { snd: [['fire', 1], ['boom', 0.5]], shake: 0.5 }));
      if (t >= 1.5 && st.every(0.04, 'col')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 1.5, 0.3, H.z + (Math.random() - 0.5) * 1.5, { n: 3, speed: 0.4, up: 1, vy: 4 + Math.random() * 4, life: 0.8, grav: -2, color: Math.random() < 0.5 ? [3.4, 1.6, 0.3] : [3, 0.6, 0.12], size: Math.random() < 0.3 ? 2 : 1 }));
      e.pillar = t > 2.0 && t < 4.0; e.hidden = t < 2.0; e.leapH = 1.3 * ease(clamp01((t - 4.0) / 1.0));
      if (t < 4.0) { st.anim('pillar', t - 1.0); return; }
      once(st, 'irons', () => { site(w, e, 'freed', null, { snd: [['clang', 1], ['boom', 0.8], ['fire', 0.8]], shake: 0.9, flash: 0.4 }); F((fx) => { fx.debris(H.x, 1.8, H.z, 12, [0.3, 0.28, 0.26], { speed: 5, size: 0.1 }); fx.shockRing(H.x, H.z, 5, [3.2, 1.4, 0.3], 0.6); }); });
      for (let i = 0; i < 16; i++) if (t >= 4.5 + i * 0.04) once(st, 'r' + i, () => F((fx) => { const a = i / 16 * TAU; fx.emit(H.x + S(a) * 3.4, 0.2, H.z + C(a) * 3.4, { n: 16, speed: 0.4, up: 1, vy: 4, life: 1.0, grav: -2, color: [3.2, 1.2, 0.2], size: 1 }); }));
      e.crossed = true; st.anim('cross', t - 4.0);
      if (t >= 6.0) roar(w, e, st, F, [3.2, 1.3, 0.3], 7);
      if (t >= 7.1) { e.crossed = false; e.leapH = 0; }
    } },

  // ------------------------------------------------------------------ the Crown Heights: the Pale Regent
  // The great doors at the head of the court's stair swing open, and the ballroom's light falls down the steps.
  // The Regent stands in it a moment, then waltzes down the stair alone, turning, out to the heart of the star in
  // the paving. There the music stops. Behind, the doors slam.
  regent: { kind: 'waltz', dur: 7.6, ownRoar: true, nameAt: 6.5,
    cam: shots([
      { t: 0, at: (B) => [B.x, B.y + 1.5, B.z], yaw: front(0), pitch: 8, zoom: 1.5, to: { zoom: 1.8 }, clear: 4 },                 // up the stair to the doors: they open
      { t: 2.3, lift: 0.2, yaw: front(58), pitch: 9, zoom: 1.6, to: { yaw: front(40), zoom: 1.5 }, clear: 6 },                      // beside the stair: down it, turning
      { t: 4.9, at: home(0.2), yaw: front(0), pitch: 62, zoom: 1.0, to: { zoom: 1.2 }, clear: 5 },                                  // from above: the last turn, on the star
      { t: 6.0, lift: 0.2, yaw: front(-16), pitch: 8, zoom: 1.9, to: { yaw: front(10), zoom: 1.6, pitch: 13 }, clear: 5 },          // the salute
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const top = { x: B.x, z: B.z + 0.3 }, foot = { x: B.x, z: B.z + 3.5 };
      if (t >= 0.5) once(st, 'open', () => site(w, e, 'open', null, { snd: [['gate', 1], ['toll', 0.5, 0.3]], shake: 0.25 }));
      if (t < 1.5) { e.hidden = true; st.put(top.x, top.z); e.leapH = B.y; return; }
      e.hidden = false;
      if (t < 2.3) { st.put(top.x, top.z); e.leapH = B.y; e.face = H.face; st.anim('aim', 0.7); return; } // a shape in the light
      if (t < 4.9) { // down the stair, then out over the court, turning all the way
        const k = clamp01((t - 2.3) / 2.6); const ks = clamp01(k / 0.5), kc = ease(clamp01((k - 0.5) / 0.5));
        const steps = Math.min(8, Math.floor(ks * 8 + 0.0001)), sub = ease(clamp01(ks * 8 - steps)); const kk = Math.min(1, (steps + sub) / 8);
        st.put(lerp(lerp(top.x, foot.x, kk), H.x, kc), lerp(lerp(top.z, foot.z, kk), H.z, kc)); e.leapH = B.y * (1 - kk); e.face = H.face + (t - 2.3) * 5.4; st.anim('walk', t);
        if (st.every(0.33, 'step')) F((fx) => fx.emit(e.x, 0.1 + e.leapH, e.z, { n: 6, speed: 0.8, life: 0.5, grav: 1, color: [2.2, 1.8, 2.8], size: 1 }));
        return;
      }
      st.put(H.x, H.z); e.leapH = 0;
      if (t < 5.6) { e.face = H.face + (5.6 - t) * 5.4 * (1 - ease(clamp01((t - 4.9) / 0.7))); st.anim('walk', t); return; }
      once(st, 'stop', () => { w.emit('musicStop', { e }); site(w, e, 'shut', null, { snd: [['gate', 1], ['boom', 0.9, 0.12]], shake: 0.8 }); F((fx) => fx.shockRing(H.x, H.z, 6, [2.2, 1.8, 2.8], 0.6)); });
      e.face = H.face;
      if (t < 6.5) st.anim('cast', 0.55); else { roar(w, e, st, F, [2.2, 1.8, 2.8], 6, true); st.anim('aim', 0.7); }
    } },

  // ------------------------------------------------------------------ the Crown Heights: the Stilled Ronin
  // He kneels at the heart of the star in falling petals, and does not look up. He rises without a sound. His hand
  // finds the hilt. One line of light crosses the whole court. A stone warden at its edge stands a moment longer,
  // then its upper half slides away along the cut. The click of the blade going home.
  ronin: { kind: 'kneel', dur: 7.6, ownRoar: true, nameAt: 6.6,
    cam: shots([
      { t: 0, at: home(1.0), yaw: front(42), pitch: 20, zoom: 1.0, to: { zoom: 1.15, yaw: front(30) }, clear: 6 },                 // the court in the petals: he kneels
      { t: 2.0, lift: -0.2, yaw: front(-24), pitch: 6, zoom: 2.6, to: { zoom: 2.3, lift: 0.3 }, clear: 4 },                         // low and close: he rises
      { t: 3.5, lift: 0.1, yaw: front(88), pitch: 4, zoom: 3.3, to: { zoom: 3.6 }, clear: 4 },                                      // in profile: the hand, the hilt
      { t: 4.5, at: home(1.2), yaw: front(0), pitch: 10, zoom: 0.92, clear: 7 },                                                    // wide and flat: the cut
      { t: 5.2, at: (B) => [B.statue[0], 1.5, B.statue[1]], yaw: front(34), pitch: 8, zoom: 2.3, to: { zoom: 2.0 }, clear: 4 },    // the stone warden comes apart
      { t: 6.4, lift: 0.2, yaw: front(14), pitch: 11, zoom: 1.8, to: { zoom: 1.6 }, clear: 5 },                                     // the blade goes home
    ]),
    finish(w, e) { site(w, e, 'end'); e.stance = null; e.drawn = false; },
    script(w, e, t, F, st) {
      const H = st.home; st.put(H.x, H.z);
      if (st.every(0.05, 'petal')) F((fx) => fx.emit(H.x - 7 + Math.random() * 6, 3 + Math.random() * 3, H.z - 5 + Math.random() * 10, { n: 1, speed: 0.3, vx: 2.4, vy: -0.4, life: 2.8, grav: 0.3, color: [2.6, 1.2, 1.6], size: 1, drag: 0.2 }));
      if (t < 2.4) { st.anim('kneel', 0.6); e.stance = null; return; }
      if (t < 3.5) { st.anim('rise', 0.6 + (t - 2.4) * 0.4); return; }
      if (t < 4.6) { e.stance = 'iai'; st.anim('stance', t - 3.5); if (t > 4.2) once(st, 'breath', () => w.emit('site', { snd: [['vanish', 0.5]] })); return; }
      once(st, 'cut', () => { w.emit('site', { shake: 0.9, flash: 0.8 }); site(w, e, 'cut'); w.emit('iai', { e, x0: H.x - S(H.face + 1.57) * 13, z0: H.z - C(H.face + 1.57) * 13, x1: H.x + S(H.face + 1.57) * 13, z1: H.z + C(H.face + 1.57) * 13, entrance: true }); F((fx) => fx.slashLine(H.x, 1.2, H.z, 26, [3, 3, 3.4], 0.6)); });
      if (t >= 5.7) once(st, 'slide', () => { w.emit('site', { snd: [['gate', 0.6]] }); });
      if (t >= 6.1) once(st, 'fall', () => { const B = e.entry; w.emit('site', { snd: [['boom', 0.8], ['hitHeavy', 0.6]], shake: 0.6 }); F((fx) => { fx.dust(B.statue[0], B.statue[1], 24); fx.debris(B.statue[0], 0.4, B.statue[1], 10, [0.55, 0.53, 0.5], { speed: 3, size: 0.1 }); }); });
      e.stance = null; e.drawn = t < 6.6;
      if (t < 6.6) st.anim('drawn', Math.min(0.5, t - 4.6)); else { once(st, 'click', () => w.emit('sheathe', { e })); roar(w, e, st, F, [3, 3, 3.4], 5, true); st.anim('sheathe', t - 6.6); }
    } },

  // ------------------------------------------------------------------ the Belfry: Saint Silence
  // The Great Bell begins to swing, and makes no sound. Under its mouth, on the boards, stand two pale feet. The
  // bell stops dead, mid-swing. He stoops out from under it, straightens between the braziers as the lightning
  // comes, and walks to the heart of the deck with the bell hanging crooked and still behind him.
  silence: { kind: 'bell', dur: 7.4, ownRoar: true, nameAt: 6.3,
    cam: shots([
      { t: 0, at: (B) => [B.bell[0], 3.0, B.bell[1]], yaw: front(-10), pitch: 7, zoom: 1.25, to: { zoom: 1.45, yaw: front(8) }, clear: 4 },   // the Great Bell swings, silent
      { t: 2.0, at: (B) => [B.bell[0], 0.9, B.bell[1]], yaw: front(22), pitch: 4, zoom: 2.9, to: { zoom: 3.2 }, clear: 3 },                    // under its mouth: feet
      { t: 3.2, lift: 0.2, yaw: front(-26), pitch: 8, zoom: 1.9, to: { zoom: 1.7, yaw: front(-10) }, clear: 4 },                                // he comes out from under it
      { t: 4.7, at: (B, e) => [B.bell[0], 1.8, (B.bell[1] + ((e.ai.entr && e.ai.entr.home.z) || 0)) / 2], yaw: front(0), pitch: 12, zoom: 1.05, to: { zoom: 1.2 }, clear: 5 }, // wide: him, and the bell stopped behind him
      { t: 6.2, cut: false, lift: 0.3, yaw: front(0), pitch: 12, zoom: 1.2, to: { yaw: front(16), zoom: 1.6 }, clear: 5 },
    ]),
    finish(w, e) { site(w, e, 'still'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const under = { x: B.bell[0], z: B.bell[1] }, out = { x: B.bell[0], z: B.bell[1] + 2.6 };
      if (t >= 0.2) once(st, 'swing', () => site(w, e, 'ring', 0.42, { snd: [['gate', 0.4]] }));
      if (t < 3.2) { e.hidden = false; st.put(under.x, under.z); e.face = H.face; st.anim('idle', t); if (t > 1.2 && st.every(0.9, 'creak')) w.emit('site', { snd: [['gate', 0.3]] }); return; }
      once(st, 'still', () => { site(w, e, 'still', null, { snd: [['parry', 0.7], ['vanish', 0.8]], shake: 0.5 }); F((fx) => fx.shockRing(under.x, under.z, 4, [2.6, 2.6, 3], 0.5)); });
      if (t < 4.4) { const k = ease(clamp01((t - 3.3) / 1.0)); st.put(lerp(under.x, out.x, k), lerp(under.z, out.z, k)); e.face = H.face; st.anim(k < 1 ? 'walk' : 'idle', t); return; }
      once(st, 'bolt', () => { w.emit('site', { snd: [['thunder', 1]], flash: 0.8, shake: 0.6 }); F((fx) => { if (fx.bolt) fx.bolt(B.bell[0] + 3.4, B.bell[1]); }); });
      if (t < 6.0) { const k = ease(clamp01((t - 4.6) / 1.4)); st.put(lerp(out.x, H.x, k), lerp(out.z, H.z, k)); e.face = H.face; st.anim(k < 1 ? 'walk' : 'idle', t); return; }
      st.put(H.x, H.z);
      if (t < 6.3) st.anim('idle', t); else { roar(w, e, st, F, [2.6, 2.6, 3], 7); st.anim('roar', t - 6.3); }
    } },

  // ------------------------------------------------------------------ the Frostmarch: the Hoarfrost King
  // He stands frozen in the glacier's face, a dark shape in clear ice. Two points of blue wake in it. The ice
  // cracks, and cracks again; then the whole face of it comes away and he walks out of the glacier, the slabs
  // skidding before him, across the cirque to the ice, and the wind comes with him.
  frostgiant: { kind: 'glacier', dur: 7.4, ownRoar: true, nameAt: 6.3,
    cam: shots([
      { t: 0, at: (B) => [B.x, 2.8, B.z + 1], yaw: front(-12), pitch: 8, zoom: 1.25, to: { zoom: 1.55, yaw: front(6) }, clear: 5 },     // the shape in the ice; its eyes wake
      { t: 2.9, lift: 0.5, yaw: front(34), pitch: 11, zoom: 1.2, to: { yaw: front(20), zoom: 1.1 }, clear: 7 },                          // it comes away: out of the glacier, across the cirque
      { t: 5.6, lift: 0.6, yaw: front(-18), pitch: 7, zoom: 1.7, to: { yaw: front(12), pitch: 14, zoom: 1.4 }, clear: 6 },               // under him: the roar, the wind
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const out = { x: B.x, z: B.z + 2.4 };
      if (t >= 0.7) once(st, 'wake', () => site(w, e, 'wake', null, { snd: [['toll', 0.4], ['vanish', 0.5]] }));
      for (const [key, at, k] of [['h1', 1.4, 0.8], ['h2', 2.1, 1.3]]) if (t >= at) once(st, key, () => { site(w, e, 'hit', k, { snd: [['parry', 0.7 * k], ['boom', 0.5 * k, 0.03]], shake: 0.4 * k }); F((fx) => fx.emit(B.x, 2.6, B.z + 1.2, { n: Math.round(22 * k), speed: 2.4, up: 1, life: 0.6, grav: 8, color: [1.8, 2.6, 3], size: 1, jit: 1.5 })); });
      if (t < 2.8) { e.hidden = true; st.put(B.x, B.z + 0.4); return; }
      once(st, 'burst', () => { site(w, e, 'burst', null, { snd: [['boom', 1], ['parry', 1], ['hitHeavy', 0.8, 0.05]], shake: 1.3, flash: 0.5 }); F((fx) => { fx.debris(B.x, 2.4, B.z + 1, 34, [0.75, 0.9, 1.0], { ang: 0, speed: 8, size: 0.26 }); fx.mist(B.x, 1.2, B.z + 1.4, 60, [0.8, 0.9, 1]); fx.shockRing(B.x, B.z + 1, 5, [1.4, 2.4, 3], 0.5); }); });
      e.hidden = false;
      if (t < 5.4) { // out of the ice, across the snow
        const k = ease(clamp01((t - 2.9) / 2.5)); const k1 = clamp01(k / 0.2), k2 = clamp01((k - 0.2) / 0.8);
        st.put(lerp(lerp(B.x, out.x, k1), H.x, k2), lerp(lerp(B.z + 0.4, out.z, k1), H.z, k2)); e.face = Math.atan2(H.x - out.x, H.z - out.z); st.anim('walk', t * 0.9);
        if (st.every(0.55, 'step')) { w.emit('site', { snd: [['boom', 0.5], ['step', 1]], shake: 0.5 }); F((fx) => { fx.shockRing(e.x, e.z, 2.2, [1.4, 2.4, 3], 0.35); fx.emit(e.x, 0.2, e.z, { n: 18, speed: 2, up: 1, vy: 2, life: 0.6, grav: 8, color: [2.4, 2.8, 3.2], size: 1 }); }); }
        return;
      }
      st.put(H.x, H.z); const a0 = Math.atan2(H.x - out.x, H.z - out.z); let da = H.face - a0; da = Math.atan2(S(da), C(da)); e.face = a0 + da * ease(clamp01((t - 5.4) / 0.5));
      if (t < 6.3) { st.anim('idle', t); return; }
      roar(w, e, st, F, [1.4, 2.4, 3], 8); st.anim('roar', t - 6.3);
      if (st.every(0.04, 'wind')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 3, 0.5 + Math.random() * 3.5, H.z, { n: 3, speed: 1, vz: 9 + Math.random() * 5, vx: (Math.random() - 0.5) * 5, life: 0.9, grav: 0.4, color: [2.6, 2.9, 3.2], size: 1 }));
    } },

  // ------------------------------------------------------------------ the Ash Dunes: Ashmaw
  // Something moves under the bowl: a mound of sand racing round it, faster than a horse. It goes under the tall
  // obelisk at the rim and the obelisk comes down. It turns in to the middle, and stops. The sand shivers. Then the
  // whole middle of the bowl goes up, and it is standing over the warden like a tower before it comes down.
  sandwyrm: { kind: 'erupt', dur: 7.6, ownRoar: true, nameAt: 6.4,
    cam: shots([
      { t: 0, at: home(0.4), yaw: 45, pitch: 56, zoom: 0.78, to: { zoom: 0.86 }, clear: 4 },                                             // from above: the mound races round the bowl
      { t: 2.2, at: (B) => [B.obelisk[0], 2.6, B.obelisk[1]], yaw: 30, pitch: 12, zoom: 1.4, to: { zoom: 1.25 }, clear: 5 },             // the obelisk: it goes under it
      { t: 3.7, at: home(0.5), yaw: front(20), pitch: 8, zoom: 1.7, to: { zoom: 1.9 }, clear: 5 },                                       // low on the middle of the bowl: the sand shivers
      { t: 4.9, cut: false, at: home(0.5), yaw: front(20), pitch: 8, zoom: 1.9, to: { at: home(3.4), zoom: 1.0, pitch: 12, yaw: front(8) }, end: 5.6, clear: 6 }, // up with it
      { t: 5.6, cut: false, at: home(3.4), yaw: front(8), pitch: 12, zoom: 1.0, to: { at: home(2.0), zoom: 1.2, yaw: front(-10) }, clear: 6 },
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; st.put(H.x, H.z); const RAD = 6.2;
      // the mound's road: once round the bowl, out under the obelisk, then in to the middle
      const a0 = Math.atan2(B.obelisk[0] - H.x, B.obelisk[1] - H.z);
      let p = null;
      if (t < 2.6) { const a = a0 - TAU * (1 - t / 2.6) * 0.9; const r = RAD + (Math.hypot(B.obelisk[0] - H.x, B.obelisk[1] - H.z) - RAD) * ease(clamp01((t - 1.6) / 1.0)); p = [H.x + S(a) * r, H.z + C(a) * r]; }
      else if (t < 3.7) { const k = ease(clamp01((t - 2.6) / 1.1)); p = [lerp(B.obelisk[0], H.x, k), lerp(B.obelisk[1], H.z, k)]; }
      if (t >= 0.05) once(st, 'show', () => site(w, e, 'show', true, { snd: [['rise', 0.6]] }));
      if (p) { site(w, e, 'move', p); if (st.every(0.04, 'spray')) F((fx) => fx.emit(p[0], 0.2, p[1], { n: 5, speed: 1.6, up: 1.5, vy: 1.8, life: 0.6, grav: 9, color: [1.5, 1.1, 0.7], size: 2 })); if (st.every(0.3, 'rumble')) w.emit('shake', { amt: 0.3 }); }
      if (t >= 2.55) once(st, 'topple', () => { site(w, e, 'topple', [S(a0 + 1.2), C(a0 + 1.2)], { snd: [['boom', 0.8], ['gate', 0.7]], shake: 0.7 }); F((fx) => fx.dust(B.obelisk[0], B.obelisk[1], 30)); });
      if (t >= 3.5) once(st, 'crash', () => { w.emit('site', { snd: [['boom', 1], ['hitHeavy', 0.7]], shake: 1.0 }); F((fx) => { fx.dust(B.obelisk[0] + S(a0 + 1.2) * 3, B.obelisk[1] + C(a0 + 1.2) * 3, 40); fx.debris(B.obelisk[0] + S(a0 + 1.2) * 3, 0.4, B.obelisk[1] + C(a0 + 1.2) * 3, 14, [0.54, 0.42, 0.27], { speed: 4, size: 0.14 }); }); });
      if (t >= 3.7) once(st, 'dive', () => site(w, e, 'show', false));
      if (t < 4.9) { e.hidden = true; e.leapH = -5; if (t > 3.8 && st.every(0.05, 'shiver')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 4, 0.05, H.z + (Math.random() - 0.5) * 4, { n: 2, speed: 0.2, up: 1, vy: 1.2 + (t - 3.8) * 2, life: 0.3, grav: 9, color: [1.6, 1.2, 0.8], size: 1 })); return; }
      e.hidden = false;
      once(st, 'burst', () => { w.emit('site', { snd: [['boom', 1], ['roar', 0.6], ['hitHeavy', 0.8, 0.05]], shake: 1.5, flash: 0.35 }); F((fx) => { fx.emit(H.x, 0.2, H.z, { n: 140, speed: 3.4, up: 3, vy: 7, life: 1.4, grav: 10, color: [1.6, 1.2, 0.7], colorVar: 0.3, size: 2, jit: 1.5 }); fx.shockRing(H.x, H.z, 7, [2.2, 1.6, 0.8], 0.6); fx.debris(H.x, 0.4, H.z, 20, [0.6, 0.48, 0.3], { speed: 7, size: 0.18 }); }); });
      const k = clamp01((t - 4.9) / 1.5); e.leapH = k < 0.45 ? lerp(-5, 3.4, easeOut(k / 0.45)) : lerp(3.4, 0, ease((k - 0.45) / 0.55));
      if (t >= 6.4) { once(st, 'land', () => { w.emit('site', { snd: [['boom', 0.9]], shake: 1.0 }); F((fx) => fx.dust(H.x, H.z, 50)); }); roar(w, e, st, F, [2.2, 1.6, 0.8], 8); }
      st.anim('roar', t - 4.9);
      if (st.every(0.05, 'rain')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 6, 5 + Math.random() * 2, H.z + (Math.random() - 0.5) * 6, { n: 2, speed: 0.3, life: 0.9, grav: 12, color: [1.5, 1.1, 0.7], size: 1 }));
    } },

  // ------------------------------------------------------------------ the Catacombs: Abbot Morrow
  // The four witchfires of the reliquary lean, tear loose from their bowls and go spinning to the circle on the
  // floor. The lid of the bier grinds aside and falls; green light stands up out of it and goes to join them. They
  // wheel faster and faster round the seal, and in the middle of them he gathers, and looks up.
  lich: { kind: 'souls', dur: 7.4, ownRoar: true, nameAt: 6.3,
    cam: shots([
      { t: 0, at: home(1.4), yaw: front(-14), pitch: 15, zoom: 0.98, to: { zoom: 1.1, yaw: front(4) }, clear: 6 },                       // the reliquary: the witchfires tear loose
      { t: 1.7, at: (B) => [B.bier[0], B.bier[1] + 0.2, B.bier[2]], yaw: front(24), pitch: 10, zoom: 2.2, to: { zoom: 1.9 }, clear: 4 }, // the bier: its lid goes
      { t: 3.3, at: home(0.3), yaw: front(0), pitch: 68, zoom: 1.15, to: { zoom: 1.4 }, clear: 4 },                                       // from above: they wheel in round the seal
      { t: 5.2, lift: 0.5, yaw: front(-18), pitch: 7, zoom: 1.9, to: { yaw: front(14), pitch: 13, zoom: 1.5 }, clear: 5 },                // in the wheel of them: he gathers
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; st.put(H.x, H.z);
      // the five lights: four witchfires and the bier's, each on its own spiral into the seal
      const src = [...B.fires.map((f) => [f[0], 1.3, f[1], 0.2]), [B.bier[0], B.bier[1] + 0.6, B.bier[2], 2.2]];
      if (t < 5.3 && st.every(0.025, 'souls')) F((fx) => { src.forEach((s0, i) => { const tt = t - s0[3]; if (tt < 0) return; const k = clamp01(tt / 3.0); const a = Math.atan2(s0[0] - H.x, s0[2] - H.z) + k * k * 9 + i; const r0 = Math.hypot(s0[0] - H.x, s0[2] - H.z); const r = lerp(r0, 0.5, ease(k)); fx.emit(H.x + S(a) * r, lerp(s0[1], 1.2, k) + S(tt * 5 + i) * 0.2, H.z + C(a) * r, { n: 3, speed: 0.15, life: 0.5, grav: -0.5, color: [0.6, 2.8, 0.7], size: i === 4 ? 2 : 1 }); }); });
      if (t >= 0.2) once(st, 'tear', () => w.emit('site', { snd: [['vanish', 0.9], ['fire', 0.5]], shake: 0.3 }));
      if (t >= 2.0) once(st, 'lid', () => site(w, e, 'slide', null, { snd: [['gate', 1], ['rise', 0.6, 0.3]], shake: 0.4 }));
      if (t >= 3.15) once(st, 'lidfall', () => { w.emit('site', { snd: [['boom', 0.8], ['hitHeavy', 0.5]], shake: 0.7 }); F((fx) => fx.dust(B.bier[0] + 2.6, B.bier[2] + 1, 24)); });
      if (t >= 3.3) once(st, 'dim', () => site(w, e, 'dim'));
      if (t < 5.3) { e.hidden = true; return; }
      e.hidden = false; once(st, 'appear', () => { w.emit('site', { snd: [['boom', 0.8], ['vanish', 1], ['toll', 0.6]], shake: 0.9, flash: 0.45 }); F((fx) => { fx.shockRing(H.x, H.z, 4.5, [0.7, 2.6, 0.6], 0.5); fx.emit(H.x, 1.4, H.z, { n: 80, speed: 3, up: 1, life: 0.9, grav: -1, color: [0.7, 2.8, 0.6], size: 1 }); }); });
      e.leapH = 0.5 * (1 - ease(clamp01((t - 5.3) / 1.6)));
      if (t < 6.3) st.anim('cast', 0.3 + (t - 5.3) * 0.3); else { roar(w, e, st, F, [0.7, 2.6, 0.6], 7); st.anim('roar', t - 6.3); }
    } },

  // ------------------------------------------------------------------ the Abyss: the Hollow Archon
  // The great wheel over the circle has a hub. An eye opens in it, and looks down. A shaft of its light falls on
  // the seal. He comes down it out of the eye, arms spread, slowly; the candles of the circle catch one after
  // another as he lowers. He touches the seal and the ring burns. Above, the eye narrows to a slit and stays.
  archon: { kind: 'eye', dur: 7.8, ownRoar: true, nameAt: 6.7,
    cam: shots([
      { t: 0, at: (B) => [B.eye[0], B.eye[1], B.eye[2]], yaw: 45, pitch: 40, zoom: 1.0, to: { zoom: 1.6 }, clear: 3 },                   // the hub of the wheel: an eye opens
      { t: 2.2, at: (B, e) => [(B.eye[0] + e.x) / 2, B.eye[1] * 0.45, (B.eye[2] + e.z) / 2], yaw: 45, pitch: 30, zoom: 0.62, to: { zoom: 0.72, at: home(3) }, clear: 4 }, // the wheel, the shaft, him coming down it
      { t: 5.6, at: home(0.3), yaw: front(0), pitch: 62, zoom: 0.95, to: { zoom: 1.1 }, clear: 4 },                                       // from above: he touches the seal; the ring burns
      { t: 6.5, lift: 0.5, yaw: front(-16), pitch: 8, zoom: 1.7, to: { yaw: front(12), pitch: 14, zoom: 1.4 }, clear: 6 },
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const n = 30, rad = B.ring || 7.6;
      if (t >= 0.5) once(st, 'open', () => site(w, e, 'open', null, { snd: [['toll', 0.6], ['vanish', 0.7]], shake: 0.3 }));
      if (t >= 1.8) once(st, 'shaft', () => site(w, e, 'shaft', null, { snd: [['special', 0.6]] }));
      if (t < 2.3) { e.hidden = true; st.put(B.eye[0], B.eye[2]); e.leapH = B.eye[1]; return; }
      e.hidden = false; const k = ease(clamp01((t - 2.3) / 3.3));
      st.put(lerp(B.eye[0], H.x, k), lerp(B.eye[2], H.z, k)); e.leapH = B.eye[1] * (1 - k) + 0.02;
      for (let i = 0; i < n; i++) if (t >= 2.6 + i * 0.095) once(st, 'c' + i, () => F((fx) => { const a = i / n * TAU; fx.embers(H.x + S(a) * rad, 0.5, H.z + C(a) * rad, 8, [3, 1.2, 0.3]); }));
      if (st.every(0.05, 'glow')) F((fx) => fx.emit(e.x + (Math.random() - 0.5) * 1.2, e.leapH + 0.5 + Math.random() * 2.5, e.z + (Math.random() - 0.5) * 1.2, { n: 1, speed: 0.2, life: 0.6, grav: 1, color: [3, 1.6, 0.5], size: 1 }));
      if (t < 5.6) { st.anim('cast', 0.55); return; }
      once(st, 'land', () => { site(w, e, 'shut', null, { snd: [['boom', 1], ['fire', 0.9], ['bigBell', 0.5]], shake: 1.1, flash: 0.4 }); F((fx) => { fx.shockRing(H.x, H.z, 7.6, [3, 1.2, 0.3], 0.7); for (let i = 0; i < n; i++) { const a = i / n * TAU; fx.emit(H.x + S(a) * rad, 0.3, H.z + C(a) * rad, { n: 10, speed: 0.4, up: 1, vy: 5, life: 0.8, grav: -1, color: [3.2, 1.3, 0.3], size: 1 }); } }); });
      e.leapH = 0;
      if (t < 6.7) st.anim('cast', 0.55); else { roar(w, e, st, F, [3, 1.2, 0.3], 8); st.anim('roar', t - 6.7); }
    } },

  // ------------------------------------------------------------------ the Weeping Marsh: the Bog Mother
  // The black water beside the old foundry floor goes still. The drowned bell out in it tolls, once, under the
  // surface. She comes up out of the water beside it, weed and silt running off her, and wades in; as she comes the
  // bells sunk in the floor answer her one after another, and when she stands on it they all toll together.
  bogmother: { kind: 'blackwater', dur: 7.6, ownRoar: true, nameAt: 6.5,
    cam: shots([
      { t: 0, at: (B) => [B.water[0], 0.6, B.water[1]], yaw: 282, pitch: 9, zoom: 1.2, to: { zoom: 1.45, yaw: 294 }, clear: 6 },           // out over the black water: it goes still; the drowned bell tolls
      { t: 2.0, lift: 0.4, yaw: 306, pitch: 8, zoom: 1.6, to: { zoom: 1.4, yaw: 318 }, clear: 6 },                                         // she comes up out of it
      { t: 4.0, cut: false, lift: 0.4, yaw: 318, pitch: 8, zoom: 1.4, to: { yaw: 386, pitch: 14, zoom: 1.15 }, clear: 7 },           // and in over the floor, the bells answering
      { t: 6.3, lift: 0.6, yaw: front(-16), pitch: 8, zoom: 1.6, to: { yaw: front(12), pitch: 14, zoom: 1.35 }, clear: 6 },
    ]),
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const up = { x: B.water[0], z: B.water[1] }, shore = { x: B.shore[0], z: B.shore[1] };
      if (t >= 0.9) once(st, 'toll', () => { w.emit('site', { snd: [['bigBell', 0.5], ['splash', 0.4]], shake: 0.3 }); F((fx) => { fx.shockRing(B.bell[0], B.bell[1], 5, [0.6, 1.8, 1.2], 0.7); fx.splash(B.bell[0], B.bell[1], 20); }); });
      if (t > 1.0 && t < 2.2 && st.every(0.08, 'bub')) F((fx) => fx.emit(up.x + (Math.random() - 0.5) * 2.4, -0.2, up.z + (Math.random() - 0.5) * 2.4, { n: 2, speed: 0.3, up: 1, vy: 1.5, life: 0.5, grav: 6, color: [0.5, 1.0, 0.8], size: 1 }));
      if (t < 2.0) { e.hidden = true; st.put(up.x, up.z); e.leapH = -4.2; return; }
      e.hidden = false;
      once(st, 'surface', () => { w.emit('site', { snd: [['splash', 1], ['rise', 0.8]], shake: 0.6 }); F((fx) => { fx.splash(up.x, up.z, 60); fx.emit(up.x, 0, up.z, { n: 70, speed: 2.4, up: 3, vy: 6, life: 1.1, grav: 10, color: [0.3, 0.7, 0.5], size: 2, jit: 2 }); fx.shockRing(up.x, up.z, 5, [0.5, 1.6, 1.0], 0.5); }); });
      if (st.every(0.07, 'drip')) F((fx) => fx.emit(e.x + (Math.random() - 0.5) * 2, e.leapH + 1 + Math.random() * 2.6, e.z + (Math.random() - 0.5) * 2, { n: 2, speed: 0.3, life: 0.7, grav: 12, color: [0.3, 0.7, 0.5], size: 1 }));
      if (t < 4.0) { const k = easeOut(clamp01((t - 2.0) / 1.8)); st.put(up.x, up.z); e.leapH = lerp(-4.2, -1.3, k); e.face = -Math.PI / 2; st.anim('rise', k * 0.9); return; }
      if (t < 6.3) { // wading in, then over the old floor
        const k = ease(clamp01((t - 4.0) / 2.3)); const k1 = clamp01(k / 0.35), k2 = clamp01((k - 0.35) / 0.65);
        st.put(lerp(lerp(up.x, shore.x, k1), H.x, k2), lerp(lerp(up.z, shore.z, k1), H.z, k2)); e.leapH = -1.3 * (1 - k1); let da = H.face + Math.PI / 2; da = Math.atan2(S(da), C(da)); e.face = -Math.PI / 2 + da * ease(k2); st.anim('walk', t);
        if (st.every(0.4, 'wade')) { w.emit('site', { snd: [['splash', 0.5], ['step', 0.7]], shake: 0.3 }); F((fx) => fx.splash(e.x, e.z, 14)); }
        (B.bells || []).forEach((b, i) => { if (t >= 4.6 + i * 0.5) once(st, 'b' + i, () => { w.emit('site', { snd: [['toll', 0.7]] }); F((fx) => fx.shockRing(b[0], b[1], 3, [1.6, 2.2, 1.4], 0.6)); }); });
        return;
      }
      st.put(H.x, H.z); e.leapH = 0;
      if (t < 6.5) { st.anim('idle', t); return; }
      once(st, 'all', () => { w.emit('site', { snd: [['bigBell', 0.8]] }); F((fx) => { for (const b of [...(B.bells || []), B.bell]) fx.shockRing(b[0], b[1], 4, [1.6, 2.2, 1.4], 0.7); }); });
      roar(w, e, st, F, [0.6, 1.8, 1.0], 8); st.anim('roar', t - 6.5);
    } },

  // ------------------------------------------------------------------ the Clockwork Spire: the Clockmaster
  // Behind the chamber the great clock's longest hand races twice round the dial and stops dead at twelve. Then it
  // falls: forward and down like a drawbridge, and bites the edge of the deck. A door of light opens in the hub of
  // the clock. He walks down the hand, unhurried, into his chamber; behind him it lifts back to twelve.
  clockmaster: { kind: 'clock', dur: 8.0, ownRoar: true, nameAt: 7.0,
    cam: shots([
      { t: 0, at: (B) => [B.hub[0], B.hub[1], B.hub[2]], yaw: front(-6), pitch: 12, zoom: 0.72, to: { zoom: 0.8 }, clear: 5 },           // the great clock: the hand races and stops
      { t: 1.9, at: (B) => [B.hub[0], B.hub[1] * 0.5, (B.hub[2] + B.deck) / 2], yaw: front(64), pitch: 10, zoom: 0.85, to: { zoom: 0.95, yaw: front(52) }, clear: 6 }, // from the side: it falls; he comes down it
      { t: 5.4, lift: 0.3, yaw: front(30), pitch: 13, zoom: 1.25, to: { yaw: front(16), zoom: 1.15 }, clear: 6 },                        // into the chamber, the hand lifting behind
      { t: 6.9, lift: 0.3, yaw: front(-14), pitch: 9, zoom: 1.7, to: { yaw: front(10), zoom: 1.45, pitch: 14 }, clear: 5 },
    ]),
    finish(w, e) { site(w, e, 'end'); },
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const hub = { x: B.hub[0], y: B.hub[1], z: B.hub[2] + 0.6 }, foot = { x: B.hub[0], z: B.deck + 0.4 };
      if (t >= 0.2) once(st, 'sweep', () => site(w, e, 'sweep', null, { snd: [['gate', 0.7], ['clang', 0.4, 0.4], ['clang', 0.4, 0.9]] }));
      if (t >= 1.7) once(st, 'tock', () => w.emit('site', { snd: [['parry', 0.9], ['toll', 0.5]], shake: 0.4 }));
      if (t >= 2.0) once(st, 'fall', () => site(w, e, 'fall', null, { snd: [['gate', 1]] }));
      if (t >= 2.9) once(st, 'bite', () => { w.emit('site', { snd: [['boom', 1], ['clang', 1], ['hitHeavy', 0.7, 0.05]], shake: 1.2, flash: 0.3 }); F((fx) => { fx.sparks(foot.x, 0.3, B.deck, 0, 40, [3, 2.4, 1.2]); fx.dust(foot.x, B.deck + 0.5, 30); fx.shockRing(foot.x, B.deck + 0.6, 4, [1.2, 2, 3], 0.4); }); });
      if (t >= 3.0) once(st, 'door', () => site(w, e, 'door', true, { snd: [['special', 0.5]] }));
      if (t < 3.4) { e.hidden = true; st.put(hub.x, hub.z); e.leapH = hub.y; return; }
      e.hidden = false; e.face = H.face;
      if (t < 5.6) { const k = clamp01((t - 3.4) / 2.2); st.put(lerp(hub.x, foot.x, k), lerp(hub.z, foot.z, k)); e.leapH = hub.y * (1 - k) + 0.25 * S(k * Math.PI); st.anim('walk', t); if (st.every(0.36, 'tick')) w.emit('site', { snd: [['step', 0.7], ['clang', 0.15]] }); return; }
      once(st, 'lift', () => { site(w, e, 'lift', null, { snd: [['gate', 0.8]] }); site(w, e, 'door', false); });
      e.leapH = 0;
      if (t < 6.8) { const k = ease(clamp01((t - 5.6) / 1.2)); st.put(lerp(foot.x, H.x, k), lerp(foot.z, H.z, k)); st.anim('walk', t); return; }
      st.put(H.x, H.z);
      once(st, 'tick', () => { w.emit('site', { snd: [['parry', 0.8], ['toll', 0.6]], shake: 0.5 }); F((fx) => fx.shockRing(H.x, H.z, 8, [1.2, 2, 3], 0.6)); });
      roar(w, e, st, F, [1.2, 2, 3], 4, true); st.anim(t < 7.4 ? 'cast' : 'idle', t < 7.4 ? 0.55 : t);
    } },

  // ------------------------------------------------------------------ the Empyrean: the Wheel
  // The jailer is wound round its prisoner. Light beats in the crack of the Voice's bell, and the ring of bronze
  // that girdles it begins to turn. It lifts off the bell, drifts out over the floor's rings and comes down in the
  // middle of them, unfolding wheel within wheel; and then every eye on it opens at once.
  wheel: { kind: 'unfold', dur: 8.0, ownRoar: true, nameAt: 6.9,
    cam: shots([
      { t: 0, at: (B) => [B.bell[0], 4.4, B.bell[1]], yaw: front(-8), pitch: 8, zoom: 0.78, to: { zoom: 0.9, yaw: front(6) }, clear: 4 }, // the Voice's bell: the ring round it turns
      { t: 2.3, lift: 1.0, yaw: front(40), pitch: 16, zoom: 0.62, to: { zoom: 0.68, yaw: front(26) }, clear: 6 },                          // it lifts off, and drifts out over the floor
      { t: 4.4, at: home(0.5), yaw: front(0), pitch: 66, zoom: 0.72, to: { zoom: 0.84 }, clear: 4 },                                      // from above: wheel within wheel, over the floor's own rings
      { t: 6.6, lift: 1.4, yaw: front(-14), pitch: 7, zoom: 1.05, to: { yaw: front(10), zoom: 0.9, pitch: 12 }, clear: 6 },                // under it: the eyes open
    ]),
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const bell = { x: B.bell[0], z: B.bell[1] };
      if (st.every(0.5, 'beat') && t < 2.4) { w.emit('site', { snd: [['toll', 0.35]] }); F((fx) => fx.emit(bell.x, 3 + Math.random() * 3, bell.z + 2.4, { n: 14, speed: 1.6, life: 0.6, grav: 0, color: [3, 2.6, 1.4], size: 1 })); }
      if (t < 2.3) { st.put(bell.x, bell.z); e.leapH = B.girdle || 3.2; e.face = H.face + t * 0.9; st.anim('unfold', 0.02); return; }
      once(st, 'lift', () => { w.emit('site', { snd: [['gate', 0.8], ['special', 0.5]], shake: 0.5 }); F((fx) => fx.shockRing(bell.x, bell.z, 6, [3, 2.6, 1.4], 0.6)); });
      if (t < 4.4) { const k = ease(clamp01((t - 2.3) / 2.1)); st.put(lerp(bell.x, H.x, k), lerp(bell.z, H.z, k)); e.leapH = lerp(B.girdle || 3.2, 0, k) + S(k * Math.PI) * 5; e.face = H.face + (1 - k) * 2; st.anim('unfold', 0.02 + k * 0.3); return; }
      st.put(H.x, H.z); e.leapH = 0; e.face = H.face; st.anim('unfold', 0.32 + (t - 4.4) * 1.5);
      if (t > 4.6 && t < 6.6 && st.every(0.45, 'ring')) { w.emit('site', { snd: [['clang', 0.5], ['toll', 0.4]], shake: 0.3 }); F((fx) => fx.shockRing(H.x, H.z, 3 + (t - 4.6) * 3, [3, 2.6, 1.4], 0.5)); }
      if (t >= 6.9) { once(st, 'eyes', () => { w.emit('site', { snd: [['bigBell', 0.9], ['boom', 0.8]], shake: 1.2, flash: 0.6 }); F((fx) => { fx.shockRing(H.x, H.z, 10, [3, 2.6, 1.4], 0.8); fx.embers(H.x, 3, H.z, 70, [3, 2.6, 1.4]); }); }); roar(w, e, st, F, [3, 2.6, 1.4], 9, true); }
    } },

  // ------------------------------------------------------------------ the Broken Halo: the Last Seraph
  // High in the ring of the hanging halo a figure stands folded in its wings, as it has since before the city had a
  // name. It tips forward and falls. It strikes the floor like a struck bell, kneeling in its own light; then the
  // wings open, pair by pair, and the halo comes down from its head into its hand.
  seraph: { kind: 'descend', dur: 7.6, ownRoar: true, nameAt: 6.4,
    cam: shots([
      { t: 0, at: (B, e) => [e.x, B.halo - 0.5, e.z], yaw: front(-20), pitch: 5, zoom: 1.5, to: { zoom: 1.9, yaw: front(0) }, clear: 9 },  // up in the halo: a folded figure
      { t: 2.2, lift: 0.6, yaw: front(34), pitch: 14, zoom: 0.8, to: { zoom: 0.9 }, clear: 9 },                                           // the fall, the whole height of it
      { t: 3.5, at: home(0.4), yaw: front(0), pitch: 62, zoom: 0.9, to: { zoom: 1.1 }, clear: 5 },                                         // from above: the floor rings like a bell
      { t: 4.5, lift: 0.5, yaw: front(-20), pitch: 6, zoom: 1.8, to: { yaw: front(14), pitch: 13, zoom: 1.35 }, clear: 6 },                 // under her: the wings, the halo
    ]),
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; st.put(H.x, H.z);
      if (t < 2.4) { e.leapH = B.halo - 1.6; st.anim('idle', t); if (st.every(0.12, 'feather')) F((fx) => fx.emit(H.x + (Math.random() - 0.5) * 2, B.halo - 1.4, H.z + (Math.random() - 0.5) * 2, { n: 1, speed: 0.2, life: 2.2, grav: 1.4, color: [3, 2.8, 2.0], size: 1, drag: 0.6 })); return; }
      if (t < 3.5) { const k = clamp01((t - 2.4) / 1.1); e.leapH = (B.halo - 1.6) * (1 - k * k); st.anim('dive', 0.5); if (st.every(0.03, 'streak')) F((fx) => fx.emit(H.x + (Math.random() - 0.5), e.leapH + 2 + Math.random() * 2, H.z + (Math.random() - 0.5), { n: 2, speed: 0.3, life: 0.5, grav: -1, color: [3, 2.7, 1.6], size: 1 })); return; }
      e.leapH = 0;
      once(st, 'land', () => { w.emit('site', { snd: [['bigBell', 1], ['boom', 1], ['hitHeavy', 0.8, 0.05]], shake: 1.5, flash: 0.6 }); F((fx) => { fx.shockRing(H.x, H.z, 9, [3, 2.6, 1.4], 0.8); fx.shockRing(H.x, H.z, 5, [3, 3, 2.4], 0.5); fx.emit(H.x, 0.4, H.z, { n: 90, speed: 4, up: 1.5, vy: 3, life: 1.6, grav: 2, color: [3, 2.8, 2.0], size: 1, drag: 0.8 }); fx.dust(H.x, H.z, 40); }); });
      if (t < 4.8) { st.anim('kneel', 0.6); return; }
      for (let i = 0; i < 3; i++) if (t >= 4.9 + i * 0.4) once(st, 'w' + i, () => { w.emit('site', { snd: [['dash', 0.8], ['toll', 0.4]], shake: 0.35 }); F((fx) => fx.emit(H.x, 2 + i * 0.6, H.z, { n: 30, speed: 3 + i, life: 0.8, grav: 1, color: [3, 2.8, 2.0], size: 1, drag: 0.6 })); });
      if (t < 6.4) st.anim('roar', (t - 4.8) * 0.9); else { roar(w, e, st, F, [3, 2.6, 1.4], 8, true); st.anim('haloblade', (t - 6.4) * 0.6); }
    } },

  // ------------------------------------------------------------------ the Cradle of Bronze: the First Founder
  // He is at his anvil with his back to the warden, hammering, as he has for a thousand years; with every blow the
  // four great moulds of the Cradle beat with molten light. He stops. He turns his head, then all of himself. He
  // brings the hammer down once on the anvil and a ring of bronze light rolls out across the floor; then one bound
  // takes him back to the heart of the Cradle.
  firstfounder: { kind: 'forge', dur: 8.0, ownRoar: true, nameAt: 7.0,
    cam: shots([
      { t: 0, at: (B) => [B.anvil[0], 1.8, B.anvil[1]], yaw: 0, pitch: 9, zoom: 1.0, to: { zoom: 1.2, yaw: 12 }, clear: 7 },                // his back, the anvil, the moulds beating with each blow
      { t: 2.2, at: (B) => [B.anvil[0], 1.5, B.anvil[1]], yaw: 96, pitch: 5, zoom: 2.4, to: { zoom: 2.6 }, clear: 5 },                      // close, from the side: the hammer falls
      { t: 3.5, lift: 0.9, yaw: 204, pitch: 6, zoom: 2.2, to: { yaw: 188, zoom: 2.0 }, clear: 6 },                                          // his face, as he turns
      { t: 5.0, at: (B) => [B.anvil[0], 0.4, B.anvil[1]], yaw: 0, pitch: 62, zoom: 0.7, to: { zoom: 0.8 }, clear: 5 },                       // from above: the ring rolls out across the Cradle
      { t: 6.0, lift: 0.6, yaw: 30, pitch: 13, zoom: 1.0, to: { yaw: front(12), zoom: 1.3 }, clear: 7 },                                     // the bound back; the roar
    ]),
    script(w, e, t, F, st) {
      const B = e.entry, H = st.home; const at = { x: B.anvil[0], z: B.anvil[1] + 1.2 };
      if (t < 5.9) st.put(at.x, at.z);
      if (t < 3.2) { // hammering: a blow every 0.55 s, the moulds answering
        e.face = Math.PI; const beat = Math.floor(t / 0.55); st.anim(t % 0.55 < 0.2 ? 'hammerDown' : 'hammerUp', 0);
        once(st, 'blow' + beat, () => { w.emit('site', { snd: [['clang', 0.9], ['boom', 0.4, 0.02]], shake: 0.4 }); F((fx) => { fx.sparks(B.anvil[0], 1.3, B.anvil[1], 0, 22, [3, 1.8, 0.5]); fx.embers(B.anvil[0], 1.3, B.anvil[1], 14, [3, 1.4, 0.3]); for (const m of B.moulds || []) fx.emit(m[0], 1.2, m[1], { n: 18, speed: 1.4, up: 1, vy: 3, life: 0.7, grav: 4, color: [3.2, 1.3, 0.25], size: 1 }); }); });
        return;
      }
      if (t < 5.0) { const k = ease(clamp01((t - 3.7) / 1.1)); e.face = Math.PI * (1 - k) + H.face * k; st.anim('hammerUp', 0); return; } // stops; turns
      if (t < 5.9) { e.face = H.face; st.anim('smash', Math.min(1.4, (t - 5.0) * 1.6));
        if (t >= 5.45) once(st, 'ring', () => { w.emit('site', { snd: [['bigBell', 1], ['boom', 1], ['clang', 1]], shake: 1.5, flash: 0.5 }); F((fx) => { fx.shockRing(B.anvil[0], B.anvil[1], 12, [3, 1.2, 0.2], 0.9); fx.shockRing(B.anvil[0], B.anvil[1], 6, [3.2, 2, 0.6], 0.6); fx.sparks(B.anvil[0], 1.3, B.anvil[1], 0, 60, [3, 1.8, 0.5]); for (const m of B.moulds || []) fx.emit(m[0], 1.2, m[1], { n: 50, speed: 2, up: 1, vy: 6, life: 1.0, grav: 5, color: [3.2, 1.3, 0.25], size: 1 }); }); });
        return; }
      if (t < 6.9) { const k = clamp01((t - 5.9) / 1.0); st.put(lerp(at.x, H.x, k), lerp(at.z, H.z, k)); e.leapH = S(k * Math.PI) * 4.2; e.face = H.face; st.anim('leap', 0.75 + k * 0.5, { windup: 0.75, active: 1.3, dur: 1.9 }); return; }
      st.put(H.x, H.z); e.leapH = 0;
      once(st, 'land', () => { w.emit('site', { snd: [['boom', 1], ['hitHeavy', 0.8]], shake: 1.2 }); F((fx) => { fx.shockRing(H.x, H.z, 7, [3, 1.2, 0.2], 0.7); fx.dust(H.x, H.z, 40); }); });
      roar(w, e, st, F, [3, 1.2, 0.2], 9); st.anim('roar', t - 6.9);
    } },

  // ------------------------------------------------------------------ the Throne: God
  // The throne stands empty in the light: the cracked Great Bell, a seat. A column of light comes down on it out of
  // the sky, and in it a shape sits, and slowly it is Him. The crown of rays opens behind His head one ray at a
  // time; the six wings open; He lifts both hands, and the whole of heaven tolls once.
  god: { kind: 'descend', dur: 9.0, ownRoar: true, nameAt: 7.4,
    cam: shots([
      { t: 0, at: home(3.2), yaw: front(0), pitch: 6, zoom: 0.5, to: { zoom: 0.62 }, clear: 5 },                                           // the empty throne; the light comes down on it
      { t: 2.2, at: home(5.6), yaw: front(-14), pitch: 4, zoom: 1.5, to: { zoom: 1.8, yaw: front(8) }, clear: 4 },                          // where a face should be: the crown opens ray by ray
      { t: 4.6, at: home(4.4), yaw: front(42), pitch: 12, zoom: 0.62, to: { zoom: 0.56, yaw: front(30) }, clear: 6 },                       // the six wings
      { t: 6.6, at: home(4.6), yaw: front(0), pitch: 5, zoom: 0.8, to: { zoom: 0.7 }, clear: 5 },                                           // He lifts His hands
      { t: 7.4, at: home(0.5), yaw: front(0), pitch: 60, zoom: 0.46, to: { zoom: 0.52 }, clear: 5, end: 8.2 },                               // from above: heaven tolls
      { t: 8.2, at: home(4.6), yaw: front(-10), pitch: 5, zoom: 0.72, to: { yaw: front(8), zoom: 0.66 }, clear: 5 },
    ]),
    finish(w, e) { e.form = 1; e.crownK = 1; e.wingK = 1; },
    script(w, e, t, F, st) {
      const H = st.home; st.put(H.x, H.z);
      once(st, 'piece', () => F((fx) => fx.setPiece('beam', H.x, H.z, H.face, { life: 7.2, color: [3.2, 2.9, 2.0] })));
      if (st.every(0.05, 'fall')) F((fx) => { const a = Math.random() * TAU, r = 1 + Math.random() * 4; fx.emit(H.x + S(a) * r, 8 + Math.random() * 4, H.z + C(a) * r, { n: 1, speed: 0.2, vy: -6, life: 1.3, grav: 0, color: [3, 2.7, 1.8], size: Math.random() < 0.3 ? 2 : 1 }); });
      if (t >= 0.4) once(st, 'col', () => w.emit('site', { snd: [['special', 0.7], ['toll', 0.5]], shake: 0.4 }));
      e.hidden = t < 1.2; e.form = clamp01((t - 1.2) / 2.2); e.crownK = clamp01((t - 2.6) / 2.0); e.wingK = clamp01((t - 4.7) / 1.7);
      for (let i = 0; i < 6; i++) if (t >= 2.7 + i * 0.3) once(st, 'ray' + i, () => w.emit('site', { snd: [['lamp', 0.5]] }));
      for (let i = 0; i < 3; i++) if (t >= 4.8 + i * 0.5) once(st, 'wing' + i, () => { w.emit('site', { snd: [['dash', 0.9], ['toll', 0.4]], shake: 0.4 }); F((fx) => fx.emit(H.x, 4 + i, H.z, { n: 40, speed: 5, life: 0.9, grav: 0.5, color: [3, 2.8, 2.0], size: 1, drag: 0.6 })); });
      if (t < 6.8) { st.anim('enthroned', t); return; }
      if (t >= 7.4) once(st, 'toll', () => { w.emit('shake', { amt: 1.4 }); w.emit('toll', { e }); w.emit('site', { snd: [['bigBell', 1], ['boom', 0.8, 0.1]], flash: 0.6 }); F((fx) => { fx.shockRing(H.x, H.z, 14, [3, 2.7, 1.8], 1.0); fx.shockRing(H.x, H.z, 8, [3, 3, 2.4], 0.8); fx.embers(H.x, 4, H.z, 90, [3, 2.6, 1.4]); }); });
      st.anim('toll', (t - 6.8) * 0.75);
      if (t > 8.8) { e.form = 1; e.crownK = 1; e.wingK = 1; }
    } },
};
