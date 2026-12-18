// DevScreen({ platform }, { back(), jump(levelId), shop() }): the developer tools. Only opened in developer builds
// (Platform.dev.on: the Android 'internal' flavour, or localhost with ?dev=1); the title shows no entry otherwise.
// Pages: STATUS (ads, consent, store, the interstitial's reason), ADS (load and show test ads, caps, counters),
// STORE (restore, simulated ownership kept apart from Google Play), PROGRESS (unlock wardens, acts, colours, mastery,
// jump to any area), NOTIFY (local notifications: short timers, staged alerts, quiet hours now, the schedule), SAVE (what is stored, sizes, log to the console). Nothing here can make Google Play grant a
// purchase: simulated ownership is a developer-only overlay that every other build ignores.
import { Screen, PAL, button, fit, lines } from './kit.js';
import { HERO_ORDER } from '../game/heroes.js';
import { liveProducts } from '../platform/catalog.js';
import { CHALLENGES } from '../game/challenges.js';

const PAGES = ['STATUS', 'ADS', 'STORE', 'PROGRESS', 'NOTIFY', 'SAVE'];
const AREAS = ['gate', 'market', 'docks', 'nave', 'undercroft', 'foundry', 'heights', 'belfry', 'frostmarch', 'ashdunes', 'catacombs', 'abyss', 'marsh', 'spire', 'empyrean', 'halo', 'cradle', 'throne'];

export class DevScreen extends Screen {
  onOpen() { this.page = 0; this.area = 0; this.msg = ''; this.msgT = 9; }
  get P() { return this.data.platform; }
  say(m) { this.msg = m; this.msgT = 0; console.log('[dev] ' + m); }
  onBack() { this.call('back'); }
  nt(args, word) { const N = this.P.notify; if (!N || !N.on) { this.say('notifications: Android only'); return; } N.debug(args).then((d) => this.say((d && d.error) ? 'notify: ' + d.error : word)); }
  onUpdate(dt) { this.msgT += dt; }
  onTap(id) {
    const P = this.P, A = P.ads, S = P.store, g = this.game, m = g.meta;
    if (id.startsWith('page:')) { this.page = +id.slice(5); return; }
    if (id === 'back') { this.call('back'); return; }
    const act = {
      'ads.loadR': () => { A.preload('rewarded'); this.say('loading a rewarded ad'); },
      'ads.loadI': () => { A.preload('interstitial'); this.say('loading an interstitial'); },
      'ads.showR': () => A.showRewarded('dev').then((r) => this.say('rewarded: ' + (r.ok ? 'REWARD EARNED' : 'no reward (' + r.reason + ')'))),
      'ads.showI': () => A.show('interstitial', 'dev').then((r) => this.say('interstitial: ' + (r.ok ? 'shown' : r.reason))),
      'ads.due': () => { const d = A.interstitialCheck(); this.say('interstitial due at run end: ' + d.due + ' (' + d.why + ')'); },
      'ads.caps': () => { P.dev.ignoreCaps = !P.dev.ignoreCaps; P.dev.persist(); this.say('ignore interstitial caps: ' + P.dev.ignoreCaps); },
      'ads.reset': () => { A.resetCounters(); this.say('ad counters reset'); },
      'ads.offline': () => { P.dev.pretendOffline = !P.dev.pretendOffline; P.dev.persist(); this.say('pretend offline: ' + P.dev.pretendOffline); },
      'ads.privacy': () => P.showPrivacyOptions().then(() => this.say('privacy options closed')),
      'st.restore': () => S.restore().then((r) => this.say('restore: ' + (r.ok ? 'owned ' + (r.owned.join(', ') || 'nothing') : r.code))),
      'st.connect': () => S.connect().then(() => this.say('store: ' + S.state + ', prices ' + Object.keys(S.prices).length)),
      'st.clear': () => { P.dev.clearSim(); S.changed(); this.say('simulated ownership cleared'); },
      // notifications: test alerts replace the game's own until REAL PLAN; leave the app (home, lock) after setting one
      'nt.fast': () => this.nt({ fast: !(P.notify.st && P.notify.st.settings && P.notify.st.settings.fast) }, 'fast timers (12 h -> 12 s)'),
      'nt.quiet': () => { this.quietNow = !this.quietNow; this.nt({ quietNow: this.quietNow }, 'quiet hours: ' + (this.quietNow ? 'now for 2 minutes' : '21:00-09:00')); },
      'nt.one': () => this.nt({ test: [{ key: 'one', in: 15, title: 'The Tolling (test)', body: 'A test alert: tap it to land on THE TOLLING.', open: 'daily' }] }, 'one alert in 15 s: leave the app'),
      'nt.two': () => this.nt({ test: [{ key: 'low', priority: 1, in: 15, title: 'Bellmourn (test, lesser)', body: 'The lesser alert: it should wait a cooldown.', open: 'cont' }, { key: 'high', priority: 2, in: 15, title: 'The Tolling (test, better)', body: 'The better alert: it should go first.', open: 'daily' }] }, 'two alerts at once in 15 s: only the better one goes'),
      'nt.stale': () => this.nt({ test: [{ key: 'stale', in: 15, for: 30, title: 'Stale (test)', body: 'You should not see this if quiet hours held it past 45 s.', open: 'daily' }] }, 'an alert true for 30 s only, in 15 s'),
      'nt.reset': () => this.nt({ reset: true }, 'history and "asked" cleared'),
      'nt.real': () => { P.notify.testing = false; P.notify.lastPlan = null; g.planReminders(); P.notify.refresh(); this.say('the game\'s own alerts are back'); },
      'nt.ask': () => { delete m.notify; g.persistMeta(); this.say('the summary offer will show again'); },
      'pr.wardens': () => { m.unlocked = HERO_ORDER.slice(); g.persistMeta(); this.say('every warden unlocked'); },
      'pr.acts': () => { m.allActs = !m.allActs; g.persistMeta(); this.say('every act open: ' + !!m.allActs); },
      'pr.colours': () => { m.done = [...new Set([...(m.done || []), ...CHALLENGES.filter((c) => c.reward && c.reward.colour).map((c) => c.id)])]; g.persistMeta(); this.say('every challenge colour earned'); },
      'pr.mastery': () => { for (const h of HERO_ORDER) { const x = m.mastery[h] = m.mastery[h] || { xp: 0, level: 0, talents: [] }; x.xp = (x.xp | 0) + 2500; } g.persistMeta(); this.say('+2500 mastery xp for every warden'); },
      'pr.area': () => { this.area = (this.area + 1) % AREAS.length; },
      'pr.jump': () => this.call('jump', AREAS[this.area]),
      'pr.boss': () => this.call('jump', AREAS[this.area], true),
      'sv.log': () => { const out = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); out[k] = localStorage.getItem(k); } console.log('[dev] save data', out); this.say('save data logged to the console (chrome://inspect)'); },
      'sv.wipe': () => { if (this.wipeArm && this.t - this.wipeArm < 3) { try { localStorage.clear(); } catch (e) { /* */ } this.say('all local data erased: reload the game'); location.reload(); } else { this.wipeArm = this.t; this.say('tap again within 3 s to erase ALL local save data'); } },
    }[id];
    if (id.startsWith('sim:')) { P.dev.toggleSim(id.slice(4)); S.changed(); this.say('simulated ' + id.slice(4) + ': ' + P.dev.sim.includes(id.slice(4))); return; }
    if (act) act();
  }
  render(ui) {
    const W = ui.w, H = ui.h, B = this.box(ui); ui.rect(0, 0, W, H, 'rgba(4,5,8,0.92)');
    const P = this.P, A = P.ads, S = P.store, g = this.game;
    ui.text('DEVELOPER TOOLS', B.L, B.T, { color: PAL.bad }); ui.text(P.mode.toUpperCase() + (A.testMode ? '  TEST ADS' : '  LIVE ADS'), B.R, B.T, { align: 'right', color: A.testMode ? PAL.ok : PAL.bad, shadow: false });
    let x = B.L; PAGES.forEach((p, i) => { const w = ui.measure(p) + 12; const st = this.hit('page:' + i, x, B.T + 10, w, 14); button(ui, { x, y: B.T + 10, w, h: 14 }, p, st, { primary: i === this.page }); x += w + 3; });
    const y0 = B.T + 30; const lineAt = (s, i, col) => ui.text(fit(ui, s, W - B.L - 8), B.L, y0 + i * 9, { color: col || PAL.soft, shadow: false });
    const btns = (list) => { const cw = Math.floor((B.R - B.L - 8) / 3); list.forEach(([id, label], i) => { const bx = B.L + (i % 3) * (cw + 4), by = y0 + Math.floor(i / 3) * 18; const st = this.hit(id, bx, by, cw, 16); button(ui, { x: bx, y: by, w: cw, h: 16 }, label, st); }); return y0 + Math.ceil(list.length / 3) * 18 + 4; };
    const pg = PAGES[this.page];
    if (pg === 'STATUS') {
      const info = P.info || {}; const due = A.interstitialCheck(); const L = [
        'BUILD ' + (info.versionName || 'web') + ' (' + (info.versionCode || '-') + ')  ' + (info.flavor || '') + '  ' + (info.package || ''),
        'ADS: SDK ' + ((info.ads && info.ads.sdk) || '-') + '  CAN REQUEST ' + A.canRequest + '  REWARDED ' + A.state.rewarded + '  INTERSTITIAL ' + A.state.interstitial,
        'LAST AD ERROR: ' + (A.lastError ? A.lastError.where + ' ' + A.lastError.code + ' ' + (A.lastError.message || '') : 'none'),
        'CONSENT: ' + (P.consent.status || '-') + '  CAN REQUEST ADS ' + !!P.consent.canRequestAds + '  PRIVACY OPTIONS ' + (P.consent.privacyRequired ? 'REQUIRED' : 'NOT REQUIRED'),
        'STORE: ' + (S.state || '-') + '  BILLING ' + ((info.billing && info.billing.library) || '-') + '  PRICES ' + Object.keys(S.prices).length + '  MISSING ' + (S.unfetched.join(',') || 'none'),
        'OWNED (PLAY): ' + (S.owned.join(', ') || 'nothing') + '  PENDING: ' + (S.pending.join(', ') || 'none'),
        'SIMULATED (DEV ONLY): ' + (P.dev.sim.join(', ') || 'nothing'),
        'LAST STORE ERROR: ' + (S.lastError ? S.lastError.where + ' ' + S.lastError.code + ' ' + (S.lastError.message || '') : 'none'),
        'INTERSTITIAL AT RUN END: ' + (due.due ? 'YES' : 'NO') + ' (' + due.why + ')  RUNS SINCE ' + (A.counters.runsSince | 0) + '  SHOWN ' + (A.counters.shown | 0),
        'PRETEND OFFLINE ' + P.dev.pretendOffline + '  IGNORE CAPS ' + P.dev.ignoreCaps + '  NO-ADS OWNED ' + S.owns('noAds'),
        'RUNS ' + (g.meta.runs | 0) + '  WARDENS ' + (g.meta.unlocked || []).length + '/' + HERO_ORDER.length + '  ALL ACTS ' + !!g.meta.allActs + '  FPS ' + Math.round((globalThis.BM && BM.fps) || 0),
      ]; let row = 0; for (const s0 of L) for (const l of lines(ui, s0, W - B.L * 2 - 4, 2)) { ui.text(l, B.L, y0 + row * 9, { color: PAL.soft, shadow: false }); row++; }
    }
    if (pg === 'ADS') { const yb = btns([['ads.loadR', 'LOAD REWARD'], ['ads.showR', 'SHOW REWARD'], ['ads.due', 'AD DUE?'], ['ads.loadI', 'LOAD INTER.'], ['ads.showI', 'SHOW INTER.'], ['ads.caps', 'CAPS OFF: ' + (P.dev.ignoreCaps ? 'ON' : 'OFF')], ['ads.reset', 'RESET COUNTS'], ['ads.offline', 'OFFLINE: ' + (P.dev.pretendOffline ? 'ON' : 'OFF')], ['ads.privacy', 'PRIVACY FORM']]);
      lineAt('REWARDED ' + A.state.rewarded + '   INTERSTITIAL ' + A.state.interstitial + '   CAN REQUEST ' + A.canRequest, (yb - y0) / 9 + 0.5); }
    if (pg === 'STORE') {
      const yb = btns([['st.connect', 'RELOAD PRICES'], ['st.restore', 'RESTORE'], ['st.clear', 'CLEAR SIM']]);
      ui.text('SIMULATED OWNERSHIP: THIS DEVICE, DEVELOPER BUILDS ONLY, NEVER SENT TO PLAY', B.L, yb, { color: PAL.bad, shadow: false });
      const cw = Math.floor((B.R - B.L - 8) / 3); liveProducts().forEach((p, i) => { const bx = B.L + (i % 3) * (cw + 4), by = yb + 10 + Math.floor(i / 3) * 16; const on = P.dev.sim.includes(p.id); const st = this.hit('sim:' + p.id, bx, by, cw, 14); button(ui, { x: bx, y: by, w: cw, h: 14 }, (on ? '[X] ' : '[ ] ') + p.id, st, { primary: on }); });
    }
    if (pg === 'PROGRESS') { const yb = btns([['pr.wardens', 'ALL WARDENS'], ['pr.acts', 'ALL ACTS: ' + (g.meta.allActs ? 'ON' : 'OFF')], ['pr.colours', 'ALL COLOURS'], ['pr.mastery', '+2500 MASTERY'], ['pr.area', 'AREA: ' + AREAS[this.area].toUpperCase()], ['pr.jump', 'PLAY AREA'], ['pr.boss', 'BOSS FIGHT']]);
      lines(ui, 'PLAY THAT AREA RELOADS THE GAME STRAIGHT INTO IT (A FRESH TEST RUN, INVULNERABLE). THE TITLE COMES BACK WITH A RELOAD.', B.R - B.L, 3).forEach((l, i) => ui.text(l, B.L, yb + i * 9, { color: PAL.dim, shadow: false })); }
    if (pg === 'NOTIFY') { const Nt = P.notify || {}; const st = Nt.st || {}; const se = st.settings || {}; const h = st.history || {}; const tm = (x) => x ? new Date(x).toTimeString().slice(0, 8) + ' ' + new Date(x).toDateString().slice(4, 10) : '-';
      const yb = btns([['nt.fast', 'FAST: ' + (se.fast ? 'ON' : 'OFF')], ['nt.quiet', 'QUIET NOW: ' + (this.quietNow ? 'ON' : 'OFF')], ['nt.one', 'ALERT IN 15 S'], ['nt.two', 'TWO AT ONCE'], ['nt.stale', 'STALE ALERT'], ['nt.reset', 'RESET HISTORY'], ['nt.real', 'REAL PLAN'], ['nt.ask', 'OFFER AGAIN']]);
      [ 'PERMISSION ' + (st.permission || (Nt.on ? '...' : 'ANDROID ONLY')) + '  SDK ' + (st.sdk || '-') + '  MASTER ' + !!se.master + '  PLAY ' + !!se.play + '  PROGRESS ' + !!se.progress + '  QUIET ' + (se.quietFrom != null ? Math.floor(se.quietFrom / 60) + ':' + String(se.quietFrom % 60).padStart(2, '0') + '-' + Math.floor(se.quietTo / 60) + ':' + String(se.quietTo % 60).padStart(2, '0') : '-'),
        'SENT ' + ((h.fired || []).map(tm).join(', ') || 'none') + '  UNANSWERED REMINDERS ' + (h.playUnanswered | 0),
        'NEXT (IF THE GAME LEFT NOW) ' + (st.next ? st.next.key + ' AT ' + tm(st.next.at) : 'nothing') + (Nt.testing ? '  (TEST ALERTS)' : ''),
        'SET IT, THEN LEAVE THE APP (HOME OR LOCK THE SCREEN): NOTHING GOES OUT WHILE THE GAME IS OPEN.' ].forEach((l, i) => lines(ui, l, B.R - B.L, 2).forEach((x, j) => ui.text(x, B.L, yb + (i * 2 + j) * 9, { color: i === 3 ? PAL.dim : PAL.soft, shadow: false }))); }
    if (pg === 'SAVE') {
      const keys = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); keys.push(k + '  ' + (localStorage.getItem(k) || '').length + ' B'); } } catch (e) { keys.push('storage unavailable'); }
      keys.slice(0, 8).forEach((s, i) => lineAt(s, i)); const by = y0 + 8 * 9 + 4; const cw = 120;
      let st = this.hit('sv.log', B.L, by, cw, 16); button(ui, { x: B.L, y: by, w: cw, h: 16 }, 'LOG SAVE DATA', st);
      st = this.hit('sv.wipe', B.L + cw + 6, by, cw, 16); button(ui, { x: B.L + cw + 6, y: by, w: cw, h: 16 }, 'ERASE ALL DATA', st, { danger: true });
    }
    if (this.msg && this.msgT < 6) ui.text(fit(ui, this.msg, W - B.L - 70), B.L, B.B - 6, { color: PAL.goldHi, shadow: false });
    const st = this.hit('back', B.R - 56, B.B - 16, 56, 16); button(ui, { x: B.R - 56, y: B.B - 16, w: 56, h: 16 }, 'BACK', st);
  }
}
