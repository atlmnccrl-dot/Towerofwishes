// Act V in the browser: the Unreturned from the journey, the intro, the fight on full auto with
// automatic defence (its health cut to a quarter unless 'full', so the three phases come quickly),
// screenshots of each move and cutscene, the ending choice, the chosen ending and the end card.
//   NODE_PATH=$(npm root -g) node test/act5-check.js OUTDIR [WIDTHxHEIGHT] [ronan|selene] [full]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-act5';
const [vw, vh] = (process.argv[3] || '1280x720').split('x').map(Number);
const pick = process.argv[4] || 'ronan', full = process.argv[5] === 'full', fight = 'unreturned';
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
const ROAD = ['guardian', 'archive_1', 'archive_2', 'archivist', 'throne_1', 'throne_2', 'collector', 'unreturned'];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message + ' ' + (e.stack || '').split('\n')[1]));
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('missing asset') || m.text().startsWith('fx?')) errors.push(m.text()); });
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  await page.evaluate(([f, road]) => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    const p = G.save.prog = Prog.fresh(); Prog.grant(p, 'varric', []); Prog.join(p, 'selene');
    for (const k of road.slice(0, road.indexOf(f))) Prog.grant(p, k, [], Prog.members(p));
    G.settings.skipIntro = false;
    Journey.open(G, 'map');
  }, [fight, ROAD]);
  await page.waitForTimeout(500);
  const sel = await page.evaluate(() => { const i = HUD.menu.items.findIndex(it => it.act === 'unreturned'); HUD.menu.sel = i; return i >= 0 && HUD.menu.items[i].ok !== false; });
  check(sel, 'Act V is open on the journey');
  await page.screenshot({ path: out + '/00-journey.png' });
  await page.keyboard.press('Enter');
  for (let i = 1; i <= 24; i++) {
    await page.waitForTimeout(800);
    await page.screenshot({ path: out + '/intro-' + String(i).padStart(2, '0') + '.png' });
    if (await page.evaluate(() => G.screen === 'battle' && !G.cine)) break;
  }
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine, null, { timeout: 60000 });
  const info = await page.evaluate(() => ({ id: G.fightId, act: G.st.act, party: G.st.party.join(','), boss: G.st.boss }));
  check(info.id === fight && info.act === 5 && info.boss === 'unreturned' && !/varric/.test(info.party), fight + ': act ' + info.act + ', party ' + info.party);
  if (!full) await page.evaluate(() => { const u = G.st.actors.unreturned; u.maxHp = Math.round(u.maxHp / 4); u.hp = u.maxHp; });
  await page.waitForTimeout(600);
  await page.screenshot({ path: out + '/10-battle.png' });
  await page.evaluate(() => { G.settings.auto = true; G.settings.assist = 'auto'; G.settings.anim = 2; });
  await page.waitForFunction(() => G.st.over || (HUD.show.menu > 0.9), null, { timeout: 60000 });
  await page.keyboard.press('Enter'); await page.waitForTimeout(300); await page.keyboard.press('Enter');
  const seen = new Set(), t0 = Date.now();
  let cineN = 0, sky = false;
  while (Date.now() - t0 < 600000) {
    const s = await page.evaluate(() => ({ over: G.st.over, ctx: (G.curKey && 'P ' + G.curKey) || (HUD.context && HUD.context.title), phase: G.st.phase, cine: G.cine, scr: G.screen }));
    if (s.over || s.scr !== 'battle') break;
    if (s.cine && cineN < 40) { cineN++; await page.screenshot({ path: out + '/cine-' + String(cineN).padStart(2, '0') + '-p' + s.phase + '.png' }); await page.waitForTimeout(500); continue; }
    if (s.ctx === 'P skybreaker') sky = true;
    const key = (s.ctx || '') + '|' + s.phase;
    if (s.ctx && !seen.has(key)) {
      seen.add(key);
      await page.waitForTimeout(s.ctx.startsWith('P ') ? 900 : 450);
      await page.screenshot({ path: out + '/move-' + String(seen.size).padStart(2, '0') + '-p' + s.phase + '-' + s.ctx.replace(/[^A-Za-z]+/g, '_') + '.png' });
    }
    await page.waitForTimeout(200);
  }
  const res = await page.evaluate(() => ({ over: G.st.over, turn: G.st.turn, phase: G.st.phase, sky: G.st.skyform }));
  check(!!res.over, 'fight finished (' + res.over + ', turn ' + res.turn + ', phase ' + res.phase + ')');
  if (res.over === 'win') {
    check(res.phase === 3 && res.sky, 'won in phase three, in the Skybreaker form');
    check(sky, 'a hero used Skybreaker');
    await page.waitForFunction(() => G.screen === 'ending', null, { timeout: 60000 });
    await page.waitForTimeout(600);
    await page.screenshot({ path: out + '/30-choice.png' });
    await page.evaluate(p => { HUD.menu.sel = HUD.menu.items.findIndex(it => it.label.toLowerCase() === p); }, pick);
    await page.keyboard.press('Enter');
    for (let i = 1; i <= 40; i++) {
      await page.waitForTimeout(1000);
      await page.screenshot({ path: out + '/end-' + String(i).padStart(2, '0') + '.png' });
      if (await page.evaluate(() => G.screen === 'end')) break;
    }
    const e = await page.evaluate(() => ({ scr: G.screen, ending: G.save.ending, saved: JSON.parse(localStorage.getItem('returner.save.v1') || '{}').ending }));
    check(e.scr === 'end' && e.ending === (pick === 'selene' ? 'remembered' : 'unreturned'), 'ending: ' + e.ending + ' (screen ' + e.scr + ')');
    await page.waitForTimeout(1500);
    await page.screenshot({ path: out + '/40-the-end.png' });
    await page.evaluate(() => { HUD.menu.sel = HUD.menu.items.findIndex(it => it.label === 'Journey'); }); await page.keyboard.press('Enter');
    await page.waitForTimeout(800);
    await page.screenshot({ path: out + '/41-journey.png' });
  }
  console.log('moves seen: ' + [...seen].join(', '));
  check(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors.slice(0, 5).join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
