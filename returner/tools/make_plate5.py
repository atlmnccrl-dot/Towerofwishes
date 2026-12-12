"""Act V background, Inside the Moon, built from the drowned-ruins plate (itself cut from the
author's second reference, ref_guardian.png).

The approved outline: a pale sea of everything forgotten, the drowned city's towers hanging upside
down in the sky. So:
1. the ruins' upper half (the towers and arches over the mist) is turned upside down and hung from
   the top of the frame, squashed a little, its old sky becoming the bright haze at the horizon;
2. the lower half (the drowned floor) stays where it is: the sea they stand on;
3. everything is recoloured to pearl and pale violet (the inside of the Moon), lit from a white
   glow at the horizon; the crimson banners and lamps keep their colour;
4. the sea reflects the hanging city; pale motes drift up.
Writes assets/bg/moon.png and moon_wide.png (wide: the same, from ruins_wide).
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
PEARL = hexs('#141226', '#25223e', '#3c3858', '#5c5878', '#857f9e', '#b0abc6', '#d8d4e6', '#f4f1fa')
HZ = 430                    # the horizon: the hanging city above, the sea below
CUT = 560                   # how much of the ruins hangs (rows 0..CUT, upside down)

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1); i = np.floor(t).astype(int); f = (t - i)[..., None]
    return R[i] * (1 - f) + R[np.minimum(i + 1, len(R) - 1)] * f

def build(src, ox):
    h, w = src.shape[:2]
    out = src.copy()
    # 1. the hanging city: rows 0..CUT flipped, squashed into 0..HZ+30
    top = cv2.resize(src[:CUT][::-1], (w, HZ + 30), interpolation=cv2.INTER_AREA)
    yy = np.arange(h)[:, None]
    blend = np.clip((HZ + 30 - yy) / 60, 0, 1)[:HZ + 30]       # fades into the horizon haze
    out[:HZ + 30] = top * blend[..., None] + out[:HZ + 30] * (1 - blend[..., None])
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    crim = np.clip((r - np.maximum(g, b) - 30) / 60, 0, 1)
    # 3. the pale recolour: luminance onto the pearl ramp, lifted
    lum = (0.3 * r + 0.55 * g + 0.15 * b) / 255
    pale = ramp(PEARL, np.clip((lum ** 1.2) * 1.3 + 0.03, 0, 1))
    YY, XX = np.mgrid[0:h, 0:w]
    # the glow at the horizon (the Moon's heart), strongest at the centre of the reference
    gx = 836 + ox
    glow = np.exp(-(((XX - gx) / 620.0) ** 2) - (((YY - HZ) / 110.0) ** 2))
    pale = pale + glow[..., None] * hexs('#fff6ff')[0] * 0.2
    # the hanging city darkens toward the top of the frame (its weight hangs over them)
    pale = pale * (0.62 + 0.38 * np.clip(YY / HZ, 0, 1))[..., None] ** 1.0
    # the hanging city a little bluer and darker away from the glow, the sea a little warmer
    sky = (YY < HZ)[..., None]
    pale = np.where(sky, pale * np.array([0.92, 0.93, 1.04]), pale * np.array([1.02, 1.0, 1.02]))
    out = pale * (1 - crim[..., None]) + out * crim[..., None] * np.array([1.05, 0.9, 1.0])
    # 4. the sea reflects the hanging city, softened
    rows = np.clip(2 * HZ - YY, 0, h - 1)
    refl = cv2.GaussianBlur(out[rows, XX], (0, 0), sigmaX=2, sigmaY=6)
    wet = np.clip((YY - HZ) / 30, 0, 1) * np.clip((941 - YY) / 520, 0, 1) * 0.35
    out = out * (1 - wet[..., None]) + refl * wet[..., None]
    # the sea is pale near the horizon, darker at the viewer's feet
    seak = (np.clip((YY - HZ) / 30, 0, 1) * np.clip(1 - (YY - HZ) / 420, 0, 1))[..., None]
    out = out * (1 - seak * 0.35) + hexs('#cfc8e2')[0] * seak * 0.35
    # a pale mist on the horizon
    rng = np.random.default_rng(5)
    nz = cv2.GaussianBlur(cv2.resize(rng.random((h // 60 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 30)
    band = np.clip(np.exp(-((YY - HZ) / 34.0) ** 2) * (0.5 + 0.5 * nz) * 0.55, 0, 0.55)[..., None]
    out = out * (1 - band) + hexs('#e8e2f4')[0] * band
    # pale motes rising
    rnd = random.Random(21)
    light = np.zeros((h, w), np.float32); pts = []
    for _ in range(110):
        x, y = rnd.randrange(w), rnd.randrange(40, h - 120)
        pts.append((x, y)); cv2.circle(light, (x, y), rnd.randint(5, 12), 1.0, -1)
    light = cv2.GaussianBlur(light, (0, 0), 6) * 0.3
    out = out + light[..., None] * hexs('#ffffff')[0] * 0.35
    for x, y in pts:
        out[y - 1:y + 2, x - 1:x + 2] = out[y - 1:y + 2, x - 1:x + 2] * 0.35 + hexs('#ffffff')[0] * 0.65
    # keep the plate's art-pixel grain: snap to 3 px blocks lightly
    small = cv2.resize(out, (w // 3, h // 3), interpolation=cv2.INTER_AREA)
    blocky = cv2.resize(small, (w // 3 * 3, h // 3 * 3), interpolation=cv2.INTER_NEAREST)
    out[:blocky.shape[0], :blocky.shape[1]] = out[:blocky.shape[0], :blocky.shape[1]] * 0.5 + blocky * 0.5
    return np.clip(out, 0, 255).astype(np.uint8)

Image.fromarray(build(SRC, 0)).save(os.path.join(BG, 'moon.png'))
pad = (SRCW.shape[1] - SRC.shape[1]) // 2
Image.fromarray(build(SRCW, pad)).save(os.path.join(BG, 'moon_wide.png'))
print('moon written')
