# the soundtrack: the takes' own game sound cut with the picture, the designed blows, and the score.
# -> trailer.wav (everything) and trailer_nomusic.wav (game sound + blows only, ready for a licensed track)
import numpy as np, os, re, subprocess
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from edl import CLIPS, B
SR = 48000; END = CLIPS[-1][0] + CLIPS[-1][1]; N = int(END * B * SR); t = np.arange(N) / SR / B
fit = lambda x: np.pad(x[:N], ((0, max(0, N - len(x))), (0, 0)))
music = fit(wavfile.read('snd/score.wav')[1].astype(np.float64) / 32768); hit = fit(np.load('snd/stem_hit.npy').astype(np.float64))
r0 = np.random.default_rng(3); n = int(1.6 * SR); ir = r0.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / 0.28)[:, None]; ir = sosfilt(butter(2, [120 / (SR / 2), 5000 / (SR / 2)], 'bandpass', output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)).max()
hit = hit + fftconvolve(hit, ir, axes=0)[:N] * 0.35
pts = [(0, .95), (8, .8), (12, .72), (20, .8), (21, .86), (36, .95), (39, 1), (40, .8), (41.5, 1), (62, 1), (62.5, .95), (73.5, 1), (83, 1)] # the shape
music *= 10 ** (np.interp(t, [p[0] for p in pts], [20 * np.log10(p[1]) for p in pts]) / 20)[:, None]
fx = np.zeros((N, 2)); lv = {}
for b, k, name, i, o in CLIPS:
    if not name or o.get('logo') or not os.path.exists(f'hd/{name}/audio.wav'): name and not o.get('logo') and print('missing', name); continue
    r, a = wavfile.read(f'hd/{name}/audio.wav'); a = a.astype(np.float64) / (32768 if a.dtype == np.int16 else 1); a = np.stack([a, a], 1) if a.ndim == 1 else a; a = a if r == SR else resample_poly(a, SR, r, axis=0)
    x = int((i - float(open(f'hd/{name}/from.txt').read())) * SR); L = int(k * B * SR); tail = int(0.12 * SR); q = a[max(0, x):x + L + tail].copy(); w = min(200, len(q)); q[:w] *= np.linspace(0, 1, w)[:, None]
    if len(q) > L: q[L:] *= np.linspace(1, 0, len(q) - L)[:, None]
    rms = np.sqrt((q ** 2).mean()) + 1e-9; g = min(4.0, 0.12 / rms) if rms > 0.002 else 1.0; lv[name] = round(float(20 * np.log10(rms)), 1); g *= o.get('sg', 1.0); at = int(b * B * SR); m = min(len(q), N - at); fx[at:at + m] += (q * g)[:m]
fx = np.tanh(sosfilt(butter(2, 70 / (SR / 2), 'highpass', output='sos'), fx, axis=0) * 1.4) / 1.4
def dead(x): # silence is part of the cut: before the hunt, before the duel, and before the bell
    for a, b in ((19.75, 20), (62, 62.5), (71, 73.5)): i, j = int(a * B * SR), int(b * B * SR); f = int(0.012 * SR); x[i:i + f] *= np.linspace(1, 0, f)[:, None]; x[i + f:j] = 0
    e = int(0.35 * SR); x[-e:] *= np.linspace(1, 0, e)[:, None]; return x
def lufs(x): wavfile.write('tmp.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'tmp.wav', '-af', 'ebur128', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr; return float(re.findall(r'I:\s+(\S+) LUFS', r)[-1])
def master(x, target, out):
    x = dead(x)
    for _ in range(3): # louder into a soft limiter until it sits where it should
        x = x * 10 ** ((target - lufs(x)) / 20); la = int(0.003 * SR); u = np.abs(resample_poly(x, 4, 1, axis=0)).max(1); pk = u[:len(x) * 4].reshape(-1, 4).max(1); g = np.minimum(1, 0.74 / np.maximum(maximum_filter1d(pk, 2 * la + 1), 1e-6)); g = -maximum_filter1d(-g, 1440); x = x * uniform_filter1d(g, la * 2)[:, None]
    x = np.clip(x, -0.8, 0.8); wavfile.write(out, SR, (x * 32767).astype(np.int16)); print(out, 'loudness', lufs(x), 'peak %.1f dB' % (20 * np.log10(np.abs(x).max()))); return x
duck = 1 - 0.35 * np.clip(uniform_filter1d(np.abs(fx + hit).max(1), 4800) / 0.35, 0, 1) # the score leans back when steel lands
full = master(music * duck[:, None] * 0.55 + fx * 1.25 + hit * 0.46, -14, 'trailer.wav'); master(fx * 1.1 + hit * 0.46, -17, 'trailer_nomusic.wav')
db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
for nm, a, b in (('hook', 0, 7.5), ('city', 8, 19.5), ('hunt', 20, 39), ('bosses', 41.5, 62), ('duel', 62.5, 71), ('bell', 73.5, 83)): z = slice(int(a * B * SR), int(b * B * SR)); print(nm, 'mix %.1f' % db(full[z]), '| score %.1f' % db(music[z] * .55), '| game %.1f' % db(fx[z] * 1.25), '| blows %.1f' % db(hit[z] * .46))
print(lv)
