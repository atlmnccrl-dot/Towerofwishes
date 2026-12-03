"""Clean silhouette of Skybreaker for the intro's line-art callout.

The cut-out weapon carries loose glow specks from the reference; the callout draws the
outline of the solid blade only. Keeps the components that matter (blade, guard, rings),
closes pinholes and fills holes. Output: assets/chars/varric_weapon_mask.png
Run: python3 tools/build_lineart.py
"""
import os
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = np.array(Image.open(os.path.join(ROOT, 'assets/chars/varric_weapon.png')).convert('RGBA'))
a = (src[..., 3] > 110).astype(np.uint8)
a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
keep = np.zeros_like(a)
big = stats[1:, cv2.CC_STAT_AREA].max()
for i in range(1, n):
    if stats[i, cv2.CC_STAT_AREA] >= max(60, big * 0.04):
        keep[lab == i] = 1
# fill pinholes only (the guard's ring stays open)
h, w = keep.shape
inv = (np.pad(keep, 2) == 0).astype(np.uint8)
m, hl, hs, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
for i in range(1, m):
    if hl[0, 0] != i and hs[i, cv2.CC_STAT_AREA] < 40:
        inv[hl == i] = 0
keep = (inv[2:-2, 2:-2] == 0).astype(np.uint8)
out = np.zeros((h, w, 4), np.uint8)
out[..., :3] = 255
out[..., 3] = keep * 255
Image.fromarray(out).save(os.path.join(ROOT, 'assets/chars/varric_weapon_mask.png'))
print('components kept', int((stats[1:, cv2.CC_STAT_AREA] >= max(60, big * 0.04)).sum()), 'of', n - 1)
