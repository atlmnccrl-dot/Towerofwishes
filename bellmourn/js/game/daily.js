// The Tolling (1.2): the daily descent. One seed for each calendar day, the same for every player that day:
// the same route, the same rooms and foes, and one curse of the day laid on the run (PROPOSAL: the name, the
// score and the curse). It needs no network: the date on the phone is the seed. A day's best score and the
// streak of days played are kept in the meta save (meta.daily). Pure: no DOM, testable in Node.

// the local calendar day, 'YYYY-MM-DD'
export function dailyKey(d = new Date()) {
  const p = (n) => String(n).padStart(2, '0');
  return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
}
// a 32-bit seed from the day (FNV-1a over the key, mixed so neighbouring days differ everywhere)
export function dailySeed(key) {
  let h = 0x811c9dc5; for (const ch of 'tolling:' + key) { h ^= ch.charCodeAt(0); h = Math.imul(h, 0x01000193); }
  h ^= h >>> 16; h = Math.imul(h, 0x45d9f3b); h ^= h >>> 16; return (h >>> 0) || 1;
}
// the curse of the day: one of the run curses, picked by the day's seed (null when there are none)
export function dailyCurse(key, curses) {
  const ids = Object.keys(curses || {}).sort(); if (!ids.length) return null;
  return ids[dailySeed(key + ':curse') % ids.length];
}
// the score: how deep, what fell, a cleared act and an ending count most; the run's minutes take a little off
export function dailyScore(s = {}, run = {}) {
  const depth = s.depth ?? run.depth ?? 0, areas = s.areas ?? 0, bosses = s.bosses ?? 0, kills = s.kills ?? 0, boons = s.boons ?? 0;
  let sc = depth * 400 + areas * 600 + bosses * 1500 + kills * 10 + boons * 50;
  if (s.victory) sc += 4000; if (s.ending) sc += 10000;
  sc -= Math.floor((run.time || 0) / 6); // a tenth of a point a second
  return Math.max(0, Math.round(sc));
}
const dayIndex = (key) => { const [y, m, d] = key.split('-').map(Number); return Math.round(Date.UTC(y, m - 1, d) / 86400000); };
// what the save knows about a day: its best (null if not yet played), the streak, tries
export function dailyInfo(meta, key) {
  const D = (meta && meta.daily) || {}; const best = D.best && D.best[key] !== undefined ? D.best[key] : null;
  const streak = D.last && (dayIndex(key) - dayIndex(D.last) <= 1) ? (D.streak || 0) : 0;
  return { key, best, streak, tries: (D.tries && D.tries[key]) || 0, allTime: D.allTime || 0 };
}
// a run of the day ended with this score: keep the day's best and the streak (days in a row with a run)
export function recordDaily(meta, key, score) {
  const D = meta.daily = meta.daily || { best: {}, tries: {}, streak: 0, last: null, allTime: 0 };
  D.best = D.best || {}; D.tries = D.tries || {};
  const prev = D.best[key]; const isBest = prev === undefined || score > prev; if (isBest) D.best[key] = score;
  D.tries[key] = (D.tries[key] || 0) + 1;
  if (D.last !== key) { const gap = D.last ? dayIndex(key) - dayIndex(D.last) : 99; D.streak = gap === 1 ? (D.streak || 0) + 1 : 1; D.last = key; }
  const allTimeBest = score > (D.allTime || 0); if (allTimeBest) D.allTime = score;
  // keep the last three weeks of days only
  const keep = Object.keys(D.best).sort().slice(-21); for (const k of Object.keys(D.best)) if (!keep.includes(k)) { delete D.best[k]; delete D.tries[k]; }
  return { best: D.best[key], isBest, firstToday: prev === undefined, streak: D.streak, allTimeBest, tries: D.tries[key] };
}
