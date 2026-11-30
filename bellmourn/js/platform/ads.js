// Ads: rewarded (chosen by the player, for something in return) and, rarely, an interstitial between runs.
// The native side (android/.../AdsManager.kt) loads, caches and shows them; this side decides when, and pays
// out a reward exactly once: every show carries a fresh token; only a 'reward' event with that token, followed
// by the ad closing, counts, and the token is spent the first time. While an ad is up the game's sound is
// muted and the game is held still; both come back when it closes.
import { call, on } from './bridge.js';
import { ADS } from './config.js';
import { interstitialDue, countRun, afterShown } from './policy.js';

const KEY = 'bellmourn.ads.v1';
function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
function save(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) { /* */ } }

export class Ads {
  constructor(platform) {
    this.P = platform; this.launchAt = Date.now(); this.state = { rewarded: 'none', interstitial: 'none' }; this.lastError = null;
    this.canRequest = false; this.testMode = true; this.counters = load(); this.shows = new Map(); this.open = false; this.log = [];
    on('ads', (d) => { if (d.kind) this.state[d.kind] = d.state; if (d.error) this.note('load ' + d.kind, d.error); if (d.canRequest !== undefined) this.canRequest = !!d.canRequest; if (d.testMode !== undefined) this.testMode = !!d.testMode; });
    on('ad', (d) => this.onAd(d));
  }
  note(where, err) { this.lastError = { where, code: (err && err.code) || err, message: (err && err.message) || '', at: Date.now() }; this.log.push(this.lastError); if (this.log.length > 20) this.log.shift(); }
  get native() { return this.P.mode !== 'none' && !this.P.dev.pretendOffline; }
  ready(kind) { return this.native && this.state[kind] === 'ready'; }
  // a rewarded offer is shown when an ad could be fetched at all (it may still be loading: the button says so)
  offerable() { return this.native && this.canRequest; }
  async refresh() { if (!this.native) return; try { const d = await call('ads.status', {}, 5000); Object.assign(this.state, d.state || {}); this.canRequest = !!d.canRequest; this.testMode = d.testMode !== false; } catch (e) { this.note('status', e); } }
  preload(kind) { if (this.native) call('ads.load', { kind }, 5000).catch((e) => this.note('load ' + kind, e)); }

  // show a rewarded ad: resolves { ok: true } only when the reward was earned and the ad has closed
  showRewarded(placement) { return this.show('rewarded', placement); }
  show(kind, placement) {
    if (!this.native) return Promise.resolve({ ok: false, reason: 'unavailable' });
    if (this.open) return Promise.resolve({ ok: false, reason: 'busy' });
    if (this.state[kind] !== 'ready') { this.preload(kind); return Promise.resolve({ ok: false, reason: 'not-ready' }); }
    const token = kind[0] + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
    return new Promise((resolve) => {
      const S = { kind, placement, resolve, rewarded: false, showed: false, done: false };
      S.timer = setTimeout(() => { if (!S.showed) this.finish(token, 'timeout'); }, ADS.showTimeoutSec * 1000);
      this.shows.set(token, S);
      call('ads.show', { kind, placement, token }, 0).catch((e) => { this.note('show ' + kind, e); this.finish(token, e.code || 'error'); });
    });
  }
  onAd(d) {
    const S = this.shows.get(d.token); if (!S || S.done) return; // a stale or repeated event is ignored
    if (d.type === 'showed') { S.showed = true; this.hold(true); }
    else if (d.type === 'reward') { if (S.kind === 'rewarded') S.rewarded = true; }
    else if (d.type === 'dismissed') this.finish(d.token, S.kind === 'rewarded' && !S.rewarded ? 'closed-early' : null);
    else if (d.type === 'failed') { this.note('show ' + S.kind, d.error || 'failed'); this.finish(d.token, 'failed'); }
  }
  finish(token, reason) {
    const S = this.shows.get(token); if (!S || S.done) return; S.done = true; clearTimeout(S.timer); this.shows.delete(token);
    this.hold(false); this.preload(S.kind);
    S.resolve(S.kind === 'rewarded' ? { ok: S.rewarded && !reason, reason: S.rewarded ? null : (reason || 'no-reward') } : { ok: !reason, reason });
  }
  // hold the game still and silent while an ad is up
  hold(on) {
    this.open = on; const g = this.P.game; const s = g && g.sound;
    try { if (s && s.master && s.ctx) { if (on) { s.master.gain.value = 0; if (s.ctx.state === 'running') s.ctx.suspend(); } else { if (s.ctx.state === 'suspended') s.ctx.resume(); s.setEnabled(g.settings.sound !== false); } } } catch (e) { /* no sound */ }
  }

  // ---- the interstitial: only ever at the end of a run (game.js asks, after the summary)
  runFinished(outcome) { this.counters = countRun(this.counters, outcome); save(this.counters); }
  interstitialCheck(ctx = {}) {
    const g = this.P.game; const meta = (g && g.meta) || {};
    return interstitialDue(this.counters, { now: Date.now(), launchAt: this.launchAt, runsDone: meta.runs | 0, noAds: this.P.store && this.P.store.owns('noAds'), tutorial: !!(g && g.tutorial) || !(meta.story && meta.story.seen && meta.story.seen.tutorial), ignoreCaps: !!(this.P.dev.on && this.P.dev.ignoreCaps), ...ctx });
  }
  async maybeInterstitial() {
    const due = this.interstitialCheck(); if (!due.due) return { shown: false, why: due.why };
    if (!this.ready('interstitial')) { this.preload('interstitial'); return { shown: false, why: 'not loaded' }; }
    const r = await this.show('interstitial', 'run_end'); if (r.ok) { this.counters = afterShown(this.counters, Date.now()); save(this.counters); }
    return { shown: r.ok, why: r.reason || 'shown' };
  }
  resetCounters() { this.counters = {}; save(this.counters); this.launchAt = 0; }
}
