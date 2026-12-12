"""Act V boss, the Unreturned, built on Varric's figure from the author's first reference
(assets/chars/varric_body.png) with Ronan's face from his card portrait (cut from the same
reference), plus pixel work.

The approved outline: everything the returners lost, given a body, wearing Varric's crown and
Ronan's face. So:
- Varric's robe goes pale and drowned (pearl over the deep violet of the Moon's sea);
- the cape becomes everything forgotten: pale cloth full of small lights (lanterns, stars, gold);
- the tabard's runes turn gold;
- in the hood, Ronan's face, pale as the sea, with the Moon's crimson in the eyes;
- on the hood, Varric's crown (pixel work);
- the blade is Skybreaker, drained white;
- phase three: the same figure cracked with gold light (unreturned_p3_*).
Writes assets/chars/act5/: unreturned_body/idle, unreturned_p3_body/idle, unreturned_weapon,
rigs.json, anims.json; portraits unreturned_turn / unreturned_panel.
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import cv2
from build_variants import ss, warp_frames, TAU

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'chars', 'act5'); os.makedirs(OUT, exist_ok=True)
POR = os.path.join(ROOT, 'assets', 'portraits')
SRC = np.array(Image.open(os.path.join(ROOT, 'assets', 'chars', 'varric_body.png')).convert('RGBA'))
CARD = Image.open(os.path.join(POR, 'ronan_card.png')).convert('RGB')
VR = json.load(open(os.path.join(ROOT, 'assets', 'chars', 'rigs.json')))['varric']

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
PEARL = hexs('#100e20', '#1e1b34', '#302c4c', '#4a4568', '#6c6790', '#9893b6', '#c6c2dc', '#efecf8')
SEA = hexs('#2a2448', '#463e6c', '#6a6096', '#958cbc', '#c0b8dc', '#e6e0f4')
GOLD = hexs('#6e3a1f', '#c3742a', '#f0b04a', '#ffe08a', '#fff4c8')
CRIM = hexs('#5e0f33', '#b8295a', '#ff4a7a', '#ffb0c6')

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1); return R[np.floor(t).astype(int)]

PADT, PADL, PADR = 30, 8, 8
h0, w0 = SRC.shape[:2]
H, W = h0 + PADT, w0 + PADL + PADR
src = np.zeros((H, W, 4), np.uint8); src[PADT:, PADL:PADL + w0] = SRC
rgb = src[..., :3].astype(np.float32); A = src[..., 3] > 0
hsv = cv2.cvtColor(src[..., :3], cv2.COLOR_RGB2HSV).astype(int)
Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2] / 255.0
yy, xx = np.mgrid[0:H, 0:W]
X, Y = xx - PADL, yy - PADT
lum = rgb.mean(2) / 255

mag = A & ((Hh > 140) | (Hh < 5)) & (S > 90)
tear = 176 + 14 * np.sin(Y * 0.21) + 8 * np.sin(Y * 0.057 + 1.3)
cape = A & ((X > tear) | (mag & (X > 148)) | (mag & (Y > 215) & (X > 118)))
cape = cv2.morphologyEx(cape.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool) & A
pink = A & ((Hh > 155) | (Hh < 5)) & (S > 140) & (V > 0.5)
runes = pink & ~cape & (X > 38) & (X < 88) & (Y > 100) & (Y < 312)
gold = A & (Hh >= 5) & (Hh < 30) & (S > 80) & (V > 0.43)
fur = A & (S < 90) & (V > 0.55) & (Y < 130)

out = np.zeros((H, W, 3), np.float32)
out[A] = ramp(PEARL, lum * 2.3 + 0.05)[A]
out[fur] = ramp(PEARL, 0.55 + lum * 0.5)[fur]
# the cape: the pale sea of everything forgotten, darker toward its torn ends, with lights in it
capek = np.clip((X - 150) / 200, 0, 1)
out[cape] = ramp(SEA, (0.25 + lum * 1.2) * (1 - 0.45 * capek))[cape]
rnd = random.Random(7)
cy_, cx_ = np.nonzero(cape)
for i in rnd.sample(range(len(cy_)), min(len(cy_), 170)):
    y, x = cy_[i], cx_[i]
    c = [GOLD[3], CRIM[2], PEARL[7], SEA[5]][rnd.randrange(4)]
    out[y, x] = c
    if rnd.random() < 0.3:          # a few are lanterns: a small cross of light
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= y + dy < H and 0 <= x + dx < W and cape[y + dy, x + dx]: out[y + dy, x + dx] = out[y + dy, x + dx] * 0.4 + c * 0.6
out[runes] = ramp(GOLD, 0.35 + lum * 1.1)[runes]
out[gold] = ramp(GOLD, lum * 1.3)[gold]

# Ronan's face in the hood: the card's face, mirrored to look the way Varric looks, drained pale
fcx, fcy = PADL + 67, PADT + 33          # the middle of the hood's opening (Varric's pixels + pad)
fw_, fh_ = 22, 28
face = CARD.crop((50, 28, 96, 88)).transpose(Image.FLIP_LEFT_RIGHT).resize((fw_, fh_), Image.LANCZOS)
fa = np.array(face).astype(np.float32)
fl = fa.mean(2) / 255
fpale = ramp(PEARL, 0.2 + fl * 1.05)
eyesk = (fa[..., 0] < 90) & (fl < 0.3)
oval = np.zeros((fh_, fw_), bool)
for y in range(fh_):
    for x in range(fw_):
        oval[y, x] = ((x - fw_ / 2 + 0.5) / (fw_ / 2)) ** 2 + ((y - fh_ / 2 + 0.5) / (fh_ / 2)) ** 2 < 1
x0, y0 = fcx - fw_ // 2, fcy - fh_ // 2
reg = out[y0:y0 + fh_, x0:x0 + fw_]
inhood = A[y0:y0 + fh_, x0:x0 + fw_] & oval
reg[inhood] = fpale[inhood]
# the hood's shadow keeps the top of the face; the eyes catch the Moon
reg[:4][inhood[:4]] = reg[:4][inhood[:4]] * 0.45
for ex in (x0 + 7, x0 + 14):
    ey = y0 + 12
    out[ey, ex - 1:ex + 2] = CRIM[2]; out[ey - 1, ex] = CRIM[3]

body = np.zeros((H, W, 4), np.uint8)
body[..., :3] = np.clip(out, 0, 255); body[..., 3] = src[..., 3]

# Varric's crown on the hood (pixel work): a gold band with five points and a crimson stone
cw, cxl = 26, PADL + 60
# it sits on the hood: just below where the hood's outline crosses the crown's ends
tops = [int(np.nonzero(A[:, x])[0][0]) for x in range(cxl + 3, cxl + cw - 3)]
hy = int(np.median(tops)) - 2
def put(x, y, c):
    if 0 <= y < H and 0 <= x < W: body[y, x, :3] = c; body[y, x, 3] = 255
band = hy + 9
for x in range(cxl, cxl + cw):
    for y in range(band, band + 5): put(x, y, GOLD[2] if y < band + 3 else GOLD[1])
    put(x, band, GOLD[3])
for k in range(5):
    px = cxl + 2 + k * (cw - 5) // 4
    tall = 9 if k == 2 else 6 if k in (1, 3) else 5
    for d in range(tall):
        for w in range(-max(0, 1 - d // 4), max(0, 1 - d // 4) + 1): put(px + w, band - d, GOLD[3] if w <= 0 else GOLD[2])
    put(px, band - tall, GOLD[4])
for d in (0, 1):
    for e in (0, 1): put(cxl + cw // 2 - 1 + d, band + 1 + e, CRIM[2] if e else CRIM[3])
# a cold rim of moonlight down the body's front edge (where it faces the party)
edge = A & ~cape
left = edge & ~np.roll(edge, 1, axis=1)
body[left & (Y > 20), :3] = np.clip(body[left & (Y > 20), :3].astype(int) + 50, 0, 255)

# ---- phase three: cracked with gold light (Skybreaker's own) ---------------------------------
p3 = body.copy()
rnd = random.Random(11)
crack = np.zeros((H, W), np.uint8)
for _ in range(14):
    x, y = rnd.randrange(PADL + 20, PADL + 170), rnd.randrange(PADT + 30, PADT + 320)
    a = rnd.uniform(0, TAU)
    for _s in range(rnd.randint(20, 45)):
        a += rnd.uniform(-0.6, 0.6)
        x2, y2 = int(x + 3 * math.cos(a)), int(y + 3 * math.sin(a))
        cv2.line(crack, (x, y), (x2, y2), 255, 1); x, y = x2, y2
crack = (crack > 0) & A
halo = cv2.dilate(crack.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & A & ~crack
p3[halo, :3] = np.clip(p3[halo, :3] * 0.5 + GOLD[2] * 0.5, 0, 255)
p3[crack, :3] = GOLD[4]
p3[runes, :3] = GOLD[4]

# ---- the blade: Skybreaker, drained white (Varric's weapon rig) ----------------------------------
wsrc = np.array(Image.open(os.path.join(ROOT, 'assets', 'chars', 'varric_weapon.png')).convert('RGBA'))
wl = wsrc[..., :3].mean(2) / 255
w = wsrc.copy()
w[..., :3] = np.clip(ramp(PEARL, 0.25 + wl * 1.1), 0, 255)
whsv = cv2.cvtColor(wsrc[..., :3], cv2.COLOR_RGB2HSV).astype(int)
wg = (whsv[..., 0] >= 5) & (whsv[..., 0] < 30) & (whsv[..., 1] > 80)
w[wg, :3] = ramp(GOLD, wl[wg] * 1.3 + 0.2)
Image.fromarray(w).save(os.path.join(OUT, 'unreturned_weapon.png'))

# ---- idle: the cape moves like water, a slow breath ------------------------------------------------
def field(x, y, t):
    ph = TAU * t
    ck = ss(x, PADL + 150, PADL + 230) * ss(y, PADT + 50, PADT + 110)
    dx = ck * 4 * np.sin(ph + y * 0.04)
    dy = ck * 2.2 * np.sin(ph + x * 0.03 + 0.7)
    torso = (1 - ss(y, PADT + 140, PADT + 170)) * (1 - ss(x, PADL + 150, PADL + 180))
    return dx, dy - torso * (0.6 + 0.6 * math.sin(ph))
anims = {}
for name, img in (('unreturned', body), ('unreturned_p3', p3)):
    Image.fromarray(img).save(os.path.join(OUT, name + '_body.png'))
    frames, pad = warp_frames(img, field)
    Image.fromarray(np.concatenate(frames, axis=1)).save(os.path.join(OUT, name + '_idle.png'))
    anims[name + '_idle'] = {'w': frames[0].shape[1], 'h': frames[0].shape[0], 'frames': len(frames), 'pad': pad}
rig = {'foot': [VR['foot'][0] + PADL, VR['foot'][1] + PADT], 'size': [W, H],
       'grip': [VR['grip'][0] + PADL, VR['grip'][1] + PADT], 'weapon': VR['weapon'],
       'face': [fcx, fcy], 'crown': [cxl + cw // 2, band - 4], 'chest': [PADL + 70, PADT + 150], 'home': [1190, 485]}
json.dump({'unreturned': rig, 'unreturned_p3': rig}, open(os.path.join(OUT, 'rigs.json'), 'w'), indent=1)
json.dump(anims, open(os.path.join(OUT, 'anims.json'), 'w'), indent=1)
print('unreturned', rig)

# ---- portraits ------------------------------------------------------------------------------------------
FILL = (22, 20, 38)
img = Image.fromarray(body)
def portrait(w, h, dsize, poly, crop_size=70):
    crop = img.crop((fcx - crop_size // 2, fcy - int(crop_size * 0.5), fcx + crop_size // 2, fcy + int(crop_size * 0.5)))
    crop = crop.resize((dsize, dsize), Image.NEAREST)
    m = Image.new('L', (dsize, dsize), 0); hs = dsize / 2
    ImageDraw.Draw(m).polygon([(hs, 0), (dsize, hs), (hs, dsize), (0, hs)], fill=255)
    d = Image.new('RGBA', (dsize, dsize), (0, 0, 0, 0)); bgd = Image.new('RGBA', (dsize, dsize), (40, 34, 64, 255))
    bgd.alpha_composite(crop); d.paste(bgd, (0, 0), m)
    base = Image.new('RGBA', (w, h), FILL + (255,))
    x0, y0 = (w - dsize) // 2, (h - dsize) // 2
    base.alpha_composite(d, (x0, y0))
    ImageDraw.Draw(base).polygon([(x0 + hs, y0), (x0 + dsize, y0 + hs), (x0 + hs, y0 + dsize), (x0, y0 + hs)], outline=(150, 140, 170, 255))
    mm = Image.new('L', (w, h), 0); ImageDraw.Draw(mm).polygon(poly, fill=255); base.putalpha(mm)
    return base
portrait(92, 75, 74, [(12, 0), (91, 0), (79, 74), (0, 74)]).save(os.path.join(POR, 'unreturned_turn.png'))
portrait(81, 72, 70, [(0, 0), (80, 0), (80, 71), (0, 71)]).save(os.path.join(POR, 'unreturned_panel.png'))
print('unreturned portraits written')
