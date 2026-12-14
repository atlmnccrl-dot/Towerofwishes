# The Mirror Marsh's foes: mist, lanterns, still water that shows other faces.
# Wisp (a lantern-flame), Bog Shambler (a heap of mud and roots), Mirror Heron (feathers of glass),
# the Ferryman (a boat of roots), Old Mother Toad (a shrine with a toad's mouth) and Hespera, the Mirror Witch.
# Every one has its own builder(cv, spec, P, ph) and its own poses; all are drawn facing right.
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw

class _Body:
    def __init__(s): s.points = {}

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1e-6
    return (dx / d, dy / d), d
def _ell(c, rx, ry, a=0.0, n=20): return [rot((math.cos(2 * math.pi * i / n) * rx, math.sin(2 * math.pi * i / n) * ry), a, c) for i in range(n)]
def _gnd(p, y=-0.8): return (p[0], min(p[1], y))
def _hot(GL): return [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]
def _clamp(v, lo=0.0, hi=1.0): return max(lo, min(hi, v))
def _gather(P): return _clamp((P.get('glow', 115) - 140) / 95.0) * P.get('gather', 0.0)     # how far a cast has gathered (0..1)

def _arc(cv, o, r, a0, a1, k, GL, thick=0.36, n=18):
    """the trail of a swing: an arc about o from a0 to a1 (degrees), thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((o[0] + math.cos(a) * r, o[1] + math.sin(a) * r)); inner.append((o[0] + math.cos(a) * (r - r * thick * th), o[1] + math.sin(a) * (r - r * thick * th)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(o, 0), dither=0.2, cast=False)

def _streak(cv, a, b, wd, GL):
    """a lit streak: a point at a, wd wide at b"""
    d = math.atan2(b[1] - a[1], b[0] - a[0]); n = (-math.sin(d) * wd, math.cos(d) * wd)
    cv.add(cv.um([[a, (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1])]]), _hot(GL)[:-1], line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)

def _star(cv, c, r, GL, a=0.0, thin=0.2):
    pts = [rot((r if i % 2 == 0 else r * thin, 0), a + i * math.pi / 4, c) for i in range(8)]
    cv.add(cv.um([pts]), [GL[-1], (255, 255, 255)], line=False, emissive=True, bias=0.2, noise=0, cast=False)

def _portrait(builder, pose, key='head', zoom=1.0, dx=0.0, dy=0.0):
    """a portrait drawn by the creature's own builder, centred on one of its points"""
    def fn(spec, k, W, H):
        kk = k * 1.38 * zoom
        c0 = Cv(4, 4); c0.frame(0, 0, 1); o = builder(c0, spec, pose, 0.9).points[key]
        cv = Cv(W, H); cv.ps = kk / 1.38
        cv.frame(W * 0.5 - (o[0] + dx) * kk, H * 0.47 - (o[1] + dy) * kk, kk)
        f = builder(cv, spec, dict(pose, glow=140), 0.9)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])
    return fn

# ---- the marsh's colours -------------------------------------------------------------------------------
IRONW = ramp('#0d1220', '#161e30', '#232e46', '#34435f', '#4c5f7c', '#6f84a0', '#a2b6cc')         # wet lantern iron
MIST = ramp('#10202e', '#1b3548', '#2b5068', '#44728c', '#6a9cb2', '#9cc6d4', '#d2eef2')
MUD = ramp('#110c13', '#1d151d', '#2c2029', '#3f2e36', '#554044', '#6e5554', '#8a6f68', '#a88c7e')
ROOT = ramp('#170f12', '#281a1a', '#3f2a24', '#5a3e30', '#78563e', '#987252', '#b89270')
REEDS = ramp('#1c1a12', '#33301c', '#4f4a26', '#706a34', '#948c48', '#b8b064', '#d8d48c')
CATTAIL = ramp('#1e1210', '#36201a', '#523024', '#704430')
MIRROR = ramp('#1a1e3c', '#30385e', '#525e88', '#8090b6', '#b4c2e0', '#e2ecfc', '#ffffff')
LEGS = ramp('#0e0f1c', '#191b2e', '#272a44', '#3a3e5e', '#555a7c')
BEAK = ramp('#221c2a', '#3c3040', '#5e4e58', '#8a7676', '#b8a498', '#e0d2c0')

# =====================================================================================
# Wisp: a marsh lantern that has outlived its post. The flame has a face; mist trails under it
# =====================================================================================
def _lantern_cap(cv, o, a):
    def q(x, y): return rot((x, y), a, o)
    ring = cv.um(circles=[(*q(0, -11.2), 2.5)]) & ~cv.um(circles=[(*q(0, -11.2), 1.1)])
    cv.add(ring, IRONW, round=1, bias=0.12, noise=0)
    cap = cv.um([spline([q(-11.5, 0.4), q(-8.5, -3.6), q(-3, -7.8), q(0, -9.4), q(3, -7.8), q(8.5, -3.6), q(11.5, 0.4), q(9.5, 2.0), q(-9.5, 2.0)], 4)])
    cv.add(cap, IRONW, round=4, contrast=1.25, bias=0.0, frame=cv.fr(o, a), noise=0.08, nscale=3)
    cv.add(cv.um([[q(-11, 0.0), q(11, 0.0), q(9.6, 2.2), q(-9.6, 2.2)]]) & cap, [IRONW[1], IRONW[2]], line=False, bias=0.0, noise=0)
    cv.add(cv.um([[q(-0.7, -8.6), q(0.7, -8.6), q(1.0, -0.4), q(-1.0, -0.4)]]) & cap, [IRONW[2]], line=False)

def _lantern_base(cv, o, a):
    def q(x, y): return rot((x, y), a, o)
    cv.add(cv.um(circles=[(*q(0, 4.4), 1.7)]), IRONW, round=1, bias=0.05, noise=0)
    cv.add(cv.um([[q(-9.5, -1.6), q(9.5, -1.6), q(6.5, 2.8), q(-6.5, 2.8)]]), IRONW, round=3, contrast=1.2, bias=-0.04, frame=cv.fr(o, a), noise=0.06)

def wisp(cv, spec, P, ph=0.0):
    """pose keys: hip (the flame's heart), lean (the lantern swings: negative throws its foot forward), sx, sy (stretch), fl (how tall the
    flame burns), tail (the mist's end, from the heart), eyes (0 hollow, 1 narrow, 2 wide, 3 shut), mouth, capa, capd (the cap knocked askew),
    wrap (mist drawn round the front), gather (a cast's motes), dead"""
    b = _Body(); GL = R['cyan']; sn = lambda o=0.0: math.sin(ph + o)
    C = P['hip']; la = math.radians(P.get('lean', 0.0)); sx, sy = P.get('sx', 1.0), P.get('sy', 1.0)
    fl = P.get('fl', 1.0); w = P.get('sway', 0.0); g = _gather(P)
    cv.glowc = GLOWC['cyan']; cv.glowa = P.get('glow', 115)
    def q(x, y): return rot((x * sx, y * sy), la, C)
    if P.get('dead', 0) > 0.5:                                   # the light is out: a cold lantern on its side in a last curl of mist
        gx = C[0]; C = (gx, -11.6); la = math.radians(-97)
        cv.add(cv.um([spline([(gx - 34, -1.2), (gx - 20, -4.6), (gx - 2, -3.4), (gx + 16, -5.0), (gx + 31, -1.2), (gx + 18, 0.6), (gx - 18, 0.6)], 4)]), MIST[1:6], round=3, bias=-0.12, noise=0.12, nscale=3, dither=0.1)
        cv.add(cv.um([[q(-9, -10.5), q(9, -10.5), q(9, 11), q(-9, 11)]]), [(13, 20, 34), (20, 31, 48), (30, 45, 66)], round=4, bias=-0.1, noise=0.06)   # dark glass
        cv.add(cv.um([[q(-6, -8), q(-3.4, -8), q(2.6, 9), q(0, 9)]]), [(38, 56, 80)], line=False, cast=False)                                           # a dull shine on it
        _lantern_base(cv, q(0, 12.4), la)
        for x in (-9.6, 9.6): cv.add(cv.ulimb(q(x, 10.6), q(x * 0.92, -10), 0.75, 0.75), IRONW, round=1, bias=0.02, noise=0, cast=False)
        for i, (x, y) in enumerate([(-2.6, -25.6), (-5.0, -28.4), (-4.4, -31.6), (-1.4, -33.2)]):                                                       # the chain
            c = q(x, y); cv.add(cv.um(circles=[(c[0], min(c[1], -1.2), 1.0)]), IRONW, round=1, bias=0.1, noise=0, cast=False)
        _lantern_cap(cv, q(0, -11), la)
        sm = [q(-11, -2), (gx + 2, -27), (gx - 1.4, -33), (gx + 1.6, -39), (gx - 0.4, -45)]                                                             # smoke where the flame was
        cv.add(cv.um([ribbon(sm[1:], [1.5, 1.3, 0.9, 0.3])]), MIST[2:6], round=1, bias=-0.06, noise=0, line=False, cast=False)
        b.points = dict(head=C, chest=C, eye=q(-1.6, 4), tip=q(0, -14), hand=q(0, 12))
        return b
    # the mist it trails
    tv = P.get('tail', (-16, 30)); root = q(0, 12)
    T = (C[0] + tv[0] + w * 5, min(C[1] + tv[1], -3)); tu, tl = _unit(root, T); tn = (-tu[1], tu[0])
    for i, (o, wd, k, so, cu) in enumerate([(-4.5, 2.6, 0.66, 2.0, -7.0), (4.5, 2.4, 0.78, 0.9, 6.0), (0.0, 4.0, 1.0, 0.0, -4.0)]):
        e = (root[0] + (T[0] - root[0]) * k + tn[0] * (o + cu), min(root[1] + (T[1] - root[1]) * k + tn[1] * (o + cu), -2))
        m1 = (root[0] + (T[0] - root[0]) * k * 0.36 + tn[0] * (o * 0.9 + 2.2 * sn(so)), root[1] + (T[1] - root[1]) * k * 0.36 + tn[1] * (o * 0.9 + 2.2 * sn(so)))
        m2 = (root[0] + (T[0] - root[0]) * k * 0.74 + tn[0] * (o * 0.4 - 2.6 * sn(so + 1.2)), min(root[1] + (T[1] - root[1]) * k * 0.74 + tn[1] * (o * 0.4 - 2.6 * sn(so + 1.2)), -2))
        cv.add(cv.um([ribbon([q(o * 0.6, 10), m1, m2, e], [wd * 0.9, wd, wd * 0.62, 0.3])]), MIST[2:], round=3, contrast=0.9, bias=-0.12 + 0.08 * i, noise=0.12, nscale=3, dither=0.1)
    for (k, r, so) in [(1.16, 1.9, 0.4), (1.36, 1.2, 1.7)]:
        cv.add(cv.um(circles=[(root[0] + (T[0] - root[0]) * k + 1.5 * sn(so), min(root[1] + (T[1] - root[1]) * k, -2.5), r)]), MIST[2:], round=2, bias=0.02, noise=0)
    # a cast's motes, drawn in from all round (the lure)
    if g > 0:
        for i in range(6):
            a = i * math.pi / 3 + ph * 0.9; rr = 34 - 15 * g
            c = (C[0] + math.cos(a) * rr * 1.1, C[1] - 6 + math.sin(a) * rr * 0.8)
            cv.add(cv.um(circles=[(c[0], c[1], 1.3 + 1.2 * g)]), GL[1:], line=False, emissive=True, noise=0, cast=False)
        if g > 0.8: _star(cv, q(0, -4), 30, GL, 0.0, 0.12)
    # the chain it broke from its post
    cb = q(0, -24); cd = P.get('capd', (0.0, 0.0)); ca = la + math.radians(P.get('capa', 0.0))
    co = (q(0, -11)[0] + cd[0], q(0, -11)[1] + cd[1])
    # the flame: three tongues that lick round the cap
    tr = -w * 4.5
    def tongue(bl, br, tip, RM, bias):
        md = _lerp(_lerp(bl, br, 0.5), tip, 0.55)
        n = _unit(bl, br)[0]; hw = math.hypot(br[0] - bl[0], br[1] - bl[1]) * 0.42
        cv.add(cv.um([spline([bl, (md[0] - n[0] * hw, md[1] - n[1] * hw), tip, (md[0] + n[0] * hw, md[1] + n[1] * hw), br], 5)]), RM, line=False, emissive=True, round=4, bias=bias, noise=0.08, nscale=3, dither=0.12, cast=False)
    DEEP = [(20, 120, 176), (30, 160, 212), GL[0]]
    tips = [q(-12.5 + tr * 0.7 + 1.4 * sn(3.2), -22 * fl - 1.5 * sn(1.4)), q(1.5 + tr + 2.0 * sn(2.1), -32 * fl - 2.2 * sn(0.5)), q(12.0 + tr * 0.6 + 1.2 * sn(1.0), -20 * fl - 1.2 * sn(2.6))]
    tongue(q(-13, 3), q(-3, -4), tips[0], DEEP, 0.0)
    tongue(q(3, -4), q(13, 3), tips[2], DEEP, 0.0)
    tongue(q(-8, -4), q(8, -4), tips[1], DEEP, 0.02)
    body = cv.um([spline([q(0, 12.6), q(8.6, 10), q(12.8, 2), q(11.4, -6.5), q(0, -11), q(-11.4, -6.5), q(-12.8, 2.4), q(-8.8, 10)], 5)])
    cv.add(body, DEEP, line=False, emissive=True, round=6, bias=0.04, noise=0.08, nscale=3, dither=0.12, frame=cv.fr(C, la))
    inner = [q(-0.5 + tr * 0.5 + 1.2 * sn(2.4), -23 * fl), q(-7 + tr * 0.3, -14 * fl), q(7.5 + tr * 0.3, -13 * fl)]
    tongue(q(-5.5, -5), q(5.5, -5), inner[0], [GL[0], GL[1]], 0.08)
    # the heart of it, and the face that looks out
    fa = la * 0.3
    def fq(x, y): return rot((x * sx, y * sy), fa, C)
    core = cv.um([spline([fq(0, -9.6), fq(6.6, -6.4), fq(9.0, 0.5), fq(6.2, 7.4), fq(0, 9.6), fq(-6.2, 7.4), fq(-9.0, 0.5), fq(-6.6, -6.4)], 5)])
    cv.add(core, [GL[0], GL[1], GL[2], (255, 255, 255)], line=False, emissive=True, round=6, bias=0.16, noise=0.05, cast=False)
    FACE = [(34, 128, 172)]; eyes = int(round(P.get('eyes', 0))); mo = P.get('mouth', 0.0)
    for (ex, ey, z) in [(1.6, -1.6, 1.0), (6.6, -1.9, 0.78)]:
        if eyes == 0: m = cv.um([[fq(ex - 1.5 * z, ey - 2.2), fq(ex + 0.3 * z, ey - 3.2), fq(ex + 1.7 * z, ey - 1.6), fq(ex + 1.5 * z, ey + 2.2), fq(ex, ey + 3.3), fq(ex - 1.5 * z, ey + 1.6)]])
        elif eyes == 1: m = cv.um([[fq(ex - 1.9 * z, ey - 2.6), fq(ex + 1.9 * z, ey - 0.6), fq(ex + 1.7 * z, ey + 1.6), fq(ex - 1.6 * z, ey + 1.0)]])
        elif eyes == 2: m = cv.um([_ell(fq(ex, ey), 2.1 * z, 2.9, fa, 12)])
        else: m = cv.um([[fq(ex - 2.0 * z, ey - 0.3), fq(ex + 2.0 * z, ey - 1.1), fq(ex + 2.0 * z, ey + 0.1), fq(ex - 2.0 * z, ey + 0.9)]])
        cv.add(m & core, FACE, line=False, cast=False)
    if mo > 0.25: cv.add(cv.um([_ell(fq(4.4, 4.6), 1.3 + 1.2 * mo, 0.9 + 2.0 * mo, fa, 10)]) & core, FACE, line=False, cast=False)
    else: cv.add(cv.um([[fq(2.6, 4.2), fq(6.4, 3.8), fq(6.4, 4.8), fq(2.6, 5.2)]]) & core, FACE, line=False, cast=False)
    # the lantern it wears: a foot, two ribs, the cap, three links of chain
    _lantern_base(cv, q(0, 12.4), la)
    for x in (-9.6, 9.6):
        cv.add(cv.ulimb(q(x, 10.6), (co[0] + rot((x * 0.92, 1.0), ca)[0], co[1] + rot((x * 0.92, 1.0), ca)[1]), 0.75, 0.75), IRONW, round=1, bias=0.02, noise=0, cast=False)
    ring = rot((0, -11.2), ca, co)
    for i, (dx, dy) in enumerate([(-1.2, -3.4), (-3.4, -6.6), (-6.4, -8.8)]):
        c = (ring[0] + dx - w * (1.5 + 1.5 * i) + 0.6 * sn(1.0 + i), ring[1] + dy + 0.5 * sn(2.0 + i))
        cv.add(cv.um(circles=[(c[0], c[1], 1.0)]), IRONW, round=1, bias=0.1, noise=0, cast=False)
    _lantern_cap(cv, co, ca)
    # mist drawn round the front (the guard)
    wr = P.get('wrap', 0.0)
    if wr > 0.3:
        for i, (y0, ln, so) in enumerate([(-9, 1.0, 0.3), (1, 1.15, 1.6), (10, 0.95, 2.8)]):
            cs = [q(-16, y0 + 4), q(2, y0 + 7 + 1.2 * sn(so)), q(17 * ln, y0 + 1), q(19 * ln, y0 - 7)]
            cv.add(cv.um([ribbon(cs, [0.6, 3.2, 3.0, 0.5])]), MIST[1:], round=3, contrast=0.9, bias=0.0, noise=0.1, nscale=3, dither=0.08)
    # the dart's streaks, and the flare where it lands
    sm = P.get('smear')
    if sm and sm[0] == 0:
        for (o, ln, wd) in [(-9, 30, 1.6), (0, 44, 2.4), (8, 28, 1.5)]: _streak(cv, (C[0] - 16 - ln, C[1] + o * 0.8 + 6), (C[0] - 12, C[1] + o + 2), wd, GL)
    if sm and sm[0] == 1:
        _arc(cv, (C[0] - 2, C[1] + 1), 26, -62, 62, 1.0, GL, thick=0.5)
        _star(cv, (C[0] + 23, C[1] + 2), 9, GL, 0.0, 0.25)
    b.points = dict(head=C, chest=C, eye=fq(4.2, -1.6), tip=q(13, 0) if not sm else (C[0] + 24, C[1] + 2), hand=q(10, 6))
    return b

def WP(**kw):
    d = dict(lean=0.0, sx=1.0, sy=1.0, fl=1.0, tail=(-16, 30), eyes=0, mouth=0.0, capa=0.0, capd=(0.0, 0.0), sway=0.0, gather=0.0, wrap=0.0, dead=0); d.update(kw); return d

WISP_POSES = dict(
    guard=WP(hip=(0, -47), grip=(13, -47)),
    wind=WP(hip=(-13, -55), grip=(0, -55), lean=18, sx=0.92, sy=1.08, fl=1.15, tail=(8, 30), eyes=1, sway=0.6),
    swing=WP(hip=(14, -46), grip=(28, -46), lean=-46, sx=0.9, sy=1.16, fl=1.25, tail=(-34, 10), eyes=1, mouth=0.6, sway=-0.4),
    hit=WP(hip=(34, -42), grip=(48, -42), lean=-60, sx=1.06, sy=0.96, fl=1.45, tail=(-38, 4), eyes=1, mouth=1.0, sway=-1.0),
    back=WP(hip=(16, -46), grip=(30, -46), lean=-18, tail=(-26, 22), sway=-0.4),
    cast=WP(hip=(-2, -57), grip=(12, -57), lean=4, sx=1.05, sy=1.05, fl=1.55, tail=(-6, 38), eyes=2, mouth=0.8, gather=1.0, sway=0.3),
    hurt=WP(hip=(-14, -46), grip=(0, -46), lean=34, sx=1.12, sy=0.86, fl=0.55, tail=(24, 20), eyes=3, mouth=0.7, capa=-30, capd=(-4, -3), sway=1.3),
    dash=WP(hip=(20, -42), grip=(34, -42), lean=-54, sx=0.86, sy=1.24, fl=1.3, tail=(-40, 6), eyes=1, sway=-1.4),
    block=WP(hip=(-4, -44), grip=(10, -44), lean=6, sx=0.94, sy=0.9, fl=0.42, tail=(-4, 26), eyes=3, capd=(0, 3.5), wrap=1.0),
    kneel=WP(hip=(-2, -21), grip=(12, -21), lean=-16, sx=1.0, sy=0.84, fl=0.3, tail=(-24, 14), eyes=3, mouth=0.3, capa=26, capd=(4, 2)),
    down=WP(hip=(0, -8), grip=(12, -6), dead=1),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 0, 1.0),
)

WISP = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=wisp, poses=WISP_POSES, bob=2.2,
            portrait=_portrait(wisp, WISP_POSES['guard'], 'head', 0.72, 1, -5), body_box=dict(top=106, w=42, cx=0, cy=64))

# =====================================================================================
# Bog Shambler: a hunched heap of mud bound with roots, reeds growing from its back
# =====================================================================================
def shambler(cv, spec, P, ph=0.0):
    """pose keys: hip, lean, head, grip (the near fist), off (the far fist), footF, footB, melt (0 standing .. 1 a heap),
    maw (the mouth), crack (the light in its chest), splash (mud thrown where the fist lands), gather, dead"""
    b = _Body(); GL = R['glowviolet']; sn = lambda o=0.0: math.sin(ph + o)
    H = P['hip']; la = math.radians(P.get('lean', 24)); w = P.get('sway', 0.0)
    melt = P.get('melt', 0.0); dead = P.get('dead', 0) > 0.5; g = _gather(P)
    vs, hs = 1 - 0.6 * melt, 1 + 0.3 * melt; br = 0.9 * sn()
    cv.glowc = GLOWC['glowviolet']; cv.glowa = P.get('glow', 115)
    def tor(x, y): return rot((x * hs, y * vs), la, H)
    MF = dark(MUD, 8, 0.78); RF = dark(ROOT, 7, 0.78); TF = cv.fr(H, la)
    MUDK = dict(noise=0.2, nscale=4, dither=0.06)
    shN, shF = tor(-3, -66), tor(13, -62); UA, FA = 40, 42
    g1 = _gnd(reach(shN, P['grip'], UA + FA - 1), -11); g2 = _gnd(reach(shF, P['off'], UA + FA - 1), -11)
    elN = ik(shN, g1, UA, FA, P.get('bendN', 1)); elF = ik(shF, g2, UA, FA, P.get('bendF', 1))
    elN, elF = _gnd(elN, -9), _gnd(elF, -9)

    # reeds and a dead branch on its back
    for i, (x, y, ln, a0, cat) in enumerate([(-30, -58, 32, -118, 1), (-22, -74, 40, -104, 0), (-12, -83, 30, -94, 1), (-35, -46, 24, -132, 0), (-3, -85, 22, -82, 0), (-26, -68, 27, -122, 0), (-17, -80, 44, -98, 1)]):
        b0 = tor(x, y); a = math.radians(a0 * (1 - melt) - 172 * melt) + la * 0.6
        tip = _gnd((b0[0] + math.cos(a) * ln - w * 5 + 1.4 * sn(i), b0[1] + math.sin(a) * ln), -1.5)
        mid = _gnd((_lerp(b0, tip, 0.5)[0] + 2.0 - w * 1.5, _lerp(b0, tip, 0.5)[1] - 1.0), -1.5)
        cv.add(cv.um([ribbon([b0, mid, tip], [1.2, 1.0, 0.35])]), REEDS if i % 2 else dark(REEDS, 7, 0.8), round=1, bias=0.02, noise=0, cast=False)
        if cat: cv.add(cv.ulimb(_lerp(mid, tip, 0.25), _lerp(mid, tip, 0.8), 2.0, 1.8), CATTAIL, round=2, bias=0.1, noise=0.1, nscale=2)
    br0 = tor(-30, -52)
    for (pts, ws) in [([(0, 0), (-9, -10), (-12, -24), (-20, -32)], [2.6, 2.2, 1.6, 0.5]), ([(-11, -18), (-6, -28), (-8, -36)], [1.4, 1.1, 0.4])]:
        cs = [_gnd((br0[0] + rot(q, la * 0.5 - melt * 1.0)[0] * hs, br0[1] + rot(q, la * 0.5 - melt * 1.0)[1]), -1.5) for q in pts]
        cv.add(cv.um([ribbon(cs, ws)]), RF, round=2, bias=0.04, noise=0.1, nscale=2)

    def arm(sh, el, gp, far):
        C = MF if far else MUD; Rt = RF if far else ROOT
        ua = math.atan2(el[1] - sh[1], el[0] - sh[0]); fa = math.atan2(gp[1] - el[1], gp[0] - el[0])
        cv.add(cv.um(circles=[(sh[0], sh[1], 13.5)]), C, round=7, bias=-0.02, seed=3 + far, **MUDK)
        cv.add(cv.ulimb(sh, el, 11.5, 9.0), C, round=6, bias=-0.06, frame=cv.fr(sh, ua), seed=5 + far, **MUDK)
        cv.add(cv.ulimb(el, gp, 9.0, 11.0), C, round=6, bias=-0.04, frame=cv.fr(el, fa), seed=7 + far, **MUDK)
        for i, t in enumerate((0.2, 0.52, 0.84)):                                            # drips
            c = _lerp(el, gp, t); ln = 5 + 3 * ((i * 7) % 3) + 1.5 * sn(i)
            cv.add(cv.um([[(c[0] - 2.2, c[1] + 5), (c[0] + 2.2, c[1] + 5), (c[0] + 0.3 - w * 1.5, min(c[1] + 9 + ln, -0.5))]]), C, round=1, bias=-0.12, noise=0)
        for t in (0.22, 0.5, 0.78):                                                          # roots bound round the forearm
            c = _lerp(el, gp, t); r = 9.4 + 2 * t
            cv.add(cv.ulimb(rot((-1.5, -r), fa, c), rot((2.5, r), fa, c), 1.4, 1.4), Rt, round=1, bias=0.06, noise=0.05)
        fist = cv.um([jag(_ell(gp, 13, 12, fa, 14), 1.6, 5)])
        cv.add(fist, C, round=7, contrast=1.1, bias=0.0, seed=9 + far, **MUDK)
        for k in (-0.75, -0.1, 0.55):
            qk = rot((11.5, 0), fa + k - 0.2, gp); cv.add(cv.um(circles=[(qk[0], min(qk[1], -3), 3.4)]), Rt, round=2, bias=0.04, noise=0.08)

    def leg(hj, ft, far):
        C = MF if far else MUD; Rt = RF if far else ROOT
        kn = ik(hj, ft, 17, 16, -1); kn = (kn[0], min(kn[1], -5))
        cv.add(cv.ulimb(hj, kn, 10.5, 8.5), C, round=5, bias=-0.08, seed=11, **MUDK); cv.add(cv.ulimb(kn, ft, 8.5, 7.5), C, round=5, bias=-0.08, seed=12, **MUDK)
        cv.add(cv.um([spline([(ft[0] - 8, ft[1] + 4), (ft[0] - 7.5, ft[1] - 3), (ft[0] + 2, ft[1] - 5.5), (ft[0] + 10, ft[1] - 1.5), (ft[0] + 14, ft[1] + 4)], 4)]), C, round=3, bias=-0.04, seed=13, **MUDK)
        for dx in (3, 8, 12.5): cv.add(cv.ulimb((ft[0] + dx - 3, ft[1] + 0.6), (ft[0] + dx + 2.4, ft[1] + 3.2), 1.6, 1.0), Rt, round=1, bias=0.05, noise=0)

    arm(shF, elF, g2, True)
    if melt < 0.8: leg(tor(-8, 2), P['footB'], True)
    # the heap it drags behind and under it
    hx = H[0]
    skirt = cv.um([spline([tor(-34, -34), (hx - 42 - 8 * melt, -15), (hx - 52 - 14 * melt - w * 3, -4), (hx - 44 - 12 * melt, 0.5), (hx + 18 + 16 * melt, 0.5), (hx + 24 + 18 * melt, -7), tor(18, -6), tor(0, -20)], 5)])
    cv.add(skirt, MF, round=8, bias=-0.04, seed=21, **MUDK)
    pts = [(-22, 6), (-34, -16), (-38, -44), (-32, -68), (-16, -84 - br), (4, -86 - br), (20, -74), (27, -52), (25, -26), (16, 2), (-2, 10)]
    body = cv.um([spline([tor(*q) for q in pts], 6)])
    cv.add(body, MUD, round=14, contrast=1.05, bias=-0.06, frame=TF, seed=23, noise=0.22, nscale=5, dither=0.06)
    # wet sheets of mud sliding off the hump, each with a dripping edge
    for (top, lo0, lo1, n, dp, sd, bi) in [([(-36, -46), (-31, -68), (-15, -84), (5, -85), (19, -72)], (21, -58), (-37, -34), 6, 9, 31, 0.05),
                                             ([(-30, -22), (-20, -30), (0, -34), (20, -30)], (25, -14), (-28, -6), 5, 8, 37, -0.02)]:
        T = spline([tor(*q) for q in top], 5, closed=False)
        m = cv.um([T + ragged(tor(*lo0), tor(*lo1), n, dp * vs, sd, (0.25, -1))]) & body
        cv.add(m, MUD, round=5, bias=bi, frame=TF, seed=sd, line=True, linec=MUD[1], cast=False, **MUDK)
    # roots that hold it together
    for (pts2, ws) in [([(-33, -8), (-28, -38), (-10, -58), (10, -64), (24, -56)], [2.8, 2.4, 2.0, 1.7, 1.0]), ([(22, -4), (11, -24), (15, -42), (26, -48)], [2.4, 2.0, 1.6, 0.9]),
                       ([(-38, -50), (-48, -57), (-47, -70), (-35, -68)], [1.8, 1.8, 1.6, 1.2])]:
        cv.add(cv.um([ribbon([tor(*q) for q in pts2], ws)]), ROOT, round=2, bias=0.02, noise=0.1, nscale=2.5, frame=TF)
    # moss over the hump, a few pale caps
    moss = cv.um([jag(spline([tor(-33, -60), tor(-20, -82), tor(0, -88), tor(14, -80), (tor(2, -74)), tor(-10, -70), tor(-22, -56)], 4), 2.4, 3)])
    cv.add(moss, R['moss'], round=4, bias=0.08, noise=0.3, nscale=2.0, dither=0.1, frame=TF, seed=41)
    for (x, y, ln) in [(-28, -58, 9), (-18, -64, 12), (-8, -70, 7)]:
        s0 = tor(x, y); cv.add(cv.um([ribbon([s0, (s0[0] - 1 - w, s0[1] + ln * 0.5), (s0[0] - 0.4 - w * 2, min(s0[1] + ln, -1))], [1.5, 1.3, 0.4])]), R['moss'], round=1, bias=0.0, noise=0.1, nscale=2, cast=False)
    for (x, y, r) in [(8, -84, 3.0), (13, -80, 2.2)]:
        c = tor(x, y); cv.add(cv.ulimb((c[0], c[1] + 3.5), (c[0], c[1]), 0.9, 0.9), R['bone'], round=1, noise=0, bias=-0.1)
        cv.add(cv.um([[(c[0] - r, c[1] + 0.6), (c[0] - r * 0.6, c[1] - r * 0.8), (c[0] + r * 0.6, c[1] - r * 0.8), (c[0] + r, c[1] + 0.6)]]), R['bone'], round=2, bias=0.05, noise=0)
    # the light in its chest
    ck = P.get('crack', 0.0); hc = tor(15, -34)
    if not dead:
        rs = np.random.RandomState(7)
        for i in range(5):
            a = la - 2.6 + i * 1.05; ln = 3.5 + (4 + 11 * ck) * (0.6 + 0.4 * rs.rand()); wd = 0.7 + 1.0 * ck
            m1 = rot((ln * 0.5, 1.6 * (1 if i % 2 else -1)), a, hc); e = rot((ln, 0), a, hc)
            cv.add(cv.um([[rot((0, -wd), a, hc), m1, e, (m1[0] + 0.8, m1[1] + 0.8), rot((0, wd), a, hc)]]) & body, GL, line=False, emissive=True, cast=False)
        cv.add(cv.um(circles=[(hc[0], hc[1], 1.6 + 2.4 * ck)]) & body, GL[1:], line=False, emissive=True, cast=False)
    # the head: a lump sunk between the shoulders, two eyes in a hollow under a brow of root
    ha = la * 0.4 + math.radians(P.get('head', 0)); Hc = tor(25, -57)
    def hd(x, y): return rot((x, y), ha, Hc)
    head = cv.um([spline([hd(-10, -8), hd(0, -11.5), hd(9, -8.5), hd(13.5, -1), hd(11, 7.5), hd(3, 11), hd(-8, 9), hd(-12, 1)], 5)])
    cv.add(head, MUD, round=6, bias=0.04, frame=cv.fr(Hc, ha), seed=43, **MUDK)
    hollow = cv.um([spline([hd(-3.5, -4), hd(4, -6.4), hd(12, -3.5), hd(12.6, 1.4), hd(8, 3.8), hd(-0.5, 3.2)], 4)]) & head
    cv.add(hollow, [MUD[0]], line=False, cast=False)
    for (ex, ey, rx, ry) in [(3.6, -1.3, 2.9, 2.1), (9.6, -1.6, 2.0, 1.7)]:
        if dead: cv.add(cv.um([[hd(ex - rx, ey - 0.3), hd(ex + rx, ey - 0.3), hd(ex + rx, ey + 0.5), hd(ex - rx, ey + 0.5)]]) & head, [MUD[2]], line=False, cast=False)
        else: cv.add(cv.um([[hd(ex - rx, ey - ry * 0.9), hd(ex + rx, ey - ry * 0.3), hd(ex + rx * 0.8, ey + ry), hd(ex - rx * 0.7, ey + ry * 0.8)]]) & head, GL, line=False, emissive=True, cast=False)
    cv.add(cv.um([ribbon([hd(-7, -4.5), hd(1, -8.6), hd(9, -7.6), hd(14.5, -3.4)], [1.9, 2.1, 1.9, 1.0])]), ROOT, round=2, bias=0.04, noise=0.08)
    mw = P.get('maw', 0.0)
    mouth = [hd(0.5, 6.0), hd(3.2, 5.0 - 0.3), hd(5.4, 6.4), hd(8.0, 5.0), hd(10.4, 5.8), hd(11.6, 4.6), hd(11.0, 6.4 + 3.6 * mw), hd(8.2, 7.2 + 5 * mw), hd(5.6, 7.0 + 4 * mw), hd(3.0, 7.6 + 5 * mw), hd(0.6, 7.0 + 2 * mw)]
    cv.add(cv.um([mouth]), [MUD[0]], line=False, cast=False)
    if mw > 0.5 and not dead: cv.add(cv.um([[hd(3.6, 6.8), hd(9.6, 6.4), hd(9.0, 6.6 + 3 * mw), hd(4.2, 7.0 + 3 * mw)]]), [tuple(int(c * 0.5) for c in GL[0])], line=False, cast=False)
    if melt < 0.8: leg(tor(8, 2), P['footF'], False)
    arm(shN, elN, g1, False)
    # mud thrown up where the fist lands; the light gathered between raised fists
    if P.get('splash', 0) > 0.5:
        for i, (dx, dy, r) in enumerate([(-18, -9, 2.6), (-11, -19, 2.0), (4, -24, 2.4), (15, -17, 3.0), (22, -7, 2.0), (26, -20, 1.4), (-22, -22, 1.3)]):
            cv.add(cv.um(circles=[(g1[0] + dx, g1[1] + 6 + dy, r)]), MUD, round=2, bias=0.0, noise=0.1)
        for (x0, x1) in [(-30, -13), (15, 34)]:
            cv.add(cv.um([[(g1[0] + x0, -0.6), (g1[0] + (x0 + x1) / 2, -4.2), (g1[0] + x1, -0.6)]]), GL, line=False, emissive=True, cast=False)
    if g > 0:
        o = (_lerp(g1, g2, 0.5)[0], min(g1[1], g2[1]) - 12)
        cv.add(cv.um(circles=[(o[0], o[1], 3 + 7 * g)]), GL + [(255, 255, 255)], line=False, emissive=True, round=4, bias=0.2, noise=0, cast=False)
        if g > 0.8: _star(cv, o, 20, GL, 0.4, 0.16)
    sm = P.get('smear')
    if sm: _arc(cv, shN, UA + FA + 10, sm[0], sm[1], sm[2], GL)
    b.points = dict(head=Hc, chest=tor(8, -44), eye=hd(5, -1.4), tip=g1, hand=g1)
    return b

def SP(**kw):
    d = dict(lean=24, head=0, footF=(12, -4), footB=(-22, -4), sway=0.0, melt=0.0, maw=0.0, crack=0.0, splash=0.0, gather=0.0, dead=0); d.update(kw); return d

SHAMBLER_POSES = dict(
    guard=SP(hip=(-6, -30), grip=(32, -15), off=(52, -19)),
    wind=SP(hip=(-12, -32), lean=4, head=-10, grip=(-22, -136), off=(42, -40), footF=(10, -4), sway=0.7, maw=0.5),
    swing=SP(hip=(-2, -30), lean=22, head=-4, grip=(56, -112), off=(40, -24), footF=(18, -4), sway=-0.5, maw=1.0),
    hit=SP(hip=(4, -26), lean=44, head=6, grip=(72, -13), off=(44, -16), footF=(22, -4), sway=-1.2, maw=1.0, splash=1.0),
    back=SP(hip=(0, -28), lean=34, grip=(56, -14), off=(46, -18), footF=(18, -4), sway=-0.4),
    cast=SP(hip=(-8, -32), lean=6, head=-14, grip=(6, -134), off=(44, -126), sway=0.5, maw=1.0, crack=1.0, gather=1.0),
    hurt=SP(hip=(-16, -30), lean=-8, head=-22, grip=(4, -34), off=(34, -70), footF=(8, -4), footB=(-30, -4), sway=1.3, maw=0.8),
    dash=SP(hip=(10, -28), lean=46, head=4, grip=(66, -40), off=(74, -54), footF=(26, -4), footB=(-34, -7), sway=-1.5, maw=0.6),
    block=SP(hip=(-8, -28), lean=20, head=8, grip=(42, -62), off=(48, -86), sway=0.2),
    kneel=SP(hip=(-4, -22), lean=44, head=30, grip=(42, -12), off=(56, -12), footF=(8, -4), melt=0.25, sway=0.3),
    down=SP(hip=(-6, -9), lean=4, head=24, grip=(44, -11), off=(58, -11), melt=1.0, dead=1),
    smear_swing=(-150, -44, 0.8), smear_hit=(-92, 34, 1.0),
)

SHAMBLER = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=shambler, poses=SHAMBLER_POSES, bob=0.9,
                portrait=_portrait(shambler, SHAMBLER_POSES['guard'], 'head', 0.62, -6, -4), body_box=dict(top=160, w=120, cx=6, cy=76))

# =====================================================================================
# Mirror Heron: a tall wader feathered in slivers of looking-glass
# =====================================================================================
def _shard(cv, o, a, L, wd, RMP, bias=0.0, glint=None, clip=None, skew=0.0, floor=None):
    def q(x, y):
        p = rot((x, y), a, o)
        return p if floor is None else (p[0], min(p[1], floor))
    m = cv.um([[q(0, -wd * 0.7), q(L * 0.55, -wd), q(L, skew * wd), q(L * 0.7, wd * 0.8), q(0, wd * 0.7)]])
    if clip is not None: m = m & clip
    cv.add(m, RMP, round=2, contrast=1.3, bias=bias, noise=0, frame=cv.fr(o, a), tex=lambda u, v: -0.06 * v)
    if glint: cv.add(cv.um([[q(L * 0.15, -0.55), q(L * 0.86, -0.35), q(L * 0.92, 0.3), q(L * 0.15, 0.55)]]) & m, glint, line=False, emissive=True, cast=False)
    return m

def heron(cv, spec, P, ph=0.0):
    """pose keys: hip (the body), tl (its tilt, degrees; negative lifts the breast), grip (the head), head (the beak's angle; positive dips),
    nk (the neck's S), fF, fB (near and far feet), wa0, wa1, wl (the wing's fan: from angle, to angle, length), beak (open), flash (the glare), dead"""
    b = _Body(); GL = R['glowwhite']; sn = lambda o=0.0: math.sin(ph + o)
    B = P['hip']; ba = math.radians(P.get('tl', -22)); G = P['grip']; ha = math.radians(P.get('head', 0)); w = P.get('sway', 0.0)
    dead = P.get('dead', 0) > 0.5; g = _gather(P); fl = None if not dead else -0.8
    wa0, wa1, wl = P.get('wa0', 150), P.get('wa1', 174), P.get('wl', 1.0)
    cv.glowc = GLOWC['glowwhite']; cv.glowa = P.get('glow', 115)
    MD = dark(MIRROR, 7, 0.74)
    def bp(x, y): return rot((x, y), ba, B)
    def hp(x, y): return rot((x, y), ha, G)
    lit = (not dead) and (g > 0.3 or P.get('flash', 0) > 0.5)

    def leg(ft, far):
        hj = bp(-5 + (3 if far else 0), 6); C = dark(LEGS, 5, 0.8) if far else LEGS
        ft = reach(hj, ft, 51.0); hk = ik(hj, ft, 24, 28, 1); hk = _gnd(hk, -2.5)
        cv.add(cv.ulimb(hj, hk, 2.3, 1.5), C, round=2, bias=0.05, noise=0)
        cv.add(cv.ulimb(hk, ft, 1.5, 1.25), C, round=2, bias=0.05, noise=0)
        cv.add(cv.um(circles=[(hk[0], hk[1], 2.1)]), C, round=1, bias=0.12, noise=0)
        if ft[1] > -5:
            for (dx, dy) in [(9.5, 1.4), (6.5, 2.2), (-4.5, 1.6)]: cv.add(cv.ulimb(ft, (ft[0] + dx, min(ft[1] + dy, 0.6)), 1.2, 0.7), C, round=1, bias=0.05, noise=0)
        else:
            a = math.atan2(ft[1] - hk[1], ft[0] - hk[0])
            for da in (-0.5, 0.0, 0.5): cv.add(cv.ulimb(ft, _gnd(rot((7.5, 0), a + da + 0.5, ft), 0.4), 1.1, 0.6), C, round=1, bias=0.05, noise=0)
        _shard(cv, hj, math.atan2(hk[1] - hj[1], hk[0] - hj[0]), 12, 3.2, MD if far else MIRROR, bias=-0.12, floor=fl)       # the feathered thigh

    def wing(far):
        S = bp(11 + (3 if far else 0), -6.5 - (2 if far else 0)); RM = MD if far else MIRROR
        Ls = [30, 38, 46, 50, 46, 39, 31]; bs = [-0.22, 0.1, -0.06, 0.24, -0.16, 0.14, 0.0]; n = len(Ls)
        order = range(n) if wa1 >= wa0 else range(n - 1, -1, -1)
        for i in order:
            t = i / (n - 1); a = math.radians(wa0 + (wa1 - wa0) * t + (6 if far else 0)) + 0.03 * sn(i)
            _shard(cv, S, a, Ls[i] * wl * (0.9 if far else 1.0), 3.5, RM, bias=bs[i] + (0.12 if lit else 0), glint=GL if (lit or i == 3) and not dead and not far else None, skew=0.4, floor=fl)
        for i in range(5):                                                                    # the coverts
            t = i / 4; a = math.radians(wa0 + (wa1 - wa0) * (0.1 + 0.8 * t) + (6 if far else 0))
            _shard(cv, S, a, (15 + 5 * math.sin(math.pi * t)) * wl, 3.0, RM, bias=[0.2, -0.1, 0.26, -0.2, 0.1][i], floor=fl)
        _shard(cv, rot((-5, 0), ba, S), ba + 0.1, 11, 4.2, RM, bias=0.2, skew=0.0, floor=fl)
        if lit and not far:
            for i in (1, 3, 5):
                a = math.radians(wa0 + (wa1 - wa0) * i / (n - 1)); c = rot((Ls[i] * wl * 0.8, 0), a, S)
                _star(cv, c, 4 + 9 * g, GL, 0.3 * i, 0.2)

    spread = abs(wa1 - wa0) > 40 and not (-80 < (wa0 + wa1) / 2 < 80)
    if spread or dead: wing(True)
    leg(P['fB'], True)
    # the tail
    for i, (da, ln, bi) in enumerate([(-10, 19, -0.2), (4, 22, 0.12), (17, 17, -0.05)]):
        _shard(cv, bp(-17, 2), ba + math.pi + math.radians(da) + 0.04 * sn(i) + w * 0.05, ln, 3.0, MIRROR, bias=bi, floor=fl)
    # the neck (under the body's breast), then the body
    N0 = bp(16, -5); Gb = hp(-4, 1.2); u, d = _unit(N0, Gb); n = (-u[1], u[0]); nk = P.get('nk', 9.0)
    c1 = (_lerp(N0, Gb, 0.3)[0] + n[0] * nk, _lerp(N0, Gb, 0.3)[1] + n[1] * nk); c2 = (_lerp(N0, Gb, 0.72)[0] - n[0] * nk * 0.75, _lerp(N0, Gb, 0.72)[1] - n[1] * nk * 0.75)
    neck = cv.um([ribbon([N0, _gnd(c1, -2.6), _gnd(c2, -2.4), _gnd(Gb, -2.4)], [5.0, 3.6, 2.7, 2.6], 7)])
    cv.add(neck, MIRROR, round=3, contrast=1.2, bias=0.02, noise=0.3, nscale=1.8, seed=5, dither=0.05)
    body = cv.um([spline([bp(-22, 2), bp(-14, -8), bp(0, -11), bp(14, -9), bp(21.5, -3), bp(17, 6), bp(4, 11), bp(-12, 9)], 6)])
    cv.add(body, MIRROR, round=8, contrast=1.1, bias=-0.1, frame=cv.fr(B, ba), noise=0.06)
    rs = np.random.RandomState(11)
    for r, y in enumerate((-6.5, -1.5, 3.5, 8.0)):                                             # the breast and flank: rows of small slivers
        for x in np.arange(16 - (r % 2) * 3.5, -20, -7.0):
            _shard(cv, bp(x, y), ba + math.pi - 0.12, 8.5, 2.6, MIRROR, bias=-0.26 + 0.5 * rs.rand(), clip=body)
    for i, (da, ln) in enumerate([(96, 15), (112, 18), (128, 13)]):                           # breast plumes
        _shard(cv, bp(15.5, 5), math.radians(da) + ba * 0.4 + w * 0.08, ln, 1.5, MIRROR, bias=0.16 - 0.14 * i, floor=fl)
    # the head: a crest of two long slivers, a dagger of a beak
    for (da, ln, bi) in [(-16, 24, 0.2), (4, 17, -0.12)]:
        _shard(cv, hp(-3.5, -2.4), ha + math.pi + math.radians(da) - w * 0.12 + 0.05 * sn(1), ln, 1.9, MIRROR, bias=bi, glint=GL if da < 0 and not dead else None, floor=fl)
    bo = P.get('beak', 0.0) * 0.36
    def jw(x, y): return hp(*rot((x - 4.0, y - 1.0), bo, (4.0, 1.0)))
    cv.add(cv.um([[jw(3.6, 0.6), jw(26, 1.5), jw(3.6, 3.1)]]), BEAK, round=2, bias=-0.08, noise=0)
    cv.add(cv.um([[hp(3.6, -2.7), hp(15, -1.4), hp(31, 1.0), hp(15, 1.2), hp(3.6, 1.2)]]), BEAK, round=2, contrast=1.2, bias=0.1, noise=0, frame=cv.fr(G, ha))
    head = cv.um([_ell(hp(0, 0), 6.4, 4.7, ha, 14)])
    cv.add(head, MIRROR, round=4, contrast=1.2, bias=0.06, noise=0.05)
    cv.add(cv.um([[hp(-5.6, -1.8), hp(5.6, -3.4), hp(6.2, -1.9), hp(-5.2, -0.4)]]) & head, [MIRROR[1]], line=False, cast=False)            # the dark eye-stripe
    if dead: cv.add(cv.um([[hp(0.4, -2.3), hp(3.4, -2.6), hp(3.4, -1.9), hp(0.4, -1.6)]]) & head, [MIRROR[0]], line=False, cast=False)
    else: cv.add(cv.um(circles=[(*hp(2.0, -1.9), 1.5)]), GL, line=False, emissive=True, cast=False)
    leg(P['fF'], False)
    wing(False)
    if dead:                                                                                   # slivers shed where it fell
        for (x, a, ln) in [(58, 0.2, 9), (-58, 2.9, 8), (70, -0.3, 6)]: _shard(cv, (B[0] + x, -1.6), a, ln, 1.6, MIRROR, bias=-0.1, floor=-0.6)
    sm = P.get('smear'); tip = hp(31, 1.0)
    if sm and sm[0] == 0:
        for (o, ln, wd) in [(-5, 40, 1.3), (0, 58, 2.0), (5, 36, 1.2)]: _streak(cv, hp(-ln, o * 1.6), hp(22, o * 0.5), wd, GL)
    if sm and sm[0] == 1:
        _streak(cv, hp(-36, 0.5), hp(30, 0.5), 2.2, GL); _star(cv, hp(33, 1), 11, GL, ha, 0.2)
    b.points = dict(head=G, chest=bp(6, 0), eye=hp(2.0, -1.9), tip=tip, hand=tip)
    return b

def HP(**kw):
    d = dict(tl=-22, head=8, nk=9.0, fF=(3, -2), fB=(-11, -2), wa0=150, wa1=174, wl=1.0, beak=0.0, sway=0.0, gather=0.0, flash=0, dead=0); d.update(kw); return d

HERON_POSES = dict(
    guard=HP(hip=(-8, -60), grip=(13, -106)),
    wind=HP(hip=(-13, -58), tl=-32, grip=(-6, -99), head=22, nk=15, sway=0.6),
    swing=HP(hip=(-4, -57), tl=-14, grip=(32, -86), head=14, nk=5, wa0=158, wa1=196, sway=-0.4),
    hit=HP(hip=(3, -53), tl=-2, grip=(52, -64), head=26, nk=1.5, wa0=170, wa1=226, wl=1.05, fB=(-16, -2), beak=0.4, sway=-1.0),
    back=HP(hip=(-2, -57), tl=-12, grip=(36, -88), head=18, nk=5, wa0=156, wa1=190, sway=-0.3),
    cast=HP(hip=(-8, -62), tl=-40, grip=(2, -116), head=-34, nk=7, wa0=196, wa1=292, wl=1.28, beak=1.0, gather=1.0, sway=0.4),
    hurt=HP(hip=(-15, -58), tl=-46, grip=(-20, -98), head=-44, nk=-7, wa0=184, wa1=246, wl=1.05, fF=(6, -16), fB=(-18, -2), beak=1.0, sway=1.2),
    dash=HP(hip=(6, -50), tl=4, grip=(48, -68), head=8, nk=2, wa0=164, wa1=208, wl=1.05, fF=(24, -2), fB=(-30, -9), sway=-1.4),
    block=HP(hip=(-8, -56), tl=-16, grip=(4, -86), head=34, nk=13, wa0=-74, wa1=58, wl=1.02, flash=1),
    kneel=HP(hip=(-6, -29), tl=8, grip=(32, -10), head=42, nk=-7, fF=(8, -2), fB=(-6, -2), wa0=122, wa1=160, wl=0.9),
    down=HP(hip=(-6, -11), tl=4, grip=(38, -5.5), head=8, nk=-1.5, fF=(-46, -2.5), fB=(-40, -6), wa0=176, wa1=250, wl=0.9, dead=1),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 0, 1.0),
)

HERON = dict(stance='custom', glow='glowwhite', pal=P(glow='glowwhite'), builder=heron, poses=HERON_POSES, bob=0.6,
             portrait=_portrait(heron, HERON_POSES['guard'], 'head', 0.62, 6, 8), body_box=dict(top=154, w=62, cx=-4, cy=80))

# =====================================================================================
# The Ferryman: a pole, a lantern, a boat of roots. Nobody has seen under the hood
# =====================================================================================
SHROUD = ramp('#0b0f14', '#131b22', '#1d2a32', '#2a3d44', '#3b5458', '#527070', '#739090')
BONE = ramp('#2e2a40', '#4c4660', '#736c84', '#a098a6', '#ccc4c4', '#eee8dc')
WATER = ramp('#05060e', '#0a0c1a', '#10142a', '#191f3e', '#252e56')
BRASS = ramp('#2a1608', '#4a280e', '#74431a', '#a0662a', '#c88c40', '#e8b866')

def ferryman(cv, spec, P, ph=0.0):
    """pose keys: hip, lean, head, grip (the pole hand), wang (the pole's angle), off (the lantern hand), lang (how the lantern swings, degrees
    from hanging), rock (the boat's tilt), rise (black water climbing), gather, dead"""
    b = _Body(); GL = R['glowgold']; sn = lambda o=0.0: math.sin(ph + o)
    H = P['hip']; la = math.radians(P.get('lean', 6)); w = P.get('sway', 0.0); dead = P.get('dead', 0) > 0.5; g = _gather(P)
    cv.glowc = GLOWC['glowgold']; cv.glowa = P.get('glow', 115)
    TL, UA, FA = 44, 24, 23
    def tor(x, y): return rot((x, y), la, H)
    neck = tor(1, -TL); ha = la * 0.4 + math.radians(P.get('head', 0)); hc = rot((4, -13), ha, neck)
    def hd(x, y): return rot((x, y), ha, hc)
    shN, shF = tor(-8, -TL + 6), tor(9, -TL + 5)
    wa = math.radians(P.get('wang', -80)); g1 = reach(shN, P['grip'], UA + FA - 1); g2 = reach(shF, P['off'], UA + FA - 1)
    def wp(x, y=0): return rot((x, y), wa, g1)
    elN = ik(shN, g1, UA, FA, -1); elF = ik(shF, g2, UA, FA, 1)
    SD = dark(SHROUD, 7, 0.76); rk = math.radians(P.get('rock', 0.0) + 1.2 * sn(0.5)); BO = (0, -1)
    def bq(x, y): return rot((x, y), rk, BO)
    rise = P.get('rise', 0.0)

    # the black water it floats on, wherever it goes
    pool = cv.um([_ell((0, 1.5), 86 + 6 * rise, 5.0, 0, 28)])
    cv.add(pool, WATER, round=3, bias=-0.05, noise=0.1, nscale=5, line=False)
    for (x, ln) in [(-62, 12), (-30, 8), (22, 14), (58, 9)]:
        cv.add(cv.um([[(x + 2 * sn(x), 1.6), (x + ln + 2 * sn(x), 1.6), (x + ln - 2 + 2 * sn(x), 2.6), (x + 2 + 2 * sn(x), 2.6)]]) & pool, [(150, 110, 50)] if not dead else [WATER[4]], line=False, cast=False)
    if rise > 0.05:                                                                             # Black Water: it climbs
        for i, (x, ht, so) in enumerate([(-78, 34, 0.0), (-52, 22, 1.2), (66, 28, 2.2), (88, 44, 3.1), (104, 20, 4.0)]):
            hh = ht * rise * (0.5 + 0.5 * max(g, 0.4)); tp = (x + 4 * sn(so) + 5, -hh)
            cv.add(cv.um([ribbon([(x, 1), (x - 3 + 2 * sn(so + 1), -hh * 0.5), tp], [4.4, 3.0, 0.4])]), WATER[1:] + [(60, 70, 120)], round=3, bias=0.05, noise=0.06)
            cv.add(cv.um(circles=[(tp[0] + 1, tp[1] - 3, 1.2)]), GL, line=False, emissive=True, cast=False)
    # the far gunwale and the ribs of the boat, behind him
    FARB = dark(ROOT, 7, 0.7)
    cv.add(cv.um([ribbon([bq(-58, -22), bq(-30, -15), bq(10, -14), bq(48, -20)], [2.4, 2.6, 2.6, 2.2])]), FARB, round=2, bias=0, noise=0.1, nscale=2)
    # the pole (behind the body when upright)
    def pole():
        cv.add(cv.ulimb(wp(-84), wp(88), 1.7, 1.3), ROOT, round=2, bias=0.1, linec=(14, 9, 22), noise=0.06)
        for x0 in (-60, -20, 30, 70): cv.add(cv.ulimb(wp(x0), wp(x0 + 3), 2.3, 2.3), BRASS, round=2, bias=0.0, noise=0)
        cv.add(cv.um([ribbon([wp(86, 0), wp(95, -2.5), wp(101, 3), wp(97, 9), wp(91, 7.4)], [1.6, 1.6, 1.5, 1.2, 0.5])]), IRONW, round=2, bias=0.1, noise=0)       # a boat-hook at the top
    # the far arm and the lantern on its chain
    def sleeve(sh, el, gp, C, hang):
        ua = math.atan2(el[1] - sh[1], el[0] - sh[0]); fa = math.atan2(gp[1] - el[1], gp[0] - el[0])
        cv.add(cv.ulimb(sh, el, 6.4, 5.6), C, round=4, bias=-0.06, noise=0.08, frame=cv.fr(sh, ua))
        cv.add(cv.ulimb(el, gp, 2.0, 1.7), BONE if C is SHROUD else dark(BONE, 6, 0.8), round=2, bias=0.0, noise=0)                                              # a thin wrist of bone
        ed = _lerp(el, gp, 0.72)
        sl = cv.um([[rot((-3, -6.4), fa, el), rot((0, -6), fa, ed), rot((2, 3), fa, ed)] + ragged((ed[0] - 1 - w * 2, min(ed[1] + hang, -4)), (el[0] - 2 - w * 2, min(el[1] + hang * 0.8, -4)), 3, 4, 17, (0, -1)) + [rot((-4, 5), fa, el)]])
        cv.add(sl, C, round=5, bias=-0.08, noise=0.08, frame=cv.fr(el, fa), folds=[(1.3, 0.6, 0.1, ph)])
        cv.add(cv.um(circles=[(gp[0], gp[1], 2.9)]), BONE if C is SHROUD else dark(BONE, 6, 0.8), round=2, bias=0.02, noise=0)
    def lantern():
        la2 = math.radians(90 + P.get('lang', 0.0) - w * 8 + 3 * sn(1.3)); c0 = g2
        c = (c0[0] + math.cos(la2) * 15, min(c0[1] + math.sin(la2) * 15, -12))
        for t in (0.2, 0.45, 0.7): q = _lerp(c0, c, t); cv.add(cv.um(circles=[(q[0], q[1], 1.0)]), IRONW, round=1, bias=0.1, noise=0, cast=False)
        a = la2 - math.pi / 2
        def lq(x, y): return rot((x, y), a, c)
        cv.add(cv.um([[lq(-3.4, -1), lq(0, -4.6), lq(3.4, -1)]]), BRASS, round=2, bias=0, noise=0)
        cv.add(cv.um([[lq(-6.4, -1), lq(6.4, -1), lq(5, 1.6), lq(-5, 1.6)]]), BRASS, round=2, bias=0.05, noise=0)
        cage = cv.um([[lq(-5, 1.6), lq(5, 1.6), lq(6, 13), lq(-6, 13)]])
        cv.add(cage, BRASS, round=2, bias=-0.1, noise=0)
        if dead: cv.add(cv.um([[lq(-3.6, 3), lq(3.6, 3), lq(4.4, 11.6), lq(-4.4, 11.6)]]), [(22, 20, 34)], line=False, cast=False)
        else:
            cv.add(cv.um([[lq(-3.6, 3), lq(3.6, 3), lq(4.4, 11.6), lq(-4.4, 11.6)]]), GL + [(255, 255, 255)], line=False, emissive=True, round=3, bias=0.15, noise=0, cast=False)
            cv.add(cv.um([[lq(-0.5, 3), lq(0.5, 3), lq(0.6, 11.6), lq(-0.6, 11.6)]]), [BRASS[1]], line=False, cast=False)
            if g > 0: cv.add(cv.um(circles=[(*lq(0, 7), 6 + 9 * g)]), GL + [(255, 255, 255)], line=False, emissive=True, round=5, bias=0.2, noise=0, cast=False)
            if g > 0.8: _star(cv, lq(0, 7), 30, GL, 0.0, 0.14)
        cv.add(cv.um([[lq(-6.6, 13), lq(6.6, 13), lq(5, 15.4), lq(-5, 15.4)]]), BRASS, round=2, bias=0.05, noise=0)
        b.points['lamp'] = lq(0, 7)
    sleeve(shF, elF, g2, SD, 13)
    if abs(math.cos(wa)) < 0.6: pole()
    # the shroud: one long fall from the shoulders to the boards, torn at the hem
    fy = -11.0
    hemL, hemR = (H[0] - 20 - w * 4 - abs(la) * 6, fy), (H[0] + 17 - w * 2, fy)
    robe = [tor(-10, -TL + 2), tor(-3, -TL - 2), tor(6, -TL - 1), tor(12, -TL + 6), tor(12, -18), (H[0] + 13, H[1] + 6), (hemR[0] - 1 + 1.0 * sn(1), (H[1] + fy) / 2)] + \
           ragged(hemR, hemL, 6, 7, 5, (0, -1)) + [(hemL[0] + 3 + 1.0 * sn(2), (H[1] + fy) / 2), (H[0] - 13, H[1] + 4), tor(-12, -20)]
    rm = cv.um([robe])
    cv.add(rm, SHROUD, round=10, contrast=0.95, bias=-0.1, frame=cv.fr(H, la * 0.5), noise=0.12, nscale=6, folds=[(0.12, 0.42, 0.14, ph * 0.5), (-0.1, 0.25, 0.08, 1.0)])
    cv.add(cv.um([[tor(2, -TL), tor(5, -TL), (H[0] + 6 - w * 2, fy), (H[0] + 2 - w * 2, fy)]]) & rm, [SHROUD[1]], line=False, cast=False)                                 # the shroud's opening
    # a cord at the waist, strung with the fares it has taken
    cv.add(cv.ulimb(tor(-12, -2), tor(12, -1), 1.6, 1.6), ROOT, round=1, bias=0.1, noise=0)
    for i, x in enumerate((-8, -3, 3, 8)):
        c0 = tor(x, 0); c = (c0[0] - w * 2 + 0.5 * sn(i), c0[1] + 6 + (i % 2) * 3)
        cv.add(cv.um([[(c0[0] - 0.3, c0[1]), (c0[0] + 0.3, c0[1]), (c[0] + 0.3, c[1]), (c[0] - 0.3, c[1])]]), [ROOT[2]], line=False, cast=False)
        cv.add(cv.um(circles=[(c[0], c[1] + 1.6, 2.0)]), R['gold'], round=1, bias=0.0, noise=0, cast=False)
    # the hood: a deep cowl, two lights where a face would be
    cowl = cv.um([spline([hd(11, -3), hd(8, -12), hd(0, -16.5), hd(-9, -14), hd(-14, -4), (neck[0] - 14, neck[1] + 6), (neck[0] - 6, neck[1] + 12), (neck[0] + 6, neck[1] + 10), hd(8, 11), hd(11.5, 5)], 6)])
    cv.add(cowl, SHROUD, round=8, bias=-0.04, frame=cv.fr(hc, ha), noise=0.1, nscale=5, folds=[(math.radians(60), 0.6, 0.1, 0.4)])
    void = cv.um([spline([hd(10.4, -2), hd(7, -9), hd(1.5, -8), hd(-1, 0), hd(2, 8), hd(7.6, 9), hd(10.6, 4)], 5)]) & cowl
    cv.add(void, [(8, 8, 14)], line=False, cast=False)
    if not dead:
        for (ex, ey, r) in [(4.6, -1.6, 1.5), (8.4, -1.8, 1.1)]: cv.add(cv.um(circles=[(*hd(ex, ey), r)]) & void, GL, line=False, emissive=True, cast=False)
    pk = [hd(-9, -13), (hd(-18, -9)[0] - w * 3, hd(-18, -9)[1]), (hd(-22, 2)[0] - w * 5, hd(-22, 2)[1] + 1.5 * sn(1)), hd(-13, -3)]               # the hood's long point
    cv.add(cv.um([pk]), SD, round=3, bias=0, noise=0.06)
    if abs(math.cos(wa)) >= 0.6: pole()
    sleeve(shN, elN, g1, SHROUD, 16)
    lantern()
    # the boat: a hull grown, not built; the prow curls like a fern
    hull = cv.um([spline([bq(-70, -30), bq(-62, -20), bq(-40, -14), bq(0, -12), bq(40, -15), bq(60, -24), bq(66, -8), bq(40, 0.5), bq(0, 2), bq(-44, 0.5), bq(-66, -10)], 6)])
    cv.add(hull, ROOT, round=7, contrast=1.1, bias=-0.1, frame=cv.fr(BO, rk), noise=0.14, nscale=3, folds=[(math.radians(84), 0.55, 0.16, 0.0)])
    for (pts, ws) in [([(-66, -22), (-30, -9), (20, -8), (62, -18)], [1.8, 2.2, 2.2, 1.6]), ([(-60, -8), (-20, -2), (30, -3), (62, -10)], [1.4, 1.8, 1.8, 1.2])]:
        cv.add(cv.um([ribbon([bq(*q) for q in pts], ws)]) & hull, ROOT, line=False, round=2, bias=0.14, noise=0.1, nscale=2, cast=False)
    cv.add(cv.um([ribbon([bq(58, -18), bq(68, -34), bq(66, -50), bq(56, -55), bq(50, -47), bq(55, -41), bq(59, -45)], [4.0, 3.4, 2.8, 2.3, 1.8, 1.3, 0.6], 7)]), ROOT, round=3, bias=0.02, noise=0.12, nscale=2.5)
    cv.add(cv.um([ribbon([bq(-64, -22), bq(-73, -34), bq(-70, -44), bq(-63, -41)], [3.4, 2.6, 1.8, 0.6])]), ROOT, round=3, bias=0.0, noise=0.12, nscale=2.5)
    for i, (x, ln) in enumerate([(-50, 7), (-34, 5), (-10, 8), (16, 5), (36, 7)]):                                                                # rootlets trailing in the water
        s0 = bq(x, -1); cv.add(cv.um([ribbon([s0, (s0[0] - 2 - w, s0[1] + ln * 0.6), (s0[0] - 5 - w * 2 + sn(i), min(s0[1] + ln, 3))], [1.0, 0.8, 0.3])]), FARB, round=1, bias=0.1, noise=0, cast=False)
    for (x, r) in [(-24, 2.4), (-19, 1.7), (30, 2.0)]:                                                                                           # pale caps on the wale
        c = bq(x, -15.5); cv.add(cv.um([[(c[0] - r, c[1] + 0.8), (c[0] - r * 0.6, c[1] - r * 0.8), (c[0] + r * 0.6, c[1] - r * 0.8), (c[0] + r, c[1] + 0.8)]]), BONE[2:], round=2, bias=0.05, noise=0)
    sm = P.get('smear')
    if sm: _arc(cv, g1, 96, sm[0], sm[1], sm[2], GL, thick=0.3)
    b.points.update(head=hc, chest=tor(2, -TL * 0.6), eye=hd(6, -1.6), tip=wp(96, 2), hand=g1)
    return b

def FP_(**kw):
    d = dict(lean=6, head=0, wang=-82, lang=0.0, rock=0.0, rise=0.0, sway=0.0, gather=0.0, dead=0); d.update(kw); return d

FERRY_POSES = dict(
    guard=FP_(hip=(-6, -76), grip=(-22, -92), off=(34, -112)),
    wind=FP_(hip=(-10, -76), lean=-8, head=4, grip=(-34, -118), wang=-150, off=(28, -100), lang=-20, rock=-3, sway=0.8),
    swing=FP_(hip=(-2, -75), lean=14, head=-2, grip=(2, -128), wang=-62, off=(24, -96), lang=24, rock=2, sway=-0.5),
    hit=FP_(hip=(4, -72), lean=26, head=-8, grip=(26, -96), wang=14, off=(10, -92), lang=36, rock=5, sway=-1.2),
    back=FP_(hip=(0, -74), lean=16, head=-4, grip=(16, -100), wang=-12, off=(18, -98), lang=10, rock=2, sway=-0.4),
    cast=FP_(hip=(-6, -77), lean=-2, head=-12, grip=(-24, -96), wang=-88, off=(30, -160), lang=0, rise=1.0, gather=1.0, sway=0.4),
    hurt=FP_(hip=(-14, -74), lean=-16, head=14, grip=(-30, -100), wang=-104, off=(18, -126), lang=-40, rock=-7, sway=1.3),
    dash=FP_(hip=(6, -72), lean=24, head=-10, grip=(-4, -90), wang=-20, off=(42, -104), lang=-30, rock=6, rise=0.5, sway=-1.5),
    block=FP_(hip=(-8, -74), lean=2, head=6, grip=(14, -100), wang=-96, off=(22, -112), lang=0, rock=-1, sway=0.1),
    kneel=FP_(hip=(-6, -48), lean=24, head=26, grip=(12, -74), wang=-84, off=(30, -44), lang=0, rock=3, sway=0.3),
    down=FP_(hip=(-18, -26), lean=78, head=30, grip=(-2, -22), wang=-6, off=(44, -30), lang=0, rock=-4, dead=1),
    smear_swing=(-160, -60, 0.8), smear_hit=(-100, 18, 1.0),
)

FERRYMAN = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=ferryman, poses=FERRY_POSES, bob=0.8,
                canvas=dict(W=680, H=440, ox=320, gy=392, k=1.38),
                portrait=_portrait(ferryman, FERRY_POSES['guard'], 'head', 0.6, 0, 6), body_box=dict(top=212, w=96, cx=-4, cy=106))

# =====================================================================================
# Old Mother Toad: a wayside shrine of mossed stone that is also a toad. The doorway is her mouth
# =====================================================================================
STONE = ramp('#14121e', '#221f30', '#343046', '#4a465e', '#666278', '#868296', '#aaa6b4', '#cfccd4')
TILE = ramp('#120e1a', '#1e1728', '#2e223a', '#42304c', '#5a4260', '#765a78', '#967894')
TONGUE = ramp('#5a1840', '#8a2a5c', '#b8487c', '#e07aa0')

def mother_toad(cv, spec, P, ph=0.0):
    """pose keys: hip (the body's shift and lift), sq (squash), tl (tilt), jaw (the doorway opens), roofd, roofa (the roof thrown),
    lid (eyes shut), door (stone doors closed), tongue, leap (hind legs thrown back), gather, dead"""
    b = _Body(); GL = R['glowviolet']; sn = lambda o=0.0: math.sin(ph + o)
    O = P['hip']; sq = P.get('sq', 1.0) + 0.012 * sn(); tl = math.radians(P.get('tl', 0.0)); w = P.get('sway', 0.0)
    jaw = P.get('jaw', 0.0); lid = P.get('lid', 0.25); dead = P.get('dead', 0) > 0.5; g = _gather(P); leap = P.get('leap', 0.0)
    cv.glowc = GLOWC['glowviolet']; cv.glowa = P.get('glow', 115)
    SF = dark(STONE, 8, 0.74); ST = dict(noise=0.2, nscale=5, dither=0.06)
    def bq(x, y): return rot((x, y * sq), tl, O)
    J = (6, -66); ua = -jaw * 0.30; ja = jaw * 0.16
    def hu(x, y): return bq(*rot((x - J[0], y - J[1]), ua, J))                       # the upper head: lintel, eyes
    def jw(x, y): return bq(*rot((x - J[0], y - J[1]), ja, J))                       # the lower jaw: threshold, bowl
    rd = P.get('roofd', (0.0, 0.0)); ra = math.radians(P.get('roofa', 0.0))
    RO = hu(8 + rd[0], -112 + rd[1])
    def rq(x, y): return rot((x, y), tl + ua * 0.8 + ra, RO)

    def hind(far):
        C = SF if far else STONE; dx = 10 if far else 0
        hj = bq(-58 + dx, -40); kn = (O[0] - 92 + dx - 26 * leap, -30 - 10 * leap); ft = (O[0] - 66 + dx - 60 * leap, -5 - 8 * leap)
        cv.add(cv.ulimb(hj, kn, 30, 17), C, round=10, bias=-0.04, seed=3, **ST)
        cv.add(cv.ulimb(kn, ft, 13, 8), C, round=6, bias=-0.06, seed=4, **ST)
        e = (ft[0] + 40 * (1 - leap) - 26 * leap, min(ft[1] + 1 - 10 * leap * 0, -4) if leap < 0.3 else ft[1] + 8)
        cv.add(cv.ulimb(ft, e, 6.5, 5), C, round=4, bias=-0.02, seed=5, **ST)
        d = 1 if leap < 0.3 else -1
        for dy in (-3, 1.5): cv.add(cv.ulimb(e, (e[0] + 11 * d, min(e[1] + dy + 2, 0.5) if leap < 0.3 else e[1] + dy + 4), 3.2, 2.2), C, round=2, bias=0.02, noise=0.08)
    def fore(far):
        C = SF if far else STONE
        sh = bq(84, -46) if far else bq(20, -46); hn = (O[0] + (96 if far else 26), -6 - (O[1] < -6) * (-O[1]) * 0.5)
        if leap > 0.3: hn = (sh[0] + 20, sh[1] + 34)
        el = ik(sh, hn, 24, 24, 1)
        cv.add(cv.ulimb(sh, el, 15, 11), C, round=7, bias=-0.04, seed=6, **ST); cv.add(cv.ulimb(el, hn, 11, 9), C, round=6, bias=-0.06, seed=7, **ST)
        for i, da in enumerate((-0.45, 0.0, 0.42)):
            q = rot((15, 0), da + (0.5 if leap > 0.3 else 0), hn); cv.add(cv.ulimb(hn, (q[0], min(q[1] + 3, 0.5) if leap < 0.3 else q[1]), 4.6, 3.4), C, round=3, bias=0.02, noise=0.08)

    hind(True); fore(True)
    body = cv.um([spline([bq(-98, -6), bq(-102, -48), bq(-86, -90), bq(-52, -110), bq(0, -114), hu(50, -112), hu(84, -96), hu(92, -74), jw(92, -30), jw(86, -4), bq(40, 1), bq(-60, 1)], 7)])
    cv.add(body, STONE, round=16, contrast=1.05, bias=-0.06, frame=cv.fr(O, tl), seed=9, noise=0.24, nscale=6, dither=0.06)
    belly = cv.um([[bq(-70, -22), bq(-20, -30), bq(30, -22), jw(96, -16), bq(100, 6), bq(-90, 6)]]) & body
    cv.add(belly, STONE[2:], line=False, round=8, bias=-0.06, noise=0.12, nscale=5, cast=False)
    for (x0, y0, x1, y1) in [(-80, -70, 10, -66), (-90, -40, -30, -38), (-40, -92, 40, -90)]:                                      # the courses of the stonework
        cv.add(cv.ulimb(bq(x0, y0), bq(x1, y1), 0.55, 0.55) & body, [STONE[1]], line=False, cast=False)
    for (x, y0, y1) in [(-50, -92, -68), (-20, -66, -38), (-66, -68, -40), (10, -90, -68)]:
        cv.add(cv.ulimb(bq(x, y0), bq(x + 1, y1), 0.55, 0.55) & body, [STONE[1]], line=False, cast=False)
    for i, (x, y, r) in enumerate([(-78, -60, 11), (-40, -100, 13), (-70, -92, 8), (-20, -52, 7), (-88, -28, 7), (0, -104, 8)]):  # moss
        cv.add(cv.um([jag(_ell(bq(x, y), r, r * 0.7, 0.3 * i, 12), 2.2, i + 3)]) & body, R['moss'], round=3, bias=0.06, noise=0.3, nscale=2, dither=0.1, seed=i, line=False, cast=False)
    for (x, y, r) in [(-60, -76, 3.4), (-30, -78, 2.6), (-84, -46, 3.0), (-46, -58, 2.4), (-10, -84, 2.8), (-96, -64, 2.4)]:      # warts of stone
        c = bq(x, y); cv.add(cv.um(circles=[(c[0], c[1], r)]) & body, [STONE[5]], line=False, cast=False); cv.add(cv.um(circles=[(c[0] - 0.6, c[1] - 0.7, r * 0.45)]) & body, [STONE[6]], line=False, cast=False)
    if dead:                                                                                                                      # she has cracked
        for (pts) in [[(-30, -112), (-36, -90), (-26, -74), (-34, -50), (-28, -30)], [(30, -110), (24, -92), (30, -84)], [(-70, -100), (-64, -80), (-74, -64)]]:
            cv.add(cv.um([ribbon([bq(*q) for q in pts], [1.6, 1.3, 1.1, 0.9, 0.5][:len(pts)])]) & body, [STONE[0]], line=False, cast=False)
    # the doorway: dark between the posts; a light far inside
    door = cv.um([[hu(36, -74), hu(80, -74), jw(82, -24), jw(36, -24)]])
    cv.add(door, [(10, 7, 18)], line=False, cast=False)
    if not dead and P.get('door', 0) < 0.5:
        mc = _lerp(hu(60, -74), jw(60, -24), 0.55)
        cv.add(cv.um([_ell(mc, 13 + 6 * jaw, 9 + 12 * jaw + 3 * g, tl, 16)]) & door, [tuple(int(c * 0.4) for c in GL[0])], line=False, cast=False)
        cv.add(cv.um([_ell(mc, 6 + 4 * jaw + 6 * g, 4 + 7 * jaw + 6 * g, tl, 14)]) & door, GL + ([(255, 255, 255)] if g > 0.5 else []), line=False, emissive=True, round=4, bias=0.1 + 0.2 * g, noise=0, cast=False)
        if g > 0.8: _star(cv, mc, 30, GL, 0.0, 0.14)
    if P.get('door', 0) > 0.5:                                                                                                    # the doors shut: two slabs, a ring on each
        cv.add(door, STONE[1:7], round=3, bias=-0.08, **ST)
        cv.add(cv.ulimb(hu(58, -74), jw(59, -24), 0.8, 0.8) & door, [STONE[0]], line=False, cast=False)
        for x in (51, 66):
            c = _lerp(hu(x, -74), jw(x, -24), 0.5); cv.add(cv.um(circles=[(c[0], c[1], 3.0)]) & ~cv.um(circles=[(c[0], c[1], 1.6)]), BRASS, round=1, bias=0.1, noise=0)
    # the tongue
    tg = P.get('tongue', 0.0)
    if tg > 0.05:
        t0 = jw(60, -30); ln = 30 + 110 * tg
        if dead or P.get('limp', 0) > 0.5: cs = [t0, jw(88, -26), (O[0] + 112, -8), (O[0] + 112 + ln * 0.35, -3.5)]
        else: cs = [t0, (t0[0] + ln * 0.4, t0[1] - 6 + 3 * sn(1)), (t0[0] + ln * 0.75, t0[1] + 4 - 3 * sn(2)), (t0[0] + ln, t0[1] - 8 - 6 * tg)]
        cv.add(cv.um([ribbon(cs, [6, 5.5, 4.6, 5.4], 7)]), TONGUE, round=4, bias=-0.02, noise=0.06)
        if not dead and P.get('limp', 0) < 0.5: cv.add(cv.um(circles=[(cs[-1][0], cs[-1][1], 6.5)]), GL + [(255, 255, 255)], line=False, emissive=True, round=4, bias=0.12, noise=0, cast=False)
        b.points['tip'] = cs[-1]
    # threshold (her lower lip), posts, lintel (her upper lip)
    cv.add(cv.um([[jw(28, -26), jw(96, -26), jw(98, -15), jw(28, -15)]]), STONE, round=4, bias=0.04, seed=21, **ST)
    cv.add(cv.um([[hu(27, -76), hu(38, -76), jw(38, -24), jw(27, -24)]]), STONE, round=4, bias=0.02, seed=22, **ST)
    cv.add(cv.um([[hu(79, -76), hu(88, -76), jw(89, -24), jw(80, -24)]]), SF, round=4, bias=0.02, seed=23, **ST)
    lint = cv.um([[hu(20, -88), hu(96, -88), hu(98, -74), hu(22, -74)]])
    cv.add(lint, STONE, round=4, contrast=1.1, bias=0.06, seed=24, **ST)
    if not dead:
        for x in (36, 50, 64, 78): cv.add(cv.um([[hu(x, -84), hu(x + 3, -81), hu(x, -78), hu(x - 3, -81)]]) & lint, GL[:2], line=False, emissive=True, cast=False)     # carved marks
    # a cord of charms under the lintel: tags, a bell
    for i, x in enumerate((30, 42, 54, 68, 82, 92)):
        c0 = hu(x, -74); ln = 9 + (i * 5) % 7; c = (c0[0] - w * 3 + 1.0 * sn(i), min(c0[1] + ln, -2))
        cv.add(cv.um([[(c0[0] - 0.3, c0[1]), (c0[0] + 0.3, c0[1]), (c[0] + 0.3, c[1]), (c[0] - 0.3, c[1])]]), [ROOT[3]], line=False, cast=False)
        if i == 3: cv.add(cv.um(circles=[(c[0], c[1] + 2, 2.6)]), BRASS, round=2, bias=0.05, noise=0)
        else: cv.add(cv.um([[(c[0] - 1.8, c[1]), (c[0] + 1.8, c[1]), (c[0] + 1.8 - w, min(c[1] + 6.5, -1)), (c[0] - 1.8 - w, min(c[1] + 6.5, -1))]]), BONE[2:], round=1, bias=0.0, noise=0)
    # the eyes, bulging under the eave
    for (ex, ey, r, C) in [(74, -99, 9.5, SF), (44, -98, 12.5, STONE)]:
        c = hu(ex, ey)
        cv.add(cv.um(circles=[(c[0], c[1], r)]), C, round=6, bias=0.02, seed=31, **ST)
        e2 = (c[0] + 1.6, c[1] + 0.5); er = r * 0.68
        if dead or lid > 0.9: cv.add(cv.ulimb((e2[0] - er, e2[1] + 1), (e2[0] + er, e2[1] + 1), 0.7, 0.7), [STONE[0]], line=False, cast=False)
        else:
            em = cv.um(circles=[(e2[0], e2[1], er)]) & ~cv.um([[(e2[0] - r, e2[1] - r), (e2[0] + r, e2[1] - r), (e2[0] + r, e2[1] - er + 2 * er * lid), (e2[0] - r, e2[1] - er + 2 * er * lid)]])
            cv.add(cv.um(circles=[(e2[0], e2[1], er + 1)]), [STONE[0]], line=False, cast=False)
            cv.add(em, GL, line=False, emissive=True, round=3, bias=0.1, noise=0, cast=False)
            cv.add(cv.um([[(e2[0] - er * 0.8, e2[1] - 1.1), (e2[0] + er * 0.8, e2[1] - 1.1), (e2[0] + er * 0.8, e2[1] + 1.1), (e2[0] - er * 0.8, e2[1] + 1.1)]]) & em, [(22, 12, 40)], line=False, cast=False)
    b.points['eye'] = hu(45, -98)
    # the roof: tiled, the eaves turned up, moss on it and a ridge-stone
    def roof():
        m = cv.um([spline([rq(-92, -8), rq(-84, 2), rq(-40, 4), rq(20, 4), rq(88, 2), rq(100, -8), rq(84, -14), rq(60, -30), rq(48, -50), rq(-36, -50), rq(-52, -30), rq(-74, -14)], 5)])
        cv.add(m, TILE, round=8, contrast=1.1, bias=-0.06, frame=cv.fr(RO, tl + ra), noise=0.14, nscale=4, folds=[(0.0, 0.8, 0.2, 0.0)])
        cv.add(cv.um([[rq(-88, -2), rq(96, -2), rq(90, 4.6), rq(-84, 4.6)]]) & m, TILE[:4], line=False, bias=-0.1, noise=0.06, cast=False)
        cv.add(cv.um([[rq(-42, -56), rq(54, -56), rq(57, -48), rq(-45, -48)]]), STONE, round=3, bias=0.06, **ST)
        for x in (-46, 58): c = rq(x, -54); cv.add(cv.um(circles=[(c[0], c[1], 5.0)]), STONE, round=3, bias=0.1, noise=0.1)
        for i, (x, y, r) in enumerate([(-50, -22, 10), (10, -40, 12), (62, -16, 8)]):
            cv.add(cv.um([jag(_ell(rq(x, y), r, r * 0.55, 0.2, 12), 2.0, i + 9)]) & m, R['moss'], round=3, bias=0.08, noise=0.3, nscale=2, dither=0.1, seed=i + 5, line=False, cast=False)
        for i, x in enumerate((-76, -60, 70, 86)):                                                                            # charms from the eaves
            c0 = rq(x, 3); ln = 8 + (i * 3) % 5; c = (c0[0] - w * 3 + 1.0 * sn(i + 2), min(c0[1] + ln, -2))
            cv.add(cv.um([[(c0[0] - 0.3, c0[1]), (c0[0] + 0.3, c0[1]), (c[0] + 0.3, c[1]), (c[0] - 0.3, c[1])]]), [ROOT[3]], line=False, cast=False)
            cv.add(cv.um([[(c[0] - 1.8, c[1]), (c[0] + 1.8, c[1]), (c[0] + 1.8 - w, min(c[1] + 6, -1)), (c[0] - 1.8 - w, min(c[1] + 6, -1))]]), BONE[2:], round=1, bias=0.0, noise=0)
    roof()
    hind(False); fore(False)
    # the offering bowl on her lip
    bc = jw(100, -28); tip = P.get('spill', 0.0); ba2 = tl + ja + tip * 1.9
    if tip > 0.5: bc = (O[0] + 118, -6)
    def oq(x, y): return rot((x, y), ba2, bc)
    cv.add(cv.um([[oq(-9, -4), oq(9, -4), oq(6, 3), oq(-6, 3)]]), STONE, round=3, bias=0.08, noise=0.1)
    cv.add(cv.um([[oq(-9.6, -5.4), oq(9.6, -5.4), oq(9, -3.4), oq(-9, -3.4)]]), STONE[2:], round=1, bias=0.1, noise=0)
    if not dead and tip < 0.5:
        fy2 = 9 + 2 * sn(2) + 8 * g
        cv.add(cv.um([spline([oq(-4, -5.4), oq(-3 + sn(1), -5.4 - fy2 * 0.5), oq(0.5 + 1.5 * sn(2.2), -5.4 - fy2), oq(3, -5.4 - fy2 * 0.45), oq(4, -5.4)], 4)]), GL, line=False, emissive=True, round=3, bias=0.1, noise=0, cast=False)
    # the slam: stone dust and a ring of light along the ground
    sm = P.get('smear')
    if sm and sm[0] == 0:
        for (x, ln, wd) in [(-70, 40, 3), (-20, 52, 4), (40, 44, 3)]: _streak(cv, (O[0] + x - 8, O[1] + 26 + ln * 0.6), (O[0] + x, O[1] + 2), wd, GL)
    if sm and sm[0] == 1:
        for sgn in (-1, 1):
            cv.add(cv.um([[(O[0] + sgn * 100 + 10, -0.5), (O[0] + sgn * 128 + 10, -13), (O[0] + sgn * 168 + 10, -0.5)]]), _hot(GL), line=False, emissive=True, round=3, bias=0.1, noise=0.12, dither=0.2, cast=False)
            for i, (dx, dy, r) in enumerate([(112, -22, 4.0), (130, -32, 3.0), (146, -16, 3.4)]): cv.add(cv.um(circles=[(O[0] + sgn * dx + 10, dy, r)]), STONE, round=2, bias=0, noise=0.1)
    b.points.update(head=hu(50, -96), chest=bq(-10, -56), hand=jw(100, -28)); b.points.setdefault('tip', jw(100, -30))
    return b

def TP_(**kw):
    d = dict(sq=1.0, tl=0.0, jaw=0.0, roofd=(0.0, 0.0), roofa=0.0, lid=0.25, door=0, tongue=0.0, leap=0.0, spill=0.0, limp=0, sway=0.0, gather=0.0, dead=0); d.update(kw); return d

TOAD_POSES = dict(
    guard=TP_(hip=(0, 0), grip=(60, -50)),
    wind=TP_(hip=(-14, 0), grip=(46, -44), sq=0.88, tl=3, lid=0.5, sway=0.6),
    swing=TP_(hip=(10, -40), grip=(70, -90), sq=1.06, tl=-12, jaw=0.3, leap=0.6, lid=0.1, sway=-0.5, roofd=(0, -3)),
    hit=TP_(hip=(34, 0), grip=(94, -44), sq=0.8, tl=4, jaw=0.5, lid=0.4, roofd=(2, 5), roofa=4, sway=-1.2),
    back=TP_(hip=(18, 0), grip=(78, -50), sq=0.94, tl=1, sway=-0.3),
    cast=TP_(hip=(-4, 0), grip=(56, -50), sq=1.04, tl=-5, jaw=1.0, tongue=0.55, lid=0.0, gather=1.0, sway=0.4, roofd=(0, -2)),
    hurt=TP_(hip=(-20, 0), grip=(40, -50), sq=0.96, tl=-9, jaw=0.4, lid=1.0, roofd=(-16, -8), roofa=-14, sway=1.3),
    dash=TP_(hip=(26, -22), grip=(86, -70), sq=0.96, tl=8, jaw=0.2, leap=1.0, lid=0.2, sway=-1.5),
    block=TP_(hip=(-6, 0), grip=(54, -44), sq=0.9, tl=2, lid=0.8, door=1, roofd=(6, 10), roofa=5),
    kneel=TP_(hip=(0, 0), grip=(60, -40), sq=0.84, tl=6, jaw=0.6, tongue=0.3, limp=1, lid=0.75, roofd=(18, 6), roofa=12, spill=1.0),
    down=TP_(hip=(0, 0), grip=(60, -30), sq=0.66, tl=5, jaw=0.25, tongue=0.2, limp=1, lid=1.0, roofd=(-60, 40), roofa=-34, spill=1.0, dead=1),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 0, 1.0),
)

MOTHER_TOAD = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=mother_toad, poses=TOAD_POSES, bob=0.0,
                   canvas=dict(W=760, H=420, ox=330, gy=372, k=1.38),
                   portrait=_portrait(mother_toad, TOAD_POSES['guard'], 'head', 0.42, 6, 10), body_box=dict(top=228, w=270, cx=0, cy=100))

# =====================================================================================
# Hespera, the Mirror Witch: a gown like dark water, a broad hat, five hand-mirrors that never show her
# =====================================================================================
DEEP = ramp('#05050f', '#0a0b1e', '#111430', '#1b2148', '#283264', '#3a4a86', '#5870ac', '#86a0d0')
SILVER = ramp('#1f1f3a', '#383d60', '#5d678c', '#8e9bbd', '#c6d3ea', '#f6fbff')
HATV = ramp('#0a0714', '#140d24', '#20153a', '#302052', '#442e6e', '#5e428c')

def _handmirror(cv, c, a, z, GL, lit=True, crack=False):
    def q(x, y): return rot((x * z, y * z), a, c)
    cv.add(cv.ulimb(q(0, 9), q(0, 21), 1.5 * z, 1.1 * z), SILVER, round=2, bias=0.0, noise=0)
    cv.add(cv.um(circles=[(*q(0, 22), 2.0 * z)]), SILVER, round=1, bias=0.1, noise=0)
    cv.add(cv.um([_ell(c, 9.5 * z, 11.5 * z, a, 18)]), SILVER, round=3, contrast=1.2, bias=0.02, noise=0.04)
    gl = cv.um([_ell(c, 7.2 * z, 9.2 * z, a, 16)])
    if lit:
        cv.add(gl, [(96, 60, 190)] + GL[:2], line=False, emissive=True, round=5, bias=-0.04, noise=0, cast=False)
        cv.add(cv.um([[q(-4.6, -6), q(-2.6, -6), q(1.8, 6), q(-0.2, 6)]]) & gl, [GL[2]], line=False, cast=False)
    else:
        cv.add(gl, [(18, 16, 34), (30, 28, 54)], line=False, round=4, noise=0, cast=False)
        if crack: cv.add(cv.um([ribbon([q(-5, -6), q(0, -1), q(-2, 3), q(4, 7)], [0.5, 0.5, 0.5, 0.4])]) & gl, [(120, 120, 160)], line=False, cast=False)

def hespera(cv, spec, P, ph=0.0):
    """pose keys: hip (the waist), lean, head, grip (the staff hand), wang, off (the free hand), mirs (five mirrors: x, y, turn each),
    orbit (1: they circle her instead), pool (how far the gown runs out as water), rain (Shattered Sky), gather, dead"""
    b = _Body(); GL = R['glowviolet']; sn = lambda o=0.0: math.sin(ph + o)
    H = P['hip']; la = math.radians(P.get('lean', 3)); w = P.get('sway', 0.0); dead = P.get('dead', 0) > 0.5; g = _gather(P)
    cv.glowc = GLOWC['glowviolet']; cv.glowa = P.get('glow', 115)
    TL, UA, FA = 54, 31, 29
    def tor(x, y): return rot((x, y), la, H)
    neck = tor(1, -TL); ha = la * 0.4 + math.radians(P.get('head', 0)); hc = rot((3, -13), ha, neck)
    def hd(x, y): return rot((x, y), ha, hc)
    pl = P.get('pool', 1.0)
    # the water her gown becomes
    pool = cv.um([_ell((H[0] * 0.5, 1.5), 78 * pl, 5.5, 0, 28)])
    cv.add(pool, DEEP[:5], round=3, bias=-0.02, noise=0.1, nscale=5, line=False)
    for i, (x, ln) in enumerate([(-58, 14), (-24, 9), (20, 16), (50, 10), (-4, 7)]):
        xx = H[0] * 0.5 + x * pl + 2 * sn(i)
        cv.add(cv.um([[(xx, 1.2 + (i % 2)), (xx + ln, 1.2 + (i % 2)), (xx + ln - 2, 2.2 + (i % 2)), (xx + 2, 2.2 + (i % 2))]]) & pool, [GL[0]] if not dead else [DEEP[5]], line=False, emissive=not dead, cast=False)
    if dead:                                                    # only the gown is left, and the hat on it, and glass
        gx = H[0]
        heap = cv.um([spline([(gx - 62, 0), (gx - 50, -10), (gx - 24, -19), (gx + 4, -22), (gx + 30, -15), (gx + 56, -8), (gx + 66, 0)], 6)])
        cv.add(heap, DEEP, round=9, bias=-0.1, noise=0.12, nscale=5, folds=[(0.3, 0.4, 0.16, 0.0), (-0.4, 0.3, 0.1, 1.0)])
        cv.add(cv.ulimb((gx - 96, -3), (gx + 60, -5), 1.6, 1.4), SILVER, round=2, bias=-0.1, noise=0)                                 # the staff, fallen
        fr = cv.um(circles=[(gx + 76, -8, 15)]) & ~cv.um(circles=[(gx + 76, -8, 11)]); fr &= cv.um([[(gx + 40, -40), (gx + 110, -40), (gx + 110, 0), (gx + 40, 0)]])
        cv.add(fr, SILVER, round=2, bias=-0.08, noise=0)
        for (x, a, ln) in [(72, 0.3, 9), (84, -0.5, 7), (64, 2.4, 6), (92, 0.9, 5)]: _shard(cv, (gx + x, -2), a, ln, 1.8, MIRROR, bias=-0.2, floor=-0.5)
        for i, (x, y, a) in enumerate([(-84, -9, 1.3), (-40, -30, 0.5), (36, -28, -0.7), (110, -9, -1.4)]):
            _handmirror(cv, (gx + x, y), a, 0.92, GL, lit=False, crack=i % 2 == 0)
        ho = (gx - 6, -24)
        brim = cv.um([_ell(ho, 40, 6.5, -0.12, 22)]); cv.add(brim, HATV, round=4, bias=0.0, noise=0.08)
        cv.add(cv.um([spline([(ho[0] - 17, ho[1] - 2), (ho[0] - 12, ho[1] - 20), (ho[0] + 2, ho[1] - 30), (ho[0] + 22, ho[1] - 26), (ho[0] + 30, ho[1] - 16), (ho[0] + 18, ho[1] - 12), (ho[0] + 17, ho[1] - 1)], 5)]), HATV, round=7, bias=-0.04, noise=0.08, folds=[(1.2, 0.5, 0.1, 0)])
        cv.add(cv.um([[(ho[0] - 16.5, ho[1] - 7), (ho[0] + 17.5, ho[1] - 5), (ho[0] + 17.5, ho[1] - 1), (ho[0] - 17, ho[1] - 3)]]), SILVER[1:4], round=1, bias=0, noise=0)
        b.points = dict(head=ho, chest=(gx, -12), eye=(ho[0] + 6, ho[1]), tip=(gx + 76, -8), hand=(gx, -5))
        return b
    # the five mirrors: where each hangs, and which are behind her
    mr = list(P.get('mirs', (0,) * 15)); ob = P.get('orbit', 0.0); mirrors = []
    for i in range(5):
        th = ph * 0.8 + i * 2 * math.pi / 5
        ox, oy, oa, dz = H[0] + 78 * math.cos(th), -128 - 30 * math.sin(i * 2.4 + 0.5) + 10 * math.sin(th), 0.25 * math.cos(th), math.sin(th)
        x = ox * ob + (H[0] + mr[i * 3]) * (1 - ob); y = oy * ob + mr[i * 3 + 1] * (1 - ob) + 1.5 * sn(i * 1.7) * (1 - ob); a = oa * ob + math.radians(mr[i * 3 + 2]) * (1 - ob)
        mirrors.append((x, y, a, dz if ob > 0.5 else 1.0))
    lit = True
    for (x, y, a, dz) in mirrors:
        if dz < 0: _handmirror(cv, (x, y), a, 0.86, [tuple(int(c * 0.7) for c in t) for t in GL], lit)
    shN, shF = tor(-10, -TL + 6), tor(11, -TL + 5)
    wa = math.radians(P.get('wang', -84)); g1 = reach(shN, P['grip'], UA + FA - 1); g2 = reach(shF, P['off'], UA + FA - 1)
    def wp(x, y=0): return rot((x, y), wa, g1)
    elN = ik(shN, g1, UA, FA, -1); elF = ik(shF, g2, UA, FA, 1)
    DF = dark(DEEP, 8, 0.74)
    # the veil that falls from the hat, down her back
    vl = [hd(-6, -6), (neck[0] - 16 - w * 4, neck[1] + 10), (neck[0] - 26 - w * 8 + 2 * sn(1), neck[1] + 44), (neck[0] - 30 - w * 12 + 3 * sn(2), neck[1] + 84)]
    cv.add(cv.um([ribbon(vl, [6, 11, 13, 9])]), HATV, round=6, bias=-0.06, noise=0.1, nscale=6, folds=[(0.15, 0.22, 0.08, ph)])
    def sleeve(sh, el, gp, C, hang):
        ua = math.atan2(el[1] - sh[1], el[0] - sh[0]); fa = math.atan2(gp[1] - el[1], gp[0] - el[0])
        cv.add(cv.ulimb(sh, el, 7.4, 6.2), C, round=5, bias=-0.04, noise=0.08, frame=cv.fr(sh, ua))
        cv.add(cv.ulimb(el, gp, 5.4, 3.2), C, round=4, bias=-0.04, noise=0.08, frame=cv.fr(el, fa))
        ed = _lerp(el, gp, 0.8)
        sl = cv.um([spline([rot((-2, -5.6), fa, el), rot((0, -4), fa, ed), rot((2, 3.4), fa, ed), (ed[0] - 3 - w * 3, ed[1] + hang + 1.5 * sn(1)), (el[0] - 6 - w * 3, el[1] + hang * 0.7), rot((-5, 4), fa, el)], 5)])
        cv.add(sl, C, round=6, bias=-0.06, noise=0.08, frame=cv.fr(el, fa), folds=[(1.3, 0.5, 0.12, ph)])
        cv.add(band(sl, 0, 1, 2) & sl, SILVER[1:5], line=False, bias=-0.05, noise=0.04, cast=False)
        cv.add(cv.um(circles=[(gp[0], gp[1], 3.6)]), R['skinpale'] if C is DEEP else dark(R['skinpale'], 6, 0.8), round=2, bias=0.0, noise=0)
    sleeve(shF, elF, g2, DF, 24)
    # the gown: narrow at the waist, running out into the pool; ripples of light along its hem
    hw = 44 * (0.75 + 0.25 * pl) + max(0.0, -76 - H[1]) * -0.0 + max(0.0, H[1] + 120) * 0.35
    gown = [tor(-11, 0), tor(12, 0), (H[0] + 15 + 0.8 * sn(.3), H[1] + 26), (H[0] + hw * 0.62 - w * 2, H[1] * 0.45), (H[0] + hw - w * 2 + 1.0 * sn(1.0), -7), (H[0] + hw + 12, 0.5),
            (H[0] - hw - 16 - w * 6, 0.5), (H[0] - hw - w * 5 + 1.2 * sn(2.6), -8), (H[0] - hw * 0.66 - w * 4, H[1] * 0.45), (H[0] - 15, H[1] + 24)]
    gm = cv.um([spline(gown, 6)])
    cv.add(gm, DEEP, round=12, contrast=1.0, bias=-0.12, frame=cv.fr(H, 0), noise=0.12, nscale=9, folds=[(0.1, 0.2, 0.13, ph * 0.6), (-0.07, 0.11, 0.08, 1 + ph * 0.4)], grad=(math.pi / 2, -0.05))
    for i, (yy, ln, xo) in enumerate([(-5, 30, -30), (-11, 22, 6), (-17, 16, -14), (-24, 12, 14), (-8, 14, 34)]):
        xx = H[0] + xo * (hw / 44) - w * 3 + 3 * sn(i * 1.3)
        cv.add(cv.um([[(xx, yy), (xx + ln * 0.5, yy - 1.2), (xx + ln, yy), (xx + ln * 0.5, yy + 0.4)]]) & gm, GL[:2], line=False, emissive=True, cast=False)
    # the bodice, a silver girdle, a stone at the throat
    bod = cv.um([spline([tor(-11, 2), tor(-13, -TL + 12), tor(-12, -TL + 3), tor(-4, -TL - 1), tor(6, -TL - 1), tor(13, -TL + 4), tor(14, -TL + 16), tor(11, -16), tor(12, 2)], 6)])
    cv.add(bod, DEEP, round=8, bias=-0.02, frame=cv.fr(H, la), noise=0.08, folds=[(0.2, 0.5, 0.08, 0)])
    cv.add(cv.um([[tor(-12, -4), tor(12.5, -3), tor(12.5, 2), tor(-12, 1)]]) & (bod | gm), SILVER[1:], line=False, round=2, bias=-0.08, noise=0.05)
    cv.add(cv.um([[tor(4, -TL + 4), tor(7.5, -TL + 9), tor(4, -TL + 15), tor(0.5, -TL + 9)]]), GL, line=False, emissive=True, cast=False)
    cv.add(cv.um([spline([tor(-9, -TL + 5), tor(-6, -TL - 5), tor(3, -TL - 7), tor(10, -TL - 3), tor(12, -TL + 5), tor(2, -TL + 8)], 5)]), HATV, round=4, bias=0.0, noise=0.06)                 # the high collar
    # the face: pale, half in the brim's shadow
    SK = R['skinpale']
    cv.add(cv.ulimb((neck[0] + 0.5, neck[1] - 2), hd(-0.5, 6), 4.0, 3.8), SK, round=3, bias=-0.3, noise=0)
    face = cv.um([spline([hd(2, -10), hd(7.4, -8), hd(10, -3), hd(10.4, 0), hd(12.4, 2.6), hd(10.4, 4.0), hd(10.4, 6.4), hd(8, 11), hd(2.4, 11.4), hd(-4, 7), hd(-6, 0), hd(-3.6, -8)], 6)])
    cv.add(face, SK, round=8, contrast=0.85, bias=-0.08, noise=0.03, frame=cv.fr(hc, ha))
    cv.add(cv.um([[hd(-7, -11), hd(13, -11), hd(13, -3.4), hd(-7, -1.6)]]) & face, [SK[1]], line=False, cast=False)                                   # the brim's shadow
    cv.add(cv.um([[hd(4.6, -4.6), hd(9.6, -5.2), hd(9.8, -2.9), hd(5.2, -2.4)]]) & face, GL, line=False, emissive=True, cast=False)                    # an eye, lit
    cv.add(cv.um([[hd(7.4, 6.2), hd(10.6, 5.8), hd(10.4, 7.2), hd(7.6, 7.4)]]) & face, [(96, 40, 110)], line=False, cast=False)                        # the mouth
    cv.add(cv.um([ribbon([hd(-3, -8), hd(-5.6, 2), hd(-3.4, 12 + sn()), hd(-5, 24 + 1.5 * sn(1))], [3.4, 3.6, 2.8, 0.5])]), R['hwhite'], round=3, bias=-0.06, noise=0.06)    # a white lock
    # the staff: silver, a great round glass in a crescent
    def staff():
        cv.add(cv.ulimb(wp(-104), wp(96), 1.7, 1.4), SILVER, round=2, bias=-0.04, linec=(14, 9, 22), noise=0)
        for x0 in (-100, -8, 10, 84): cv.add(cv.ulimb(wp(x0), wp(x0 + 3), 2.4, 2.4), HATV[2:], round=2, bias=0.1, noise=0)
        c = wp(114)
        cres = cv.um([_ell(c, 20, 20, wa, 24)]) & ~cv.um([_ell(wp(120), 17, 17, wa, 22)])
        cv.add(cres, SILVER, round=3, contrast=1.2, bias=0.0, noise=0.04)
        cv.add(cv.um([_ell(c, 13.5, 13.5, wa, 20)]), SILVER, round=3, contrast=1.2, bias=0.04, noise=0.04)
        gl = cv.um([_ell(c, 10.6, 10.6, wa, 18)])
        cv.add(gl, [(96, 60, 190)] + GL, line=False, emissive=True, round=6, bias=0.0 + 0.3 * g, noise=0, cast=False)
        cv.add(cv.um([[rot((-7, -7), wa, c), rot((-3.4, -7), wa, c), rot((3, 7), wa, c), rot((-0.6, 7), wa, c)], [rot((1, -7), wa, c), rot((2.6, -7), wa, c), rot((8.6, 7), wa, c), rot((7, 7), wa, c)]]) & gl, [(255, 255, 255)], line=False, cast=False)
        if g > 0: cv.add(cv.um(circles=[(c[0], c[1], 10 + 10 * g)]), GL + [(255, 255, 255)], line=False, emissive=True, round=6, bias=0.2, noise=0, cast=False)
        if g > 0.8: _star(cv, c, 44, GL, 0.0, 0.12)
        b.points['tip'] = c
    staff()
    sleeve(shN, elN, g1, DEEP, 28)
    # the hat: a broad brim, a tall crown that has slumped back, a silver band
    brim = cv.um([spline([hd(-42, -7), hd(-22, -13), hd(4, -12.5), hd(30, -10), hd(46, -3), hd(28, -5.5), hd(4, -7.5), hd(-22, -7.5)], 6)])
    crown = cv.um([spline([hd(-14, -10), hd(-13, -24), hd(-9, -38), hd(-14, -50), (hd(-28, -56)[0] - w * 4, hd(-28, -56)[1] + 2 * sn(1)), hd(-8, -54), hd(4, -42), hd(11, -26), hd(15, -10)], 6)])
    cv.add(crown, HATV, round=8, bias=-0.04, frame=cv.fr(hc, ha), noise=0.1, nscale=4, folds=[(math.radians(80), 0.45, 0.12, 0.4)])
    cv.add(cv.um([[hd(-14.5, -17), hd(15, -17), hd(15.5, -11), hd(-14.5, -11)]]) & crown, SILVER[1:], line=False, round=2, bias=-0.06, noise=0.04)
    cv.add(cv.um([[hd(3, -16.5), hd(6, -14), hd(3, -11.5), hd(0, -14)]]), GL, line=False, emissive=True, cast=False)
    cv.add(brim, HATV, round=4, bias=0.04, frame=cv.fr(hc, ha), noise=0.08, nscale=4)
    # Shattered Sky: glass falling
    rn = P.get('rain', 0.0) * g
    if rn > 0.05:
        rs = np.random.RandomState(5)
        for i in range(12):
            x = H[0] - 120 + 280 * rs.rand(); y = -250 + 200 * rs.rand() * rn; ln = 10 + 12 * rs.rand()
            _shard(cv, (x, y), math.radians(70 + 20 * rs.rand()), ln, 2.2, MIRROR, bias=0.2, glint=GL)
    for (x, y, a, dz) in mirrors:
        if dz >= 0: _handmirror(cv, (x, y), a, 1.0, GL, lit)
    sm = P.get('smear')
    if sm:
        o = tor(6, -30); _arc(cv, o, 104, sm[0], sm[1], sm[2], GL, thick=0.3); _arc(cv, o, 84, sm[0] + 14, sm[1] - 8, sm[2] * 0.7, GL, thick=0.3)
    b.points.update(head=hc, chest=tor(2, -TL * 0.6), eye=hd(7, -4), hand=g1)
    return b

def WH(**kw):
    d = dict(lean=3, head=0, wang=-86, sway=0.0, orbit=0.0, pool=1.0, rain=0.0, gather=0.0, dead=0, mirs=(0,) * 15); d.update(kw); return d

HESPERA_POSES = dict(
    guard=WH(hip=(0, -122), grip=(34, -128), off=(-22, -112), orbit=1.0, mirs=(-70, -150, -10, -50, -210, 8, 60, -200, -6, 78, -130, 10, -84, -80, 4)),
    wind=WH(hip=(-6, -122), lean=-6, head=4, grip=(18, -150), wang=-112, off=(-34, -130), sway=0.7, mirs=(-80, -190, -30, -60, -230, -20, -30, -256, -10, -96, -140, -36, -100, -90, -30)),
    swing=WH(hip=(2, -121), lean=8, head=-2, grip=(40, -150), wang=-70, off=(30, -150), sway=-0.5, mirs=(20, -262, 20, 62, -240, 40, 96, -204, 60, 112, -160, 78, -60, -150, 0)),
    hit=WH(hip=(6, -118), lean=14, head=-6, grip=(46, -132), wang=-50, off=(52, -126), sway=-1.2, mirs=(120, -150, 80, 132, -110, 96, 126, -66, 112, 106, -30, 124, 96, -190, 60)),
    back=WH(hip=(3, -120), lean=8, head=-3, grip=(40, -130), wang=-74, off=(30, -116), sway=-0.4, mirs=(100, -150, 40, 104, -100, 50, 90, -60, 50, 60, -214, 20, -70, -130, 0)),
    cast=WH(hip=(-2, -124), lean=-3, head=-10, grip=(26, -168), wang=-90, off=(-34, -176), sway=0.5, gather=1.0, rain=1.0, mirs=(-96, -190, -40, -62, -250, -20, 0, -300, 0, 84, -236, 24, 106, -176, 40)),
    hurt=WH(hip=(-12, -120), lean=-14, head=12, grip=(14, -140), wang=-104, off=(-40, -150), sway=1.3, mirs=(-110, -200, -50, -60, -260, 30, 50, -250, -40, 100, -120, 60, -120, -70, 80)),
    dash=WH(hip=(12, -118), lean=16, head=-8, grip=(44, -124), wang=-30, off=(-24, -110), sway=-1.5, pool=1.3, mirs=(-60, -190, 70, -90, -150, 80, -100, -100, 84, -70, -60, 80, -30, -226, 60)),
    block=WH(hip=(-4, -121), lean=0, head=4, grip=(22, -130), wang=-92, off=(26, -150), sway=0.1, mirs=(62, -216, 0, 70, -180, 0, 62, -144, 0, 70, -108, 0, 62, -72, 0)),
    kneel=WH(hip=(-2, -64), lean=22, head=24, grip=(34, -86), wang=-84, off=(30, -24), sway=0.3, pool=1.25, mirs=(-90, -40, 60, -66, -96, -20, 84, -60, 30, 110, -24, 80, -110, -14, -70)),
    down=WH(hip=(0, -20), grip=(30, -10), off=(-20, -10), dead=1),
    smear_swing=(-150, -50, 0.8), smear_hit=(-80, 30, 1.0),
)

HESPERA = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=hespera, poses=HESPERA_POSES, bob=1.0,
               canvas=dict(W=760, H=520, ox=360, gy=470, k=1.38),
               portrait=_portrait(hespera, HESPERA_POSES['guard'], 'head', 0.5, 2, -8), body_box=dict(top=330, w=130, cx=0, cy=166))

CAST = dict(wisp=WISP, bog_shambler=SHAMBLER, mirror_heron=HERON, ferryman=FERRYMAN, mother_toad=MOTHER_TOAD, hespera=HESPERA)
