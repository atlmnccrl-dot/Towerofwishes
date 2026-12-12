// Act IV in the browser: the Moon-Throne fights from the journey (Varric as a guest), the intro,
// then the fight on full auto with automatic defence; screenshots of each move, the phase-two
// cutscene (the throne, Varric's Last Return) and the end.
//   NODE_PATH=$(npm root -g) node test/act4-check.js OUTDIR [WIDTHxHEIGHT] [throne_1|throne_2|collector]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-act4';
const [vw, vh] = (process.argv[3] || '1280x720').split('x').map(Number);
const fight = process.argv[4] || 'collector';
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
const ROAD = ['guardian', 'archive_1', 'archive_2', 'archivist', 'throne_1', 'throne_2', 'collector'];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message + ' ' + (e.stack || '').split('\n')[1]));
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('missing asset') || m.text().startsWith('fx?')) errors.push(m.text()); });
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  // a save that has won every fight before this one
  await page.evaluate(([f, road]) => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    const p = G.save.prog = Prog.fresh(); Prog.grant(p, 'varric', []); Prog.join(p, 'selene');
    for (const k of road.slice(0, road.indexOf(f))) Prog.grant(p, k, [], Prog.members(p));
    G.settings.skipIntro = false;
    Journey.open(G, 'map');
  }, [fight, ROAD]);
  await page.waitForTimeout(500);
  await page.screenshot({ path: out + '/00-journey.png' });
  const label = await page.evaluate(() => { const i = HUD.menu.items.findIndex(it => it.act === 'collector'); HUD.menu.sel = i; return HUD.menu.items[i].cost; });
  check(label === { throne_1: 'Fight 1/3', throne_2: 'Fight 2/3', collector: 'Fight 3/3' }[fight], 'Act IV shows ' + label);
  await page.keyboard.press('Enter');
  for (let i = 1; i <= 24; i++) {
    await page.waitForTimeout(800);
    await page.screenshot({ path: out + '/intro-' + String(i).padStart(2, '0') + '.png' });
    if (await page.evaluate(() => G.screen === 'battle' && !G.cine)) break;
  }
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine, null, { timeout: 60000 });
  const info = await page.evaluate(() => ({ id: G.fightId, act: G.st.act, party: G.st.party.join(','), foes: G.st.enemies.join(',') }));
  check(info.id === fight && info.act === 4 && /varric/.test(info.party), fight + ': act ' + info.act + ', party ' + info.party + ', foes ' + info.foes);
  await page.waitForTimeout(600);
  await page.screenshot({ path: out + '/10-battle.png' });
  await page.evaluate(() => { G.settings.auto = true; G.settings.assist = 'auto'; G.settings.anim = 2; });
  await page.waitForFunction(() => G.st.over || (HUD.show.menu > 0.9), null, { timeout: 60000 });
  await page.keyboard.press('Enter'); await page.waitForTimeout(300); await page.keyboard.press('Enter');
  const seen = new Set(), t0 = Date.now();
  let cineN = 0, fell = 0;
  while (Date.now() - t0 < 480000) {
    const s = await page.evaluate(() => ({ over: G.st.over, ctx: (G.curKey && 'P ' + G.curKey) || (HUD.context && HUD.context.title), phase: G.st.phase, cine: G.cine,
      ko: G.st.enemies.filter(id => G.st.actors[id].ko).length }));
    if (s.over) break;
    if (s.cine && cineN < 30) { cineN++; await page.screenshot({ path: out + '/p2-' + String(cineN).padStart(2, '0') + '.png' }); await page.waitForTimeout(500); continue; }
    if (s.ko > fell) { fell = s.ko; await page.waitForTimeout(500); await page.screenshot({ path: out + '/fell-' + fell + '.png' }); }
    const key = (s.ctx || '') + '|' + s.phase;
    if (s.ctx && !seen.has(key)) {
      seen.add(key);
      await page.waitForTimeout(s.ctx.startsWith('P ') ? 900 : 450);
      await page.screenshot({ path: out + '/move-' + String(seen.size).padStart(2, '0') + '-' + s.ctx.replace(/[^A-Za-z]+/g, '_') + '.png' });
    }
    await page.waitForTimeout(200);
  }
  const res = await page.evaluate(() => ({ over: G.st.over, turn: G.st.turn, phase: G.st.phase, sac: !!G.st.flags.sacrifice, party: G.st.party.join(',') }));
  check(!!res.over, 'fight finished (' + res.over + ', turn ' + res.turn + ', phase ' + res.phase + (res.sac ? ', Varric gave his life' : '') + ', party ' + res.party + ')');
  if (fight === 'collector' && res.phase === 2) check(res.sac && !/varric/.test(res.party), 'Varric is gone after phase two');
  await page.waitForTimeout(8000);
  await page.screenshot({ path: out + '/20-end.png' });
  console.log('moves seen: ' + [...seen].join(', '));
  check(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors.slice(0, 5).join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
