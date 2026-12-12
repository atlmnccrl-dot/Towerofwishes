"""Act III regular enemies of the Hollow Archive, built from the author's two reference pictures
(the figures already cut from them in assets/chars/) with recolouring and pixel work:

- Page Wraith   <- Varric's hooded figure: legless, pale, its robe coming apart into pages
- Ink Hound     <- the Ancient Guardian, shrunk to a crawling beast of ink with a cyan eye
- Chained Reader <- Lys: ash-grey, the staff replaced by a chain, an open book in her hands
- Bookbound Sentinel <- Baird: grey stone, the shield turned into a great book, books at the belt

Writes assets/chars/act3/<id>_body.png, <id>_idle.png, adds rigs and anims to rigs.json /
anims.json there, and portraits <id>_turn.png / <id>_panel.png in assets/portraits/.
Run from tools/ (it imports build_variants).
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import cv2
from build_variants import ss, warp_frames, TAU

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, 'assets', 'chars')
OUT = os.path.join(CH, 'act3')
POR = os.path.join(ROOT, 'assets', 'portraits')

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
PARCH = hexs('#2b2438', '#4a3f52', '#7a6a72', '#a8977f', '#cdbb98', '#e8dcc0', '#f7f0de')
INK = hexs('#07060c', '#100d19', '#1a1526', '#251f36', '#332a4a', '#463c66', '#5c5084')
SHEEN = hexs('#3c3358', '#56497e', '#7a67a8', '#a08ad0')
CYAN = hexs('#1e5a7a', '#359ae2', '#3fd2f2', '#8ff0ff', '#d8fbff')
GOLD = hexs('#6e3a1f', '#c3742a', '#f0b04a', '#ffe08a')
IRON = hexs('#1a1626', '#3a3550', '#6a6488', '#a39fc0')
DUST = hexs('#14121c', '#221e2b', '#332e3d', '#48424f', '#615a66', '#7e7682', '#a0989f')
STONE = hexs('#121018', '#1f1c27', '#2f2b38', '#433e4d', '#5a5465', '#746d7e', '#938c9c', '#b4aebb')
GHOST = hexs('#1b1830', '#2a2648', '#3d3763', '#55507f', '#7a74a4', '#a8a2c8', '#d6d2ea')
BOOKS = hexs('#6e1f3a', '#96154b', '#453d6e', '#5e3f83', '#3e4c89', '#7a3a2a', '#2f3e5a', '#5a2a48')
CRIM = hexs('#4a0f33', '#96154b', '#c32f63', '#ff7fb8')

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1)
    return R[np.floor(t).astype(int)]

def load(path, pad):
    """The source figure on a padded canvas: (rgba, mask, lum, hue, sat, X, Y) in its own pixels."""
    s = np.array(Image.open(path).convert('RGBA'))
    t, l, r, b = pad
    h, w = s.shape[:2]
    img = np.zeros((h + t + b, w + l + r, 4), np.uint8); img[t:t + h, l:l + w] = s
    hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2HSV).astype(int)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    return img, img[..., 3] > 0, img[..., :3].astype(np.float32).mean(2) / 255, hsv[..., 0], hsv[..., 1], xx - l, yy - t

class Canvas:
    def __init__(self, h, w): self.a = np.zeros((h, w, 4), np.uint8); self.h, self.w = h, w
    def put(self, x, y, c, al=255):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h: self.a[y, x, :3] = np.clip(c, 0, 255); self.a[y, x, 3] = al

def chain(cv, x0, y0, x1, y1, sag=0.0, col=IRON):
    n = int(math.hypot(x1 - x0, y1 - y0) / 4)
    for i in range(n + 1):
        t = i / max(1, n)
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        if i % 2 == 0:
            for dx, dy in ((-1, -1), (0, -2), (1, -1), (1, 1), (0, 2), (-1, 1), (-2, 0), (2, 0)):
                cv.put(x + dx, y + dy, col[2] if dy < 0 else col[1])
            cv.put(x, y - 2, col[3])
        else:
            for d in (-1, 0, 1): cv.put(x + d, y, col[2])

def book(cv, x, y, w, h, c):
    """A closed book on its side, spine out: cover, gilt bands, a cream page block at one end."""
    pw = max(3, w // 7)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge = yy in (y, y + h - 1) or xx in (x, x + w - 1)
            cv.put(xx, yy, c * (0.5 if edge else (1.25 if yy == y + 1 else (0.7 if yy >= y + h - 2 else 1.0))))
    for yy in range(y + 2, y + h - 2):
        for xx in range(x + w - pw, x + w - 1): cv.put(xx, yy, PARCH[5] if (yy - y) % 2 else PARCH[3])
    for gx in (x + 3, x + w - pw - 4):
        for yy in range(y + 1, y + h - 1): cv.put(gx, yy, GOLD[2] * (0.95 if yy < y + h / 2 else 0.7))

def open_book(cv, x, y, w, h, glow=True):
    """An open book seen from above and in front: two pages bowing to the spine, lines of writing."""
    for yy in range(h):
        for xx in range(w):
            cx = abs(xx - w / 2)
            curve = int(2 * (1 - cx / (w / 2)) ** 2)
            if yy < 2 + curve or yy >= h - 2: continue
            c = PARCH[5] if cx > 1.5 else PARCH[3]
            if 3 < yy < h - 4 and yy % 3 == 0 and 3 < cx < w / 2 - 3: c = CYAN[2] if glow else PARCH[2]
            if xx in (0, w - 1) or yy == h - 3: c = CRIM[1]
            cv.put(x + xx, y + yy, c)

def layers(*ls):
    out = np.zeros(ls[0].shape, np.float32)
    for L in ls:
        a = L[..., 3:4] / 255.0
        out[..., :3] = out[..., :3] * (1 - a) + L[..., :3] * a
        out[..., 3:4] = np.maximum(out[..., 3:4], L[..., 3:4])
    return out.astype(np.uint8)

def trim(img):
    ys, xs = np.where(img[..., 3] > 0)
    x0, y0 = int(xs.min()), int(ys.min())
    return img[y0:ys.max() + 1, x0:xs.max() + 1], x0, y0

def outline(img, col, inside=False):
    """A one-pixel rim in col around the silhouette, so a dark figure reads on the dark Archive."""
    a = img[..., 3] > 0
    k = np.ones((3, 3), np.uint8)
    edge = (a & ~cv2.erode(a.astype(np.uint8), k).astype(bool)) if inside else (cv2.dilate(a.astype(np.uint8), k).astype(bool) & ~a)
    out = img.copy(); out[edge, :3] = col; out[edge, 3] = 255
    return out

def portrait(img, fcx, fcy, w, h, dsize, poly, crop_size):
    im = Image.fromarray(img)
    crop = im.crop((fcx - crop_size // 2, fcy - int(crop_size * 0.4), fcx + crop_size // 2, fcy + int(crop_size * 0.6)))
    crop = crop.resize((dsize, dsize), Image.NEAREST)
    m = Image.new('L', (dsize, dsize), 0); hs = dsize / 2
    ImageDraw.Draw(m).polygon([(hs, 0), (dsize, hs), (hs, dsize), (0, hs)], fill=255)
    d = Image.new('RGBA', (dsize, dsize), (0, 0, 0, 0)); bgd = Image.new('RGBA', (dsize, dsize), (34, 28, 50, 255))
    bgd.alpha_composite(crop); d.paste(bgd, (0, 0), m)
    base = Image.new('RGBA', (w, h), (22, 20, 38, 255))
    x0, y0 = (w - dsize) // 2, (h - dsize) // 2
    base.alpha_composite(d, (x0, y0))
    ImageDraw.Draw(base).polygon([(x0 + hs, y0), (x0 + dsize, y0 + hs), (x0 + hs, y0 + dsize), (x0, y0 + hs)], outline=(150, 140, 170, 255))
    mm = Image.new('L', (w, h), 0); ImageDraw.Draw(mm).polygon(poly, fill=255); base.putalpha(mm)
    return base

RIGS, ANIMS = {}, {}
def finish(name, img, rig, field, crop_size):
    Image.fromarray(img).save(os.path.join(OUT, name + '_body.png'))
    frames, pad = warp_frames(img, field)
    Image.fromarray(np.concatenate(frames, axis=1)).save(os.path.join(OUT, name + '_idle.png'))
    rig['size'] = [img.shape[1], img.shape[0]]
    RIGS[name] = rig
    ANIMS[name + '_idle'] = {'w': frames[0].shape[1], 'h': frames[0].shape[0], 'frames': len(frames), 'pad': pad}
    fx, fy = rig['face']
    portrait(img, fx, fy, 92, 75, 74, [(12, 0), (91, 0), (79, 74), (0, 74)], crop_size).save(os.path.join(POR, name + '_turn.png'))
    portrait(img, fx, fy, 81, 72, 70, [(0, 0), (80, 0), (80, 71), (0, 71)], crop_size).save(os.path.join(POR, name + '_panel.png'))
    print(name, rig)

# =============================================================================================
# Page Wraith: Varric's hooded upper body, pale; below the waist it comes apart into pages
# =============================================================================================
def page_wraith():
    PT, PL, PR, PB = 10, 10, 10, 60
    src, A, lum, Hh, S, X, Y = load(os.path.join(CH, 'varric_body.png'), (PT, PL, PR, PB))
    Hh_, W_ = src.shape[:2]
    rnd = random.Random(31)
    mag = A & ((Hh > 140) | (Hh < 5)) & (S > 90)
    tear = 176 + 14 * np.sin(Y * 0.21) + 8 * np.sin(Y * 0.057 + 1.3)
    cape = A & ((X > tear) | (mag & (X > 148)))
    out = np.zeros((Hh_, W_, 3), np.float32)
    out[A] = ramp(GHOST, 0.1 + lum * 2.2)[A]
    out[cape] = ramp(PARCH, 0.2 + lum * 1.1)[cape]
    for y in range(0, Hh_, 5):                       # lines of writing on the page cape
        x = 0
        while x < W_:
            n = rnd.randint(3, 10)
            if rnd.random() < 0.65:
                m = cape[y, x:x + n] & (lum[y, x:x + n] > 0.3)
                seg = out[y, x:x + n]; seg[m] = seg[m] * 0.6
            x += n + rnd.randint(1, 4)
    scarf = mag & (Y > 35) & (Y < 95) & (X > 40) & (X < 135)
    out[scarf] = ramp(CYAN, lum * 0.75)[scarf]   # where the Archivist wears crimson, the wraiths wear the Archive's cyan
    # the face: the hood's own shadow, deepened, and its red eyes turned to cold cyan points
    face = A & (X > 56) & (X < 88) & (Y > 14) & (Y < 46)
    out[face] = ramp(INK, lum * 3.0)[face]
    eyes = A & (src[..., 0] > 190) & (src[..., 1] < 100) & (Y < 45)
    out[eyes] = CYAN[3]
    alpha = src[..., 3].astype(np.float32)
    # below the waist it tears off in strips, each ending at its own length (no straight edge)
    strip = (X // 6).astype(int)
    rs = np.random.RandomState(4)
    ends = 205 + rs.randint(0, 70, size=200) + (rs.rand(200) < 0.25) * rs.randint(20, 50, size=200)
    endY = ends[np.clip(strip, 0, 199)] - (np.abs((X % 6) - 2.5) * 5).astype(int)   # each strip tapers to a point
    alpha[(Y > endY) & A] = 0
    # the last few pixels of each strip go pale, like paper at a torn edge
    edge = A & (Y > endY - 3) & (Y <= endY)
    out[edge] = PARCH[4]
    body = np.zeros((Hh_, W_, 4), np.uint8); body[..., :3] = np.clip(out, 0, 255); body[..., 3] = alpha.astype(np.uint8)
    # loose pages trailing under it, as if it were still writing itself out
    front = Canvas(Hh_, W_)
    for i in range(16):
        px = PL + rnd.randint(30, 190); py = PT + rnd.randint(235, 330)
        w, h = rnd.randint(6, 10), rnd.randint(8, 12)
        sk = rnd.uniform(-0.35, 0.35)
        for yy in range(h):
            for xx in range(w):
                edge = xx in (0, w - 1) or yy in (0, h - 1)
                c = PARCH[3] if edge else (PARCH[2] if yy % 3 == 1 and 1 < xx < w - 2 else PARCH[5] * (0.85 if xx > w / 2 else 1))
                front.put(px + xx + sk * yy, py + yy, c * (0.75 + 0.25 * (1 - (py - 235 - PT) / 100)))
    img = layers(body, front.a)
    img = outline(img, GHOST[4] * 0.8, inside=True)
    img, x0, y0 = trim(img)
    ox, oy = PL - x0, PT - y0
    fh = img.shape[0]
    rig = {'foot': [ox + 120, fh + 40], 'face': [ox + 72, oy + 32], 'chest': [ox + 86, oy + 130], 'float': 40}
    def field(x, y, t):
        ph = TAU * t
        k = ss(y, oy + 150, oy + 320)                    # the lower body drifts most
        dx = k * 4 * np.sin(ph + y * 0.05) + ss(x, ox + 150, ox + 230) * 3.5 * np.sin(ph + y * 0.045)
        dy = k * 1.5 * np.sin(ph + x * 0.04 + 0.7)
        return dx, dy - 1.2 * math.sin(ph)
    finish('page_wraith', img, rig, field, 96)

# =============================================================================================
# Ink Hound: the Guardian, at hound size, made of ink, a cyan eye where its red core was
# =============================================================================================
def ink_hound():
    g = np.array(Image.open(os.path.join(CH, 'act2', 'guardian_body.png')).convert('RGBA'))
    sc = 0.4
    h, w = g.shape[:2]; nw, nh = int(w * sc), int(h * sc)
    small = cv2.resize(g, (nw, nh), interpolation=cv2.INTER_AREA)
    a = small[..., 3] > 110
    PT, PL = 8, 8
    H_, W_ = nh + 40, nw + 16
    img = np.zeros((H_, W_, 4), np.uint8)
    rgb = small[..., :3].astype(np.float32); lum = rgb.mean(2) / 255
    hsv = cv2.cvtColor(small[..., :3], cv2.COLOR_RGB2HSV).astype(int)
    green = a & (hsv[..., 0] > 30) & (hsv[..., 0] < 90) & (hsv[..., 1] > 60)
    red = a & ((hsv[..., 0] < 8) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 120) & (small[..., 0] > 120)
    out = ramp(INK, 0.1 + lum * 2.1)
    out[green] = ramp(SHEEN, lum * 1.6)[green]       # the moss becomes an oily sheen on the ink
    out[red] = CYAN[3]                               # the eye
    img[PT:PT + nh, PL:PL + nw, :3] = np.clip(out, 0, 255).astype(np.uint8)
    img[PT:PT + nh, PL:PL + nw, 3] = np.where(a, 255, 0)
    # the eye burns brighter at its centre
    cy, cx = int(138 * sc) + PT, int(478 * sc) + PL
    cvs = Canvas(H_, W_); cvs.a = img
    for d in range(-3, 4): cvs.put(cx + d, cy, CYAN[4] if abs(d) < 2 else CYAN[3])
    for d in range(-1, 2): cvs.put(cx + d, cy - 1, CYAN[3]); cvs.put(cx + d, cy + 1, CYAN[2])
    # ink drips from the belly, the jaw and the claws
    rnd = random.Random(7)
    cvs.a = outline(cvs.a, SHEEN[1], inside=True)
    al = cvs.a[..., 3] > 0
    for i in range(26):
        x = rnd.randint(PL + 20, PL + nw - 20)
        col = al[:, x]; ys = np.where(col)[0]
        if not len(ys): continue
        y0 = ys.max()
        if y0 > PT + nh - 6 and rnd.random() < 0.6: continue  # mostly from the body, not the feet
        L = rnd.randint(3, 12)
        for k in range(L):
            wd = 2 if k < L * 0.6 else 1
            for d in range(wd): cvs.put(x + d, y0 + 1 + k, INK[1] if d else INK[3])
        cvs.put(x, y0 + L + 1, SHEEN[2])                  # a bead of light on the drop
        if rnd.random() < 0.4: cvs.put(x, y0 + L + 4, INK[4])
    img = cvs.a
    # a cyan glint along the top of the spine
    img, x0, y0 = trim(img)
    ox, oy = PL - x0, PT - y0
    fh = img.shape[0]
    rig = {'foot': [int(450 * sc) + ox, int(400 * sc) + oy], 'face': [int(478 * sc) + ox, int(138 * sc) + oy],
           'chest': [int(470 * sc) + ox, int(190 * sc) + oy], 'claws': [[int(190 * sc) + ox, int(372 * sc) + oy], [int(720 * sc) + ox, int(372 * sc) + oy]]}
    def field(x, y, t):
        ph = TAU * t
        back = 1 - ss(y, oy + 40, oy + 110)          # the back rises and falls (it pants)
        drip = ss(y, oy + int(330 * sc), oy + int(400 * sc))
        return 0.6 * drip * np.sin(ph * 2 + x * 0.2), -back * (1.2 + 1.2 * math.sin(ph * 2))
    finish('ink_hound', img, rig, field, 70)

# =============================================================================================
# Chained Reader: Lys in ash grey; the staff becomes a chain to the floor, an open book in hand
# =============================================================================================
def chained_reader():
    PT, PL, PR, PB = 10, 10, 30, 10
    src, A, lum, Hh, S, X, Y = load(os.path.join(CH, 'lys_body.png'), (PT, PL, PR, PB))
    H_, W_ = src.shape[:2]
    staff = A & (X >= 137) & ~((Y > 56) & (Y < 96) & (X < 150))
    A2 = A & ~staff
    pale = A2 & (lum > 0.55) & (S < 110)               # the pale cape and the hair
    warm = A2 & (Hh >= 5) & (Hh < 30) & (S > 70)       # the gold trim
    out = np.zeros((H_, W_, 3), np.float32)
    out[A2] = ramp(DUST, lum * 2.3)[A2]
    out[pale] = ramp(PARCH, 0.05 + lum * 0.85)[pale]    # a faded page-grey cloak
    out[warm] = ramp(IRON, 0.2 + lum * 1.3)[warm]       # tarnished
    # the face: grey, eyes lit from the book below
    face = A2 & (X > 94) & (X < 114) & (Y > 38) & (Y < 62)
    out[face] = ramp(DUST, 0.2 + lum * 1.6)[face]
    for ex in (101, 107):
        out[PT + 50, PL + ex] = CYAN[3]
    body = np.zeros((H_, W_, 4), np.uint8); body[..., :3] = np.clip(out, 0, 255); body[..., 3] = np.where(A2, 255, 0)
    front = Canvas(H_, W_)
    # the chain from the manacled wrist to the floor, slack, ending in a ring
    wx, wy = PL + 146, PT + 78
    chain(front, wx, wy, PL + 158, PT + 200, sag=-5)
    for dx, dy in ((-2, 0), (2, 0), (0, -3), (0, 3), (-1, -2), (1, -2), (-1, 2), (1, 2)):
        front.put(PL + 158 + dx, PT + 203 + dy, IRON[2])
    for d in range(-3, 4):                                   # the manacle
        front.put(wx + d, wy - 2, IRON[3]); front.put(wx + d, wy + 2, IRON[1])
    # the open book, held out and read
    open_book(front, PL + 106, PT + 76, 30, 18)
    # chains wound round the body
    chain(front, PL + 78, PT + 66, PL + 128, PT + 124, sag=6)
    chain(front, PL + 84, PT + 132, PL + 136, PT + 140, sag=5, col=IRON)
    img = layers(body, front.a)
    img = outline(img, DUST[5], inside=True)
    img, x0, y0 = trim(img)
    ox, oy = PL - x0, PT - y0
    rig = {'foot': [118 + ox, 203 + oy], 'face': [104 + ox, 50 + oy], 'chest': [112 + ox, 100 + oy], 'book': [121 + ox, 85 + oy]}
    def field(x, y, t):
        ph = TAU * t
        cape = (1 - ss(x, ox + 60, ox + 95)) * ss(y, oy + 60, oy + 120)
        ch = ss(x, ox + 140, ox + 150) * ss(y, oy + 90, oy + 200)
        dx = cape * 3 * np.sin(ph + y * 0.06) + ch * 1.5 * np.sin(ph + 1.2)
        head = 1 - ss(y, oy + 60, oy + 80)                # it nods over the page
        return dx, head * (0.8 + 0.8 * math.sin(ph)) + cape * 1.2 * np.sin(ph + x * 0.05)
    finish('chained_reader', img, rig, field, 64)

# =============================================================================================
# Bookbound Sentinel: Baird as a statue of grey stone, the shield a great book, books at the belt
# =============================================================================================
def bookbound_sentinel():
    PT, PL, PR, PB = 10, 40, 10, 10
    src, A, lum, Hh, S, X, Y = load(os.path.join(CH, 'baird_body.png'), (PT, PL, PR, PB))
    H_, W_ = src.shape[:2]
    shield = A & (X >= 134) & (Y >= 48) & (Y <= 184) & ~((Y > 168) & (X < 150))
    fur = A & (lum > 0.55) & (S < 90) & (Y < 70) & ~shield
    out = np.zeros((H_, W_, 3), np.float32)
    out[A] = ramp(STONE, lum * 2.2)[A]
    out[fur] = ramp(PARCH, 0.1 + lum * 0.9)[fur]            # the fur collar: a ruff of old pages
    for y in range(PT, PT + 70, 3):
        m = fur[y]; out[y, m] = out[y, m] * 0.85
    # the shield as a book: a leather cover, gilt corners, a block of pages down its left side
    sl = lum[shield]
    cover = ramp(np.stack([BOOKS[0] * 0.45, BOOKS[0] * 0.7, BOOKS[0], BOOKS[1], BOOKS[1] * 1.15]), sl * 1.4)
    out[shield] = cover
    sm = shield.astype(np.uint8)
    rim = shield & ~cv2.erode(sm, np.ones((5, 5), np.uint8)).astype(bool)
    out[rim] = ramp(GOLD, 0.2 + lum * 1.2)[rim]
    ys, xs = np.where(shield)
    sx0, sx1, sy0, sy1 = xs.min(), xs.max(), ys.min(), ys.max()
    body = np.zeros((H_, W_, 4), np.uint8); body[..., :3] = np.clip(out, 0, 255); body[..., 3] = src[..., 3]
    front = Canvas(H_, W_)
    for y in range(sy0 + 6, sy1 - 8):                         # the page block at the fore-edge
        for x in range(sx0 - 5, sx0 + 1):
            if shield[y, min(W_ - 1, x + 6)]: front.put(x, y, PARCH[5] if (y % 2) else PARCH[3])
    # a gilt clasp across the cover, and the Archive's rune glowing on it
    cy = (sy0 + sy1) // 2
    for x in range(sx0 + 2, sx1 - 4):
        if shield[cy, x]: front.put(x, cy, GOLD[2]); front.put(x, cy + 1, GOLD[1])
    for k in range(-7, 8):
        front.put(sx0 + (sx1 - sx0) * 0.58 + k * 0.4, cy - 22 + k, CYAN[3])
        front.put(sx0 + (sx1 - sx0) * 0.58 - k * 0.4, cy + 22 + k, CYAN[3])
    for d in range(-4, 5): front.put(sx0 + (sx1 - sx0) * 0.58 + d, cy - 30, CYAN[2])
    # the eye: one cold point in the stone face
    front.put(PL + 154, PT + 24, CYAN[4]); front.put(PL + 155, PT + 24, CYAN[3]); front.put(PL + 154, PT + 25, CYAN[2])
    # books hung at the belt, and a chain holding them
    rnd = random.Random(5)
    by = PT + 104
    for i in range(3):
        w, h = rnd.randint(30, 38), rnd.randint(10, 13)
        book(front, PL + 8 + rnd.randint(-2, 2), by, w, h, BOOKS[rnd.randrange(len(BOOKS))])
        by += h
    chain(front, PL + 20, PT + 100, PL + 70, PT + 96, sag=6)
    chain(front, PL + 40, PT + 60, PL + 120, PT + 140, sag=-8)
    img = layers(body, front.a)
    img = outline(img, STONE[4], inside=True)
    img, x0, y0 = trim(img)
    ox, oy = PL - x0, PT - y0
    rig = {'foot': [140 + ox, 211 + oy], 'face': [150 + ox, 28 + oy], 'chest': [110 + ox, 100 + oy], 'shield': [170 + ox, 110 + oy]}
    def field(x, y, t):
        ph = TAU * t
        torso = 1 - ss(y, oy + 120, oy + 160)
        return 0 * x, -torso * (0.5 + 0.5 * math.sin(ph))  # a statue: only the slowest breath
    finish('bookbound_sentinel', img, rig, field, 60)

page_wraith(); ink_hound(); chained_reader(); bookbound_sentinel()
rp = os.path.join(OUT, 'rigs.json'); ap = os.path.join(OUT, 'anims.json')
rigs = json.load(open(rp)); rigs.update(RIGS); json.dump(rigs, open(rp, 'w'), indent=1)
anims = json.load(open(ap)); anims.update(ANIMS); json.dump(anims, open(ap, 'w'), indent=1)
print('written', list(RIGS))
