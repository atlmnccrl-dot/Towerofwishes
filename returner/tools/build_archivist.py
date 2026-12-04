"""Act III boss, the Archivist, built on Varric's figure from the author's first reference
(assets/chars/varric_body.png, cut from ref_varric.png) with pixel work on top.

- the torn cape becomes torn pages (parchment, lines of ink); the fur collar, page edges
- the robe darkens to ink; the robe's crimson runes glow cyan (the colour of forgotten things in
  the Archive's books); the scarf stays crimson (the Moon's colour)
- the face in the hood becomes a blank page
- pixel work: a stack of books rising behind the shoulder, chains across the chest and hanging
  from the arm with a manacled book, and a quill blade (separate sprite, Varric's weapon rig)
- an open book for the chest (phase two: it opens and unwrites a hero)
Writes assets/chars/act3/: archivist_body.png, archivist_idle.png, archivist_weapon.png,
archivist_book.png, rigs.json, anims.json.
"""
import json, math, os, random
import numpy as np
from PIL import Image
import cv2
from build_variants import ss, warp_frames, TAU

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'chars', 'act3'); os.makedirs(OUT, exist_ok=True)
SRC = np.array(Image.open(os.path.join(ROOT, 'assets', 'chars', 'varric_body.png')).convert('RGBA'))
VR = json.load(open(os.path.join(ROOT, 'assets', 'chars', 'rigs.json')))['varric']

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
PARCH = hexs('#2b2438', '#4a3f52', '#7a6a72', '#a8977f', '#cdbb98', '#e8dcc0', '#f7f0de')
INK = hexs('#0c0a14', '#16121f', '#221b30', '#2f2742', '#40365a', '#5a4e78')
CYAN = hexs('#1e5a7a', '#359ae2', '#3fd2f2', '#8ff0ff', '#d8fbff')
GOLD = hexs('#6e3a1f', '#c3742a', '#f0b04a', '#ffe08a')
IRON = hexs('#1a1626', '#3a3550', '#6a6488', '#a39fc0')
CRIM = hexs('#4a0f33', '#96154b', '#c32f63', '#ff7fb8')
BOOKS = hexs('#6e1f3a', '#96154b', '#453d6e', '#5e3f83', '#3e4c89', '#7a3a2a', '#2f3e5a', '#5a2a48')

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1); i = np.floor(t).astype(int)
    return R[i]      # banded on purpose: pixel art keeps hard colour steps

PADT, PADL, PADR = 120, 48, 10
h0, w0 = SRC.shape[:2]
H, W = h0 + PADT, w0 + PADL + PADR
body = np.zeros((H, W, 4), np.uint8)
behind = np.zeros((H, W, 4), np.uint8)      # drawn under the body (the book stack)
front = np.zeros((H, W, 4), np.uint8)       # drawn over it (chains)
src = np.zeros((H, W, 4), np.uint8); src[PADT:, PADL:PADL + w0] = SRC
rgb = src[..., :3].astype(np.float32); A = src[..., 3] > 0
hsv = cv2.cvtColor(src[..., :3], cv2.COLOR_RGB2HSV).astype(int)
Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2] / 255.0
yy, xx = np.mgrid[0:H, 0:W]
X, Y = xx - PADL, yy - PADT          # in Varric's own pixels

mag = A & ((Hh > 140) | (Hh < 5)) & (S > 90)
# the cape: everything well right of the body, and the magenta cloth that falls past the leg
# (the line between body and cape is torn, not straight: it wanders with the row)
tear = 176 + 14 * np.sin(Y * 0.21) + 8 * np.sin(Y * 0.057 + 1.3)
cape = A & ((X > tear) | (mag & (X > 148)) | (mag & (Y > 215) & (X > 118)))
# its edge toward the body is the cloth's own outline: keep it from cutting through the arm
cape = cv2.morphologyEx(cape.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool) & A
fur = A & (S < 90) & (V > 0.55) & (Y < 130)
scarf = mag & (Y > 35) & (Y < 95) & (X > 40) & (X < 135)
pink = A & ((Hh > 155) | (Hh < 5)) & (S > 140) & (V > 0.5)
runes = pink & ~cape & ~scarf & (X > 38) & (X < 88) & (Y > 100) & (Y < 312)   # the tabard's script
rim = mag & ~cape & ~scarf & ~runes                                              # violet rim light
gold = A & (Hh >= 5) & (Hh < 30) & (S > 80) & (V > 0.43)
eyes = A & (src[..., 0] > 190) & (src[..., 1] < 100) & (Y < 45)

out = np.zeros((H, W, 3), np.float32)
lum = rgb.mean(2) / 255
out[A] = ramp(INK, lum * 2.6)[A]                                       # the robe, in ink
out[cape] = ramp(PARCH, 0.15 + lum * 1.25)[cape]                       # torn pages
rnd = random.Random(3)
for y in range(0, H, 5):                                               # lines of writing on them
    x = 0
    while x < W:
        n = rnd.randint(3, 11)
        if rnd.random() < 0.7:
            m = cape[y, x:x + n] & (lum[y, x:x + n] > 0.35)
            seg = out[y, x:x + n]; seg[m] = seg[m] * 0.55
        x += n + rnd.randint(1, 4)
out[fur] = ramp(PARCH, 0.45 + lum * 0.7)[fur]
for y in range(PADT, PADT + 130, 3):                                   # page edges in the collar
    m = fur[y]; out[y, m] = out[y, m] * 0.82
out[scarf] = ramp(CRIM, lum * 1.6)[scarf]
out[rim] = ramp(INK, 0.45 + lum * 1.2)[rim]
out[runes] = ramp(CYAN, 0.45 + lum * 1.1)[runes]
out[gold] = ramp(GOLD, lum * 1.3)[gold]
# the face: a blank page in the hood (over the eyes and the shadow round them)
fx0, fy0 = PADL + 58, PADT + 19
face = np.zeros((H, W), bool)
for y in range(fy0, fy0 + 26):
    half = 9 if y < fy0 + 18 else 9 - (y - fy0 - 18)
    face[y, fx0 + 12 - half:fx0 + 12 + half] = True
face &= A
out[face] = PARCH[5]
out[face & (yy < fy0 + 3)] = PARCH[4]
for k, y in enumerate(range(fy0 + 6, fy0 + 22, 4)):                    # faint ruled lines
    out[y, fx0 + 6:fx0 + 18][face[y, fx0 + 6:fx0 + 18]] = PARCH[4]
out[fy0:fy0 + 26, fx0 + 3][face[fy0:fy0 + 26, fx0 + 3]] = PARCH[3]     # the hood's shadow edge
body[..., :3] = np.clip(out, 0, 255); body[..., 3] = src[..., 3]

def put(img, x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H: img[y, x, :3] = np.clip(c, 0, 255); img[y, x, 3] = a

def book(img, x, y, w, h, c, spine_down=False):
    """A closed book lying flat, seen from the spine: cover, gilt bands, a cream page block."""
    pw = max(4, w // 7)
    for yy_ in range(y, y + h):
        for xx_ in range(x, x + w):
            edge = yy_ in (y, y + h - 1) or xx_ in (x, x + w - 1)
            shade = 1.25 if yy_ == y + 1 else (0.7 if yy_ >= y + h - 2 else 1.0)
            put(img, xx_, yy_, c * (0.5 if edge else shade))
    for yy_ in range(y + 2, y + h - 2):                                # the page block on one end
        for xx_ in range(x + w - pw, x + w - 1):
            put(img, xx_, yy_, PARCH[5] if (yy_ - y) % 2 else PARCH[3])
    for gx_ in (x + 4, x + 7, x + w - pw - 5):                         # gilt bands on the spine
        for yy_ in range(y + 1, y + h - 1): put(img, gx_, yy_, GOLD[2] * (0.95 if yy_ < y + h / 2 else 0.7))
    tx_ = x + 10                                                        # a worn title label
    for xx_ in range(tx_, min(tx_ + w // 3, x + w - pw - 7)):
        for yy_ in range(y + h // 2 - 1, y + h // 2 + 1): put(img, xx_, yy_, PARCH[4] * 0.8)

# the stack rising behind the right shoulder, each book a little askew
rnd = random.Random(11)
bx, by = PADL + 104, PADT + 78
for i in range(8):
    w, h = rnd.randint(46, 60), rnd.randint(12, 16)
    by -= h
    book(behind, bx + rnd.randint(-5, 5) + int(i * 1.5), by, w, h, BOOKS[rnd.randrange(len(BOOKS))] * rnd.uniform(0.85, 1.1))
# a few books stacked in the crook of the left arm
by = PADT + 212
for i in range(3):
    w, h = rnd.randint(34, 42), rnd.randint(11, 13)
    book(front, PADL - 36 + rnd.randint(-3, 3), by, w, h, BOOKS[rnd.randrange(len(BOOKS))])
    by += h

def chain(img, x0, y0, x1, y1, sag=0.0, col=IRON):
    n = int(math.hypot(x1 - x0, y1 - y0) / 4)
    for i in range(n + 1):
        t = i / max(1, n)
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        xi, yi = int(round(x)), int(round(y))
        if i % 2 == 0:      # link seen face-on: a ring
            for dx, dy in ((-1, -1), (0, -2), (1, -1), (1, 1), (0, 2), (-1, 1), (-2, 0), (2, 0)):
                put(img, xi + dx, yi + dy, col[2] if dy < 0 else col[1])
            put(img, xi, yi - 2, col[3])
        else:               # link edge-on: a bar
            for d in (-1, 0, 1): put(img, xi + d, yi, col[2])
chain(front, PADL + 30, PADT + 92, PADL + 140, PADT + 170, sag=10)            # across the chest
chain(front, PADL + 44, PADT + 100, PADL + 120, PADT + 214, sag=-6, col=GOLD)  # a gilt one
chain(front, PADL - 2, PADT + 196, PADL - 18, PADT + 212, sag=0)              # wrist to the books

comp = np.zeros((H, W, 4), np.float32)
for layer in (behind, body, front):
    a = layer[..., 3:4] / 255.0
    comp[..., :3] = comp[..., :3] * (1 - a) + layer[..., :3] * a
    comp[..., 3:4] = np.maximum(comp[..., 3:4], layer[..., 3:4])
final = comp.astype(np.uint8)
ys, xs = np.where(final[..., 3] > 0)
x0, y0 = xs.min(), ys.min()
final = final[y0:ys.max() + 1, x0:xs.max() + 1]
Image.fromarray(final).save(os.path.join(OUT, 'archivist_body.png'))
x0, y0 = int(x0), int(y0)
off = (PADL - x0, PADT - y0)        # Varric pixel (0,0) in the new sprite

# ---- the quill blade, on Varric's weapon rig (grip near the top right, tip bottom left) ----------
ww, wh = 212, 178
wpn = np.zeros((wh, ww, 4), np.uint8)
gx, gy = VR['weapon']['grip']; tx, ty = VR['weapon']['tip']
L = math.hypot(tx - gx, ty - gy); ux, uy = (tx - gx) / L, (ty - gy) / L; nx, ny = -uy, ux
def wput(x, y, c):
    xi, yi = int(round(x)), int(round(y))
    if 0 <= xi < ww and 0 <= yi < wh: wpn[yi, xi, :3] = np.clip(c, 0, 255); wpn[yi, xi, 3] = 255
for i in range(int(L) + 1):
    t = i / L; px, py = gx + ux * i, gy + uy * i
    if t < 0.56:            # the feather: barbs swept back from the shaft, crimson toward its edge
        span = 16 * math.sin(math.pi * min(1, (t + 0.04) / 0.6)) ** 0.9 + 2
        for side in (-1, 1):
            s = span * (1.0 if side > 0 else 0.55)
            if i % 3 == 2: continue                         # gaps between the barbs
            for k in range(int(s)):
                f = k / max(1, s)
                c = PARCH[5] if f < 0.5 else (PARCH[4] if f < 0.78 else CRIM[2])
                if i % 3 == 1: c = c * 0.8
                bend = k * 0.55 + 0.012 * k * k               # barbs sweep back and curl
                wput(px + nx * side * k - ux * bend, py + ny * side * k - uy * bend, c)
        for d in (-1, 0, 1): wput(px + nx * d * 0.5, py + ny * d * 0.5, PARCH[6] if d == 0 else PARCH[3])
    else:                   # the nib: a steel blade with the ink slit, ending in a crimson drop
        k = (t - 0.56) / 0.44
        half = 7 * (1 - k) ** 0.8 + 1
        for d in np.arange(-half, half + 0.5, 0.5):
            c = IRON[3] if d < -half + 1.5 else (IRON[2] if d < 0 else IRON[1])
            if abs(d) < 0.6 and k > 0.15: c = INK[0]
            wput(px + nx * d, py + ny * d, c)
        if k > 0.94:
            for d in (-1, 0, 1): wput(px + nx * d, py + ny * d, CRIM[2])
    if 0.54 < t < 0.58:     # the gilt collar where the feather meets the nib
        for d in range(-6, 7): wput(px + nx * d, py + ny * d, GOLD[2] if abs(d) < 5 else GOLD[1])
Image.fromarray(wpn).save(os.path.join(OUT, 'archivist_weapon.png'))

# ---- the chest book, open (phase two) -----------------------------------------------------------
bw_, bh_ = 64, 40
ob = np.zeros((bh_, bw_, 4), np.uint8)
for y in range(bh_):
    for x in range(bw_):
        cx = abs(x - bw_ / 2)
        curve = int(3 * (1 - cx / (bw_ / 2)) ** 2)
        if y < 3 + curve or y >= bh_ - 3: continue
        c = PARCH[5] if cx > 2 else PARCH[3]
        if 4 < y < bh_ - 6 and (y % 4 == 0) and 5 < cx < bw_ / 2 - 4: c = CYAN[2]   # its writing glows
        if x in (0, bw_ - 1) or y == bh_ - 4: c = CRIM[1]
        ob[y, x, :3] = c; ob[y, x, 3] = 255
Image.fromarray(ob).save(os.path.join(OUT, 'archivist_book.png'))

# ---- idle: pages and chains sway, the stack wobbles, a slow breath ----------------------------
fh, fw = final.shape[:2]
ox_, oy_ = off
def field(x, y, t):
    ph = TAU * t
    capek = ss(x, ox_ + 150, ox_ + 230) * ss(y, oy_ + 60, oy_ + 120)
    dx = capek * 4.5 * np.sin(ph + y * 0.045)
    dy = capek * 2.0 * np.sin(ph + x * 0.035 + 0.9)
    stack = (1 - ss(y, oy_ + 40, oy_ + 75)) * ss(x, ox_ + 105, ox_ + 120)
    dx = dx + stack * 1.5 * math.sin(ph + 0.4) * (oy_ + 75 - y) / 90
    torso = (1 - ss(y, oy_ + 140, oy_ + 170)) * (1 - ss(x, ox_ + 150, ox_ + 180))
    return dx, dy - torso * (0.6 + 0.6 * math.sin(ph))
frames, pad = warp_frames(final, field)
Image.fromarray(np.concatenate(frames, axis=1)).save(os.path.join(OUT, 'archivist_idle.png'))
rig = {'foot': [VR['foot'][0] + ox_, VR['foot'][1] + oy_], 'size': [fw, fh],
       'grip': [VR['grip'][0] + ox_, VR['grip'][1] + oy_], 'weapon': VR['weapon'],
       'face': [fx0 - x0 + 12, fy0 - y0 + 12], 'chest': [ox_ + 92, oy_ + 150], 'home': [1190, 485]}
json.dump({'archivist': rig}, open(os.path.join(OUT, 'rigs.json'), 'w'), indent=1)
json.dump({'archivist_idle': {'w': frames[0].shape[1], 'h': frames[0].shape[0], 'frames': len(frames), 'pad': pad}},
          open(os.path.join(OUT, 'anims.json'), 'w'), indent=1)
print('archivist', rig)

# ---- portraits: the hooded head on the panel's dark fill (as tools/cut_act2_ui.py does) -----------
from PIL import ImageDraw
POR = os.path.join(ROOT, 'assets', 'portraits')
FILL = (22, 20, 38)
img = Image.fromarray(final)
fcx, fcy = rig['face']
def portrait(w, h, dsize, poly, crop_size=104):
    """The head inside a diamond, as the second reference draws its turn portraits."""
    crop = img.crop((fcx - crop_size // 2, fcy - int(crop_size * 0.4), fcx + crop_size // 2, fcy + int(crop_size * 0.6)))
    crop = crop.resize((dsize, dsize), Image.NEAREST)
    m = Image.new('L', (dsize, dsize), 0); hs = dsize / 2
    ImageDraw.Draw(m).polygon([(hs, 0), (dsize, hs), (hs, dsize), (0, hs)], fill=255)
    d = Image.new('RGBA', (dsize, dsize), (0, 0, 0, 0)); bgd = Image.new('RGBA', (dsize, dsize), (34, 28, 50, 255))
    bgd.alpha_composite(crop); d.paste(bgd, (0, 0), m)
    base = Image.new('RGBA', (w, h), FILL + (255,))
    x0, y0 = (w - dsize) // 2, (h - dsize) // 2
    base.alpha_composite(d, (x0, y0))
    ImageDraw.Draw(base).polygon([(x0 + hs, y0), (x0 + dsize, y0 + hs), (x0 + hs, y0 + dsize), (x0, y0 + hs)], outline=(150, 140, 170, 255))
    mm = Image.new('L', (w, h), 0); ImageDraw.Draw(mm).polygon(poly, fill=255); base.putalpha(mm)
    return base
portrait(92, 75, 74, [(12, 0), (91, 0), (79, 74), (0, 74)]).save(os.path.join(POR, 'archivist_turn.png'))
portrait(81, 72, 70, [(0, 0), (80, 0), (80, 71), (0, 71)]).save(os.path.join(POR, 'archivist_panel.png'))
print('archivist portraits written')
