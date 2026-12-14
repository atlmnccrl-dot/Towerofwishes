# The Drowned Ruins: a flooded temple, teal water, barnacled stone. Its foes, all lit cyan.
#   drowned_sentry (a waterlogged temple guard, a rusted halberd) · tide_leech (a fat eel-leech, a ring mouth)
#   bell_diver (boss: a bronze diving suit, a ship's anchor on a chain) · tide_mother (boss: a siren of kelp and pearl)
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw

# ---- colours of the drowned temple ---------------------------------------------------------------------
RUSTED = ramp('#0e1618', '#1a2424', '#30302a', '#4e3a2a', '#70482a', '#925f33', '#b48350', '#d2ac7c')     # iron gone to rust, teal in its shadows
VERDI = ramp('#0a2226', '#0f3a3c', '#175a56', '#27806e', '#4ea88a', '#86cfae', '#c4f0d2')                # verdigris on old bronze
PITTED = ramp('#15161e', '#272932', '#434449', '#665f5a', '#8b8274', '#b2ab98', '#d8d6c6')               # pitted blade steel
RUSTSPOT = ramp('#3c1c12', '#5e2c16', '#84421c', '#a85e28')
DROWNED = ramp('#07161c', '#0c2630', '#123a44', '#1b5258', '#2a6e6e', '#47908a', '#74b4a4')              # faded temple cloth
KELP = ramp('#0a1410', '#13221a', '#1f3422', '#30482a', '#4a6030', '#6c7c3a', '#96a04e', '#c4c274')      # olive kelp, amber where the light takes it
KELPDEEP = ramp('#06100f', '#0b1c1a', '#122c26', '#1c4032', '#2c563c', '#447048', '#668c56')             # the kelp of the far side
BARN = ramp('#3a3a48', '#5e5c66', '#888480', '#b0aa9a', '#d4ceb8', '#f0ecd8')                            # barnacle shell
WATER = ramp('#0a2e3a', '#11505c', '#1c7a84', '#3aa6aa', '#7ed0cc', '#d2f4ee')
BONE = [(232, 230, 214), (250, 250, 240)]
GL = R['cyan']
GLDIM = [(20, 62, 74), (30, 92, 106)]                                                                    # a light that has gone out
SMEAR = [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]

# ---- shared helpers --------------------------------------------------------------------------------------
class _Body:
    def __init__(s): s.points = {}

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1e-6
    return (dx / d, dy / d), d

def hang(f, o, dx, dy):
    """a point of something that hangs from o: straight down while the body stands, laid along the body when it lies"""
    t = max(0.0, min(1.0, (abs(f.la) - 0.8) / 0.5))
    x, y = rot((dx, dy), f.la * t)
    return (o[0] + x, min(o[1] + y, -1.0))

def spine(cs, ws, n=6):
    """a centre line through cs with its normals and half-widths (the +normal side is the belly of a body that faces right)"""
    C = spline(cs, n, closed=False); m = len(C)
    W = np.interp(np.linspace(0, len(ws) - 1, m), range(len(ws)), ws); N = []
    for i in range(m):
        x0, y0 = C[max(0, i - 1)]; x1, y1 = C[min(m - 1, i + 1)]
        a = math.atan2(y1 - y0, x1 - x0); N.append((-math.sin(a), math.cos(a)))
    return C, N, W

def offs(C, N, W, k):
    return [(c[0] + n[0] * w * k, c[1] + n[1] * w * k) for c, n, w in zip(C, N, W)]

def blotch(cv, m, fr, scale, thr, seed=3):
    """the part of a mask where a noise that rides the part's frame runs high: rust, verdigris, wear"""
    ys, xs = np.where(m)
    if not len(ys): return m
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    (ox, oy), a = fr; c, s = math.cos(-a), math.sin(-a); z = scale * getattr(cv, 'ps', 1.0)
    u = ((xx - ox) * c - (yy - oy) * s) / z; v = ((xx - ox) * s + (yy - oy) * c) / z
    out = np.zeros_like(m); out[y0:y1, x0:x1] = (vnoise(u, v, seed) + 0.5 * vnoise(u * 2.1, v * 2.1, seed + 5)) > thr
    return out & m

def barnacles(cv, pts, clip=None):
    """little volcano shells: a squat grey cone, its mouth open at the top"""
    for (x, y, r) in pts:
        m = cv.um([[(x - r, y + r * 0.7), (x - r * 0.5, y - r * 0.65), (x + r * 0.5, y - r * 0.65), (x + r, y + r * 0.7)]])
        if clip is not None: m = m & clip
        cv.add(m, BARN[1:5], round=2, bias=0.0, noise=0)
        cv.add(cv.um([[(x - r * 0.5, y - r * 0.65), (x + r * 0.5, y - r * 0.65), (x + r * 0.28, y - r * 0.05), (x - r * 0.28, y - r * 0.05)]]) & m, [(20, 26, 34)], line=False)

def ellipse(c, rx, ry, a=0.0, n=22):
    return [rot((math.cos(2 * math.pi * i / n) * rx, math.sin(2 * math.pi * i / n) * ry), a, c) for i in range(n)]

def rows_below(cv, y):
    """every pixel row from unit height y down (the near half of something that lies on the water)"""
    m = np.zeros((cv.H, cv.W), bool); m[max(0, int(round(cv.T((0, y))[1]))):] = True
    return m

def ripple(cv, c, rx, ry, col, th=1.1, gaps=()):
    """a ring on the water about c; gaps are (a0, a1) in turns that stay open"""
    m = cv.um([ellipse(c, rx, ry)]) & ~cv.um([ellipse(c, rx - th * 1.5, ry - th)])
    for (a0, a1) in gaps:
        wedge = [c] + [(c[0] + math.cos(2 * math.pi * (a0 + (a1 - a0) * i / 6)) * rx * 2, c[1] + math.sin(2 * math.pi * (a0 + (a1 - a0) * i / 6)) * rx * 2) for i in range(7)]
        m = m & ~cv.um([wedge])
    return m

def arc_trail(cv, o, r, a0, a1, k=1.0, n=18):
    """a swing's trail about o from angle a0 to a1 (degrees), thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((o[0] + math.cos(a) * r, o[1] + math.sin(a) * r)); inner.append((o[0] + math.cos(a) * (r - r * 0.36 * th), o[1] + math.sin(a) * (r - r * 0.36 * th)))
    cv.add(cv.um([outer + inner[::-1]]), SMEAR, line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(o, 0), dither=0.2, cast=False)

# =====================================================================================
# Drowned Sentry: a temple guard that never left its post. Rusted plate, a finned helm,
# weed where a beard would be, barnacles on the shoulder, a halberd
# =====================================================================================
def w_halberd(f, glow=True):
    """a long halberd: an axe blade under the point, a hook behind it; the cutting edge still holds a cold light"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-30), wp(80), 1.25, 1.2), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-28, -6, 18, 44): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.6), 1.9, 1.9), f.pal('trim'), round=2, bias=-0.04, noise=0)
    cv.add(cv.um([[wp(-30, -1.9), wp(-38, 0), wp(-30, 1.9)]]), f.pal('trim'), round=2, noise=0)                              # the butt spike
    cv.add(cv.ulimb(wp(62), wp(80), 1.9, 1.7), f.pal('steel'), round=2, bias=-0.08, noise=0.05)                              # the socket
    hook = cv.um([spline([wp(70, -1.4), wp(73, -8.6), wp(68, -14.6), wp(76.5, -13.2), wp(81, -5.6), wp(80, -1.4)], 5)])
    spike = cv.um([spline([wp(79, -2.3), wp(90, -3.3), wp(107, 0), wp(90, 3.3), wp(79, 2.3)], 5)])
    axe = cv.um([spline([wp(66, 1.2), wp(67.5, 8), wp(63.5, 18.6), wp(72, 21.6), wp(81, 20.4), wp(88.6, 15), wp(91, 7.6), wp(86, 6.4), wp(82, 1.2)], 6)])
    axe &= ~cv.um(circles=[(*wp(70.4, 22.4), 1.9), (*wp(84.8, 19.4), 1.5)])                                                    # notches in the edge
    cv.add(hook, f.pal('steel'), round=3, bias=-0.1, frame=f.WF, noise=0.08)
    cv.add(spike, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.06)
    cv.add(axe, f.pal('steel'), round=6, contrast=1.2, bias=-0.12, frame=f.WF, noise=0.1, tex=lambda uu, vv: -0.02 * vv)
    for m, thr, sd in ((axe, 0.1, 4), (spike, 0.2, 9), (hook, 0.16, 2)):
        cv.add(blotch(cv, ndi.binary_erosion(m), f.WF, 3.2, thr, sd), RUSTSPOT, line=False, cast=False, round=3, bias=-0.04, noise=0.1, nscale=2)
    if glow:
        core = cv.um([spline([wp(60, -4), wp(66, 6), wp(62.6, 16.4), wp(72, 19.2), wp(80.4, 18), wp(86.6, 13.4), wp(89, 2), wp(84, -4)], 6)])
        cv.add(axe & ~core, f.pal('glow') if not f.P.get('dead') else GLDIM, line=False, round=2, emissive=not f.P.get('dead'), bias=0.15, noise=0)
    cv.add(cv.um(circles=[(*wp(72, 0.4), 1.4), (*wp(77.6, 0.4), 1.4)]), f.pal('trim'), line=False, bias=0.1, noise=0)
    # weed caught under the head
    t0 = wp(64, 1.0)
    for i, (dx, ln, o) in enumerate([(-1.5, 12, 0.3), (1.6, 8, 1.5)]):
        cs = [t0, (t0[0] + dx * 0.5 - f.w * 1.5, min(t0[1] + ln * 0.5, -1.4)), (t0[0] + dx - f.w * 3 + 0.9 * f.sn(o), min(t0[1] + ln, -1.0))]
        cv.add(cv.um([ribbon(cs, [1.1, 1.4, 0.3])]), KELP if i else KELPDEEP, round=2, bias=0.0, noise=0)
    f.points['tip'] = wp(105, 0); f.reach = 106

def weed_back(f):
    """long weed that trails from the shoulders and the back of the helm"""
    cv, N, w = f.cv, f.neck, f.w
    for i, (x0, ln, wd, o) in enumerate([(-9, 44, 2.3, 0.2), (-5.5, 54, 2.7, 1.3), (-2, 38, 2.0, 2.4), (-11.5, 30, 1.8, 3.3)]):
        r0 = (N[0] + x0, N[1] + 2 + abs(i - 1) * 0.6)
        cs = [r0, hang(f, r0, -3 - i * 0.6 - w * 2, ln * 0.35), hang(f, r0, -5 - i - w * 4.5 + 1.2 * f.sn(o), ln * 0.7), hang(f, r0, -4 - i * 1.4 - w * 7 + 2.4 * f.sn(o + 0.9), ln)]
        cv.add(cv.um([ribbon(cs, [wd * 0.7, wd, wd * 0.9, 0.3])]), KELPDEEP if i % 2 else dark(KELP, 7, 0.82), round=2, bias=-0.06, noise=0.05,
               folds=[(math.radians(8), 0.9, 0.1, i * 1.7)], frame=cv.fr(r0, 0))

def sentry_helm(f):
    """a closed temple helm: a tall fin crest, a lit eye slit, breaths, weed hanging from the chin like a beard"""
    cv, hd, w = f.cv, f.hd, f.w; A = f.pal('armor'); T = f.pal('trim'); dead = f.P.get('dead', 0) > 0.5
    # the weed beard, behind the helm's jaw
    for i, (x0, ln, wd, o) in enumerate([(2.0, 13, 1.5, 0.5), (4.8, 17, 1.8, 1.6), (7.4, 14, 1.6, 2.6), (9.4, 9, 1.2, 3.5)]):
        r0 = hd(x0, 8.6)
        cs = [r0, hang(f, r0, -0.6 - w * 1.5, ln * 0.5), hang(f, r0, -1.6 - w * 3.2 + 1.0 * f.sn(o), ln)]
        cv.add(cv.um([ribbon(cs, [wd * 0.8, wd, 0.3])]), KELP if i % 2 else KELPDEEP, round=2, bias=-0.02, noise=0.04)
    # the crest: fin rays with a torn web between them
    rays = [((-8.6, -11.2), (-13.8, -18.6)), ((-5.4, -13.0), (-7.6, -23.2)), ((-1.6, -13.8), (-0.6, -25.0)), ((2.4, -13.2), (5.6, -21.6)), ((5.6, -11.6), (10.4, -16.4))]
    web = [hd(-9.4, -10.6)]
    for i, (b, t) in enumerate(rays):
        web.append(hd(*t))
        if i < len(rays) - 1:
            t2 = rays[i + 1][1]; web.append(hd((t[0] + t2[0]) / 2 + 0.2, (t[1] + t2[1]) / 2 + 3.6 + 0.8 * (i % 2)))
    web.append(hd(6.6, -10.6))
    cv.add(cv.um([web]), VERDI[:5], round=3, bias=-0.08, frame=f.HF, noise=0.1, nscale=2.4)
    for (b, t) in rays: cv.add(cv.um([ribbon([hd(*b), hd(*t)], [1.0, 0.45])]), [T[4], T[5]], line=False, bias=0.0, noise=0)
    m = cv.um([spline([hd(10.2, -6), hd(7.2, -12.4), hd(-1, -14.6), hd(-9.2, -12.4), hd(-12.6, -4.6), hd(-13.6, 4.4), hd(-11.4, 8.4), hd(-6.4, 7.6), hd(-2.4, 9.8), hd(3, 10.8),
                       hd(8.6, 9.8), hd(11.2, 4.6), hd(11.4, -1)], 6)])
    cv.add(m, A, round=8, contrast=1.15, bias=-0.08, frame=f.HF, noise=0.1, nscale=3.2)
    cv.add(blotch(cv, ndi.binary_erosion(m, iterations=2), f.HF, 4.0, 0.1, 6), VERDI[1:5], line=False, cast=False, round=4, bias=-0.06, noise=0.08, nscale=2.5)
    cv.add(cv.um([[hd(-13.4, -5.6), hd(11.4, -6.4), hd(11.4, -4.6), hd(-13.4, -3.8)]]) & m, T, line=False, round=2, bias=-0.06, noise=0.05)             # the brow band
    cv.add(cv.um([[hd(-10.2, -13.2), hd(7.4, -13.4), hd(8.4, -11.8), hd(-10.8, -11.4)]]), T, round=2, bias=-0.02, noise=0)                               # the crest's foot
    cv.add(cv.um([[hd(1.6, -3.1), hd(11.6, -3.5), hd(11.6, -0.4), hd(1.6, 0.0)]]) & m, [(10, 8, 18)], line=False)                                        # the slit
    if dead: cv.add(cv.um([[hd(6.0, -2.3), hd(9.4, -2.5), hd(9.4, -1.3), hd(6.0, -1.1)]]) & m, GLDIM, line=False)
    else:
        cv.add(cv.um([[hd(4.8, -2.7), hd(9.9, -3.0), hd(9.9, -0.9), hd(4.8, -0.6)]]) & m, f.pal('glow'), line=False, emissive=True)
        cv.add(cv.um([[hd(6.6, -2.4), hd(8.2, -2.5), hd(8.2, -1.3), hd(6.6, -1.2)]]) & m, [(240, 255, 255)], line=False, emissive=True)
    cv.add(cv.um([[hd(8.6, -4.6), hd(10.0, -4.6), hd(10.6, 6.0), hd(9.0, 9.4), hd(7.6, 9.6)]]) & m, T, line=False, round=2, bias=-0.1, noise=0.03)      # the nose bar
    for x in (1.6, 3.6, 5.6): cv.add(cv.um([[hd(x, 2.6), hd(x + 0.9, 2.6), hd(x + 0.9, 7.0), hd(x, 7.0)]]) & m, [A[0]], line=False)                     # breaths
    cv.add(band(m, 0, 1, 2) & m, T, line=False, round=2, bias=-0.16, noise=0.04)
    barnacles(cv, [(*hd(-7.6, -7.6), 2.3 * f.hs / 1.3), (*hd(-10.4, -4.0), 1.7 * f.hs / 1.3), (*hd(-4.4, -9.6), 1.5 * f.hs / 1.3), (*hd(-9.6, 2.6), 1.4 * f.hs / 1.3)])

def sentry_growth(f):
    """what the water has left on it: barnacles on the shoulder and the knee, weed off the pauldron"""
    cv, w = f.cv, f.w; s = f.shN; bk = f.bk
    for i, (x0, ln, o) in enumerate([(-5.4, 15, 0.8), (-2.0, 20, 2.0)]):
        r0 = (s[0] + x0 * bk, s[1] + 3.6 * bk)
        cs = [r0, hang(f, r0, -1.2 - w * 2, ln * 0.5), hang(f, r0, -2.2 - w * 4 + 1.1 * f.sn(o), ln)]
        cv.add(cv.um([ribbon(cs, [1.3, 1.6, 0.3])]), KELP if i else KELPDEEP, round=2, bias=-0.02, noise=0.04)
    barnacles(cv, [(s[0] - 2.6 * bk, s[1] - 3.4 * bk, 2.5), (s[0] + 1.6 * bk, s[1] - 5.2 * bk, 1.9), (s[0] - 5.4 * bk, s[1] - 0.6 * bk, 1.7), (s[0] + 0.6 * bk, s[1] - 1.4 * bk, 1.4)])
    k = f.knF
    barnacles(cv, [(k[0] + 2.4, k[1] + 0.6, 1.8), (k[0] + 0.2, k[1] + 3.6, 1.4)])

_SP = stances.scaled(stances.POLE, 1.07)
SENTRY_POSES = dict(_SP,
    guard=dict(_SP['guard'], lean=17, head=7, grip=(-9, -42), wang=-15),
    wind=dict(_SP['wind'], head=8),
    hurt=dict(_SP['hurt'], head=18),
    kneel=dict(_SP['kneel'], head=30, grip=(12, -31), wang=-80),
    down=dict(_SP['down'], dead=1))

DROWNED_SENTRY = dict(stance='pole', poses=SENTRY_POSES, glow='cyan',
    pal=P(armor=RUSTED, cloth=DROWNED, trim=VERDI, skin='skinpale', hair='hgrey', steel=PITTED, leather='leather', suit='suit', wood='wood', glow='cyan'),
    cape=('cloak', P(pal='cloth', L=0.72, flow=0.3, teeth=11, seed=17)), hair='bald', body=('plate', {}),
    tail=(True, P(pal='cloth', L=0.95, seed=29)), tabard=(True, P(pal='cloth', L=0.86)),
    weapon=(w_halberd, {}), arms='plate', pauldron='round', legs='greaves', face=P(eye='cyan', glow=True, shadow=True), belt=P(pouch=False),
    behind=[weed_back], headgear=[sentry_helm], front=[sentry_growth],
    build=P(bulk=1.14, shoulders=1.16, head=1.32, torso=30, thigh=24.5, shin=24.5, uarm=15.5, farm=14.5))

# =====================================================================================
# Tide Leech: a fat eel-leech reared up out of the water. A ring mouth, a frilled back,
# a pale banded belly, a line of cold lights down its flank
# =====================================================================================
LEECH = ramp('#061216', '#0b2026', '#123238', '#1b484c', '#2a6462', '#44867c', '#74ae9c')
LBELLY = ramp('#262a3a', '#414a5a', '#62707a', '#889c9e', '#b2c6c2', '#d8e8e2')
LFIN = ramp('#0a2a30', '#11444a', '#1c6468', '#2f8a86', '#56b0a2')
LIP = ramp('#1a0a1e', '#30122c', '#4c1c40', '#6c2a52', '#8e4466', '#b0667e')

def leech(cv, spec, P, ph=0.0):
    """pose keys: hip (where it leaves the water), c1, c2 (the body's bends), grip (the head), head (where the mouth points, degrees),
    mouth (0 shut, 1 wide), fat, flip (belly up), dead, dim, spit (the brine it gathers), smear ((0,..) streaks, (1,..) the bite)"""
    out = _Body(); sn = lambda o=0.0: math.sin(ph + o); w = P.get('sway', 0.0)
    dead = P.get('dead', 0) > 0.5; dim = P.get('dim', 0) > 0.5; live = 0.0 if dead else 1.0
    fat = P.get('fat', 1.0) * (1 + 0.035 * sn() * live); mouth = P.get('mouth', 0.4); flip = -1.0 if P.get('flip', 0) > 0.5 else 1.0
    B = (P['hip'][0], P['hip'][1]); G = P['grip']; c1 = P['c1']; c2 = P['c2']
    ha = math.radians(P.get('head', 0) + 4 * sn(1.6) * live); d = (math.cos(ha), math.sin(ha)); nn = (-d[1] * flip, d[0] * flip)
    c1 = (c1[0] + live * 1.5 * sn(0.3) + w * 2.0, c1[1])
    c2 = (c2[0] + live * 2.2 * sn(1.2) + w * 3.5, c2[1] + live * 0.8 * sn(2.0))
    G = (G[0] + live * 1.8 * sn(2.1) + w * 2.0, G[1] + live * 1.0 * sn(0.8))
    nk = (G[0] - d[0] * 8, G[1] - d[1] * 8)
    C, N, W = spine([B, c1, c2, nk, G], [9.6 * fat, 11.0 * fat, 9.4 * fat, 7.4 * fat, 6.8 * fat], 7)
    N = [(n[0] * flip, n[1] * flip) for n in N]
    above = ~rows_below(cv, 2.4); m = len(C)
    wc = (0.0, 0.8)                                                           # the water's centre
    if not dead: wc = (B[0], 0.8)
    rx = 17 + 1.2 * sn(0.5)
    ringA = ripple(cv, wc, rx if not dead else 36, 4.0 if not dead else 5.0, WATER, 1.0)
    ringB = ripple(cv, (wc[0] - 3, wc[1]), rx + 10 + 1.5 * sn(2.0), 6.2, WATER, 0.9, gaps=[(0.05, 0.2), (0.4, 0.55), (0.7, 0.8)])
    near = rows_below(cv, 0.8)
    cv.add(ringB & ~near, [WATER[2]], line=False, cast=False); cv.add(ringA & ~near, [WATER[3]], line=False, cast=False)
    # the tail's end, out of the water behind
    if not dead:
        t0 = (B[0] - 15, 2.0)
        cs = [t0, (t0[0] - 4, -6), (t0[0] - 9 + 2.0 * sn(1.0) - w * 2, -13 + 1.0 * sn(2.2)), (t0[0] - 16 + 3.0 * sn(1.6) - w * 4, -15 + 2.0 * sn(2.9))]
        cv.add(cv.um([ribbon(cs, [4.2, 3.6, 2.2, 0.4])]) & above, dark(LEECH, 6, 0.86), round=4, bias=-0.04, noise=0.08)
        cv.add(ripple(cv, (t0[0], 1.0), 7, 2.2, WATER, 1.0) & near, [WATER[4]], line=False, cast=False)
    # the frill down its back
    fin = []
    for i in range(3, m - 4):
        t = (i - 3) / (m - 8); fh = 5.0 * math.sin(math.pi * t) ** 0.6 * (0.45 if i % 3 == 0 else 1.0)
        fin.append((C[i][0] - N[i][0] * (W[i] + fh), C[i][1] - N[i][1] * (W[i] + fh)))
    fin += [(C[i][0] - N[i][0] * W[i] * 0.5, C[i][1] - N[i][1] * W[i] * 0.5) for i in range(m - 5, 2, -1)]
    cv.add(cv.um([fin]) & above, LFIN, round=2, bias=-0.06, noise=0.06)
    # the body
    R0 = 5.0 + 4.6 * mouth; D = (G[0] + d[0] * 2.5, G[1] + d[1] * 2.5)
    flare = [(nk[0] + nn[0] * W[-1], nk[1] + nn[1] * W[-1]), (D[0] + nn[0] * R0 * 0.96, D[1] + nn[1] * R0 * 0.96), (D[0] - nn[0] * R0 * 0.96, D[1] - nn[1] * R0 * 0.96), (nk[0] - nn[0] * W[-1], nk[1] - nn[1] * W[-1])]
    body = cv.um([offs(C, N, W, 1) + offs(C, N, W, -1)[::-1], flare], circles=[(G[0], G[1], W[-1]), (B[0], B[1], W[0])]) & above
    BF = cv.fr(B, 0)
    cv.add(body, LEECH if not dead else dark(LEECH, 7, 0.8), round=9, contrast=1.05, bias=-0.06, frame=BF, noise=0.14, nscale=3.4, seed=4)
    belly = cv.um([offs(C, N, W, 0.22) + offs(C, N, W, 1.2)[::-1]]) & body
    cv.add(belly, LBELLY if not dead else dark(LBELLY, 6, 0.8), line=False, cast=False, round=5, bias=-0.14, noise=0.05)
    bands = []
    for i in range(2, m - 4, 2):
        a, b = (C[i][0] + N[i][0] * W[i] * 0.2, C[i][1] + N[i][1] * W[i] * 0.2), (C[i][0] + N[i][0] * W[i] * 1.1, C[i][1] + N[i][1] * W[i] * 1.1)
        q, c = limb(a, b, 0.42, 0.42); bands += q
    cv.add(cv.um(bands) & belly, [LBELLY[1]], line=False, cast=False)
    spots = [(C[i][0] - N[i][0] * W[i] * 0.22, C[i][1] - N[i][1] * W[i] * 0.22, 1.25 + 0.35 * ((i // 3) % 2)) for i in range(4, m - 5, 3)]
    if dead: cv.add(cv.um(circles=spots) & body, GLDIM, line=False)
    else: cv.add(cv.um(circles=spots[::2] if dim else spots) & body, GL, line=False, emissive=True)
    # the ring mouth: a sucker turned a little towards us
    def el(ra, rb, o=0.0): return [(D[0] + d[0] * o + nn[0] * ra * math.cos(t) + d[0] * rb * math.sin(t), D[1] + d[1] * o + nn[1] * ra * math.cos(t) + d[1] * rb * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(20)]]
    cv.add(cv.um([el(R0, R0 * 0.58)]), LIP, round=3, bias=-0.02, noise=0.05)
    maw = cv.um([el(R0 * 0.74, R0 * 0.38, 0.5)])
    cv.add(maw, [(22, 10, 28)], line=False)
    if mouth > 0.3:
        teeth = []
        for i in range(9):
            t = 2 * math.pi * (i + 0.5) / 9; ca, sa = math.cos(t), math.sin(t)
            def pt(k, dt=0.0): return (D[0] + d[0] * 0.5 + nn[0] * R0 * 0.74 * k * math.cos(t + dt) + d[0] * R0 * 0.38 * k * math.sin(t + dt), D[1] + d[1] * 0.5 + nn[1] * R0 * 0.74 * k * math.cos(t + dt) + d[1] * R0 * 0.38 * k * math.sin(t + dt))
            teeth.append([pt(1.02, -0.2), pt(1.02, 0.2), pt(0.45)])
        cv.add(cv.um(teeth), BONE, line=False, cast=False)
    if not dead:
        k = 0.2 if dim else 0.34
        cv.add(cv.um([el(R0 * k, R0 * k * 0.55, 0.5)]) & maw, GL, line=False, emissive=True)
    # eye spots behind the lip
    eyes = [(G[0] - d[0] * (1.5 + 3.4 * i) - nn[0] * (W[-1] * 0.5), G[1] - d[1] * (1.5 + 3.4 * i) - nn[1] * (W[-1] * 0.5), 1.15 - 0.2 * i) for i in range(3)]
    if dead: cv.add(cv.um(circles=eyes) & body, [(14, 30, 36)], line=False)
    else: cv.add(cv.um(circles=eyes) & body, GL, line=False, emissive=True)
    tip = (D[0] + d[0] * R0 * 0.6, D[1] + d[1] * R0 * 0.6)
    # the water it stands in: the near half of the rings, foam at its foot
    cv.add(ringB & near, [WATER[2]], line=False, cast=False); cv.add(ringA & near, [WATER[4]], line=False, cast=False)
    if not dead:
        cv.add(cv.um(circles=[(B[0] - 7, 2.0, 1.7), (B[0] - 1, 2.8, 2.1), (B[0] + 6, 2.0, 1.6), (B[0] + 11 + sn(), 1.0, 1.0), (B[0] - 12 - sn(1), 1.2, 1.0)]), [WATER[4], WATER[5]], line=False, cast=False, round=2, bias=0.1, noise=0)
    # the brine it gathers
    if P.get('spit', 0) > 0.5:
        gk = max(0.0, min(1.0, (P.get('glow', 150) - 140) / 95.0)); o = (tip[0] + d[0] * (6 + 3 * gk), tip[1] + d[1] * (6 + 3 * gk)); r = 2.4 + 4.6 * gk
        cv.add(cv.um(circles=[(o[0], o[1], r)]), SMEAR, line=False, emissive=True, round=4, bias=0.2, noise=0.1, nscale=3, cast=False)
        cv.add(cv.um(circles=[(o[0] + 0.5, o[1] - 0.5, r * 0.45)]), [(255, 255, 255)], line=False, emissive=True)
        for i in range(4):
            a = ph * 1.3 + i * 1.7; rr = r + 3.5 + 2 * gk
            cv.add(cv.um(circles=[(o[0] + math.cos(a) * rr, o[1] + math.sin(a) * rr * 0.8, 0.9 + 0.5 * gk)]), GL, line=False, emissive=True)
    sm = P.get('smear')
    if sm and sm[0] == 0:
        for (o, ln, wd) in [(-5, 30, 1.4), (1, 40, 1.9), (6, 26, 1.2)]:
            a0 = (nk[0] + nn[0] * o, nk[1] + nn[1] * o); a1 = (a0[0] - d[0] * ln, a0[1] - d[1] * ln - 4)
            cv.add(cv.um([[(a0[0] + nn[0] * wd, a0[1] + nn[1] * wd), a1, (a0[0] - nn[0] * wd, a0[1] - nn[1] * wd)]]) & ~body, SMEAR, line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)
    if sm and sm[0] == 1:
        o = tip; n = 14; outer, inner = [], []
        for i in range(n + 1):
            t = i / n; a = ha + math.radians(-85 + 170 * t); th = 0.05 + 0.5 * math.sin(math.pi * t) ** 1.5
            outer.append((o[0] + math.cos(a) * 13, o[1] + math.sin(a) * 13)); inner.append((o[0] + math.cos(a) * (13 - 6.5 * th), o[1] + math.sin(a) * (13 - 6.5 * th)))
        cv.add(cv.um([outer + inner[::-1]]), SMEAR, line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)
    cv.glowc = GLOWC['cyan']; cv.glowa = P.get('glow', 115) * (0.6 if dim else 1.0)
    out.points = dict(tip=tip, hand=D, head=G, chest=C[m // 2], eye=(eyes[0][0], eyes[0][1]))
    return out

def LP(**kw):
    d = dict(hip=(-8, -1), head=0, mouth=0.4, fat=1.0, sway=0.0); d.update(kw); return d

LEECH_POSES = dict(
    guard=LP(c1=(-15, -22), c2=(-4, -45), grip=(13, -50), head=20, mouth=0.5),
    wind=LP(c1=(-21, -20), c2=(-19, -46), grip=(-4, -60), head=-10, mouth=0.8, fat=1.08, sway=0.5),
    swing=LP(c1=(-8, -26), c2=(14, -44), grip=(34, -40), head=20, mouth=1.0, fat=0.92, sway=-0.4),
    hit=LP(c1=(2, -20), c2=(26, -30), grip=(50, -23), head=24, mouth=1.0, fat=0.84, sway=-0.8),
    back=LP(c1=(-6, -22), c2=(12, -37), grip=(30, -36), head=14, mouth=0.55, fat=0.95),
    cast=LP(c1=(-17, -24), c2=(-10, -50), grip=(6, -62), head=-36, mouth=1.0, fat=1.1, spit=1),
    hurt=LP(c1=(-10, -22), c2=(-24, -38), grip=(-27, -52), head=-115, mouth=0.85, sway=0.8),
    dash=LP(c1=(4, -17), c2=(24, -23), grip=(46, -17), head=8, mouth=0.9, fat=0.86, sway=-1.0),
    block=LP(c1=(-17, -19), c2=(-7, -37), grip=(9, -27), head=78, mouth=0.1, fat=1.16),
    kneel=LP(c1=(-13, -19), c2=(3, -30), grip=(19, -11), head=78, mouth=0.3, dim=1),
    down=LP(hip=(-27, -5.5), c1=(-10, -7), c2=(8, -5.5), grip=(27, -6), head=-10, mouth=0.6, fat=0.82, dead=1, flip=1),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 1, 1.0))

def leech_portrait(spec, k, W, H):
    kk = k * 1.25; cv = Cv(W, H); cv.ps = kk / 1.38
    g = dict(LEECH_POSES['guard'], mouth=0.95, head=14, glow=140); G = g['grip']
    cv.frame(W * 0.40 - G[0] * kk, H * 0.50 - G[1] * kk, kk)
    f = leech(cv, spec, g, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

TIDE_LEECH = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=leech, poses=LEECH_POSES, portrait=leech_portrait, bob=0.5,
                  body_box=dict(top=84, w=58, cx=0, cy=40))

# =====================================================================================
# The Bell Diver: a hulk in an antique bronze diving suit. A round helm with a lit porthole,
# a cut air hose, a gauge on its chest, a ship's anchor dragged on a chain
# =====================================================================================
BRONZE = ramp('#141c1a', '#2a2a1a', '#4a3818', '#74501e', '#a0702a', '#c89a44', '#e8c670', '#fbeaae')
SUIT = ramp('#12141a', '#1f2228', '#31363a', '#474e4c', '#606860', '#7e8674', '#a0a48c')                 # waterlogged canvas
LEAD = ramp('#0b0e13', '#151a21', '#222b34', '#33414b', '#4a5c66', '#677e86')
GLASS = ramp('#04141c', '#082530', '#0e3c48', '#176068')
DIVER_BUILD = P(torso=44, uarm=21, farm=19.5, thigh=27, shin=27, bulk=1.5, head=2.0, shoulders=2.1)

def chain(cv, a, b, slack=0.0, far=False):
    """links from a to b, sagging by slack, never under the floor"""
    mid = ((a[0] + b[0]) / 2, min((a[1] + b[1]) / 2 + slack, -1.6))
    pts = spline([a, mid, b], 10, closed=False); acc = 0.0; last = pts[0]; k = 0; C = dark(LEAD, 6, 0.85) if far else LEAD
    for i in range(1, len(pts)):
        acc += math.hypot(pts[i][0] - last[0], pts[i][1] - last[1]); last = pts[i]
        if acc >= 3.3:
            acc = 0.0; x, y = pts[i]; an = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
            if k % 2 == 0: cv.add(cv.um(circles=[(x, y, 2.1)]) & ~cv.um(circles=[(x, y, 0.8)]), C[1:], round=1, bias=0.1, noise=0, cast=False)
            else: cv.add(cv.ulimb(rot((-1.8, 0), an, (x, y)), rot((1.8, 0), an, (x, y)), 0.95, 0.95), C[2:], round=1, bias=0.12, noise=0, cast=False)
            k += 1

def anchor(cv, ring, ang, L=44, ph=0.0, sway=0.0):
    """a ship's anchor from its ring: a short stock, a long shank, two arms with spade flukes; rust, barnacles, a rag of weed"""
    a = math.radians(ang); q = lambda x, y=0.0: rot((x, y), a, ring); fr = cv.fr(ring, a)
    keep = ~rows_below(cv, 3.0)
    cv.add((cv.um(circles=[(*q(0), 4.6)]) & ~cv.um(circles=[(*q(0), 2.3)])) & keep, LEAD, round=2, bias=0.08, noise=0)
    arms = cv.um([ribbon([q(L - 15, -20), q(L - 6, -15.5), q(L + 1.5, -7), q(L + 4, 0), q(L + 1.5, 7), q(L - 6, 15.5), q(L - 15, 20)], [1.6, 2.6, 3.2, 3.6, 3.2, 2.6, 1.6], 6)])
    for sg in (-1, 1):
        arms |= cv.um([[q(L - 22, sg * 21.5), q(L - 12, sg * 14.4), q(L - 7.5, sg * 19.4), q(L - 11, sg * 25.6)]])
    shank = cv.ulimb(q(3.6), q(L + 1), 2.3, 3.0)
    cv.add(arms & keep, LEAD, round=4, contrast=1.15, bias=-0.04, frame=fr, noise=0.1, nscale=3)
    cv.add(shank & keep, LEAD, round=3, contrast=1.15, bias=0.0, frame=fr, noise=0.1, nscale=3)
    cv.add(blotch(cv, ndi.binary_erosion((arms | shank) & keep), fr, 3.4, 0.12, 8), RUSTSPOT, line=False, cast=False, round=3, bias=-0.06, noise=0.1, nscale=2)
    cv.add(cv.ulimb(q(8.5, -6.4), q(8.5, 6.4), 1.7, 1.7) & keep, BRONZE[1:], round=2, bias=0.0, noise=0.05)                         # the stock, end on
    cv.add(cv.um(circles=[(*q(8.5, -7.4), 2.3), (*q(8.5, 7.4), 2.3)]) & keep, BRONZE[1:], round=2, bias=0.04, noise=0)
    cv.add(cv.um(circles=[(*q(L + 1.5, 0), 3.9)]) & keep, LEAD, round=3, bias=0.06, noise=0.05)                                     # the crown
    barnacles(cv, [(*q(L - 9, -1.6), 2.1), (*q(L - 14, 1.2), 1.6), (*q(20, -1.0), 1.5)], keep)
    w0 = q(L - 3, -9)
    cs = [w0, (w0[0] - 1.5 - sway * 2, min(w0[1] + 7, -1.2)), (w0[0] - 3 - sway * 4 + 1.0 * math.sin(ph + 1), min(w0[1] + 14, -1.0))]
    cv.add(cv.um([ribbon(cs, [1.3, 1.7, 0.3])]), KELP, round=2, bias=0.0, noise=0.04)
    return q(L + 3)

def diver(cv, spec, Pz, ph=0.0):
    """pose keys beyond a humanoid's: anc (the anchor's ring), aang (where its shank points, degrees), afront (in front of the body),
    slack (the chain's sag), toll (the bell's rings), dim, dead"""
    f = Fig(cv, spec, Pz, ph); w = f.w; sn = f.sn; tor = f.tor
    dead = Pz.get('dead', 0) > 0.5; dim = Pz.get('dim', 0) > 0.5; bustp = Pz.get('bust', 0) > 0.5
    gl = max(0.0, min(1.0, (Pz.get('glow', 115) - 100) / 135.0))
    hc, ha = f.hc, f.ha; hq = lambda x, y: rot((x, y), ha, hc)
    SD = dark(SUIT, 7, 0.8); BD = dark(BRONZE, 8, 0.8)
    anc = Pz.get('anc'); afront = Pz.get('afront', 0) > 0.5
    def the_anchor():
        if anc is None or bustp: return None
        chain(cv, f.g1, anc, Pz.get('slack', 3.0))
        return anchor(cv, anc, Pz.get('aang', 122), ph=ph, sway=w)
    # the cut air hose, off the back of the helm
    h0 = hq(-15, 7)
    hs = [h0, hang(f, h0, -11 - w * 3, 6), hang(f, h0, -19 - w * 6 + 1.6 * sn(0.6), 22), hang(f, h0, -17 - w * 8 + 2.4 * sn(1.5), 40), hang(f, h0, -24 - w * 10 + 3.0 * sn(2.3), 54)]
    HC, HN, HW = spine(hs, [2.7, 2.7, 2.6, 2.5, 2.3], 7)
    hose = cv.um([offs(HC, HN, HW, 1) + offs(HC, HN, HW, -1)[::-1]])
    cv.add(hose, LEAD, round=3, bias=0.04, noise=0.04)
    ribs = []
    for i in range(1, len(HC) - 1, 2):
        qd, _ = limb((HC[i][0] + HN[i][0] * 3, HC[i][1] + HN[i][1] * 3), (HC[i][0] - HN[i][0] * 3, HC[i][1] - HN[i][1] * 3), 0.4, 0.4); ribs += qd
    cv.add(cv.um(ribs) & hose, [LEAD[0]], line=False, cast=False)
    # far arm
    def arm(sh, el, g, far):
        S_ = SD if far else SUIT; fa = math.atan2(g[1] - el[1], g[0] - el[0])
        cv.add(cv.ulimb(sh, el, 7.8, 6.6), S_, round=5, bias=-0.04, noise=0.1, nscale=4, folds=[(0.3, 0.5, 0.07, 0)], frame=cv.fr(sh, 0))
        cv.add(cv.ulimb(el, g, 6.6, 5.6), S_, round=5, bias=-0.06, noise=0.1, nscale=4, frame=cv.fr(el, fa))
        cv.add(cv.ulimb(rot((-9.5, 0), fa, g), rot((-5.5, 0), fa, g), 6.3, 6.1), BD if far else BRONZE, round=2, bias=-0.04, noise=0.05)       # the cuff
        cv.add(cv.um(circles=[(*g, 6.0), (*rot((1.5, -5.0), fa, g), 2.6)]), dark(LEAD, 6, 0.85) if far else LEAD, round=4, bias=0.02, noise=0.05)
    arm(f.shF, f.elF, f.g2, True)
    # legs
    def leg(hp, an, far):
        S_ = SD if far else SUIT; kn = ik(hp, an, f.TH, f.SH, -1); kn = (kn[0], min(kn[1], -8))
        sa = math.atan2(an[1] - kn[1], an[0] - kn[0])
        cv.add(cv.ulimb(hp, kn, 9.6, 7.8), S_, round=6, bias=-0.02, noise=0.1, nscale=4, folds=[(0.4, 0.5, 0.07, 0)], frame=cv.fr(hp, 0))
        cv.add(cv.ulimb(kn, an, 7.8, 6.6), S_, round=5, bias=-0.06, noise=0.1, nscale=4, frame=cv.fr(kn, sa))
        cv.add(cv.um(circles=[(kn[0] + 1, kn[1], 6.0)]), dark(LEAD, 6, 0.85) if far else LEAD, round=4, bias=0.04, noise=0.05)                    # a knee patch
        Bz = BD if far else BRONZE; x, y = an
        boot = cv.um([spline([(x - 7.4, y - 5.6), (x + 6.4, y - 6.0), (x + 11, y - 1.5), (x + 19.5, y + 1.0), (x + 21, y + 6.2), (x - 8.4, y + 6.2), (x - 9, y + 0.6)], 5)])
        cv.add(boot, dark(LEAD, 6, 0.85) if far else LEAD, round=4, bias=0.0, noise=0.05)
        cv.add(band(boot, 0, 1, 3) & boot, Bz, line=False, round=2, bias=-0.08, noise=0.05)                                                       # the weighted sole
        cv.add(cv.um([spline([(x + 12, y - 0.6), (x + 19.5, y + 1.0), (x + 21, y + 6.2), (x + 12.5, y + 6.2)], 4)]) & boot, Bz, line=False, round=3, bias=0.0, noise=0.05)   # the toe cap
        cv.add(cv.um([[(x - 8.6, y - 2.6), (x + 9.5, y - 3.4), (x + 10, y - 1.4), (x - 8.8, y - 0.6)]]) & boot, Bz, line=False, bias=-0.1, noise=0)
    hpF, hpB = (f.hip[0] + 5.5, f.hip[1] + 2), (f.hip[0] - 5.5, f.hip[1] + 2)
    leg(hpB, f.ftB, True)
    if not afront: crown = the_anchor()
    # the body: a canvas barrel, a belt of lead, the bronze corselet over the shoulders
    cv.add(cv.um([spline([tor(-12, -6), tor(13, -6), tor(13, 6), tor(0, 10), tor(-12, 6)], 5)]), SD, round=5, bias=0.0, noise=0.08)
    leg(hpF, f.ftF, False)
    body = cv.um([spline([tor(-14, -3), tor(-17.5, -20), tor(-16.5, -36), tor(-8, -45), tor(9, -45), tor(18.5, -36), tor(20.5, -21), tor(17, -5), tor(9, 1), tor(-10, 1.5)], 7)])
    cv.add(body, SUIT, round=12, contrast=1.05, bias=-0.06, frame=f.TF, noise=0.12, nscale=4.5, folds=[(0.15, 0.42, 0.08, 0.5), (1.3, 0.3, 0.05, 2)])
    cv.add(cv.ulimb(tor(-15.5, -7.4), tor(18, -6.4), 2.8, 2.8), kit.R['leather'], round=2, bias=0.06, noise=0.05)
    for x in (-9, -1.5, 6):
        cv.add(cv.um([[tor(x, -10.6), tor(x + 5.6, -10.4), tor(x + 5.8, -2.6), tor(x, -2.8)]]), LEAD, round=2, bias=0.04, noise=0.05)
    cv.add(cv.um([[tor(12.5, -9.6), tor(17.4, -9.4), tor(17.6, -4.4), tor(12.5, -4.6)]]), BRONZE, round=2, bias=0.0, noise=0)
    cors = cv.um([spline([tor(-18.5, -33), tor(-13, -46.5), tor(0, -49.5), tor(13, -47), tor(21.5, -37), tor(21, -27), tor(11, -21.5), tor(-5, -23.5), tor(-17, -26)], 7)])
    cv.add(cors, BRONZE, round=9, contrast=1.2, bias=-0.08, frame=f.TF, noise=0.08, nscale=3.5)
    cv.add(blotch(cv, ndi.binary_erosion(cors, iterations=2), f.TF, 5.0, 0.16, 11), VERDI[1:5], line=False, cast=False, round=4, bias=-0.06, noise=0.08, nscale=2.5)
    cv.add(band(cors, 0, 1, 2) & cors, BRONZE[2:], line=False, round=2, bias=0.06, noise=0.04)
    cv.add(cv.um(circles=[(*tor(x, y), 0.95) for (x, y) in [(-13, -28.6), (-6, -26.6), (1, -25.4), (8, -24.6), (15, -27.4), (19, -32)]]) & cors, [BRONZE[7]], line=False)
    # the gauge on its chest
    gc = tor(10.5, -32.5)
    cv.add(cv.um(circles=[(*gc, 5.4)]), BRONZE, round=3, bias=0.04, noise=0)
    if dead: cv.add(cv.um(circles=[(*gc, 3.7)]), GLASS, line=False, round=3, noise=0)
    else: cv.add(cv.um(circles=[(*gc, 3.7 if not dim else 2.2)]), GL, line=False, emissive=True)
    na = -2.2 + 1.9 * gl + 0.15 * sn(1.0)
    cv.add(cv.ulimb(gc, (gc[0] + math.cos(na) * 3.3, gc[1] + math.sin(na) * 3.3), 0.6, 0.45), [(12, 22, 30)], line=False, cast=False)
    # the helm
    cv.add(cv.ulimb(hq(-11, 17.5), hq(12, 17.5), 4.4, 4.4), BRONZE, round=3, bias=-0.06, noise=0.05, frame=f.HF)                                      # the neck ring
    cv.add(cv.um(circles=[(*hq(x, 18.2), 1.0) for x in (-11, -5.5, 0, 5.5, 11)]), [BRONZE[7]], line=False)
    cv.add(cv.ulimb(hq(-19, 2), hq(-23, 2), 2.6, 2.6), BD, round=2, bias=0.0, noise=0)                                                               # the valve at the back
    cv.add(cv.um(circles=[(*hq(-24.5, 2), 3.6)]) & ~cv.um(circles=[(*hq(-24.5, 2), 1.5)]), BRONZE, round=2, bias=0.0, noise=0)
    dome = cv.um(circles=[(*hc, 19.5)])
    cv.add(dome, BRONZE, round=15, contrast=1.25, bias=-0.06, frame=f.HF, noise=0.08, nscale=4, soft=1.2)
    cv.add(blotch(cv, ndi.binary_erosion(dome, iterations=2), f.HF, 5.5, 0.13, 21), VERDI[1:5], line=False, cast=False, round=5, bias=-0.04, noise=0.08, nscale=2.5)
    cv.add(cv.um([ribbon([hq(-18.5, -6.5), hq(-10, -16.5), hq(1, -19.3), hq(12, -15.4), hq(18.3, -6.6)], [1.1, 1.1, 1.1, 1.1, 1.1])]) & dome, BRONZE[3:], line=False, round=2, bias=0.02, noise=0.04)
    cv.add(cv.um([ellipse(hq(1.5, -18.4), 5.6, 2.4, ha)]), BRONZE, round=2, bias=0.02, noise=0)                                                     # the top port
    cv.add(cv.um([ellipse(hq(1.5, -18.7), 3.8, 1.3, ha)]), GLASS, line=False, noise=0)
    sp_ = hq(-4.0, -1.0)                                                                                                                             # the side port
    cv.add(cv.um(circles=[(*sp_, 7.0)]), BRONZE, round=3, contrast=1.2, bias=0.04, noise=0.04)
    cv.add(cv.um(circles=[(*sp_, 4.9)]), GLASS, line=False, round=4, bias=-0.05, noise=0)
    cv.add(cv.um(circles=[(*rot((6.0, 0), i * math.pi / 3 + 0.3, sp_), 0.8) for i in range(6)]), [BRONZE[7]], line=False)
    if not dead:
        cres = cv.um(circles=[(*sp_, 3.9)]) & ~cv.um(circles=[(sp_[0] - 1.6, sp_[1] - 1.4, 3.9)])
        cv.add(cres, GL if not dim else GLDIM, line=False, emissive=not dim)
    fp = hq(13.6, 0.5)                                                                                                                               # the front port, lit
    cv.add(cv.um([ellipse(hq(11.6, 0.5), 5.4, 9.6, ha)]), BD, round=3, bias=0.0, noise=0)
    cv.add(cv.um([ellipse(fp, 5.2, 9.4, ha)]), BRONZE, round=3, contrast=1.2, bias=0.06, noise=0.04)
    glass = cv.um([ellipse(hq(14.0, 0.5), 3.6, 7.6, ha)])
    if dead:
        cv.add(glass, GLASS, line=False, round=3, noise=0)
        cv.add(cv.um([[hq(12.4, -5), hq(13.2, -5), hq(15.6, 1), hq(14.2, 6), hq(13.6, 6), hq(14.8, 1)]]) & glass, [(120, 170, 176)], line=False)       # cracked
    elif dim:
        cv.add(glass, GLASS, line=False, round=3, noise=0); cv.add(cv.um([ellipse(hq(14.2, 1.5), 1.8, 3.4, ha)]), GL, line=False, emissive=True)
    else:
        cv.add(glass, GL, line=False, emissive=True, round=4, bias=0.12, noise=0)
        cv.add(cv.um([ellipse(hq(14.4, -0.5), 1.5, 3.8, ha)]), [(240, 255, 255)], line=False, emissive=True)
    bars = [[hq(9.6, y - 0.5), hq(18.6, y - 0.5), hq(18.6, y + 0.5), hq(9.6, y + 0.5)] for y in (-2.6, 3.6)] + [[hq(13.5, -9), hq(14.5, -9), hq(14.5, 10), hq(13.5, 10)]]
    cv.add(cv.um(bars) & cv.um([ellipse(fp, 5.2, 9.4, ha)]), [BRONZE[2]], line=False)
    barnacles(cv, [(*hq(-11.5, -11.5), 2.7), (*hq(-15.2, -7.6), 2.0), (*hq(-7.6, -14.4), 1.8), (*hq(-14.5, 9.5), 1.9)])
    k0 = hq(-9.5, -15.5)
    cv.add(cv.um([ribbon([k0, hang(f, k0, -6 - w * 2, 5), hang(f, k0, -10 - w * 4 + sn(0.4), 15), hang(f, k0, -9 - w * 6 + 1.6 * sn(1.4), 25)], [1.4, 2.0, 1.8, 0.3])]), KELP, round=2, bias=0.0, noise=0.04)
    # near arm, the shoulder of the corselet over it
    arm(f.shN, f.elN, f.g1, False)
    ua = math.atan2(f.elN[1] - f.shN[1], f.elN[0] - f.shN[0]); pa = (ua - math.pi / 2) * 0.5
    pd = lambda x, y: rot((x, y), pa, f.shN)
    cap = cv.um([spline([pd(-10.5, 0.5), pd(-7, -7.6), pd(1, -10), pd(8.6, -7), pd(10.5, 1.5), pd(5, 5.4), pd(-5, 5.2)], 6)])
    cv.add(cap, BRONZE, round=6, contrast=1.2, bias=-0.04, noise=0.06, frame=cv.fr(f.shN, pa))
    cv.add(band(cap, 0, 1, 2) & cap, BRONZE[2:], line=False, round=2, bias=0.04, noise=0.04)
    barnacles(cv, [(*pd(-3.6, -3.6), 2.3), (*pd(1.6, -5.4), 1.7), (*pd(-6.6, -0.4), 1.5)])
    if afront: crown = the_anchor()
    crown = crown or f.g1
    # the toll: rings of sound off the helm
    if Pz.get('toll', 0) > 0.5:
        for i in range(3):
            r = 27 + 11 * i + 12 * gl
            for (a0, a1) in ((-48, 48), (132, 228)):
                pts = [(hc[0] + math.cos(math.radians(a0 + (a1 - a0) * j / 12)) * rr, hc[1] + math.sin(math.radians(a0 + (a1 - a0) * j / 12)) * rr) for rr in (r, r - 1.3 - 0.5 * gl) for j in (range(13) if rr == r else range(12, -1, -1))]
                if i < 1 + 2.2 * gl: cv.add(cv.um([pts]), GL[:2] if i else GL, line=False, emissive=True, cast=False)
    if Pz.get('smear'): f.reach = math.hypot(crown[0] - f.g1[0], crown[1] - f.g1[1]) + 4; kit.smear(f, Pz['smear'])
    cv.glowc = GLOWC['cyan']; cv.glowa = 0 if dead else Pz.get('glow', 115) * (0.6 if dim else 1.0)
    f.points.update(tip=crown, hand=f.g1, head=hc, chest=tor(2, -28), eye=hq(14, 0.5))
    return f

def DV(**kw):
    d = dict(hip=(0, -50), lean=10, head=4, footF=(22, -7), footB=(-24, -7), grip=(-17, -52), off=(22, -52), lead=None, sway=0.0, anc=(-40, -37), aang=122, afront=0, slack=3.0)
    d.update(kw); return d

DIVER_POSES = dict(
    guard=DV(),
    wind=DV(hip=(-6, -51), lean=-8, head=6, grip=(-32, -84), off=(18, -66), anc=(-58, -104), aang=-142, slack=0, sway=0.8),
    swing=DV(hip=(4, -49), lean=14, head=-2, grip=(2, -128), off=(28, -70), anc=(18, -156), aang=-62, slack=0, sway=-0.6),
    hit=DV(hip=(12, -43), lean=34, head=-10, footF=(34, -7), grip=(36, -52), off=(30, -34), anc=(64, -40), aang=58, slack=0.5, afront=1, sway=-1.3),
    back=DV(hip=(6, -46), lean=22, head=-4, footF=(30, -7), grip=(24, -54), off=(26, -40), anc=(52, -40), aang=60, slack=2, afront=1, sway=-0.4),
    cast=DV(hip=(-2, -52), lean=-3, head=-10, footF=(20, -7), footB=(-22, -7), grip=(-22, -62), off=(30, -96), anc=(-34, -40), aang=118, slack=2, toll=1, sway=0.5),
    hurt=DV(hip=(-10, -48), lean=-16, head=14, footF=(16, -7), footB=(-30, -7), grip=(-30, -52), off=(10, -92), anc=(-52, -34), aang=126, slack=4, sway=1.4),
    dash=DV(hip=(10, -41), lean=42, head=-18, footF=(34, -7), footB=(-40, -12), grip=(-20, -50), off=(42, -46), anc=(-52, -44), aang=172, slack=1, sway=-1.6),
    block=DV(hip=(-3, -46), lean=4, head=4, grip=(24, -86), off=(30, -52), anc=(25, -80), aang=84, slack=0, afront=1, sway=0.2),
    kneel=DV(hip=(-6, -31), lean=24, head=26, footF=(20, -7), footB=(-30, -5), grip=(-22, -30), off=(26, -8), anc=(-44, -22), aang=150, slack=3, dim=1, sway=0.3),
    down=DV(hip=(-10, -14), lean=-84, head=-6, footF=(38, -6), footB=(28, -6.5), grip=(-12, -9), off=(-52, -9), anc=(24, -24), aang=24, slack=8, afront=1, dead=1),
    smear_swing=(-205, -62, 0.8), smear_hit=(-100, 52, 1.1))

def diver_portrait(spec, k, W, H):
    kk = k * 0.72; cv = Cv(W, H); cv.ps = kk / 1.38
    g = dict(DIVER_POSES['guard'], hip=(0, -50), lean=6, head=0, bust=1, glow=140)
    cv.frame(0, 0, kk); hc = Fig(cv, spec, g, 0.9).hc
    cv.frame(W * 0.47 - hc[0] * kk, H * 0.47 - hc[1] * kk, kk)
    f = diver(cv, spec, g, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

BELL_DIVER = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=diver, poses=DIVER_POSES, build=DIVER_BUILD, portrait=diver_portrait, bob=0.9,
                  canvas=dict(W=680, H=440, ox=320, gy=385, k=1.38), body_box=dict(top=200, w=110, cx=0, cy=96))

# =====================================================================================
# The Tide Mother: a siren risen out of the water. Her hair and all below her waist are
# trailing kelp strung with pearls; a kelp lash in her hand, a lit pearl on her brow
# =====================================================================================
SIREN = ramp('#0f2a36', '#1a4452', '#2a6470', '#46888c', '#74aea6', '#a8d2c2', '#d8f0e0')                # drowned skin
PEARL = ramp('#6a6488', '#9a94b4', '#c8c4dc', '#ecebf6', '#ffffff')
HAIRK = ramp('#06141a', '#0a2428', '#113a3a', '#1b5448', '#2c7058', '#4a9068', '#78b282')                 # her hair: sea-green kelp
MOTHER_BUILD = P(torso=36, uarm=20, farm=19, bulk=1.1, head=1.6, shoulders=1.3)

def frond(cv, cs, ws, rmp, seed=1, ruffle=0.2, rib=True, n=6, **kw):
    """a kelp blade along cs: ruffled edges, a pale midrib"""
    C, N, W = spine(cs, ws, n); L, Rr = [], []
    for i, (c, nn, wd) in enumerate(zip(C, N, W)):
        a = wd * (1 + ruffle * math.sin(i * 1.9 + seed)); b = wd * (1 + ruffle * math.sin(i * 2.3 + seed * 1.7 + 2))
        L.append((c[0] + nn[0] * a, c[1] + nn[1] * a)); Rr.append((c[0] - nn[0] * b, c[1] - nn[1] * b))
    m = cv.um([L + Rr[::-1]])
    opt = dict(round=3, bias=-0.06, noise=0.06, nscale=3); opt.update(kw)
    cv.add(m, rmp, **opt)
    if rib and len(C) > 3:
        cv.add(cv.um([ribbon(cs, [0.45] * len(cs), n)]) & ndi.binary_erosion(m), [rmp[min(len(rmp) - 1, 5)]], line=False, cast=False)
    return m

def pearls(cv, pts, r=1.5, lit=False, dark_=False):
    for (x, y) in pts:
        if lit:
            cv.add(cv.um(circles=[(x, y, r)]), GL, line=False, emissive=True); cv.add(cv.um(circles=[(x + r * 0.15, y - r * 0.15, r * 0.5)]), [(255, 255, 255)], line=False, emissive=True)
        else:
            cv.add(cv.um(circles=[(x, y, r)]), PEARL[:3] if dark_ else PEARL, line=False, cast=True, round=2, bias=0.1, noise=0, contrast=1.3)

def along(pts, step):
    """points every step along a polyline"""
    out = [pts[0]]; acc = 0.0
    for i in range(1, len(pts)):
        acc += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        if acc >= step: out.append(pts[i]); acc = 0.0
    return out

def mother(cv, spec, Pz, ph=0.0):
    """pose keys beyond a humanoid's upper body: base (where she rises from the water), bow (the kelp column's bend), gw (its width),
    lash (the lash's tip from the hand), lcurl, hflow (where her hair streams), rain (the pearls she calls), dim, dead"""
    f = Fig(cv, spec, Pz, ph); w = f.w; sn = f.sn; tor = f.tor; hd = f.hd
    dead = Pz.get('dead', 0) > 0.5; dim = Pz.get('dim', 0) > 0.5; bustp = Pz.get('bust', 0) > 0.5
    gl = max(0.0, min(1.0, (Pz.get('glow', 115) - 100) / 135.0)); live = 0.0 if dead else 1.0
    H = f.hip; B = Pz.get('base', (-2, 0)); bow = Pz.get('bow', (0, 0)); gw = Pz.get('gw', 1.0)
    KD = dark(KELP, 8, 0.72); SK = SIREN; SKD = dark(SIREN, 7, 0.78)
    fl = lambda p: (p[0], min(p[1], -1.3))
    # ---- hair: long kelp, streaming where the pose sends it
    hf = Pz.get('hflow', (-0.28, 1.0)); a0 = math.atan2(hf[1], hf[0]); hl = math.hypot(*hf)
    def lock(root, ln, fan, wd, rmp, sd, curl=0.0, **kw):
        pts = [root]; M = 5; x, y = root
        for mm in range(1, M + 1):
            t = mm / M; a = a0 + fan * (1 - 0.35 * t) + curl * t * t + live * 0.2 * math.sin(ph + sd * 1.3 + mm * 0.8) * t - w * 0.05 * t
            x += math.cos(a) * ln * hl / M; y += math.sin(a) * ln * hl / M; pts.append(fl((x, y)))
        return frond(cv, pts, [wd * 0.7, wd, wd * 1.05, wd, wd * 0.8, 0.4], rmp, sd, **kw)
    for i, (rx_, ry_, ln, fan, wd, cu) in enumerate([(-7.5, -8.5, 96, 0.42, 4.4, -0.3), (-9.5, -3, 108, 0.2, 5.0, 0.25), (-8.5, 2.5, 90, -0.08, 4.4, -0.2), (-5.5, 5.5, 74, -0.3, 3.6, 0.3)]):
        lock(hd(rx_, ry_), ln, fan, wd, dark(KELPDEEP, 7, 0.8) if i % 2 else KELPDEEP, i + 1, cu)
    # ---- the water she rises from
    near = rows_below(cv, 0.6); wc = (B[0] if not dead else 16, 0.6)
    rA = ripple(cv, wc, 27 + 1.5 * sn(0.4) if not dead else 60, 5.0, WATER, 1.1)
    rB = ripple(cv, (wc[0] - 4, wc[1]), 40 + 2 * sn(1.9) if not dead else 74, 7.6, WATER, 1.0, gaps=[(0.04, 0.18), (0.38, 0.5), (0.66, 0.78)])
    if not bustp: cv.add(rB & ~near, [WATER[2]], line=False, cast=False); cv.add(rA & ~near, [WATER[3]], line=False, cast=False)
    # ---- far arm
    def arm(sh, el, g, far, claw=True):
        S_ = SKD if far else SK; fa = math.atan2(g[1] - el[1], g[0] - el[0])
        cv.add(cv.ulimb(sh, el, 3.7, 3.0), S_, round=4, bias=-0.1, noise=0.03)
        cv.add(cv.ulimb(el, g, 3.0, 2.3), S_, round=4, bias=-0.1, noise=0.03)
        cv.add(cv.ulimb(_lerp(el, g, 0.45), _lerp(el, g, 0.72), 3.0, 2.7), KD if far else KELP, round=2, bias=0.0, noise=0.05)                 # a kelp wrap
        pearls(cv, [rot((-3.2, y), fa, g) for y in (-2.2, 0, 2.2)], 1.1, dark_=far)
        cv.add(cv.um(circles=[(*g, 2.8)]), S_, round=3, bias=-0.04, noise=0)
        if claw: cv.add(cv.um([[rot((1.5, o - 0.9), fa + o * 0.12, g), rot((7.5, o * 1.6), fa + o * 0.12, g), rot((1.5, o + 0.9), fa + o * 0.12, g)] for o in (-1.8, 0, 1.8)]), S_, round=1, bias=0.0, noise=0)
    arm(f.shF, f.elF, f.g2, True)
    # ---- the kelp below her waist
    Mx = (H[0] * 0.5 + B[0] * 0.5 + bow[0], H[1] * 0.5 + B[1] * 0.5 + bow[1])
    def S(t): return ((1 - t) ** 2 * H[0] + 2 * t * (1 - t) * Mx[0] + t * t * B[0], (1 - t) ** 2 * H[1] + 2 * t * (1 - t) * Mx[1] + t * t * B[1])
    def lat(t):
        a, b = S(max(0, t - 0.05)), S(min(1, t + 0.05)); u, _ = _unit(a, b); return (u[1], -u[0])
    def hw(t): return float(np.interp(t, [0, 0.3, 0.6, 0.85, 1.0], [9.5, 15.5, 11.5, 15.0, 22.0])) * gw
    def gp(t, o, wob=0.0):
        s0 = S(t); l = lat(t); k = o * hw(t) + wob
        return fl((s0[0] + l[0] * k, s0[1] + l[1] * k))
    lying = abs(f.la) > 1.0
    tr = (1.0, 0.0) if lying else (-1.0, 0.0)
    core = [gp(t, -1.0) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)] + [gp(t, 1.0) for t in (1.0, 0.8, 0.6, 0.4, 0.2, 0)]
    def blade(j, ow, ob, ln, rmp, wd=1.0):
        pts = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            pts.append(gp(t, ow + (ob - ow) * t, live * 1.6 * math.sin(ph + j * 1.7 + t * 5) * t + w * 2.5 * t * (1 - t)))
        sg = 1.0 if (ob > 0.5 and not lying) else tr[0]
        e = pts[-1]
        pts.append(fl((e[0] + sg * ln * 0.5, e[1] - 1.0 + (0.5 if lying else 2.0)))); pts.append(fl((e[0] + sg * ln, e[1] - 2.5 - (0 if lying else 3.0 * abs(math.sin(ph * 0.5 + j))))))
        return frond(cv, pts, [5.6 * wd * gw, 6.6 * wd * gw, 6.0 * wd * gw, 6.0 * wd * gw, 5.2 * wd, 3.6 * wd, 0.5], rmp, j * 3 + 1, n=5, folds=[(0.1, 0.5, 0.06, j)])
    if not bustp:
        for j, (ow, ob, ln) in enumerate([(-0.9, -1.25, 40), (0.95, 1.3, 13), (-0.2, -0.45, 30)]): blade(j, ow, ob, ln, KELPDEEP if j % 2 else KD, 1.15)
        cv.add(cv.um([core]), KD, round=8, bias=-0.1, noise=0.1, nscale=4, frame=cv.fr(H, 0))
        for j, (ow, ob, ln) in enumerate([(-0.6, -0.85, 38), (0.6, 0.85, 10), (0.0, 0.05, 26)]): blade(j + 4, ow, ob, ln, KELP if j != 2 else KELP[1:], 0.95)
        # strings of pearls across it
        for (t0, t1, o0, o1, sag) in [(0.06, 0.3, -0.95, 0.95, 0.07), (0.3, 0.6, 0.95, -0.9, 0.08)]:
            line = [gp(t0 + (t1 - t0) * i / 24 + sag * math.sin(math.pi * i / 24), o0 + (o1 - o0) * i / 24) for i in range(25)]
            pearls(cv, along(line, 3.9), 1.45)
        for (t, o) in [(0.44, -0.5), (0.7, 0.35), (0.86, -0.55)]: cv.add(cv.um(circles=[(*gp(t, o), 2.5)]), KELP[2:], round=2, bias=0.06, noise=0)      # kelp floats
    # ---- her body
    skin = cv.um([spline([tor(-6.5, -1), tor(-7.6, -14), tor(-6.4, -25), tor(-8.4, -33.5), tor(-3, -36.4), tor(4.5, -36.4), tor(9.6, -33), tor(10, -24), tor(6.8, -13), tor(8, -1), tor(0, 3)], 7)])
    cv.add(skin, SK, round=7, contrast=0.95, bias=-0.12, frame=f.TF, noise=0.03)
    bod = cv.um([[tor(-7.4, -27), tor(-4, -30.5), tor(-0.5, -27.4), tor(3.4, -31), tor(6.6, -27.6), tor(10.4, -30), tor(10.2, -24), tor(7.0, -13), tor(8.4, -0.5), tor(0, 3.5), tor(-7, -0.5), tor(-7.8, -14)]]) & skin
    cv.add(bod, KELP, round=6, bias=-0.1, frame=f.TF, noise=0.08, nscale=3, folds=[(math.radians(35), 0.8, 0.12, 0)])
    wl = [tor(-7.6 + 16 * i / 10, -2.2 + 1.6 * math.sin(math.pi * i / 10)) for i in range(11)]
    pearls(cv, along(wl, 3.2), 1.5)
    nl = [tor(-5 + 13 * i / 10, -34 + 6.5 * math.sin(math.pi * i / 10)) for i in range(11)]
    pearls(cv, along(nl, 2.9), 1.25)
    if dead or dim: pearls(cv, [tor(2.2, -26.4)], 2.1)
    else: pearls(cv, [tor(2.2, -26.4)], 2.1, lit=True)
    # ---- her head
    face(f, skin='skin', eye='glow', glow=not dead, brow='hair')
    if dead:
        cv.add(cv.um([[hd(3.6, -3.4), hd(8.0, -3.6), hd(8.0, -0.2), hd(3.6, 0.0)]]), [SK[3]], line=False); cv.add(cv.um([[hd(3.8, -1.6), hd(7.8, -1.9), hd(7.8, -1.1), hd(3.8, -0.8)]]), [SK[0]], line=False)
    cv.add(cv.um([[hd(6.3, 4.5), hd(8.6, 4.4), hd(8.6, 5.5), hd(6.3, 5.6)]]), [(22, 52, 70)], line=False)                                       # dark lips
    cv.add(cv.um([[hd(-0.6 + i * 1.5, 8.4), hd(0.2 + i * 1.5, 8.4), hd(-0.4 + i * 1.5, 11.6), hd(-1.2 + i * 1.5, 11.6)] for i in range(3)]), [SK[1]], line=False)   # gills
    cv.add(cv.um([[hd(-2.6, 0.6), hd(-9.6, -6.6), hd(-6.6, -1.6), hd(-11, 0.4), hd(-6.6, 1.6), hd(-8.6, 6.4)]]), VERDI[1:6], round=2, bias=0.0, noise=0.04)           # an ear fin
    cap = cv.um([spline([hd(*q) for q in [(7.6, -6.8), (4.8, -11.4), (-2, -13.2), (-8.8, -10.2), (-11, -3), (-9.4, 5), (-6.4, 8.4), (-3.6, 6.4), (-3.2, 1), (-0.6, -3), (2.6, -4.8), (5.4, -4.6)]], 6)])
    cv.add(cap, HAIRK, round=7, contrast=1.1, bias=-0.1, frame=f.HF, noise=0.06, folds=[(math.radians(30), 0.9, 0.1, 0.5)])
    lock(hd(-3, -10.5), 84, 0.3, 4.2, HAIRK, 7, 0.2); lock(hd(-7, -6), 70, 0.02, 3.8, HAIRK, 9, -0.25)
    r0 = hd(1.5, -8)                                                                                                                            # a lock down the near cheek
    frond(cv, [r0, hd(-1.5, 2), hang(f, hd(-1.5, 2), -1 - w * 2, 14), hang(f, hd(-1.5, 2), 1 - w * 4 + live * 1.2 * sn(1), 30)], [2.6, 3.0, 2.6, 0.4], HAIRK, 5)
    dia = [hd(8.4 - 17 * i / 12, -7.2 - 2.6 * math.sin(math.pi * i / 12)) for i in range(13)]
    pearls(cv, along(dia, 2.6 * f.hs / 1.6), 1.25)
    pearls(cv, [hd(7.0, -8.6)], 2.4, lit=not dead)
    lk = hd(-9.5, -3); hp_ = [fl((lk[0] + math.cos(a0 + 0.15) * 12 * (i + 1) * hl, lk[1] + math.sin(a0 + 0.15) * 12 * (i + 1) * hl)) for i in range(4)]
    pearls(cv, hp_, 1.5)
    # ---- the lash, then the arm that holds it
    lv = Pz.get('lash', (14, 98)); lc = Pz.get('lcurl', -10); g1 = f.g1
    tip = fl((g1[0] + lv[0] + w * 3, g1[1] + lv[1] + live * 1.5 * sn(1.1)))
    u, dl = _unit(g1, tip); nv = (-u[1], u[0])
    c1 = fl((g1[0] + (tip[0] - g1[0]) * 0.33 - nv[0] * lc, g1[1] + (tip[1] - g1[1]) * 0.33 - nv[1] * lc))
    c2 = fl((g1[0] + (tip[0] - g1[0]) * 0.7 - nv[0] * lc * 0.55 + live * 1.5 * sn(0.4), g1[1] + (tip[1] - g1[1]) * 0.7 - nv[1] * lc * 0.55))
    if not bustp:
        frond(cv, [g1, c1, c2, tip], [1.5, 3.0, 3.3, 2.2, 0.6], KELP, 3, ruffle=0.25, n=8)
        pearls(cv, [tip], 2.3, lit=not dead)
    arm(f.shN, f.elN, g1, False, claw=False)
    cv.add(cv.um(circles=[(*f.shN, 4.2)]), KELP, round=3, bias=0.02, noise=0.05)                                                                # a kelp leaf on the shoulder
    if not bustp:
        cv.add(rB & near, [WATER[2]], line=False, cast=False); cv.add(rA & near, [WATER[4]], line=False, cast=False)
        if not dead: cv.add(cv.um(circles=[(B[0] + x, 1.6 + y, r) for (x, y, r) in [(-15, 0.4, 2.0), (-7, 1.2, 2.4), (2, 1.4, 2.2), (11, 0.8, 2.1), (19 + sn(), 0, 1.3), (-23 - sn(1), 0, 1.3)]]), [WATER[4], WATER[5]], line=False, cast=False, round=2, bias=0.1, noise=0)
        else: pearls(cv, [(-44, -1.6), (-60, -1.4), (30, -1.5), (64, -1.4), (72, -1.6)], 1.5)
    # ---- the pearls she calls down
    if Pz.get('rain', 0) > 0.5 and not bustp:
        o = (f.neck[0] + 8, hd(0, 0)[1] - 30)
        for i in range(7):
            a = math.radians(-168 + 26 * i) + 0.1 * math.sin(ph + i); rr = 30 + 8 * gl + 3 * math.sin(ph * 1.3 + i * 2)
            if i % 2 == 0 or gl > 0.5: pearls(cv, [(o[0] + math.cos(a) * rr * 1.25, o[1] + math.sin(a) * rr * 0.8)], 1.6 + 1.5 * gl, lit=True)
        cv.add(cv.um(circles=[(f.g2[0] + 2, f.g2[1] - 7, 2.2 + 3.4 * gl)]), SMEAR, line=False, emissive=True, round=4, bias=0.2, noise=0.1, nscale=3, cast=False)
    if Pz.get('smear'): f.reach = dl; kit.smear(f, Pz['smear'])
    cv.glowc = GLOWC['cyan']; cv.glowa = 0 if dead else Pz.get('glow', 115) * (0.6 if dim else 1.0)
    f.points.update(tip=tip, hand=g1, head=f.hc, chest=tor(2, -22), eye=hd(6, -1.4))
    return f

def TM(**kw):
    d = dict(hip=(0, -104), lean=5, head=0, footF=(10, -4), footB=(-10, -4), grip=(16, -106), off=(28, -128), lead=None, sway=0.0,
             lash=(14, 98), lcurl=-10, base=(-2, 0), bow=(0, 0), gw=1.0, hflow=(-0.28, 1.0))
    d.update(kw); return d

MOTHER_POSES = dict(
    guard=TM(grip=(24, -112), lash=(16, 104), lcurl=-14),
    wind=TM(hip=(-6, -105), lean=-8, head=4, grip=(-26, -160), off=(22, -122), lash=(-44, 40), lcurl=16, sway=0.8, hflow=(-0.1, 1.0)),
    swing=TM(hip=(4, -103), lean=10, head=-2, grip=(8, -174), off=(24, -116), lash=(72, -34), lcurl=-24, sway=-0.6, hflow=(-0.6, 0.8)),
    hit=TM(hip=(10, -100), lean=22, head=-6, grip=(42, -120), off=(4, -104), lash=(88, 62), lcurl=10, sway=-1.3, hflow=(-0.9, 0.5), bow=(4, 0)),
    back=TM(hip=(5, -102), lean=12, head=-3, grip=(32, -110), off=(12, -108), lash=(50, 92), lcurl=16, sway=-0.4),
    cast=TM(hip=(-2, -108), lean=-4, head=-12, grip=(-16, -172), off=(34, -166), lash=(-20, 118), lcurl=12, rain=1, sway=0.5, hflow=(-0.8, 0.12)),
    hurt=TM(hip=(-10, -100), lean=-18, head=14, grip=(-6, -112), off=(6, -158), lash=(12, 100), lcurl=-18, sway=1.4, hflow=(0.4, 1.0), bow=(-4, 0)),
    dash=TM(hip=(18, -86), lean=38, head=-14, grip=(-4, -100), off=(58, -104), lash=(-56, 50), lcurl=-10, sway=-1.6, hflow=(-1.0, 0.25), base=(-12, 0), bow=(6, 0)),
    block=TM(hip=(-3, -98), lean=2, head=6, grip=(22, -126), off=(20, -114), lash=(4, 96), lcurl=14, hflow=(-0.2, 1.0)),
    kneel=TM(hip=(-4, -64), lean=24, head=24, grip=(28, -52), off=(30, -40), lash=(20, 48), lcurl=-12, gw=1.35, dim=1, hflow=(0.1, 1.0)),
    down=TM(hip=(-12, -12), lean=-84, head=-6, grip=(-26, -5), off=(-54, -7), lash=(-34, 2), lcurl=3, base=(50, -3), gw=0.42, dead=1, hflow=(-1.0, 0.02)),
    smear_swing=(-200, -30, 0.8), smear_hit=(-70, 36, 1.0))

def mother_portrait(spec, k, W, H):
    kk = k * 0.8; cv = Cv(W, H); cv.ps = kk / 1.38
    g = dict(MOTHER_POSES['guard'], lean=5, bust=1, glow=140)
    cv.frame(0, 0, kk); hc = Fig(cv, spec, g, 0.9).hc
    cv.frame(W * 0.47 - hc[0] * kk, H * 0.50 - hc[1] * kk, kk)
    f = mother(cv, spec, g, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

TIDE_MOTHER = dict(stance='custom', glow='cyan', pal=P(glow='cyan', skin=SIREN, hair=HAIRK), builder=mother, poses=MOTHER_POSES, build=MOTHER_BUILD,
                   portrait=mother_portrait, bob=0.9, canvas=dict(W=700, H=440, ox=300, gy=385, k=1.38), body_box=dict(top=236, w=80, cx=0, cy=118))

CAST = dict(drowned_sentry=DROWNED_SENTRY, tide_leech=TIDE_LEECH, bell_diver=BELL_DIVER, tide_mother=TIDE_MOTHER)
