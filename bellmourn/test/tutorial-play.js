// The Old Road (the tutorial) played to its end by the bot, in fixed steps of game time: every beat must come, the
// mini boss must win, the run must go on to the map with one boon and a whole warden, and the page must stay clean.
// NODE_PATH=$(npm root -g) node bellmourn/test/tutorial-play.js [heroes=warden] [outdir: a frame every EVERY s]
//   SKILL=0 mashes, 1 reads the blows; IDLE=1 presses nothing in the mini boss fight; SKIP=1 leaves by the pause menu
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const heroes = (process.argv[2] || 'warden').split(','), out = process.argv[3], every = +(process.env.EVERY || 1), port = process.env.PORT || 8790, touch = process.env.TOUCH === '1';
  const from = process.env.FROM, only = process.env.BEATS ? process.env.BEATS.split(',') : null; if (out) fs.mkdirSync(out, { recursive: true }); let bad = 0;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  for (const id of heroes) {
    const cx = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: touch, deviceScaleFactor: +(process.env.DPR || 1) }); const p = await cx.newPage(); const errs = [];
    p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); }); p.on('pageerror', (e) => errs.push('PAGEERROR ' + e.message));
    await p.goto(`http://127.0.0.1:${port}/bellmourn/index.html?level=prologue&duel=1&hero=${id}`); await p.waitForFunction(() => window.BM && BM.ready && BM.game.tutorial && BM.game.state === 'play', null, { timeout: 90000 });
    await p.evaluate(async ([skill, idle, touch, all]) => {
      const m = await import('./js/game/autoplay.js'), B = await import('./js/game/bot.js'), g = BM.game; window.__real = g.update1.bind(g); g.update = () => {}; g.autoNoScreens = true; g.noScenes = false; const play = m.makeAutoplay(3), mash = B.makeBot(0, 3);
      g.auto = (G, dt) => { const T = G.tutorial, i = play(G, dt); if (T && T.beat === 'fight' && !T.down) { if (idle) return { mx: 0, mz: 0 }; if (skill < 1) return mash(G.world, dt); } return i; };
      window.__log = []; window.__max = {}; window.__all = all;
      window.__step = (n) => { let beat = null; for (let i = 0; i < n; i++) { g.skipDraw = !window.__all && i < n - 1; const c0 = window.__ph, b0 = window.__bt; if (touch) g.input.touchMode = true; window.__real(1 / 30); const T = g.tutorial; window.__bt = T && T.beat; window.__ph = T && T.crow && T.crow.phase; window.__time = (window.__time || 0) + 1 / 30; if (T) window.__fight = { opens: T.opens | 0, backs: T.backs | 0, blowsTaken: T.hurt | 0, mask: !!(T.crow && T.crow.cracked) };
        if (T && (T.beat !== b0 || (T.crow && T.crow.phase !== c0))) window.__log.push([window.__time.toFixed(1), T.beat + (T.beat === 'fight' ? T.crow.phase : ''), 'hp ' + Math.round(g.world.hero.hp), 'falls ' + T.falls]);
        if (g.state === 'cutscene' && !window.__met) { window.__met = 1; window.__log.push([window.__time.toFixed(1), 'meet']); }
        if (g.state === 'screen' && g.screenName === 'BoonScreen') { g.skipDraw = false; if (!window.__pick) { window.__pick = 1; } else if (window.__pick++ > 45) { g.screenH.pick(g.screenData.offers[0].id); window.__pick = 0; } }
        beat = T && T.beat; if (g.state === 'screen' && g.screenName === 'MapScreen') return 'MAP'; } g.skipDraw = false; return g.state + ':' + (beat || '') + (g.cut ? ':' + g.cut.def?.id : ''); };
      if (g.cut) g.cut = g.cut;
    }, [+(process.env.SKILL ?? 1), process.env.IDLE === '1', touch, !!out && process.env.ALL !== '0']);
    let s = '', n = 0; const t0 = Date.now(), seen = new Set(), fr = Math.round(every * 30);
    if (process.env.SKIP === '1') { await p.evaluate(() => { window.__step(150); const g = BM.game; g.go('pause'); window.__step(2); window.__items = (g.pauseItems || []).map((i) => i.id); g.go('play'); g.tutorial.skip(); }); const it = await p.evaluate(() => window.__items); if (!it.includes('skipduel')) { bad++; console.log('FAIL the pause menu has no skip', it); } }
    for (; s !== 'MAP' && Date.now() - t0 < +(process.env.MAX || 100000); n++) {
      s = await p.evaluate((k) => window.__step(k), fr); if (process.env.CUTSKIP !== '0') await p.evaluate(() => { const g = BM.game; if (g.state === 'cutscene' && g.cut && g.cut.skip && !window.__keep) g.cut.skip(); });
      seen.add(s); const bt = s.split(':')[1]; if (out && (!only || only.includes(bt || s.split(':')[0]))) await p.screenshot({ path: `${out}/${id}-${String(n).padStart(3, '0')}-${(bt || s).replace(/\W/g, '')}.png` }); else await p.waitForTimeout(5);
      if (process.env.STOP && bt === process.env.STOP) break;
    }
    const R = await p.evaluate(() => { const g = BM.game, h = g.world && g.world.hero; return { log: window.__log, time: +(window.__time || 0).toFixed(1), seen: !!g.meta.story.seen.tutorial, boons: g.run && g.run.boons.length, hp: g.run && [g.run.hp, g.run.maxHp], tonics: g.run && g.run.tonics, duel: g.duelOn, still: g.atmos.still, fight: window.__fight }; });
    console.log(id, s, R.time + ' s', JSON.stringify(R.log.map((l) => l.join(' '))), JSON.stringify({ seen: R.seen, boons: R.boons, hp: R.hp, tonics: R.tonics, fight: R.fight }));
    if (!process.env.STOP) { const need = process.env.SKIP === '1' ? [] : ['move', 'strike', 'dash', 'swarm', 'ult', 'boon', 'walk', 'omen', 'fight1', 'fall', 'title', 'meet']; const got = R.log.map((l) => l[1]); for (const x of need) if (!got.includes(x)) { bad++; console.log('FAIL', id, 'no beat', x); } if (s !== 'MAP' || !R.seen || R.still || R.duel || (R.hp && R.hp[0] !== R.hp[1])) { bad++; console.log('FAIL', id, 'the run does not go on as it should'); } }
    if (errs.length) { bad++; console.log('ERRORS', [...new Set(errs)].slice(0, 6)); } await cx.close();
  }
  await b.close(); console.log(bad ? 'FAILED ' + bad : 'the Old Road plays through'); process.exit(bad ? 1 : 0);
})();
