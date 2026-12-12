"""Act IV background, the Moon-Throne, built from the courtyard plate (itself cut from the author's
first reference, ref_varric.png).

The courtyard keeps its structure: the arches, the bridge castle, the banners, the crimson trees,
the wet floor. What changes:
1. the hazy sky becomes the night above the Moon's edge: a starfield, and the Moon itself, huge and
   near, rising behind the place where the Collector stands (drawn at the plate's art-pixel size);
2. the stone is recoloured to cold silver-mauve, lit crimson from the Moon's side; the crimson
   trees and banners keep their colour (the Moon's colour, as in both references);
3. the waterfalls become falls of pale moon-dust;
4. the wet floor reflects the Moon.
Writes assets/bg/throne.png and throne_wide.png (wide: the same, from courtyard_wide).
"""
import os, random
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = os.path.join(ROOT, 'assets', 'bg')
SRC = np.array(Image.open(os.path.join(BG, 'courtyard.png')).convert('RGB')).astype(np.float32)
SRCW = np.array(Image.open(os.path.join(BG, 'courtyard_wide.png')).convert('RGB')).astype(np.float32)

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)
STONE = hexs('#0b0a14', '#161426', '#25213a', '#3a3452', '#57506e', '#7e7896', '#b0aac4', '#e2def0')
MOON = hexs('#3a0a22', '#5e0f33', '#8e1a45', '#b8295a', '#dd4a76', '#f57a9c', '#ffb0c6', '#ffe0ea')
DUST = hexs('#5e4868', '#a08aa8', '#d8c8dc', '#fff0f4')
PX = 3                      # the plate's art-pixel size
WL = 402                    # the waterline (the far edge of the floor)

def ramp(R, t):
    t = np.clip(t, 0, 0.999) * (len(R) - 1); i = np.floor(t).astype(int); f = (t - i)[..., None]
    return R[i] * (1 - f) + R[np.minimum(i + 1, len(R) - 1)] * f

def sky_layer(w, h, mx, my, mr, seed):
    """The night and the Moon, built at PX-pixel resolution and scaled up whole."""
    rnd = np.random.default_rng(seed)
    aw, ah = w // PX + 1, h // PX + 1
    yy, xx = np.mgrid[0:ah, 0:aw].astype(np.float32)
    # the night: violet-black above, a crimson haze toward the horizon and round the Moon
    up = np.clip(yy * PX / WL, 0, 1)[..., None]
    sky = hexs('#08050e')[0] * (1 - up ** 0.7) + hexs('#5a2048')[0] * up ** 0.7
    d = np.hypot(xx * PX - mx, yy * PX - my) / mr
    glow = np.clip(1.6 - d, 0, 1) ** 2
    sky = sky + glow[..., None] * hexs('#8e1a45')[0] * 0.55
    # stars, sparse and fewer near the Moon's glow
    st = (rnd.random((ah, aw)) < 0.006) & (glow < 0.3)
    sky[st] = hexs('#ffe8f0')[0] * rnd.uniform(0.5, 1.0, st.sum())[:, None]
    # the Moon: shaded toward its lower right edge (the light comes from behind the viewer, left)
    inside = d < 1
    nx_, ny_ = (xx * PX - mx) / mr, (yy * PX - my) / mr
    nz = np.sqrt(np.clip(1 - nx_ ** 2 - ny_ ** 2, 0, 1))
    shade = np.clip(0.35 + 0.65 * (nz * 0.8 - nx_ * 0.25 - ny_ * 0.2), 0, 1)
    # maria (dark seas) and craters: smooth noise and rings
    n1 = cv2.resize(rnd.random((12, 12)).astype(np.float32), (aw, ah), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rnd.random((40, 40)).astype(np.float32), (aw, ah), interpolation=cv2.INTER_CUBIC)
    tone = 0.25 + 0.75 * shade * (0.8 + 0.2 * n2) - np.clip(n1 - 0.6, 0, 1) * 0.6
    for _ in range(26):
        cx, cy = rnd.uniform(mx - mr * 0.85, mx + mr * 0.85) / PX, rnd.uniform(my - mr * 0.85, my + mr * 0.85) / PX
        cr = rnd.uniform(3, 14)
        dd = np.hypot(xx - cx, yy - cy)
        tone = tone - 0.16 * ((dd < cr) & (dd > cr - 1.6)) * (xx < cx) + 0.12 * ((dd < cr) & (dd > cr - 1.6)) * (xx >= cx) - 0.08 * (dd < cr - 1.6)
    moon = MOON[np.clip((tone * (len(MOON) - 1)).astype(int), 0, len(MOON) - 1)]   # hard steps
    rim = inside & (d > 0.965)
    moon[rim] = MOON[6]
    sky = np.where(inside[..., None], moon, sky)
    big = np.kron(sky, np.ones((PX, PX, 1), np.float32))[:h, :w]
    return big

def build(src, ox):
    h, w = src.shape[:2]
    r, g, b = src[..., 0], src[..., 1], src[..., 2]
    L = src.mean(2)
    yy, xx = np.mgrid[0:h, 0:w]
    xr = xx - ox
    mx, my, mr = 640 + ox, 300, 360          # the Moon, behind the Collector's place
    crim = np.clip((r - np.maximum(g, b) - 25) / 60, 0, 1)
    sat = (np.max(src, 2) - np.min(src, 2)) / np.maximum(1, np.max(src, 2))
    tree = (r > 140) & (r - g > 70) & (sat > 0.45)
    old_moon = (np.hypot(xr - 1040, yy - 60) < 205) & (yy < 260)
    cyan = (b > 160) & (g > 125) & (b > r + 25)
    # where the old sky shows: its haze, by brightness, above the floor; trees and banners stay
    in_moon = np.hypot(xx - mx, yy - my) < mr
    soft = np.clip((L - np.where(in_moon, 62, 74)) / 36, 0, 1) * (yy < WL)
    soft = soft * ~(tree & ~old_moon) * ~cyan
    soft = cv2.GaussianBlur(soft.astype(np.float32), (0, 0), 1.2)
    sky = sky_layer(w, h, mx, my, mr, 41)
    # the stone: luminance onto the silver-mauve ramp, a little contrast
    lum = (0.3 * r + 0.55 * g + 0.15 * b) / 255
    out = ramp(STONE, np.clip(lum ** 1.15 * 1.45, 0, 1))
    # moonlight: the stone facing the Moon catches crimson (a soft radial light)
    dl = np.hypot(xx - mx, (yy - my) * 1.2) / (mr * 2.4)
    moonlit = np.clip(1 - dl, 0, 1) ** 1.6
    out = out + moonlit[..., None] * hexs('#c32f63')[0] * 0.22 * (0.4 + lum[..., None])
    # trees and banners keep their crimson
    out = out * (1 - crim[..., None]) + src * crim[..., None]
    # waterfalls into moon-dust
    dust = ramp(DUST, np.clip((lum - 0.35) * 1.6, 0, 1))
    out = np.where(cyan[..., None], dust, out)
    # the night and the Moon behind everything
    out = out * (1 - soft[..., None]) + sky * soft[..., None]
    # the floor reflects the sky and the Moon (mirrored about the waterline, softened)
    rows = np.clip(2 * WL - yy, 0, h - 1)
    refl = cv2.GaussianBlur(out[rows, xx], (0, 0), sigmaX=1.5, sigmaY=4)
    wet = np.clip((yy - WL) / 20, 0, 1) * np.clip((900 - yy) / 400, 0, 1) * 0.42
    out = out * (1 - wet[..., None]) + refl * wet[..., None]
    # a crimson mist on the waterline, drifting
    rng = np.random.default_rng(9)
    nz = cv2.resize(rng.random((h // 60 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    nz = cv2.GaussianBlur(nz, (0, 0), 30)
    band = np.clip(np.exp(-((yy - WL + 8) / 34.0) ** 2) * (0.45 + 0.55 * nz) * 0.7, 0, 0.7)[..., None]
    out = out * (1 - band) + hexs('#6e2c52')[0] * 0.9 * band
    # drifting motes of moon-dust (small pale points with a soft glow)
    rnd = random.Random(12)
    light = np.zeros((h, w), np.float32); pts = []
    for _ in range(90):
        x, y = rnd.randrange(w), rnd.randrange(30, WL - 10)
        pts.append((x, y)); cv2.circle(light, (x, y), rnd.randint(6, 14), 1.0, -1)
    light = cv2.GaussianBlur(light, (0, 0), 7) * 0.35
    out = out + light[..., None] * hexs('#ff8fb0')[0] * 0.4
    for x, y in pts:
        out[y - 1:y + 2, x - 1:x + 2] = out[y - 1:y + 2, x - 1:x + 2] * 0.4 + hexs('#ffd6e2')[0] * 0.6
    return np.clip(out, 0, 255).astype(np.uint8)

Image.fromarray(build(SRC, 0)).save(os.path.join(BG, 'throne.png'))
pad = (SRCW.shape[1] - SRC.shape[1]) // 2
Image.fromarray(build(SRCW, pad)).save(os.path.join(BG, 'throne_wide.png'))
print('throne written')
