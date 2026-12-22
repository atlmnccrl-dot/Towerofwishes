// The shop's catalog, entitlements, the wardrobe and the ad rules (pure parts of js/platform and js/game/looks.js).
// node bellmourn/test/platform-test.mjs
import { PRODUCTS, liveProducts, productIds, entitlementsOf, canBuy, coverage, ENT, regaliaProduct } from '../js/platform/catalog.js';
import { LOOKS, looksFor, wornLook, applyLook, lookEntitlement, REGALIA, DEFAULT_LOOK } from '../js/game/looks.js';
import { interstitialDue, countRun, afterShown, rewardedOffer } from '../js/platform/policy.js';
import { ADS } from '../js/platform/config.js';
import { HEROES, HERO_ORDER } from '../js/game/heroes.js';
import { CHALLENGES } from '../js/game/challenges.js';

let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('FAIL', m); } };

// ---- catalog
const ids = PRODUCTS.map((p) => p.id);
ok(new Set(ids).size === ids.length, 'product ids are unique');
for (const p of PRODUCTS) {
  ok(/^[a-z0-9][a-z0-9._]{0,138}$/.test(p.id), 'Play product id format: ' + p.id);
  ok(p.kind === 'permanent' || p.kind === 'consumable', 'kind ' + p.id);
  ok(p.usd > 0 && p.name && p.desc && p.grants.length, 'complete product ' + p.id);
}
ok(liveProducts().length >= 8, 'at least eight live products');
ok(productIds().includes('remove_ads'), 'remove ads is live');
for (const h of HERO_ORDER) { ok(LOOKS[h] && LOOKS[h][REGALIA], 'every warden has a regalia: ' + h); ok(productIds().includes(regaliaProduct(h)), 'regalia product for ' + h); }
// entitlements: bundles and singles overlap as a union
const one = entitlementsOf(['regalia_carmine']); ok(one.has(lookEntitlement('warden', REGALIA)) && !one.has(ENT.NO_ADS), 'a single regalia grants only itself');
const sup = entitlementsOf(['bellmourn_supporter']); ok(sup.has(ENT.NO_ADS) && HERO_ORDER.every((h) => sup.has(lookEntitlement(h, REGALIA))), 'the supporter pack grants everything');
ok(!canBuy('regalia_carmine', ['regalia_collection']), 'a regalia already in an owned bundle is not offered');
ok(canBuy('regalia_collection', ['regalia_carmine']), 'the bundle stays on offer when part of it is owned');
ok(coverage('regalia_collection', entitlementsOf(['regalia_carmine', 'regalia_wren'])).owned === 2, 'coverage counts what is owned');
ok(!canBuy('bellmourn_supporter', ['remove_ads', 'regalia_collection']), 'the supporter pack is not offered when all of it is owned');
ok(!canBuy('remove_ads', ['remove_ads']), 'no buying a permanent product twice');
ok(entitlementsOf(['no_such_product']).size === 0, 'an unknown product grants nothing');
ok(entitlementsOf([]).size === 0, 'a refund (gone from the list) leaves nothing');

// ---- looks: every challenge colour has colours now
const promised = CHALLENGES.filter((c) => c.reward && c.reward.colour).map((c) => c.reward.colour);
ok(promised.length >= 16, 'challenge colours found: ' + promised.length);
for (const c of promised) ok(LOOKS[c.hero] && LOOKS[c.hero][c.id], 'the challenge colour has a look: ' + c.hero + '/' + c.id);
for (const h of HERO_ORDER) {
  const L = looksFor(h, [], () => false); ok(L[0].id === DEFAULT_LOOK && L[0].unlocked, 'own look first, always worn: ' + h);
  ok(L.filter((x) => x.premium).length === 1 && L.every((x) => x.premium || x.id === DEFAULT_LOOK || !x.unlocked), 'nothing else open on a fresh save: ' + h);
  const base = HEROES[h].look; const R = applyLook(base, h, REGALIA);
  ok(R.colors && Object.keys(base.colors).every((k) => k in R.colors), 'regalia keeps every colour slot: ' + h);
  ok(R.aura && R.trail && R.trail.length === 3, 'regalia has its glow and trail: ' + h);
  ok(applyLook(base, h, 'nope') === base, 'an unknown look changes nothing: ' + h);
}
ok(wornLook('warden', REGALIA, [], () => false) === DEFAULT_LOOK, 'an unowned (or refunded) regalia is not worn');
ok(wornLook('warden', REGALIA, [], (e) => e === lookEntitlement('warden', REGALIA)) === REGALIA, 'an owned regalia is worn');
ok(wornLook('warden', 'ashen', ['ashen'], () => false) === 'ashen' && wornLook('warden', 'ashen', [], () => false) === DEFAULT_LOOK, 'a free colour needs its challenge');

// ---- ad rules
const T0 = 1e12, ctx = (o = {}) => ({ now: T0 + 3600e3, launchAt: T0, runsDone: 40, noAds: false, tutorial: false, ...o });
const due = (s, o) => interstitialDue(s, ctx(o)).due;
ok(!due({ runsSince: ADS.interstitial.everyRuns - 1 }), 'not before N runs since the last');
ok(due({ runsSince: ADS.interstitial.everyRuns }), 'due after N runs');
ok(!due({ runsSince: 99 }, { noAds: true }), 'never with Remove Ads');
ok(!due({ runsSince: 99 }, { tutorial: true }), 'never in the tutorial');
ok(!due({ runsSince: 99 }, { runsDone: 2 }), 'never in the first runs');
ok(!due({ runsSince: 99 }, { now: T0 + 60e3 }), 'never just after launch');
ok(!due({ runsSince: 99, lastAt: T0 + 3600e3 - 60e3 }), 'never within the cooldown');
let s = {}; for (let i = 0; i < 8; i++) s = countRun(s, 'death'); s = countRun(s, 'quit'); ok(s.runsSince === 8, 'a quit does not count');
ok(afterShown(s, 5).runsSince === 0, 'the count starts again after one is shown');
ok(rewardedOffer('revive', 0) && !rewardedOffer('revive', 1), 'one revive a run');
ok(rewardedOffer('boonReroll', 0) && !rewardedOffer('boonReroll', 1), 'one ad reroll an offer');
ok(!rewardedOffer('nothing', 0), 'an unknown placement is never offered');

{ // the title screen and the Android build show the same version
  const { readFileSync } = await import('node:fs'); const { VERSION, TEST_BUILD } = await import('../js/version.js');
  const g = /VERSION_NAME=(\S+)/.exec(readFileSync(new URL('../android/gradle.properties', import.meta.url), 'utf8'));
  ok(g && g[1] === VERSION, 'js/version.js (' + VERSION + ') matches VERSION_NAME (' + (g && g[1]) + ')');
  ok(TEST_BUILD === false, 'the test page\'s switch is off in the repository (tools/test-build.mjs sets it in its copy)');
}

console.log(bad ? bad + ' of ' + n + ' checks failed' : 'all ' + n + ' platform checks pass');
process.exit(bad ? 1 : 0);
