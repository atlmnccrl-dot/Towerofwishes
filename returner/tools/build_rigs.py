"""Split the cut-outs into puppet parts (body + weapon) and write assets/chars/rigs.json.

Coordinates in the json are in sprite pixels: 'foot' is the floor contact point of the
body sprite, 'grip' is where the weapon is held (same point in body and weapon space),
'home' is where the character stands in the reference composition (screen coords).
"""
import json, os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUT = os.path.join(ROOT, 'art_source', 'cut')
OUT = os.path.join(ROOT, 'assets', 'chars'); os.makedirs(OUT, exist_ok=True)
BOX = {'varric': (890, 140), 'lys': (120, 245), 'baird': (296, 350), 'ronan': (505, 445)}

def band(shape, p0, p1, half):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy)) <= half

def trim(arr):
    ys, xs = np.where(arr[..., 3] > 0)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    return arr[y0:y1, x0:x1], (int(x0), int(y0))

rigs = {}
def build(name, weapon_mask_fn, foot, grip, tip=None):
    arr = np.array(Image.open(os.path.join(CUT, name + '.png')))
    wm = weapon_mask_fn(arr.shape[:2]) if weapon_mask_fn else None
    body = arr.copy()
    entry = {}
    if wm is not None:
        weap = arr.copy(); weap[..., 3] = np.where(wm, arr[..., 3], 0)
        body[..., 3] = np.where(wm, 0, arr[..., 3])
        weap, wo = trim(weap)
        Image.fromarray(weap).save(os.path.join(OUT, name + '_weapon.png'))
        entry['weapon'] = {'grip': [grip[0] - wo[0], grip[1] - wo[1]],
                           'tip': [tip[0] - wo[0], tip[1] - wo[1]] if tip else None}
    body, bo = trim(body)
    Image.fromarray(body).save(os.path.join(OUT, name + '_body.png'))
    bx, by = BOX[name]
    entry.update({'foot': [foot[0] - bo[0], foot[1] - bo[1]],
                  'grip': [grip[0] - bo[0], grip[1] - bo[1]] if grip else None,
                  'home': [bx + foot[0], by + foot[1]],
                  'size': [int(body.shape[1]), int(body.shape[0])]})
    rigs[name] = entry
    print(name, entry)

def varric_sword(shape):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]
    m = (xx < 236) & (yy > 140)
    return m

def ronan_sword(shape):
    return band(shape, (203, 128), (336, 202), 7.5) | band(shape, (190, 118), (212, 140), 7)

build('varric', varric_sword, foot=(300, 345), grip=(230, 200), tip=(25, 330))
build('ronan', ronan_sword, foot=(212, 226), grip=(200, 133), tip=(335, 202))
build('baird', None, foot=(140, 222), grip=None)
build('lys', None, foot=(130, 252), grip=None)
json.dump(rigs, open(os.path.join(OUT, 'rigs.json'), 'w'), indent=1)
