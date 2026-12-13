# The forge's kit: a humanoid figure with interchangeable drawn parts (hair, capes, bodies, legs,
# arms, weapons). A character is a spec (palettes and part choices); a pose places the skeleton;
# every frame is drawn fresh. See cast.py for the characters and export.py for sheets.
import math, numpy as np
from scipy import ndimage as ndi
from forge import *

def dark(r, n=5, f=0.86): return [tuple(int(c * f) for c in t) for t in r[:n]]

R = dict(
    slate=ramp('#110e1e', '#1a162c', '#262040', '#352d55', '#483e6e', '#62578c', '#8a80b0', '#b9b2d8'),
    iron=ramp('#0f1220', '#191f33', '#26304a', '#374563', '#4f607f', '#6f83a1', '#9db0c9', '#cfdcec'),
    night=ramp('#0b0912', '#120f1d', '#1b162b', '#261f3b', '#33294d', '#44375f', '#5c4c7c'),
    crimson=ramp('#2a0816', '#4a0d22', '#721430', '#9c1c3e', '#c62a4c', '#e44a63', '#f77d86'),
    wine=ramp('#1c0a1c', '#2f1029', '#481838', '#642247', '#853058', '#a8476c', '#cc6f8c'),
    teal=ramp('#06131e', '#09202d', '#0d313d', '#12474e', '#1a6362', '#2f8a80', '#63bba6'),
    violet=ramp('#130c24', '#1f1438', '#2f2052', '#44306e', '#5e448c', '#7e60ac', '#a687cc'),
    bone=ramp('#3a3350', '#5a5072', '#847a98', '#b0a6ba', '#d6cdd6', '#efe8e6', '#fffaf2'),
    navy=ramp('#080a18', '#0e1228', '#161c3c', '#202a54', '#2e3c70', '#42548e', '#6076ae'),
    moss=ramp('#0c1410', '#14221a', '#1f3426', '#2e4a34', '#426544', '#5f8558', '#88aa74'),
    rust=ramp('#1e0d0c', '#371612', '#56221a', '#7a3220', '#a2482a', '#c8663a', '#e88f58'),
    sand=ramp('#3a2a22', '#5c4434', '#806248', '#a6845e', '#c8a87a', '#e4cc9c', '#f6e8c4'),
    fur=ramp('#3a3558', '#5d5884', '#8a86b0', '#b9b6d6', '#e2e0f2', '#ffffff'),
    furtan=ramp('#2a1a1e', '#46292a', '#6b4236', '#8f6248', '#b58a62', '#d8b488', '#f0d8b0'),
    leather=ramp('#150d1b', '#241627', '#382032', '#51303f', '#704650', '#926468'),
    hide=ramp('#1e1218', '#33202a', '#4f3038', '#6e4548', '#8f5f5a', '#b58270'),
    trim=ramp('#3a2019', '#5f3724', '#8c5b36', '#b98550', '#e0b57a', '#f8dfae'),
    gold=ramp('#5a2e10', '#9a5a16', '#d6921f', '#ffc53d', '#ffe58a', '#fffbe0'),
    steel=ramp('#1f1f3a', '#383d60', '#5d678c', '#8e9bbd', '#c6d3ea', '#f6fbff'),
    suit=ramp('#09070f', '#0f0c1a', '#171228', '#211a38', '#2c2348'),
    wood=ramp('#1a1014', '#2c1a1c', '#452a26', '#603d30', '#7e543e'),
    skin=ramp('#4a2940', '#7a4352', '#ad6763', '#d6927a', '#f0bf9e', '#ffe3c8'),
    skintan=ramp('#3d2233', '#6a3a42', '#96574e', '#bd7a5f', '#dba078', '#f0c69c'),
    skindark=ramp('#24141f', '#3f2230', '#5e3440', '#804a50', '#a26660', '#c08a78'),
    skinlilac=ramp('#221838', '#382a58', '#524078', '#705c98', '#9078b4', '#b49cd0'),
    skinpale=ramp('#3c3058', '#5c4c7c', '#8672a0', '#ab9cc0', '#cfc4dc', '#ece6f2'),
    hblack=ramp('#0a0914', '#131124', '#1f1b38', '#2e2850', '#423a6c', '#5f5590'),
    hwhite=ramp('#24213f', '#3a3661', '#5a578a', '#8684b4', '#bdbbe0', '#efedff'),
    hbrown=ramp('#1e1216', '#342024', '#4e3030', '#6c4640', '#8c6252', '#b08868'),
    hred=ramp('#2a0c14', '#4c141c', '#7a2224', '#a8382c', '#d05a38', '#ee8a50'),
    hblond=ramp('#3a2818', '#644824', '#947030', '#c49c48', '#e8c870', '#fff0a8'),
    hviolet=ramp('#1c1430', '#2e2250', '#463672', '#644f94', '#8a72b8', '#b8a0dc'),
    hgrey=ramp('#1c1c2c', '#303046', '#4c4c66', '#70708c', '#9c9cb4', '#ccccdc'),
    cyan=ramp('#39d8f5', '#8ff0ff', '#e6fdff'),
    glowgold=ramp('#ffb028', '#ffe07a', '#fffbe0'),
    glowred=ramp('#ff2f5e', '#ff8fa8', '#ffe6ec'),
    glowviolet=ramp('#a070ff', '#d0b4ff', '#f4ecff'),
    glowgreen=ramp('#4cf09a', '#a8ffd0', '#effff6'),
    glowwhite=ramp('#d8e4ff', '#f2f6ff', '#ffffff'),
)
GLOWC = dict(cyan=(90, 228, 255), glowgold=(255, 196, 80), glowred=(255, 70, 110), glowviolet=(170, 120, 255), glowgreen=(90, 240, 160), glowwhite=(220, 230, 255))

def reach(a, b, mx):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return b if d <= mx else (a[0] + (b[0] - a[0]) * mx / d, a[1] + (b[1] - a[1]) * mx / d)

class Fig:
    """the posed skeleton of one frame (unit space: ground at y=0, facing right)"""
    def __init__(s, cv, spec, P, ph=0.0):
        s.cv, s.spec, s.P, s.ph = cv, spec, P, ph
        b = spec.get('build', {})
        s.TL = b.get('torso', 28); s.UA = b.get('uarm', 14.5); s.FA = b.get('farm', 13.5); s.TH = b.get('thigh', 23); s.SH = b.get('shin', 23)
        s.bk = b.get('bulk', 1.0); s.hs = b.get('head', 1.3); s.sw = b.get('shoulders', 1.0)
        s.hip = P['hip']; s.la = math.radians(P['lean'])
        s.neck = s.tor(0.5, -s.TL)
        s.ha = s.la * 0.35 + math.radians(P.get('head', 0))
        s.hc = rot((2.4, -10 * s.hs), s.ha, s.neck)
        s.shN, s.shF = s.tor(-4.5 * s.sw, -s.TL + 4), s.tor(5 * s.sw, -s.TL + 3.5)
        s.wa = math.radians(P.get('wang', 0)); s.u = (math.cos(s.wa), math.sin(s.wa))
        s.g1 = reach(s.shN, P['grip'], s.UA + s.FA - 0.6)
        if P.get('lead') is not None: s.g2 = reach(s.shF, s.wp(P['lead']), s.UA + s.FA - 0.6)
        else: s.g2 = reach(s.shF, P.get('off') or (s.shF[0] + 3, s.shF[1] + 24), s.UA + s.FA - 0.6)
        s.elN = ik(s.shN, s.g1, s.UA, s.FA, P.get('bendN', -1)); s.elF = ik(s.shF, s.g2, s.UA, s.FA, P.get('bendF', 1))
        s.hpF, s.hpB = (s.hip[0] + 2.5, s.hip[1] + 1), (s.hip[0] - 3, s.hip[1] + 1)
        s.ftF, s.ftB = P['footF'], P['footB']
        s.knF, s.knB = s.knee(s.hpF, s.ftF), s.knee(s.hpB, s.ftB)
        s.w = P.get('sway', 0.0)
        s.HF = cv.fr(s.hc, s.ha); s.TF = cv.fr(s.hip, s.la); s.WF = cv.fr(s.g1, s.wa)
        s.points = {}
    def knee(s, hp, ft):
        k = ik(hp, ft, s.TH, s.SH, -1); return (k[0], min(k[1], -3.5))
    def tor(s, x, y): return rot((x, y), s.la, s.hip)
    def hd(s, x, y): return rot((x * s.hs, y * s.hs), s.ha, s.hc)
    def wp(s, x, y=0): return (s.g1[0] + s.u[0] * x - s.u[1] * y, s.g1[1] + s.u[1] * x + s.u[0] * y)
    def pal(s, name, far=False):
        r = s.spec['pal'][name]; r = R[r] if isinstance(r, str) else r
        return dark(r) if far else r
    def sn(s, o=0.0): return math.sin(s.ph + o)

# =====================================================================================
# capes and cloaks
# =====================================================================================
def cloak(f, pal='cloth', L=1.0, flow=1.0, teeth=9, shreds=True, lit=True, seed=11, drop=0.0):
    """a long cloak from the shoulders. flow 1: streaming on the wind; 0: hanging down the back"""
    cv, N, ph, w = f.cv, f.neck, f.ph, f.w
    fl = max(0.0, min(1.3, flow - 0.25 * min(0, w)))          # a lunge stretches it out behind
    def mix2(a, b): return (a[0] * fl + b[0] * (1 - fl), a[1] * fl + b[1] * (1 - fl))
    def cp(st, hg, k=1.0, o=0.0):
        x, y = mix2(st, hg)
        return (N[0] + x * L + w * k * 6 * (1 if fl > 0.5 else 0.5), N[1] + y * L + drop + k * (3.0 if fl > 0.5 else 1.6) * f.sn(o))
    top = spline([cp((4, 0), (3, 0), 0), cp((-8, -1.5), (-7, 0.5), 0), cp((-26, -5), (-13, 12), .5, .5), cp((-46, -3.5), (-17, 28), .9, 1.3),
                  cp((-66, 4), (-20, 44), 1.2, 2.1), cp((-84, 15), (-23, 60), 1.5, 2.9)], 8, closed=False)
    tip, h1, h2, h3, h4 = cp((-84, 15), (-23, 60), 1.5, 2.9), cp((-72, 31), (-17, 63), 1.4, 3.3), cp((-54, 43), (-10, 64), 1.1, 3.9), cp((-34, 52), (-3, 62), .8, 4.5), cp((-14, 53), (2, 58), .4, 5.0)
    inw = lambda a, b: (a * fl + 0.0 * (1 - fl), b * fl - 1.0 * (1 - fl))
    hem = ragged(tip, h1, 3, teeth, seed, inw(0.85, -0.5)) + ragged(h1, h2, 3, teeth * 1.1, seed + 1, inw(0.6, -0.8))[1:] + ragged(h2, h3, 3, teeth, seed + 2, inw(0.3, -0.95))[1:] + ragged(h3, h4, 2, teeth * 0.8, seed + 3, inw(0.1, -1))[1:]
    m = cv.um([top + hem + [cp((-6, 34), (3, 40), .1), cp((2, 12), (4, 14), 0)]])
    flowa = math.atan2(tip[1] - N[1], tip[0] - N[0]); CF = cv.fr(N, flowa)
    cv.add(m, f.pal(pal, True), round=10, contrast=0.8, bias=-0.06, frame=CF, noise=0.10, nscale=7,
           folds=[(math.pi / 2, 0.36, 0.17, ph), (math.pi / 2 + 0.25, 0.19, 0.10, 1.0 + ph * 0.7)])
    if lit:
        lm = cv.um([top + [cp((-70, 21), (-15, 52), 1.4, 3.1), cp((-52, 17), (-10, 38), 1.0, 2.2), cp((-34, 13), (-6, 24), .7, 1.4), cp((-18, 12), (-2, 14), .4, .8), cp((-6, 10), (2, 8), 0)]])
        cv.add(lm & m, f.pal(pal), round=9, contrast=0.9, bias=-0.12, frame=CF, noise=0.12, nscale=6, line=False, cast=False,
               folds=[(math.pi / 2, 0.36, 0.17, ph + 0.5), (math.pi / 2 - 0.3, 0.22, 0.09, 2 + ph)])
    if shreds and fl > 0.6:
        for i, (x, y, r) in enumerate([(-90, 22, 1.6), (-86, 31, 1.2), (-78, 40, 1.4), (-60, 52, 1.1)]):
            q = cp((x, y), (x, y), 1.6, 3.0 + i)
            cv.add(cv.um([[(q[0] - r * 2, q[1] - r * .3), (q[0] + r, q[1] - r), (q[0] + r * 1.6, q[1] + r)]]), f.pal(pal, True), round=2, noise=0)
    return m

def fur_mantle(f, pal='fur', size=1.0, seed=5):
    cv, N = f.cv, f.neck; z = size
    o = spline([(N[0] - 15 * z, N[1] + 3), (N[0] - 10 * z, N[1] - 5.5 * z), (N[0] - 1, N[1] - 6.5 * z), (N[0] + 7 * z, N[1] - 4 * z), (N[0] + 11.5 * z, N[1] + 2), (N[0] + 8 * z, N[1] + 8 * z), (N[0] - 1, N[1] + 10 * z), (N[0] - 11 * z, N[1] + 9 * z)], 5)
    cv.add(cv.um([jag(o, 3.4 * z, seed)]), f.pal(pal), round=5, contrast=1.0, bias=-0.2, noise=0.22, nscale=2.2, seed=9, frame=cv.fr(N, 0), dither=0.08)

def scarf(f, pal='cloth', big=1.0, tail=False):
    """a wrapped collar at the throat; with a tail, a strip flies back from the knot"""
    cv, N = f.cv, f.neck; b = big
    if tail:
        cs = [(N[0] - 5, N[1] + 1), (N[0] - 16 + f.w * 3, N[1] - 3 + 1.6 * f.sn(.4)), (N[0] - 28 + f.w * 5, N[1] + 0 + 2.4 * f.sn(1.3)), (N[0] - 38 + f.w * 7, N[1] + 5 + 3.0 * f.sn(2.2))]
        cv.add(cv.um([ribbon(cs, [2.6, 3.0, 2.4, 0.3])]), f.pal(pal), round=3, bias=-0.14, noise=0.05, frame=cv.fr(N, 0))
    sc = cv.um([spline([(N[0] - 9 * b, N[1] - 1), (N[0] - 3, N[1] - 5.6 * b), (N[0] + 5 * b, N[1] - 4.6 * b), (N[0] + 9 * b, N[1] + 0.6), (N[0] + 7 * b, N[1] + 6 * b), (N[0] - 1, N[1] + 8 * b), (N[0] - 9 * b, N[1] + 6 * b)], 6)])
    cv.add(sc, f.pal(pal), round=4, bias=-0.1, frame=cv.fr(N, 0), folds=[(math.radians(20), 1.1, 0.12, 0)], noise=0.06)
    cv.add(band(sc, 0, 1, 2) & sc, f.pal(pal, True), line=False, bias=-0.05, noise=0.04)

def hood_down(f, pal='cloth'):
    """a hood lying on the back of the shoulders"""
    cv, N = f.cv, f.neck
    m = cv.um([spline([(N[0] - 3, N[1] - 3), (N[0] - 10, N[1] - 4), (N[0] - 15, N[1] + 2), (N[0] - 13, N[1] + 10), (N[0] - 6, N[1] + 12), (N[0] - 1, N[1] + 6)], 6)])
    cv.add(m, f.pal(pal), round=5, bias=-0.14, noise=0.06, frame=cv.fr(N, 0), folds=[(1.2, 0.8, 0.1, 0)])

# =====================================================================================
# heads
# =====================================================================================
def face(f, skin='skin', eye='cyan', glow=False, brow=None, beard=None, shadow=False, scar=False):
    cv, hd = f.cv, f.hd
    S = f.pal(skin)
    cv.add(cv.ulimb((f.neck[0] + 0.4, f.neck[1] - 1), hd(-0.5, 5), 3.4 * f.bk, 3.2 * f.bk), S, round=3, bias=-0.3, noise=0)
    m = cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.2, -0.8), hd(9.9, 1.5), hd(8.4, 2.7), hd(8.6, 4.5), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(m, S, round=7, contrast=0.85, bias=-0.1 if not shadow else -0.42, noise=0.03, frame=f.HF)
    cv.add(cv.um([spline([hd(-1, 3), hd(4, 6.4), hd(6.6, 8.4), hd(2, 8.8), hd(-2.8, 5.8)], 4)]) & m, [S[1]], line=False)                  # under the jaw
    cv.add(cv.um(circles=[(*hd(-2.2, 0.4), 1.7 * f.hs)]) & m, [S[2]], line=False)                                                           # the ear
    cv.add(cv.um([[hd(8.6, 1.9), hd(9.7, 1.7), hd(8.6, 2.9), hd(7.6, 2.6)]]) & m, [S[2]], line=False)                                       # under the nose
    ec = f.pal(eye) if isinstance(eye, str) and eye in f.spec['pal'] else (R[eye] if isinstance(eye, str) else eye)
    if not glow:
        cv.add(cv.um([[hd(4.0, -2.3), hd(7.7, -2.6), hd(7.9, -0.5), hd(4.4, -0.2)]]) & m, [(232, 226, 240)], line=False)                    # the white
        cv.add(cv.um([[hd(5.5, -2.5), hd(7.4, -2.6), hd(7.4, -0.4), hd(5.5, -0.3)]]) & m, [ec[0]], line=False)
        cv.add(cv.um([[hd(6.2, -1.9), hd(7.2, -1.9), hd(7.2, -0.7), hd(6.2, -0.7)]]) & m, [(20, 12, 30)], line=False)                       # the pupil
    else:
        cv.add(cv.um([[hd(4.6, -2.3), hd(7.7, -2.6), hd(7.7, -0.5), hd(4.6, -0.3)]]) & m, ec, line=False, emissive=True)
    cv.add(cv.um([[hd(3.7, -3.0), hd(7.9, -3.3), hd(7.9, -2.4), hd(3.7, -2.1)]]) & m, [(30, 18, 44)], line=False)                           # the lash
    bc = f.pal(brow or 'hair')
    cv.add(cv.um([[hd(3.3, -4.6), hd(8.0, -5.2), hd(8.0, -4.2), hd(3.3, -3.7)]]) & m, [bc[2]], line=False)                                  # the brow
    cv.add(cv.um([[hd(6.5, 4.6), hd(8.5, 4.5), hd(8.5, 5.3), hd(6.5, 5.4)]]) & m, [S[1]], line=False)                                       # the mouth
    if scar: cv.add(cv.um([[hd(5.0, -6), hd(5.8, -6), hd(6.8, 2), hd(6.0, 2)]]) & m, [S[1]], line=False)
    if beard:
        bm = cv.um([spline([hd(-3.6, 1.6), hd(0.5, 3.4), hd(5.4, 3.2), hd(9.2, 4.6), hd(9.6, 8.6), hd(6, 12.6), hd(0.5, 11.4), hd(-3.6, 7)], 5)])
        cv.add(bm, f.pal(beard), round=4, bias=-0.1, noise=0.1, nscale=2.5, frame=f.HF)
        cv.add(cv.um([[hd(6.4, 5.0), hd(8.6, 4.9), hd(8.6, 5.7), hd(6.4, 5.8)]]), [f.pal(beard)[0]], line=False)
    return m

def _cap(f, pal='hair', pts=None, fold=25):
    pts = pts or [(7.2, -6.8), (4.6, -11), (-2, -12.8), (-8.6, -10), (-11, -3), (-9.4, 5), (-6.4, 8.4), (-3.6, 6.4), (-3.2, 1), (-0.6, -3), (2.6, -4.6), (5.4, -4.4)]
    m = f.cv.um([spline([f.hd(*p) for p in pts], 6)])
    f.cv.add(m, f.pal(pal), round=7, contrast=1.15, bias=-0.1, frame=f.HF, noise=0.05, folds=[(math.radians(fold), 0.9, 0.12, 0.5)])
    return m

def _locks(f, locks, pal='hair', bias=-0.04):
    for pts in locks: f.cv.add(f.cv.um([[f.hd(*p) for p in pts]]), f.pal(pal), round=3, bias=bias, frame=f.HF, noise=0.04)

def hair_back(f, style, pal='hair'):
    """the hair that lies behind the body (drawn early)"""
    cv, hd, w, ph = f.cv, f.hd, f.w, f.ph
    if style == 'mane':
        root = hd(-6.5, -5); HFr = cv.fr(root, 0)
        for i, (dy, wd, ln, o, bi) in enumerate([(6.0, 3.2, 0.7, 1.6, -0.24), (3.6, 4.2, 0.86, 1.1, -0.2), (-3.2, 3.8, 0.92, 0.6, -0.18), (0.2, 6.6, 1.0, 0.0, -0.12)]):
            r0 = (root[0], root[1] + dy * 0.7)
            cs = [r0, (r0[0] - 14 * ln + w * 3, r0[1] - 3 + dy * 0.3 + 1.6 * f.sn(.5 + o)), (r0[0] - 30 * ln + w * 5, r0[1] - 2 + dy * 0.8 + 2.6 * f.sn(1.4 + o)),
                  (r0[0] - 46 * ln + w * 7, r0[1] + 5 + dy * 1.2 + 3.4 * f.sn(2.4 + o)), (r0[0] - 60 * ln + w * 9, r0[1] + 15 + dy * 1.3 + 3.8 * f.sn(3.3 + o))]
            cv.add(cv.um([ribbon(cs, [wd * 0.9, wd, wd * 0.95, wd * 0.62, 0.2])]), f.pal(pal), round=4, contrast=1.1, bias=bi, noise=0.05, frame=HFr, folds=[(math.radians(78), 0.7, 0.12, i * 2.0)])
    elif style == 'long':            # straight, down the back to the waist
        root = hd(-7.5, -5); HFr = cv.fr(root, 0)
        for i, (dx, wd, ln, o, bi) in enumerate([(-2, 3.4, 1.0, 0.8, -0.2), (1.0, 4.0, 0.92, 0.0, -0.12)]):
            r0 = (root[0] + dx, root[1])
            cs = [r0, (r0[0] - 5 + w * 2, r0[1] + 12), (r0[0] - 7 + w * 4 + 1.2 * f.sn(1 + o), r0[1] + 26 * ln), (r0[0] - 8 + w * 6 + 2.2 * f.sn(2 + o), r0[1] + 40 * ln), (r0[0] - 11 + w * 8 + 3.0 * f.sn(2.8 + o), r0[1] + 52 * ln)]
            cv.add(cv.um([ribbon(cs, [wd, wd * 1.05, wd, wd * 0.8, 0.3])]), f.pal(pal), round=4, contrast=1.1, bias=bi, noise=0.05, frame=HFr, folds=[(math.radians(8), 0.8, 0.12, i * 2.0)])
    elif style == 'tail':            # one tied tail
        root = hd(-8, -5); HFr = cv.fr(root, 0)
        cs = [root, (root[0] - 10 + w * 3, root[1] - 2 + 1.4 * f.sn(.5)), (root[0] - 20 + w * 5, root[1] + 4 + 2.2 * f.sn(1.4)), (root[0] - 28 + w * 7, root[1] + 14 + 3.0 * f.sn(2.4))]
        cv.add(cv.um([ribbon(cs, [2.6, 3.6, 3.0, 0.3])]), f.pal(pal), round=3, bias=-0.16, noise=0.05, frame=HFr, folds=[(math.radians(70), 0.8, 0.12, 0)])
    elif style == 'wisp':            # a thin strand off the nape (under spiky hair)
        root = hd(-7, 4)
        cs = [root, (root[0] - 8 + w * 3, root[1] + 1 + 1.4 * f.sn(.5)), (root[0] - 15 + w * 5, root[1] - 1 + 2.0 * f.sn(1.4)), (root[0] - 22 + w * 6, root[1] + 3 + 2.4 * f.sn(2.4))]
        cv.add(cv.um([ribbon(cs, [1.6, 1.8, 1.4, 0.2])]), f.pal(pal), round=2, bias=-0.16, noise=0)

def hair_top(f, style, pal='hair'):
    """the hair on the head (drawn over the face)"""
    cv, hd, w = f.cv, f.hd, f.w
    if style in ('mane', 'tail'):
        _cap(f, pal)
        _locks(f, [[(1.6, -9.4), (7.6, -8.4), (9.4, -3.6), (6.4, -5.4), (4.4, -3.8)], [(-1.4, -6), (3.6, -7.6), (4.4, -2.2), (1.6, -3.6)],
                   [(-4, -1), (-0.6, -3), (0.6, 5.4 + 0.5 * f.sn()), (-1.6, 9.6 + 0.8 * f.sn()), (-3.6, 5)]], pal)
    elif style == 'spiky':           # wild, swept back in points
        for (x0, y0, x1, y1, wd, o) in [(-3, -11, -12, -19, 3.4, 0.3), (-8, -8, -20, -12, 3.6, 1.1), (-9.6, -3, -21, -2, 3.2, 1.9), (-8.6, 3, -17, 8, 2.8, 2.6), (1, -12, -3, -21, 3.0, 0.8), (5, -10.6, 6, -17.6, 2.4, 1.4)]:
            b = hd(x0, y0); t = hd(x1, y1); t = (t[0] + w * 4, t[1] + 1.2 * f.sn(o))
            cv.add(cv.um([ribbon([b, ((b[0] + t[0]) / 2, (b[1] + t[1]) / 2 - 1.0), t], [wd, wd * 0.8, 0.2])]), f.pal(pal), round=3, bias=-0.14, noise=0.04, frame=f.HF)
        _cap(f, pal, [(8.0, -6.4), (5, -11.6), (-2, -13.2), (-9, -10.4), (-11.4, -3), (-9.6, 4.6), (-6.4, 7.4), (-3.8, 5.4), (-3.2, 0.6), (-0.6, -2.8), (2.6, -4.2), (5.6, -4.0)])
        _locks(f, [[(0.6, -9.6), (7.8, -8.6), (10.6, -2.6), (7.6, -4.6), (6.6, -1.4), (4.2, -4.4)], [(-2.4, -7), (3.6, -8), (3.4, -0.6), (1.2, -3.6)],
                   [(-4.6, -2), (-0.8, -3.4), (-0.6, 3.6), (-3.0, 6.4)]], pal)
    elif style == 'long':
        _cap(f, pal)
        _locks(f, [[(1.6, -9.4), (7.6, -8.8), (8.8, -4.2), (5.4, -5.6)], [(-1.4, -6), (3.6, -7.6), (3.0, 0.6), (1.2, -3.6)],
                   [(-4, -1), (-1.0, -3), (0.2, 6 + 0.5 * f.sn()), (-0.8, 12 + 0.9 * f.sn()), (-3.0, 10), (-3.8, 5)]], pal)
    elif style == 'short':
        m = _cap(f, pal, [(7.6, -6.4), (5.6, -9.6), (1, -11.0), (-4.6, -10.4), (-8.2, -7.4), (-9.0, -2), (-7.6, 2.6), (-5.2, 3.4), (-3.6, 0.6), (-2.8, -2.4), (0.4, -4.6), (3.6, -5.4), (5.8, -4.8)])
        _locks(f, [[(1.6, -9.0), (7.6, -8.6), (9.0, -5.4), (5.6, -6.0)], [(-6.4, -9.6), (-9.6, -11.4), (-8.6, -7)], [(-8.4, -5), (-11.6, -5.2), (-9, -2.4)], [(-1, -10.6), (-2, -13.4), (2.4, -10.8)]], pal, bias=-0.08)
    elif style == 'bob':             # chin length, a full fringe
        _cap(f, pal, [(7.8, -6.4), (5, -11.4), (-2, -13), (-9, -10), (-11.6, -3), (-11, 5), (-7.6, 9.4), (-3.4, 8.6), (-2.6, 2), (-0.4, -2.6), (2.6, -4.4), (5.6, -4.2)])
        _locks(f, [[(0.6, -9.6), (8, -8.4), (9.6, -3.0), (6.8, -4.4), (5.6, -2.6), (3.6, -4.4)], [(-2.4, -6.4), (3.4, -7.6), (3.2, -0.2), (1.0, -3.2)],
                   [(-4.4, -2), (-0.6, -3.2), (0.8, 6.4), (-0.4, 9.6), (-3.6, 7.4)]], pal)
    elif style == 'bun':
        cv.add(cv.um(circles=[(*hd(-9.6, -8.6), 4.2 * f.hs)]), f.pal(pal), round=3, bias=-0.12, frame=f.HF, noise=0.05)
        _cap(f, pal)
        _locks(f, [[(1.6, -9.4), (7.6, -8.4), (9.0, -4.0), (5.6, -5.4)], [(-4, -1), (-0.6, -3), (0.2, 4.4), (-2.6, 6.4)]], pal)
    elif style == 'bald':
        pass

def hood_up(f, pal='cloth', deep=True):
    """a raised hood: the face in its shadow"""
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(8.6, -6), hd(6, -12.4), hd(-1, -14.6), hd(-9, -12), hd(-12.6, -4), (f.neck[0] - 10, f.neck[1] + 5), (f.neck[0] - 2, f.neck[1] + 6), hd(-1, 7), hd(1.6, 1), hd(3.4, -4), hd(6.6, -4.6)], 6)])
    cv.add(m, f.pal(pal), round=7, bias=-0.14, frame=f.HF, noise=0.08, folds=[(math.radians(60), 0.7, 0.12, 0.4)])
    cv.add(cv.um([spline([hd(8.8, -5.6), hd(6, -11.4), hd(3.4, -4.4), hd(1.6, 1.6), hd(2.6, 2), hd(4.6, -3.4), hd(7.2, -3.8)], 5)]) & m, f.pal(pal, True), line=False, bias=-0.1, noise=0.04)

# =====================================================================================
# legs
# =====================================================================================
def _foot(f, an, pal, near, toe=13.5, trim=False):
    cv = f.cv
    ft = cv.um([spline([(an[0] - 3.8, an[1] - 3), (an[0] + 3.6, an[1] - 3.4), (an[0] + 7.4, an[1] - 0.2), (an[0] + toe, an[1] + 2.4), (an[0] + toe + 1.5, an[1] + 4), (an[0] - 4.4, an[1] + 4), (an[0] - 5, an[1] + 0.6)], 5)])
    cv.add(ft, pal, round=3, bias=-0.1)
    if trim: cv.add(cv.um([[(an[0] + 4.6, an[1] - 2.6), (an[0] + 5.8, an[1] - 2.6), (an[0] + 9.2, an[1] + 3), (an[0] + 8, an[1] + 3)]]) & ft, f.pal('trim'), line=False, bias=-0.1, noise=0)
    return ft

def leg(f, near, style='greaves'):
    cv = f.cv; hp, kn, an = (f.hpF, f.knF, f.ftF) if near else (f.hpB, f.knB, f.ftB); bk = f.bk
    ta = math.atan2(kn[1] - hp[1], kn[0] - hp[0]); sa = math.atan2(an[1] - kn[1], an[0] - kn[0])
    TFr, SFr = cv.fr(hp, ta), cv.fr(kn, sa)
    if style == 'greaves':
        A = f.pal('armor', not near)
        th = cv.ulimb(hp, kn, 6.0 * bk, 4.6 * bk); cv.add(th, f.pal('suit') if near else A, round=5, bias=0.0, frame=TFr, noise=0.05)
        if near:
            pl = cv.um([spline([rot((1, -6.6 * bk), ta, hp), rot((14, -6.2 * bk), ta, hp), rot((19, -3), ta, hp), rot((17, 2.2), ta, hp), rot((7, 3.6), ta, hp), rot((0, 2), ta, hp)], 6)])
            cv.add(pl, A, round=4, bias=-0.06, frame=TFr)
            cv.add(band(pl, 1, 1, 2) & pl, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.05)
        sh = cv.ulimb(kn, an, 5.0 * bk, 3.7 * bk); cv.add(sh, A, round=4, bias=-0.06 if near else -0.02, frame=SFr)
        if near: cv.add(cv.um([[rot((1, -5.6 * bk), sa, kn), rot((21, -4.2 * bk), sa, kn), rot((21, -3.0 * bk), sa, kn), rot((1, -3.9 * bk), sa, kn)]]) & sh, f.pal('trim'), line=False, round=2, bias=0.02, noise=0.04)
        kc = cv.um([spline([rot((-4.6, -2), sa, kn), rot((-1, -7.2 * bk), sa, kn), rot((2.6, -8.6 * bk), sa, kn), rot((5.6, -4.4), sa, kn), rot((6.4, 1), sa, kn), rot((0, 3.6), sa, kn)], 5)])
        cv.add(kc, A, round=3, bias=0.03 if near else 0, frame=SFr)
        if near: cv.add(band(kc, 0, 1, 2) & kc, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.04)
        _foot(f, an, A, near, trim=near)
    elif style == 'boots':           # cloth trousers, tall leather boots with a folded cuff
        C = f.pal('legs' if 'legs' in f.spec['pal'] else 'suit', not near); Bt = f.pal('boot' if 'boot' in f.spec['pal'] else 'leather', not near)
        cv.add(cv.ulimb(hp, kn, 6.0 * bk, 4.8 * bk), C, round=5, bias=0.0, frame=TFr, noise=0.07, folds=[(0.3, 0.6, 0.08, 0)])
        cv.add(cv.ulimb(kn, ((kn[0] + an[0]) / 2, (kn[1] + an[1]) / 2), 4.9 * bk, 4.4 * bk), C, round=4, bias=-0.04, frame=SFr, noise=0.06)
        mid = (kn[0] * 0.55 + an[0] * 0.45, kn[1] * 0.55 + an[1] * 0.45)
        cv.add(cv.ulimb(mid, an, 4.8 * bk, 3.9 * bk), Bt, round=4, bias=-0.04, frame=SFr)
        cv.add(cv.ulimb(mid, (mid[0] + (an[0] - kn[0]) * 0.12, mid[1] + (an[1] - kn[1]) * 0.12), 5.3 * bk, 5.2 * bk), Bt, round=2, bias=0.06)
        if near and f.spec.get('kneepad'):
            kc = cv.um(circles=[(kn[0] + 1, kn[1], 4.0 * bk)]); cv.add(kc, f.pal('armor'), round=3, bias=0.0)
        _foot(f, an, Bt, near, toe=12)
    elif style == 'feet':            # only the boots show (a robe hides the rest)
        _foot(f, an, f.pal('boot' if 'boot' in f.spec['pal'] else 'leather', not near), near, toe=11)

# =====================================================================================
# bodies
# =====================================================================================
def _belt(f, buckle=True, pouch=True):
    cv, tor = f.cv, f.tor; bk = f.bk
    cv.add(cv.ulimb(tor(-6.6 * bk, -4.8), tor(6.6 * bk, -4.2), 2.1, 2.1), f.pal('leather'), round=2, bias=0.05)
    if pouch:
        cv.add(cv.um([spline([tor(-6.6 * bk, -3), tor(-1.6, -2.6), tor(-1.4, 3), tor(-6 * bk, 3.4)], 4)]), f.pal('leather'), round=3, bias=0.0)
        cv.add(cv.um([[tor(-5.4, -1.2), tor(-2.4, -1), tor(-2.4, -0.2), tor(-5.4, -0.4)]]), f.pal('trim'), line=False, bias=-0.1, noise=0)
    if buckle:
        cv.add(cv.um([[tor(3.4 * bk, -6.4), tor(7.4 * bk, -6.2), tor(7.6 * bk, -2), tor(3.4 * bk, -2.4)]]), f.pal('trim'), round=2, bias=-0.05)
        cv.add(cv.um([[tor(4.6 * bk, -5.2), tor(6.4 * bk, -5.1), tor(6.4 * bk, -3.3), tor(4.6 * bk, -3.4)]]), [f.pal('leather')[0]], line=False)

def tail_cloth(f, pal='cloth', L=1.0, seed=21):
    """the coat's back tail, between the legs"""
    cv, tor, hip, w, ph = f.cv, f.tor, f.hip, f.w, f.ph
    b0, b1 = tor(-7 * f.bk, -3), tor(2, -2)
    bt = [b0, b1, (b1[0] - 2 - w * 2, b1[1] + 15 * L), (hip[0] - 4 - w * 4 + 1.2 * f.sn(1), hip[1] + 24 * L)]
    bt += ragged(bt[-1], (hip[0] - 19 - w * 6 + 2 * f.sn(2), hip[1] + 27 * L), 3, 7, seed, (0.3, -1))[1:] + [(hip[0] - 14 - w * 3, hip[1] + 9 * L)]
    cv.add(cv.um([bt]), f.pal(pal, True), round=5, folds=[(math.radians(10), 0.7, 0.14, ph)], bias=-0.06, frame=cv.fr(hip, 0))

def tabard(f, pal='cloth', L=1.0, marks=True, point=True):
    """a long front panel with a trimmed edge and gold marks"""
    cv, tor, w, ph = f.cv, f.tor, f.w, f.ph
    f0, f1 = tor(0.5, -2.6), tor(8 * f.bk, -2.4)
    mid = ((f0[0] + f1[0]) / 2 + 2 + w * 4 + 1.2 * f.sn(1.2), f1[1] + 30 * L)
    fp = [f0, f1, (f1[0] + 4.6 + w * 3 + 0.8 * f.sn(.4), f1[1] + 14 * L), (f1[0] + 3.4 + w * 4 + 1.2 * f.sn(1.0), f1[1] + (24 if point else 29) * L), mid, (f0[0] - 2.6 + w * 3 + 1.2 * f.sn(1.6), f0[1] + (23 if point else 29) * L), (f0[0] - 2.4, f0[1] + 10 * L)]
    panel = cv.um([fp])
    PF = cv.fr(f0, math.atan2(mid[1] - f0[1], mid[0] - f0[0]) - math.pi / 2)
    cv.add(panel, f.pal(pal), round=5, folds=[(0.15, 0.8, 0.10, ph + 1)], bias=-0.16, frame=PF, noise=0.08)
    inner = ndi.binary_erosion(panel, iterations=2)
    cv.add(panel & ~inner & ~band(panel, 0, -1, 3), f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.06)
    if marks:
        def mk(x, y): return rot((x + 4.6 * f.bk, y), PF[1], f0)
        ms = []
        for y0 in (7 * L, 14 * L, 21 * L):
            ms += [[mk(-0.5, y0 - 2.6), mk(0.5, y0 - 2.6), mk(0.5, y0 + 2.6), mk(-0.5, y0 + 2.6)], [mk(-2.6, y0 - 2.2), mk(-1.9, y0 - 2.6), mk(0, y0 + 0.2), mk(0, y0 + 1.2)], [mk(2.6, y0 - 2.2), mk(1.9, y0 - 2.6), mk(0, y0 + 0.2), mk(0, y0 + 1.2)]]
        cv.add(cv.um(ms) & inner, f.pal('trim'), line=False, bias=-0.02, noise=0)

def torso(f, style='plate', emblem=None):
    cv, tor = f.cv, f.tor; bk = f.bk; TL = f.TL
    cv.add(cv.um([spline([tor(-6.5 * bk, -5), tor(7 * bk, -5), tor(7.5 * bk, 2.5), tor(0.5, 5.5), tor(-7 * bk, 3)], 6)]), f.pal('suit'), round=4)
    pts = [tor(-6 * bk, -5), tor(-7.8 * bk, -14), tor(-7.6 * bk, -TL + 6), tor(-4, -TL), tor(3.6, -TL), tor(8.6 * bk, -TL + 5), tor(9.6 * bk, -TL + 12), tor(7 * bk, -8.4), tor(5.6 * bk, -4), tor(-5 * bk, -3.6)]
    chest = cv.um([spline(pts, 7)])
    if style == 'plate':
        A = f.pal('armor')
        cv.add(chest, A, round=7, contrast=1.1, bias=-0.1, frame=f.TF)
        upper = cv.um([spline([tor(-2, -TL + 1), tor(5, -TL + 0.4), tor(9.4 * bk, -TL + 6), tor(10 * bk, -TL + 12.4), tor(4, -TL + 15), tor(-2.5, -TL + 12.5)], 6)]) & chest
        cv.add(upper, A, round=5, bias=0.0, frame=f.TF, cast=False)
        cv.add(band(upper, 0, 1, 2) & upper, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.05)
        cv.add(cv.um([[tor(-7.6 * bk, -10.4), tor(8.4 * bk, -10), tor(8.2 * bk, -8.6), tor(-7.6 * bk, -9)]]) & chest, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)
    elif style == 'leather':         # a dark jerkin, a strap across the chest
        cv.add(chest, f.pal('armor'), round=7, contrast=1.0, bias=-0.1, frame=f.TF, noise=0.1, nscale=3.5)
        cv.add(cv.um([[tor(-7 * bk, -TL + 5), tor(-4.6 * bk, -TL + 3), tor(9 * bk, -9), tor(7.4 * bk, -7.4)]]) & chest, f.pal('leather'), line=False, round=2, bias=0.08, noise=0.05)
        cv.add(cv.um(circles=[(*tor(2.4, -TL + 11.6), 1.5)]) & chest, f.pal('trim'), line=False, noise=0)
        cv.add(cv.um([[tor(-7.6 * bk, -9.6), tor(8.4 * bk, -9.2), tor(8.2 * bk, -8.2), tor(-7.6 * bk, -8.6)]]) & chest, [f.pal('armor')[0]], line=False)
    elif style == 'robe':            # a fitted robe top with a trimmed opening down the front
        cv.add(chest, f.pal('robe'), round=7, contrast=1.0, bias=-0.12, frame=f.TF, noise=0.07, folds=[(0.2, 0.7, 0.07, 0)])
        cv.add(cv.um([[tor(3.2, -TL + 0.5), tor(5.0, -TL + 0.5), tor(6.6 * bk, -4), tor(4.8 * bk, -4)]]) & chest, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    elif style == 'heavy':           # thick plate with a wide collar edge
        A = f.pal('armor')
        cv.add(chest, A, round=8, contrast=1.1, bias=-0.1, frame=f.TF)
        cv.add(band(chest, 1, 0, 3) & chest, A, line=False, bias=0.06, frame=f.TF)
        cv.add(cv.um([[tor(-7.6 * bk, -12), tor(8.8 * bk, -11.4), tor(8.6 * bk, -9.4), tor(-7.6 * bk, -10)]]) & chest, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)
    if emblem == 'moon':
        moon = cv.um(circles=[(*tor(5.4 * bk, -TL + 7.4), 2.7)]) & ~cv.um(circles=[(*tor(6.6 * bk, -TL + 6.4), 2.3)])
        cv.add(moon & chest, f.pal('glow'), line=False, emissive=True)
    elif emblem == 'gem':
        cv.add(cv.um([[tor(4.4 * bk, -TL + 8), tor(6.2 * bk, -TL + 5.6), tor(8 * bk, -TL + 8), tor(6.2 * bk, -TL + 10.6)]]) & chest, f.pal('glow'), line=False, emissive=True)
    return chest

def robe_skirt(f, pal='robe', open_coat=None, hem=-1.5):
    """a long skirt from the waist to the ground; with open_coat, a coat hangs open over it"""
    cv, tor, w, ph = f.cv, f.tor, f.w, f.ph
    a, b = tor(-7 * f.bk, -4), tor(7.4 * f.bk, -3.6)
    xb = min(f.ftB[0] - 5, a[0] - 4) - w * 3; xf = max(f.ftF[0] + 4, b[0] + 2) + w * 2
    pts = [a, b, (b[0] + 2.5 + 0.6 * f.sn(.3), (b[1] + hem) / 2), (xf + 0.8 * f.sn(1.0), hem), ((xf + xb) / 2 + 1.2 * f.sn(1.8), hem + 1.2), (xb + 1.2 * f.sn(2.6), hem), (a[0] - 3 - w * 2, (a[1] + hem) / 2)]
    m = cv.um([spline(pts, 5)])
    PF = cv.fr(a, 0)
    cv.add(m, f.pal(pal), round=7, bias=-0.14, frame=PF, noise=0.08, folds=[(0.1, 0.55, 0.13, ph), (-0.15, 0.3, 0.07, 1 + ph)])
    cv.add(band(m, 0, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.16, noise=0.05)
    mx = (a[0] + b[0]) / 2 + 3
    cv.add(cv.um([[(mx, a[1]), (mx + 1.6, a[1]), (mx + 3.4 + w * 2, hem), (mx + 1.8 + w * 2, hem)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.04)
    if open_coat:
        C = f.pal(open_coat)
        back = [a, (a[0] + 5, a[1] + 1), (a[0] + 2 - w * 2, a[1] + 20), (xb + 3 - w * 3 + 1.4 * f.sn(2), hem - 3)]
        back += ragged(back[-1], (xb - 7 - w * 5 + 2 * f.sn(2.8), hem - 5), 2, 4, 41, (0.4, -1))[1:] + [(a[0] - 6 - w * 2, a[1] + 14)]
        cm = cv.um([back]); cv.add(cm, C, round=6, bias=-0.1, frame=PF, noise=0.07, folds=[(0.1, 0.6, 0.12, ph + 2)])
        cv.add(band(cm, -1, 1, 2) & cm, f.pal('trim'), line=False, round=2, bias=-0.16, noise=0.05)
    return m

def skirt_flaps(f, pal='armor', L=1.0):
    """short split flaps of a tunic below the belt"""
    cv, tor, w = f.cv, f.tor, f.w
    for (x0, x1, dx, ln, sd) in [(-7, -0.5, -4, 13, 51), (0.5, 8, 3.5, 14, 52)]:
        a, b = tor(x0 * f.bk, -3), tor(x1 * f.bk, -2.6)
        pts = [a, b, (b[0] + dx * 0.6 + w * 3, b[1] + ln * L * 0.6)] + ragged((b[0] + dx + w * 4 + 0.8 * f.sn(1), b[1] + ln * L), (a[0] + dx + w * 4 + 0.8 * f.sn(2), a[1] + (ln + 1) * L), 2, 3.5, sd, (0, -1))
        cv.add(cv.um([pts]), f.pal(pal, x0 < 0), round=4, bias=-0.12, noise=0.08, frame=cv.fr(a, 0), folds=[(0.1, 0.8, 0.1, f.ph)])

# =====================================================================================
# arms
# =====================================================================================
def arm_far(f, style='plate'):
    cv = f.cv; bk = f.bk
    A = f.pal('sleeve' if style == 'sleeve' and 'sleeve' in f.spec['pal'] else 'armor', True)
    cv.add(cv.ulimb(f.shF, f.elF, 4.0 * bk, 3.4 * bk), A, round=4)
    cv.add(cv.ulimb(f.elF, f.g2, 3.7 * bk, 3.0 * bk), A, round=4)

def hand_far(f, style='plate'):
    cv = f.cv; bk = f.bk
    if style == 'bare': cv.add(cv.um(circles=[(*f.g2, 2.8 * bk)]), dark(f.pal('skin'), 6, 0.9), round=2, bias=0.0, noise=0); return
    cv.add(cv.um(circles=[(*f.g2, 3.0 * bk)]), f.pal('glove' if 'glove' in f.spec['pal'] else 'armor', True), round=2, bias=0.12)

def arm_near(f, style='plate', pauldron='lames', hand='glove'):
    cv = f.cv; bk = f.bk; shN, elN, g1, wa = f.shN, f.elN, f.g1, f.wa
    ua = math.atan2(elN[1] - shN[1], elN[0] - shN[0]); fa = math.atan2(g1[1] - elN[1], g1[0] - elN[0])
    if style == 'plate':
        A = f.pal('armor')
        cv.add(cv.ulimb(shN, elN, 4.4 * bk, 3.7 * bk), f.pal('suit'), round=4, bias=0.02, frame=cv.fr(shN, ua), noise=0.05)
        cv.add(cv.ulimb(rot((2.5, 0), fa, elN), g1, 4.3 * bk, 3.5 * bk), A, round=4, bias=-0.04, frame=cv.fr(elN, fa))
        cv.add(cv.ulimb(rot((2.4, 0), fa, elN), rot((4.0, 0), fa, elN), 4.6 * bk, 4.5 * bk), f.pal('trim'), round=2, bias=-0.12, noise=0.04)
        cv.add(cv.ulimb(rot((10.2, 0), fa, elN), rot((11.2, 0), fa, elN), 3.9 * bk, 3.8 * bk), f.pal('trim'), round=2, bias=-0.16, noise=0.04)
        cv.add(cv.um([spline([rot((-3.6, -1), fa, elN), rot((-1, -4.4 * bk), fa, elN), rot((3, -3.4 * bk), fa, elN), rot((3.6, 2.4), fa, elN), rot((-1, 4.2 * bk), fa, elN), rot((-5.6, 3), fa, elN)], 5)]), A, round=3, bias=0.02)
    elif style == 'sleeve':          # a cloth sleeve, a leather bracer
        C = f.pal('sleeve' if 'sleeve' in f.spec['pal'] else 'armor')
        cv.add(cv.ulimb(shN, elN, 4.5 * bk, 3.9 * bk), C, round=4, bias=-0.04, frame=cv.fr(shN, ua), noise=0.08, folds=[(0.2, 0.9, 0.08, 0)])
        cv.add(cv.ulimb(elN, g1, 3.9 * bk, 3.2 * bk), C, round=4, bias=-0.06, frame=cv.fr(elN, fa), noise=0.07)
        cv.add(cv.ulimb(rot((5, 0), fa, elN), rot((11, 0), fa, elN), 3.8 * bk, 3.5 * bk), f.pal('leather'), round=3, bias=0.04, noise=0.05)
    elif style == 'wide':            # a wide robe sleeve that hangs from the forearm
        C = f.pal('sleeve' if 'sleeve' in f.spec['pal'] else 'robe')
        cv.add(cv.ulimb(shN, elN, 4.6 * bk, 4.4 * bk), C, round=4, bias=-0.04, frame=cv.fr(shN, ua), noise=0.07)
        sl = cv.um([spline([rot((-2, -4.4), fa, elN), rot((11, -3.6), fa, elN), rot((12, 3), fa, elN), (g1[0] - 2 + f.w * 2, g1[1] + 11 + 0.8 * f.sn(1)), (elN[0] - 1, elN[1] + 8)], 5)])
        cv.add(sl, C, round=5, bias=-0.08, frame=cv.fr(elN, fa), noise=0.07, folds=[(1.3, 0.7, 0.1, f.ph)])
        cv.add(band(sl, 1, 1, 2) & sl, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)
    elif style == 'bare':
        Sk = f.pal('skin')
        cv.add(cv.ulimb(shN, elN, 4.2 * bk, 3.6 * bk), Sk, round=4, bias=-0.14, noise=0.03)
        cv.add(cv.ulimb(elN, g1, 3.6 * bk, 3.0 * bk), Sk, round=4, bias=-0.12, noise=0.03)
        cv.add(cv.ulimb(rot((6, 0), fa, elN), rot((11, 0), fa, elN), 3.5 * bk, 3.2 * bk), f.pal('leather'), round=3, bias=0.04, noise=0.05)
    # the hand on the grip
    if hand == 'bare':
        cv.add(cv.um(circles=[(*g1, 3.1 * bk)]), f.pal('skin'), round=3, bias=-0.06, noise=0)
    else:
        G = f.pal('glove' if 'glove' in f.spec['pal'] else 'armor')
        cv.add(cv.um(circles=[(*g1, 3.5 * bk)]), G, round=3, bias=0.1)
        cv.add(cv.um([[rot((-2.8, -1.4), wa, g1), rot((2.8, -1.4), wa, g1), rot((2.8, -0.4), wa, g1), rot((-2.8, -0.4), wa, g1)], [rot((-2.8, 0.9), wa, g1), rot((2.8, 0.9), wa, g1), rot((2.8, 1.7), wa, g1), rot((-2.8, 1.7), wa, g1)]]), [G[0]], line=False)
    # the shoulder
    pa = (ua - math.pi / 2) * 0.55
    def pd(x, y): return rot((x * bk, y * bk), pa, shN)
    PFm = cv.fr(shN, pa); A = f.pal('armor')
    if pauldron == 'lames':
        for (dy, sc, b) in [(7.0, 0.66, -0.12), (3.6, 0.78, -0.08)]:
            lame = cv.um([spline([pd(-7 * sc, dy - 4), pd(0, dy - 6), pd(7.4 * sc, dy - 4), pd(6.6 * sc, dy + 1.2), pd(0, dy + 2.8), pd(-6.4 * sc, dy + 1.2)], 5)])
            cv.add(lame, A, round=4, bias=b, frame=PFm)
            cv.add(band(lame, 0, 1, 2) & lame, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.05)
        p1 = cv.um([spline([pd(-6.4, -0.6), pd(-4, -5.4), pd(1, -7), pd(5.4, -6), pd(8.6, -8.2), pd(7.2, -2.2), pd(6.2, 2.6), pd(0, 4), pd(-6, 2.6)], 6)])
        cv.add(p1, A, round=5, contrast=1.2, bias=-0.02, frame=PFm)
        cv.add(band(p1, 0, 1, 2) & p1, f.pal('trim'), line=False, round=2, bias=-0.08, noise=0.05)
        cv.add(cv.um(circles=[(*pd(0.5, -2.2), 1.5)]), f.pal('trim'), line=False, bias=0.05, noise=0)
    elif pauldron == 'round':
        p1 = cv.um([spline([pd(-6.8, 0), pd(-4.4, -5.6), pd(1, -7.2), pd(6.4, -5), pd(7.6, 1), pd(5.6, 5.6), pd(0, 6.6), pd(-5.8, 4.6)], 6)])
        cv.add(p1, A, round=6, contrast=1.2, bias=-0.02, frame=PFm)
        cv.add(band(p1, 0, 1, 2) & p1, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.05)
    elif pauldron == 'pad':          # a small leather shoulder pad
        p1 = cv.um([spline([pd(-5.6, 0), pd(-3.4, -4.6), pd(1, -5.8), pd(5.4, -4), pd(6.2, 1), pd(0, 3.6), pd(-5, 2.6)], 6)])
        cv.add(p1, f.pal('leather'), round=4, bias=0.04, frame=PFm, noise=0.06)
    elif pauldron == 'spike':
        p1 = cv.um([spline([pd(-6.8, 0), pd(-4.4, -5.6), pd(1, -7.2), pd(6.4, -5), pd(7.6, 1), pd(5.6, 5.6), pd(0, 6.6), pd(-5.8, 4.6)], 6)]) | cv.um([[pd(-3, -5), pd(-1, -14), pd(3, -6)]])
        cv.add(p1, A, round=5, contrast=1.2, bias=-0.02, frame=PFm)
        cv.add(band(p1, 0, 1, 2) & p1, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.05)

# =====================================================================================
# weapons (drawn along the near hand's grip line; x runs towards the tip)
# =====================================================================================
def _glow_edge(f, m, core, pal='glow'):
    f.cv.add(m & ~core, f.pal(pal), line=False, round=2, emissive=True, bias=0.15, noise=0)

def w_glaive(f, glow=True):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-26), wp(72), 1.15, 1.15), f.pal('leather'), round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-24, 16, 40, 62, 67): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-26, -1.8), wp(-35, 0), wp(-26, 1.8)]]), f.pal('trim'), round=2, noise=0)
    blade = cv.um([spline([wp(70, 2.6), wp(82, 7.6), wp(96, 8.8), wp(110, 5.4), wp(122, -5.2), wp(110, -2.2), wp(98, -1.0), wp(88, -2.4), wp(79, -3.4), wp(70, -2.6)], 6)])
    cv.add(cv.um([spline([wp(78, -2.6), wp(80, -8), wp(86, -12.6), wp(84.6, -7), wp(87, -2.4)], 5)]), f.pal('steel'), round=3, bias=-0.1, frame=f.WF)
    cv.add(blade, f.pal('steel'), round=6, contrast=1.2, bias=-0.12, frame=f.WF, noise=0.07, tex=lambda uu, vv: -0.035 * vv)
    core = cv.um([spline([wp(70, 0.2), wp(82, 4.4), wp(96, 5.4), wp(109, 2.6), wp(120.4, -5.0), wp(110, -6), wp(98, -6), wp(88, -6), wp(79, -6), wp(70, -6)], 6)])
    if glow:
        _glow_edge(f, blade, core)
        cv.add(cv.um([[wp(84, 0.2), wp(86, 0.4), wp(87.4, 2.2), wp(85.4, 2.0)], [wp(92, 1.2), wp(94, 1.3), wp(95.4, 3.0), wp(93.4, 2.9)], [wp(100, 0.9), wp(102, 0.8), wp(103.4, 2.4), wp(101.4, 2.5)]]) & blade, f.pal('glow'), line=False, emissive=True)
    ring = cv.um(circles=[(*wp(73, 0), 3.9)]) & ~cv.um(circles=[(*wp(73, 0), 1.9)])
    cv.add(ring, f.pal('trim'), round=2, bias=-0.02, noise=0)
    if glow: cv.add(cv.um(circles=[(*wp(73, 0), 1.5)]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(120, -4); f.reach = 121

def w_sword(f, L=58, wide=2.6, glow=False, guard=6.5, blade='steel', curve=0.0):
    """a straight (or curved) sword; glow lights its edge (Skybreaker: blade='gold', glow=True)"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(2), 1.3, 1.3), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-8.4, 0), 2.1)]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.um([[wp(2, -guard), wp(4.4, -guard), wp(5.2, guard), wp(2.8, guard)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    c = curve
    pts = [wp(4.6, -wide), wp(L * 0.5, -wide * 0.95 - c * 3), wp(L * 0.86, -wide * 0.8 - c * 7), wp(L + 6, -c * 12), wp(L * 0.9, wide * 0.7 - c * 6), wp(L * 0.5, wide - c * 2), wp(4.6, wide)]
    m = cv.um([spline(pts, 5)]) | cv.um([[wp(4.6, -wide), wp(4.6, wide), wp(9, wide), wp(9, -wide)]])
    cv.add(m, f.pal(blade), round=4, contrast=1.3, bias=-0.06, frame=f.WF, noise=0.05, tex=lambda uu, vv: -0.07 * vv)
    if glow:
        core = cv.um([spline([wp(4.6, -wide * 3), wp(L * 0.5, -wide * 3), wp(L * 0.9, -wide * 3 - c * 7), wp(L + 4.4, -c * 12 - 0.6), wp(L * 0.9, wide * 0.7 - c * 6 - 1.3), wp(L * 0.5, wide - c * 2 - 1.3), wp(4.6, wide - 1.3)], 5)])
        _glow_edge(f, m, core)
    else:
        cv.add(cv.um([[wp(8, -0.4), wp(L * 0.8, -0.4 - c * 5), wp(L * 0.8, 0.5 - c * 5), wp(8, 0.5)]]) & m, [f.pal(blade)[1]], line=False)   # the fuller
    f.points['tip'] = wp(L + 5, -c * 12); f.reach = L + 6

def w_staff(f, L=52, down=44, head='ring'):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.2, 1.1), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 8, L - 7): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    if head == 'ring':               # an open ring with a light held in it
        ring = cv.um(circles=[(*wp(L + 6.5, 0), 7.4)]) & ~cv.um(circles=[(*wp(L + 6.5, 0), 5.2)])
        cv.add(ring, f.pal('trim'), round=2, bias=-0.04, noise=0.04)
        for a in (0, 1, 2, 3):
            q = rot((9.4, 0), f.wa + a * math.pi / 2 + math.pi / 4, wp(L + 6.5, 0)); cv.add(cv.um(circles=[(q[0], q[1], 1.3)]), f.pal('trim'), round=1, noise=0)
        cv.add(cv.um([[wp(L + 3.2, 0), wp(L + 6.5, -3.2), wp(L + 9.8, 0), wp(L + 6.5, 3.2)]]), f.pal('glow'), line=False, emissive=True)
        f.points['tip'] = wp(L + 6.5, 0)
    elif head == 'orb':
        cv.add(cv.um([[wp(L - 2, -2.6), wp(L + 4, -4.4), wp(L + 2, 0), wp(L + 4, 4.4), wp(L - 2, 2.6)]]), f.pal('trim'), round=2, noise=0)
        cv.add(cv.um(circles=[(*wp(L + 7, 0), 4.2)]), f.pal('glow'), line=False, emissive=True, round=3)
        f.points['tip'] = wp(L + 7, 0)
    elif head == 'crook':            # a shepherd's hook with a hanging light
        hook = cv.um([ribbon([wp(L, 0), wp(L + 8, -2), wp(L + 12, 4), wp(L + 8, 9), wp(L + 3, 7)], [1.3, 1.3, 1.3, 1.2, 0.8])])
        cv.add(hook, f.pal('wood'), round=2, bias=0.12, noise=0)
        cv.add(cv.um(circles=[(*wp(L + 4, 12), 3.0)]), f.pal('glow'), line=False, emissive=True)
        f.points['tip'] = wp(L + 4, 12)
    f.reach = L + 12

def w_mace(f, L=30, head='flange'):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(L), 1.4, 1.3), f.pal('wood'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-8, 0), 2.0)]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.ulimb(wp(L - 4), wp(L - 1.5), 2.2, 2.2), f.pal('trim'), round=2, noise=0)
    if head == 'flange':
        m = cv.um(circles=[(*wp(L + 4.5, 0), 5.2)]) | cv.um([[wp(L + 1, -7.6), wp(L + 4, -4), wp(L + 7.6, -7.4), wp(L + 6, -3)], [wp(L + 1, 7.6), wp(L + 4, 4), wp(L + 7.6, 7.4), wp(L + 6, 3)], [wp(L + 8, -2.4), wp(L + 12.6, 0), wp(L + 8, 2.4)]])
        cv.add(m, f.pal('steel'), round=4, contrast=1.2, bias=-0.1, noise=0.06, frame=f.WF)
    elif head == 'hammer':
        m = cv.um([[wp(L - 1, -8.6), wp(L + 9, -8.6), wp(L + 10.4, -6.6), wp(L + 10.4, 6.6), wp(L + 9, 8.6), wp(L - 1, 8.6), wp(L - 2.4, 6.6), wp(L - 2.4, -6.6)]])
        cv.add(m, f.pal('steel'), round=4, contrast=1.2, bias=-0.1, noise=0.08, frame=f.WF)
        cv.add(band(m, 0, 1, 2) & m, f.pal('trim'), line=False, bias=-0.14, noise=0.04)
    f.points['tip'] = wp(L + 6, 0); f.reach = L + 12

def w_dagger(f, L=22, curve=0.5, glow=True):
    w_sword(f, L=L, wide=2.4, glow=glow, guard=3.6, curve=curve)

def shield_kite(f, at=None, pal='shield', size=1.0, emblem=True):
    """a tall kite shield held out on the far arm, its face to the viewer"""
    cv = f.cv; c = at or f.g2; z = size
    def sp(x, y): return (c[0] + x * z, c[1] + y * z)
    m = cv.um([spline([sp(-9, -17), sp(0, -19.4), sp(9, -17), sp(11, -6), sp(8.6, 8), sp(0, 22), sp(-8.6, 8), sp(-11, -6)], 6)])
    SF = cv.fr(c, 0)
    cv.add(m, f.pal(pal), round=9, contrast=1.1, bias=-0.1, frame=SF, noise=0.08)
    cv.add(m & ~ndi.binary_erosion(m, iterations=2), f.pal('steel'), line=True, round=2, bias=-0.12, noise=0.05)
    if emblem:
        cv.add(cv.um([[sp(-0.9, -12), sp(0.9, -12), sp(0.9, 12), sp(-0.9, 12)], [sp(-5.4, -8), sp(-4, -9), sp(0, -2.6), sp(0, -0.4)], [sp(5.4, -8), sp(4, -9), sp(0, -2.6), sp(0, -0.4)],
                      [sp(-4.4, -1), sp(-3.2, -2), sp(0, 2.6), sp(0, 4.6)], [sp(4.4, -1), sp(3.2, -2), sp(0, 2.6), sp(0, 4.6)]]) & ndi.binary_erosion(m, iterations=2), f.pal('steel'), line=False, bias=0.06, noise=0)
    return m

def bow_far(f, pal='wood', size=1.0, glow=False):
    """a longbow held upright in the far hand (use as a 'mid' part with the bow stance). When the pose
    says arrow=1 the string is drawn back to the near hand and an arrow lies on it"""
    cv = f.cv; c = f.g2; z = size; drawn = f.P.get('arrow', 0) > 0.5
    top, bot = (c[0] - 3 * z, c[1] - 27 * z), (c[0] - 3 * z, c[1] + 27 * z)
    arc = cv.um([ribbon([top, (c[0] + 2.4 * z, c[1] - 15 * z), (c[0] + 3.6 * z, c[1]), (c[0] + 2.4 * z, c[1] + 15 * z), bot], [0.7, 1.4, 1.9, 1.4, 0.7])])
    nock = f.g1 if drawn else (c[0] - 3 * z, c[1])
    cv.add(cv.um([[top, (top[0] + 0.7, top[1]), (nock[0] + 0.7, nock[1]), nock], [bot, (bot[0] + 0.7, bot[1]), (nock[0] + 0.7, nock[1]), nock]]), [(196, 190, 214)], line=False, cast=False)
    cv.add(arc, f.pal(pal), round=2, bias=0.1, noise=0.04)
    cv.add(cv.ulimb((c[0] + 2.2 * z, c[1] - 3.4), (c[0] + 2.2 * z, c[1] + 3.4), 2.0, 2.0), f.pal('leather'), round=2, bias=0.06, noise=0)
    if drawn:
        a = math.atan2(c[1] - f.g1[1], c[0] - f.g1[0]); tip = (c[0] + math.cos(a) * 9, c[1] + math.sin(a) * 9)
        cv.add(cv.ulimb(f.g1, tip, 0.6, 0.6), f.pal('wood'), round=1, bias=0.2, noise=0, cast=False)
        head = cv.um([[rot((0, -2.2), a, tip), rot((6, 0), a, tip), rot((0, 2.2), a, tip)]])
        if glow: cv.add(head, f.pal('glow'), line=False, emissive=True)
        else: cv.add(head, f.pal('steel'), round=2, bias=0.1, noise=0)
        cv.add(cv.um([[rot((-1, -2.0), a, f.g1), rot((4, 0), a, f.g1), rot((-1, 2.0), a, f.g1)]]), [(220, 214, 232)], line=False, cast=False)
        f.points['tip'] = rot((6, 0), a, tip)
    else:
        f.points['tip'] = (c[0] + 4 * z, c[1] - 4)

WEAPONS = dict(glaive=w_glaive, sword=w_sword, staff=w_staff, mace=w_mace, dagger=w_dagger)

def smear(f, sm, pal='glow'):
    """the trail of a swing: an arc about the grip, from angle a0 to a1 (degrees), thin where it began"""
    cv = f.cv; a0, a1, k = math.radians(sm[0]), math.radians(sm[1]), sm[2]; g1 = f.g1; r = getattr(f, 'reach', 60)
    n = 18; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((g1[0] + math.cos(a) * r, g1[1] + math.sin(a) * r)); inner.append((g1[0] + math.cos(a) * (r - r * 0.36 * th), g1[1] + math.sin(a) * (r - r * 0.36 * th)))
    g = f.pal(pal)
    cv.add(cv.um([outer + inner[::-1]]), [tuple(int(c * 0.55) for c in g[0])] + list(g) + [(255, 255, 255)], line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6,
           frame=cv.fr(g1, 0), dither=0.2, cast=False)

# =====================================================================================
# the whole figure
# =====================================================================================
def figure(cv, spec, P, ph=0.0):
    f = Fig(cv, spec, P, ph); sp = spec
    def opt(key, default=None):
        v = sp.get(key, default)
        return (v[0], dict(v[1])) if isinstance(v, tuple) else (v, {})
    cape, co = opt('cape')
    if cape == 'cloak': cloak(f, **co)
    elif callable(cape): cape(f, **co)
    hb, ho = opt('hair', 'short'); hpal = ho.get('pal', 'hair')
    back = dict(mane='mane', long='long', tail='tail', spiky='wisp').get(hb)
    if back and not sp.get('hood'): hair_back(f, back, hpal)
    armstyle = sp.get('arms', 'plate')
    for fn in sp.get('behind', []): fn(f)                          # things carried on the back
    arm_far(f, armstyle)
    if P.get('lead') is None: hand_far(f, sp.get('hand', armstyle))
    legs = sp.get('legs', 'greaves')
    leg(f, False, legs)
    tl, to = opt('tail')
    if tl: tail_cloth(f, **to)
    leg(f, True, legs)
    body, bo = opt('body', 'plate')
    if body == 'robe':
        robe_skirt(f, **sp.get('skirt', {}))
        torso(f, 'robe', **bo)
    else:
        if sp.get('flaps'): skirt_flaps(f, **sp['flaps'])
        torso(f, body, **bo)
    _belt(f, **sp.get('belt', {}))
    tb, tbo = opt('tabard')
    if tb: tabard(f, **tbo)
    wn, wo = opt('weapon')
    if wn and not sp.get('weapon_front'): (WEAPONS[wn] if isinstance(wn, str) else wn)(f, **wo)
    if P.get('lead') is not None: hand_far(f, sp.get('hand', armstyle))
    for fn in sp.get('mid', []): fn(f)                             # a shield on the far arm, an off-hand item
    col, cо = opt('collar')
    if col == 'scarf': scarf(f, **cо)
    elif col == 'fur': fur_mantle(f, **cо)
    elif col == 'hood': hood_down(f, **cо)
    elif callable(col): col(f, **cо)
    if sp.get('hood'):
        face(f, **dict(sp.get('face', {}), shadow=True)); hood_up(f, **sp['hood'])
    else:
        face(f, **sp.get('face', {})); hair_top(f, hb, hpal)
    for fn in sp.get('headgear', []): fn(f)
    if wn and sp.get('weapon_front'): (WEAPONS[wn] if isinstance(wn, str) else wn)(f, **wo)
    arm_near(f, armstyle, sp.get('pauldron', 'lames' if armstyle == 'plate' else None), sp.get('hand', 'glove'))
    for fn in sp.get('front', []): fn(f)
    if P.get('smear'): smear(f, P['smear'])
    g = sp['pal'].get('glow', 'cyan')
    cv.glowc = GLOWC.get(g, (255, 255, 255)) if isinstance(g, str) else sp.get('glowc', (255, 255, 255))
    cv.glowa = P.get('glow', 115)
    f.points.setdefault('tip', f.g1); f.points['hand'] = f.g1; f.points['head'] = f.hc; f.points['chest'] = f.tor(2, -f.TL * 0.6); f.points['eye'] = f.hd(6, -1.4)
    return f
