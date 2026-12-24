# check.py video.mp4 : flash safety, black and frozen stretches, cuts on the beat, loudness
import sys, subprocess, numpy as np, re
from edl import CLIPS, B
v = sys.argv[1]; w, h = 64, 36
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', v, '-vf', f'scale={w}:{h}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32) / 255; n = len(a); lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); L = lin @ np.array([0.2126, 0.7152, 0.0722])
print('frames', n, 'seconds', round(n / 60, 2))
# WCAG general flash: a pair of opposing changes of 10% relative luminance (darker side under 0.8) over a quarter of the picture; more than 3 in any second fails
def flashes(X, thr, darkmax=0.8):
    ext = X[0].copy(); d = np.zeros(X.shape[1:], np.int8); ev = np.zeros(X.shape, np.int8); hi, lo = X[0].copy(), X[0].copy()
    for t in range(1, len(X)):
        x = X[t]; hi = np.maximum(hi, x); lo = np.minimum(lo, x); up = (x - lo >= thr) & (d != 1) & (lo < darkmax); dn = (hi - x >= thr) & (d != -1) & (x < darkmax)
        ev[t][up] = 1; ev[t][dn] = -1; d[up] = 1; d[dn] = -1; hi = np.where(up | dn, x, hi); lo = np.where(up | dn, x, lo)
    return ev
ev = flashes(L, 0.10); area = np.stack([(ev == 1).mean((1, 2)), (ev == -1).mean((1, 2))], 1)
c = np.abs(ev).astype(np.int32).cumsum(0); worst = 0; bad = []
for t in range(60, n): 
    k = c[t] - c[t - 60]; share = (k >= 7).mean() # more than 3 pairs in a second, per spot
    if share > worst: worst = share; wt = t
    if share >= 0.25: bad.append(t)
print('more than 3 flashes a second: worst share of picture %.0f%% at %.1fs (limit 25%%)' % (worst * 100, wt / 60 if worst else 0), 'FAIL' if bad else 'ok', [round(bad[0] / 60, 1), round(bad[-1] / 60, 1)] if bad else '')
R = lin[..., 0]; S = lin.sum(3) + 1e-6; red = np.where(R / S >= 0.8, np.clip((R - lin[..., 1] - lin[..., 2]) * 320, 0, None), 0); er = flashes(red / 320, 20 / 320, 9); cr = np.abs(er).astype(np.int32).cumsum(0); wr = max((((cr[t] - cr[t - 60]) >= 7).mean(), t) for t in range(60, n)); print('red flashes: worst share %.0f%% at %.1fs' % (wr[0] * 100, wr[1] / 60))
m = L.mean((1, 2)); blk = m < 0.0008; runs = []; s = None
for t in range(n + 1):
    q = t < n and blk[t]
    if q and s is None: s = t
    if not q and s is not None: runs.append((round(s / 60, 2), round((t - s) / 60, 2))); s = None
print('black stretches (start, length):', [r for r in runs if r[1] > 0.1])
d = np.abs(np.diff(a, axis=0)).mean((1, 2, 3)); same = [t for t in range(1, n - 1) if d[t] < 1e-6 and not blk[t]]; print('repeated frames outside black:', len(same))
hits = 0; tot = 0
for b, k, t, i, o in CLIPS[1:]:
    f = int(round(b * B * 60))
    if f < n: tot += 1; hits += d[max(0, f - 2):f + 2].max() >= np.partition(d[max(0, f - 12):f + 12], -3)[-3]
print('cuts landing on their beat: %d of %d' % (hits, tot))
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr; print(re.findall(r'I:\s+\S+ LUFS|LRA:\s+\S+ LU|Peak:\s+\S+ dBFS', r)[-3:])
r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,duration,bit_rate:format=size', '-of', 'compact', v], stdout=subprocess.PIPE, text=True).stdout; print(r)
if len(sys.argv) > 2:
    sh = np.array([0.0] * 60 + [((c[t] - c[t - 60]) >= 7).mean() for t in range(60, n)]); s = None
    for t in range(n + 1):
        q = t < n and sh[t] >= 0.2
        if q and s is None: s = t
        if not q and s is not None: pk = s + int(sh[s:t].argmax()); print('risky %.1f-%.1f beats, worst %.0f%%; the second before it holds:' % (s / 30, t / 30, sh[s:t].max() * 100), [(round(b, 1), k) for b, l, k, _, _ in CLIPS if (b + l) * 30 > pk - 60 and b * 30 < pk]); s = None
