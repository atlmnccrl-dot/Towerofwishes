# The trailer's score, synthesised from nothing: church bells, organ, choir, low brass, war drums, strings and
# down-tuned guitar at 120 BPM. The bell melody is the game's own theme (js/engine/audio.js THEME) over its own
# chords (Dm Bb Gm A). One beat = 0.5 s = 30 frames. python3 score.py out.wav
import sys, numpy as np
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR = 48000; B = 0.5; TOTAL = 83; N = int((TOTAL * B + 1) * SR); rng = np.random.default_rng(7); TAU = 2 * np.pi
def nt(n): # 'D2' -> Hz
    names = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'Bb': 10, 'B': 11}
    p, o = n[:-1], int(n[-1]); return 440 * 2 ** ((names[p] + (o - 4) * 12 - 9) / 12)
buses = {k: np.zeros((N, 2)) for k in ['sub', 'drum', 'gtr', 'str', 'brass', 'choir', 'organ', 'bell', 'fx', 'hit']}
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


R8 = lambda a, b, s=0.5: np.arange(a, b - 1e-6, s)
def slam(b, v=1.0, f=50): put('hit', boom(1), b, 0.75 * v); put('drum', taiko(f, 1, 1.4, 6), b, 0.95 * v) # a blow: weight in the effects, drums in the score
def drive(a, b, roots, v=1.0): # sixteenth-note strings that lean on the off beats
    for i, q in enumerate(R8(a, b, 0.25)): r = roots[int((q - a) / (b - a) * len(roots))]; put('str', spic(nt(r) * (2 if i % 8 in (3, 6) else 1), 1, 0.13), q, v * (0.15 if i % 4 == 0 else 0.09), 0.2 * (-1) ** i)
def war(a, b, v=1.0, fill=True):
    for q in R8(a, b, 0.5):
        k = (q - a) % 4; g = {0: 1.0, 1.5: 0.7, 2.5: 0.55, 3: 0.8}.get(k, 0)
        if g: put('drum', taiko(54 if k == 0 else 62, 1, 1.0, 5), q, g * v * 0.85)
        if k in (1, 3): put('drum', snare(0.5), q, 0.35 * v)
    if fill:
        for i in range(4): put('drum', tom(88 - i * 7, 1), b - 1 + i * 0.25, (0.45 + 0.12 * i) * v)

# ======================================================== THE HOOK (0-8): no warning. Drums under the leap, the ground gives, she answers
drive(0, 1.75, ['D2'], 1.2); put('brass', braam([nt('D1'), nt('D2'), nt('Eb2')], 1.0, 1, 0.9), 0, 0.42); put('drum', taiko(50, 1, 1.0, 5), 0, 0.8)
for q, v in ((1, .5), (1.25, .55), (1.5, .7), (1.75, .85)): put('drum', tom(80, 1), q, v)
slam(2, 1.25, 44); put('brass', braam([nt('D1'), nt('D2'), nt('A2')], 1.3, 1, 1.25), 2, 0.75)
drive(2.5, 4.25, ['D2', 'F2'], 1.2); 
for q, v in ((3, .7), (3.5, .5), (3.75, .6), (4, .8)): put('drum', taiko(58, 1, .7, 4), q, v)
slam(4.5, 1.0, 50); put('hit', anvil(1), 4.5, 0.30, 0.1); put('brass', braam([nt('Bb1'), nt('Bb2'), nt('F3')], 1.1, 1, 1.15), 4.5, 0.6)
drive(5, 6.75, ['A1', 'A2'], 1.35)
for i, q in enumerate(R8(5, 7, 0.25)): put('drum', tom(64 + 4 * i, 1), q, 0.4 + 0.07 * i)
put('fx', sweep_noise(1.0, 400, 7000, 0.6), 7 - 2, 0.5); slam(7, 1.35, 42); put('brass', braam([nt('D1'), nt('D2'), nt('A2'), nt('D3')], 1.4, 1, 1.35), 7, 0.85); put('hit', anvil(1), 7, 0.22, -0.2)
# ======================================================== BELLMOURN (8-20): rain, one bell, a tune half remembered
t = T(6.4); put('sub', osc(nt('D1'), t, [(1, 1), (2, 0.5), (3, 0.2), (4, 0.1)], 0) * adsr(len(t), 1.0, 0.6), 7.5, 0.13)
put('bell', bell(nt('D3'), 6, 0.9), 8, 0.62); put('bell', bell(nt('D2'), 6, 0.8), 8, 0.4)
for b, n, v in ((10, 'A4', 1), (10.75, 'F4', .8), (11.5, 'D4', .9), (13, 'A4', .9), (13.75, 'F4', .8), (14.5, 'Bb4', 1)): put('bell', bell(nt(n), 3.5, 0.6), b, 0.13 * v, 0.25)
put('choir', choir(nt('D3'), 5.2, 1, 'oh', 5, 1.6, 1.0), 9, 0.15); put('choir', choir(nt('A3'), 3.0, 1, 'oh', 5, 1.0, 0.8), 12, 0.13); put('str', strings(nt('D5'), 4.4, 1, 5000, 2.0), 10, 0.06); put('str', strings(nt('F5'), 2.0, 1, 5000, 0.9), 14.5, 0.06)
put('bell', bell(nt('D3'), 5, 1.2), 15.5, 0.85); put('bell', bell(nt('D2'), 5, 1.0), 15.5, 0.6); put('hit', boom(1, 2.4), 15.5, 0.35); put('brass', braam([nt('D1'), nt('D2')], 1.8, 1, 0.45), 15.5, 0.4)
put('str', strings(nt('Eb5'), 1.0, 1, 6000, 0.7), 18, 0.12); put('str', strings(nt('A5'), 1.0, 1, 6500, 0.8), 18, 0.06); put('choir', choir(nt('Eb3'), 1.0, 1, 'oh', 6, 0.6, 0.15), 18, 0.2); put('fx', rev(crash(1, 1.0)), 18, 0.5); put('fx', sweep_noise(0.95, 250, 6000, 0.6), 18.1, 0.6)
# ======================================================== THE HUNT (20-41): it moves, and it does not let go until the last one falls
slam(20.5, 1.1, 46); put('fx', crash(1), 20.5, 0.4)
SEQ = [(20.5, 24.5, 'D2', 'Dm'), (24.5, 28.5, 'Bb1', 'Bb'), (28.5, 32.5, 'G1', 'Gm'), (32.5, 36.5, 'A1', 'A'), (36.5, 38.5, 'D2', 'Dm')]
for i, (a, b, r, ch) in enumerate(SEQ):
    n = CH[ch][1]; drive(a, b, [r[:-1] + str(int(r[-1]) + 1)], 1.0 + 0.1 * i); war(a, b, 0.72 + 0.07 * i, i % 2 == 1)
    for q in R8(a, b, 0.5):
        if (q - a) % 4 in (0, 0.5, 1.5, 2, 3, 3.5): put('gtr', chug(nt(r), 0.26, True, 1), q, 0.16 + 0.035 * i)
    put('brass', braam([nt(r), nt(n[0]), nt(n[1])], 1.5, 1, 0.75 + 0.07 * i), a, 0.36 + 0.05 * i)
    if i >= 2: [put('choir', choir(nt(q) * 2, 2.0, 1, 'ah', 6, 0.1, 0.2), a, 0.12 + 0.03 * i) for q in n[1:]]
    if i in (1, 3): theme(a, [ch], lambda b, f: put('str', strings(f, 0.55, 1, 4200, 0.05), b, 0.16), 0.5)
slam(28.5, 1.0, 46); slam(36.5, 1.05, 48); put('fx', crash(1), 28.5, 0.35); put('fx', crash(1), 36.5, 0.4)
put('fx', riser(0.9, 1), 36.9, 0.45); slam(38.75, 1.3, 42); put('brass', braam([nt('D1'), nt('D2'), nt('A2')], 1.3, 1, 1.2), 38.75, 0.6); put('fx', crash(1, 3), 38.75, 0.4)
# a breath: what is left of them drifts away
put('bell', bell(nt('A4'), 3, 0.6), 40.25, 0.13, 0.2); put('bell', bell(nt('F4'), 3, 0.6), 40.75, 0.12, 0.2); put('drum', taiko(46, 1, .8, 5), 40.5, 0.4); put('drum', taiko(46, 1, .8, 5), 41, 0.55); put('fx', riser(0.6, 1), 40.3, 0.5)
# ======================================================== THREE THAT WILL NOT MOVE ASIDE (41.5-62)
ACT = [(41.5, 43.5, 'D2', 'Dm'), (43.5, 45, 'Bb1', 'Bb'), (45, 48, 'G1', 'Gm'), (48, 51.5, 'A1', 'A'), (51.5, 53.5, 'D2', 'Dm'), (53.5, 56, 'Bb1', 'Bb'), (56, 59, 'G1', 'Gm'), (59, 61, 'A1', 'A'), (61, 61.75, 'D2', 'Dm')]
for i, (a, b, r, ch) in enumerate(ACT):
    n = CH[ch][1]; soft = i in (1, 3, 5); v = (0.62 if soft else 0.95) + 0.03 * i
    drive(a, b, [r[:-1] + str(int(r[-1]) + 1)], 1.15); war(a, b, v, i in (3, 5, 7)); put('drum', kick(1), a, 0.5)
    for q in R8(a, b, 0.25):
        k = (q - a) % 2
        if not soft and k in (0, 0.25, 0.5, 1, 1.25, 1.75): put('gtr', chug(nt(r), 0.13 if k % 1 else 0.24, True, 1), q, 0.30)
    if not soft: put('gtr', chug(nt(r) * 2, min(1.4, (b - a) * B), False, 1), a, 0.13)
    for q in n: put('choir', choir(nt(q) * 2, (b - a) * B + 0.1, 1, 'ah', 6, 0.08, 0.15), a, (0.10 if soft else 0.21) + 0.008 * i)
    put('organ', organ(nt(n[0]), (b - a) * B, 1), a, 0.10 if soft else 0.2); put('brass', braam([nt(r) / (2 if nt(r) > 60 else 1), nt(n[0]), nt(n[1])], 1.5, 1, 0.8 if soft else 1.2), a, 0.4 if soft else 0.62)
    if not soft and b - a >= 2: theme(a, [ch], lambda b_, f: b_ < b and put('brass', strings(f, 0.32, 1, 6000, 0.03), b_, 0.20), 0.25)
for b, v, f in ((41.5, 0.9, 48), (45, 1.4, 40), (51.5, 1.4, 40), (56, 1.1, 46), (59.25, 1.0, 44), (61, 1.5, 40)): slam(b, v, f); put('fx', crash(1), b, 0.35)
for b, e in ((43.6, 45), (49.6, 51.5), (54.2, 56), (60, 61)): put('fx', riser((e - b) * B, 1), b, 0.45)
for i, q in enumerate(R8(53.5, 58.5, 0.5)): put('hit', anvil(1) if i % 2 == 0 else hat(1), q, 0.08 if i % 2 == 0 else 0.10, 0.5 * (-1) ** i) # his clock, counting
put('brass', braam([nt('D1'), nt('D2'), nt('A2'), nt('D3')], 0.9, 1, 1.5), 61, 0.7)
# ======================================================== THE DUEL (62.5-71): almost nothing. A string, plucked once; a breath; the cut
def pluck(n, b, v): x = ks(nt(n), 2.6, False, int(nt(n))); x = filt(x, 'lowpass', 3800); put('bell', x * adsr(len(x), 0.001, 0.4), b, v, -0.15)
t = T(2.7); put('sub', osc(nt('D1'), t, [(1, 1), (2, 0.35)], 0) * adsr(len(t), 0.8, 0.05), 62.6, 0.10)
for n, b, v in (('D3', 63, .30), ('A3', 65, .26), ('Eb3', 66.5, .26)): pluck(n, b, v)
put('str', strings(nt('A5'), 2.4, 1, 6000, 2.0), 63.1, 0.05); put('str', strings(nt('Eb5'), 1.4, 1, 6000, 1.2), 65.1, 0.05)
for q in (65.5, 66.5): put('drum', taiko(42, 1, 1.0, 5), q, 0.35)
x = T(2.6); ring = sum(a * np.sin(TAU * f * x) * np.exp(-x / d) for f, a, d in ((2093, 1, 0.9), (3322, .6, .6), (4699, .4, .4), (6271, .25, .25))) * 0.3; put('hit', ring, 67.5, 0.32, 0.1); put('hit', sweep_noise(0.22, 7000, 900, 1, False), 67.5, 0.8); put('hit', boom(0.8), 67.5, 0.35) # the blade
pluck('D2', 69, .34); put('sub', np.sin(TAU * nt('D1') * T(1.0)) * adsr(int(1.0 * SR), 0.3, 0.05), 69, 0.09)
# ======================================================== THE BELL (73.5-83)
for n, v in (('D2', 1.0), ('D3', 0.9), ('A3', 0.3), ('D4', 0.25)): put('bell', bell(nt(n), 5.5, 1.1), 73.5, 0.85 * v)
put('hit', boom(1, 3.6), 73.5, 0.9); put('drum', taiko(40, 1, 1.6, 7), 73.5, 1.1)
for n, v in (('D3', 1), ('A3', 1), ('D4', .9), ('F#4', .8), ('A4', .5)): put('choir', choir(nt(n), 2.7, 1, 'ah', 6, 1.1, 0.7), 74.3, 0.17 * v); put('str', strings(nt(n), 2.8, 1, 3800, 1.2), 74.3, 0.12 * v)
put('organ', organ(nt('D2'), 2.6, 1), 74.5, 0.12); put('brass', braam([nt('D1'), nt('D2'), nt('A2')], 2.4, 1, 0.6), 73.5, 0.4)
for b, n in ((76, 'A4'), (76.75, 'F#4'), (77.5, 'D5'), (80, 'D4')): put('bell', bell(nt(n), 3.0, 0.7), b, 0.14, 0.2)
for k, x in buses.items(): np.save(f'snd/stem_{k}.npy', x.astype(np.float32))
print('stems saved')
