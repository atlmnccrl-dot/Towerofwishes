// Reminders: the alerts this game can honestly predict on the phone, for the Android app's local notifications
// (android/.../Notifier.kt sends them; NotifyPolicy.kt decides when). Pure: no DOM, testable in Node.
//
// What the game really has (audited for this, December 2026): no lives, no energy, no offline earnings, no timed
// upgrades, no claimable timed rewards (challenges and unlocks are granted the moment they are earned, in play).
// Two things are true away from the game and worth telling:
//  - THE TOLLING (daily.js): a new descent is cast at local midnight: a new route, a new curse of the day, and the
//    streak of days in a row. Offered only to a player who has finished a Tolling run (they know what it is),
//    for each of the next days they have not played yet; each alert is true only on its own day.
//  - A RUN LEFT MID-WAY (CONTINUE RUN): it waits where the player left it; a lesser alert than the Tolling.
// Both are play reminders (the optional category). There is nothing for the progress-and-rewards category in this
// game, so it stays empty and its switch is not shown (settings show a category only when something can use it).
// Every alert text: PROPOSAL, for the author.
import { dailyKey, dailyInfo } from './daily.js';

export const CATEGORIES = { play: ['tolling', 'run'], progress: [] };
const dayStart = (t, add = 0) => { const d = new Date(t); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + add); return d.getTime(); }; // safe across daylight saving
export const titleCase = (s) => String(s || '').toLowerCase().replace(/(^|\s)\S/g, (c) => c.toUpperCase());

// opt: { curseName(key) -> the day's curse name or null, where(run) -> 'Act II, Beyond the Walls' }
export function planReminders(meta, run, now = Date.now(), opt = {}) {
  const out = []; const D = meta && meta.daily;
  if (D && D.last) for (let i = 0; i < 3; i++) {
    const from = dayStart(now, i), until = dayStart(now, i + 1), key = dailyKey(new Date(from));
    if (D.best && D.best[key] !== undefined) continue; // that day is played already
    const I = dailyInfo(meta, key); const curse = opt.curseName ? opt.curseName(key) : null;
    const body = 'A new descent is cast for today.' + (curse ? ' Its curse: ' + titleCase(curse) + '.' : '') + (I.streak >= 2 ? ' Your streak: ' + I.streak + ' days.' : ''); // PROPOSAL
    out.push({ key: 'tolling:' + key, cat: 'play', priority: 2, from, until, title: 'The Tolling', body, open: 'daily' });
  }
  if (run && !run.coop && !run.daily && run.seed !== undefined) {
    const where = opt.where ? opt.where(run) : '';
    out.push({ key: 'run:' + (run.seed >>> 0) + ':' + ((run.cleared || []).length), cat: 'play', priority: 1, from: 0, until: dayStart(now, 8),
      title: 'Bellmourn', body: 'Your run waits where you left it' + (where ? ': ' + where : '') + '.', open: 'cont' }); // PROPOSAL
  }
  return out;
}

// a tapped alert's screen, if it is still there: 'daily' (always: today's Tolling) or 'cont' (only while a run is saved)
export function openTarget(open, hasRun) {
  if (open === 'daily') return 'daily';
  if (open === 'cont') return hasRun ? 'cont' : null;
  return null;
}
