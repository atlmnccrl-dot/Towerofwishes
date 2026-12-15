// Phone check: iPhone-sized landscape view with touch. Taps the large menu (the real hit areas),
// opens a submenu, picks Lunge, waits for Varric's turn and screenshots the PARRY / DODGE buttons.
//   NODE_PATH=$(npm root -g) node test/touch-check.js OUTDIR [WIDTHxHEIGHT]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-touch';
const [vw, vh] = (process.argv[3] || '844x390').split('x').map(Number);
fs.mkdirSync(out, { recursive: true });
const rootDir = path.join(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json', '.ttf': 'font/ttf', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split(/[?#]/)[0]);
  const f = path.join(rootDir, u === '/' ? 'index.html' : u);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
}).listen(0);

let fails = 0;
const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) fails++; };

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  await page.evaluate(() => { localStorage.clear(); G.settings.skipIntro = false; });
  check(await page.evaluate(() => E.large), 'large interface is on at ' + vw + 'x' + vh);

  // game point -> page point
  const toPage = (gx, gy) => page.evaluate(([gx, gy]) => {
    const r = E.cv.getBoundingClientRect();
    return { x: r.left + (gx + E.OX) / E.VW * r.width, y: r.top + gy / E.H * r.height };
  }, [gx, gy]);
  const rowCentre = (i) => page.evaluate((i) => {
    // in a fight the commands are the action ring: its buttons at the root, its cards in a category
    if (HUD.ringOn && HUD.ringOn()) { const q = HUD.ring.mode === 'root' ? HUD.ringLayoutForTest().btns[i] : HUD.cardPointForTest(i); return [q.x, q.y]; }
    const L = HUD.menuLayout(); return [L.x + L.w / 2, L.rows[i] + L.rh / 2]; }, i);
  // pick a row like a player: one tap if it is already highlighted, two otherwise
  const choose = async (i) => { if (await page.evaluate(() => HUD.menu.sel) !== i) await tapRow(i); await tapRow(i); };
  const tapRow = async (i) => { const [gx, gy] = await rowCentre(i); const p = await toPage(gx, gy); await page.touchscreen.tap(p.x, p.y); await page.waitForTimeout(250); };
  const rowCss = await page.evaluate(() => HUD.LG.rowH * E.viewScale);
  check(rowCss >= 30, 'menu rows are ' + rowCss.toFixed(1) + ' css px tall');

  await page.waitForFunction(() => HUD.show.menu > 0.9, null, { timeout: 5000 });   // the title's menu has slid in
  await choose(0);                                  // title: Begin
  await page.waitForFunction(() => G.screen === 'journey', null, { timeout: 5000 });
  await page.waitForTimeout(400);
  await page.screenshot({ path: out + '/00-journey.png' });
  await page.evaluate(() => { G.startBattle('varric'); });   // the old first fight, started directly
  await page.waitForFunction(() => G.screen === 'merchant', null, { timeout: 5000 });
  await page.waitForTimeout(500);
  await choose(0);                                  // merchant: Leave it
  await page.waitForFunction(() => G.screen !== 'merchant', null, { timeout: 8000 });
  check(true, 'merchant choice tapped');
  // tap through the intro
  for (let i = 0; i < 3; i++) { await page.waitForTimeout(700); await page.touchscreen.tap(vw / 2, vh / 2); }
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine && HUD.show.menu > 0.9, null, { timeout: 40000 });
  await page.waitForTimeout(400);
  // a new journey has not learned Skills yet: open them for this check of the touch menus
  await page.evaluate(() => { G.st.locked = {}; });
  await page.screenshot({ path: out + '/01-menu.png' });

  await tapRow(1);                                  // select Skills
  check(await page.evaluate(() => HUD.menu.sel === 1), 'tap selects Skills');
  await tapRow(1);                                  // open it
  check(await page.evaluate(() => HUD.menu.mode === 'skills'), 'second tap opens the Skills list');
  await page.screenshot({ path: out + '/02-skills.png' });
  const n = await page.evaluate(() => HUD.menu.items.length);
  await tapRow(n - 1); await tapRow(n - 1);         // Back
  check(await page.evaluate(() => HUD.menu.mode === 'root'), 'Back returns to the main menu');
  await tapRow(0); await tapRow(0);                 // Attack
  await page.waitForFunction(() => HUD.show.menu < 0.5, null, { timeout: 5000 });
  check(true, 'Attack confirmed by tap');

  // let the AI pick for the others (keyboard Enter for the hero already waiting), then wait for Varric's swing
  await page.evaluate(() => { G.settings.assist = 'ring'; G.settings.auto = true; });
  for (let i = 0; i < 4 && !(await page.evaluate(() => HUD.show.defense > 0.9)); i++) {
    if (await page.evaluate(() => HUD.show.menu > 0.9)) { await tapRow(0); await tapRow(0); }
    await page.waitForTimeout(1500);
  }
  const got2 = await page.waitForFunction(() => HUD.show.defense > 0.9, null, { timeout: 60000 }).then(() => true, () => false);
  check(got2, 'PARRY / DODGE buttons appeared');
  if (got2) {
    await page.screenshot({ path: out + '/03-defence.png' });
    const b = await page.evaluate(() => { const d = HUD.defBtns().parry; return { w: d.w * E.viewScale, h: d.h * E.viewScale }; });
    check(b.h >= 50, 'parry button is ' + b.w.toFixed(0) + 'x' + b.h.toFixed(0) + ' css px');
  }
  check(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors.join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
