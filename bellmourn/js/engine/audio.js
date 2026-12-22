// All sound is synthesised in WebAudio: rain and thunder, steel, bells, and a slow organ-and-choir
// score with drums that come in when a fight starts, and the Haven's quiet organ by the fire. No audio files.

// the acts' colours (PROPOSAL): shift in semitones from D minor, the bell's register, how often it tolls in the
// quiet, a tempo nudge, glass (a high bell colour in the quiet), lead (the theme's register), prog (its own chords)
const MINOR = [[146.8, 174.6, 220], [116.5, 146.8, 174.6], [98, 116.5, 146.8], [110, 138.6, 164.8]];
const PALETTES = {
  1: { shift: 0, bell: 1, bellEvery: 32, tempo: 0, lead: 1 },                                 // the city: D minor, the great bell
  2: { shift: -2, bell: 1.5, bellEvery: 24, tempo: -4, glass: true, lead: 1 },                // the frost and the dunes: C minor, colder, higher bells
  3: { shift: 3, bell: 2, bellEvery: 16, tempo: 4, glass: true, lead: 2, prog: [[146.8, 185, 220], [130.8, 164.8, 196], [110, 138.6, 164.8], [123.5, 146.8, 185]] }, // heaven: F, Lydian-bright
  4: { shift: -5, bell: 0.75, bellEvery: 40, tempo: -6, lead: 1 },                            // the drowned deep: A minor, low and slow
  5: { shift: 1, bell: 1.25, bellEvery: 20, tempo: 6, glass: true, lead: 2 },                 // the machine heaven: Eb minor, restless
  6: { shift: -1, bell: 0.5, bellEvery: 48, tempo: -2, lead: 1, prog: [[146.8, 174.6, 207.7], [138.6, 164.8, 207.7], [116.5, 146.8, 174.6], [110, 138.6, 164.8]] }, // the unmade: Phrygian, the lowest bell
  // the Cathedral of the First Name: G minor, a pendulum's tick under everything, the Shepherd's three notes for a theme
  8: { shift: 5, bell: 1, bellEvery: 16, tempo: -8, glass: true, lead: 1, tick: true, theme: [3, null, 2, null, 0, null, null, null, 3, null, 2, null, 1, null, 0, null], prog: [[146.8, 174.6, 220], [138.6, 174.6, 207.7], [116.5, 146.8, 174.6], [110, 138.6, 164.8]] },
  7: { shift: -3, bell: 1.25, bellEvery: 12, tempo: 2, glass: true, lead: 2 },                 // the drowned carillon: B minor, bells everywhere
};
// the Bellmourn theme: degrees of the chord (0-2 low, 3-5 an octave up), null a rest; a bell figure that falls
const THEME = [5, 4, 3, null, 4, 2, 1, null, 3, 2, 0, null, 1, null, 0, null];

export class Sound {
  constructor() { this.ctx = null; this.on = true; this.musicVol = 0.55; this.mode = 'none'; this.nextBeat = 0; this.beat = 0; this.chordT = 0; }

  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    const c = this.ctx = new AC();
    try { const b = c.createBuffer(1, 1, 22050); const s = c.createBufferSource(); s.buffer = b; s.connect(c.destination); s.start(0); } catch (e) { /* ignore */ }
    this.master = c.createGain(); this.master.gain.value = this.on ? 0.8 : 0; this.master.connect(c.destination);
    // a gentle room for everything
    this.verb = c.createConvolver(); this.verb.buffer = this._impulse(2.4); const vg = c.createGain(); vg.gain.value = 0.32; this.verb.connect(vg); vg.connect(this.master);
    this.sfx = c.createGain(); this.sfx.gain.value = 0.9; this.sfx.connect(this.master);
    this.sfxVerb = c.createGain(); this.sfxVerb.gain.value = 0.3; this.sfx.connect(this.sfxVerb); this.sfxVerb.connect(this.verb);
    this.mus = c.createGain(); this.mus.gain.value = this.musicVol; this.mus.connect(this.master); const mv = c.createGain(); mv.gain.value = 0.6; this.mus.connect(mv); mv.connect(this.verb);
    this.amb = c.createGain(); this.amb.gain.value = 0.5; this.amb.connect(this.master);
    this.noise = this._noise(2);
    this._rain();
    this.nextBeat = c.currentTime + 0.1;
    if (this.mode === 'haven') this._haven(true);
  }

  setEnabled(on) { this.on = on; if (this.master) this.master.gain.setTargetAtTime(on ? 0.8 : 0, this.ctx.currentTime, 0.05); }
  setMusicVol(v) { this.musicVol = v; if (this.mus) this.mus.gain.setTargetAtTime(v, this.ctx.currentTime, 0.1); }

  _noise(sec) { const c = this.ctx; const b = c.createBuffer(1, c.sampleRate * sec, c.sampleRate); const d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; }
  _impulse(sec) { const c = this.ctx; const n = c.sampleRate * sec; const b = c.createBuffer(2, n, c.sampleRate); for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 3); } return b; }

  _rain() {
    const c = this.ctx; const src = c.createBufferSource(); src.buffer = this.noise; src.loop = true;
    const hp = c.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 500;
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = this.mode === 'haven' ? 900 : 7000; this.rainLP = lp;
    this.rainGain = c.createGain(); this.rainGain.gain.value = 0.11;
    src.connect(hp); hp.connect(lp); lp.connect(this.rainGain); this.rainGain.connect(this.amb);
    const src2 = c.createBufferSource(); src2.buffer = this.noise; src2.loop = true; src2.playbackRate.value = 0.5;
    const lp2 = c.createBiquadFilter(); lp2.type = 'lowpass'; lp2.frequency.value = 260; const g2 = c.createGain(); g2.gain.value = 0.12;
    src2.connect(lp2); lp2.connect(g2); g2.connect(this.rainGain);
    src.start(); src2.start();
  }
  setRain(k) { if (this.rainGain) this.rainGain.gain.setTargetAtTime(0.11 * k, this.ctx.currentTime, 0.8); }

  // ---------------------------------------------------------------- building blocks
  _env(g, t, a, peak, d, end = 0.0001) { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(end, t + a + d); }
  _osc(type, f0, f1, t, dur, peak, dest, a = 0.005) {
    const c = this.ctx; const o = c.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(Math.max(1, f1), t + dur);
    const g = c.createGain(); this._env(g, t, a, peak, dur); o.connect(g); g.connect(dest || this.sfx); o.start(t); o.stop(t + a + dur + 0.05); return o;
  }
  _nz(t, dur, peak, type, f0, f1, q = 1, dest, a = 0.005, rate = 1) {
    const c = this.ctx; const s = c.createBufferSource(); s.buffer = this.noise; s.playbackRate.value = rate;
    const f = c.createBiquadFilter(); f.type = type; f.frequency.setValueAtTime(f0, t); if (f1 !== f0) f.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); f.Q.value = q;
    const g = c.createGain(); this._env(g, t, a, peak, dur); s.connect(f); f.connect(g); g.connect(dest || this.sfx); s.start(t, Math.random() * 1.5); s.stop(t + a + dur + 0.05);
  }
  bell(t, f, dur = 4, peak = 0.25, dest) {
    const parts = [[0.5, 1], [1, 0.8], [1.19, 0.55], [1.5, 0.4], [2, 0.35], [2.51, 0.25], [2.66, 0.2], [3.01, 0.15], [4.17, 0.1], [5.43, 0.07]];
    for (const [r, a] of parts) this._osc('sine', f * r, f * r, t, dur * (1.2 - r * 0.15), peak * a, dest || this.sfx, 0.002);
  }

  // ---------------------------------------------------------------- sound effects
  play(name, o = {}) {
    if (!this.ctx || !this.on) return; const t = this.ctx.currentTime + (o.delay || 0); const v = o.vol ?? 1;
    switch (name) {
      case 'swing': this._nz(t, 0.14, 0.35 * v, 'bandpass', 2600 + Math.random() * 500, 600, 1.4); break;
      case 'swingHeavy': this._nz(t, 0.26, 0.45 * v, 'bandpass', 1400, 280, 1.2); this._osc('sine', 180, 60, t, 0.25, 0.12 * v); break;
      case 'hit': this._nz(t, 0.09, 0.5 * v, 'lowpass', 2400, 500, 0.8); this._osc('sine', 150, 50, t, 0.14, 0.45 * v); this._nz(t, 0.05, 0.25 * v, 'highpass', 4000, 3000, 1); break;
      case 'hitHeavy': this._nz(t, 0.18, 0.6 * v, 'lowpass', 1800, 200, 0.8); this._osc('sine', 110, 35, t, 0.3, 0.6 * v); this._osc('square', 80, 40, t, 0.12, 0.08 * v); break;
      case 'clang': { const b = 900 + Math.random() * 200; for (const [r, a] of [[1, 0.25], [1.51, 0.2], [2.13, 0.15], [2.76, 0.12], [3.6, 0.08]]) this._osc('sine', b * r, b * r * 0.995, t, 0.45, a * v, this.sfx, 0.001); this._nz(t, 0.05, 0.4 * v, 'highpass', 5000, 3000, 1); break; }
      case 'parry': this.play('clang', { vol: 1.3 }); this._osc('triangle', 1800, 2400, t, 0.3, 0.08); this._nz(t, 0.4, 0.15, 'bandpass', 6000, 9000, 4, null, 0.01); break;
      case 'block': this.play('clang', { vol: 0.7 }); this._osc('sine', 200, 120, t, 0.1, 0.2); break;
      case 'dash': this._nz(t, 0.2, 0.22 * v, 'bandpass', 500, 2800, 1.5, null, 0.02); break;
      case 'step': this._nz(t, 0.035, 0.05 * v, 'highpass', 2500 + Math.random() * 1500, 2000, 1); break;
      case 'tele': this._osc('sawtooth', 300, 240, t, 0.1, 0.035 * v); this._nz(t, 0.18, 0.08 * v, 'bandpass', 3500, 5500, 6); break;
      case 'foeDie': this._osc('sawtooth', 160, 60, t, 0.5, 0.08 * v); this._nz(t, 0.4, 0.15 * v, 'lowpass', 900, 200, 0.7); break;
      case 'heroHurt': this._osc('sine', 120, 45, t, 0.22, 0.5); this._nz(t, 0.18, 0.3, 'lowpass', 1200, 300, 0.8); this._osc('sawtooth', 90, 70, t, 0.15, 0.06); break;
      case 'heal': { // a warm rising chime: a low swell, four bell notes climbing a major chord, a shimmer on top
        this._osc('triangle', 293.7, 293.7, t, 0.9, 0.05 * v, this.sfx, 0.18); this._osc('sine', 440, 440, t + 0.05, 0.85, 0.04 * v, this.sfx, 0.2);
        [587.3, 740, 880, 1174.7].forEach((f, i) => { this.bell(t + i * 0.075, f, 1.5, 0.045 * v); this._osc('sine', f * 2, f * 2, t + i * 0.075, 0.5, 0.02 * v, this.sfx, 0.004); });
        this._nz(t + 0.05, 0.9, 0.07 * v, 'bandpass', 1800, 7000, 3, null, 0.25);
        break;
      }
      case 'drink': { // the cork comes out, then two gulps (timed to the 'heal' clip: lips at 0.4 s, heal at 0.5 s)
        const c0 = t + 0.2; this._nz(c0, 0.03, 0.4 * v, 'bandpass', 1400, 900, 3); this._osc('sine', 950, 380, c0, 0.04, 0.22 * v, this.sfx, 0.001); this._nz(c0 + 0.03, 0.12, 0.05 * v, 'highpass', 3000, 6000, 1);
        for (const g of [t + 0.42, t + 0.6]) { this._osc('sine', 230, 110, g, 0.09, 0.32 * v, this.sfx, 0.004); this._nz(g, 0.08, 0.16 * v, 'bandpass', 650, 260, 5, null, 0.004); this._osc('sine', 520, 860, g + 0.035, 0.04, 0.06 * v, this.sfx, 0.002); }
        this._nz(t + 0.36, 0.35, 0.05 * v, 'bandpass', 900, 500, 2, null, 0.05); // liquid
        break;
      }
      case 'upgrade': { // a bright bell strike and a whoosh of embers
        this.bell(t, 784, 3.2, 0.14 * v); this.bell(t + 0.01, 1568, 1.4, 0.04 * v); this._osc('sine', 196, 196, t, 1.2, 0.08 * v, this.sfx, 0.004);
        this._nz(t, 0.75, 0.22 * v, 'bandpass', 260, 3800, 1.1, null, 0.18);
        for (let i = 0; i < 9; i++) { const d = t + 0.08 + Math.random() * 0.7; this._nz(d, 0.018, 0.12 * v, 'highpass', 4500, 3500, 1, null, 0.001); if (i % 3 === 0) this._osc('sine', 1800 + Math.random() * 900, 2800, d, 0.06, 0.025 * v, this.sfx, 0.002); }
        break;
      }
      case 'equip': { // a metallic clink, then a softer one, and a little leather
        for (const [d, b, a] of [[0, 2300, 1], [0.075, 3100, 0.55]]) { for (const [r, p] of [[1, 0.12], [1.47, 0.09], [2.09, 0.06], [2.9, 0.04]]) this._osc('sine', b * r, b * r * 0.998, t + d, 0.22, p * a * v, this.sfx, 0.001); this._nz(t + d, 0.02, 0.18 * a * v, 'highpass', 6000, 5000, 1, null, 0.001); }
        this._nz(t + 0.02, 0.12, 0.08 * v, 'bandpass', 1400, 700, 1.2, null, 0.01);
        break;
      }
      case 'lamp': this._nz(t, 0.5, 0.3, 'lowpass', 200, 2400, 1, null, 0.05); this.bell(t + 0.1, 660, 2.2, 0.08); break;
      case 'gate': { const c = this.ctx; const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(70, t); const lfo = c.createOscillator(); lfo.frequency.value = 9; const lg = c.createGain(); lg.gain.value = 18; lfo.connect(lg); lg.connect(o.frequency); const f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 700; f.Q.value = 3; const g = c.createGain(); this._env(g, t, 0.08, 0.06, 0.8); o.connect(f); f.connect(g); g.connect(this.sfx); o.start(t); lfo.start(t); o.stop(t + 1); lfo.stop(t + 1); this._nz(t + 0.85, 0.2, 0.35, 'lowpass', 1500, 200, 0.8); this._osc('sine', 140, 60, t + 0.85, 0.25, 0.3); break; }
      case 'bigBell': this.bell(t, 196, 7, 0.32); this.bell(t, 98, 8, 0.2); break;
      case 'toll': this.bell(t, o.f || 147, 5, 0.18 * v); break;
      case 'special': this._nz(t, 0.6, 0.3, 'bandpass', 300, 4000, 1.2, null, 0.3); this._choir(t, [146.8, 220, 293.7, 349.2], 1.8, 0.05); this.bell(t + 0.3, 392, 3, 0.12); break;
      case 'slashA': this._nz(t, 0.08, 0.3 * v, 'bandpass', 3800, 1200, 2); break;
      case 'thunder': this._nz(t, 2.8 * (o.big ? 1.3 : 1), 0.5 * v, 'lowpass', 500, 60, 0.7, this.amb, 0.04, 0.6); this._nz(t + 0.1, 1.6, 0.25 * v, 'lowpass', 220, 50, 1, this.amb, 0.3, 0.4); break;
      case 'orb': this._osc('sine', 520, 260, t, 0.3, 0.12 * v); this._nz(t, 0.25, 0.1 * v, 'bandpass', 900, 400, 2); break;
      case 'bolt': this._nz(t, 0.08, 0.4 * v, 'bandpass', 1800, 900, 2); this._osc('square', 300, 80, t, 0.05, 0.06 * v); break;
      case 'boom': this._osc('sine', 70, 28, t, 0.7, 0.7 * v); this._nz(t, 0.6, 0.45 * v, 'lowpass', 700, 60, 0.8); break;
      case 'perfect': this._nz(t, 0.35, 0.2, 'bandpass', 4000, 600, 2, null, 0.25); this._osc('sine', 2400, 3200, t, 0.6, 0.05); break;
      case 'kill': this._nz(t, 0.12, 0.35 * v, 'bandpass', 5000, 1500, 2); this._osc('sine', 90, 40, t + 0.03, 0.3, 0.35 * v); break;
      case 'ember': this._osc('sine', 1800 + Math.random() * 600, 2600, t, 0.08, 0.03 * v); break;
      case 'ui': this._osc('square', 660, 660, t, 0.03, 0.04); break;
      case 'uiOk': this._osc('square', 660, 990, t, 0.08, 0.05); this.bell(t, 880, 0.8, 0.04); break;
      case 'rise': this._nz(t, 0.8, 0.12 * v, 'lowpass', 120, 600, 1, null, 0.3); this._osc('sawtooth', 55, 80, t, 0.8, 0.04 * v, this.sfx, 0.3); break;
      case 'roar': this._osc('sawtooth', 90, 55, t, 1.2, 0.16, this.sfx, 0.1); this._osc('sawtooth', 93, 52, t, 1.2, 0.12, this.sfx, 0.1); this._nz(t, 1.2, 0.3, 'bandpass', 500, 250, 1.5, null, 0.1); break;
      case 'fire': this._nz(t, 0.6, 0.18 * v, 'bandpass', 600, 1400, 0.8, null, 0.05); break;
      case 'splash': this._nz(t, 0.4, 0.25 * v, 'bandpass', 1200, 400, 1, null, 0.01); break;
      case 'vanish': this._nz(t, 0.6, 0.2, 'highpass', 6000, 1000, 1, null, 0.2); break;
      // the First Shepherd (fx_register.js). His sign is three notes of a crook-bell going down like steps: G, E flat, D
      case 'shepherd': [[392, 0], [311.1, 0.42], [293.7, 0.84]].forEach(([f, d], i) => { this.bell(t + d, f, 3.2, (0.13 + (i === 2 ? 0.05 : 0)) * v); this._osc('triangle', f / 2, f / 2, t + d, 0.7, 0.06 * v, this.sfx, 0.02); }); break;
      case 'pen': for (let i = 0; i < 4; i++) this._nz(t + i * 0.07 + Math.random() * 0.02, 0.045, 0.16 * v, 'bandpass', 3200 + Math.random() * 1500, 2200, 5, null, 0.004); break;
      case 'nameWrite': for (let i = 0; i < 7; i++) this._nz(t + i * 0.075, 0.05, 0.15 * v, 'bandpass', 2600 + i * 260, 2000, 5, null, 0.004); this.bell(t + 0.5, 587.3, 2.2, 0.08 * v); break;
      case 'nameBait': for (let i = 0; i < 5; i++) this._nz(t + i * 0.05, 0.05, 0.17 * v, 'bandpass', 2400 - i * 200, 1500, 5, null, 0.004); this.bell(t + 0.25, 554.4, 1.4, 0.08 * v); this.bell(t + 0.25, 587.3, 1.4, 0.07 * v); break;
      case 'judge': this.bell(t, 98, 5, 0.3 * v); this.bell(t, 147, 4, 0.12 * v); this._nz(t + 0.1, 1.5, 0.28 * v, 'bandpass', 380, 1500, 1.1, null, 0.35); break;
      case 'kept': this.bell(t, 293.7, 2, 0.13 * v); this._osc('sine', 220, 146.8, t, 0.7, 0.12 * v, this.sfx, 0.01); this._nz(t, 0.4, 0.07 * v, 'lowpass', 900, 200, 0.8); break;
      case 'refused': this._nz(t, 0.12, 0.5 * v, 'highpass', 3000, 1600, 1, null, 0.002); this._osc('square', 220, 90, t, 0.12, 0.07 * v); [440, 587.3, 880].forEach((f, i) => this.bell(t + 0.04 + i * 0.06, f, 1.8, 0.1 * v)); break;
      case 'rowClose': this._nz(t, 1.5, 0.13 * v, 'bandpass', 700, 2600, 2.4, null, 0.4); for (let i = 0; i < 9; i++) this._nz(t + 0.1 + i * 0.16, 0.05, 0.07 * v, 'bandpass', 3000, 2300, 5, null, 0.004); this._osc('sine', 65, 58, t, 1.4, 0.12 * v, this.sfx, 0.3); break;
      case 'rowOpen': this._nz(t, 0.7, 0.16 * v, 'bandpass', 2600, 700, 1.6, null, 0.03); this.bell(t + 0.1, 784, 1.8, 0.05 * v); break;
      case 'freed': this._nz(t, 0.16, 0.4 * v, 'highpass', 2400, 1800, 1, null, 0.002); this._osc('sine', 150, 60, t, 0.2, 0.35 * v); this._choir(t + 0.05, [293.7, 370, 440], 1.7, 0.035 * v); this.bell(t + 0.08, 587.3, 2.4, 0.07 * v); break;
      case 'chainHaul': for (let i = 0; i < 8; i++) { const d = t + i * 0.1; this._osc('sine', 1300 + Math.random() * 500, 1200, d, 0.07, 0.06 * v, this.sfx, 0.001); this._nz(d, 0.04, 0.12 * v, 'highpass', 3000, 2500, 1, null, 0.001); } this._osc('sawtooth', 50, 42, t, 0.9, 0.04 * v, this.sfx, 0.1); break;
      case 'weightPass': this._nz(t, 0.85, 0.3 * v, 'lowpass', 160, 900, 1.2, null, 0.38); this._osc('sine', 48, 62, t, 0.85, 0.26 * v, this.sfx, 0.35); break;
      case 'maskSplit': this._nz(t, 0.1, 0.6 * v, 'highpass', 2600, 1500, 1, null, 0.001); for (let i = 0; i < 5; i++) this._nz(t + 0.15 + i * 0.13, 0.05, 0.3 * v, 'bandpass', 2400 + i * 300, 1500, 3, null, 0.001); this._choir(t + 0.3, [146.8, 155.6, 220, 311.1], 2.2, 0.06 * v); this._nz(t + 0.75, 0.5, 0.5 * v, 'lowpass', 900, 90, 0.8); break;
      case 'ribsRise': for (let i = 0; i < 9; i++) this._osc('sawtooth', 120 + i * 14, 90 + i * 12, t + i * 0.05, 0.1, 0.05 * v, this.sfx, 0.004); this._nz(t, 0.6, 0.3 * v, 'lowpass', 500, 180, 0.9, null, 0.05); break;
      case 'foldShut': for (let i = 0; i < 6; i++) this._nz(t + i * 0.012, 0.06, 0.4 * v, 'bandpass', 1500 + Math.random() * 1200, 700, 2.5, null, 0.001); this._osc('sine', 120, 40, t, 0.35, 0.6 * v); break;
      case 'death': this.bell(t, 110, 5, 0.15); this._choir(t, [110, 130.8, 164.8], 3, 0.04); break;
    }
  }

  _choir(t, notes, dur, peak, dest) {
    const c = this.ctx;
    for (const f of notes) for (const det of [-6, 0, 7]) {
      const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = det;
      const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 700; bp.Q.value = 1.6;
      const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1800;
      const g = c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + dur * 0.35); g.gain.linearRampToValueAtTime(0.0001, t + dur);
      o.connect(bp); bp.connect(lp); lp.connect(g); g.connect(dest || this.sfx); o.start(t); o.stop(t + dur + 0.1);
    }
  }

  // ---------------------------------------------------------------- music
  // modes: title, explore, combat, boss, dawn, haven, none; for the cutscenes: story (a hushed organ) and
  // song (the New Song: the dawn with a fuller choir and bells all round)
  setMusic(mode) {
    if (mode === this.mode) return; this.mode = mode; this.beat = 0; if (this.ctx) this.nextBeat = Math.max(this.nextBeat, this.ctx.currentTime + 0.05);
    this._haven(mode === 'haven');
  }
  // 1.2: each act has its own key and colour (PALETTES: a shift in semitones, a mode, the bell's register and
  // how often it tolls, a tempo nudge); the fights carry the Bellmourn theme, and two layers follow the fight:
  // intensity (foes close by: a quicker pulse, a high ostinato) and danger (low health: a heartbeat under it all)
  setPalette(act) { const P = PALETTES[act] || PALETTES[1]; if (this.pal === P) return; this.pal = P; this.k = Math.pow(2, P.shift / 12); }
  setIntensity(k, danger = 0) { this.inten = Math.max(0, Math.min(1, k)); this.danger = Math.max(0, Math.min(1, danger)); }
  // the Haven: under a roof the rain is muffled, and a fire burns (a crackling bed plus pops from update())
  _haven(on) {
    if (!this.ctx) return; const c = this.ctx, now = c.currentTime;
    if (this.rainLP) this.rainLP.frequency.setTargetAtTime(on ? 900 : 7000, now, 0.6);
    if (on && !this.fire) {
      const src = c.createBufferSource(); src.buffer = this.noise; src.loop = true; src.playbackRate.value = 0.7;
      const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 420; const bp = c.createBiquadFilter(); bp.type = 'peaking'; bp.frequency.value = 180; bp.gain.value = 6;
      const g = c.createGain(); g.gain.value = 0.0001; src.connect(lp); lp.connect(bp); bp.connect(g); g.connect(this.amb); src.start();
      this.fire = { src, g };
    }
    if (this.fire) this.fire.g.gain.setTargetAtTime(on ? 0.11 : 0.0001, now, on ? 0.8 : 0.4);
  }

  update() {
    if (!this.ctx || this.mode === 'none') return;
    const c = this.ctx; const ahead = c.currentTime + 0.25;
    if (this.mode === 'haven') { if (!this.fire) this._haven(true); return this._havenMusic(ahead); }
    const P = this.pal || PALETTES[1]; const K = this.k || 1; const I = this.inten || 0, Dg = this.danger || 0;
    const bpm = (this.mode === 'boss' ? 124 : (this.mode === 'combat' ? 104 + Math.round(I * 8) : 60)) + P.tempo; const spb = 60 / bpm / 2; // eighth notes
    const minor = (P.prog || MINOR).map((c) => c.map((f) => f * K)); // Dm Bb Gm A, moved to the act's key
    const major = [[146.8, 185, 220], [98, 123.5, 146.8], [123.5, 146.8, 185], [110, 138.6, 164.8]].map((c) => c.map((f) => f * K)); // D G Bm A
    while (this.nextBeat < ahead) {
      const t = this.nextBeat; const b = this.beat;
      const bright = this.mode === 'dawn' || this.mode === 'song'; const prog = bright ? major : minor;
      const barLen = this.mode === 'boss' || this.mode === 'combat' ? 16 : 8; // eighths per chord
      const chord = prog[Math.floor(b / barLen) % 4];
      if (b % barLen === 0) {
        // the organ pad
        const dur = barLen * spb;
        for (const f of chord) this._pad(t, f / 2, dur, this.mode === 'title' ? 0.03 : (this.mode === 'story' ? 0.018 : 0.025));
        this._pad(t, chord[0] / 4, dur, 0.03);
        if (this.mode === 'boss') this._choir(t, chord.map((f) => f * 2), dur, 0.012, this.mus);
        if (bright) this._choir(t, chord.map((f) => f * 2), dur, this.mode === 'song' ? 0.024 : 0.015, this.mus);
        if (this.mode === 'story' && Math.random() < 0.5) this._choir(t, [chord[2] * 2], dur, 0.006, this.mus);
      }
      if ((this.mode === 'explore' || this.mode === 'title') && b % P.bellEvery === 0) this.bell(t, 73.4 * 2 * K * P.bell, 6, 0.06, this.mus);
      if (this.mode === 'explore' && P.glass && b % 8 === 6 && Math.random() < 0.5) this.bell(t, chord[Math.floor(Math.random() * 3)] * 4, 2.5, 0.012, this.mus); // the act's high colour: glass, wind, choir
      // the theme over a fight: four bars of a falling bell figure each eight, in the chord's notes (THEME degrees)
      if ((this.mode === 'boss' || (this.mode === 'combat' && I > 0.35)) && Math.floor(b / 64) % 2 === 1 && b % 4 === 0) {
        const Th = P.theme || THEME; const deg = Th[(b / 4) % Th.length]; if (deg !== null) { const f = chord[deg % 3] * (deg >= 3 ? 4 : 2) * (P.lead || 1); this.bell(t, f, 1.6, this.mode === 'boss' ? 0.03 : 0.022, this.mus); this._pluck(t, f, spb * 3, 0.018, 'sine'); }
      }
      // the pendulum: a dry wooden tick, then a tock, whatever else is playing (its own tempo is the bar's)
      if (P.tick && b % (this.mode === 'boss' || this.mode === 'combat' ? 8 : 4) === 0) { const tock = Math.floor(b / (this.mode === 'boss' || this.mode === 'combat' ? 8 : 4)) % 2; this._nz(t, 0.025, this.mode === 'explore' ? 0.09 : 0.12, 'bandpass', tock ? 1100 : 1700, tock ? 900 : 1400, 7, this.mus, 0.001); this._osc('sine', tock ? 330 : 440, tock ? 300 : 400, t, 0.05, 0.05, this.mus, 0.001); }
      // danger: a heartbeat under everything while the warden is low (two beats a bar, quicker the lower)
      if (Dg > 0.05 && this.mode !== 'title' && b % (Dg > 0.6 ? 4 : 8) === 0) { this._osc('sine', 62, 38, t, 0.16, 0.22 * Dg, this.mus, 0.004); this._osc('sine', 58, 36, t + 0.17, 0.14, 0.15 * Dg, this.mus, 0.004); }
      if (this.mode === 'dawn' && b % 4 === 0) this.bell(t, chord[(b / 4) % 3] * 4, 3, 0.03, this.mus);
      if (this.mode === 'song' && b % 2 === 0) this.bell(t, chord[(b / 2) % 3] * (b % 8 < 4 ? 4 : 2), 3, 0.028, this.mus);
      if (this.mode === 'story' && b % 16 === 8) this.bell(t, chord[0] * 2, 5, 0.02, this.mus);
      if (this.mode === 'combat' || this.mode === 'boss') {
        const heavy = this.mode === 'boss';
        const pat = heavy ? [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0] : [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0];
        if (pat[b % 16]) this._drum(t, heavy ? 1 : 0.8);
        if (b % 8 === 4) this._snare(t, heavy ? 0.6 : 0.4);
        // ostinato
        const arp = [0, 1, 2, 1, 0, 2, 1, 2]; const f = chord[arp[b % 8]] * (heavy ? 2 : 1);
        this._pluck(t, f, spb * 1.6, heavy ? 0.05 : 0.04);
        if (heavy && b % 2 === 0) this._pluck(t, chord[0] / 2, spb * 1.8, 0.06, 'sawtooth');
        // intensity: many foes close: sixteenth ticks and a high second ostinato
        if (I > 0.5) { this._nz(t, 0.03, 0.05 * I, 'highpass', 7000, 6000, 1, this.mus); this._nz(t + spb / 2, 0.02, 0.03 * I, 'highpass', 7000, 6000, 1, this.mus); }
        if (I > 0.7 && b % 2 === 1) this._pluck(t, chord[(b >> 1) % 3] * 4, spb, 0.016);
      }
      this.beat++; this.nextBeat += spb;
    }
  }
  // a slow organ (Dm, Bb, F, C; eight seconds a chord), a distant bell now and then, fire pops on the ambience
  _havenMusic(ahead) {
    const prog = [[146.8, 174.6, 220], [116.5, 146.8, 174.6], [174.6, 220, 261.6], [130.8, 164.8, 196]];
    const spb = 0.5; // the beat is an eighth of a slow bar; 16 of them per chord
    while (this.nextBeat < ahead) {
      const t = this.nextBeat, b = this.beat, chord = prog[Math.floor(b / 16) % 4];
      if (b % 16 === 0) { for (const f of chord) this._organ(t, f, 16 * spb, 0.016); this._organ(t, chord[0] / 2, 16 * spb, 0.02); }
      if (b % 16 === 8 && Math.random() < 0.5) this._organ(t, chord[2] * 2, 6 * spb, 0.006); // a high voice drifting in
      if (b % 48 === 20 || (b % 48 === 44 && Math.random() < 0.4)) { const f = [146.8, 110, 98][Math.floor(Math.random() * 3)]; this.bell(t, f * 2, 7, 0.022, this.mus); }
      // the fire: a few pops and ticks every beat
      const n = Math.random() < 0.35 ? 2 : (Math.random() < 0.6 ? 1 : 0);
      for (let i = 0; i < n; i++) { const d = t + Math.random() * spb; if (Math.random() < 0.25) this._nz(d, 0.05, 0.14, 'lowpass', 900, 300, 1, this.amb, 0.002); else this._nz(d, 0.012 + Math.random() * 0.01, 0.07 + Math.random() * 0.08, 'highpass', 2500 + Math.random() * 3000, 2000, 1, this.amb, 0.001); }
      this.beat++; this.nextBeat += spb;
    }
  }
  _organ(t, f, dur, peak) { // flue pipes: a fundamental with an octave and a soft twelfth, slow to speak
    const c = this.ctx;
    for (const [r, a, type] of [[1, 1, 'triangle'], [2, 0.45, 'sine'], [3, 0.18, 'sine'], [0.5, 0.3, 'sine']]) {
      const o = c.createOscillator(); o.type = type; o.frequency.value = f * r; o.detune.value = (Math.random() - 0.5) * 6;
      const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1400;
      const g = c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak * a, t + Math.min(2.2, dur * 0.3)); g.gain.setValueAtTime(peak * a, t + dur * 0.85); g.gain.linearRampToValueAtTime(0.0001, t + dur + 1.2);
      o.connect(lp); lp.connect(g); g.connect(this.mus); o.start(t); o.stop(t + dur + 1.3);
    }
  }
  _pad(t, f, dur, peak) {
    const c = this.ctx;
    for (const det of [-8, 0, 9]) {
      const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = det;
      const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 520; lp.Q.value = 0.5;
      const g = c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + Math.min(1.5, dur * 0.3)); g.gain.setValueAtTime(peak, t + dur * 0.8); g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.6);
      o.connect(lp); lp.connect(g); g.connect(this.mus); o.start(t); o.stop(t + dur + 0.7);
    }
  }
  _pluck(t, f, dur, peak, type = 'triangle') { const c = this.ctx; const o = c.createOscillator(); o.type = type; o.frequency.value = f; const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(2400, t); lp.frequency.exponentialRampToValueAtTime(300, t + dur); const g = c.createGain(); this._env(g, t, 0.004, peak, dur); o.connect(lp); lp.connect(g); g.connect(this.mus); o.start(t); o.stop(t + dur + 0.05); }
  _drum(t, v) { this._osc('sine', 120, 42, t, 0.35, 0.5 * v, this.mus, 0.002); this._nz(t, 0.08, 0.12 * v, 'lowpass', 800, 200, 0.8, this.mus); }
  _snare(t, v) { this._nz(t, 0.18, 0.18 * v, 'bandpass', 1800, 900, 0.9, this.mus); this._osc('triangle', 220, 160, t, 0.08, 0.08 * v, this.mus); }
}
