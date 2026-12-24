# The trailer's score, synthesised from nothing: church bells, organ, choir, low brass, war drums, strings and
# down-tuned guitar at 150 BPM. The bell melody is the game's own theme (js/engine/audio.js THEME) over its own
# chords (Dm Bb Gm A). One beat = 0.4 s = 24 frames. python3 score.py out.wav
import sys, numpy as np
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR = 48000; B = 0.4; TOTAL = 194; N = int((TOTAL * B + 1) * SR); rng = np.random.default_rng(7); TAU = 2 * np.pi
def nt(n): # 'D2' -> Hz
    names = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'Bb': 10, 'B': 11}
    p, o = n[:-1], int(n[-1]); return 440 * 2 ** ((names[p] + (o - 4) * 12 - 9) / 12)
buses = {k: np.zeros((N, 2)) for k in ['sub', 'drum', 'gtr', 'str', 'brass', 'choir', 'organ', 'bell', 'fx']}
def put(bus, x, beat, g=1.0, pan=0.0, sec=None):
    i = int(round((beat * B if sec is None else sec) * SR));
    if i >= N or i + len(x) <= 0: return
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414 * 0.8
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i); buses[bus][i:i + n] += x[:n] * g
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, order=2): return sosfilt(butter(order, np.array(f) / (SR / 2), kind, output='sos'), x, axis=0)
def adsr(n, a, r, curve=1.0): e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR)); e[:na] = np.linspace(0, 1, na) ** curve; e[n - nr:] *= np.linspace(1, 0, nr) ** 1.6; return e
def osc(f, t, amps, ph=None, vib=None): # additive tone: amps = [(ratio, amp)]
    out = np.zeros(len(t)); phase = TAU * f * t if vib is None else TAU * f * np.cumsum(vib) / SR
    for r, a in amps:
        if f * r < 15000 and a > 1e-4: out += a * np.sin(phase * r + (rng.random() * TAU if ph is None else ph))
    return out
def saw_amps(f, cut, slope=1.0, top=60): return [(k, (1 / k ** slope) / (1 + (k * f / cut) ** 4) ** 0.5) for k in range(1, top) if k * f < 14000]

# ---- instruments
def bell(f, dur, bright=1.0):
    t = T(dur); parts = [(0.5, 1.0, 1.0), (1, 0.75, 0.8), (1.19, 0.6, 0.62), (1.5, 0.42, 0.5), (2, 0.55, 0.42), (2.51, 0.3, 0.3), (2.66, 0.25, 0.27), (3.01, 0.22, 0.22), (4.17, 0.18, 0.15), (5.43, 0.12, 0.1), (6.8, 0.09, 0.07), (8.2, 0.06, 0.05)]; L = np.zeros(len(t)); R = np.zeros(len(t))
    for r, a, d in parts:
        if f * r > 15000: continue
        for k, det in enumerate((-0.0012, 0.0012)):
            s = a * (bright if r > 2 else 1) * np.exp(-t / (dur * 0.32 * d)) * np.sin(TAU * f * r * (1 + det) * t + rng.random() * 0.4)
            if k: R += s
            else: L += s
    n = int(0.012 * SR); strike = np.zeros(len(t)); strike[:n * 6] = rng.standard_normal(n * 6) * np.exp(-np.arange(n * 6) / n); strike = filt(strike, 'bandpass', [min(6000, f * 6), min(11000, f * 6 + 4000)]) * 0.5 * bright
    x = np.stack([L + strike, R + strike], 1); x *= adsr(len(t), 0.001, 0.2)[:, None]; return x / 3
def taiko(f=58, v=1.0, dur=1.1, ens=5):
    n = int((dur + 0.05) * SR); out = np.zeros((n, 2))
    for k in range(ens):
        t = T(dur); ff = f * (1 + rng.normal(0, 0.035)); ph = TAU * np.cumsum(ff * (1 + 1.1 * np.exp(-t / 0.028))) / SR
        s = np.sin(ph) * np.exp(-t / 0.26) + 0.45 * np.sin(ph * 1.59 + 1) * np.exp(-t / 0.12) + 0.2 * np.sin(ph * 2.3) * np.exp(-t / 0.06)
        nz = filt(rng.standard_normal(len(t)), 'lowpass', 1500) * np.exp(-t / 0.022) * 1.4 + filt(rng.standard_normal(len(t)), 'highpass', 2500) * np.exp(-t / 0.006) * 0.35
        s = np.tanh((s + nz) * 1.5); o = int(abs(rng.normal(0, 0.006)) * SR) if k else 0; p = (rng.random() - 0.5) * 1.3; a = (p + 1) * np.pi / 4; m = min(n - o, len(s)); out[o:o + m] += np.stack([s * np.cos(a), s * np.sin(a)], 1)[:m] * (1 if k == 0 else 0.6)
    return out * v / (1 + ens * 0.3)
def tom(f, v=1.0): return taiko(f, v, 0.5, 2)
def kick(v=1.0): t = T(0.35); ph = TAU * np.cumsum(48 + 170 * np.exp(-t / 0.018)) / SR; s = np.sin(ph) * np.exp(-t / 0.13) + filt(rng.standard_normal(len(t)), 'bandpass', [2500, 6500]) * np.exp(-t / 0.005) * 0.9; return np.tanh(s * 2.2) * v
def snare(v=1.0):
    t = T(0.5); s = np.sin(TAU * np.cumsum(185 + 90 * np.exp(-t / 0.012)) / SR) * np.exp(-t / 0.09); nz = filt(rng.standard_normal((len(t), 2)), 'bandpass', [900, 9000]); gate = np.where(t < 0.2, np.exp(-t / 0.16), np.exp(-0.2 / 0.16) * np.exp(-(t - 0.2) / 0.03))
    return np.tanh((s[:, None] * 0.9 + nz * gate[:, None] * 0.9) * 1.7) * v
def crash(v=1.0, dur=2.6):
    t = T(dur); x = filt(rng.standard_normal((len(t), 2)), 'highpass', 3500) * np.exp(-t / 0.7)[:, None]
    for _ in range(26): f = rng.uniform(2800, 11000); x += (np.sin(TAU * f * t + rng.random() * 6) * np.exp(-t / rng.uniform(0.3, 1.0)))[:, None] * 0.09 * rng.uniform(0.4, 1, 2)
    return x * v * 0.45
def hat(v=1.0): t = T(0.07); return filt(rng.standard_normal(len(t)), 'highpass', 7500) * np.exp(-t / 0.016) * v
def anvil(v=1.0):
    t = T(1.2); s = sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in [(1130, 1, 0.22), (1707, 0.8, 0.3), (2410, 0.6, 0.2), (3120, 0.55, 0.14), (4870, 0.35, 0.09), (6230, 0.2, 0.06)]); return (s * 0.3 + filt(rng.standard_normal(len(t)), 'highpass', 4000) * np.exp(-t / 0.008) * 0.6) * v
def boom(v=1.0, dur=3.2):
    t = T(dur); ph = TAU * np.cumsum(27 + 62 * np.exp(-t / 0.16)) / SR; s = np.sin(ph) * np.exp(-t / 0.95) * 1.3; nz = filt(rng.standard_normal((len(t), 2)), 'lowpass', 420) * np.exp(-t / 0.5)[:, None] * 2.2 + filt(rng.standard_normal((len(t), 2)), 'bandpass', [600, 5000]) * np.exp(-t / 0.07)[:, None] * 0.7
    return np.tanh((s[:, None] + nz) * 1.4) * v
def braam(notes, dur, v=1.0, bright=1.0): # the low brass roar: dark at first, tearing open
    t = T(dur); out = np.zeros((len(t), 2)); op = np.clip(t / 0.09, 0, 1) ** 0.7 * np.exp(-np.maximum(0, t - 0.25) / (dur * 0.42))
    for f in notes:
        for det in (-0.007, -0.003, 0.0, 0.004, 0.008):
            ff = f * (1 + det); vib = np.full(len(t), 1.0) + 0.004 * np.exp(-t / 0.1) * 3; ph = rng.random() * TAU; dark = osc(ff, t, saw_amps(ff, 260), ph, vib); br = osc(ff, t, saw_amps(ff, 2600 * bright, 0.85, 90), ph, vib); p = rng.uniform(-0.8, 0.8); a = (p + 1) * np.pi / 4
            s = dark * 0.8 + br * op; out += np.stack([s * np.cos(a), s * np.sin(a)], 1)
    out = np.tanh(out / len(notes) * 1.15) * (np.clip(t / 0.03, 0, 1) * np.exp(-np.maximum(0, t - dur * 0.35) / (dur * 0.25)))[:, None]; return out * adsr(len(t), 0.001, 0.25)[:, None] * v
def spic(f, v=1.0, dur=0.16, cut=2600): # short bowed notes, a section of them
    t = T(dur + 0.08); out = np.zeros((len(t), 2)); e = np.clip(t / 0.012, 0, 1) * np.exp(-t / (dur * 0.55))
    for det, p in ((-0.004, -0.7), (0.0035, 0.7), (0.0, -0.2), (0.0065, 0.35)):
        s = osc(f * (1 + det), t, saw_amps(f, cut, 0.95, 36)); a = (p + 1) * np.pi / 4; out += np.stack([s * np.cos(a), s * np.sin(a)], 1)
    out += filt(rng.standard_normal((len(t), 2)), 'bandpass', [1800, 5200]) * np.exp(-t / 0.012)[:, None] * 0.12; return out * e[:, None] * v * 0.42 * adsr(len(t), 0.001, 0.03)[:, None]
def strings(f, dur, v=1.0, cut=2200, a=0.25):
    t = T(dur); out = np.zeros((len(t), 2))
    for det, p in ((-0.005, -0.8), (-0.002, -0.3), (0.002, 0.3), (0.005, 0.8)):
        vib = 1 + det + 0.0035 * np.sin(TAU * (5.2 + rng.random()) * t + rng.random() * 6); s = osc(f, t, saw_amps(f, cut, 1.05, 34), None, vib); q = (p + 1) * np.pi / 4; out += np.stack([s * np.cos(q), s * np.sin(q)], 1)
    return out * adsr(len(t), a, min(0.35, dur * 0.4))[:, None] * v * 0.3
FORM = {'ah': [(680, 90, 1), (1130, 110, 0.6), (2550, 180, 0.28), (3400, 220, 0.16)], 'oh': [(430, 80, 1), (800, 90, 0.5), (2500, 170, 0.12), (3300, 200, 0.07)]}
def choir(f, dur, v=1.0, vow='ah', voices=6, a=0.12, r=0.4):
    t = T(dur); out = np.zeros((len(t), 2)); env = lambda q: sum(g / (1 + ((q - c) / w) ** 2) for c, w, g in FORM[vow]) + 0.015
    amps = [(k, env(k * f) / k ** 0.35) for k in range(1, 48) if k * f < 9000]
    for i in range(voices):
        rate, dep = rng.uniform(4.6, 6.2), rng.uniform(0.006, 0.012); vib = 1 + rng.normal(0, 0.0045) + dep * np.clip(t / 0.35, 0, 1) * np.sin(TAU * rate * t + rng.random() * 6); s = osc(f, t, amps, None, vib); d = int(rng.uniform(0, 0.022) * SR); s = np.concatenate([np.zeros(d), s[:len(s) - d]]); p = -0.9 + 1.8 * i / max(1, voices - 1); q = (p + 1) * np.pi / 4; out += np.stack([s * np.cos(q), s * np.sin(q)], 1)
    return (out / voices + filt(rng.standard_normal((len(t), 2)), 'bandpass', [900, 5000]) * 0.012) * adsr(len(t), a, r)[:, None] * v
def organ(f, dur, v=1.0, full=True):
    t = T(dur); st = [(0.5, 0.7), (1, 1), (2, 0.7), (3, 0.35), (4, 0.45)] + ([(6, 0.22), (8, 0.24), (12, 0.1), (16, 0.08)] if full else []); L = osc(f * 1.0008, t, st); R = osc(f * 0.9992, t, st); ch = filt(rng.standard_normal(len(t)), 'bandpass', [f * 2, min(12000, f * 2 + 1500)]) * np.exp(-t / 0.02) * 0.25
    return np.stack([L + ch, R + ch], 1) * adsr(len(t), 0.008, 0.05)[:, None] * v * 0.22
def ks(f, dur, mute, seed): # a plucked steel string (Karplus-Strong as one recursive filter)
    n = int(dur * SR); P = SR / f - 0.5; Pi = int(P); fr = P - Pi; r = np.random.default_rng(seed); ex = np.zeros(n); burst = r.uniform(-1, 1, Pi); burst = lfilter([0.5, 0.5], [1], burst) if mute else burst; ex[:Pi] = burst[:n] if n < Pi else burst; g = 0.955 if mute else 0.9965
    a = np.zeros(Pi + 3); a[0] = 1; a[Pi] = -g * 0.5 * (1 - fr); a[Pi + 1] = -g * 0.5; a[Pi + 2] = -g * 0.5 * fr; return lfilter([1], a, ex)
def chug(root, dur, mute=True, v=1.0, power=True):
    out = [];
    for side in (0, 1): # double tracked: two takes, hard left and right
        x = np.zeros(int(dur * SR))
        for j, r in enumerate((1, 1.4983, 2) if power else (1,)): x += ks(root * r * (1 + (0.0015 if side else -0.0015)), dur, mute, int(rng.integers(1e9))) * (1, 0.8, 0.6)[j]
        x = filt(x, 'highpass', 90); x = np.tanh(x * (9 if mute else 7)); x = np.tanh(filt(x, 'bandpass', [75, 5200]) * 2.0); mid = filt(x, 'bandpass', [1600, 3400]); x = filt(x + mid * 0.6, 'lowpass', 4800, 4)
        out.append(x * adsr(len(x), 0.002, 0.03 if mute else 0.12))
    return np.stack(out, 1) * v * 0.5
def sweep_noise(dur, f0, f1, v=1.0, up=True): # wind that rises or falls: noise through a moving band, block by block
    n = int(dur * SR); nz = rng.standard_normal((n, 2)); out = np.zeros((n, 2)); bl = 2048; w = np.hanning(bl * 2)[:, None]
    for i in range(0, n - bl * 2, bl): k = i / n; c = f0 * (f1 / f0) ** k; out[i:i + bl * 2] += filt(nz[i:i + bl * 2], 'bandpass', [c * 0.7, min(20000, c * 1.4)]) * w
    k = np.linspace(0, 1, n); return out * ((k ** 2.2) if up else (1 - k) ** 1.6)[:, None] * v
def riser(dur, v=1.0): n = int(dur * SR); t = T(dur); k = t / dur; f = 110 * 4 ** (k ** 1.5); s = sum(np.sin(np.cumsum(f * r * (1 + d)) / SR * TAU) / r for r in (1, 2, 3, 4, 5) for d in (-0.006, 0.006)); return sweep_noise(dur, 300, 9000, v) + (np.tanh(s * 0.7) * k ** 2.4 * 0.22 * v)[:, None] * (1 + 0.5 * np.sin(TAU * np.cumsum(4 + 14 * k) / SR))[:, None]
def rev(x): e = x[::-1].copy(); return e
def whoosh(v=1.0, d=0.5): return sweep_noise(d, 400, 5000, v)

# ---- harmony: the game's own four chords
CH = {'Dm': ('D', ['D3', 'F3', 'A3']), 'Bb': ('Bb', ['Bb2', 'D3', 'F3']), 'Gm': ('G', ['G2', 'Bb2', 'D3']), 'A': ('A', ['A2', 'C#3', 'E3']), 'F': ('F', ['F2', 'A2', 'C3']), 'C': ('C', ['C3', 'E3', 'G3'])}
ROOT = {'Dm': 'D2', 'Bb': 'Bb1', 'Gm': 'G1', 'A': 'A1', 'F': 'F1', 'C': 'C2'}
THEME = [5, 4, 3, None, 4, 2, 1, None, 3, 2, 0, None, 1, None, 0, None]
def deg(ch, d): return nt(CH[ch][1][d % 3]) * (4 if d >= 3 else 2)
def theme(b0, chords, bus_fn, step=1):
    for i, d in enumerate(THEME):
        if d is not None: bus_fn(b0 + i * step, deg(chords[(i // 4) % len(chords)], d))

# ======================================================== INTRO (beats 0-40)
t = T(16.2); dr = osc(nt('D1'), t, [(1, 1), (2, 0.5), (3, 0.22), (4, 0.12)], 0) * (0.6 + 0.4 * np.sin(TAU * 0.07 * t)); put('sub', dr * adsr(len(t), 3.0, 0.4), 0, 0.12)
for b, v in ((0, 1.0), (8, 0.75)): put('bell', bell(nt('D3'), 8, 0.9), b, 0.5 * v); put('sub', np.sin(TAU * nt('D1') * T(4)) * np.exp(-T(4) / 1.2), b, 0.25 * v)
for b, n in ((4, 'A4'), (6, 'F4'), (8, 'D4'), (12, 'Bb4'), (14, 'A4')): put('bell', bell(nt(n), 4, 0.6), b, 0.11, 0.2)
put('choir', choir(nt('D3'), 6.4, 1, 'oh', 5, 2.0, 1.4), 1, 0.12); put('choir', choir(nt('A3'), 4.4, 1, 'oh', 5, 1.6, 1.4), 6, 0.09); put('choir', choir(nt('Bb3'), 2.0, 1, 'oh', 5, 0.6, 0.4), 12, 0.13)
put('str', strings(nt('D5'), 6.2, 1, 5000, 3.5), 0.5, 0.05); put('str', strings(nt('Eb5'), 1.7, 1, 5000, 1.2), 12, 0.09)
put('fx', sweep_noise(1.5, 200, 3500, 0.5), 16 - 1.5 / B, 0.5)
for b, root, hi in ((16, 'D1', ['D2', 'A2']), (22, 'Bb1', ['Bb2', 'F3']), (28, 'A1', ['A2', 'E3'])):
    put('brass', braam([nt(root), *map(nt, hi)], 2.3, 1, 0.8 + (b - 16) * 0.04), b, 0.6 + (b - 16) * 0.012); put('fx', boom(1), b, 0.55); put('drum', taiko(50, 1, 1.4, 6), b, 0.9)
    for q, v in ((3, 0.35), (4, 0.45), (4.5, 0.35), (5, 0.6), (5.5, 0.7)): put('drum', taiko(60, 1, 0.8, 4), b + q, v * 0.8)
    put('fx', sweep_noise(0.9, 300, 4500, 0.4), b + 6 - 0.9 / B, 0.4)
for i in range(24): put('str', spic(nt(['D4', 'D4', 'F4', 'D4'][i % 4] if i < 12 else ['C#4', 'C#4', 'E4', 'C#4'][i % 4]), 1), 22 + i * 0.5, 0.05 + 0.006 * i) # a pulse wakes up
put('choir', choir(nt('A3'), 2.4, 1, 'ah', 6, 0.7, 0.4), 28, 0.16); put('choir', choir(nt('C#4'), 2.4, 1, 'ah', 6, 0.7, 0.4), 28, 0.13)
put('fx', riser(2.2, 1), 38 - 2.2 / B, 0.62); put('str', strings(nt('A4'), 1.6, 1, 6000, 1.0), 34, 0.16); put('str', strings(nt('C#5'), 1.6, 1, 6000, 1.0), 34, 0.14); put('fx', anvil(1), 35, 0.10, 0.3)
for i in range(16): put('drum', taiko(64, 1, 0.5, 3), 34 + i * 0.25, 0.16 + 0.045 * i)
# (38-40: nothing. The room rings.)

# ======================================================== DROP 1 (40-72), DROP 2 (72-104), CLIMAX (124-164)
def groove(b0, bars, chords, lvl=1.0, blast=False, organ16=False, gtr=True, ost=1.0):
    for bar in range(bars):
        b = b0 + bar * 4; c = chords[bar % len(chords)]; r = nt(ROOT[c]); tri = [nt(n) for n in CH[c][1]]
        fill = (bar % 4 == 3)
        # war drums: gallop
        for q, v in ((0, 1), (0.75, 0.55), (1, 0.7), (1.75, 0.5), (2, 0.95), (2.5, 0.55), (2.75, 0.6), (3, 0.75), (3.5, 0.6), (3.75, 0.7)): put('drum', taiko(56 if v > 0.9 else 66, 1, 0.9 if v > 0.9 else 0.45, 4 if v > 0.9 else 2), b + q, v * 0.55 * lvl)
        # kit
        pat = np.arange(0, 4, 0.25) if blast else [0, 0.5, 0.75, 1.5, 2, 2.5, 2.75, 3.25, 3.5]
        for q in pat: put('drum', kick(1), b + q, (0.42 if blast else 0.55) * lvl)
        for q in (1, 3): put('drum', snare(1), b + q, 0.5 * lvl)
        for q in np.arange(0, 4, 0.5): put('drum', hat(1), b + q, 0.1 * lvl, 0.4)
        if bar % 2 == 0: put('drum', crash(1), b, 0.42 * lvl, 0)
        if fill:
            for i, q in enumerate(np.arange(3, 4, 0.125 if blast else 0.25)): put('drum', tom(110 - i * 7, 1), b + q, 0.5 * lvl, -0.5 + 0.14 * i); put('drum', snare(1), b + q, 0.18 * lvl)
        # guitar: palm-muted gallop, the chord let ring at the end of the bar
        if gtr:
            for q, d, m in ((0, 0.48, False), (0.5, 0.24, True), (0.75, 0.24, True), (1, 0.24, True), (1.5, 0.24, True), (1.75, 0.24, True), (2, 0.24, True), (2.5, 0.24, True), (2.75, 0.24, True), (3, 0.98, False)): put('gtr', chug(r, d * B, m), b + q, (0.5 if m else 0.62) * lvl)
        put('sub', np.tanh(osc(r, T(4 * B), [(1, 1), (2, 0.4), (3, 0.2)], 0) * 1.4) * adsr(int(4 * B * SR), 0.005, 0.05), b, 0.16 * lvl)
        # strings: sixteenths
        seq = [0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 1, 0, 2, 1, 2, 1]
        for i in range(16): put('str', spic(tri[seq[i]] * 2, 1), b + i * 0.25, (0.2 if i % 4 == 0 else 0.13) * lvl * ost); put('str', spic(tri[seq[i]], 1, 0.16, 1500), b + i * 0.25, 0.13 * lvl * ost)
        if organ16:
            run = [0, 1, 2, 3, 5, 3, 2, 1, 0, 1, 2, 3, 5, 4, 3, 2]
            for i in range(16): d = run[i]; put('organ', organ(tri[d % 3] * (4 if d >= 3 else 2), 0.25 * B * 1.05, 1), b + i * 0.25, 0.2 * lvl)
            for f in tri: put('organ', organ(f, 4 * B, 1), b, 0.13 * lvl)
        else:
            for f in tri: put('organ', organ(f, 4 * B, 1, False), b, 0.08 * lvl)
def horns(b, c, dur, v): put('brass', braam([nt(ROOT[c]) * 2, *[nt(n) for n in CH[c][1]]], dur, 1, 0.7), b, v)
P4 = ['Dm', 'Bb', 'Gm', 'A']; P5 = ['Dm', 'Bb', 'F', 'C']
def toll(b, v=1.0): put('bell', bell(nt('D2') * 2, 9, 1.0), b, 0.75 * v); put('bell', bell(nt('D2'), 9, 0.8), b, 0.4 * v); put('fx', boom(1), b, 0.75 * v); put('sub', np.sin(TAU * nt('D1') * T(3)) * np.exp(-T(3) / 0.9), b, 0.4 * v)
toll(40, 1.1); groove(40, 8, P4, 1.0)
theme(56, P4, lambda b, f: put('bell', bell(f, 2.2, 0.8), b, 0.17, -0.1))
theme(56, P4, lambda b, f: put('brass', braam([f / 2, f / 4], 0.62, 1, 0.5), b, 0.17))
for i, c in enumerate(P4): horns(40 + i * 4, c, 1.6, 0.26)
for i, c in enumerate(P4):
    for n in CH[c][1]: put('choir', choir(nt(n) * 2, 1.7, 1, 'ah', 6, 0.05, 0.25), 56 + i * 4, 0.12)
put('fx', riser(1.4, 1), 72 - 1.4 / B, 0.4)
toll(72, 1.0); groove(72, 8, P5 + P4, 1.0, ost=1.15)
for i, c in enumerate(P5 + P4):
    for n in CH[c][1]: put('choir', choir(nt(n) * 2, 1.66, 1, 'ah', 7, 0.04, 0.2), 72 + i * 4, 0.15)
    put('choir', choir(nt(CH[c][1][0]), 1.66, 1, 'ah', 5, 0.04, 0.2), 72 + i * 4, 0.16); horns(72 + i * 4, c, 1.6, 0.24)
MEL = [(0, 'D5', 1.5), (1.5, 'E5', 0.5), (2, 'F5', 2), (4, 'D5', 2), (6, 'Bb4', 2), (8, 'C5', 1.5), (9.5, 'D5', 0.5), (10, 'A4', 2), (12, 'G4', 2), (14, 'E4', 1), (15, 'C5', 1), (16, 'F5', 1.5), (17.5, 'E5', 0.5), (18, 'D5', 2), (20, 'F5', 2), (22, 'D5', 2), (24, 'G5', 1.5), (25.5, 'F5', 0.5), (26, 'D5', 2), (28, 'E5', 2), (30, 'C#5', 2)]
for b, n, d in MEL: put('str', strings(nt(n), d * B * 1.04, 1, 4200, 0.03), 72 + b, 0.36); put('str', strings(nt(n) / 2, d * B * 1.04, 1, 3000, 0.03), 72 + b, 0.3); put('brass', braam([nt(n) / 2], d * B * 1.1, 1, 0.45), 72 + b, 0.15)
# ======================================================== THE QUIET (104-124)
toll(104, 0.95); put('drum', crash(1), 104, 0.5)
for b in (108, 112, 116): put('bell', bell(nt('D3'), 6, 0.6), b, 0.16)
for b in np.arange(106, 122, 2): # a heart
    for o, v in ((0, 1), (0.42, 0.65)): x = T(0.3); put('sub', np.sin(TAU * np.cumsum(36 + 34 * np.exp(-x / 0.03)) / SR) * np.exp(-x / 0.09), b + o, 0.42 * v)
for b, d, ns in ((106, 4, ('D3', 'A3', 'F4')), (110, 4, ('Bb2', 'F3', 'D4', 'Bb4')), (114, 4, ('G2', 'D4', 'G4', 'Bb4')), (118, 4, ('A2', 'E4', 'A4', 'C#5'))):
    for n in ns: put('choir', choir(nt(n), d * B + 0.5, 1, 'oh' if b < 114 else 'ah', 7, 0.45, 0.6), b, 0.13 + (b - 106) * 0.006); put('str', strings(nt(n), d * B + 0.3, 1, 1600 + (b - 106) * 180, 0.4), b, 0.09 + (b - 106) * 0.008)
theme(106, P4, lambda b, f: put('bell', bell(f, 3, 0.5), b, 0.09, 0.15))
for i in range(32): put('drum', taiko(60, 1, 0.5, 3), 114 + i * 0.25, 0.05 + 0.021 * i)
for i in range(16): put('drum', snare(1), 118 + i * 0.25, 0.03 + 0.017 * i)
put('fx', riser(3.2, 1), 122 - 3.2 / B, 0.75)
# (122-124: nothing.)
# ======================================================== CLIMAX
toll(124, 1.15); groove(124, 4, P4, 1.06, organ16=True, ost=1.1); groove(140, 4, P5, 1.08, blast=True, organ16=True, ost=1.2); groove(156, 2, ['Gm', 'A'], 1.08, blast=True, organ16=True, ost=1.2)
for i, c in enumerate(P4 + P5 + ['Gm', 'A']):
    for n in CH[c][1]: put('choir', choir(nt(n) * 2, 1.66, 1, 'ah', 8, 0.03, 0.2), 124 + i * 4, 0.17 + 0.004 * i)
    put('choir', choir(nt(CH[c][1][2]) * 2 * (2 if nt(CH[c][1][2]) < 150 else 1), 1.66, 1, 'ah', 6, 0.03, 0.2), 124 + i * 4, 0.08); put('choir', choir(nt(CH[c][1][0]), 1.66, 1, 'ah', 5, 0.03, 0.2), 124 + i * 4, 0.18); horns(124 + i * 4, c, 1.6, 0.27)
for b, n, d in MEL[:12]: put('str', strings(nt(n), d * B * 1.04, 1, 5200, 0.03), 140 + b, 0.42); put('brass', braam([nt(n) / 2], d * B * 1.1, 1, 0.55), 140 + b, 0.2)
theme(124, P4, lambda b, f: put('bell', bell(f, 2.4, 1), b, 0.24)); theme(124, P4, lambda b, f: put('brass', braam([f / 2, f / 4], 0.62, 1, 0.6), b, 0.22))
for b, n, d in ((156, 'G5', 1.5), (157.5, 'A5', 0.5), (158, 'Bb5', 2), (160, 'A5', 4)): put('str', strings(nt(n), d * B, 1, 6500, 0.02), b, 0.46); put('brass', braam([nt(n) / 2], d * B, 1, 0.6), b, 0.24); put('choir', choir(nt(n) / (1 if n != 'Bb5' else 1), d * B, 1, 'ah', 7, 0.03, 0.05), b, 0.13)
put('fx', riser(2.4, 1), 164 - 2.4 / B, 0.55)
for i in range(16): put('drum', snare(1), 162 + i * 0.125, 0.1 + 0.02 * i)
# ======================================================== THE BELL (164-184): it rings, the dawn comes
toll(164, 1.35); put('drum', crash(1, 3.5), 164, 0.55); put('brass', braam([nt('D1'), nt('D2'), nt('A2')], 3.0, 1, 1.0), 164, 0.55)
for b, d, ns in ((168, 4, ('D3', 'A3', 'D4', 'F#4')), (172, 4, ('Bb2', 'D4', 'F4', 'Bb4')), (176, 8.5, ('D3', 'A3', 'F#4', 'A4', 'D5'))): # the last chord opens to major: the dawn
    for n in ns: put('choir', choir(nt(n), d * B + 0.6, 1, 'ah', 7, 0.4, 0.8), b, 0.13); put('str', strings(nt(n), d * B + 0.5, 1, 3000, 0.4), b, 0.13); put('organ', organ(nt(n) / 2, d * B + 0.2, 1, False), b, 0.09)
for b, n in ((168, 'A5'), (169, 'F#5'), (170, 'D5'), (172, 'D5'), (173, 'F5'), (174, 'D5'), (176, 'A5')): put('bell', bell(nt(n), 4, 0.8), b, 0.17, 0.1)
toll(176, 0.8)
for b in (177.5, 178.6, 179.8, 180.7, 181.9): put('bell', bell(nt(str(rng.choice(['D4', 'A4', 'F#4', 'D5']))), 5, 0.7), b, 0.09, rng.uniform(-0.8, 0.8)) # the other bells answer
# ======================================================== THE GUEST (184-190): a music box, and it stops
for i, n in enumerate(['D6', 'A5', 'F5', 'D6', 'Bb5', 'G5']): put('bell', bell(nt(n) * (1 - 0.004 * i), 1.2, 1.2), 184.6 + i * 0.5, 0.10, 0.2)
x = T(1.2); st = np.tanh(sum(np.sin(TAU * f * (1 + 0.012 * np.sin(TAU * 11 * x)) * x) for f in (587, 622, 880, 932, 1245, 1319)) * 1.2) * np.exp(-x / 0.35); put('fx', st, 188, 0.42); put('fx', boom(1), 188, 0.8); put('brass', braam([nt('D1'), nt('Eb2'), nt('A2')], 1.4, 1, 1.2), 188, 0.5)


for k, x in buses.items(): np.save(f'snd/stem_{k}.npy', x.astype(np.float32))
print('stems saved')
