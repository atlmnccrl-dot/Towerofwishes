"""Bake animation frames and variants from the cast's own pixels (assets/chars/).

- <name>_idle.png      8 frames: cloth sway (cape, scarf, robe) + breathing, made with a
                       smooth displacement field sampled nearest-neighbour, so pixels move
                       whole and nothing is stretched.
- varric_p2_idle.png   phase two: the cape lifts on an unnatural wind, gold-magenta fissures
                       open across the armour and pulse.
- varric_weapon_p2.png Skybreaker unstable: cracked, magenta-shot, brighter.
- varric_weapon_iron.png the loadout Varric carries if the player bought Skybreaker:
                       the same blade drained to dull grave-iron.
- rubble_*.png         stone pieces cut from the courtyard for the phase-two lift.
Writes assets/chars/anims.json (frame counts, sizes).
"""
import json, math, os, random
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, 'assets', 'chars')
N = 8

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def load(name):
    return np.array(Image.open(os.path.join(CH, name + '.png')).convert('RGBA'))

def warp_frames(img, field, n=N, pad=12):
    h, w = img.shape[:2]
    src = np.zeros((h + pad * 2, w + pad * 2, 4), np.uint8)
    src[pad:pad + h, pad:pad + w] = img
    H, W = src.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    frames = []
    for i in range(n):
        t = i / n
        dx, dy = field(xx - pad, yy - pad, t)
        mx = (xx - dx).astype(np.float32)
        my = (yy - dy).astype(np.float32)
        frames.append(cv2.remap(src, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)))
    return frames, pad

ANIMS = {}
def save_sheet(name, frames, pad):
    h, w = frames[0].shape[:2]
    sheet = np.concatenate(frames, axis=1)
    Image.fromarray(sheet).save(os.path.join(CH, name + '.png'))
    ANIMS[name] = {'w': w, 'h': h, 'frames': len(frames), 'pad': pad}
    print('sheet', name, w, h, len(frames))

TAU = math.tau

def varric_field(amp=5.0, lift=0.0, speed=1):
    def f(x, y, t):
        w = ss(x, 150, 320) * ss(y, 30, 210)
        ph = TAU * t * speed
        dx = w * amp * np.sin(ph + y * 0.035) + w * lift * 0.35
        dy = w * (amp * 0.45 * np.sin(ph + x * 0.03 + 1.3) - lift * ss(x, 200, 352))
        breath = 0.5 + 0.5 * math.sin(TAU * t)
        torso = (1 - ss(y, 170, 230)) * (1 - ss(x, 170, 220))
        dy = dy - torso * breath * 1.0
        return dx, dy
    return f

def ronan_field(amp=4.0):
    def f(x, y, t):
        w = (1 - ss(x, 105, 175)) * ss(y, 15, 55) * (1 - ss(y, 125, 160) * (1 - ss(x, 0, 40) * 0))
        legs = ss(y, 130, 160) * ss(x, 40, 60)
        w = w * (1 - legs)
        ph = TAU * t
        dx = w * amp * np.sin(ph + y * 0.05 + x * 0.02)
        dy = w * amp * 0.6 * np.sin(ph * 1 + x * 0.045 + 0.8)
        breath = 0.5 + 0.5 * math.sin(TAU * t + 0.6)
        torso = (1 - ss(y, 110, 150)) * ss(x, 110, 140)
        return dx, dy - torso * breath
    return f

def lys_field(amp=3.0):
    def f(x, y, t):
        w = (1 - ss(x, 55, 105)) * ss(y, 15, 60)
        ph = TAU * t
        dx = w * amp * np.sin(ph + y * 0.04)
        dy = w * amp * 0.4 * np.sin(ph + x * 0.05 + 1.0)
        breath = 0.5 + 0.5 * math.sin(TAU * t + 1.4)
        torso = (1 - ss(y, 110, 150)) * ss(x, 70, 90)
        return dx, dy - torso * breath
    return f

def baird_field(amp=2.0):
    def f(x, y, t):
        w = (1 - ss(x, 30, 80)) * ss(y, 60, 110) * (1 - ss(y, 160, 185))
        ph = TAU * t
        dx = w * amp * np.sin(ph + y * 0.05)
        breath = 0.5 + 0.5 * math.sin(TAU * t + 2.0)
        torso = (1 - ss(y, 120, 160))
        return dx, -torso * breath * 1.0
    return f

def fissures(img, seed=3):
    """Glowing gold-magenta cracks clipped to the armour (torso, legs), for phase two."""
    h, w = img.shape[:2]
    rnd = random.Random(seed)
    m = np.zeros((h, w), np.float32)
    def crack(x, y, a, n, depth):
        for _ in range(n):
            nx, ny = x + math.cos(a) * 3, y + math.sin(a) * 3
            cv2.line(m, (int(x), int(y)), (int(nx), int(ny)), 1.0 - depth * 0.25, 2 if depth == 0 else 1)
            x, y = nx, ny
            a += rnd.uniform(-0.6, 0.6)
            if depth < 2 and rnd.random() < 0.12:
                crack(x, y, a + rnd.choice((-1, 1)) * 0.9, n // 2, depth + 1)
    for cx, cy in ((80, 120), (60, 170), (110, 160), (85, 230), (40, 250), (120, 260), (95, 80)):
        for k in range(3):
            crack(cx, cy, rnd.uniform(0, TAU), 9, 0)
    alpha = img[..., 3] > 0
    torso = np.zeros((h, w), bool); torso[40:330, 0:185] = True
    m *= (alpha & torso)
    return m

def tint_glow(img, mask, pulse):
    out = img.astype(np.float32).copy()
    gold = np.array([255, 214, 120], np.float32); mag = np.array([255, 90, 190], np.float32)
    col = gold * 0.6 + mag * 0.4
    glow = cv2.GaussianBlur(mask, (0, 0), 3.0) * (1.6 + 1.2 * pulse)
    core = mask * (0.8 + 0.2 * pulse)
    a = img[..., 3:4] / 255.0
    edge = np.clip(cv2.dilate(mask, np.ones((3, 3), np.uint8)) - mask, 0, 1)
    out[..., :3] = out[..., :3] * (1 - edge[..., None] * 0.9) + gold * edge[..., None] * 0.9
    out[..., :3] = out[..., :3] * (1 - np.clip(core, 0, 1)[..., None]) + np.array([255, 245, 220]) * np.clip(core, 0, 1)[..., None]
    out[..., :3] = np.clip(out[..., :3] + col * np.clip(glow, 0, 1)[..., None] * a, 0, 255)
    return out.astype(np.uint8)

def darken_armour(img):
    """Phase two: the armour sinks toward violet-black, the crimson goes hotter."""
    out = img.astype(np.float32)
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    hot = (r > g * 1.35) & (r > 90)
    out[..., :3] *= 0.86
    out[hot, 0] = np.clip(out[hot, 0] * 1.25 + 20, 0, 255)
    out[hot, 2] = np.clip(out[hot, 2] * 1.15, 0, 255)
    return out.astype(np.uint8)

def eyes_brighter(img):
    out = img.copy()
    r, g, b = out[..., 0].astype(int), out[..., 1].astype(int), out[..., 2].astype(int)
    eye = (r > 200) & (g < 120) & (np.arange(out.shape[0])[:, None] < 60)
    out[eye, :3] = [255, 230, 240]
    return out

if __name__ == '__main__':
    vb = load('varric_body')
    fr, pad = warp_frames(vb, varric_field()); save_sheet('varric_idle', fr, pad)
    p2 = eyes_brighter(darken_armour(vb))
    cracks = fissures(p2)
    fr, pad = warp_frames(p2, varric_field(amp=7, lift=10, speed=2))
    fr2 = []
    for i, f in enumerate(fr):
        pulse = 0.5 + 0.5 * math.sin(TAU * i / N)
        cm = np.zeros(f.shape[:2], np.float32)
        cm[pad:pad + cracks.shape[0], pad:pad + cracks.shape[1]] = cracks
        fr2.append(tint_glow(f, cm, pulse))
    save_sheet('varric_p2_idle', fr2, pad)

    for name, field in (('ronan', ronan_field()), ('lys', lys_field()), ('baird', baird_field())):
        fr, pad = warp_frames(load(name + '_body'), field); save_sheet(name + '_idle', fr, pad)

    # Skybreaker variants
    w = load('varric_weapon').astype(np.float32)
    lum = w[..., :3].mean(2, keepdims=True)
    iron = np.concatenate([np.clip(lum * np.array([0.62, 0.62, 0.72]) + 8, 0, 255), w[..., 3:4]], 2)
    Image.fromarray(iron.astype(np.uint8)).save(os.path.join(CH, 'varric_weapon_iron.png'))
    unst = w.copy()
    m = fissures(w.astype(np.uint8), seed=11)
    m[:, :] = 0
    rnd = random.Random(5)
    h, ww = w.shape[:2]
    for _ in range(26):
        x, y = rnd.uniform(10, ww - 10), rnd.uniform(10, h - 10)
        a = rnd.uniform(0, TAU)
        for k in range(6):
            nx, ny = x + math.cos(a) * 4, y + math.sin(a) * 4
            cv2.line(m, (int(x), int(y)), (int(nx), int(ny)), 1.0, 1)
            x, y, a = nx, ny, a + rnd.uniform(-0.7, 0.7)
    m *= (w[..., 3] > 0)
    unst[..., 0] = np.clip(unst[..., 0] * 1.0 + 10, 0, 255)
    unst[..., 1] = np.clip(unst[..., 1] * 0.82, 0, 255)
    unst[..., 2] = np.clip(unst[..., 2] * 1.05 + 25, 0, 255)
    Image.fromarray(tint_glow(unst.astype(np.uint8), m, 1.0)).save(os.path.join(CH, 'varric_weapon_p2.png'))
    # Ronan holding Skybreaker (the bought-it loadout): Varric's blade at Ronan's scale
    sb = Image.open(os.path.join(CH, 'varric_weapon.png'))
    sb = sb.resize((int(sb.width * 0.62), int(sb.height * 0.62)), Image.NEAREST)
    sb.save(os.path.join(CH, 'ronan_weapon_skybreaker.png'))

    # rubble: irregular chunks cut from the courtyard's stonework (arch bricks)
    ref = np.array(Image.open(os.path.join(ROOT, 'art_source', 'ref_varric.png')).convert('RGBA'))
    rnd = random.Random(9)
    srcs = [(560, 180), (620, 230), (700, 200), (540, 260), (660, 290), (590, 300)]
    for k, (sx, sy) in enumerate(srcs):
        sz = rnd.randint(34, 58)
        p = ref[sy:sy + sz, sx:sx + sz].copy()
        poly = []
        for q in range(7):
            a = q / 7 * TAU + rnd.uniform(-0.3, 0.3)
            r = sz * 0.5 * rnd.uniform(0.6, 0.98)
            poly.append((int(sz / 2 + math.cos(a) * r), int(sz / 2 + math.sin(a) * r)))
        a = np.zeros((sz, sz), np.uint8)
        cv2.fillPoly(a, [np.array(poly, np.int32)], 255)
        p[..., 3] = a
        # top-lit edge so each chunk reads as a solid stone
        p[..., :3] = (p[..., :3].astype(np.float32) * 0.8).astype(np.uint8)
        er = cv2.erode(a, np.ones((3, 3), np.uint8))
        rim = (a > 0) & (er == 0)
        top = np.zeros_like(rim); top[: sz // 2] = True
        p[rim & top, :3] = np.clip(p[rim & top, :3].astype(int) + 50, 0, 255)
        Image.fromarray(p).save(os.path.join(CH, 'rubble_%d.png' % k))
    json.dump(ANIMS, open(os.path.join(CH, 'anims.json'), 'w'), indent=1)
