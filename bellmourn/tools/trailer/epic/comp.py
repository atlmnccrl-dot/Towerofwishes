# the compositor: takes + edit list + type -> frames. python3 comp.py render out.mp4 [jobs]  |  python3 comp.py sheet out.png f0 f1 step [cols]
import sys, os, json, glob, math, subprocess, functools
import numpy as np, cv2
from edl import CLIPS, B
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 60
FB = 24 # frames in a beat
END = int(round((CLIPS[-1][0] + CLIPS[-1][1]) * FB))
FONT = json.load(open('font.json'))
BAR = 138
cl = lambda v, a=0.0, b=1.0: max(a, min(b, v))
soft = lambda k: (lambda q: q * q * (3 - 2 * q))(cl(k))
out3 = lambda k: 1 - (1 - cl(k)) ** 3
hexc = lambda h: np.array([int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)], np.float32) # BGR
def rnd(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)

# ---------------------------------------------------------------- the takes
@functools.lru_cache(None)
def take(t):
    hd = f'hd/{t}'
    if os.path.exists(hd + '/from.txt') and os.path.exists(hd + '/00000.jpg'): return hd, 1, float(open(hd + '/from.txt').read()), len(glob.glob(hd + '/*.jpg'))
    fs = sorted(int(os.path.basename(f)[:-4]) for f in glob.glob(f'lo/{t}/*.jpg')); return f'lo/{t}', 6, fs, len(fs)
@functools.lru_cache(6)
def load(p): im = cv2.imread(p); return im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_NEAREST)
def src(t, sec):
    d, st, fr, n = take(t)
    if st == 1: k = int(cl(round((sec - fr) * 60), 0, n - 1)); return load(f'{d}/{k:05d}.jpg')
    k = min(fr, key=lambda q: abs(q - sec * 60)); return load(f'{d}/{k:05d}.jpg')
CL = [dict(s=int(round(s * FB)), e=int(round((s + n) * FB)), t=t, i=i, **{'hit': 0, 'hud': 0, 'zoom': 0.03, 'slam': 0, 'white': 0, 'fi': 0, 'sun': 0, 'ev': None, 'bars': 0 if (o.get('hud') or o.get('sun') or not t) else 1, **o}) for s, n, t, i, o in CLIPS]
@functools.lru_cache(None)
def expo(j): # a dark shot is lifted a little, a bright one held back, so neighbours cut together
    c = CL[j]; ls = []
    for q in (0.2, 0.5, 0.8): a = cv2.resize(src(c['t'], c['i'] + q * (c['e'] - c['s']) / 60), (160, 90), interpolation=cv2.INTER_AREA); ls.append(np.percentile(a.max(2), 90))
    p = float(np.mean(ls)); return c['ev'] or cl((150 / max(p, 20)) ** 0.6, 0.84, 1.75)

# ---------------------------------------------------------------- the type: the game's own 5x7 letters, cast in bronze
CAST = ['#fff1c8', '#ffd27a', '#f0c27a', '#d9a25a', '#c9924a', '#8f6430', '#5a3c1c']
def bits(text):
    m = np.zeros((7, max(1, len(text) * 6 - 1)), np.uint8)
    for i, ch in enumerate(text):
        gl = FONT.get(ch, FONT['?'])
        for r in range(7):
            for b in range(5):
                if gl[r] & (16 >> b): m[r, i * 6 + b] = 1
    return m
@functools.lru_cache(256)
def word(text, sc, style='bronze', glow=1.0):
    m = bits(text); pad = int(sc * 3 + 24); h, w = 7 * sc + 2 * pad, m.shape[1] * sc + 2 * pad
    a = np.zeros((h, w), np.float32); big = np.kron(m, np.ones((sc, sc), np.uint8)); a[pad:pad + 7 * sc, pad:pad + big.shape[1]] = big
    col = np.zeros((h, w, 3), np.float32)
    for r in range(7):
        y0 = pad + r * sc; col[y0:y0 + sc] = hexc(CAST[r]) if style == 'bronze' else hexc('#f2ece0') * (1 - 0.03 * r) if style == 'cream' else hexc(style) * (1.12 - 0.07 * r)
    if style == 'bronze': # each cast block catches the light on its top edge and drops off at its foot
        q = max(1, sc // 7)
        for r in range(7): y0 = pad + r * sc; up = np.zeros(w); 
        above = np.zeros_like(a); above[q:] = a[:-q]; lip = np.clip(a - above, 0, 1); below = np.zeros_like(a); below[:-q] = a[q:]; foot = np.clip(a - below, 0, 1)
        col = col * (1 - 0.42 * foot[..., None]) + lip[..., None] * np.array([70, 60, 45], np.float32)
    rimw = max(2, sc // 4); rim = cv2.dilate(a, np.ones((2 * rimw + 1, 2 * rimw + 1), np.uint8)); sh = np.zeros_like(a); o = max(2, sc // 3); sh[o:, o:] = rim[:-o, :-o]
    A = np.maximum(rim, sh * 0.8); rgb = col * a[..., None] + (1 - a[..., None]) * np.array([14, 8, 22], np.float32) * (1 if style == 'bronze' else 0.5)
    g = cv2.GaussianBlur(a, (0, 0), max(6, sc * 1.1)) * glow
    return (np.clip(rgb, 0, 255) * A[..., None]).astype(np.float32), A.astype(np.float32), g.astype(np.float32), a
def put(im, wd, cx, cy, s=1.0, al=1.0, hot=0.0, glow=0.35, gcol=(70, 150, 255), split=0.0, wipe=None):
    rgb, A, g, a = wd; h, w = A.shape
    if s < 0.02 or al <= 0: return
    M = np.array([[s, 0, 0], [0, s, 0]], np.float32); ww, hh = int(math.ceil(w * s)), int(math.ceil(h * s)); x0, y0 = int(round(cx - ww / 2)), int(round(cy - hh / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
    if xa >= xb or ya >= yb: return
    M[0, 2], M[1, 2] = x0 - xa, y0 - ya; sz = (xb - xa, yb - ya); it = cv2.INTER_NEAREST if abs(s - 1) < 1e-6 else cv2.INTER_LINEAR
    R, AA, GG = cv2.warpAffine(rgb, M, sz, flags=it), cv2.warpAffine(A, M, sz, flags=it) * al, cv2.warpAffine(g, M, sz) * al
    if wipe is not None: k = np.clip((wipe * (sz[0] + 200) - np.arange(sz[0])) / 200, 0, 1).astype(np.float32); AA = AA * k; GG = GG * k; R = R * k[None, :, None]
    roi = im[ya:yb, xa:xb]; roi *= (1 - AA)[..., None]; roi += R * al
    if hot > 0: roi += (cv2.warpAffine(a, M, sz, flags=it) * al * hot * 255)[..., None]
    if glow: roi += GG[..., None] * np.array(gcol, np.float32) * glow
    if split >= 1: d = int(split); roi[:, d:, 2] = np.maximum(roi[:, d:, 2], (R[:, :-d, 2] * al * 0.8)); roi[:, :-d, 0] = np.maximum(roi[:, :-d, 0], R[:, d:, 0] * al * 0.8)

# ---------------------------------------------------------------- the words. kind, first beat, last beat, lines...
T = []
def say(a, b, text, y=815, sc=7, col='cream', sub=None): T.append(dict(k='say', a=a, b=b, x=text, y=y, sc=sc, col=col, sub=sub))
def slam(a, b, lines, sc, y=540, gap=9.5, **o): T.append(dict(k='slam', a=a, b=b, x=lines, sc=sc, y=y, gap=gap, **o))
def name(a, b, text, col): T.append(dict(k='name', a=a, b=b, x=text, col=col))
def boss(a, b, text, col='#e8b860', sc=10): T.append(dict(k='boss', a=a, b=b, x=text, col=col, sc=sc))
say(1.2, 7.7, 'ONE HUNDRED NIGHTS AGO,', y=808); say(4, 7.7, 'THE BELL FELL SILENT.', y=880); say(8.4, 11.9, 'THE PEOPLE HAVE NO VOICES NOW.'); say(12.6, 15.95, 'ONLY EYES.', col='#ff4038', sc=9)
say(16.6, 21.7, 'THE KEYS STAY WITH ME. SO DO YOU.', col='#ffc070', sub='THE GAOLER', y=805); say(22.6, 27.7, 'NO SONG CROSSES MY PASS.', col='#b8e6ff', sub='THE HOARFROST KING', y=805); say(28.6, 33.7, 'I AM THE END OF EVERY TOLL.', col='#ff7050', sub='THE WHEEL', y=805)
slam(40, 42, ['NINE', 'WARDENS.'], 30)
for a, b, n, c in ((42, 46, 'CARMINE', '#e8323a'), (46, 48, 'KESTREL', '#c8d8e8'), (48, 50, 'VESPER', '#58c8a0'), (50, 52, 'BRAM', '#ff9a40'), (52, 54, 'SISTER ASH', '#ffe08a'), (54, 56, 'HOLLIS', '#70c8c0'), (56, 58, 'MOTHER WREN', '#c890f0'), (58, 60, 'ODRAN', '#e8c060'), (60, 62, 'ISOLDE', '#a8d8f0')): name(a, b, n, c)
slam(62, 66, ['BURN.'], 14, y=890, col='#ff9a40'); slam(66, 69, ['FREEZE.'], 14, y=890, col='#a8e0ff'); slam(69, 72, ['STRIKE.'], 14, y=890, col='#ffe89a')
slam(72, 74, ['TWENTY-SIX', 'BOSSES.'], 27)
for a, b, n in ((74, 77, 'THE DROWNED KING-CRAB'), (77, 80, 'THE STILLED RONIN'), (80, 82, 'THE PYRE SAINT'), (82, 85, 'THE BELLFOUNDER'), (85, 88, 'THE HOLLOW MOTHER'), (88, 90, 'SAINT SILENCE'), (90, 92, 'THE HARBORMASTER'), (92, 95, 'THE HOARFROST KING'), (95, 97, 'THE CLOCKMASTER'), (97, 100, 'THE HOLLOW ARCHON'), (100, 104, 'THE FIRST SHEPHERD')): boss(a, b, n)
slam(104, 107, ['ONE BELL.'], 26, y=500); say(108.6, 111.8, 'I WAS THE DAWN.', col='#fff0b0', sc=9); say(112.5, 115.8, 'YOU MADE ME A BELL.', col='#fff0b0', sc=9)
slam(130, 132, ['FALL.'], 30, col='#e8323a'); slam(134, 136, ['RISE.'], 30); slam(138, 140, ['AGAIN.'], 30)
T.append(dict(k='logo', a=169.4, b=183, x='')); T.append(dict(k='tag', a=174.5, b=183, x='RING THE BELL. BRING THE DAWN.'))
say(185.2, 187.9, 'IT IS SO GLAD YOU CAME.', y=850, sc=6); T.append(dict(k='card', a=190.9, b=194, x='BLEDINK STUDIOS'))
SHAKES = [(c['s'], 15.0) for c in CL if c['hit']] + [(int(t['a'] * FB) + 4, 20.0) for t in T if t['k'] == 'slam' and t['sc'] > 20] + [(188 * FB, 26.0)]

def draw_type(im, n):
    for t in T:
        a, b = int(round(t['a'] * FB)), int(round(t['b'] * FB))
        if not a <= n < b: continue
        f = n - a; left = b - n; k = t['k']
        if k == 'say': # the letters come up one after another, like breath
            al = cl(left / 8) if b % FB or t['b'] < 30 else 1.0; wd = word(t['x'], t['sc'], t['col'], 1.0); put(im, wd, W / 2, t['y'], 1.0, al, glow=0.28, gcol=(90, 120, 170) if t['col'] == 'cream' else tuple(hexc(t['col']) * 0.8), wipe=f / 26)
            if t['sub']: put(im, word(t['sub'], 4, '#b8a888', 0.6), W / 2, t['y'] + 62, 1.0, al * soft((f - 16) / 14), glow=0)
        elif k == 'slam':
            s = 1 + 1.5 * (1 - out3(f / 5)) + 0.0006 * f; al = cl((f + 1) / 3); hot = 0.9 * math.exp(-max(0, f - 4) / 4.5) if f >= 3 else 0.2; N = len(t['x'])
            for i, L in enumerate(t['x']):
                wd = word(L, t['sc'], t.get('col') or 'bronze'); put(im, wd, W / 2, t['y'] + (i - (N - 1) / 2) * t['sc'] * t['gap'], s, al, hot * (1 if t['sc'] > 20 else 0.7), glow=0.55 if t['sc'] > 20 else 0.3, gcol=(40, 110, 255) if not t.get('col') else tuple(hexc(t['col']) * 0.8), split=(9 - f) * 1.6 if f < 9 else 0)
        elif k in ('name', 'boss'):
            sc = 13 if k == 'name' else t['sc']; wd = word(t['x'], sc, 'cream' if k == 'name' else 'bronze'); w = wd[1].shape[1]; e = out3((f + 1) / 6)
            cx = 120 + (w / 2 - sc * 3 - 24) - (1 - e) * 260 if k == 'name' else W / 2; cy = 832 if k == 'name' else 850
            put(im, wd, cx, cy, 1.0 if k == 'name' or f > 4 else 1 + 0.7 * (1 - e), cl((f + 1) / 3), 0.8 * math.exp(-f / 3.5), glow=0.4, gcol=tuple(hexc(t['col']) * 0.8), split=(7 - f) * 2 if f < 7 else 0)
            L = int((w - 2 * (sc * 3 + 24)) * out3((f - 1) / 9)); y = cy + int(sc * 3.5) + 18; x0 = 120 if k == 'name' else W // 2 - L // 2
            if L > 4: im[y:y + 6, x0:x0 + L] = hexc(t['col'] if k == 'name' else '#c8242a')
        elif k == 'logo':
            al = soft(f / 26) * soft(left / 24); sc = 23; LX = 700; wd = word('BELLMOURN', sc, 'bronze', 1.0); s = 1.06 - 0.06 * out3(f / 80) + 0.00008 * f; put(im, wd, LX, 430, s, al, 0.9 * math.exp(-f / 14), glow=0.75, gcol=(60, 140, 255))
            g = ((f - 60) / 70.0) # one sweep of light along the metal
            if 0 < g < 1:
                m = wd[3]; h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; band = np.exp(-(((xx - yy * 0.6) - g * w * 1.15) / 46.0) ** 2) * m; x0, y0 = int(LX - w / 2), int(430 - h / 2); xa, xb = max(0, x0), min(W, x0 + w); im[y0:y0 + h, xa:xb] += (band[:, xa - x0:xb - x0] * al * 190)[..., None]
            L = int(470 * out3((f - 14) / 40)); y = 430 + int(sc * 3.5) + 44
            for q, c in ((0, '#c8242a'), (4, '#5a1014')): im[y + q:y + q + 4, LX - 40 - L:LX - 40] = im[y + q:y + q + 4, LX - 40 - L:LX - 40] * (1 - al) + hexc(c) * al; im[y + q:y + q + 4, LX + 40:LX + 40 + L] = im[y + q:y + q + 4, LX + 40:LX + 40 + L] * (1 - al) + hexc(c) * al
            u = 8; sw = math.sin(f / 60 * 2.6) * (0.9 * math.exp(-f / 150) + 0.35)
            for r, row in enumerate(['..###..', '.#####.', '.#####.', '.#####.', '#######', '...#...']):
                off = int(round(sw * r * 0.45)) * u
                for q, ch in enumerate(row):
                    if ch == '#': x, yy = LX + (q - 3) * u - u // 2 + off, y + (r - 3) * u + 4; im[yy:yy + u, x:x + u] = im[yy:yy + u, x:x + u] * (1 - al) + hexc('#c8242a' if r == 4 else '#f0c27a' if q < 3 and r < 4 else '#c9924a') * al
        elif k == 'tag': put(im, word(t['x'], 6, 'cream'), 700, 630, 1.0, soft(left / 24), glow=0.3, gcol=(60, 120, 200), wipe=f / 50)
        elif k == 'card': put(im, word(t['x'], 8, 'cream'), W / 2, H / 2, 1.0, soft(f / 14) * soft((left - 4) / 16), glow=0.2, gcol=(60, 90, 140))

# ---------------------------------------------------------------- embers: square sparks that ride over the black cards and the dawn
def embers(im, n, k, seed=0, count=70):
    for i in range(count):
        life = 90 + 120 * rnd(i, seed); p = (n + rnd(i, seed + 1) * life) % life; q = p / life; x = rnd(i, seed + 2) * W + math.sin(n / 40 + i) * 30 + q * 120 * (rnd(i, seed + 5) - 0.3); y = H * (1.05 - q * (0.5 + 0.7 * rnd(i, seed + 3))); s = 3 + int(rnd(i, seed + 4) * 3) * 2; a = k * math.sin(math.pi * q) * (0.6 + 0.4 * math.sin(n / 5 + i))
        x, y = int(x) // 3 * 3, int(y) // 3 * 3
        if 0 < x < W - s and 0 < y < H - s and a > 0: im[y:y + s, x:x + s] += np.array([40, 130, 255], np.float32) * a
vy, vx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - 0.22 * np.clip(((vx / W - .5) ** 2 * 3.2 + (vy / H - .5) ** 2 * 2.6), 0, 1) ** 1.1)[..., None].astype(np.float32); GX = vx; GY = vy
lx = np.arange(256) / 255.0
def lut(ev, con=0.16, sat=1.0): v = np.clip(lx * ev, 0, 1.4); v = v / (1 + np.maximum(v - 0.75, 0) * 0.55); s = v * v * (3 - 2 * np.clip(v, 0, 1)); return (np.clip(v * (1 - con) + s * con, 0, 1) * 255).astype(np.float32)
@functools.lru_cache(200)
def lutc(j): c = CL[j]; return lut(expo(j) if not c['hud'] else (c['ev'] or 1.0), 0.0 if c['hud'] else c.get('con', 0.22))
def sunrise(im, k, n): # the moon behind the tower turns to a low sun; the sky opens from violet to gold, the roofs stay dark
    cx, cy = SUN; Lm = im.mean(2); m = np.clip((Lm - 30) / 34, 0, 1); m = m * m * (3 - 2 * m) * np.clip(1 - (im[..., 2] - im[..., 0] - 34) / 26, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.2); k *= 0.88
    y = np.clip(GY / (H * 0.66), 0, 1)[..., None]; top, mid, low = np.array([104, 52, 70], np.float32), np.array([96, 98, 214], np.float32), np.array([104, 186, 255], np.float32)
    sky = np.where(y < 0.5, top + (mid - top) * (y * 2), mid + (low - mid) * (y * 2 - 1)); dd = np.sqrt((GX - cx) ** 2 + ((GY - cy) * 1.1) ** 2); halo = (np.exp(-dd / 240) * 0.75 + np.exp(-dd / 800) * 0.26)[..., None]
    lit = sky * (0.55 + 0.45 * np.clip(Lm / 80, 0, 1.6))[..., None] + np.array([130, 205, 255], np.float32) * halo
    q = m[..., None] * k; out = im * (1 - q * 0.86) + lit * q * 0.86 # the sky
    sm = cv2.resize(m * np.exp(-(dd / 360) ** 2), (480, 270), interpolation=cv2.INTER_AREA); acc = np.zeros((270, 480), np.float32); s = 1.0
    for i in range(26): M = np.array([[s, 0, cx / 4 * (1 - s)], [0, s, cy / 4 * (1 - s)]], np.float32); acc += cv2.warpAffine(sm.astype(np.float32), M, (480, 270)) * (0.93 ** i); s *= 1.085
    rays = cv2.resize(cv2.GaussianBlur(acc, (0, 0), 1.4), (W, H)) * 0.030; haze = np.clip(1 - np.abs(GY - H * 0.66) / (H * 0.4), 0, 1) ** 2 * 0.045
    out += np.array([78, 156, 255], np.float32) * ((rays * (0.35 + 0.65 * m) + haze * (1 - m)) * k)[..., None]; return out
SUN = (1600, 350)
@functools.lru_cache(8)
def calm(j): # a flash limiter: where part of the picture flickers fast, its brightness is eased over a third of a second
    from scipy.ndimage import gaussian_filter1d
    c = CL[j]; X = np.stack([cv2.GaussianBlur(cv2.resize(src(c['t'], c['i'] + f / 60), (64, 36), interpolation=cv2.INTER_AREA).max(2).astype(np.float32), (0, 0), 0.6) for f in range(c['e'] - c['s'])]) + 10; return np.clip(gaussian_filter1d(X, c['calm'], axis=0, mode='nearest') / X, 0.4, 1.7).astype(np.float32)
def frame(n):
    j = next((i for i, c in enumerate(CL) if c['s'] <= n < c['e']), len(CL) - 1); c = CL[j]; f = n - c['s']; L = c['e'] - c['s']; beat = n / FB
    sx = sy = rot = 0.0
    for a, amp in SHAKES:
        q = n - a
        if 0 <= q < 34: e = amp * math.exp(-q / 7.5); sx += e * (rnd(n, 1) * 2 - 1); sy += e * (rnd(n, 2) * 2 - 1); rot += e * 0.022 * (rnd(n, 3) * 2 - 1)
    if c['t']:
        im0 = src(c['t'], c['i'] + f / 60)
        if c.get('calm'): im0 = np.clip(im0 * cv2.resize(calm(j)[f], (W, H), interpolation=cv2.INTER_CUBIC)[..., None], 0, 255).astype(np.uint8)
        if c['hud']: im = lutc(j)[im0]
        else:
            drop = 40 <= beat < 104 or 124 <= beat < 156; z = 1.025 + c['zoom'] * f / max(1, L) + (0.055 if c['hit'] else 0.03 if drop else 0) * math.exp(-f / 5.0) + (0.016 * math.exp(-(n % FB) / 6.0) if drop and f >= FB else 0) + (abs(sx) + abs(sy)) / 700
            def warp(zz, dx=0): M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, zz); M[0, 2] += sx + dx; M[1, 2] += sy; return cv2.warpAffine(im0, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            blur = (0.13 if c['hit'] else 0.07) * (1 - f / 4) if drop and f < 4 and L > 12 else 0
            if blur > 0: im1 = np.mean([warp(z * (1 + blur * q / 5)) for q in range(6)], axis=0).astype(np.uint8)
            else: im1 = warp(z)
            sp = int(round((11 if c['hit'] else 5) * (1 - f / 7))) if drop and f < 7 and L > 12 else 0
            if sp > 0: im1 = im1.copy(); im1[:, sp:, 2] = im1[:, :-sp, 2].copy(); im1[:, :-sp, 0] = im1[:, sp:, 0].copy()
            im = lutc(j)[im1]
        if c.get('sat'): g0 = im.mean(2, keepdims=True); im = np.clip(g0 + (im - g0) * c['sat'], 0, 255)
        if c['sun']: im = sunrise(im, soft((f / 60 - 0.5) / 4.6), n); embers(im, n, 0.5 * soft((f - 60) / 120), 7, 40)
        if not c['hud']: im = im * VIG
        if c['fi']: im *= soft(f / 60 / c['fi'])
        if c['sun']: im *= soft((c['e'] - n) / 26)
        if c['white']: k = soft((f / L - c['white']) / (1 - c['white'])) ; im = im * (1 - k) + 255 * k
        if c['hit'] and beat > 10: im += 255 * 0.30 * math.exp(-f / 3.2)
        for t in T: # a shade under the lower lines
            if t['k'] in ('say', 'boss', 'name') and t['a'] * FB <= n < t['b'] * FB: im *= SHADE; break
    else:
        im = np.zeros((H, W, 3), np.float32)
        if c['slam']:
            nx = CL[j + 1]; bg = BGC(j); k = 0.34 * (0.6 + 0.8 * math.exp(-max(0, f - 4) / 9)); im += bg * k; embers(im, n, 0.9, j, 90); r = (f - 4) * 46.0
            if r > 0: d = np.abs(np.sqrt((GX - W / 2) ** 2 + ((GY - H / 2) * 1.5) ** 2) - r); im += np.array([60, 140, 255], np.float32) * (np.exp(-(d / 26) ** 2) * 0.75 * math.exp(-f / 11))[..., None]
        elif 164 <= beat < 167: im += 255 * math.exp(-f / 9.0) * np.array([0.72, 0.9, 1.0], np.float32)
    bars = c['bars']
    if c['hud'] and CL[j - 1]['bars'] and L > 48: bars = 1 - out3(f / 9)
    if bars > 0: b = int(BAR * bars); im[:b] = 0; im[H - b:] = 0
    draw_type(im, n)
    if n > END - 6: im *= (END - n) / 6
    g = GRAIN[n % 8]; dx, dy = int(rnd(n, 8) * 200), int(rnd(n, 9) * 200)
    return np.clip(im + g[dy:dy + H, dx:dx + W, None], 0, 255).astype(np.uint8)
SHADE = (1 - 0.42 * np.clip((GY - H * 0.60) / (H * 0.2), 0, 1) ** 1.2)[..., None].astype(np.float32)
@functools.lru_cache(4)
def BGC(j): nx = CL[j + 1]; a = cv2.resize(src(nx['t'], nx['i'] + 0.2), (480, 270), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(a, (0, 0), 7); return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * np.array([0.8, 0.8, 1.25], np.float32) * VIG
rg = np.random.default_rng(5); GRAIN = [cv2.GaussianBlur(rg.standard_normal((H + 200, W + 200)).astype(np.float32), (0, 0), 0.8) * 1.3 for _ in range(1)] * 8

if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        o, a, b, st = sys.argv[2], *map(int, sys.argv[3:6]); cols = int(sys.argv[6]) if len(sys.argv) > 6 else 6; fs = list(range(a, b, st)); w, h = 1920 // cols, int(1920 / cols * 9 / 16); im = np.zeros(((len(fs) + cols - 1) // cols * h, cols * w, 3), np.uint8)
        for i, n in enumerate(fs): im[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = cv2.resize(frame(n), (w, h), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{n / FB:.1f}', (i % cols * w + 4, i // cols * h + 14), 0, 0.42, (0, 255, 255), 1)
        cv2.imwrite(o, im)
    elif sys.argv[1] == 'part':
        o, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); crf = os.environ.get('CRF', '18')
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', os.environ.get('PRE', 'medium'), '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '120', '-threads', '1', o], stdin=subprocess.PIPE); lum = []
        for n in range(a, b): im = frame(n); p.stdin.write(im.tobytes()); lum.append([n] + [float(v) for v in cv2.resize(im, (4, 3), interpolation=cv2.INTER_AREA).max(2).ravel()])
        p.stdin.close(); p.wait(); json.dump(lum, open(o + '.lum.json', 'w'))
