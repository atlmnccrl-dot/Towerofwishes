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
};
