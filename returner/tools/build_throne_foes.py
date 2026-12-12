"""Act IV regular enemies of the Moon-Throne (names from the approved outline), built from the
author's two reference pictures (the figures already cut from them in assets/chars/) with
recolouring and pixel work:

- Lantern Bearer   <- Lys: the Collector's servant, crimson robes, a small porcelain mask, the
                      staff turned into a crook with a lantern of stolen memory hanging from it
- Moon Moth        <- Varric's torn cape, cut out and mirrored into four wings: pale silver-lilac,
                      crimson moon eye-spots, a furred body and feathered antennae
- Hollow Knight    <- Ronan himself: a returner who came back too many times; ash-pale, faceless,
                      crimson cracks of the Moon in him, his sword snapped
- Collector's Mask <- the Collector's porcelain mask, large and floating, a crimson veil (Varric's
                      cape again) trailing under it, a crack across it

Writes assets/chars/act4/<id>_body.png, <id>_idle.png, adds rigs and anims to rigs.json /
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
OUT = os.path.join(CH, 'act4'); os.makedirs(OUT, exist_ok=True)
POR = os.path.join(ROOT, 'assets', 'portraits')

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
VELVET = hexs('#12060e', '#220a18', '#360f24', '#4e1532', '#6e1c42', '#962653', '#c23a6a')
IVORY = hexs('#5e4f5a', '#8f7f86', '#bfb0ae', '#e2d6cc', '#f7efe6', '#fffaf4')
GOLD = hexs('#5a2e16', '#8e4f1f', '#c3842a', '#f0b84a', '#ffe08a', '#fff4c8')
CRIM = hexs('#4a0f33', '#96154b', '#c32f63', '#ff5f97', '#ffb3cf')
ASH = hexs('#16141c', '#24212c', '#37333f', '#4f4a57', '#6c6674', '#8e8896', '#b3aebb', '#dcd8e2')
LILAC = hexs('#2a2340', '#433a62', '#61568a', '#8579ad', '#aa9fcc', '#cfc6e6', '#ece6f8')
SMOKE = hexs('#1a1624', '#2a2436', '#3c344c', '#524866')
CYAN = hexs('#1e5a7a', '#359ae2', '#3fd2f2', '#8ff0ff', '#d8fbff')
IRON = hexs('#1a1626', '#3a3550', '#6a6488', '#a39fc0')

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1)
    return R[np.floor(t).astype(int)]

def load(path, pad):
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
    d = Image.new('RGBA', (dsize, dsize), (0, 0, 0, 0)); bgd = Image.new('RGBA', (dsize, dsize), (46, 20, 40, 255))
    bgd.alpha_composite(crop); d.paste(bgd, (0, 0), m)
    base = Image.new('RGBA', (w, h), (22, 20, 38, 255))
    x0, y0 = (w - dsize) // 2, (h - dsize) // 2
    base.alpha_composite(d, (x0, y0))
    ImageDraw.Draw(base).polygon([(x0 + hs, y0), (x0 + dsize, y0 + hs), (x0 + hs, y0 + dsize), (x0, y0 + hs)], outline=(190, 140, 110, 255))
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

def lantern(cv, x, y, C, s=1):
    """A lantern hanging under (x, y): chain, cap, a cage of gold with glowing glass, base."""
    for i in range(5 * s): cv.put(x, y + i, GOLD[2] if i % 2 else GOLD[1])
    top = y + 5 * s
    for i, w in enumerate((2, 4, 6, 8)):
        for dx in range(-w * s // 1, w * s + 1): cv.put(x + dx, top + i, GOLD[3] if dx < 0 else GOLD[2])
    for yy_ in range(top + 4, top + 4 + 16 * s):
        for dx in range(-8 * s, 8 * s + 1):
            if dx in (-8 * s, 8 * s, 0) or yy_ in (top + 4, top + 3 + 16 * s): c = GOLD[1] if dx > 0 else GOLD[2]
            else:
                r = abs(dx) / (8 * s) + abs(yy_ - top - 4 - 8 * s) / (9 * s)
                c = C[3] if r < 0.5 else C[2] if r < 0.9 else C[1]
            cv.put(x + dx, yy_, c)
    b = top + 4 + 16 * s
    for i, w in enumerate((8, 6, 3)):
        for dx in range(-w * s, w * s + 1): cv.put(x + dx, b + i, GOLD[2] if dx < 0 else GOLD[1])
    return (x, top + 4 + 8 * s)

def mask_face(cv, cx, cy, rx, ry, cracked=False, eye=CRIM):
    """A porcelain mask: an oval lit from the left, crescent eye-slits with a glow behind, crimson
    tears, a closed mouth, a gold crescent on the brow; cracked if asked."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d > 1: continue
            k = -(x - cx) / rx * 0.6 - (y - cy) / ry * 0.4
            c = IVORY[5] if k > 0.45 else IVORY[4] if k > -0.05 else IVORY[3] if k > -0.45 else IVORY[2]
            if d > 0.86: c = IVORY[1]
            cv.put(x, y, c)
    ey = cy - ry * 0.12
    for k in (-1, 1):
        ex = cx + k * rx * 0.42
        w = max(3, int(rx * 0.3))
        for dx in range(-w, w + 1):
            dy = int(round(0.6 * dx * dx / w))
            for t in range(2): cv.put(ex + dx, ey - dy + t, VELVET[0])
        cv.put(ex, ey, eye[3]); cv.put(ex + 1, ey, eye[2])
        for i in range(int(ry * 0.5)):
            cv.put(ex + k * (i // 4), ey + 3 + i, CRIM[2] if i < ry * 0.4 else CRIM[1])
    my = cy + ry * 0.5
    for dx in range(-int(rx * 0.25), int(rx * 0.25) + 1): cv.put(cx + dx, my + (1 if abs(dx) >= rx * 0.22 else 0), IVORY[1])
    for t in np.linspace(0.6, 2.55, 30):
        cv.put(cx + rx * 0.28 * math.cos(t), cy - ry * 0.62 - ry * 0.18 * math.sin(t), GOLD[3])
    if cracked:
        x, y = cx + rx * 0.2, cy - ry
        rnd = random.Random(4)
        while y < cy + ry * 0.4:
            cv.put(x, y, VELVET[1]); cv.put(x + 1, y, IVORY[1])
            y += 1; x += rnd.choice((-1, 0, 0, 1))

# =============================================================================================
# Lantern Bearer: Lys as the Collector's servant, a crook and a lantern instead of the staff
# =============================================================================================
def lantern_bearer():
    PT, PL, PR, PB = 30, 10, 40, 10
    src, A, lum, Hh, S, X, Y = load(os.path.join(CH, 'lys_body.png'), (PT, PL, PR, PB))
    H_, W_ = src.shape[:2]
    staff = A & (X >= 137) & ~((Y > 56) & (Y < 96) & (X < 150))
    A2 = A & ~staff
    pale = A2 & (lum > 0.55) & (S < 110)               # the pale cape and the hair: a grey veil
    warm = A2 & (Hh >= 5) & (Hh < 30) & (S > 70)       # the trim: gold
    out = np.zeros((H_, W_, 3), np.float32)
    out[A2] = ramp(VELVET, lum * 2.5)[A2]
    out[pale] = ramp(SMOKE, lum * 1.3)[pale]
    out[warm] = ramp(GOLD, 0.2 + lum * 1.3)[warm]
    body = np.zeros((H_, W_, 4), np.uint8); body[..., :3] = np.clip(out, 0, 255); body[..., 3] = np.where(A2, 255, 0)
    front = Canvas(H_, W_)
    # a hood over the hair (the veil drawn up), and a small mask in it
    for y in range(PT + 22, PT + 64):
        t = (y - PT - 22) / 42
        half = int(3 + 11 * min(1, t * 1.6) ** 0.8)
        for x in range(PL + 104 - half, PL + 104 + half + 1):
            k = (x - (PL + 104 - half)) / max(1, 2 * half)
            front.put(x, y, SMOKE[3] if k < 0.3 else SMOKE[2] if k < 0.75 else SMOKE[1])
        front.put(PL + 104 - half, y, SMOKE[0]); front.put(PL + 104 + half, y, SMOKE[0])
    mask_face(front, PL + 106, PT + 48, 7, 9)
    # the crook: the staff's line, curled over at the top, a lantern hanging from it
    sx = PL + 143
    for y in range(PT + 26, PT + 206):
        front.put(sx, y, GOLD[1] if y % 9 else GOLD[2]); front.put(sx + 1, y, VELVET[1])
    for t in np.linspace(0, math.pi * 1.1, 60):
        x = sx + 11 - 11 * math.cos(t); y = PT + 26 - 12 * math.sin(t)
        front.put(x, y, GOLD[2]); front.put(x + 1, y, GOLD[1])
    for d in range(-4, 5): front.put(PL + 146 + 0, PT + 80 + d * 0, IVORY[2])   # the hand stays where it holds
    lamp = lantern(front, sx + 22, PT + 22, hexs('#7a1238', '#d42a5e', '#ff7fa8', '#ffe0ea'))
    img = layers(body, front.a)
    img = outline(img, VELVET[0])
    img, x0, y0 = trim(img)
    ox, oy = PL - x0, PT - y0
    rig = {'foot': [118 + ox, 203 + oy], 'face': [106 + ox, 48 + oy], 'chest': [112 + ox, 100 + oy],
           'lamp': [lamp[0] - x0, lamp[1] - y0]}
    lx, ly = rig['lamp']
    def field(x, y, t):
        ph = TAU * t
        cape = (1 - ss(x, ox + 60, ox + 95)) * ss(y, oy + 60, oy + 120)
        sw = np.exp(-(((x - lx) / 12.0) ** 2 + ((y - ly) / 18.0) ** 2))
        dx = cape * 3 * np.sin(ph + y * 0.06) + sw * 2.2 * math.sin(ph + 0.8) * np.clip((y - ly + 18) / 30, 0, 1)
        return dx, cape * 1.2 * np.sin(ph + x * 0.05) - (1 - ss(y, oy + 60, oy + 80)) * 0.6 * math.sin(ph)
    finish('lantern_bearer', img, rig, field, 70)

# =============================================================================================
# Moon Moth: four wings cut from Varric's torn cape, mirrored; a furred body
# =============================================================================================
def moon_moth():
    v = np.array(Image.open(os.path.join(CH, 'varric_body.png')).convert('RGBA'))
    Y_, X_ = np.mgrid[0:v.shape[0], 0:v.shape[1]]
    tear = 176 + 14 * np.sin(Y_ * 0.21) + 8 * np.sin(Y_ * 0.057 + 1.3)
    cape = (v[..., 3] > 0) & (X_ > tear) & (Y_ > 40)
    cut = np.zeros_like(v); cut[cape] = v[cape]
    cut, _, _ = trim(cut)
    lum_c = cut[..., :3].astype(np.float32).mean(2) / 255
    def wing(scale, rot):
        h, w = cut.shape[:2]
        img = np.zeros((h, w, 4), np.uint8)
        a = cut[..., 3] > 0
        col = ramp(LILAC, 0.25 + lum_c * 1.25)
        img[..., :3] = np.clip(col, 0, 255); img[..., 3] = np.where(a, 255, 0)
        # veins: dark lines fanning from the root (top left of the cape cut)
        for ang in np.linspace(0.15, 1.35, 6):
            for r in range(4, int(max(h, w) * 1.1)):
                x, y = int(r * math.cos(ang)), int(r * math.sin(ang))
                if 0 <= x < w and 0 <= y < h and a[y, x]: img[y, x, :3] = LILAC[1]
        # the crimson moon eye-spot
        cx_, cy_ = int(w * 0.5), int(h * 0.42)
        for y in range(h):
            for x in range(w):
                if not a[y, x]: continue
                d = math.hypot(x - cx_, (y - cy_) * 1.1)
                if d < 9: img[y, x, :3] = CRIM[3] if d < 4 else CRIM[2] if d < 6.5 else VELVET[1]
                elif d < 11: img[y, x, :3] = IVORY[4]
        img = outline(img, LILAC[0], inside=True)
        # the root (the cape's shoulder, top left) is marked in a spare channel so it can be found
        # again after the rotation: the wing is pinned to the body there
        sw, sh = max(1, int(w * scale)), max(1, int(h * scale))
        im = np.array(Image.fromarray(img).resize((sw, sh), Image.NEAREST))
        mark = np.zeros((sh, sw), np.uint8); mark[0:4, 0:4] = 255
        rim_ = np.array(Image.fromarray(im).rotate(rot, resample=Image.NEAREST, expand=True))
        rmk = np.array(Image.fromarray(mark).rotate(rot, resample=Image.NEAREST, expand=True))
        ys, xs = np.where(rmk > 0)
        return rim_, (int(xs.mean()), int(ys.mean()))
    # the cape runs from its root (top left) down to the right: turned up by these angles it spreads
    # sideways like a wing; the hind wing droops
    (fore, froot), (hind, hroot) = wing(0.46, 62), wing(0.34, 18)
    Wd, Hd = 300, 220
    base = np.zeros((Hd, Wd, 4), np.uint8)
    cx = Wd // 2
    def paste(img, root, ax, ay, flip):
        im = img[:, ::-1] if flip else img
        h, w = im.shape[:2]
        rx = (w - 1 - root[0]) if flip else root[0]
        x, y = ax - rx, ay - root[1]
        for yy_ in range(h):
            for xx_ in range(w):
                if im[yy_, xx_, 3] and 0 <= y + yy_ < Hd and 0 <= x + xx_ < Wd: base[y + yy_, x + xx_] = im[yy_, xx_]
    paste(hind, hroot, cx + 2, 92, False); paste(hind, hroot, cx - 2, 92, True)    # hind wings, lower
    paste(fore, froot, cx + 3, 72, False); paste(fore, froot, cx - 3, 72, True)    # fore wings, raised
    cv = Canvas(Hd, Wd); cv.a = base
    for y in range(62, 132):                                                 # the furred body
        t = (y - 62) / 70
        half = 7 * math.sin(math.pi * min(1, t * 1.15 + 0.08)) + 1
        for x in range(int(cx - half), int(cx + half) + 1):
            k = (x - cx) / max(1, half)
            c = IVORY[3] if k < -0.3 else IVORY[2] if k < 0.4 else IVORY[1]
            if (y + x) % 5 == 0: c = IVORY[1]
            if 98 < y < 128 and (y // 5) % 2: c = SMOKE[2]                   # bands on the abdomen
            cv.put(x, y, c)
    for k in (-1, 1):                                                        # eyes and feathered antennae
        cv.put(cx + k * 3, 66, CRIM[3]); cv.put(cx + k * 3, 67, CRIM[2])
        for i in range(18):
            x, y = cx + k * (2 + i * 0.9 + 0.03 * i * i), 62 - i * 1.0
            cv.put(x, y, IVORY[2])
            if i % 3 == 0 and i > 4:
                for j in range(1, 4): cv.put(x + k * j * 0.6, y + j, IVORY[1])
    img = outline(cv.a, VELVET[0])
    img, x0, y0 = trim(img)
    h, w = img.shape[:2]
    bcx = cx - x0
    rig = {'foot': [bcx, h + 70], 'face': [bcx, 66 - y0], 'chest': [bcx, 95 - y0]}
    def field(x, y, t):
        ph = TAU * t
        wgt = np.clip(np.abs(x - bcx) / (w / 2), 0, 1) ** 1.2                # 0 at the body, 1 at the tips
        flap = math.sin(ph)
        dy = wgt * 10 * flap                                                 # tips rise and fall
        dx = -np.sign(x - bcx) * wgt * 4 * (1 - math.cos(ph)) / 2            # and draw in a little
        return dx, dy + 2 * math.sin(ph + 1.5)
    finish('moon_moth', img, rig, field, 64)

# =============================================================================================
# Hollow Knight: Ronan, a returner who came back too many times: ash-pale, faceless, cracked
# =============================================================================================
def hollow_knight():
    PT, PL, PR, PB = 10, 20, 110, 10
    src, A, lum, Hh, S, X, Y = load(os.path.join(CH, 'ronan_body.png'), (PT, PL, PR, PB))
    H_, W_ = src.shape[:2]
    red = A & ((Hh > 150) | (Hh < 8)) & (S > 100)                            # the scarf and cape
    hair = A & (Y < 70) & (X > 140) & (lum < 0.35)
    out = np.zeros((H_, W_, 3), np.float32)
    out[A] = ramp(ASH, 0.18 + lum * 2.1)[A]
    out[red] = ramp(SMOKE, lum * 1.6)[red]                                   # the cape gone grey
    out[hair] = ramp(ASH, 0.05 + lum * 1.2)[hair]
    # the face: hollow (a dark smooth blank) with two pale points
    face = A & (X > 172) & (X < 194) & (Y > 24) & (Y < 54)
    out[face] = ASH[1]
    out[PT + 38, PL + 185] = CYAN[3]; out[PT + 38, PL + 191] = CYAN[2]
    # the Moon's cracks: crimson lines that glow through the armour
    rnd = random.Random(8)
    for _ in range(9):
        x, y = rnd.randint(110, 200), rnd.randint(60, 190)
        for i in range(rnd.randint(10, 26)):
            if 0 <= PT + y < H_ and 0 <= PL + x < W_ and A[PT + y, PL + x] and not face[PT + y, PL + x]:
                out[PT + y, PL + x] = CRIM[3] if i % 3 else CRIM[2]
            x += rnd.choice((-1, 0, 1)); y += rnd.choice((1, 1, 0, -1))
    body = np.zeros((H_, W_, 4), np.uint8); body[..., :3] = np.clip(out, 0, 255); body[..., 3] = np.where(A, 255, 0)
    # the snapped sword, in his hand (Ronan's blade, drained to grey iron, broken past the middle)
    rr = json.load(open(os.path.join(CH, 'rigs.json')))['ronan']
    wsrc = np.array(Image.open(os.path.join(CH, 'ronan_weapon.png')).convert('RGBA'))
    gx, gy = rr['weapon']['grip']; tx, ty = rr['weapon']['tip']
    wl = wsrc[..., :3].astype(np.float32).mean(2) / 255
    wout = wsrc.copy(); wa = wsrc[..., 3] > 0
    wout[..., :3] = np.where(wa[..., None], ramp(IRON, 0.1 + wl * 1.1), 0).astype(np.uint8)
    yy, xx = np.mgrid[0:wsrc.shape[0], 0:wsrc.shape[1]]
    along = ((xx - gx) * (tx - gx) + (yy - gy) * (ty - gy)) / ((tx - gx) ** 2 + (ty - gy) ** 2)
    jag = 0.55 + 0.04 * np.sin(yy * 1.7 + xx * 0.9)
    wout[along > jag] = 0
    hx, hy = rr['grip']
    sword = np.zeros((H_, W_, 4), np.uint8)
    for y in range(wout.shape[0]):
        for x in range(wout.shape[1]):
            if wout[y, x, 3]:
                X2, Y2 = PL + hx + (x - gx), PT + hy + (y - gy)
                if 0 <= X2 < W_ and 0 <= Y2 < H_: sword[Y2, X2] = wout[y, x]
    img = layers(body, sword)
    img = outline(img, ASH[6], inside=True)
    img, x0, y0 = trim(img)
    ox, oy = PL - x0, PT - y0
    rig = {'foot': [rr['foot'][0] + ox, rr['foot'][1] + oy], 'face': [183 + ox, 40 + oy], 'chest': [160 + ox, 110 + oy]}
    def field(x, y, t):
        ph = TAU * t
        capek = (1 - ss(x, ox + 90, ox + 140)) * ss(y, oy + 60, oy + 100)
        dx = capek * 3.5 * np.sin(ph + y * 0.05)
        return dx, capek * 1.5 * np.sin(ph + x * 0.04) - (1 - ss(y, oy + 100, oy + 140)) * 0.7 * math.sin(ph)
    finish('hollow_knight', img, rig, field, 64)

# =============================================================================================
# The Collector's Mask: a great porcelain mask floating, a crimson veil trailing under it
# =============================================================================================
def collector_mask():
    v = np.array(Image.open(os.path.join(CH, 'varric_body.png')).convert('RGBA'))
    Y_, X_ = np.mgrid[0:v.shape[0], 0:v.shape[1]]
    tear = 176 + 14 * np.sin(Y_ * 0.21) + 8 * np.sin(Y_ * 0.057 + 1.3)
    piece = (v[..., 3] > 0) & (X_ > tear) & (Y_ > 150)
    cut = np.zeros_like(v); cut[piece] = v[piece]
    cut, _, _ = trim(cut)
    lum_c = cut[..., :3].astype(np.float32).mean(2) / 255
    veil = np.zeros_like(cut); a = cut[..., 3] > 0
    veil[..., :3] = np.clip(ramp(VELVET, 0.2 + lum_c * 2.0), 0, 255); veil[..., 3] = np.where(a, 255, 0)
    veil = np.array(Image.fromarray(veil).resize((int(cut.shape[1] * 0.55), int(cut.shape[0] * 0.75)), Image.NEAREST))
    Wd, Hd = 150, 200
    cv = Canvas(Hd, Wd)
    vh, vw = veil.shape[:2]
    vx = (Wd - vw) // 2 + 10
    reg = cv.a[60:60 + vh, vx:vx + vw]; reg[:] = veil[:reg.shape[0], :reg.shape[1]]
    for k in (-1, 1):                                                       # gold ribbons at the temples
        for i in range(40):
            cv.put(Wd // 2 + k * (30 + i * 0.15), 52 + i, GOLD[2] if i % 4 else GOLD[3])
    mask_face(cv, Wd // 2, 50, 30, 38, cracked=True)
    img = outline(cv.a, VELVET[0])
    img, x0, y0 = trim(img)
    h, w = img.shape[:2]
    fcx, fcy = Wd // 2 - x0, 50 - y0
    rig = {'foot': [fcx, h + 50], 'face': [fcx, fcy], 'chest': [fcx, fcy + 10]}
    def field(x, y, t):
        ph = TAU * t
        vw_ = ss(y, fcy + 30, fcy + 60)                                      # the veil ripples below the mask
        dx = vw_ * 4 * np.sin(ph + y * 0.07)
        return dx, 2.5 * math.sin(ph) + vw_ * 1.5 * np.sin(ph + x * 0.1)
    finish('collector_mask', img, rig, field, 76)

lantern_bearer(); moon_moth(); hollow_knight(); collector_mask()
rp = os.path.join(OUT, 'rigs.json'); ap = os.path.join(OUT, 'anims.json')
rigs = json.load(open(rp)) if os.path.exists(rp) else {}; rigs.update(RIGS); json.dump(rigs, open(rp, 'w'), indent=1)
anims = json.load(open(ap)) if os.path.exists(ap) else {}; anims.update(ANIMS); json.dump(anims, open(ap, 'w'), indent=1)
print('written', list(RIGS))
