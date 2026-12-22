// The new game played by touch alone at phone size: pick a hero, SET OUT, skip the film, set out from the
// map, BEGIN, then the thumb commands in a fight.   NODE_PATH=$(npm root -g) node test/phone-check.js OUTDIR
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-phone', dir = path.join(__dirname, '..'); fs.mkdirSync(out, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split(/[?#]/)[0]); fs.readFile(path.join(dir, u === '/' ? 'index.html' : u), (e, d) => { r.writeHead(e ? 404 : 200, { 'Content-Type': types[path.extname(u)] || (u === '/' ? 'text/html' : 'application/octet-stream') }); r.end(d || ''); }); }).listen(0);
let fails = 0; const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) fails++; };
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }), errors = [];
  p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text()));
  const until = (f, ms) => p.waitForFunction(f, null, { timeout: ms || 8000 }), get = f => p.evaluate(f), shot = n => p.screenshot({ path: `${out}/${n}.png` });
  const tap = async f => { const q = await p.evaluate(`(() => { const p = (${f})(), r = E.cv.getBoundingClientRect(); return { x: r.left + (p.x + E.OX) / E.VW * r.width, y: r.top + p.y / E.H * r.height }; })()`); await p.touchscreen.tap(q.x, q.y); await p.waitForTimeout(250); };
  await p.goto(`http://localhost:${srv.address().port}/`); await until(() => window.G && G.screen === 'title' && HUD.show.menu > 0.9, 30000);
  await get(() => { localStorage.clear(); G.settings.tutorial = false; Journey.open(G, 'starter'); }); await p.waitForTimeout(400);
  await tap('() => ({ x: E.W / 2, y: 450 })'); check(await get(() => HUD.menu.items[HUD.menu.sel].starter) === 'lys', 'a tap picks the hero in the middle');
  await tap('() => ({ x: E.W + E.OX - 200, y: E.H - 70 })'); check(await get(() => G.screen) === 'film' && await get(() => G.save.prog.starter) === 'lys', 'SET OUT starts the journey');
  await tap('() => ({ x: 800, y: 400 })'); await tap('() => ({ x: 800, y: 400 })'); await until(() => G.screen === 'journey' && Journey.view === 'map'); check(true, 'two taps skip the film');
  await p.waitForTimeout(400); await tap('() => { const q = Journey.mapLayout().setout; return { x: q.x + q.w / 2, y: q.y + q.h / 2 }; }'); check(await get(() => Journey.view) === 'team', 'SET OUT on the map opens the team');
  await tap('() => ({ x: E.W + E.OX - 200, y: E.H - 70 })'); await until(() => G.screen === 'battle' || G.cine, 15000); check(true, 'BEGIN starts the mission');
  for (let i = 0; i < 20 && !(await get(() => G.screen === 'battle' && !G.cine && HUD.ringOn() && HUD.show.menu > 0.95)); i++) { await p.touchscreen.tap(500, 120); await p.waitForTimeout(600); }
  await p.waitForTimeout(400); await shot('fight');
  const apart = await get(() => { const L = HUD.ringLayoutForTest(), c = L.btns; let ok = true; c.forEach((a, i) => { if (a.x + a.r > E.W + E.OX || a.y + a.r > E.H) ok = false; c.slice(i + 1).forEach(d => { if (Math.hypot(a.x - d.x, a.y - d.y) < a.r + d.r) ok = false; }); }); return ok; });
  check(apart, 'the five commands are on screen and do not overlap');
  await tap('() => HUD.ringLayoutForTest().btns[3]'); if (await get(() => HUD.ring.mode) === 'root') await tap('() => HUD.ringLayoutForTest().btns[3]');
  await p.waitForTimeout(400); check(await get(() => HUD.ring.mode) === 'items', 'Items opens'); await shot('items');
  await tap('() => HUD.ringLayoutForTest().btns[3]'); check(await get(() => HUD.ring.mode) === 'root', 'a second tap closes it');
  await tap('() => { const id = G.st.enemies.find(i => !G.st.actors[i].ko), c = Scene.actors[id].center(); return Scene.toScreen(c.x, c.y); }'); await p.waitForTimeout(500); check(await get(() => !HUD.ringOn() || HUD.show.menu < 0.9), 'a tap on the enemy attacks');
  check(!errors.length, 'no errors ' + errors.join(' | ')); await b.close(); srv.close(); process.exit(fails ? 1 : 0);
})().catch(e => { console.log('FAIL', e.message.split('\n')[0]); process.exit(1); });
