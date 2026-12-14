# The bosses of the Hollow Archive and the Moon-Throne:
#   the_index (a card-catalogue cabinet that walks) · erased_knight (an ink knight, half his page torn out)
#   tithe_taker (the Collector's bailiff, with scales) · moth_queen (a moth-woman, hovering)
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
def _q(cv, pts): return cv.um([pts])

WALNUT = ramp('#140b16', '#22121c', '#371d25', '#51302e', '#704537', '#906044', '#b08256', '#cfa672')
WALNUT_FAR = dark(WALNUT, 8, 0.7)
BRASS = ramp('#2e1a10', '#553218', '#825320', '#b07c2c', '#d8a844', '#f2d47a', '#fff3c0')
CARD = ramp('#5c4c60', '#8c7a84', '#baa99e', '#dccdb6', '#f2e8ce', '#fffbea')
VIO = R['glowviolet']
VOID = ramp('#090514', '#130926', '#20103e', '#301858')
INKDOT = (52, 34, 70)

def grain(amp=0.05, f=0.9, seed=3):
    """wood grain that runs up the part (in the part's own frame)"""
    return lambda u, v: amp * np.sin(u * f + 5.0 * vnoise(u * 0.09, v * 0.03, seed))

# =====================================================================================
# The Index: a card-catalogue cabinet on carved legs. Its drawers open like mouths.
# The box is drawn three-quarter: the front (the drawers) to the right, a side panel to the left.
# =====================================================================================
IDX_A, IDX_B, IDX_H = (50.0, -8.0), (-30.0, -9.0), 108.0
IDX_ROWS = [(0.76, 0.90), (0.60, 0.76), (0.20, 0.34), (0.06, 0.20)]        # the small drawers' rows, top first (the maw lies between)
IDX_COLS = [(0.07, 0.357), (0.357, 0.643), (0.643, 0.93)]
IDX_MAW = (0.07, 0.93, 0.34, 0.60)

def index_beast(cv, spec, P, ph=0.0):
    """pose keys: hip (the middle of the base), tilt (degrees; positive leans forward), f1..f4 (feet: near corner, front, rear, hidden),
    maw (how far the wide drawer is out; negative: gone), dr (the twelve small drawers), lid (the eyes: 0 open, 1 shut),
    storm (cards in the air, grows with glow), burst (cards flung from the maw), spill (cards on the floor), lit (0: gone dark)"""
    o = _Pts(); sn = lambda q=0.0: math.sin(ph + q)
    hip = P['hip']; tilt = math.radians(P.get('tilt', 0.0)); lit = P.get('lit', 1.0); w = P.get('sway', 0.0)
    tg = max(0.0, min(1.0, (P.get('glow', 115) - 115) / 120.0))
    a, b, HH = IDX_A, IDX_B, IDX_H
    N = (-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2)
    la, lb = math.hypot(*a), math.hypot(*b); au, bu = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
    nrm = (-bu[0], -bu[1])                                                   # the way a drawer slides out
    def Wd(p): return _add(hip, rot(p, tilt))
    def Fp(u, v, e=0.0, up=0.0): return Wd((N[0] + a[0] * u + nrm[0] * e, N[1] + a[1] * u - HH * v + nrm[1] * e - up))
    def Sp(u, v): return Wd((N[0] + b[0] * u, N[1] + b[1] * u - HH * v))
    def fq(u0, u1, v0, v1, e=0.0): return [Fp(u0, v1, e), Fp(u1, v1, e), Fp(u1, v0, e), Fp(u0, v0, e)]
    def upv(d): return rot((0, -d), tilt)
    BF = cv.fr(Wd((0, 0)), tilt)
    alive = lit > 0.3
    def light(m, **kw):
        if alive: cv.add(m, VIO, line=False, emissive=True, **kw)
        else: cv.add(m, VOID, line=False, noise=0)

    # ---- the legs: carved, each foot a claw on a brass ball ------------------------------------
    limp = P.get('rest', 0.0) > 0.5
    def leg(jl, ft, bend, far):
        J = Wd(jl); C = WALNUT_FAR if far else WALNUT
        ft = reach(J, ft, 33.0); kn = ik(J, ft, 17, 17, bend)
        cv.add(cv.ulimb(J, kn, 6.2, 4.3), C, round=4, bias=-0.04, noise=0.08, frame=cv.fr(J, math.atan2(kn[1] - J[1], kn[0] - J[0])))
        cv.add(cv.ulimb(kn, ft, 3.7, 2.5), C, round=3, bias=-0.06, noise=0.06)
        cv.add(cv.um(circles=[(kn[0], kn[1], 4.7)]), C, round=3, bias=0.05, noise=0.06)                    # the carved knee
        cv.add(cv.um(circles=[(kn[0], kn[1], 1.6)]), [C[2]], line=False)
        fa = math.atan2(ft[1] - kn[1], ft[0] - kn[0]) - math.pi / 2 if limp else 0.0
        def fp(x, y): return rot((x, y), fa, ft)
        cv.add(cv.um(circles=[(*fp(0.6, 0.2), 3.0)]), dark(BRASS, 7, 0.75) if far else BRASS, round=3, bias=0.04, noise=0)   # the ball
        for (x, y) in [(-3.6, 2.6), (1.2, 3.2), (5.2, 1.8)]:
            cv.add(cv.ulimb(fp(-0.6, -3.2), fp(x, y), 1.5, 0.8), C, round=2, bias=0.04, noise=0)                # the claws

    leg((N[0] + a[0] + b[0], N[1] + a[1] + b[1] - 3), P['f4'], 1, True)
    leg((N[0] + b[0] + 5, N[1] + b[1] - 4), P['f3'], 1, True)
    leg((N[0] + a[0] - 5, N[1] + a[1] - 4), P['f2'], -1, False)
    leg((N[0] + 1.5, N[1] - 5), P['f1'], -1, False)

    # ---- the box ---------------------------------------------------------------------------------
    side = _q(cv, [Sp(0, 0), Sp(1, 0), Sp(1, 1), Sp(0, 1)])
    cv.add(side, WALNUT_FAR, round=3, contrast=0.8, bias=-0.08, frame=BF, noise=0.06, tex=grain(0.06, 0.8, 5), grad=(0.0, 0.05))
    inset = _q(cv, [Sp(0.16, 0.12), Sp(0.84, 0.12), Sp(0.84, 0.86), Sp(0.16, 0.86)])
    cv.add(inset, WALNUT_FAR, round=2, bias=-0.2, frame=BF, noise=0.06, tex=grain(0.05, 0.8, 9), cast=False)
    # a staple in the side panel, and the broken chain of whatever book it once held
    st = Sp(0.5, 0.62)
    if not limp:
        pts = [st]
        for i in range(1, 8): pts.append((st[0] + (0.5 * sn(0.7 * i) - w * 0.9) * (0.3 + 0.22 * i), st[1] + 3.4 * i))
        S = dark(R['steel'], 6, 0.8)
        for i in range(7):
            p0, p1 = pts[i], pts[i + 1]; m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            if i % 2 == 0:
                ring = cv.um(circles=[(m[0], m[1], 2.0)]); cv.add(ring, S, round=2, bias=0.06, noise=0)
                cv.add(cv.um(circles=[(m[0], m[1], 0.75)]) & ring, [S[0]], line=False, cast=False)
            else: cv.add(cv.ulimb(p0, p1, 1.0, 1.0), S, round=1, bias=0.16, noise=0)
    cv.add(cv.um(circles=[(st[0], st[1], 2.2)]), dark(BRASS, 7, 0.8), round=2, bias=0, noise=0)

    front = _q(cv, fq(0, 1, 0, 1))
    cv.add(front, WALNUT, round=3, contrast=0.9, bias=-0.14, frame=BF, noise=0.06, tex=grain(0.05, 0.9, 3))

    def slab(v0, t, ov, bias, top):
        """a moulding around the box at height v0: t thick, overhanging by ov"""
        K = (N[0] - ov * au[0] - ov * bu[0], N[1] - ov * au[1] - ov * bu[1] - v0)
        a2 = (a[0] + 2 * ov * au[0], a[1] + 2 * ov * au[1]); b2 = (b[0] + 2 * ov * bu[0], b[1] + 2 * ov * bu[1])
        def pt(x, y, up=0.0): return Wd((K[0] + a2[0] * x + b2[0] * y, K[1] + a2[1] * x + b2[1] * y - up))
        cv.add(_q(cv, [pt(0, 0), pt(0, 1), pt(0, 1, t), pt(0, 0, t)]), WALNUT_FAR, round=2, bias=bias, frame=BF, noise=0.05)
        cv.add(_q(cv, [pt(0, 0), pt(1, 0), pt(1, 0, t), pt(0, 0, t)]), WALNUT, round=2, bias=bias, frame=BF, noise=0.05)
        if top: cv.add(_q(cv, [pt(0, 0, t), pt(1, 0, t), pt(1, 1, t), pt(0, 1, t)]), WALNUT, round=3, contrast=0.7, bias=0.16, frame=BF, noise=0.05, tex=grain(0.04, 0.7, 11))
        return pt
    slab(0.0, 6.5, 2.0, -0.02, False)                                        # the plinth
    ct = slab(HH - 1.0, 5.5, 3.4, 0.04, True); T = 5.5                       # the cornice
    def finial(p, far):
        C = WALNUT_FAR if far else WALNUT
        cv.add(cv.ulimb(p, _add(p, upv(3.4)), 1.7, 1.2), C, round=2, bias=0, noise=0)
        cv.add(cv.um(circles=[(*_add(p, upv(5.6)), 2.7)]), C, round=3, bias=0.06, noise=0)
    finial(ct(0.94, 0.9, T), True); finial(ct(0.06, 0.9, T), True)
    # the crest over the brow: carved, a violet stone in a brass boss
    cr = spline([ct(0.08, 0.04, T), ct(0.2, 0.04, T + 3.0), ct(0.34, 0.04, T + 4.6), ct(0.43, 0.04, T + 10.5), ct(0.5, 0.04, T + 13.0), ct(0.57, 0.04, T + 10.5),
                 ct(0.66, 0.04, T + 4.6), ct(0.8, 0.04, T + 3.0), ct(0.92, 0.04, T)], 6, closed=False)
    crest = _q(cv, cr)
    cv.add(crest, WALNUT, round=4, bias=0.0, frame=BF, noise=0.06, tex=grain(0.04, 0.9, 13))
    boss = ct(0.5, 0.04, T + 6.0)
    cv.add(cv.um(circles=[(boss[0], boss[1], 3.1)]), BRASS, round=2, bias=0.0, noise=0)
    light(cv.um(circles=[(boss[0], boss[1], 1.7)]))
    finial(ct(0.04, 0.06, T), False); finial(ct(0.96, 0.06, T), False)

    # ---- the drawers -----------------------------------------------------------------------------
    dr = list(P.get('dr', (0,) * 12)); maw = P.get('maw', 0.0); lid = P.get('lid', 0.0)
    G = 0.007

    def box(u0, u1, v0, v1, e, teeth=False, seed=0):
        """an open drawer's near side, its lit inside and the cards that stand in it"""
        cv.add(_q(cv, [Fp(u0, v1), Fp(u0, v1, e), Fp(u0, v0, e), Fp(u0, v0)]), WALNUT_FAR, round=2, bias=0.02, frame=BF, noise=0.05)
        top = _q(cv, [Fp(u0, v1), Fp(u1, v1), Fp(u1, v1, e), Fp(u0, v1, e)])
        light(top, round=4, bias=-0.08, noise=0)
        n = max(1, int(e / 3.4)); du = (u1 - u0) * 0.1
        for j in range(n):
            ej = (j + 0.7) / n * e - 0.4
            if ej > e - 2.2: break
            h = 1.5 + 0.9 * ((j * 7 + seed * 3) % 3)
            cq = [Fp(u0 + du, v1, ej, h), Fp(u1 - du, v1, ej, h), Fp(u1 - du, v1, ej + 0.9), Fp(u0 + du, v1, ej + 0.9)]
            cv.add(_q(cv, cq), [CARD[4] if (j + seed) % 2 else CARD[3]] if alive else [CARD[1]], line=False, cast=False)
        if teeth:                                                            # the first cards stand tall: a row of teeth
            k = 9; zz = [Fp(u0 + du * 0.3, v1, e - 1.2)]
            for j in range(k):
                ua = u0 + du * 0.3 + (u1 - u0 - du * 0.6) * (j + 0.5) / k; ub = u0 + du * 0.3 + (u1 - u0 - du * 0.6) * (j + 1) / k
                zz += [Fp(ua, v1, e - 1.2, 5.6 + 1.6 * ((j * 5 + 1) % 3)), Fp(ub, v1, e - 1.2, 1.4)]
            zz[-1] = Fp(u1 - du * 0.3, v1, e - 1.2)
            cv.add(_q(cv, zz), CARD if alive else dark(CARD, 6, 0.6), round=2, bias=0.14, noise=0, cast=False)

    def knob(c, r=1.5):
        cv.add(cv.um(circles=[(c[0], c[1], r)]), BRASS, round=2, bias=0.02, noise=0)

    def small(i, u0, u1, v0, v1, e, eye):
        if e < -0.5:                                                         # the drawer is gone: an empty slot
            cv.add(_q(cv, fq(u0 + G, u1 - G, v0 + G, v1 - G)), VOID, round=3, bias=-0.1, noise=0); return
        e = max(0.0, e)
        if e > 0.8: box(u0 + G, u1 - G, v0 + G, v1 - G, e, seed=i)
        fr = _q(cv, fq(u0 + G, u1 - G, v0 + G, v1 - G, e))
        cv.add(fr, WALNUT, round=2, contrast=0.9, bias=0.02 + 0.03 * ((i * 5) % 3 - 1), frame=BF, noise=0.06, tex=grain(0.04, 0.9, 20 + i))
        uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
        if eye:
            c = Fp(uc, vc, e); s = 1 if eye > 0 else -1
            cv.add(cv.um(circles=[(c[0], c[1], 6.2)]), BRASS, round=2, bias=-0.02, noise=0)
            ball = cv.um(circles=[(c[0], c[1], 4.7)])
            if alive:
                cv.add(ball, VIO, line=False, emissive=True, round=3, bias=0.1, noise=0)
                cv.add(_q(cv, [_add(c, rot((-0.8, -4.2), tilt)), _add(c, rot((0.8, -4.2), tilt)), _add(c, rot((0.8, 4.2), tilt)), _add(c, rot((-0.8, 4.2), tilt))]) & ball, [(40, 16, 84)], line=False)
            else: cv.add(ball, VOID, line=False, noise=0)
            if lid > 0.02:                                                   # a brass lid, lower on the inner side: a frown
                y0 = -5.4 + 9.6 * lid
                lq = [rot((-6.4, -6.6), tilt), rot((6.4, -6.6), tilt), rot((6.4, y0 + 1.9 * s), tilt), rot((-6.4, y0 - 1.9 * s), tilt)]
                cv.add(_q(cv, [_add(c, q) for q in lq]) & ball, [BRASS[2], BRASS[3]], line=False, round=2, noise=0)
        else:
            cv.add(_q(cv, fq(uc - 0.066, uc + 0.066, vc + 0.006, vc + 0.046, e)), BRASS, round=1, bias=-0.04, noise=0)
            cv.add(_q(cv, fq(uc - 0.044, uc + 0.044, vc + 0.014, vc + 0.038, e)), [CARD[4]], line=False)
            mk = _q(cv, fq(uc - 0.03, uc + 0.012, vc + 0.021, vc + 0.031, e))
            if alive and i % 2 == 0: cv.add(mk, [VIO[0]], line=False, emissive=True)
            else: cv.add(mk, [INKDOT], line=False)
            knob(Fp(uc, vc - 0.032, e))

    def wide(e):
        u0, u1, v0, v1 = IDX_MAW
        if e < -0.5:
            cv.add(_q(cv, fq(u0 + G, u1 - G, v0 + G, v1 - G)), VOID, round=4, bias=-0.1, noise=0); return
        e = max(0.0, e)
        if e > 0.8: box(u0 + G, u1 - G, v0 + G, v1 - G, e, teeth=True, seed=5)
        fr = _q(cv, fq(u0 + G, u1 - G, v0 + G, v1 - G, e))
        cv.add(fr, WALNUT, round=3, contrast=0.95, bias=0.04, frame=BF, noise=0.06, tex=grain(0.05, 0.9, 41))
        rim = _q(cv, fq(u0 + 0.05, u1 - 0.05, v0 + 0.035, v1 - 0.035, e))
        cv.add(rim & ~ndi.binary_erosion(rim, iterations=1), [WALNUT[2]], line=False, cast=False)
        cv.add(_q(cv, fq(0.39, 0.61, 0.475, 0.535, e)), BRASS, round=1, bias=-0.04, noise=0)
        lab = _q(cv, fq(0.41, 0.59, 0.485, 0.525, e)); cv.add(lab, [CARD[4]], line=False)
        cv.add(_q(cv, fq(0.43, 0.53, 0.499, 0.511, e)) & lab, [INKDOT], line=False)
        for uc in (0.24, 0.76):                                              # two bail pulls
            c = Fp(uc, 0.44, e)
            cv.add(cv.um(circles=[(c[0], c[1], 3.0)]) & ~cv.um(circles=[(c[0], c[1] - 1.0, 2.0)]), BRASS, round=1, bias=0.0, noise=0)
            knob(Fp(uc - 0.05, 0.455, e), 1.1); knob(Fp(uc + 0.05, 0.455, e), 1.1)

    idle = [0.0] * 12
    if alive and not limp:
        for i in (1, 8, 9): idle[i] = 1.2 * sn(0.9 * i + 0.5)
    for r in (3, 2):                                                         # the lower rows first: what is higher lies over them
        v0, v1 = IDX_ROWS[r]
        for c in (2, 1, 0):
            i = r * 3 + c; small(i, IDX_COLS[c][0], IDX_COLS[c][1], v0, v1, dr[i] + (idle[i] if dr[i] > 0.5 else 0), 0)
    wide(maw + (1.4 * sn() if (alive and not limp and maw > 1) else 0))
    for r in (1, 0):
        v0, v1 = IDX_ROWS[r]
        for c in (2, 1, 0):
            i = r * 3 + c; small(i, IDX_COLS[c][0], IDX_COLS[c][1], v0, v1, dr[i] + (idle[i] if dr[i] > 0.5 else 0), (1 if c == 0 else -1) if (r == 1 and c != 1) else 0)

    mawc = Fp(0.5, 0.47, max(0.0, maw))
    # ---- the slam: streaks along the drawer's way, and the blow at its face -------------------------
    sm = P.get('smear')
    GS = [tuple(int(c * 0.55) for c in VIO[0])] + list(VIO) + [(255, 255, 255)]
    if sm:
        e = max(0.0, maw); k = sm[2]
        for (v, ln, wd, d) in [(0.66, 44, 1.6, 4), (0.63, 30, 1.1, -3), (0.31, 40, 1.5, 2), (0.27, 26, 1.0, -4)]:
            p0 = Fp(0.5 + 0.1 * d / 4, v, e + 4); p1 = Fp(0.5 + 0.1 * d / 4, v, e - ln * k)
            nn = rot((0, wd), tilt)
            cv.add(_q(cv, [(p0[0] + nn[0], p0[1] + nn[1]), p1, (p0[0] - nn[0], p0[1] - nn[1])]), GS, line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)
        if sm[0] == 1:
            c0 = Fp(0.62, 0.47, e - 2); na = math.atan2(nrm[1], nrm[0]) + tilt; n = 14; outer, inner = [], []
            for i in range(n + 1):
                t = i / n; an = na + math.radians(-78 + 156 * t); th = 0.06 + 0.5 * math.sin(math.pi * t) ** 1.4
                outer.append((c0[0] + math.cos(an) * 34, c0[1] + math.sin(an) * 26)); inner.append((c0[0] + math.cos(an) * (34 - 13 * th), c0[1] + math.sin(an) * (26 - 10 * th)))
            cv.add(_q(cv, outer + inner[::-1]), GS, line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)

    # ---- index cards in the air ------------------------------------------------------------------
    def card(c, ang, s=1.0, flat=1.0, glowing=False):
        def q(x, y): return rot((x * s, y * s * flat), ang, c)
        m = _q(cv, [q(-4.6, -3.1), q(4.6, -3.1), q(4.6, 3.1), q(-4.6, 3.1)])
        if glowing and alive: cv.add(m, VIO, line=False, emissive=True, noise=0); return
        cv.add(m, CARD if alive else dark(CARD, 6, 0.62), round=2, bias=0.14, noise=0, cast=False)
        cv.add(_q(cv, [q(-3.2, -1.5), q(2.0, -1.5), q(2.0, -0.6), q(-3.2, -0.6)], ) & m, [CARD[1]], line=False, cast=False)
        cv.add(_q(cv, [q(-3.2, 0.5), q(0.6, 0.5), q(0.6, 1.3), q(-3.2, 1.3)]) & m, [CARD[2]], line=False, cast=False)
    topc = ct(0.45, 0.5, T)
    if alive and not limp:
        for i in range(3):                                                   # a few always flutter up out of the top drawers
            t = ((ph / (2 * math.pi)) + i / 3.0) % 1.0
            s0 = Fp(0.5, 0.9, 2.0); c = (s0[0] - 8 - 30 * t + 5 * math.sin(6.3 * t * 1.5 + i * 2.1) - w * 8 * t, s0[1] - 6 - 62 * t)
            card(c, 0.5 + 5.0 * t + i * 1.9, min(1.0, 6 * t, 4 * (1 - t)), 0.35 + 0.65 * abs(math.cos(4.2 * t + i)))
    storm = P.get('storm', 0.0)
    if storm > 0.05 and alive:
        eye = _add(topc, upv(52)); n = int(storm * (7 + 15 * tg))
        r0 = 3.0 + 7.5 * tg
        cv.add(cv.um(circles=[(eye[0], eye[1], r0)]), VIO, line=False, emissive=True, round=4, bias=0.2, noise=0)
        cv.add(cv.um(circles=[(eye[0], eye[1], r0 + 5.0)]) & ~cv.um(circles=[(eye[0], eye[1], r0 + 3.6)]), [VIO[0], VIO[1]], line=False, emissive=True, noise=0)
        for j in range(n):
            th = j * 2.399 + ph * 1.3; rr = 16 + 5.2 * math.sqrt(j + 1) * (1.6 + 0.5 * tg)
            c = (eye[0] + math.cos(th) * rr * 1.45, eye[1] + math.sin(th) * rr * 0.62 + 6 - 0.9 * j * (0.3 + tg * 0.2))
            card(c, th * 1.7, 0.9 + 0.25 * ((j * 3) % 3) / 2, 0.4 + 0.6 * abs(math.cos(th * 2.3)), glowing=(j % 3 == 1))
        for j in range(4):                                                   # and a stream of them rising from the open maw
            t = ((ph * 0.35) + j / 4.0) % 1.0; c = _lerp(_add(mawc, upv(10)), eye, t)
            card((c[0] + 14 * math.sin(3.1 * t) * (1 - t), c[1]), 2.0 * t + j, 0.9, 0.5 + 0.5 * abs(math.cos(5 * t + j)), glowing=(j % 2 == 0))
    burst = P.get('burst', 0.0)
    if burst > 0.05:
        for j, (dx, dy, an) in enumerate([(16, -18, 0.4), (26, -6, 1.3), (22, 8, 2.4), (9, -28, 3.0), (33, -17, 0.9), (30, 14, 1.9)]):
            card((mawc[0] + dx * burst + 8, mawc[1] + dy * burst), an + ph, 1.0, 0.45 + 0.55 * ((j * 2) % 3) / 2, glowing=(j == 4))
    spill = P.get('spill', 0.0)
    if spill > 0.05:
        for j, (dx, an) in enumerate([(34, 0.1), (47, -0.25), (58, 0.3), (-52, 0.2), (72, -0.1), (41, 0.5), (86, 0.15), (-64, -0.3)]):
            if j >= int(8 * spill): break
            card((hip[0] + dx, -1.8 - (0.8 if j == 5 else 0)), an, 1.0, 0.42)

    if limp:                                                                 # drawers thrown out of it, lying open on the floor
        def loose(c, wd, hg, ang, seed):
            def q(x, y): return rot((x, y), ang, c)
            m = _q(cv, [q(-wd, -hg), q(wd, -hg), q(wd, hg), q(-wd, hg)])
            cv.add(m, WALNUT, round=3, bias=-0.04, frame=cv.fr(c, ang), noise=0.06, tex=grain(0.04, 0.9, seed))
            cv.add(_q(cv, [q(-wd + 2.6, -hg + 2.6), q(wd - 2.6, -hg + 2.6), q(wd - 2.6, hg - 2.2), q(-wd + 2.6, hg - 2.2)]), VOID, round=2, bias=-0.1, noise=0)
            for j in range(int(wd / 4)):
                x = -wd + 5 + j * 6.5 + (seed % 3)
                cv.add(_q(cv, [q(x, -hg + 4), q(x + 4.5, -hg + 3), q(x + 5, hg - 3.6), q(x + 0.6, hg - 3)]), dark(CARD, 6, 0.62), round=1, bias=0.1, noise=0, cast=False)
        loose((hip[0] + 96, -12.5), 22, 11.5, 0.05, 7)
        loose((hip[0] - 84, -8.5), 8, 7.5, -0.2, 4)
        loose((hip[0] + 62, -8.0), 8, 7.5, 0.3, 9)
    cv.glowc = GLOWC['glowviolet']; cv.glowa = P.get('glow', 115) if alive else 0
    o.points = dict(tip=Fp(0.5, 0.47, max(0.0, maw) + 2), hand=mawc, head=Fp(0.5, 0.97), chest=Fp(0.5, 0.5), eye=Fp(0.5, 0.68))
    return o

def IP(**kw):
    d = dict(hip=(0, -30), grip=(0, 0), tilt=0.0, f1=(-6, -3), f2=(42, -3), f3=(-42, -3), f4=(14, -3), maw=0.0, dr=(0,) * 12, lid=0.0, storm=0.0, burst=0.0, spill=0.0,
             lit=1.0, sway=0.0, rest=0.0)
    d.update(kw); return d

INDEX_POSES = dict(
    guard=IP(tilt=-1.5, maw=6, dr=(0, 3.5, 0, 0, 0, 0, 0, 0, 2.5, 3, 0, 0), lid=0.15),
    wind=IP(hip=(-9, -33), tilt=-15, f2=(33, -13), f1=(-10, -3), maw=0, lid=0.45, sway=0.8),
    swing=IP(hip=(5, -31), tilt=2, f2=(46, -3), f1=(0, -3), maw=36, lid=0.3, sway=-0.6),
    hit=IP(hip=(13, -28), tilt=10, f2=(54, -3), f1=(6, -3), f3=(-34, -3), maw=54, dr=(0, 2, 0, 0, 0, 0, 3, 0, 0, 0, 0, 2), lid=0.35, burst=1.0, sway=-1.2),
    back=IP(hip=(8, -29), tilt=6, f2=(50, -3), f1=(2, -3), maw=30, lid=0.2, sway=-0.4),
    cast=IP(hip=(-2, -33), tilt=-5, maw=30, dr=(9, 13, 8, 11, 9, 12, 9, 14, 8, 12, 8, 10), storm=1.0, sway=0.5),
    hurt=IP(hip=(-12, -29), tilt=-18, f2=(28, -11), f1=(-12, -3), maw=11, dr=(0, 6, 0, 0, 0, 0, 8, 0, 0, 0, 5, 0), lid=0.75, burst=0.5, sway=1.3),
    dash=IP(hip=(14, -27), tilt=15, f1=(-14, -3), f2=(63, -7), f3=(-34, -8), f4=(36, -3), maw=9, lid=0.4, sway=-1.5),
    block=IP(hip=(-2, -22), tilt=3, f2=(47, -3), f3=(-46, -3), f1=(-8, -3), lid=0.7),
    kneel=IP(hip=(4, -18), tilt=19, f2=(30, -3), f1=(-14, -3), f3=(-44, -3), f4=(6, -3), maw=20, dr=(0, 7, 0, 0, 0, 0, 10, 0, 5, 0, 0, 8), lid=0.85, spill=0.6, sway=0.3),
    down=IP(hip=(-6, -41), tilt=-84, f1=(22, -10), f2=(26, -52), f3=(14, -3), f4=(28, -34), maw=-1, dr=(0, -1, 0, 0, 0, 0, -1, 0, 0, 0, -1, 0), lid=1.0, spill=1.0, lit=0.0, rest=1.0),
    smear_swing=(0, 0, 0.8), smear_hit=(1, 0, 1.0),
)

def index_portrait(spec, k, W, H):
    kk = 1.9; cv = Cv(W, H); cv.ps = kk / 1.38
    g = dict(INDEX_POSES['guard'], maw=10, glow=150)
    cv.frame(W * 0.5 - 16 * kk, H * 0.47 + 91 * kk, kk)
    f = index_beast(cv, spec, g, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

THE_INDEX = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=index_beast, poses=INDEX_POSES, portrait=index_portrait, bob=0.9,
                 canvas=dict(W=640, H=460, ox=270, gy=420, k=1.38), body_box=dict(top=210, w=116, cx=14, cy=110))


# =====================================================================================
# giants: the kit's figure drawn larger (every part with it), for bosses that are people
# =====================================================================================
def giant(S):
    def build(cv, spec, P, ph=0.0):
        if P.get('bust'): return kit.figure(cv, spec, P, ph)
        cv.frame(cv.ox, cv.gy, cv.k * S); cv.ps = getattr(cv, 'ps', 1.0) * S
        f = kit.figure(cv, spec, P, ph)
        f.points = {k: (v[0] * S, v[1] * S) for k, v in f.points.items()}
        return f
    return build

def _tg(f): return max(0.0, min(1.0, (f.P.get('glow', 115) - 115) / 120.0))

# =====================================================================================
# The Erased Knight: a knight drawn in ink on paper. The back half of his page is torn away
# (the back of the helm, the back and one arm); the tear's edge is lit.
# =====================================================================================
PAPER = ramp('#2b2438', '#57506a', '#8d869a', '#bdb6c0', '#dfd9d6', '#f4efe6', '#fffdf6')
INKW = ramp('#07060c', '#0f0d17', '#191624', '#262234', '#363148', '#4a4460')
INKLINE = ramp('#16121f', '#2a2538', '#454056', '#68627a', '#8f899e', '#bcb6c6')
INK = (16, 12, 24)
WHITE = R['glowwhite']

def hatch(u, v):
    """pen hatching: it shows in the half tones, as on an ink drawing"""
    return -0.13 * (np.sin((u + v * 0.8) * 1.6) > 0.5)

def _mark_far(f): f.far_i = len(f.cv.parts)

def ink_helm(f):
    """a closed helm with a pointed visor: one lit slit to see by, a low comb"""
    cv, hd, N = f.cv, f.hd, f.neck; A = f.pal('armor'); lit = f.P.get('lit', 1.0) > 0.3
    cv.add(cv.ulimb((N[0] + 0.5, N[1] + 1.5), hd(0.5, 6.5), 5.6 * f.bk, 5.2 * f.bk), A, round=3, bias=-0.16, noise=0.03)                       # the gorget
    comb = cv.um([spline([hd(7.6, -11.2), hd(3, -16.4), hd(-4, -17.4), hd(-10.4, -13.4), hd(-9, -10.4), hd(-2, -12.6), hd(5, -11.4)], 5)])
    cv.add(comb, f.pal('suit'), round=3, bias=0.1, noise=0.04, frame=f.HF)
    dome = cv.um([spline([hd(9.4, -6.4), hd(7.0, -12.0), hd(0, -14.6), hd(-8, -12.4), hd(-11.8, -5), hd(-11.4, 3.6), hd(-8.4, 8.8), hd(-1, 10.2), hd(5, 9.6), hd(8.4, 3)], 6)])
    cv.add(dome, A, round=8, contrast=1.15, bias=-0.04, frame=f.HF, noise=0.03)
    cv.add(band(dome, 0, 1, 2) & dome, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.03)
    visor = cv.um([spline([hd(-0.6, -6.6), hd(6, -7.4), hd(10.6, -5.0), hd(15.4, 1.8), hd(11, 7.6), hd(4.4, 10.2), hd(-1.6, 7.6), hd(-2.6, 0)], 6)])
    cv.add(visor, A, round=6, contrast=1.2, bias=0.02, frame=f.HF, noise=0.03)
    cv.add(cv.um(circles=[(*hd(-1.0, -1.0), 1.9 * f.hs)]), f.pal('trim'), round=2, bias=0.0, noise=0)                                        # the pivot
    slit = cv.um([[hd(2.2, -3.9), hd(12.0, -3.1), hd(12.6, -1.5), hd(2.2, -1.9)]]) & visor
    cv.add(slit, [INK], line=False)
    eye = cv.um([[hd(4.4, -3.3), hd(11.6, -2.7), hd(11.8, -2.0), hd(4.4, -2.4)]]) & visor
    if lit: cv.add(eye, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[hd(x, 2.2), hd(x + 0.9, 2.2), hd(x + 0.5, 5.6), hd(x - 0.4, 5.6)] for x in (7.2, 9.4, 11.6)]) & visor, [INK], line=False)     # the breaths

def page_tabard(f, L=0.92):
    """the front panel of his coat is a strip of the page he was drawn on: lines of writing, a torn end"""
    cv, tor, w, ph = f.cv, f.tor, f.w, f.ph
    f0, f1 = tor(0.5, -2.6), tor(8 * f.bk, -2.4)
    mid = ((f0[0] + f1[0]) / 2 + 2 + w * 4 + 1.2 * f.sn(1.2), f1[1] + 30 * L)
    e1 = (f1[0] + 3.4 + w * 4 + 1.2 * f.sn(1.0), f1[1] + 29 * L); e0 = (f0[0] - 2.6 + w * 3 + 1.2 * f.sn(1.6), f0[1] + 27 * L)
    fp = [f0, f1, (f1[0] + 4.6 + w * 3 + 0.8 * f.sn(.4), f1[1] + 14 * L)] + ragged(e1, e0, 4, 3.4, 53, (0, -1)) + [(f0[0] - 2.4, f0[1] + 10 * L)]
    panel = cv.um([fp]); a = math.atan2(mid[1] - f0[1], mid[0] - f0[0]) - math.pi / 2
    PF = cv.fr(f0, a)
    cv.add(panel, PAPER, round=5, folds=[(0.15, 0.8, 0.08, ph + 1)], bias=-0.06, frame=PF, noise=0.04)
    inner = ndi.binary_erosion(panel, iterations=2)
    def mk(x, y): return rot((x + 4.6 * f.bk, y), a, f0)
    rows = []
    for j in range(8):
        y0 = (3.6 + j * 2.9) * L; x1 = 3.6 - 2.4 * ((j * 5 + 2) % 4 == 0) - 1.1 * (j % 3 == 1)
        rows.append([mk(-3.6, y0), mk(x1, y0), mk(x1, y0 + 0.95), mk(-3.6, y0 + 0.95)])
    cv.add(cv.um(rows) & inner, [INKLINE[1]], line=False, cast=False)

def ink_sword(f, L=70):
    """a long sword, its edge lit; the light grows along it as he gathers himself"""
    cv = f.cv; i0 = len(cv.parts)
    kit.w_sword(f, L=L, wide=3.0, glow=f.P.get('lit', 1.0) > 0.3, guard=8.6, blade='blade')
    tg = _tg(f)
    if tg > 0.2 and f.P.get('lit', 1.0) > 0.3:
        m = np.zeros((cv.H, cv.W), bool)
        for p in cv.parts[i0 + 3:]: m |= p['mask']
        halo = ndi.binary_dilation(m, iterations=1 + int(tg * 3.2)) & ~m
        cv.add(halo, WHITE, line=False, emissive=True, noise=0)

def torn_page(f):
    """tears the back half of him away: everything drawn so far is cut along a ragged line from above the helm to
    the hip, the far arm goes with it, the cut is lit and scraps of his page hang in the air behind it"""
    cv, hd, tor, bk, TL = f.cv, f.hd, f.tor, f.bk, f.TL
    t = f.P.get('torn', 0.0); lit = f.P.get('lit', 1.0) > 0.3; tg = _tg(f)
    i = getattr(f, 'far_i', None)
    if i is not None: del cv.parts[i:i + 3]                                  # the far arm and its hand
    dx = 7.0 * t; hx = dx * 0.7
    pts = [hd(1.5 + hx, -34), hd(-0.4 + hx, -15.5), hd(-3.6 + hx, -9), hd(-1.2 + hx, -2), hd(-3.8 + hx, 5), tor(-1.6 * bk + dx, -TL + 1), tor(-4.6 * bk + dx, -TL * 0.66),
           tor(-2.4 * bk + dx, -TL * 0.38), tor(-5.6 * bk + dx, -6), tor(-9.6 * bk + dx * 0.4, 2.5), tor(-19 * bk, 8)]
    inw = rot((1, 0), f.la); edge = [pts[0]]
    for j in range(len(pts) - 1):
        s = 1 if j % 2 == 0 else -1
        edge += ragged(pts[j], pts[j + 1], 3, 2.2, 70 + j, (inw[0] * s, inw[1] * s))[1:]
    poly = edge + [tor(-90, 26), tor(-90, -TL - 20), hd(-90, -40)]
    tear = cv.um([poly])
    body = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts: body |= p['mask']
    gone = body & tear
    for p in cv.parts:
        p['mask'] = p['mask'] & ~tear
        if p.get('ramp') is PAPER or (not p.get('emissive') and len(p['ramp']) == 5 and p['ramp'][0] == dark(PAPER)[0]):
            p.setdefault('tex', hatch); p.setdefault('linec', INK)
    cv.parts[:] = [p for p in cv.parts if p['mask'].any()]
    kept = body & ~tear
    rim = kept & ndi.binary_dilation(gone, iterations=2 + int(tg * 2))
    if lit: cv.add(rim, WHITE, line=False, emissive=True, noise=0)
    else: cv.add(rim, [PAPER[2], PAPER[3]], line=False, noise=0)
    # scraps of the page, adrift behind the tear
    sc = [(-12, -TL - 9, 2.6, 0.3), (-19, -TL + 7, 3.3, 1.6), (-14, -TL * 0.46, 2.3, 2.8), (-25, -TL - 18, 2.1, 4.1), (-29, -TL * 0.78, 2.7, 5.0), (-21, -3, 2.2, 0.9), (-34, -TL - 2, 1.8, 3.4)]
    for j, (x, y, s, o) in enumerate(sc):
        if f.P.get('bust') and j not in (0, 1, 3): continue
        c = tor(x + dx * 0.5, y); c = (c[0] + f.w * 4 - 1.6 * f.sn(o), min(-2.0, c[1] + 2.2 * f.sn(o + 1.3)))
        an = 0.7 * j + 0.5 * f.sn(o)
        m = cv.um([[rot(q, an, c) for q in [(-s, -s * 0.7), (s * 0.2, -s), (s, -s * 0.2), (s * 0.6, s * 0.8), (-s * 0.5, s * 0.6)]]])
        if lit and j in (3, 6): cv.add(m, WHITE, line=False, emissive=True, noise=0)
        else:
            cv.add(m, PAPER if lit else dark(PAPER, 7, 0.7), round=2, bias=0.16, noise=0, cast=False)
            cv.add(cv.um([[rot((-s * 0.6, -0.1), an, c), rot((s * 0.5, -0.1), an, c), rot((s * 0.5, 0.6), an, c), rot((-s * 0.6, 0.6), an, c)]]) & m, [INKLINE[2]], line=False, cast=False)

_K = stances.SWORD
KNIGHT_POSES = dict(_K,
    guard=dict(_K['guard'], lean=13, head=0),
    cast=dict(_K['cast'], grip=(7, -67), wang=-86, head=-8),
    block=dict(hip=(-2, -40), lean=0, footF=(17, F), footB=(-19, F), head=10, grip=(17, -59), wang=90, lead=None, off=(8, -36), sway=0.0),     # the blade planted, waiting
    kneel=dict(_K['kneel'], torn=0.35),
    down=dict(_K['down'], hip=(-8, -6), torn=0.5, lit=0.0),
)

ERASED_KNIGHT = dict(stance='sword', poses=KNIGHT_POSES, builder=giant(1.7), glow='glowwhite',
    pal=P(armor=PAPER, cloth=INKW, trim=INKLINE, skin=INKW, hair=INKW, steel=PAPER, blade=PAPER, leather=INKW, suit=INKW, glow='glowwhite', eye='glowwhite'),
    hair='bald', body=('plate', {}), tail=(True, P(pal='cloth', L=1.0)), weapon=(ink_sword, {}), weapon_front=True,
    arms='plate', pauldron='lames', legs='greaves', face=P(eye='glowwhite', glow=True), belt=P(pouch=False),
    behind=[_mark_far], mid=[page_tabard], headgear=[ink_helm, torn_page],
    build=P(bulk=1.14, shoulders=0.35, head=1.3, torso=29),
    canvas=dict(W=660, H=430, ox=300, gy=390, k=1.38), body_box=dict(top=226, w=120, cx=8, cy=128))


# =====================================================================================
# The Tithe-Taker: the Collector's bailiff. Tall, thin, masked; a pair of merchant's scales on a
# long haft, and a ledger on a chain that he throws.
# =====================================================================================
COATG = ramp('#0d0a12', '#18121d', '#261b28', '#382734', '#4e3842', '#684e54', '#87696a')
VEST = ramp('#1c0a1c', '#2f1029', '#481838', '#642247', '#853058', '#a8476c')
MASKW = ramp('#4a3c50', '#7a6a78', '#a8989c', '#d0c4bc', '#ece4d4', '#fffaf0')
GOLD = R['gold']; GLD = R['glowgold']

def w_scales(f, L=56, down=46):
    """merchant's scales on a haft: the beam swings (bal, degrees), the pans hang plumb and hold light"""
    cv, wp = f.cv, f.wp; tg = _tg(f); lit = f.P.get('lit', 1.0) > 0.3
    cv.add(cv.ulimb(wp(-down), wp(L), 1.3, 1.1), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 8, L - 8): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), GOLD, round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-down, -1.6), wp(-down - 7, 0), wp(-down, 1.6)]]), GOLD, round=1, noise=0)
    c = wp(L); ba = math.radians(f.P.get('bal', 0.0) + 4 * f.sn(0.7)); H = 17.0
    e0, e1 = rot((-H, 0), ba, c), rot((H, 0), ba, c)
    for k, e in enumerate((e0, e1)):
        hang = min(15.0, max(4.0, -4.0 - e[1])); px = e[0] - f.w * 2.2 + 0.8 * f.sn(1.1 + k * 2); py = e[1] + hang
        for dx in (-5.6, 5.6): cv.add(cv.um([[(e[0] - 0.4, e[1]), (e[0] + 0.4, e[1]), (px + dx + 0.4, py), (px + dx - 0.4, py)]]), [GOLD[2]], line=False, cast=False)
        r = 2.6 + 2.6 * tg + (1.0 if k else 0)
        if lit: cv.add(cv.um(circles=[(px, py - r * 0.6, r)]), GLD, line=False, emissive=True, noise=0)
        cv.add(cv.um([spline([(px - 7.4, py - 0.6), (px + 7.4, py - 0.6), (px + 5.2, py + 3.0), (px, py + 4.2), (px - 5.2, py + 3.0)], 4)]), GOLD, round=3, bias=-0.04, noise=0)
    cv.add(cv.um([ribbon([e0, rot((-H * 0.5, -1.6), ba, c), rot((0, -2.4), ba, c), rot((H * 0.5, -1.6), ba, c), e1], [0.9, 1.4, 1.9, 1.4, 0.9])]), GOLD, round=2, bias=0.0, noise=0)
    cv.add(cv.um([[wp(L - 2, -2.4), wp(L + 9, 0), wp(L - 2, 2.4)]]), GOLD, round=2, bias=0.04, noise=0)
    if lit: cv.add(cv.um(circles=[(c[0], c[1], 1.6)]), GLD, line=False, emissive=True)
    f.points['tip'] = wp(L + 8); f.reach = L + 10

def ledger(f):
    """the ledger on its chain: at the hip, or flung (led: where it is, from the hip)"""
    cv, P_ = f.cv, f.P; lit = P_.get('lit', 1.0) > 0.3
    if P_.get('bust'): return
    a0 = f.tor(-5.5 * f.bk, -4); led = P_.get('led', (-9, 13)); c = (f.hip[0] + led[0], min(-6.0, f.hip[1] + led[1] + 0.8 * f.sn(0.5)))
    an = math.radians(P_.get('lang', 8.0))
    if P_.get('ltr') and P_.get('lfrom') is not None:
        p0 = _add(f.hip, P_['lfrom']); p1 = _add(f.hip, P_['lvia'])
        g = GLD; cv.add(cv.um([ribbon([p0, p1, c], [0.3, 3.4, 7.0])]), [tuple(int(v * 0.55) for v in g[0])] + list(g) + [(255, 255, 255)], line=False, emissive=True, round=5, bias=0.12,
                        noise=0.16, nscale=6, dither=0.2, cast=False)
    mid = ((a0[0] + c[0]) / 2, (a0[1] + c[1]) / 2 + 0.12 * max(0.0, 30 - math.hypot(c[0] - a0[0], c[1] - a0[1])))
    ch = spline([a0, mid, c], 8, closed=False)
    for i, (x, y) in enumerate(ch):
        if i % 2 == 0: cv.add(cv.um(circles=[(x, min(y, -1.2), 1.0)]), R['steel'], round=1, bias=0.1, noise=0, cast=False)
    def q(x, y): return rot((x, y), an, c)
    cv.add(cv.um([[q(-5.2, -6.6), q(5.6, -6.6), q(5.6, 6.6), q(-5.2, 6.6)]]), [MASKW[3], MASKW[4]], round=1, noise=0)                 # the pages
    bk_ = cv.um([[q(-6.4, -7.4), q(4.6, -7.4), q(4.6, 7.4), q(-6.4, 7.4)]])
    cv.add(bk_, VEST, round=3, bias=0.02, noise=0.06, frame=cv.fr(c, an))
    cv.add(cv.um([[q(-6.4, -7.4), q(-4.4, -7.4), q(-4.4, 7.4), q(-6.4, 7.4)]]) & bk_, GOLD, line=False, round=2, bias=-0.1, noise=0)
    cv.add(cv.um([[q(1.6, -7.4), q(4.6, -7.4), q(4.6, -4.4)], [q(1.6, 7.4), q(4.6, 7.4), q(4.6, 4.4)]]) & bk_, GOLD, line=False, bias=-0.05, noise=0)
    coin = cv.um(circles=[(*q(-0.4, 0), 2.4)])
    if lit: cv.add(coin, GLD, line=False, emissive=True)
    else: cv.add(coin, [GOLD[1]], line=False)

def bailiff_head(f):
    """a blank mask with two lit slits, a tall narrow hat with a coin on its band"""
    cv, hd = f.cv, f.hd; lit = f.P.get('lit', 1.0) > 0.3
    m = cv.um([spline([hd(0.4, -9.0), hd(7.4, -8.6), hd(10.8, -3), hd(10.4, 4.4), hd(7.6, 11.6), hd(4.0, 14.4), hd(0.6, 8), hd(-0.4, -2)], 6)])
    cv.add(m, MASKW, round=5, bias=-0.02, frame=f.HF, noise=0.03)
    eyes = cv.um([[hd(3.0, -2.6), hd(6.4, -1.6), hd(6.4, -0.6), hd(3.0, -1.2)], [hd(8.4, -1.5), hd(10.4, -2.6), hd(10.4, -1.4), hd(8.4, -0.6)]]) & m
    if lit: cv.add(eyes, GLD, line=False, emissive=True)
    else: cv.add(eyes, [(20, 12, 30)], line=False)
    cv.add(cv.um([[hd(4.4, 5.6), hd(9.4, 5.0), hd(9.4, 5.8), hd(4.4, 6.5)]]) & m, [MASKW[0]], line=False)
    cv.add(cv.um([[hd(6.9, 6.0), hd(7.6, 6.0), hd(7.3, 12.6), hd(6.6, 12.6)]]) & m, [MASKW[1]], line=False)
    crown = cv.um([[hd(-9.6, -7.6), hd(-8.0, -27), hd(6.4, -29), hd(8.4, -8.2)]])
    cv.add(crown, f.pal('hat'), round=5, bias=-0.06, frame=f.HF, noise=0.08)
    cv.add(cv.um([[hd(-9.8, -12.4), hd(8.6, -13), hd(8.5, -9.4), hd(-9.7, -8.8)]]) & crown, VEST, line=False, round=2, bias=0.0, noise=0.04)
    coin = cv.um(circles=[(*hd(4.6, -11.0), 2.3 * f.hs / 1.2)])
    cv.add(coin, GOLD, round=2, bias=0, noise=0)
    brim = cv.um([spline([hd(-15, -6.4), hd(-8, -9.0), hd(2, -9.0), hd(12, -8.0), hd(16.6, -5.4), hd(10, -5.6), hd(0, -6.2), hd(-9, -5.6)], 6)])
    cv.add(brim, f.pal('hat'), round=3, bias=0.04, frame=f.HF, noise=0.06)
    wig = cv.um([spline([hd(-1, -6), hd(-9.6, -6), hd(-11.4, 2), hd(-9.4, 9), hd(-5, 11), hd(-2.4, 6), hd(-1.6, 0)], 5)])
    cv.add(wig, MASKW, round=4, bias=-0.2, frame=f.HF, noise=0.1, nscale=2, folds=[(0.2, 1.6, 0.14, 0)])

def tithe_build(S):
    g = giant(S)
    def build(cv, spec, P, ph=0.0):
        P = dict(P)
        if P.pop('smear', None): P['ltr'] = 1
        return g(cv, spec, P, ph)
    return build

_T = stances.scaled(stances.STAFF, 1.13)
def _tp(name, **kw): return dict(_T[name], **kw)
TITHE_POSES = dict(_T,
    guard=_tp('guard', led=(-9, 13), lang=8, bal=0),
    wind=_tp('wind', off=(-16, -62), led=(-25, -34), lang=-60, bal=-10),
    swing=_tp('swing', off=(6, -78), led=(6, -60), lang=-120, bal=8, lfrom=(-25, -34), lvia=(-14, -56)),
    hit=_tp('hit', off=(30, -52), led=(46, -8), lang=40, bal=14, lfrom=(6, -60), lvia=(40, -46)),
    back=_tp('back', off=(22, -44), led=(32, 12), lang=70, bal=6),
    cast=_tp('cast', led=(-10, 12), lang=14, bal=-14),
    hurt=_tp('hurt', led=(-18, 6), lang=-30, bal=24),
    dash=_tp('dash', led=(-22, 2), lang=-50, bal=10),
    block=_tp('block', led=(-8, 13), lang=6, bal=0),
    kneel=_tp('kneel', led=(-12, 20), lang=80, bal=30),
    down=_tp('down', led=(26, 4), lang=84, bal=40, lit=0.0),
    smear_swing=(0, 0, 1.0), smear_hit=(0, 0, 1.0),
)

TITHE_TAKER = dict(stance='staff', poses=TITHE_POSES, builder=tithe_build(1.33), glow='glowgold',
    pal=P(armor=COATG, robe=VEST, coat=COATG, cloth=VEST, sleeve=COATG, hat=COATG, trim='gold', skin=MASKW, hair='hgrey', steel='steel', leather='leather', suit='suit',
          boot='leather', wood='wood', glow='glowgold', eye='glowgold'),
    hair='bald', body=('robe', {}), skirt=P(pal='robe', open_coat='coat'), weapon=(w_scales, {}), collar=('scarf', P(pal='hat', big=1.25)),
    arms='wide', pauldron=None, legs='feet', hand='glove', face=P(eye='glowgold', glow=True), belt=P(pouch=False),
    mid=[ledger], headgear=[bailiff_head],
    build=P(bulk=0.84, shoulders=0.9, head=1.16, torso=32, thigh=26, shin=26, uarm=16.6, farm=15.6),
    canvas=dict(W=620, H=420, ox=280, gy=380, k=1.38), body_box=dict(top=208, w=80, cx=4, cy=118))

# =====================================================================================
# The Moth Queen: a moth-woman who hovers. Great wings with eye-spots, a crest of antennae, a fur ruff.
# =====================================================================================
MOTHW = ramp('#120a20', '#1f1232', '#31204a', '#493366', '#654a84', '#8568a4', '#aa8cc2', '#d2bbe0')
MOTHW_FAR = dark(MOTHW, 8, 0.68)
MOTHF = ramp('#3a3050', '#5c4e72', '#857698', '#b0a2bc', '#d8ccda', '#f4ecf0', '#ffffff')
MOTHB = ramp('#241a30', '#3a2a46', '#56405e', '#765a78', '#9a7c94', '#c0a4b4')
CARA = ramp('#0c0814', '#181024', '#281a3a', '#3c2852', '#54396c')

def moth_queen(cv, spec, P, ph=0.0):
    """pose keys: hip (the waist), lean, grip / off (the hands), head, wa / wb (fore and hind wings: the way they point, degrees),
    ws (their spread), fold (1: the near wings before the body), ab (the abdomen's tip, from the waist), pro (the proboscis: 0 coiled),
    dust (motes), lit"""
    o = _Pts(); sn = lambda q=0.0: math.sin(ph + q)
    H = P['hip']; la = math.radians(P.get('lean', 0)); lit = P.get('lit', 1.0) > 0.3; w = P.get('sway', 0.0); tg = max(0.0, min(1.0, (P.get('glow', 115) - 115) / 120.0))
    def tr(x, y): return _add(H, rot((x, y), la))
    N = tr(1, -30); ha = la * 0.4 + math.radians(P.get('head', 0)); HC = _add(N, rot((2, -11), ha))
    def hp(x, y): return _add(HC, rot((x, y), ha))
    FUR = dict(noise=0.2, nscale=2.2, dither=0.07)
    GS = [tuple(int(c * 0.55) for c in VIO[0])] + list(VIO) + [(255, 255, 255)]
    flut = 0.0 if not lit else 5.0 * sn()
    ws = P.get('ws', 1.0)

    def wing(root, ang, L, kind, far):
        a = math.radians(ang); C = MOTHW_FAR if far else MOTHW
        def q(x, y): return _add(root, rot((x * L * ws, y * L * ws), a))
        if kind == 0: sh = [(0, -0.05), (0.3, -0.26), (0.7, -0.36), (1.0, -0.22), (1.04, -0.02), (0.9, 0.16), (0.82, 0.22), (0.66, 0.24), (0.56, 0.32), (0.36, 0.3), (0.12, 0.16), (0, 0.06)]
        else: sh = [(0, -0.08), (0.34, -0.3), (0.72, -0.3), (0.96, -0.1), (1.0, 0.1), (1.24, 0.34), (0.94, 0.3), (0.7, 0.4), (0.4, 0.34), (0.12, 0.2), (0, 0.08)]
        m = cv.um([spline([q(*p_) for p_ in sh], 6)])
        cv.add(m, C, round=9, contrast=0.9, bias=-0.06, frame=cv.fr(root, a), noise=0.12, nscale=4, seed=3 + kind,
               tex=lambda u, v: 0.09 * np.sin(np.arctan2(v, u + 6.0) * 15.0))
        rimm = m & ~ndi.binary_erosion(m, iterations=3) & ~cv.um(circles=[(root[0], root[1], L * ws * 0.45)])
        cv.add(rimm, MOTHF if not far else dark(MOTHF, 7, 0.6), line=False, bias=-0.2, noise=0.2, nscale=2, cast=False)
        cv.add(cv.um([ribbon([q(0.3, -0.2), q(0.5, 0.0), q(0.42, 0.24)], [0.6, 1.5, 0.6])]) & m, [C[1]], line=False, cast=False)
        e = q(0.68, -0.07) if kind == 0 else q(0.62, 0.05); r = L * ws * (0.15 if kind == 0 else 0.13)
        cv.add(cv.um(circles=[(e[0], e[1], r)]) & m, [MOTHF[4] if not far else MOTHF[2]], line=False, cast=False)
        cv.add(cv.um(circles=[(e[0], e[1], r * 0.8)]) & m, [CARA[0]], line=False, cast=False)
        if lit and not far: cv.add(cv.um(circles=[(e[0], e[1], r * (0.56 + 0.12 * tg))]) & m, VIO, line=False, emissive=True, round=3, bias=0.1, noise=0)
        else: cv.add(cv.um(circles=[(e[0], e[1], r * 0.56)]) & m, [MOTHW[4] if lit else CARA[2]], line=False, cast=False)
        cv.add(cv.um(circles=[(e[0] + r * 0.12, e[1], r * 0.24)]) & m, [CARA[0]], line=False, cast=False)
        return e

    wr = tr(-4.5, -24); wa, wb = P.get('wa', -128), P.get('wb', 168); fold = P.get('fold', 0.0) > 0.5
    wing((wr[0] + 5, wr[1] - 2), wb - 9 + flut * 0.6, 62, 1, True)
    wing((wr[0] + 5, wr[1] - 3), wa + 10 - flut, 96, 0, True)
    def near_wings():
        wing(wr, wb + flut * 0.6, 62, 1, False)
        return wing(wr, wa - flut, 96, 0, False)
    spot = None
    if not fold: spot = near_wings()

    def arm(sh, hand, far):
        C = dark(MOTHB, 6, 0.75) if far else MOTHB
        hand = reach(sh, hand, 31.0); el = ik(sh, hand, 16, 16, 1 if far else -1)
        cv.add(cv.ulimb(sh, el, 2.8, 2.2), C, round=3, bias=-0.04, noise=0.04)
        cv.add(cv.ulimb(el, hand, 2.2, 1.6), C, round=2, bias=-0.04, noise=0.04)
        for da in (-0.5, 0.0, 0.5):
            d = math.atan2(hand[1] - el[1], hand[0] - el[0]) + da
            cv.add(cv.ulimb(hand, (hand[0] + math.cos(d) * 4.6, hand[1] + math.sin(d) * 4.6), 1.1, 0.5), C, round=1, bias=0.0, noise=0)
        return hand
    arm(tr(3, -25), P.get('off', (H[0] + 16, H[1] - 10)), True)

    # the abdomen: long, furred, banded, curling under her
    ab = P.get('ab', (-10, 44)); tip = (H[0] + ab[0] + w * 5, min(-2.0, H[1] + ab[1] + 1.5 * sn(1.0)))
    c1 = tr(-3, 14); c2 = ((c1[0] + tip[0]) / 2 - 6, (c1[1] + tip[1]) / 2 + 2)
    rb = ribbon([tr(0, -2), c1, c2, tip], [7.6, 9.4, 7.0, 1.2], 7)
    abm = cv.um([jag(rb, 1.3, 7, every=2)])
    cv.add(abm, MOTHF, round=8, contrast=0.95, bias=-0.1, frame=cv.fr(H, la), **FUR)
    for t in (0.3, 0.5, 0.68, 0.84):
        c = _lerp(_lerp(c1, c2, min(1, t * 1.6)), tip, max(0, t * 1.6 - 1) / 0.6 if t * 1.6 > 1 else 0)
        cv.add(cv.um(circles=[(c[0], c[1] + 3, 9.0)]) & ~cv.um(circles=[(c[0] + 1.0, c[1] - 0.6, 9.0)]) & abm, [MOTHW[3]], line=False, cast=False)
    for (x0, x1) in [(5, 9), (2, 3)]:                                        # thin legs, hanging
        k0 = tr(x0, 6); k1 = (k0[0] + 5, k0[1] + 10); k2 = (k1[0] - 3 - w * 3, min(-1.5, k1[1] + 12 + sn(x0)))
        cv.add(cv.ulimb(k0, k1, 1.3, 1.0), CARA, round=1, bias=0.3, noise=0); cv.add(cv.ulimb(k1, k2, 1.0, 0.6), CARA, round=1, bias=0.3, noise=0)
    # the bodice and the ruff
    tors = cv.um([spline([tr(-6, 0), tr(-7.4, -14), tr(-6, -27), tr(0, -31), tr(6.6, -26), tr(8.4, -16), tr(6, -4), tr(0, 2)], 6)])
    cv.add(tors, MOTHW, round=7, contrast=1.1, bias=0.02, frame=cv.fr(H, la), noise=0.08)
    cv.add(cv.um([[tr(3.4, -27), tr(5.0, -27), tr(4.0, -2), tr(2.6, -2)]]) & tors, GOLD, line=False, bias=-0.1, noise=0)
    gem = cv.um([[tr(4.2, -19), tr(6.4, -16), tr(4.2, -13), tr(2.0, -16)]])
    if lit: cv.add(gem, VIO, line=False, emissive=True)
    ru = spline([(N[0] - 14, N[1] + 3), (N[0] - 10, N[1] - 6), (N[0] - 1, N[1] - 8), (N[0] + 8, N[1] - 5), (N[0] + 13, N[1] + 2), (N[0] + 9, N[1] + 9), (N[0] - 1, N[1] + 12), (N[0] - 11, N[1] + 10)], 5)
    cv.add(cv.um([jag(ru, 3.8, 5)]), MOTHF, round=5, bias=-0.14, noise=0.22, nscale=2.2, seed=9, dither=0.08)

    # the head: a pale face, great dark eyes, feathered antennae swept up like a crown
    for k, (bx, tx, ty) in enumerate([(-2.0, -15, -27), (0.5, -6, -32), (3.0, 5, -31)]):
        b0 = hp(bx, -8); t0 = hp(tx - w * 3, ty + 1.2 * sn(k)); md = hp((bx + tx) / 2 - 2, (ty - 8) / 2 - 3)
        fe = ribbon([b0, md, t0], [1.6, 3.6 - 0.5 * k, 0.4])
        cv.add(cv.um([jag(fe, 1.4, 20 + k)]), MOTHF if k else dark(MOTHF, 7, 0.75), round=2, bias=-0.06, noise=0.1, nscale=2)
        cv.add(cv.um([ribbon([b0, md, t0], [0.6, 0.6, 0.3])]), GOLD, line=False, bias=0, noise=0, cast=False)
    head = cv.um([spline([hp(1, -9.6), hp(7, -8), hp(10.4, -3), hp(10, 3), hp(6.4, 8.6), hp(1, 8), hp(-5, 4), hp(-6.4, -3), hp(-4, -8)], 6)])
    cv.add(head, MOTHF, round=6, bias=-0.04, frame=cv.fr(HC, ha), noise=0.06)
    cv.add(cv.um([spline([hp(-6.6, -3), hp(-4, -9), hp(2, -10.4), hp(4, -7), hp(-1, -5.4), hp(-3.4, 1)], 5)]), MOTHW, round=4, bias=0.0, noise=0.1, nscale=2)
    eyem = cv.um([spline([hp(3.4, -4.6), hp(7.6, -5.2), hp(10.2, -2.6), hp(8.6, 0.8), hp(4.6, 0.4)], 5)]) & head
    cv.add(eyem, [CARA[0]], line=False)
    ein = cv.um([spline([hp(4.8, -3.4), hp(7.4, -3.9), hp(9.0, -2.4), hp(7.8, -0.5), hp(5.4, -0.7)], 4)]) & head
    if lit: cv.add(ein, VIO, line=False, emissive=True)
    cv.add(cv.um([[hp(-1, -10.6), hp(1.6, -14.6), hp(3.6, -10.6), hp(5.6, -14), hp(7.4, -9.6), hp(7, -8), hp(-1, -8.6)]]), GOLD, round=2, bias=0.0, noise=0)     # a small crown
    # the proboscis
    pro = P.get('pro', 0.0); mo = hp(9.6, 4.6)
    if pro > 4:
        d = ha + math.radians(P.get('pang', 8)); tipp = (mo[0] + math.cos(d) * pro, mo[1] + math.sin(d) * pro)
        sm = P.get('smear')
        if sm:
            nn = (-math.sin(d), math.cos(d))
            cv.add(_q(cv, [(mo[0] + nn[0] * 1.0, mo[1] + nn[1] * 1.0), _add(tipp, (nn[0] * 6 * sm[2], nn[1] * 6 * sm[2])), (tipp[0] + math.cos(d) * 14, tipp[1] + math.sin(d) * 14),
                           _add(tipp, (-nn[0] * 6 * sm[2], -nn[1] * 6 * sm[2])), (mo[0] - nn[0] * 1.0, mo[1] - nn[1] * 1.0)]), GS, line=False, emissive=True, round=4, bias=0.1, noise=0.14, nscale=5, dither=0.2, cast=False)
        cv.add(cv.ulimb(mo, tipp, 1.5, 0.7), CARA, round=1, bias=0.3, noise=0)
        if lit: cv.add(cv.um([[rot((0, -1.6), d, tipp), rot((7, 0), d, tipp), rot((0, 1.6), d, tipp)]]), VIO, line=False, emissive=True)
        o.points['tip'] = (tipp[0] + math.cos(d) * 6, tipp[1] + math.sin(d) * 6)
    else:
        cc = (mo[0] + 0.6, mo[1] + 3.0)
        cv.add(cv.um(circles=[(cc[0], cc[1], 2.8)]) & ~cv.um(circles=[(cc[0] - 0.3, cc[1] - 0.2, 1.4)]), CARA, round=1, bias=0.3, noise=0)
        o.points['tip'] = hp(12, 4)
    hand = arm(tr(-1, -25), P['grip'], False)
    if fold: spot = near_wings()
    # dust: lit motes shaken from the wings
    dust = P.get('dust', 0.0)
    if lit:
        n = 4 + int(dust * (8 + 18 * tg))
        for j in range(n):
            t = ((ph / (2 * math.pi)) + j * 0.381) % 1.0; th = j * 2.399
            rr = (26 + 52 * ((j * 7) % 5) / 4) * (1 if j < 4 else 1.0 + 0.5 * dust)
            c = (spot[0] + math.cos(th) * rr * (0.8 + 0.6 * dust) + (40 * dust if j >= 4 else 0) * t, spot[1] + math.sin(th) * rr * 0.6 + 26 * t)
            if c[1] > -2: continue
            r = (0.9 + 0.5 * (j % 3)) * min(1.0, 5 * (1 - t))
            if r > 0.5: cv.add(cv.um(circles=[(c[0], c[1], r)]), VIO, line=False, emissive=True, noise=0)
        if dust > 0.5:
            gc = _add(hand, (6, -8)); r = 3 + 7 * tg
            cv.add(cv.um(circles=[(gc[0], gc[1], r)]), VIO, line=False, emissive=True, round=4, bias=0.2, noise=0)
    cv.glowc = GLOWC['glowviolet']; cv.glowa = P.get('glow', 115) if lit else 0
    o.points.update(hand=hand, head=HC, chest=tr(2, -18), eye=hp(7, -2.4))
    return o

def MP(**kw):
    d = dict(hip=(0, -74), lean=6, head=0, grip=(18, -78), off=(14, -84), wa=-128, wb=166, ws=1.0, fold=0.0, ab=(-10, 44), pro=0.0, pang=8.0, dust=0.0, lit=1.0, sway=0.0)
    d.update(kw); return d

MOTH_POSES = dict(
    guard=MP(),
    wind=MP(hip=(-10, -80), lean=-14, head=-10, grip=(4, -96), off=(0, -100), wa=-104, wb=140, ab=(2, 42), sway=0.8),
    swing=MP(hip=(8, -72), lean=22, head=-6, grip=(-8, -70), off=(-12, -76), wa=-150, wb=178, ab=(-26, 30), pro=46, pang=4, sway=-0.8),
    hit=MP(hip=(18, -66), lean=32, head=-12, grip=(-2, -58), off=(-6, -64), wa=-162, wb=186, ab=(-34, 22), pro=66, pang=6, sway=-1.3),
    back=MP(hip=(10, -70), lean=18, head=-4, grip=(18, -70), off=(14, -76), wa=-140, wb=172, ab=(-18, 38), pro=24, sway=-0.4),
    cast=MP(hip=(-2, -82), lean=-6, head=-12, grip=(22, -112), off=(8, -116), wa=-112, wb=150, ws=1.12, ab=(-4, 46), dust=1.0, sway=0.5),
    hurt=MP(hip=(-12, -70), lean=-20, head=16, grip=(8, -76), off=(14, -92), wa=-152, wb=196, ws=0.9, ab=(10, 40), sway=1.3),
    dash=MP(hip=(14, -60), lean=44, head=-30, grip=(40, -64), off=(36, -72), wa=-172, wb=190, ab=(-40, 12), sway=-1.6),
    block=MP(hip=(-2, -66), lean=4, head=6, grip=(12, -80), off=(10, -88), wa=-66, wb=64, ws=0.92, fold=1.0, ab=(-6, 44)),
    kneel=MP(hip=(-4, -34), lean=24, head=24, grip=(22, -6), off=(18, -24), wa=178, wb=160, ws=0.9, ab=(-24, 26), sway=0.3),
    down=MP(hip=(-6, -11), lean=76, head=14, grip=(44, -4), off=(38, -8), wa=188, wb=176, ws=0.95, ab=(-40, 6), lit=0.0),
    smear_swing=(0, 0, 0.7), smear_hit=(0, 0, 1.0),
)

def moth_portrait(spec, k, W, H):
    kk = 2.3; cv = Cv(W, H); cv.ps = kk / 1.38
    cv.frame(W * 0.44 - 5 * kk, H * 0.5 + 114 * kk, kk)
    f = moth_queen(cv, spec, dict(MOTH_POSES['guard'], glow=140), 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

MOTH_QUEEN = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=moth_queen, poses=MOTH_POSES, portrait=moth_portrait, bob=2.4,
                  canvas=dict(W=760, H=500, ox=360, gy=450, k=1.38), body_box=dict(top=180, w=70, cx=2, cy=128))

CAST = dict(the_index=THE_INDEX, erased_knight=ERASED_KNIGHT, tithe_taker=TITHE_TAKER, moth_queen=MOTH_QUEEN)
