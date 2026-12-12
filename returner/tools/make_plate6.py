"""The Moonwell Depths background, built from the Hollow Archive plate (itself rebuilt from the
author's second reference, ref_guardian.png).

The approved outline names the place (an endless dungeon under the Moon); its look is a proposal:
the Archive's halls sunk deep under water, recoloured to an abyssal teal, lit by one shaft of
moonlight falling from the well's mouth far above; the floor is wet and shines; pale motes sink.
Writes assets/bg/depths.png and depths_wide.png (wide: the same, from archive_wide).
"""
import os, random
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = os.path.join(ROOT, 'assets', 'bg')
SRC = np.array(Image.open(os.path.join(BG, 'archive.png')).convert('RGB')).astype(np.float32)
SRCW = np.array(Image.open(os.path.join(BG, 'archive_wide.png')).convert('RGB')).astype(np.float32)

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
DEEP = hexs('#03060c', '#081420', '#0d2232', '#143646', '#1d5060', '#2f7680', '#5aa8aa', '#a8e6dc', '#e8fff8')

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1); i = np.floor(t).astype(int); f = (t - i)[..., None]
    return R[i] * (1 - f) + R[np.minimum(i + 1, len(R) - 1)] * f

def build(src, ox):
    h, w = src.shape[:2]
    r, g, b = src[..., 0], src[..., 1], src[..., 2]
    lum = (0.3 * r + 0.55 * g + 0.15 * b) / 255
    out = ramp(DEEP, np.clip(lum ** 0.85 * 1.7 + 0.08, 0, 1))
    YY, XX = np.mgrid[0:h, 0:w]
    # the shaft of moonlight from the well's mouth (top centre), widening as it falls
    cx = 836 + ox
    half = 120 + YY * 0.32
    shaft = np.clip(1 - np.abs(XX - cx - (YY - 0) * 0.08) / half, 0, 1) ** 1.6 * np.clip(1 - YY / 900, 0.15, 1)
    out = out + shaft[..., None] * hexs('#cffff4')[0] * 0.38
    # where the shaft lands: a pool of light on the wet floor
    pool = np.exp(-(((XX - cx - 60) / 420.0) ** 2) - (((YY - 640) / 70.0) ** 2))
    out = out + pool[..., None] * hexs('#bff8ee')[0] * 0.3
    # deeper is darker: the edges of the frame sink into the water's dark
    vign = np.clip(1 - (((XX - cx) / (w * 0.9)) ** 2 + ((YY - 520) / 900.0) ** 2), 0.6, 1)
    out = out * vign[..., None]
    # the wet floor reflects the halls above it
    HZ = 600
    rows = np.clip(2 * HZ - YY, 0, h - 1)
    refl = cv2.GaussianBlur(out[rows, XX], (0, 0), sigmaX=2, sigmaY=6)
    wet = np.clip((YY - HZ) / 40, 0, 1) * 0.3
    out = out * (1 - wet[..., None]) + refl * wet[..., None]
    # sinking motes
    rnd = random.Random(31)
    light = np.zeros((h, w), np.float32); pts = []
    for _ in range(90):
        x, y = rnd.randrange(w), rnd.randrange(20, h - 160)
        pts.append((x, y)); cv2.circle(light, (x, y), rnd.randint(4, 10), 1.0, -1)
    light = cv2.GaussianBlur(light, (0, 0), 6) * 0.3
    out = out + light[..., None] * hexs('#d8fff6')[0] * 0.3
    for x, y in pts:
        out[y - 1:y + 2, x - 1:x + 2] = out[y - 1:y + 2, x - 1:x + 2] * 0.4 + hexs('#e8fff8')[0] * 0.6
    # keep the plate's art-pixel grain
    small = cv2.resize(out, (w // 3, h // 3), interpolation=cv2.INTER_AREA)
    blocky = cv2.resize(small, (w // 3 * 3, h // 3 * 3), interpolation=cv2.INTER_NEAREST)
    out[:blocky.shape[0], :blocky.shape[1]] = out[:blocky.shape[0], :blocky.shape[1]] * 0.5 + blocky * 0.5
    return np.clip(out, 0, 255).astype(np.uint8)

Image.fromarray(build(SRC, 0)).save(os.path.join(BG, 'depths.png'))
pad = (SRCW.shape[1] - SRC.shape[1]) // 2
Image.fromarray(build(SRCW, pad)).save(os.path.join(BG, 'depths_wide.png'))
print('depths written')
