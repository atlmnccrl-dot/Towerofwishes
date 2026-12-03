"""Build the clean courtyard plate from the reference: no cast, no reflections, no UI.

Holes are filled by cloning the same rows from elsewhere in the picture (rows keep
their perspective scale on the floor), then the seams are healed with inpainting.
Writes assets/bg/courtyard.png and a hole mask for checking.
"""
import os
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ref = np.array(Image.open(os.path.join(ROOT, 'art_source', 'ref_varric.png')).convert('RGB'))
H, W = ref.shape[:2]
hole = np.zeros((H, W), np.uint8)

BOXES = {'varric': (890, 140), 'lys': (120, 245), 'baird': (296, 350), 'ronan': (505, 445)}
FOOT = {'varric': 488, 'lys': 498, 'baird': 575, 'ronan': 672}   # floor line under each
for name, (bx, by) in BOXES.items():
    a = np.array(Image.open(os.path.join(ROOT, 'art_source', 'cut', name + '.png')))[..., 3]
    h, w = a.shape
    m = (a > 10).astype(np.uint8) * 255
    hole[by:by + h, bx:bx + w] |= m
    # reflection: mirror about the floor line, kept to ~70% of the height
    f = FOOT[name]
    refl = m[::-1]
    rh = int(h * 0.72)
    top = f
    refl = refl[:rh]
    y1 = min(H, top + rh)
    hole[top:y1, bx:bx + w] |= refl[:y1 - top]

hole = cv2.dilate(hole, np.ones((9, 9), np.uint8))
# Varric's sword glow reaches past the matte
cv2.ellipse(hole, (1030, 420), (150, 70), -25, 0, 360, 255, -1)
cv2.ellipse(hole, (1000, 520), (120, 45), 10, 0, 360, 255, -1)   # gold reflection
cv2.circle(hole, (292, 290), 46, 255, -1)                        # Lys's sigil

UI = [(18, 12, 430, 106), (1285, 10, 1660, 112), (40, 530, 300, 764),
      (870, 580, 1340, 756), (30, 765, 1135, 920), (1290, 755, 1660, 915)]
for x0, y0, x1, y1 in UI:
    hole[y0:y1, x0:x1] = 255
hole[:, :][hole > 0] = 255
Image.fromarray(hole).save(os.path.join(ROOT, 'art_source', 'plate_hole.png'))

# Fill with OpenCV's shift-map inpainting (graph-cut patch shifts). Rocks and the
# UI band are kept out of the source so the floor is rebuilt from floor.
nosrc = np.zeros((H, W), np.uint8)
nosrc[400:, :78] = 1          # stone blocks on the left edge
nosrc[758:, :] = 1            # the band under the party panels
nosrc[480:, 1440:] = 1        # blocks on the right edge
valid = ((hole == 0) & (nosrc == 0)).astype(np.uint8)
lab = cv2.cvtColor(ref, cv2.COLOR_RGB2LAB)
dst = np.zeros_like(lab)
cv2.xphoto.inpaint(lab, valid, dst, cv2.xphoto.INPAINT_SHIFTMAP)
filled = cv2.cvtColor(dst, cv2.COLOR_LAB2RGB)
final = np.where((hole > 0)[..., None], filled, ref)
# The band under the party panels: the floor above, mirrored and sunk into shadow.
band0 = 758
for y in range(band0, H):
    src = band0 - (y - band0) - 1
    k = 1.0 - 0.55 * (y - band0) / (H - band0)
    final[y] = (final[src].astype(np.float32) * k * np.array([0.92, 0.9, 1.0])).astype(np.uint8)
# Top-right box (turn order) sits on sky: a smooth fill reads better than patches.
sub = final[0:130, 1240:1672].copy()
m = np.ones(sub.shape[:2], np.uint8); m[10:113, 45:421] = 0
d2 = np.zeros_like(sub)
cv2.xphoto.inpaint(sub, m, d2, cv2.xphoto.INPAINT_FSR_FAST)
final[0:130, 1240:1672] = d2
os.makedirs(os.path.join(ROOT, 'assets', 'bg'), exist_ok=True)
Image.fromarray(final).save(os.path.join(ROOT, 'assets', 'bg', 'courtyard.png'))
print('plate written', final.shape)
