"""Bake the effect library into PNG sprite sheets (assets/fx/).

The method follows the pixel-FX reference: every effect is simulated in code, each
particle snaps to a whole art pixel every frame, takes its colour from a short palette
ramp as it ages, dissolves through an ordered-dither pattern ("pixels drop away"),
and gets a separate soft glow layer that the game adds on top (additive).

Each effect writes  <name>.png       frames left to right, art-pixel resolution
                    <name>_glow.png  same layout, blurred light for 'lighter' blending
and an entry in assets/fx/fx.json: {name: {w, h, frames, fps, loop, scale}}.
The game draws sheets at SCALE screen pixels per art pixel with smoothing off.

Run: python3 tools/bake_fx.py
"""
import json, math, os, random
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'fx')
os.makedirs(OUT, exist_ok=True)
SCALE = 3  # screen px per art px (matches the cast's pixel size in the reference)

def hexs(*cs):
    return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)

# Palette ramps, hottest first. Taken from the reference: Skybreaker's gold, the
# crimson/magenta accents, Lys's cyan, the violet shadows.
RAMP = {
    'gold':    hexs('#ffffff', '#fff6d0', '#ffe08a', '#ffc04a', '#f08a2a', '#c34a2a', '#6e1f3a'),
    'crimson': hexs('#ffffff', '#ffd0e4', '#ff7fb8', '#e8357a', '#c32f63', '#96154b', '#4a0f33'),
    'magenta': hexs('#ffffff', '#ffd6f6', '#f39be6', '#c36db8', '#9a3fa0', '#5e3f83', '#2a1a48'),
    'cyan':    hexs('#ffffff', '#d8fbff', '#8ff0ff', '#3fd2f2', '#359ae2', '#3e4c89', '#1e1930'),
    'violet':  hexs('#ffffff', '#efe0ff', '#c9a6ff', '#9a6cf0', '#6a46c8', '#453d6e', '#1e1930'),
    'silver':  hexs('#ffffff', '#f4f0ff', '#d6cff0', '#b3a6dc', '#c32f63', '#96154b', '#3a1030'),
    'smoke':   hexs('#a89cc0', '#867aa6', '#675c88', '#4c4370', '#372f58', '#251f40', '#16142a'),
    'ember':   hexs('#ffffff', '#ffe9a8', '#ffb347', '#ff6a3a', '#c32f63', '#7a1c4a', '#3a1030'),
    # Act III: the Archive's pages and ink, and its chains
    'parchment': hexs('#fffaf0', '#f7f0de', '#e8dcc0', '#cdbb98', '#a8977f', '#7a6a72', '#4a3f52'),
    'ink':     hexs('#d8fbff', '#8d86c0', '#5a4e78', '#40365a', '#2f2742', '#16121f', '#0c0a14'),
    'iron':    hexs('#ffffff', '#d6d2ee', '#a39fc0', '#6a6488', '#3a3550', '#1a1626', '#0c0a14'),
}
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16.0

class Frame:
    """One art-pixel frame: heat (0..1, 1 = hottest) + coverage, palette applied at the end."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.heat = np.zeros((h, w), np.float32)
        self.cov = np.zeros((h, w), np.float32)

    def px(self, x, y, heat, cov=1.0):
        xi, yi = int(round(x)), int(round(y))   # snap to a whole pixel
        if 0 <= xi < self.w and 0 <= yi < self.h:
            if heat > self.heat[yi, xi] or cov > self.cov[yi, xi]:
                self.heat[yi, xi] = max(self.heat[yi, xi], heat)
                self.cov[yi, xi] = max(self.cov[yi, xi], cov)

    def line(self, x0, y0, x1, y1, h0, h1=None, cov=1.0):
        h1 = h0 if h1 is None else h1
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / max(1, n)
            self.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h0 + (h1 - h0) * t, cov)

    def disc(self, cx, cy, r, heat, cov=1.0, falloff=0.0):
        r = max(0.5, r)
        for yy in range(int(cy - r - 1), int(cy + r + 2)):
            for xx in range(int(cx - r - 1), int(cx + r + 2)):
                d = math.hypot(xx - cx, yy - cy)
                if d <= r:
                    self.px(xx, yy, heat * (1 - falloff * d / r), cov)

    def render(self, ramp, dither_drop=True):
        """Colour from the ramp by heat; coverage below the Bayer threshold drops out."""
        R = RAMP[ramp]
        n = len(R)
        h, w = self.heat.shape
        th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
        # dithered ramp index: hot -> 0
        f = (1 - np.clip(self.heat, 0, 1)) * (n - 1)
        idx = np.floor(f + (th - 0.5) * 0.9).clip(0, n - 1).astype(int)
        rgb = R[idx]
        alive = self.cov > (th if dither_drop else 0.02)
        alive &= self.cov > 0.02
        a = alive.astype(np.float32) * 255
        return np.dstack([rgb, a]).astype(np.uint8)

def glow_of(rgba, strength=1.0, radius=3.0):
    rgb = rgba[..., :3].astype(np.float32) * (rgba[..., 3:4] / 255.0)
    big = cv2.resize(rgb, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
    g = cv2.GaussianBlur(big, (0, 0), radius * 2)
    g = cv2.resize(g, (rgba.shape[1], rgba.shape[0]), interpolation=cv2.INTER_AREA)
    g = np.clip(g * strength * 1.6, 0, 255)
    return np.dstack([g, np.full(g.shape[:2], 255, np.float32)]).astype(np.uint8)

MANIFEST = {}

def bake(name, w, h, frames, draw, ramp, fps=24, loop=False, glow=1.0, glow_r=3.0, pad=0):
    sheet = np.zeros((h, w * frames, 4), np.uint8)
    gsheet = np.zeros((h, w * frames, 4), np.uint8)
    for i in range(frames):
        fr = Frame(w, h)
        r = draw(fr, i, frames)
        fr_ramp = r or ramp
        rgba = fr.render(fr_ramp)
        sheet[:, i * w:(i + 1) * w] = rgba
        g = glow_of(rgba, glow, glow_r)
        gsheet[:, i * w:(i + 1) * w] = g
    Image.fromarray(sheet).save(os.path.join(OUT, name + '.png'))
    # glow is stored black-backed (additive), alpha = luminance so it can also be
    # drawn 'source-over' where 'lighter' is unavailable
    lum = gsheet[..., :3].max(2)
    gsheet[..., 3] = lum
    Image.fromarray(gsheet).save(os.path.join(OUT, name + '_glow.png'))
    MANIFEST[name] = {'w': w, 'h': h, 'frames': frames, 'fps': fps, 'loop': loop, 'scale': SCALE}
    print('baked', name, w, h, frames)

def ease_out(t):
    return 1 - (1 - t) ** 3

# ---------------------------------------------------------------------------
# Effects
# ---------------------------------------------------------------------------
def spark_burst(seed, rays=64, reach=30, streak=0.35):
    rnd = random.Random(seed)
    parts = []
    for _ in range(rays):
        a = rnd.uniform(0, math.tau)
        v = rnd.uniform(0.45, 1.0) * reach
        life = rnd.uniform(0.55, 1.0)
        parts.append((a, v, life))
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h / 2
        if i < 3:
            fr.disc(cx, cy, 5 - i * 1.2, 1.0, 1.0, 0.25)
        for a, v, life in parts:
            if t > life:
                continue
            k = t / life
            d = ease_out(k) * v
            d0 = max(0, ease_out(max(0, k - streak)) * v)
            ca, sa = math.cos(a), math.sin(a)
            heat = 1 - k
            fr.line(cx + ca * d0, cy + sa * d0, cx + ca * d, cy + sa * d, heat * 0.6, heat, cov=1 - k ** 2)
            # the tip drops a falling pixel (gravity) late in life
            if k > 0.5:
                fr.px(cx + ca * d, cy + sa * d + (k - 0.5) * 8, heat * 0.5, 1 - k)
    return draw

def slash_arc(r_out=40, r_in=26, a0=-150, a1=40, thick_tip=0.15, seed=1):
    rnd = random.Random(seed)
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w * 0.42, fr.h * 0.62
        ph = min(1, ease_out(t * 1.6))
        pt = min(1, max(0, (t - 0.25) * 1.4))
        if ph <= pt:
            return
        head = a0 + (a1 - a0) * ph
        tail = a0 + (a1 - a0) * pt
        steps = int(abs(head - tail) * 1.6) + 2
        for s in range(steps):
            u = s / (steps - 1)                    # 0 tail .. 1 head
            ang = math.radians(tail + (head - tail) * u)
            w = (r_out - r_in) * (thick_tip + (1 - thick_tip) * math.sin(math.pi * min(1, u * 1.15)) ** 0.7)
            fade = 1 - t * 0.8
            for k in range(int(w) + 1):
                rr = r_out - k
                inner = k / max(1, w)
                heat = (1 - inner * 0.85) * (0.35 + 0.65 * u) * fade + 0.1
                fr.px(cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.62, min(1, heat), cov=(0.3 + 0.7 * u) * (1 - t ** 3))
        # loose sparks thrown off the head
        for _ in range(int(10 * (1 - t))):
            ang = math.radians(head - rnd.uniform(0, 30))
            rr = r_out + rnd.uniform(-2, 8)
            fr.px(cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.62, rnd.uniform(0.5, 1), 1 - t)
    return draw

def crescent_wave(seed=2):
    """Royal Severance: a standing crescent of light that the game slides across the floor."""
    rnd = random.Random(seed)
    def draw(fr, i, n):
        cx, cy = fr.w * 0.30, fr.h / 2
        flick = 0.85 + 0.15 * math.sin(i / n * math.tau * 2)
        for yy in range(fr.h):
            v = (yy - cy) / (fr.h / 2 - 2)
            if abs(v) >= 1:
                continue
            bow = math.sqrt(1 - v * v)
            x_out = cx + bow * fr.w * 0.55
            thick = 2 + bow * 9
            for k in range(int(thick)):
                heat = (1 - k / thick) * (0.55 + 0.45 * bow) * flick
                fr.px(x_out - k, yy, heat, cov=0.4 + 0.6 * bow)
            # trailing streaks
            for k in range(int(bow * 14 * flick)):
                if rnd.random() < 0.18:
                    fr.px(x_out - thick - k * 1.5, yy, 0.35, 0.6 * bow)
    return draw

def sigil(seed=3):
    """Lys's targeting sigil: ring, four ticks, centre, orbiting motes (loops)."""
    def draw(fr, i, n):
        cx, cy = fr.w / 2 - 0.5, fr.h / 2 - 0.5
        rot = i / n * math.tau / 4
        R = fr.w * 0.30
        for s in range(160):
            a = s / 160 * math.tau
            gap = (math.sin(a * 4 - rot * 4) > 0.92)
            if not gap:
                fr.px(cx + math.cos(a) * R, cy + math.sin(a) * R, 0.75)
        for q in range(4):
            a = rot + q * math.pi / 2
            fr.line(cx + math.cos(a) * (R - 4), cy + math.sin(a) * (R - 4),
                    cx + math.cos(a) * (R + 7), cy + math.sin(a) * (R + 7), 0.9, 0.6)
        pulse = 0.5 + 0.5 * math.sin(i / n * math.tau)
        fr.disc(cx, cy, 2.2 + pulse, 1.0)
        for m in range(8):
            a = -rot * 2 + m * math.tau / 8
            rr = R + 10 + 2 * math.sin(i / n * math.tau + m)
            fr.px(cx + math.cos(a) * rr, cy + math.sin(a) * rr, 0.5 + 0.4 * pulse)
    return draw

def shockwave(seed=4):
    rnd = random.Random(seed)
    debris = [(rnd.uniform(0, math.tau), rnd.uniform(0.6, 1.1), rnd.uniform(2, 7)) for _ in range(40)]
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h * 0.55
        R = 4 + ease_out(t) * (fr.w / 2 - 6)
        th = max(1, 5 * (1 - t))
        for s in range(int(R * 7)):
            a = s / (R * 7) * math.tau
            for k in range(int(th) + 1):
                rr = R - k
                fr.px(cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.32, (1 - t) * (1 - k / (th + 1)) + 0.1, 1 - t ** 2)
        for a, sp, up in debris:
            d = ease_out(t) * R * sp
            fr.px(cx + math.cos(a) * d, cy + math.sin(a) * d * 0.32 - up * math.sin(t * math.pi), 0.7 * (1 - t), 1 - t)
    return draw

def pillar(seed=5):
    rnd = random.Random(seed)
    def draw(fr, i, n):
        t = i / (n - 1)
        cx = fr.w / 2
        grow = min(1, t * 4)
        width = (fr.w * 0.22) * (math.sin(math.pi * min(1, t * 1.15)) ** 0.6)
        top = fr.h * (1 - grow)
        for yy in range(int(top), fr.h):
            for k in range(-int(width), int(width) + 1):
                core = 1 - abs(k) / max(1, width)
                fr.px(cx + k, yy, min(1, core * 1.2) * (1 - t * 0.6), cov=(1 - t ** 2.5))
        for _ in range(int(26 * (1 - t))):
            fr.px(cx + rnd.uniform(-width * 2.2, width * 2.2), rnd.uniform(top, fr.h), rnd.uniform(0.4, 1), 1 - t)
        if t < 0.5:  # base flare
            fr.disc(cx, fr.h - 4, width * 1.8, 0.8 * (1 - t * 2), 1, 0.5)
    return draw

def cracks(seed=6):
    rnd = random.Random(seed)
    branches = []
    def grow(x, y, a, length, depth):
        pts = [(x, y)]
        for _ in range(length):
            a += rnd.uniform(-0.45, 0.45)
            x += math.cos(a) * 2.2
            y += math.sin(a) * 2.2 * 0.35
            pts.append((x, y))
            if depth < 2 and rnd.random() < 0.08:
                grow(x, y, a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), length // 2, depth + 1)
        branches.append((pts, depth))
    for k in range(9):
        grow(80, 32, k / 9 * math.tau + rnd.uniform(-0.2, 0.2), 30, 0)
    def draw(fr, i, n):
        t = i / (n - 1)
        reach = min(1, t * 2.2)
        cool = max(0, (t - 0.45) / 0.55)
        for pts, depth in branches:
            m = int(len(pts) * reach)
            for j in range(1, m):
                (x0, y0), (x1, y1) = pts[j - 1], pts[j]
                hot = (1 - j / len(pts) * 0.5) * (1 - cool) * (1 - depth * 0.2)
                fr.line(x0, y0, x1, y1, max(0.15, hot), cov=1 - cool ** 2)
        if t < 0.35:
            fr.disc(80, 32, 6 * (1 - t / 0.35), 1, 1, 0.3)
    return draw

def embers(seed=7):
    rnd = random.Random(seed)
    ps = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0.5, 1.0), rnd.uniform(0, math.tau)) for _ in range(34)]
    def draw(fr, i, n):
        t = i / n
        for x, ph, sp, wob in ps:
            y = (ph - t * sp) % 1.0              # periodic -> seamless loop
            heat = 0.25 + 0.75 * (1 - abs(y - 0.5) * 2) * sp
            fr.px(x * fr.w + math.sin(t * math.tau + wob) * 2.5, y * fr.h, heat, cov=0.4 + 0.6 * (1 - abs(y - 0.5) * 2))
    return draw

def _noise(seed, size=64):
    rng = np.random.RandomState(seed)
    return rng.rand(size, size).astype(np.float32)

def flame(seed=8):
    """Phase-two aura: a looping column of flame (fbm scrolled on a time circle)."""
    base = [cv2.resize(_noise(seed + o, 16 * 2 ** o), (64, 64), interpolation=cv2.INTER_CUBIC) for o in range(3)]
    def draw(fr, i, n):
        t = i / n
        h, w = fr.h, fr.w
        for yy in range(h):
            for xx in range(w):
                u = (xx - w / 2) / (w / 2)
                v = yy / h                      # 0 top .. 1 bottom
                f = 0
                for o, b in enumerate(base):
                    sy = int((yy * (1 + o) * 0.7 + t * 64 * (1 + o)) % 64)
                    sx = int((xx * (1 + o) * 0.9) % 64)
                    f += b[sy, sx] / (2 ** o)
                f /= 1.75
                shape = (1 - abs(u) ** 1.6) * (v ** 0.8)
                heat = shape * 1.5 - (1 - f) * 0.9
                if heat > 0.05:
                    fr.px(xx, yy, min(1, heat), cov=min(1, heat * 2.2))
    return draw

def explosion(seed=9):
    rnd = random.Random(seed)
    rays = [(rnd.uniform(0, math.tau), rnd.uniform(0.5, 1)) for _ in range(46)]
    puffs = [(rnd.uniform(0, math.tau), rnd.uniform(0.2, 0.9), rnd.uniform(4, 9)) for _ in range(22)]
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h * 0.58
        core = (fr.w * 0.26) * math.sin(math.pi * min(1, t * 1.6)) ** 0.5
        fr.disc(cx, cy, core, 1 - t * 0.9, 1 - t ** 3, 0.55)
        for a, s in rays:
            if t > s:
                continue
            k = t / s
            d1 = ease_out(k) * fr.w * 0.48
            d0 = d1 * 0.55
            fr.line(cx + math.cos(a) * d0, cy + math.sin(a) * d0 * 0.8, cx + math.cos(a) * d1, cy + math.sin(a) * d1 * 0.8, 1 - k, cov=1 - k)
        if t > 0.35:
            return None
    return draw

def water_splash(seed=19):
    """A water splash: a crown of water thrown out in a V, a thin jet in the middle, droplets on
    ballistic arcs and foam spreading on the surface. The base sits at 85% of the frame height."""
    rnd = random.Random(seed)
    drops = [(rnd.uniform(-1, 1), rnd.uniform(0.45, 1.0), rnd.choice((1, 1, 1.5, 2))) for _ in range(90)]
    sheets = [(rnd.uniform(0.28, 1.0) * rnd.choice((-1, 1)), rnd.uniform(0.6, 1.0)) for _ in range(26)]
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, by = fr.w / 2, fr.h * 0.85
        rise = math.sin(math.pi * min(1, t * 1.15)) ** 0.6     # 0 -> 1 -> 0
        # the crown: streaks fanning out and up from the impact, thinning toward their tips
        for sx, ln in sheets:
            L = fr.h * 0.55 * ln * rise
            ang = math.radians(90 - 38 * sx)
            x1, y1 = cx + math.cos(ang) * L * (1 + 0.6 * t), by - math.sin(ang) * L
            fr.line(cx + sx * 4, by, x1, y1, 0.55, 0.95, cov=1 - t ** 2)
        # the jet
        jh = fr.h * 0.7 * math.sin(math.pi * min(1, t * 1.4)) ** 0.8
        for k in range(int(jh)):
            wv = 2.5 * (1 - k / max(1, jh)) + 0.5
            fr.line(cx - wv, by - k, cx + wv, by - k, 0.6 + 0.4 * k / max(1, jh), cov=1)
        # droplets
        for sx, v, size in drops:
            tt = 0.15 + t * 1.05
            x = cx + sx * fr.w * 0.5 * tt
            y = by - fr.h * 0.9 * v * (tt * 2 - 2.3 * tt * tt) * (0.55 + 0.45 * (1 - abs(sx)))
            if y > by:
                continue
            fr.disc(x, y, size * 0.5, 0.95 - 0.3 * t, 1.0)
        # foam ring, spreading and breaking up
        rx = fr.w * (0.1 + 0.38 * ease_out(t)); ry = rx * 0.16
        r2 = random.Random(seed + i)
        for k in range(110):
            if r2.random() < 0.2 + 0.6 * t:
                continue
            a = k / 110 * math.tau
            fr.px(cx + math.cos(a) * rx, by + math.sin(a) * ry, 0.7, 1.0)
        return None
    return draw

def page_burst(seed=24, count=22):
    """Torn pages thrown outward, each one a sheet that spins and turns over as it flies: a dark edge,
    lines of writing, a pale front and a shaded back, so they read as paper rather than blocks."""
    rnd = random.Random(seed)
    pages = [(rnd.uniform(0, math.tau), rnd.uniform(0.45, 1.0), rnd.uniform(0, math.tau), rnd.uniform(0, math.tau),
              rnd.uniform(3.5, 5.5), rnd.random()) for _ in range(count)]
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h / 2
        for a, sp, spin0, turn0, size, skew in pages:
            d = ease_out(t) * sp * fr.w * 0.46
            x = cx + math.cos(a) * d; y = cy + math.sin(a) * d * 0.75 + 14 * t * t
            spin = spin0 + t * 3.5 * sp                      # turning in the picture plane
            turn = turn0 + t * 9 * sp                        # turning over (front, edge, back)
            flip = math.cos(turn)
            hw, hh = max(0.6, size * abs(flip)), size * 1.25
            back = flip < 0
            c, s_ = math.cos(spin), math.sin(spin)
            r = int(math.ceil(math.hypot(hw, hh))) + 1
            if t > 0.55 + 0.45 * skew: continue          # each page drops out at its own moment
            dim = 0.18 * t                                # and greys a little as it falls
            for yy in range(-r, r + 1):
                for xx in range(-r, r + 1):
                    u = xx * c + yy * s_; v = -xx * s_ + yy * c    # into the page's own axes
                    if abs(u) > hw or abs(v) > hh: continue
                    edge = abs(u) > hw - 1 or abs(v) > hh - 1
                    if edge: h = 0.42
                    elif not back and hw > 2 and int(v + hh) % 2 == 1 and abs(u) < hw - 1.5 and not (v > hh - 3 and u > skew * hw - 1):
                        h = 0.36                             # a line of writing (the last one short)
                    else:
                        h = (0.6 if back else 0.78) - 0.1 * (u / hw)   # light from one side
                    fr.px(x + xx, y + yy, h - dim, 1)
        return None
    return draw

def chain_strip(seed=25):
    """A taut chain, links alternating face-on and edge-on, tiled along x; drawn stretched by the game."""
    def draw(fr, i, n):
        cy = fr.h / 2
        off = i * 2
        for x0 in range(-8, fr.w + 8, 8):
            x = x0 + off % 8
            for k in range(7):                       # a face-on ring
                a = k / 7 * math.tau
                fr.px(x + math.cos(a) * 3, cy + math.sin(a) * 2.2, 0.6 + 0.35 * (math.sin(a) < 0), 1)
            for d in range(-2, 3): fr.px(x + 4 + d, cy, 0.85, 1)   # an edge-on link
        return None
    return draw

def smoke_puffs(seed=10):
    rnd = random.Random(seed)
    puffs = [(rnd.uniform(-1, 1), rnd.uniform(0.2, 1), rnd.uniform(3, 7), rnd.uniform(0.6, 1)) for _ in range(16)]
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h * 0.75
        for dx, up, r, life in puffs:
            if t > life:
                continue
            k = t / life
            fr.disc(cx + dx * fr.w * 0.38 * ease_out(k), cy - up * fr.h * 0.5 * ease_out(k), r * (0.6 + k), 0.9 - k * 0.7, 1 - k ** 1.5, 0.5)
    return draw

def lightning(seed=11):
    rnd = random.Random(seed)
    def bolt(rng, x, y0, y1, jag):
        pts = [(x, y0)]
        y = y0
        while y < y1:
            y += rng.uniform(4, 9)
            x += rng.uniform(-jag, jag)
            pts.append((x, min(y, y1)))
        return pts
    def draw(fr, i, n):
        t = i / (n - 1)
        rng = random.Random(seed * 100 + i // 2)
        main = bolt(rng, fr.w / 2, 0, fr.h - 4, 6)
        fade = 1 - t
        for j in range(1, len(main)):
            fr.line(*main[j - 1], *main[j], fade * 1.0 + 0.1, cov=1 - t ** 2)
            fr.line(main[j - 1][0] + 1, main[j - 1][1], main[j][0] + 1, main[j][1], fade * 0.7, cov=1 - t ** 2)
            if rng.random() < 0.25:
                bx, by = main[j]
                br = bolt(rng, bx, by, by + rng.uniform(10, 26), 5)
                for k in range(1, len(br)):
                    fr.line(*br[k - 1], *br[k], fade * 0.6, cov=1 - t)
        fr.disc(main[-1][0], fr.h - 4, 6 * fade, fade, 1 - t, 0.3)
    return draw

def parry_star(seed=12):
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h / 2
        L = (fr.w * 0.48) * math.sin(math.pi * min(1, t * 1.4)) ** 0.4
        for a, l in ((0, L), (math.pi / 2, L), (math.pi / 4, L * 0.45), (3 * math.pi / 4, L * 0.45)):
            for sgn in (1, -1):
                fr.line(cx, cy, cx + math.cos(a) * l * sgn, cy + math.sin(a) * l * sgn, 1 - t * 0.7, 0.4 * (1 - t), cov=1 - t ** 2)
        R = 3 + t * fr.w * 0.4
        for s in range(int(R * 6)):
            a = s / (R * 6) * math.tau
            fr.px(cx + math.cos(a) * R, cy + math.sin(a) * R, 0.6 * (1 - t), cov=1 - t)
        if t < 0.3:
            fr.disc(cx, cy, 3, 1)
    return draw

def motes(seed=13, shape='diamond'):
    rnd = random.Random(seed)
    ps = [(rnd.uniform(0.15, 0.85), rnd.uniform(0, 1), rnd.uniform(0.6, 1)) for _ in range(14)]
    def draw(fr, i, n):
        t = i / (n - 1)
        for x, ph, sp in ps:
            k = t * sp + ph * 0.3
            if k > 1:
                continue
            y = fr.h * (0.95 - k * 0.85)
            cx = x * fr.w
            heat = 1 - k
            fr.px(cx, y, heat, 1 - k)
            fr.px(cx - 1, y, heat * 0.6, 1 - k); fr.px(cx + 1, y, heat * 0.6, 1 - k)
            fr.px(cx, y - 1, heat * 0.6, 1 - k); fr.px(cx, y + 1, heat * 0.6, 1 - k)
    return draw

def barrier(seed=14):
    """Lys's ward: a dome outline with hex cells that shimmer (loops)."""
    def draw(fr, i, n):
        t = i / n
        cx, cy = fr.w / 2, fr.h - 8
        R = fr.w * 0.46
        for s in range(400):
            a = math.pi + s / 400 * math.pi
            fr.px(cx + math.cos(a) * R, cy + math.sin(a) * R * 1.05, 0.7, 0.9)
        for s in range(300):
            a = s / 300 * math.tau
            fr.px(cx + math.cos(a) * R, cy + math.sin(a) * R * 0.22, 0.55, 0.7)
        # hex lattice, lit by a travelling band
        for gy in range(-12, 2):
            for gx in range(-14, 15):
                hx = cx + gx * 7 + (gy % 2) * 3.5
                hy = cy + gy * 6
                if (hx - cx) ** 2 / R ** 2 + (hy - cy) ** 2 / (R * 1.05) ** 2 > 0.92:
                    continue
                band = math.sin((hy / fr.h + t) * math.tau) * 0.5 + 0.5
                if band > 0.62:
                    for k in range(6):
                        a0 = k / 6 * math.tau; a1 = (k + 1) / 6 * math.tau
                        fr.line(hx + math.cos(a0) * 3, hy + math.sin(a0) * 3, hx + math.cos(a1) * 3, hy + math.sin(a1) * 3, 0.35 + 0.4 * band, cov=0.8)
    return draw

def cross_slash(seed=15):
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h / 2
        for k, (a, delay) in enumerate(((-0.7, 0.0), (0.7, 0.18))):
            u = max(0, min(1, (t - delay) * 2.2))
            if u <= 0:
                continue
            L = fr.w * 0.46
            fade = max(0, 1 - max(0, t - delay - 0.3) * 1.6)
            x0, y0 = cx - math.cos(a) * L, cy - math.sin(a) * L
            x1, y1 = cx + math.cos(a) * L * (2 * u - 1), cy + math.sin(a) * L * (2 * u - 1)
            for off in (-1, 0, 1):
                fr.line(x0 + off * math.sin(a), y0 - off * math.cos(a), x1 + off * math.sin(a), y1 - off * math.cos(a),
                        (1 - abs(off) * 0.45) * fade, cov=fade)
    return draw

def blood_spray(seed=16):
    rnd = random.Random(seed)
    drops = [(rnd.uniform(-0.9, 0.2), rnd.uniform(0.4, 1.0), rnd.uniform(0.5, 1)) for _ in range(40)]
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w * 0.35, fr.h * 0.5
        for a, v, life in drops:
            if t > life:
                continue
            k = t / life
            x = cx + math.cos(a) * v * fr.w * 0.7 * k
            y = cy + math.sin(a) * v * fr.h * 0.5 * k + 18 * k * k
            fr.px(x, y, 0.75 - k * 0.5, 1 - k ** 2)
            fr.px(x - 1, y, 0.5 - k * 0.4, 1 - k ** 2)
    return draw

def gravity_well(seed=17):
    """Phase-two pull: motes spiralling into a violet core (loops)."""
    rnd = random.Random(seed)
    ps = [(rnd.uniform(0, math.tau), rnd.uniform(0, 1)) for _ in range(60)]
    def draw(fr, i, n):
        t = i / n
        cx, cy = fr.w / 2, fr.h / 2
        for a, ph in ps:
            k = (ph + t) % 1.0
            r = (1 - k) * fr.w * 0.48
            ang = a + k * 3.5
            fr.px(cx + math.cos(ang) * r, cy + math.sin(ang) * r * 0.55, 0.3 + 0.7 * k, 0.3 + 0.7 * k)
        fr.disc(cx, cy, 3 + math.sin(t * math.tau) * 0.8, 1, 1, 0.4)
    return draw

def impact_ring(seed=18):
    def draw(fr, i, n):
        t = i / (n - 1)
        cx, cy = fr.w / 2, fr.h / 2
        R = 2 + ease_out(t) * fr.w * 0.46
        for s in range(int(R * 7) + 8):
            a = s / (R * 7 + 8) * math.tau
            for k in range(int(3 * (1 - t)) + 1):
                fr.px(cx + math.cos(a) * (R - k), cy + math.sin(a) * (R - k), (1 - t) * (1 - k * 0.3), 1 - t ** 2)
    return draw

def reticle(seed=19):
    """Lys's raised reticle (small, drawn at 1:1 art pixels): ring, four corner ticks, hot centre."""
    def draw(fr, i, n):
        cx, cy = fr.w / 2 - 0.5, fr.h / 2 - 0.5
        pulse = 0.5 + 0.5 * math.sin(i / n * math.tau)
        R = 6.5 + 0.5 * pulse
        for s in range(64):
            a = s / 64 * math.tau
            fr.px(cx + math.cos(a) * R, cy + math.sin(a) * R, 0.5 + 0.12 * pulse)
        rot = math.pi / 4 + i / n * math.tau / 8
        for q in range(4):
            a = rot + q * math.pi / 2
            fr.line(cx + math.cos(a) * (R + 2), cy + math.sin(a) * (R + 2), cx + math.cos(a) * (R + 4.5), cy + math.sin(a) * (R + 4.5), 0.66, 0.5)
        fr.disc(cx, cy, 1.2 + 0.6 * pulse, 0.9)
        fr.line(cx, cy - 3, cx, cy + 3, 0.62); fr.line(cx - 3, cy, cx + 3, cy, 0.62)
    return draw

def beam(seed=40):
    """A horizontal energy beam, looping: a white-hot core that pulses, a ragged sheath, flecks
    torn off along it. Drawn stretched along x by the game (inst.sx)."""
    rnd = random.Random(seed)
    flecks = [(rnd.uniform(0, 1), rnd.uniform(-1, 1), rnd.uniform(0.4, 1)) for _ in range(60)]
    def draw(fr, i, n):
        t = i / n
        cy = fr.h / 2
        for xx in range(fr.w):
            wob = math.sin(xx * 0.21 + t * math.tau * 2) * 1.2 + math.sin(xx * 0.07 - t * math.tau) * 0.8
            half = fr.h * 0.22 + wob + 1.5 * math.sin(t * math.tau * 3)
            for k in range(-int(half) - 2, int(half) + 3):
                d = abs(k) / max(1, half)
                if d <= 1.25:
                    fr.px(xx, cy + k, max(0, 1.05 - d * 0.85), 1 if d <= 1 else 0.5)
        for (u, v, life) in flecks:
            x = ((u + t * 0.9) % 1) * fr.w
            y = cy + v * fr.h * (0.25 + 0.2 * ((u * 7 + t) % 1))
            fr.px(x, y, 0.6 * life, life)
    return draw

# ---------------------------------------------------------------------------
if __name__ == '__main__':
    bake('spark_gold', 72, 72, 14, spark_burst(1), 'gold')
    bake('spark_crimson', 72, 72, 14, spark_burst(2, rays=54), 'crimson')
    bake('spark_cyan', 72, 72, 14, spark_burst(3, rays=48, reach=26), 'cyan')
    bake('spark_white', 56, 56, 10, spark_burst(4, rays=32, reach=22, streak=0.5), 'silver')
    bake('slash_silver', 110, 80, 11, slash_arc(42, 28, -160, 30, seed=5), 'silver')
    bake('slash_gold', 150, 100, 12, slash_arc(60, 40, -170, 40, seed=6), 'gold')
    bake('slash_crimson', 110, 80, 11, slash_arc(42, 30, 200, -20, seed=7), 'crimson')
    bake('wave_gold', 70, 110, 8, crescent_wave(), 'gold', fps=18, loop=True, glow=1.4)
    bake('wave_crimson', 70, 110, 8, crescent_wave(9), 'crimson', fps=18, loop=True, glow=1.4)
    bake('sigil_cyan', 72, 72, 24, sigil(), 'cyan', fps=20, loop=True)
    bake('sigil_gold', 72, 72, 24, sigil(4), 'gold', fps=20, loop=True)
    bake('reticle_cyan', 26, 26, 16, reticle(), 'cyan', fps=12, loop=True, glow=1.8, glow_r=2.0)
    bake('shockwave_gold', 180, 70, 14, shockwave(), 'gold')
    bake('shockwave_violet', 180, 70, 14, shockwave(5), 'violet')
    bake('pillar_gold', 56, 200, 14, pillar(), 'gold', glow=1.5, glow_r=4)
    bake('pillar_crimson', 56, 200, 14, pillar(8), 'crimson', glow=1.5, glow_r=4)
    bake('cracks_gold', 160, 64, 18, cracks(), 'gold', fps=20)
    bake('embers', 64, 110, 24, embers(), 'ember', fps=16, loop=True, glow=0.8)
    bake('flame_aura', 64, 110, 16, flame(), 'magenta', fps=14, loop=True, glow=1.1)
    bake('flame_gold', 64, 110, 16, flame(21), 'gold', fps=14, loop=True, glow=1.2)
    bake('explosion_gold', 140, 120, 16, explosion(), 'gold', fps=22, glow=1.6, glow_r=5)
    bake('smoke', 96, 72, 18, smoke_puffs(), 'smoke', fps=18, glow=0.0)
    bake('lightning_violet', 60, 180, 10, lightning(), 'violet', fps=24, glow=1.5)
    bake('lightning_cyan', 60, 180, 10, lightning(31), 'cyan', fps=24, glow=1.5)
    bake('parry_star', 64, 64, 10, parry_star(), 'gold', fps=26, glow=1.6)
    bake('motes_cyan', 56, 72, 16, motes(), 'cyan', fps=18)
    bake('motes_gold', 56, 72, 16, motes(5), 'gold', fps=18)
    bake('barrier_cyan', 110, 90, 16, barrier(), 'cyan', fps=14, loop=True, glow=0.9)
    bake('cross_slash', 80, 80, 12, cross_slash(), 'silver', fps=26)
    bake('cross_crimson', 80, 80, 12, cross_slash(3), 'crimson', fps=26)
    bake('blood_spray', 80, 64, 12, blood_spray(), 'crimson', fps=22, glow=0.3)
    bake('gravity_well', 96, 72, 20, gravity_well(), 'violet', fps=18, loop=True)
    bake('impact_ring', 64, 64, 10, impact_ring(), 'silver', fps=26)
    bake('impact_ring_gold', 64, 64, 10, impact_ring(2), 'gold', fps=26)
    # Act II: the Ancient Guardian (water, the red core)
    bake('wave_cyan', 70, 110, 8, crescent_wave(14), 'cyan', fps=18, loop=True, glow=1.2)
    bake('beam_crimson', 120, 40, 8, beam(), 'crimson', fps=20, loop=True, glow=1.8, glow_r=4)
    bake('well_crimson', 96, 72, 20, gravity_well(23), 'crimson', fps=18, loop=True)
    bake('shockwave_cyan', 180, 70, 14, shockwave(7), 'cyan')
    bake('splash_cyan', 140, 120, 16, water_splash(12), 'cyan', fps=22, glow=0.5, glow_r=3)
    # Act III: the Hollow Archive (pages, ink, chains)
    bake('pages_burst', 120, 100, 16, page_burst(), 'parchment', fps=20, glow=0.2)
    bake('wave_ink', 70, 110, 8, crescent_wave(26), 'ink', fps=18, loop=True, glow=0.6)
    bake('splash_ink', 140, 120, 16, water_splash(27), 'ink', fps=22, glow=0.3)
    bake('chain_iron', 64, 12, 4, chain_strip(), 'iron', fps=16, loop=True, glow=0.4)
    bake('sigil_ink', 72, 72, 24, sigil(28), 'ink', fps=20, loop=True, glow=0.8)
    # ambience: a page drifting and turning (8 frames, 10x8)
    page = np.zeros((8, 80, 4), np.uint8)
    for i in range(8):
        a = i / 8 * math.tau
        w = max(1, int(round(4.5 * abs(math.cos(a)))))
        for yy in range(1, 7):
            for xx in range(5 - w, 5 + w):
                c = (247, 240, 222) if math.cos(a) > 0 else (205, 187, 152)
                if yy in (3, 5) and 5 - w + 1 <= xx < 5 + w - 1: c = (122, 106, 114)
                page[yy, i * 10 + xx] = (*c, 255)
    Image.fromarray(page).save(os.path.join(OUT, 'amb_page.png'))
    # ambience: a tumbling crimson leaf (8 frames, 8x8) and a falling-water streak tile
    leaf = np.zeros((8, 64, 4), np.uint8)
    pal = [(255, 120, 160), (226, 60, 110), (160, 30, 80), (90, 20, 60)]
    for i in range(8):
        a = i / 8 * math.tau
        for yy in range(8):
            for xx in range(8):
                u, v = (xx - 3.5) / 3.6, (yy - 3.5) / 3.6
                cu = u * math.cos(a) - v * math.sin(a); cv_ = (u * math.sin(a) + v * math.cos(a)) * (0.35 + 0.65 * abs(math.cos(a * 1.5)))
                if cu * cu * 0.55 + cv_ * cv_ * 2.4 < 0.6:
                    shade = 0 if cv_ < -0.15 else (1 if cu < 0.2 else 2)
                    if abs(cv_) < 0.08 and abs(cu) < 0.7: shade = 3
                    leaf[yy, i * 8 + xx] = (*pal[shade], 255)
    Image.fromarray(leaf).save(os.path.join(OUT, 'amb_leaf.png'))
    rnd = random.Random(4)
    water = np.zeros((96, 24, 4), np.uint8)
    for k in range(18):
        x = rnd.randrange(24); y0 = rnd.randrange(96); ln = rnd.randint(8, 30); br = rnd.randint(140, 255)
        for d in range(ln):
            yy = (y0 + d) % 96
            water[yy, x] = (200, 235, 255, int(br * (1 - d / ln)))
    Image.fromarray(water).save(os.path.join(OUT, 'amb_water.png'))
    with open(os.path.join(OUT, 'fx.json'), 'w') as f:
        json.dump(MANIFEST, f, indent=1)
    print(len(MANIFEST), 'effects')
