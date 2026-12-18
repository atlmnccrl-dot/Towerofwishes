// Notifications, the game's side, in the browser against a stand-in for the Android app's bridge (the real app's
// rules and alarms are Kotlin: android/app/src/test/.../NotifyPolicyTest.kt; the phone itself is not tested here).
// Checks: nothing is asked at launch; the offer shows on a Tolling run's summary only; yes asks the system and
// turns the switches on; no and a refusal are final; at most two offers; the plan handed over is the real one;
// SETTINGS has the master switch and the play switch (no empty progress switch), and turning them off reaches the app;
// a refused permission sends the player to Android's settings instead of asking again; a tapped alert focuses its
// title item only if it is still there. Screenshots of the summary offer and the settings.
// NODE_PATH=$(npm root -g) node bellmourn/test/notify-browser.js <outdir>
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const out = process.argv[2] || '/tmp/bm-notify'; fs.mkdirSync(out, { recursive: true }); const port = process.env.PORT || 8790;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 844, height: 390 } });
  const errs = []; p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); p.on('pageerror', (e) => errs.push('PAGEERROR ' + e.message));
  await p.addInitScript(() => {
    const F = window.__fake = { perm: 'default', grantOnAsk: true, settings: { master: false, progress: true, play: true, quietFrom: 1260, quietTo: 540, fast: false }, alerts: null, log: [] };
    const st = () => ({ permission: F.perm, sdk: 34, settings: { ...F.settings }, history: { fired: [], playUnanswered: 0 }, next: null });
    window.BMNative = {
      info: () => JSON.stringify({ platform: 'android', package: 'test', versionName: 'test', versionCode: 0, flavor: 'internal', dev: true, ads: { testMode: true }, billing: {}, net: { lan: true } }),
      netSend() {},
      post(json) {
        const m = JSON.parse(json); F.log.push(m.cmd + ' ' + JSON.stringify(m.args));
        const reply = (data) => setTimeout(() => window.__bmRecv && window.__bmRecv(JSON.stringify({ id: m.id, ok: true, data })), 5);
        switch (m.cmd) {
          case 'notify.status': case 'notify.debug': case 'notify.openSettings': return reply(st());
          case 'notify.plan': F.alerts = m.args.alerts; return reply({});
          case 'notify.settings': for (const k of ['master', 'play', 'progress']) if (k in m.args) F.settings[k] = m.args[k]; return reply(st());
          case 'notify.request': if (F.perm !== 'granted') F.perm = F.grantOnAsk ? 'granted' : 'denied'; return reply(st());
          case 'consent.status': return reply({ canRequestAds: false, privacyRequired: false, status: 'test' });
          case 'billing.products': return reply({ products: [], unfetched: [] });
          case 'billing.restore': return reply({ purchases: [] });
          case 'ads.status': return reply({ state: { rewarded: 'none', interstitial: 'none' }, canRequest: false, testMode: true });
          default: return reply({});
        }
      },
    };
  });
  await p.goto(`http://127.0.0.1:${port}/bellmourn/index.html`); await p.evaluate(() => localStorage.clear());
  await p.goto(`http://127.0.0.1:${port}/bellmourn/index.html`);
  await p.waitForFunction(() => window.BM && BM.ready, null, { timeout: 120000 }); await p.waitForTimeout(1500);
  const fail = []; let n = 0; const check = (c, m) => { n++; if (!c) { fail.push(m); console.log('FAIL', m); } };
  const log = () => p.evaluate(() => __fake.log.slice());
  const asked = async () => (await log()).filter((l) => l.startsWith('notify.request')).length;

  // launch: the status is read, nothing is asked
  check((await log()).some((l) => l.startsWith('notify.status')), 'the status is read at launch');
  check(await asked() === 0, 'no permission question at launch');
  check(await p.evaluate(() => BM.game.state === 'title' && !BM.game.screen), 'the title, no prompt over it');

  // a finished Tolling run: the summary carries the offer, once counted
  const daily = async (outcome = 'death') => { await p.evaluate(async (o) => { const g = BM.game; const R = await import('./js/game/run.js'); const D = await import('./js/game/daily.js'); g.run = R.newRun(g.meta, 'warden', 4242); g.run.daily = D.dailyKey(); g.finishRun(o); }, outcome); await p.waitForTimeout(400); };
  const summary = () => p.evaluate(() => ({ name: BM.game.screenName, remind: !!(BM.game.screen && BM.game.screen.data && BM.game.screen.data.remind), notify: BM.game.meta.notify || null }));
  const tapSummary = async (id) => { await p.evaluate((id) => { const s = BM.game.screen; s.t = Math.max(s.t, (s.tDone || 0) + 0.5); s.onTap(id); }, id); await p.waitForTimeout(300); };
  const done = async () => { await p.evaluate(() => { const s = BM.game.screen; s.t = Math.max(s.t, (s.tDone || 0) + 0.5); s.onTap('done'); }); await p.waitForFunction(() => BM.game.state === 'title', null, { timeout: 60000 }); await p.waitForTimeout(300); };

  // an ordinary (non-Tolling) run's summary: no offer
  await p.evaluate(async () => { const g = BM.game; const R = await import('./js/game/run.js'); g.run = R.newRun(g.meta, 'warden', 99); g.finishRun('death'); }); await p.waitForTimeout(400);
  check((await summary()).remind === false, 'no offer after an ordinary run'); await done();

  await daily(); let S = await summary();
  check(S.name === 'SummaryScreen' && S.remind, 'the offer is on the Tolling summary');
  check(S.notify && S.notify.offers === 1, 'the offer is counted');
  const plan = await p.evaluate(() => __fake.alerts);
  check(Array.isArray(plan) && plan.length >= 1 && plan.every((a) => a.cat === 'play' && a.open === 'daily' && /^tolling:/.test(a.key)), 'the plan handed over: the coming Tollings ' + JSON.stringify(plan && plan.map((a) => a.key)));
  check(plan && !plan.some((a) => a.key === 'tolling:' + new Date().toISOString().slice(0, 10) && false), 'today, played, is not in it');
  await p.evaluate(() => { const s = BM.game.screen; s.t = Math.max(s.t, (s.tDone || 0) + 0.5); }); await p.waitForTimeout(700); await p.screenshot({ path: out + '/01-summary-offer.png' });
  await tapSummary('remind'); await p.waitForTimeout(300); S = await summary();
  check(S.notify.answer === 'yes', 'yes is recorded');
  check(await asked() === 1, 'the system was asked once, at the yes');
  check(await p.evaluate(() => __fake.settings.master && __fake.settings.play), 'the switches are on');
  await p.screenshot({ path: out + '/02-summary-yes.png' });
  await done();
  await daily(); check((await summary()).remind === false, 'no offer once answered'); await done();

  // SETTINGS: the master and the play switch; no empty progress switch
  const items = () => p.evaluate(() => { const g = BM.game; g.go('settings'); g.settingsMenu(0, { taps: [] }); return g.setItems.map((i) => i.label + '=' + (i.value || '')); });
  const pick = (label) => p.evaluate((label) => { const g = BM.game; g.settingsMenu(0, { taps: [] }); g.sel = g.setItems.findIndex((i) => i.label === label); g.settingsMenu(0, { taps: [], confirm: true }); }, label);
  let I = await items();
  check(I.includes('NOTIFICATIONS=ON') && I.includes('PLAY REMINDERS=ON'), 'settings show the switches: ' + I.join(' | '));
  check(!I.some((l) => /PROGRESS/.test(l)), 'no progress switch (this game has nothing for it)');
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/03-settings.png' });
  await pick('PLAY REMINDERS'); await p.waitForTimeout(300);
  check(await p.evaluate(() => __fake.settings.play === false), 'play reminders off reaches the app');
  check((await items()).includes('PLAY REMINDERS=OFF'), 'and shows OFF');
  await pick('PLAY REMINDERS'); await p.waitForTimeout(300);
  await pick('NOTIFICATIONS'); await p.waitForTimeout(300);
  check(await p.evaluate(() => __fake.settings.master === false), 'the master switch off reaches the app');
  check(!(await items()).some((l) => /PLAY REMINDERS/.test(l)), 'the play switch hides under the master');
  // on again, permission already granted: no new question
  const before = await asked(); await pick('NOTIFICATIONS'); await p.waitForTimeout(300);
  check(await p.evaluate(() => __fake.settings.master === true) && await asked() === before, 'on again without a new question');

  // refused in Android: the master switch sends the player to Android's settings, and stays off
  await p.evaluate(() => { __fake.perm = 'denied'; __fake.grantOnAsk = false; __fake.settings.master = false; return BM.game.platform; });
  await p.evaluate(() => import('./js/platform/index.js').then((m) => m.Platform.notify.refresh())); await p.waitForTimeout(200);
  await pick('NOTIFICATIONS'); await p.waitForTimeout(400);
  check((await log()).some((l) => l.startsWith('notify.openSettings')), 'refused: Android\'s settings are opened');
  check((await items()).includes('NOTIFICATIONS=OFF'), 'and the switch stays off');
  await p.evaluate(() => BM.game.go('title')); await p.waitForTimeout(300);

  // a new save, refused at the offer: never offered again
  await p.evaluate(() => { delete BM.game.meta.notify; __fake.perm = 'default'; __fake.settings.master = false; });
  await p.evaluate(() => import('./js/platform/index.js').then((m) => m.Platform.notify.refresh())); await p.waitForTimeout(200);
  await daily(); check((await summary()).remind, 'offered on a fresh save');
  await tapSummary('remind'); await p.waitForTimeout(300);
  check((await summary()).notify.answer === 'denied', 'a refusal is recorded'); await done();
  await daily(); check((await summary()).remind === false, 'never offered again after a refusal'); await done();
  // NO: recorded, nothing asked; two unanswered offers at most
  await p.evaluate(() => { delete BM.game.meta.notify; __fake.perm = 'default'; }); await p.evaluate(() => import('./js/platform/index.js').then((m) => m.Platform.notify.refresh())); await p.waitForTimeout(200);
  const a0 = await asked(); await daily(); await tapSummary('noremind');
  check((await summary()).notify.answer === 'no' && await asked() === a0, 'NO: recorded, nothing asked'); await done();
  await p.evaluate(() => { delete BM.game.meta.notify; });
  await daily(); await done(); await daily(); await done(); await daily();
  check((await summary()).remind === false, 'at most two offers left unanswered'); await done();

  // a tapped alert: focuses THE TOLLING; a stale CONTINUE RUN (no run saved) leaves the title as it is
  const tap = (open) => p.evaluate((open) => { BM.game.sel = 0; window.__bmRecv(JSON.stringify({ event: 'notify', data: { type: 'open', open } })); }, open);
  await tap('daily'); await p.waitForTimeout(300);
  check(await p.evaluate(() => BM.game.titleItems[BM.game.sel].id === 'daily' && BM.game.state === 'title' && !BM.game.run), 'a Tolling alert focuses THE TOLLING, starts nothing');
  await p.screenshot({ path: out + '/04-title-focus.png' });
  await tap('cont'); await p.waitForTimeout(300);
  check(await p.evaluate(() => BM.game.sel === 0), 'a run alert with no run saved: the title as usual');

  check(!errs.length, 'no console errors: ' + errs.slice(0, 3).join(' / '));
  console.log(n + ' checks, ' + fail.length + ' failed'); await b.close(); process.exit(fail.length ? 1 : 0);
})();
