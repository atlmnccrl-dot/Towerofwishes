"""Widen the courtyard plate for screens wider than 16:9 (phones are about 19.5:9).

The reference is 1672 px wide. This adds PAD px on each side and writes
assets/bg/courtyard_wide.png; the game draws it at x = -PAD, so the original 1672 px stay
exactly where they were.
- Above the floor line: OpenCV shift-map inpainting, which copies whole patches of the
  real ruins, canopy and banners.
- The floor: each row is continued with the same row taken from clean floor in the middle
  of the courtyard (rows keep their perspective), feathered into the seam.
- Both strips fade a little toward the outer edge, like a side vignette.
Run: python3 tools/widen_plate.py
"""
import os
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAD, HZ = 300, 400          # strip width; floor line at the edges
src = np.array(Image.open(os.path.join(ROOT, 'assets/bg/courtyard.png')).convert('RGB'))
H, W = src.shape[:2]
wide = np.zeros((H, W + 2 * PAD, 3), np.uint8)
wide[:, PAD:PAD + W] = src
valid = np.zeros((H, W + 2 * PAD), np.uint8); valid[:, PAD:PAD + W] = 255
bgr = cv2.cvtColor(wide, cv2.COLOR_RGB2BGR); out = np.zeros_like(bgr)
cv2.xphoto.inpaint(bgr, valid, out, cv2.xphoto.INPAINT_SHIFTMAP)
res = cv2.cvtColor(out, cv2.COLOR_BGR2RGB).astype(np.float32)

# floor, left: continue each row from clean floor (x 700..1000 of the original); the
# original's own left 72 px of floor (a rock sliced by the frame edge) are replaced too
SX, LE = 700, 72
for y in range(HZ, H):
    res[y, :PAD + LE] = src[y, SX:SX + PAD + LE]
F = 30
for i in range(F):
    a = (i + 1) / (F + 1)
    c = PAD + LE + i
    res[HZ:, c] = res[HZ:, c - (PAD + LE) + SX - 0] * 0 + (src[HZ:, SX + PAD + LE + i] * (1 - a) + src[HZ:, LE + i] * a)
# floor, right: the rocks at the right edge continue (a shifted copy of their own blocks)
# for 96 px, then clean floor rows, feathered
RM = 96
for y in range(HZ, H):
    res[y, PAD + W:] = src[y, SX:SX + PAD]
mir = src[HZ:, W - RM - 60:W - 60].astype(np.float32)   # the rock, continued by a shifted copy of itself
res[HZ:, PAD + W:PAD + W + RM] = mir
for i in range(F):
    a = (i + 1) / (F + 1)
    c = PAD + W + RM - F + i
    res[HZ:, c] = mir[:, RM - F + i] * (1 - a) + src[HZ:, SX + RM - F + i] * a

# side vignette
x = np.arange(PAD, dtype=np.float32) / (PAD - 1)          # 0 outer edge .. 1 seam
k = (0.5 + 0.5 * x ** 1.4)[None, :, None]
tint = np.array([0.86, 0.88, 1.0], np.float32)
res[:, :PAD] *= (k * (tint * (1 - k) + k))
k2 = k[:, ::-1]
res[:, PAD + W:] *= (k2 * (tint * (1 - k2) + k2))
res = np.clip(res, 0, 255).astype(np.uint8)
keep = res[:, PAD:PAD + W].copy()
res[:, PAD:PAD + W] = src                      # the original stays pixel-exact...
res[HZ:, PAD:PAD + LE + F] = keep[HZ:, :LE + F]  # ...except its sliced left-edge rock
Image.fromarray(res).save(os.path.join(ROOT, 'assets/bg/courtyard_wide.png'))
print('wrote courtyard_wide.png', res.shape[1], 'x', res.shape[0])
