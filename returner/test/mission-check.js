// A mission in the browser: the world map, the region, the team, then every stage on full auto with
// automatic defence, screenshots as it plays, until the rewards.
//   NODE_PATH=$(npm root -g) node test/mission-check.js OUTDIR [mission id] [WIDTHxHEIGHT]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-mission';
const mission = process.argv[3] || 'courtyard_3';
const [vw, vh] = (process.argv[4] || '1280x720').split('x').map(Number);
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
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message + ' ' + (e.stack || '').split('\n').slice(1, 3).join(' | ')));
  page.on('console', m => { if (m.type() === 'error' || /^missing|^fx\?/.test(m.text())) errors.push(m.text()); });
  if (process.env.STARTER) await page.addInitScript(s => { window.__STARTER = s; }, process.env.STARTER);
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  // a save that has cleared every mission before this one
  await page.evaluate(id => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    const p = G.save.prog = Prog.fresh(window.__STARTER);
    for (const m of World.ORDER) { if (m === id) break; if (World.MISSIONS[m].region === World.MISSIONS[id].region || World.REGION[World.MISSIONS[id].region].needs.includes(World.MISSIONS[m].region) || World.regionOpen(p, World.MISSIONS[m].region)) Prog.grantMission(p, m, { ko: [], turns: 0, lastKo: [] }, Math.random); }
    G.settings.auto = true; G.settings.assist = 'auto'; G.settings.anim = 2; G.settings.music = 0; G.settings.sfx = 0; G.applySettings();
    Journey.open(G, 'map');
  }, mission);
  await page.waitForTimeout(500);
  await page.screenshot({ path: out + '/00-map.png' });
  const reg = mission.replace(/_\d$/, '');
  await page.evaluate(r => { HUD.menu.sel = HUD.menu.items.findIndex(it => it.region === r); }, reg);
  await page.waitForTimeout(200);
  await page.keyboard.press('Enter'); await page.waitForTimeout(300);
  await page.evaluate(m => { HUD.menu.sel = HUD.menu.items.findIndex(it => it.mission === m); }, mission);
  await page.waitForTimeout(300);
  await page.screenshot({ path: out + '/01-region.png' });
  check(await page.evaluate(m => World.missionOpen(G.save.prog, m), mission), mission + ' is open');
  await page.keyboard.press('Enter'); await page.waitForTimeout(400);
  if (await page.evaluate(() => Journey.view === 'team')) {
    await page.evaluate(() => { HUD.menu.sel = Math.min(HUD.menu.items.length - 2, 5); }); await page.waitForTimeout(300);
    await page.screenshot({ path: out + '/02-team.png' });
    await page.evaluate(() => { HUD.menu.sel = 0; }); await page.keyboard.press('Enter');
  }
  const info = await page.evaluate(m => ({ stages: World.MISSIONS[m].stages.length, gold: G.save.prog.gold }), mission);
  let n = 0, last = -1, shots = 0;
  const t0 = Date.now();
  while (Date.now() - t0 < 420000) {
    await page.waitForTimeout(900);
    const s = await page.evaluate(() => ({ screen: G.screen, cine: G.cine, i: G.mission ? G.mission.i : -1, over: G.st && G.st.over, turn: G.st ? G.st.turn : 0, key: G.curKey || (G.st && G.tgt) }));
    if (s.screen === 'merchant') { await page.keyboard.press('Enter'); continue; }
    if (s.screen === 'ending') { await page.keyboard.press('Enter'); continue; }
    if (s.cine) { if ((process.env.NOCLICK || n % 2 === 0) && shots < 60) await page.screenshot({ path: out + '/c' + String(shots++).padStart(2, '0') + '-cine.png' }); n++; if (!process.env.NOCLICK && n % 5 === 4) await page.mouse.click(vw / 2, vh / 2); continue; }
    if (s.i !== last && s.screen === 'battle') { last = s.i; await page.screenshot({ path: out + '/s' + s.i + '-start.png' }); }
    if (s.screen === 'battle' && n++ % 3 === 0 && shots < 60) await page.screenshot({ path: out + '/c' + String(shots++).padStart(2, '0') + '-s' + s.i + '-t' + s.turn + '.png' });
    if (s.screen === 'end') break;
  }
  await page.waitForTimeout(800);
  await page.screenshot({ path: out + '/99-end.png' });
  const end = await page.evaluate(m => ({ screen: G.screen, over: G.st && G.st.over, cleared: G.save.prog.cleared[m] || 0, gold: G.save.prog.gold, joined: G.save.prog.joined.length, ctx: HUD.context && [HUD.context.sub].concat(HUD.context.lines) }), mission);
  check(end.screen === 'end', 'the mission ended (' + end.over + ') after ' + Math.round((Date.now() - t0) / 1000) + ' s');
  if (end.over === 'win') { check(end.cleared === 1 && end.gold > info.gold, 'cleared and paid: ' + JSON.stringify(end.ctx)); }
  else console.log('     (lost: nothing is paid; ' + JSON.stringify(end) + ')');
  check(errors.length === 0, 'no errors' + (errors.length ? ': ' + [...new Set(errors)].slice(0, 6).join(' || ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
