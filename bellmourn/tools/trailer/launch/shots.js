// the second trailer. Live fights with scripted buttons and the boss told which of its own moves to use; a take
// replays exactly, so several cameras on the same take cut together. scene(): staged with the game's cutscene tools
const S = module.exports = {};
const fn = (v) => (typeof v === 'function' ? '(' + v.toString() + ')' : Array.isArray(v) ? '[' + v.map(fn).join(',') + ']' : v && typeof v === 'object' ? '{' + Object.entries(v).map(([k, x]) => k + ':' + fn(x)).join(',') + '}' : JSON.stringify(v));
const shot = (kind) => (name, q, o, cams, dur) => { for (const [c, lens] of Object.entries(cams)) S[name + '_' + c] = { query: `level=${q.level}${q.boss ? `&boss=1&bossType=${q.boss}` : ''}&hero=${q.hero || 'warden'}&god=1`, hud: lens === 'hud', dur, warm: o.warm || 0, rs: q.rs, setup: new Function('T', `return T.${kind}(${fn(o)});`), lens: lens === 'hud' ? undefined : lens }; };
const boss = shot('fight'), field = shot('field');
const scene = (id, level, steps, o = {}) => (S[id] = { query: `level=${level}&god=1&hero=warden`, warm: o.warm ?? 0, dur: o.dur || 4, lens: o.lens,
  setup: new Function('T', `return (async () => { const C = await T.mod('./js/game/cutscene.js'); const M = await T.mod('./js/game/scenes/index.js'); const { bellOf } = await T.mod('./js/game/scenes/util.js'); const LV = (await T.mod('./js/world/levels/index.js')).default; const DEF = LV['${level}'];
    const cl = T.cl, soft = T.soft, out = T.out, into = T.into, mix = T.mix, mixA = T.mixA; const { lens, spawn, remove, walk, anim, wait, shake, sound, music, call, title, tween, place, par, seq } = C;
    const at = (SS) => (SS.def && SS.def.boss ? { x: SS.def.boss.x, z: SS.def.boss.z } : { x: SS.def.start.x, z: SS.def.start.z - 8 });
    const g = T.G(); const mk = ${steps.toString()}; const SS = { def: DEF }; T.go = false; M.SCENES['tr'] = { id: 'tr', music: 'none', hideWorld: true, steps: (S) => [place('${level}', { at: DEF.boss ? 'boss' : 'start' }), wait(0.05), call((cs) => { cs.fade = 0; T.go = true; }), wait(0.12), ...mk(SS, at(SS)), wait(60)].flat() };
    g.debugScene('tr', { party: true, speed: 1 }); for (let i = 0; i < 3000 && !(T.go && g.state === 'cutscene' && g.cut && g.cut.id === 'tr'); i++) { T.step(); await new Promise((r) => setTimeout(r, 2)); } g.fadeOut = 0; })();`) });

// ---- THE HOOK: the King-Crab comes down on her; she is not there; she goes back through its shockwave
boss('hook', { level: 'docks', boss: 'kingcrab' }, { phase: 2, b: [0.0, -50.4], h: [0.0, -44.6], cds: [9, 9], shell: 62, charges: 2,
  cues: [[0, () => window.__T.move('leap')]],
  keys: [[0.96, 'run', [0.7, -36]], [1.27, 'dash', [0.7, -36]], [1.74, 'run', null], [1.76, 'dash', 'boss'], [1.82, 'attack', 'boss'], [2.2, 'attack', 'boss'], [2.44, 'attack', 'boss'], [2.72, 'attack', 'boss'], [3.24, 'attack', 'boss'], [3.48, 'attack', 'boss'], [3.72, 'attack', 'boss']] }, {
  last: (T, t) => { const h = T.hero(), b = T.boss(); const p = T.sm('p', [h.x, h.z], 9); const a = T.sm('a', Math.atan2(b.x - h.x, b.z - h.z), 4); const A = a + 0.95; return { pos: [p[0] - Math.sin(A) * 2.7, 0.35, p[1] - Math.cos(A) * 2.7], look: [p[0] + Math.sin(a) * 1.1, 1.8, p[1] + Math.cos(a) * 1.1], fov: 66, roll: 6, near: 0.4, fog: [8, 60], ex: 1.35 }; },
  crack: (T, t) => { const k = T.soft((t - 2.2) / 1.6); return { pos: [4.6 - k * 0.6, 0.4, -41.0 - k * 0.3], look: [0.2, 1.9, -45.4], fov: 62, roll: 5 - k * 3, near: 0.4, fog: [8, 60], ex: 1.35 }; },
  front: (T, t) => { const h = T.hero(), b = T.boss(); return { pos: [1.3, 0.32, -37.9], look: [0.1, 1.9 + T.sm('l', (b.leapH || 0) * 0.5, 14), -45], fov: 66, roll: -5, near: 0.3, fog: [8, 60], ex: 1.35 }; },
  side: (T, t) => { const h = T.hero(), b = T.boss(); const p = T.sm('p', [(h.x + b.x) / 2, (h.z + b.z) / 2], 6); return { pos: [p[0] + 6.4, 0.7, p[1] + 1.2], look: [p[0], 1.5, p[1] - 0.2], fov: 56, roll: 4, near: 0.4, fog: [8, 60], ex: 1.35 }; },
  close: (T, t) => { const h = T.hero(), b = T.boss(); const a = T.sm('a', Math.atan2(b.x - h.x, b.z - h.z), 4); const p = T.sm('p', [h.x, h.z], 9); const A = a - 0.75; return { pos: [p[0] - Math.sin(A) * 3.0, 0.55, p[1] - Math.cos(A) * 3.0], look: [p[0] + Math.sin(a) * 1.4, 1.75, p[1] + Math.cos(a) * 1.4], fov: 64, roll: -4, near: 0.4, fog: [8, 60], ex: 1.35 }; },
  hud: 'hud' }, 4.2);

// ---- BELLMOURN
S.city = { query: '', dur: 5, warm: 4, setup: (T) => {}, lens: (T, t) => { const g = T.G(); g.r.post.flash = 0; const V = -900, k = t / 5; return { ...(T.L0 || {}), pos: [-9 + t * 1.5, 7.2 + t * 0.55, V + 3 - t * 5.0], look: [14 + t * 0.3, 19 + t * 0.9, V - 52], fov: 47, roll: -2.5 + t * 0.7, near: 0.4 }; } };
S.bellup = { query: '', dur: 5, warm: 4.4, setup: (T) => {}, lens: (T, t) => { const g = T.G(); g.r.post.flash = 0; const V = -900; return { ...(T.L0 || {}), pos: [14.0 + t * 0.5, 15.5 + t * 0.35, V - 31 - t * 0.6], look: [19.4, 24.6, V - 52], fov: 42 - t, roll: 5 - t * 0.9, near: 0.4 }; } };
scene('street', 'market', (S, A) => { const s = S.def.start; return [spawn('w', { hero: 'warden', x: s.x - 0.4, z: s.z - 1.5, face: Math.PI, anim: 'idle' }), par(lens((k, cs, t) => { const w = cs.actor('w') || { x: s.x, z: s.z }; return { pos: [w.x + 1.15 - t * 0.12, 0.28 + t * 0.04, w.z + 2.6 + t * 0.28], look: [w.x - 0.5, 1.75, w.z - 6], fov: 50, roll: 2 - t * 0.6, near: 0.25, fog: [6, 34], ex: 1.25 }; }, 8, { wait: false }), walk('w', { x: s.x - 0.4, z: s.z - 14 }, { speed: 1.7, wait: false }))]; }, { dur: 4 });
scene('street2', 'gate', (S, A) => { const s = S.def.start; return [spawn('w', { hero: 'warden', x: s.x, z: s.z, face: Math.PI, anim: 'idle' }), par(lens((k, cs, t) => { const w = cs.actor('w') || s; return { pos: [s.x + 2.2, 2.6 - t * 0.35, s.z - 9.5], look: [w.x - 0.1, 1.2, w.z], fov: 30, roll: -1.5, near: 0.4, fog: [6, 34], ex: 1.25 }; }, 8, { wait: false }), walk('w', { x: s.x, z: s.z - 11 }, { speed: 1.7, wait: false }))]; }, { dur: 4 });
// the eyes in the dark; then the blade
scene('eyes', 'gate', (S, A) => { const s = S.def.start; const L = [], R = [[0, -3.0], [-1.05, -3.7], [1.1, -3.9], [-2.1, -4.6], [2.2, -4.9], [-0.55, -5.1], [0.7, -5.4], [-1.6, -6.2], [1.7, -6.4], [0.1, -7.0], [-2.7, -6.8], [2.9, -7.2]];
  R.forEach(([x, z], i) => L.push(spawn('h' + i, { foe: i % 5 === 3 ? 'ghoul' : 'hushed', x: s.x + x, z: s.z + z, face: Math.PI })));
  L.push(par(lens((k, cs, t) => ({ pos: [s.x + 0.9 - t * 0.5, 0.7, s.z - 0.1], look: [s.x, 1.35, s.z - 6], fov: 44, roll: 5 - t * 3, near: 0.3, fog: [2.5, 15], ex: 0.8 }), 8, { wait: false }), ...R.map((r, i) => seq(wait(0.2 + (i % 4) * 0.12), call((cs) => { const a = cs.actor('h' + i); if (a) a.face = 0.02 * (i % 5 - 2); })))));
  return L; }, { dur: 2 });

// ---- PLAY: the game's own camera (a step closer) and HUD; the buttons are scripted
const Z = 1.55;
field('run', { level: 'market' }, { warm: 0.9, zoom: 1.2, h: [-0.6, 12.4], face: Math.PI, cds: [9, 9], aggro: true, pack: [],
  keys: [[-0.9, 'run', [-0.9, -8]]] }, { hud: 'hud' }, 3);
field('cross', { level: 'marsh' }, { warm: 0.9, zoom: 1.2, h: [2.6, 6.5], face: Math.PI, cds: [9, 9], pack: [], keys: [[-0.9, 'run', [3, -12]]] }, { hud: 'hud' }, 2);
field('cross2', { level: 'spire' }, { warm: 0.9, zoom: 1.2, h: [2.6, 8.5], face: Math.PI, cds: [9, 9], pack: [], keys: [[-0.9, 'run', [3, -12]]] }, { hud: 'hud' }, 2);
field('gate', { level: 'gate' }, { warm: 0.8, zoom: Z, h: [3, -33.6], face: Math.PI, cds: [1.6, 0], pack: [['hushed', 2.2, -37.6], ['hushed', 3.8, -37.9], ['hushed', 1.4, -39.0], ['hushed', 4.6, -39.4], ['ghoul', 3.0, -40.2], ['hushed', 2.2, -41.2], ['hushed', 4.2, -41.6]], aggro: true,
  keys: [[0.15, 'dash', [3, -42]], [0.22, 'attack', [3, -36]], [0.5, 'mash', { r: 5 }], [1.75, 'dash', [3, -36]], [1.85, 'mash', { r: 5 }]] }, { hud: 'hud', low: (T, t) => { const h = T.hero(); const p = T.sm('p', [h.x, h.z], 6); return { pos: [p[0] + 3.0, 0.55, p[1] + 3.0], look: [p[0] - 0.4, 1.25, p[1] - 0.6], fov: 58, roll: -4, near: 0.9, ex: 1.35, fog: [8, 60] }; } }, 3.4);
field('brute', { level: 'nave' }, { warm: 0.8, zoom: 1.48, h: [0, -27.2], face: Math.PI, cds: [2.4, 9], pack: [['brute', 0.2, -30.6, true], ['hushed', -3.4, -31.6], ['hushed', 3.4, -31.9]], aggro: true,
  cues: [[0.0, (w) => { const b = window.__T.foes ? w.ents.find((e) => e.type === 'brute') : null; if (b) { b.state = 'idle'; w.foeAttack(b, window.__T.SLAM || (window.__T.SLAM = window.__T.DEF.ATTACKS.slam)); } }]],
  keys: [[0.84, 'dash', [2.6, -31.5]], [1.08, 'mash', { r: 6 }]] }, { hud: 'hud' }, 3.6);
field('vesper', { level: 'orchard', hero: 'huntress' }, { warm: 0.8, zoom: 1.22, h: [3, -4.4], face: Math.PI, cds: [0.5, 0.2], tier: 5, aggro: true, pack: [['hushed', 2, -9.6], ['hushed', 4.4, -9.8], ['ghoul', 3.2, -10.6], ['hushed', 5.8, -9.0], ['hushed', 0.4, -9.2], ['ghoul', 1.2, -11], ['hushed', 6.6, -10.4]],
  keys: [[-0.3, 'hold', true], [-0.3, 'run', [7.4, -3.6]], [0.8, 'dash', [9, -5]], [1.05, 'run', [4, -2.6]]] }, { hud: 'hud' }, 3);
field('bram', { level: 'frostmarch', hero: 'bellbreaker' }, { warm: 0.8, zoom: Z, h: [4.0, -45.2], face: Math.PI, cds: [0, 9], aggro: true, pack: [['hushed', 3, -49], ['hushed', 5, -49.2], ['ghoul', 4, -50.4], ['hushed', 6.4, -48.4], ['hushed', 1.6, -48.6], ['warden', 4, -51.6]],
  keys: [[-0.1, 'run', [4, -48]], [0.3, 'run', null], [0.52, 'attack'], [1.0, 'attack'], [1.15, 'attack'], [1.6, 'attack'], [2.0, 'attack']] }, { hud: 'hud' }, 2.6);
field('horde', { level: 'gate' }, { warm: 0.9, zoom: 1.2, h: [3, -37.4], face: Math.PI, meter: 100, cds: [9, 9], aggro: true, pack: Array.from({ length: 18 }, (_, i) => [i % 5 === 4 ? 'ghoul' : 'hushed', 3 + Math.sin(i * 0.698 + (i > 8 ? 0.35 : 0)) * (i > 8 ? 6.4 : 4.6), -37.4 + Math.cos(i * 0.698 + (i > 8 ? 0.35 : 0)) * (i > 8 ? 6.0 : 4.4)]),
  keys: [[0.5, 'ult'], [2.9, 'run', [6, -39]]] }, { hud: 'hud', low: (T, t) => T.orbit(T.hero(), { a: 2.5 + t * 0.35, d: 6.2, y: 0.9, ly: 1.4, fov: 58, near: 0.8, rate: 7, ex: 1.3 }) }, 4.2);

// ---- ASHMAW: it hunts her under the sand; the sand goes quiet; it comes up under her; then the jaws
boss('worm', { level: 'ashdunes', boss: 'sandwyrm' }, { phase: 3, b: [-5.0, -53.8], h: [-1.0, -52.4], cds: [9, 9],
  cues: [[0, () => window.__T.move('burrow')], [3.5, () => window.__T.move('fang')]],
  keys: [[0, 'run', [16, -46.6]], [1.56, 'run', null], [2.2, 'dash', [16, -46.4]], [2.42, 'run', [13.4, -47]], [3.0, 'run', null], [4.16, 'dash', [11, -53]], [4.4, 'mash', { r: 9 }]] }, {
  run: (T, t) => { const h = T.hero(); const p = T.sm('p', [h.x, h.z], 7); return { pos: [p[0] + 3.5, 0.38, p[1] + 1.9], look: [p[0] - 2.0, 1.15, p[1] - 0.5], fov: 62, roll: -4, near: 0.4, fog: [8, 60], ex: 1.05 }; },
  up: (T, t) => { const b = T.boss(), h = T.hero(); const d = b.ai && b.ai.dig; if (d && d.lock) T.S.L = [d.lock.x, d.lock.z]; const L = T.S.L || [h.x, h.z]; const up = T.sm('u', t > 2.44 ? 1 : 0, 8); return { pos: [L[0] + 3.4, 0.28, L[1] + 3.0], look: [L[0] - 0.2, 0.95 + up * 1.5, L[1] - 0.3], fov: 70, roll: 6, near: 0.3, fog: [8, 60], ex: 1.05 }; },
  counter: (T, t) => { const h = T.hero(), b = T.boss(); const p = T.sm('p', [h.x * 0.55 + b.x * 0.45, h.z * 0.55 + b.z * 0.45], 7); return { pos: [p[0] + 1.6, 0.45, p[1] - 4.6], look: [p[0], 1.75, p[1]], fov: 62, roll: 5, near: 1.2, fog: [8, 60], ex: 1.05 }; },
  jaws: (T, t) => { const h = T.hero(), b = T.boss(); if (t < 4.1) T.S.j = [h.x, h.z, Math.atan2(b.x - h.x, b.z - h.z)]; const [x, z, A] = T.S.j; return { pos: [x - Math.sin(A) * 2.0 + Math.cos(A) * 0.6, 0.6, z - Math.cos(A) * 2.0 - Math.sin(A) * 0.6], look: [x + Math.sin(A) * 4, 2.1, z + Math.cos(A) * 4], fov: 64, roll: -5, near: 0.3, fog: [8, 60], ex: 1.05 }; },
  hud: 'hud' }, 5.4);

// ---- THE PYRE SAINT: the cross of fire
boss('pyre', { level: 'foundry', boss: 'pyresaint' }, { phase: 2, b: [1.0, -52.6], h: [1.0, -46.2], cds: [0, 9],
  cues: [[0, () => window.__T.move('cross')], [2.9, () => window.__T.move('brand')]],
  keys: [[0.55, 'run', [2.6, -47.6]], [1.0, 'run', null], [1.73, 'dash', 'boss'], [1.8, 'attack', 'boss'], [2.0, 'attack', 'boss'], [2.2, 'attack', 'boss'], [2.45, 'attack', 'boss'], [2.7, 'attack', 'boss']] }, {
  low: (T, t) => { const h = T.hero(), b = T.boss(); const p = T.sm('p', [h.x, h.z], 5); return { pos: [p[0] - 1.3, 0.4, p[1] + 3.1], look: [b.x, 2.6 + (b.leapH || 0) * 0.5, b.z], fov: 62, roll: 3, near: 0.4, fog: [8, 60], ex: 1.1 }; },
  high: (T, t) => { const b = T.boss(); return { pos: [b.x + 5.2 - t * 0.5, 7.6 - t * 0.5, b.z + 8.2 - t * 0.5], look: [b.x, 0.5, b.z + 2.7], fov: 57, roll: 6 - t * 2, near: 1, fog: [20, 80], ex: 1.1 }; },
  top: (T, t) => { const b = T.boss(); return { pos: [b.x + 0.01, 17 - t * 0.8, b.z + 2.2], look: [b.x, 0, b.z + 0.6], fov: 48, roll: 14 - t * 7, near: 2, fog: [30, 90], ex: 1.1 }; },
  hud: 'hud' }, 4.4);

// ---- THE CLOCKMASTER: midnight, twelve hands struck one after another round the dial
boss('clock', { level: 'spire', boss: 'clockmaster' }, { phase: 3, b: [4, -53.4], h: [5.6, -47.4], cds: [9, 9],
  cues: [[0, () => window.__T.move('midnight')]],
  keys: [[0.35, 'run', [9.0, -50.5]], [1.15, 'run', null], [2.42, 'dash', 'boss'], [2.5, 'attack', 'boss'], [2.6, 'mash', { r: 9 }]] }, {
  top: (T, t) => { const b = T.boss(); return { pos: [b.x, 14.5 - t * 0.9, b.z + 3.0], look: [b.x, 0, b.z + 0.6], fov: 50, roll: -14 + t * 11, near: 2, fog: [30, 90], ex: 1.1 }; },
  low: (T, t) => { const h = T.hero(), b = T.boss(); return { pos: [2.9 + t * 0.25, 0.4, -46.2 - t * 0.35], look: [4.6, 2.3, -54], fov: 58, roll: 4 - t, near: 0.4, fog: [8, 60], ex: 1.1 }; },
  hit: (T, t) => { const h = T.hero(), b = T.boss(); const p = T.sm('p', [h.x, h.z], 8); const a = Math.atan2(b.x - h.x, b.z - h.z); const A = T.sm('a', a, 5) + 0.7; return { pos: [p[0] - Math.sin(A) * 3.1, 0.6, p[1] - Math.cos(A) * 3.1], look: [p[0] + Math.sin(a) * 1.0, 1.6, p[1] + Math.cos(a) * 1.0], fov: 60, roll: -4, near: 0.4, fog: [8, 60], ex: 1.1 }; },
  hud: 'hud' }, 4.3);

// ---- THE STILLED RONIN: both still in the rain, then both move, then both stand with their backs turned
boss('ronin', { level: 'heights', boss: 'ronin' }, { phase: 1, b: [-2.6, -47.0], h: [-2.6, -40.2], cds: [9, 9],
  cues: [[0.2, () => window.__T.move('iai')]],
  keys: [[1.45, 'dash', 'boss']] }, {
  west: (T, t) => ({ pos: [-9.4 + t * 0.35, 0.42, -43.4], look: [-2.6, 1.75, -43.4], fov: 58, roll: 0, near: 0.4, fog: [10, 70], ex: 1.05 }),
  tele: (T, t) => ({ pos: [-12.4, 0.6, -40.6 - t * 0.2], look: [-2.6, 1.45, -43.6], fov: 40, roll: -1.5, near: 0.4, fog: [12, 70], ex: 1.05 }),
  south: (T, t) => ({ pos: [-3.5, 0.6, -36.0 - t * 0.35], look: [-2.35, 1.9, -47], fov: 41, roll: -2, near: 0.4, fog: [10, 70], ex: 1.05 }),
  after: (T, t) => { const h = T.hero(); return { pos: [h.x - 0.9, 0.85, h.z - 3.0 + t * 0.12], look: [h.x + 0.95, 1.3, h.z + 1], fov: 38, roll: -2, near: 0.2, fog: [8, 60], ex: 1.05 }; },
  eyes: (T, t) => { const h = T.hero(); return { pos: [h.x - 0.42 + t * 0.06, 1.66, h.z - 1.35], look: [h.x + 0.02, 1.72, h.z], fov: 22, roll: 4, near: 0.1, fog: [6, 40], ex: 1.1 }; },
  hat: (T, t) => { const b = T.boss(); return { pos: [-1.6, 1.5, -44.4], look: [-2.55, 2.12, -47.0], fov: 37 - t * 2.5, roll: -4, near: 0.1, fog: [6, 40], ex: 0.8 }; } }, 3.6);
