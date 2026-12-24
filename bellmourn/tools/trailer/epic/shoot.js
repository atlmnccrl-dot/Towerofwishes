// Frame-exact capture with a cinema lens on the live game. node shoot.js <shots.js#name> <outdir>
// SMALL=1 (640x360), EVERY=n (keep each nth frame, the others are simulated but not drawn), FROM/TO seconds.
const fs = require('fs'), path = require('path'); const { chromium } = require('playwright');
const [file, outDir] = process.argv.slice(2); const base = process.env.BASE || 'http://127.0.0.1:8795/bellmourn/';
const [mp, name] = file.split('#'); const shot = require(path.resolve(mp))[name]; if (!shot) { console.error('no shot', name); process.exit(1); }
const SMALL = !!process.env.SMALL, EVERY = +(process.env.EVERY || 1), FPS = 60, FROM = +(process.env.FROM || shot.from || 0), TO = +(process.env.TO || shot.to || shot.dur || 6);
const W = SMALL ? 640 : 1920, H = SMALL ? 360 : 1080;
const src = (f) => { if (!f) return null; const s = f.toString(); if (/^(async\s+)?function\b/.test(s) || /=>/.test(s.split('{')[0])) return s; return s.replace(/^(async\s+)?([\w$]+)\s*\(/, (m, a) => (a || '') + 'function ('); };
const cap = fs.readFileSync(path.join(__dirname, '..', 'cap.js'), 'utf8');
const INIT = eval('(() => {' + 'const FPS = 60;' + cap.match(/const INIT = `[\s\S]*?`;/)[0] + ' return INIT; })()');
const HELPER = eval('(() => {' + 'const FPS = 60;' + cap.match(/const HELPER = `[\s\S]*?\n\}\)\(\);`;/)[0] + ' return HELPER; })()');
const EXTRA = `(() => { const T = window.__T; const g = T.G(), r = g.r;
  const sl = r.setLens.bind(r); r.setLens = (L) => { if (L) T.L0 = L; if (T.lens) { const q = T.lens(T, T.t || 0); if (q) { r.persp.near = q.near || 0.12; if (q.ex !== undefined) { if (T.ex0 === undefined) T.ex0 = r.post.exposure; r.post.exposure = T.ex0 * q.ex; } if (q.bloom !== undefined) r.post.bloom = q.bloom; } return sl(q || L); } return sl(L); };
  const rr = r.render.bind(r); r.render = (...a) => { if (T.skip) return; return rr(...a); };
  // the film look (shots with a lens only): no '!' marks, a boss's white flash kept to a blink, less red veil
  T.film = (on = true) => { if (!on) return; const F = g.fx; F._marks = () => {}; const VU = g.view.update.bind(g.view); g.view.update = (w, dt) => { for (const e of (w.ents || [])) { if (!e.boss && !(e.flash > 0)) continue; if (e.flash > 0) { e._fl = (e._fl || 0) + 1; if (e._fl > 2) e.flash = 0; } else e._fl = 0; } const q = VU(w, dt); for (const e of (w.ents || [])) { const v = g.view.get(e); if (v && v.flash && e.boss) v.flash(e.flash > 0 ? 0.12 : 0); if (v && v.tint && e.team === 'foe' && !T.keepTint) v.tint(null, 0); } return q; }; };
  // take solid things out of a wedge between the lens and the warden: hides level meshes whose box holds the lens
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)); T.cl = cl; T.soft = (k) => { k = cl(k); return k * k * (3 - 2 * k); }; T.out = (k) => 1 - Math.pow(1 - cl(k), 3); T.into = (k) => Math.pow(cl(k), 2.6); T.mix = (a, b, k) => a + (b - a) * k; T.mixA = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  // smoothed followers: T.sm('key', value, rate) eases a number or an array toward its target frame by frame
  T.S = {}; T.sm = (key, v, rate = 6) => { const s = T.S[key]; const k = 1 - Math.exp(-rate / 60); if (s === undefined) return (T.S[key] = Array.isArray(v) ? v.slice() : v); if (Array.isArray(v)) { for (let i = 0; i < v.length; i++) s[i] += (v[i] - s[i]) * k; return s; } return (T.S[key] = s + (v - s) * k); };
  T.boss = () => g.boss || g.world.ents.find((e) => e.boss); T.hero = () => g.world.hero;
  // behind the warden, over a shoulder, with the enemy filling the frame beyond
  T.shoulder = (t, o = {}) => { const h = T.hero(), b = o.b || T.boss() || h; let a = Math.atan2(b.x - h.x, b.z - h.z); const pa = T.S.a0; if (pa !== undefined) { while (a - pa > Math.PI) a -= Math.PI * 2; while (a - pa < -Math.PI) a += Math.PI * 2; } a = T.sm('a0', a, o.turn ?? 2.2); const A = a + (o.yaw || 0); const s = Math.sin(A), c = Math.cos(A), d = o.d ?? 4.2, sd = o.side ?? 1.1;
    const p = T.sm('p0', [h.x, h.z], o.rate ?? 7); const lx = T.sm('l0', [T.mix(h.x, b.x, o.aim ?? 0.6), T.mix(h.z, b.z, o.aim ?? 0.6)], o.rate ?? 7);
    return { pos: [p[0] - s * d + c * sd, o.y ?? 1.0, p[1] - c * d - s * sd], look: [lx[0], o.ly ?? 1.8, lx[1]], fov: o.fov ?? 55, roll: o.roll || 0, fog: o.fog || [8, 60], sky: o.sky, near: o.near ?? d * 0.55, ex: o.ex, bloom: o.bloom }; };
  // a circle round a point (or an entity)
  T.orbit = (c, o) => { const x = c.x, z = c.z; const p = o.fix ? [x, z] : T.sm('oc', [x, z], o.rate ?? 6); return { pos: [p[0] + Math.sin(o.a) * o.d, o.y ?? 1.2, p[1] + Math.cos(o.a) * o.d], look: [p[0], o.ly ?? 1.4, p[1]], fov: o.fov ?? 45, roll: o.roll || 0, fog: o.fog || [8, 60], sky: o.sky, near: o.near ?? o.d * 0.5, ex: o.ex, bloom: o.bloom }; };
})();`;
(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }); const errs = [];
  p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(INIT); await p.addInitScript(`(() => { /* mulberry32: the same take every time */ let a = ${shot.rs || 12345}; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; Date.now = () => 1700000000000; })();`); await p.goto(base + 'index.html?' + (shot.query || ''), { waitUntil: 'load' });
  for (let i = 0; i < 4000; i++) { const st = await p.evaluate(() => { if (window.__vt) window.__vt.advance(1000 / 60); return window.BM && window.BM.ready ? window.BM.game.state : null; }); if (st && st !== 'loading' && st !== 'boot') break; await p.waitForTimeout(5); }
  await p.evaluate(HELPER); await p.evaluate(EXTRA);
  await p.evaluate(async ({ src, hud, lens, detail }) => { const T = window.__T, g = T.G(); g.card = null; g.autoFilm = true; if (!hud) g.drawUI = () => {}; if (detail) { const m = await import('./js/engine/renderer.js'); if (m.setDetail) { m.setDetail(detail); g.r.resize(); } } if (lens) { T.lens = eval('(' + lens + ')'); T.film(!window.__nofilm); } if (src) await eval('(' + src + ')')(T); }, { src: src(shot.setup), hud: !!shot.hud, lens: src(shot.lens), detail: shot.detail || 0 });
  await p.evaluate(() => { const T = window.__T, g = T.G(); T.events = []; const he = g.handleEvents.bind(g); g.handleEvents = (evs) => { if (T.rec) for (const e of evs) if (!/^(step|hazardGo|tele)$/.test(e.type)) T.events.push([+T.t.toFixed(3), e.type, e.e && e.e.type || e.dst && e.dst.type || '']); return he(evs); }; });
  await p.evaluate(({ pre, post }) => { const T = window.__T; T.pre = pre ? eval('(' + pre + ')') : null; T.post = post ? eval('(' + post + ')') : null; }, { pre: src(shot.pre), post: src(shot.post) });
  const WARM = Math.round((shot.warm ?? 0.5) * FPS), K0 = Math.round(FROM * FPS), K1 = Math.round(TO * FPS);
  for (let i = -WARM; i < K0; i++) await p.evaluate(({ i, last }) => { const T = window.__T; T.skip = !last; T.t = i / 60; T.k = i; if (T.pre) T.pre(T, T.t, i); T.step(); T.t = (i + 1) / 60; }, { i, last: i > K0 - 3 });
  await p.evaluate(({ dur, music }) => { const T = window.__T; window.__audio.t0 = window.__vt.now(); window.__audio.len = dur + 2; const s = T.G().sound; s.unlock(); s.setMusicVol(music ? 0.55 : 0); T.rec = true; }, { dur: TO - FROM, music: shot.music });
  const t0 = Date.now(); let n = 0;
  for (let k = K0; k < K1; k++) {
    const keep = (k - K0) % EVERY === 0;
    const data = await p.evaluate(({ k, keep }) => { const T = window.__T; T.skip = !keep; T.t = k / 60; T.k = k; if (T.pre) T.pre(T, T.t, k); T.step(); if (T.post) T.post(T, T.t, k); return keep ? T.grab() : null; }, { k, keep });
    if (data) fs.writeFileSync(path.join(outDir, String(EVERY > 1 ? k : k - K0).padStart(5, '0') + '.jpg'), Buffer.from(data.split(',')[1], 'base64')), n++;
  }
  fs.writeFileSync(path.join(outDir, 'events.json'), JSON.stringify(await p.evaluate(() => window.__T.events)));
  if (EVERY === 1) { const wav = await p.evaluate(() => window.__T.wav()); if (wav) fs.writeFileSync(path.join(outDir, 'audio.wav'), Buffer.from(wav, 'base64')); }
  console.log(`${name}: ${n} frames, ${((Date.now() - t0) / Math.max(1, n)).toFixed(0)} ms each; errors: ${errs.length ? [...new Set(errs)].slice(0, 3).join(' | ') : 'none'}`); await b.close();
})();
