// The game's own sound as files: every sound effect, every music mode and the ambience beds, rendered offline
// from the synthesiser in js/engine/audio.js (the game ships no audio files). 48 kHz 16-bit stereo WAV.
//   NODE_PATH=$(npm root -g) node audio.js <outdir> [base=http://127.0.0.1:8790/bellmourn/]
// Each file is peak-normalised to -3 dBFS (the game mixes them far apart); nothing else is changed.
const fs = require('fs'); const path = require('path'); const { chromium } = require('playwright');
const [outDir, base = process.env.BASE || 'http://127.0.0.1:8790/bellmourn/'] = process.argv.slice(2);
const SFX = ['swing', 'swingHeavy', 'slashA', 'hit', 'hitHeavy', 'kill', 'foeDie', 'block', 'parry', 'perfect', 'clang', 'dash', 'step', 'heroHurt', 'death', 'drink', 'heal',
  'special', 'bolt', 'orb', 'fire', 'boom', 'splash', 'vanish', 'rise', 'roar', 'tele', 'thunder', 'gate', 'lamp', 'ember', 'equip', 'upgrade', 'ui', 'uiOk', 'toll', 'bigBell'];
const MUSIC = ['title', 'explore', 'combat', 'boss', 'story', 'haven', 'dawn', 'song'];
(async () => {
  for (const d of ['sfx', 'music', 'ambience']) fs.mkdirSync(path.join(outDir, d), { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(base + 'index.html', { waitUntil: 'load' });
  await p.waitForFunction(() => window.BM && window.BM.game, null, { timeout: 120000 });
  await p.evaluate(() => {
    window.__render = async (kind, name, len) => {
      const { Sound } = await import('./js/engine/audio.js');
      const SR = 48000; const ctx = new OfflineAudioContext(2, Math.ceil(SR * len), SR); let now = 0;
      Object.defineProperty(ctx, 'currentTime', { get: () => now }); Object.defineProperty(ctx, 'state', { get: () => 'running' });
      const Real = window.AudioContext; window.AudioContext = function () { return ctx; }; const s = new Sound(); s.unlock(); window.AudioContext = Real;
      if (kind !== 'ambience') s.rainGain.gain.value = 0; // the rain is its own file
      if (kind === 'sfx') { now = 0.05; s.play(name); }
      if (kind === 'music') { s.amb.gain.value = 0; s.setMusic(name); for (let t = 0; t < len - 4; t += 0.1) { now = t; s.update(); } }
      if (kind === 'ambience' && name === 'haven-fire') { s.mus.gain.value = 0; s.setMusic('haven'); for (let t = 0; t < len; t += 0.1) { now = t; s.update(); } }
      const buf = await ctx.startRendering(); const L = buf.getChannelData(0), R = buf.getChannelData(1);
      // trim the silence after a one-shot, fade a bed's ends, normalise the peak to -3 dBFS
      let n = L.length, peak = 0; for (let i = 0; i < n; i++) { const a = Math.max(Math.abs(L[i]), Math.abs(R[i])); if (a > peak) peak = a; }
      if (kind === 'sfx') { const th = peak * 0.0015; let last = 0; for (let i = n - 1; i >= 0; i--) if (Math.abs(L[i]) > th || Math.abs(R[i]) > th) { last = i; break; } n = Math.min(n, last + Math.round(SR * 0.12)); }
      const k = peak > 0 ? 0.708 / peak : 1; const fade = kind === 'sfx' ? Math.round(SR * 0.02) : Math.round(SR * 0.5);
      const out = new ArrayBuffer(44 + n * 4); const v = new DataView(out); const w = (o, str) => { for (let i = 0; i < str.length; i++) v.setUint8(o + i, str.charCodeAt(i)); };
      w(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); w(8, 'WAVE'); w(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true); v.setUint32(24, SR, true); v.setUint32(28, SR * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 4, true);
      for (let i = 0; i < n; i++) { const f = Math.min(1, (n - i) / fade) * (kind === 'sfx' ? 1 : Math.min(1, i / (SR * 0.05))); v.setInt16(44 + i * 4, Math.max(-1, Math.min(1, L[i] * k * f)) * 32767, true); v.setInt16(46 + i * 4, Math.max(-1, Math.min(1, R[i] * k * f)) * 32767, true); }
      const u8 = new Uint8Array(out); let str = ''; for (let i = 0; i < u8.length; i += 32768) str += String.fromCharCode.apply(null, u8.subarray(i, i + 32768));
      return { b64: btoa(str), sec: n / SR, peak };
    };
  });
  const jobs = [...SFX.map((n) => ['sfx', n, 10]), ...MUSIC.map((n) => ['music', n, 68]), ['ambience', 'rain', 30], ['ambience', 'haven-fire', 30]];
  for (const [kind, name, len] of jobs) {
    const r = await p.evaluate(([k, n, l]) => window.__render(k, n, l), [kind, name, len]);
    fs.writeFileSync(path.join(outDir, kind, name + '.wav'), Buffer.from(r.b64, 'base64'));
    console.log(`${kind}/${name}.wav  ${r.sec.toFixed(2)} s  (peak in game ${(20 * Math.log10(r.peak || 1e-9)).toFixed(1)} dB)`);
  }
  console.log('errors: ' + (errs.length ? errs.slice(0, 4).join(' | ') : 'none'));
  await b.close();
})();
