# The Hollow Archive's first cast, redrawn in the forge (they were cut-out sprites before):
#   archivist (the boss: a hooded giant with a page for a face, a great quill, a cloak of written pages)
#   page_wraith (a hooded shade that drips away below the waist) · ink_hound (a four-legged beast of ink)
#   chained_reader (a reader bound in chains, an open book afloat before them) · bookbound_sentinel (a brute behind a shield that is a book)
# Their light is cyan. The designs follow the old pictures in assets/chars/act3/.
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances
from stances import F

def P(**kw): return kw

class _Pts:
    def __init__(s): s.points = {}

def _add(a, b): return (a[0] + b[0], a[1] + b[1])
def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _lit(f): return f.P.get('lit', 1.0) > 0.3
def _tg(f): return max(0.0, min(1.0, (f.P.get('glow', 115) - 115) / 120.0))

CY = R['cyan']
GS = [tuple(int(c * 0.55) for c in CY[0])] + list(CY) + [(255, 255, 255)]                     # a trail of the light
PARCH = ramp('#4e4054', '#7c6c70', '#a8967e', '#c8b68e', '#dfd0a6', '#f1e6c2', '#fff9e2')
PARCH_SH = ramp('#1c1528', '#2b2238', '#3e3349', '#54475c', '#6c5f70', '#857884')
PARCH_FUR = ramp('#3e3248', '#6a5a62', '#96846e', '#bca882', '#dccb9c', '#f2e6bc')
GOLD = R['gold']; CRIM = R['crimson']
INDIGO = ramp('#120e2c', '#1e1846', '#2e2666', '#423a88', '#5a52a6', '#7a72c2')
PLUM = ramp('#1c0e2c', '#2e1646', '#462262', '#603480', '#7c4c9c', '#9a6cb8')
CHAINS = ramp('#1a1830', '#34345a', '#5a6088', '#8c96b8', '#c2cce4')
CHAING = ramp('#3a2010', '#6e4416', '#a87424', '#dca63a', '#ffd874')
VOIDC = (9, 6, 16)
VOIDR = ramp('#07050d', '#0c0914', '#120e1e', '#1a1428', '#221a34', '#2c2242')

# =====================================================================================
# shared parts
# =====================================================================================
def giant(S):
    """the kit's figure drawn larger or smaller (every part with it)"""
    def build(cv, spec, P, ph=0.0):
        if P.get('bust'): return kit.figure(cv, spec, P, ph)
        cv.frame(cv.ox, cv.gy, cv.k * S); cv.ps = getattr(cv, 'ps', 1.0) * S
        f = kit.figure(cv, spec, P, ph)
        f.points = {k: (v[0] * S, v[1] * S) for k, v in f.points.items()}
        return f
    return build

def script(cv, m, origin, col, pitch=4, seed=0, inset=2):
    """lines of writing on a page: rows of broken dashes that ride with `origin`"""
    if not m.any(): return
    ps = getattr(cv, 'ps', 1.0); pitch = max(3, int(round(pitch * max(1.0, ps * 0.8))))
    ox, oy = cv.T(origin); ox, oy = int(ox), int(oy)
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    yy, xx = np.mgrid[y0:y1, x0:x1]; u = (xx - ox).astype(np.float32); v = yy - oy
    row = (v // pitch).astype(np.float32)
    on = (v % pitch == 0) & (vnoise(u / 4.0 + row * 3.7, row * 1.31, seed) > -0.14)
    out = np.zeros_like(m); out[y0:y1, x0:x1] = on
    out &= ndi.binary_erosion(m, iterations=max(1, int(round(inset * max(1.0, ps)))))
    cv.add(out, [col], line=False, cast=False)

def chain(cv, pts, r=1.25, C=CHAINS, step=2.6, floor=-1.3):
    """links along a line: a ring, a small link, a ring ..."""
    C_ = spline(pts, 8, closed=False) if len(pts) > 2 else list(pts)
    out = [C_[0]]; acc = 0.0; prev = C_[0]
    for q in C_[1:]:
        d = math.hypot(q[0] - prev[0], q[1] - prev[1])
        while acc + d >= step and d > 1e-6:
            t = (step - acc) / d; prev = (prev[0] + (q[0] - prev[0]) * t, prev[1] + (q[1] - prev[1]) * t); out.append(prev)
            d = math.hypot(q[0] - prev[0], q[1] - prev[1]); acc = 0.0
        acc += d; prev = q
    out = [(x, min(y, floor)) for (x, y) in out]
    small = [(x, y, r * 0.6) for i, (x, y) in enumerate(out) if i % 2]
    big = [(x, y, r) for i, (x, y) in enumerate(out) if i % 2 == 0]
    if small: cv.add(cv.um(circles=small), [C[1], C[2]], line=False, cast=False, noise=0)
    rings = cv.um(circles=big); cv.add(rings, C, round=2, bias=0.12, noise=0, cast=False)
    cv.add(cv.um(circles=[(x, y, r * 0.4) for (x, y, _) in big]) & rings, [C[0]], line=False, cast=False)
    return out

def book(cv, c, ang=0.0, w=9.0, h=2.6, cover=CRIM, pages=1, dim=False):
    """a closed book seen edge-on: the cover, the block of pages at one end, gold bands on the spine"""
    def q(x, y): return rot((x, y), ang, c)
    s = pages
    m = cv.um([[q(-w, -h), q(w, -h), q(w, h), q(-w, h)]])
    cv.add(m, dark(cover, 6, 0.7) if dim else cover, round=3, bias=0.0, noise=0.04, frame=cv.fr(c, ang))
    pg = cv.um([[q(s * (w - 3.4), -h + 0.9), q(s * w, -h + 0.9), q(s * w, h - 0.9), q(s * (w - 3.4), h - 0.9)]]) & m
    cv.add(pg, [PARCH[3] if dim else PARCH[5]], line=False, cast=False)
    cv.add(cv.um([[q(s * (w - 3.4), -0.35), q(s * w, -0.35), q(s * w, 0.35), q(s * (w - 3.4), 0.35)]]) & m, [PARCH[2]], line=False, cast=False)
    for x0 in (-s * (w - 1.7), -s * (w - 3.7)):
        cv.add(cv.um([[q(x0 - 0.45, -h), q(x0 + 0.45, -h), q(x0 + 0.45, h), q(x0 - 0.45, h)]]) & m, [GOLD[1] if dim else GOLD[2]], line=False, cast=False)
    cv.add(cv.um([[q(-s * 2.6, -0.4), q(s * (w - 5.6), -0.4), q(s * (w - 5.6), 0.4), q(-s * 2.6, 0.4)]]) & m, [cover[3] if dim else cover[5]], line=False, cast=False)
    return m

def leaf(cv, c, ang, s=1.0, flat=1.0, glowing=False, dim=False):
    """a loose page in the air"""
    def q(x, y): return rot((x * s, y * s * flat), ang, c)
    m = cv.um([[q(-2.6, -3.4), q(2.6, -3.4), q(2.6, 3.4), q(-2.6, 3.4)]])
    if glowing: cv.add(m, CY, line=False, emissive=True, noise=0); return
    cv.add(m, PARCH[:5] if dim else PARCH[2:], round=2, bias=0.12, noise=0, cast=False)
    for y in (-1.6, 0.0, 1.6):
        cv.add(cv.um([[q(-1.6, y - 0.3), q(1.5 - (0.9 if y > 1 else 0), y - 0.3), q(1.5 - (0.9 if y > 1 else 0), y + 0.3), q(-1.6, y + 0.3)]]) & m, [PARCH[1] if dim else PARCH[2]], line=False, cast=False)

def page_cloak(f, L=1.0, flow=1.0, teeth=9, seed=11, drop=0.0, drips=0):
    """a cloak made of written pages: parchment where the light falls, a violet shade under its folds, lines of script.
    It never falls through the floor; with drips, its hem runs down in long threads (the Page Wraith)"""
    cv, N, ph, w = f.cv, f.neck, f.ph, f.w
    fl = max(0.0, min(1.3, f.P.get('cflow', flow) - 0.25 * min(0, w)))
    def mix2(a, b): return (a[0] * fl + b[0] * (1 - fl), a[1] * fl + b[1] * (1 - fl))
    def cp(st, hg, k=1.0, o=0.0):
        x, y = mix2(st, hg)
        return (N[0] + x * L + w * k * 6 * (1 if fl > 0.5 else 0.5), min(-1.0, N[1] + y * L + drop + k * (3.0 if fl > 0.5 else 1.6) * f.sn(o)))
    top = spline([cp((4, 0), (3, 0), 0), cp((-8, -1.5), (-7, 0.5), 0), cp((-26, -5), (-13, 12), .5, .5), cp((-46, -3.5), (-17, 28), .9, 1.3),
                  cp((-66, 4), (-20, 44), 1.2, 2.1), cp((-84, 15), (-23, 60), 1.5, 2.9)], 8, closed=False)
    tip, h1, h2, h3, h4 = cp((-84, 15), (-23, 60), 1.5, 2.9), cp((-72, 31), (-17, 63), 1.4, 3.3), cp((-54, 43), (-10, 64), 1.1, 3.9), cp((-34, 52), (-3, 62), .8, 4.5), cp((-14, 53), (2, 58), .4, 5.0)
    inw = lambda a, b: (a * fl + 0.0 * (1 - fl), b * fl - 1.0 * (1 - fl))
    hem = ragged(tip, h1, 3, teeth, seed, inw(0.85, -0.5)) + ragged(h1, h2, 3, teeth * 1.1, seed + 1, inw(0.6, -0.8))[1:] + ragged(h2, h3, 3, teeth, seed + 2, inw(0.3, -0.95))[1:] + ragged(h3, h4, 2, teeth * 0.8, seed + 3, inw(0.1, -1))[1:]
    m = cv.um([top + hem + [cp((-6, 34), (3, 40), .1), cp((2, 12), (4, 14), 0)]])
    flowa = math.atan2(tip[1] - N[1], tip[0] - N[0]); CF = cv.fr(N, flowa)
    ps = getattr(cv, 'ps', 1.0)
    cv.add(m, PARCH[:6], round=10, contrast=0.8, bias=-0.04, frame=CF, noise=0.10, nscale=7,
           folds=[(math.pi / 2, 0.36, 0.15, ph), (math.pi / 2 + 0.25, 0.19, 0.10, 1.0 + ph * 0.7)])
    lm = cv.um([top + [cp((-70, 21), (-15, 52), 1.4, 3.1), cp((-52, 17), (-10, 38), 1.0, 2.2), cp((-34, 13), (-6, 24), .7, 1.4), cp((-18, 12), (-2, 14), .4, .8), cp((-6, 10), (2, 8), 0)]]) & m
    shade = ndi.binary_erosion(m, iterations=max(2, int(round(4.5 * ps)))) & ~lm
    shade = ndi.binary_opening(shade, iterations=1)
    cv.add(shade, PARCH_SH, round=8, contrast=0.9, bias=0.02, frame=CF, noise=0.16, nscale=6, line=False, cast=False,
           folds=[(math.pi / 2, 0.36, 0.14, ph + 0.3)])
    cv.add(lm, PARCH[1:], round=9, contrast=0.9, bias=-0.1, frame=CF, noise=0.12, nscale=6, line=False, cast=False,
           folds=[(math.pi / 2, 0.36, 0.15, ph + 0.5), (math.pi / 2 - 0.3, 0.22, 0.08, 2 + ph)])
    script(cv, m & ~shade, N, PARCH[2], pitch=4, seed=seed)
    script(cv, shade, N, PARCH_SH[4], pitch=4, seed=seed + 5, inset=1)
    if drips:
        H = [tip, h1, h2, h3, h4]
        for i in range(drips):
            t = (i + 0.5) / drips * 3.999; j = int(t); p = _lerp(H[j], H[j + 1], t - j)
            ln = (7 + 20 * ((i * 7 + 2) % 5) / 4.0) * L + 2 * f.sn(i * 1.9)
            p0 = (p[0], p[1] - 3); p1 = (p[0] - w * 1.5 + 0.7 * f.sn(i), min(-1.2, p[1] + ln))
            if p1[1] - p0[1] > 3: cv.add(cv.ulimb(p0, p1, 1.7, 0.45), PARCH_SH if i % 3 == 1 else PARCH[:6], round=2, bias=-0.04, noise=0)
    return m

def hood(f, kind='page', pal='hood'):
    """a deep raised hood. Inside it: a blank written page where the face should be (the Archivist), or two lit eyes (the Wraith)"""
    cv, hd, N = f.cv, f.hd, f.neck; C = f.pal(pal); lit = _lit(f)
    m = cv.um([spline([hd(9.8, -6.6), hd(7.4, -13.4), hd(0.5, -17.4), hd(-7.6, -14.6), hd(-12.6, -6.6), hd(-12.4, 2.6), (N[0] - 10.5, N[1] + 5), (N[0] - 1, N[1] + 6.5),
                       hd(1, 10.4), hd(6.4, 10.6), hd(9.8, 5.6)], 6)])
    cv.add(m, C, round=7, contrast=1.05, bias=-0.08, frame=f.HF, noise=0.08, folds=[(math.radians(60), 0.7, 0.12, 0.4)])
    op = cv.um([spline([hd(9.0, -5.6), hd(6.0, -10.6), hd(1.6, -9.0), hd(0.0, -2), hd(0.8, 5.4), hd(4.6, 8.8), hd(8.6, 6.4), hd(9.6, 0.5)], 6)]) & m
    cv.add(op, [VOIDC], line=False)
    rim = ndi.binary_dilation(op, iterations=max(1, int(round(getattr(cv, 'ps', 1.0))))) & m & ~op
    cv.add(rim, [C[min(len(C) - 1, 4)]], line=False, cast=False)
    if kind == 'page':
        pg = cv.um([[hd(2.8, -7.2), hd(9.0, -6.6), hd(9.2, 3.4), hd(6.2, 7.2), hd(3.2, 4.4)]]) & op
        cv.add(pg, PARCH[2:] if lit else PARCH[:5], round=3, bias=0.1, noise=0, frame=f.HF, cast=False)
        rows = []
        for j, y in enumerate((-4.8, -2.6, -0.4, 1.8)):
            x1 = 8.0 - (2.0 if j == 3 else 0.6 * (j % 2))
            rows.append([hd(4.0, y), hd(x1, y + 0.25), hd(x1, y + 0.85), hd(4.0, y + 0.6)])
        cv.add(cv.um(rows) & pg, [PARCH[2] if lit else PARCH[1]], line=False, cast=False)
    else:
        eyes = cv.um(circles=[(*hd(4.4, -1.6), 1.55 * f.hs), (*hd(8.0, -1.5), 1.3 * f.hs)]) & op
        if lit:
            cv.add(eyes, CY, line=False, emissive=True, noise=0)
            cv.add(cv.um(circles=[(*hd(4.7, -1.5), 0.55 * f.hs), (*hd(8.2, -1.4), 0.5 * f.hs)]) & eyes, [(16, 40, 70)], line=False)
        else: cv.add(eyes, [(26, 22, 44)], line=False)

def chest_chain(f, C=CHAING):
    """a chain worn across the chest, from the near shoulder to the far hip"""
    chain(f.cv, [f.tor(-6.4 * f.bk, -f.TL + 5), f.tor(1.5, -f.TL * 0.5), f.tor(7.6 * f.bk, -6)], r=1.15, C=C, step=2.4)

# =====================================================================================
# The Archivist
# =====================================================================================
ARMOR_A = ramp('#0d0a16', '#161224', '#221b36', '#30274a', '#40345e', '#544674', '#6e5e90')
TAB_A = ramp('#0a0814', '#120e22', '#1b1534', '#261e48', '#33295e')
NIB = ramp('#0e0c1c', '#1e1a36', '#353058', '#555082', '#8580b4', '#c4c0e8')

def w_quill(f, L=50, FL=46):
    """the great quill: a long steel nib for a blade, a gold ferrule at the hand, the feather trailing behind it (edged in crimson)"""
    cv, wp = f.cv, f.wp; lit = _lit(f); tg = _tg(f)
    vane = cv.um([spline([wp(-3, -0.6), wp(-9, -5.4), wp(-22, -7.4), wp(-36, -6.2), wp(-FL - 2, -2.4), wp(-FL - 5, 0.6), wp(-38, 4.6), wp(-24, 5.8), wp(-10, 4.2), wp(-3, 0.8)], 6)])
    cv.add(vane, PARCH[1:], round=4, contrast=0.9, bias=-0.04, frame=f.WF, noise=0.04, tex=lambda u, v: 0.1 * np.sin((u + np.abs(v) * 1.1) * 1.5))
    edge = vane & ~ndi.binary_erosion(vane, iterations=max(1, int(round(getattr(cv, 'ps', 1.0))))) & ~cv.um([[wp(-12, -12), wp(2, -12), wp(2, 12), wp(-12, 12)]])
    cv.add(edge, [CRIM[3], CRIM[4]], line=False, cast=False, noise=0.3, nscale=2)
    cv.add(cv.um([[wp(x, -8), wp(x + 0.8, -8), wp(x + 3.8, -1), wp(x + 3.0, -1)] for x in (-17, -30, -41)] + [[wp(x, 7), wp(x + 0.8, 7), wp(x + 3.4, 1), wp(x + 2.6, 1)] for x in (-22, -35)]) & vane,
           [PARCH[1]], line=False, cast=False)                                                            # splits in the vane
    cv.add(cv.ulimb(wp(-FL + 2), wp(1), 0.5, 0.95), [PARCH[1], PARCH[2]], line=False, cast=False, noise=0)      # the shaft
    nib = cv.um([spline([wp(4, -2.7), wp(L * 0.36, -2.4), wp(L * 0.74, -1.7), wp(L + 5, 0), wp(L * 0.74, 1.5), wp(L * 0.36, 2.2), wp(4, 2.5)], 5)])
    cv.add(nib, NIB, round=4, contrast=1.3, bias=-0.02, frame=f.WF, noise=0.04, tex=lambda u, v: -0.08 * v)
    cv.add(cv.um([[wp(L * 0.42, -0.35), wp(L + 1, -0.2), wp(L + 1, 0.3), wp(L * 0.42, 0.35)]]) & nib, [NIB[0]], line=False)                   # the slit
    cv.add(cv.um(circles=[(*wp(L * 0.42, 0), 0.9)]) & nib, [NIB[0]], line=False)
    cv.add(cv.ulimb(wp(1.2), wp(5.2), 2.9, 2.7), GOLD, round=2, bias=-0.04, noise=0)                                                               # the ferrule
    cv.add(cv.um([[wp(2.6, -3), wp(3.5, -3), wp(3.5, 3), wp(2.6, 3)]]), [GOLD[1]], line=False, cast=False)
    if lit:
        cv.add(cv.um([[wp(L - 5, -0.9), wp(L + 5.5, 0), wp(L - 5, 0.9)]]), CY, line=False, emissive=True, noise=0)                          # ink that is light, at the point
        if tg > 0.15: cv.add(cv.um(circles=[(*wp(L + 4, 0), 1.2 + 4.2 * tg)]), CY, line=False, emissive=True, round=3, bias=0.2, noise=0)
    f.points['tip'] = wp(L + 5, 0); f.reach = L + 6

def book_stack(f):
    """five books that hang in the air behind its shoulder (they lie scattered when it has fallen)"""
    cv, N = f.cv, f.neck
    if f.P.get('bust'): return
    covers = [CRIM, INDIGO, CRIM, INDIGO, PLUM]
    if not _lit(f):
        for i, (dx, an, cvr) in enumerate([(-66, 0.06, CRIM), (-47, -0.12, INDIGO), (26, 0.1, PLUM), (46, -0.05, CRIM)]):
            book(cv, (f.hip[0] + dx, -3.4 - (5.0 if i == 1 else 0)), an, 8.6, 2.5, cvr, pages=1 if i % 2 else -1, dim=True)
        return
    x0 = N[0] - 17 - f.w * 5; y0 = N[1] - 17 + 1.6 * f.sn(0.4)
    for i in range(5):
        c = (x0 + [0.6, -0.8, 1.4, -0.4, 0.9][i] + f.w * 0.9 * i + 0.5 * f.sn(0.9 + i), y0 - i * 5.5 - 0.5 * i * f.sn(0.4))
        book(cv, c, 0.03 * f.sn(i * 1.3) - 0.03 * f.w * i, [8.4, 9.4, 8.0, 9.0, 7.6][i], 2.5, covers[i], pages=1 if i != 3 else -1)

def hand_books(f):
    """three books on a chain, hanging from the far hand"""
    cv, g, w = f.cv, f.g2, f.w
    sw = -w * 2.4 + 0.8 * f.sn(0.7); ys = [min(g[1] + 10.5 + i * 5.3, -3.4 - (2 - i) * 5.3) for i in range(3)]
    if ys[0] - g[1] > 3.5: chain(cv, [(g[0], g[1] + 1.5), (g[0] + sw * 0.5, ys[0] - 2.4)], r=1.0, C=CHAING, step=2.2)
    for i, cvr in enumerate([CRIM, INDIGO, INDIGO]):
        book(cv, (g[0] + sw * (0.6 + 0.25 * i) + [-0.6, 0.8, 0.0][i], ys[i]), 0.04 * sw * (i - 1) * 0.3, [7.4, 8.0, 7.0][i], 2.5, cvr, pages=-1, dim=not _lit(f))

def runes(f, L=1.0):
    """signs of light down the front panel of the coat"""
    if not _lit(f): return
    cv, tor, w = f.cv, f.tor, f.w
    f0, f1 = tor(0.5, -2.6), tor(8 * f.bk, -2.4)
    mid = ((f0[0] + f1[0]) / 2 + 2 + w * 4 + 1.2 * f.sn(1.2), f1[1] + 30 * L)
    a = math.atan2(mid[1] - f0[1], mid[0] - f0[0]) - math.pi / 2
    def mk(x, y): return rot((x + 4.6 * f.bk, y), a, f0)
    ms = []
    for j, y0 in enumerate((6 * L, 12.5 * L, 19 * L, 24.6 * L)):
        if j % 2 == 0:
            ms += [[mk(-0.45, y0 - 2.4), mk(0.45, y0 - 2.4), mk(0.45, y0 + 2.4), mk(-0.45, y0 + 2.4)], [mk(-2.3, y0 - 1.3), mk(-1.5, y0 - 1.7), mk(0, y0 + 0.2), mk(0, y0 + 1.2)],
                   [mk(2.3, y0 - 1.3), mk(1.5, y0 - 1.7), mk(0, y0 + 0.2), mk(0, y0 + 1.2)]]
        else:
            ms += [[mk(-1.9, y0 - 0.45), mk(1.9, y0 - 0.45), mk(1.9, y0 + 0.45), mk(-1.9, y0 + 0.45)], [mk(-0.45, y0 - 1.9), mk(0.45, y0 - 1.9), mk(0.45, y0 + 1.9), mk(-0.45, y0 + 1.9)]]
    cv.add(cv.um(ms), CY, line=False, emissive=True, noise=0)

def page_storm(f):
    """pages torn loose and turning overhead while it gathers its light (the cast frames)"""
    k = f.P.get('storm', 0.0)
    if k < 0.05 or not _lit(f): return
    cv = f.cv; tg = _tg(f); c = (f.hc[0] + 10, f.hc[1] - 30)
    n = int(k * (5 + 13 * tg))
    for j in range(n):
        th = j * 2.399 + f.ph * 1.3; rr = 10 + 4.4 * math.sqrt(j + 1) * (1.5 + 0.5 * tg)
        p = (c[0] + math.cos(th) * rr * 1.5, c[1] + math.sin(th) * rr * 0.6 - 0.6 * j * tg)
        leaf(cv, p, th * 1.7, 0.95 + 0.2 * (j % 3), 0.4 + 0.6 * abs(math.cos(th * 2.3)), glowing=(j % 3 == 1))

_A = stances.SWORD
ARCH_POSES = dict(_A,
    guard=dict(_A['guard'], hip=(0, -41), lean=7, footF=(20, F), footB=(-22, F), head=2, grip=(15, -46), wang=-34, off=(17, -29)),
    wind=dict(_A['wind'], off=(15, -40)),
    swing=dict(_A['swing'], off=(6, -32)),
    hit=dict(_A['hit'], off=(2, -30)),
    back=dict(_A['back'], off=(6, -30)),
    cast=dict(_A['cast'], off=(16, -36), storm=1.0),
    hurt=dict(_A['hurt'], off=(-12, -44)),
    block=dict(_A['block'], hip=(-3, -38), grip=(15, -50), wang=-76, off=(12, -40)),
    kneel=dict(_A['kneel'], off=(-12, -12)),
    down=dict(_A['down'], lit=0.0),
)

ARCHIVIST = dict(stance='sword', poses=ARCH_POSES, builder=giant(1.8), glow='cyan',
    pal=P(armor=ARMOR_A, cloth=ARMOR_A, tab=TAB_A, hood=ARMOR_A, scarf=CRIM, trim=R['trim'], skin=VOIDR, hair=VOIDR, steel=NIB, leather='leather', suit='suit',
          fur=PARCH_FUR, glow='cyan', eye='cyan'),
    cape=(page_cloak, P(L=0.74, teeth=10, seed=17)), hair='bald', body=('plate', {}), tail=(True, P(pal='cloth', L=1.3)), flaps=P(pal='armor', L=1.5),
    tabard=(True, P(pal='tab', L=1.12, marks=False)), weapon=(w_quill, {}), collar=('scarf', P(pal='scarf', big=1.5)),
    arms='plate', pauldron='lames', legs='greaves', face=P(eye='cyan'), belt=P(pouch=False),
    behind=[book_stack], mid=[lambda f: runes(f, 1.12), chest_chain, hand_books, lambda f: kit.fur_mantle(f, pal='fur', size=1.4, seed=8)],
    headgear=[lambda f: hood(f, 'page')], front=[page_storm],
    build=P(bulk=1.1, shoulders=1.2, head=1.22, torso=30),
    canvas=dict(W=760, H=500, ox=360, gy=450, k=1.38), body_box=dict(top=250, w=120, cx=6, cy=140))

# =====================================================================================
# The Page Wraith: no legs; from the waist down it runs away in threads. It floats.
# =====================================================================================
WR_ARM = ramp('#221d3c', '#352f58', '#4d4676', '#696294', '#8882ae', '#a9a4c8', '#cdc9e2')
WR_TRIM = ramp('#4a4670', '#77739c', '#a5a2c4', '#cfcde4', '#f0effa')
TEAL = ramp('#06283a', '#0a4460', '#106a88', '#1c94b2', '#40bed6', '#8ae4f0')

def drip_skirt(f):
    """the coat below the belt, running down into threads"""
    cv, tor, hip, w, bk = f.cv, f.tor, f.hip, f.w, f.bk
    if f.P.get('bust'): return
    lying = abs(f.la) > 1.0
    def sk(x, y):
        p = tor(x, y) if lying else (hip[0] + x, hip[1] + y)
        return (p[0], min(p[1], -1.2))
    A, Af = f.pal('armor'), f.pal('armor', True)
    pts = [sk(-7.6 * bk, -4), sk(8 * bk, -4), sk(11 + w * 2, 10), sk(11 + w * 3, 19), sk(-12 + w * 4, 20), sk(-12 + w * 2, 8)]
    cv.add(cv.um([pts]), Af, round=6, bias=-0.1, frame=cv.fr(hip, 0), noise=0.08, folds=[(0.1, 0.7, 0.12, f.ph)])
    n = 10
    for i in range(n):
        t = i / (n - 1.0); x = -12 + 23 * t + w * (3 + 1.5 * t); ln = 7 + 17 * ((i * 7 + 3) % 5) / 4.0 + 2 * f.sn(i * 1.7)
        p0 = sk(x, 17); p1 = sk(x - w * 1.5 + 0.6 * f.sn(i), 17 + ln)
        if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 3: cv.add(cv.ulimb(p0, p1, 1.9, 0.45), A[:6] if i % 2 else Af, round=2, bias=-0.06, noise=0)

def tabard_drips(f):
    cv, hip, w = f.cv, f.hip, f.w
    if abs(f.la) > 1.0 or f.P.get('bust'): return
    for i, (x, ln) in enumerate([(3.5, 9), (7.5, 15), (11, 7)]):
        p0 = (hip[0] + x + w * 4, min(-1.2, hip[1] + 22)); p1 = (p0[0] - w + 0.5 * f.sn(i), min(-1.2, p0[1] + ln + 1.5 * f.sn(i * 2.1)))
        if p1[1] - p0[1] > 3: cv.add(cv.ulimb(p0, p1, 1.5, 0.4), f.pal('armor'), round=2, bias=0.0, noise=0)

def w_talons(f, L=13):
    """long paper-thin talons on the near hand"""
    cv, wp = f.cv, f.wp
    for da, ln in ((-0.42, 0.84), (0.0, 1.0), (0.4, 0.8)):
        d = f.wa + da; t = (f.g1[0] + math.cos(d) * L * ln, f.g1[1] + math.sin(d) * L * ln); m = (f.g1[0] + math.cos(d + 0.16) * L * ln * 0.5, f.g1[1] + math.sin(d + 0.16) * L * ln * 0.5)
        cv.add(cv.um([ribbon([f.g1, m, t], [1.5, 1.2, 0.2])]), f.pal('trim'), round=2, bias=0.08, noise=0)
    f.points['tip'] = wp(L, 0); f.reach = 36

def loose_pages(f):
    """pages that come away from it and drift below"""
    cv, hip = f.cv, f.hip
    if f.P.get('bust'): return
    lit = _lit(f)
    for j, (dx, dy, o) in enumerate([(-22, -5, 0.3), (-12, -9, 1.7), (-2, -3.6, 3.1), (9, -8, 4.2), (19, -4.4, 5.3), (-31, -11, 2.4), (27, -10, 0.9)]):
        if not lit: leaf(cv, (hip[0] + dx * 1.3 - 6, -2.6), 1.45 + 0.2 * math.sin(j * 2.0), 1.0, 0.5, dim=True); continue
        t = ((f.ph / (2 * math.pi)) + j * 0.31) % 1.0
        c = (hip[0] + dx + f.w * 5 + 2.0 * math.sin(6.283 * t + o), min(-2.4, dy - 5 + 9 * t))
        leaf(cv, c, o + 2.2 * t, 0.85, 0.45 + 0.55 * abs(math.cos(3.1 * t + o)))

def _lift(S, dy, keep=('kneel', 'down')):
    out = {}
    for n, p in S.items():
        if not isinstance(p, dict) or n in keep: out[n] = p; continue
        q = dict(p)
        for k in ('hip', 'grip', 'off'):
            if q.get(k): q[k] = (q[k][0], q[k][1] + dy)
        out[n] = q
    return out

_W = _lift(stances.TWIN, -17)
WRAITH_POSES = dict(_W,
    guard=dict(_W['guard'], lean=12, grip=(19, -50), wang=30, off=(12, -44)),
    cast=dict(_W['cast'], off=(16, -76)),
    kneel=dict(_W['kneel'], hip=(-4, -27), cflow=0.5),
    down=dict(_W['down'], lit=0.0),
    smear_swing=(-190, -76, 0.9), smear_hit=(-110, 20, 1.2),
)

PAGE_WRAITH = dict(stance='twin', poses=WRAITH_POSES, builder=giant(0.8), glow='cyan', bob=2.2,
    pal=P(armor=WR_ARM, cloth=WR_ARM, hood=WR_ARM[1:], scarf=TEAL, trim=WR_TRIM, skin=VOIDR, hair=VOIDR, steel='steel', leather=R['slate'][:6], suit=R['slate'][:5],
          fur=R['fur'], glow='cyan', eye='cyan'),
    cape=(page_cloak, P(L=0.8, flow=0.95, teeth=9, seed=23, drips=8)), hair='bald', body=('plate', {}), tabard=(True, P(pal='armor', L=0.82)),
    weapon=(w_talons, {}), collar=('scarf', P(pal='scarf', big=1.35, tail=True)), arms='plate', pauldron='lames', legs='none',
    face=P(eye='cyan'), belt=P(pouch=False),
    behind=[drip_skirt], mid=[tabard_drips, lambda f: kit.fur_mantle(f, pal='fur', size=1.25, seed=6)], headgear=[lambda f: hood(f, 'eyes')], front=[loose_pages],
    build=P(bulk=1.08, shoulders=1.15, head=1.3),
    canvas=dict(W=520, H=370, ox=250, gy=330, k=1.38), body_box=dict(top=120, w=56, cx=2, cy=70))

# =====================================================================================
# The Chained Reader: long pale hair over the face, a cloak of pages, a robe wound in chains.
# An open book floats before them; the chain in the near hand is what they strike with.
# =====================================================================================
ROBE_G = ramp('#15121c', '#221e2c', '#322d3e', '#474152', '#5f5868', '#7a7382', '#989098')
ROBE_T = ramp('#3a3644', '#58525e', '#7a7480', '#a09aa4', '#c4c0c8')
STRAW = ramp('#4a3a2a', '#75603c', '#a08850', '#c4ac6c', '#e0cc90', '#f4e8b8')
SKIN_R = ramp('#191422', '#2a2236', '#3e3450', '#56496a', '#716486', '#8e82a0')

def w_chain(f):
    """the chain: from the near hand to its weight (pose keys: ctip, where the weight is; cbow, how the middle hangs)"""
    cv, g = f.cv, f.g1; P_ = f.P; lit = _lit(f)
    tip = P_.get('ctip', (g[0] + 2, -3)); tip = (tip[0], min(tip[1], -2.6)); bow = P_.get('cbow', (0, 0))
    mid = ((g[0] + tip[0]) / 2 + bow[0] + 0.8 * f.sn(0.6), min(-1.6, (g[1] + tip[1]) / 2 + bow[1]))
    k = P_.get('lash', 0.0)
    if k and lit:
        cv.add(cv.um([ribbon([g, mid, tip], [0.4, 2.6 * k, 5.2 * k])]), GS, line=False, emissive=True, round=4, bias=0.12, noise=0.16, nscale=6, dither=0.2, cast=False)
        if k > 0.9:
            for a in (-0.9, -0.3, 0.3, 0.9):
                d = math.atan2(tip[1] - mid[1], tip[0] - mid[0]) + a
                cv.add(cv.um([[rot((0, -0.9), d, tip), rot((13, 0), d, tip), rot((0, 0.9), d, tip)]]), CY, line=False, emissive=True, noise=0)
    chain(cv, [g, mid, tip], r=1.3, C=CHAINS, step=2.7)
    d = math.atan2(tip[1] - mid[1], tip[0] - mid[0])
    cv.add(cv.um([[rot((-2.6, 0), d, tip), rot((0, -2.4), d, tip), rot((4.4, 0), d, tip), rot((0, 2.4), d, tip)]]), CHAINS, round=2, bias=0.06, noise=0)   # the weight
    if lit: cv.add(cv.um(circles=[(tip[0], tip[1], 0.95)]), CY, line=False, emissive=True, noise=0)
    f.points['tip'] = tip; f.reach = 40

def waist_chains(f):
    """chains wound about the robe"""
    cv, tor, hip, w = f.cv, f.tor, f.hip, f.w
    if abs(f.la) > 1.0: return
    chain(cv, [tor(-7 * f.bk, -5), (hip[0] + 1, hip[1] + 4), (hip[0] + 9 + w * 2, hip[1] + 12)], r=1.05, step=2.3)
    chain(cv, [(hip[0] - 10 + w * 2, hip[1] + 15), (hip[0], hip[1] + 17.5), (hip[0] + 12 + w * 3, hip[1] + 14)], r=1.05, step=2.3)
    chain(cv, [tor(-6.4 * f.bk, -f.TL + 6), tor(1, -f.TL * 0.55), tor(7.4 * f.bk, -7)], r=1.0, step=2.3)

def float_book(f):
    """the open book, afloat over the far hand, its lines lit (pose keys: book, where it floats; bang, its tilt). Closed and dark when they fall"""
    cv, P_ = f.cv, f.P; lit = _lit(f); tg = _tg(f)
    if not lit:
        book(cv, (f.hip[0] + 44, -3.6), 0.04, 9, 2.6, CRIM, pages=1, dim=True); return
    c = P_.get('book') or (f.g2[0] + 2, f.g2[1] - 10); c = (c[0], c[1] + 1.1 * f.sn(0.8)); an = math.radians(P_.get('bang', -6.0))
    def q(x, y): return rot((x, y), an, c)
    cover = cv.um([[q(-11.4, -6.6), q(11.4, -6.6), q(11.4, 6.2), q(-11.4, 6.2)]])
    cv.add(cover, CRIM, round=3, bias=0.0, noise=0.03, frame=cv.fr(c, an))
    lines = []
    for s in (-1, 1):
        pg = cv.um([[q(s * 0.5, -5.6), q(s * 10.4, -5.6), q(s * 10.4, 4.6), q(s * 0.5, 5.4)]])
        cv.add(pg, PARCH[3:], round=4, bias=0.12 if s > 0 else 0.0, noise=0, frame=cv.fr(c, an), cast=False)
        for y in (-3.4, -1.0, 1.4): lines.append([q(s * 2.2, y - 0.55), q(s * 8.8, y - 0.55), q(s * 8.8, y + 0.55), q(s * 2.2, y + 0.55)])
    cv.add(cv.um([[q(-0.5, -5.6), q(0.5, -5.6), q(0.5, 5.6), q(-0.5, 5.6)]]), [PARCH[1]], line=False, cast=False)
    cv.add(cv.um(lines), CY, line=False, emissive=True, noise=0)
    k = P_.get('read', 0.0)
    if k > 0.05:                                                             # read aloud: the lines leave the page
        n = int(3 + 10 * tg)
        for j in range(n):
            t = ((f.ph * 0.4) + j * 0.277) % 1.0; a = -1.1 + 1.5 * ((j * 5) % 7) / 6.0
            p = (c[0] + 4 + math.cos(a) * (10 + 42 * t), c[1] - 6 + math.sin(a) * (8 + 34 * t)); ln = 3.0 + 4.0 * ((j * 3) % 4) / 3.0
            cv.add(cv.um([[(p[0] - ln, p[1] - 0.6), (p[0] + ln, p[1] - 0.6), (p[0] + ln, p[1] + 0.6), (p[0] - ln, p[1] + 0.6)]]), CY, line=False, emissive=True, noise=0)
        cv.add(cv.um(circles=[(c[0], c[1] - 9, 2.0 + 4.5 * tg)]), CY, line=False, emissive=True, round=3, bias=0.2, noise=0)

def fringe(f):
    """hair fallen over the face; the eyes show through it"""
    cv, hd = f.cv, f.hd; H = f.pal('hair')
    for pts in ([(0.6, -10.2), (8.6, -9.0), (10.4, -4.4), (8.6, -4.0), (7.4, -5.4), (5.2, -3.6), (3.4, -5.0)], [(8.4, -7.4), (10.6, -5.4), (10.8, 3.6), (9.6, 8.6), (8.8, 1.6)],
                [(-2.6, -5), (2.4, -6.6), (2.6, 4.4), (1.6, 11 + 0.6 * f.sn()), (-1.4, 8)]):
        cv.add(cv.um([[hd(*p) for p in pts]]), H, round=3, bias=-0.04, frame=f.HF, noise=0.05)
    if not _lit(f): cv.add(cv.um([[hd(4.4, -2.5), hd(7.9, -2.8), hd(7.9, -0.3), hd(4.4, -0.1)]]), [SKIN_R[0]], line=False)

def reader_build(cv, spec, P, ph=0.0):
    P = dict(P); sm = P.pop('smear', None)
    if sm: P['lash'] = sm[2]
    return kit.figure(cv, spec, P, ph)

def RP(**kw):
    d = dict(hip=(0, -42), lean=4, footF=(14, F), footB=(-15, F), head=4, grip=(23, -37), wang=20, lead=None, off=(13, -45), sway=0.0, ctip=(25, -3), cbow=(0, 0), book=(16, -57), bang=-6.0, read=0.0)
    d.update(kw); return d

READER_POSES = dict(
    guard=RP(),
    wind=RP(hip=(-4, -42), lean=-8, head=2, grip=(-14, -58), wang=-150, off=(14, -44), sway=0.8, ctip=(-50, -22), cbow=(-4, 12), book=(18, -55)),
    swing=RP(hip=(3, -41), lean=10, head=-2, grip=(8, -66), wang=-70, off=(10, -40), sway=-0.5, ctip=(34, -96), cbow=(-16, -18), book=(12, -50), bang=-12),
    hit=RP(hip=(7, -39), lean=18, footF=(20, F), head=-6, grip=(28, -46), wang=10, off=(4, -40), sway=-1.0, ctip=(88, -34), cbow=(0, -5), book=(6, -54), bang=-14),
    back=RP(hip=(4, -40), lean=10, footF=(18, F), head=-2, grip=(25, -40), wang=20, off=(8, -42), sway=-0.3, ctip=(62, -4), cbow=(8, 4), book=(10, -55)),
    cast=RP(hip=(-1, -43), lean=-3, head=-12, grip=(6, -34), wang=60, off=(17, -56), sway=0.6, ctip=(10, -3), cbow=(2, 0), book=(19, -68), bang=-10, read=1.0),
    hurt=RP(hip=(-7, -40), lean=-15, footF=(10, F), footB=(-20, F), head=14, grip=(4, -46), wang=60, off=(-8, -48), sway=1.3, ctip=(22, -8), cbow=(8, 2), book=(20, -64), bang=24),
    dash=RP(hip=(6, -37), lean=24, footF=(22, F), footB=(-26, -7), head=-10, grip=(-10, -40), wang=160, off=(18, -40), sway=-1.4, ctip=(-52, -30), cbow=(0, 8), book=(26, -50), bang=-16),
    block=RP(hip=(-2, -40), lean=0, head=4, grip=(10, -38), wang=60, off=(18, -48), sway=0.1, ctip=(14, -3), cbow=(2, 0), book=(24, -50), bang=-80),
    kneel=RP(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=24, grip=(16, -8), wang=60, off=(-8, -12), sway=0.2, ctip=(40, -3), cbow=(0, 6), book=(26, -20), bang=28),
    down=RP(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=6, off=(-30, -4), ctip=(30, -3), cbow=(0, 4), lit=0.0),
    smear_swing=(0, 0, 0.6), smear_hit=(0, 0, 1.0),
)

CHAINED_READER = dict(stance='staff', poses=READER_POSES, builder=reader_build, glow='cyan',
    pal=P(armor=ROBE_G, robe=ROBE_G, cloth=ROBE_G, sleeve=ROBE_G, trim=ROBE_T, skin=SKIN_R, hair=STRAW, steel='steel', leather='leather', suit='suit', boot=ROBE_G[:5],
          wood='wood', glow='cyan', eye='cyan'),
    cape=(page_cloak, P(L=0.8, flow=0.62, teeth=8, seed=31)), hair='long', body=('robe', {}), skirt=P(pal='robe'),
    weapon=(w_chain, {}), weapon_front=True, arms='sleeve', pauldron=None, legs='feet', hand='bare', face=P(eye='cyan', glow=True, shadow=True), belt=P(pouch=False),
    mid=[waist_chains, float_book], headgear=[fringe],
    build=P(bulk=0.94, shoulders=0.95),
    canvas=dict(W=560, H=380, ox=260, gy=330, k=1.38))

# =====================================================================================
# The Bookbound Sentinel: a brute in hide and fur behind a tower shield that is a great closed book.
# Its own books are chained to its back. It strikes with the shield.
# =====================================================================================
SKIN_S = ramp('#141019', '#221b28', '#342a3a', '#4a3d4e', '#635364', '#7e6c7c')
HIDE = ramp('#121016', '#1e1b24', '#2d2934', '#403b48', '#57515e', '#716a76', '#8e8790')
ASH = ramp('#3a3440', '#5c5458', '#857a70', '#b0a288', '#d4c6a0', '#efe4c0')

def book_shield(f, z=1.3):
    """the shield: a closed book as tall as a man. A crimson cover with a gold edge and clasp, the pages along its back edge,
    cracks of light in the cover (pose keys: sang, its tilt; sat / sflat: where and how flat it lies when dropped; slam: the blow)"""
    cv, P_ = f.cv, f.P; lit = _lit(f); tg = _tg(f); ps = getattr(cv, 'ps', 1.0)
    ang = math.radians(P_.get('sang', 0.0)); fl = P_.get('sflat', 1.0)
    c = P_.get('sat') or (f.g2[0] + 2, min(f.g2[1], -(23.5 * z)))
    def sp(x, y):
        p = rot((x * z, y * z), ang); return (c[0] + p[0], c[1] + p[1] * fl)
    k = P_.get('slam', 0.0)
    if k and lit:                                                            # the blow: streaks behind it, a crescent before it
        for (y, ln, wd) in [(-17, 30, 1.5), (-6, 22, 1.1), (7, 34, 1.6), (17, 20, 1.0)]:
            cv.add(cv.um([[sp(-10, y - wd), sp(-10 - ln * k, y), sp(-10, y + wd)]]), GS, line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)
        if k > 0.9:
            n = 14; outer, inner = [], []
            for i in range(n + 1):
                t = i / n; a = math.radians(-70 + 140 * t); th = 0.08 + 0.5 * math.sin(math.pi * t) ** 1.4
                outer.append(sp(4 + math.cos(a) * 22, math.sin(a) * 30)); inner.append(sp(4 + math.cos(a) * (22 - 10 * th), math.sin(a) * (30 - 8 * th)))
            cv.add(cv.um([outer + inner[::-1]]), GS, line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)
    m = cv.um([[sp(*p) for p in [(-10, -22), (7.6, -22), (8.4, -20), (11.4, -20), (12, -16), (12, 4), (10, 14), (4.4, 22), (-10, 22)]]])
    SF = cv.fr(c, ang)
    cv.add(m, CRIM if lit else dark(CRIM, 7, 0.7), round=9, contrast=1.05, bias=-0.1, frame=SF, noise=0.12, nscale=5)
    e2 = ndi.binary_erosion(m, iterations=max(2, int(round(2 * ps))))
    e5 = ndi.binary_erosion(m, iterations=max(4, int(round(5 * ps))))
    cv.add(e5 & ~ndi.binary_erosion(e5, iterations=1), [CRIM[1]], line=False, cast=False)                  # the panel pressed into the cover
    pgs = cv.um([[sp(-10, -21), sp(-7.2, -21), sp(-7.2, 21), sp(-10, 21)]]) & m
    cv.add(m & ~e2 & ~pgs, GOLD[1:5] if lit else GOLD[:3], line=False, round=2, bias=0.0, noise=0.1, nscale=3)   # the gold edge
    cv.add(pgs, PARCH[2:] if lit else PARCH[:5], line=False, round=3, bias=0.05, noise=0, frame=SF, tex=lambda u, v: 0.16 * np.sin(v * 2.4 / ps), cast=False)
    cv.add(cv.um([[sp(-7.2, -0.8), sp(12, -0.8), sp(12, 0.8), sp(-7.2, 0.8)]]) & m, [GOLD[2] if lit else GOLD[1]], line=False, cast=False)        # the clasp
    cv.add(cv.um([[sp(-7.4, -2.2), sp(-4.6, -2.2), sp(-4.6, 2.2), sp(-7.4, 2.2)]]) & m, GOLD[1:5], line=False, round=2, noise=0, cast=False)
    cr = [[sp(1.6, -12.4), sp(5.6, -12.4), sp(5.6, -11.6), sp(1.6, -11.6)], [sp(1.8, -12.2), sp(2.6, -12.4), sp(5.2, -5.4), sp(4.4, -5.2)],
          [sp(5.0, 6.2), sp(5.8, 6.4), sp(3.4, 13.4), sp(2.6, 13.2)]]
    if tg > 0.2: cr += [[sp(-3.4, -17), sp(-2.6, -17.2), sp(-0.4, -10), sp(-1.2, -9.8)], [sp(-2.6, 4.4), sp(-1.8, 4.2), sp(0.6, 10.4), sp(-0.2, 10.6)], [sp(6, -4), sp(9.6, -5.2), sp(9.8, -4.4), sp(6.2, -3.2)]]
    crm = cv.um(cr) & e2
    if lit: cv.add(crm, CY, line=False, emissive=True, noise=0)
    else: cv.add(crm, [CRIM[0]], line=False, cast=False)
    f.points['tip'] = sp(13, 0)

def back_books(f):
    """three books chained at the small of its back"""
    cv, tor, bk = f.cv, f.tor, f.bk
    if f.P.get('bust'): return
    for i, cvr in enumerate([CRIM, INDIGO, PLUM]):
        book(cv, tor(-11.5 * bk - [0, 1.4, 0.4][i], -12.5 + i * 5.3), f.la + 0.02 * f.sn(i), 7.6, 2.5, cvr, pages=1, dim=not _lit(f))

def heavy_brow(f):
    """a heavy brow and jaw: the face is mostly shadow, one lit eye"""
    cv, hd = f.cv, f.hd
    cv.add(cv.um([[hd(2.6, -5.2), hd(8.6, -5.8), hd(8.8, -3.4), hd(2.8, -2.9)]]), [SKIN_S[1]], line=False, cast=False)
    if not _lit(f): cv.add(cv.um([[hd(4.4, -2.5), hd(7.9, -2.8), hd(7.9, -0.3), hd(4.4, -0.1)]]), [SKIN_S[0]], line=False)

def sent_build(S):
    g = giant(S)
    def build(cv, spec, P, ph=0.0):
        P = dict(P); sm = P.pop('smear', None)
        if sm: P['slam'] = sm[2]
        return g(cv, spec, P, ph)
    return build

_S = stances.SHIELD
def _sp(name, **kw): return dict(_S[name], wang=100, **kw)
SENT_POSES = dict(_S,
    guard=_sp('guard', off=(19, -37), grip=(-13, -30)),
    wind=_sp('wind', hip=(-6, -40), lean=-7, off=(5, -42), grip=(-18, -36), sang=-8.0),
    swing=_sp('swing', hip=(6, -38), lean=18, off=(26, -42), grip=(-14, -32), sang=8.0),
    hit=_sp('hit', hip=(12, -35), lean=28, off=(40, -40), grip=(-16, -30), sang=14.0),
    back=_sp('back', off=(28, -38), grip=(-12, -30), sang=6.0),
    cast=_sp('cast', off=(17, -50), grip=(-12, -36), sang=0.0),
    hurt=_sp('hurt', off=(10, -42), grip=(-18, -38), sang=-14.0),
    dash=_sp('dash', off=(32, -38), grip=(-18, -28), sang=12.0),
    block=_sp('block', hip=(-2, -32), lean=14, off=(24, -30), grip=(-8, -28), sang=0.0),
    kneel=_sp('kneel', off=(20, -26), grip=(-12, -10), sang=16.0),
    down=dict(_S['down'], lit=0.0, sat=(38, -5.2), sang=90.0, sflat=0.3),
    smear_swing=(0, 0, 0.6), smear_hit=(0, 0, 1.0),
)

BOOKBOUND_SENTINEL = dict(stance='shield', poses=SENT_POSES, builder=sent_build(1.12), glow='cyan',
    pal=P(armor=HIDE, cloth=HIDE, legs=HIDE, boot=HIDE[:6], sleeve=HIDE, trim=R['steel'], skin=SKIN_S, hair=STRAW, beard=SKIN_S[:5], steel='steel', leather='leather', suit='suit',
          fur=ASH, wood='wood', glow='cyan', eye='cyan'),
    hair='short', body=('leather', {}), flaps=P(pal='armor', L=1.5), weapon=None, collar=('fur', P(pal='fur', size=1.4)),
    arms='bare', pauldron=None, legs='boots', hand='bare', face=P(eye='cyan', glow=True, beard='beard'), belt=P(pouch=False),
    behind=[back_books], mid=[lambda f: chest_chain(f, CHAINS), book_shield], headgear=[heavy_brow],
    build=P(bulk=1.32, shoulders=1.3, head=1.25, torso=29),
    canvas=dict(W=560, H=380, ox=250, gy=330, k=1.38), body_box=dict(top=150, w=84, cx=4, cy=84))

# =====================================================================================
# The Ink Hound: a beast poured out of ink. Great forelegs, a hunched back, a low head with one
# sign of light where its eyes should be. It drips, and trails threads of itself.
# =====================================================================================
INK = ramp('#06040c', '#0d0919', '#161029', '#21193c', '#2e2452', '#3f336a', '#544688', '#6e60a6')
INK_FAR = dark(INK, 8, 0.7)
FANG = ramp('#3a3260', '#6a62a0', '#a8a2d8', '#e0dcff')

def ink_hound(cv, spec, P, ph=0.0):
    """pose keys: hip (the middle of the shoulders), tilt (degrees; positive: nose down), fN / fF (fore paws, near and far), hN / hF (hind paws),
    head (its shift), hang (its angle), jaw (0 shut .. 1 wide), sq (1: whole; less: sagging flat), pud (the pool under it), mote (ink and light rising), lit"""
    o = _Pts(); sn = lambda q=0.0: math.sin(ph + q)
    S = P['hip']; tilt = math.radians(P.get('tilt', 0.0)); lit = P.get('lit', 1.0) > 0.3; w = P.get('sway', 0.0); sq = P.get('sq', 1.0)
    tg = max(0.0, min(1.0, (P.get('glow', 115) - 115) / 120.0))
    def bp(x, y): return _add(S, rot((x, y * sq), tilt))
    BF = cv.fr(S, tilt)
    def fl(p): return (p[0], min(p[1], -1.2))

    pud = P.get('pud', 0.0)
    if pud > 0.05:
        cx = S[0] - 12; rx = 64 * pud
        pts = [(cx + math.cos(a) * rx * (1 + 0.1 * math.sin(3 * a + 1)), -2.0 + math.sin(a) * 2.6) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
        cv.add(cv.um([pts]), INK_FAR, round=2, bias=0.1, noise=0.05)

    def leg(J, ft, l1, l2, r, bend, far, claws=1.0):
        C = INK_FAR if far else INK
        ft = reach(J, ft, l1 + l2 - 0.5); k = ik(J, ft, l1, l2, bend)
        a1 = math.atan2(k[1] - J[1], k[0] - J[0]); a2 = math.atan2(ft[1] - k[1], ft[0] - k[0])
        cv.add(cv.ulimb(J, k, r, r * 0.78), C, round=5, bias=-0.06, noise=0.12, nscale=3.5, frame=cv.fr(J, a1))
        cv.add(cv.ulimb(k, ft, r * 0.74, r * 0.96), C, round=5, bias=-0.02, noise=0.12, nscale=3.5, frame=cv.fr(k, a2))
        cv.add(cv.um(circles=[(k[0], k[1], r * 0.86)]), C, round=4, bias=0.06, noise=0.08)                         # the knot of the joint
        ground = ft[1] > -8
        pa = 0.0 if ground else a2 - 0.5
        def pw(x, y): return fl(rot((x, y), pa, ft))
        paw = cv.um([spline([pw(-r * 0.95, -3.2), pw(-1, -r * 0.82), pw(r * 0.9, -3.6), pw(r * 1.35, 0.4), pw(r * 1.2, 3.0), pw(-r * 0.9, 3.0), pw(-r * 1.1, 0)], 5)])
        cv.add(paw, C, round=4, bias=0.02, noise=0.1, nscale=3)
        cl = 6.2 * claws
        for i in range(3):
            x0 = r * (0.3 + 0.42 * i); y0 = -1.0 + 0.9 * i
            if ground: tri = [pw(x0, y0 - 0.6), pw(x0 + cl, min(2.6, y0 + 2.4)), pw(x0 - 0.6, y0 + 1.9)]
            else: tri = [pw(x0, y0 - 1.6), pw(x0 + cl * 1.2, y0 + 1.6), pw(x0 - 0.8, y0 + 1.4)]
            cv.add(cv.um([tri]), dark(FANG, 4, 0.7) if far else FANG, round=2, bias=0.1, noise=0)
        return ft, k

    hq = bp(-44, 10)
    JN, JF = bp(4, 8), bp(11, 6); HN, HF = _add(hq, (1, 3 * sq)), _add(hq, (7, 2 * sq))
    leg(HF, P['hF'], 19, 19, 6.6, -1, True, 0.8)
    leg(JF, P['fF'], 23, 22, 8.2, 1, True)

    # threads of itself, trailing from the back
    if lit and sq > 0.8:
        for i, (bx, by, L, o_) in enumerate([(-12, -17, 1.0, 0.3), (-27, -11, 0.85, 1.5), (-40, -3, 0.7, 2.6), (-20, -15, 0.6, 3.9)]):
            r0 = bp(bx, by)
            cs = [r0, (r0[0] - 9 * L + w * 3, r0[1] - 13 * L + 1.2 * sn(o_)), (r0[0] - 22 * L + w * 6, r0[1] - 17 * L + 2.4 * sn(o_ + 0.9)),
                  (r0[0] - 33 * L + w * 9, r0[1] - 8 * L + 3.4 * sn(o_ + 1.8)), (r0[0] - 38 * L + w * 10, r0[1] + 4 * L + 3.8 * sn(o_ + 2.6))]
            cv.add(cv.um([ribbon(cs, [1.9, 1.5, 1.1, 0.8, 0.25])]), INK[:6], round=2, bias=0.04, noise=0)

    # the body: haunch, a sloping back, the great hump of the shoulders
    cv.add(cv.um([ribbon([bp(-2, -1), bp(-22, 3), bp(-40, 9), bp(-52, 12)], [18 * sq, 14 * sq, 11.5 * sq, 6 * sq], 7)]), INK, round=9, contrast=1.05, bias=-0.1, frame=BF, noise=0.12, nscale=4)
    cv.add(cv.um(circles=[(hq[0], hq[1], 12.5 * sq)]), INK, round=8, bias=-0.06, frame=BF, noise=0.12, nscale=4)
    hump = cv.um([spline([bp(-20, -9), bp(-9, -20), bp(6, -22), bp(18, -13), bp(23, 2), bp(15, 16), bp(-2, 19), bp(-17, 13), bp(-24, 1)], 6)])
    cv.add(hump, INK, round=11, contrast=1.15, bias=-0.04, frame=BF, noise=0.14, nscale=4.5)
    for (x0, y0, x1, y1, x2, y2) in [(-15, -11, -4, -17, 8, -15), (-18, -2, -5, -8, 9, -6)]:                      # plates of harder ink over the shoulders
        cv.add(cv.um([ribbon([bp(x0, y0), bp(x1, y1), bp(x2, y2)], [1.2, 2.4, 1.0])]) & hump, [INK[5], INK[6]], line=False, cast=False, noise=0.2, nscale=2)

    leg(HN, P['hN'], 19, 19, 7.4, -1, False, 0.8)

    # the head, low and forward
    hx, hy = P.get('head', (0, 0)); ha = tilt + math.radians(P.get('hang', 14.0))
    HC = _add(bp(25, 5), (hx, hy)); HC = (HC[0], min(HC[1], -9.5))
    def hp(x, y): return _add(HC, rot((x, y), ha))
    cv.add(cv.ulimb(bp(12, 0), HC, 14 * sq, 9.5), INK, round=7, bias=-0.1, noise=0.12, nscale=4)
    jaw = P.get('jaw', 0.0); ja = math.radians(42 * jaw); hg = (-3.0, 5.0)
    def jp(x, y):
        p = rot((x - hg[0], y - hg[1]), ja); return hp(hg[0] + p[0], hg[1] + p[1])
    if jaw > 0.12:
        cv.add(cv.um([[hp(-3, 4), hp(16, 3.6), jp(15, 7), jp(-3, 8)]]), [VOIDC], line=False)
        if lit: cv.add(cv.um(circles=[(*_lerp(hp(3, 5), jp(3, 7), 0.5), 1.2 + 2.6 * jaw)]), CY, line=False, emissive=True, noise=0)
    lower = cv.um([spline([jp(-6, 4.6), jp(4, 5.6), jp(13.6, 5.4), jp(16.4, 7.2), jp(12, 10.4), jp(2, 11.6), jp(-6, 9.6)], 5)])
    cv.add(lower, INK, round=4, bias=-0.12, noise=0.1)
    if jaw > 0.12:
        for x in (5.6, 9.2, 12.6): cv.add(cv.um([[jp(x, 6.0), jp(x + 1.2, 2.4), jp(x + 2.5, 6.0)]]), FANG, round=1, bias=0.2, noise=0)
    skull = cv.um([spline([hp(-12, -3), hp(-7, -11), hp(3, -13.4), hp(12, -10), hp(18, -2.4), hp(17.4, 3.8), hp(8, 6), hp(-4, 6.6), hp(-11, 3.6)], 6)])
    cv.add(skull, INK, round=8, contrast=1.2, bias=0.02, frame=cv.fr(HC, ha), noise=0.1, nscale=4)
    cv.add(cv.um([ribbon([hp(-9, -8.6), hp(2, -12), hp(12, -8.6), hp(17, -2)], [1.4, 2.4, 1.8, 0.8])]) & skull, [INK[5], INK[6]], line=False, cast=False, noise=0.2, nscale=2)   # the brow ridge
    for (x, ln) in ((9.0, 4.4), (12.4, 3.6), (15.2, 2.8)):
        cv.add(cv.um([[hp(x, 4.2), hp(x + 1.2, 4.2 + ln * (0.45 + 0.55 * min(1.0, jaw * 3))), hp(x + 2.5, 4.0)]]), FANG, round=1, bias=0.2, noise=0)
    # the sign where its eyes should be: an upright stroke, a short bar across it
    e = 1.0 + 0.35 * tg
    sign = cv.um([[hp(5.4, -3 - 5.6 * e), hp(6.6, -3 - 5.6 * e), hp(6.9, -3 + 5.4 * e), hp(5.7, -3 + 5.4 * e)], [hp(6 - 3.6 * e, -3.5), hp(6 + 3.6 * e, -3.2), hp(6 + 3.6 * e, -2.2), hp(6 - 3.6 * e, -2.5)]]) & skull
    dots = cv.um(circles=[(*hp(9.6, -6.6), 0.7), (*hp(2.6, 0.6), 0.7)]) & skull
    if lit: cv.add(sign | dots, CY, line=False, emissive=True, noise=0)
    else: cv.add(sign, [INK[0]], line=False, cast=False)

    ft, el = leg(JN, P['fN'], 23, 22, 9.4, 1, False)

    # it drips
    if sq > 0.5:
        for i, (p, ln) in enumerate([(bp(-22, 15), 9), (bp(-34, 15), 6), (bp(-8, 18), 11), (bp(4, 18), 7), (hp(2, 10), 6), (_lerp(JN, el, 0.6), 8), (_add(hq, (-6, 10)), 7), (bp(-46, 14), 5)]):
            l2 = ln * (0.65 + 0.35 * sn(i * 1.9)); p0 = fl(p); p1 = fl((p[0] - w * 1.5, p[1] + l2))
            if p1[1] - p0[1] > 2.4:
                cv.add(cv.ulimb(p0, p1, 1.0, 0.45), INK[:6], round=1, bias=0.0, noise=0, cast=False)
                cv.add(cv.um(circles=[(p1[0], p1[1], 0.9)]), INK[:6], round=1, bias=0.1, noise=0, cast=False)

    # the rake of the fore paw: three trails about the shoulder
    sm = P.get('smear')
    if sm and lit:
        a0, a1, k = math.radians(sm[0]), math.radians(sm[1]), sm[2]
        for j, r in enumerate((54, 47, 40)):
            n = 16; outer, inner = [], []
            for i in range(n + 1):
                t = i / n; a = a0 + (a1 - a0) * t; th = (0.03 + 0.5 * t ** 2.0) * k * (1.0 - 0.18 * j)
                outer.append((JN[0] + math.cos(a) * r, JN[1] + math.sin(a) * r)); inner.append((JN[0] + math.cos(a) * (r - 5.4 * th), JN[1] + math.sin(a) * (r - 5.4 * th)))
            cv.add(cv.um([outer + inner[::-1]]), GS, line=False, emissive=True, round=3, bias=0.12, noise=0.16, nscale=5, dither=0.2, cast=False)

    mote = P.get('mote', 0.0)
    if mote > 0.05 and lit:                                                  # the howl: ink and light go up from it
        n = int(mote * (5 + 12 * tg)); c0 = hp(14, 4)
        for j in range(n):
            t = ((ph / (2 * math.pi)) * 0.8 + j * 0.381) % 1.0; th = j * 2.399
            p = (c0[0] + 6 + math.cos(th) * (6 + 20 * t) + 10 * t, c0[1] - 6 - 44 * t + math.sin(th) * 5)
            r = (0.8 + 0.5 * (j % 3)) * min(1.0, 4 * (1 - t)) * (1 + 0.6 * tg)
            if r > 0.45:
                if j % 3 == 0: cv.add(cv.um(circles=[(p[0], p[1], r * 1.2)]), INK[:6], round=1, bias=0.1, noise=0, cast=False)
                else: cv.add(cv.um(circles=[(p[0], p[1], r)]), CY, line=False, emissive=True, noise=0)
        cv.add(cv.um(circles=[(*_lerp(hp(6, 5), jp(6, 7), 0.5), 2.0 + 4.0 * tg)]), CY, line=False, emissive=True, round=3, bias=0.2, noise=0)

    cv.glowc = GLOWC['cyan']; cv.glowa = P.get('glow', 115) if lit else 0
    o.points = dict(tip=hp(18, 3) if not sm else ft, hand=ft, head=HC, chest=bp(2, 0), eye=hp(6, -3))
    return o

def HP(**kw):
    d = dict(hip=(8, -50), grip=(0, 0), tilt=3.0, fN=(22, -3.5), fF=(36, -3.5), hN=(-40, -3.5), hF=(-26, -3.5), head=(0, 0), hang=14.0, jaw=0.06, lit=1.0, sway=0.0, sq=1.0, pud=0.0, mote=0.0)
    d.update(kw); return d

HOUND_POSES = dict(
    guard=HP(),
    wind=HP(hip=(-2, -45), tilt=-9, fN=(8, -24), fF=(26, -3.5), hN=(-46, -3.5), hF=(-34, -3.5), head=(-2, -2), hang=6, jaw=0.15, sway=0.8),
    swing=HP(hip=(12, -53), tilt=-5, fN=(42, -52), fF=(40, -3.5), hN=(-36, -3.5), hF=(-22, -3.5), head=(2, -2), hang=2, jaw=0.75, sway=-0.6),
    hit=HP(hip=(22, -45), tilt=12, fN=(54, -5), fF=(46, -3.5), hN=(-30, -3.5), hF=(-14, -3.5), head=(4, 2), hang=4, jaw=1.0, sway=-1.2),
    back=HP(hip=(16, -47), tilt=8, fN=(42, -3.5), fF=(46, -3.5), hN=(-32, -3.5), hF=(-18, -3.5), head=(2, 1), hang=10, jaw=0.4, sway=-0.4),
    cast=HP(hip=(2, -52), tilt=-16, fN=(22, -3.5), fF=(34, -3.5), hN=(-44, -3.5), hF=(-30, -3.5), head=(-5, -9), hang=-50, jaw=1.0, mote=1.0, sway=0.5),
    hurt=HP(hip=(-6, -47), tilt=-15, fN=(12, -16), fF=(26, -3.5), hN=(-50, -3.5), hF=(-38, -3.5), head=(-5, -3), hang=-22, jaw=0.55, sway=1.3),
    dash=HP(hip=(20, -40), tilt=6, fN=(62, -12), fF=(54, -6), hN=(-42, -8), hF=(-50, -13), head=(4, 0), hang=0, jaw=0.6, sway=-1.6),
    block=HP(hip=(2, -37), tilt=10, fN=(28, -3.5), fF=(42, -3.5), hN=(-44, -3.5), hF=(-30, -3.5), head=(0, 3), hang=26, jaw=0.0, sway=0.1),
    kneel=HP(hip=(6, -31), tilt=22, fN=(36, -3.5), fF=(44, -3.5), hN=(-44, -3.5), hF=(-30, -3.5), head=(2, 6), hang=24, jaw=0.3, sq=0.92, pud=0.45, sway=0.3),
    down=HP(hip=(0, -14), tilt=3, fN=(44, -3), fF=(50, -3), hN=(-68, -3), hF=(-58, -3), head=(6, 0), hang=8, jaw=0.2, sq=0.56, pud=1.0, lit=0.0),
    smear_swing=(-160, -70, 0.7), smear_hit=(-85, 25, 1.0),
)

def hound_portrait(spec, k, W, H):
    kk = 2.5; cv = Cv(W, H); cv.ps = kk / 1.38
    cv.frame(W * 0.5 - 30 * kk, H * 0.5 + 44 * kk, kk)
    f = ink_hound(cv, spec, dict(HOUND_POSES['guard'], jaw=0.35, glow=150), 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

INK_HOUND = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=ink_hound, poses=HOUND_POSES, portrait=hound_portrait, bob=0.9, fps=8,
                 canvas=dict(W=560, H=330, ox=270, gy=290, k=1.38), body_box=dict(top=100, w=130, cx=0, cy=58))

CAST = dict(archivist=ARCHIVIST, page_wraith=PAGE_WRAITH, ink_hound=INK_HOUND, chained_reader=CHAINED_READER, bookbound_sentinel=BOOKBOUND_SENTINEL)
