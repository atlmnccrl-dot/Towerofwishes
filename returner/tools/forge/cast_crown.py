# The Black Crown (Chapter Nine): a hidden kingdom under the earth, ruled by one of the seven ancient rulers, who
# lived a thousand years by going underground and takes the ancient warriors who come back, to raise again the power
# of the old war. Black iron, tarnished gold, deep oxblood, cold torchlight.
#
# EVERY LOOK HERE IS A PROPOSAL awaiting the author's approval (names and roles come from the brief; the looks,
# colours, weapons and details are drawn here and are not canon).
#   crownless_knight       (enemy: the underground king's knight. Black iron plate, a closed helm ringed by a tarnished
#                           gold circlet whose points are all broken off (the empty crown), a cold light in the visor slit,
#                           a tattered oxblood tabard with the empty ring on it, a black heater shield, a plain sword)
#   crownless_executioner  (boss, a larger canvas: the executioner who hid the old rulers' crimes. Huge; a pointed
#                           oxblood-black hood over the whole head with two lit eye holes, grey bare arms, a long leather
#                           apron, chains across the chest and hanging from the wrists, a great square-ended blade)
#   king_malrec            (the region's final boss, a larger canvas: one of the seven original rulers, a thousand years
#                           old. Gaunt and tall, sallow skin, long white hair, black-and-gold robes over black plate arms,
#                           a high collar, a heavy black crown pointed in gold, a long black blade with a crowned guard;
#                           a faint sickly gold light about him)
#   vael                   (hero, Blade-like: the Oathbreaker, an imprisoned legendary knight. Scarred, dented plate, a
#                           torn grey cloak, broken shackles on both wrists with chain ends, long black hair, a longsword)
#   soren                  (hero, Vanguard-like: a royal executioner who deserted. Dark executioner's leathers, the hood
#                           down, a bare patch on the chest where the royal mark was torn off, a heavy bearded axe)
#   astrid                 (hero, Ranger-like: a monster hunter. A hunter's hood trimmed with fur, a fur mantle, a braid,
#                           a necklace of claws, a small horned skull at the belt, a quiver, a longbow)
# All six are original characters drawn from scratch here. Everything faces right, like the heroes (the game mirrors enemies).
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances
from stances import F

def P(**kw): return kw

# ---- shared helpers ------------------------------------------------------------------------------
def _l(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])
def _ps(cv): return getattr(cv, 'ps', 1.0)
def _it(cv, n=1): return max(1, int(round(n * _ps(cv))))

def path(cv, pts, r0, r1=None):
    r1 = r0 if r1 is None else r1; out = np.zeros((cv.H, cv.W), bool); n = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        out |= cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    return out

def solid(cv):
    A = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts:
        if not p.get('emissive'): A |= p['mask']
    return A

def visible(cv, rmp):
    vis = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts:
        m = p['mask'] if p.get('clip') is None else p['mask'] & p['clip']
        if p['ramp'] is rmp: vis |= m
        else: vis &= ~m
    return vis

def blotches(cv, o, sc, thr, seed):
    ps = _ps(cv); cx, cy = cv.T(o); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    return vnoise((xx - cx) / (sc * ps), (yy - cy) / (sc * ps), seed) + 0.5 * vnoise((xx - cx) / (sc * 0.4 * ps), (yy - cy) / (sc * 0.4 * ps), seed + 3) > thr

def lights_out(cv, c=(30, 26, 34)):
    for p in cv.parts:
        if p.get('emissive'): p['emissive'] = False; p['ramp'] = [c]

def hang(f, o, dx, dy):
    """a point of something that hangs from o: straight down while standing, laid along the body when it lies"""
    t = max(0.0, min(1.0, (abs(f.la) - 0.8) / 0.5))
    x, y = rot((dx, dy), f.la * t)
    return (o[0] + x, min(o[1] + y, -1.0))

def held(fn): fn.held = True; return fn

def scaled_build(k, **kw):
    b = dict(torso=28 * k, thigh=23 * k, shin=23 * k, uarm=14.5 * k, farm=13.5 * k); b.update(kw); return b

def chain(cv, pts, rmp, r=1.5, step=2.3):
    """a chain along a polyline: round links and edge-on links by turns"""
    out = np.zeros((cv.H, cv.W), bool); bars = np.zeros((cv.H, cv.W), bool)
    seg = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; k = 0
    for a, b in seg:
        d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(d / step)); an = _ang(a, b)
        for j in range(n):
            p = _l(a, b, j / n)
            if k % 2 == 0: out |= cv.um(circles=[(p[0], p[1], r)]) & ~cv.um(circles=[(p[0], p[1], r * 0.42)])
            else: bars |= cv.ulimb(rot((-r * 0.9, 0), an, p), rot((r * 0.9, 0), an, p), r * 0.42, r * 0.42)
            k += 1
    cv.add(out, rmp, round=2, bias=0.1, noise=0, cast=False)
    cv.add(bars, rmp, round=1, bias=0.2, noise=0, cast=False)

def builder(cv, spec, Pz, ph=0.0):
    """the kit's figure at the canvas' own scale (bosses use a larger k: more pixels, same line weight); dead: lights out"""
    cv.ps = cv.k / 1.38
    f = figure(cv, spec, Pz, ph)
    if Pz.get('dead', 0) > 0.5:
        lights_out(cv); cv.glowa = 0
    return f

def keep_bust(spec, k, W, H, hy=-41, kmul=1.0, cy=0.66):
    """the bust, keeping the 'mid' parts that dress the body (shields and weapons go); drawn lower for tall headgear"""
    sp = dict(spec); sp['weapon'] = None
    sp['mid'] = [fn for fn in spec.get('mid', []) if not getattr(fn, 'held', False)]
    Pz = dict(hip=(0, hy), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, hy + 21), wang=90, lead=None, off=(4, hy + 23), sway=0.25, bust=1, glow=140)
    kk = k * kmul; cv = Cv(W, H); cv.ps = kk / 1.38
    b = spec.get('build', {}); neck_y = hy - b.get('torso', 28)
    cv.frame(W * 0.46, H * cy - neck_y * kk, kk)
    f = (spec.get('builder') or figure)(cv, sp, Pz, 0.9)
    return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points.get('eye', f.points['head']))

def bust_low(hy, kmul, cy):
    return lambda spec, k, W, H: keep_bust(spec, k, W, H, hy, kmul, cy)

# ---- colours of the Black Crown --------------------------------------------------------------------
BIRON = ramp('#08080c', '#101016', '#191922', '#24242f', '#31313e', '#424252', '#5b5a6c', '#807e92')      # black iron
TGOLD = ramp('#241606', '#3e280c', '#5e4016', '#7e5a22', '#9c7632', '#b8944a', '#d4b672')                  # tarnished gold
OXB = ramp('#160407', '#28070c', '#3e0c13', '#57131b', '#701d24', '#8a2b2e', '#a5403c')                    # oxblood
DSTEEL = ramp('#14141e', '#262838', '#3e4256', '#5e6478', '#8a90a2', '#c0c4d0')                            # plain dark steel
HELMI = ramp('#0c0c12', '#181822', '#262632', '#363644', '#4a4a5a', '#646476', '#8a889c', '#b4b2c4')
BLEATHER = ramp('#0c090a', '#161012', '#21181a', '#2e2124', '#3d2c2e', '#4e3a3a')
COLDT = ramp('#8cc8e0', '#d2f0fa', '#ffffff'); COLDTC = (150, 210, 235)                                    # cold torchlight
SICKLY = ramp('#b8a832', '#e8de7a', '#fffbd0'); SICKLYC = (214, 200, 90)                                   # Malrec's light
EMBER = ramp('#d8442c', '#ff9a72', '#ffe6d8'); EMBERC = (236, 90, 64)

# =====================================================================================
# Crownless Knight
# =====================================================================================
def empty_ring(cv, c, s):
    """the emblem of the Crownless: a ring with five stumps where a crown's points were broken off"""
    m = cv.um(circles=[(c[0], c[1], 2.6 * s)]) & ~cv.um(circles=[(c[0], c[1], 1.6 * s)])
    for i, a in enumerate((-150, -115, -90, -65, -30)):
        a = math.radians(a); h = (1.3 if i % 2 else 1.0) * s
        p0 = (c[0] + math.cos(a) * 2.2 * s, c[1] + math.sin(a) * 2.2 * s); p1 = (c[0] + math.cos(a) * (2.6 * s + h), c[1] + math.sin(a) * (2.6 * s + h))
        m |= cv.ulimb(p0, p1, 0.5 * s, 0.4 * s)
    return m

def torn_tabard(f, L=1.0, seed=5, emblem=True):
    """a long front panel torn ragged at the hem, holed; the empty ring on it in old gold"""
    cv, tor, w, bk = f.cv, f.tor, f.w, f.bk
    f0, f1 = tor(0.5, -2.6), tor(8 * bk, -2.4)
    br = (f1[0] + 3.0 + w * 4 + 1.2 * f.sn(1.0), min(-1, f1[1] + 27 * L)); bl = (f0[0] - 2.4 + w * 3 + 1.2 * f.sn(1.6), min(-1, f0[1] + 25 * L))
    pts = [f0, f1, (f1[0] + 4.2 + w * 3 + 0.8 * f.sn(.4), min(-1, f1[1] + 12 * L)), br] + ragged(br, bl, 4, 6, seed, (0.1, -1))[1:] + [(f0[0] - 2.2, min(-1, f0[1] + 10 * L))]
    m = cv.um([pts]) & ~(blotches(cv, _l(f0, br, 0.7), 1.4, 0.58, seed + 9))
    PF = cv.fr(f0, _ang(f0, _l(bl, br, 0.5)) - math.pi / 2)
    cv.add(m, f.pal('cloth'), round=5, folds=[(0.15, 0.8, 0.12, f.ph + 1)], bias=-0.14, frame=PF, noise=0.1, nscale=2.5)
    inner = ndi.binary_erosion(m, iterations=_it(cv, 2))
    cv.add(band(m, 0, -1, _it(cv, 2)) & m, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.06)
    if emblem:
        c = rot((4.4 * bk, 8 * L), PF[1], f0)
        cv.add(empty_ring(cv, c, 1.0) & inner, f.pal('trim'), line=False, round=2, bias=0.0, noise=0)

def knight_helm(f):
    """a closed helm of black iron: a visor slit with a cold light, and raised on it a gold circlet whose points are all broken"""
    cv, hd, N = f.cv, f.hd, f.neck; A = HELMI; T = f.pal('trim'); dd = f.P.get('dead', 0) > 0.5
    helm = cv.um([spline([hd(8.6, -6.4), hd(6.2, -11.2), hd(0.4, -13.4), hd(-6.4, -12.6), hd(-10.4, -7.6), hd(-11.0, -0.6), hd(-9.6, 5.6), (N[0] - 8.4, N[1] + 2.6),
                          (N[0] + 2, N[1] + 4.4), hd(7.0, 8.6), hd(10.4, 4.6), hd(11.4, 0.4), hd(10.6, -3.4)], 6)])
    cv.add(helm, A, round=7, contrast=1.3, bias=0.0, frame=f.HF, noise=0.05, tex=lambda uu, vv: -0.015 * vv)
    cv.add(cv.um([[hd(-1.0, -13.8), hd(1.0, -13.8), hd(4.0, -4), hd(2.0, -4)]]) & helm, [A[6]], line=False)                         # the ridge, lit
    slit = cv.um([[hd(3.0, -3.0), hd(11.6, -2.4), hd(11.6, -1.0), hd(3.0, -1.4)]]) & helm
    cv.add(slit, [(6, 6, 10)], line=False)
    if not dd: cv.add(cv.um([[hd(6.4, -2.8), hd(10.2, -2.4), hd(10.2, -1.3), hd(6.4, -1.5)]]) & slit, f.pal('glow'), line=False, emissive=True)
    for (x, y) in [(8.4, 2.6), (10.0, 3.0), (7.8, 4.8), (9.4, 5.2), (8.6, 7.0)]:
        cv.add(cv.um(circles=[(*hd(x, y), 0.55)]) & helm, [(6, 6, 10)], line=False)
    cv.add(cv.um([[hd(-11.6, -6.2), hd(10.2, -5.4), hd(10.6, -4.0), hd(-11.6, -4.6)]]) & helm, T, line=False, round=2, bias=-0.06, noise=0.05)    # the brow band
    # the circlet, raised on the crown of the helm; its points broken to stumps
    band_ = cv.um([[hd(-9.4, -11.2), hd(7.4, -10.2), hd(7.6, -13.6), hd(-9.2, -14.8)]])
    stumps = []
    for (x, h, br) in [(-7.6, 1.3, 0.8), (-3.6, 1.8, -0.9), (0.4, 1.1, 0.6), (4.4, 1.6, -0.7)]:
        y0 = -14.6 + (x + 9.4) * 0.07
        stumps.append([hd(x - 1.3, y0 + 0.4), hd(x - 0.8, y0 - h), hd(x + br * 0.6, y0 - h + 0.9), hd(x + 0.7, y0 - h - 0.4), hd(x + 1.3, y0 + 0.4)])
    cm = band_ | cv.um(stumps)
    cv.add(cm, T, round=3, contrast=1.2, bias=0.0, noise=0.08, frame=f.HF)
    cv.add(cm & blotches(cv, f.hc, 1.4, 0.25, 41), [T[1]], line=False)                                                                   # tarnish
    for x in (-5.6, -1.6, 2.4):
        cv.add(cv.um(circles=[(*hd(x, -12.6 + (x + 9.4) * 0.07), 0.85)]) & band_, [(10, 8, 8)], line=False)                              # empty sockets

def knight_shield(f, size=1.0):
    """a heater shield of black iron, rimmed in tarnished gold, the empty ring on its face"""
    cv = f.cv; c = f.g2; z = size
    def sp(x, y): return (c[0] + x * z, c[1] + y * z)
    m = cv.um([spline([sp(-9.6, -12.5), sp(0, -13.6), sp(9.6, -12.5), sp(10.4, -2), sp(7.8, 7.4), sp(0, 16), sp(-7.8, 7.4), sp(-10.4, -2)], 6)])
    cv.add(m, f.pal('armor'), round=8, contrast=1.2, bias=-0.02, frame=cv.fr(c, 0), noise=0.06)
    inner = ndi.binary_erosion(m, iterations=_it(cv, 2))
    cv.add(m & ~inner, f.pal('trim'), line=True, round=2, bias=-0.08, noise=0.05)
    cv.add(empty_ring(cv, sp(0, -1.4), 1.9 * z) & inner, f.pal('trim'), line=False, round=2, bias=0.02, noise=0)
    cv.add(inner & blotches(cv, c, 1.6, 0.42, 5), [f.pal('armor')[1]], line=False)                                                         # dents
    return m
held(knight_shield)

def knight_mail(f):
    cv, tor, bk = f.cv, f.tor, f.bk
    cv.add(cv.um([[tor(-7.6 * bk, -4), tor(7.6 * bk, -4), tor(8.2 * bk, 1.4), tor(-8 * bk, 1.8)]]), f.pal('mail'), round=3, bias=-0.04, noise=0.35, nscale=1.1, dither=0.25)

_KS = stances.SHIELD
KNIGHT_POSES = dict(_KS,
    guard=dict(_KS['guard'], grip=(-12, -36), wang=-118, head=2),
    down=dict(_KS['down'], dead=1))

CROWNLESS_KNIGHT = dict(stance='shield', poses=KNIGHT_POSES, builder=builder, glowc=COLDTC, glowhex='#96d2eb',
    pal=P(armor=BIRON, cloth=OXB, trim=TGOLD, skin='skinpale', hair='hblack', steel=DSTEEL, leather=BLEATHER, suit=ramp('#08070a', '#100e12', '#18151a', '#211d24', '#2b262e'),
          mail=ramp('#0e0e14', '#1a1a22', '#2a2a34', '#3c3c48', '#54545e', '#70707a'), glove=BIRON, wood='wood', glow=COLDT, eye='hblack'),
    cape=('cloak', P(pal='cloth', L=0.62, flow=0.45, teeth=13, seed=37, shreds=True)), hair='bald', body=('plate', {}), flaps=P(pal='armor', L=0.9),
    weapon=('sword', P(L=40, wide=2.5, guard=5.5)), arms='plate', pauldron='lames', legs='greaves', face=P(eye='eye', skin='skin'), belt=P(pouch=False),
    mid=[knight_mail, lambda f: torn_tabard(f, L=1.0, seed=7), knight_shield], headgear=[knight_helm], portrait=bust_low(-41, 0.9, 0.72),
    build=P(bulk=1.04, shoulders=1.06, head=1.1),
    canvas=dict(W=540, H=390, ox=250, gy=335, k=1.38),
    render=dict(rimc=(170, 196, 226)), bg=((44, 22, 28), (14, 10, 14)), edge=(196, 160, 96))

# =====================================================================================
# Crownless Executioner (boss)
# =====================================================================================
GREYSKIN = ramp('#1c1a20', '#2e2a30', '#46403f', '#625a54', '#7e756a', '#9a907e')
HOODX = ramp('#0c0406', '#17070a', '#24090e', '#330d13', '#451219', '#5a1a20')

def exe_hood(f):
    """a hood over the whole head, drawn up to a point and back; two eye holes with a red light; its skirt on the shoulders"""
    cv, hd, N, w = f.cv, f.hd, f.neck, f.w; Hc = f.pal('hood'); dd = f.P.get('dead', 0) > 0.5
    skirt = [(N[0] - 15, N[1] + 2), hd(-11, 2), hd(4, 5), (N[0] + 13, N[1] + 2), (N[0] + 13, N[1] + 8), (N[0] + 3, N[1] + 11), (N[0] - 8, N[1] + 10), (N[0] - 17, N[1] + 8)]
    tipx, tipy = -20 + w * 3, -24 + 1.0 * f.sn(0.6)
    head = [hd(10.6, 8.0), hd(11.2, 2), hd(10.4, -4), hd(7.8, -10.4), hd(2, -14.6), hd(-6, -18), hd(tipx, tipy), hd(-14, -12), hd(-13, -3), hd(-11, 4), hd(-4, 9)]
    m = cv.um([spline(skirt, 5), spline(head, 6)])
    cv.add(m, Hc, round=7, bias=-0.2, frame=f.HF, noise=0.08, nscale=3, folds=[(math.radians(60), 0.6, 0.1, 0.4)])
    cv.add(cv.um([spline(skirt, 5)]) & band(m, 0, 1, _it(cv, 2)), [Hc[0]], line=False)
    inner = ndi.binary_erosion(m, iterations=_it(cv))
    for (x0, x1) in [(3.6, 7.0), (8.2, 10.4)]:
        hole = cv.um([spline([hd(x0, -3.4), hd(x1, -3.8), hd(x1 + 0.2, -0.8), hd(x0, -0.6)], 4)]) & inner
        cv.add(hole, [(4, 2, 3)], line=False)
        if not dd: cv.add(cv.um(circles=[(*hd((x0 + x1) / 2 + 0.3, -2.0), 0.95)]) & hole, f.pal('glow'), line=False, emissive=True)
    cv.add(path(cv, [hd(10.8, 2.4), hd(7, 3.2), hd(4, 2.0)], 0.4) & inner, [Hc[0]], line=False)                                  # a seam over the mouth
    cv.add(path(cv, [hd(2, -14), hd(-1, -6), hd(-3, 4)], 0.45) & inner, [Hc[0]], line=False)                                     # the back seam

def apron(f):
    """a long leather apron, front and stained"""
    cv, tor, w, bk = f.cv, f.tor, f.w, f.bk
    f0, f1 = tor(-2, -10), tor(9.4 * bk, -10)
    bot = (f1[0] + 2 + w * 4 + 1.0 * f.sn(1), min(-1, f1[1] + 40)); bot2 = (f0[0] + w * 3 + f.sn(2), min(-1, f0[1] + 38))
    pts = [f0, f1, (f1[0] + 3.6 + w * 2, min(-1, f1[1] + 16)), bot] + ragged(bot, bot2, 3, 2.4, 13, (0, -1))[1:]
    m = cv.um([pts]); PF = cv.fr(f0, _ang(f0, bot2) - math.pi / 2)
    cv.add(m, f.pal('apron'), round=6, bias=-0.1, frame=PF, noise=0.12, nscale=3, folds=[(0.1, 0.5, 0.1, f.ph)])
    cv.add(m & blotches(cv, _l(f0, bot, 0.6), 2.4, 0.36, 19), OXB[1:4], line=False, round=2, bias=-0.04, noise=0.1)              # old blood
    cv.add(cv.ulimb(tor(-7 * bk, -9), tor(9 * bk, -9.6), 1.5, 1.5), f.pal('leather'), round=2, bias=0.06, noise=0)

def exe_chains(f):
    """a chain across the chest from the near shoulder to the far hip, and one hanging from the belt"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk; C = f.pal('steel')
    chain(cv, [tor(-6 * bk, -TL + 3), tor(2, -TL + 11), tor(9 * bk, -14)], C, r=1.4)
    o = tor(-6 * bk, -6)
    chain(cv, [o, hang(f, o, -2 + f.w * 3, 9), hang(f, o, 1 + f.w * 6 + f.sn(1), 18), hang(f, o, 5 + f.w * 6, 22)], C, r=1.4)

def _wrist_chain(f, near):
    cv = f.cv; el, g = (f.elN, f.g1) if near else (f.elF, f.g2); C = f.pal('steel') if near else dark(f.pal('steel'), 6, 0.8)
    a = _ang(el, g); c = _l(el, g, 0.66)
    cuff = cv.ulimb(rot((-2.4, 0), a, c), rot((2.4, 0), a, c), 4.0 * f.bk, 4.0 * f.bk)
    cv.add(cuff, f.pal('armor') if near else dark(f.pal('armor'), 7, 0.8), round=3, bias=0.04, noise=0.05)
    o = rot((0, 3.4), a, c)
    chain(cv, [o, hang(f, o, f.w * 3 - 1, 7), hang(f, o, f.w * 6 + f.sn(2) - 3, 15)], C, r=1.3)

def exe_far_cuff(f): _wrist_chain(f, False)
def exe_near_cuff(f): _wrist_chain(f, True)

def exe_blade(f, L=74, wide=6.0):
    """the great executioner's sword: a long two-hand grip, a plain bar guard, a broad blade with a square, flared end and a hole near it"""
    cv, wp = f.cv, f.wp; S = f.pal('steel')
    cv.add(cv.ulimb(wp(-19), wp(3), 1.8, 1.8), f.pal('leather'), round=2, bias=0.08, noise=0.06)
    for x in range(-17, 2, 3): cv.add(cv.ulimb(wp(x), wp(x + 0.7), 2.1, 2.1), [f.pal('leather')[1]], line=False)
    cv.add(cv.um([chunk for chunk in [[wp(-23, -2.6), wp(-19.4, -2.8), wp(-19.4, 2.8), wp(-23, 2.6)]]]), f.pal('armor'), round=2, noise=0)
    cv.add(cv.um([[wp(2, -9), wp(5.4, -9), wp(5.4, 9), wp(2, 9)]]), f.pal('armor'), round=2, bias=0.04, noise=0.04)
    blade = cv.um([[wp(5, -wide), wp(L * 0.5, -wide * 1.02), wp(L - 2, -wide * 1.18), wp(L + 3, -wide * 1.25), wp(L + 3.4, wide * 1.1), wp(L * 0.5, wide), wp(5, wide)]])
    blade &= ~cv.um(circles=[(*wp(L - 6, -wide * 0.3), 1.8)])
    cv.add(blade, S, round=5, contrast=1.2, bias=-0.2, frame=f.WF, noise=0.08, nscale=3, tex=lambda uu, vv: -0.03 * vv)
    cv.add(band(blade, 0, -1, _it(cv)) & blade, [S[4]], line=False)
    cv.add(cv.um([[wp(9, -0.6), wp(L - 12, -0.6), wp(L - 12, 0.6), wp(9, 0.6)]]) & blade, [S[1]], line=False)                      # the fuller
    cv.add(blade & ~ndi.binary_erosion(blade, iterations=_it(cv, 3)) & cv.um([[wp(L * 0.4, -9), wp(L + 5, -9), wp(L + 5, 9), wp(L * 0.4, 9)]]) & blotches(cv, f.g1, 2.2, 0.12, 27), OXB[1:4], line=False, noise=0.08)
    f.points['tip'] = wp(L + 2, 0); f.reach = L + 4

_EH = stances.HEAVY
EXE_POSES = dict(_EH,
    guard=dict(_EH['guard'], lean=8, head=4, grip=(6, -44), wang=-128, lead=12),                    # the blade over his shoulder
    down=dict(_EH['down'], dead=1),
    smear_swing=(-170, -64, 0.8), smear_hit=(-105, 30, 1.1))

CROWNLESS_EXECUTIONER = dict(stance='heavy', poses=EXE_POSES, builder=builder, glowc=EMBERC, glowhex='#ec5a40', bob=0.6,
    pal=P(armor=BIRON, hood=HOODX, apron=ramp('#140c0a', '#22140f', '#321e16', '#45291d', '#5a3626', '#704630'), trim=TGOLD, skin=GREYSKIN, hair='hblack',
          steel=DSTEEL, leather=BLEATHER, suit=ramp('#08070a', '#100e12', '#18151a', '#211d24', '#2b262e'), legs=ramp('#0a0809', '#130f10', '#1d1718', '#282021', '#342a2a'),
          boot=BLEATHER, glove=BLEATHER, glow=EMBER, eye='hblack'),
    hair='bald', body=('leather', {}), flaps=P(pal='leather', L=1.1), weapon=(exe_blade, {}), weapon_front=False,
    arms='bare', pauldron='pad', hand='glove', legs='boots', kneepad=False, face=P(eye='eye', skin='skin'), belt=P(pouch=False),
    mid=[exe_far_cuff, apron, exe_chains], headgear=[exe_hood], front=[exe_near_cuff], portrait=bust_low(-41, 0.8, 0.74),
    build=P(torso=30, thigh=23, shin=23, uarm=15, farm=14, bulk=1.45, shoulders=1.42, head=1.12),
    canvas=dict(W=820, H=560, ox=360, gy=490, k=2.0),
    bg=((52, 18, 20), (16, 8, 10)), edge=(220, 96, 76))

# =====================================================================================
# King Malrec (the region's final boss)
# =====================================================================================
SALLOW = ramp('#2a2018', '#46362a', '#6a553c', '#8e7652', '#b09a6c', '#cebc8a')
OLDHAIR = ramp('#3a3844', '#5c5a66', '#86848e', '#b2b0b4', '#d8d6d2', '#f4f2ea')
BROBE = ramp('#07060a', '#0e0c12', '#16131b', '#1f1b25', '#2a2531', '#36303e')
GBRIGHT = ramp('#3a2408', '#62400e', '#8c6018', '#b48426', '#d4a83e', '#ecc868', '#fae6a4')

def king_cape(f):
    m = cloak(f, pal='cloth', L=1.12, flow=0.35, teeth=3, shreds=False, seed=13)
    w = _it(f.cv, 2)
    f.cv.add((band(m, -1, 1, w) | band(m, 0, 1, w)) & m, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.05)

def high_collar(f):
    """a stiff high collar of black and gold standing behind the head"""
    cv, N, w = f.cv, f.neck, f.w
    pts = [(N[0] + 4, N[1] + 3), (N[0] - 4, N[1] + 4), (N[0] - 12, N[1] - 2), (N[0] - 14, N[1] - 14), (N[0] - 9, N[1] - 22), (N[0] - 6, N[1] - 12), (N[0] - 2, N[1] - 4)]
    m = cv.um([spline(pts, 5)])
    cv.add(m, f.pal('cloth'), round=5, bias=-0.06, frame=cv.fr(N, 0), noise=0.05, folds=[(math.radians(70), 1.2, 0.12, 0)])
    cv.add(m & ~ndi.binary_erosion(m, iterations=_it(cv)), f.pal('trim'), line=True, round=2, bias=-0.06, noise=0.04)
    g = cv.um([spline([(N[0] - 7, N[1] - 1), (N[0] + 6, N[1] - 3), (N[0] + 9, N[1] + 2), (N[0] + 4, N[1] + 6), (N[0] - 6, N[1] + 5)], 5)])     # the gorget
    cv.add(g, f.pal('armor'), round=4, contrast=1.2, bias=0.0, frame=cv.fr(N, 0))
    cv.add(band(g, 0, 1, _it(cv)) & g, f.pal('trim'), line=False, bias=-0.04, noise=0)

def gaunt(f):
    """hollow cheeks and sunken eyes"""
    cv, hd = f.cv, f.hd; S = f.pal('skin')
    cv.add(cv.um([spline([hd(2.6, 1.0), hd(6.0, 1.6), hd(6.4, 4.2), hd(3.0, 5.4)], 4)]), [S[1], S[2]], line=False, dither=0.2, noise=0.1, round=2, bias=-0.1)
    cv.add(cv.um([[hd(3.6, -4.0), hd(8.0, -4.2), hd(7.8, -3.2), hd(3.8, -2.8)]]), [S[0]], line=False)
    cv.add(path(cv, [hd(6.6, 5.6), hd(6.0, 11), hd(4.6, 14.6)], 0.9, 0.3), f.pal('hair'), line=False)                       # a thin beard
    cv.add(path(cv, [hd(5.4, 6.4), hd(4.4, 10.6)], 0.6, 0.2), [f.pal('hair')[2]], line=False)

def black_crown(f):
    """a heavy crown of black iron: a deep band, five tall points tipped in gold, a sickly gold stone at the brow"""
    cv = f.cv; I = f.pal('armor'); T = f.pal('gold'); q = f.hd; dd = f.P.get('dead', 0) > 0.5
    if dd:                                              # fallen from his head, on the floor beside him
        o = (f.hc[0] + 26, -1.5); q = lambda x, y: rot((x * f.hs, (y + 6.5) * f.hs), 0.25, o)
    def top(x): return -12.6 + (8.4 - x) * 0.12
    pts = []
    for (x, h, hw) in [(6.8, 9.6, 1.9), (2.4, 7.0, 1.7), (-2.0, 8.2, 1.7), (-6.2, 6.6, 1.6), (-9.6, 5.0, 1.3)]:
        pts.append([q(x - hw, top(x) + 0.6), q(x, top(x) - h), q(x + hw, top(x) + 0.6)])
    m = cv.um(pts + [[q(9.0, -12.6), q(-11.0, -10.0), q(-11.2, -6.4), q(9.2, -8.6)]])
    cv.add(m, I, round=3, contrast=1.3, bias=0.06, noise=0.04, frame=f.HF)
    cv.add(cv.um([[q(9.1, -9.6), q(-11.2, -7.2), q(-11.2, -6.4), q(9.2, -8.6)], [q(9.0, -12.6), q(-11.0, -10.0), q(-11.0, -9.2), q(9.0, -11.8)]]) & m, T, line=False, noise=0)
    tips = [[q(x - hw * 0.32, top(x) - h * 0.8), q(x, top(x) - h), q(x + hw * 0.32, top(x) - h * 0.8)] for (x, h, hw) in [(6.8, 9.6, 1.9), (2.4, 7.0, 1.7), (-2.0, 8.2, 1.7), (-6.2, 6.6, 1.6), (-9.6, 5.0, 1.3)]]
    cv.add(cv.um(tips), T, line=False, round=2, bias=0.1, noise=0)
    gem = cv.um([[q(6.8, -12.0), q(8.0, -10.6), q(6.8, -9.2), q(5.6, -10.6)]])
    if dd: cv.add(gem, [T[1]], line=False)
    else: cv.add(gem, f.pal('glow'), line=False, emissive=True)

def malrec_blade(f, L=72):
    """a long, narrow black blade; a guard of three crowned points; an orb of gold for a pommel; a thin line of sickly light along it"""
    cv, wp = f.cv, f.wp; I = f.pal('armor'); T = f.pal('gold'); dd = f.P.get('dead', 0) > 0.5
    cv.add(cv.ulimb(wp(-11), wp(2), 1.4, 1.4), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-13.4, 0), 2.6)]), T, round=2, bias=0.06, noise=0)
    guard = cv.um([[wp(1.4, -7.4), wp(3.4, -4.2), wp(4.6, -6.4), wp(5.0, -2), wp(5.0, 2), wp(4.6, 6.4), wp(3.4, 4.2), wp(1.4, 7.4), wp(2.6, 0)]])
    cv.add(guard, T, round=2, bias=0.0, noise=0.04)
    blade = cv.um([spline([wp(4.6, -2.3), wp(L * 0.5, -2.2), wp(L * 0.88, -1.8), wp(L + 7, 0), wp(L * 0.88, 1.8), wp(L * 0.5, 2.2), wp(4.6, 2.3)], 5)]) | cv.um([[wp(4.6, -2.3), wp(4.6, 2.3), wp(9, 2.3), wp(9, -2.3)]])
    cv.add(blade, I, round=4, contrast=1.35, bias=0.02, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.07 * vv)
    line_ = cv.um([[wp(8, -0.45), wp(L * 0.92, -0.3), wp(L * 0.92, 0.3), wp(8, 0.45)]]) & blade
    if dd: cv.add(line_, [T[1]], line=False)
    else: cv.add(line_, f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 6, 0); f.reach = L + 7

def sickly_light(f):
    """motes of a sickly gold light that rise off him; in the cast, a ball of it in the open hand"""
    cv = f.cv; P0 = f.P
    if P0.get('dead', 0) > 0.5 or P0.get('bust'): return
    g = P0.get('glow', 115); amt = max(0.0, min(1.0, (g - 120) / 115.0))
    o = (f.hip[0] - 6, f.hip[1] - 6)
    n = 5 + int(6 * amt)
    for i in range(n):
        t = ((f.ph / (2 * math.pi)) + i / n) % 1.0
        x = o[0] - 18 + (i * 23 % 40) - 3 * math.sin(i * 2.1 + t * 6) + f.w * 5 * t
        y = o[1] + 30 - 70 * t; r = 0.9 * (1.0 - 0.5 * t) + 0.3 * amt
        cv.add(cv.um([[(x - r, y), (x, y - r * 1.7), (x + r, y), (x, y + r)]]), f.pal('glow'), line=False, emissive=True, cast=False, noise=0)
    if P0.get('orb') and amt > 0.2:
        c = (f.g2[0] + 3, f.g2[1] - 6); rr = 3.0 + 3.2 * amt
        cv.add(cv.um(circles=[(c[0], c[1], rr)]), [SICKLY[0], SICKLY[1], SICKLY[2], (255, 255, 255)], line=False, emissive=True, round=4, bias=0.12, noise=0.15, nscale=2)
        for i in range(4):
            a = f.ph + i * math.pi / 2; r1 = rr + 3 + 3 * amt
            p0 = (c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1); p1 = (c[0] + math.cos(a + 0.7) * (r1 + 3), c[1] + math.sin(a + 0.7) * (r1 + 3))
            cv.add(cv.um([ribbon([p0, _l(p0, p1, 0.5), p1], [0.3, 0.9, 0.2])]), SICKLY[:2], line=False, emissive=True, cast=False)

_MS = stances.scaled(stances.SWORD, 1.08)
MALREC_POSES = dict(_MS,
    guard=dict(hip=(0, -46), lean=4, footF=(15, F), footB=(-16, F), head=2, grip=(15, -44), wang=58, lead=None, off=(-4, -38), sway=0.0),     # upright, the blade's point low
    cast=dict(_MS['cast'], grip=(-4, -46), wang=60, off=(24, -74), head=-10, orb=1, bendF=-1),
    down=dict(_MS['down'], dead=1))

KING_MALREC = dict(stance='sword', poses=MALREC_POSES, builder=builder, glowc=SICKLYC, glowhex='#d6c85a', bob=0.5,
    pal=P(armor=BIRON, robe=BROBE, coat=OXB, cloth=BROBE, trim=TGOLD, gold=GBRIGHT, skin=SALLOW, hair=OLDHAIR, steel=DSTEEL, leather=BLEATHER,
          suit=BROBE, sleeve=BROBE, boot=BIRON, glove=BIRON, glow=SICKLY, eye=SICKLY),
    cape=(king_cape, {}), hair='bald', body=('robe', {}), skirt=P(pal='robe', open_coat='coat'),
    weapon=(malrec_blade, {}), arms='plate', pauldron='lames', legs='feet', collar=(high_collar, {}),
    face=P(eye='glow', glow=True, skin='skin', brow='hair'), belt=P(pouch=False), behind=[lambda f: kit.hair_back(f, 'long'), sickly_light], headgear=[lambda f: kit._cap(f), gaunt, black_crown],
    portrait=bust_low(-44, 0.84, 0.7),
    build=P(torso=31, thigh=25, shin=25, uarm=15.6, farm=14.6, bulk=0.86, shoulders=1.04, head=1.1),
    canvas=dict(W=760, H=540, ox=340, gy=470, k=1.8),
    render=dict(rimc=(226, 214, 150)), bg=((40, 32, 18), (12, 10, 8)), edge=(214, 190, 100))

# =====================================================================================
# Vael, the Oathbreaker (hero)
# =====================================================================================
SCARPLATE = ramp('#121420', '#1e2232', '#2e3448', '#434b62', '#5e6880', '#808aa0', '#a8b0c2', '#d0d6e2')
PRISON = ramp('#0e0f12', '#17191d', '#22252a', '#2f3238', '#3e4148', '#50535a', '#666970')
RUSTI = ramp('#1a1210', '#2c1e18', '#44301f', '#5e4428', '#7a5a34')

def scars(f):
    """the plate battered: dents, and old cuts scored across it"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk; A = f.pal('armor')
    vis = visible(cv, A)
    dents = vis & blotches(cv, f.neck, 1.7, 0.48, 11)
    cv.add(dents, [A[1]], line=False); cv.add(shift(dents, 1, 1) & vis & ~dents, [A[6]], line=False)
    cut = path(cv, [tor(-2, -TL + 7), tor(4 * bk, -TL + 13), tor(8.6 * bk, -TL + 16)], 0.6, 0.35) | path(cv, [tor(1, -16), tor(6 * bk, -12.6)], 0.5, 0.3)
    cv.add(cut & vis, [A[0]], line=False); cv.add(shift(cut, 0, 1) & vis & ~cut, [A[6]], line=False)
    cv.add(vis & blotches(cv, f.hip, 2.4, 0.42, 23), RUSTI, line=False, round=2, bias=-0.04, noise=0.12, cast=False)

def _shackle(f, near):
    cv = f.cv; el, g = (f.elN, f.g1) if near else (f.elF, f.g2)
    I = f.pal('iron') if near else dark(f.pal('iron'), 6, 0.78)
    a = _ang(el, g); c = _l(el, g, 0.6)
    cuff = cv.ulimb(rot((-2.8, 0), a, c), rot((2.8, 0), a, c), 4.8 * f.bk, 4.8 * f.bk)
    cv.add(cuff, I, round=3, contrast=1.3, bias=0.06, noise=0.03)
    cv.add(band(cuff, 0, -1, 1) & cuff, [I[4]], line=False)
    cv.add(cv.um(circles=[(*rot((0, -1.8), a, c), 0.6)]), [I[0]], line=False)
    o = rot((0.6, 3.6), a, c)
    p1 = hang(f, o, f.w * 2 - 0.4, 3.8); p2 = hang(f, o, f.w * 4 - 1 + 0.5 * f.sn(1), 7.4)
    chain(cv, [o, p1, p2], I, r=1.5, step=2.3)
    cv.add(cv.um([[(p2[0] - 1.2, p2[1] - 0.2), (p2[0] + 0.2, p2[1] + 2.4), (p2[0] + 1.2, p2[1] + 0.2)]]), I, line=False, noise=0)   # the broken last link

def far_shackle(f): _shackle(f, False)
def near_shackle(f): _shackle(f, True)

VAEL = dict(stance='sword', glow='glowwhite', builder=builder,
    pal=P(armor=SCARPLATE, cloth=PRISON, trim=ramp('#1e1a18', '#332c26', '#4e4438', '#6a5e4c', '#887a62', '#a69878'), skin='skin', hair=ramp('#0a090c', '#141216', '#1e1b20', '#2a262c', '#38333a', '#4a444c'), steel='steel',
          leather='leather', suit='suit', iron=ramp('#121216', '#24242a', '#3a3a42', '#56565e', '#78787e', '#a2a2a6'), glove=SCARPLATE, glow='glowwhite', eye='iron'),
    cape=('cloak', P(pal='cloth', L=0.82, flow=0.6, teeth=13, seed=53, shreds=True)), hair='long', body=('plate', {}), flaps=P(pal='cloth', L=1.05),
    weapon=('sword', P(L=62, wide=2.7, guard=7)), arms='plate', pauldron='round', legs='greaves',
    face=P(eye='eye', scar=True), belt=P(pouch=False), mid=[scars, far_shackle], front=[near_shackle], portrait=keep_bust,
    build=P(bulk=1.02, shoulders=1.04),
    bg=((40, 42, 56), (14, 14, 20)), edge=(196, 204, 228))

# =====================================================================================
# Soren (hero)
# =====================================================================================
EXLEATHER = ramp('#0a0809', '#141011', '#1f181a', '#2b2124', '#382b2e', '#47373a', '#5a4648')
TORNPATCH = ramp('#3a2c28', '#54423a', '#6e5a4c', '#887260', '#a08a74')

def torn_mark(f):
    """where the royal mark was sewn on his breast: a paler patch, its stitches torn, threads of gold left hanging"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk
    c = tor(4.4 * bk, -TL + 12)
    pts = jag([(c[0] - 4.2, c[1] - 4.6), (c[0] + 4.4, c[1] - 4.8), (c[0] + 5.0, c[1] + 0.4), (c[0] + 4.0, c[1] + 5.2), (c[0] - 4.0, c[1] + 4.8), (c[0] - 4.6, c[1] - 0.2)], 1.1, 29)
    m = cv.um([spline(pts, 3)]) & solid(cv)
    cv.add(m, TORNPATCH, line=False, round=3, bias=-0.06, noise=0.14, nscale=1.6, cast=False)
    cv.add(band(m, 0, -1, 1) & m, [TORNPATCH[0]], line=False)
    edge = m & ~ndi.binary_erosion(m, iterations=1)
    cv.add(edge & blotches(cv, c, 0.6, 0.15, 3), [(10, 8, 8)], line=False)                                                          # stitch holes
    T = f.pal('trim')
    for (x, y, dx, dy) in [(2.6, 4.4, 0.6, 2.6), (-2.8, 4.0, -0.4, 2.2), (3.8, -1.4, 1.8, 1.4)]:
        cv.add(path(cv, [(c[0] + x, c[1] + y), (c[0] + x + dx, c[1] + y + dy)], 0.28), [T[3]], line=False)

def bearded_axe(f, L=54):
    """a heavy war axe: a dark haft bound in iron, a broad bearded head, a short back spike"""
    cv, wp = f.cv, f.wp; S = f.pal('axe')
    cv.add(cv.ulimb(wp(-14), wp(L + 3), 1.6, 1.5), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0.06)
    cv.add(cv.ulimb(wp(-13), wp(-5), 1.9, 1.9), f.pal('leather'), round=2, bias=0.06, noise=0.06)
    for x0 in (-15, L - 10): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 2.1, 2.1), f.pal('iron'), round=2, bias=0.0, noise=0)
    head = cv.um([spline([wp(L - 8, 1.4), wp(L - 13, 6), wp(L - 15, 13), wp(L - 9, 19.6), wp(L + 2, 21), wp(L + 9, 17), wp(L + 6, 10), wp(L + 5, 1.4)], 5)])
    spike = cv.um([[wp(L - 6, -1.4), wp(L - 2, -9), wp(L + 3, -1.4)]])
    cv.add(spike, S, round=3, contrast=1.3, bias=-0.06, frame=f.WF, noise=0.04)
    cv.add(head, S, round=5, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.08)
    edge = head & ~ndi.binary_erosion(head, iterations=_it(cv, 2)) & cv.um([[wp(L - 20, 15), wp(L + 14, 15), wp(L + 14, 26), wp(L - 20, 26)], [wp(L + 3, 4), wp(L + 14, 4), wp(L + 14, 26), wp(L + 3, 26)]])
    cv.add(edge, [S[5]], line=False)
    cv.add(cv.um([[wp(L - 8, -2.2), wp(L + 4, -2.2), wp(L + 4, 2.2), wp(L - 8, 2.2)]]), f.pal('iron'), round=2, bias=0.0, noise=0)
    f.points['tip'] = wp(L + 2, 18); f.reach = L + 14

SOREN = dict(stance='heavy', glow='glowred', builder=builder,
    pal=P(armor=EXLEATHER, cloth=HOODX, axe=DSTEEL, trim=TGOLD, skin='skintan', hair='hbrown', steel='steel', leather=BLEATHER, suit='suit',
          legs=ramp('#0a0809', '#130f10', '#1d1718', '#282021', '#342a2a'), boot=BLEATHER, sleeve=ramp('#121216', '#1c1c22', '#28282f', '#35353e', '#44444e', '#56565f'), glove=BLEATHER,
          iron=ramp('#0e0e12', '#1c1c22', '#2e2e36', '#44444e', '#5e5e68', '#808088'), wood=ramp('#0e0a0a', '#1a1212', '#281c1a', '#382824', '#4a3630'), glow='glowred', eye='hbrown'),
    hair='bun', body=('leather', {}), flaps=P(pal='armor', L=1.25), weapon=(bearded_axe, {}), collar=('hood', P(pal='cloth')),
    arms='sleeve', pauldron='pad', legs='boots', kneepad=True, face=P(eye='eye', beard='hair'), belt=P(pouch=True),
    mid=[torn_mark], portrait=keep_bust, build=P(bulk=1.14, shoulders=1.14),
    canvas=dict(W=540, H=380, ox=250, gy=330, k=1.38),
    bg=((44, 28, 30), (16, 10, 12)), edge=(214, 110, 96))

# =====================================================================================
# Astrid (hero)
# =====================================================================================
HUNTHOOD = ramp('#12100c', '#1e1a14', '#2c261c', '#3c3426', '#4e4432', '#625640', '#7a6c52')
GREYFUR = ramp('#24222a', '#3a3640', '#56525a', '#76727a', '#9a969c', '#c2bec2', '#e4e0e0')
BONEC = ramp('#4a4234', '#6e6450', '#968a6e', '#bab090', '#dcd4b4', '#f4eedc')

def hunter_hood(f):
    """a hunter's hood over the head and neck, the face open; a rim of grey fur at its edge"""
    cv, hd, N = f.cv, f.hd, f.neck
    m = cv.um([spline([hd(8.0, -6.6), hd(5.6, -12.6), hd(-1, -14.8), hd(-9, -12.4), hd(-13.6, -6), hd(-17 + f.w * 2, -1 + 0.6 * f.sn(1)), hd(-12.6, 2), (N[0] - 10, N[1] + 5),
                       (N[0] - 2, N[1] + 6), hd(-1, 7), hd(1.2, 1), hd(2.8, -4), hd(6.2, -5.0)], 6)])
    cv.add(m, f.pal('hood'), round=7, bias=-0.06, frame=f.HF, noise=0.1, nscale=3, folds=[(math.radians(60), 0.45, 0.05, 0.4)])
    rim = jag([hd(8.6, -6.8), hd(6.4, -12.2), hd(2.6, -11.0), hd(4.6, -5.8), hd(2.4, -3.6), hd(1.6, 1.4), hd(-0.4, 7.6), hd(-2.4, 7.0), hd(-0.6, 1.0), hd(0.6, -4.6), hd(3.4, -6.6)], 0.9, 31)
    cv.add(cv.um([spline(rim, 3)]), f.pal('fur'), round=3, bias=-0.04, noise=0.22, nscale=1.6, dither=0.08)

def claw_necklace(f):
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk
    for i in range(6):
        t = i / 5; p = tor(-2.6 + t * 10.6 * bk, -TL + 3.4 + 4.4 * math.sin(math.pi * t))
        if i % 2 == 0: cv.add(cv.um([ribbon([(p[0] - 0.6, p[1]), (p[0] + 0.2, p[1] + 2.4), (p[0] + 1.4, p[1] + 3.4)], [0.9, 0.7, 0.15])]), BONEC, round=1, bias=0.06, noise=0, cast=False)
        else: cv.add(cv.um(circles=[(*p, 0.9)]), [(110, 40, 30), (150, 70, 46)], round=1, noise=0)

def skull_charm(f):
    """a small horned beast skull hung at the belt"""
    cv, tor, bk = f.cv, f.tor, f.bk
    o = tor(-5.8 * bk, -4.6); c = hang(f, o, 0.4, 5.6)
    cv.add(path(cv, [o, c], 0.3), [(40, 30, 24)], line=False, cast=False)
    m = cv.um([spline([(c[0] - 2.4, c[1] - 1.6), (c[0] + 2.2, c[1] - 1.8), (c[0] + 2.4, c[1] + 1.2), (c[0] + 0.8, c[1] + 4.2), (c[0] - 0.8, c[1] + 4.2), (c[0] - 2.4, c[1] + 1.2)], 4)])
    for s in (-1, 1): m |= cv.um([ribbon([(c[0] + 1.8 * s, c[1] - 1.4), (c[0] + 3.6 * s, c[1] - 3.2), (c[0] + 3.2 * s, c[1] - 5.2)], [0.8, 0.6, 0.15])])
    cv.add(m, BONEC, round=2, bias=0.04, noise=0.06)
    cv.add(cv.um(circles=[(c[0] - 1.0, c[1], 0.7), (c[0] + 1.0, c[1], 0.7)]), [(16, 12, 10)], line=False, cast=False)

def braid(f):
    """a red braid out from under the hood, down the back"""
    cv, N, w = f.cv, f.neck, f.w; Hr = f.pal('hair')
    o = (N[0] - 5, N[1] - 3); pts = [o]
    for i in range(1, 5): pts.append(hang(f, o, -2.5 * i + w * 2.5 * i + 0.8 * f.sn(i), 5.2 * i))
    for i in range(len(pts) - 1):
        cv.add(cv.ulimb(pts[i], pts[i + 1], 2.2 - 0.3 * i, 1.9 - 0.3 * i), Hr, round=2, bias=-0.04, noise=0.04)
    t = pts[-1]; cv.add(cv.um(circles=[(t[0], t[1] + 1, 1.0)]), f.pal('leather'), round=1, noise=0)

def hunt_quiver(f):
    cv, tor = f.cv, f.tor
    a, b = tor(-4, 1), tor(-16, -16); d = _ang(a, b)
    for o in (-1.8, 0.1, 1.9):
        s0 = rot((0, o), d, b); s1 = rot((8.5 + 0.8 * o, o * 1.3), d, b)
        cv.add(cv.ulimb(s0, s1, 0.5, 0.5), f.pal('wood'), round=1, bias=0.2, noise=0, cast=False)
        cv.add(cv.um([[rot((-3.4, -1.5), d, s1), rot((1.2, 0), d, s1), rot((-3.4, 1.5), d, s1)]]), [(150, 60, 44), (196, 96, 70)], line=False, cast=False)
    cv.add(cv.ulimb(a, b, 3.0, 3.5), f.pal('leather'), round=3, bias=0.02, noise=0.07, frame=cv.fr(a, d))
    cv.add(cv.ulimb(rot((-2.6, 0), d, b), rot((-0.6, 0), d, b), 3.8, 3.8), f.pal('fur'), round=2, bias=-0.04, noise=0.2, nscale=1.4)

ASTRID = dict(stance='bow', glow='glowgreen', builder=builder,
    pal=P(armor='hide', cloth=GREYFUR, hood=HUNTHOOD, fur=GREYFUR, trim='trim', skin='skin', hair='hred', steel='steel', leather='leather', suit='suit',
          legs=ramp('#0e0d0a', '#181612', '#24211a', '#312c22', '#3f392c'), boot='leather', sleeve=HUNTHOOD, glove='leather', wood='wood', glow='glowgreen', eye='moss'),
    cape=('cloak', P(pal='fur', L=0.5, flow=0.35, teeth=7, shreds=False, seed=61)), hair='bald', body=('leather', {}), flaps=P(pal='armor', L=0.95),
    weapon=None, mid=[lambda f: bow_far(f, size=1.06, glow=True), claw_necklace, skull_charm], behind=[braid, hunt_quiver], collar=('fur', P(pal='fur', size=1.08, seed=17)),
    headgear=[hunter_hood], arms='sleeve', pauldron=None, legs='boots', kneepad=False, face=P(eye='eye'), belt=P(pouch=True), portrait=keep_bust,
    build=P(bulk=0.92, shoulders=0.92),
    bg=((34, 40, 30), (12, 14, 10)), edge=(150, 210, 140))

CAST = dict(crownless_knight=CROWNLESS_KNIGHT, crownless_executioner=CROWNLESS_EXECUTIONER, king_malrec=KING_MALREC,
            vael=VAEL, soren=SOREN, astrid=ASTRID)
