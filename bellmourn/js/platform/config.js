// Monetisation and platform settings, in one place. The ad unit IDs and the AdMob app ID live in the Android
// project (android/monetization.properties): they are native settings. This file holds what the GAME decides:
// where ads may appear, how often, and what an ad gives.
export const ADS = {
  // a full-screen ad between runs: only at the run's end (after the summary), never in a fight, a scene, a
  // menu that matters, the tutorial or the first minutes after launch
  interstitial: {
    enabled: true,
    everyRuns: 8,          // at most one every N finished runs (a run quit from the title does not count)
    minGapSec: 15 * 60,    // and never two within this long of each other
    launchGraceSec: 5 * 60, // and not in the first minutes after the game opens
    firstAfterRuns: 5,     // and not before the player has finished this many runs in all
  },
  // optional ads the player chooses to watch for something in return (all stay on offer with Remove Ads)
  rewarded: {
    revive: { enabled: true, perRun: 1, hpFrac: 0.5 },   // rise once per run where you fell, at half health
    boonReroll: { enabled: true, perOffer: 1 },          // one more reroll on a boon offer when none are left
    masteryDouble: { enabled: true },                    // the run's mastery experience, given twice (the summary)
  },
  showTimeoutSec: 8,       // a show that never opens is given up after this long
};
export const STORE = {
  cacheKey: 'bellmourn.store.v1',   // the last known owned products (offline, until the store answers)
};
export const DEV = {
  key: 'bellmourn.dev.v1',          // developer overrides (simulated ownership, pretend-offline): dev builds only
};
