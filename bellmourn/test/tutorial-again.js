// A save from before the Crow-Masked Warden: his tutorial plays once on the next run, not on the one after, and
// SETTINGS > TUTORIAL asks for it again. NODE_PATH=$(npm root -g) node bellmourn/test/tutorial-again.js [shot.png]
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await (await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true })).newPage(); let bad = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++; };
  p.on('pageerror', (e) => ok(false, e.message)); p.on('console', (m) => m.type() === 'error' && ok(false, m.text().slice(0, 200)));
  await p.goto(`http://127.0.0.1:${process.env.PORT || 8790}/bellmourn/index.html`); await p.waitForFunction(() => window.BM && BM.ready && BM.game.state === 'title', null, { timeout: 60000 });
  const run = () => p.evaluate(() => { BM.game.beginRun('warden'); });
  await p.evaluate(() => { const g = BM.game, s = g.meta.story.seen; s.tutorial = s.opening = s['prologue.meet'] = true; g.meta.runs = 3; });
  await run(); await p.waitForFunction(() => BM.game.tutorial && BM.game.state === 'play', null, { timeout: 60000 }); ok(true, 'an old save plays the new tutorial, without the opening');
  await p.evaluate(() => BM.game.tutorial.skip()); await p.waitForFunction(() => BM.game.screenName === 'MapScreen', null, { timeout: 60000 }); ok(true, 'and goes on to the map');
  await run(); await p.waitForFunction(() => BM.game.state === 'cutscene' || BM.game.tutorial, null, { timeout: 60000 }); ok(await p.evaluate(() => !BM.game.tutorial), 'the next run takes the short road');
  await p.evaluate(() => { const g = BM.game; g.cutscene && g.cutscene.skip && g.cutscene.skip(); }); await p.waitForFunction(() => BM.game.screenName === 'MapScreen', null, { timeout: 60000 });
  await p.evaluate(() => { const g = BM.game; g.closeScreen(); g.back = 'title'; g.sel = 0; g.go('settings'); }); await p.waitForTimeout(600); if (process.argv[2]) await p.screenshot({ path: process.argv[2] });
  const tap = async () => { const r = await p.evaluate(() => { const g = BM.game, i = g.setItems.findIndex((x) => x.id === 'teach'); const q = (g.menuRects || []).find((x) => x.i === i); return q && { x: (q.x + q.w * 0.6) * innerWidth / g.ui.w, y: (q.y + q.h / 2) * innerHeight / g.ui.h, v: g.setItems[i].value }; }); await p.touchscreen.tap(r.x, r.y); await p.waitForTimeout(400); return p.evaluate(() => BM.game.setItems.find((x) => x.id === 'teach').value); };
  const v1 = await tap(); ok(v1 === 'NEXT RUN', 'settings: the tutorial is asked for again (' + v1 + ')'); 
  await run(); await p.waitForFunction(() => BM.game.tutorial && BM.game.state === 'play', null, { timeout: 60000 }); ok(true, 'and it plays');
  await b.close(); console.log(bad ? bad + ' failed' : 'all checks pass'); process.exit(bad ? 1 : 0);
})();
