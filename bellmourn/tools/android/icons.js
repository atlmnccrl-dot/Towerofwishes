// Renders the Android launcher icons and the 512 px Play Store icon from the game's own pixel bell (js/ui/icons.js).
// NODE_PATH=$(npm root -g) node tools/android/icons.js <outdir>   (with the game served on :8790); copy the mipmap-*
// folders into android/app/src/main/res and store/play-icon-512.png into the store listing.
// renders the launcher icons from the game's own pixel bell (js/ui/icons.js 'bell'), in its palette: the adaptive
// foreground and monochrome layers, the legacy square icons and the 512 px store icon.
const { chromium } = require('playwright'); const fs = require('fs');
const out = process.argv[2];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('http://127.0.0.1:8790/bellmourn/index.html?level=gate'); await p.waitForFunction(() => window.BM && BM.ready, null, { timeout: 120000 });
  const files = await p.evaluate(async () => {
    const { ICONS } = await import('./js/ui/icons.js').then((m) => ({ ICONS: m })); // bitmaps are private: read them by drawing
    const draw = (size, kind) => {
      const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
      const ui = { g }; const mk = (col, sc) => { const t = document.createElement('canvas'); t.width = t.height = 64; const tg = t.getContext('2d'); ICONS.icon({ g: tg }, 'bell', 32, 32, col, { center: true, scale: sc, outline: false }); return t; };
      // the bell's own pixels at scale 1, found by bounds
      const one = mk('#ffffff', 1); const d = one.getContext('2d').getImageData(0, 0, 64, 64).data; let x0 = 64, y0 = 64, x1 = 0, y1 = 0;
      for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) if (d[(y * 64 + x) * 4 + 3] > 0) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
      const bw = x1 - x0 + 1, bh = y1 - y0 + 1;
      const safe = kind === 'legacy' || kind === 'store' ? 0.62 : 0.46; // adaptive icons keep to the middle 66 of 108 dp
      const px = Math.floor(size * safe / Math.max(bw, bh));
      const ox = Math.round((size - bw * px) / 2), oy = Math.round((size - bh * px) / 2);
      if (kind === 'legacy' || kind === 'store') {
        // dark iron square, a crimson glow behind the bell, a gold rim
        const r = kind === 'store' ? 0 : Math.round(size * 0.18); g.fillStyle = '#120a0c'; g.beginPath(); g.roundRect ? g.roundRect(0, 0, size, size, r) : g.rect(0, 0, size, size); g.fill();
      }
      if (kind !== 'mono') { const grd = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size * 0.42); grd.addColorStop(0, 'rgba(200,36,42,0.55)'); grd.addColorStop(1, 'rgba(200,36,42,0)'); g.fillStyle = grd; g.fillRect(0, 0, size, size); }
      // the game's bell (icons.js 'bell'): '#' its iron-gold rim, '+' its gold body with a pale highlight down the left
      const B = ['...#...', '..###..', '.#+++#.', '.#+++#.', '#+++++#', '#######', '...#...'];
      const n = 7, q = Math.floor(size * safe / n), qx = Math.round((size - n * q) / 2), qy = Math.round((size - n * q) / 2);
      const cell = (x, y, col) => { g.fillStyle = col; g.fillRect(qx + x * q, qy + y * q, q, q); };
      B.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === '.') return;
        if (kind === 'mono') { cell(x, y, '#ffffff'); return; }
        g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(qx + x * q + Math.round(q * 0.35), qy + y * q + Math.round(q * 0.35), q, q); }));
      if (kind !== 'mono') B.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === '.') return;
        const firstPlus = ch === '+' && row[x - 1] === '#'; cell(x, y, ch === '#' ? (y === 5 ? '#c8902e' : '#b07a2a') : (firstPlus ? '#ffe4a0' : '#e8b860')); }));
      return c.toDataURL('image/png');
    };
    const out = {}; const dens = { mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4 };
    for (const [k, m] of Object.entries(dens)) { out['mipmap-' + k + '/ic_launcher_foreground.png'] = draw(108 * m, 'fg'); out['mipmap-' + k + '/ic_launcher_monochrome.png'] = draw(108 * m, 'mono'); out['mipmap-' + k + '/ic_launcher.png'] = draw(48 * m, 'legacy'); }
    out['store/play-icon-512.png'] = draw(512, 'store');
    return out;
  });
  for (const [f, url] of Object.entries(files)) { const full = out + '/' + f; fs.mkdirSync(require('path').dirname(full), { recursive: true }); fs.writeFileSync(full, Buffer.from(url.split(',')[1], 'base64')); }
  console.log(Object.keys(files).length + ' icons'); await b.close();
})();
