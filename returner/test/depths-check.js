// The progression screens in the browser: training while away, the Moonwell Depths (floor one on
// full auto, its loot and Echoes, the next floor), the Gear screens (a hero's kit, a slot, wearing a
// piece), buying an Echo, and the New Moon (its two presses, what it keeps).
//   NODE_PATH=$(npm root -g) node test/depths-check.js OUTDIR [WIDTHxHEIGHT]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const out = process.argv[2] || '/tmp/returner-depths';
const [vw, vh] = (process.argv[3] || '1280x720').split('x').map(Number);
fs.mkdirSync(out, { recursive: true });
const rootDir = path.join(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json', '.ttf': 'font/ttf', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split(/[?#]/)[0]);
  const f = path.join(rootDir, u === '/' ? 'index.html' : u);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
}).listen(0);

let fails = 0, shot = 0;
const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) fails++; };
const ROAD = ['guardian', 'archive_1', 'archive_2', 'archivist'];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message + ' ' + (e.stack || '').split('\n')[1]));
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('missing asset') || m.text().startsWith('fx?')) errors.push(m.text()); });
  const snap = async name => { await page.waitForTimeout(450); await page.screenshot({ path: out + '/' + String(++shot).padStart(2, '0') + '-' + name + '.png' }); };
  const pick = async (test, what) => {
    const ok = await page.evaluate(src => { const f = new Function('it', 'return ' + src); const i = HUD.menu.items.findIndex(it => f(it)); if (i >= 0) HUD.menu.sel = i; return i >= 0; }, test);
    check(ok, 'menu has ' + what);
    await page.keyboard.press('Enter'); await page.waitForTimeout(250);
  };
  await page.goto(`http://localhost:${srv.address().port}/`);
  await page.waitForFunction(() => window.G && G.screen === 'title', null, { timeout: 30000 });
  await page.evaluate(road => {
    localStorage.clear();
    G.save.skybreakerOwner = 'player';
    const p = G.save.prog = Prog.fresh(); Prog.grant(p, 'varric', []); Prog.join(p, 'selene');
    for (const k of road) Prog.grant(p, k, [], Prog.members(p));
    p.train.at = Date.now() - 135 * 60000;           // two and a quarter hours away
    G.settings.skipIntro = true;
    Journey.open(G, 'map');
  }, ROAD);
  const tr = await page.evaluate(() => Journey.notice && Journey.notice.title);
  check(tr === 'While you were away', 'training while away: ' + tr);
  await snap('journey-trained');

  // the Depths
  await pick("it.go === 'depths' && it.ok !== false", 'the Moonwell Depths (open after Act II)');
  await snap('depths');
  const before = await page.evaluate(() => ({ e: G.save.prog.echoes, bag: G.save.prog.bag.length, f: G.save.prog.depth.floor }));
  await pick("it.fight === 'depths'", 'Descend');
  await page.waitForFunction(() => G.screen === 'battle' && !G.cine, null, { timeout: 60000 });
  const info = await page.evaluate(() => ({ id: G.fightId, foes: G.st.enemies.map(id => G.st.actors[id].name).join(', '), name: G.stageName && G.stageName() }));
  check(info.id === 'depths', 'floor one: ' + info.foes + ' (' + info.name + ')');
  await snap('depths-battle');
  await page.evaluate(() => { G.settings.auto = true; G.settings.assist = 'auto'; G.settings.anim = 2; });
  await page.waitForFunction(() => G.st.over || (HUD.show.menu > 0.9), null, { timeout: 60000 });
  await page.keyboard.press('Enter'); await page.waitForTimeout(300); await page.keyboard.press('Enter');
  await page.waitForFunction(() => G.screen === 'end', null, { timeout: 300000 });
  await page.waitForTimeout(1200);
  const after = await page.evaluate(() => ({ over: G.st.over, e: G.save.prog.echoes, bag: G.save.prog.bag.length, f: G.save.prog.depth.floor, ctx: HUD.context && [HUD.context.title, HUD.context.sub, (HUD.context.lines || []).join(' / ')].join(' | '), next: HUD.menu.items[0].label }));
  check(after.over === 'win', 'floor one won');
  check(after.e > before.e && after.bag > before.bag && after.f === before.f + 1, 'Echoes ' + before.e + '→' + after.e + ', gear ' + before.bag + '→' + after.bag + ', floor ' + before.f + '→' + after.f);
  check(after.next === 'Next floor', 'the end menu offers "' + after.next + '"');
  console.log('     rewards: ' + after.ctx);
  await snap('depths-rewards');
  await pick("it.label === 'Journey'", 'Journey');
  await page.waitForTimeout(500);

  // gear: give the party some pieces, then wear one
  await page.evaluate(() => { const p = G.save.prog; for (let i = 0; i < 10; i++) Prog.rollItem(p, Math.random, 20, 0.6); p.gold += 3000; Journey.build(); });
  await pick("it.go === 'gear'", 'Gear');
  await snap('gear');
  await pick("!!it.hero", 'a hero');
  await snap('kit');
  await pick("it.slot === 'weapon'", 'the weapon slot');
  await snap('slot');
  const worn0 = await page.evaluate(() => { const p = G.save.prog, h = Journey.hero; return [h, p.heroes[h].gear.weapon]; });
  const canWear = await page.evaluate(() => HUD.menu.items.some(it => it.wear));
  if (canWear) {
    await page.evaluate(() => { HUD.menu.sel = HUD.menu.items.findIndex(it => it.wear); });
    await snap('slot-compare');
    await page.keyboard.press('Enter'); await page.waitForTimeout(250);
    const worn1 = await page.evaluate(h => G.save.prog.heroes[h].gear.weapon, worn0[0]);
    check(worn1 != null && worn1 !== worn0[1] && (await page.evaluate(() => Journey.view)) === 'kit', worn0[0] + ' wears a new weapon');
    const st = await page.evaluate(h => [Prog.heroStats(Prog.fresh(), h).atk, Prog.heroStats(G.save.prog, h).atk], worn0[0]);
    console.log('     ' + worn0[0] + ' attack bare vs now: ' + st.join(' → '));
    await snap('kit-worn');
    await pick("it.slot === 'weapon'", 'the weapon slot again');
    await pick("!!it.up", 'Upgrade');
    const up = await page.evaluate(h => { const p = G.save.prog; return Prog.byUid(p, p.heroes[h].gear.weapon).up; }, worn0[0]);
    check(up === 1, 'the weapon is now +' + up);
    await snap('slot-upgraded');
  } else check(false, 'a weapon in the bag to wear');
  await page.evaluate(() => { Journey.view = 'map'; Journey.hero = null; Journey.slot = null; Journey.build(); });

  // an Echo
  await page.evaluate(() => { G.save.prog.echoes += 200; Journey.build(); });
  await pick("it.go === 'depths'", 'the Depths again');
  const e0 = await page.evaluate(() => G.save.prog.echo.atk || 0);
  await pick("it.echo === 'atk'", 'Echo of Attack');
  const e1 = await page.evaluate(() => G.save.prog.echo.atk || 0);
  check(e1 === e0 + 1, 'Echo of Attack ' + e0 + ' → ' + e1);
  await snap('depths-echo');
  await page.evaluate(() => { Journey.view = 'map'; Journey.build(); });

  // the New Moon (after the story)
  await page.evaluate(() => { const p = G.save.prog; for (const k of ['throne_1', 'throne_2', 'collector', 'unreturned']) Prog.grant(p, k, [], Prog.members(p)); G.save.ending = 'remembered'; Journey.build(); });
  await pick("it.go === 'newmoon'", 'New Moon');
  await snap('newmoon');
  const keep = await page.evaluate(() => ({ bag: G.save.prog.bag.length, echoes: G.save.prog.echoes, sig: G.save.prog.sigils }));
  await pick("it.moon", 'Begin the New Moon');
  check(await page.evaluate(() => Journey.sure && Journey.view === 'newmoon'), 'the first press asks again');
  await snap('newmoon-sure');
  await pick("it.moon", 'Yes: begin');
  const nm = await page.evaluate(() => { const p = G.save.prog; return { view: Journey.view, sig: p.sigils, moons: p.moons, bag: p.bag.length, echoes: p.echoes, cleared: Object.keys(p.cleared).length, lv: p.heroes.ronan.lv, ending: G.save.ending, saved: JSON.parse(localStorage.getItem('returner.save.v1') || '{}').prog.sigils }; });
  check(nm.view === 'map' && nm.sig > keep.sig && nm.moons === 1 && nm.saved === nm.sig, 'New Moon: Sigils ' + keep.sig + ' → ' + nm.sig + ', saved');
  check(nm.bag === keep.bag && nm.echoes === keep.echoes && nm.cleared === 0 && nm.ending == null, 'kept gear and Echoes, the story starts over (Lv ' + nm.lv + ')');
  await snap('newmoon-done');
  // the first fight of the new moon is still Act I
  const act1 = await page.evaluate(() => HUD.menu.items[0].ok !== false && HUD.menu.items[1].ok === false);
  check(act1, 'only Act I is open again');

  check(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors.slice(0, 5).join(' | ') : ''));
  await browser.close(); srv.close();
  process.exit(fails ? 1 : 0);
})();
