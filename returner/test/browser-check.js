// Headless check: loads the game, plays through the title, the merchant, the intro and a few turns,
// takes screenshots and reports console errors.  NODE_PATH=$(npm root -g) node test/browser-check.js OUTDIR [turns]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-shots', TURNS = +(process.argv[3] || 8), BUY = process.argv[4] === 'buy';
fs.mkdirSync(out, { recursive: true });
const rootDir = path.join(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json', '.ttf': 'font/ttf', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg' };
const srv = http.createServer((q, r) => {
  const f = path.join(rootDir, decodeURIComponent(q.url.split(/[?#]/)[0]) === '/' ? 'index.html' : decodeURIComponent(q.url.split(/[?#]/)[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
}).listen(0);
(async () => {
  const port = srv.address().port;
  const browser = await chromium.launch();
  const [vw, vh] = (process.env.VIEW || '1672x941').split('x').map(Number);   // e.g. VIEW=844x390 for an iPhone in landscape
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: vw < 1000 ? 2 : 1 });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', e => errors.push('pageerror: ' + e.message + '\n' + e.stack));
  await page.goto(`http://localhost:${port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  await page.evaluate(() => { localStorage.clear(); });
  await page.waitForTimeout(800);
  await page.screenshot({ path: out + '/01-title.png' });
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => G.screen === 'merchant', null, { timeout: 5000 });
  await page.waitForTimeout(400);
  await page.screenshot({ path: out + '/02-merchant.png' });
  if (BUY) await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter'); // 'Leave it' (Varric wields Skybreaker) or 'Buy it'
  // intro shots
  for (let i = 0; i < 6; i++) { await page.waitForTimeout(1300); await page.screenshot({ path: out + `/03-intro-${i}.png` }); }
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine && G.st && window.HUD.show.menu > 0.9, null, { timeout: 40000 });
  await page.waitForTimeout(400);
  await page.screenshot({ path: out + '/04-battle-menu.png' });
  // play: auto-choose, parry on cue
  await page.evaluate(() => { G.settings.auto = true; G.settings.assist = 'auto'; G.settings.anim = 2; });
  await page.keyboard.press('Enter');
  let shot = 0;
  const t0 = Date.now();
  while (Date.now() - t0 < TURNS * 4000) {
    await page.waitForTimeout(700);
    const st = await page.evaluate(() => ({ screen: G.screen, phase: G.st && G.st.phase, over: G.st && G.st.over, hp: G.st && G.st.actors.varric.hp, cine: G.cine }));
    if (shot < 80 && (st.cine || (Date.now() - t0) % 2100 < 700)) await page.screenshot({ path: out + `/05-play-${String(shot++).padStart(2, '0')}-p${st.phase}${st.cine ? 'c' : ''}.png` });
    if (st.screen === 'end') break;
  }
  const st = await page.evaluate(() => ({ screen: G.screen, phase: G.st && G.st.phase, over: G.st && G.st.over, hp: G.st && G.st.actors.varric.hp, turn: G.st && G.st.turn }));
  await page.screenshot({ path: out + '/06-last.png' });
  console.log('state', JSON.stringify(st));
  console.log(errors.length ? errors.slice(0, 20).join('\n') : 'no console errors');
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
