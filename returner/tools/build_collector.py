"""Act IV boss, the Collector, built on Varric's figure from the author's first reference
(assets/chars/varric_body.png, cut from ref_varric.png) with pixel work on top. The approved outline:
tall, masked and many-armed, each hand holding a lantern of stolen memories, a crimson Moon halo;
in phase two the throne rises behind him.

- the robe becomes crimson velvet; the tabard's runes and the scarf turn to gold thread; the fur
  collar to ivory
- the torn cape becomes a mantle of the night sky, stars in it, a gold hem
- the hood's face becomes a porcelain mask: crescent eye-slits, crimson tears, a gold crescent
- pixel work: four more arms in crimson sleeves with gold cuffs, each holding a lantern on a short
  chain; the lanterns burn with the colours of what was taken (crimson, cyan, gold, violet)
- separate sprites: the halo (a segmented crimson ring, as the Guardian's halo is drawn) and the
  throne for phase two
Writes assets/chars/act4/: collector_body.png, collector_idle.png, collector_halo.png,
collector_throne.png, rigs.json, anims.json; portraits collector_turn.png / collector_panel.png.
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import cv2
from build_variants import ss, warp_frames, TAU

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'chars', 'act4'); os.makedirs(OUT, exist_ok=True)
SRC = np.array(Image.open(os.path.join(ROOT, 'assets', 'chars', 'varric_body.png')).convert('RGBA'))
VR = json.load(open(os.path.join(ROOT, 'assets', 'chars', 'rigs.json')))['varric']

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
VELVET = hexs('#12060e', '#220a18', '#360f24', '#4e1532', '#6e1c42', '#962653', '#c23a6a')
NIGHT = hexs('#07060f', '#0f0c1e', '#18132e', '#231b42', '#30245a')
IVORY = hexs('#5e4f5a', '#8f7f86', '#bfb0ae', '#e2d6cc', '#f7efe6', '#fffaf4')
GOLD = hexs('#5a2e16', '#8e4f1f', '#c3842a', '#f0b84a', '#ffe08a', '#fff4c8')
CRIM = hexs('#4a0f33', '#96154b', '#c32f63', '#ff5f97', '#ffb3cf')
LAMP = {'crimson': hexs('#7a1238', '#d42a5e', '#ff7fa8', '#ffe0ea'),
        'cyan': hexs('#14506e', '#2f9fd0', '#8ff0ff', '#e8fdff'),
        'gold': hexs('#7a4416', '#e09a2a', '#ffd76a', '#fff6d0'),
        'violet': hexs('#3a1f6e', '#7a52d8', '#c3a8ff', '#f2e8ff')}

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1)
    return R[np.floor(t).astype(int)]      # hard steps, as pixel art

PADT, PADL, PADR, PADB = 150, 110, 30, 6
h0, w0 = SRC.shape[:2]
H, W = h0 + PADT + PADB, w0 + PADL + PADR
src = np.zeros((H, W, 4), np.uint8); src[PADT:PADT + h0, PADL:PADL + w0] = SRC
rgb = src[..., :3].astype(np.float32); A = src[..., 3] > 0
hsv = cv2.cvtColor(src[..., :3], cv2.COLOR_RGB2HSV).astype(int)
Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2] / 255.0
yy, xx = np.mgrid[0:H, 0:W]
X, Y = xx - PADL, yy - PADT          # Varric's own pixels

mag = A & ((Hh > 140) | (Hh < 5)) & (S > 90)
tear = 176 + 14 * np.sin(Y * 0.21) + 8 * np.sin(Y * 0.057 + 1.3)
cape = A & ((X > tear) | (mag & (X > 148)) | (mag & (Y > 215) & (X > 118)))
cape = cv2.morphologyEx(cape.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool) & A
fur = A & (S < 90) & (V > 0.55) & (Y < 130)
scarf = mag & (Y > 35) & (Y < 95) & (X > 40) & (X < 135)
pink = A & ((Hh > 155) | (Hh < 5)) & (S > 140) & (V > 0.5)
runes = pink & ~cape & ~scarf & (X > 38) & (X < 88) & (Y > 100) & (Y < 312)
rim = mag & ~cape & ~scarf & ~runes
gold = A & (Hh >= 5) & (Hh < 30) & (S > 80) & (V > 0.43)

lum = rgb.mean(2) / 255
out = np.zeros((H, W, 3), np.float32)
out[A] = ramp(VELVET, lum * 2.4)[A]
out[cape] = ramp(NIGHT, lum * 2.2)[cape]
# the mantle's hem: gold along its outer edge
outside = cv2.morphologyEx((~A).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)).astype(bool)   # open air, not pinholes
edge = cape & cv2.dilate(outside.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (X > 170) & (Y > 120)
out[edge] = ramp(GOLD, 0.2 + lum * 0.9)[edge]
rnd = random.Random(5)
for _ in range(160):                                                   # stars in the mantle
    x, y = rnd.randrange(W), rnd.randrange(H)
    if cape[y, x] and not edge[y, x]:
        out[y, x] = IVORY[5] if rnd.random() < 0.3 else IVORY[3]
        if rnd.random() < 0.15 and x + 1 < W: out[y, x + 1] = IVORY[2]
out[fur] = ramp(IVORY, 0.25 + lum * 0.85)[fur]
out[scarf] = ramp(GOLD, lum * 1.5)[scarf]
out[rim] = ramp(VELVET, 0.55 + lum * 1.0)[rim]
out[runes] = ramp(GOLD, 0.4 + lum * 1.0)[runes]
out[gold] = ramp(GOLD, lum * 1.3)[gold]

# the porcelain mask, over the hood's shadow and the eyes
fx0, fy0 = PADL + 58, PADT + 18
mask_m = np.zeros((H, W), bool)
for y in range(fy0, fy0 + 28):
    t = (y - fy0) / 27
    half = 10 * math.sqrt(max(0, 1 - ((t - 0.42) / 0.62) ** 2)) + 0.5
    mask_m[y, int(fx0 + 12 - half):int(fx0 + 12 + half) + 1] = True
mask_m &= A
mx_, my_ = fx0 + 12, fy0 + 12
out[mask_m] = IVORY[4]
for y, x in zip(*np.where(mask_m)):                                     # shading: lit from the left
    if x > mx_ + 5 or y > fy0 + 22: out[y, x] = IVORY[3]
    if x > mx_ + 8: out[y, x] = IVORY[2]
for k in (-1, 1):                                                       # crescent eye-slits
    ex = mx_ + k * 5
    for dx in range(-3, 4):
        dy = int(round(0.25 * dx * dx))
        out[my_ - dy, ex + dx] = VELVET[0]
        out[my_ - dy + 1, ex + dx] = VELVET[0] if abs(dx) < 3 else IVORY[2]
    out[my_, ex] = CRIM[3]                                              # the eye behind it
    for y in range(my_ + 3, my_ + 10):                                  # a crimson tear
        out[y, ex + (1 if k > 0 else -1) * (0 if y < my_ + 7 else 1)] = CRIM[2] if y < my_ + 8 else CRIM[1]
for dx in range(-3, 4):                                                 # the thin closed mouth
    out[my_ + 11 + (1 if abs(dx) == 3 else 0), mx_ + dx] = IVORY[1]
for t in np.linspace(0.6, 2.55, 14):                                    # a gold crescent on the brow
    out[int(round(fy0 + 5 - 3 * math.sin(t))), int(round(mx_ + 4 * math.cos(t)))] = GOLD[3]
out[mask_m & ~cv2.erode(mask_m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)] = IVORY[1]   # its outline

body = np.zeros((H, W, 4), np.uint8)
body[..., :3] = np.clip(out, 0, 255); body[..., 3] = src[..., 3]
behind = np.zeros((H, W, 4), np.uint8)
front = np.zeros((H, W, 4), np.uint8)

def put(img, x, y, c, a=255):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H: img[y, x, :3] = np.clip(c, 0, 255); img[y, x, 3] = a

def arm(img, p0, p1, p2, r0=8.5, r1=6.0, flare=4.5):
    """A sleeved arm along a curve (shoulder, elbow as the curve's pull, hand): an outlined velvet
    tube, lit from the upper left, that widens into a bell sleeve and ends in a gold cuff."""
    pts = []
    for i in range(160):
        t = i / 159
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        r = r0 + (r1 - r0) * t + flare * math.exp(-((t - 0.66) / 0.1) ** 2)
        if t > 0.91: r = 3.2                                              # the wrist
        pts.append((x, y, r, t))
    for x, y, r, t in pts:                                               # outline pass
        for dy in range(-int(r) - 2, int(r) + 3):
            for dx in range(-int(r) - 2, int(r) + 3):
                if dx * dx + dy * dy <= (r + 1.2) ** 2: put(img, x + dx, y + dy, VELVET[0])
    for x, y, r, t in pts:                                               # the cloth
        for dy in range(-int(r) - 1, int(r) + 2):
            for dx in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy > r * r: continue
                if t > 0.91: c = IVORY[2] if dx + dy < 0 else IVORY[1]; put(img, x + dx, y + dy, c); continue
                k = (-0.6 * dx - 0.8 * dy) / max(1, r)                   # -1 shadow .. 1 lit
                c = VELVET[2] if k < -0.45 else VELVET[3] if k < 0.1 else VELVET[4] if k < 0.6 else VELVET[5]
                if 0.85 < t < 0.91: c = GOLD[3] if k > 0.2 else GOLD[2] if k > -0.4 else GOLD[1]   # the cuff
                put(img, x + dx, y + dy, c)
    for i in range(10, 130, 23):                                         # fold lines across the sleeve
        x, y, r, t = pts[i]
        x2, y2 = pts[i + 3][:2]; ux, uy = x2 - x, y2 - y; L = math.hypot(ux, uy) or 1; nx, ny = -uy / L, ux / L
        for d in np.arange(-r * 0.7, r * 0.5, 0.5): put(img, x + nx * d, y + ny * d, VELVET[1])

def hand(img, x, y):
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 20:
                put(img, x + dx, y + dy, IVORY[3] if dx + dy < 0 else IVORY[2] if dx + dy < 3 else IVORY[1])
    put(img, x - 1, y - 1, IVORY[4])

def lantern(img, x, y, kind):
    """A small lantern hanging under (x, y): ring, chain, cap, cage with glowing glass, base."""
    C = LAMP[kind]
    for i in range(7):                                                   # the chain
        put(img, x, y + 3 + i, GOLD[2] if i % 2 else GOLD[1])
    top = y + 10
    for i, w in enumerate((3, 5, 7, 9)):                                 # the cap
        for dx in range(-w, w + 1): put(img, x + dx, top + i, GOLD[3] if dx < 0 else GOLD[2])
    for yy_ in range(top + 4, top + 22):                                 # glass and cage
        for dx in range(-9, 10):
            if dx in (-9, 9, 0) or yy_ in (top + 4, top + 21): c = GOLD[1] if dx > 0 else GOLD[2]
            else:
                r = abs(dx) / 9 + abs(yy_ - top - 13) / 10
                c = C[3] if r < 0.5 else C[2] if r < 0.9 else C[1]
            put(img, x + dx, yy_, c)
    for i, w in enumerate((9, 7, 3)):                                    # the base and finial
        for dx in range(-w, w + 1): put(img, x + dx, top + 22 + i, GOLD[2] if dx < 0 else GOLD[1])
    put(img, x, top + 25, GOLD[3])
    return (x, top + 13)

# the four arms (Varric pixels + pad): shoulder, elbow, hand, lantern colour, layer
ARMS = [((40, 108), (-28, 112), (-62, 52), 'gold', behind),
        ((36, 132), (-40, 176), (-78, 150), 'cyan', behind),
        ((122, 104), (176, 64), (214, 22), 'violet', front),
        ((128, 132), (198, 150), (236, 104), 'crimson', front)]
lamps = []
for sh, el, hd, kind, layer in ARMS:
    p0 = (sh[0] + PADL, sh[1] + PADT); p1 = (el[0] + PADL, el[1] + PADT); p2 = (hd[0] + PADL, hd[1] + PADT)
    arm(layer, p0, p1, p2)
    hand(layer, *p2)
    lamps.append(lantern(layer, p2[0], p2[1], kind))

comp = np.zeros((H, W, 4), np.float32)
for layer in (behind, body, front):
    a = layer[..., 3:4] / 255.0
    comp[..., :3] = comp[..., :3] * (1 - a) + layer[..., :3] * a
    comp[..., 3:4] = np.maximum(comp[..., 3:4], layer[..., 3:4])
final = comp.astype(np.uint8)
ys, xs = np.where(final[..., 3] > 0)
x0, y0 = int(xs.min()), int(ys.min())
final = final[y0:ys.max() + 1, x0:xs.max() + 1]
Image.fromarray(final).save(os.path.join(OUT, 'collector_body.png'))
off = (PADL - x0, PADT - y0)
lamps = [[lx - x0, ly - y0] for lx, ly in lamps]

# ---- the halo: a segmented crimson ring, as the Guardian's is drawn ----------------------------
HS = 190
halo = np.zeros((HS, HS, 4), np.uint8)
c0 = HS / 2
for y in range(HS):
    for x in range(HS):
        d = math.hypot(x - c0, y - c0); a = math.atan2(y - c0, x - c0)
        seg = (a + math.pi) / (2 * math.pi) * 20
        if 78 <= d <= 92 and (seg % 1) < 0.82:                          # the outer segments
            lit = 0.5 - 0.5 * math.sin(a)                                # brighter at the top
            c = CRIM[3] if d < 81 else CRIM[2] if lit > 0.4 else CRIM[1]
            if lit > 0.85 and d < 86: c = CRIM[4]
            halo[y, x, :3] = c; halo[y, x, 3] = 255
        elif 64 <= d <= 66.5:                                            # the thin inner ring
            halo[y, x, :3] = CRIM[2]; halo[y, x, 3] = 220
        elif 70 <= d <= 73 and int(seg * 3) % 3 == 0 and (seg * 3 % 1) < 0.35:   # dots between
            halo[y, x, :3] = GOLD[3]; halo[y, x, 3] = 255
Image.fromarray(halo).save(os.path.join(OUT, 'collector_halo.png'))

# ---- the throne (phase two): a tall gothic back, spires, a crescent, steps -----------------------
TW, TH = 300, 420
th = np.zeros((TH, TW, 4), np.uint8)
STONE = hexs('#0f0c18', '#1d1828', '#2e2840', '#463e5c', '#6a6084', '#9a90b0')
def tput(x, y, c):
    if 0 <= x < TW and 0 <= y < TH: th[y, x, :3] = np.clip(c, 0, 255); th[y, x, 3] = 255
trnd = np.random.default_rng(3)
TEX = trnd.random((TH, TW))
def block(x0_, y0_, x1_, y1_, R, lit_side=True):
    for y in range(y0_, y1_):
        for x in range(x0_, x1_):
            e = x in (x0_, x1_ - 1) or y in (y0_, y1_ - 1)
            k = 1 if (x - x0_) < (x1_ - x0_) * 0.35 else 0 if (x - x0_) > (x1_ - x0_) * 0.75 else 0.5
            i = 2 + int(k * 2)
            row = (y - y0_) // 14                                           # courses of stone
            joint = (y - y0_) % 14 == 0 or (x - x0_ + (row % 2) * 13) % 26 == 0
            if joint and not e: i = max(1, i - 2)
            elif TEX[y, x] < 0.08: i = max(1, i - 1)                        # pits and wear
            elif TEX[y, x] > 0.95: i = min(len(R) - 1, i + 1)
            tput(x, y, R[0] if e else R[i])
def arch_top(cx, w, y_base, hgt, R):
    for y in range(y_base - hgt, y_base):
        t = (y_base - y) / hgt
        half = int(w * (1 - t ** 1.6) ** 0.6)
        for x in range(cx - half, cx + half + 1):
            e = abs(x - cx) >= half - 1
            tput(x, y, R[0] if e else R[4] if x < cx - half * 0.4 else R[2] if x > cx + half * 0.4 else R[3])
cx = TW // 2
block(cx - 82, 70, cx + 82, 300, STONE)                                 # the back
arch_top(cx, 82, 71, 60, STONE)
for t in np.linspace(0, 1, 400):                                         # gold along the arch
    y = 71 - 60 * t; half = int(82 * (1 - t ** 1.6) ** 0.6)
    tput(cx - half + 2, int(y), GOLD[3]); tput(cx + half - 2, int(y), GOLD[1])
for y in range(36, 290):                                                # its velvet panel
    for x in range(cx - 60, cx + 61):
        t = (y - 36) / 254
        if y < 90:
            half = int(60 * (1 - ((90 - y) / 54) ** 1.6) ** 0.6) if y >= 36 else 0
            if abs(x - cx) > half: continue
        k = (x - (cx - 60)) / 120
        c = VELVET[4] if k < 0.3 else VELVET[3] if k < 0.75 else VELVET[2]
        if (x - cx) % 20 == 0 and y > 100: c = VELVET[2]                 # its folds
        gx_, gy_ = (x - cx) % 20, (y - 40) % 24                              # a brocade of small lozenges
        if y > 100 and abs(gx_ - 10) + abs(gy_ - 12) in (5, 6): c = VELVET[5] if x < cx + 20 else VELVET[4]
        tput(x, y, c)
for y in range(36, 292):                                                # gold edging on the panel
    for x in (cx - 61, cx + 61): tput(x, y, GOLD[2] if x < cx else GOLD[1])
for t in np.linspace(0.3, 2.85, 60):                                    # the crescent above
    for rr in (15, 16, 17):
        tput(int(cx + rr * math.cos(t + 1.6)), int(58 + rr * math.sin(t + 1.6) - 10), GOLD[3] if rr < 17 else GOLD[2])
for sx in (cx - 104, cx + 82):                                          # the side spires
    block(sx, 40, sx + 22, 300, STONE)
    arch_top(sx + 11, 11, 41, 38, STONE)
    for y in range(60, 290, 26):                                        # their crimson lancets
        for yy_ in range(y, y + 14):
            for x in range(sx + 8, sx + 14): tput(x, yy_, CRIM[2] if yy_ < y + 4 else CRIM[1])
block(cx - 120, 236, cx - 82, 300, STONE); block(cx + 82, 236, cx + 120, 300, STONE)   # the arms
block(cx - 96, 268, cx + 96, 300, STONE)                                # the seat
for y in range(270, 280):
    for x in range(cx - 92, cx + 92): tput(x, y, VELVET[4] if y < 274 else VELVET[3])
for i, (w, y0_, y1_) in enumerate(((128, 300, 330), (140, 330, 362), (150, 362, 400))):   # the steps
    block(cx - w, y0_, cx + w, y1_, STONE)
    for x in range(cx - w, cx + w): tput(x, y0_, GOLD[2] if i == 0 else STONE[4])
Image.fromarray(th).save(os.path.join(OUT, 'collector_throne.png'))

# ---- idle: the mantle sways, the lanterns swing on their chains, a slow breath ---------------
fh, fw = final.shape[:2]
ox_, oy_ = off
def field(x, y, t):
    ph = TAU * t
    capek = ss(x, ox_ + 160, ox_ + 240) * ss(y, oy_ + 60, oy_ + 120)
    dx = capek * 4.0 * np.sin(ph + y * 0.045)
    dy = capek * 1.8 * np.sin(ph + x * 0.035 + 0.9)
    for i, (lx, ly) in enumerate(lamps):                                 # swing about the hand
        w = np.exp(-(((x - lx) / 13.0) ** 2 + ((y - ly) / 16.0) ** 2))
        s = math.sin(ph + i * 1.7)
        dx = dx + w * 2.6 * s * np.clip((y - (ly - 18)) / 30, 0, 1)
    torso = (1 - ss(y, oy_ + 140, oy_ + 170)) * (1 - ss(x, ox_ + 150, ox_ + 180))
    return dx, dy - torso * (0.6 + 0.6 * math.sin(ph))
frames, pad = warp_frames(final, field)
Image.fromarray(np.concatenate(frames, axis=1)).save(os.path.join(OUT, 'collector_idle.png'))
rig = {'foot': [VR['foot'][0] + ox_, VR['foot'][1] + oy_], 'size': [fw, fh],
       'face': [mx_ - x0, my_ - y0], 'chest': [ox_ + 80, oy_ + 150], 'halo': [mx_ - x0, my_ - y0 - 4],
       'lamps': lamps, 'lampKinds': [a[3] for a in ARMS], 'home': [1180, 500]}
rigs_p = os.path.join(OUT, 'rigs.json'); anims_p = os.path.join(OUT, 'anims.json')
rigs = json.load(open(rigs_p)) if os.path.exists(rigs_p) else {}
anims = json.load(open(anims_p)) if os.path.exists(anims_p) else {}
rigs['collector'] = rig
anims['collector_idle'] = {'w': frames[0].shape[1], 'h': frames[0].shape[0], 'frames': len(frames), 'pad': pad}
json.dump(rigs, open(rigs_p, 'w'), indent=1); json.dump(anims, open(anims_p, 'w'), indent=1)
print('collector', rig)

# ---- portraits: the masked head in a diamond --------------------------------------------------
POR = os.path.join(ROOT, 'assets', 'portraits')
FILL = (22, 20, 38)
img = Image.fromarray(final)
fcx, fcy = rig['face']
def portrait(w, h, dsize, poly, crop_size=96):
    crop = img.crop((fcx - crop_size // 2, fcy - int(crop_size * 0.42), fcx + crop_size // 2, fcy + int(crop_size * 0.58)))
    crop = crop.resize((dsize, dsize), Image.NEAREST)
    m = Image.new('L', (dsize, dsize), 0); hs = dsize / 2
    ImageDraw.Draw(m).polygon([(hs, 0), (dsize, hs), (hs, dsize), (0, hs)], fill=255)
    d = Image.new('RGBA', (dsize, dsize), (0, 0, 0, 0)); bgd = Image.new('RGBA', (dsize, dsize), (52, 16, 36, 255))
    bgd.alpha_composite(crop); d.paste(bgd, (0, 0), m)
    base = Image.new('RGBA', (w, h), FILL + (255,))
    x0_, y0_ = (w - dsize) // 2, (h - dsize) // 2
    base.alpha_composite(d, (x0_, y0_))
    ImageDraw.Draw(base).polygon([(x0_ + hs, y0_), (x0_ + dsize, y0_ + hs), (x0_ + hs, y0_ + dsize), (x0_, y0_ + hs)], outline=(200, 150, 90, 255))
    mm = Image.new('L', (w, h), 0); ImageDraw.Draw(mm).polygon(poly, fill=255); base.putalpha(mm)
    return base
portrait(92, 75, 74, [(12, 0), (91, 0), (79, 74), (0, 74)]).save(os.path.join(POR, 'collector_turn.png'))
portrait(81, 72, 70, [(0, 0), (80, 0), (80, 71), (0, 71)]).save(os.path.join(POR, 'collector_panel.png'))
print('collector portraits written')
