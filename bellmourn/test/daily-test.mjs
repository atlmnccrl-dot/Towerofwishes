// The Tolling (js/game/daily.js): one seed a day, the same for everyone; the curse of the day; the score; the
// day's best and the streak kept in the meta save. node bellmourn/test/daily-test.mjs
import { dailyKey, dailySeed, dailyCurse, dailyScore, dailyInfo, recordDaily } from '../js/game/daily.js';
import { CURSES } from '../js/game/events.js';
import { newRun, freshMeta } from '../js/game/run.js';

let fail = 0, n = 0; const ok = (c, m) => { n++; if (!c) { fail++; console.log('  FAIL', m); } };

ok(dailyKey(new Date(2026, 11, 5)) === '2026-12-05', 'the key is the local date');
ok(dailySeed('2026-12-05') === dailySeed('2026-12-05'), 'the same day gives the same seed');
const seeds = new Set(); for (let d = 1; d <= 60; d++) seeds.add(dailySeed(dailyKey(new Date(2026, 10, d)))); ok(seeds.size === 60, 'sixty days, sixty seeds');
ok(dailySeed('2026-12-05') > 0, 'a seed is a positive 32-bit number');
const c = dailyCurse('2026-12-05', CURSES); ok(c && CURSES[c], 'the curse of the day is a real curse (' + c + ')');
ok(dailyCurse('2026-12-05', CURSES) === c, 'and the same all day');
ok(dailyCurse('x', {}) === null, 'no curses, no curse');
const curses = new Set(); for (let d = 1; d <= 40; d++) curses.add(dailyCurse(dailyKey(new Date(2026, 0, d)), CURSES)); ok(curses.size > 2, 'the curse changes over the days (' + curses.size + ' kinds in 40 days)');

// the same day's seed builds the same route for two players
const meta = freshMeta(); const a = newRun(meta, 'warden', dailySeed('2026-12-05')), b = newRun(freshMeta(), 'warden', dailySeed('2026-12-05'));
ok(JSON.stringify(a.map) === JSON.stringify(b.map), 'two players, one day: the same map');
const o = newRun(meta, 'warden', dailySeed('2026-12-06')); ok(JSON.stringify(a.map) !== JSON.stringify(o.map), 'the next day: another map');

// the score
ok(dailyScore({}) === 0, 'nothing done, no score');
ok(dailyScore({ depth: 5, areas: 3, bosses: 1, kills: 100 }) > dailyScore({ depth: 3, areas: 2, bosses: 0, kills: 100 }), 'deeper scores more');
ok(dailyScore({ depth: 5, victory: true }) > dailyScore({ depth: 5 }), 'a cleared act scores more');
ok(dailyScore({ depth: 5 }, { time: 600 }) < dailyScore({ depth: 5 }, { time: 60 }), 'a slower run scores a little less');
ok(dailyScore({ depth: 0 }, { time: 1e6 }) === 0, 'never below zero');

// best and streak
const m = freshMeta();
ok(dailyInfo(m, '2026-12-05').best === null, 'a new save has no best');
let r = recordDaily(m, '2026-12-05', 1200); ok(r.isBest && r.firstToday && r.streak === 1, 'the first run of the day is the best, streak 1');
r = recordDaily(m, '2026-12-05', 900); ok(!r.isBest && r.best === 1200 && r.tries === 2, 'a worse run keeps the best');
r = recordDaily(m, '2026-12-05', 1500); ok(r.isBest && r.best === 1500 && r.streak === 1, 'a better one takes it; same day, same streak');
r = recordDaily(m, '2026-12-06', 100); ok(r.streak === 2, 'the next day: streak 2');
r = recordDaily(m, '2026-12-09', 100); ok(r.streak === 1, 'a missed day: the streak starts again');
ok(dailyInfo(m, '2026-12-10').streak === 1 && dailyInfo(m, '2026-12-12').streak === 0, 'the title shows a streak only while it holds');
ok(m.daily.allTime === 1500, 'the best ever is kept');
for (let d = 1; d <= 30; d++) recordDaily(m, dailyKey(new Date(2027, 0, d)), d);
ok(Object.keys(m.daily.best).length <= 21, 'only the last three weeks are kept');
ok(JSON.parse(JSON.stringify(m)).daily.streak === m.daily.streak, 'the record survives a save');

console.log(fail ? `${fail} of ${n} daily checks failed` : `all ${n} daily checks pass`);
process.exit(fail ? 1 : 0);
