// Act III in the browser: the Archivist's intro (screenshots along the way), then the fight on full
// auto with automatic defence, screenshots of moves as they play, until it ends.
//   NODE_PATH=$(npm root -g) node test/act3-check.js OUTDIR [WIDTHxHEIGHT]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-act3';
const assist = process.argv[4] || 'auto';   // 'off' lets hits land, to see Unwrite seal a hero
const [vw, vh] = (process.argv[3] || '1280x720').split('x').map(Number);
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
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('missing asset')) errors.push(m.text()); });
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  // a save that has beaten Varric and the Guardian
  await page.evaluate(() => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    G.save.prog = Prog.fresh(); Prog.grant(G.save.prog, 'varric', []); Prog.join(G.save.prog, 'selene'); Prog.grant(G.save.prog, 'guardian', [], Prog.members(G.save.prog));
    G.settings.skipIntro = false;
    Journey.open(G, "map");
  });
  await page.waitForTimeout(400);
  await page.screenshot({ path: out + '/00-journey.png' });
  await page.evaluate(() => { G.screen = 'battle-wait'; G.startBattle('archivist'); });
  // the intro, a frame every 0.9 s
  for (let i = 1; i <= 18; i++) {
    await page.waitForTimeout(900);
    await page.screenshot({ path: out + '/intro-' + String(i).padStart(2, '0') + '.png' });
    if (!(await page.evaluate(() => G.cine))) break;
  }
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine, null, { timeout: 60000 });
  check(await page.evaluate(() => G.st.boss === 'archivist' && G.st.party.length === 4), 'Archivist fight with four heroes');
    await page.waitForTimeout(600);
  await page.screenshot({ path: out + '/10-battle.png' });
  // full auto, automatic defence, double speed; screenshot each new move mid-play
  await page.evaluate(as => { G.settings.auto = true; G.settings.assist = as; G.settings.anim = 2; }, assist);
  await page.keyboard.press('Enter');   // the hero already waiting at the menu attacks; auto takes over after
  const seen = new Set();
  const t0 = Date.now();
  while (Date.now() - t0 < 420000) {
    const s = await page.evaluate(() => ({ sealed: G.st && Object.values(G.st.actors).some(a => a.sealed > 0), over: G.st && G.st.over, ctx: HUD.context && HUD.context.title, phase: G.st && G.st.phase, turn: G.st && G.st.turn }));
    if (s.over) break;
    if (s.sealed && !seen.has('sealed')) { seen.add('sealed'); await page.screenshot({ path: out + '/sealed.png' }); }
    const key = (s.ctx || '') + '|' + s.phase;
    if (s.ctx && !seen.has(key)) {
      seen.add(key);
      await page.waitForTimeout(500);
      await page.screenshot({ path: out + '/move-' + String(seen.size).padStart(2, '0') + '-' + s.ctx.replace(/[^A-Za-z]+/g, '_') + '.png' });
    }
    await page.waitForTimeout(250);
  }
  const res = await page.evaluate(() => ({ over: G.st.over, turn: G.st.turn, phase: G.st.phase }));
  check(!!res.over, 'fight finished (' + res.over + ', turn ' + res.turn + ', phase ' + res.phase + ')');
  await page.waitForTimeout(3500);
  await page.screenshot({ path: out + '/20-end.png' });
  console.log('moves seen: ' + [...seen].join(', '));
  check(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors.slice(0, 5).join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
