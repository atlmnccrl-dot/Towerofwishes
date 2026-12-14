# The Winter Abbey's units: Sister Anwen (bell-mace), Tolliver (longbow), Edda (ice staff),
# Brother Osk (a censer on a chain) and Lumi, a snow-fox spirit (not a humanoid: her own builder).
from kit import *
import stances

def P(**kw): return kw

BRONZE = ramp('#2a1608', '#4a280e', '#74431a', '#a0662a', '#c88c40', '#e8b866', '#fde6a0')
WOLF = ramp('#16172a', '#262842', '#3d405e', '#5c607e', '#8387a2', '#b2b6cc', '#dfe2ee')
ICE = ramp('#123a6a', '#1c5a94', '#2f86c0', '#5cb6e0', '#9adcf4', '#d8f6ff', '#ffffff')
HABIT = ramp('#170d10', '#2a171a', '#412424', '#5c3530', '#7a4a3c', '#9a654e', '#bb8768')
ROPE = ramp('#3a2a22', '#5c4434', '#806248', '#a6845e', '#c8a87a', '#e4cc9c')
HORN = ramp('#3a3040', '#5e5060', '#8a7a80', '#b8aaa0', '#dcd2c0', '#f6f0e0')

def hang(f, o, dx, dy):
    """a point of something that hangs from o: straight down while the body stands, laid along the body when it lies"""
    t = max(0.0, min(1.0, (abs(f.la) - 0.8) / 0.5))
    x, y = rot((dx, dy), f.la * t)
    return (o[0] + x, min(o[1] + y, -1.0))

# =====================================================================================
# Sister Anwen
# =====================================================================================
def w_bell(f, L=22):
    """a bronze hand-bell on a mace's haft, its mouth outward; the clapper is lit"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(L), 1.4, 1.3), f.pal('wood'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-8, 0), 2.0)]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.ulimb(wp(L - 4), wp(L - 0.5), 2.3, 2.3), f.pal('trim'), round=2, noise=0)
    cv.add(cv.um(circles=[(*wp(L + 17.4, 0), 2.3)]), f.pal('glow'), line=False, emissive=True)            # the clapper
    bell = cv.um([spline([wp(L, -3.0), wp(L + 3.5, -5.2), wp(L + 9, -6.4), wp(L + 13, -9.6), wp(L + 15.4, -10.6), wp(L + 16.2, 0), wp(L + 15.4, 10.6),
                          wp(L + 13, 9.6), wp(L + 9, 6.4), wp(L + 3.5, 5.2), wp(L, 3.0)], 5)])
    cv.add(bell, f.pal('bronze'), round=5, contrast=1.3, bias=-0.04, frame=f.WF, noise=0.05, tex=lambda uu, vv: -0.03 * vv)
    lip = cv.um([[wp(L + 13.2, -11), wp(L + 16.6, -11), wp(L + 16.6, 11), wp(L + 13.2, 11)]]) & bell
    cv.add(lip, f.pal('bronze'), line=False, round=2, bias=0.16, noise=0)
    cv.add(cv.um([[wp(L + 5.6, -7), wp(L + 6.8, -7), wp(L + 6.8, 7), wp(L + 5.6, 7)]]) & bell, [f.pal('bronze')[1]], line=False)
    f.points['tip'] = wp(L + 15, 0); f.reach = L + 18

def veil_back(f):
    """the veil's fall, down the back of the shoulders"""
    cv, hd, N, w = f.cv, f.hd, f.neck, f.w
    pts = [hd(-2, -12.6), hd(-9.6, -9.4), hd(-11.6, -2), hang(f, N, -12 + w * 3, 7), hang(f, N, -15 + w * 6 + 1.2 * f.sn(1.2), 21),
           hang(f, N, -12 + w * 6 + 1.2 * f.sn(2.0), 28), hang(f, N, -6 + w * 3, 25), hang(f, N, -3, 9), hd(-2, 4)]
    cv.add(cv.um([spline(pts, 5)]), f.pal('veil', True), round=6, bias=0.0, noise=0.02, frame=cv.fr(N, 0), folds=[(math.radians(8), 0.6, 0.07, f.ph)])

def veil_cap(f):
    """the wimple under the chin and the veil over the head, a dark band at the brow"""
    cv, hd, N = f.cv, f.hd, f.neck
    V = f.pal('veil')
    wim = cv.um([spline([hd(-3.2, 2.6), hd(0.6, 6.6), hd(4.4, 8.9), hd(7.2, 8.7), (N[0] + 6.4, N[1] + 2.4), (N[0] + 1, N[1] + 5), (N[0] - 6.6, N[1] + 3.6)], 5)])
    cv.add(wim, V, round=4, bias=-0.1, noise=0.02, frame=f.HF)
    cap = cv.um([spline([hd(7.6, -6.6), hd(5.2, -11.4), hd(-1.6, -13.2), hd(-8.6, -10.6), hd(-11.2, -3.4), hd(-10.8, 5), hd(-8.4, 10), (N[0] - 8, N[1] + 5),
                         (N[0] - 3.4, N[1] + 3), hd(-3.4, 3), hd(-2.6, -1.6), hd(0.2, -4.6), hd(3.4, -5.4), hd(6.2, -5.0)], 6)])
    cv.add(cap, V, round=8, contrast=0.8, bias=0.06, frame=f.HF, noise=0.02, soft=1.2)
    cv.add(band(cap, -1, 0, 3) & cap, V, line=False, bias=-0.2, noise=0.02)                                          # the fold at the back of the head
    cv.add(cv.um([[hd(7.9, -6.9), hd(3.2, -5.9), hd(0.2, -5.0), hd(-2.4, -2.0), hd(-3.4, 2.6), hd(-2.0, 2.8), hd(-1.2, -1.6), hd(1.0, -3.8), hd(3.6, -4.5), hd(7.9, -5.5)]]) & cap,
           f.pal('robe'), line=False, bias=0.1, noise=0)

def scapular(f):
    """the upper half of the scapular: a pale panel from the shoulders to the belt"""
    cv, tor = f.cv, f.tor; bk = f.bk; TL = f.TL
    m = cv.um([[tor(-1.5, -TL + 0.6), tor(6.4, -TL + 0.6), tor(8.6 * bk, -TL + 9), tor(8.0 * bk, -2.4), tor(0.5, -2.6), tor(-1.4, -14)]])
    cv.add(m, f.pal('cloth'), round=5, bias=-0.14, noise=0.06, frame=f.TF, cast=False)
    cv.add(m & ~ndi.binary_erosion(m, iterations=1) & ~band(m, 0, 1, 2) & ~band(m, 0, -1, 2), f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)
    cv.add(cv.um([[tor(3.8, -TL + 8.6), tor(6.4, -TL + 12), tor(3.8, -TL + 15.4), tor(1.2, -TL + 12)]]) & m, f.pal('glow'), line=False, emissive=True)

ANWEN = dict(stance='sword', glow='glowgold',
    pal=P(armor='navy', robe='navy', cloth='bone', veil='bone', trim='trim', skin='skin', hair='hbrown', steel='steel', leather='leather', suit='suit', sleeve='navy',
          boot='leather', wood='wood', bronze=BRONZE, fur='furtan', glow='glowgold', eye='hbrown'),
    hair='bald', body=('robe', {}), skirt=P(pal='robe'), tabard=(True, P(pal='cloth', L=1.02, point=False)),
    weapon=(w_bell, {}), collar=('fur', P(pal='fur', size=0.82)), arms='wide', pauldron=None, legs='feet', hand='bare',
    face=P(eye='eye'), belt=P(pouch=False, buckle=False), behind=[veil_back], mid=[scapular], headgear=[veil_cap],
    build=P(bulk=0.95, shoulders=0.95))

# =====================================================================================
# Tolliver
# =====================================================================================
def quiver(f):
    """a quiver slung across the back, three fletched shafts over the shoulder"""
    cv, tor = f.cv, f.tor; TL = f.TL
    a, b = tor(-4, 1), tor(-17, -15)
    d = math.atan2(b[1] - a[1], b[0] - a[0])
    for o in (-1.8, 0.1, 1.9):
        s0 = rot((0, o), d, b); s1 = rot((8.5 + 0.8 * o, o * 1.3), d, b)
        cv.add(cv.ulimb(s0, s1, 0.5, 0.5), f.pal('wood'), round=1, bias=0.2, noise=0, cast=False)
        cv.add(cv.um([[rot((-3.4, -1.5), d, s1), rot((1.2, 0), d, s1), rot((-3.4, 1.5), d, s1)]]), [(226, 228, 240), (250, 250, 255)], line=False, cast=False)
    cv.add(cv.ulimb(a, b, 3.0, 3.5), f.pal('leather'), round=3, bias=0.02, noise=0.07, frame=cv.fr(a, d))
    cv.add(cv.ulimb(rot((-2.6, 0), d, b), rot((-0.6, 0), d, b), 3.7, 3.7), f.pal('trim'), round=2, bias=-0.08, noise=0)

def wolf_hood(f):
    """a wolf's head worn as a hood: its muzzle juts over the brow, its ears stand, its fangs hang over the face"""
    cv, hd = f.cv, f.hd; W = f.pal('wolf')
    for (a, t, b) in [((-9.2, -10.6), (-11.4, -19.6), (-4.6, -13.4)), ((-3.6, -13.4), (-3.4, -21.4), (2.2, -13.4))]:
        ear = cv.um([[hd(*a), hd(*t), hd(*b)]])
        cv.add(ear, W, round=2, bias=-0.04, noise=0.1, nscale=2)
        cv.add(cv.um([[hd(a[0] + 1.6, a[1] - 0.6), hd(t[0] + 0.5, t[1] + 3.2), hd(b[0] - 1.4, b[1] - 0.4)]]) & ear, [W[1]], line=False)
    for (x, y) in [(9.2, -6.6), (11.8, -7.0)]:
        cv.add(cv.um([[hd(x - 0.8, y), hd(x + 0.8, y), hd(x, y + 2.9)]]), [(236, 232, 244)], line=False, cast=False)
    cap = cv.um([spline([hd(8.2, -6.2), hd(12.4, -7.0), hd(15.0, -8.4), hd(14.6, -10.4), hd(9.4, -12.2), hd(4, -13.8), hd(-3, -14.4), hd(-9.4, -11.8), hd(-12.6, -4.6),
                         hd(-12.4, 3.6), hd(-9.6, 8.6), hd(-5.6, 7.6), hd(-4.4, 2.4), hd(-3.2, -2), hd(0, -4.6), hd(4, -5.6)], 6)])
    cv.add(cap, W, round=6, contrast=1.1, bias=-0.02, frame=f.HF, noise=0.2, nscale=2.2, dither=0.07)
    cv.add(band(cap, 0, 1, 2) & cap, W, line=False, bias=-0.2, noise=0.1, nscale=2)
    cv.add(cv.um(circles=[(*hd(14.6, -8.9), 1.25 * f.hs)]), [(20, 14, 30)], line=False)                                              # the nose
    cv.add(cv.um([[hd(5.6, -10.8), hd(9.2, -10.0), hd(9.0, -8.9), hd(5.8, -9.7)]]) & cap, [(20, 14, 30)], line=False)                 # the empty eye

TOLLIVER = dict(stance='bow', glow='glowwhite',
    pal=P(armor='hide', cloth='navy', trim='trim', skin='skintan', hair='hbrown', steel='steel', leather='leather', suit='suit', legs='night', boot='leather',
          sleeve='navy', glove='leather', wood='wood', wolf=WOLF, glow='glowwhite', eye='iron'),
    cape=('cloak', P(pal='wolf', L=0.52, flow=0.3, teeth=6, shreds=False, seed=23)), hair='short', body=('leather', {}), flaps=P(pal='armor'),
    weapon=None, mid=[lambda f: bow_far(f, size=1.06, glow=True)], behind=[quiver], collar=('fur', P(pal='wolf', size=1.16, seed=13)), headgear=[wolf_hood],
    arms='sleeve', pauldron=None, legs='boots', kneepad=False, face=P(eye='eye', beard='hair'), belt=P(pouch=True),
    build=P(bulk=1.06, shoulders=1.06))

# =====================================================================================
# Edda
# =====================================================================================
def w_icestaff(f, L=48, down=44):
    """a pale staff headed by a cluster of ice crystals, each with a lit heart"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.2, 1.1), f.pal('wood'), round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 8, L - 6): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    base = wp(L - 1)
    for (a, ln, wd) in [(-1.15, 10, 2.3), (1.1, 10.5, 2.4), (-0.55, 15, 3.0), (0.6, 16, 3.2), (0.0, 22, 3.8)]:
        d = f.wa + a
        def q(x, y): return rot((x, y), d, base)
        m = cv.um([[q(0, -wd * 0.55), q(ln * 0.3, -wd), q(ln * 0.78, -wd * 0.75), q(ln, 0), q(ln * 0.78, wd * 0.75), q(ln * 0.3, wd), q(0, wd * 0.55)]])
        cv.add(m, f.pal('ice'), round=3, contrast=1.4, bias=0.02, frame=cv.fr(base, d), noise=0, tex=lambda uu, vv: -0.06 * vv)
        cv.add(cv.um([[q(ln * 0.18, -0.55), q(ln * 0.8, -0.5), q(ln * 0.93, 0), q(ln * 0.8, 0.5), q(ln * 0.18, 0.55)]]) & m, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[wp(L - 4, 0), wp(L - 1, -2.6), wp(L + 2, 0), wp(L - 1, 2.6)]]), f.pal('trim'), round=2, noise=0)
    f.points['tip'] = wp(L + 19, 0); f.reach = L + 21

def braid(f):
    """one thick braid down the back, tied near its end"""
    cv, hd, N, w = f.cv, f.hd, f.neck, f.w
    cs = [hd(-8.5, -1), hang(f, N, -12 + w * 2, 5), hang(f, N, -15 + w * 5 + 1.0 * f.sn(.6), 17), hang(f, N, -16 + w * 8 + 2.0 * f.sn(1.5), 29), hang(f, N, -14 + w * 11 + 3.0 * f.sn(2.4), 40)]
    C = spline(cs, 7, closed=False); n = len(C)
    for i, (x, y) in enumerate(C):
        t = i / (n - 1); r = 3.6 - 1.5 * t
        if i % 2 == 0: cv.add(cv.um(circles=[(x + (0.7 if (i // 2) % 2 else -0.7), y, r)]), f.pal('hair'), round=2, bias=-0.12 + 0.1 * ((i // 2) % 2), noise=0.04)
    tx, ty = C[-4]
    cv.add(cv.um(circles=[(tx, ty, 2.5)]), f.pal('cloth'), round=2, bias=0.0, noise=0)
    ex, ey = C[-1]
    cv.add(cv.um([[(ex - 2.4, ey - 2), (ex + 2.4, ey - 2), (ex + 1.6 + w * 2, ey + 5), (ex - 0.4 + w * 2, ey + 3.4), (ex - 2 + w * 2, ey + 5.6)]]), f.pal('hair'), round=2, bias=-0.08, noise=0.04)

def circlet(f):
    cv, hd = f.cv, f.hd
    cv.add(cv.um([ribbon([hd(8.6, -6.4), hd(3, -8.2), hd(-4, -8.6), hd(-10.4, -5.8)], [0.75, 0.75, 0.75, 0.75])]), f.pal('trim'), line=False, round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[hd(6.0, -7.2), hd(7.4, -8.9), hd(8.8, -7.0), hd(7.4, -5.4)]]), f.pal('glow'), line=False, emissive=True)

def belt_horn(f):
    """a small sounding horn hung at the hip"""
    cv, tor = f.cv, f.tor
    cs = [tor(-7.5, -3.4), tor(-6.6, 2.4), tor(-2.4, 6.4), tor(3.4, 6.6)]
    cv.add(cv.um([ribbon(cs, [2.7, 2.4, 1.7, 0.6])]), f.pal('horn'), round=3, bias=-0.04, noise=0.04)
    cv.add(cv.ulimb(tor(-8.6, -3.6), tor(-6.2, -3.2), 1.3, 1.3), f.pal('trim'), round=1, bias=0, noise=0)
    cv.add(cv.ulimb(tor(-5.0, 3.6), tor(-3.8, 5.0), 2.3, 2.1), f.pal('trim'), round=1, bias=-0.06, noise=0)

EDDA = dict(stance='staff', glow='cyan',
    pal=P(armor='teal', robe='teal', coat='navy', cloth='crimson', trim='trim', skin='skin', hair='hblond', steel='steel', leather='leather', suit='suit', sleeve='navy',
          boot='leather', wood=ramp('#2a2a3c', '#45455c', '#66667e', '#8c8ca2', '#b6b6c8'), ice=ICE, horn=HORN, fur='fur', glow='cyan', eye=ICE[2:]),
    hair='bob', body=('robe', {}), skirt=P(pal='robe', open_coat='coat'), weapon=(w_icestaff, {}), collar=('fur', P(pal='fur', size=1.08, seed=8)),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='eye'), belt=P(pouch=False),
    behind=[braid], mid=[belt_horn], headgear=[circlet], build=P(bulk=0.92, shoulders=0.92))

# =====================================================================================
# Brother Osk
# =====================================================================================
def w_censer(f, HL=10, CL=24):
    """a censer on a chain: a short haft in the hand, the chain's own angle from the pose (cang, degrees; 90 hangs down)"""
    cv, wp, w = f.cv, f.wp, f.w
    ca = math.radians(f.P.get('cang', 90))
    cv.add(cv.ulimb(wp(-5), wp(HL), 1.5, 1.4), f.pal('wood'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-6, 0), 1.9)]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.ulimb(wp(HL - 1), wp(HL + 0.6), 2.0, 2.0), f.pal('trim'), round=2, noise=0)
    a0 = wp(HL + 1)
    c = (a0[0] + math.cos(ca) * CL, a0[1] + math.sin(ca) * CL)
    c = (c[0], min(c[1], -6.0))                                                     # it rests on the ground, never under it
    mid = ((a0[0] + c[0]) / 2 - w * 1.5, (a0[1] + c[1]) / 2 + 1.5 * abs(math.cos(ca)))
    ch = spline([a0, mid, c], 9, closed=False)
    for i, (x, y) in enumerate(ch[:-2]):
        if i % 2 == 0: cv.add(cv.um(circles=[(x, y, 0.95)]), f.pal('steel'), round=1, bias=0.1, noise=0, cast=False)
    cd = math.atan2(c[1] - mid[1], c[0] - mid[0])
    def q(x, y): return rot((x, y), cd, c)
    # smoke: lit wisps that drift up and back from the bowl
    for i, (dx, dy, r, o) in enumerate([(-1.5, -8, 1.7, 0.0), (-3.5, -13.5, 1.3, 1.4), (-4.5, -19, 0.9, 2.6)]):
        cv.add(cv.um(circles=[(c[0] + dx - w * (3 + 3 * i) + 1.4 * f.sn(o), c[1] + dy + 0.8 * f.sn(o + 1), r)]), f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[q(-8.6, -1.3), q(-4.6, -3.8), q(-4.6, 3.8), q(-8.6, 1.3)]]), f.pal('bronze'), round=2, bias=0, noise=0)          # the cap
    ball = cv.um(circles=[(c[0], c[1], 6.2)])
    cv.add(ball, f.pal('bronze'), round=5, contrast=1.3, bias=-0.04, noise=0.05)
    cv.add(cv.um([[q(-1.0, -7), q(0.6, -7), q(0.6, 7), q(-1.0, 7)]]) & ball, [f.pal('bronze')[1]], line=False)
    cv.add(cv.um(circles=[(*q(3.0, -2.8), 1.3), (*q(3.0, 2.8), 1.3), (*q(-3.4, 0), 1.1)]) & ball, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[q(5.8, -1.4), q(9.4, 0), q(5.8, 1.4)]]), f.pal('bronze'), round=1, bias=0, noise=0)
    f.points['tip'] = c; f.reach = HL + CL + 6

def tonsure(f):
    """a shaved crown with a ring of hair below it"""
    cv, hd = f.cv, f.hd
    skull = cv.um([spline([hd(7.2, -6.8), hd(4.6, -10.8), hd(-2, -12.4), hd(-8.4, -9.8), hd(-10.6, -3), hd(-9.2, 4.6), hd(-6.2, 7.6), hd(-3.6, 5.6), hd(-3.2, 1), hd(-0.6, -3), hd(2.6, -4.6), hd(5.4, -4.4)], 6)])
    cv.add(skull, f.pal('skin'), round=7, contrast=0.9, bias=-0.06, frame=f.HF, noise=0.03)
    ring = cv.um([spline([hd(5.8, -6.6), hd(1, -7.8), hd(-5, -7.4), hd(-9.6, -5.2), hd(-11.4, -0.6), hd(-10.2, 4.2), hd(-7.8, 5.6), hd(-6.6, 2.2), hd(-5.8, -1.6), hd(-2.4, -3.8), hd(2.6, -4.4), hd(5.6, -4.3)], 6)])
    cv.add(ring, f.pal('hair'), round=4, contrast=1.1, bias=-0.06, frame=f.HF, noise=0.09, nscale=2.4)
    cv.add(cv.um(circles=[(*hd(-2.2, 0.6), 1.7 * f.hs)]), [f.pal('skin')[2]], line=False)                                          # the ear

def rope_ends(f):
    """the rope belt's knot and its two hanging ends"""
    cv, tor, w = f.cv, f.tor, f.w; bk = f.bk
    k0 = tor(5.6 * bk, -4.4)
    for (dx, ln, o) in [(-1.6, 15, 0.4), (1.4, 18, 1.6)]:
        cs = [k0, (k0[0] + dx + w * 1.5, k0[1] + ln * 0.5), (k0[0] + dx * 1.6 + w * 3 + 0.9 * f.sn(o), k0[1] + ln)]
        cv.add(cv.um([ribbon(cs, [1.1, 1.1, 1.1])]), f.pal('leather'), round=1, bias=0.02, noise=0)
        cv.add(cv.um(circles=[(cs[-1][0], cs[-1][1], 1.7)]), f.pal('leather'), round=1, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(k0[0], k0[1], 2.5)]), f.pal('leather'), round=2, bias=0.12, noise=0)

_FL = stances.scaled(stances.SWORD, 1.08)
FLAIL = dict(_FL,
    guard=dict(_FL['guard'], grip=(15, -38), wang=24, cang=96),
    wind=dict(_FL['wind'], cang=128),
    swing=dict(_FL['swing'], cang=-70),
    hit=dict(_FL['hit'], cang=24),
    back=dict(_FL['back'], cang=72),
    cast=dict(_FL['cast'], grip=(12, -64), wang=-60, cang=92),
    hurt=dict(_FL['hurt'], cang=118),
    dash=dict(_FL['dash'], cang=176),
    block=dict(_FL['block'], cang=94),
    kneel=dict(_FL['kneel'], cang=90),
    down=dict(_FL['down'], cang=6),
)

OSK = dict(stance='sword', poses=FLAIL, glow='glowviolet',
    pal=P(armor=HABIT, robe=HABIT, cloth=HABIT, trim='trim', skin='skintan', hair='hgrey', steel='steel', leather=ROPE, suit='suit', sleeve=HABIT, boot='hide',
          wood='wood', bronze=BRONZE, glow='glowviolet', eye='hbrown'),
    hair='bald', body=('robe', {}), skirt=P(pal='robe'), weapon=(w_censer, {}), collar=('hood', P(pal='robe')),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='eye', beard='hair'), belt=P(pouch=False, buckle=False),
    mid=[rope_ends], headgear=[tonsure], build=P(bulk=1.38, shoulders=1.32, torso=31, thigh=25, shin=25, uarm=15.6, farm=14.6, head=1.36))

# =====================================================================================
# Lumi, a snow-fox spirit: her own skeleton (a pelvis, a chest, a head, four paws, a brush)
# =====================================================================================
class _Fox:
    def __init__(s): s.points = {}

def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1e-6
    return (dx / d, dy / d), d

FOXF = ramp('#35325a', '#5a5788', '#8885b4', '#b6b4d8', '#dedcf2', '#f6f5ff', '#ffffff')
FOXD = ramp('#2a2848', '#48466e', '#6c6a96', '#9492ba', '#b8b6d6', '#d2d0e8')          # the far side
FOXSOCK = ramp('#141a36', '#1f2c56', '#2f4680', '#4a6caa', '#7a9cd0')                   # the dark of the lower legs

def fox(cv, spec, P, ph=0.0):
    """pose keys: hip (the pelvis), off (the chest), grip (the head's centre), head (its angle, degrees; negative looks up),
    fF, fF2 (near and far fore paws), fB, fB2 (hind paws), tail (the brush's tip, from its root), tcurl, ears (1 up, 0 flat),
    mouth (0 shut, 1 wide), flare (the tail flame), shut (eyes), smear ((0,..): a pounce's streaks; (1,..): the bite's arc)"""
    fx = _Fox(); F, FD, GL = FOXF, FOXD, R['cyan']
    w = P.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = P['hip'], P['off'], P['grip']
    ha = math.radians(P.get('head', 0)); ears = P.get('ears', 1.0); mouth = P.get('mouth', 0.0); flare = P.get('flare', 1.0)
    def hp(x, y): return rot((x, y), ha, G)
    ba = math.atan2(C[1] - H[1], C[0] - H[0]); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.14, nscale=2.6, dither=0.06)

    def paw(pw, la, rmp):
        a = (la - math.pi / 2) * 0.8
        def q(x, y): return rot((x, y), a, pw)
        cv.add(cv.um([spline([q(-2.3, -1.8), q(1.6, -2.3), q(4.4, 0.2), q(4.8, 2.1), q(-2.5, 2.1)], 4)]), rmp, round=2, bias=0.02, noise=0)

    def foreleg(pw, far):
        sh = bp(BL - (0 if far else 1.5), 3.4); rmp = FD if far else F
        pw = reach(sh, pw, 18.6)
        el = ik(sh, pw, 9.6, 9.4, 1)
        la = math.atan2(pw[1] - el[1], pw[0] - el[0])
        cv.add(cv.ulimb(sh, el, 4.6, 3.1), rmp, round=3, bias=-0.02, **FUR)
        cv.add(cv.ulimb(el, pw, 2.9, 2.3), rmp, round=3, bias=-0.02, noise=0.06)
        cv.add(cv.ulimb(((el[0] + pw[0]) / 2, (el[1] + pw[1]) / 2), pw, 2.5, 2.3), dark(FOXSOCK, 5, 0.8) if far else FOXSOCK, round=2, bias=0.05, noise=0)
        paw(pw, la, dark(FOXSOCK, 5, 0.8) if far else FOXSOCK)
        return pw

    def hindleg(pw, far):
        hj = bp(1.5 if far else -0.5, 3.4); rmp = FD if far else F
        u, d = _unit(pw, hj)
        t = max(0.0, min(1.0, (d - 18) / 7))
        dx, dy = (1 - t) * -0.32 + t * u[0], (1 - t) * -0.95 + t * u[1]; n = math.hypot(dx, dy) or 1
        hk = (pw[0] + dx / n * 8.4, pw[1] + dy / n * 8.4)
        hk = reach(hj, hk, 18.4); pw = reach(hk, pw, 8.6)
        kn = ik(hj, hk, 10, 9, -1)
        cv.add(cv.ulimb(hj, kn, 6.0, 3.8), rmp, round=4, bias=-0.02, **FUR)
        cv.add(cv.ulimb(kn, hk, 3.5, 2.4), rmp, round=3, bias=-0.02, noise=0.06)
        sock = dark(FOXSOCK, 5, 0.8) if far else FOXSOCK
        cv.add(cv.ulimb(hk, pw, 2.3, 2.2), sock, round=2, bias=0.05, noise=0)
        paw(pw, math.atan2(pw[1] - hk[1], pw[0] - hk[0]), sock)
        return pw

    # a pounce's streaks behind her (the swing frame)
    sm = P.get('smear')
    if sm and sm[0] == 0:
        for (o, ln, wd) in [(-6, 34, 1.5), (1, 44, 2.0), (7, 30, 1.3)]:
            a0 = bp(-4, o); a1 = bp(-4 - ln, o + 5)
            cv.add(cv.um([[rot((0, -wd), ba, a0), a1, rot((0, wd), ba, a0)]]), [tuple(int(c * 0.55) for c in GL[0])] + list(GL), line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)

    foreleg(P['fF2'], True); hindleg(P['fB2'], True)

    # the brush, and the pale flame at its tip
    tb = bp(-6.0, -2.6); tv = P.get('tail', (-26, -14)); tc = P.get('tcurl', 6.0)
    tip = (tb[0] + tv[0] + w * 6, tb[1] + tv[1] + 1.8 * sn(1.2))
    u, d = _unit(tb, tip); n = (-u[1], u[0])
    c1 = (tb[0] + (tip[0] - tb[0]) * 0.32 - n[0] * tc, tb[1] + (tip[1] - tb[1]) * 0.32 - n[1] * tc)
    c2 = (tb[0] + (tip[0] - tb[0]) * 0.70 - n[0] * tc * 0.5 + 1.2 * sn(0.4), tb[1] + (tip[1] - tb[1]) * 0.70 - n[1] * tc * 0.5 + 1.2 * sn(2.0))
    ue, _ = _unit(c2, tip); ne = (-ue[1], ue[0])
    for i, (o, ln, wd, so) in enumerate([(-3.0, 8, 2.4, 0.0), (3.0, 9, 2.6, 2.1), (0.0, 14, 3.4, 4.0)]):
        b0 = (tip[0] + ne[0] * o - ue[0] * 3, tip[1] + ne[1] * o - ue[1] * 3)
        ap = (b0[0] + ue[0] * ln * flare + 1.6 * sn(so) * flare, b0[1] + ue[1] * ln * flare - 3.2 * flare + 1.2 * sn(so + 1.3))
        md = ((b0[0] + ap[0]) / 2, (b0[1] + ap[1]) / 2)
        cv.add(cv.um([spline([(b0[0] + ne[0] * wd, b0[1] + ne[1] * wd), (md[0] + ne[0] * wd * 0.8, md[1] + ne[1] * wd * 0.8), ap, (md[0] - ne[0] * wd * 0.8, md[1] - ne[1] * wd * 0.8), (b0[0] - ne[0] * wd, b0[1] - ne[1] * wd)], 4)]),
               GL, line=False, emissive=True, round=3, bias=0.12, noise=0)
    rb = ribbon([tb, c1, c2, tip], [3.4, 7.4, 9.0, 7.6, 3.2], 7)
    tail = cv.um([jag(rb, 1.5, 11, every=2)])
    cv.add(tail, F, round=7, contrast=0.95, bias=-0.06, frame=cv.fr(tb, math.atan2(u[1], u[0])), noise=0.2, nscale=2.4, dither=0.07,
           folds=[(0.2, 0.55, 0.06, ph)])
    cv.add(tail & cv.um(circles=[(tip[0], tip[1], 7.5)]), [GL[1], GL[2]], line=False, bias=0.1, noise=0.12, nscale=2, dither=0.25)       # the tip takes the flame's colour

    # the body: haunch, barrel, chest ruff and neck as one shape
    nk0, nk1 = bp(BL + 0.5, -2.6), hp(-3.4, 2.6)
    ruff = [bp(BL + 3, -6), bp(BL + 8.6, -2), bp(BL + 9.6, 3.4), bp(BL + 7.6, 6.0), bp(BL + 8.0, 9.6), bp(BL + 4.4, 8.4), bp(BL + 2.6, 11.4), bp(BL - 0.4, 8.0), bp(BL - 4, 8.6), bp(BL - 5, 2)]
    body = cv.ulimb(H, C, 8.0, 8.8) | cv.um(circles=[(*bp(0.5, 0.6), 9.2)]) | cv.ulimb(nk0, nk1, 7.4, 5.4) | cv.um([ruff])
    cv.add(body, F, round=8, contrast=0.9, bias=-0.04, frame=cv.fr(H, ba), **FUR)
    cv.add(cv.um([ruff]) & ~cv.ulimb(H, C, 6.0, 6.8), F, line=False, round=3, bias=0.08, noise=0.2, nscale=2.0, dither=0.08, cast=False)
    marks = [ribbon([bp(BL - 5.4, -4.6), bp(BL - 1.6, -1.4), bp(BL - 4.4, 3.0)], [0.5, 1.15, 0.4]),
             ribbon([bp(4.6, -4.8), bp(0.4, -1.0), bp(3.6, 3.6)], [0.5, 1.2, 0.4]),
             [bp(BL * 0.42, -7.4), bp(BL * 0.42 + 1.6, -6.0), bp(BL * 0.42, -4.6), bp(BL * 0.42 - 1.6, -6.0)],
             [bp(BL * 0.62, -7.8), bp(BL * 0.62 + 1.4, -6.5), bp(BL * 0.62, -5.2), bp(BL * 0.62 - 1.4, -6.5)]]
    cv.add(cv.um(marks) & body, GL, line=False, emissive=True)

    pF = foreleg(P['fF'], False); hindleg(P['fB'], False)

    # the head
    ed = (-0.12 * ears - 0.94 * (1 - ears), -1.0 * ears - 0.34 * (1 - ears)); el = math.hypot(*ed); ed = (ed[0] / el, ed[1] / el); en = (-ed[1], ed[0])
    def ear(bx, by, rmp, inner):
        b0 = (bx, by); t = (bx + ed[0] * 10.5, by + ed[1] * 10.5)
        m = cv.um([[hp(b0[0] - en[0] * 2.9, b0[1] - en[1] * 2.9), hp(*t), hp(b0[0] + en[0] * 2.9, b0[1] + en[1] * 2.9)]])
        cv.add(m, rmp, round=2, bias=0.0, noise=0.06)
        if inner: cv.add(cv.um([[hp(b0[0] - en[0] * 1.3 + ed[0] * 1.5, b0[1] - en[1] * 1.3 + ed[1] * 1.5), hp(bx + ed[0] * 8.0, by + ed[1] * 8.0), hp(b0[0] + en[0] * 1.7 + ed[0] * 1.5, b0[1] + en[1] * 1.7 + ed[1] * 1.5)]]) & m, [FOXSOCK[2]], line=False)
    ear(0.4, -4.6, FD, False)
    jo = (2.6, 3.2); ja = mouth * 0.62
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(3.6, 2.4), hp(12.6, 2.0), jw(11.4, 3.0), jw(4, 3.6)]]), [(74, 28, 66), (120, 44, 84)], line=False, cast=False)
    cv.add(cv.um([spline([jw(2.4, 2.4), jw(8, 2.6), jw(11.8, 2.5), jw(11.4, 3.9), jw(6, 5.0), jw(2.2, 5.4)], 4)]), F, round=2, bias=-0.1, noise=0.04)
    if mouth > 0.4:
        cv.add(cv.um([[hp(10.2, 2.0), hp(11.6, 2.0), hp(10.9, 4.4)], [jw(9.2, 2.8), jw(10.4, 2.8), jw(9.8, 0.8)]]), [(255, 255, 255)], line=False, cast=False)
    cheek = [hp(1.6, 2.4), hp(3.6, 4.6), hp(1.6, 8.4), hp(-0.6, 6.4), hp(-2.6, 10.0), hp(-4.8, 6.2), hp(-7.8, 7.4), hp(-6.4, 1.4)]
    head = cv.um(circles=[(*hp(0, 0), 6.3)]) | cv.um([spline([hp(1.6, -5.2), hp(7.5, -2.8), hp(12.4, -0.9), hp(13.9, 0.7), hp(13.0, 2.3), hp(7, 3.1), hp(1.6, 4.6)], 5)]) | cv.um([cheek])
    cv.add(head, F, round=6, contrast=0.95, bias=0.0, frame=cv.fr(G, ha), noise=0.08, nscale=2.6)
    cv.add(cv.um([cheek]) & ~cv.um(circles=[(*hp(0, 0), 5.0)]), F, line=False, round=3, bias=0.1, noise=0.18, nscale=2.0, cast=False)
    cv.add(cv.um(circles=[(*hp(13.5, 0.8), 1.25)]), [(26, 18, 44)], line=False)                                                        # the nose
    ear(-2.6, -5.0, F, True)
    if P.get('shut', 0) > 0.5:
        cv.add(cv.um([[hp(3.0, -2.2), hp(6.4, -2.6), hp(6.4, -1.9), hp(3.0, -1.5)]]) & head, [(40, 30, 70)], line=False)
    else:
        cv.add(cv.um([[hp(2.8, -2.9), hp(6.2, -3.5), hp(6.8, -2.0), hp(3.4, -1.1)]]) & head, GL, line=False, emissive=True)
    cv.add(cv.um([[hp(0.2, -5.4), hp(1.5, -3.9), hp(0.2, -2.4), hp(-1.1, -3.9)], [hp(2.4, 0.5), hp(5.6, 0.0), hp(5.6, 0.8), hp(2.4, 1.3)]]) & head, GL, line=False, emissive=True)

    # the bite: a lit crescent that snaps shut in front of the muzzle
    if sm and sm[0] == 1:
        o = hp(9, 1.5); n = 14; outer, inner = [], []
        for i in range(n + 1):
            t = i / n; a = ha + math.radians(-80 + 160 * t); th = 0.05 + 0.5 * math.sin(math.pi * t) ** 1.5
            outer.append((o[0] + math.cos(a) * 12, o[1] + math.sin(a) * 12)); inner.append((o[0] + math.cos(a) * (12 - 6 * th), o[1] + math.sin(a) * (12 - 6 * th)))
        cv.add(cv.um([outer + inner[::-1]]), [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)], line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)

    cv.glowc = GLOWC['cyan']; cv.glowa = P.get('glow', 115)
    fx.points = dict(tip=hp(13.6, 1.0), hand=pF, head=G, chest=C, eye=hp(4.8, -2.3))
    return fx

def FP(**kw):
    d = dict(head=0, tcurl=6.0, ears=1.0, mouth=0.0, flare=1.0, sway=0.0, shut=0); d.update(kw); return d

LUMI_POSES = dict(
    guard=FP(hip=(-16, -21), off=(12, -22), grip=(26, -33), head=-4, fF=(15, -2.2), fF2=(10, -2.2), fB=(-19, -2.2), fB2=(-13, -2.2), tail=(-25, -17)),
    wind=FP(hip=(-21, -15), off=(5, -14), grip=(18, -21), head=8, fF=(15, -2.2), fF2=(11, -2.2), fB=(-21, -2.2), fB2=(-16, -2.2), tail=(-20, -27), tcurl=4, ears=0.55, mouth=0.25, flare=1.3, sway=0.6),
    swing=FP(hip=(-8, -31), off=(19, -38), grip=(34, -46), head=-8, fF=(39, -33), fF2=(35, -28), fB=(-24, -12), fB2=(-19, -9), tail=(-30, 6), tcurl=-3, ears=0.3, mouth=0.7, flare=1.7, sway=-0.6),
    hit=FP(hip=(3, -23), off=(31, -22), grip=(45, -27), head=16, fF=(40, -2.2), fF2=(36, -3), fB=(-13, -8), fB2=(-7, -5), tail=(-31, -9), tcurl=-2, ears=0.2, mouth=1.0, flare=1.9, sway=-1.2),
    back=FP(hip=(-7, -18), off=(21, -17), grip=(35, -26), head=2, fF=(26, -2.2), fF2=(21, -2.2), fB=(-11, -2.2), fB2=(-5, -2.2), tail=(-26, -13), ears=0.7, mouth=0.25, flare=1.2, sway=-0.4),
    cast=FP(hip=(-15, -17), off=(9, -25), grip=(17, -42), head=-64, fF=(13, -2.2), fF2=(9, -2.2), fB=(-13, -2.2), fB2=(-8, -2.2), tail=(-17, -34), tcurl=7, ears=0.45, mouth=0.75, flare=2.6, sway=0.5),
    hurt=FP(hip=(-21, -19), off=(5, -23), grip=(14, -36), head=-26, fF=(11, -2.2), fF2=(17, -8), fB=(-23, -2.2), fB2=(-18, -2.2), tail=(-22, 8), tcurl=-4, ears=0.0, mouth=0.55, flare=0.6, sway=1.2),
    dash=FP(hip=(-14, -21), off=(15, -21), grip=(31, -26), head=6, fF=(37, -9), fF2=(32, -6), fB=(-38, -8), fB2=(-33, -5), tail=(-33, -1), tcurl=-2, ears=0.15, mouth=0.2, flare=1.6, sway=-1.4),
    block=FP(hip=(-17, -14), off=(10, -13), grip=(23, -19), head=10, fF=(21, -2.2), fF2=(17, -2.2), fB=(-19, -2.2), fB2=(-14, -2.2), tail=(-23, -3), tcurl=5, ears=0.0, mouth=0.4, flare=0.8),
    kneel=FP(hip=(-15, -9.5), off=(10, -9.5), grip=(24, -9), head=14, fF=(27, -2.2), fF2=(23, -2.2), fB=(-7, -2.2), fB2=(-3, -2.2), tail=(-22, 4), tcurl=-3, ears=0.4, flare=0.5),
    down=FP(hip=(-14, -8), off=(12, -7.5), grip=(27, -6), head=18, fF=(25, -2.0), fF2=(21, -4.5), fB=(1, -2.0), fB2=(-3, -4.5), tail=(-26, 5.5), tcurl=-2, ears=0.0, flare=0.2, shut=1),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 1, 1.0),
)

def fox_portrait(spec, k, W, H):
    kk = k * 1.38
    cv = Cv(W, H); cv.ps = kk / 1.38
    g = LUMI_POSES['guard']; G = g['grip']
    cv.frame(W * 0.44 - G[0] * kk, H * 0.52 - G[1] * kk, kk)
    f = fox(cv, spec, dict(g, head=-2, glow=140), 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

LUMI = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=fox, poses=LUMI_POSES, portrait=fox_portrait, bob=0.6,
            body_box=dict(top=64, w=96, cx=8, cy=28))

CAST = dict(anwen=ANWEN, tolliver=TOLLIVER, edda=EDDA, osk=OSK, lumi=LUMI)
