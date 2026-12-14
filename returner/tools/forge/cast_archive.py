# The Hollow Archive's people (Quill, Thessaly, Bram) and the Moon-Throne's (Lume, Ser Aubrey).
from kit import *
import stances
from stances import F

def P(**kw): return kw

# ---- colours of this region ---------------------------------------------------------------------
ASH = ramp('#2a2440', '#413a5e', '#5f577e', '#827aa0', '#a69fc0', '#c9c4dc', '#e9e6f4')        # washed grey-lilac cloth
CREAM = ramp('#3b2a3c', '#5f4552', '#8a6a66', '#b6957e', '#dcc3a0', '#f3e4c4', '#fffbe8')      # warm ivory
INK = ramp('#0c0818', '#181030', '#2a1c50', '#43307a', '#6a50a8')                              # dark glass, ink
HOLLOW = ramp('#0f0d1c', '#191630', '#262244', '#37315c', '#4c4578', '#675f96', '#8f88b8', '#c2bce0')   # cold plate
SILVER = ramp('#22203a', '#3a3858', '#5c5c80', '#8a8cac', '#bcc0d6', '#eef0fa')
LAMP = ramp('#ffd070', '#ffeeb4', '#fffdf0')                                                    # gold-white light

# =====================================================================================
# shared small parts
# =====================================================================================
def lantern(f, hk, z=1.0, o=0.0, lie=-1.2, tip=True):
    """a small framed lantern hanging from the point hk: it hangs plumb and sways"""
    cv = f.cv; lying = f.la < -1.0
    a = lie if lying else (0.10 * f.sn(o) - 0.16 * f.w)
    def lp(x, y): return rot((x * z, y * z), a, hk)
    cv.add(cv.ulimb(lp(0, 0), lp(0, 3), 0.7, 0.7), [f.pal('trim')[2]], line=False)
    cap = cv.um([[lp(-1.3, 2.4), lp(1.3, 2.4), lp(4.4, 5.6), lp(-4.4, 5.6)]])
    glass = cv.um([[lp(-3.3, 5.6), lp(3.3, 5.6), lp(2.7, 12.6), lp(-2.7, 12.6)]])
    base = cv.um([[lp(-3.8, 12.6), lp(3.8, 12.6), lp(2.6, 14.8), lp(-2.6, 14.8)]])
    cv.add(glass, f.pal('glow'), line=False, emissive=True, round=3)
    cv.add(cv.um([[lp(-3.5, 5.6), lp(-2.5, 5.6), lp(-2.0, 12.6), lp(-3.0, 12.6)], [lp(2.5, 5.6), lp(3.5, 5.6), lp(3.0, 12.6), lp(2.0, 12.6)]]), [f.pal('trim')[1]], line=False, cast=False)
    cv.add(cap, f.pal('trim'), round=2, bias=-0.05, noise=0)
    cv.add(base, f.pal('trim'), round=2, bias=-0.1, noise=0)
    if tip: f.points['tip'] = lp(0, 9)

def _hang(at, n, L, sw, ground=-1.2):
    """the points of something hanging from `at`: it lies along the ground where it reaches it"""
    pts = [at]; x, y = at
    for i in range(1, n + 1):
        if y + L <= ground: y += L; x += sw(i)
        else: y = ground; x -= L
        pts.append((x, y))
    return pts

def chain(f, at, n=5, far=False, o=0.0, L=3.3):
    """a broken chain hanging from a point: round links and bars by turns"""
    cv = f.cv
    pts = _hang(at, n, L, lambda i: (0.45 * f.sn(o + i * 0.7) - f.w * 0.8) * (0.4 + 0.25 * i))
    S = dark(R['steel'], 6, 0.8) if far else R['steel']
    for i in range(n):
        a, b = pts[i], pts[i + 1]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if i % 2 == 0:
            ring = cv.um(circles=[(m[0], m[1], 2.0)])
            cv.add(ring, S, round=2, bias=0.06, noise=0)
            cv.add(cv.um(circles=[(m[0], m[1], 0.75)]) & ring, [S[0]], line=False, cast=False)
        else: cv.add(cv.ulimb(a, b, 1.05, 1.05), S, round=1, bias=0.16, noise=0)

def shackle(f, hand, elbow, far=False, o=0.0, n=5):
    """an iron cuff on the wrist and its broken chain"""
    cv = f.cv; fa = math.atan2(hand[1] - elbow[1], hand[0] - elbow[0])
    S = dark(R['steel'], 6, 0.72) if far else R['steel']
    c0, c1 = rot((-6.4, 0), fa, hand), rot((-3.4, 0), fa, hand)
    cv.add(cv.ulimb(c0, c1, 4.2 * f.bk, 4.1 * f.bk), S, round=2, bias=0.04, noise=0)
    chain(f, (c1[0] - 0.6, c1[1] + 3.4), n=n, far=far, o=o)

# =====================================================================================
# Quill: a runaway scribe who fights with ink
# =====================================================================================
def w_quill(f, L=34, V=56):
    """a giant quill pen: the nib forward, the feather back over the shoulder"""
    cv, wp = f.cv, f.wp
    bend = 1.6 * f.sn(0.8) + f.w * 2.6
    def vp(x, y):
        t = max(0.0, (-x - 8) / V); return wp(x, y - bend * t * t - 5.0 * t * t)
    cv.add(cv.ulimb(wp(-9), wp(L - 9), 1.15, 0.95), f.pal('feather'), round=2, bias=0.1, noise=0)
    up = [vp(-7, -1.2), vp(-14, -6.8), vp(-26, -10.2), vp(-40, -10.4), vp(-52, -7.4), vp(-V - 9, -1.4)]
    lo = [vp(-V - 7, 1.8), vp(-50, 5.0), vp(-38, 6.6), vp(-24, 6.2), vp(-13, 4.0), vp(-7, 1.2)]
    vane = cv.um([spline(up + lo, 6)])
    cuts = cv.um([[vp(-23, -14), vp(-21.2, -14), vp(-17.4, -3.4)], [vp(-38, -14), vp(-36.2, -14), vp(-32, -3.6)],
                  [vp(-47, 10), vp(-45.4, 10), vp(-41.4, 2.6)], [vp(-30, 10), vp(-28.4, 10), vp(-24.4, 2.4)]])
    vane = vane & ~cuts
    VF = cv.fr(wp(-30), f.wa)
    cv.add(vane, f.pal('feather'), round=5, contrast=1.0, bias=-0.04, frame=VF, noise=0.05, folds=[(math.radians(62), 1.25, 0.11, 0)])
    dip = cv.um([spline([vp(-49, -13), vp(-V - 11, -4), vp(-V - 9, 4), vp(-50, 9), vp(-53, -1)], 5)]) & vane
    cv.add(dip, f.pal('dip'), line=False, round=4, bias=0.0, noise=0.05, frame=VF, folds=[(math.radians(62), 1.25, 0.11, 0)], cast=False)
    cv.add(cv.um([[vp(-8, -0.5), vp(-V - 4, -0.5), vp(-V - 4, 0.5), vp(-8, 0.6)]]) & vane, [f.pal('feather')[2]], line=False, cast=False)
    cv.add(cv.ulimb(wp(L - 12.5), wp(L - 9.5), 1.8, 1.8), f.pal('trim'), round=2, noise=0)
    nib = cv.um([[wp(L - 9, -2.6), wp(L - 2, -2.0), wp(L + 5, 0), wp(L - 2, 2.0), wp(L - 9, 2.6)]])
    cv.add(nib, f.pal('steel'), round=3, contrast=1.2, bias=-0.04, noise=0, frame=f.WF)
    cv.add(cv.um([[wp(L - 6, -0.45), wp(L + 1, -0.35), wp(L + 1, 0.35), wp(L - 6, 0.45)]]) & nib, [f.pal('steel')[0]], line=False)
    cv.add(cv.um([[wp(L + 0.6, -1.5), wp(L + 6.6, 0), wp(L + 0.6, 1.5)]]), f.pal('glow'), line=False, emissive=True)
    drop = wp(L + 6.0, 0)
    cv.add(cv.um(circles=[(drop[0] + 0.3, drop[1] + 2.6 + 0.5 * f.sn(2.0), 1.05)]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 6, 0); f.reach = L + 6

def spectacles(f):
    cv, hd = f.cv, f.hd
    c = hd(6.2, -1.4); r = 2.25 * f.hs
    cv.add(cv.um(circles=[(c[0], c[1], r)]), [f.pal('trim')[4]], line=False, cast=False)
    lens = cv.um(circles=[(c[0], c[1], r - 0.8)])
    cv.add(lens, [(96, 82, 160), (140, 124, 204), (188, 176, 236)], line=False, round=3, bias=0.0, noise=0, cast=False)
    cv.add(cv.um([[(c[0] - 0.2, c[1] - r + 1.0), (c[0] + 1.2, c[1] - r + 1.0), (c[0] - 1.0, c[1] + 0.4), (c[0] - 1.9, c[1] + 0.2)]]) & lens, [(240, 236, 255)], line=False, cast=False)
    cv.add(cv.um([[hd(-2.4, -2.0), hd(3.6, -2.3), hd(3.6, -1.5), hd(-2.4, -1.2)]]), [f.pal('trim')[2]], line=False, cast=False)

def ink_bottle(f):
    cv, tor = f.cv, f.tor
    h = tor(-6.4 * f.bk, -2.6); c = (h[0] - 0.6 * f.sn(1.2) - f.w * 1.0, h[1] + 6.5)
    cv.add(cv.ulimb(h, (c[0], c[1] - 3), 0.6, 0.6), [f.pal('leather')[3]], line=False)
    cv.add(cv.um([spline([(c[0] - 3.4, c[1] - 1), (c[0] + 3.4, c[1] - 1), (c[0] + 3.8, c[1] + 4.6), (c[0], c[1] + 5.8), (c[0] - 3.8, c[1] + 4.6)], 4)]), f.pal('ink'), round=3, bias=0.08, noise=0)
    cv.add(cv.um([[(c[0] - 1.7, c[1] - 3.6), (c[0] + 1.7, c[1] - 3.6), (c[0] + 1.7, c[1] - 1), (c[0] - 1.7, c[1] - 1)]]), f.pal('trim'), round=1, noise=0)
    cv.add(cv.um([[(c[0] - 1.8, c[1] + 0.8), (c[0] + 1.4, c[1] + 0.8), (c[0] + 1.4, c[1] + 2.8), (c[0] - 1.8, c[1] + 2.8)]]), f.pal('glow'), line=False, emissive=True)

def scroll_case(f):
    """a scroll case slung across the back"""
    cv, tor = f.cv, f.tor
    a, b = tor(-13, -25), tor(-4, -3)
    cv.add(cv.ulimb(a, b, 3.0, 3.0), f.pal('leather'), round=3, bias=0.02, noise=0.05)
    for t in (0.08, 0.92):
        q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        cv.add(cv.um(circles=[(q[0], q[1], 3.5)]), f.pal('trim'), round=2, bias=-0.06, noise=0)

QUILL_POSES = stances.scaled(dict(stances.STAFF,
    guard=dict(hip=(0, -42), lean=5, footF=(15, F), footB=(-16, F), head=0, grip=(19, -55), wang=20, lead=None, off=(8, -38), sway=0.0),
    wind=dict(hip=(-4, -42), lean=-7, footF=(13, F), footB=(-17, F), head=4, grip=(1, -70), wang=-24, lead=None, off=(16, -46), sway=0.7),
    swing=dict(hip=(2, -41), lean=8, footF=(17, F), footB=(-16, F), head=-2, grip=(17, -66), wang=4, lead=None, off=(2, -38), sway=-0.4),
    hit=dict(hip=(6, -40), lean=15, footF=(21, F), footB=(-16, F), head=-6, grip=(32, -49), wang=31, lead=None, off=(-8, -40), sway=-1.0),
    back=dict(hip=(3, -41), lean=9, footF=(18, F), footB=(-16, F), head=-3, grip=(25, -51), wang=27, lead=None, off=(0, -38), sway=-0.3),
    cast=dict(hip=(-1, -43), lean=-2, footF=(13, F), footB=(-15, F), head=-12, grip=(11, -87), wang=-12, lead=None, off=(20, -52), sway=0.6),
    hurt=dict(hip=(-7, -40), lean=-14, footF=(10, F), footB=(-20, F), head=12, grip=(8, -54), wang=38, lead=None, off=(-10, -46), sway=1.2),
    dash=dict(hip=(6, -37), lean=24, footF=(22, F), footB=(-26, -7), head=-10, grip=(24, -52), wang=14, lead=None, off=(-8, -34), sway=-1.3),
    block=dict(hip=(-2, -40), lean=0, footF=(14, F), footB=(-17, F), head=3, grip=(15, -60), wang=10, lead=None, off=(18, -46), sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=22, grip=(24, -36), wang=86, lead=None, off=(-8, -12), sway=0.2),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=4, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=(-70, 6, 0.55), smear_hit=(-30, 34, 0.85),
), 0.95)

QUILL = dict(stance='staff', poses=QUILL_POSES, glow='glowviolet',
    pal=P(armor='violet', robe='violet', sleeve='bone', hoodc='bone', trim='trim', skin='skin', hair='hbrown', steel='steel', leather='leather', suit='suit', boot='leather',
          feather='fur', dip='violet', ink=INK, glow='glowviolet', eye='hbrown'),
    hair='bob', body=('robe', {}), skirt=P(pal='robe'), weapon=(w_quill, {}), collar=('hood', P(pal='hoodc')),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='eye'), belt=P(pouch=False),
    behind=[scroll_case], mid=[ink_bottle], headgear=[spectacles],
    build=P(bulk=0.88, shoulders=0.88, torso=26.5, thigh=21.8, shin=21.8, uarm=13.8, farm=12.8))

# =====================================================================================
# Thessaly: a Chained Reader set free
# =====================================================================================
def chained_book(f):
    """the book she was chained to, still at her hip"""
    cv, tor = f.cv, f.tor
    h = tor(-6.6 * f.bk, -3.4); sw = 0.7 * f.sn(0.6) - f.w * 1.6
    c = (h[0] - 2 + sw, min(h[1] + 9.5, -6.5))
    cv.add(cv.ulimb(h, (c[0], c[1] - 4.5), 0.7, 0.7), [R['steel'][2]], line=False)
    a = 0.22 + 0.06 * f.sn(0.6) - 0.1 * f.w
    def bp(x, y): return rot((x, y), a, c)
    cv.add(cv.um([[bp(-4.6, -5.4), bp(4.6, -5.4), bp(4.6, 5.4), bp(-4.6, 5.4)]]), f.pal('book'), round=3, bias=-0.02, noise=0.05)
    cv.add(cv.um([[bp(3.2, -4.8), bp(4.4, -4.8), bp(4.4, 4.8), bp(3.2, 4.8)]]), f.pal('page'), line=False, bias=0.1, noise=0)
    cv.add(cv.um([[bp(-4.6, -5.4), bp(-2.4, -5.4), bp(-4.6, -3.2)], [bp(-4.6, 5.4), bp(-2.4, 5.4), bp(-4.6, 3.2)]]), [R['steel'][3]], line=False)
    cv.add(cv.um([[bp(-1.2, -2.2), bp(0.6, -2.6), bp(1.6, 0), bp(0.6, 2.6), bp(-1.2, 2.2), bp(-0.2, 0)]]), f.pal('glow'), line=False, emissive=True)

def reader_hood(f, pal='cloth'):
    """a deep raised hood: the face in its shadow"""
    cv, hd, N = f.cv, f.hd, f.neck
    m = cv.um([spline([hd(9.6, -6.2), hd(7.0, -12.8), hd(-0.6, -15.4), hd(-9.6, -12.8), hd(-13.4, -4), (N[0] - 10.5, N[1] + 5), (N[0] - 2, N[1] + 6.2), hd(-1, 7.2), hd(1.6, 1), hd(3.6, -4), hd(6.8, -4.8)], 6)])
    cv.add(m, f.pal(pal), round=8, bias=-0.04, frame=f.HF, noise=0.08, nscale=5)
    inner = cv.um([spline([hd(9.6, -5.8), hd(6.4, -11.8), hd(3.2, -4.4), hd(1.4, 1.6), hd(2.6, 2.2), hd(4.6, -3.4), hd(7.4, -4.2)], 5)]) & m
    cv.add(inner, f.pal(pal, True), line=False, bias=-0.2, noise=0.04)

def page_strips(f):
    """torn pages tied at the belt: they flutter"""
    cv, tor = f.cv, f.tor
    for i, (x0, ln, o, sd) in enumerate([(-5.5, 15, 0.4, 61), (2.6, 19, 1.3, 62), (6.4, 13, 2.2, 63)]):
        a = tor(x0 * f.bk, -3)
        dx = -f.w * 3.4 + 1.0 * f.sn(o)
        b0, b1 = (a[0] - 2.2 + dx, a[1] + ln), (a[0] + 2.4 + dx, a[1] + ln - 1)
        pts = [(a[0] - 2.0, a[1]), (a[0] + 2.0, a[1]), (a[0] + 2.6 + dx * 0.5, a[1] + ln * 0.5)] + ragged(b1, b0, 2, 3.0, sd, (0, -1)) + [(a[0] - 2.4 + dx * 0.5, a[1] + ln * 0.5)]
        m = cv.um([pts]); PF = cv.fr(a, 0)
        cv.add(m, f.pal('page'), round=3, bias=-0.1, noise=0.05, frame=PF, folds=[(1.45, 0.9, 0.08, f.ph + i)])
        lines = [[(a[0] - 1.4 + dx * t, a[1] + ln * t), (a[0] + 1.6 + dx * t, a[1] + ln * t), (a[0] + 1.6 + dx * t, a[1] + ln * t + 0.7), (a[0] - 1.4 + dx * t, a[1] + ln * t + 0.7)] for t in (0.25, 0.42, 0.59, 0.76)]
        cv.add(cv.um(lines) & m, [f.pal('page')[1]], line=False, cast=False)

THESSALY = dict(stance='twin', glow='glowwhite',
    pal=P(armor='violet', cloth=ASH, sleeve=ASH, trim=SILVER, skin='skinpale', hair='hwhite', steel='steel', leather='leather', suit='suit', legs='night', boot='leather', glove='leather',
          page='bone', book='wine', glow='glowwhite'),
    cape=('cloak', P(pal='cloth', L=0.8, teeth=14, seed=73)), hair='bald', headgear=[reader_hood], body=('leather', {}), flaps=P(pal='cloth', L=1.1),
    weapon=('sword', P(L=28, wide=1.9, glow=True, guard=3.2, blade='page')), arms='sleeve', pauldron=None, legs='boots', kneepad=False,
    face=P(eye='glow', glow=True, shadow=True), belt=P(pouch=False),
    behind=[lambda f: shackle(f, f.g2, f.elF, far=True, o=1.4, n=4)], mid=[page_strips, chained_book], front=[lambda f: shackle(f, f.g1, f.elN, o=0.0, n=5)],
    build=P(bulk=0.92, shoulders=0.92))

# =====================================================================================
# Bram: a lamplighter
# =====================================================================================
def w_lamppole(f, L=62, down=42):
    """a lamplighter's pole: a hook at the top and a lantern hanging from it"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.25, 1.1), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 8, L - 10): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    lying = f.la < -1.0
    side = -1 if (lying or -math.sin(f.wa) < -0.2) else 1             # the hook turns forward; on the ground, upward
    hook = cv.um([ribbon([wp(L - 1, 0), wp(L + 7, 1.0 * side), wp(L + 11, 6 * side), wp(L + 7, 10.5 * side)], [1.3, 1.3, 1.2, 0.9])])
    cv.add(hook, f.pal('trim'), round=2, bias=0.02, noise=0)
    cv.add(cv.um([[wp(L - 1, -1.2), wp(L + 8, 0), wp(L - 1, 1.2)]]), f.pal('steel'), round=1, bias=0.1, noise=0)      # the wick spike
    lantern(f, wp(L + 7, 10.5 * side), z=1.05, o=0.5, lie=0.0)
    f.reach = L + 12

def flat_cap(f, pal='cap'):
    cv, hd = f.cv, f.hd
    crown = cv.um([spline([hd(-10.8, -5.0), hd(-9.4, -11.2), hd(-2.6, -14.6), hd(5.4, -13.2), hd(9.6, -9.0), hd(9.0, -6.6), hd(2, -7.4), hd(-5, -6.0)], 6)])
    cv.add(crown, f.pal(pal), round=5, bias=-0.04, frame=f.HF, noise=0.12, nscale=3)
    cv.add(band(crown, 0, 1, 2) & crown, dark(f.pal(pal), 6, 0.78), line=False, bias=-0.06, noise=0.04)
    brim = cv.um([spline([hd(6.2, -8.6), hd(11.6, -7.6), hd(15.4, -5.2), hd(14.4, -3.8), hd(9.4, -5.2), hd(6, -6.2)], 4)])
    cv.add(brim, dark(f.pal(pal), 6, 0.8), round=2, bias=0.04, noise=0)
    cv.add(cv.um(circles=[(*hd(-2.4, -14.4), 1.2)]), f.pal(pal), round=1, bias=0.1, noise=0)

def moustache(f):
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(4.4, 2.6), hd(8.4, 2.3), hd(10.6, 3.6), hd(10.6, 7.4), hd(8.6, 9.4), hd(7.4, 5.6), hd(4.2, 4.9)], 4)])
    cv.add(m, f.pal('hair'), round=2, bias=0.1, noise=0.06, frame=f.HF)
    cv.add(cv.um([spline([hd(-3.4, 1.4), hd(-1.0, 1.0), hd(0.4, 6.4), hd(-2.2, 6.6)], 4)]), f.pal('hair'), round=2, bias=0.0, noise=0.05, frame=f.HF)    # the sideburn

def coat_skirt(f, pal='cloth', L=1.0):
    """the long skirts of a greatcoat, open at the front: they hang to the shin"""
    cv, tor, w, ph = f.cv, f.tor, f.w, f.ph
    for i, (x0, x1, dx, ln, sd, far) in enumerate([(-7.4, 0.0, -6, 30, 81, True), (-1.0, 8.2, 1.5, 31, 82, False)]):
        a, b = tor(x0 * f.bk, -3.2), tor(x1 * f.bk, -2.8)
        e1 = (b[0] + dx + w * 4 + 0.9 * f.sn(1 + i), b[1] + ln * L); e0 = (a[0] + dx * 1.2 + w * 5 + 1.1 * f.sn(2 + i), a[1] + (ln + 1) * L)
        e1 = (e1[0], min(e1[1], -5.0)); e0 = (e0[0], min(e0[1], -5.0))
        pts = [a, b, (b[0] + dx * 0.5 + w * 2, (b[1] + e1[1]) / 2)] + ragged(e1, e0, 2, 2.4, sd, (0, -1)) + [(a[0] + dx * 0.7 + w * 2, (a[1] + e0[1]) / 2)]
        m = cv.um([pts]); PF = cv.fr(a, 0)
        cv.add(m, f.pal(pal, far), round=6, bias=-0.12, noise=0.09, frame=PF, folds=[(0.12, 0.6, 0.12, ph + i)])
        if not far:
            cv.add(band(m, 1, 0, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.16, noise=0.05)
            for t in (0.14, 0.3):
                q = (b[0] - 3.4 + (e1[0] - b[0]) * t, b[1] + (e1[1] - b[1]) * t)
                cv.add(cv.um(circles=[(q[0], q[1], 1.0)]) & m, [f.pal('trim')[4]], line=False)

BRAM_POSES = dict(stances.STAFF,
    guard=dict(hip=(0, -41), lean=9, footF=(15, F), footB=(-17, F), head=-3, grip=(25, -38), wang=-85, lead=None, off=(2, -34), sway=0.0),
    cast=dict(hip=(-1, -43), lean=-2, footF=(13, F), footB=(-15, F), head=-12, grip=(18, -62), wang=-88, lead=None, off=(24, -50), sway=0.6),
    block=dict(hip=(-2, -40), lean=0, footF=(14, F), footB=(-17, F), head=3, grip=(20, -40), wang=-96, lead=22, sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=22, grip=(18, -30), wang=-86, lead=None, off=(-8, -12), sway=0.2),
)

BRAM = dict(stance='staff', poses=BRAM_POSES, glow='glowgold',
    pal=P(armor='moss', cloth='moss', sleeve='moss', trim='trim', skin='skin', hair='hgrey', steel='steel', leather='leather', suit='suit', legs='night', boot='hide', glove='hide',
          scarf='sand', cap='hide', wood='wood', glow='glowgold', eye='hbrown'),
    hair='short', body=('leather', {}), tail=(True, P(pal='cloth', L=1.15)), weapon=(w_lamppole, {}), collar=('scarf', P(pal='scarf', big=1.3)),
    arms='sleeve', pauldron=None, legs='boots', kneepad=False, face=P(eye='eye'), belt=P(pouch=True),
    mid=[coat_skirt], headgear=[moustache, flat_cap],
    build=P(bulk=1.08, shoulders=1.04))

# =====================================================================================
# Lume: a Lantern Bearer who remembers
# =====================================================================================
def cowl(f, pal='hoodc'):
    """a raised hood with a long tail that hangs down the back"""
    cv, hd, N, w = f.cv, f.hd, f.neck, f.w
    root = hd(-11, -10)
    cs = [root, (root[0] - 6 + w * 2, root[1] + 5), (root[0] - 8 + w * 4 + 1.0 * f.sn(0.8), root[1] + 17), (root[0] - 7 + w * 6 + 1.8 * f.sn(1.7), root[1] + 30), (root[0] - 9 + w * 8 + 2.4 * f.sn(2.5), root[1] + 41)]
    if f.la < -1.0: cs = [root, (root[0] - 7, min(root[1] + 4, -2.5)), (root[0] - 17, -2.4), (root[0] - 28, -2.0), (root[0] - 38, -1.6)]
    cv.add(cv.um([ribbon(cs, [3.8, 3.4, 2.6, 1.9, 0.3])]), f.pal(pal, True), round=3, bias=-0.06, noise=0.05, frame=cv.fr(root, 0))
    m = cv.um([spline([hd(8.8, -6.2), hd(6.6, -12.8), hd(0, -15.6), hd(-8.4, -14.6), hd(-13.6, -9.4), hd(-13.4, -2), (N[0] - 10.5, N[1] + 5), (N[0] - 2, N[1] + 6.4), hd(-1, 7.2), hd(1.6, 1), hd(3.4, -4), hd(6.6, -4.8)], 6)])
    cv.add(m, f.pal(pal), round=8, bias=-0.06, frame=f.HF, noise=0.06, nscale=5)
    inner = cv.um([spline([hd(9.0, -5.8), hd(6.2, -11.6), hd(3.2, -4.4), hd(1.4, 1.6), hd(2.6, 2.2), hd(4.6, -3.4), hd(7.2, -4.0)], 5)]) & m
    cv.add(inner, f.pal(pal, True), line=False, bias=-0.14, noise=0.04)
    edge = cv.um([spline([hd(9.2, -6.0), hd(6.8, -13.0), hd(5.4, -12.8), hd(7.6, -6.0)], 4), spline([hd(-1.6, 7.4), hd(1.2, 1.2), hd(2.6, 1.6), hd(-0.2, 7.6)], 4)]) & m
    cv.add(edge, f.pal('trim'), line=False, round=2, bias=-0.06, noise=0.04, cast=False)

def capelet(f, pal='hoodc'):
    """a short mantle over the shoulders, trimmed at its edge"""
    cv, N = f.cv, f.neck
    o = spline([(N[0] - 14, N[1] + 4), (N[0] - 9.5, N[1] - 4.6), (N[0] - 1, N[1] - 5.6), (N[0] + 6.6, N[1] - 3.6), (N[0] + 11, N[1] + 3), (N[0] + 9, N[1] + 10.5), (N[0] - 1, N[1] + 13), (N[0] - 12, N[1] + 11)], 5)
    m = cv.um([o])
    cv.add(m, f.pal(pal), round=6, bias=-0.12, noise=0.07, frame=cv.fr(N, 0), folds=[(1.3, 0.6, 0.09, 0.3)])
    cv.add(band(m, 0, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.05)

def lume_lantern(f):
    lantern(f, (f.g2[0], f.g2[1] + 1.5), z=1.25, o=0.0, lie=1.9)

LUME_POSES = dict(
    guard=dict(hip=(0, -42), lean=4, footF=(13, F), footB=(-14, F), head=0, grip=(-2, -38), wang=70, lead=None, off=(23, -53), sway=0.0),
    wind=dict(hip=(-3, -42), lean=-7, footF=(12, F), footB=(-15, F), head=4, grip=(-8, -44), wang=110, lead=None, off=(15, -72), sway=0.6),
    swing=dict(hip=(1, -42), lean=6, footF=(14, F), footB=(-14, F), head=-2, grip=(4, -44), wang=20, lead=None, off=(22, -72), sway=-0.4),
    hit=dict(hip=(5, -41), lean=13, footF=(18, F), footB=(-14, F), head=-5, grip=(20, -66), wang=-30, lead=None, off=(35, -57), sway=-0.9),
    back=dict(hip=(2, -42), lean=8, footF=(15, F), footB=(-14, F), head=-2, grip=(-4, -40), wang=90, lead=None, off=(28, -54), sway=-0.3),
    cast=dict(hip=(-1, -43), lean=-2, footF=(12, F), footB=(-14, F), head=-12, grip=(-6, -42), wang=100, lead=None, off=(27, -78), sway=0.6),
    hurt=dict(hip=(-7, -40), lean=-14, footF=(9, F), footB=(-19, F), head=12, grip=(-14, -46), wang=120, lead=None, off=(6, -52), sway=1.2),
    dash=dict(hip=(6, -37), lean=24, footF=(20, F), footB=(-24, -7), head=-10, grip=(-12, -36), wang=150, lead=None, off=(30, -46), sway=-1.3),
    block=dict(hip=(-2, -40), lean=0, footF=(13, F), footB=(-16, F), head=3, grip=(12, -52), wang=-60, lead=None, off=(20, -62), sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(13, F), footB=(-19, -3), head=22, grip=(-8, -12), wang=90, lead=None, off=(19, -36), sway=0.2),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=6, lead=None, off=(-60, -7), sway=0.0),
    smear_swing=None, smear_hit=None,
)

LUME = dict(stance='staff', poses=LUME_POSES, glowhex='#ffe296', glowc=(255, 226, 150),
    pal=P(armor=CREAM, robe=CREAM, sleeve=CREAM, hoodc=CREAM, cloth='rust', trim='gold', skin='skintan', hair='hbrown', steel='steel', leather='leather', suit='suit', boot='leather', glow=LAMP),
    hair='bald', body=('robe', {}), skirt=P(pal='robe'), tabard=(True, P(pal='cloth', L=1.08)), weapon=None, collar=(capelet, {}),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='glow', glow=True, shadow=True), belt=P(pouch=False),
    mid=[lume_lantern], headgear=[cowl],
    build=P(bulk=0.9, shoulders=0.9, torso=27, thigh=22.5, shin=22.5))

# =====================================================================================
# Ser Aubrey: a Hollow Knight who stopped
# =====================================================================================
def great_helm(f):
    """a closed helm: no face, a dark slit with a faint light in it, a horsehair crest"""
    cv, hd = f.cv, f.hd; A = f.pal('armor')
    cv.add(cv.ulimb((f.neck[0] + 0.4, f.neck[1] - 0.5), hd(-0.5, 6), 4.7 * f.bk, 4.5 * f.bk), dark(A, 8, 0.8), round=3, bias=-0.1, noise=0)
    root = hd(-2, -13.4); w = f.w
    cs = [root, (root[0] - 8 + w * 3, root[1] - 6 + 1.2 * f.sn(.4)), (root[0] - 20 + w * 5, root[1] - 3 + 2.0 * f.sn(1.2)), (root[0] - 30 + w * 7, root[1] + 8 + 2.8 * f.sn(2.1)), (root[0] - 35 + w * 8, root[1] + 19 + 3.2 * f.sn(2.9))]
    cv.add(cv.um([ribbon(cs, [2.4, 4.0, 3.8, 2.6, 0.3])]), f.pal('cloth'), round=3, bias=-0.08, noise=0.1, nscale=3, frame=cv.fr(root, 0), folds=[(1.2, 0.9, 0.1, f.ph)])
    helm = cv.um([[hd(10.0, -5.4), hd(8.0, -11.4), hd(3.4, -14.2), hd(-3.6, -14.0), hd(-8.6, -11.4), hd(-11.2, -5), hd(-10.8, 3.4), hd(-7.4, 9.2), hd(-1, 10.8), hd(5.6, 11.6), hd(9.6, 8.4), hd(13.6, 2.6), hd(11.4, -1.0)]])
    cv.add(helm, A, round=8, contrast=1.2, bias=0.0, frame=f.HF, noise=0.05)
    cv.add(cv.um([[hd(11.4, -0.6), hd(13.8, 2.6), hd(9.8, 8.6), hd(5.6, 11.8), hd(3.6, 10.6), hd(8.2, 6.4), hd(10.4, 2.6)]]) & helm, [A[5], A[6]], line=False, round=2, bias=0.1, noise=0, cast=False)     # the snout's lit edge
    cv.add(cv.um([[hd(-3.4, -13.6), hd(2.4, -14.6), hd(2.6, -13.2), hd(-3.2, -12.2)]]), f.pal('trim'), round=1, bias=0.0, noise=0)                      # the crest's socket
    cv.add(cv.um([[hd(-11.4, -5.4), hd(10.8, -5.9), hd(10.8, -4.5), hd(-11.4, -4.0)]]) & helm, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    cv.add(cv.um([[hd(1.8, -3.9), hd(11.8, -4.3), hd(11.8, -3.4), hd(1.8, -3.0)], [hd(1.8, -0.6), hd(12.4, -0.6), hd(12.4, 0.3), hd(1.8, 0.3)]]) & helm, [f.pal('trim')[3]], line=False, cast=False)
    cv.add(cv.um([[hd(2.4, -3.2), hd(12.4, -3.6), hd(12.4, -0.6), hd(2.4, -0.4)]]) & helm, [(9, 6, 16)], line=False)                                  # the slit
    cv.add(cv.um([[hd(5.4, -2.7), hd(8.8, -2.9), hd(8.8, -1.3), hd(5.4, -1.2)]]) & helm, f.pal('glow'), line=False, emissive=True)
    for (x, y) in [(4.2, 3.0), (6.0, 2.8), (4.0, 5.4), (5.8, 5.2), (3.8, 7.6)]: cv.add(cv.um(circles=[(*hd(x, y), 0.75)]) & helm, [(12, 8, 20)], line=False)
    cv.add(band(helm, 0, 1, 2) & helm, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)

def hollow_shield(f):
    """a tall kite shield with an empty ring on its face"""
    m = shield_kite(f, pal='shield', size=1.2, emblem=False)
    cv = f.cv; c = f.g2; inner = ndi.binary_erosion(m, iterations=2)
    ring = cv.um(circles=[(c[0], c[1] - 3, 6.6)]) & ~cv.um(circles=[(c[0], c[1] - 3, 4.4)])
    cv.add(ring & inner, f.pal('trim'), line=False, round=2, bias=0.0, noise=0.04)
    cv.add(cv.um([[(c[0] - 0.8, c[1] + 5), (c[0] + 0.8, c[1] + 5), (c[0] + 0.5, c[1] + 17), (c[0] - 0.5, c[1] + 17)]]) & inner, [f.pal('trim')[2]], line=False)

AUBREY = dict(stance='shield', poses=stances.scaled(stances.SHIELD, 1.07), glow='glowviolet',
    pal=P(armor=HOLLOW, cloth='wine', trim=SILVER, skin='night', hair='hblack', steel='steel', leather='leather', suit='suit', shield=HOLLOW, glow='glowviolet'),
    cape=('cloak', P(pal='cloth', L=0.98, flow=0.82, teeth=15, seed=57)), hair='bald', body=('heavy', P(emblem='gem')), tail=(True, P(pal='cloth', L=0.9)),
    tabard=(True, P(pal='cloth', L=0.78, marks=False)), weapon=('sword', P(L=58, wide=2.9, glow=True, guard=7.5)),
    arms='plate', pauldron='spike', legs='greaves', face=P(eye='glow', glow=True), mid=[hollow_shield], headgear=[great_helm],
    build=P(bulk=1.14, shoulders=1.18, torso=30, thigh=24.6, shin=24.6, uarm=15.5, farm=14.5))

CAST = dict(quill=QUILL, thessaly=THESSALY, bram=BRAM, lume=LUME, aubrey=AUBREY)
