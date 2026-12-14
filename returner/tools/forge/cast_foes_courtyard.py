# The Courtyard's foes: a moonlit castle yard, a red tree, the old royal guard turned to ash.
#   ashen_squire (a dead squire: sword and small shield) · banner_shade (a hollow shade under a torn war banner)
#   gatekeeper (a giant knight chained to the portcullis) · crimson_stag (grown from the red tree, antlers of branches)
# Everything faces right, like the heroes (the game mirrors enemies).
from kit import *
import kit, stances

def P(**kw): return kw

ASH = ramp('#141218', '#211e27', '#322e3a', '#48434f', '#625d69', '#838089', '#a9a6ac', '#d2cfd2')      # grey as ash
ASHSKIN = ramp('#15121a', '#221f29', '#34303c', '#48434f', '#5c5763', '#757079')
TARNISH = ramp('#1f1a1c', '#352c2c', '#50423c', '#6e5c4e', '#8f7a64', '#b09a80')                       # old gilt gone dull
DULLSTEEL = ramp('#1a1a26', '#2e2f40', '#4a4c5f', '#6f7284', '#9a9dac', '#c8cad4')
OLDRED = ramp('#1a070e', '#300d18', '#4c1424', '#6c1c30', '#8e2a3e', '#ae4452', '#cc6c70')             # the guard's colours, faded
SHADE = ramp('#08070d', '#100d18', '#1a1626', '#262036', '#352c48', '#473b5c', '#5e5074')
BONEDARK = ramp('#0d0a14', '#17131f', '#241e2e', '#342c40', '#463c54', '#5c5070')
VOID = (9, 6, 14)
RED = R['glowred']; REDC = GLOWC['glowred']

def dead(f): return f.P.get('dead', 0) > 0.5
def charge(Pz):
    """how far a cast has gathered: 0 (not casting) to 1 (the last, brightest frame)"""
    c = Pz.get('charge', 0)
    return 0.0 if c <= 0.05 else c * max(0.25, min(1.0, (Pz.get('glow', 200) - 130) / 105.0))

def crack(cv, pts, r0, r1):
    """a thin line through pts, r0 wide at its start and r1 at its end"""
    out = None
    for i in range(len(pts) - 1):
        t0, t1 = i / (len(pts) - 1), (i + 1) / (len(pts) - 1)
        m = cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1)
        out = m if out is None else (out | m)
    return out

def flecks(f, o, n, rise, back, rmp, emissive=False, seed=0, r=0.55):
    """ash (or sparks) that lifts off o and drifts up and back; it loops with the idle"""
    cv, w = f.cv, f.w
    for i in range(n):
        t = ((f.ph / (2 * math.pi)) + i / n + 0.13 * seed) % 1.0
        x = o[0] - back * t - 3.0 * math.sin(i * 2.4 + seed) + 1.5 * math.sin(t * 6.3 + i) + w * 4 * t
        y = o[1] - rise * t + 2.5 * math.cos(i * 1.7 + seed)
        rr = r * (1.0 - 0.5 * t)
        cv.add(cv.um([[(x - rr, y), (x, y - rr), (x + rr, y), (x, y + rr)]]), rmp, line=False, emissive=emissive, cast=False, noise=0)

# =====================================================================================
# Ashen Squire: a dead squire of the old guard, grey as ash; a kettle helm, a sword, a small shield
# =====================================================================================
def kettle_helm(f):
    """a wide-brimmed iron hat over a mail coif; the face under it is ash, one eye still lit"""
    cv, hd, N = f.cv, f.hd, f.neck; A = f.pal('armor'); dd = dead(f)
    coif = cv.um([spline([hd(3.4, -8), hd(-4, -10), hd(-9.6, -7), hd(-11.2, 0), hd(-9.6, 6), (N[0] - 9.5, N[1] + 4.5), (N[0] + 1, N[1] + 6.5), (N[0] + 8.5, N[1] + 3.5),
                          hd(6.6, 9.4), hd(2.4, 8.4), hd(-1.4, 4.4), hd(-0.6, -2), hd(1.6, -5.4)], 5)])
    cv.add(coif, f.pal('mail'), round=4, bias=-0.04, noise=0.3, nscale=1.3, dither=0.22, frame=f.HF)
    if not dd:                                       # a crack of ember down the cheek
        cv.add(crack(cv, [hd(3.0, 0.6), hd(4.6, 2.6), hd(3.8, 4.4), hd(5.6, 6.4)], 0.55, 0.3), RED, line=False, emissive=True)
    else:                                            # the eye is out
        cv.add(cv.um([[hd(4.2, -2.8), hd(8.0, -3.0), hd(8.0, -0.2), hd(4.2, 0.0)]]), [(12, 9, 16)], line=False)
    dome = cv.um([spline([hd(10.2, -6.6), hd(8.0, -11.6), hd(3.4, -15.0), hd(-2.6, -15.6), hd(-8.6, -12.6), hd(-11.6, -6.2), hd(-1, -5.2)], 6)])
    cv.add(dome, A, round=7, contrast=1.15, bias=-0.04, frame=f.HF, noise=0.1, nscale=3)
    cv.add(cv.um([[hd(-0.8, -15.9), hd(0.8, -15.9), hd(1.6, -6), hd(-0.2, -6)]]) & dome, [A[2]], line=False)                    # the seam of its two halves
    brim = cv.um([spline([hd(-16.4, -4.4), hd(-12, -7.6), hd(-2, -8.4), hd(9, -8.2), hd(15.6, -5.6), hd(16.0, -3.6), hd(8, -4.4), hd(-4, -4.4), hd(-14, -2.8)], 5)])
    cv.add(brim, A, round=3, contrast=1.2, bias=0.04, frame=f.HF, noise=0.08, nscale=3)
    cv.add(band(brim, 0, 1, 1) & brim, [A[1]], line=False)
    cv.add(cv.um(circles=[(*hd(x, -6.6), 0.62) for x in (-9, -3, 3, 9)]) & (dome | brim), [A[6]], line=False)                   # rivets
    if not dd:
        cv.add(crack(cv, [hd(5.4, -14.2), hd(4.2, -11.6), hd(6.0, -9.6)], 0.5, 0.3) & dome, RED, line=False, emissive=True)     # where the helm split

def squire_shield(f, size=1.0):
    """a small heater shield on the far arm: the guard's red chief worn off its face, the iron cracked"""
    cv = f.cv; c = f.g2; z = size
    def sp(x, y): return (c[0] + x * z, c[1] + y * z)
    m = cv.um([spline([sp(-9.4, -11.5), sp(0, -13), sp(9.4, -11.5), sp(10.2, -2), sp(7.6, 7), sp(0, 15), sp(-7.6, 7), sp(-10.2, -2)], 6)])
    SF = cv.fr(c, 0)
    cv.add(m, f.pal('shield'), round=8, contrast=1.1, bias=-0.1, frame=SF, noise=0.12, nscale=4)
    inner = ndi.binary_erosion(m, iterations=2)
    cx, cy = cv.T(c); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    worn = vnoise((xx - cx) / 3.0, (yy - cy) / 3.0, 21) > -0.16
    chief = cv.um([[sp(-12, -14), sp(12, -14), sp(12, -3.6), sp(-12, -2.6)]])
    cv.add(chief & inner & worn, f.pal('cloth'), line=False, round=3, bias=-0.02, noise=0.1, frame=SF)
    cv.add(cv.um([[sp(-1.1, -2), sp(1.1, -2), sp(0.9, 12), sp(-0.9, 12)]]) & inner & worn, f.pal('cloth'), line=False, bias=-0.06, noise=0.06)      # a pale stripe below it
    cv.add(m & ~inner, f.pal('steel'), line=True, round=2, bias=-0.12, noise=0.06)
    cv.add(cv.um(circles=[(*sp(0, -0.5), 3.1)]), f.pal('steel'), round=3, bias=0.0, noise=0.04)
    cv.add(cv.um(circles=[(*sp(x, y), 0.8) for (x, y) in [(-6.6, -8.6), (6.6, -8.6), (-5.6, 4.6), (5.6, 4.6)]]) & m, [f.pal('steel')[5]], line=False)
    if not dead(f):
        cm = crack(cv, [sp(-7.5, 1.5), sp(-3.4, 3.4), sp(-4.6, 6.6), sp(-0.6, 9.4), sp(0.4, 12.6)], 0.7, 0.35) | crack(cv, [sp(-3.4, 3.4), sp(1.4, 4.6), sp(4.6, 2.6)], 0.5, 0.3)
        cv.add(cm & inner, RED, line=False, emissive=True, noise=0)
    return m

def notched_sword(f, L=45, wide=2.5):
    """an arming sword gone grey, its edge chipped; the fuller still holds a line of ember"""
    kit.w_sword(f, L=L, wide=wide, guard=5.6)
    cv, wp = f.cv, f.wp
    for (x, y) in [(L * 0.42, -wide), (L * 0.7, wide * 0.9), (L * 0.84, -wide * 0.8)]:          # chips out of the edge
        for p in cv.parts[-2:]: p['mask'] = p['mask'] & ~cv.um(circles=[(*wp(x, y), 1.15)])
    if not dead(f):
        cv.add(cv.um([[wp(9, -0.45), wp(L * 0.62, -0.4), wp(L * 0.66, 0), wp(L * 0.62, 0.4), wp(9, 0.45)]]), RED, line=False, emissive=True, noise=0)

def ash_drift(f):
    """ash lifting off his back and shoulders"""
    if dead(f): return
    flecks(f, (f.neck[0] - 7, f.neck[1] + 2), 4, 26, 16, RED, emissive=True, seed=1)

def torn_tabard(f):
    """what is left of the guard's red tabard: a strip on the chest, a longer rag at the hip"""
    cv, tor, w, bk, TL = f.cv, f.tor, f.w, f.bk, f.TL; C = f.pal('cloth')
    up = cv.um([[tor(0.5, -TL + 3), tor(6.6 * bk, -TL + 4.4), tor(8.0 * bk, -11), tor(6.6 * bk, -6.4), tor(3.4, -8.6), tor(1.4, -5.6), tor(-0.6, -12)]])
    cv.add(up, C, round=4, bias=-0.14, noise=0.1, frame=f.TF, cast=False)
    a, b = tor(1.0, -3.6), tor(7.6 * bk, -3.2)
    pts = [a, b, (b[0] + 2.6 + w * 2, b[1] + 9)] + ragged((b[0] + 3 + w * 4 + 0.9 * f.sn(.6), b[1] + 19), (a[0] - 1 + w * 4 + 0.9 * f.sn(1.6), a[1] + 14), 3, 6.5, 37, (0, -1)) + [(a[0] - 1.6 + w * 2, a[1] + 7)]
    rag = cv.um([[(x, min(y, -1.0)) for (x, y) in pts]])
    cv.add(rag, C, round=4, bias=-0.16, noise=0.1, frame=cv.fr(a, 0), folds=[(0.15, 0.8, 0.1, f.ph + 1)])

_SQ = stances.scaled(stances.SHIELD, 0.93)
SQUIRE_POSES = dict(_SQ,
    guard=dict(_SQ['guard'], lean=12, head=4, grip=(-11, -31), wang=-104, off=(16, -33)),            # stooped: the dead do not stand straight
    cast=dict(_SQ['cast'], charge=1),
    block=dict(_SQ['block'], grip=(-12, -29), wang=158),
    kneel=dict(_SQ['kneel'], grip=(13, -41), wang=86, off=(2, -14)),
    down=dict(_SQ['down'], dead=1),
)

ASHEN_SQUIRE = dict(stance='shield', poses=SQUIRE_POSES, glow='glowred',
    pal=P(armor=ASH, cloth=OLDRED, trim=TARNISH, skin=ASHSKIN, hair='hgrey', steel=DULLSTEEL, leather='leather', suit='suit', shield=ASH, mail=dark(ASH, 8, 0.8),
          wood='wood', glow='glowred', eye='glowred'),
    hair='bald', body=('plate', {}), tail=(True, P(pal='cloth', L=0.7, seed=5)), weapon=(notched_sword, {}),
    arms='plate', pauldron='round', legs='greaves', face=P(eye='glow', glow=True), belt=P(pouch=False),
    behind=[ash_drift], mid=[torn_tabard, squire_shield], headgear=[kettle_helm],
    build=P(torso=26, thigh=21.4, shin=21.4, uarm=13.5, farm=12.6, head=1.24, bulk=0.94, shoulders=0.95))

# =====================================================================================
# Banner Shade: a hollow thing in a guard's hood, no feet under its robe, carrying a torn war banner
# =====================================================================================
def war_banner(f, L=86, down=38):
    """a long pole with a tattered banner. The pose says where the cloth flies: bang (degrees: 180 streams back,
    90 hangs), blen (how far it reaches), bdroop (how much its end sags)"""
    cv, wp, Pz, w, ph = f.cv, f.wp, f.P, f.w, f.ph
    lit = charge(Pz)
    a = math.radians(Pz.get('bang', 168)); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    bl = 46 * Pz.get('blen', 1.0); droop = Pz.get('bdroop', 8)
    A1, A0 = wp(L - 3), wp(L - 34)
    def cp(base, t, o=0.0, k=1.0):
        rip = 2.4 * t * math.sin(ph + o + t * 3.4)
        return (base[0] + d[0] * bl * t * k + n[0] * rip + w * 3 * t, min(-1.0, base[1] + d[1] * bl * t * k + n[1] * rip + droop * t * t))
    top = [cp(A1, t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    bot = [cp(A0, t, 1.2, 0.88) for t in (1.0, 0.72, 0.45, 0.2, 0)]
    inw = (-d[0], -d[1])
    edge = ragged(top[-1], bot[0], 4, 13, 7, inw)
    low = []
    for i in range(len(bot) - 1): low += ragged(bot[i], bot[i + 1], 2, 3.6, 11 + i, (-n[0] * 0.2 + 0, -1))[1:]
    cloth = cv.um([spline(top, 5, closed=False) + edge[1:] + low])
    h1 = cp(((A1[0] + A0[0]) / 2, (A1[1] + A0[1]) / 2), 0.80, 0.6); h2 = cp((A0[0] * 0.75 + A1[0] * 0.25, A0[1] * 0.75 + A1[1] * 0.25), 0.36, 0.9)
    cloth &= ~cv.um(circles=[(h1[0], h1[1], 2.2), (h2[0], h2[1], 1.5)])                               # holes
    CF = cv.fr(A1, a)
    cv.add(cloth, f.pal('cloth'), round=8, contrast=0.9, bias=-0.08, frame=CF, noise=0.12, nscale=6,
           folds=[(0.0, 0.33, 0.17, ph), (0.3, 0.17, 0.08, 1.0 + ph * 0.7)])
    stripe = cv.um([[cp(A1, 0.10), cp(A1, 0.16), cp(A0, 0.16, 1.2, 0.88), cp(A0, 0.10, 1.2, 0.88)]]) & cloth
    cv.add(stripe, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.06)
    # the mark on it: a ring and a spear through it, still lit
    c = cp(((A1[0] + A0[0]) / 2, (A1[1] + A0[1]) / 2), 0.52, 0.6, 0.94)
    u = (A0[0] - A1[0], A0[1] - A1[1]); ul = math.hypot(*u) or 1.0; u = (u[0] / ul, u[1] / ul)       # down the pole
    def sg(x, y): return (c[0] + d[0] * x + u[0] * y, c[1] + d[1] * x + u[1] * y)
    k = 1.0 + 0.35 * lit
    ring = cv.um(circles=[(c[0], c[1], 5.6 * k)]) & ~cv.um(circles=[(c[0], c[1], 3.5 * k)])
    mark = ring | cv.um([[sg(-0.9, -11.5 * k), sg(0, -13.5 * k), sg(0.9, -11.5 * k), sg(0.9, 10.5 * k), sg(-0.9, 10.5 * k)]])
    cv.add(mark & ndi.binary_erosion(cloth, iterations=1), RED, line=False, emissive=True, noise=0)
    if lit > 0.3:                                                                                     # the rally: its light stands out of the cloth
        rays = []
        for i in range(8):
            ra = i * math.pi / 4 + 0.4; r0, r1 = 8.5 * k, (12 + 9 * lit) * (1.0 if i % 2 == 0 else 0.7)
            rays.append([(c[0] + math.cos(ra - 0.09) * r0, c[1] + math.sin(ra - 0.09) * r0), (c[0] + math.cos(ra) * r1, c[1] + math.sin(ra) * r1), (c[0] + math.cos(ra + 0.09) * r0, c[1] + math.sin(ra + 0.09) * r0)])
        cv.add(cv.um(rays), RED, line=False, emissive=True, noise=0, cast=False)
    # the pole over the cloth's edge, and its head
    cv.add(cv.ulimb(wp(-down), wp(L), 1.25, 1.15), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down, -9, 9, L - 37, L - 2.6): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-down, -1.7), wp(-down - 5, 0), wp(-down, 1.7)]]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.um([[wp(L - 1, -5), wp(L + 1, -5), wp(L + 1, 5), wp(L - 1, 5)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    head = cv.um([spline([wp(L + 1, -1.4), wp(L + 6, -3.6), wp(L + 16, 0), wp(L + 6, 3.6), wp(L + 1, 1.4)], 5)])
    cv.add(head, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.05)
    f.points['tip'] = wp(L + 15, 0); f.reach = L + 14

def _shade_parts(f):
    cv, tor, hd, N, w, bk, TL, ph = f.cv, f.tor, f.hd, f.neck, f.w, f.bk, f.TL, f.ph
    S = f.pal('robe'); Sd = dark(S, 7, 0.78); hip = f.hip
    hem = f.P.get('hem', -7.0)
    return cv, tor, hd, N, w, bk, TL, ph, S, Sd, hip, hem

def shade_body(f):
    """the robe: shoulders and chest, then cloth that hangs to a torn hem above the ground; nothing under it"""
    cv, tor, hd, N, w, bk, TL, ph, S, Sd, hip, hem = _shade_parts(f)
    for i, (dx, ln, wd, o) in enumerate([(-11, 13, 2.8, 0.3), (-3, 10, 2.4, 1.7), (5, 11, 2.6, 3.0)]):          # wisps trailing where feet would be
        b0 = (hip[0] + dx - w * 3, hem - 5)
        tip = (b0[0] - 4 - w * 6 + 1.8 * f.sn(o), min(-0.8, hem + ln * 0.45 + 1.4 * f.sn(o + 1)))
        mid = ((b0[0] + tip[0]) / 2 + 1.2 * f.sn(o + 2), (b0[1] + tip[1]) / 2)
        cv.add(cv.um([ribbon([b0, mid, tip], [wd, wd * 0.7, 0.25])]), Sd, round=2, bias=-0.1, noise=0.05)
    a, b = tor(-7.4 * bk, -6), tor(7.6 * bk, -5)
    xb = hip[0] - 16 - w * 4; xf = hip[0] + 12 - w * 2
    skirt = [a, b, (b[0] + 3 + 0.5 * f.sn(.3), (b[1] + hem) / 2), (xf + 0.8 * f.sn(1.0), hem - 1)]
    skirt += ragged((xf + 0.8 * f.sn(1.0), hem - 1), (xb + 1.2 * f.sn(2.6), hem - 3), 5, 9, 3, (0.12, -1))[1:]
    skirt += [(a[0] - 5 - w * 2, (a[1] + hem) / 2)]
    upper = spline([tor(-6.5 * bk, -4), tor(-8.2 * bk, -14), tor(-7.8 * bk, -TL + 6), tor(-4, -TL), tor(3.6, -TL), tor(8.6 * bk, -TL + 5), tor(9.2 * bk, -TL + 13), tor(7.6 * bk, -5)], 6)
    m = cv.um([skirt, upper])
    cv.add(m, S, round=8, contrast=0.95, bias=-0.1, frame=cv.fr(hip, 0), noise=0.1, nscale=5, grad=(math.pi / 2, -0.07),
           folds=[(0.1, 0.5, 0.14, ph), (-0.15, 0.28, 0.08, 1 + ph)])
    # a tear in the chest: nothing inside but one ember
    tear = cv.um([[tor(2.4, -TL + 9.5), tor(6.4, -TL + 11.5), tor(5.6, -TL + 16), tor(7.4, -TL + 20), tor(3.4, -TL + 18), tor(1.0, -TL + 14)]]) & m
    cv.add(tear, [VOID], line=False)
    if not dead(f):
        e = tor(4.2, -TL + 14.2); r = 1.5 + 0.3 * f.sn(0.5) + 0.8 * charge(f.P)
        cv.add(cv.um([[(e[0] - r, e[1]), (e[0], e[1] - r * 1.3), (e[0] + r, e[1]), (e[0], e[1] + r * 1.3)]]) & tear, RED, line=False, emissive=True)
    return m

def shade_stole(f):
    """the guard's red stole, round the neck and down the front, torn short"""
    cv, tor, hd, N, w, bk, TL, ph, S, Sd, hip, hem = _shade_parts(f); C = f.pal('cloth')
    a, b = tor(5.2 * bk, -TL + 3), tor(8.9 * bk, -TL + 6)
    e0 = tor(8.4 * bk, -9); e1 = tor(5.0 * bk, -9.6)
    t0 = (e0[0] + 1.6 + w * 3 + 0.8 * f.sn(.5), e0[1] + 13); t1 = (e1[0] + 0.6 + w * 3 + 0.8 * f.sn(1.4), e1[1] + 11)
    pts = [a, b, e0] + ragged(t0, t1, 2, 4.0, 19, (0, -1)) + [e1]
    m = cv.um([pts])
    cv.add(m, C, round=3, bias=-0.12, noise=0.1, frame=f.TF, folds=[(0.1, 0.8, 0.08, ph)])
    cv.add(cv.um([[e0, e1, (e1[0] + 0.1, e1[1] + 1.5), (e0[0] + 0.1, e0[1] + 1.5)]]) & m, f.pal('trim'), line=False, bias=-0.1, noise=0.04)

def shade_hood(f):
    """a deep hood with no face in it: the dark, and one lit eye"""
    cv, tor, hd, N, w, bk, TL, ph, S, Sd, hip, hem = _shade_parts(f)
    tail = [hd(-10, -11), (hd(-18, -9)[0] + w * 3, hd(-18, -6)[1] + 1.0 * f.sn(.6)), (hd(-22.5, 1)[0] + w * 5, hd(-22.5, 1)[1] + 1.6 * f.sn(1.5))]
    cv.add(cv.um([ribbon(tail, [3.6, 2.6, 0.3])]), Sd, round=3, bias=-0.04, noise=0.05)
    m = cv.um([spline([hd(9.4, -6.2), hd(7.0, -11.6), hd(1, -14.2), hd(-6.4, -14.6), hd(-12.4, -11.6), hd(-12.2, -4), hd(-11.6, 1.6), (N[0] - 10.5, N[1] + 5.5), (N[0] - 2, N[1] + 8),
                       (N[0] + 7.5, N[1] + 5.5), hd(7.4, 9.0), hd(9.6, 3.4)], 6)])
    cv.add(m, S, round=7, contrast=1.05, bias=-0.04, frame=f.HF, noise=0.08, folds=[(math.radians(60), 0.7, 0.05, 0.4)])
    void = cv.um([spline([hd(9.2, -5.6), hd(10.0, -0.4), hd(8.6, 5.8), hd(4.6, 7.8), hd(1.6, 3.4), hd(2.0, -3.4), hd(5.4, -6.4)], 5)]) & ndi.binary_erosion(m, iterations=1)
    cv.add(void, [VOID], line=False)
    cv.add(band(void, -1, 0, 2) & void, [S[1]], line=False)                                           # the hood's own inside, catching a little light
    if not dead(f):
        cv.add(cv.um([[hd(4.6, -2.9), hd(8.6, -1.5), hd(8.5, -0.1), hd(4.9, -1.0)]]) & void, RED, line=False, emissive=True)
    cv.add(cv.um([[(N[0] + 1.5, N[1] + 3.6), (N[0] + 4.4, N[1] + 1.6), (N[0] + 7.2, N[1] + 3.8), (N[0] + 4.4, N[1] + 6.6)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)   # the clasp

def shade_heap(cv, spec, Pz, ph):
    """the shade is gone: an empty robe on the flagstones, the hood fallen in, the banner down across it"""
    fx = type('Heap', (), {})(); S = SHADE; Sd = dark(S, 7, 0.78); C = OLDRED
    # the pole and the cloth lie behind the heap
    a = math.radians(-3.5); g = (-30, -2.4)
    def wp(x, y=0): return (g[0] + math.cos(a) * x - math.sin(a) * y, g[1] + math.sin(a) * x + math.cos(a) * y)
    flag = [wp(52, -1), wp(60, -9.5), wp(70, -12), wp(80, -8.5), wp(84, -1.5)] + ragged(wp(84, 1.0), wp(52, 1.0), 5, 2.2, 7, (0, -1))
    fm = cv.um([[(x, min(y, -0.8)) for (x, y) in flag]])
    cv.add(fm, C, round=5, contrast=0.9, bias=-0.2, noise=0.12, nscale=5, folds=[(0.2, 0.5, 0.14, 0.6)])
    cv.add(cv.ulimb(wp(-6), wp(88), 1.25, 1.15), R['wood'], round=2, bias=0.1, linec=(14, 9, 22), noise=0)
    for x0 in (-6, 22, 50, 85): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), TARNISH, round=2, bias=-0.06, noise=0)
    head = cv.um([spline([wp(89, -1.4), wp(94, -3.6), wp(104, 0), wp(94, 3.6), wp(89, 1.4)], 5)])
    cv.add(head, DULLSTEEL, round=3, contrast=1.2, bias=-0.1, noise=0.05)
    heap = [(-34, -1.0), (-30, -5.5), (-22, -9.5), (-12, -12.5), (-2, -11), (6, -13.5), (14, -10.5), (20, -6.5), (25, -1.0)]
    hm = cv.um([spline(heap, 5, closed=False) + ragged((25, -1.0), (-34, -1.0), 6, 1.2, 5, (0, -1))[1:]])
    cv.add(hm, S, round=6, contrast=1.0, bias=-0.12, noise=0.12, nscale=4, folds=[(1.2, 0.55, 0.16, 0.3), (0.3, 0.3, 0.08, 1.0)])
    cv.add(cv.um([ribbon([(-30, -3), (-38, -2.4), (-45, -1.4)], [2.4, 1.6, 0.3]), ribbon([(22, -3), (29, -2.4), (34, -1.2)], [2.0, 1.4, 0.3])]), Sd, round=2, bias=-0.1, noise=0.04)
    st = cv.um([[(-8, -11.6), (-2, -10.6), (4, -4), (9, -1.0), (2, -1.0), (-4, -5)]])                  # the stole across it
    cv.add(st & hm, C, line=False, round=3, bias=-0.16, noise=0.1)
    hc = (15, -8.5)                                                                                    # the hood, fallen in on itself
    def hq(x, y): return (hc[0] + x, min(-0.8, hc[1] + y))
    hood = cv.um([spline([hq(-9, 3), hq(-8, -4.5), hq(-2, -8.5), hq(6, -7.5), hq(12, -3), hq(14.5, 3.5), hq(10, 7.5), hq(-4, 7.5)], 5)])
    cv.add(hood, S, round=5, contrast=1.05, bias=-0.06, noise=0.08, folds=[(0.9, 0.7, 0.12, 0.4)])
    cv.add(cv.um([spline([hq(4, -3.6), hq(10.6, -1.4), hq(12.6, 3.2), hq(8, 5.4), hq(3, 3.0)], 4)]) & ndi.binary_erosion(hood, iterations=1), [VOID], line=False)
    cv.glowc = REDC; cv.glowa = 0
    fx.points = dict(tip=wp(103, 0), hand=(-6, -4), head=hc, chest=(-6, -7), eye=(hc[0] + 8, hc[1] + 1))
    return fx

def shade(cv, spec, Pz, ph=0.0):
    if Pz.get('dead', 0) > 0.5 and not Pz.get('bust'): return shade_heap(cv, spec, Pz, ph)
    f = Fig(cv, spec, Pz, ph); bk = f.bk
    S = f.pal('robe'); Sd = dark(S, 7, 0.78)
    flecks(f, (f.neck[0] - 9, f.neck[1] + 4), 3, 24, 18, RED, emissive=True, seed=2)
    cv.add(cv.ulimb(f.shF, f.elF, 4.2 * bk, 3.8 * bk), Sd, round=4, noise=0.05)                         # the far sleeve
    cv.add(cv.ulimb(f.elF, f.g2, 3.9 * bk, 4.6 * bk), Sd, round=4, noise=0.05)
    shade_body(f)
    shade_stole(f)
    if not Pz.get('bust'): war_banner(f)
    kit.hand_far(f, 'bare')
    shade_hood(f)
    kit.arm_near(f, 'wide', None, 'bare')
    for (dx, dy) in [(-1.6, -2.6), (0.6, -3.2), (2.6, -2.6)]:                                           # thin fingers over the pole
        q = rot((dx, dy), f.wa, f.g1); cv.add(cv.ulimb(f.g1, q, 0.9, 0.6), f.pal('skin'), round=1, bias=0.0, noise=0)
    if Pz.get('smear'): kit.smear(f, Pz['smear'])
    cv.glowc = REDC; cv.glowa = Pz.get('glow', 115)
    f.points.setdefault('tip', f.g1); f.points['hand'] = f.g1; f.points['head'] = f.hc; f.points['chest'] = f.tor(2, -f.TL * 0.6); f.points['eye'] = f.hd(6.6, -1.4)
    return f

def SP(**kw):
    d = dict(footF=(8, -4), footB=(-8, -4), head=0, lead=14, sway=0.0, bang=168, blen=1.0, bdroop=8, hem=-7.0, charge=0, dead=0); d.update(kw); return d

SHADE_POSES = dict(
    guard=SP(hip=(0, -45), lean=6, head=3, grip=(12, -45), wang=-84, lead=14, bang=174, bdroop=6),
    wind=SP(hip=(-5, -45), lean=-8, head=5, grip=(-5, -59), wang=-126, lead=14, sway=0.9, bang=96, blen=0.9, bdroop=3, hem=-6.0),
    swing=SP(hip=(5, -43), lean=18, head=-2, grip=(6, -61), wang=-56, lead=15, sway=-0.6, bang=205, bdroop=0),
    hit=SP(hip=(11, -40), lean=32, head=-8, grip=(19, -45), wang=16, lead=17, sway=-1.3, bang=252, blen=1.05, bdroop=0, hem=-5.0),
    back=SP(hip=(6, -42), lean=20, head=-3, grip=(10, -46), wang=-18, lead=16, sway=-0.4, bang=205, bdroop=4),
    cast=SP(hip=(-2, -48), lean=-4, head=-12, grip=(7, -63), wang=-90, lead=17, sway=0.5, bang=180, blen=1.16, bdroop=3, hem=-10.0, charge=1),
    hurt=SP(hip=(-9, -43), lean=-16, head=14, grip=(-8, -50), wang=-106, lead=13, sway=1.4, bang=14, blen=0.9, bdroop=6),
    dash=SP(hip=(8, -38), lean=34, head=-14, grip=(0, -40), wang=-12, lead=20, sway=-1.6, bang=128, blen=0.95, bdroop=0, hem=-9.0),
    block=SP(hip=(-3, -42), lean=6, head=4, grip=(15, -42), wang=-88, lead=24, sway=0.2, bang=160, bdroop=12),
    kneel=SP(hip=(-5, -30), lean=22, head=24, grip=(13, -38), wang=-80, lead=12, sway=0.3, bang=150, blen=0.9, bdroop=14, hem=-1.5),
    down=SP(hip=(-8, -8), lean=-82, head=-6, grip=(-2, -4), wang=4, lead=None, off=(-30, -4), dead=1),
    smear_swing=(-150, -56, 0.7), smear_hit=(-100, 16, 1.0),
)

BANNER_SHADE = dict(stance='pole', poses=SHADE_POSES, builder=shade, glow='glowred', bob=1.5,
    pal=P(robe=SHADE, sleeve=SHADE, armor=SHADE, cloth=OLDRED, trim=TARNISH, skin=BONEDARK, steel=DULLSTEEL, wood='wood', leather='leather', suit='suit', glow='glowred'),
    build=P(bulk=0.96, shoulders=0.98))

# =====================================================================================
# chains (the Gatekeeper's)
# =====================================================================================
def hang_path(a, L, w=0.0, ang=90, ground=-1.8, trail=-1, n=9):
    """where a chain of length L goes from a: off along ang (degrees; 90 is down), bending to the ground's pull,
    swung by w; what reaches the ground lies along it"""
    pts = [a]; x, y = a; st = L / n; d = math.radians(ang)
    for i in range(n):
        d += (math.pi / 2 - d) * 0.22
        x += math.cos(d) * st + w * st * 0.3; y += math.sin(d) * st
        if y > ground: y = ground; x += trail * st * 0.7
        pts.append((x, y))
    return pts

def chain(cv, pts, r, rmp, bias=0.0):
    """links along a path: rings seen flat and links seen edge-on, by turns"""
    C = spline(pts, 6, closed=False); out = []; acc = 0.0; step = r * 1.75; last = C[0]; nxt = 0.0
    for q in C[1:]:
        seg = math.hypot(q[0] - last[0], q[1] - last[1])
        while acc + seg >= nxt and seg > 1e-6:
            t = (nxt - acc) / seg; out.append((last[0] + (q[0] - last[0]) * t, last[1] + (q[1] - last[1]) * t)); nxt += step
        acc += seg; last = q
    rings = np.zeros((cv.H, cv.W), bool); edges = np.zeros((cv.H, cv.W), bool)
    for i, c in enumerate(out):
        if i % 2 == 0: rings |= cv.um(circles=[(c[0], c[1], r)]) & ~cv.um(circles=[(c[0], c[1], r * 0.42)])
        else:
            a = out[i - 1]; b = out[i + 1] if i + 1 < len(out) else c
            d = math.atan2(b[1] - a[1], b[0] - a[0]); e = (math.cos(d) * r * 1.05, math.sin(d) * r * 1.05)
            edges |= cv.ulimb((c[0] - e[0], c[1] - e[1]), (c[0] + e[0], c[1] + e[1]), r * 0.5, r * 0.5)
    cv.add(edges, rmp, round=1, bias=bias - 0.06, noise=0)
    cv.add(rings, rmp, round=2, bias=bias + 0.06, noise=0)
    return out[-1] if out else pts[-1]

# =====================================================================================
# The Gatekeeper: a giant knight chained to the portcullis; he tore a slab of it loose and carries it
# =====================================================================================
GATEIRON = ramp('#0c0c13', '#151621', '#212331', '#313445', '#45495c', '#5f6478', '#83889a', '#b2b6c3')
RUSTIRON = ramp('#0e0c10', '#1a1518', '#2a2022', '#3d2e2c', '#544038', '#6e5646', '#8c7058', '#ad9070')
GOLD = R['glowgold']; GOLDC = GLOWC['glowgold']
GK_Z = 1.5

def gate_helm(f):
    """a great helm built like a gatehouse: battlements on its crown, a little portcullis for a visor, light behind the bars"""
    cv, hd, N = f.cv, f.hd, f.neck; A = f.pal('armor'); T = f.pal('trim')
    for x0 in (-9.6, -4.6, 0.4, 5.4):                                                                    # the merlons
        cv.add(cv.um([[hd(x0, -20.4), hd(x0 + 3.2, -20.4), hd(x0 + 3.2, -15), hd(x0, -15)]]), A, round=2, bias=0.02, noise=0.06)
    m = cv.um([spline([hd(11.4, -7), hd(10.4, -14.6), hd(5, -17.4), hd(-5, -17.4), hd(-11.6, -14.2), hd(-13.0, -4), hd(-12.0, 6), hd(-8.6, 11.4), hd(3, 12.8), hd(10.4, 11.4), hd(13.2, 5.4), hd(12.8, -1)], 6)])
    cv.add(m, A, round=9, contrast=1.15, bias=-0.06, frame=f.HF, noise=0.08, nscale=3)
    cv.add(cv.um([[hd(-13.4, -16.4), hd(12, -16.6), hd(12, -14.4), hd(-13.4, -14.2)]]) & m, T, line=False, round=2, bias=-0.1, noise=0.04)
    cv.add(cv.um([[hd(-13.4, -7.4), hd(13.4, -7.8), hd(13.4, -5.8), hd(-13.4, -5.4)]]) & m, T, line=False, round=2, bias=-0.12, noise=0.04)
    cv.add(cv.um([[hd(-13.4, 5.0), hd(13.6, 4.6), hd(13.6, 6.4), hd(-13.4, 6.8)]]) & m, T, line=False, round=2, bias=-0.16, noise=0.04)
    slot = cv.um([[hd(1.6, -5.0), hd(13.6, -5.2), hd(13.8, 4.0), hd(1.6, 4.2)]]) & m
    cv.add(slot, [(10, 7, 12)], line=False)
    if not dead(f): cv.add(cv.um([[hd(2.6, -4.2), hd(13.6, -4.4), hd(13.6, 3.2), hd(2.6, 3.4)]]) & slot, GOLD, line=False, emissive=True, noise=0)
    bars = [[hd(x, -5.4), hd(x + 1.3, -5.4), hd(x + 1.3, 4.4), hd(x, 4.4)] for x in (4.0, 6.9, 9.8, 12.3)] + [[hd(1.6, -1.0), hd(14, -1.2), hd(14, 0.2), hd(1.6, 0.4)]]
    cv.add(cv.um(bars) & slot, [A[2]], line=False)
    cv.add(cv.um(circles=[(*hd(x, y), 0.7) for x in (-9.5, -4.5) for y in (-11, 0, 9)]) & m, [A[6]], line=False)
    for x in (4.6, 7.2, 9.8): cv.add(cv.um([[hd(x, 8.0), hd(x + 0.9, 8.0), hd(x + 0.9, 10.6), hd(x, 10.6)]]) & m, [A[0]], line=False)   # breaths

def iron_collar(f):
    """the collar he was chained by, its lock at the throat, a few links still hanging from it"""
    cv, N = f.cv, f.neck; I = f.pal('gate')
    cv.add(cv.ulimb((N[0] - 9.5, N[1] + 1.6), (N[0] + 9.5, N[1] + 0.6), 3.4, 3.4), I, round=3, contrast=1.2, bias=0.0, noise=0.1, nscale=2.5)
    cv.add(cv.um(circles=[(N[0] - 6, N[1] + 1.4, 0.8), (N[0], N[1] + 1.1, 0.8)]), [I[6]], line=False)
    lk = (N[0] + 8.6, N[1] + 2.2)
    cv.add(cv.um([[(lk[0] - 2.6, lk[1] - 2.8), (lk[0] + 2.6, lk[1] - 2.8), (lk[0] + 2.6, lk[1] + 3.6), (lk[0] - 2.6, lk[1] + 3.6)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    if not dead(f): cv.add(cv.um([[(lk[0] - 0.7, lk[1] - 1.2), (lk[0] + 0.7, lk[1] - 1.2), (lk[0] + 0.5, lk[1] + 2.0), (lk[0] - 0.5, lk[1] + 2.0)]]), GOLD, line=False, emissive=True)
    chain(cv, hang_path((lk[0], lk[1] + 4), 13, f.w, 90 - f.P.get('lean', 0) * 0.3, n=5), 1.7, I)

def back_chain(f):
    """the long chain from the back of the collar: down his back, along the ground behind him"""
    cv, N = f.cv, f.neck
    if abs(f.la) > 1.0: pts = [(N[0] - 8, min(-2, N[1] + 4)), (N[0] - 20, -2.0), (N[0] - 34, -1.8), (N[0] - 50, -1.8)]
    else: pts = hang_path((N[0] - 10, N[1] + 2), 66 + min(0, N[1] + 70) * 0.0, f.w * 1.6, 112, n=14)
    chain(cv, pts, 2.0, dark(f.pal('gate'), 8, 0.82))

def far_manacle(f):
    cv = f.cv; g = f.g2; e = f.elF; q = (e[0] + (g[0] - e[0]) * 0.72, e[1] + (g[1] - e[1]) * 0.72)
    chain(cv, hang_path((q[0], q[1] + 3), 17, f.w * 1.5, f.P.get('cang2', 90), n=6), 1.8, dark(f.pal('gate'), 8, 0.82))

def near_manacle(f):
    """a broad cuff on the near wrist and its broken chain (cang: where it flies, degrees; 90 hangs)"""
    cv = f.cv; g = f.g1; e = f.elN; fa = math.atan2(g[1] - e[1], g[0] - e[0]); I = f.pal('gate')
    q0 = (e[0] + (g[0] - e[0]) * 0.56, e[1] + (g[1] - e[1]) * 0.56); q1 = (e[0] + (g[0] - e[0]) * 0.78, e[1] + (g[1] - e[1]) * 0.78)
    cv.add(cv.ulimb(q0, q1, 4.7 * f.bk, 4.5 * f.bk), f.pal('armor'), round=3, contrast=1.2, bias=0.06, noise=0.08, nscale=2.5)
    cv.add(cv.um(circles=[(q0[0] * 0.5 + q1[0] * 0.5, q0[1] * 0.5 + q1[1] * 0.5, 1.0)]), f.pal('trim'), line=False, noise=0)
    end = chain(cv, hang_path((q1[0], q1[1] + 3.5), 24, f.w * 1.5, f.P.get('cang', 90), n=8), 2.0, I)
    if not dead(f): cv.add(cv.um(circles=[(end[0], end[1], 1.3)]), GOLD, line=False, emissive=True)       # the last link, still hot from the breaking

def tower_pauldron(f):
    """a second, wider plate over the kit's shoulder, with a raised guard at the neck"""
    cv = f.cv; s = f.shN; bk = f.bk; A = f.pal('armor')
    def pd(x, y): return (s[0] + x * bk, s[1] + y * bk)
    cv.add(cv.um([[pd(-1.6, -6), pd(-0.4, -13.4), pd(4.6, -12.4), pd(5.6, -5)]]), A, round=2, bias=-0.04, noise=0.06)             # the neck guard
    m = cv.um([spline([pd(-9, 0.6), pd(-6.4, -6.4), pd(0.6, -8.6), pd(7.4, -6.2), pd(9.4, 0.4), pd(7, 4.4), pd(0, 5.4), pd(-7.4, 4.4)], 6)])
    cv.add(m, A, round=6, contrast=1.25, bias=0.0, noise=0.08, nscale=3)
    cv.add(band(m, 0, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.05)

def portcullis(f, L=58):
    """a slab of the gate itself: three spiked bars and their cross-bars, runes of the old lock still lit on it"""
    cv, wp = f.cv, f.wp; I = f.pal('gate'); lit = charge(f.P); dd = dead(f)
    cv.add(cv.um(circles=[(*wp(-12.5, 0), 3.4)]) & ~cv.um(circles=[(*wp(-12.5, 0), 1.6)]), I, round=2, bias=0.04, noise=0)        # the ring it hung by
    polys = [[wp(-9.5, -1.9), wp(12, -1.9), wp(12, 1.9), wp(-9.5, 1.9)]]
    for y in (-11, 0, 11): polys.append([wp(10, y - 2.0), wp(L - 9, y - 2.0), wp(L, y), wp(L - 9, y + 2.0), wp(10, y + 2.0)])
    for x in (11, 25.5, 40): polys.append([wp(x - 2.1, -13.6), wp(x + 2.1, -13.6), wp(x + 2.1, 13.6), wp(x - 2.1, 13.6)])
    m = cv.um(polys)
    cv.add(m, I, round=3, contrast=1.3, bias=-0.04, frame=f.WF, noise=0.16, nscale=3, seed=6)
    tips = cv.um([[wp(L - 9, -14), wp(L + 1, -14), wp(L + 1, 14), wp(L - 9, 14)]]) & m
    cv.add(tips, f.pal('steel'), line=False, round=2, bias=0.06, noise=0.05, frame=f.WF)
    cv.add(cv.um(circles=[(*wp(x, y), 0.95) for x in (11, 25.5, 40) for y in (-11, 0, 11)]) & m, [f.pal('trim')[4]], line=False)
    cv.add(cv.ulimb(wp(-5.5), wp(5.5), 2.5, 2.5), f.pal('leather'), round=2, bias=0.1, noise=0.05)
    if not dd:
        k = 1.0 + 0.7 * lit; runes = []
        for x in (11, 25.5, 40):
            for y in (-5.5, 5.5): runes.append([wp(x - 1.0 * k, y), wp(x, y - 2.3 * k), wp(x + 1.0 * k, y), wp(x, y + 2.3 * k)])
        cv.add(cv.um(runes), GOLD, line=False, emissive=True, noise=0)
        if lit > 0.3: cv.add(cv.um([[wp(L - 8, y - 0.9), wp(L + 1, y), wp(L - 8, y + 0.9)] for y in (-11, 0, 11)]), GOLD, line=False, emissive=True, noise=0)
    f.points['tip'] = wp(L, 0); f.reach = L + 2

def gatekeeper(cv, spec, Pz, ph=0.0):
    """the kit's figure drawn half again as large (every part and its shading with it)"""
    if Pz.get('bust'): return kit.figure(cv, spec, Pz, ph)
    k0 = cv.k; cv.frame(cv.ox, cv.gy, k0 * GK_Z); cv.ps = getattr(cv, 'ps', 1.0) * GK_Z
    f = kit.figure(cv, spec, Pz, ph)
    cv.frame(cv.ox, cv.gy, k0)
    f.points = {k: (v[0] * GK_Z, v[1] * GK_Z) for k, v in f.points.items()}
    return f

_F = stances.F
def GP(**kw):
    d = dict(footF=(22, _F), footB=(-26, _F), head=0, lead=None, sway=0.0, cang=90, cang2=90, charge=0, dead=0); d.update(kw); return d

GATE_POSES = dict(
    guard=GP(hip=(0, -40), lean=6, grip=(21, -57.5), wang=87, lead=-7),                                   # the slab planted before him, both hands on it
    wind=GP(hip=(-6, -41), lean=-8, footF=(20, _F), head=5, grip=(-10, -62), wang=-128, lead=11, sway=0.9, cang=150, cang2=120),
    swing=GP(hip=(5, -38), lean=18, footF=(30, _F), head=-2, grip=(6, -64), wang=-64, lead=11, sway=-0.6, cang=200, cang2=170),
    hit=GP(hip=(11, -33), lean=36, footF=(34, _F), head=-10, grip=(21, -37), wang=36, lead=11, sway=-1.3, cang=-60, cang2=-40),
    back=GP(hip=(6, -36), lean=24, footF=(30, _F), head=-4, grip=(16, -40), wang=42, lead=11, sway=-0.4, cang=40, cang2=60),
    cast=GP(hip=(-2, -42), lean=-2, footF=(20, _F), footB=(-22, _F), head=-10, grip=(3, -66), wang=-90, lead=10, sway=0.5, cang=75, cang2=80, charge=1),
    hurt=GP(hip=(-9, -38), lean=-16, footF=(16, _F), footB=(-30, _F), head=14, grip=(-4, -44), wang=-58, lead=11, sway=1.4, cang=30, cang2=40),
    dash=GP(hip=(8, -33), lean=36, footF=(30, _F), footB=(-36, -8), head=-14, grip=(-10, -38), wang=-164, lead=11, sway=-1.6, cang=165, cang2=160),
    block=GP(hip=(-3, -36), lean=12, footB=(-28, _F), head=4, grip=(23, -56), wang=88, lead=-7, sway=0.2),
    kneel=GP(hip=(-6, -24), lean=22, footF=(16, _F), footB=(-24, -3), head=24, grip=(17, -54), wang=85, lead=-7, sway=0.3),
    down=GP(hip=(-8, -9), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -5), wang=4, lead=None, off=(-30, -4), dead=1),
    smear_swing=(-165, -64, 0.8), smear_hit=(-100, 36, 1.1),
)

GATEKEEPER = dict(stance='heavy', poses=GATE_POSES, builder=gatekeeper, glow='glowgold',
    canvas=dict(W=600, H=440, ox=270, gy=380, k=1.38), body_box=dict(top=206, w=140, cx=4, cy=100),
    pal=P(armor=GATEIRON, gate=RUSTIRON, cloth='wine', trim='trim', skin='skindark', hair='hblack', steel=DULLSTEEL, leather='leather', suit='suit', wood='wood', glow='glowgold'),
    hair='bald', body=('heavy', {}), tail=(True, P(pal='cloth', L=0.9, seed=9)), tabard=(True, P(pal='cloth', L=0.8, point=False)),
    weapon=(portcullis, {}), collar=(iron_collar, {}), arms='plate', pauldron='lames', legs='greaves', face=P(eye='glow', glow=True, shadow=True),
    behind=[back_chain, far_manacle], headgear=[gate_helm], front=[tower_pauldron, near_manacle],
    build=P(bulk=1.42, shoulders=1.5, head=1.08, torso=31, thigh=22.5, shin=23, uarm=15.5, farm=14.5))

# =====================================================================================
# The Crimson Stag: grown from the red tree. Bark for a hide, red leaves for a mane, boughs for antlers.
# Its own skeleton (pose keys: hip the body's centre, hr its tilt, hn the neck, hh the head (positive: nose down),
# fN fF hN hF the hooves, lk shorter legs, tl the tail, grip a nudge of the head, charge, dead)
# =====================================================================================
BARK = ramp('#120a0d', '#1f1215', '#31201f', '#473029', '#614436', '#7c5c46', '#9a785a', '#b8987a')
BARKF = dark(BARK, 8, 0.74)
LEAF = ramp('#3a0812', '#5e0e1c', '#8a1628', '#b62236', '#dc3a4a', '#f46a6c')
LEAFD = ramp('#2a0a12', '#40101a', '#5a1622', '#761e2c', '#902a36')
HOOF = [(14, 10, 18), (26, 19, 30), (46, 35, 46), (70, 55, 64)]
STAG_Z = 1.42

def _leaf(c, a, l, wd):
    return [rot((-l * 0.5, 0), a, c), rot((-l * 0.05, -wd * 0.5), a, c), rot((l * 0.5, 0), a, c), rot((-l * 0.05, wd * 0.5), a, c)]

def stag_draw(cv, spec, Pz, ph=0.0):
    fx = type('Stag', (), {})()
    B = Pz['hip']; a = math.radians(Pz.get('hr', 0)); w = Pz.get('sway', 0.0); lk = Pz.get('lk', 1.0)
    dd = Pz.get('dead', 0) > 0.5; lit = charge(Pz); nud = Pz.get('grip', (0, 0)); bust = Pz.get('bust')
    def hp(x, y): return rot((x, y), a, B)
    def sn(o=0.0): return math.sin(ph + o)
    BF = cv.fr(B, a)
    grain = lambda uu, vv: 0.10 * np.sin(vv * 0.95 + 3.0 * vnoise(uu * 0.07, vv * 0.22, 3)) + 0.05 * np.sin(vv * 2.3 + uu * 0.1)
    lgrain = lambda uu, vv: 0.10 * np.sin(vv * 1.5 + 2.0 * vnoise(uu * 0.1, vv * 0.3, 5))
    glowm = np.zeros((cv.H, cv.W), bool); leafm = np.zeros((cv.H, cv.W), bool); leafd = np.zeros((cv.H, cv.W), bool)

    def leg(top, hoof, front, near):
        col = BARK if near else BARKF
        if front: l1, l2, bend, r = 25.5 * lk, 24.0 * lk, -1, (5.6, 3.3, 2.3)
        else: l1, l2, bend, r = 27.5 * lk, 26.0 * lk, 1, (8.4, 3.7, 2.4)
        d0 = math.hypot(hoof[0] - top[0], hoof[1] - top[1]) or 1.0
        tgt = (hoof[0] - (hoof[0] - top[0]) / d0 * 4.4, hoof[1] - (hoof[1] - top[1]) / d0 * 4.4)
        k = ik(top, tgt, l1, l2, bend)
        ua = math.atan2(k[1] - top[1], k[0] - top[0]); la2 = math.atan2(tgt[1] - k[1], tgt[0] - k[0])
        cv.add(cv.ulimb(top, k, r[0], r[1]), col, round=5, bias=-0.08 if near else 0.0, noise=0.1, nscale=3, frame=cv.fr(top, ua), tex=lgrain)
        cv.add(cv.ulimb(k, tgt, r[1] * 0.82, r[2]), col, round=3, bias=-0.12 if near else -0.02, noise=0.08, nscale=3, frame=cv.fr(k, la2), tex=lgrain)
        cv.add(cv.um(circles=[(k[0], k[1], r[1] * 1.08)]), col, round=3, bias=0.0, noise=0.08)                      # a knot at the joint
        cv.add(cv.um([[rot((r[1], -0.8), ua + bend * 1.5, k), rot((r[1] + 3.6, 0), ua + bend * 1.5, k), rot((r[1], 1.0), ua + bend * 1.5, k)]]), col, round=1, bias=0.0, noise=0)   # a snapped twig
        ha2 = math.atan2(hoof[1] - tgt[1], hoof[0] - tgt[0])
        cv.add(cv.um([[rot((-0.6, -2.6), ha2, tgt), rot((5.0, -3.3), ha2, tgt), rot((5.2, 3.4), ha2, tgt), rot((-0.6, 2.7), ha2, tgt)]]), HOOF, round=2, bias=0.0, noise=0)
        return hoof

    shN, shF, hiN, hiF = hp(20.5, 3), hp(24, 2), hp(-22.5, 0.5), hp(-19, -0.5)
    # the neck and the head's frame (needed early: the far antler lies behind everything)
    na = a + math.radians(Pz.get('hn', -66) + 1.0 * sn(0.8)); nd = (math.cos(na), math.sin(na)); nn = (-nd[1], nd[0])
    nb = hp(24, -6); NL = 29
    poll = (nb[0] + nd[0] * NL + nud[0], nb[1] + nd[1] * NL + nud[1] * 0.4)
    ha = math.radians(Pz.get('hh', 22) + 0.8 * sn(1.6))
    def hx(x, y): return rot((x, y), ha, poll)
    HFr = cv.fr(poll, ha)

    def antler(root, da, far):
        """a bough: a beam that climbs back and up, tines off it, leaves at every tip"""
        col = dark(BARK, 8, 0.7) if far else BARK
        def q(x, y): return rot((x, y), ha + da, root)
        beam = [q(0, 0), q(-3.5, -11), q(-9.5, -22), q(-12, -33), q(-8.5, -43), q(-1, -50)]
        tines = [([q(-1.5, -5), q(5, -10), q(11.5, -17), q(13, -24)], 2.0), ([q(-6.5, -17), q(1, -23), q(6, -31), q(6.5, -38)], 1.8),
                 ([q(-11.5, -30), q(-19, -35), q(-24, -43)], 1.7), ([q(-10.5, -38), q(-15, -47), q(-13.5, -55)], 1.5),
                 ([q(-8, -24), q(-16, -24), q(-22, -29)], 1.4), ([q(-5, -46.5), q(3, -45), q(8, -49)], 1.3)]
        polys = [ribbon(beam, [3.3, 3.0, 2.7, 2.3, 1.9, 0.6], 6)] + [ribbon(t, [wd] + [wd * 0.8] * (len(t) - 2) + [0.4], 6) for t, wd in tines]
        polys += [ribbon([q(8, -13), q(13, -12), q(16.5, -14)], [1.1, 0.9, 0.3]), ribbon([q(-20, -37), q(-26, -36), q(-29, -39)], [1.0, 0.8, 0.3]), ribbon([q(3, -27), q(9, -27.5), q(12, -31)], [1.0, 0.8, 0.3])]
        m = cv.um(polys)
        cv.add(m, col, round=3, contrast=1.15, bias=-0.04 if not far else 0.0, noise=0.14, nscale=2.4, frame=cv.fr(root, ha + da), tex=lambda uu, vv: 0.07 * np.sin(uu * 1.3 + vv * 0.6))
        tips = [q(13, -24), q(6.5, -38), q(-24, -43), q(-13.5, -55), q(-22, -29), q(8, -49), q(-1, -50), q(16.5, -14), q(-29, -39), q(12, -31)]
        nonlocal glowm, leafm, leafd
        big = 1.0 + 0.55 * lit
        for i, t in enumerate(tips):
            if dd and i % 3 != 0: continue                                                                 # most have fallen
            for j, (o, ln) in enumerate([(-0.9, 5.6), (0.2, 6.6), (1.2, 5.2), (2.4, 4.6)]):
                la = ha + da - 1.2 + o + 0.22 * math.sin(ph + i * 1.3 + j) + w * 0.15
                c = (t[0] + math.cos(la) * ln * 0.45 * big, t[1] + math.sin(la) * ln * 0.45 * big)
                lf = cv.um([_leaf(c, la, ln * big, 3.0 * big)])
                if far or dd: leafd |= lf
                elif (i + j) % 2 == 0 or lit > 0.5: glowm |= lf
                else: leafm |= lf
        return tips

    def flush():
        """lay down the leaves gathered so far"""
        nonlocal glowm, leafm, leafd
        if leafd.any(): cv.add(leafd, LEAFD, round=2, bias=-0.02, noise=0.1, nscale=2)
        if leafm.any(): cv.add(leafm, LEAF, round=2, contrast=1.2, bias=0.0, noise=0.1, nscale=2)
        if glowm.any(): cv.add(glowm, RED, line=False, emissive=True, round=2, bias=0.05, noise=0.12, nscale=2)
        glowm = np.zeros((cv.H, cv.W), bool); leafm = np.zeros((cv.H, cv.W), bool); leafd = np.zeros((cv.H, cv.W), bool)

    # the rake's trail: an arc about the base of the neck, out where the antlers are
    sm = Pz.get('smear')
    if sm:
        a0, a1, kk = math.radians(sm[0]), math.radians(sm[1]), sm[2]; r = 74; n = 20; outer, inner = [], []
        for i in range(n + 1):
            t = i / n; aa = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.0) * kk
            outer.append((nb[0] + math.cos(aa) * r, nb[1] + math.sin(aa) * r)); inner.append((nb[0] + math.cos(aa) * (r - r * 0.4 * th), nb[1] + math.sin(aa) * (r - r * 0.4 * th)))
        cv.add(cv.um([outer + inner[::-1]]), [tuple(int(c * 0.55) for c in RED[0])] + list(RED) + [(255, 255, 255)], line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, dither=0.2, cast=False)

    antler(hx(3.0, -5.6), 0.16, True); flush()
    if not bust:
        # the tail: a tuft of leaves
        tr = hp(-31, -8); tl = Pz.get('tl', 0.0)
        for j, (o, ln) in enumerate([(2.2, 9), (2.7, 10), (3.2, 8), (1.7, 7)]):
            la = a + o - tl * 0.9 + 0.15 * sn(j * 1.4) - w * 0.2
            c = (tr[0] + math.cos(la) * ln * 0.45, tr[1] + math.sin(la) * ln * 0.45)
            (leafd if dd else leafm).__ior__(cv.um([_leaf(c, la, ln, 3.6)]))
        flush()
        leg(hiF, Pz.get('hF', (-20, 0)), False, False); leg(shF, Pz.get('fF', (18, 0)), True, False)
    body = cv.um([spline([hp(21, -15.5), hp(8, -13), hp(-8, -12.4), hp(-22, -13.6), hp(-30, -8.5), hp(-31.5, 1.5), hp(-25, 8.5), hp(-10, 9.4),
                          hp(8, 12), hp(22, 13.4), hp(30.5, 5), hp(31, -5)], 7)])
    cv.add(body, BARK, round=13, contrast=1.0, bias=-0.1, frame=BF, noise=0.12, nscale=4, tex=grain)
    cv.add(band(body, 0, 1, 3) & body & cv.um([[hp(-26, 2), hp(26, 2), hp(26, 18), hp(-26, 18)]]), [BARK[1]], line=False)
    cv.add(cv.um(circles=[(*hp(-17, -2), 3.0), (*hp(6, 2.5), 2.2)]) & body, [BARK[1]], line=False)        # knots
    cv.add((cv.um(circles=[(*hp(-17, -2), 1.7)]) | cv.um(circles=[(*hp(6, 2.5), 1.1)])) & body, [BARK[3]], line=False)
    if not dd:                                                                                           # the red tree's light, showing through splits in the bark
        cm = crack(cv, [hp(17, -8), hp(20.5, -2), hp(18, 3), hp(21.5, 8)], 0.8, 0.35) | crack(cv, [hp(20.5, -2), hp(25, 0), hp(27.5, 4)], 0.55, 0.3)
        cm |= crack(cv, [hp(-24, -6), hp(-20.5, -1), hp(-23, 4)], 0.65, 0.3) | crack(cv, [hp(-4, -8.5), hp(-1, -4.5), hp(-3, -1)], 0.5, 0.3)
        cv.add(cm & ndi.binary_erosion(body, iterations=1), RED, line=False, emissive=True, noise=0)
    if not bust: leg(hiN, Pz.get('hN', (-27, 0)), False, True); pF = leg(shN, Pz.get('fN', (24, 0)), True, True)
    else: pF = hp(24, 30)
    # the neck
    c0, t0 = hp(13, -15), hp(30, 4); c1 = (poll[0] - nn[0] * 5.6 - nd[0] * 2, poll[1] - nn[1] * 5.6 - nd[1] * 2); t1 = (poll[0] + nn[0] * 5.0, poll[1] + nn[1] * 5.0)
    cm_ = ((c0[0] + c1[0]) / 2 - nn[0] * 2.2, (c0[1] + c1[1]) / 2 - nn[1] * 2.2); tm = ((t0[0] + t1[0]) / 2 + nn[0] * 1.6, (t0[1] + t1[1]) / 2 + nn[1] * 1.6)
    neck = cv.um([spline([c0, cm_, c1, (poll[0] + nd[0] * 3, poll[1] + nd[1] * 3), t1, tm, t0, hp(22, 9), hp(13, -2)], 6)])
    cv.add(neck, BARK, round=9, bias=-0.08, frame=cv.fr(nb, na), noise=0.12, nscale=4, tex=lambda uu, vv: 0.09 * np.sin(vv * 1.0 + 2.5 * vnoise(uu * 0.08, vv * 0.2, 7)))
    # the mane: red leaves down the throat and the chest, and along the crest and the back
    spots = []
    for i in range(7):
        t = i / 6.0; spots.append(((t1[0] + (t0[0] - t1[0]) * t + nn[0] * 1.5, t1[1] + (t0[1] - t1[1]) * t + nn[1] * 1.5), math.pi / 2 + 0.25 - 0.1 * i, 8.5 + 2.5 * math.sin(i * 2.1)))
    for i in range(5):
        t = (i + 0.5) / 5.0; spots.append(((c1[0] + (c0[0] - c1[0]) * t, c1[1] + (c0[1] - c1[1]) * t), na + math.pi - 0.9 + 0.1 * i, 7.0))
    for i, x in enumerate((16, 8, -1, -10, -19, -27)): spots.append((hp(x, -13.6 + (1.2 if i % 2 else 0)), a + math.pi + 0.5 + 0.12 * i, 6.5 + (i % 2)))
    for x in (28, 24, 19): spots.append((hp(x, 9 + (28 - x) * 0.3), a + math.pi / 2 + 0.3, 7.5))
    for i, (c, la, ln) in enumerate(spots):
        for j, o in enumerate((-0.45, 0.4)):
            l2 = la + o + 0.14 * math.sin(ph + i * 0.9 + j * 2) - w * 0.12
            cc = (c[0] + math.cos(l2) * ln * 0.4, min(-1.2, c[1] + math.sin(l2) * ln * 0.4))
            lf = cv.um([_leaf(cc, l2, ln, 3.4)])
            if dd: leafd |= lf
            elif (i * 2 + j) % 5 == 0 or (lit > 0.6 and (i + j) % 2 == 0): glowm |= lf
            elif (i + j) % 3 == 0: leafd |= lf
            else: leafm |= lf
    flush()
    # the head
    cv.add(cv.um([_leaf(hx(-3.6, -7.4), ha - 2.2, 10, 4.2)]), BARKF, round=2, bias=0.0, noise=0.05)       # the far ear
    head = cv.um([spline([hx(-3.6, -4.8), hx(5, -6.2), hx(12, -4.4), hx(19.5, -3.2), hx(22.6, -0.6), hx(21.6, 3.0), hx(15.4, 3.8), hx(9, 6.4), hx(2, 7.6), hx(-3.6, 4.4)], 6)])
    cv.add(head, BARK, round=6, bias=-0.04, frame=HFr, noise=0.1, nscale=3, tex=lambda uu, vv: 0.07 * np.sin(vv * 1.4 + uu * 0.15))
    cv.add(head & cv.um([[hx(17.6, -6), hx(26, -6), hx(26, 6), hx(18.6, 6)]]), [BARK[1], BARK[2]], line=False, round=3, bias=0.1, noise=0.04, frame=HFr)
    cv.add(cv.um([[hx(20.6, -1.3), hx(21.8, -1.1), hx(21.6, 0.3), hx(20.6, 0.1)]]) & head, [(12, 8, 16)], line=False)
    cv.add(cv.um([ribbon([hx(14, 3.9), hx(18, 2.6), hx(21.6, 2.4)], [0.35, 0.35, 0.35])]) & head, [BARK[0]], line=False)
    if dd: cv.add(cv.um([[hx(6.0, -2.4), hx(9.6, -2.2), hx(9.6, -1.5), hx(6.0, -1.7)]]) & head, [BARK[0]], line=False)
    else:
        cv.add(cv.um([[hx(5.6, -3.6), hx(9.2, -3.9), hx(10.2, -1.6), hx(6.2, -0.9)]]) & head, [(16, 9, 20)], line=False)
        cv.add(cv.um([[hx(6.2, -3.3), hx(9.0, -3.5), hx(9.6, -1.9), hx(6.6, -1.4)]]) & head, RED, line=False, emissive=True)
        cv.add(crack(cv, [hx(10.4, -1.2), hx(13, 0.6), hx(12.4, 2.6)], 0.45, 0.25) & head, RED, line=False, emissive=True)        # a tear of light under the eye
    cv.add(cv.um([_leaf(hx(-5.0, -6.0), ha - 2.6, 11, 4.6)]), BARK, round=2, bias=-0.04, noise=0.05)      # the near ear
    tips = antler(hx(0.6, -5.2), 0.0, False); flush()
    # leaves on the air: a few always; a fall of them when it casts; in the bloom they pour
    if not dd and not bust:
        n = 3 + int(round(15 * lit)); top = min(poll[1], B[1]) - 52
        for i in range(n):
            t = ((ph / (2 * math.pi)) * (1 if lit < 0.1 else 0.0) + (ph * 0.21 if lit >= 0.1 else 0) + i * 0.381) % 1.0
            x = B[0] - 46 + ((i * 53) % 104) + 5 * math.sin(t * 6.3 + i) + w * 6 * t
            y = min(-1.5, top + t * (-top - 2) * (0.55 + 0.45 * ((i * 7) % 5) / 4.0))
            glowm |= cv.um([_leaf((x, y), 0.8 + i + t * 5, 5.4, 2.8)])
        flush()
    if dd and not bust:                                                                                   # what fell from it lies round it
        for i, x in enumerate((-44, -31, -12, 9, 30, 52, 61, 70, 44)):
            leafd |= cv.um([_leaf((B[0] + x, -1.6 - (i % 2) * 0.6), 0.2 * (i % 3) - 0.2, 6.0, 2.6)])
        flush()
    cv.glowc = REDC; cv.glowa = 0 if dd else Pz.get('glow', 115)
    fx.points = dict(tip=tips[0], hand=pF, head=hx(6, 0), chest=hp(22, 0), eye=hx(7.8, -2.5))
    return fx

def stag(cv, spec, Pz, ph=0.0):
    k0 = cv.k; cv.frame(cv.ox, cv.gy, k0 * STAG_Z); cv.ps = getattr(cv, 'ps', 1.0) * STAG_Z
    f = stag_draw(cv, spec, Pz, ph)
    cv.frame(cv.ox, cv.gy, k0)
    f.points = {k: (v[0] * STAG_Z, v[1] * STAG_Z) for k, v in f.points.items()}
    return f

def TP(**kw):
    d = dict(hip=(0, -54), hr=0, hn=-66, hh=22, fN=(24, 0), fF=(18, 0), hN=(-27, 0), hF=(-20, 0), lk=1.0, tl=0.0, grip=(0, 0), sway=0.0, charge=0, dead=0); d.update(kw); return d

STAG_POSES = dict(
    guard=TP(),
    wind=TP(hip=(-6, -58), hr=-13, hn=-82, hh=8, fN=(24, -15), fF=(15, 0), hN=(-27, 0), hF=(-19, 0), tl=0.5, sway=0.6),
    swing=TP(hip=(3, -55), hr=3, hn=-44, hh=46, fN=(30, 0), fF=(25, -7), hN=(-26, 0), hF=(-18, 0), tl=0.3, sway=-0.6),
    hit=TP(hip=(10, -50), hr=11, hn=-6, hh=74, fN=(38, 0), fF=(31, 0), hN=(-23, 0), hF=(-13, 0), tl=0.8, sway=-1.2),
    back=TP(hip=(5, -54), hr=5, hn=-32, hh=48, fN=(30, 0), fF=(24, 0), hN=(-25, 0), hF=(-17, 0), sway=-0.4),
    cast=TP(hip=(-7, -64), hr=-27, hn=-74, hh=-4, fN=(33, -38), fF=(40, -50), hN=(-23, 0), hF=(-14, 0), tl=0.7, sway=0.5, charge=1),
    hurt=TP(hip=(-8, -55), hr=-8, hn=-98, hh=-14, fN=(27, -9), fF=(15, 0), hN=(-32, 0), hF=(-24, 0), tl=-0.4, sway=1.2),
    dash=TP(hip=(4, -51), hr=4, hn=-12, hh=66, fN=(54, -11), fF=(45, -3), hN=(-56, -11), hF=(-47, -17), tl=1.0, sway=-1.4),
    block=TP(hip=(-3, -50), hr=7, hn=-18, hh=80, fN=(31, 0), fF=(23, 0), hN=(-32, 0), hF=(-25, 0), sway=0.1),
    kneel=TP(hip=(2, -38), hr=21, hn=-34, hh=62, fN=(8, 0), fF=(14, 0), hN=(-30, 0), hF=(-23, 0), tl=-0.4, sway=0.2),
    down=TP(hip=(0, -15), hr=2, hn=10, hh=72, lk=0.7, fN=(46, -1), fF=(51, -6), hN=(3, -1), hF=(10, -5), tl=-0.6, dead=1),
    smear_swing=(-128, -52, 0.8), smear_hit=(-70, 22, 1.1),
)

def stag_portrait(spec, k, W, H):
    kk = k * 0.74
    cv = Cv(W, H); cv.ps = kk / 1.38
    cv.frame(W * 0.45, H * 0.62, kk)
    Pz = dict(STAG_POSES['guard'], hip=(-36, 32), glow=140, bust=1)
    f = stag_draw(cv, spec, Pz, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

CRIMSON_STAG = dict(stance='custom', glow='glowred', pal=P(glow='glowred'), builder=stag, poses=STAG_POSES, portrait=stag_portrait, bob=0.7,
    canvas=dict(W=720, H=460, ox=330, gy=400, k=1.38), body_box=dict(top=232, w=200, cx=10, cy=110))

CAST = dict(ashen_squire=ASHEN_SQUIRE, banner_shade=BANNER_SHADE, gatekeeper=GATEKEEPER, crimson_stag=CRIMSON_STAG)
