// The action ring in the browser: the buttons round the hero, the damage preview on the foe, a tap on a
// foe strikes it, a tap on Skills opens the skill cards, a tap on a card picks it.
//   NODE_PATH=$(npm root -g) node test/ring-check.js OUTDIR [WIDTHxHEIGHT] [fight]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-ring';
const [vw, vh] = (process.argv[3] || '1672x941').split('x').map(Number);
const fight = process.argv[4] || 'archive_3';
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
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: 1, hasTouch: vw < 1000 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message + ' ' + (e.stack || '').split('\n')[1]));
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('missing asset')) errors.push(m.text()); });
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  await page.evaluate(f => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    const p = G.save.prog = Prog.fresh(); Prog.grant(p, 'varric', []); Prog.join(p, 'selene'); Prog.grant(p, 'guardian', [], Prog.members(p));
    Prog.grant(p, 'archive_1', [], Prog.members(p));
    G.screen = 'battle-wait'; G.startBattle(f);
  }, fight);
  const ready = () => page.waitForFunction(() => G.st && (G.st.over || (G.screen === 'battle' && !G.cine && HUD.ring && HUD.show.menu > 0.95)), null, { timeout: 90000 });
  // canvas point -> page point
  const toPage = (p) => page.evaluate(p => { const c = E.canvas || document.querySelector('canvas'), b = c.getBoundingClientRect();
    return { x: b.left + (p.x + E.OX) / E.VW * b.width, y: b.top + p.y / E.H * b.height }; }, p);
  const tap = async (p) => { const q = await toPage(p); await page.mouse.click(q.x, q.y); };

  await ready();
  await page.waitForTimeout(300);
  const r0 = await page.evaluate(() => ({ id: HUD.ring.id, mode: HUD.ring.mode, aim: HUD.aim(G.st) }));
  check(r0.mode === 'root' && r0.aim && r0.aim.est.dmg > 0, 'ring open for ' + r0.id + ', preview ' + (r0.aim && r0.aim.est.dmg) + ' dmg +' + (r0.aim && r0.aim.est.brk) + ' break');
  await page.screenshot({ path: out + '/01-ring.png' });

  // a tap on a foe (the last one on screen) strikes it at once
  const want = await page.evaluate(() => G.st.enemies.filter(id => !G.st.actors[id].ko).slice(-1)[0]);
  const pt = await page.evaluate(id => { const a = Scene.actors[id], c = a.center(); return Scene.toScreen(c.x, c.y); }, want);
  check(await page.evaluate(p => HUD.foeAt(p), pt) === want, 'foeAt finds ' + want);
  await tap(pt);
  await page.waitForTimeout(1200);
  check(await page.evaluate(() => G.tgt) === want, 'the blow goes to the tapped foe');
  await page.screenshot({ path: out + '/02-strike.png' });

  // next hero: tap Skills, see the cards, tap the first usable card, then Back with Escape
  await ready();
  if (!(await page.evaluate(() => G.st.over))) {
    await page.waitForTimeout(300);
    const b = await page.evaluate(() => { const L = HUD.ringLayoutForTest(); return L.btns[1]; });
    await tap(b); await page.waitForTimeout(250);
    // with a mouse the pointer's hover already selects, so one click opens it; a touch needs two taps
    if (await page.evaluate(() => HUD.ring.mode === 'root')) { await tap(b); }
    await page.waitForTimeout(400);
    const r1 = await page.evaluate(() => ({ mode: HUD.ring.mode, n: HUD.menu.items.length }));
    check(r1.mode === 'skills' && r1.n > 1, 'Skills cards open (' + r1.n + ')');
    await page.screenshot({ path: out + '/03-skills.png' });
    const c1 = await page.evaluate(() => HUD.cardPointForTest(1));
    if (c1) { await tap(c1); await page.waitForTimeout(300); check(await page.evaluate(() => HUD.menu.sel) === 1, 'a tap on a card selects it'); await page.screenshot({ path: out + '/04-card.png' }); }
    // (with a mouse that click also chose it: the foe picker opens; Escape puts it away)
    if (await page.evaluate(() => !!HUD.targetPick)) { await page.screenshot({ path: out + '/05-pick.png' }); await page.keyboard.press('Escape'); await page.waitForTimeout(200); }
    // a tap on the lit Skills button goes back to the ring
    await tap(b); await page.waitForTimeout(300);
    check(await page.evaluate(() => HUD.ring.mode) === 'root', 'tap on the lit button goes back');
  }
  check(!errors.length, 'no console errors' + (errors.length ? ': ' + errors.slice(0, 4).join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
