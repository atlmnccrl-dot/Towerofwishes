# A test character drawn from scratch: a glaive-bearer in slate plate, a teal cloak and a fur mantle.
# (A sample for the author's approval; not in the game.)
import math, sys, numpy as np
from scipy import ndimage as ndi
from forge import *

SLATE = ramp('#110e1e', '#1a162c', '#262040', '#352d55', '#483e6e', '#62578c', '#8a80b0', '#b9b2d8')
SLATED = ramp('#0e0c1a', '#161327', '#1f1a37', '#2a2449', '#372f5c')
TEAL = ramp('#06131e', '#09202d', '#0d313d', '#12474e', '#1a6362', '#2f8a80', '#63bba6')
TEALD = ramp('#040d16', '#071823', '#0a2531', '#0d3540', '#11484e')
TRIM = ramp('#3a2019', '#5f3724', '#8c5b36', '#b98550', '#e0b57a', '#f8dfae')
SKIN = ramp('#4a2940', '#7a4352', '#ad6763', '#d6927a', '#f0bf9e', '#ffe3c8')
HAIR = ramp('#24213f', '#3a3661', '#5a578a', '#8684b4', '#bdbbe0', '#efedff')
FUR = ramp('#3a3558', '#5d5884', '#8a86b0', '#b9b6d6', '#e2e0f2', '#ffffff')
STEEL = ramp('#1f1f3a', '#383d60', '#5d678c', '#8e9bbd', '#c6d3ea', '#f6fbff')
LEATH = ramp('#150d1b', '#241627', '#382032', '#51303f', '#704650')
SUIT = ramp('#09070f', '#0f0c1a', '#171228', '#211a38')
CYAN = ramp('#39d8f5', '#8ff0ff', '#e6fdff')

GUARD = dict(hip=(0, -41), lean=12, footF=(24, -4), footB=(-27, -4), head=0,
             grip=(-9, -42), wang=-11, lead=34, sway=0.0)

def build(cv, P, ph=0.0):
    """P: the pose (unit space, ground at y=0, facing right). ph: cloth phase."""
    s, c = math.sin, math.cos
    hip = P['hip']; la = math.radians(P['lean'])
    def tor(x, y): return rot((x, y), la, hip)          # torso-local to unit space
    neck = tor(0.5, -28)
    ha = la * 0.35 + math.radians(P['head'])
    hc = rot((2.4, -13), ha, neck)                    # head centre
    def hd(x, y): return rot((x * 1.3, y * 1.3), ha, hc)
    shN, shF = tor(-4.5, -24), tor(5, -24.5)              # near and far shoulders
    def reach(a, b, mx):
        d = math.hypot(b[0] - a[0], b[1] - a[1]); return b if d <= mx else (a[0] + (b[0] - a[0]) * mx / d, a[1] + (b[1] - a[1]) * mx / d)
    wa = math.radians(P['wang']); u = (c(wa), s(wa)); g1 = reach(shN, P['grip'], 27.4)
    def wp(x, y=0): return (g1[0] + u[0] * x - u[1] * y, g1[1] + u[1] * x + u[0] * y)
    g2 = reach(shF, wp(P['lead']), 27.4)
    elN = ik(shN, g1, 14.5, 13.5, -1); elF = ik(shF, g2, 14.5, 13.5, 1)
    hpF, hpB = (hip[0] + 2.5, hip[1] + 1), (hip[0] - 3, hip[1] + 1)
    knF = ik(hpF, P['footF'], 23, 23, -1); knB = ik(hpB, P['footB'], 23, 23, -1)
    w = P.get('sway', 0.0)
    N = neck
    WF = cv.fr(g1, wa)

    # ---- the cloak, behind everything: a long torn sweep on the wind ----
    def cp(x, y, k=1.0, o=0.0): return (N[0] + x + w * k * 7, N[1] + y + k * 3.0 * s(ph + o))
    top = spline([cp(4, 0, 0), cp(-8, -1.5, 0), cp(-26, -5, .5, .5), cp(-46, -3.5, .9, 1.3), cp(-66, 4, 1.2, 2.1), cp(-84, 15, 1.5, 2.9)], 8, closed=False)
    tip, h1, h2, h3, h4 = cp(-84, 15, 1.5, 2.9), cp(-72, 31, 1.4, 3.3), cp(-54, 43, 1.1, 3.9), cp(-34, 52, .8, 4.5), cp(-14, 53, .4, 5.0)
    hem = ragged(tip, h1, 3, 9, 11, (0.85, -0.5)) + ragged(h1, h2, 3, 10, 12, (0.6, -0.8))[1:] + ragged(h2, h3, 3, 9, 13, (0.3, -0.95))[1:] + ragged(h3, h4, 2, 7, 14, (0.1, -1))[1:]
    cloak = cv.um([top + hem + [cp(-6, 34, .1), cp(2, 12, 0)]])
    flow = math.atan2(tip[1] - N[1], tip[0] - N[0])
    CF = cv.fr(N, flow)
    cv.add(cloak, TEALD, round=10, contrast=0.8, bias=-0.06, frame=CF, noise=0.10, nscale=7,
           folds=[(math.pi / 2, 0.36, 0.17, ph), (math.pi / 2 + 0.25, 0.19, 0.10, 1.0 + ph * 0.7)])
    lit = cv.um([top + [cp(-70, 21, 1.4, 3.1), cp(-52, 17, 1.0, 2.2), cp(-34, 13, .7, 1.4), cp(-18, 12, .4, .8), cp(-6, 10, 0)]])
    cv.add(lit & cloak, TEAL, round=9, contrast=0.9, bias=-0.12, frame=CF, noise=0.12, nscale=6, line=False, cast=False,
           folds=[(math.pi / 2, 0.36, 0.17, ph + 0.5), (math.pi / 2 - 0.3, 0.22, 0.09, 2 + ph)])
    for i, (x, y, r) in enumerate([(-90, 22, 1.6), (-86, 31, 1.2), (-78, 40, 1.4), (-60, 52, 1.1)]):   # shreds on the wind
        q = cp(x, y, 1.6, 3.0 + i)
        cv.add(cv.um([[(q[0] - r * 2, q[1] - r * .3), (q[0] + r, q[1] - r), (q[0] + r * 1.6, q[1] + r)]]), TEALD, round=2, noise=0)

    # ---- the mane: long hair streaming back on the wind, in three strands ----
    root = hd(-6.5, -5)
    HFr = cv.fr(root, 0)
    for i, (dy, wd, ln, o, bi) in enumerate([(6.0, 3.2, 0.7, 1.6, -0.24), (3.6, 4.2, 0.86, 1.1, -0.2), (-3.2, 3.8, 0.92, 0.6, -0.18), (0.2, 6.6, 1.0, 0.0, -0.12)]):
        r0 = (root[0], root[1] + dy * 0.7)
        cs = [r0, (r0[0] - 14 * ln + w * 3, r0[1] - 3 + dy * 0.3 + 1.6 * s(ph + .5 + o)), (r0[0] - 30 * ln + w * 5, r0[1] - 2 + dy * 0.8 + 2.6 * s(ph + 1.4 + o)),
              (r0[0] - 46 * ln + w * 7, r0[1] + 5 + dy * 1.2 + 3.4 * s(ph + 2.4 + o)), (r0[0] - 60 * ln + w * 9, r0[1] + 15 + dy * 1.3 + 3.8 * s(ph + 3.3 + o))]
        cv.add(cv.um([ribbon(cs, [wd * 0.9, wd, wd * 0.95, wd * 0.62, 0.2])]), HAIR, round=4, contrast=1.1, bias=bi, noise=0.05,
               frame=HFr, folds=[(math.radians(78), 0.7, 0.12, i * 2.0)])

    # ---- far arm (behind the body) ----
    cv.add(cv.ulimb(shF, elF, 4.0, 3.4), SLATED, round=4)
    cv.add(cv.ulimb(elF, g2, 3.7, 3.0), SLATED, round=4)

    def leg(hp, kn, an, near):
        R = SLATE if near else SLATED
        ta = math.atan2(kn[1] - hp[1], kn[0] - hp[0]); sa = math.atan2(an[1] - kn[1], an[0] - kn[0])
        TFr, SFr = cv.fr(hp, ta), cv.fr(kn, sa)
        th = cv.ulimb(hp, kn, 6.0, 4.6); cv.add(th, SUIT if near else SLATED, round=5, bias=0.0, frame=TFr, noise=0.05)
        if near:   # the thigh plate, hung from the belt, with its trimmed lower edge
            pl = cv.um([spline([rot((1, -6.6), ta, hp), rot((14, -6.2), ta, hp), rot((19, -3), ta, hp), rot((17, 2.2), ta, hp), rot((7, 3.6), ta, hp), rot((0, 2)[::1], ta, hp)], 6)])
            cv.add(pl, SLATE, round=4, bias=-0.06, frame=TFr)
            cv.add(band(pl, 1, 1, 2) & pl, TRIM, line=False, round=2, bias=-0.1, noise=0.05)
        sh = cv.ulimb(kn, an, 5.0, 3.7); cv.add(sh, R, round=4, bias=-0.06 if near else -0.02, frame=SFr)
        if near:
            cv.add(cv.um([[rot((1, -5.6), sa, kn), rot((21, -4.2), sa, kn), rot((21, -3.0), sa, kn), rot((1, -3.9), sa, kn)]]) & sh, TRIM, line=False, round=2, bias=0.02, noise=0.04)
        # the knee: a pointed cop
        kc = cv.um([spline([rot((-4.6, -2), sa, kn), rot((-1, -7.2), sa, kn), rot((2.6, -8.6), sa, kn), rot((5.6, -4.4), sa, kn), rot((6.4, 1), sa, kn), rot((0, 3.6), sa, kn)], 5)])
        cv.add(kc, R, round=3, bias=0.03 if near else 0, frame=SFr)
        if near: cv.add(band(kc, 0, 1, 2) & kc, TRIM, line=False, round=2, bias=-0.12, noise=0.04)
        # the sabaton: a low armoured boot with a pointed toe
        ft = cv.um([spline([(an[0] - 3.8, an[1] - 3), (an[0] + 3.6, an[1] - 3.4), (an[0] + 7.4, an[1] - 0.2), (an[0] + 13.5, an[1] + 2.4), (an[0] + 15, an[1] + 4), (an[0] - 4.4, an[1] + 4), (an[0] - 5, an[1] + 0.6)], 5)])
        cv.add(ft, R, round=3, bias=-0.1)
        if near:
            cv.add(cv.um([[(an[0] + 4.6, an[1] - 2.6), (an[0] + 5.8, an[1] - 2.6), (an[0] + 9.2, an[1] + 3), (an[0] + 8, an[1] + 3)]]) & ft, TRIM, line=False, bias=-0.1, noise=0)

    leg(hpB, knB, P['footB'], False)

    # ---- the coat's back tail (teal, torn) ----
    b0, b1 = tor(-7, -3), tor(2, -2)
    bt = [b0, b1, (b1[0] - 2 - w * 2, b1[1] + 15), (hip[0] - 4 - w * 4 + 1.2 * s(ph + 1), hip[1] + 24)]
    bt += ragged(bt[-1], (hip[0] - 19 - w * 6 + 2 * s(ph + 2), hip[1] + 27), 3, 7, 21, (0.3, -1))[1:] + [(hip[0] - 14 - w * 3, hip[1] + 9)]
    cv.add(cv.um([bt]), TEALD, round=5, folds=[(math.radians(10), 0.7, 0.14, ph)], bias=-0.06, frame=cv.fr(hip, 0))

    leg(hpF, knF, P['footF'], True)

    # ---- hips and torso ----
    cv.add(cv.um([spline([tor(-6.5, -5), tor(7, -5), tor(7.5, 2.5), tor(0.5, 5.5), tor(-7, 3)], 6)]), SUIT, round=4)
    TFm = cv.fr(hip, la)
    chest = cv.um([spline([tor(-6, -5), tor(-7.8, -14), tor(-7.6, -22), tor(-4, -28), tor(3.6, -28), tor(8.6, -23), tor(9.6, -16), tor(7, -8.4), tor(5.6, -4), tor(-5, -3.6)], 7)])
    cv.add(chest, SLATE, round=7, contrast=1.1, bias=-0.1, frame=TFm)
    # the breastplate: a raised upper plate, a trimmed edge, a moon set in it
    upper = cv.um([spline([tor(-2, -27), tor(5, -27.6), tor(9.4, -22), tor(10, -15.6), tor(4, -13), tor(-2.5, -15.5)], 6)]) & chest
    cv.add(upper, SLATE, round=5, bias=0.0, frame=TFm, cast=False)
    cv.add(band(upper, 0, 1, 2) & upper, TRIM, line=False, round=2, bias=-0.1, noise=0.05)
    moon = cv.um(circles=[(*tor(5.4, -20.6), 2.7)]) & ~cv.um(circles=[(*tor(6.6, -21.6), 2.3)])
    cv.add(moon & chest, CYAN, line=False, emissive=True)
    low = cv.um([[tor(-7.6, -10.4), tor(8.4, -10), tor(8.2, -8.6), tor(-7.6, -9)]])
    cv.add(low & chest, TRIM, line=False, round=2, bias=-0.14, noise=0.04)
    # the belt, a pouch, the buckle
    cv.add(cv.ulimb(tor(-6.6, -4.8), tor(6.6, -4.2), 2.1, 2.1), LEATH, round=2, bias=0.05)
    cv.add(cv.um([spline([tor(-6.6, -3), tor(-1.6, -2.6), tor(-1.4, 3), tor(-6, 3.4)], 4)]), LEATH, round=3, bias=0.0)
    cv.add(cv.um([[tor(-5.4, -1.2), tor(-2.4, -1), tor(-2.4, -0.2), tor(-5.4, -0.4)]]), TRIM, line=False, bias=-0.1, noise=0)
    cv.add(cv.um([[tor(3.4, -6.4), tor(7.4, -6.2), tor(7.6, -2), tor(3.4, -2.4)]]), TRIM, round=2, bias=-0.05)
    cv.add(cv.um([[tor(4.6, -5.2), tor(6.4, -5.1), tor(6.4, -3.3), tor(4.6, -3.4)]]), [LEATH[0]], line=False)
    # the tabard: a long teal panel with a trimmed edge and gold marks, to a point
    f0, f1 = tor(0.5, -2.6), tor(8, -2.4)
    mid = ((f0[0] + f1[0]) / 2 + 2 + w * 4 + 1.2 * s(ph + 1.2), f1[1] + 30)
    fp = [f0, f1, (f1[0] + 4.6 + w * 3 + 0.8 * s(ph + .4), f1[1] + 14), (f1[0] + 3.4 + w * 4 + 1.2 * s(ph + 1.0), f1[1] + 24), mid, (f0[0] - 2.6 + w * 3 + 1.2 * s(ph + 1.6), f0[1] + 23), (f0[0] - 2.4, f0[1] + 10)]
    panel = cv.um([fp])
    PF = cv.fr(f0, math.atan2(mid[1] - f0[1], mid[0] - f0[0]) - math.pi / 2)
    cv.add(panel, TEAL, round=5, folds=[(0.15, 0.8, 0.10, ph + 1)], bias=-0.16, frame=PF, noise=0.08)
    inner = ndi.binary_erosion(panel, iterations=2)
    cv.add(panel & ~inner & ~band(panel, 0, -1, 3), TRIM, line=False, round=2, bias=-0.14, noise=0.06)
    # gold marks down the tabard: a stem with rising arms (drawn in the panel's own frame)
    def mk(x, y): return rot((x + 4.6, y), PF[1], f0)
    marks = []
    for y0 in (7, 14, 21):
        marks += [[mk(-0.5, y0 - 2.6), mk(0.5, y0 - 2.6), mk(0.5, y0 + 2.6), mk(-0.5, y0 + 2.6)], [mk(-2.6, y0 - 2.2), mk(-1.9, y0 - 2.6), mk(0, y0 + 0.2), mk(0, y0 + 1.2)], [mk(2.6, y0 - 2.2), mk(1.9, y0 - 2.6), mk(0, y0 + 0.2), mk(0, y0 + 1.2)]]
    cv.add(cv.um(marks) & inner, TRIM, line=False, bias=-0.02, noise=0)

    # ---- the glaive ----
    shaft = cv.ulimb(wp(-26), wp(72), 1.15, 1.15)
    cv.add(shaft, LEATH, round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-24, 16, 40, 62, 67):
        cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.8, 1.8), TRIM, round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-26, -1.8), wp(-35, 0), wp(-26, 1.8)]]), TRIM, round=2, noise=0)                 # the butt spike
    # the blade: a long curved edge, a hooked spur on its back, a ring where it meets the shaft
    blade = cv.um([spline([wp(70, 2.6), wp(82, 7.6), wp(96, 8.8), wp(110, 5.4), wp(122, -5.2), wp(110, -2.2), wp(98, -1.0), wp(88, -2.4), wp(79, -3.4), wp(70, -2.6)], 6)])
    spur = cv.um([spline([wp(78, -2.6), wp(80, -8), wp(86, -12.6), wp(84.6, -7), wp(87, -2.4)], 5)])
    cv.add(spur, STEEL, round=3, bias=-0.1, frame=WF)
    cv.add(blade, STEEL, round=6, contrast=1.2, bias=-0.12, frame=WF, noise=0.07, tex=lambda uu, vv: -0.035 * vv)
    core = cv.um([spline([wp(70, 0.2), wp(82, 4.4), wp(96, 5.4), wp(109, 2.6), wp(120.4, -5.0), wp(110, -6), wp(98, -6), wp(88, -6), wp(79, -6), wp(70, -6)], 6)])
    cv.add(blade & ~core, CYAN, line=False, round=2, emissive=True, bias=0.15, noise=0)
    cv.add(cv.um([[wp(84, 0.2), wp(86, 0.4), wp(87.4, 2.2), wp(85.4, 2.0)], [wp(92, 1.2), wp(94, 1.3), wp(95.4, 3.0), wp(93.4, 2.9)], [wp(100, 0.9), wp(102, 0.8), wp(103.4, 2.4), wp(101.4, 2.5)]]) & blade, CYAN, line=False, emissive=True)
    ring = cv.um(circles=[(*wp(73, 0), 3.9)]) & ~cv.um(circles=[(*wp(73, 0), 1.9)])
    cv.add(ring, TRIM, round=2, bias=-0.02, noise=0)
    cv.add(cv.um(circles=[(*wp(73, 0), 1.5)]), CYAN, line=False, emissive=True)

    # ---- the far hand on the shaft ----
    cv.add(cv.um(circles=[(*g2, 3.0)]), SLATED, round=2, bias=0.12)
    cv.add(cv.ulimb(rot((-5.5, 0), math.atan2(g2[1] - elF[1], g2[0] - elF[0]), g2), rot((-3.6, 0), math.atan2(g2[1] - elF[1], g2[0] - elF[0]), g2), 3.3, 3.2), SLATED, round=2, bias=0.05, noise=0)

    # ---- the scarf at the throat: a high wrapped collar, its tail joining the cloak ----
    sc = cv.um([spline([(N[0] - 9, N[1] - 1), (N[0] - 3, N[1] - 5.6), (N[0] + 5, N[1] - 4.6), (N[0] + 9, N[1] + 0.6), (N[0] + 7, N[1] + 6), (N[0] - 1, N[1] + 8), (N[0] - 9, N[1] + 6)], 6)])
    cv.add(sc, TEAL, round=4, bias=-0.1, frame=cv.fr(N, 0), folds=[(math.radians(20), 1.1, 0.12, 0)], noise=0.06)
    cv.add(band(sc, 0, 1, 2) & sc, TEALD, line=False, bias=-0.05, noise=0.04)

    # ---- the head ----
    HF = cv.fr(hc, ha)
    cv.add(cv.ulimb((neck[0] + 0.4, neck[1] - 1), hd(-0.5, 5), 3.4, 3.2), SKIN, round=3, bias=-0.3, noise=0)
    face_m = cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.2, -0.8), hd(9.9, 1.5), hd(8.4, 2.7), hd(8.6, 4.5), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(face_m, SKIN, round=7, contrast=0.85, bias=-0.1, noise=0.03, frame=HF)
    cv.add(cv.um([spline([hd(-1, 3), hd(4, 6.4), hd(6.6, 8.4), hd(2, 8.8), hd(-2.8, 5.8)], 4)]) & face_m, [SKIN[1]], line=False)    # the shade under the jaw
    cv.add(cv.um([[hd(3.9, -2.3), hd(7.7, -2.6), hd(7.7, -1.5), hd(3.9, -1.2)]]) & face_m, [(34, 20, 48)], line=False)             # the lash
    cv.add(cv.um([[hd(5.7, -1.5), hd(7.3, -1.6), hd(7.3, -0.1), hd(5.7, -0.1)]]) & face_m, CYAN, line=False, emissive=True)          # the eye
    cv.add(cv.um([[hd(3.4, -4.3), hd(8.0, -4.9), hd(8.0, -4.0), hd(3.4, -3.4)]]) & face_m, [(58, 50, 92)], line=False)             # the brow
    cv.add(cv.um([[hd(6.6, 4.5), hd(8.5, 4.4), hd(8.5, 5.2), hd(6.6, 5.3)]]) & face_m, [(128, 60, 76)], line=False)                # the mouth
    # hair: the crown, a fringe sweeping over the brow, a lock in front of the ear
    cap = cv.um([spline([hd(7.2, -6.8), hd(4.6, -11), hd(-2, -12.8), hd(-8.6, -10), hd(-11, -3), hd(-9.4, 5), hd(-6.4, 8.4), hd(-3.6, 6.4), hd(-3.2, 1), hd(-0.6, -3), hd(2.6, -4.6), hd(5.4, -4.4)], 6)])
    cv.add(cap, HAIR, round=7, contrast=1.15, bias=-0.1, frame=HF, noise=0.05, folds=[(math.radians(20), 0.9, 0.12, 0.5)])
    for pts in ([hd(1.6, -9.4), hd(7.6, -8.4), hd(9.4, -3.6), hd(6.4, -5.4), hd(4.4, -3.8)], [hd(-1.4, -6), hd(3.6, -7.6), hd(4.4, -2.2), hd(1.6, -3.6)],
                [hd(-4, -1), hd(-0.6, -3), hd(0.6, 5.4 + 0.5 * s(ph)), hd(-1.6, 9.6 + 0.8 * s(ph)), hd(-3.6, 5)]):
        cv.add(cv.um([pts]), HAIR, round=3, bias=-0.04, frame=HF, noise=0.04)

    # ---- near arm: upper arm, couter, vambrace, gauntlet, then the layered pauldron ----
    ua = math.atan2(elN[1] - shN[1], elN[0] - shN[0]); fa = math.atan2(g1[1] - elN[1], g1[0] - elN[0])
    cv.add(cv.ulimb(shN, elN, 4.4, 3.7), SUIT, round=4, bias=0.02, frame=cv.fr(shN, ua), noise=0.05)
    vam = cv.ulimb(rot((2.5, 0), fa, elN), g1, 4.3, 3.5); cv.add(vam, SLATE, round=4, bias=-0.04, frame=cv.fr(elN, fa))
    cv.add(cv.ulimb(rot((2.4, 0), fa, elN), rot((4.0, 0), fa, elN), 4.6, 4.5), TRIM, round=2, bias=-0.12, noise=0.04)
    cv.add(cv.ulimb(rot((10.2, 0), fa, elN), rot((11.2, 0), fa, elN), 3.9, 3.8), TRIM, round=2, bias=-0.16, noise=0.04)
    cv.add(cv.um([spline([rot((-3.6, -1), fa, elN), rot((-1, -4.4), fa, elN), rot((3, -3.4), fa, elN), rot((3.6, 2.4), fa, elN), rot((-1, 4.2), fa, elN), rot((-5.6, 3)[::1], fa, elN)], 5)]), SLATE, round=3, bias=0.02)
    cv.add(cv.um(circles=[(*g1, 3.5)]), SLATE, round=3, bias=0.1)
    cv.add(cv.um([[rot((-2.8, -1.4), wa, g1), rot((2.8, -1.4), wa, g1), rot((2.8, -0.4), wa, g1), rot((-2.8, -0.4), wa, g1)], [rot((-2.8, 0.9), wa, g1), rot((2.8, 0.9), wa, g1), rot((2.8, 1.7), wa, g1), rot((-2.8, 1.7), wa, g1)]]), [SLATE[0]], line=False)
    pa = (ua - math.pi / 2) * 0.55
    def pd(x, y): return rot((x, y), pa, shN)
    PFm = cv.fr(shN, pa)
    for (dy, sc, b) in [(7.0, 0.66, -0.12), (3.6, 0.78, -0.08)]:                                    # the lower lames
        lame = cv.um([spline([pd(-7 * sc, dy - 4), pd(0, dy - 6), pd(7.4 * sc, dy - 4), pd(6.6 * sc, dy + 1.2), pd(0, dy + 2.8), pd(-6.4 * sc, dy + 1.2)], 5)])
        cv.add(lame, SLATE, round=4, bias=b, frame=PFm)
        cv.add(band(lame, 0, 1, 2) & lame, TRIM, line=False, round=2, bias=-0.14, noise=0.05)
    p1 = cv.um([spline([pd(-6.4, -0.6), pd(-4, -5.4), pd(1, -7), pd(5.4, -6), pd(8.6, -8.2), pd(7.2, -2.2), pd(6.2, 2.6), pd(0, 4), pd(-6, 2.6)], 6)])
    cv.add(p1, SLATE, round=5, contrast=1.2, bias=-0.02, frame=PFm)
    cv.add(band(p1, 0, 1, 2) & p1, TRIM, line=False, round=2, bias=-0.08, noise=0.05)
    cv.add(cv.um(circles=[(*pd(0.5, -2.2), 1.5)]), TRIM, line=False, bias=0.05, noise=0)
    sm = P.get('smear')
    if sm:
        a0, a1, k = math.radians(sm[0]), math.radians(sm[1]), sm[2]
        n = 18; outer, inner = [], []
        for i in range(n + 1):
            t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
            outer.append((g1[0] + c(a) * 121, g1[1] + s(a) * 121)); inner.append((g1[0] + c(a) * (121 - 44 * th), g1[1] + s(a) * (121 - 44 * th)))
        arc = cv.um([outer + inner[::-1]])
        cv.add(arc, ramp('#1d7fb8', '#39d8f5', '#8ff0ff', '#e6fdff', '#ffffff'), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6,
               frame=cv.fr(g1, 0), tex=lambda uu, vv: 0.0, dither=0.2, cast=False)
    cv.glowc = (90, 228, 255); cv.glowa = P.get('glow', 115)

def frame(P, ph=0.0, W=320, H=176, ox=142, gy=164, k=1.38, scale=2):
    cv = Cv(W, H); cv.frame(ox, gy, k); build(cv, P, ph)
    return render(cv, scale=scale)

def mix(A, B, t):
    t = t * t * (3 - 2 * t); out = {}
    for k in A:
        a, b = A[k], B.get(k, A[k])
        if isinstance(a, tuple): out[k] = tuple(x + (y - x) * t for x, y in zip(a, b))
        elif a is None or b is None: out[k] = None
        else: out[k] = a + (b - a) * t
    return out

WIND = dict(hip=(-5, -41), lean=-6, footF=(22, -4), footB=(-27, -4), head=4, grip=(-14, -57), wang=-118, lead=16, sway=0.9)
SWING = dict(hip=(6, -38), lean=20, footF=(32, -4), footB=(-27, -4), head=-2, grip=(2, -56), wang=-50, lead=22, sway=-0.6)
HIT = dict(hip=(11, -34), lean=34, footF=(34, -4), footB=(-27, -4), head=-8, grip=(14, -40), wang=18, lead=26, sway=-1.3)
BACK = dict(hip=(5, -38), lean=20, footF=(30, -4), footB=(-27, -4), head=-3, grip=(3, -42), wang=3, lead=31, sway=-0.4)

def idle_frames(n=8, **kw):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n; P = dict(GUARD)
        dy = round(0.75 * math.sin(a) * 1.38) / 1.38
        P['hip'] = (0, -41 + dy); P['grip'] = (-9, -42 + dy * 0.8); P['sway'] = 0.12 * math.sin(a + 1); P['glow'] = 105 + 25 * math.sin(a)
        out.append(frame(P, a, **kw))
    return out

def attack_frames(**kw):
    seq = [(GUARD, 0), (mix(GUARD, WIND, 0.55), 0.5), (WIND, 1.0), (dict(mix(WIND, SWING, 0.15), sway=0.6), 1.4),
           (dict(SWING, smear=(-150, -50, 0.7)), 2.2), (dict(HIT, smear=(-95, 18, 1.0), glow=170), 3.0), (dict(HIT, smear=(-30, 18, 0.45), sway=-0.9, glow=150), 3.6),
           (dict(HIT, sway=-0.3), 4.1), (mix(HIT, BACK, 0.6), 4.6), (BACK, 5.1), (mix(BACK, GUARD, 0.5), 5.6), (GUARD, 6.28)]
    return [frame(P, ph, **kw) for P, ph in seq]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'lancer.png'
    frame(GUARD, 0.6).save(out); print('saved', out)
