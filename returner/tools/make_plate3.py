"""Act III background, the Hollow Archive, built from the drowned ruins plate (itself cut from the
author's second reference, ref_guardian.png).

The ruins keep their structure: pillars, arches, banners, the wet floor and the mist. What changes:
1. the open sky and the arch openings become walls of shelved books, pixelled at the plate's own
   pixel size and lost in the dark toward the top;
2. the teal daylight is recoloured to the indoor night of the game's violet ramp; the crimson
   glows stay (the Moon's colour, as in both references);
3. candle points of gold light are added along the shelves.
Writes assets/bg/archive.png and archive_wide.png (wide: the same, extended like ruins_wide).
"""
import os, random
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = os.path.join(ROOT, 'assets', 'bg')
SRC = np.array(Image.open(os.path.join(BG, 'ruins.png')).convert('RGB')).astype(np.float32)
SRCW = np.array(Image.open(os.path.join(BG, 'ruins_wide.png')).convert('RGB')).astype(np.float32)

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
# book cloth, from the game's ramps (crimson, violet, gold, cyan, smoke), darkened for leather
BOOKS = hexs('#96154b', '#6e1f3a', '#c32f63', '#453d6e', '#5e3f83', '#6a46c8', '#3e4c89', '#c34a2a', '#7a1c4a', '#372f58', '#4c4370', '#251f40')
WOOD = hexs('#1a1426', '#2a2140', '#3a2e52')
NIGHT = hexs('#0d0b18', '#1e1930', '#2a2448', '#3e3766', '#5a5390', '#8d86c0', '#cfc8f0')

def shelf_wall(w, h, px, seed, row_h, glow_p=0.03):
    """A wall of shelves: rows of book spines at an art-pixel size of px screen pixels."""
    rnd = random.Random(seed)
    aw, ah = w // px + 1, h // px + 1
    img = np.zeros((ah, aw, 3), np.float32)
    glow = np.zeros((ah, aw), np.float32)
    y = 0
    while y < ah:
        img[y:y + 2] = WOOD[1]; img[y + 2:y + 3] = WOOD[2] * 0.8     # the board and its lit edge
        top = y + 3; bottom = y + row_h
        x = 0
        while x < aw:
            bw = rnd.choice((2, 2, 3, 3, 3, 4, 5))
            if rnd.random() < 0.06:            # a gap, or a leaning book
                x += rnd.randint(2, 6); continue
            bh = rnd.randint(int(row_h * 0.55), row_h - 4)
            c = BOOKS[rnd.randrange(len(BOOKS))] * rnd.uniform(0.75, 1.1)
            y0 = bottom - bh
            img[y0:bottom, x:x + bw] = c
            img[y0:bottom, x:x + 1] = c * 1.25                       # lit spine edge
            img[y0:bottom, x + bw - 1:x + bw] = c * 0.6
            band = y0 + rnd.randint(2, max(3, bh // 3))               # a gilt band on some spines
            if rnd.random() < 0.45: img[band:band + 1, x:x + bw] = hexs('#c3a04a')[0] * rnd.uniform(0.6, 1.0)
            if rnd.random() < glow_p: glow[y0:bottom, x:x + bw] = 1  # a forgotten thing, still glowing
            x += bw
        img[bottom:bottom + 1] = WOOD[0]
        y = bottom + 1
    big = np.kron(img, np.ones((px, px, 1), np.float32))[:h, :w]
    g = np.kron(glow, np.ones((px, px), np.float32))[:h, :w]
    return big, g

def build(src, ox):
    h, w = src.shape[:2]
    r, g, b = src[..., 0], src[..., 1], src[..., 2]
    L = src.mean(2)
    yy, xx = np.mgrid[0:h, 0:w]
    xr = xx - ox                                             # x in the reference's frame
    # the sky and the arch openings (bright teal) in the upper part; the mist over the water stays
    # everything hazy above the waterline becomes shelves; the dark stone (towers, pillars, arch
    # stone, bridges) stays with a crisp edge. The left tower and the crimson lights stay whole.
    crim0 = r - np.maximum(g, b) > 30
    region = (yy < 548) & ~(xr < 285) & ~crim0
    air = np.clip((L - 80) / 8, 0, 1) * region
    air = cv2.morphologyEx(air, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    sky = air > 0.5
    soft = air
    # far shelves (behind the arches, small) and the upper wall (bigger, nearer)
    far, gfar = shelf_wall(w, h, 2, 31, 15, 0.025)
    near, gnear = shelf_wall(w, h, 3, 32, 17, 0.02)
    wall = np.where((yy < 230)[..., None], near, far)
    gl = np.where(yy < 230, gnear, gfar)
    # depth: the wall sinks into the dark toward the top and into a violet haze lower down
    up = np.clip(1 - yy / 470, 0, 1)[..., None]
    wall = wall * (0.55 + 0.45 * (1 - up)) * 0.85
    haze = NIGHT[2] * 0.9
    wall = wall * (1 - 0.35 * (1 - up)) + haze * 0.35 * (1 - up)
    # atmospheric perspective: the far wall loses colour into the violet dark
    grey = wall.mean(2, keepdims=True)
    far_k = np.clip((yy - 200) / 280, 0, 1)[..., None]
    wall = (wall * (1 - 0.35 * far_k) + (grey * 0.5 + NIGHT[2] * 0.5) * 0.35 * far_k) * 0.82
    wall = wall + gl[..., None] * hexs('#3fd2f2')[0] * 0.55
    # recolour the stone: luminance onto the night ramp, the crimson glows kept
    crim = np.clip((r - np.maximum(g, b) - 25) / 60, 0, 1)
    lum = (0.3 * r + 0.55 * g + 0.15 * b) / 255
    idx = np.clip((lum ** 1.25) * 1.35, 0, 0.999) * (len(NIGHT) - 1)   # a little more contrast than the misty source
    i0 = np.floor(idx).astype(int); f = (idx - i0)[..., None]
    night = NIGHT[i0] * (1 - f) + NIGHT[np.minimum(i0 + 1, len(NIGHT) - 1)] * f
    out = night * (1 - crim[..., None]) + src * crim[..., None]
    # the shelves take the place of the sky, under the plate's own haze (its brightness, recoloured),
    # so the edges and the mist melt into them instead of cutting a hole
    fogged = wall
    out = out * (1 - soft[..., None]) + fogged * soft[..., None]
    # the wet floor reflects the shelves and candles (mirrored about the waterline, softened)
    wl = 546
    rows = np.clip(2 * wl - yy, 0, h - 1)
    refl = cv2.GaussianBlur(out[rows, xx], (0, 0), sigmaX=1.5, sigmaY=5)
    wet = np.clip((yy - wl) / 30, 0, 1) * np.clip((760 - yy) / 200, 0, 1) * 0.3
    out = out * (1 - wet[..., None]) + refl * wet[..., None]
    # clean haze bands: thick at the waterline, thinning upward; and drifting banks (soft noise)
    rng = np.random.default_rng(5)
    nz = cv2.resize(rng.random((h // 60 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    nz = cv2.GaussianBlur(nz, (0, 0), 30)
    band = np.exp(-((yy - 532) / 50.0) ** 2) * (0.5 + 0.5 * nz) * 0.85 + np.clip((420 - yy) / 420, 0, 1) * 0.22
    band = np.clip(band, 0, 0.8)[..., None]
    out = out * (1 - band) + NIGHT[3] * 0.85 * band
    cool = cv2.GaussianBlur(soft * (yy > 200), (0, 0), 40)
    out = out + cool[..., None] * hexs('#3fd2f2')[0] * 0.12
    # candles: small gold points along the shelf bottoms, each with a warm pool of light
    rnd = random.Random(7)
    light = np.zeros((h, w), np.float32)
    pts = []
    for _ in range(70):
        x, y = rnd.randrange(w), rnd.randrange(40, 460)
        if soft[y, x] > 0.9: pts.append((x, y))
    for x, y in pts:
        cv2.circle(light, (x, y), rnd.randint(18, 34), 1.0, -1)
    light = cv2.GaussianBlur(light, (0, 0), 16) * 0.5
    out = out + light[..., None] * hexs('#f08a2a')[0] * 0.35
    for x, y in pts:
        out[y - 3:y + 1, x - 1:x + 2] = hexs('#ffe08a')[0]
        out[y - 5:y - 3, x:x + 1] = hexs('#fff6d0')[0]
    return np.clip(out, 0, 255).astype(np.uint8)

Image.fromarray(build(SRC, 0)).save(os.path.join(BG, 'archive.png'))
pad = (SRCW.shape[1] - SRC.shape[1]) // 2
Image.fromarray(build(SRCW, pad)).save(os.path.join(BG, 'archive_wide.png'))
print('archive written')
