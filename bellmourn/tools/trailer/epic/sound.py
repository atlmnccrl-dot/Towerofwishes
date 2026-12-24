# the soundtrack: score (with a shape) + the takes' own game sound, cut with the picture -> trailer.wav
import numpy as np, os, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
from edl import CLIPS, B
SR = 48000; END = CLIPS[-1][0] + CLIPS[-1][1]; N = int(END * B * SR)
sr, s = wavfile.read('snd/score.wav'); s = s.astype(np.float64)[:N] / 32768; s = np.pad(s, ((0, N - len(s)), (0, 0)))
# the shape: quiet to begin, full at the drops, held back before the climax
pts = [(0, .42), (14, .5), (16, .74), (34, .8), (38, .95), (40, .95), (72, .95), (74, 1), (104, .95), (105, .72), (114, .72), (122, .95), (124, 1), (164, 1), (184, .92), (184.4, .85), (187.9, .85), (188, 1), (194, 1)]
t = np.arange(N) / SR / B; s *= 10 ** (np.interp(t, [p[0] for p in pts], [20 * np.log10(p[1]) for p in pts]) / 20)[:, None]
fx = np.zeros((N, 2)); miss = []; lv = {}
for b, n, k, i, o in CLIPS:
    if not k: continue
    p = f'hd/{k}/audio.wav'
    if not os.path.exists(p): miss.append(k); continue
    r, a = wavfile.read(p); a = a.astype(np.float64) / (32768 if a.dtype == np.int16 else 1)
    if a.ndim == 1: a = np.stack([a, a], 1)
    if r != SR: a = resample_poly(a, SR, r, axis=0)
    f0 = float(open(f'hd/{k}/from.txt').read()); x = int((i - f0) * SR); L = int(n * B * SR); tail = int(0.10 * SR); q = a[max(0, x):x + L + tail]; e = np.ones(len(q)); w = min(240, len(q)); e[:w] = np.linspace(0, 1, w)
    if len(q) > L: e[L:] = np.linspace(1, 0, len(q) - L)
    rms = np.sqrt((q ** 2).mean()) + 1e-9; g = min(5.0, 0.13 / rms) if rms > 0.002 else 1.0 # even the takes out
    lv[k] = round(20 * np.log10(rms), 1); g *= o.get('sg', 0.8 if not o.get('hud') else 1.25); at = int(b * B * SR); m = min(len(q), N - at); fx[at:at + m] += (q * e[:, None] * g)[:m]
fx = sosfilt(butter(2, 90 / (SR / 2), 'highpass', output='sos'), fx, axis=0); fx = np.tanh(fx * 1.4) / 1.4
mix = (s * 0.84 + fx * 0.95) * 0.72
for a, b in ((38.7, 40), (122.7, 124)): mix[int(a * B * SR):int(b * B * SR)] = 0 # the held breath before each drop
pk = np.abs(mix).max(1); la = int(0.003 * SR); from scipy.ndimage import maximum_filter1d, uniform_filter1d
gr = np.minimum(1, 0.80 / np.maximum(maximum_filter1d(pk, 2 * la + 1), 1e-6)); gr = uniform_filter1d(np.minimum(gr, maximum_filter1d(-maximum_filter1d(-gr, 960), 1) * 1), la); mix *= gr[:, None]; mix *= 0.80 / max(0.80, np.abs(mix).max())
import subprocess, re
def lufs(x): wavfile.write('tmp.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'tmp.wav', '-af', 'ebur128', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr; return float(re.findall(r'I:\s+(\S+) LUFS', r)[-1])
q = lufs(mix); mix *= min(10 ** ((-13.0 - q) / 20), 0.84 / np.abs(mix).max()); print('loudness', q, '->', lufs(mix))
wavfile.write('trailer.wav', SR, (mix * 32767).astype(np.int16)); print('missing', sorted(set(miss))); print('take levels dB', lv)
for nm, a, b in (('open', 0, 16), ('threat', 16, 38), ('drop1', 40, 72), ('drop2', 72, 104), ('quiet', 104, 122), ('climax', 124, 164), ('logo', 164, 183), ('sting', 184.4, 190)): z, y = mix[int(a*B*SR):int(b*B*SR)], fx[int(a*B*SR):int(b*B*SR)] * .95; print(nm, 'mix %.1f' % (20*np.log10(np.sqrt((z**2).mean())+1e-9)), 'game sounds %.1f' % (20*np.log10(np.sqrt((y**2).mean())+1e-9)))
