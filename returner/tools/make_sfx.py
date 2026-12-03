"""Synthesise the sound set (assets/sfx/*.ogg and *.mp3 for Safari).

Everything is generated here from noise, oscillators and envelopes, so there is nothing to
license. The two music loops are placeholders: a slow dark drone-and-pulse bed for phase one
and a heavier, faster one for phase two. Replace them with real tracks when they exist
(same file names).

Run: python3 tools/make_sfx.py      (needs numpy and ffmpeg with libvorbis and libmp3lame)
"""
import os, subprocess, wave
import numpy as np
from scipy.signal import lfilter, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'sfx')
os.makedirs(OUT, exist_ok=True)
SR = 44100
rng = np.random.default_rng(7)

def t(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, d=0.3, curve=4.0):
    x = np.arange(n) / SR
    att = np.clip(x / max(a, 1e-4), 0, 1)
    dec = np.exp(-np.maximum(0, x - a) * curve / max(d, 1e-3))
    return att * dec
def noise(d): return rng.standard_normal(int(SR * d))
def lp(x, k):
    """one-pole low-pass, k in (0,1]: smaller = darker"""
    return lfilter([k], [1, k - 1], x)
def hp(x, k): return x - lp(x, k)
def sweep(f0, f1, d, shape='sin'):
    tt = t(d); f = f0 * (f1 / f0) ** (tt / d)
    ph = np.cumsum(f) / SR * 2 * np.pi
    return np.sin(ph) if shape == 'sin' else np.sign(np.sin(ph)) * 0.6 + np.sin(ph) * 0.4
def tone(f, d, harm=(1,), decay=None):
    tt = t(d); x = sum(np.sin(2 * np.pi * f * h * tt) / (i + 1) for i, h in enumerate(harm))
    return x * (np.exp(-tt * decay) if decay else 1)
def mix(*parts):
    n = max(len(p) for p in parts); y = np.zeros(n)
    for p in parts: y[:len(p)] += p
    return y
def pad(x, d): return np.concatenate([np.zeros(int(SR * d)), x])
def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1; return x / m * peak
def reverb(x, wet=0.3, length=1.2):
    n = int(SR * length); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 5.5); ir[0] = 0
    ir = lp(ir, 0.25)
    y = fftconvolve(x, ir)[:len(x) + n] * 0.05
    return mix(x, y * wet / (np.max(np.abs(y)) or 1) * np.max(np.abs(x)))

def write(name, x, stereo=False):
    x = np.clip(x, -1, 1)
    path = os.path.join(OUT, name + '.wav')
    data = (x * 32767).astype(np.int16)
    if stereo: data = data.reshape(-1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2 if stereo else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-c:a', 'libvorbis', '-q:a', '4', os.path.join(OUT, name + '.ogg')], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-c:a', 'libmp3lame', '-q:a', '4', os.path.join(OUT, name + '.mp3')], check=True)
    os.remove(path)
    print('wrote', name)

S = {}
# --- blades -----------------------------------------------------------------------------
S['slash'] = norm(hp(noise(0.28), 0.5) * env(int(SR * 0.28), 0.02, 0.12) * np.linspace(0.6, 1, int(SR * 0.28)) + 0.25 * sweep(2400, 900, 0.28) * env(int(SR * 0.28), 0.01, 0.1))
S['slash_heavy'] = norm(reverb(mix(lp(noise(0.45), 0.35) * env(int(SR * 0.45), 0.03, 0.2), 0.4 * sweep(900, 180, 0.45) * env(int(SR * 0.45), 0.01, 0.25)), 0.25))
S['whoosh'] = norm(lp(noise(0.5), 0.12) * np.sin(np.linspace(0, np.pi, int(SR * 0.5))) ** 2)
S['dash'] = norm(mix(lp(noise(0.3), 0.2) * env(int(SR * 0.3), 0.04, 0.15), 0.3 * sweep(300, 1200, 0.3) * env(int(SR * 0.3), 0.05, 0.12)))
def metal(f, d, decay):
    tt = t(d); parts = [np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * decay * (1 + i * 0.6)) / (1 + i) for i, r in enumerate((1, 2.76, 5.4, 8.93, 13.3))]
    return sum(parts)
S['clang'] = norm(reverb(mix(metal(620, 1.0, 5), hp(noise(0.05), 0.6) * env(int(SR * 0.05), 0.001, 0.02) * 2), 0.35))
S['parry'] = norm(reverb(mix(metal(1180, 1.3, 3.5), metal(1771, 1.3, 4) * 0.6, hp(noise(0.03), 0.7) * 3 * env(int(SR * 0.03), 0.001, 0.01)), 0.5))
S['ting'] = norm(reverb(metal(2350, 0.9, 5) * 0.8, 0.5))
S['shatter'] = norm(reverb(mix(*[pad(metal(rng.uniform(1500, 4200), 0.5, 9) * rng.uniform(0.3, 1), rng.uniform(0, 0.18)) for _ in range(14)], hp(noise(0.4), 0.5) * env(int(SR * 0.4), 0.001, 0.1)), 0.4))
S['blade_hum'] = norm(reverb(mix(tone(110, 1.6, (1, 2, 3.01)) * np.sin(np.linspace(0, np.pi, int(SR * 1.6))), 0.4 * tone(221.5, 1.6) * np.sin(np.linspace(0, np.pi, int(SR * 1.6)))), 0.4)) * 0.8
# --- impacts ----------------------------------------------------------------------------
def thump(f0, f1, d, n_amt=0.6, k=0.15):
    return mix(sweep(f0, f1, d) * env(int(SR * d), 0.002, d * 0.5), lp(noise(d), k) * n_amt * env(int(SR * d), 0.001, d * 0.25))
S['impact'] = norm(thump(180, 50, 0.35))
S['impact_big'] = norm(reverb(mix(thump(140, 32, 0.9, 1.0, 0.1), hp(noise(0.12), 0.4) * env(int(SR * 0.12), 0.001, 0.05) * 0.6), 0.45))
S['thud'] = norm(thump(110, 40, 0.4, 0.4, 0.08)) * 0.8
S['boom'] = norm(reverb(mix(thump(90, 22, 1.8, 1.2, 0.05), lp(noise(1.8), 0.03) * env(int(SR * 1.8), 0.01, 1.0)), 0.6))
S['crack'] = norm(reverb(mix(*[pad(hp(noise(0.04), 0.6) * env(int(SR * 0.04), 0.0005, 0.01), i * 0.035 + rng.uniform(0, 0.02)) for i in range(9)], thump(80, 30, 0.8, 0.6, 0.05) * 0.6), 0.4))
S['rumble'] = norm(lp(noise(2.5), 0.015) * np.sin(np.linspace(0, np.pi, int(SR * 2.5))) * (1 + 0.3 * np.sin(t(2.5) * 2 * np.pi * 7)))
S['drone_hit'] = norm(reverb(mix(thump(70, 35, 1.2, 0.5, 0.05), tone(55, 2.0, (1, 2, 3, 4.02), decay=1.2) * 0.8, hp(noise(0.06), 0.5) * env(int(SR * 0.06), 0.001, 0.02) * 0.7), 0.7))
# --- magic ------------------------------------------------------------------------------
S['magic'] = norm(reverb(mix(*[tone(f, 0.9, (1,), decay=3) * 0.3 for f in (880, 1108.7, 1318.5, 1760)], hp(noise(0.9), 0.3) * env(int(SR * 0.9), 0.1, 0.4) * 0.15), 0.6))
S['charge'] = norm(reverb(mix(sweep(80, 640, 1.6, 'sq') * np.linspace(0, 1, int(SR * 1.6)) ** 2 * 0.5, lp(noise(1.6), 0.1) * np.linspace(0, 1, int(SR * 1.6)) ** 3), 0.4))
S['riser'] = norm(reverb(mix(sweep(200, 2400, 2.2) * np.linspace(0, 1, int(SR * 2.2)) ** 3, hp(noise(2.2), 0.2) * np.linspace(0, 1, int(SR * 2.2)) ** 4 * 0.6), 0.4))
S['heal'] = norm(reverb(mix(*[pad(tone(f, 1.0, (1, 2), decay=2.5) * 0.4, i * 0.09) for i, f in enumerate((523.3, 659.3, 784, 1046.5))]), 0.7))
S['ward'] = norm(reverb(mix(tone(392, 1.4, (1, 1.5, 2), decay=1.6), hp(noise(1.4), 0.4) * env(int(SR * 1.4), 0.2, 0.6) * 0.1), 0.6))
S['bell'] = norm(reverb(mix(*[tone(146.8 * r, 4.0, (1,), decay=0.8 + i * 0.5) / (1 + i * 0.6) for i, r in enumerate((0.5, 1, 1.19, 1.5, 2, 2.52, 3))]), 0.8))
S['wind'] = norm(lp(noise(3.0), 0.02) * (0.5 + 0.5 * np.sin(np.linspace(0, np.pi, int(SR * 3.0)))) * (1 + 0.4 * np.sin(t(3.0) * 1.3)))
# --- interface --------------------------------------------------------------------------
S['ui_move'] = norm(tone(1320, 0.06, (1,), decay=60) + 0.3 * tone(2640, 0.06, (1,), decay=80)) * 0.6
S['ui_ok'] = norm(mix(tone(880, 0.16, (1, 2), decay=25), pad(tone(1320, 0.16, (1, 2), decay=25), 0.05))) * 0.7
S['ui_back'] = norm(mix(tone(660, 0.14, (1,), decay=30), pad(tone(440, 0.14, (1,), decay=30), 0.05))) * 0.6

# --- loops ------------------------------------------------------------------------------
def loop_bed(d, bpm, root, heavy):
    """Placeholder music bed: low drone, slow minor pulse, a sparse bell motif; seamless loop."""
    n = int(SR * d); tt = np.arange(n) / SR
    beat = 60 / bpm
    y = np.zeros(n)
    drone = sum(np.sin(2 * np.pi * root * h * tt + h) / (1 + h) for h in (0.5, 1, 1.5, 2))
    y += drone * 0.25 * (0.8 + 0.2 * np.sin(2 * np.pi * tt / d * 2))
    # pulse on each beat (soft kick), heavier = two per beat
    step = beat / (2 if heavy else 1)
    k = thump(90, 38, 0.35, 0.3, 0.06)
    for i in range(int(d / step)):
        s = int(i * step * SR); e = min(n, s + len(k)); y[s:e] += k[:e - s] * (0.55 if i % (4 if heavy else 2) == 0 else 0.3)
    # minor motif: root, minor third, fifth, flat sixth
    notes = [1, 1.189, 1.498, 1.587, 1.498, 1.189]
    for i in range(int(d / (beat * 2))):
        f = root * 4 * notes[i % len(notes)]
        s = int(i * beat * 2 * SR); b = tone(f, beat * 2.4, (1, 2.01, 3), decay=2.2) * 0.12
        e = min(n, s + len(b)); y[s:e] += b[:e - s]
    if heavy:
        saw = sum(np.sin(2 * np.pi * root * 0.5 * h * tt) / h for h in range(1, 8)) * 0.12
        y += lp(saw, 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / beat / 4))
    y = reverb(y, 0.35, 1.5)
    tail = y[n:]; y = y[:n]; y[:len(tail)] += tail   # wrap the reverb tail so it loops cleanly
    return norm(y, 0.8)

if __name__ == '__main__':
    for k, v in S.items(): write(k, v)
    w = lp(noise(6.5), 0.02); xf = int(SR * 0.5); r = np.linspace(0, 1, xf)
    w[:xf] = w[:xf] * r + w[-xf:] * (1 - r)                       # crossfade the end into the start
    write('amb_wind', norm(w[:-xf]) * 0.6)
    write('music_p1', loop_bed(32.0, 60, 55.0, False))
    write('music_p2', loop_bed(24.0, 80, 51.9, True))
