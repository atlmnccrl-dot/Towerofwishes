// Notifications, the game's side: the Android app sends them (Notifier.kt) by its rules (NotifyPolicy.kt); the game
// hands it the alerts it can predict (game/reminders.js), asks the player in context (after a Tolling run, never at
// launch, at most twice, never again once answered or refused), keeps the switches in SETTINGS, and opens the screen
// a tapped alert names. Off Android it does nothing (a browser gets no notifications from this game).
import { call, on } from './bridge.js';

export const Notify = {
  P: null, st: null, wantOpen: null, lastPlan: null,
  init(P) {
    this.P = P; if (!P.native) return this;
    on('notify', (d) => { if (d && d.type === 'open') this.wantOpen = d.open || null; });
    on('app', (d) => { if (d && d.type === 'resume') this.refresh(); }); // the phone's own settings may have changed
    this.refresh(); return this;
  },
  get on() { return !!(this.P && this.P.native); },
  get granted() { return !!(this.st && this.st.permission === 'granted'); },
  get master() { return !!(this.granted && this.st.settings && this.st.settings.master); },
  setting(k) { return !!(this.st && this.st.settings && this.st.settings[k]); },
  refresh() { if (!this.on) return Promise.resolve(null); return call('notify.status', {}, 5000).then((d) => { this.st = d; return d; }).catch(() => null); },
  // the alerts as they stand now (sent only when they change; the app sets the alarm when the game leaves the screen)
  plan(alerts) {
    if (!this.on || this.testing) return; // the developer's test alerts stand until REAL PLAN
    const s = JSON.stringify(alerts || []); if (s === this.lastPlan) return; this.lastPlan = s;
    call('notify.plan', { alerts: alerts || [] }, 5000).catch(() => { this.lastPlan = null; });
  },
  // the offer on a Tolling run's summary
  canOffer(meta) {
    if (!this.on || !this.st) return false; const N = (meta && meta.notify) || {};
    return !N.answer && (N.offers | 0) < 2 && !this.master && this.st.permission !== 'denied';
  },
  offered(meta) { const N = meta.notify = meta.notify || {}; N.offers = (N.offers | 0) + 1; },
  // yes: the system's question (Android 13+), then the switches on. Returns 'yes' or 'denied'.
  async accept(meta) {
    const N = meta.notify = meta.notify || {};
    let st = await call('notify.request', {}, 0).catch(() => null); if (st) this.st = st;
    if (st && st.permission === 'granted') { st = await call('notify.settings', { master: true, play: true, progress: true }, 5000).catch(() => null); if (st) this.st = st; N.answer = 'yes'; }
    else N.answer = 'denied';
    return N.answer;
  },
  decline(meta) { const N = meta.notify = meta.notify || {}; N.answer = 'no'; },
  // SETTINGS. Turning the master on asks the system when it may still ask; refused there, it opens the phone's own
  // notification settings for the game (the player asked for it). Returns the new state's word for a toast.
  async toggle(k) {
    if (!this.on) return null;
    if (k === 'master' && !this.master) {
      if (!this.granted) { let st = await call('notify.request', {}, 0).catch(() => null); if (st) this.st = st; if (!this.granted) { call('notify.openSettings', {}, 3000).catch(() => {}); return 'blocked'; } }
      const st = await call('notify.settings', { master: true }, 5000).catch(() => null); if (st) this.st = st; return 'on';
    }
    const v = k === 'master' ? false : !this.setting(k);
    const st = await call('notify.settings', { [k]: v }, 5000).catch(() => null); if (st) this.st = st; return v ? 'on' : 'off';
  },
  take() { const o = this.wantOpen; this.wantOpen = null; return o; },
  debug(args) { if (!this.on) return Promise.resolve(null); if (args.test) this.testing = true; return call('notify.debug', args, 5000).then((d) => { this.st = d; return d; }).catch((e) => ({ error: e.code || e.message })); },
};
