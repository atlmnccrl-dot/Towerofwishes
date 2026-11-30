// When an ad may be shown, as pure functions (no DOM, no clock of its own): ads.js asks them, the tests check them.
import { ADS } from './config.js';

// state: { runsSince, lastAt (ms, 0 never), shown } persisted; ctx: { now (ms), launchAt (ms), runsDone (all time),
// noAds, tutorial (the tutorial or the first run is under way), ignoreCaps (developer tools) }
export function interstitialDue(state, ctx, P = ADS.interstitial) {
  if (!P.enabled) return { due: false, why: 'disabled' };
  if (ctx.noAds) return { due: false, why: 'remove-ads owned' };
  if (ctx.tutorial) return { due: false, why: 'tutorial' };
  if (ctx.ignoreCaps) return { due: true, why: 'developer' };
  if ((ctx.runsDone | 0) < P.firstAfterRuns) return { due: false, why: 'too early in the game (' + (ctx.runsDone | 0) + '/' + P.firstAfterRuns + ' runs)' };
  if (ctx.now - ctx.launchAt < P.launchGraceSec * 1000) return { due: false, why: 'just launched' };
  if ((state.runsSince | 0) < P.everyRuns) return { due: false, why: 'runs since the last: ' + (state.runsSince | 0) + '/' + P.everyRuns };
  if (state.lastAt && ctx.now - state.lastAt < P.minGapSec * 1000) return { due: false, why: 'cooldown' };
  return { due: true, why: 'ok' };
}
// a finished run (death, victory, an ending; not a quit) moves the counter on
export function countRun(state, outcome) { if (outcome === 'quit') return state; return { ...state, runsSince: (state.runsSince | 0) + 1 }; }
export function afterShown(state, now) { return { ...state, runsSince: 0, lastAt: now, shown: (state.shown | 0) + 1 }; }

// may this rewarded placement be offered now: used = how many times it has paid out in its scope (the run, the offer)
export function rewardedOffer(placement, used, P = ADS.rewarded) {
  const c = P[placement]; if (!c || !c.enabled) return false;
  const cap = c.perRun ?? c.perOffer ?? Infinity; return (used | 0) < cap;
}
