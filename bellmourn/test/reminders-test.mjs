// The alerts the game hands the Android app (js/game/reminders.js): only true things, each with the window in
// which it stays true. (The rules on when they go out are Kotlin: android/app/src/test/.../NotifyPolicyTest.kt.)
// node bellmourn/test/reminders-test.mjs
import { planReminders, openTarget, CATEGORIES } from '../js/game/reminders.js';
import { dailyKey, recordDaily } from '../js/game/daily.js';

let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('FAIL', m); } };
const at = (d, h = 10) => new Date(2026, 11, d, h, 0, 0).getTime(); // December 2026, local time
const curseName = (k) => 'THE HUNGRY DARK';

// a new player: nothing to remind of (no Tolling played, no run)
ok(planReminders({}, null, at(18)).length === 0, 'a new player gets no alerts');
ok(planReminders({ daily: { best: {}, tries: {}, streak: 0, last: null } }, null, at(18)).length === 0, 'no Tolling finished yet: none');

// played today's Tolling: tomorrow's and the day after's are offered, each true only on its own day
const meta = {}; recordDaily(meta, dailyKey(new Date(at(18))), 1200);
let A = planReminders(meta, null, at(18, 20), { curseName });
ok(A.length === 2 && A.every((a) => a.cat === 'play' && a.open === 'daily' && a.priority === 2), 'two days ahead, play reminders to the Tolling');
ok(A[0].key === 'tolling:2026-12-19' && A[0].from === at(19, 0) && A[0].until === at(20, 0), 'tomorrow: from its midnight to the next');
ok(A[1].key === 'tolling:2026-12-20', 'the day after');
ok(/Its curse: The Hungry Dark\./.test(A[0].body), 'the day\'s real curse is named: ' + A[0].body);
ok(!/streak/i.test(A[0].body), 'a one-day streak is not mentioned');
ok(A.every((a) => !/miss|lose|last chance|hurry|reward|free/i.test(a.title + a.body)), 'no invented urgency or reward');

// a three-day streak: tomorrow's names it (it is true: playing tomorrow keeps it); the day after's does not (by then it is gone)
recordDaily(meta, '2026-12-16', 10); meta.daily.last = '2026-12-18'; meta.daily.streak = 3;
A = planReminders(meta, null, at(18, 20), { curseName });
ok(/Your streak: 3 days\./.test(A[0].body), 'tomorrow mentions the streak: ' + A[0].body);
ok(!/streak/i.test(A[1].body), 'the day after does not (the streak would be broken by then)');

// today not played yet (opened the game, left without a Tolling): today's is offered as well, until midnight
const m2 = {}; recordDaily(m2, '2026-12-17', 500);
A = planReminders(m2, null, at(18, 8));
ok(A.length === 3 && A[0].key === 'tolling:2026-12-18' && A[0].until === at(19, 0), 'today, unplayed, until midnight');

// the plan is stable through a day (sent to the app only when it changes)
ok(JSON.stringify(planReminders(m2, null, at(18, 8))) === JSON.stringify(planReminders(m2, null, at(18, 15))), 'same plan all day');

// a saved run: a lesser reminder that opens CONTINUE RUN; a daily or co-op run is not one
const run = { seed: 77, act: 2, cleared: ['a', 'b'] };
A = planReminders({}, run, at(18), { where: () => 'Act II, Beyond The Walls' });
ok(A.length === 1 && A[0].key === 'run:77:2' && A[0].priority === 1 && A[0].open === 'cont', 'run reminder');
ok(A[0].body === 'Your run waits where you left it: Act II, Beyond The Walls.', 'run text: ' + A[0].body);
ok(planReminders({}, { ...run, cleared: ['a', 'b', 'c'] }, at(18))[0].key !== A[0].key, 'progress in the run makes it a new alert');
ok(planReminders({}, { ...run, daily: '2026-12-18' }, at(18)).length === 0, 'a Tolling run is not a run reminder');
ok(planReminders({}, { ...run, coop: true }, at(18)).length === 0, 'a co-op run is not one');

// a tap: the Tolling is always there; CONTINUE RUN only while a run is saved
ok(openTarget('daily', false) === 'daily' && openTarget('cont', true) === 'cont' && openTarget('cont', false) === null && openTarget('x', true) === null, 'open targets');
// categories: everything this game has is a play reminder; progress/rewards is empty (its switch hidden)
ok(CATEGORIES.progress.length === 0 && CATEGORIES.play.length === 2, 'categories');
// the alert shapes the app accepts
for (const a of [...planReminders(meta, run, at(18)), ...planReminders(m2, null, at(18))]) ok(a.key && ['play', 'progress'].includes(a.cat) && a.until > a.from && a.title.length <= 60 && a.body.length <= 200, 'shape ' + a.key);

console.log(n + ' checks, ' + bad + ' failed'); process.exit(bad ? 1 : 0);
