// Raw footage of the real game, frame-exact: the page runs on a virtual clock, every recorded frame advances
// exactly 1/60 s whatever the machine's speed, and the game's own synthesised sound is rendered offline on the
// same clock. Frames are piped straight into ffmpeg (nothing but the MP4 is kept).
//   NODE_PATH=$(npm root -g) node rec.js <takes.js>#<name> <outdir> [base=http://127.0.0.1:8790/bellmourn/]
// A take: { w, h, query, max, warm?, hud?, music?, sfx?, tail?, setup(T)?, ready(T)?, pre(T, t, k)?, post(T, t, k)?, until(T, t)? }
//   max: the longest the take may run (s); until: return true when the take is over (then `tail` more seconds);
//   ready: after setup the clock is pumped, unrecorded, until this returns true (a level loading, a scene starting).
// SMALL=1 records at 384x216 (the game's own buffer): a fast dry run of a take's logic.
// setup/pre/post/until run in the page; T is the page helper (window.__T).
const fs = require('fs'); const path = require('path'); const { spawn, spawnSync } = require('child_process');
const { chromium } = require('playwright');
const [shotFile, outDir, base = process.env.BASE || 'http://127.0.0.1:8790/bellmourn/'] = process.argv.slice(2);
const [modPath, takeName] = shotFile.split('#'); const mod = require(path.resolve(modPath)); const shot = mod[takeName];
if (!shot) { console.error('no such take', shotFile); process.exit(1); }
const src = (f) => { if (!f) return null; const s = f.toString(); if (/^(async\s+)?function\b/.test(s) || /=>/.test(s.split('{')[0])) return s; return s.replace(/^(async\s+)?([\w$]+)\s*\(/, (m, a) => (a || '') + 'function ('); };
const FPS = 60, MAXN = Math.round(shot.max * FPS), WARM = Math.round((shot.warm ?? 1) * FPS), TAIL = Math.round((shot.tail ?? 0) * FPS);
const CRF = process.env.CRF || '20'; const SMALL = process.env.SMALL === '1'; if (SMALL) { shot.w = 384; shot.h = 216; } const EVERY = +(process.env.EVERY || 1); // EVERY=6: keep one frame in six (a quick look at a long take)

const INIT = `(() => {
  let now = 0; let q = [];
  window.__vt = { now: () => now, advance(ms) { now += ms; const cbs = q; q = []; for (const cb of cbs) { try { cb(now); } catch (e) { console.error(e); } } } };
  performance.now = () => now;
  window.requestAnimationFrame = (cb) => { q.push(cb); return q.length; };
  window.cancelAnimationFrame = () => {};
  window.__audio = { ctx: null, t0: 0, len: 10 };
  const Off = window.OfflineAudioContext;
  function AC() {
    const c = new Off(2, Math.ceil(48000 * window.__audio.len), 48000);
    Object.defineProperty(c, 'currentTime', { get: () => Math.max(0, (now - window.__audio.t0) / 1000) });
    Object.defineProperty(c, 'state', { get: () => 'running' });
    c.resume = () => Promise.resolve(); c.suspend = () => Promise.resolve();
    window.__audio.ctx = c; return c;
  }
  window.AudioContext = AC; window.webkitAudioContext = AC;
})();`;

const HELPER = `(() => {
  const G = () => window.BM.game;
  const T = window.__T = {
    G, k: 0, data: {},
    step(ms = 1000 / ${FPS}) { window.__vt.advance(ms); },
    cam(x, z, zoom) { const g = G(); g.debugCamHold = true; g.camFocus.set(x, 0, z); if (zoom) { g.debugZoom = zoom; g.zoom = zoom; } },
    follow(zoom) { const g = G(); g.debugCamHold = false; g.debugZoom = zoom || 0; },
    async mod(p) { return import(p); },
    hero() { return G().world.hero; },
    async bot(skill = 1, seed = 5) { const { makeBot } = await import('./js/game/bot.js'); const bot = makeBot(skill, seed); G().auto = (g, dt) => Object.assign(bot(g.world, dt), T.extra || {}); },
    async autoplay(seed = 3) { const { makeAutoplay } = await import('./js/game/autoplay.js'); const a = makeAutoplay(seed); G().auto = (g, dt) => Object.assign(a(g, dt), T.extra || {}); },
    idle() { G().auto = () => Object.assign({}, T.extra || {}); },
    place(x, z, face) { const g = G(), h = g.world.hero; h.x = x; h.z = z; h.vx = 0; h.vz = 0; if (face !== undefined) h.face = face; g.camFocus.set(x, 0, z); },
    noBoss() { G().bossState = 'done'; },
    clear() { const g = G(); for (const e of g.encs || []) e.state = 'done'; g.world.ents = g.world.ents.filter((e) => e.team !== 'foe'); g.world.hazards.length = 0; g.world.projs.length = 0; },
    pack(list, o = {}) { const w = G().world, h = w.hero; return list.map(([t, dx, dz, el]) => w.spawnFoe(t, h.x + dx, h.z + dz, { aggro: o.aggro !== false, rise: !!o.rise, tier: o.tier ?? 1, elite: el })); },
    grab() {
      const gc = document.getElementById('game'), uc = document.getElementById('ui');
      const out = T._c || (T._c = document.createElement('canvas')); if (out.width !== gc.width || out.height !== gc.height) { out.width = gc.width; out.height = gc.height; }
      const g = out.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(gc, 0, 0); g.drawImage(uc, 0, 0, out.width, out.height);
      return out.toDataURL('image/jpeg', 0.97);
    },
    async wav() {
      const c = window.__audio.ctx; if (!c) return null; const b = await c.startRendering();
      const n = b.length, L = b.getChannelData(0), R = b.numberOfChannels > 1 ? b.getChannelData(1) : L;
      const buf = new ArrayBuffer(44 + n * 4); const v = new DataView(buf); const w = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
      w(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); w(8, 'WAVE'); w(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true); v.setUint32(24, 48000, true); v.setUint32(28, 48000 * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 4, true);
      for (let i = 0; i < n; i++) { v.setInt16(44 + i * 4, Math.max(-1, Math.min(1, L[i] * 0.708)) * 32767, true); v.setInt16(46 + i * 4, Math.max(-1, Math.min(1, R[i] * 0.708)) * 32767, true); } // 3 dB of headroom: the loudest hits would clip
      T._wav = new Uint8Array(buf); return T._wav.length;
    },
    wavChunk(i, n) { const u8 = T._wav.subarray(i, i + n); let s = ''; for (let j = 0; j < u8.length; j += 32768) s += String.fromCharCode.apply(null, u8.subarray(j, j + 32768)); return btoa(s); },
  };
})();`;

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const name = takeName; const vid = path.join(outDir, name + '.video.mp4'), wavF = path.join(outDir, name + '.pcm'), fin = path.join(outDir, name + '.mp4');
  if (fs.existsSync(fin)) { console.log(name + ': already recorded'); return; }
  if (fs.existsSync(vid) && Date.now() - fs.statSync(vid).mtimeMs < 180000) { console.log(name + ': being recorded by another worker'); return; }
  // GPU=1: use the machine's graphics card (far faster; this cloud box has none, so the default is the software renderer)
  const b = await chromium.launch({ args: process.env.GPU === '1' ? ['--use-gl=angle', '--ignore-gpu-blocklist', '--enable-gpu', '--autoplay-policy=no-user-gesture-required'] : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: shot.w, height: shot.h }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(INIT);
  if (shot.meta) await p.addInitScript(([m]) => { try { if (!sessionStorage.getItem('bm.rec')) { localStorage.clear(); localStorage.setItem('bellmourn.meta.v3', JSON.stringify(m)); sessionStorage.setItem('bm.rec', '1'); } } catch (e) { /* */ } }, [shot.meta]);
  await p.goto(base + 'index.html?' + (shot.query || ''), { waitUntil: 'load' });
  for (let i = 0; i < 6000; i++) {
    const st = await p.evaluate(() => { if (window.__vt) window.__vt.advance(1000 / 60); return window.BM && window.BM.ready ? window.BM.game.state : null; });
    if (st && st !== 'loading' && st !== 'boot') break;
    await p.waitForTimeout(5);
  }
  await p.evaluate(HELPER);
  // sound runs from before the setup (a scene's first cue is kept); the recording's own sound starts at `off`
  const LEN = 30 + (shot.warm ?? 1) + shot.max + (shot.tail || 0) + 2;
  await p.evaluate(({ len, music, sfx }) => { const T = window.__T; window.__audio.t0 = window.__vt.now(); window.__audio.len = len; const s = T.G().sound; s.unlock(); if (music === false) s.setMusicVol(0); if (sfx !== undefined && s.sfx) s.sfx.gain.value = sfx; }, { len: LEN, music: shot.music, sfx: shot.sfx });
  await p.evaluate(({ s, hud }) => { const T = window.__T; if (!hud) T.G().drawUI = () => {}; if (s) { const f = eval('(' + s + ')'); T.setupP = Promise.resolve(f(T)).then(() => { T.setupOk = true; }, (e) => { console.error('setup: ' + e); T.setupOk = true; }); } else T.setupOk = true; }, { s: src(shot.setup), hud: shot.hud !== false });
  await p.evaluate(({ pre, post, until, ready }) => { const T = window.__T; const E = (s) => (s ? eval('(' + s + ')') : null); T.pre = E(pre); T.post = E(post); T.until = E(until); T.ready = E(ready); }, { pre: src(shot.pre), post: src(shot.post), until: src(shot.until), ready: src(shot.ready) });
  // the setup's own waits (imports, a level loading) and the take's `ready`: pump the clock, unrecorded
  for (let i = 0; i < 1500; i++) {
    const ok = await p.evaluate(() => { const T = window.__T; if (!T.setupOk || (T.ready && !T.ready(T))) { T.step(); return false; } return true; });
    if (ok) break; await p.waitForTimeout(4);
  }
  for (let i = 0; i < WARM; i++) await p.evaluate(({ i, WARM, FPS }) => { const T = window.__T; const t = (i - WARM) / FPS; if (T.pre) T.pre(T, t, i - WARM); T.step(); }, { i, WARM, FPS });
  const off = await p.evaluate(() => (window.__vt.now() - window.__audio.t0) / 1000);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS / EVERY), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', CRF, '-pix_fmt', 'yuv420p', '-r', String(FPS / EVERY), '-movflags', '+faststart', vid], { stdio: ['pipe', 'inherit', 'inherit'] });
  const ffDone = new Promise((res) => ff.on('close', res));
  const t0 = Date.now(); let n = 0, endAt = -1;
  for (let k = 0; k < MAXN + TAIL; k++) {
    const r = await p.evaluate(({ k, FPS, keep }) => { const T = window.__T; const t = k / FPS; T.k = k; const a = Date.now(); if (T.pre) T.pre(T, t, k); T.step(); if (T.post) T.post(T, t, k); const b = Date.now(); const img = keep ? T.grab() : null; T.ms = T.ms || [0, 0]; T.ms[0] += b - a; T.ms[1] += Date.now() - b; return { img, over: T.until ? !!T.until(T, t) : false, ms: T.ms }; }, { k, FPS, keep: k % EVERY === 0 });
    if (r.img) { const buf = Buffer.from(r.img.split(',')[1], 'base64'); if (!ff.stdin.write(buf)) await new Promise((res) => ff.stdin.once('drain', res)); }
    n++;
    if (endAt < 0 && (r.over || k >= MAXN - 1)) endAt = k + TAIL;
    if (endAt >= 0 && k >= endAt) break;
    if (k % 300 === 0) process.stdout.write(`${name} ${k}/${MAXN} ${((Date.now() - t0) / Math.max(1, k)).toFixed(0)}ms/f (step ${(r.ms[0] / (k + 1)).toFixed(0)}, grab ${(r.ms[1] / (k + 1)).toFixed(0)})\n`);
  }
  ff.stdin.end(); await ffDone;
  const len = await p.evaluate(() => window.__T.wav()); const dur = n / FPS;
  if (len) {
    const fd = fs.openSync(wavF, 'w'); const CH = 3 * 1024 * 1024; const from = 44 + Math.floor(off * 48000) * 4, to = Math.min(len, from + Math.ceil(dur * 48000) * 4);
    for (let i = from; i < to; i += CH) fs.writeSync(fd, Buffer.from(await p.evaluate(({ i, n }) => window.__T.wavChunk(i, n), { i, n: Math.min(CH, to - i) }), 'base64'));
    fs.closeSync(fd);
    const m = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', vid, '-f', 's16le', '-ar', '48000', '-ac', '2', '-i', wavF, '-t', dur.toFixed(3), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', fin + '.tmp.mp4'], { stdio: 'inherit' });
    if (m.status === 0) { fs.renameSync(fin + '.tmp.mp4', fin); fs.unlinkSync(vid); fs.unlinkSync(wavF); } else console.log(name + ': mux failed');
  } else fs.renameSync(vid, fin);
  console.log(`${name}: done ${n} frames (${dur.toFixed(1)} s) in ${((Date.now() - t0) / 1000).toFixed(0)} s, ${((Date.now() - t0) / n).toFixed(0)} ms/f; errors: ${errs.length ? errs.slice(0, 4).join(' | ') : 'none'}`);
  await b.close();
})();
