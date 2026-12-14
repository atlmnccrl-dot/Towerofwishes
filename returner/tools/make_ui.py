#!/usr/bin/env python3
"""Draws the battle interface art from scratch (assets/ui/*.png).

Every image is original pixel art made here in code, 1 px = 1 art pixel: hard edges, with soft
light only for glows. Sizes and modes match what js/hud.js and js/game.js expect, and the
areas the game draws into (portraits, names, numbers, bars, the info diamond) stay where the
layout code puts them.

    python3 tools/make_ui.py            # writes assets/ui/
    python3 tools/make_ui.py OUT_DIR    # writes somewhere else (for a look first)
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'assets', 'ui')


def hx(s, a=255):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# ---- palette ---------------------------------------------------------------------------------
INK = hx('#05040a')        # outer outline
VOID = hx('#0b0a16')       # darkest panel fill
DUSK = hx('#1a1630')       # lightest panel fill
GAP = hx('#08070f')
BEV_HI = hx('#6a6088')     # bevel, lit side (tarnished silver-violet)
BEV_MID = hx('#3b3358')
BEV_LO = hx('#221c38')     # bevel, shaded side
INNER = hx('#2a2346')
SIL_HI = hx('#e4def0')     # tarnished silver
SIL = hx('#a69fbc')
SIL_LO = hx('#625a7c')
GOLD_HI = hx('#fff0b0')
GOLD = hx('#e0b25a')
GOLD_MID = hx('#b07c32')
GOLD_LO = hx('#6e4620')
CRIM = hx('#c32f63')
CRIM_HI = hx('#ff2a3d')
PINK = hx('#ff6f9f')
PINK_HI = hx('#ffd0e0')
CRIM_LO = hx('#6e1636')
CYAN_HI = hx('#eaffff')
CYAN = hx('#8fe6ff')
CYAN_MID = hx('#3fa8e0')
CYAN_LO = hx('#1c4f8a')

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


class Canvas:
    def __init__(self, w, h, bg=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.float64)
        self.a[:] = bg

    # every drawing goes through a mask (bool or 0..1) and a colour
    def paint(self, mask, col, alpha=1.0):
        m = mask.astype(np.float64) * alpha * (col[3] / 255.0)
        m = m[..., None]
        src = np.array(col[:3], np.float64)
        da = self.a[..., 3:4] / 255.0
        oa = m + da * (1 - m)
        rgb = np.where(oa > 0, (src * m + self.a[..., :3] * da * (1 - m)) / np.maximum(oa, 1e-9), 0)
        self.a[..., :3] = rgb
        self.a[..., 3:4] = oa * 255

    def add(self, mask, col, k=1.0):
        """Additive light (glows), alpha raised to match."""
        m = (mask.astype(np.float64) * k)[..., None]
        self.a[..., :3] = np.minimum(255, self.a[..., :3] + np.array(col[:3]) * m)
        self.a[..., 3:4] = np.maximum(self.a[..., 3:4], np.minimum(255, m * 255))

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            m = np.zeros((self.h, self.w), bool); m[y, x] = True; self.paint(m, col)

    def pxs(self, pts, col):
        m = np.zeros((self.h, self.w), bool)
        for x, y in pts:
            if 0 <= x < self.w and 0 <= y < self.h:
                m[y, x] = True
        self.paint(m, col)

    def rect(self, x0, y0, x1, y1, col):     # inclusive
        m = np.zeros((self.h, self.w), bool)
        m[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
        self.paint(m, col)

    def mask(self):
        return np.zeros((self.h, self.w), bool)

    def image(self, mode='RGBA'):
        arr = np.clip(np.round(self.a), 0, 255).astype(np.uint8)
        im = Image.fromarray(arr, 'RGBA')
        if mode == 'RGB':
            bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
            im = Image.alpha_composite(bg, im).convert('RGB')
        return im


def pil_mask(w, h, fn):
    im = Image.new('L', (w, h), 0)
    fn(ImageDraw.Draw(im))
    return np.array(im) > 127


def poly(w, h, pts):
    return pil_mask(w, h, lambda d: d.polygon([tuple(map(float, p)) for p in pts], fill=255))


def line(w, h, pts, width=1):
    return pil_mask(w, h, lambda d: d.line([tuple(map(float, p)) for p in pts], fill=255, width=width))


def disc(w, h, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r


def shift(m, dx, dy):
    o = np.zeros_like(m)
    h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    o[yd, xd] = m[ys, xs]
    return o


def dilate(m, diag=False):
    o = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    if diag:
        o |= shift(m, 1, 1) | shift(m, -1, -1) | shift(m, 1, -1) | shift(m, -1, 1)
    return o


def glow(m, radius):
    im = Image.fromarray((m.astype(np.float64) * 255).astype(np.uint8), 'L')
    return np.array(im.filter(ImageFilter.GaussianBlur(radius)), np.float64) / 255.0


def shade(c, m, base, hi, lo, light=(-1, -1)):
    """Fill a shape with a lit edge (toward the light) and a shaded edge (away from it)."""
    c.paint(m, base)
    lx, ly = light
    toward = m & ~(shift(m, 1, 0) if lx < 0 else shift(m, -1, 0)) | m & ~(shift(m, 0, 1) if ly < 0 else shift(m, 0, -1))
    away = m & ~(shift(m, -1, 0) if lx < 0 else shift(m, 1, 0)) | m & ~(shift(m, 0, -1) if ly < 0 else shift(m, 0, 1))
    c.paint(away & ~toward, lo)
    c.paint(toward, hi)


def outline(c, m, col=INK, diag=False):
    c.paint(dilate(m, diag) & ~m, col)


def dither_grad(c, x0, y0, x1, y1, top, bot, steps=6, alpha=255):
    """Vertical gradient quantised into bands, ordered-dithered where bands meet."""
    h = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, h - 1)
        f = t * (steps - 1)
        for x in range(x0, x1 + 1):
            k = math.floor(f) + (1 if (f - math.floor(f)) > BAYER[y % 4, x % 4] else 0)
            u = k / (steps - 1)
            col = tuple(int(round(top[i] + (bot[i] - top[i]) * u)) for i in range(3)) + (alpha,)
            c.a[y, x] = col


# ---- panels ------------------------------------------------------------------------------------
def frame(c, x0, y0, x1, y1, fill_alpha=242, accent=True, steps=6):
    """A bevelled panel: ink outline, silver-violet bevel, dark gap, an inner line, dithered fill."""
    c.rect(x0, y0, x1, y1, INK)
    # bevel ring: lit top/left, shaded bottom/right, mid at the turning corners
    c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 1, BEV_HI)
    c.rect(x0 + 1, y0 + 1, x0 + 1, y1 - 1, BEV_MID)
    c.rect(x0 + 1, y1 - 1, x1 - 1, y1 - 1, BEV_LO)
    c.rect(x1 - 1, y0 + 2, x1 - 1, y1 - 1, BEV_LO)
    c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, GAP)
    c.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 3, INNER)
    dither_grad(c, x0 + 4, y0 + 4, x1 - 4, y1 - 4, DUSK, VOID, steps=steps, alpha=fill_alpha)
    if accent:     # a crimson thread under the top bevel, strongest in the middle
        w = x1 - x0 - 8
        for x in range(x0 + 4, x1 - 3):
            t = 1 - abs((x - x0 - 4) / max(1, w) * 2 - 1)
            if t > 0.55 or (t > 0.25 and BAYER[0, x % 4] < (t - 0.25) / 0.3):
                c.a[y0 + 3, x] = CRIM if t > 0.75 else CRIM_LO


def corner(c, x, y, fx, fy, size=11, gem=GOLD):
    """A tarnished-silver L bracket laid over the frame's corner, with a gold stud inside it."""
    L = c.mask()
    for i in range(size):
        for j in range(2):
            for (px_, py_) in [(x + fx * i, y + fy * j), (x + fx * j, y + fy * i)]:
                if 0 <= px_ < c.w and 0 <= py_ < c.h:
                    L[py_, px_] = True
    c.paint(dilate(L, True) & ~L, INK)
    c.paint(L, SIL_LO)
    outer = c.mask()
    for i in range(size):
        for (px_, py_) in [(x + fx * i, y), (x, y + fy * i)]:
            if 0 <= px_ < c.w and 0 <= py_ < c.h:
                outer[py_, px_] = True
    c.paint(outer, SIL)
    c.pxs([(x, y), (x + fx, y), (x, y + fy)], SIL_HI)
    # barbs at the arm ends
    c.pxs([(x + fx * size, y), (x, y + fy * size)], SIL_LO)
    # the stud
    sx, sy = x + fx * 5, y + fy * 5
    m = poly(c.w, c.h, diamond_pts(sx, sy, 2.2))
    c.paint(dilate(m) & ~m, INK)
    c.paint(m, GOLD_MID)
    c.pxs([(sx, sy - 1), (sx - 1, sy)], GOLD)
    c.px(sx, sy, GOLD_HI)


def corners(c, x0, y0, x1, y1, size=11):
    corner(c, x0, y0, 1, 1, size); corner(c, x1, y0, -1, 1, size)
    corner(c, x0, y1, 1, -1, size); corner(c, x1, y1, -1, -1, size)


def diamond_pts(cx, cy, r):
    return [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]


def small_diamond(c, cx, cy, r, col, hi=None, edge=INK):
    m = poly(c.w, c.h, diamond_pts(cx, cy, r))
    outline(c, m, edge)
    c.paint(m, col)
    if hi:
        c.px(cx, cy - r + 1, hi)


def socket(c, x0, y0, x1, y1):
    """A recessed frame for a picture: dark inside, shaded top/left, lit bottom/right, gold brackets."""
    c.rect(x0, y0, x1, y1, INK)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, BEV_LO)
    c.rect(x0 + 2, y1 - 1, x1 - 1, y1 - 1, BEV_MID)
    c.rect(x1 - 1, y0 + 2, x1 - 1, y1 - 1, BEV_MID)
    c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, hx('#07060e'))
    for (x, y, fx, fy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        pts = [(x + fx * i, y) for i in range(6)] + [(x, y + fy * i) for i in range(6)]
        c.pxs(pts, GOLD_MID)
        c.pxs([(x, y)], GOLD_HI)
        c.pxs([(x + fx * 5, y), (x, y + fy * 5)], GOLD_LO)


def rule(c, x0, x1, y, col=CRIM, fade=True):
    """A thin divider that fades out at both ends (dithered)."""
    n = x1 - x0
    for x in range(x0, x1 + 1):
        t = min(x - x0, x1 - x) / max(1, n * 0.25)
        if t >= 1 or (fade and BAYER[y % 4, x % 4] < t):
            c.a[y, x] = col


def make_menu_panel():
    # 265x232, nine-sliced with 18 px corners and stretched from its middle row/column;
    # also drawn as-is, and cut into "top part + bottom 18 rows" for a shorter list
    c = Canvas(265, 232)
    x0, y0, x1, y1 = 4, 3, 258, 229
    frame(c, x0, y0, x1, y1)
    corners(c, x0, y0, x1, y1, size=11)
    return c.image()


def make_boss_panel():
    c = Canvas(414, 88)
    x0, y0, x1, y1 = 2, 3, 413, 86
    frame(c, x0, y0, x1, y1)
    socket(c, 10, 6, 94, 81)              # the portrait (81x72) is drawn at (12, 8)
    # a crimson keel under the name, from the portrait toward the right
    rule(c, 112, 396, 49, CRIM)
    rule(c, 112, 330, 50, CRIM_LO)
    small_diamond(c, 106, 49, 2, CRIM_HI, PINK_HI)
    corners(c, x0, y0, x1, y1, size=13)
    return c.image()


def make_card_panel():
    # the portrait sits left of the card (x -110..0); text at x 21..207, bars at x 22..218
    c = Canvas(262, 119)
    frame(c, 0, 0, 261, 118, accent=False)
    # a faint crimson spine at the left, where the card meets the portrait
    for y in range(6, 113):
        if (y // 2) % 2 == 0 or y in (6, 112):
            c.a[y, 4] = CRIM_LO
    c.rect(4, 20, 4, 98, CRIM)
    # dividers between the rows (Lv / HP / SP)
    rule(c, 14, 246, 36, INNER)
    rule(c, 14, 246, 77, INNER)
    # right edge ornament: a column of three small studs
    for y in (40, 59, 78):
        small_diamond(c, 247, y, 2, GOLD_MID, GOLD_HI)
    corners(c, 0, 0, 261, 118, size=11)
    return c.image()


def make_context_panel():
    c = Canvas(366, 148)
    frame(c, 0, 0, 365, 147)
    socket(c, 13, 9, 113, 117)            # icon area: skybreaker at (18,12) 90x100, small icons at (44,46)
    rule(c, 120, 350, 37, INNER)
    small_diamond(c, 63, 132, 3, CRIM, PINK)
    rule(c, 20, 54, 132, CRIM_LO)
    rule(c, 72, 106, 132, CRIM_LO)
    corners(c, 0, 0, 365, 147, size=13)
    return c.image()


def make_info_panel():
    W_, H_ = 468, 174
    c = Canvas(W_, H_)
    frame(c, 4, 5, 340, 165)
    corner(c, 4, 5, 1, 1, 13); corner(c, 4, 165, 1, -1, 13)
    # the diamond window on the right (art is clipped to radius 64 around (377, 87))
    cx, cy = 377, 87
    for r, col in [(84, INK), (83, BEV_HI), (81, BEV_LO), (79, GAP), (73, GOLD_LO), (72, GOLD_MID), (70, GOLD_LO), (69, INK), (68, INNER)]:
        m = poly(W_, H_, diamond_pts(cx, cy, r))
        c.paint(m, col)
    # the lit upper-left faces of the outer diamond (bevel)
    outer = poly(W_, H_, diamond_pts(cx, cy, 83)) & ~poly(W_, H_, diamond_pts(cx, cy, 81))
    yy, xx = np.mgrid[0:H_, 0:W_]
    c.paint(outer & (yy > cy), BEV_LO)
    # inside the window: deep violet, darker at the rim
    inner = poly(W_, H_, diamond_pts(cx, cy, 67))
    d = (np.abs(xx - cx) + np.abs(yy - cy)) / 67.0
    for i, col in enumerate([hx('#1c1634'), hx('#18132e'), hx('#141026'), hx('#100d1f')]):
        lo, hi_ = i / 4, (i + 1) / 4
        band = inner & (d >= lo - 0.06 * BAYER[yy % 4, xx % 4]) & (d < hi_)
        c.paint(band, col)
    # gold studs at the diamond's four points
    for (px_, py_) in [(cx, cy - 76), (cx + 76, cy), (cx, cy + 76), (cx - 76, cy)]:
        small_diamond(c, px_, py_, 3, GOLD, GOLD_HI, edge=GOLD_LO)
    # icon socket for the 34x32 icon at (30, 28)
    c.rect(27, 25, 66, 62, INK)
    c.rect(28, 26, 65, 61, hx('#0a0914'))
    c.rect(28, 61, 65, 61, BEV_LO); c.rect(65, 26, 65, 61, BEV_LO)
    c.pxs([(27, 25), (66, 25), (27, 62), (66, 62)], GOLD_MID)
    return c.image()


def make_timeline():
    # 362x20 rail under the turn portraits; its first 40 columns are stretched (keep them plain);
    # sockets sit under each slot at x 47, 130, 215, 302 (the current one is drawn white on top)
    c = Canvas(362, 20)
    band = c.mask(); band[4:16, 0:356] = True
    c.paint(band, hx('#0b0a16', 215))
    c.rect(0, 3, 355, 3, BEV_MID); c.rect(0, 16, 355, 16, INK)
    c.rect(0, 4, 355, 4, BEV_LO)
    c.rect(0, 10, 355, 10, CRIM_LO)
    c.rect(0, 9, 355, 9, hx('#3a1530'))
    # the right end: a pointed cap
    capm = poly(362, 20, [(352, 3), (356, 3), (361, 10), (356, 16), (352, 16)])
    c.paint(capm, INK)
    c.paint(poly(362, 20, [(353, 5), (355, 5), (359, 10), (355, 15), (353, 15)]), BEV_MID)
    c.px(357, 10, GOLD)
    for x in (47, 130, 215, 302, 347):
        small_diamond(c, x, 10, 5, hx('#1e1834'), edge=INK)
        c.paint(poly(362, 20, diamond_pts(x, 10, 3)), hx('#3b3358'))
        c.px(x, 8, SIL_LO)
        c.px(x, 10, CRIM)
    return c.image()


# ---- menu bits -------------------------------------------------------------------------------
def make_menu_highlight():
    # 230x40: ends (22 px) keep their shape, the middle stretches: keep it uniform across
    W_, H_ = 230, 40
    c = Canvas(W_, H_)
    yy, xx = np.mgrid[0:H_, 0:W_]
    cy = 19.5
    # pointed ends: the bar narrows to a point over the last 20 px
    end = np.minimum(xx, W_ - 1 - xx).astype(np.float64)
    half = np.minimum(1.0, (end + 1) / 20.0) * 15
    body = np.abs(yy - cy) <= half
    # soft glow outside the body (a glow may be soft)
    g = glow(body, 3.0) * 0.55
    g[:, 22:W_ - 22] = g[:, 22:23]
    c.add(g, (195, 47, 99), 1.0)
    # body: dark crimson, brighter toward the middle line
    v = 1 - np.abs(yy - cy) / 15.0
    for lo, col in [(0.0, hx('#4a1230', 230)), (0.35, hx('#6e1a42', 235)), (0.7, hx('#8e2452', 240))]:
        band = body & (v >= lo - 0.12 * BAYER[yy % 4, xx % 4])
        c.paint(band, col)
    # rims: 1 px pink top highlight, crimson bottom
    top = body & ~shift(body, 0, 1)
    bot = body & ~shift(body, 0, -1)
    c.paint(top, PINK)
    c.paint(shift(top, 0, 1) & body & ~top, hx('#c32f63'))
    c.paint(bot, CRIM_HI)
    # the point tips glint
    for x in (1, W_ - 2):
        c.px(x, 19, PINK_HI); c.px(x, 20, PINK_HI)
    return c.image()


def make_menu_arrow():
    W_, H_ = 38, 30
    c = Canvas(W_, H_)
    # a blade-shaped pointer: long tip at the right, notched tail
    pts = [(3, 7), (17, 7), (17, 3), (34, 15), (17, 26), (17, 22), (3, 22), (8, 15)]
    pts = [(x, y - 0.5) for x, y in pts]
    m = poly(W_, H_, pts)
    g = glow(m, 2.5)
    c.add(g * 0.7, (255, 60, 110))
    outline(c, m, INK, diag=True)
    c.paint(m, SIL)
    # upper half lit, lower half shaded
    yy, xx = np.mgrid[0:H_, 0:W_]
    c.paint(m & (yy >= 15), SIL_LO)
    c.paint(m & ~shift(m, 0, 1), SIL_HI)
    # crimson core along the middle
    core = poly(W_, H_, [(11, 12.5), (19, 12.5), (27, 14.5), (19, 16.5), (11, 16.5), (13, 14.5)])
    c.paint(core, CRIM)
    c.paint(core & (yy == 13), PINK)
    c.px(29, 14, hx('#ffffff')); c.px(30, 14, PINK_HI)
    return c.image()


# ---- icons (34x32) ---------------------------------------------------------------------------
def sword(W_, H_, tip, pommel, blade_w=1.5, guard=6, grip=4):
    """Masks for a straight sword from pommel to tip: blade, edge highlight, guard, grip, pommel."""
    tx, ty = tip; px_, py_ = pommel
    L = math.hypot(tx - px_, ty - py_)
    ux, uy = (tx - px_) / L, (ty - py_) / L
    vx, vy = -uy, ux
    gpos = grip + 2.0
    gx, gy = px_ + ux * gpos, py_ + uy * gpos
    b0 = (gx + vx * blade_w, gy + vy * blade_w)
    b1 = (gx - vx * blade_w, gy - vy * blade_w)
    nt = (tx - ux * blade_w * 2, ty - uy * blade_w * 2)
    blade = poly(W_, H_, [b0, (nt[0] + vx * blade_w, nt[1] + vy * blade_w), (tx, ty),
                          (nt[0] - vx * blade_w, nt[1] - vy * blade_w), b1])
    shine = line(W_, H_, [(gx + ux * 1 + vx * 0.5, gy + uy * 1 + vy * 0.5), (tx - ux * 3 + vx * 0.5, ty - uy * 3 + vy * 0.5)])
    gd = line(W_, H_, [(gx + vx * guard, gy + vy * guard), (gx - vx * guard, gy - vy * guard)], width=2)
    gr = line(W_, H_, [(px_ + ux * 1.5, py_ + uy * 1.5), (gx - ux * 1, gy - uy * 1)], width=2)
    pm = disc(W_, H_, px_, py_, 1.6)
    return blade, shine & blade, gd, gr, pm


def draw_sword(c, parts, blade_col=(SIL, SIL_HI, SIL_LO)):
    blade, shine, gd, gr, pm = parts
    allm = blade | gd | gr | pm
    outline(c, allm, INK)
    shade(c, blade, blade_col[0], blade_col[1], blade_col[2])
    c.paint(shine, blade_col[1])
    shade(c, gr, CRIM_LO, CRIM, hx('#3a0c20'))
    shade(c, gd, GOLD, GOLD_HI, GOLD_LO)
    shade(c, pm, GOLD, GOLD_HI, GOLD_LO)


def make_icon_attack():
    c = Canvas(34, 32)
    a = sword(34, 32, (4, 3), (28, 27), blade_w=1.6, guard=5, grip=4)
    b = sword(34, 32, (30, 3), (6, 27), blade_w=1.6, guard=5, grip=4)
    draw_sword(c, b)
    draw_sword(c, a)
    return c.image()


def make_icon_defend():
    W_, H_ = 34, 32
    c = Canvas(W_, H_)
    pts = [(5, 3), (28, 3), (28, 15), (26, 21), (21, 26), (16.5, 29.5), (12, 26), (7, 21), (5, 15)]
    m = poly(W_, H_, pts)
    outline(c, m, INK, diag=True)
    shade(c, m, SIL, SIL_HI, SIL_LO)
    field = poly(W_, H_, [(8, 6), (25, 6), (25, 15), (23.5, 19.5), (19.5, 23.5), (16.5, 26), (13.5, 23.5), (9.5, 19.5), (8, 15)])
    c.paint(field, INK)
    f2 = field & shift(field, 1, 0) & shift(field, -1, 0) & shift(field, 0, 1) & shift(field, 0, -1)
    yy, xx = np.mgrid[0:H_, 0:W_]
    c.paint(f2, CRIM_LO)
    c.paint(f2 & (xx < 17), hx('#8e1f45'))
    c.paint(f2 & ~shift(f2, 0, 1), CRIM)
    # a gold chevron and boss
    chev = line(W_, H_, [(10, 10), (16.5, 15), (23, 10)], width=2) & f2
    shade(c, chev, GOLD, GOLD_HI, GOLD_LO)
    boss = poly(W_, H_, diamond_pts(16.5, 19.5, 2.5))
    outline(c, boss, INK)
    shade(c, boss, GOLD, GOLD_HI, GOLD_LO)
    return c.image()


def make_icon_items():
    W_, H_ = 34, 32
    c = Canvas(W_, H_)
    bulb = disc(W_, H_, 16.5, 20, 9.3)
    neck = c.mask(); neck[6:13, 13:21] = True
    lip = c.mask(); lip[6:8, 12:22] = True
    cork = c.mask(); cork[2:6, 14:20] = True
    glass = bulb | neck | lip
    outline(c, glass | cork, INK, diag=True)
    shade(c, glass, hx('#5c537e'), hx('#9a92bc'), hx('#3a3358'))
    shade(c, cork, hx('#8a5a32'), hx('#c28a52'), hx('#4e2e18'))
    yy, xx = np.mgrid[0:H_, 0:W_]
    inner = disc(W_, H_, 16.5, 20, 7.6)
    liquid = inner & (yy >= 17)
    shade(c, liquid, CRIM, PINK, CRIM_LO)
    c.paint(liquid & (yy == 17), PINK)
    c.pxs([(15, 21), (19, 23), (17, 25)], PINK_HI)        # bubbles
    # glass glints
    c.pxs([(11, 16), (11, 17), (12, 15), (12, 18)], hx('#f2eeff'))
    c.pxs([(15, 8), (15, 9), (15, 10)], hx('#c8c0e6'))
    return c.image()


def make_icon_skills():
    W_, H_ = 34, 32
    c = Canvas(W_, H_)
    cx, cy = 16.5, 15.5
    star = poly(W_, H_, [(cx, 1), (cx + 2.6, cy - 2.6), (cx + 15, cy), (cx + 2.6, cy + 2.6),
                         (cx, 30), (cx - 2.6, cy + 2.6), (cx - 15, cy), (cx - 2.6, cy - 2.6)])
    diag = poly(W_, H_, [(cx - 7, cy - 7), (cx, cy - 1.8), (cx + 7, cy - 7), (cx + 1.8, cy),
                         (cx + 7, cy + 7), (cx, cy + 1.8), (cx - 7, cy + 7), (cx - 1.8, cy)])
    m = star | diag
    c.add(glow(m, 2.2) * 0.8, (60, 170, 255))
    outline(c, m, hx('#0a1830'))
    c.paint(m, CYAN_MID)
    c.paint(diag & ~star, CYAN_LO)
    core = poly(W_, H_, [(cx, 5), (cx + 1.6, cy - 1.6), (cx + 11, cy), (cx + 1.6, cy + 1.6),
                         (cx, 26), (cx - 1.6, cy + 1.6), (cx - 11, cy), (cx - 1.6, cy - 1.6)])
    c.paint(core, CYAN)
    c.paint(disc(W_, H_, cx, cy, 2.2), CYAN_HI)
    for (x, y) in [(5, 5), (28, 25)]:
        c.pxs([(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], CYAN)
        c.px(x, y, CYAN_HI)
    return c.image()


def crescent(W_, H_, p0, p1, bow, thick):
    """A tapering slash arc from p0 to p1, bowing sideways by `bow` px, up to `thick` px wide."""
    pts_a, pts_b = [], []
    x0, y0 = p0; x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    for i in range(25):
        t = i / 24
        s = math.sin(math.pi * t)
        bx = x0 + (x1 - x0) * t + nx * bow * s
        by = y0 + (y1 - y0) * t + ny * bow * s
        w = thick * s ** 0.8
        pts_a.append((bx + nx * w * 0.5, by + ny * w * 0.5))
        pts_b.append((bx - nx * w * 0.5, by - ny * w * 0.5))
    return poly(W_, H_, pts_a + pts_b[::-1])


def make_icon_techniques():
    W_, H_ = 34, 32
    c = Canvas(W_, H_)
    s1 = crescent(W_, H_, (27, 1), (2, 24), 5, 5.5)
    s2 = crescent(W_, H_, (32, 8), (8, 31), 5, 5.5)
    m = s1 | s2
    c.add(glow(m, 2.0) * 0.7, (255, 42, 61))
    outline(c, m, INK)
    for s in (s1, s2):
        c.paint(s, CRIM)
        inner = s & shift(s, 1, 1) & shift(s, -1, -1)
        c.paint(inner, PINK)
        core = inner & shift(inner, 1, 1) & shift(inner, -1, -1)
        c.paint(core, hx('#ffffff'))
    return c.image()


def make_icon_skybreaker():
    W_, H_ = 90, 100
    c = Canvas(W_, H_)
    tip, pommel = (82, 6), (10, 90)
    tx, ty = tip; px_, py_ = pommel
    L = math.hypot(tx - px_, ty - py_)
    ux, uy = (tx - px_) / L, (ty - py_) / L
    vx, vy = -uy, ux

    def at(d, o):
        return (px_ + ux * d + vx * o, py_ + uy * d + vy * o)
    blade = poly(W_, H_, [at(24, 5.2), at(L - 14, 5.2), at(L, 0), at(L - 14, -5.2), at(24, -5.2)])
    fuller = line(W_, H_, [at(28, 0), at(L - 22, 0)], width=2)
    edge_hi = line(W_, H_, [at(26, -4), at(L - 13, -4)])
    guard = poly(W_, H_, [at(19, 15), at(22, 16), at(24, 9), at(24, -9), at(22, -16), at(19, -15), at(21, -8), at(21, 8)])
    grip = line(W_, H_, [at(6, 0), at(20, 0)], width=4)
    pom = poly(W_, H_, [at(1, 0), at(5, 4), at(9, 0), at(5, -4)])
    gem = disc(W_, H_, *at(22.5, 0), 2.2)
    allm = blade | guard | grip | pom
    # the gold glow (soft), then a hard outline
    c.add(np.minimum(1, glow(dilate(allm, True), 4.0) * 1.6), (255, 170, 60))
    c.add(glow(blade, 2.0) * 0.5, (255, 220, 140))
    outline(c, allm, INK, diag=True)
    shade(c, blade, SIL, SIL_HI, SIL_LO)
    # the blade's lower half in shadow (two-tone steel)
    side = np.zeros((H_, W_), bool)
    yy, xx = np.mgrid[0:H_, 0:W_]
    side = ((xx - px_) * vx + (yy - py_) * vy) > 0.5
    c.paint(blade & side & dilate(blade) & shift(blade, -1, -1), hx('#8a83a6'))
    c.paint(fuller & blade, hx('#5a5278'))
    c.paint(edge_hi & blade, hx('#ffffff'))
    # runes of light down the fuller
    for d in range(34, int(L - 26), 9):
        x, y = at(d, 0)
        c.px(int(round(x)), int(round(y)), GOLD_HI)
    shade(c, guard, GOLD, GOLD_HI, GOLD_LO)
    shade(c, grip, CRIM_LO, CRIM, hx('#3a0c20'))
    for d in (8, 12, 16):     # leather wraps
        x, y = at(d, 0)
        c.pxs([(int(round(x)) + 1, int(round(y)) + 1), (int(round(x)), int(round(y)))], hx('#3a0c20'))
    shade(c, pom, GOLD, GOLD_HI, GOLD_LO)
    outline(c, gem, GOLD_LO)
    c.paint(gem, CRIM_HI)
    gx, gy = at(22.5, 0)
    c.px(int(gx) - 1, int(gy) - 1, PINK_HI)
    # a glint at the tip
    x, y = int(round(tx)) - 3, int(round(ty)) + 3
    c.pxs([(x, y - 3), (x, y - 2), (x, y + 2), (x, y + 3), (x - 3, y), (x - 2, y), (x + 2, y), (x + 3, y)], GOLD_HI)
    c.px(x, y, hx('#ffffff'))
    return c.image()


# ---- bars and pips -----------------------------------------------------------------------------
def bar_rows(c, w, rows, grad_to=None):
    for y, cols in rows.items():
        a, b = cols if isinstance(cols, tuple) and len(cols) == 2 and isinstance(cols[0], tuple) else (cols, cols)
        for x in range(w):
            t = min(1.0, x / grad_to) if grad_to else 0
            c.a[y, x] = [a[i] + (b[i] - a[i]) * t for i in range(3)] + [255]


def make_bar_track():
    # stretched to any width: every column is the same
    c = Canvas(42, 12)
    rows = {0: INK, 1: hx('#07060d'), 2: hx('#0d0b18'), 3: hx('#100d1d'), 4: hx('#131022'), 5: hx('#141124'),
            6: hx('#141124'), 7: hx('#151226'), 8: hx('#171429'), 9: hx('#1b172f'), 10: hx('#2a2346'), 11: INK}
    bar_rows(c, 42, rows)
    return c.image('RGB')


def make_fill(w, dark, mid, bright, hi, lo, grad_to):
    c = Canvas(w, 12)
    rows = {0: INK, 11: INK,
            1: (hi, hi),
            2: (mid, bright), 3: (mid, bright), 4: (mid, bright),
            5: (dark, mid), 6: (dark, mid), 7: (dark, mid), 8: (dark, mid),
            9: (lo, dark), 10: (INK, INK)}
    bar_rows(c, w, rows, grad_to)
    # dither the seam between the bright and the base rows
    for x in range(w):
        if x % 2 == 0:
            c.a[5, x] = c.a[4, x]
    return c.image('RGB')


def make_pip(w, kind):
    c = Canvas(w, 18)
    cx, cy = (w - 1) / 2.0, 8.5
    outer = poly(w, 18, diamond_pts(cx, cy, 7.2))
    inner = poly(w, 18, diamond_pts(cx, cy, 5.2))
    core = poly(w, 18, diamond_pts(cx, cy, 3.2))
    yy, xx = np.mgrid[0:18, 0:w]
    if kind == 'full':
        c.add(glow(outer, 2.0) * 0.9, (255, 190, 80))
        c.paint(outer, INK)
        c.paint(inner, GOLD_MID)
        c.paint(inner & (yy < cy), GOLD)
        c.paint(core, GOLD_HI)
        c.paint(core & (yy < cy - 1), hx('#ffffff'))
        c.paint(outer & ~inner & (yy < cy) & ~poly(w, 18, diamond_pts(cx, cy, 6.2)), GOLD_LO)
    elif kind == 'dim':
        c.paint(outer, INK)
        c.paint(inner, hx('#4a5a7a'))
        c.paint(inner & (yy < cy), hx('#6a7da0'))
        c.paint(core, hx('#26304a'))
    else:
        c.paint(outer, INK)
        c.paint(inner, hx('#3b3358'))
        c.paint(inner & (yy < cy), hx('#4e4570'))
        c.paint(core, hx('#0c0a17'))
    return c.image()


# ---- the lunge picture ------------------------------------------------------------------------------
def make_lunge_art():
    W_, H_ = 116, 120
    c = Canvas(W_, H_, bg=hx('#0b0a16'))
    yy, xx = np.mgrid[0:H_, 0:W_]
    cx, cy = 58, 60
    # backdrop: violet bands around a pale moon-glow, dithered
    d = np.hypot((xx - 64) * 0.8, yy - 52) / 66.0
    cols = [hx('#4e3c80'), hx('#3c2e66'), hx('#2c224e'), hx('#1e1736'), hx('#130f24')]
    for i, col in enumerate(cols):
        band = d >= i / len(cols) - 0.07 * BAYER[yy % 4, xx % 4]
        c.paint(band if i else np.ones_like(band), col)
    moon = disc(W_, H_, 80, 34, 13)
    c.add(glow(moon, 8) * 0.35, (200, 170, 255))
    c.paint(moon, hx('#4a3c74'))
    c.paint(disc(W_, H_, 80, 34, 11), hx('#5c4c8a'))
    c.paint(disc(W_, H_, 84, 30, 11) & disc(W_, H_, 80, 34, 11), hx('#4a3c74'))
    # speed lines streaming back
    rng = np.random.default_rng(7)
    for _ in range(26):
        y = int(rng.integers(18, 100)); x0 = int(rng.integers(4, 60)); ln = int(rng.integers(8, 34))
        col = hx('#6a5a9a') if rng.random() < 0.6 else hx('#8a3a6a')
        c.rect(x0, y, min(W_ - 1, x0 + ln), y, col)
    # ground
    c.rect(0, 93, W_ - 1, 93, hx('#2e2450'))
    c.rect(0, 94, W_ - 1, H_ - 1, hx('#0c0a16'))
    for x in range(0, W_, 3):
        if BAYER[1, x % 4] < 0.5:
            c.px(x, 95, hx('#1c1630'))
    # the slash trail behind the blade: a great crimson arc
    arc = crescent(W_, H_, (24, 22), (110, 50), -16, 9)
    c.add(glow(arc, 3) * 0.6, (255, 42, 61))
    c.paint(arc, CRIM)
    a2 = arc & shift(arc, 0, 2) & shift(arc, 0, -1)
    c.paint(a2, PINK)
    c.paint(a2 & shift(a2, 0, 2) & shift(a2, 0, -2), hx('#ffffff'))
    # the figure: a cloaked swordsman lunging right
    fig = c.mask()
    fig |= line(W_, H_, [(17, 91), (30, 82), (46, 70)], width=6)            # back leg, straight
    fig |= line(W_, H_, [(47, 69), (64, 74), (70, 90)], width=7)
    fig |= disc(W_, H_, 63, 74, 3.5)            # front leg, bent
    fig |= poly(W_, H_, [(64, 89), (76, 89), (76, 92), (63, 92)])           # front foot
    fig |= poly(W_, H_, [(13, 89), (22, 89), (20, 92), (12, 92)])           # back foot
    fig |= poly(W_, H_, [(41, 70), (52, 73), (66, 52), (57, 46)])           # torso leaning in
    fig |= disc(W_, H_, 66, 42, 5.2)                                        # head
    fig |= poly(W_, H_, [(60, 40), (72, 38), (68, 34), (58, 36)])           # hair swept back
    fig |= line(W_, H_, [(62, 49), (74, 52), (84, 52)], width=4)            # sword arm
    fig |= line(W_, H_, [(58, 52), (50, 58), (44, 56)], width=3)            # back arm
    cape = poly(W_, H_, [(58, 45), (64, 50), (48, 66), (34, 70), (14, 58), (22, 54), (8, 48), (30, 50)])
    fig |= cape
    c.paint(fig, hx('#06050b'))
    # rim light from the slash above: the upper edges only
    rim = fig & ~shift(fig, 0, 1)
    c.paint(rim, CRIM)
    c.paint(rim & (yy < 58) & (xx > 52), PINK)
    c.paint(fig & ~shift(fig, -1, 0) & (yy < 60) & (xx > 56), CRIM_LO)
    c.px(68, 41, PINK_HI)                                                   # the eye
    # the blade, thrust forward
    bl = line(W_, H_, [(84, 52), (108, 46)], width=2)
    c.add(glow(bl, 2) * 0.8, (255, 220, 240))
    c.paint(bl, SIL_HI)
    c.paint(line(W_, H_, [(85, 51), (107, 46)]), hx('#ffffff'))
    c.pxs([(83, 49), (83, 50), (84, 54), (84, 55)], GOLD)                    # guard
    gx, gy = 108, 46
    c.pxs([(gx, gy - 4), (gx, gy - 3), (gx, gy + 3), (gx, gy + 4), (gx - 3, gy), (gx + 3, gy), (gx + 4, gy)], hx('#ffffff'))
    c.pxs([(gx, gy - 2), (gx, gy + 2), (gx - 2, gy), (gx + 2, gy)], PINK_HI)
    # dust kicked up by the front foot
    for (x, y) in [(78, 90), (81, 88), (84, 91), (79, 86), (87, 89)]:
        c.px(x, y, hx('#4a3c74'))
    return c.image('RGB')


def main():
    os.makedirs(OUT, exist_ok=True)
    out = {
        'bar_hp_full': make_fill(190, hx('#8e1438'), hx('#c32f63'), hx('#ff6f9f'), hx('#ffd0e0'), hx('#4a0a20'), 170),
        'bar_sp_full': make_fill(115, hx('#1c4f8a'), hx('#2f86d0'), hx('#6fd6ff'), hx('#dcf8ff'), hx('#0e2a50'), 95),
        'bar_track': make_bar_track(),
        'boss_panel': make_boss_panel(),
        'card_panel': make_card_panel(),
        'context_panel': make_context_panel(),
        'icon_attack': make_icon_attack(),
        'icon_defend': make_icon_defend(),
        'icon_items': make_icon_items(),
        'icon_skills': make_icon_skills(),
        'icon_techniques': make_icon_techniques(),
        'icon_skybreaker': make_icon_skybreaker(),
        'info_panel': make_info_panel(),
        'lunge_art': make_lunge_art(),
        'menu_arrow': make_menu_arrow(),
        'menu_highlight': make_menu_highlight(),
        'menu_panel': make_menu_panel(),
        'pip_dim': make_pip(20, 'dim'),
        'pip_empty': make_pip(21, 'empty'),
        'pip_full': make_pip(22, 'full'),
        'timeline': make_timeline(),
    }
    for name, im in out.items():
        im.save(os.path.join(OUT, name + '.png'))
        print(f'{name:16s} {im.size[0]}x{im.size[1]} {im.mode}')


if __name__ == '__main__':
    main()
