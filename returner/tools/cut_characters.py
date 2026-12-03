"""Cut the cast out of the reference image (art_source/ref_varric.png).

Each character is matted with rembg (isnet-general-use), cleaned to its largest
connected parts, and written as a transparent PNG into art_source/cut/.
Run:  python3 tools/cut_characters.py
"""
import os, sys
import numpy as np
from PIL import Image
import cv2
from rembg import remove, new_session

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'art_source', 'ref_varric.png')
OUT = os.path.join(ROOT, 'art_source', 'cut')

# name: (x0, y0, x1, y1) box in the reference, generous
BOXES = {
    'varric': (890, 140, 1500, 500),
    'lys':    (120, 245, 340, 502),
    'baird':  (296, 350, 520, 580),
    'ronan':  (505, 445, 850, 676),
}

def clean(alpha, keep_frac=0.02):
    a = (alpha > 40).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(a, 8)
    if n <= 1:
        return alpha
    big = stats[1:, cv2.CC_STAT_AREA].max()
    keep = np.zeros_like(a)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= big * keep_frac:
            keep[lab == i] = 1
    return (alpha * keep).astype(np.uint8)

def main(names):
    im = Image.open(SRC).convert('RGB')
    os.makedirs(OUT, exist_ok=True)
    sess = new_session('isnet-general-use')
    for name in names:
        box = BOXES[name]
        crop = im.crop(box)
        rgba = remove(crop, session=sess, post_process_mask=True)
        arr = np.array(rgba)
        arr[..., 3] = clean(arr[..., 3])
        Image.fromarray(arr).save(os.path.join(OUT, name + '.png'))
        print(name, box, arr.shape)

if __name__ == '__main__':
    main(sys.argv[1:] or list(BOXES))


# ---- thin parts the matting drops: added back from line bands --------------
def band_mask(shape, p0, p1, half):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x0, y0 = p0; x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
    d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
    return d <= half, d

def add_thin(name, segments, luma_min=None):
    """segments: list of ((x0,y0),(x1,y1),half) in reference coords."""
    path = os.path.join(OUT, name + '.png')
    arr = np.array(Image.open(path))
    bx, by = BOXES[name][:2]
    ref = np.array(Image.open(SRC).convert('RGB'))
    x0, y0, x1, y1 = BOXES[name]
    rgb = ref[y0:y1, x0:x1].astype(np.float32)
    luma = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    for p, q, half in segments:
        m, d = band_mask(arr.shape[:2], (p[0]-bx, p[1]-by), (q[0]-bx, q[1]-by), half)
        if luma_min is not None:
            m = m & ((luma > luma_min) | (d <= 2.0))
        arr[..., 3] = np.where(m, 255, arr[..., 3])
        for c in range(3):
            arr[..., c] = np.where(m, rgb[..., c].astype(np.uint8), arr[..., c])
    Image.fromarray(arr).save(path)

def fix_thin():
    # Varric: drop the cast shadow strip the matting kept right of his feet
    path = os.path.join(OUT, 'varric.png')
    arr = np.array(Image.open(path)); arr[322:, 395:, 3] = 0
    Image.fromarray(arr).save(path)
    add_thin('ronan', [((722, 578), (838, 643), 6.5), ((714, 568), (728, 588), 6)], luma_min=150)
    add_thin('lys', [((290, 302), (272, 488), 2.6), ((291, 298), (290, 312), 4)])

if __name__ == '__main__':
    fix_thin()
