// Act III's group fights in the browser: the journey, the group intro, the target picker (keys and a tap),
// then the fight on full auto with automatic defence, screenshots of moves as they play, until it ends.
//   NODE_PATH=$(npm root -g) node test/group-check.js OUTDIR [WIDTHxHEIGHT] [archive_1|archive_2]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-group';
const [vw, vh] = (process.argv[3] || '1280x720').split('x').map(Number);
const fight = process.argv[4] || 'archive_1';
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
  page.on('pageerror', e => errors.push(e.message + ' ' + (e.stack || '').split('\n')[1]));
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('missing asset')) errors.push(m.text()); });
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  // a save that has beaten Varric and the Guardian (and the first Archive fight for archive_2)
  await page.evaluate(f => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    const p = G.save.prog = Prog.fresh(); Prog.grant(p, 'varric', []); Prog.join(p, 'selene'); Prog.grant(p, 'guardian', [], Prog.members(p));
    if (f === 'archive_2') Prog.grant(p, 'archive_1', [], Prog.members(p));
    Journey.open(G, 'map');
  }, fight);
  await page.waitForTimeout(500);
  await page.screenshot({ path: out + '/00-journey.png' });
  // the journey's Act III entry starts the next Archive fight
  const label = await page.evaluate(() => { const i = HUD.menu.items.findIndex(it => it.act === 'archivist'); HUD.menu.sel = i; return HUD.menu.items[i].cost; });
  check(label === (fight === 'archive_1' ? 'Fight 1/3' : 'Fight 2/3'), 'Act III shows ' + label);
  await page.keyboard.press('Enter');
  for (let i = 1; i <= 10; i++) {
    await page.waitForTimeout(700);
    await page.screenshot({ path: out + '/intro-' + String(i).padStart(2, '0') + '.png' });
    if (await page.evaluate(() => G.screen === 'battle' && !G.cine)) break;
  }
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine && HUD.menu && HUD.show.menu > 0.9, null, { timeout: 60000 });
  check(await page.evaluate(f => G.fightId === f && G.st.group && G.st.enemies.length === 3 && G.st.party.length === 4, fight), fight + ': three foes, four heroes');
  await page.screenshot({ path: out + '/10-battle.png' });
  // Attack opens the target picker on the enemies
  await page.evaluate(() => { HUD.menu.sel = HUD.menu.items.findIndex(it => it.cat === 'attack'); });
  await page.keyboard.press('Enter');
  await page.waitForTimeout(400);
  const tp = await page.evaluate(() => HUD.targetPick && { foes: HUD.targetPick.foes, ids: HUD.targetPick.ids, sel: HUD.targetPick.sel });
  check(tp && tp.foes && tp.ids.length === 3, 'target picker on the foes: ' + (tp && tp.ids.join(',')));
  await page.screenshot({ path: out + '/11-pick.png' });
  await page.keyboard.press('ArrowRight'); await page.waitForTimeout(250);
  await page.screenshot({ path: out + '/12-pick-right.png' });
  // a tap on the last foe picks it (hit test in game coordinates)
  const want = tp.ids[tp.ids.length - 1];
  const pt = await page.evaluate(id => {
    const a = Scene.actors[id], r = a.rig, top = Scene.toScreen(a.x, a.y - r.foot[1] * a.sc * 0.5);
    const c = E.canvas || document.querySelector('canvas'), b = c.getBoundingClientRect();
    return { x: b.left + (top.x + E.OX) / E.VW * b.width, y: b.top + top.y / E.H * b.height, hit: HUD.hitFoe(top) };
  }, want);
  check(pt.hit === want, 'hit test finds ' + want + ' (got ' + pt.hit + ')');
  await page.mouse.click(pt.x, pt.y); await page.waitForTimeout(150);
  await page.mouse.click(pt.x, pt.y);
  await page.waitForTimeout(1200);
  const tgt = await page.evaluate(() => G.tgt);
  check(tgt === want, 'the blow goes to the tapped foe (' + tgt + ')');
  await page.screenshot({ path: out + '/13-strike.png' });
  // full auto, automatic defence, double speed
  await page.evaluate(() => { G.settings.auto = true; G.settings.assist = 'auto'; G.settings.anim = 2; });
  // the hero already at the menu attacks; auto takes over from the next turn
  await page.waitForFunction(() => G.st.over || (HUD.show.menu > 0.9 && !HUD.targetPick), null, { timeout: 60000 });
  await page.keyboard.press('Enter'); await page.waitForTimeout(300); await page.keyboard.press('Enter');
  const seen = new Set(), t0 = Date.now();
  let inked = false, guarded = false, fell = 0;
  while (Date.now() - t0 < 300000) {
    const s = await page.evaluate(() => ({ over: G.st.over, ctx: HUD.context && HUD.context.title, inked: Object.values(G.st.actors).some(a => a.inked > 0),
      guarded: G.st.enemies.some(id => Battle.guarded(G.st, G.st.actors[id])), ko: G.st.enemies.filter(id => G.st.actors[id].ko).length }));
    if (s.over) break;
    if (s.inked && !inked) { inked = true; await page.screenshot({ path: out + '/inked.png' }); }
    if (s.guarded && !guarded) { guarded = true; await page.waitForTimeout(400); await page.screenshot({ path: out + '/guarded.png' }); }
    if (s.ko > fell) { fell = s.ko; await page.waitForTimeout(500); await page.screenshot({ path: out + '/fell-' + fell + '.png' }); }
    if (s.ctx && !seen.has(s.ctx)) {
      seen.add(s.ctx);
      await page.waitForTimeout(450);
      await page.screenshot({ path: out + '/move-' + String(seen.size).padStart(2, '0') + '-' + s.ctx.replace(/[^A-Za-z]+/g, '_') + '.png' });
    }
    await page.waitForTimeout(200);
  }
  const res = await page.evaluate(() => ({ over: G.st.over, turn: G.st.turn }));
  check(!!res.over, 'fight finished (' + res.over + ', turn ' + res.turn + ')');
  await page.waitForTimeout(3500);
  await page.screenshot({ path: out + '/20-end.png' });
  console.log('moves seen: ' + [...seen].join(', ') + (inked ? ' · inked' : '') + (guarded ? ' · guarded' : ''));
  check(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors.slice(0, 5).join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
