"""Act II cast: game sprites and idle loops from the cut-outs of ref_guardian.png.

Reads art_source/cut2/ (cut_guardian.py) and writes assets/chars/act2/:
- <name>_body.png   the cut-out, trimmed
- <name>_idle.png   8-frame idle loop (the same displacement-field method as build_variants.py:
                    pixels move whole, nothing is stretched or repainted)
- rigs.json         foot point, home position in the reference composition, size, and for the
                    Guardian the core (red eye) and its two claws, for later choreography
- anims.json        sheet sizes
"""
import json, math, os
import numpy as np
from PIL import Image
import cv2
from build_variants import ss, warp_frames, TAU, N

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUT = os.path.join(ROOT, 'art_source', 'cut2')
OUT = os.path.join(ROOT, 'assets', 'chars', 'act2'); os.makedirs(OUT, exist_ok=True)
# top-left of each cut-out box in the reference (cut_guardian.py BOXES)
BOX = {'guardian': (100, 90), 'ronan_b': (880, 505), 'lys_b': (1196, 500), 'baird_b': (1318, 492), 'selene': (1436, 522)}
# floor contact in cut-out pixels (measured from the lowest opaque rows)
FOOT = {'guardian': (450, 468), 'ronan_b': (165, 205), 'lys_b': (56, 132), 'baird_b': (44, 106), 'selene': (46, 170)}

def trim(arr):
    ys, xs = np.where(arr[..., 3] > 0)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    return arr[y0:y1, x0:x1], (int(x0), int(y0))

# ---- idle fields (x, y in trimmed body pixels; t in 0..1) ---------------------------------
def guardian_field(h, w):
    def f(x, y, t):
        breath = math.sin(TAU * t)
        # the torso and head heave; the claws stay planted on the floor
        torso = (1 - ss(y, 250, 380)) * ss(x, 120, 260) * (1 - ss(x, 640, 760))
        dy = -torso * (1.5 + 1.5 * breath)
        # hanging cables, moss and drips sway, more toward their ends
        hang = ss(y, 120, 330) * (1 - ss(y, 360, 420))
        dx = hang * 1.6 * np.sin(TAU * t + x * 0.045)
        return dx, dy
    return f

def ronan_b_field(amp=4.0):
    def f(x, y, t):
        cape = ss(x, 140, 200) * ss(y, 40, 70) * (1 - ss(y, 150, 175))   # the cape streams right
        ph = TAU * t
        dx = cape * amp * np.sin(ph + y * 0.05)
        dy = cape * amp * 0.5 * np.sin(ph + x * 0.04 + 0.8)
        torso = (1 - ss(y, 100, 130)) * ss(x, 70, 100) * (1 - ss(x, 170, 190))
        return dx, dy - torso * (0.5 + 0.5 * math.sin(ph + 0.6))
    return f

def small_field(amp, sway_y0, sway_y1, side_x):
    """Back-view figures a fifth of Ronan's size: a breath and a little hem or cloak sway."""
    def f(x, y, t):
        ph = TAU * t
        hem = ss(y, sway_y0, sway_y1) * (1 - ss(y, sway_y1 + 18, sway_y1 + 30)) * ss(x, side_x - 10, side_x + 10)
        dx = hem * amp * np.sin(ph + y * 0.07)
        torso = 1 - ss(y, sway_y0 - 10, sway_y0 + 10)
        return dx, -torso * (0.5 + 0.5 * math.sin(ph + 1.1)) * 0.9
    return f

def eye_pulse(frames, pad, body):
    """The Guardian's red eye and chest lights pulse (only pixels that are already red-hot)."""
    r, g, b = (body[..., k].astype(int) for k in range(3))
    hot = (r > 150) & (g < 120) & (body[..., 3] > 0)
    out = []
    for i, fr in enumerate(frames):
        p = 0.5 + 0.5 * math.sin(TAU * i / len(frames))
        f = fr.astype(np.float32)
        fr_r, fr_g = f[..., 0], f[..., 1]
        m = (fr_r > 150) & (fr_g < 120) & (fr[..., 3] > 0)
        f[m, 0] = np.clip(fr_r[m] * (0.92 + 0.14 * p), 0, 255)
        f[m, 1] = np.clip(fr_g[m] + 40 * p, 0, 255)
        f[m, 2] = np.clip(f[m, 2] + 30 * p, 0, 255)
        out.append(f.astype(np.uint8))
    return out

rigs, anims = {}, {}
for name in BOX:
    arr = np.array(Image.open(os.path.join(CUT, name + '.png')).convert('RGBA'))
    if name != 'guardian':
        # matte spill: drop cyan-lit pixels on the outer 2 px of the silhouette (the water behind them)
        al = (arr[..., 3] > 0).astype(np.uint8)
        rim = (al > 0) & (cv2.erode(al, np.ones((5, 5), np.uint8)) == 0)
        r, g, b_ = (arr[..., k].astype(int) for k in range(3))
        arr[rim & (b_ > r + 25) & (g > r + 15), 3] = 0
    body, (ox, oy) = trim(arr)
    Image.fromarray(body).save(os.path.join(OUT, name + '_body.png'))
    fx, fy = FOOT[name]
    entry = {'foot': [fx - ox, fy - oy], 'home': [BOX[name][0] + fx, BOX[name][1] + fy],
             'size': [int(body.shape[1]), int(body.shape[0])]}
    h, w = body.shape[:2]
    if name == 'guardian':
        field = guardian_field(h, w)
        entry['core'] = [478 - ox, 206 - oy]
        entry['claws'] = [[190 - ox, 440 - oy], [720 - ox, 440 - oy]]
    elif name == 'ronan_b': field = ronan_b_field()
    elif name == 'lys_b': field = small_field(1.5, 60, 105, 60)
    elif name == 'baird_b': field = small_field(1.0, 50, 85, 20)
    else: field = small_field(1.8, 70, 140, 70)   # Selene: robe and the long cloak
    frames, pad = warp_frames(body, field)
    if name == 'guardian': frames = eye_pulse(frames, pad, body)
    sheet = np.concatenate(frames, axis=1)
    Image.fromarray(sheet).save(os.path.join(OUT, name + '_idle.png'))
    anims[name + '_idle'] = {'w': frames[0].shape[1], 'h': frames[0].shape[0], 'frames': len(frames), 'pad': pad}
    rigs[name] = entry
    print(name, entry)
json.dump(rigs, open(os.path.join(OUT, 'rigs.json'), 'w'), indent=1)
json.dump(anims, open(os.path.join(OUT, 'anims.json'), 'w'), indent=1)
