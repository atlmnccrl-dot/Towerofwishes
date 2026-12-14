# The Courtyard's and the Drowned Ruins' people: Fenn, Odile, Corin, Wren, Sable.
import math
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw
F = stances.F

CORAL = ramp('#3a1420', '#6a2230', '#a23a44', '#d4605a', '#f08c78', '#ffc4a8')
DRIFT = ramp('#2a2228', '#443a3e', '#625650', '#857866', '#a89c80')
PEARL = ramp('#463c4c', '#6a5c66', '#8e8278', '#b4a78e', '#d6caa8', '#efe6c6', '#fffbea')
ROSE = ramp('#2a0c1c', '#4c1428', '#7a1f38', '#a8304a', '#d04e5e', '#ee8082')
SEAGLASS = ramp('#0d313d', '#12474e', '#1a6362', '#2f8a80', '#63bba6', '#a8e8d0')
STRING = [(206, 200, 222)]

def _line(a, b, wd=0.45):
    q, _ = limb(a, b, wd, wd); return q

# =====================================================================================
# Fenn: a boy with the king's banner-spear
# =====================================================================================
def w_banner(f, L=73, hoist=(50, 72), fly=28):
    """a spear taller than its bearer; a banner on it that flies back from the shaft and hangs with gravity"""
    cv, wp, w = f.cv, f.wp, f.w
    cv.add(cv.ulimb(wp(-33), wp(L + 2), 1.1, 1.0), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    cv.add(cv.um([[wp(-33, -1.5), wp(-37.5, 0), wp(-33, 1.5)]]), f.pal('trim'), round=2, noise=0)
    # the cloth: its fly direction leans back on the wind and away from the shaft, never along it
    u = f.u; pa = (-u[1], u[0]); p = pa if (-pa[0] + 0.6 * pa[1]) > 0 else (u[1], -u[0])
    A, B = wp(hoist[0]), wp(hoist[1])
    lying = max(A[1], B[1]) > -9                                      # the spear is on the floor: the cloth lies flat beside it
    if lying:
        p = pa if pa[1] < 0 else (u[1], -u[0]); fly = fly * 0.5
        dx, dy = -0.45 + 0.75 * p[0], -0.05 + 0.75 * p[1]
    else:
        dx, dy = -0.72 + 0.62 * p[0] + w * 0.16, 0.16 + 0.62 * p[1]
    n = math.hypot(dx, dy); dx, dy = dx / n * fly, dy / n * fly
    nx, ny = -dy / fly, dx / fly
    def pt(base, t, o):
        s = 0 if lying else (0.8 + 2.4 * t) * f.sn(o + t * 3.6) * min(1.0, t * 3)
        return (base[0] + dx * t + nx * s, min(-1.2, base[1] + dy * t + ny * s))     # it pools on the ground, never through it
    top = spline([pt(B, t, 0.3) for t in (0, 0.25, 0.5, 0.78, 1.0)], 5, closed=False)
    bot = spline([pt(A, t, 0.9) for t in (1.0, 0.78, 0.5, 0.25, 0)], 5, closed=False)
    mid = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    m = cv.um([top + [pt(mid, 0.72, 0.6)] + bot])
    BF = cv.fr(B, math.atan2(dy, dx))
    cv.add(m, f.pal('banner'), round=6, contrast=0.9, bias=-0.08, frame=BF, noise=0.08, nscale=6,
           folds=[(0.0, 0.42, 0.17, f.ph), (0.35, 0.24, 0.08, 1.0 + f.ph * 0.7)])
    inner = ndi.binary_erosion(m, iterations=2)
    cv.add(m & ~inner, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.05)
    c = pt(mid, 0.38, 0.6)
    moon = cv.um(circles=[(c[0], c[1], 3.7)]) & ~cv.um(circles=[(c[0] - dx / fly * 1.7 - nx * 0.9, c[1] - dy / fly * 1.7 - ny * 0.9, 3.0)])
    cv.add(moon & inner, f.pal('glow'), line=False, emissive=True)
    for x0 in (-31, -5, 9, hoist[0] - 1.5, hoist[1] - 0.5): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.7, 1.7), f.pal('trim'), round=2, bias=-0.02, noise=0)
    # the spearhead: a leaf blade on a gold socket
    cv.add(cv.ulimb(wp(L - 1), wp(L + 3), 1.9, 1.5), f.pal('trim'), round=2, bias=-0.04, noise=0)
    blade = cv.um([spline([wp(L + 2, -1.3), wp(L + 7, -3.6), wp(L + 12, -2.6), wp(L + 19, 0), wp(L + 12, 2.6), wp(L + 7, 3.6), wp(L + 2, 1.3)], 5)])
    cv.add(blade, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.06 * vv)
    cv.add(cv.um([[wp(L + 5, -0.45), wp(L + 15, -0.3), wp(L + 15, 0.4), wp(L + 5, 0.5)]]) & blade, f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 18, 0); f.reach = L + 16

def mop(f, pal='hair'):
    """a boy's untidy crop: a full fringe, a cowlick, a tuft at the nape"""
    kit._cap(f, pal, [(7.6, -6.4), (5.2, -11.2), (-1.6, -13.2), (-8.6, -10.6), (-10.8, -4.4), (-9.8, 1.6), (-7.2, 4.2), (-4.4, 3.0), (-3.6, 0), (-1.2, -3.0), (2.4, -4.8), (5.4, -4.6)])
    kit._locks(f, [[(0.6, -9.8), (8.4, -8.2), (10.2, -3.4), (7.4, -5.0), (6.2, -2.6), (4.0, -4.8)], [(-2.6, -7), (3.4, -8), (3.2, -1.0), (1.0, -3.6)],
                   [(-4.8, -2.4), (-1.0, -3.6), (-0.8, 2.6), (-3.2, 4.6)], [(-3.6, -12.4), (-1.8, -15.6), (1.8, -12.6)], [(-9.6, -0.4), (-12.2, 2.8), (-8.0, 3.2)]], pal)

_FK = 0.78
_FP = stances.scaled(stances.POLE, _FK)
FENN_POSES = dict(_FP,
    guard=dict(hip=(0, -32), lean=4, footF=(11, F), footB=(-12, F), head=-3, grip=(8, -35), wang=-81, lead=13, sway=0.0),
    wind=dict(_FP['wind'], lead=13),
    swing=dict(_FP['swing'], lead=15),
    hit=dict(_FP['hit'], grip=(12, -31), wang=9, lead=17),
    back=dict(_FP['back'], wang=-2, lead=19),
    cast=dict(hip=(-1, -33), lean=-1, footF=(11, F), footB=(-13, F), head=-12, grip=(7, -46), wang=-88, lead=11, sway=0.5),
    hurt=dict(_FP['hurt'], wang=-64, lead=15),
    dash=dict(_FP['dash'], wang=-16, lead=18),
    block=dict(hip=(-2, -30), lean=2, footF=(13, F), footB=(-16, F), head=3, grip=(6, -27), wang=-66, lead=17, sway=0.2),
    kneel=dict(_FP['kneel'], grip=(9, -24), wang=-83, lead=12),
    smear_swing=(-150, -50, 0.6), smear_hit=(-95, 9, 0.9))

FENN = dict(stance='pole', poses=FENN_POSES, glow='glowgold',
    pal=P(armor='hide', cloth='wine', banner='crimson', sleeve='sand', legs='night', boot='leather', glove='leather', hair='hblond', skin='skin',
          trim='trim', steel='steel', leather='leather', suit='suit', wood='wood', glow='glowgold'),
    hair='bald', headgear=[mop], body=('leather', {}), flaps=P(pal='armor', L=0.8), tabard=(True, P(pal='cloth', L=0.92, marks=True)),
    weapon=(w_banner, {}), collar=('scarf', P(pal='banner', big=0.92)), arms='sleeve', pauldron=None, legs='boots', kneepad=False, hand='bare',
    face=P(eye='cyan'), belt=P(pouch=False),
    build=P(torso=21.5, thigh=17.5, shin=17.5, uarm=11.5, farm=10.5, head=1.24, bulk=0.88, shoulders=0.9))

# =====================================================================================
# Odile: a crossbow deserter
# =====================================================================================
def w_crossbow(f):
    """a heavy crossbow: loaded, the string is back at the nut and a bolt lies in the groove; on the shot
    (flash) the string has snapped forward and the bolt is gone"""
    cv, wp = f.cv, f.wp; fired = f.P.get('flash', 0) > 0.5
    cv.add(cv.um([spline([wp(-16, -1.4), wp(-7, -2.4), wp(-1, -2.0), wp(0.5, 1.8), wp(-8, 3.4), wp(-16, 5.2)], 5)]), f.pal('wood'), round=3, bias=0.06, noise=0.05, frame=f.WF)
    cv.add(cv.ulimb(wp(-2), wp(31), 2.0, 1.5), f.pal('wood'), round=2, bias=0.1, noise=0.04, frame=f.WF)
    cv.add(cv.um([[wp(2, 1.6), wp(4.5, 1.6), wp(5.5, 5.4), wp(4.2, 5.6)]]), f.pal('steel'), round=1, bias=0, noise=0)          # the trigger bar
    tU, tD = wp(19, -14), wp(19, 14); nut = wp(24.5, 0) if fired else wp(7.5, 0)
    cv.add(cv.um(_line(tU, nut) + _line(tD, nut)), STRING, line=False, cast=False)
    prod = cv.um([ribbon([tU, wp(24.5, -9), wp(28, 0), wp(24.5, 9), tD], [0.9, 1.5, 2.0, 1.5, 0.9])])
    cv.add(prod, f.pal('steel'), round=2, contrast=1.2, bias=0.0, noise=0.03)
    cv.add(cv.ulimb(wp(26), wp(29.6), 2.5, 2.3), f.pal('trim'), round=2, bias=-0.04, noise=0)
    cv.add(cv.um(circles=[(*wp(33.4, 0), 2.6)]) & ~cv.um(circles=[(*wp(33.4, 0), 1.4)]), f.pal('steel'), round=1, bias=0.05, noise=0)   # the stirrup
    if not fired:
        cv.add(cv.ulimb(wp(8), wp(34), 0.65, 0.65), f.pal('wood'), round=1, bias=0.2, noise=0, cast=False)
        cv.add(cv.um([[wp(7.5, -2.1), wp(13, -0.4), wp(13, 0.4), wp(7.5, 2.1)]]), [(226, 214, 226)], line=False, cast=False)
        cv.add(cv.um([[wp(34, -2.1), wp(40.5, 0), wp(34, 2.1)]]), f.pal('glow'), line=False, emissive=True)
    else:
        cv.add(cv.um([[wp(34, -5.5), wp(38, -1.2), wp(49, 0), wp(38, 1.2), wp(34, 5.5), wp(37, 0)]]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(41, 0); f.reach = 42

def bolt_case(f):
    """a case of bolts at the back of the belt"""
    cv = f.cv; o = f.tor(-7.5, -6); a = f.la + math.radians(-118)
    for dy in (-1.9, 0, 1.9):
        cv.add(cv.ulimb(rot((9, dy), a, o), rot((17, dy), a, o), 0.5, 0.5), f.pal('wood'), round=1, bias=0.2, noise=0, cast=False)
        cv.add(cv.um([[rot((13.5, dy - 1.4), a, o), rot((19, dy), a, o), rot((13.5, dy + 1.4), a, o)]]), f.pal('sleeve'), round=1, bias=0.1, noise=0)
    cv.add(cv.um([[rot((-2, -3), a, o), rot((11, -3.4), a, o), rot((11, 3.4), a, o), rot((-2, 3), a, o)]]), f.pal('leather'), round=3, bias=0.04, noise=0.05)
    cv.add(cv.um([[rot((8.6, -3.4), a, o), rot((10, -3.4), a, o), rot((10, 3.4), a, o), rot((8.6, 3.4), a, o)]]), f.pal('trim'), line=False, bias=-0.1, noise=0)

def torn_tabard(f, pal='cloth', L=21.0):
    """what is left of a Courtyard tabard: no trim, no marks, the hem ripped away at a slant"""
    cv, tor, w = f.cv, f.tor, f.w
    a, b = tor(-2.0, -2.8), tor(8 * f.bk, -2.4)
    h0 = (a[0] - 3.0 + w * 3 + 1.0 * f.sn(1.6), a[1] + L * 0.62); h1 = (b[0] + 3.6 + w * 4 + 1.2 * f.sn(0.8), b[1] + L)
    pts = [a, b, (b[0] + 4.0 + w * 2 + 0.6 * f.sn(.4), b[1] + L * 0.5)] + ragged(h1, h0, 4, 6.0, 77, (0.15, -1)) + [(a[0] - 2.2, a[1] + L * 0.3)]
    m = cv.um([pts]); PF = cv.fr(a, 0)
    cv.add(m, f.pal(pal), round=5, bias=-0.14, frame=PF, noise=0.1, folds=[(0.15, 0.8, 0.11, f.ph + 1)])
    c = ((a[0] + b[0]) / 2 + 1.6 + w * 2, a[1] + 8.5)                 # the darker square where the crest was cut off
    cv.add(cv.um([[(c[0] - 2.6, c[1] - 3), (c[0] + 2.4, c[1] - 2.6), (c[0] + 2.8, c[1] + 2.6), (c[0] - 2.2, c[1] + 3)]]) & m, [f.pal(pal)[1]], line=False)

_A = stances.AIM
ODILE_POSES = dict(_A, cast=dict(_A['cast'], grip=(10, -58), wang=-58, lead=13), kneel=dict(_A['kneel'], grip=(14, -30), wang=-52, lead=11))

ODILE = dict(stance='aim', poses=ODILE_POSES, glow='glowred',
    pal=P(armor='iron', cloth='wine', sleeve='rust', legs='night', boot='leather', glove='leather', hair='hred', skin='skin',
          trim='trim', steel='steel', leather='leather', suit='suit', wood='wood', glow='glowred'),
    hair='bob', body=('plate', {}), flaps=P(pal='cloth', L=0.7), weapon=(w_crossbow, {}), weapon_front=True,
    behind=[bolt_case], mid=[torn_tabard], collar=('hood', P(pal='cloth')),
    arms='sleeve', pauldron='round', legs='boots', kneepad=True, face=P(eye='glowgreen', scar=True), belt=P(pouch=True),
    build=P(bulk=0.96, shoulders=0.96))

# =====================================================================================
# Corin: he swings an anchor
# =====================================================================================
def w_anchor(f, L=44):
    """a ship's anchor carried by its shank: the ring and a few links of chain at the butt, the stock behind
    the hands, the crown and both flukes as the head"""
    cv, wp = f.cv, f.wp; I = f.pal('anchor')
    px, py = wp(-17, 0)
    for i in range(4):                                                # the broken chain
        qx, qy = px - 1.0 - f.w * 1.3 + 0.9 * f.sn(i * 0.9), py + 3.7
        cv.add(cv.ulimb((px, py), (qx, qy), 1.3, 1.3) & ~cv.ulimb((px, py), (qx, qy), 0.4, 0.4), I, round=1, bias=0.12, noise=0)
        px, py = qx, qy
    cv.add(cv.um(circles=[(*wp(-13.5, 0), 3.9)]) & ~cv.um(circles=[(*wp(-13.5, 0), 2.0)]), I, round=2, bias=0.06, noise=0)
    cv.add(cv.um([[wp(-8.4, -9), wp(-5.2, -9.4), wp(-5.2, 9.4), wp(-8.4, 9)]]), f.pal('wood'), round=2, bias=0.08, noise=0.05, frame=f.WF)
    cv.add(cv.ulimb(wp(-10), wp(L), 2.0, 2.5), I, round=3, contrast=1.15, bias=0.0, frame=f.WF, noise=0.08)
    arms = cv.um([ribbon([wp(L - 15, -20), wp(L - 3, -14), wp(L + 5, 0), wp(L - 3, 14), wp(L - 15, 20)], [1.7, 2.8, 3.7, 2.8, 1.7], 8)])
    flukes = cv.um([[wp(L - 22, -18), wp(L - 10, -26), wp(L - 9.5, -15.5)], [wp(L - 22, 18), wp(L - 10, 26), wp(L - 9.5, 15.5)]])
    head = arms | flukes | cv.um([[wp(L + 4, -3), wp(L + 11, 0), wp(L + 4, 3)]])
    cv.add(head, I, round=4, contrast=1.25, bias=-0.06, frame=f.WF, noise=0.1, nscale=3)
    cv.add(cv.um([[wp(L - 21, -18.4), wp(L - 11, -25), wp(L - 11.6, -23)], [wp(L - 21, 18.4), wp(L - 11, 25), wp(L - 11.6, 23)]]) & head, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[wp(L - 4, 0), wp(L + 0.5, -2.6), wp(L + 5, 0), wp(L + 0.5, 2.6)]]), f.pal('glow'), line=False, emissive=True)
    for x0 in (8, 22): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 2.7, 2.7), f.pal('rope'), round=2, bias=0.0, noise=0.1, nscale=1.2)
    f.points['tip'] = wp(L + 10, 0); f.reach = L + 12

def watch_cap(f, pal='cap'):
    """a knitted sailor's cap pulled down to the brow"""
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(8.2, -6.8), hd(6.0, -11.4), hd(0, -13.8), hd(-6, -12.8), hd(-10.6, -8.4), hd(-10.8, -3.4), hd(-6, -3.4), hd(0, -4.6), hd(5, -5.6)], 6)])
    cv.add(m, f.pal(pal), round=6, bias=-0.1, frame=f.HF, noise=0.1, nscale=2.2, folds=[(0.0, 1.5, 0.07, 0)])
    brim = cv.um([[hd(8.8, -8.6), hd(9.0, -5.6), hd(-11.2, -2.2), hd(-11.4, -5.6)]])
    cv.add(brim, f.pal(pal), round=2, bias=0.1, frame=f.HF, noise=0.05, folds=[(0.0, 2.6, 0.09, 0)])

_H = stances.HEAVY
CORIN_POSES = dict(_H,
    guard=dict(hip=(0, -40), lean=11, footF=(24, F), footB=(-27, F), head=0, grip=(4, -40), wang=30, lead=10, sway=0.0),
    block=dict(hip=(-3, -37), lean=8, footF=(22, F), footB=(-28, F), head=4, grip=(13, -47), wang=68, lead=9, sway=0.2),
    kneel=dict(hip=(-6, -24), lean=22, footF=(16, F), footB=(-24, -3), head=24, grip=(13, -49), wang=75, lead=None, off=(-10, -12), sway=0.3))

CORIN = dict(stance='heavy', poses=CORIN_POSES, glow='cyan',
    pal=P(armor='teal', cloth='rust', cap='rust', sleeve='skintan', legs='navy', boot='leather', hair='hgrey', skin='skintan', anchor='iron', rope='sand',
          trim='trim', steel='steel', leather='leather', suit='suit', wood='wood', glow='cyan', eye='hbrown'),
    hair='bald', body=('leather', {}), flaps=P(pal='armor', L=0.85), weapon=(w_anchor, {}), headgear=[watch_cap],
    collar=('scarf', P(pal='cloth', big=1.05)), arms='sleeve', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(eye='eye', beard='hair'), belt=P(pouch=True),
    build=P(bulk=1.25, shoulders=1.28, head=1.3, torso=29, uarm=15, farm=14))

# =====================================================================================
# Wren: a tide-singer
# =====================================================================================
def w_coral(f, L=48, down=44):
    """a driftwood staff that ends in branches of coral cradling a light"""
    cv, wp = f.cv, f.wp; C = f.pal('coral')
    cv.add(cv.ulimb(wp(-down), wp(L), 1.25, 1.1), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 8): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    c = wp(L + 9.5, 0)
    for pts, ws in [
        ([wp(L - 3, 0), wp(L + 3, -5.6), wp(L + 9, -8.8), wp(L + 16, -7.4)], [1.9, 1.8, 1.4, 0.7]),
        ([wp(L - 3, 0), wp(L + 3, 5.6), wp(L + 9, 8.8), wp(L + 17, 6.6)], [1.9, 1.8, 1.4, 0.7]),
        ([wp(L + 5, -6.8), wp(L + 6.5, -12), wp(L + 11.5, -14.5)], [1.3, 1.1, 0.6]),
        ([wp(L + 5, 6.8), wp(L + 5.5, 12), wp(L + 9.5, 15)], [1.3, 1.1, 0.6]),
        ([wp(L + 12, -8.4), wp(L + 16, -12), wp(L + 20, -12.6)], [1.1, 0.9, 0.5]),
        ([wp(L + 13, 8), wp(L + 18, 10.6), wp(L + 21, 9.6)], [1.1, 0.9, 0.5]),
    ]:
        cv.add(cv.um([ribbon(pts, ws)]), C, round=2, bias=0.04, noise=0.06, nscale=2)
    cv.add(cv.um(circles=[(*c, 4.4)]), f.pal('glow'), line=False, emissive=True, round=3)
    sh = wp(L - 7, 0)                                                 # a shell on a cord under the head
    cv.add(cv.um(_line(sh, (sh[0] - 1 + 0.8 * f.sn(1), sh[1] + 6), 0.35)), STRING, line=False, cast=False)
    cv.add(cv.um([spline([(sh[0] - 3.4 + 0.8 * f.sn(1), sh[1] + 6), (sh[0] - 0.6 + 0.8 * f.sn(1), sh[1] + 5), (sh[0] + 1.8 + 0.8 * f.sn(1), sh[1] + 7.6), (sh[0] - 1 + 0.8 * f.sn(1), sh[1] + 10.4)], 4)]), f.pal('shell'), round=2, bias=0.1, noise=0)
    f.points['tip'] = c; f.reach = L + 18

def plait(f, pal='hair'):
    """one long plait down the back, tied with coral"""
    cv, hd, w = f.cv, f.hd, f.w; H = f.pal(pal)
    root = hd(-7.8, 2.6)
    cs = [root, (root[0] - 5 + w * 2, root[1] + 10), (root[0] - 8 + w * 4 + 1.2 * f.sn(1), root[1] + 22), (root[0] - 8.5 + w * 6 + 2.2 * f.sn(2), root[1] + 34), (root[0] - 10 + w * 8 + 3.0 * f.sn(2.8), root[1] + 45)]
    C = spline(cs, 8, closed=False); pts = [C[0]]; acc = 0.0; last = C[0]
    for q in C[1:]:
        acc += math.hypot(q[0] - last[0], q[1] - last[1]); last = q
        if acc >= 4.3: pts.append(q); acc = 0.0
    e = pts[-1]
    cv.add(cv.um([[(e[0] - 2.6, e[1] + 0.6), (e[0] + 2.4, e[1] + 1.2), (e[0] - 1.2 + w * 2, e[1] + 9)]]), H, round=2, bias=-0.1, noise=0.04)
    for i, q in enumerate(pts):
        r = 3.7 - 1.5 * i / max(1, len(pts) - 1)
        cv.add(cv.um(circles=[(q[0] + (0.8 if i % 2 else -0.8), q[1], r)]), H, round=3, bias=-0.12 + (0.07 if i % 2 else 0), noise=0.04)
    cv.add(cv.ulimb((e[0] - 1.9, e[1] - 0.6), (e[0] + 1.9, e[1] + 0.2), 1.6, 1.6), f.pal('coral'), round=2, bias=0.05, noise=0)

def wren_hair(f):
    hair_top(f, 'mane', 'hair')
    f.cv.add(f.cv.um(circles=[(*f.hd(-6.6, -2.2), 1.5)]), f.pal('glow'), line=False, emissive=True)        # a pearl pin above the ear

def shell_necklace(f):
    cv, N = f.cv, f.neck
    for (x, y) in [(1.5, 8.6), (4.6, 9.4), (7.4, 8.0)]:
        cv.add(cv.um(circles=[(N[0] + x, N[1] + y, 1.35)]), f.pal('shell'), round=1, bias=0.12, noise=0)

WREN = dict(stance='staff', glow='glowgreen',
    pal=P(armor='teal', robe=PEARL, sleeve='teal', cape='teal', cloth='teal', coral=CORAL, shell='bone', trim=CORAL, skin='skin', hair=ROSE,
          wood=DRIFT, steel='steel', leather='leather', boot='leather', suit='suit', glow='glowgreen'),
    cape=('cloak', P(pal='cape', L=0.46, flow=0.6, teeth=3, shreds=False, seed=23)), hair='bald', behind=[plait], body=('robe', {}), skirt=P(pal='robe'),
    tabard=(True, P(pal='cloth', L=0.86, marks=False)),
    weapon=(w_coral, {}), collar=('scarf', P(pal='cloth', big=1.1)), arms='wide', pauldron=None, legs='feet', hand='bare',
    headgear=[wren_hair], front=[shell_necklace], face=P(eye='glowgreen'), belt=P(pouch=False),
    build=P(bulk=0.9, shoulders=0.9))

# =====================================================================================
# Sable: a harpooner
# =====================================================================================
def w_harpoon(f, L=40):
    """a barbed harpoon thrown from the shoulder, its line running back to the coil at the hip; on the
    throw (thrown) it has left the hand"""
    cv, wp = f.cv, f.wp; coil = f.tor(-6.5, 1.0)
    if f.P.get('thrown', 0) > 0.5:
        cv.add(cv.um([ribbon([coil, ((coil[0] + f.g1[0]) / 2 - 2, (coil[1] + f.g1[1]) / 2 + 4), f.g1], [0.55, 0.55, 0.55])]), f.pal('rope'), round=1, bias=0.1, noise=0, cast=False)
        f.points['tip'] = wp(6, 0); f.reach = 50; return
    butt = wp(-36)
    midp = ((butt[0] + coil[0]) / 2 - 2, min(-2.0, max(butt[1], coil[1]) + 8 + 1.5 * f.sn(1)))
    cv.add(cv.um([ribbon([butt, midp, coil], [0.55, 0.55, 0.55])]), f.pal('rope'), round=1, bias=0.1, noise=0, cast=False)
    cv.add(cv.ulimb(wp(-36), wp(L), 1.1, 1.0), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    cv.add(cv.um(circles=[(*wp(-37, 0), 1.9)]) & ~cv.um(circles=[(*wp(-37, 0), 0.8)]), f.pal('steel'), round=1, bias=0.05, noise=0)
    for x0 in (-9, 6, L - 9): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.6), 1.7, 1.7), f.pal('rope'), round=2, bias=0.0, noise=0.1, nscale=1.2)
    cv.add(cv.ulimb(wp(L - 3), wp(L + 2), 1.7, 1.4), f.pal('steel'), round=2, bias=-0.06, noise=0)
    head = cv.um([spline([wp(L + 1, -1.3), wp(L + 8, -2.9), wp(L + 20, 0), wp(L + 8, 2.9), wp(L + 1, 1.3)], 5)]) | \
           cv.um([[wp(L + 9, -2.2), wp(L + 1.5, -7.4), wp(L + 4.5, -1.6)], [wp(L + 9, 2.2), wp(L + 1.5, 7.4), wp(L + 4.5, 1.6)]])
    cv.add(head, f.pal('steel'), round=3, contrast=1.25, bias=-0.06, frame=f.WF, noise=0.04)
    cv.add(cv.um([[wp(L + 6, -0.5), wp(L + 17, -0.3), wp(L + 17, 0.4), wp(L + 6, 0.6)]]) & head, f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 19, 0); f.reach = L + 19

def spare_harpoons(f):
    """two more on the back, heads up behind the shoulder"""
    cv = f.cv
    for (x0, deg, L) in [(-8.5, -107, 60), (-6, -118, 55)]:
        o = f.tor(x0, -5); a = f.la + math.radians(deg)
        cv.add(cv.ulimb(o, rot((L, 0), a, o), 0.95, 0.9), f.pal('wood', True), round=2, bias=0.1, noise=0)
        hm = cv.um([[rot((L - 1, -1.3), a, o), rot((L + 6, -2.4), a, o), rot((L + 14, 0), a, o), rot((L + 6, 2.4), a, o), rot((L - 1, 1.3), a, o)],
                    [rot((L + 6.5, -2), a, o), rot((L + 0.5, -6), a, o), rot((L + 3.5, -1.4), a, o)], [rot((L + 6.5, 2), a, o), rot((L + 0.5, 6), a, o), rot((L + 3.5, 1.4), a, o)]])
        cv.add(hm, f.pal('steel', True), round=2, bias=0.0, noise=0.03)
    o = f.tor(-7.5, -15)                                               # the strap's sheath
    cv.add(cv.um([[rot((-3.4, -6), f.la, o), rot((3.0, -6.6), f.la, o), rot((3.4, 6), f.la, o), rot((-3.0, 6.6), f.la, o)]]), f.pal('leather'), round=3, bias=0.02, noise=0.05)

def rope_coil(f):
    cv = f.cv; c = f.tor(-6.5, 2.6)
    ring = cv.um(circles=[(*c, 5.6)]) & ~cv.um(circles=[(*c, 2.2)])
    cv.add(ring, f.pal('rope'), round=2, bias=0.02, noise=0.14, nscale=1.3)
    cv.add(cv.um(circles=[(*c, 4.2)]) & ~cv.um(circles=[(*c, 3.6)]), [f.pal('rope')[1]], line=False)

def headband(f, pal='band'):
    cv, hd, w = f.cv, f.hd, f.w; B = f.pal(pal)
    root = hd(-10.2, -4.8)
    for o, dy in ((0.4, -0.5), (1.5, 2.6)):
        cs = [root, (root[0] - 7 + w * 3, root[1] + dy + 1.2 * f.sn(o)), (root[0] - 15 + w * 5, root[1] + 2.5 + dy * 1.6 + 2.2 * f.sn(o + 1))]
        cv.add(cv.um([ribbon(cs, [1.3, 1.6, 0.3])]), B, round=2, bias=-0.04, noise=0)
    cv.add(cv.um([[hd(8.4, -8.2), hd(8.6, -5.8), hd(-10.6, -3.4), hd(-10.8, -6.2)]]), B, round=2, bias=0.04, frame=f.HF, noise=0.04)

THROW = dict(stances.SWORD,
    guard=dict(hip=(0, -40), lean=8, footF=(20, F), footB=(-24, F), head=0, grip=(3, -47), wang=-13, lead=None, off=(15, -37), sway=0.0),
    wind=dict(hip=(-7, -40), lean=-11, footF=(19, F), footB=(-28, F), head=3, grip=(-27, -68), wang=3, lead=None, off=(20, -56), sway=0.8),
    swing=dict(hip=(3, -39), lean=10, footF=(26, F), footB=(-27, F), head=0, grip=(-4, -74), wang=9, lead=None, off=(12, -42), sway=-0.4),
    hit=dict(hip=(11, -35), lean=32, footF=(33, F), footB=(-27, F), head=-10, grip=(46, -57), wang=12, lead=None, off=(-12, -36), sway=-1.3, thrown=1),
    back=dict(hip=(6, -37), lean=22, footF=(29, F), footB=(-27, F), head=-5, grip=(24, -40), wang=24, lead=None, off=(-9, -32), sway=-0.4, thrown=1),
    cast=dict(hip=(-2, -41), lean=2, footF=(19, F), footB=(-21, F), head=-10, grip=(17, -56), wang=-85, lead=None, off=(-7, -34), sway=0.5),
    hurt=dict(hip=(-9, -38), lean=-16, footF=(15, F), footB=(-30, F), head=14, grip=(-6, -40), wang=-58, lead=None, off=(-20, -46), sway=1.4),
    dash=dict(hip=(8, -33), lean=38, footF=(30, F), footB=(-36, -8), head=-15, grip=(2, -38), wang=-3, lead=None, off=(-16, -34), sway=-1.6),
    block=dict(hip=(-3, -37), lean=5, footF=(22, F), footB=(-28, F), head=4, grip=(9, -42), wang=-68, lead=None, off=(12, -50), sway=0.2),
    kneel=dict(hip=(-6, -24), lean=22, footF=(16, F), footB=(-24, -3), head=24, grip=(21, -30), wang=-79, lead=None, off=(-12, -12), sway=0.3),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(2, -5), wang=3, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=None, smear_hit=None)

SABLE = dict(stance='sword', poses=THROW, glow='cyan',
    pal=P(armor='navy', cloth='navy', sleeve='skindark', skin='skindark', legs='sand', boot='leather', hair='hblack', band=SEAGLASS, scarfc=SEAGLASS, rope='bone',
          trim='trim', steel='steel', leather='leather', suit='suit', wood='wood', glow='cyan'),
    hair='tail', body=('leather', {}), flaps=P(pal='cloth', L=1.15), tail=(True, P(pal='cloth', L=0.9)),
    weapon=(w_harpoon, {}), weapon_front=True, behind=[spare_harpoons], mid=[rope_coil], headgear=[headband],
    collar=('scarf', P(pal='scarfc', big=0.95)), arms='sleeve', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(eye='cyan'), belt=P(pouch=False), build=P(bulk=0.98, shoulders=1.04))

CAST = dict(fenn=FENN, odile=ODILE, corin=CORIN, wren=WREN, sable=SABLE)
