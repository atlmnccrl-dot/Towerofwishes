// The opening film (the first run, before the Old Road; S.replay: shown again, it ends on the title). Shot with the
// cinema's lens (cutscene.js lens): a real camera in the real places, and no two shots alike. Each enemy is met the way
// it should be feared, and each has its own lens, its own move, its own light and its own sound:
//   the bell      from underneath, looking up its throat; one toll
//   the silence   the rain stops in the air; a slow stretch of the world behind Saint Silence; no sound at all
//   the street    through your own eyes, among the Hushed; they stop; they turn
//   the Gaoler    from the stones, on your side, as his boots come
//   the King-Crab black water, two eyes; one lightning bolt shows the rest
//   the Mother    from the rafters, turning down like a leaf over her kneeling children
//   the Ronin     drained of colour, dead still, a far lens and the moon; one cut
//   the Hoarfrost King   over the shoulder of a very small warden; the snow swallows it
//   Ashmaw        skimming the sand until the sand opens
//   the Archon    a fall, head first, into his seal
//   the Wheel     from inside its hub, out, until the size of it shows
//   the Seraph    lying under her as she comes down across the sun
//   the Founder   in the dark, one frame of light for each blow of the hammer
//   God           a long walk toward someone who has been waiting
// PROPOSAL: the words on the cards, the order of the shots.
import { lens, spawn, remove, walk, anim, wait, shake, sound, music, call, title, tween, place, par, seq } from '../cutscene.js';
import { CALM } from '../../engine/calm.js';
import { bellOf } from './util.js';

const bossAt = (SS) => (SS.def && SS.def.boss ? { x: SS.def.boss.x, z: SS.def.boss.z } : { x: SS.def.start.x, z: SS.def.start.z - 8 });
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const soft = (k) => { k = cl(k); return k * k * (3 - 2 * k); }, out = (k) => 1 - Math.pow(1 - cl(k), 3), into = (k) => Math.pow(cl(k), 2.6);
const mixA = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), mix = (a, b, k) => a + (b - a) * k;
const shakeOn = (cs) => cs.g.settings.shake !== false;
// between two camera set-ups { p, l, f, r } round the boss (offsets from where it stands: right, up, toward us)
const move = (A, a, b, k, o = {}) => { const p = mixA(a.p, b.p, k), l = mixA(a.l, b.l, k); return { pos: [A.x + p[0], p[1], A.z + p[2]], look: [A.x + l[0], l[1], A.z + l[2]], fov: mix(a.f, b.f, k), roll: mix(a.r || 0, b.r || 0, k), ...o }; };
// a hand holds this one: it breathes
const hand = (L, t, n = 0.03) => { L.pos[0] += Math.sin(t * 1.9) * n; L.pos[1] += Math.sin(t * 2.7 + 1) * n * 0.7; L.roll = (L.roll || 0) + Math.sin(t * 1.3 + 2) * n * 14; return L; };
const film = (dur, fn, ...beats) => par(lens((k, cs, t) => fn(k, bossAt(cs.S), t, cs), dur, { wait: false }), wait(dur), ...beats.map((b) => (Array.isArray(b) ? seq(...b.flat()) : b)));
const expo = (cs, k) => { cs.g.r.post.exposure = (cs.ex0 ?? (cs.ex0 = cs.g.r.post.exposure)) * (CALM.on ? Math.max(0.45, Math.min(1, k)) : k); };
const white = (k = 0.8) => call((cs) => { cs.g.r.post.flash = k; cs.g.flashT = 0.1; });
// black, and the next place behind it; words, if any, hold the dark while it is made ready
const dark = (level, o = {}) => [
  call((cs) => { cs.fade = 1; cs.g.r.post.flash = 0; cs.g.r.post.desat = 0; if (o.words) cs.titleCard = { text: o.words, sub: '', t: 0, dur: o.hold ?? 2 }; }), wait(0.03),
  place(level, { at: 'boss' }), call((cs) => { cs.g.r.post.dawn = 0; cs.ex0 = undefined; cs.g.atmos.lightning = false; }), o.words ? wait((o.hold ?? 2) - 0.25) : null,
];
const WALKERS = [[-1.1, -6.3], [1.0, -7.2], [-0.3, -9.0], [2.3, -9.3], [-2.4, -9.8], [0.8, -11.4], [-1.4, -12.6]];
const lit = call((cs) => { cs.fade = 0; });
const lift = (dur) => tween((k, cs) => { cs.fade = 1 - soft(k); }, dur, { wait: false });
const boss = (type, o = {}) => spawn('b', (SS) => { const p = bossAt(SS); return { boss: type, x: p.x + (o.x || 0), z: p.z + (o.z || 0), y: o.y, face: (o.face ?? 0) * Math.PI / 180, anim: o.anim || 'idle', scale: o.scale }; });
const name = (at, text, sub, from, dur) => [wait(from), title(text, sub, dur, { style: 'name', at })];
const ring = (r, col, y) => call((cs) => { const b = cs.actor('b'); if (b) cs.g.fx.shockRing(b.x, b.z, r, col, 0.6); });

export const opening = {
  id: 'opening', music: 'none', fadeIn: true, quickSkip: true,
  steps: (S) => [
    // ------------------------------------------------ the bell, from underneath: rope and bronze, turning. One toll
    place('belfry', { at: 'bell' }), call((cs) => { cs.g.r.post.dawn = 0; cs.g.atmos.lightning = false; }), lift(1.8),
    film(5.0, (k, A, t, cs) => {
      const b = bellOf(cs.S), x = b && b.pivot ? b.pivot.position.x : A.x, z = b && b.pivot ? b.pivot.position.z : A.z - 8;
      return { pos: [x + 0.2, mix(0.3, 0.75, soft(k)), z + 0.5], look: [x, 6, z], fov: mix(74, 58, soft(k)), roll: mix(-28, 14, soft(k)), fog: [6, 40] };
    }, [wait(1.7), sound('toll', { f: 55, vol: 1 }), sound('bigBell', { vol: 1 }), call((cs) => { const b = bellOf(cs.S); if (b && b.ring) b.ring(); }), shake(0.9, 1.6)],
    [wait(2.1), title('FOR A THOUSAND YEARS THE BELL GAVE THE WORLD ITS DAWN.', '', 2.8, { style: 'low' })]),

    // ------------------------------------------------ the silence: the rain hangs in the air; the world stretches away
    boss('silence', { face: -38 }), call((cs) => { cs.g.sound.setRain(0); cs.g.atmos.still = true; }),
    film(4.6, (k, A) => { const d = mix(4.4, 17, soft(k)); return { pos: [A.x + 0.9, 1.0, A.z + d], look: [A.x + 0.1, 1.95, A.z], fov: 2 * Math.atan(2.35 / d) * 180 / Math.PI, fog: [8, 70] }; },
      [wait(1.3), title('THEN IT FELL SILENT.', '', 2.7, { style: 'low' })]),
    remove('b'),

    // ------------------------------------------------ the street: your own eyes. You walk with them. They stop. They turn
    ...dark('gate', { words: 'THE NIGHT NEVER ENDED.', hold: 1.9 }),
    call((cs) => { cs.g.sound.setRain(1); }), music('title'),
    ...WALKERS.map(([x, z], i) => spawn('h' + i, (SS) => ({ foe: 'hushed', x: SS.def.start.x + x, z: SS.def.start.z + z, face: Math.PI }))),
    lift(0.5),
    film(4.7, (k, A, t, cs) => {
      const s = cs.S.def.start; const w = cl(t / 2.7), go = 3.6 + 2.7 * (w - w * w * 0.25), step = t < 2.7 ? 1 : Math.max(0, 1 - (t - 2.7) * 3);
      return { pos: [s.x + Math.sin(t * 3.4) * 0.05 * step, 1.62 + Math.abs(Math.sin(t * 5.2)) * 0.07 * step, s.z - go], look: [s.x + Math.sin(t * 0.8) * 0.7 * step, 1.45, s.z - go - 6], fov: mix(66, 50, soft((t - 3.0) / 1.6)), roll: Math.sin(t * 2.6) * 1.3 * step, fog: [4, 26] };
    }, ...[0, 1, 2, 3, 4, 5, 6].map((i) => walk('h' + i, (SS) => { const o = WALKERS[i]; return { x: SS.def.start.x + o[0], z: SS.def.start.z + o[1] - 2.4 }; }, { speed: 0.88, wait: false })),
    ...[0, 0.55, 1.1, 1.65, 2.2].map((d) => [wait(d), sound('step', { vol: 2.4 })]),
    [wait(3.05), music('none'), call((cs) => { for (let i = 0; i < 7; i++) { const a = cs.actor('h' + i); if (a) { a.face = Math.atan2(cs.lens.pos[0] - a.x, cs.lens.pos[2] - a.z); a.vx = a.vz = 0; } } }), sound('tele', { vol: 3 }), sound('rise', { vol: 2 })]),
    ...[0, 1, 2, 3, 4, 5, 6].map((i) => remove('h' + i)),

    // ------------------------------------------------ the Gaoler: you are on the stones, on your side, and his boots come
    boss('gaoler', { z: -5.2, x: -0.8 }), white(0.5), sound('hitHeavy'),
    film(3.9, (k, A, t) => { const up = soft((t - 2.0) / 1.1); return hand({ pos: [A.x + 0.5, 0.2, A.z + 3.9], look: [A.x - 0.2 * up, mix(0.5, 2.9, up), A.z], fov: mix(48, 58, up), roll: mix(64, 12, soft((t - 1.7) / 1.4)), fog: [4, 34] }, t, 0.02); },
      walk('b', (SS) => { const p = bossAt(SS); return { x: p.x - 0.1, z: p.z + 1.3 }; }, { speed: 2.9, wait: false }),
      ...[0.15, 0.7, 1.25, 1.8].map((d, i) => [wait(d), sound('hitHeavy', { vol: 0.35 + i * 0.2 }), sound('clang', { vol: 0.12 + i * 0.05 }), shake(0.15 + i * 0.1, 0.18)]),
      name('right', 'THE GAOLER', 'GALLOWS GATE', 2.25, 1.6)),
    remove('b'),

    // ------------------------------------------------ the King-Crab: black, two eyes, and one bolt that shows the rest
    ...dark('docks'), boss('kingcrab', { z: -1.5 }), sound('splash', { vol: 1 }), lit,
    film(3.7, (k, A, t, cs) => {
      const b = 1.5; expo(cs, t < b ? 0.05 + 0.03 * Math.sin(t * 2) : t < b + 0.14 ? 2.1 : t < b + 0.24 ? 0.12 : t < b + 0.42 ? 1.7 : mix(0.34, 0.9, soft((t - b - 0.42) / 0.5)));
      const rush = into((t - 2.7) / 1.0); return hand({ pos: [A.x - 1.4 + rush, mix(0.35, 0.8, rush), A.z + mix(8.6, 7.6, k)], look: [A.x, mix(1.7, 2.2, k), A.z], fov: mix(58, 72, rush), roll: -7, fog: [6, 40] }, t, 0.05);
    }, [wait(1.5), sound('thunder', { vol: 1.2, big: true }), shake(0.5, 0.6)], [wait(2.05), anim('b', 'roar'), sound('roar', { vol: 0.9 })],
    tween((k, cs) => { const a = cs.actor('b'); if (a) { const q = into((k * 3.7 - 2.7) / 1.0); a.z = bossAt(cs.S).z - 1.5 + q * 4.6; a.anim = q > 0.02 ? 'walk' : a.anim; } }, 3.7),
    name('left', 'THE DROWNED KING-CRAB', 'MIREWATER DOCKS', 1.95, 1.7)),
    remove('b'),

    // ------------------------------------------------ the Hollow Mother: from the rafters, turning down over her children
    ...dark('undercroft'), boss('hollowmother', { anim: 'kneel' }),
    ...[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => { const a = i / 9 * Math.PI * 2; return spawn('c' + i, (SS) => { const p = bossAt(SS); return { foe: 'hushed', x: p.x + Math.sin(a) * 3.3, z: p.z + Math.cos(a) * 3.3, face: a + Math.PI, anim: 'kneel' }; }); }),
    call((cs) => { cs.g.sound._choir && cs.g.sound.ctx && cs.g.sound._choir(cs.g.sound.ctx.currentTime, [110, 164.8, 174.6, 220], 4.4, 0.05); }), lift(0.4),
    film(4.4, (k, A, t) => { const e = soft(t / 2.7), q = soft((t - 2.35) / 1.5), th = q * 1.42, d = mix(mix(8.2, 6.4, e), 5.4, q); return { pos: [A.x, 0.9 + Math.cos(th) * d - 0.9 * (1 - q), A.z + 0.05 + Math.sin(th) * d], look: [A.x, mix(0, 2.9, q), A.z], fov: mix(74, 52, e), roll: mix(150, 0, soft(t / 3.4)), fog: [8, 40] }; },
      [wait(2.8), anim('b', 'roar'), sound('vanish', { vol: 1 })], name('right', 'THE HOLLOW MOTHER', 'THE UNDERCROFT', 2.75, 1.65)),
    remove('b'), ...[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => remove('c' + i)),

    // ------------------------------------------------ the Ronin: no colour, no movement, a far lens and the moon. One cut
    ...dark('heights'), boss('ronin', { face: 15, anim: 'kamae' }), call((cs) => { cs.g.sound.setRain(0.25); }), lit,
    film(4.4, (k, A, t, cs) => {
      cs.g.r.post.desat = t < 2.75 ? 1 : 0; const cutT = t > 2.75;
      if (!cutT) return { pos: [A.x - 11 + t * 0.1, 0.35, A.z - 0.9], look: [A.x, 2.5, A.z + 0.2], fov: 25, fog: [16, 60], sky: MOON };
      const q = t - 2.75; return { pos: [A.x + 1.5, 1.9, A.z + 3.5 - q * 0.2], look: [A.x - 0.5, 2.35, A.z], fov: 42, roll: -9 + q, fog: [5, 40] };
    }, [wait(2.1), sound('ember', { vol: 3 })], [wait(2.55), anim('b', 'iai'), sound('slashA', { vol: 3 }), sound('swingHeavy', { vol: 1 }), call((cs) => { const b = cs.actor('b'); if (b) cs.g.fx.slashLine(b.x, 1.7, b.z, 14, [4, 4, 4.4], 0.3); }), wait(0.18), white(1)],
    [wait(3.6), sound('equip', { vol: 1.4 })], name('left', 'THE STILLED RONIN', 'THE CROWN HEIGHTS', 2.95, 1.4)),
    remove('b'),

    // ------------------------------------------------ the Hoarfrost King: how small you are; then the snow takes both
    ...dark('frostmarch', { words: 'SOMEONE WILL HAVE TO WALK THERE.', hold: 1.7 }), boss('frostgiant', { z: -3, scale: 3.5 }), music('boss'),
    spawn('w', (SS) => { const p = bossAt(SS); return { hero: 'warden', x: p.x - 0.9, z: p.z + 6.4, face: Math.PI, anim: 'idle' }; }), lit,
    film(4.1, (k, A, t) => { const w = soft((t - 3.0) / 0.8); return { pos: [A.x - 0.1, mix(0.7, 1.0, k), A.z + mix(9.4, 8.5, soft(k))], look: [A.x - 0.2, mix(1.4, 5.4, soft(t / 1.9)), A.z - 3], fov: mix(56, 70, soft(t / 1.9)), fog: [mix(7, 0.5, w), mix(46, 3.2, w)], sky: SNOW }; },
      walk('b', (SS) => { const p = bossAt(SS); return { x: p.x, z: p.z - 0.4 }; }, { speed: 1.5, wait: false }), [wait(0.8), sound('boom', { vol: 0.6 }), shake(0.4, 0.4), wait(0.85), sound('boom', { vol: 0.8 }), shake(0.5, 0.4)],
      [wait(2.3), anim('b', 'smash'), wait(0.75), sound('boom'), sound('clang', { vol: 1 }), shake(1, 0.6), white(0.7)], name('low', 'THE HOARFROST KING', 'THE FROSTMARCH', 1.6, 1.8)),
    remove('b'), remove('w'),

    // ------------------------------------------------ Ashmaw: fast and low over the sand, until the sand opens
    ...dark('ashdunes'), boss('sandwyrm', { y: -9, scale: 2.6 }), lit,
    film(3.4, (k, A, t) => { const r = out(t / 1.5); const up = soft((t - 1.25) / 0.7); const a = mix(1.5, 0.25, r), d = mix(9, 6.2, r); return hand({ pos: [A.x + Math.sin(a) * d, mix(0.28, 0.6, up), A.z + Math.cos(a) * d], look: [A.x, mix(0.5, 4.4, up), A.z], fov: mix(78, 62, up), roll: mix(-20, 5, r), fog: [8, 46] }, t, 0.06); },
      tween((k, cs) => { const a = cs.actor('b'); if (a) { const t = k * 3.4 - 1.3; a.leapH = t < 0 ? -9 : -9 + 8.9 * out(t / 0.5); } }, 3.4),
      ...[0.2, 0.5, 0.8, 1.1].map((d) => [wait(d), call((cs) => { const p = bossAt(cs.S); cs.g.fx.dust(p.x + Math.sin(d * 9) * 2, p.z + Math.cos(d * 7) * 2, 12); }), shake(0.12 + d * 0.2, 0.3), sound('boom', { vol: 0.2 + d * 0.2 })]),
      [wait(1.35), ring(8, [2.6, 1.8, 0.8]), sound('boom'), sound('roar', { vol: 1 }), shake(1, 0.8), call((cs) => { const p = bossAt(cs.S); cs.g.fx.dust(p.x, p.z, 50); }), anim('b', 'roar')], name('left', 'ASHMAW', 'THE ASH DUNES', 1.75, 1.5)),
    remove('b'),

    // ------------------------------------------------ the Archon: you fall, head first, into his seal
    ...dark('abyss'), boss('archon'), sound('vanish'), lit,
    film(3.6, (k, A, t) => { const f = into(t / 1.35), s = soft((t - 1.2) / 0.75); return { pos: [A.x + 0.2, mix(mix(46, 7, f), 0.6, s), A.z + mix(0.6, 6.4, s)], look: [A.x, mix(0, 3.1, s), A.z], fov: mix(82, 50, s), roll: mix(mix(260, 120, f), 0, s), fog: [14, 90] }; },
      [wait(1.35), sound('boom'), shake(0.9, 0.6), ring(9, [3, 0.6, 0.3])], [wait(1.8), anim('b', 'raise'), sound('roar', { vol: 0.8 })], name('left', 'THE HOLLOW ARCHON', 'THE ABYSS', 1.95, 1.6)),
    remove('b'),

    // ------------------------------------------------ the Wheel: from inside it, out, until its size shows
    ...dark('empyrean'), boss('wheel', { face: 30 }), white(0.9), sound('bigBell'), lit,
    film(3.4, (k, A, t) => { const e = soft(k * 1.12); const d = mix(1.1, 12.5, e), a = mix(-1.0, 0.5, soft(k)); return { pos: [A.x + Math.sin(a) * d, mix(3.0, 0.8, e), A.z + Math.cos(a) * d], look: [A.x, mix(3.0, 4.4, e), A.z], fov: mix(88, 54, e), roll: mix(-150, 0, e), fog: [12, 90] }; },
      [wait(0.1), sound('special')], name('right', 'THE WHEEL', 'THE EMPYREAN', 1.5, 1.7)),
    remove('b'),

    // ------------------------------------------------ the Seraph: she comes down on you across the sun
    ...dark('halo'), boss('seraph', { y: 17 }), lit,
    film(3.4, (k, A, t) => ({ pos: [A.x + 0.4, 0.4, A.z + 2.1], look: [A.x, mix(16, 5.2, soft(k)), A.z + mix(1.6, 0, k)], fov: mix(38, 66, soft(k)), roll: mix(35, -6, soft(k)), fog: [20, 90], sky: SUN }),
      tween((k, cs) => { const a = cs.actor('b'); if (a) a.leapH = mix(17, 1.5, out(k)); }, 3.2), [wait(0.2), anim('b', 'cast'), sound('special')], name('low', 'THE LAST SERAPH', 'THE BROKEN HALO', 1.6, 1.6)),
    remove('b'),

    // ------------------------------------------------ the Founder: darkness, and a light for each blow of the hammer
    ...dark('cradle'), boss('firstfounder'), music('none'), lit,
    film(3.8, (k, A, t, cs) => {
      const n = Math.min(3, Math.floor(t / 0.72)), q = t - n * 0.72; expo(cs, n < 3 ? 0.06 + 1.5 * Math.exp(-q * 5) : mix(1.6, 0.95, soft(q / 0.6)));
      const C = [{ p: [-2.6, 0.35, 2.4], l: [-0.9, 0.6, 0.2], f: 44, r: 14 }, { p: [0.7, 3.5, 2.6], l: [0, 4.0, 0], f: 34, r: 5 }, { p: [1.6, 0.9, -4.2], l: [0, 2.6, 0], f: 60, r: -12 }, { p: [1.4, 0.35, 5.6], l: [0.2, 3.0, 0], f: 58, r: 6 }][n];
      return move(A, C, { ...C, p: [C.p[0] * 0.94, C.p[1], C.p[2] * 0.94] }, cl(q / 1.6), { fog: [6, 60] });
    }, ...[0, 0.72, 1.44].map((d) => [wait(d), sound('clang', { vol: 1.5 }), sound('boom', { vol: 0.6 }), shake(0.4, 0.25), call((cs) => { const p = bossAt(cs.S); cs.g.fx.sparks(p.x - 0.9, 0.5, p.z + 1, 0, 22, [3, 1.6, 0.5]); })]),
    [wait(2.16), anim('b', 'smash'), sound('clang', { vol: 1.8 }), wait(0.5), sound('boom'), shake(1, 0.7), ring(8, [3, 1.2, 0.3])], name('right', 'THE FIRST FOUNDER', 'THE CRADLE OF BRONZE', 2.4, 1.4)),
    remove('b'),

    // ------------------------------------------------ God: a long walk toward someone who has been waiting
    ...dark('throne', { words: 'AND AT THE END OF THE ROAD', hold: 1.9 }), call((cs) => { cs.g.r.post.dawn = 0.12; cs.g.sound.setRain(0); }),
    boss('god'), spawn('w', (SS) => { const p = bossAt(SS); return { hero: 'warden', x: p.x + 0.3, z: p.z + 15.5, face: Math.PI }; }), lift(1.2),
    film(5.0, (k, A, t) => ({ pos: [A.x + 1.6, mix(0.45, 1.1, soft(k)), A.z + mix(19.5, 17.4, soft(k))], look: [A.x, mix(0.9, 7.2, soft((t - 1.0) / 3.2)), A.z], fov: 50, fog: [26, 110], sky: HEAVEN }),
      walk('w', (SS) => { const p = bossAt(SS); return { x: p.x + 0.3, z: p.z + 11.6 }; }, { speed: 0.85, wait: false }), [wait(1.4), sound('bigBell', { vol: 0.9 })], [wait(3.4), sound('toll', { f: 55, vol: 1 })]),
    spawn('dawn', (SS) => { const p = bossAt(SS); return { foe: 'dawnbell', x: p.x - 4.6, z: p.z + 4.2, y: 14, face: 0.3, scale: 2.8 }; }), spawn('dusk', (SS) => { const p = bossAt(SS); return { foe: 'duskbell', x: p.x + 4.6, z: p.z + 4.2, y: 14, face: -0.3, scale: 2.8 }; }),
    film(2.5, (k, A, t) => ({ pos: [A.x + 13, 1.2, A.z + 14 - t], look: [A.x - 1, 4.2, A.z + 3], fov: 44, roll: -5, fog: [26, 110], sky: HEAVEN }),
      tween((k, cs) => { for (const [i, id] of ['dawn', 'dusk'].entries()) { const a = cs.actor(id), q = cl((k * 2.5 - 0.35 - i * 0.45) / 0.55); if (a) a.leapH = 14 * (1 - q * q); } }, 2.5),
      ...[['dawn', 0.9, [3, 2.2, 0.8]], ['dusk', 1.35, [1.6, 0.8, 2.8]]].map(([id, d, c]) => [wait(d), sound('boom'), sound('bigBell', { vol: 0.8 }), call((cs) => { const a = cs.actor(id); if (a) cs.g.fx.shockRing(a.x, a.z, 7, c, 0.7); if (shakeOn(cs)) cs.g.r.shake(1, 0.6); })])),
    film(3.0, (k, A) => ({ pos: [A.x + mix(0.9, 0.1, soft(k)), mix(5.6, 7.0, soft(k)), A.z + mix(11, 4.4, into(k))], look: [A.x, 7.7, A.z], fov: mix(42, 34, k), fog: [26, 110], sky: HEAVEN }),
      [wait(0.2), anim('b', 'raise')], [wait(1.4), sound('special'), sound('bigBell', { delay: 0.2 })], [wait(1.9), tween((k, cs) => { cs.g.r.post.flash = Math.min(1, k * 1.3); cs.g.r.post.exposure = (cs.ex0 ?? (cs.ex0 = cs.g.r.post.exposure)) * (1 + k * (CALM.on ? 0.1 : 1.6)); }, 1.1)]),
    call((cs) => { cs.fade = 1; cs.g.r.post.flash = 0; if (cs.ex0 !== undefined) cs.g.r.post.exposure = cs.ex0; cs.g.r.post.desat = 0; cs.g.atmos.still = false; cs.lens = null; }, { keep: true }),
    wait(0.8),
    // the first run goes straight on to the Old Road: the title drops after the duel there (tutorial.js)
    S.replay ? title('BELLMOURN', 'RING THE BELL. BRING THE DAWN.', 3.6, { style: 'logo' }) : title('THE OLD ROAD', '', 2.2),
    wait(0.3),
  ],
};
// the skies some shots ask for
const MOON = { horizon: 0x2c3038, zenith: 0x04050a, moon: { yaw: 84, pitch: 13, r: 7, color: [0.92, 0.95, 1.05] }, clouds: 0.7 };
const SNOW = { horizon: 0x9ab4d8, zenith: 0x1a2840, clouds: 1 };
const SUN = { horizon: 0x5a4418, zenith: 0x1c1406, moon: { yaw: 180, pitch: 84, r: 17, color: [3.2, 2.5, 1.3] }, clouds: 0.8 };
const HEAVEN = { glow: [0.5, 0.42, 0.24], clouds: 1 };

export default { [opening.id]: opening };
