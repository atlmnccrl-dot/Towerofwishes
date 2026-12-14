# Port Vesper's foes: what the harbour of wrecks sends against you under its endless dusk.
#   wreck_crab (a crab under a sea-chest) · drowned_corsair (boat hook and rusty pistol) · lantern_jelly (a ship's lantern for a bell)
#   figurehead (a ship's carving that walks) · krakens_hand (one vast arm from the harbour) · maren (Captain Maren, the Tideless)
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw
F = stances.F

# ---- the wrecks' colours ---------------------------------------------------------------------------
WRECK = ramp('#120c14', '#21151e', '#35222a', '#4c3336', '#684a44', '#876652', '#a88a68')         # waterlogged timber
TAR = ramp('#09070e', '#110e18', '#1b1724', '#282232', '#383044', '#4c425a')                      # tarred, black wood
OLDBRASS = ramp('#22160e', '#412a14', '#684620', '#94702c', '#bc9a44', '#e0c672', '#f8e8a8')
VERDI = ramp('#0a211f', '#10362f', '#1a5142', '#2b7158', '#499472', '#7cbc98', '#b8e4c4')        # verdigris, sea-green
WEED = ramp('#081816', '#0d2a22', '#15402f', '#235c3e', '#377c52', '#58a06e')
BARN = ramp('#2e2a3a', '#4e4a5c', '#77737f', '#a29ea2', '#cbc7c0', '#ece8dc')                     # barnacles, old bone
ROPE = ramp('#2c2028', '#4a3634', '#6e5444', '#927658', '#b89c74', '#dcc49c')
CRABSH = ramp('#200e18', '#3a1722', '#5c2529', '#84382c', '#aa5736', '#cc804a', '#eab076')        # the crab's shell
CRABBELLY = ramp('#3a2a30', '#5c4644', '#84685a', '#aa8e74', '#ceb694', '#ecdcbc')
SMOKE = ramp('#6a6480', '#9a94aa', '#c8c4d0', '#eceaf0')
WATER = ramp('#060a18', '#0a1226', '#101c38', '#18294c', '#243a62', '#34507c')                    # the harbour at dusk
FOAM = ramp('#5a6c9a', '#8a9cc4', '#c0cce6', '#eef2fc')

class _Body:
    def __init__(s): s.points = {}

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _cl(v, a=0.0, b=1.0): return max(a, min(b, v))
def _hot(G): return [tuple(int(c * 0.55) for c in G[0])] + list(G) + [(255, 255, 255)]

def _arc(cv, o, r, a0, a1, k, G, th=0.36, n=18):
    """the trail of a swing: an arc about o from a0 to a1 (degrees), thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; h = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((o[0] + math.cos(a) * r, o[1] + math.sin(a) * r)); inner.append((o[0] + math.cos(a) * (r - r * th * h), o[1] + math.sin(a) * (r - r * th * h)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(G), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(o, 0), dither=0.2, cast=False)

def _streak(cv, a, b, wd, G):
    """a streak of light from a (a point) to b (its wide end)"""
    d = math.atan2(b[1] - a[1], b[0] - a[0])
    cv.add(cv.um([[a, rot((0, -wd), d, b), rot((wd * 0.8, 0), d, b), rot((0, wd), d, b)]]), _hot(G)[:4], line=False, emissive=True, round=3, bias=0.12, noise=0.12, nscale=5, dither=0.2, cast=False)

def _star(cv, c, r, G, n=4, a0=0.0, thin=0.28):
    pts = []
    for i in range(n * 2):
        a = a0 + math.pi * i / n; rr = r if i % 2 == 0 else r * thin
        pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
    cv.add(cv.um([pts]), [G[0], G[1], G[2], (255, 255, 255)], line=False, emissive=True, round=3, bias=0.1, noise=0, cast=False)

def _barnacles(cv, pts, clip=None):
    for (x, y, r) in pts:
        m = cv.um(circles=[(x, y, r)])
        if clip is not None: m = m & clip
        cv.add(m, BARN, round=2, bias=0.02, noise=0, cast=False)
        cv.add(cv.um(circles=[(x + 0.2, y - 0.1, r * 0.42)]) & m, [BARN[0]], line=False)

def _weed(cv, root, ln, w, ph, o=0.0, wd=1.6, drift=-0.25, rmp=WEED, floor=-0.8):
    """a strand of weed hanging from root, swaying"""
    cs = [root]
    for i in (1, 2, 3):
        t = i / 3.0
        cs.append((root[0] + drift * ln * t - w * 3 * t + 1.3 * t * math.sin(ph + o + i * 0.9), min(floor, root[1] + ln * t)))
    cv.add(cv.um([ribbon(cs, [wd * 0.8, wd, wd * 0.8, 0.25])]), rmp, round=2, bias=-0.04, noise=0.06, cast=False)

def _planks(step=11.0, off=2.0, amt=0.22):
    return lambda u, v: -amt * (np.mod(v + off, step) < 1.1) + 0.05 * np.sin(u * 0.45 + 2.0 * vnoise(u * 0.06, v * 0.35, 9))

# =====================================================================================
# Wreck Crab: a big crab that wears a broken sea-chest for a shell; gold gleams under the lid
# =====================================================================================
def crab(cv, spec, P, ph=0.0):
    """pose keys: hip (the shell's centre), tl (tilt), grip/wang/open (the near claw: place, angle, gape), off/wang2/open2 (the far claw),
    lid (the chest lid's angle), chest ((dx, dy, turn): the chest off its seat), tuck, eyes (stalk length), shut, legs (spread), lx, flat, air, dark"""
    o = _Body(); G = R['glowgold']; sn = lambda a=0.0: math.sin(ph + a)
    B = P['hip']; tl = math.radians(P.get('tl', 0.0)); w = P.get('sway', 0.0)
    out = P.get('dark', 0) > 0.5; spd = P.get('legs', 1.0); lx = P.get('lx', 0.0); flat = _cl(P.get('flat', 0.0)); tuck = _cl(P.get('tuck', 0.0))
    def bp(x, y): return rot((x, y), tl, B)
    SH, SHf, BL = CRABSH, dark(CRABSH, 7, 0.72), CRABBELLY
    BF = cv.fr(B, tl)

    def leg(jx, jy, tx, far, i):
        C = SHf if far else SH
        J = bp(jx, jy); T = (B[0] + tx * spd + lx + (6 if far else 0), -0.6 - (2.6 if far else 0))
        if P.get('air', 0) > 0.5: T = (J[0] - 17 - i * 2, J[1] + 9 + i * 1.5)
        T = reach(J, T, 27.0)
        K = ik(J, T, 11.5, 16.5, 1 if T[0] < J[0] else -1)
        K = (K[0], _lerp((0, K[1]), (0, -3.2), flat)[1])
        cv.add(cv.ulimb(J, K, 3.5, 2.7), C, round=3, bias=-0.06, noise=0.08, nscale=3)
        cv.add(cv.ulimb(K, _lerp(K, T, 0.55), 2.6, 1.9), C, round=3, bias=-0.02, noise=0.06)
        cv.add(cv.ulimb(_lerp(K, T, 0.5), T, 1.9, 0.5), dark(C, 7, 0.8), round=2, bias=0.0, noise=0)
        cv.add(cv.um(circles=[(K[0], K[1], 2.9)]), C, round=2, bias=0.06, noise=0)

    def claw(c, ang, gape, far, size=1.0):
        C = SHf if far else SH; a = math.radians(ang); z = size
        def q(x, y): return rot((x * z, y * z), a, c)
        QF = cv.fr(c, a)
        hg = q(6.5, -3.2); da = a - gape * 0.95
        def dq(x, y): return rot((x * z, y * z), da, hg)
        low = cv.um([spline([q(4, 1), q(12, 2.2), q(19, 1.6), q(24.5, -0.6), q(21, 4.6), q(13, 7.4), q(4, 7)], 5)])
        up = cv.um([spline([dq(-1.5, -4.2), dq(7, -6.6), dq(15, -4.6), dq(19.5, 0.8), dq(13, 0.6), dq(6, 1.6), dq(-1, 2.6)], 5)])
        palm = cv.um([spline([q(-9, 0.5), q(-6.5, -6), q(1, -8.6), q(8, -7), q(11, -1), q(9.5, 5.5), q(2, 8.2), q(-6, 6)], 6)])
        cv.add(up, C, round=4, contrast=1.1, bias=-0.04, frame=cv.fr(hg, da), noise=0.08, nscale=3)
        cv.add(low, C, round=4, contrast=1.1, bias=-0.08, frame=QF, noise=0.08, nscale=3)
        # the pale cutting edges and their teeth
        cv.add(cv.um([[dq(3, 1.2), dq(8, 0.2), dq(13, 0.2), dq(18.6, 0.6), dq(13, 1.4), dq(7, 2.4)]]) & up, [BL[3] if not far else BL[2]], line=False)
        cv.add(cv.um([[q(6, 1.0), q(12, 2.0), q(19, 1.4), q(23.6, -0.4), q(19, 2.8), q(12, 3.6), q(6, 2.6)]]) & low, [BL[4] if not far else BL[2]], line=False)
        cv.add(palm, C, round=6, contrast=1.1, bias=-0.02, frame=QF, noise=0.12, nscale=3, seed=5)
        cv.add(cv.um(circles=[(*q(-2, -3.6), 1.5 * z), (*q(3.4, -4.4), 1.1 * z), (*q(1, 0.4), 1.2 * z)]) & palm, [C[5]], line=False)
        cv.add(cv.um([spline([q(-7, 3), q(0, 5), q(8, 4), q(8.6, 6), q(1, 8.4), q(-6, 6.2)], 4)]) & palm, [BL[2] if not far else BL[1]], line=False)
        return q(22, 0.5), q(13, 0.0)

    def arm(sh, c, ang, far):
        C = SHf if far else SH; a = math.radians(ang)
        wr = rot((-8, 1), a, c); wr2 = reach(sh, wr, 23.5)
        el = ik(sh, wr2, 12, 12, -1 if not far else 1); el = (el[0], min(el[1], -3.4))
        cv.add(cv.ulimb(sh, el, 3.8, 3.2), C, round=3, bias=-0.08, noise=0.08, nscale=3)
        cv.add(cv.ulimb(el, wr, 3.3, 3.9), C, round=3, bias=-0.04, noise=0.08, nscale=3)
        cv.add(cv.um(circles=[(el[0], el[1], 3.5)]), C, round=2, bias=0.04, noise=0)

    def eye(bx, by, far, ao):
        e = P.get('eyes', 1.0); base = bp(bx, by)
        top = (base[0] + 1.6 * e + w * 1.6 + 0.7 * sn(ao), base[1] - 2.5 - 9.5 * e)
        cv.add(cv.ulimb(base, top, 1.35, 1.15), SHf if far else SH, round=2, bias=0.02, noise=0)
        cv.add(cv.um(circles=[(top[0], top[1] - 0.8, 2.8)]), [(16, 10, 22), (34, 20, 36), (58, 36, 50)], round=2, bias=0.0, noise=0)
        if out or P.get('shut', 0) > 0.5:
            cv.add(cv.um([[(top[0] - 1.6, top[1] - 1.1), (top[0] + 2.0, top[1] - 1.1), (top[0] + 2.0, top[1] - 0.3), (top[0] - 1.6, top[1] - 0.3)]]), [(90, 64, 70)], line=False)
        else:
            cv.add(cv.um(circles=[(top[0] + 0.5, top[1] - 0.8, 1.55)]), G, line=False, emissive=True)
        return top

    def chest():
        cd = P.get('chest', (0.0, 0.0, 0.0)); s0 = bp(-5, -6.5); CO = (s0[0] + cd[0], s0[1] + cd[1]); ca = tl * 0.8 + math.radians(cd[2] - 4)
        def c(x, y): return rot((x, y), ca, CO)
        CF = cv.fr(CO, ca)
        lid = math.radians(max(0.0, P.get('lid', 6.0) + (0.0 if out else 1.4 * sn(0.7))))
        hinge = c(-24, -24); la = ca - lid
        def l(x, y): return rot((x, y), la, hinge)
        LF = cv.fr(hinge, la)
        # a splintered hull plank lashed across the back, a nail through it
        pk = [c(-21, -3), c(-15, -3), c(-27, -45), c(-30, -49), c(-31, -43), c(-34, -45), c(-34.5, -39)]
        pa = math.atan2(c(-30, -44)[1] - c(-18, -3)[1], c(-30, -44)[0] - c(-18, -3)[0])
        cv.add(cv.um([pk]), dark(WRECK, 7, 0.8), round=3, bias=-0.02, noise=0.1, nscale=3, frame=cv.fr(c(-18, -3), pa), tex=lambda u, v: 0.06 * np.sin(v * 1.1))
        cv.add(cv.um(circles=[(*c(-28.5, -36), 1.1)]), [BARN[3]], line=False, cast=False)
        _weed(cv, c(-31, -44), 13, w, ph, 0.4, 1.4)
        # what is inside: gold light between the box and its lid
        wedge = cv.um([[c(-23.5, -23.6), c(21.5, -23.6), l(45, 0.6), l(20, 0.6)]])
        if not out:
            cv.add(wedge, [G[0], G[0], G[1], G[1], G[2], (255, 255, 255)], line=False, emissive=True, round=4, bias=0.0, noise=0, cast=False, frame=CF,
                   tex=lambda u, v: 0.2 - 0.022 * np.clip(-33.0 - v, 0, 40))
            if lid > 0.3:                                        # the hoard shows over the rim
                for (x, r) in [(-12, 3.0), (-5, 3.8), (3, 3.2), (10, 3.6), (16, 2.6)]:
                    cv.add(cv.um(circles=[(*c(x, -24.5), r)]) & cv.um([[c(-23.5, -24), c(21.5, -24), l(45, 0.6), l(0, 0.6)]]), [OLDBRASS[4], OLDBRASS[5], G[2]], line=False, emissive=True, round=2, bias=0.1, noise=0.2, nscale=1.5, cast=False)
        box = cv.um([[c(-24, 0.5), c(-24, -24), c(22, -24), c(22, 0.5)]])
        cv.add(box, WRECK, round=6, contrast=0.9, bias=-0.1, frame=CF, noise=0.1, nscale=3, seed=3, tex=_planks(11.0, 3.0))
        # the hole stove in its back corner, splinters round it
        cv.add(cv.um([[c(-24.5, -2), c(-18, -3.4), c(-19.5, -6.6), c(-14, -8), c(-17, -11.4), c(-20, -10), c(-24.5, -14)]]) & box, [TAR[0], TAR[1]], line=False, noise=0)
        cv.add(cv.um([[c(-14, -8), c(-10.5, -9.6), c(-15, -10)], [c(-18, -3.4), c(-14.6, -2.6), c(-18.6, -5)]]) & box, [WRECK[5]], line=False)
        # brass straps, corners, a rope handle
        for x0 in (-13.5, 11):
            st = cv.um([[c(x0, 1), c(x0 + 4.2, 1), c(x0 + 4.2, -24.5), c(x0, -24.5)]]) & box
            cv.add(st, OLDBRASS, line=False, round=3, bias=-0.1, frame=CF, noise=0.08, nscale=2)
            for y0 in (-4, -12, -20): cv.add(cv.um(circles=[(*c(x0 + 2.1, y0), 0.8)]) & box, [OLDBRASS[1]], line=False)
        cv.add(cv.um([[c(18, -24.5), c(22.5, -24.5), c(22.5, -17), c(20, -17), c(20, -22), c(18, -22)], [c(18, 1), c(22.5, 1), c(22.5, -6), c(20, -6), c(20, -1.6), c(18, -1.6)]]) & box, OLDBRASS, line=False, bias=-0.06, noise=0.06)
        lock = cv.um([spline([c(-3.6, -19), c(3.6, -19), c(3.6, -11.6), c(0, -8.6), c(-3.6, -11.6)], 3)]) & box
        cv.add(lock, OLDBRASS, round=3, bias=-0.02, frame=CF, noise=0.06, cast=False)
        cv.add((cv.um(circles=[(*c(0, -15.4), 1.3)]) | cv.um([[c(-0.6, -15), c(0.6, -15), c(1.1, -11.6), c(-1.1, -11.6)]])) & lock, [TAR[0]], line=False)
        _barnacles(cv, [(*c(15.5, -3.4), 2.1), (*c(18.6, -6.6), 1.5), (*c(12, -1.6), 1.4), (*c(-8, -2.2), 1.7), (*c(-4.6, -3.6), 1.2)], box)
        # the lid: a low dome, hinged at the back
        dome = cv.um([spline([l(-0.5, 0.6), l(-0.5, -4), l(6, -9.6), l(23, -12.4), l(40, -9.6), l(46.5, -4), l(46.5, 0.6)], 6)]) & ~cv.um([[l(-3, 0.6), l(49, 0.6), l(49, 6), l(-3, 6)]])
        cv.add(dome, WRECK, round=6, contrast=1.0, bias=-0.04, frame=LF, noise=0.1, nscale=3, seed=4, tex=_planks(9.0, 5.0, 0.16))
        for x0 in (10.5, 35):
            cv.add(cv.um([[l(x0, 1), l(x0 + 4.2, 1), l(x0 + 4.2, -14), l(x0, -14)]]) & dome, OLDBRASS, line=False, round=3, bias=-0.06, frame=LF, noise=0.08, nscale=2)
        cv.add(cv.um([[l(-1, 1), l(47, 1), l(47, -2.2), l(-1, -2.2)]]) & dome, OLDBRASS, line=False, round=2, bias=-0.12, frame=LF, noise=0.06)
        cv.add(cv.um([[l(44.6, -3.4), l(48.6, -3.4), l(48.6, 4.6), l(46.6, 6.4), l(44.6, 4.6)]]), OLDBRASS, round=2, bias=0.02, noise=0)      # the hasp
        cv.add(cv.um(circles=[(*l(46.6, 2.6), 0.9)]), [TAR[0]], line=False)
        _barnacles(cv, [(*l(27, -10.6), 1.9), (*l(30.4, -9.2), 1.3), (*l(4.6, -6.4), 1.5)], dome)
        _weed(cv, l(18, -11.6), 17, w, ph, 1.6, 1.7, -0.5)
        _weed(cv, l(3, -6), 21, w, ph, 2.9, 1.9, -0.3)
        gl = P.get('glow', 0)
        if not out and lid > 0.5 and gl >= 190:                 # the hoard's light pours out
            m0 = c(4, -26); n = 5 if gl > 220 else 3
            for i in range(n):
                a = ca - math.radians(8 + i * (58.0 / n) + 3 * sn(i)); ln = (30 if gl > 220 else 20) + 7 * math.sin(i * 2.1)
                _streak(cv, (m0[0] + math.cos(a) * (ln + 14), m0[1] + math.sin(a) * (ln + 14)), (m0[0] + math.cos(a) * 12, m0[1] + math.sin(a) * 12), 2.2, G)
            if gl > 220:
                for i, (dx, dy, r) in enumerate([(30, -34, 5.5), (46, -18, 4.0), (14, -50, 4.4)]): _star(cv, (m0[0] + dx, m0[1] + dy), r, G, 4, 0.4 * i)

    # ---- back to front -----------------------------------------------------------------------------
    for i, (jx, jy, tx) in enumerate([(-14, 3, -30), (-4, 5, -11), (7, 6, 9)]): leg(jx, jy, tx, True, i)
    tipF, _ = claw(P['off'], P.get('wang2', -8), _cl(P.get('open2', 0.3) + (0.0 if out else 0.12 * sn(2.0))), True, 0.82)
    arm(bp(24, 1), P['off'], P.get('wang2', -8), True)
    detached = abs(P.get('chest', (0, 0, 0))[0]) > 20
    if detached:                                                  # knocked off: it lies behind him, its hoard spilled and dull
        chest()
        for (x, r) in [(-21, 1.5), (-15.5, 1.2), (-10, 1.6), (-12.6, 1.1)]:
            cv.add(cv.um(circles=[(B[0] + x, -1.4, r)]), [OLDBRASS[2], OLDBRASS[3], OLDBRASS[4]], round=1, bias=0.0, noise=0)
    body = cv.um([spline([bp(-29, -1), bp(-25, -9), bp(-10, -13), bp(8, -13), bp(22, -9.6), bp(30.5, -2.5), bp(28, 5), bp(13, 10), bp(-8, 11), bp(-24, 7)], 6)])
    cv.add(body, SH, round=9, contrast=1.05, bias=-0.06, frame=BF, noise=0.14, nscale=3.5, seed=7)
    cv.add(cv.um([spline([bp(-27, 5), bp(-8, 7.6), bp(14, 6.6), bp(30, 2), bp(30, 14), bp(-28, 14)], 5)]) & body, BL, line=False, round=5, bias=-0.16, frame=BF, noise=0.08, cast=False)
    cv.add(cv.um(circles=[(*bp(-18, -3), 2.4), (*bp(-9, -6.5), 1.7), (*bp(2, -5), 2.1), (*bp(11, -8), 1.5), (*bp(-13, 1.5), 1.3), (*bp(18, -3.6), 1.7)]) & body, [SH[1]], line=False)
    cv.add(cv.um([[bp(21, -10), bp(23, -13.6), bp(24.6, -9)], [bp(25.4, -8), bp(28.4, -10.6), bp(28.4, -5.6)], [bp(29, -4.4), bp(32.6, -5.4), bp(30.6, -1)]]), SH, round=2, bias=0.04, noise=0)    # the brow's spines
    cv.add(cv.um([[bp(24, 2.4), bp(30, 0.6), bp(30.4, 5), bp(25, 7)]]) & body, [SH[1]], line=False)                                                                         # the mouth plates
    cv.add(cv.um([[bp(26.6, 1.8), bp(27.4, 1.6), bp(27.8, 6), bp(27, 6.2)]]) & body, [SH[4]], line=False)
    eye(19, -9, True, 1.2)
    for i, (jx, jy, tx) in enumerate([(-18, 4, -37), (-8, 7, -18), (3, 8, 1)]): leg(jx, jy, tx, False, i)
    if not detached: chest()
    etop = eye(24.5, -7, False, 0.0)
    sm = P.get('smear')
    if sm and sm[0] == 0:                                         # the claw's lunge: streaks behind it
        c0 = P['grip']
        for (dy, ln, wd) in [(-7, 34, 2.2), (0, 46, 3.0), (7, 30, 2.0)]: _streak(cv, (c0[0] - ln, c0[1] + dy - 11), (c0[0] - 2, c0[1] + dy), wd, G)
    arm(bp(21, 4), P['grip'], P.get('wang', 0), False)
    tipN, pinch = claw(P['grip'], P.get('wang', 0), _cl(P.get('open', 0.35) + (0.0 if out else 0.14 * sn(0.3))), False, 1.14)
    if sm and sm[0] == 1:                                         # the snap
        _star(cv, pinch, 11, G, 4, 0.3); _star(cv, tipF, 6.5, G, 4, 0.9)
        for a0 in (-70, 20): _arc(cv, pinch, 17, a0, a0 + 55, 0.7, G, th=0.3, n=8)
    cv.glowc = GLOWC['glowgold']; cv.glowa = P.get('glow', 115)
    o.points = dict(tip=tipN, hand=P['grip'], head=etop, chest=B, eye=(etop[0] + 0.5, etop[1] - 0.8))
    return o

def CP(**kw):
    d = dict(tl=0.0, wang=0.0, open=0.35, wang2=-8.0, open2=0.3, lid=6.0, tuck=0.0, eyes=1.0, legs=1.0, lx=0.0, sway=0.0, chest=(0.0, 0.0, 0.0), dark=0, shut=0, flat=0.0, air=0)
    d.update(kw); return d

CRAB_POSES = dict(
    guard=CP(hip=(0, -19), grip=(37, -15), wang=-4, off=(45, -37), wang2=-34, open2=0.5),
    wind=CP(hip=(-5, -20), tl=-8, grip=(22, -42), wang=-58, open=1.0, off=(38, -25), wang2=-6, open2=0.5, lid=12, sway=0.6),
    swing=CP(hip=(5, -19), tl=5, grip=(50, -26), wang=-10, open=1.0, off=(36, -40), wang2=-46, open2=0.9, sway=-0.5, lx=3),
    hit=CP(hip=(9, -18), tl=9, grip=(58, -17), wang=6, open=0.0, off=(53, -33), wang2=-8, open2=0.0, sway=-1.0, lx=5),
    back=CP(hip=(4, -19), tl=4, grip=(45, -17), wang=0, open=0.4, off=(49, -36), wang2=-22, open2=0.5, lx=3),
    cast=CP(hip=(-2, -21), tl=-6, grip=(30, -46), wang=-72, open=0.8, off=(45, -48), wang2=-62, open2=0.8, lid=42, eyes=1.2),
    hurt=CP(hip=(-8, -20), tl=-16, grip=(22, -36), wang=-44, open=0.7, off=(36, -44), wang2=-76, open2=0.9, lid=20, eyes=0.6, shut=1, sway=1.2, chest=(-3, -2, -8)),
    dash=CP(hip=(12, -16), tl=12, grip=(58, -15), wang=2, open=0.9, off=(60, -30), wang2=-14, open2=0.9, lx=-5, legs=1.25, sway=-1.4),
    block=CP(hip=(0, -11.5), grip=(29, -16), wang=-96, open=0.05, off=(36, -17), wang2=-100, open2=0.05, lid=0, tuck=1, eyes=0.12, legs=0.72, chest=(2, 6, 5)),
    kneel=CP(hip=(-2, -12), tl=10, grip=(41, -6.5), wang=12, open=0.5, off=(35, -15), wang2=20, open2=0.3, lid=14, eyes=0.5, legs=1.15, chest=(-8, -1, -16), flat=0.5),
    down=CP(hip=(10, -9), tl=4, grip=(47, -6), wang=8, open=0.6, off=(41, -11), wang2=14, open2=0.4, lid=93, eyes=0.25, legs=1.3, chest=(-36, -17, -84), dark=1, flat=1.0),
    smear_swing=(0, 1, 1.0), smear_hit=(1, 1, 1.0),
)

def _portrait(builder, pose, focus, zoom=2.5):
    """a card for a creature with its own builder: the pose drawn large about a point of interest"""
    def por(spec, k, W, H):
        kk = zoom * 1.38; cv = Cv(W, H); cv.ps = kk / 1.38
        cv.frame(W * 0.5 - focus[0] * kk, H * 0.47 - focus[1] * kk, kk)
        f = builder(cv, spec, dict(pose, glow=140), 0.9)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])
    return por

WRECK_CRAB = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=crab, poses=CRAB_POSES, bob=0.6,
                  portrait=_portrait(crab, CRAB_POSES['guard'], (22, -31), 1.12), body_box=dict(top=94, w=110, cx=0, cy=40))

# =====================================================================================
# Lantern Jelly: a jellyfish that grew round a ship's lantern; the flame is its heart
# =====================================================================================
JELLY = ramp('#1c1238', '#30205a', '#4a3480', '#6a50a6', '#8e74c6', '#b6a0e2', '#dcd0f6')
GLASS = ramp('#3c2488', '#6a40d0', '#9466f8', '#b890ff', '#dcc8ff', '#f6efff')
DEADGLASS = ramp('#0c0918', '#15102a', '#20183e', '#2e2452', '#40346a')

def jelly(cv, spec, P, ph=0.0):
    """pose keys: hip (the lantern's centre), tl (tilt), grip / off (the tips of the two lashing arms), trail ((dx, dy): which way the
    loose tentacles hang), lenk (their length), sq (the hood's spread), flame (0 out .. 1.6 blazing), dark"""
    o = _Body(); G = R['glowviolet']; sn = lambda a=0.0: math.sin(ph + a)
    C = P['hip']; tl = math.radians(P.get('tl', 0.0)); w = P.get('sway', 0.0)
    out = P.get('dark', 0) > 0.5; fl = 0.0 if out else P.get('flame', 1.0); tr = P.get('trail', (-0.12, 1.0)); lk = P.get('lenk', 1.0)
    sq = P.get('sq', 1.0) * (1.0 if out else 1.0 + 0.06 * sn(0.0)); gl = P.get('glow', 115)
    def j(x, y): return rot((x, y), tl, C)
    JF = cv.fr(C, tl); floor = -1.3
    JD = dark(JELLY, 7, 0.74)

    def tent(root, tip, bulge, wd, rmp, ao, bead=True):
        tip = (tip[0], min(tip[1], floor))
        d = (tip[0] - root[0], tip[1] - root[1]); L = math.hypot(*d) or 1.0; nr = (-d[1] / L, d[0] / L); cs = [root]
        for i in (1, 2, 3):
            t = i / 4.0
            k = bulge * math.sin(t * math.pi * 2) + (0.0 if out else 1.7 * math.sin(ph + ao + i * 1.1) * t * 1.3)
            cs.append((root[0] + d[0] * t + nr[0] * k, min(floor, root[1] + d[1] * t + nr[1] * k)))
        cs.append(tip)
        cv.add(cv.um([ribbon(cs, [wd, wd * 0.9, wd * 0.72, wd * 0.56, 0.4])]), rmp, round=2, bias=0.16, noise=0.05, cast=False)
        if bead and not out: cv.add(cv.um(circles=[(tip[0], tip[1], 1.6)]), G, line=False, emissive=True)
        return tip

    def loose(x, ln, rmp, ao, wd=1.5):
        root = j(x, 11.5); ln = ln * lk
        return tent(root, (root[0] + tr[0] * ln - w * 5 + 2.0 * (0 if out else sn(ao)), root[1] + tr[1] * ln), 3.0 + 0.1 * ln, wd, rmp, ao)

    # the mending light: rings that spread from the flame
    if not out and P.get('rings', 0) > 0.5 and gl >= 190:
        for r in ((27, 39) if gl > 220 else (25,)):
            ring = cv.um(circles=[(C[0], C[1], r)]) & ~cv.um(circles=[(C[0], C[1], r - 1.7)])
            cv.add(ring, [G[0], G[1], G[2]], line=False, emissive=True, round=2, bias=0.1, noise=0.3, nscale=3, dither=0.3, cast=False)
    # a lash's trail
    sm = P.get('smear')
    if sm:
        g = P['grip']; r = math.hypot(g[0] - C[0], g[1] - C[1])
        _arc(cv, C, r, sm[0], sm[1], sm[2], G, th=0.3)
    # the far tentacles
    for (x, ln, ao) in [(-5, 34, 0.9), (5, 40, 2.3)]: loose(x, ln, JD, ao, 1.4)
    tent(j(6, 11), P['off'], P.get('bow', 5.0), 2.0, JD, 1.7)
    # the lantern: glass, flame, cage
    glass = cv.um([spline([j(-10.5, -11), j(-13.5, -2), j(-12, 9.5), j(12, 9.5), j(13.5, -2), j(10.5, -11)], 6)])
    if out:
        cv.add(glass, DEADGLASS, round=8, contrast=1.0, bias=-0.1, frame=JF, noise=0.06)
        cv.add(cv.um([[j(-9, -8), j(-7, -8), j(-9.6, 3), j(-11.2, 3)]]) & glass, [DEADGLASS[4]], line=False)
    else:
        cv.add(glass, GLASS, line=False, emissive=True, round=10, contrast=0.9, bias=-0.34 + 0.3 * min(fl, 1.4), frame=JF, noise=0.05, cast=False)
        fy = 1.6 * sn(2.0)
        fz = max(0.2, fl) * (1.0 + 0.1 * sn(3.1))
        flame = cv.um([spline([j(0.6 * fy, 3 - 10 * fz), j(3.4 * fz, 2.4 - 2 * fz), j(3.0 * fz, 5.6), j(0, 7.6), j(-3.0 * fz, 5.6), j(-3.4 * fz, 2.4 - 2 * fz)], 5)]) & glass
        cv.add(flame, [G[2], (255, 255, 255)], line=False, emissive=True, round=3, bias=0.2, noise=0, cast=False)
    for x0, bw in ((-7.6, 1.0), (7.6, 1.0)):
        bar = cv.um([ribbon([j(x0 * 0.8, -11), j(x0 * 1.06, -2), j(x0 * 0.92, 10)], [bw, bw, bw])]) & glass
        cv.add(bar, TAR[1:5], line=False, bias=0.1, noise=0)
    cv.add(cv.um([[j(-14, -2.6), j(14, -2.6), j(14, -0.6), j(-14, -0.6)]]) & glass, TAR[1:5], line=False, bias=0.1, noise=0)
    base = cv.um([spline([j(-13, 8.6), j(13, 8.6), j(14.5, 10.6), j(12.5, 13), j(-12.5, 13), j(-14.5, 10.6)], 3)])
    cv.add(base, OLDBRASS, round=3, contrast=1.1, bias=-0.06, frame=JF, noise=0.08, nscale=2)
    cv.add(cv.um(circles=[(*j(-8, 11), 1.6), (*j(5, 12), 1.3), (*j(11, 10), 1.2)]) & base, [VERDI[3]], line=False)
    # the frill under the lantern
    for i, (x, ln, wd, ao) in enumerate([(-9, 12, 2.6, 0.2), (-3.4, 16, 3.0, 1.5), (3, 13, 2.8, 2.7), (9, 10, 2.4, 3.9)]):
        root = j(x, 12.4); ln = ln * (0.6 + 0.4 * lk)
        tip = (root[0] + tr[0] * ln * 0.8 - w * 2, min(floor, root[1] + abs(tr[1]) * ln * 0.9 + (0.4 if abs(tr[1]) < 0.5 else 0)))
        mid = (_lerp(root, tip, 0.5)[0] + 2.2 * (0 if out else sn(ao)), min(floor, _lerp(root, tip, 0.5)[1]))
        cv.add(cv.um([ribbon([root, mid, tip], [wd, wd * 1.1, 0.5])]), JELLY, round=3, bias=0.0 if i % 2 else -0.08, noise=0.1, nscale=2, cast=False)
    # the near tentacles and the lashing arm
    for (x, ln, ao) in [(-9, 38, 0.0), (0, 46, 1.4), (9, 33, 4.2)]: loose(x, ln, JELLY, ao, 1.8)
    tipN = tent(j(-1, 11.5), P['grip'], P.get('bow', 5.0) * 1.2, 2.4, JELLY, 0.5)
    # the hood: the jelly's bell, draped over the lantern's cap
    hw = 16.5 * sq; hh = 11.5 / math.sqrt(sq)
    cv.add(cv.um(circles=[(*j(0, -9 - hh - 4.4), 3.6)]) & ~cv.um(circles=[(*j(0, -9 - hh - 4.4), 1.9)]), OLDBRASS, round=2, bias=0.02, noise=0)     # the ring it hung by
    edge = []
    for i in range(5):                                           # a scalloped hem
        x0 = hw - (2 * hw) * i / 5.0; x1 = hw - (2 * hw) * (i + 1) / 5.0
        edge += [j(x0, -8.6), j((x0 + x1) / 2, -5.4 - (0.0 if out else 0.9 * sn(i * 1.3)))]
    hood = cv.um([spline([j(-hw, -8.6), j(-hw * 0.94, -9 - hh * 0.5), j(-hw * 0.62, -9 - hh * 0.88), j(0, -9 - hh), j(hw * 0.62, -9 - hh * 0.88), j(hw * 0.94, -9 - hh * 0.5)] + edge, 5)])
    cv.add(hood, JELLY, round=10, contrast=1.0, bias=-0.02, frame=JF, noise=0.08, nscale=4, seed=6)
    hem = band(hood, 0, 1, 3) & hood & cv.um([[j(-hw - 2, -12.5), j(hw + 2, -12.5), j(hw + 2, -3), j(-hw - 2, -3)]])
    cv.add(hem, [JELLY[5], JELLY[6]] if not out else [JELLY[3]], line=False, noise=0.1, nscale=2)                      # the lantern's light in its hem
    cv.add(cv.um(circles=[(*j(-7 * sq, -9 - hh * 0.55), 2.2), (*j(3 * sq, -9 - hh * 0.72), 1.7), (*j(9.4 * sq, -9 - hh * 0.4), 1.5), (*j(-1.6 * sq, -9 - hh * 0.3), 1.3)]) & hood, [JELLY[5]], line=False)
    cv.add(cv.um([[j(-1.6, -9 - hh - 1.6), j(1.6, -9 - hh - 1.6), j(2.4, -9 - hh + 1.2), j(-2.4, -9 - hh + 1.2)]]), OLDBRASS, round=1, bias=0.0, noise=0)
    if not out and P.get('rings', 0) > 0.5 and gl > 220:        # motes rise from it
        for i, (dx, dy, r) in enumerate([(-24, -30, 3.4), (22, -36, 4.0), (-6, -44, 3.0), (30, -12, 2.8), (-32, -6, 2.6)]):
            _star(cv, (C[0] + dx, C[1] + dy), r, G, 2, math.pi / 2, 0.34)
    cv.glowc = GLOWC['glowviolet']; cv.glowa = 0 if out else min(250, P.get('glow', 115) * (0.5 + 0.5 * min(fl, 1.2)))
    o.points = dict(tip=tipN, hand=tipN, head=j(0, -9 - hh), chest=C, eye=j(0, 0))
    return o

def JP(**kw):
    d = dict(tl=0.0, trail=(-0.12, 1.0), lenk=1.0, sq=1.0, flame=1.0, sway=0.0, dark=0, rings=0, bow=5.0)
    d.update(kw); return d

JELLY_POSES = dict(
    guard=JP(hip=(0, -64), tl=5, grip=(20, -24), off=(13, -17)),
    wind=JP(hip=(-6, -67), tl=-20, grip=(-34, -84), off=(-30, -58), trail=(0.2, 1.0), sq=0.88, sway=0.5, bow=9.0),
    swing=JP(hip=(4, -64), tl=12, grip=(38, -88), off=(34, -52), trail=(-0.3, 0.95), sq=1.1, sway=-0.4, bow=8.0),
    hit=JP(hip=(9, -60), tl=24, grip=(60, -34), off=(54, -18), trail=(-0.5, 0.86), sq=1.14, sway=-0.9, bow=3.0),
    back=JP(hip=(4, -62), tl=10, grip=(40, -26), off=(31, -15), trail=(-0.3, 0.95)),
    cast=JP(hip=(0, -69), tl=0, grip=(27, -50), off=(-27, -50), trail=(0.0, 0.8), sq=1.16, flame=1.6, rings=1, bow=-9.0),
    hurt=JP(hip=(-10, -62), tl=-30, grip=(24, -46), off=(28, -32), trail=(0.75, 0.66), sq=0.84, flame=0.45, sway=1.0),
    dash=JP(hip=(12, -52), tl=62, grip=(-38, -38), off=(-40, -52), trail=(-1.0, 0.16), sq=0.84, flame=1.3, sway=-1.2, bow=3.0),
    block=JP(hip=(-2, -54), tl=-6, grip=(20, -74), off=(15, -44), trail=(0.42, 0.6), lenk=0.72, sq=0.82, bow=-10.0),
    kneel=JP(hip=(0, -31), tl=24, grip=(34, -2), off=(24, -2), trail=(-0.7, 0.8), sq=0.92, flame=0.3, bow=2.0),
    down=JP(hip=(4, -14.5), tl=84, grip=(-58, -1.5), off=(-46, -1.5), trail=(-1.0, 0.5), lenk=0.9, sq=1.0, flame=0.0, dark=1, bow=1.0),
    smear_swing=(-170, -28, 0.7), smear_hit=(-70, 26, 1.0),
)

LANTERN_JELLY = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=jelly, poses=JELLY_POSES, bob=1.5,
                     portrait=_portrait(jelly, JELLY_POSES['guard'], (2, -60), 1.5), body_box=dict(top=128, w=52, cx=0, cy=86))

# =====================================================================================
# The drowned: shared gear for the Corsair and for Captain Maren
# =====================================================================================
DROWNED = ramp('#16243a', '#284460', '#44708a', '#6c9cac', '#9cc4c8', '#cfe6e0')                  # skin that has been under too long
SEACOAT = ramp('#070f16', '#0c1a22', '#122a32', '#1a3e46', '#26585c', '#3a7876', '#5a9c94')
RUSTED = ramp('#1c0e10', '#341814', '#52261a', '#763a22', '#9c5630', '#be7a48')
CAPTAIN = ramp('#080a16', '#0e1226', '#161d3a', '#202b52', '#2e3e6e', '#44588e', '#6a80b4')      # Maren's coat
TIDE = ramp('#39d8f5', '#8ff0ff', '#e6fdff')

def pistol_far(f, L=17, rust=True):
    """a pistol in the far hand, pointing where the pose says (gun, degrees); the shot's frame shows the flash"""
    if f.P.get('bust'): return
    cv = f.cv; a = math.radians(f.P.get('gun', 70)); g = f.g2; G = f.pal('glow')
    def q(x, y=0): return rot((x, y), a, g)
    St = f.pal('rustiron') if rust else dark(f.pal('steel'), 6, 0.86)
    cv.add(cv.um([spline([q(-5.6, 6.4), q(-2.4, 7.0), q(1.0, 2.0), q(5, 1.8), q(5, -1.6), q(-2, -1.8), q(-4.4, 0.6)], 4)]), f.pal('wood', True), round=2, bias=0.1, noise=0.05)
    cv.add(cv.ulimb(q(1, -0.9), q(L, -0.9), 1.7, 1.45), St, round=2, bias=0.0, noise=0.1, nscale=1.6)
    cv.add(cv.ulimb(q(L - 2.4, -0.9), q(L - 0.6, -0.9), 2.2, 2.2), St, round=1, bias=0.1, noise=0)
    cv.add(cv.um([[q(0.6, -2.4), q(1.4, -5.6), q(3.6, -5.2), q(3.2, -2.4)]]), St, round=1, bias=0.0, noise=0)
    f.points['muzzle'] = q(L + 1, -0.9)
    if f.P.get('flash', 0) > 0.5 and f.P.get('glow', 0) >= 225:
        m = q(L + 1.5, -0.9)
        for (x, y, r) in [(6, -9, 3.6), (12, -13, 2.8), (0, -11, 2.6), (5, 8, 2.4)]:
            c = rot((x, y), a, m); cv.add(cv.um(circles=[(c[0], c[1], r)]), SMOKE, line=False, round=3, bias=0.12, noise=0.12, cast=False)
        cv.add(cv.um([[rot(pt, a, m) for pt in [(0, -2.4), (8, -9.5), (7, -2.8), (24, 0), (7, 2.8), (8, 9.5), (0, 2.4)]]]), G, line=False, emissive=True, round=4, bias=0.1)
        f.points['tip'] = rot((14, 0), a, m)
    elif f.P.get('flash', 0) > 0.5:                              # taking aim: a spark at the pan
        c = q(2.4, -5.4); cv.add(cv.um(circles=[(c[0], c[1], 1.3 + 0.8 * (f.P.get('glow', 0) >= 190))]), G, line=False, emissive=True)

def w_boathook(f, L=42):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-16), wp(L), 1.35, 1.2), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-14, 8): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), f.pal('leather'), round=2, bias=0.06, noise=0)
    cv.add(cv.ulimb(wp(L - 4), wp(L - 1), 2.0, 2.0), f.pal('rustiron'), round=2, noise=0)
    spike = cv.um([[wp(L - 1, -1.7), wp(L + 11, 0), wp(L - 1, 1.7)]])
    hook = cv.um([ribbon([wp(L - 1, 0), wp(L + 6, -4), wp(L + 8, -11), wp(L + 2, -15), wp(L - 5, -11.5)], [1.8, 1.9, 1.8, 1.5, 0.3])])
    cv.add(spike | hook, f.pal('rustiron'), round=3, contrast=1.2, bias=0.02, noise=0.12, nscale=1.8, frame=f.WF)
    cv.add(cv.um([[wp(L - 5, -11.5), wp(L - 0.6, -14.6), wp(L + 0.8, -12.4)]]), f.pal('glow'), line=False, emissive=True)
    _weed(cv, wp(L - 8, 1), 10, f.w, f.ph, 0.7, 1.3)
    f.points['tip'] = wp(L + 10, 0); f.reach = L + 11

def rag_coat(f, pal='armor', L=1.0, seed=83):
    """a long coat's tails behind the legs, rotted to ribbons"""
    cv, tor, hip, w, ph = f.cv, f.tor, f.hip, f.w, f.ph
    a, b = tor(-7.6 * f.bk, -8), tor(0, -4)
    pts = [a, b, (b[0] - 3 - w * 3, b[1] + 16 * L), (hip[0] - 6 - w * 5 + 1.4 * f.sn(1), min(-1.5, hip[1] + 33 * L))]
    pts += ragged(pts[-1], (hip[0] - 27 - w * 8 + 2.2 * f.sn(2), min(-1.5, hip[1] + 29 * L)), 4, 8, seed, (0.3, -1))[1:]
    pts += [(hip[0] - 19 - w * 4 + 1.2 * f.sn(1.4), hip[1] + 10 * L)]
    m = cv.um([pts])
    cv.add(m, f.pal(pal, True), round=5, folds=[(math.radians(20), 0.7, 0.14, ph)], bias=-0.04, frame=cv.fr(hip, 0), noise=0.09)
    return m

def drowned_collar(f, pal='armor'):
    """the open coat's lapel and standing collar, weed over the shoulders"""
    cv, tor, N = f.cv, f.tor, f.neck; bk = f.bk; TL = f.TL
    m = cv.um([spline([tor(-8 * bk, -7), tor(-8.4 * bk, -15), tor(-8 * bk, -TL + 5), tor(-3.4, -TL + 0.2), tor(1.6, -TL + 0.6), tor(3.4, -TL + 9), tor(2.2, -15), tor(0.6, -7)], 6)])
    cv.add(m, f.pal(pal), round=6, bias=-0.06, frame=f.TF, noise=0.09, folds=[(0.3, 0.6, 0.06, 0)])
    cv.add(band(m, 1, 0, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.06)
    col = cv.um([spline([(N[0] - 8.4 * bk, N[1] + 3), (N[0] - 7.4 * bk, N[1] - 4.4), (N[0] - 2, N[1] - 5.4), (N[0] + 2.6, N[1] - 1.6), (N[0] + 3.4, N[1] + 4), (N[0] - 3, N[1] + 5.6)], 5)])
    cv.add(col, f.pal(pal), round=4, bias=-0.02, frame=cv.fr(N, 0), noise=0.05)
    for i, (x, ln) in enumerate([(-7, 15), (-3, 20), (5, 12)]): _weed(cv, (N[0] + x * bk, N[1] + 1), ln, f.w, f.ph, i * 1.3, 1.7, -0.15)

def corsair_head(f):
    """a knotted head-rag, lank wet hair under it"""
    cv, hd = f.cv, f.hd; B = f.pal('rag'); k0 = hd(-9.8, -4.6)
    for (dx, dy, o) in [(-10, 6, 0.4), (-7, 12, 1.3)]:
        t = (k0[0] + dx + f.w * 4, k0[1] + dy + 1.5 * f.sn(o))
        cv.add(cv.um([ribbon([k0, ((k0[0] + t[0]) / 2, (k0[1] + t[1]) / 2 - 1.2), t], [1.7, 2.2, 0.3])]), B, round=2, bias=-0.1, noise=0.04)
    for (x, ln, o) in [(-8, 14, 0.2), (-5.6, 17, 1.2), (-3.4, 11, 2.2)]:
        r0 = hd(x, 0); _weed(cv, r0, ln, f.w, f.ph, o, 1.4, -0.1, f.pal('hair'))
    m = cv.um([spline([hd(8.0, -6.4), hd(5.4, -11.4), hd(-1, -13.2), hd(-7.8, -10.8), hd(-10.6, -5.6), hd(-9.0, -3.0), hd(-2, -5.2), hd(4, -6.4)], 6)])
    cv.add(m, B, round=6, bias=-0.04, frame=f.HF, noise=0.08, folds=[(0.5, 0.9, 0.08, 0)])
    cv.add(band(m, 0, 1, 2) & m, f.pal('rag', True), line=False, bias=-0.08, noise=0.03)
    _barnacles(cv, [(*hd(-4, 3.5), 1.3), (*hd(1.5, 6.5), 1.0)])

_CS = stances.SWORD
def _gun(S, **angles):
    out = dict(S)
    for n, a in angles.items(): out[n] = dict(S[n], gun=a)
    return out
CORSAIR_POSES = _gun(_CS, guard=78, wind=40, swing=100, hit=120, back=100, cast=-4, hurt=-60, dash=140, block=20, kneel=95, down=170)
CORSAIR_POSES['guard'] = dict(CORSAIR_POSES['guard'], hip=(0, -39), lean=10, head=6, grip=(15, -34), wang=-28, off=(4, -30))
CORSAIR_POSES['cast'] = dict(hip=(-3, -41), lean=-4, footF=(20, F), footB=(-22, F), head=-2, grip=(-12, -32), wang=-150, lead=None, off=(27, -57), sway=0.5, gun=-4, flash=1)
CORSAIR_POSES['block'] = dict(CORSAIR_POSES['block'], grip=(14, -46), wang=-78, off=(12, -40))

DROWNED_CORSAIR = dict(stance='sword', poses=CORSAIR_POSES, glow='cyan',
    pal=P(armor=SEACOAT, cloth=SEACOAT, trim=VERDI, skin=DROWNED, hair=WEED, steel='steel', rustiron=RUSTED, leather='leather', suit='suit', legs='night', boot='hide',
          sleeve=SEACOAT, glove=DROWNED, wood=WRECK, rag='wine', glow='cyan', eye='cyan'),
    hair='bald', body=('leather', {}), flaps=P(pal='armor', L=1.4), behind=[rag_coat], mid=[pistol_far],
    weapon=(w_boathook, {}), weapon_front=True, collar=(drowned_collar, {}), arms='sleeve', pauldron=None, legs='boots', kneepad=False, hand='bare',
    face=P(eye='cyan', glow=True), belt=P(pouch=True), headgear=[corsair_head],
    build=P(bulk=1.3, shoulders=1.2, head=1.36, torso=28))

# =====================================================================================
# Captain Maren, the Tideless: the drowned captain who never went under. Twice a hero's height.
# =====================================================================================
def giant(scale, ps=1.5):
    """the kit's figure drawn larger: the same parts on a bigger skeleton (more pixels, not bigger pixels)"""
    def build(cv, spec, Pz, ph):
        if Pz.get('bust'): return kit.figure(cv, spec, Pz, ph)
        k0 = cv.k; cv.k = k0 * scale; cv.ps = ps
        try: f = kit.figure(cv, spec, Pz, ph)
        finally: cv.k = k0; cv.ps = 1.0
        f.points = {k: (v[0] * scale, v[1] * scale) for k, v in f.points.items()}
        return f
    return build

def ships_wheel(f, r=21):
    """a ship's wheel at her back, its hub lit"""
    cv = f.cv; c = f.tor(-7, -f.TL * 0.72); a0 = 0.35 * f.sn(0.0) * 0.2 + f.la * 0.5; W = f.pal('wood', True)
    for i in range(8):
        a = a0 + i * math.pi / 4
        cv.add(cv.ulimb(c, rot((r + 6.5, 0), a, c), 1.0, 0.9), W, round=2, bias=0.1, noise=0, cast=False)
        cv.add(cv.ulimb(rot((r + 3.4, 0), a, c), rot((r + 7.2, 0), a, c), 1.6, 1.2), W, round=2, bias=0.16, noise=0, cast=False)
    ring = cv.um(circles=[(c[0], c[1], r)]) & ~cv.um(circles=[(c[0], c[1], r - 3.4)])
    cv.add(ring, W, round=3, bias=0.08, noise=0.1, nscale=2.4, frame=cv.fr(c, a0))
    cv.add(cv.um(circles=[(c[0], c[1], r - 1.2)]) & ~cv.um(circles=[(c[0], c[1], r - 2.2)]), dark(f.pal('trim'), 6, 0.8), line=False, bias=0, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1], 5.0)]), dark(f.pal('trim'), 6, 0.85), round=3, bias=0.0, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1], 2.4)]), f.pal('glow'), line=False, emissive=True)

def maren_coat(f):
    m = rag_coat(f, 'armor', L=1.18, seed=97)
    f.cv.add(band(m, -1, 1, 2) & m, f.pal('trim', True), line=False, round=2, bias=-0.1, noise=0.05)

def maren_hat(f, pal='hat'):
    cv, hd = f.cv, f.hd; H = f.pal(pal)
    crown = cv.um([spline([hd(-7, -8), hd(-6.2, -14.4), hd(0, -16.6), hd(6, -14.2), hd(7.4, -8)], 6)])
    cv.add(crown, H, round=5, bias=-0.12, frame=f.HF, noise=0.05)
    side = cv.um([spline([hd(19, -5.4), hd(10, -11.6), hd(1, -14.2), hd(-8, -13.4), hd(-17.5, -8.6), hd(-9, -5.4), hd(2, -6.4)], 6)])
    cv.add(side, H, round=4, bias=0.0, frame=f.HF, noise=0.05)
    cv.add(band(side, 0, -1, 2) & side, f.pal('trim'), line=False, round=2, bias=-0.04, noise=0.04)
    cv.add(cv.um([[hd(-3.4, -11.6), hd(-1.4, -13.4), hd(0.6, -11.6), hd(-1.4, -9.8)]]), f.pal('glow'), line=False, emissive=True)      # the cockade
    for (x, y, o) in [(18.4, -5.0, 0.0), (-16.6, -8.0, 2.0)]: _drip(f, hd(x, y), o)

def _drip(f, p, o, ln=9.0):
    """water running off her: a bead that falls and falls"""
    t = ((f.ph + o) / (2 * math.pi)) % 1.0
    y = min(-1.0, p[1] + 1.5 + t * ln)
    f.cv.add(f.cv.um([[(p[0] - 0.45, y - 2.2), (p[0] + 0.45, y - 2.2), (p[0] + 0.6, y), (p[0] - 0.6, y)]]), [TIDE[1], TIDE[2]], line=False, emissive=True, cast=False)

def maren_front(f):
    """buttons, a sash, epaulette fringe, and the water that never stops"""
    cv, tor, N, w = f.cv, f.tor, f.neck, f.w; bk = f.bk; TL = f.TL
    sash = cv.um([spline([tor(-7.2 * bk, -7.8), tor(8.0 * bk, -7.0), tor(8.0 * bk, -2.2), tor(-7.2 * bk, -2.8)], 4)])
    cv.add(sash, f.pal('sash'), round=3, bias=-0.06, frame=f.TF, noise=0.06, folds=[(0.15, 1.3, 0.09, 0)])
    for y in (-TL + 7, -TL + 12, -TL + 17): cv.add(cv.um(circles=[(*tor(4.6, y), 1.0)]), [f.pal('trim')[4]], line=False)
    ep = cv.um([spline([(f.shN[0] - 6, f.shN[1] - 1), (f.shN[0] - 3, f.shN[1] - 5), (f.shN[0] + 4, f.shN[1] - 4.4), (f.shN[0] + 5.6, f.shN[1] + 0.6), (f.shN[0] - 5, f.shN[1] + 2.4)], 4)])
    cv.add(ep, f.pal('trim'), round=3, bias=-0.04, noise=0.08, nscale=1.6)
    for i, (p, o) in enumerate([(f.elN, 0.6), (f.g2, 1.9), (tor(-9 * bk, -2), 3.1), (tor(6 * bk, 4), 4.4), (f.shN, 5.2), (tor(-12 * bk, 8), 2.6)]): _drip(f, p, o, 12.0)

def w_tidecutlass(f, L=50):
    w_sword(f, L=L, wide=3.8, guard=4.6, curve=0.8, glow=True)
    cv, wp = f.cv, f.wp
    cv.add(cv.um([ribbon([wp(4.4, 3.0), wp(3.0, 7.6), wp(-4.6, 7.8), wp(-8.8, 2.4)], [1.2, 1.3, 1.3, 1.1])]), f.pal('trim'), round=2, bias=-0.02, noise=0)
    _drip(f, wp(L * 0.6, 2), 1.1); _drip(f, wp(L * 0.9, 0), 3.7)

MAREN_POSES = _gun(_CS, guard=96, wind=30, swing=110, hit=130, back=110, cast=-3, hurt=-70, dash=150, block=165, kneel=95, down=170)
MAREN_POSES['guard'] = dict(MAREN_POSES['guard'], hip=(0, -41), lean=2, head=-2, grip=(17, -36), wang=38, off=(6, -32))
MAREN_POSES['cast'] = dict(hip=(-2, -42), lean=-5, footF=(19, F), footB=(-22, F), head=-3, grip=(-12, -34), wang=-150, lead=None, off=(28, -60), sway=0.5, gun=-3, flash=1)
MAREN_POSES['block'] = dict(hip=(-2, -42), lean=-2, footF=(17, F), footB=(-15, F), head=-4, grip=(22, -50), wang=-6, lead=None, off=(-10, -38), sway=0.1, gun=165)
MAREN_POSES['dash'] = dict(MAREN_POSES['dash'], grip=(26, -30), wang=-8, off=(-14, -40))
MAREN_POSES['smear_swing'] = (-190, -70, 0.9); MAREN_POSES['smear_hit'] = (-120, 30, 1.2)

MAREN = dict(stance='sword', poses=MAREN_POSES, glow='cyan', builder=giant(1.9), bob=0.5,
    canvas=dict(W=700, H=500, ox=330, gy=446, k=1.38),
    pal=P(armor=CAPTAIN, cloth=CAPTAIN, trim=OLDBRASS, skin=DROWNED, hair='hwhite', steel='steel', blade='steel', rustiron='iron', leather='leather', suit='suit', legs='night', boot='leather',
          sleeve=CAPTAIN, glove='leather', wood=WRECK, hat='night', sash='teal', glow='cyan', eye='cyan'),
    hair='mane', body=('leather', {}), flaps=P(pal='armor', L=1.7), behind=[ships_wheel, maren_coat], mid=[lambda f: pistol_far(f, 19, False)],
    weapon=(w_tidecutlass, {}), collar=(drowned_collar, {}), arms='sleeve', pauldron=None, legs='boots', kneepad=False,
    face=P(eye='cyan', glow=True), belt=P(pouch=False), headgear=[maren_hat], front=[maren_front],
    build=P(bulk=1.04, shoulders=1.08), body_box=dict(top=300, w=130, cx=0, cy=150))

# =====================================================================================
# The Figurehead: a ship's carving that walks. A gilded sea-saint torn from her prow, on splintered timbers,
# a length of bowsprit for a lance
# =====================================================================================
GILT = ramp('#3a2008', '#6a4010', '#9c6a18', '#cc9a2a', '#f0c850', '#ffeea0')
PAINT = ramp('#101c2c', '#182c40', '#244458', '#346470', '#4c8888', '#74aca0')                   # her robe's old sea-green paint

def _peel(cv, m, seed, thr=-0.1, sc=5.0):
    yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    return m & (vnoise(xx / sc, yy / sc, seed) > thr)

def figurehead(cv, spec, P, ph=0.0):
    """pose keys: hip (where the carving ends, above her timbers), lean, head, grip (the lance hand), wang (the lance's angle),
    l1, l2, l3 (the feet of her three timbers: near fore, near hind, far), rain (splinters in the air), dark"""
    o = _Body(); G = R['glowgold']; sn = lambda a=0.0: math.sin(ph + a)
    H = P['hip']; la = math.radians(P.get('lean', 12)); out = P.get('dark', 0) > 0.5; gl = P.get('glow', 115)
    def tor(x, y): return rot((x, y), la, H)
    TFr = cv.fr(H, la); Wd, Wf = WRECK, dark(WRECK, 7, 0.74)
    ha = la * 0.5 + math.radians(P.get('head', 0)); N = tor(1, -54); hc = rot((2, -11), ha, N)
    def hd(x, y): return rot((x, y), ha, hc)
    HFr = cv.fr(hc, ha)

    def timber(J, T, far, seed):
        C = Wf if far else Wd; T = reach(J, T, 66.0)
        K = ik(J, T, 33, 35, 1 if T[0] < J[0] else -1); K = (K[0], min(K[1], -4))
        a1 = math.atan2(K[1] - J[1], K[0] - J[0]); a2 = math.atan2(T[1] - K[1], T[0] - K[0])
        cv.add(cv.ulimb(J, K, 5.0, 4.2), C, round=3, bias=-0.04, noise=0.1, nscale=3, frame=cv.fr(J, a1), tex=_planks(6.0, 1.0, 0.14))
        low = cv.um([[rot((-2, -4.2), a2, K), rot((30, -3.0), a2, T if False else K), rot((36, -1.0), a2, K), rot((31, 0.4), a2, K), rot((35.5, 2.6), a2, K), rot((29, 3.4), a2, K), rot((-2, 4.2), a2, K)]])
        cv.add(low, C, round=3, bias=-0.02, noise=0.1, nscale=3, frame=cv.fr(K, a2), tex=_planks(6.0, 3.0, 0.14))
        cv.add(cv.ulimb(rot((-3, 0), a2, K), rot((3, 0), a2, K), 5.6, 5.6), dark(RUSTED, 6, 0.8 if far else 1.0), round=2, bias=0.0, noise=0.1, nscale=1.6)     # an iron strap at the joint
        cv.add(cv.um(circles=[(K[0], K[1], 1.3)]), [BARN[3]], line=False, cast=False)

    def lance():
        g = P['grip']; a = math.radians(P.get('wang', -10))
        def wp(x, y=0): return rot((x, y), a, g)
        WF = cv.fr(g, a)
        cv.add(cv.um([[wp(-30, -2.8), wp(-36, -1.6), wp(-32.5, -0.4), wp(-38, 1.2), wp(-31, 2.8), wp(96, 1.5), wp(96, -1.5)]]), Wd, round=3, bias=0.06, noise=0.08, nscale=3, frame=WF, tex=lambda u, v: 0.05 * np.sin(u * 0.5))
        for x0 in (-22, 30, 70): cv.add(cv.ulimb(wp(x0), wp(x0 + 3), 3.3, 3.1), RUSTED, round=2, bias=0.02, noise=0.1, nscale=1.6)
        for x0 in (40, 43.2, 46.4, 49.6): cv.add(cv.ulimb(wp(x0, -2.6), wp(x0 + 1.6, 2.6), 0.9, 0.9), ROPE, round=1, bias=0.1, noise=0, cast=False)
        e = wp(50, 2.4); _weed(cv, e, 16, P.get('sway', 0), ph, 0.3, 1.3, -0.3, ROPE)
        cap = cv.um([spline([wp(94, -2.4), wp(101, -3.4), wp(112, 0), wp(101, 3.4), wp(94, 2.4)], 4)])
        cv.add(cap, R['iron'], round=3, contrast=1.2, bias=-0.02, noise=0.06, frame=WF)
        if not out: cv.add(cv.um([[wp(101, -1.2), wp(111, 0), wp(101, 1.2)]]) & cap, G, line=False, emissive=True)
        return wp(111, 0), g, a

    J1, J2, J3 = tor(7, 3), tor(-8, 3), tor(0, 1)
    timber(J3, P['l3'], True, 3)
    sm = P.get('smear')
    if sm: _arc(cv, P['grip'], 108, sm[0], sm[1], sm[2], G)
    # carved hair: stiff waves down her back
    for i, (y0, ln, wd, bi) in enumerate([(-2, 40, 4.6, -0.14), (-6, 50, 5.4, -0.04), (-9, 36, 4.4, 0.02)]):
        r0 = hd(-6, y0)
        cs = [r0, (r0[0] - 9, r0[1] + ln * 0.2), (r0[0] - 7, r0[1] + ln * 0.5), (r0[0] - 14, r0[1] + ln * 0.75), (r0[0] - 11, r0[1] + ln)]
        cs = [rot((c[0] - r0[0], c[1] - r0[1]), la * 0.8, r0) for c in cs]
        m = cv.um([ribbon(cs, [wd * 0.8, wd, wd, wd * 0.8, 0.6])])
        cv.add(m, Wd, round=4, bias=bi, noise=0.08, folds=[(1.2, 0.5, 0.14, i)])
        cv.add(_peel(cv, m, 20 + i, 0.0), GILT, line=False, round=4, bias=bi - 0.04, noise=0.1, folds=[(1.2, 0.5, 0.14, i)], cast=False)
    timber(J2, P['l2'], False, 5)
    # the carving: a robed body that ends in the broken root of the prow
    hem = ragged(tor(17, 4), tor(-18, 5), 5, 9.0, 31, (math.sin(la), -math.cos(la)))
    body = cv.um([spline([tor(-18, 5), tor(-13, -14), tor(-9, -30), tor(-10, -44), tor(-7, -53), tor(4, -55), tor(11, -50), tor(14, -40), tor(10, -28), tor(13, -12), tor(17, 4)], 6)]) & ~cv.um([[tor(-30, 5)] + hem[::-1] + [tor(30, 5), tor(30, 30), tor(-30, 30)]])
    cv.add(body, Wd, round=9, contrast=1.0, bias=-0.08, frame=TFr, noise=0.1, nscale=3.5, seed=8, folds=[(0.15, 0.42, 0.1, 0.0)])
    robe = _peel(cv, body & cv.um([[tor(-30, -26), tor(30, -26), tor(30, 10), tor(-30, 10)]]), 41, -0.02, 7.0)
    cv.add(robe, PAINT, line=False, round=9, bias=-0.1, frame=TFr, noise=0.1, folds=[(0.15, 0.42, 0.12, 0.0)], cast=False)
    bod = _peel(cv, body & cv.um([[tor(-30, -60), tor(30, -60), tor(30, -27), tor(-30, -27)]]), 43, -0.14, 6.0)
    cv.add(bod, GILT, line=False, round=9, bias=-0.1, frame=TFr, noise=0.1, cast=False)
    cv.add(cv.um([[tor(-14, -28.6), tor(14, -27), tor(14, -24.4), tor(-14, -26)]]) & body, GILT, line=False, round=2, bias=0.0, noise=0.1)                  # a girdle
    for x in (-9, -2, 6): cv.add(cv.um([[tor(x, -22), tor(x + 1.2, -22), tor(x * 1.5 + 1.6, 2), tor(x * 1.5, 2)]]) & body, [Wd[1]], line=False)              # chisel lines in the robe
    cv.add(cv.um([[tor(-4, -8), tor(-2.6, -16), tor(-1, -8.6), tor(-2, -2)], [tor(8, -14), tor(9, -20), tor(10.4, -13)]]) & body, [Wd[0]], line=False)        # cracks
    # the far arm, carved across her breast, a star in its hand
    cv.add(cv.um([ribbon([tor(9, -46), tor(13, -38), tor(6, -33)], [3.6, 3.4, 2.8])]) & body, dark(GILT, 6, 0.84), line=False, round=3, bias=-0.1, noise=0.08)
    st = tor(4, -36)
    if out: cv.add(cv.um([[(st[0], st[1] - 4), (st[0] + 3, st[1]), (st[0], st[1] + 4), (st[0] - 3, st[1])]]), [Wd[1], Wd[2]], noise=0)
    else: _star(cv, st, 4.6 + 0.5 * sn() + (2.2 if gl >= 190 else 0) + (1.6 if gl > 220 else 0), G, 4, 0.0, 0.42)
    timber(J1, P['l1'], False, 7)
    # the head: a stern face, a saint's rayed crown
    for i in range(5):
        a = ha + math.radians(-150 + i * 30); b0 = hd(-1, -3)
        ray = cv.um([[rot((8, -1.7), a, b0), rot((19 + 2 * (i % 2), 0), a, b0), rot((8, 1.7), a, b0)]])
        cv.add(ray, GILT if not out else dark(GILT, 6, 0.6), round=2, bias=0.02, noise=0.06)
    cv.add(cv.ulimb(N, hd(-1, 6), 4.6, 4.2), Wd, round=3, bias=-0.2, noise=0.04)
    head = cv.um([spline([hd(2, -10), hd(6.4, -8), hd(8.6, -3.6), hd(8.8, -0.6), hd(11.4, 2.0), hd(9, 3.2), hd(9, 5.4), hd(7, 9.6), hd(1, 10), hd(-5, 7), hd(-8, 0), hd(-6, -7)], 6)])
    cv.add(head, Wd, round=8, contrast=1.0, bias=0.02, frame=HFr, noise=0.06)
    cv.add(_peel(cv, head, 47, 0.22, 4.0), GILT, line=False, round=8, bias=-0.02, frame=HFr, noise=0.06, cast=False)
    cap = cv.um([spline([hd(8, -6.6), hd(5, -11.6), hd(-2, -13), hd(-9, -9.6), hd(-10.6, -2), hd(-8.6, 6), hd(-5, 7), hd(-3.6, 1), hd(0, -4.4), hd(5, -5)], 6)])
    cv.add(cap, Wd, round=6, bias=-0.04, frame=HFr, noise=0.08, folds=[(0.5, 0.7, 0.14, 0.4)])
    cv.add(_peel(cv, cap, 49, -0.06, 5.0), GILT, line=False, round=6, bias=-0.08, frame=HFr, noise=0.08, folds=[(0.5, 0.7, 0.14, 0.4)], cast=False)
    cv.add(cv.um([[hd(-9.6, -6.6), hd(8.6, -8.4), hd(8.6, -6.4), hd(-9.6, -4.4)]]), GILT, round=2, bias=0.04, noise=0.04)                                    # the crown's band
    cv.add(cv.um([[hd(3.6, -4.4), hd(8.6, -5.0), hd(8.6, -3.8), hd(3.6, -3.0)]]) & head, [Wd[0]], line=False)                                                  # a heavy brow
    eye = cv.um([[hd(4.4, -2.8), hd(8.0, -3.2), hd(8.0, -1.0), hd(4.8, -0.8)]]) & head
    if out: cv.add(eye, [Wd[0]], line=False)
    else: cv.add(eye, G, line=False, emissive=True)
    cv.add(cv.um([[hd(6.4, 5.4), hd(9.0, 5.0), hd(9.0, 5.9), hd(6.4, 6.5)]]) & head, [Wd[0]], line=False)
    cv.add(cv.um([[hd(2, -9), hd(3, -9), hd(4.6, 3), hd(3.8, 3)]]) & head, [Wd[1]], line=False)                                                                # a split down her cheek
    # the lance and the arm that carries it
    tip, g, wa = lance()
    sh = tor(-3, -47); g2 = reach(sh, g, 43.0); el = ik(sh, g2, 22, 22, -1)
    cv.add(cv.ulimb(sh, el, 5.4, 4.6), Wd, round=4, bias=-0.04, noise=0.08, nscale=3, tex=_planks(7.0, 2.0, 0.1), frame=cv.fr(sh, math.atan2(el[1] - sh[1], el[0] - sh[0])))
    cv.add(cv.ulimb(el, g, 4.6, 3.8), Wd, round=4, bias=-0.02, noise=0.08, nscale=3)
    cv.add(cv.ulimb(_lerp(el, g, 0.55), _lerp(el, g, 0.8), 4.6, 4.3), GILT, round=2, bias=-0.04, noise=0.08)
    cv.add(cv.um(circles=[(el[0], el[1], 4.9)]), dark(RUSTED, 6, 1.0), round=3, bias=0.0, noise=0.1, nscale=1.6)
    cv.add(cv.um(circles=[(g[0], g[1], 5.0)]), Wd, round=3, bias=0.08, noise=0.04)
    pd = cv.um([spline([(sh[0] - 8, sh[1] + 1), (sh[0] - 5, sh[1] - 6.4), (sh[0] + 2, sh[1] - 7.6), (sh[0] + 7.6, sh[1] - 3), (sh[0] + 6, sh[1] + 5), (sh[0] - 3, sh[1] + 6)], 5)])
    cv.add(pd, Wd, round=5, bias=0.0, noise=0.08)
    cv.add(_peel(cv, pd, 53, -0.1, 4.0), GILT, line=False, round=5, bias=-0.04, noise=0.08, cast=False)
    if not out and P.get('rain', 0) > 0.5 and gl >= 190:        # splinters hang in the air, lit
        for i, (dx, dy, a, ln) in enumerate([(30, -150, 1.1, 9), (52, -128, 0.8, 11), (74, -146, 1.3, 8), (96, -118, 0.9, 10), (12, -168, 1.2, 7), (64, -170, 1.0, 9), (110, -150, 1.2, 8)][:7 if gl > 220 else 4]):
            c = (dx, dy + 4 * sn(i)); q = lambda x, y: rot((x, y), a, c)
            cv.add(cv.um([[q(-ln, -1.2), q(ln, 0), q(-ln, 1.2)]]), _hot(G)[1:], line=False, emissive=True, cast=False)
    cv.glowc = GLOWC['glowgold']; cv.glowa = 0 if out else P.get('glow', 115)
    o.points = dict(tip=tip, hand=g, head=hc, chest=tor(2, -34), eye=hd(6.2, -2))
    return o

def FH(**kw):
    d = dict(lean=12, head=0, wang=-10, l1=(26, -2), l2=(-30, -2), l3=(4, -2), sway=0.0, rain=0, dark=0); d.update(kw); return d

FIGURE_POSES = dict(
    guard=FH(hip=(0, -60), grip=(20, -72), wang=-14),
    wind=FH(hip=(-8, -61), lean=-4, head=4, grip=(-18, -92), wang=-28, l1=(22, -2), sway=0.6),
    swing=FH(hip=(6, -58), lean=22, head=-4, grip=(26, -96), wang=-8, l1=(34, -2), sway=-0.5),
    hit=FH(hip=(14, -54), lean=34, head=-10, grip=(48, -74), wang=8, l1=(42, -2), l3=(12, -2), sway=-1.0),
    back=FH(hip=(7, -58), lean=22, head=-4, grip=(32, -74), wang=0, l1=(34, -2)),
    cast=FH(hip=(-2, -62), lean=2, head=-12, grip=(12, -112), wang=-84, rain=1),
    hurt=FH(hip=(-10, -58), lean=-14, head=14, grip=(-4, -86), wang=-60, l1=(18, -2), l2=(-38, -2), sway=1.2),
    dash=FH(hip=(12, -50), lean=44, head=-22, grip=(34, -62), wang=2, l1=(40, -2), l2=(-44, -8), l3=(-10, -4), sway=-1.4),
    block=FH(hip=(-3, -58), lean=4, head=2, grip=(22, -66), wang=-82, l1=(24, -2), l2=(-30, -2)),
    kneel=FH(hip=(-4, -34), lean=24, head=22, grip=(26, -52), wang=-84, l1=(36, -2), l2=(-44, -2), l3=(-14, -2)),
    down=FH(hip=(-24, -11), lean=84, head=8, grip=(30, -5), wang=3, l1=(-70, -3), l2=(-84, -3), l3=(-58, -3), dark=1),
    smear_swing=(-150, -20, 0.8), smear_hit=(-80, 14, 1.1),
)

FIGUREHEAD = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=figurehead, poses=FIGURE_POSES, bob=0.8,
                  canvas=dict(W=640, H=440, ox=250, gy=386, k=1.38),
                  portrait=_portrait(figurehead, FIGURE_POSES['guard'], (12, -128), 2.3), body_box=dict(top=208, w=80, cx=6, cy=118))

# =====================================================================================
# The Kraken's Hand: one vast arm out of the harbour, in a ring of dark water and broken planks
# =====================================================================================
KRAK = ramp('#0e0a20', '#1a1236', '#2a1c50', '#3e2a6c', '#583e8a', '#7a5aa8', '#a482c8')
KRAKB = ramp('#3a2a50', '#5c4674', '#846a98', '#ac92b8', '#d0bcd4', '#eee0ec')                    # its pale underside

def kraken(cv, spec, P, ph=0.0):
    """pose keys: c1, hip, c3, grip: the arm's line from the water to its tip; curl (the hand's fingers, degrees), side (which
    way the suckers face), storm (the water turns), dark"""
    o = _Body(); G = R['glowviolet']; sn = lambda a=0.0: math.sin(ph + a)
    out = P.get('dark', 0) > 0.5; gl = P.get('glow', 115); w = P.get('sway', 0.0); storm = P.get('storm', 0) > 0.5 and not out
    B = (0.0, -4.0); k = 0.0 if out else 1.0
    pts = [B, (P['c1'][0] + 2.0 * k * sn(0.4), P['c1'][1]), (P['hip'][0] + 3.0 * k * sn(1.2), P['hip'][1]), (P['c3'][0] + 3.6 * k * sn(2.0), P['c3'][1]), P['grip']]
    pts = [(x, min(y, -3.0)) for (x, y) in pts]
    C = spline(pts, 10, closed=False); n = len(C)
    Wd = np.interp(np.linspace(0, 1, n), [0, 0.3, 0.6, 0.85, 1.0], [21, 17, 12.5, 8.5, 6.0])
    side = P.get('side', 1.0)
    def nrm(i):
        x0, y0 = C[max(0, i - 1)]; x1, y1 = C[min(n - 1, i + 1)]; a = math.atan2(y1 - y0, x1 - x0)
        return (-math.sin(a) * side, math.cos(a) * side), a

    def water(front):
        rx, ry = 66.0, 9.5
        ring = cv.um([[(math.cos(t) * rx, -3.5 + math.sin(t) * ry) for t in np.linspace(0, 2 * math.pi, 40)]])
        half = cv.um([[(-80, -3.5), (80, -3.5), (80, 12), (-80, 12)]])
        m = ring & half if front else ring & ~half
        cv.add(m, WATER, round=5, bias=-0.1 if not front else 0.0, noise=0.2, nscale=5, seed=2 + int(front), folds=[(math.pi / 2, 0.9, 0.12, ph)], cast=False)
        if storm:
            for i in range(4):
                t0 = ph * 0.5 + i * 1.6 + (0 if front else 0.8); xs = math.cos(t0) * 46; ys = -3.5 + (4.5 if front else -4.5)
                cv.add(cv.um([ribbon([(xs - 14, ys + 0.8), (xs, ys - 0.6), (xs + 14, ys + 0.8)], [0.3, 1.3, 0.3])]) & m, [G[0], G[1]], line=False, emissive=True, cast=False)
        else:
            for i, x in enumerate((-46, -20, 24, 50)):
                xs = x + 4 * sn(i * 1.4); ys = -3.5 + (5.0 if front else -5.0)
                cv.add(cv.um([ribbon([(xs - 9, ys + 0.5), (xs, ys - 0.4), (xs + 9, ys + 0.5)], [0.3, 0.9, 0.3])]) & m, [FOAM[0], FOAM[1]], line=False, cast=False)

    def plank(x, a, ln, wd, far):
        c = (x, -4.0); a = math.radians(a)
        m = cv.um([[rot((0, -wd), a, c), rot((ln - 5, -wd), a, c), rot((ln, -wd * 0.2), a, c), rot((ln - 3.4, wd * 0.3), a, c), rot((ln - 1, wd), a, c), rot((0, wd), a, c)]])
        cv.add(m, dark(WRECK, 7, 0.76) if far else WRECK, round=3, bias=-0.04, noise=0.1, nscale=3, frame=cv.fr(c, a), tex=_planks(5.0, 1.0, 0.12))

    water(False)
    for (x, a, ln, wd) in [(-50, -124, 20, 3.4), (44, -42, 24, 3.6), (-22, -100, 15, 3.0)]: plank(x, a, ln, wd, True)
    # the eye in the water
    ec = (-41.0, -8.6)
    lidm = cv.um([spline([(ec[0] - 9, ec[1] + 2), (ec[0] - 4, ec[1] - 4.6), (ec[0] + 5, ec[1] - 4.4), (ec[0] + 9.6, ec[1] + 2), (ec[0], ec[1] + 4.6)], 5)])
    cv.add(lidm, KRAK, round=4, bias=-0.04, noise=0.1, nscale=3)
    if not out:
        cv.add(cv.um([spline([(ec[0] - 5.6, ec[1] + 0.6), (ec[0], ec[1] - 2.8), (ec[0] + 6, ec[1] + 0.6), (ec[0], ec[1] + 2.6)], 4)]) & lidm, [G[0], G[1], G[2]], line=False, emissive=True, round=2, bias=0.1)
        cv.add(cv.um([[(ec[0] - 0.4 + w, ec[1] - 2.4), (ec[0] + 1.4 + w, ec[1] - 2.4), (ec[0] + 1.4 + w, ec[1] + 2.4), (ec[0] - 0.4 + w, ec[1] + 2.4)]]) & lidm, [(16, 8, 30)], line=False)
    else:
        cv.add(cv.um([[(ec[0] - 5.6, ec[1] + 0.2), (ec[0] + 6, ec[1] + 0.2), (ec[0] + 6, ec[1] + 1.2), (ec[0] - 5.6, ec[1] + 1.2)]]) & lidm, [KRAK[0]], line=False)
    sm = P.get('smear')
    if sm:
        g = P['grip']; _arc(cv, B, math.hypot(g[0] - B[0], g[1] - B[1]) + 4, sm[0], sm[1], sm[2], G, th=0.3)
    # the hand: three fingers of flesh at the tip, curled
    (nx, ny), ta = nrm(n - 1); cu = math.radians(P.get('curl', 60)) * side
    for i, (o0, ln, wd) in enumerate([(-3.4, 15, 2.6), (0.0, 19, 3.0), (3.4, 14, 2.6)]):
        b0 = (C[-1][0] + nx * o0, C[-1][1] + ny * o0); a = ta + o0 * 0.07 * side
        cs = [b0]
        for jn in (1, 2, 3):
            a += cu / 3.0; b0 = (b0[0] + math.cos(a) * ln / 3.0, min(-2.0, b0[1] + math.sin(a) * ln / 3.0)); cs.append(b0)
        cv.add(cv.um([ribbon(cs, [wd, wd * 0.9, wd * 0.7, 0.5])]), KRAK if i == 1 else dark(KRAK, 7, 0.82), round=3, bias=0.0, noise=0.08, nscale=3)
        if i == 1: tipp = cs[-1]
    # the arm
    L, Rr = [], []
    for i, (x, y) in enumerate(C):
        (ax, ay), _ = nrm(i); L.append((x + ax * Wd[i], y + ay * Wd[i])); Rr.append((x - ax * Wd[i], y - ay * Wd[i]))
    arm = cv.um([L + Rr[::-1]]) | cv.um(circles=[(C[-1][0], C[-1][1], Wd[-1])])
    cv.add(arm, KRAK, round=12, contrast=1.05, bias=-0.06, noise=0.16, nscale=5, seed=12)
    under = cv.um([[(C[i][0] + nrm(i)[0][0] * Wd[i] * 1.3, C[i][1] + nrm(i)[0][1] * Wd[i] * 1.3) for i in range(n)] + [(C[i][0] + nrm(i)[0][0] * Wd[i] * 0.28, C[i][1] + nrm(i)[0][1] * Wd[i] * 0.28) for i in range(n - 1, -1, -1)]]) & arm
    cv.add(under, KRAKB if not out else dark(KRAKB, 6, 0.7), line=False, round=6, bias=-0.2, noise=0.1, nscale=3, cast=False)
    for (t, r) in [(0.16, 3.0), (0.3, 2.4), (0.44, 2.6), (0.6, 2.0), (0.74, 1.6)]:                # blotches on its back
        i = int(t * (n - 1)); (ax, ay), _ = nrm(i)
        cv.add(cv.um(circles=[(C[i][0] - ax * Wd[i] * 0.45, C[i][1] - ay * Wd[i] * 0.45, r)]) & arm, [KRAK[1]], line=False)
    i = 5
    while i < n - 2:                                             # the suckers: pale rings, lit hearts
        (ax, ay), _ = nrm(i); r = Wd[i] * 0.27; c = (C[i][0] + ax * Wd[i] * 0.66, C[i][1] + ay * Wd[i] * 0.66)
        cv.add(cv.um(circles=[(c[0], c[1], r)]) & arm, [KRAKB[4], KRAKB[5]] if not out else [KRAKB[1]], line=False, cast=False)
        if not out: cv.add(cv.um(circles=[(c[0], c[1], r * (0.55 + 0.25 * (gl >= 190)))]) & arm, G, line=False, emissive=True)
        else: cv.add(cv.um(circles=[(c[0], c[1], r * 0.5)]) & arm, [KRAK[0]], line=False)
        i += max(3, int(round(Wd[i] * 0.42)))
    water(True)
    for (x, a, ln, wd) in [(-28, -152, 22, 3.8), (26, -22, 26, 4.0), (56, -64, 14, 3.2), (-60, -170, 13, 3.0)]: plank(x, a, ln, wd, False)
    for i, x in enumerate((-17, -6, 8, 18)):                    # foam where it breaks the surface
        cv.add(cv.um(circles=[(x + 1.2 * k * sn(i), -1.6 + 0.8 * k * sn(i + 2), 3.4 - 0.5 * (i % 2))]), FOAM, round=2, bias=0.0, noise=0.1, cast=False)
    if storm and gl >= 190:                                      # sucker rain / the maelstrom's light
        for i, (dx, dy, r) in enumerate([(-58, -60, 4.6), (62, -84, 5.4), (-44, -130, 4.0), (84, -40, 3.6), (40, -170, 4.4), (-76, -100, 3.4), (96, -120, 3.8)][:7 if gl > 220 else 3]):
            c = (dx, dy + 5 * sn(i * 1.3))
            cv.add(cv.um(circles=[(c[0], c[1], r)]) & ~cv.um(circles=[(c[0], c[1], r * 0.45)]), [G[0], G[1], G[2]], line=False, emissive=True, cast=False)
    cv.glowc = GLOWC['glowviolet']; cv.glowa = 0 if out else P.get('glow', 115)
    mid = C[n // 2]
    o.points = dict(tip=tipp, hand=P['grip'], head=C[-1], chest=mid, eye=ec)
    return o

def KP(**kw):
    d = dict(curl=70, side=1.0, storm=0, dark=0, sway=0.0); d.update(kw); return d

KRAKEN_POSES = dict(
    guard=KP(c1=(-14, -48), hip=(6, -98), c3=(-8, -146), grip=(18, -170), curl=95),
    wind=KP(c1=(-6, -52), hip=(-34, -100), c3=(-52, -150), grip=(-30, -186), curl=30, sway=0.6),
    swing=KP(c1=(-10, -54), hip=(4, -108), c3=(40, -150), grip=(84, -150), curl=20, sway=-0.5),
    hit=KP(c1=(4, -46), hip=(44, -62), c3=(84, -30), grip=(122, -8), curl=8, sway=-1.0),
    back=KP(c1=(-2, -50), hip=(34, -84), c3=(70, -70), grip=(98, -40), curl=50),
    cast=KP(c1=(-26, -40), hip=(22, -78), c3=(-20, -122), grip=(16, -160), curl=150, storm=1),
    hurt=KP(c1=(-22, -44), hip=(-40, -92), c3=(-18, -138), grip=(-52, -160), curl=-30, side=1.0, sway=1.2),
    dash=KP(c1=(8, -44), hip=(46, -74), c3=(92, -84), grip=(134, -66), curl=40, sway=-1.4),
    block=KP(c1=(-20, -44), hip=(20, -80), c3=(36, -124), grip=(8, -138), curl=170),
    kneel=KP(c1=(-14, -42), hip=(10, -76), c3=(50, -58), grip=(64, -10), curl=20),
    down=KP(c1=(14, -22), hip=(48, -13), c3=(88, -10), grip=(124, -7), curl=6, dark=1),
    smear_swing=(-128, -52, 0.7), smear_hit=(-96, -4, 1.1),
)

KRAKENS_HAND = dict(stance='custom', glow='glowviolet', pal=P(glow='glowviolet'), builder=kraken, poses=KRAKEN_POSES, bob=1.4,
                    canvas=dict(W=700, H=460, ox=290, gy=420, k=1.38),
                    portrait=_portrait(kraken, KRAKEN_POSES['guard'], (10, -150), 1.9), body_box=dict(top=250, w=90, cx=0, cy=130))

CAST = dict(wreck_crab=WRECK_CRAB, drowned_corsair=DROWNED_CORSAIR, lantern_jelly=LANTERN_JELLY, figurehead=FIGUREHEAD, krakens_hand=KRAKENS_HAND, maren=MAREN)
