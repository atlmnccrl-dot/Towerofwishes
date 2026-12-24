# the compositor: takes + edit list + type -> frames. python3 comp.py render out.mp4 [jobs]  |  python3 comp.py sheet out.png f0 f1 step [cols]
import sys, os, json, glob, math, subprocess, functools
import numpy as np, cv2
from edl import CLIPS, B
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 60
FB = 30 # frames in a beat
END = int(round((CLIPS[-1][0] + CLIPS[-1][1]) * FB))
FONT = json.load(open('font.json'))
BAR = 116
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
SUN = (1085, 773)
@functools.lru_cache(8)
def calm(j): # a flash limiter: where part of the picture flickers fast, its brightness is eased over a third of a second
    from scipy.ndimage import gaussian_filter1d
    c = CL[j]; X = np.stack([cv2.GaussianBlur(cv2.resize(src(c['t'], c['i'] + f / 60), (64, 36), interpolation=cv2.INTER_AREA).max(2).astype(np.float32), (0, 0), 0.6) for f in range(c['e'] - c['s'])]) + 10; return np.clip(gaussian_filter1d(X, c['calm'], axis=0, mode='nearest') / X, 0.4, 1.7).astype(np.float32)
rg = np.random.default_rng(5); GRAIN = [cv2.GaussianBlur(rg.standard_normal((H + 200, W + 200)).astype(np.float32), (0, 0), 0.8) * 1.3 for _ in range(1)] * 8

# ---------------------------------------------------------------- the picture. Shot through the free lens: a gentle grade, letterbox, and a
# short kick only when a blow lands. The game's own camera (hud): exactly as the game draws it, no grade, no shake
KICK = [(int(round(b * FB)), a) for c in CL for b, a in c.get('hits', [])]
def frame(n):
    j = next((i for i, c in enumerate(CL) if c['s'] <= n < c['e']), len(CL) - 1); c = CL[j]; f = n - c['s']; L = c['e'] - c['s']
    if c['t'] and not c.get('logo'):
        im0 = src(c['t'], c['i'] + f / 60)
        if c.get('calm'): im0 = np.clip(im0 * cv2.resize(calm(j)[f], (W, H), interpolation=cv2.INTER_CUBIC)[..., None], 0, 255).astype(np.uint8)
        if c['hud']: im = lutc(j)[im0]
        else:
            sx = sy = rot = punch = 0.0
            for a, amp in KICK:
                q = n - a
                if 0 <= q < 26 and c['s'] <= a: e = 17 * amp * math.exp(-q / 6.0); s = math.cos(q * 1.9); sx += e * s * 0.6; sy += e * s; rot += e * 0.012 * math.cos(q * 1.3); punch += 0.035 * amp * math.exp(-q / 5.0)
            z = 1.02 + 0.018 * f / max(1, L) + punch + (abs(sx) + abs(sy)) / 900
            M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, z); M[0, 2] += sx; M[1, 2] += sy; im = lutc(j)[cv2.warpAffine(im0, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)] * VIG
        if c['fi']: im *= soft(f / 60 / c['fi'])
        if c.get('fo'): im *= soft((c['e'] - n) / 60 / c['fo'])
    else: im = np.zeros((H, W, 3), np.float32)
    if c.get('logo'): im = logo(j, f, L)
    if c.get('studio'):
        put(im, word('BLEDINK STUDIOS', 8, 'cream'), W / 2, H / 2, 1.0, soft((f - 8) / 20) * soft((L - 10 - f) / 24), glow=0.18, gcol=(60, 90, 140))
    b = int(BAR * c['bars'])
    if b and not c.get('logo'): im[:b] = 0; im[H - b:] = 0
    g = GRAIN[n % 8]; dx, dy = int(rnd(n, 8) * 200), int(rnd(n, 9) * 200)
    return np.clip(im + (g[dy:dy + H, dx:dx + W, None] if c['t'] and not c['hud'] else 0), 0, 255).astype(np.uint8)
def logo(j, f, L): # the name out of black, struck like a bell; then the city, and its first light
    c = CL[j]; im0 = src(c['t'], c['i'] + f / 60).copy(); p = im0[405:470, 255:315]; q = cv2.medianBlur(p, 31); p[:] = np.where((np.abs(p.astype(np.int16) - q).max(2, keepdims=True) > 10), q, p); im = lut(1.15, 0.2)[im0] * VIG # (a lone star sat right beside the tagline)
    k = soft((f - 50) / 95); im = sunrise(im, k, f) * (0.72 * soft((f - 22) / 70)); embers(im, f + 200, 0.55 * soft((f - 40) / 80), 7, 44)
    shade = np.exp(-((GX - LX) / 760) ** 2 - ((GY - 340) / 230) ** 2)[..., None]; im *= 1 - 0.35 * shade
    out = soft((L - f) / 16); wd = word('BELLMOURN', 23, 'bronze', 1.0); s = 1.05 - 0.05 * out3(f / 70); al = soft((f + 3) / 7)
    put(im, wd, LX, LY, s, al, 0.95 * math.exp(-f / 11), glow=0.7, gcol=(60, 140, 255))
    g = (f - 45) / 60.0 # one sweep of light along the metal
    if 0 < g < 1: m = wd[3]; h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; band = np.exp(-(((xx - yy * 0.6) - g * w * 1.15) / 46.0) ** 2) * m; x0, y0 = int(LX - w / 2), int(LY - h / 2); xa, xb = max(0, x0), min(W, x0 + w); im[y0:y0 + h, xa:xb] += (band[:, xa - x0:xb - x0] * 170)[..., None]
    n = int(560 * out3((f - 16) / 34)); y = LY + 81 + 34
    if n > 0: im[y:y + 4, LX - n:LX + n] = hexc('#c8242a')
    put(im, word('RING THE BELL. BRING THE DAWN.', 7, 'cream'), LX, LY + 176, 1.0, 1.0, glow=0.3, gcol=(60, 120, 200), wipe=(f - 40) / 36 if f < 80 else None)
    return im * out
LX = 960; LY = 262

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
