# the mix: stems from synth.py -> the score. python3 mix.py out.wav
import sys, numpy as np
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR = 48000; B = 0.4; TOTAL = 194; N = int((TOTAL * B + 1) * SR)
def filt(x, kind, f, order=2): return sosfilt(butter(order, np.array(f) / (SR / 2), kind, output='sos'), x, axis=0)
buses = {k: np.load(f'snd/stem_{k}.npy').astype(np.float64) for k in ['sub', 'drum', 'gtr', 'str', 'brass', 'choir', 'organ', 'bell', 'fx']}
# ---- the room: a cathedral, made of decaying noise (each band dies at its own speed)
def room(sec, bright, seed):
    r = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for lo, hi, d in ((60, 250, 0.9), (250, 1000, 1.0), (1000, 3500, 0.72 * bright), (3500, 9000, 0.4 * bright)): out += filt(r.standard_normal((n, 2)), 'bandpass', [lo, hi]) * np.exp(-t * 6.9 / (sec * d))[:, None]
    pre = int(0.02 * SR); out = np.concatenate([np.zeros((pre, 2)), out])[:n]; return out / np.sqrt((out ** 2).sum(0)).max()
hall, small = room(3.4, 1.0, 3), room(1.1, 1.1, 4)
SEND = {'sub': (0, 0), 'drum': (0.16, 0.16), 'gtr': (0.02, 0.09), 'str': (0.3, 0.1), 'brass': (0.28, 0.1), 'choir': (0.55, 0.05), 'organ': (0.5, 0.0), 'bell': (0.5, 0.0), 'fx': (0.28, 0.0)}
GAIN = {'sub': 1.1, 'drum': 0.52, 'gtr': 0.95, 'str': 0.95, 'brass': 1.15, 'choir': 2.7, 'organ': 1.9, 'bell': 1.15, 'fx': 0.8}
wet = [np.zeros((N, 2)), np.zeros((N, 2))]; dry = np.zeros((N, 2)); duck = np.ones(N)
env = np.abs(buses['drum']).max(1); env = lfilter([1 - np.exp(-1 / (0.05 * SR))], [1, -np.exp(-1 / (0.05 * SR))], env); duck = 1 / (1 + 0.75 * env) # the drums push the rest back a little
levels = {}
for k, x in buses.items():
    x = x * GAIN[k]
    if k not in ('sub', 'drum', 'fx'): x = filt(x, 'highpass', 65 if k in ('gtr', 'brass') else 95)
    if k not in ('drum', 'bell'): x = x * duck[:, None]
    seg = x[int(72 * B * SR):int(104 * B * SR)]; levels[k] = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
    dry += x; wet[0] += x * SEND[k][0]; wet[1] += x * SEND[k][1]
mixd = dry + fftconvolve(wet[0], hall, axes=0)[:N] * 1.0 + fftconvolve(wet[1], small, axes=0)[:N] * 0.9
# glue: a slow compressor, then a soft ceiling
e = np.abs(mixd).max(1); e = lfilter([1 - np.exp(-1 / (0.12 * SR))], [1, -np.exp(-1 / (0.12 * SR))], e); g = np.minimum(1, (0.32 / np.maximum(e, 1e-6)) ** 0.42); mixd *= g[:, None]
mixd += filt(mixd, 'highpass', 5500) * 0.35; mixd = np.tanh(mixd * 1.25) / 1.05
# hard silences: before the drop and before the climax the room is cut dead
def gate(b0, b1, tail=0.18): i, j = int(b0 * B * SR), int(b1 * B * SR); n = int(tail * SR); mixd[i:i + n] *= np.linspace(1, 0, n)[:, None] ** 2; mixd[i + n:j] = 0
gate(38, 40, 0.28); gate(122, 124, 0.25); gate(182.6, 184.4, 0.5)
i = int(190.4 * B * SR); n = int(0.9 * SR); mixd[i:i + n] *= np.linspace(1, 0, n)[:, None]; mixd[i + n:] = 0
mixd *= 0.89 / np.abs(mixd).max(); wavfile.write(sys.argv[1], SR, (mixd * 32767).astype(np.int16))
print({k: round(float(v), 1) for k, v in levels.items()})
for nm, p, q in (('intro', 0, 38), ('drop1', 40, 72), ('drop2', 72, 104), ('quiet', 104, 122), ('climax', 124, 164), ('bell', 164, 182)):
    s = mixd[int(p*B*SR):int(q*B*SR)].mean(1); P = np.abs(np.fft.rfft(s)) ** 2; f = np.fft.rfftfreq(len(s), 1/SR); tot = P.sum(); print(nm, 'rms %.1f' % (10*np.log10((s**2).mean()+1e-12)), ' '.join('%s %.0f%%' % (n, 100*P[(f>=lo)&(f<hi)].sum()/tot) for n, lo, hi in (('sub',20,80),('low',80,250),('lomid',250,800),('mid',800,2500),('hi',2500,7000),('air',7000,20000))))
0 and print({k: round(v, 1) for k, v in levels.items()}); print('len', N / SR)
