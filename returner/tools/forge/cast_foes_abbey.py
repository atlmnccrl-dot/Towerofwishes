# The Winter Abbey's foes: snow, a ruined abbey, bells that make no sound.
#   bell_wraith (a ghost in a cracked bell) · frost_novice (a frozen young monk) · snow_wolf
#   the_choir (three hooded singers, one creature) · white_hart (a stag of frost) · severin (the abbot, the Unheard)
# Their light is cyan (the wolf's and the hart's is white). Everything faces right.
from kit import *
import kit, stances

def P(**kw): return kw

# ---- colours of the abbey --------------------------------------------------------------------------
BELL = ramp('#0e151b', '#1a2a2d', '#31403a', '#584f33', '#846d39', '#b2934c', '#dcc079', '#f6e9b6')   # old bronze, verdigris in its shadows
SHROUD = ramp('#0d1222', '#171f38', '#243257', '#374a78', '#526a9a', '#7b93bb', '#adc1da')            # grave cloth
HABIT = ramp('#0b0e1a', '#141a2e', '#1f2945', '#2d3a5e', '#40527a', '#5b7198', '#8499b9')             # frozen wool
RIME = ramp('#a6cbe8', '#d4eaf8', '#f6fcff')                                                          # hoarfrost
ICE = ramp('#123a6a', '#1c5a94', '#2f86c0', '#5cb6e0', '#9adcf4', '#d8f6ff', '#ffffff')
BONE = ramp('#2c3350', '#4a5578', '#7482a4', '#a2b0cc', '#ccd8ea', '#eef4fc')                         # dead hands
SNOW = ramp('#2a2f50', '#474e78', '#6f78a2', '#9ea7c8', '#cbd2e8', '#eef1fb', '#ffffff')              # a white pelt
FROZEN = ramp('#1a2140', '#2c3a64', '#48608e', '#6e8cb4', '#9cb8d4', '#c8dcec')                       # skin gone blue with cold
HEM = ramp('#3a5a86', '#5c86b0', '#8eb6d6', '#c4e0f2', '#eef8ff')                                     # a hem stiff with ice
ROPE = ramp('#2a2a3c', '#45455c', '#66667e', '#8c8ca2', '#b6b6c8', '#d8d8e6')
VOID = (9, 8, 18)                                                                                     # the dark inside a hood

# =====================================================================================
# shared parts
# =====================================================================================
class _Body:
    def __init__(s): s.points = {}

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def _ps(cv): return getattr(cv, 'ps', 1.0)
def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1e-6
    return (dx / d, dy / d), d
def _floor(p, y=-1.0): return (p[0], min(p[1], y))

def _dim(GL, k):
    """the light's own ramp, fading (k below 1: a light that is going out)"""
    if k >= 0.95: return GL
    return [tuple(int(c * (0.3 + 0.7 * k)) for c in t) for t in GL[:2]]

def _hot(GL): return [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]

def _charge(Pz, key='ring'):
    """how far a cast has gathered: 0 at rest, 1 in the cast's last frame (the game's cast frames carry glow 150, 200, 235)"""
    return Pz.get(key, 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)

def _ellipse(c, rx, ry, a=0.0, n=22):
    return [rot((math.cos(i * 2 * math.pi / n) * rx, math.sin(i * 2 * math.pi / n) * ry), a, c) for i in range(n)]

def arc(cv, o, r, a0, a1, k, GL, depth=0.36):
    """the trail of a swing: an arc about o from angle a0 to a1 (degrees), thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); n = 18; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((o[0] + math.cos(a) * r, o[1] + math.sin(a) * r)); inner.append((o[0] + math.cos(a) * (r - r * depth * th), o[1] + math.sin(a) * (r - r * depth * th)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(o, 0), dither=0.2, cast=False)

def crescent(cv, o, r, a, span, th, GL):
    """a lit crescent facing angle a (degrees): a bite, a wave of sound"""
    a = math.radians(a); sp = math.radians(span); n = 14; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; b = a - sp / 2 + sp * t; d = th * (0.08 + 0.92 * math.sin(math.pi * t) ** 1.5)
        outer.append((o[0] + math.cos(b) * r, o[1] + math.sin(b) * r)); inner.append((o[0] + math.cos(b) * (r - d), o[1] + math.sin(b) * (r - d)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)

def streaks(cv, lines, GL):
    """lines of speed: [(from, to, half width)], thick at 'from', a point at 'to'"""
    for (a, b, wd) in lines:
        d = math.atan2(b[1] - a[1], b[0] - a[0])
        cv.add(cv.um([[rot((0, -wd), d, a), b, rot((0, wd), d, a)]]), _hot(GL)[:-1], line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)

def shard(o, a, ln, wd):
    """an ice crystal: a long six-sided splinter from o along angle a"""
    q = lambda x, y: rot((x, y), a, o)
    return [q(0, -wd * 0.55), q(ln * 0.3, -wd), q(ln * 0.78, -wd * 0.75), q(ln, 0), q(ln * 0.78, wd * 0.75), q(ln * 0.3, wd), q(0, wd * 0.55)]

def crystal(cv, o, a, ln, wd, GL=None, pal=ICE, **kw):
    m = cv.um([shard(o, a, ln, wd)])
    cv.add(m, pal, round=3, contrast=1.4, bias=0.02, frame=cv.fr(o, a), noise=0, tex=lambda uu, vv: -0.06 * vv, **kw)
    if GL: cv.add(cv.um([[rot((ln * 0.18, -0.55), a, o), rot((ln * 0.8, -0.5), a, o), rot((ln * 0.93, 0), a, o), rot((ln * 0.8, 0.5), a, o), rot((ln * 0.18, 0.55), a, o)]]) & m, GL, line=False, emissive=True)
    return m

def sparkle(cv, c, r, GL):
    """a four-pointed glint"""
    cv.add(cv.um([[(c[0] - r, c[1]), (c[0], c[1] - r * 0.28), (c[0] + r, c[1]), (c[0], c[1] + r * 0.28)], [(c[0], c[1] - r), (c[0] + r * 0.28, c[1]), (c[0], c[1] + r), (c[0] - r * 0.28, c[1])]]), GL, line=False, emissive=True, cast=False)

def bolt(pts, ws):
    """a jagged band along a broken line (a crack): a half width for every point"""
    L, Rr = [], []; n = len(pts)
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]; x1, y1 = pts[min(n - 1, i + 1)]
        a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a)
        L.append((x + nx * ws[i], y + ny * ws[i])); Rr.append((x - nx * ws[i], y - ny * ws[i]))
    return L + Rr[::-1]

def _frost(cv, top, o, seed=3, thr=-0.1, pal=RIME, sc=3.0):
    ps = _ps(cv); cx, cy = cv.T(o); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    keep = vnoise((xx - cx) / (sc * ps), (yy - cy) / (sc * ps), seed) > thr
    return cv.add(top & keep, pal, line=False, cast=False, noise=0, bias=0.22, round=2)

def rime(cv, m, o=(0, 0), w=2, d=(0, -1), **kw):
    """hoarfrost on the edges of a shape that face up: broken up, so it reads as frost and not as a second outline.
    o is a point of the body the frost rides on (so the pattern moves with it)"""
    return _frost(cv, band(m, d[0], d[1], max(1, int(round(w * _ps(cv))))) & m, o, **kw)

def frost_over(cv, ramps, o=(0, 0), w=2, n0=0, **kw):
    """hoarfrost on the figure's outline where the cloth of the given ramps shows and faces up (shoulders, a hood's crown)"""
    vis = np.zeros((cv.H, cv.W), bool); A = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts[n0:]:
        m = p['mask'] if p.get('clip') is None else p['mask'] & p['clip']
        if p.get('emissive'): continue
        A |= m
        if any(p['ramp'] is r for r in ramps): vis |= m
        else: vis &= ~m
    return _frost(cv, vis & ~shift(A, 0, max(1, int(round(w * _ps(cv))))), o, **kw)

def icicles(cv, a, b, n, ln, seed=1, pal=ICE, wd=1.25):
    """icicles hanging from the edge a → b"""
    rs = np.random.RandomState(seed)
    for i in range(n):
        t = (i + 0.5 + 0.3 * (rs.rand() - 0.5)) / n; p = _lerp(a, b, t); l = ln * (0.5 + 0.6 * rs.rand())
        if p[1] + 2 > -1.0: continue
        cv.add(cv.um([[(p[0] - wd, p[1] - 0.8), (p[0] + wd, p[1] - 0.8), (p[0] + 0.2, min(p[1] + l, -0.6))]]), pal, line=False, cast=False, round=2, bias=0.16, noise=0, contrast=1.3)

def lights_out(cv, n0=0, c=(22, 28, 52)):
    """every lit part goes dark (the fallen)"""
    for p in cv.parts[n0:]:
        if p.get('emissive'): p['emissive'] = False; p['ramp'] = [c]

def portrait_of(builder, pose, zoom=1.0, at=(0.44, 0.52), focus='head', **over):
    """a bust for the cards: the creature's own builder, drawn larger, centred on its head"""
    def por(spec, k, W, H):
        kk = k * 1.38 * zoom; Pz = dict(pose, glow=140, **over)
        dry = Cv(8, 8); dry.frame(0, 0, 0.01); G = builder(dry, spec, Pz, 0.9).points[focus]
        cv = Cv(W, H); cv.ps = max(1.0, kk / 1.38)
        cv.frame(W * at[0] - G[0] * kk, H * at[1] - G[1] * kk, kk)
        f = builder(cv, spec, Pz, 0.9)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])
    return por

# =====================================================================================
# Bell Wraith: a ragged ghost whose body is a cracked bronze bell; it carries its own clapper as a club
# =====================================================================================
def _ghost_arm(cv, sh, hand, pal, l1=14.0, l2=14.0, bend=1, r=(3.2, 2.6, 2.0), ph=0.0, w=0.0):
    """a thin arm wound in grave cloth, tatters hanging from the forearm"""
    hand = reach(sh, hand, l1 + l2 - 0.5); el = ik(sh, hand, l1, l2, bend)
    cv.add(cv.ulimb(sh, el, r[0], r[1]), pal, round=3, bias=-0.04, noise=0.08)
    for i, t in enumerate((0.1, 0.45, 0.8)):
        p = _lerp(el, hand, t); l = 8.0 - 1.6 * i
        cv.add(cv.um([[(p[0] - 2.0, p[1]), (p[0] + 2.0, p[1]), (p[0] - w * 2.5 + 0.9 * math.sin(ph + i * 1.3), min(p[1] + l, -0.5))]]), pal, round=2, bias=-0.14, noise=0.05, line=False)
    cv.add(cv.ulimb(el, hand, r[1], r[2]), pal, round=3, bias=-0.04, noise=0.08)
    return el, hand

def _claw(cv, hand, a, pal=BONE, r=2.5, ln=5.6, spread=0.55):
    for da in (-spread, 0.0, spread):
        q = rot((ln, 0), a + da, hand); cv.add(cv.um([[rot((0, -1.1), a + da, hand), q, rot((0, 1.1), a + da, hand)]]), pal, line=False, cast=False, bias=0.12, noise=0)
    cv.add(cv.um(circles=[(hand[0], hand[1], r)]), pal, round=2, bias=0.0, noise=0)

def wraith(cv, spec, Pz, ph=0.0):
    """pose keys: hip (the centre of the bell's mouth), lean (the bell's tilt), head (the hood's nod), hd (the hood's place, when it has
    fallen off), hsq (the hood squashed flat), grip and wang (the club hand and the club's angle), off (the far claw), tail (the end of the
    rags, from the mouth), cape (the veil's swing: 0 hangs, + streams back), lit (1 alight, 0 dark), ring (the toll's rings of light)"""
    b = _Body(); w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    lit = Pz.get('lit', 1.0); on = lit > 0.25; GL = _dim(R['cyan'], lit)
    H = Pz['hip']; la = math.radians(Pz.get('lean', 0)); Z = 0.92
    def bp(x, y): return rot((x * Z, y * Z), la, H)
    BF = cv.fr(H, la)
    def light(m, **kw):
        if on: cv.add(m, GL, line=False, emissive=True, **kw)
        else: cv.add(m, [BELL[0]], line=False)
    hc = Pz.get('hd') or bp(2.5, -62); ha = la * 0.5 + math.radians(Pz.get('head', 0)); sq = Pz.get('hsq', 1.0)
    def hd(x, y): return rot((x, y * sq), ha, hc)
    ca = math.radians(Pz.get('cape', 0.0))
    def cp(x, y, k=1.0, o=0.0):
        q = rot((x, y), ca * k); return (hc[0] + q[0] - w * 3 * k + 1.4 * k * sn(o), min(hc[1] + q[1], -1.0))
    D = dark(SHROUD, 7, 0.8)

    # the veil that falls from the hood, behind the bell
    up = rot((0, -1), ca)
    veil = [hd(-2, -12), hd(-11.5, -5), cp(-15, 12, .4), cp(-21, 28, .8, 1.0), cp(-23, 45, 1.0, 2.0)]
    veil += ragged(cp(-23, 45, 1.0, 2.0), cp(-5, 41, 1.0, 3.0), 4, 8.0, 31, up)[1:] + [cp(-3, 22, .6), hd(-1, 9)]
    cv.add(cv.um([veil]), D, round=7, bias=-0.06, noise=0.1, nscale=6, frame=cv.fr(hc, ca), folds=[(0.1, 0.5, 0.14, ph), (0.3, 0.27, 0.08, 1 + ph * 0.7)])

    # the far arm and its claw
    shF = bp(8, -43)
    elF, g2 = _ghost_arm(cv, shF, Pz['off'], D, bend=1, ph=ph + 2, w=w)
    _claw(cv, g2, math.atan2(g2[1] - elF[1], g2[0] - elF[0]), dark(BONE, 6, 0.84))

    # the rags that pour from the bell's mouth
    tv = Pz.get('tail', (-12, 28)); T0 = bp(0, 0.5); T3 = (H[0] + tv[0] - w * 5, min(H[1] + tv[1], -2.5))
    u, dd = _unit(T0, T3); n = (-u[1], u[0])
    def tq(t, side, o):
        q = _lerp(T0, T3, t); return (q[0] + n[0] * side * sn(o), min(q[1] + n[1] * side * sn(o), -1.5))
    for i, (x0, dx, dy, wd, o) in enumerate([(-13, -10, -3, 3.2, 0.5), (12, 7, -7, 2.8, 2.2), (-3, -3, 6, 3.4, 3.6)]):
        a = bp(x0, 0); e = (T3[0] + dx + 1.5 * sn(o), min(T3[1] + dy + 1.5 * sn(o + 1), -1.0))
        md = _lerp(a, e, 0.5); md = (md[0] + n[0] * 3 * sn(o + .6), min(md[1] + n[1] * 3 * sn(o + .6), -1.5))
        cv.add(cv.um([ribbon([a, md, e], [wd, wd * 0.9, 0.3])]), D, round=3, bias=-0.1, noise=0.06)
    rb = ribbon([T0, tq(0.36, 2.2, 0.4), tq(0.72, 3.4, 1.6), T3], [19.5 * Z, 15.5, 9.5, 2.0], 6)
    tail = cv.um([jag(rb, 2.6, 23, every=2)])
    cv.add(tail, SHROUD, round=8, contrast=0.9, bias=-0.12, frame=cv.fr(T0, math.atan2(u[1], u[0]) - math.pi / 2), noise=0.1, nscale=5,
           folds=[(0.0, 0.42, 0.15, ph), (0.2, 0.23, 0.08, 1 + ph * 0.7)])

    # the bell
    cv.add(cv.um(circles=[(*bp(0, -56), 4.6)]) & ~cv.um(circles=[(*bp(0, -56), 2.0)]), BELL, round=2, bias=-0.04, noise=0)          # the crown loop
    pts = [(-23, 0.5), (-22.6, -3.6), (-18.6, -7.5), (-15.6, -18), (-14.2, -31), (-13.2, -41), (-10, -48.5), (-4, -52), (4, -52), (10, -48.5), (13.2, -41),
           (14.2, -31), (15.6, -18), (18.6, -7.5), (22.6, -3.6), (23, 0.5), (12, 3.0), (0, 3.6), (-12, 3.0)]
    bell = cv.um([spline([bp(x, y) for x, y in pts], 6)]) & ~cv.um([[bp(4.6, 6), bp(6.8, -4.6), bp(9.6, 6)]])                       # a piece gone from the lip
    cv.add(bell, BELL, round=10, contrast=1.2, bias=-0.08, frame=BF, noise=0.09, nscale=4.5, grad=(-0.5, 0.07))
    cv.add(cv.um([ribbon([bp(-24, -2.6), bp(0, -0.6), bp(24, -2.6)], [1.5, 1.5, 1.5])]) & bell, BELL, line=False, round=2, bias=0.2, noise=0.04)       # the lip
    for (y0, y1, wd) in [(-6.6, -4.4, 0.55), (-10.4, -8.2, 0.5), (-42.6, -41, 0.5)]:
        hw = 30
        cv.add(cv.um([ribbon([bp(-hw, y0), bp(0, y1), bp(hw, y0)], [wd, wd, wd])]) & bell, [BELL[1]], line=False)
    marks = [[bp(x, -37.5), bp(x + 1.3, -37.3), bp(x + 1.3, -33.4), bp(x, -33.6)] for x in (-8.6, -4.4, 1.6)] + [[bp(-7.4, -36.2), bp(-1.6, -36), bp(-1.6, -35), bp(-7.4, -35.2)]]
    light(cv.um(marks) & bell)
    crack = [bp(7, 4), bp(5.2, -6.5), bp(8.6, -13), bp(4.4, -21), (bp(7.6, -28)), bp(5, -34.5)]
    cv.add(cv.um([bolt(crack, [2.4, 2.0, 1.9, 1.6, 1.2, 0.5]), bolt([bp(8.6, -13), bp(12.4, -17.6), bp(11.6, -22)], [1.4, 1.1, 0.4])]) & bell, [BELL[0]], line=False)
    light(cv.um([bolt(crack, [1.5, 1.1, 1.0, 0.8, 0.55, 0.2]), bolt([bp(8.6, -13), bp(12.4, -17.6), bp(11.6, -22)], [0.7, 0.5, 0.2])]) & bell)
    rime(cv, bell, H, w=2, seed=5, thr=0.02)

    # the hood: nothing in it but two lights
    cv.add(cv.um([ribbon([hd(-5, -11), hd(-12.5, -11.5), hd(-19 - w * 2, -7 + 1.4 * sn(1.4))], [4.2, 3.0, 0.3])]), SHROUD, round=3, bias=-0.12, noise=0.06)   # its drooping peak
    hood = cv.um([spline([hd(9.4, -5), hd(6.4, -11.6), hd(-1, -13.6), hd(-9, -11), hd(-12.6, -3), hd(-11.6, 6), hd(-5, 10.5), hd(3, 9.6), hd(8, 6.4), hd(10.4, 1)], 6)])
    cv.add(hood, SHROUD, round=7, bias=-0.1, frame=cv.fr(hc, ha), noise=0.08, folds=[(math.radians(60), 0.7, 0.12, 0.4)])
    void = cv.um([spline([hd(9.0, -5.6), hd(10.0, -0.5), hd(8.4, 5.4), hd(4.4, 7.4), hd(1.4, 3.4), hd(1.0, -3), hd(4.0, -7.8)], 5)]) & hood
    cv.add(void, [VOID], line=False)
    if on:
        cv.add(cv.um([[hd(4.2, -2.9), hd(7.6, -1.9), hd(7.4, -0.5), hd(4.6, -1.3)]]) & void, GL, line=False, emissive=True)
        cv.add(cv.um([[hd(8.2, -2.4), hd(9.4, -2.0), hd(9.2, -0.8), hd(8.2, -1.2)]]) & void, GL, line=False, emissive=True)
    rime(cv, hood, hc, w=2, seed=9, thr=0.0)

    # the club: the bell's own clapper, a band of light round its ball
    g1 = Pz['grip']; shN = bp(-7, -42); g1 = reach(shN, g1, 27.5)
    wa = math.radians(Pz.get('wang', -50))
    def wp(x, y=0): return (g1[0] + math.cos(wa) * x - math.sin(wa) * y, g1[1] + math.sin(wa) * x + math.cos(wa) * y)
    cv.add(cv.ulimb(wp(-6), wp(23), 1.3, 1.7), BELL, round=2, bias=0.08, noise=0, linec=(14, 9, 22))
    cv.add(cv.um(circles=[(*wp(-8.4), 2.5)]) & ~cv.um(circles=[(*wp(-8.4), 1.0)]), BELL, round=1, bias=0.1, noise=0)
    ball = cv.um(circles=[(*wp(27.5), 5.8)])
    cv.add(ball, BELL, round=5, contrast=1.3, bias=-0.02, noise=0.05, frame=cv.fr(g1, wa))
    light(cv.um([[wp(26.7, -7), wp(28.5, -7), wp(28.5, 7), wp(26.7, 7)]]) & ball)
    elN, g1 = _ghost_arm(cv, shN, g1, SHROUD, bend=-1, ph=ph, w=w)
    cv.add(cv.um(circles=[(g1[0], g1[1], 2.9)]), BONE, round=2, bias=0.0, noise=0)
    cv.add(cv.um([[rot((-2.4, -1.2), wa, g1), rot((2.4, -1.2), wa, g1), rot((2.4, -0.4), wa, g1), rot((-2.4, -0.4), wa, g1)], [rot((-2.4, 0.8), wa, g1), rot((2.4, 0.8), wa, g1), rot((2.4, 1.5), wa, g1), rot((-2.4, 1.5), wa, g1)]]), [BONE[0]], line=False)

    # the toll: rings of light leave the mouth, and nothing is heard
    amt = _charge(Pz, 'ring')
    if amt > 0.05:
        for (k, th) in ((1.0, 1.7), (0.6, 1.3)):
            rx = (22 + 34 * amt) * k; ry = rx * 0.3; c = bp(0, 3 + 12 * amt * k)
            cv.add(cv.um([_ellipse(c, rx, ry, la)]) & ~cv.um([_ellipse(c, rx - th, ry - th * 0.75, la)]), GL, line=False, emissive=True, cast=False)
    sm = Pz.get('smear')
    if sm: arc(cv, g1, 33.5, sm[0], sm[1], sm[2], R['cyan'])
    cv.glowc = GLOWC['cyan']; cv.glowa = Pz.get('glow', 115) * (0.35 + 0.65 * lit)
    b.points = dict(tip=wp(27.5), hand=g1, head=hc, chest=bp(0, -26), eye=hd(6.2, -1.8))
    return b

def WP(**kw):
    d = dict(lean=0, head=0, wang=-50, tail=(-12, 28), cape=0.0, sway=0.0, lit=1.0, ring=0.0, hsq=1.0); d.update(kw); return d

WRAITH_POSES = dict(
    guard=WP(hip=(0, -36), lean=8, grip=(19, -52), wang=-58, off=(25, -40)),
    wind=WP(hip=(-6, -36), lean=-10, head=-6, grip=(-17, -68), wang=-152, off=(17, -52), tail=(-2, 29), cape=-14, sway=0.8),
    swing=WP(hip=(4, -37), lean=14, head=2, grip=(8, -78), wang=-76, off=(12, -40), tail=(-17, 26), cape=14, sway=-0.6),
    hit=WP(hip=(13, -33), lean=30, head=6, grip=(35, -46), wang=30, off=(-4, -42), tail=(-25, 22), cape=30, sway=-1.3),
    back=WP(hip=(6, -35), lean=18, head=4, grip=(27, -46), wang=12, off=(6, -40), tail=(-18, 26), cape=14, sway=-0.4),
    cast=WP(hip=(-3, -40), lean=-18, head=-16, grip=(-18, -72), wang=-104, off=(24, -68), tail=(2, 31), cape=-10, sway=0.5, ring=1.0),
    hurt=WP(hip=(-11, -36), lean=-26, head=22, grip=(-24, -46), wang=118, off=(0, -66), tail=(10, 27), cape=-36, sway=1.4),
    dash=WP(hip=(8, -38), lean=54, head=-30, grip=(-14, -38), wang=166, off=(38, -42), tail=(-40, 6), cape=56, sway=-1.6),
    block=WP(hip=(-3, -34), lean=-3, head=4, grip=(17, -40), wang=-94, off=(19, -58), tail=(-8, 28)),
    kneel=WP(hip=(-4, -14), lean=22, head=30, grip=(18, -13), wang=14, off=(-12, -12), tail=(-28, 11), cape=10, sway=0.3, lit=0.45),
    down=WP(hip=(-18, -21), lean=101, head=-20, hd=(42, -6.5), hsq=0.6, grip=(6, -7), wang=3, off=(26, -3), tail=(-38, 18), cape=70, lit=0.0),
    smear_swing=(-190, -76, 0.7), smear_hit=(-112, 30, 1.0),
)

BELL_WRAITH = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=wraith, poses=WRAITH_POSES, bob=2.2,
                   portrait=portrait_of(wraith, WRAITH_POSES['guard'], zoom=0.86, at=(0.46, 0.40)), body_box=dict(top=142, w=72, cx=3, cy=78))

# =====================================================================================
# Frost Novice: a young monk frozen in his habit, the hood up, frost alight in both hands (the kit's figure)
# =====================================================================================
def _ice_fingers(cv, g, el, far=False):
    a = math.atan2(g[1] - el[1], g[0] - el[0]); pal = dark(ICE, 7, 0.86) if far else ICE
    for da, ln in ((-0.75, 5.5), (-0.2, 8.0), (0.4, 6.5)):
        cv.add(cv.um([[rot((0, -1.3), a + da, g), rot((ln, 0), a + da, g), rot((0, 1.3), a + da, g)]]), pal, line=False, cast=False, bias=0.14, noise=0, contrast=1.3)
    return a

def far_frost(f):
    if f.P.get('bust'): return
    _ice_fingers(f.cv, f.g2, f.elF, True)
    if f.P.get('lit', 1.0) > 0.3: f.cv.add(f.cv.um(circles=[(f.g2[0], f.g2[1], 2.1)]), f.pal('glow'), line=False, emissive=True)

def frozen_rope(f):
    """the rope belt's knot and two ends, stiff with ice"""
    cv, tor, w = f.cv, f.tor, f.w; bk = f.bk; k0 = tor(5.6 * bk, -4.4)
    for (dx, ln, o) in [(-1.6, 14, 0.4), (1.6, 17, 1.6)]:
        cs = [k0, (k0[0] + dx + w * 1.2, min(k0[1] + ln * 0.5, -1.5)), (k0[0] + dx * 1.6 + w * 2.4 + 0.6 * f.sn(o), min(k0[1] + ln, -1.0))]
        cv.add(cv.um([ribbon(cs, [1.1, 1.1, 1.1])]), f.pal('leather'), round=1, bias=0.02, noise=0)
        cv.add(cv.um(circles=[(cs[-1][0], cs[-1][1], 1.7)]), RIME, line=False, noise=0)
    cv.add(cv.um(circles=[(k0[0], k0[1], 2.5)]), f.pal('leather'), round=2, bias=0.12, noise=0)

def novice(cv, spec, Pz, ph=0.0):
    Pk = dict(Pz); sm = Pk.pop('smear', None)
    f = kit.figure(cv, spec, Pk, ph)
    if Pz.get('bust'): frost_over(cv, [HABIT], f.neck, seed=4, thr=-0.05); return f
    lit = Pz.get('lit', 1.0); GL = R['cyan']
    frost_over(cv, [HABIT], f.hip, seed=4, thr=-0.05)
    if abs(f.la) < 0.8: icicles(cv, (f.elN[0], f.elN[1] + 7.5), (f.g1[0] - 2, f.g1[1] + 10.5), 3, 7, seed=6)
    a = _ice_fingers(cv, f.g1, f.elN)
    g = f.g1
    if lit > 0.3: cv.add(cv.um(circles=[(g[0], g[1], 2.4)]), GL, line=False, emissive=True)
    # the icicle of the cast: it grows between the raised hands, its point at the enemy
    amt = _charge(Pz, 'ice')
    tip = rot((8, 0), a, g)
    if amt > 0.05:
        c = (_lerp(f.g1, f.g2, 0.5)[0] + 2, min(f.g1[1], f.g2[1]) - 9 - 3 * amt); ln = 14 + 24 * amt
        o = (c[0] - ln * 0.4, c[1] + 1)
        crystal(cv, o, math.radians(-4), ln, 2.6 + 2.4 * amt, GL)
        for i in range(int(2 + 4 * amt)):
            q = rot((ln * (0.3 + 0.2 * i), (-1) ** i * (7 + 2.5 * i) * amt), math.radians(-4), o); sparkle(cv, q, 1.6 + 1.8 * amt * ((i + 1) % 2), GL)
        tip = rot((ln, 0), math.radians(-4), o)
    # the chill: a swipe of frost from the shoulder, then splinters from the hand
    if sm:
        s = f.shN; r = math.hypot(g[0] - s[0], g[1] - s[1]) + 8; a1 = math.degrees(math.atan2(g[1] - s[1], g[0] - s[0]))
        arc(cv, s, r, a1 - (150 if sm[0] == 0 else 95), a1 + 6, 0.7 if sm[0] == 0 else 1.0, GL, depth=0.5)
        if sm[0] == 1:
            for da, ln in ((-0.5, 12), (-0.15, 17), (0.2, 14), (0.55, 10)):
                o = rot((7, 0), a + da, g); cv.add(cv.um([shard(o, a + da, ln, 1.5)]), GL, line=False, emissive=True, cast=False)
    if lit < 0.3: lights_out(cv)
    f.points['tip'] = tip
    return f

_F = stances.F
NOVICE_POSES = stances.scaled(dict(
    guard=dict(hip=(0, -41), lean=7, footF=(14, _F), footB=(-15, _F), head=3, grip=(17, -45), wang=-20, lead=None, off=(22, -54), sway=0.0),
    wind=dict(hip=(-4, -41), lean=-6, footF=(13, _F), footB=(-16, _F), head=2, grip=(-14, -52), wang=-160, lead=None, off=(15, -48), sway=0.6),
    swing=dict(hip=(4, -40), lean=12, footF=(18, _F), footB=(-15, _F), head=-2, grip=(20, -64), wang=-50, lead=None, off=(6, -42), sway=-0.5),
    hit=dict(hip=(9, -38), lean=22, footF=(22, _F), footB=(-16, _F), head=-6, grip=(36, -46), wang=10, lead=None, off=(-4, -38), sway=-1.1),
    back=dict(hip=(4, -40), lean=12, footF=(18, _F), footB=(-15, _F), head=-2, grip=(24, -44), wang=20, lead=None, off=(2, -40), sway=-0.3),
    cast=dict(hip=(-2, -42), lean=-5, footF=(13, _F), footB=(-15, _F), head=-10, grip=(13, -70), wang=-80, lead=None, off=(25, -64), sway=0.6, ice=1.0),
    hurt=dict(hip=(-7, -40), lean=-14, footF=(10, _F), footB=(-20, _F), head=12, grip=(-6, -54), wang=-100, lead=None, off=(8, -62), sway=1.2),
    dash=dict(hip=(6, -37), lean=26, footF=(22, _F), footB=(-26, -7), head=-10, grip=(30, -50), wang=0, lead=None, off=(-14, -36), sway=-1.3),
    block=dict(hip=(-2, -40), lean=0, footF=(14, _F), footB=(-17, _F), head=5, grip=(14, -56), wang=-90, lead=None, off=(17, -47), sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, _F), footB=(-20, -3), head=22, grip=(17, -7), wang=60, lead=None, off=(-8, -12), sway=0.2, lit=0.5),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=6, lead=None, off=(-30, -4), sway=0.0, lit=0.0),
    smear_swing=(0, 0, 0.7), smear_hit=(1, 1, 1.0),
), 0.95)

FROST_NOVICE = dict(stance='staff', poses=NOVICE_POSES, builder=novice, glow='cyan',
    pal=P(armor=HABIT, robe=HABIT, cloth=HABIT, sleeve=HABIT, trim=HEM, skin=FROZEN, hair='hwhite', steel='steel', leather=ROPE, suit='suit', boot='hide',
          wood='wood', glow='cyan'),
    hair='bald', hood=P(pal='robe'), body=('robe', {}), skirt=P(pal='robe'), weapon=None, arms='wide', pauldron=None, legs='feet', hand='bare',
    face=P(eye='glow', glow=True, brow='skin'), belt=P(pouch=False, buckle=False), mid=[frozen_rope, far_frost],
    build=P(bulk=0.9, shoulders=0.88, torso=26.6, thigh=21.8, shin=21.8, uarm=13.8, farm=12.8, head=1.26))

# =====================================================================================
# Snow Wolf: lean and white, ice standing along its back
# =====================================================================================
def wolf(cv, spec, Pz, ph=0.0):
    """pose keys: hip (the pelvis), off (the chest), grip (the head's centre), head (its angle; negative looks up), fF, fF2 (near and far
    fore paws), fB, fB2 (hind paws), tail (its tip, from its root), ears (1 up, 0 flat), mouth (0 shut, 1 wide), lit, howl (the cast's breath)"""
    b = _Body(); F = SNOW; FD = dark(SNOW, 7, 0.84); lit = Pz.get('lit', 1.0); GL = _dim(R['glowwhite'], lit)
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); ears = Pz.get('ears', 1.0); mouth = Pz.get('mouth', 0.0)
    def hp(x, y): return rot((x, y), ha, G)
    ba = math.atan2(C[1] - H[1], C[0] - H[0]); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.14, nscale=2.8, dither=0.06)

    def paw(pw, la, rmp):
        a = (la - math.pi / 2) * 0.7
        def q(x, y): return rot((x, y), a, pw)
        cv.add(cv.um([spline([q(-3.2, -2.6), q(2.4, -3.2), q(6.4, 0.3), q(7.0, 2.9), q(-3.4, 2.9)], 4)]), rmp, round=2, bias=0.0, noise=0)
        cv.add(cv.um([[q(3.4, 0.8), q(4.0, 0.8), q(4.4, 2.9), q(3.8, 2.9)]]), [rmp[1]], line=False)

    def foreleg(pw, far):
        sh = bp(BL - (0 if far else 2.5), 5.0); rmp = FD if far else F
        pw = reach(sh, pw, 37.0); el = ik(sh, pw, 19.0, 18.5, 1)
        cv.add(cv.ulimb(sh, el, 6.8, 4.2), rmp, round=4, bias=-0.02, **FUR)
        cv.add(cv.ulimb(el, pw, 3.8, 2.8), rmp, round=3, bias=-0.06, noise=0.06)
        paw(pw, math.atan2(pw[1] - el[1], pw[0] - el[0]), rmp)
        return pw

    def hindleg(pw, far):
        hj = bp(2.5 if far else 0.0, 4.5); rmp = FD if far else F
        u, d = _unit(pw, hj); t = _clamp((d - 34) / 10)
        dx, dy = (1 - t) * -0.34 + t * u[0], (1 - t) * -0.94 + t * u[1]; n = math.hypot(dx, dy) or 1
        hk = (pw[0] + dx / n * 14, pw[1] + dy / n * 14); hk = reach(hj, hk, 31.5); pw = reach(hk, pw, 14.2)
        kn = ik(hj, hk, 17, 15, -1)
        cv.add(cv.ulimb(hj, kn, 9.0, 5.2), rmp, round=5, bias=-0.02, **FUR)
        cv.add(cv.ulimb(kn, hk, 4.8, 3.0), rmp, round=3, bias=-0.04, noise=0.06)
        cv.add(cv.ulimb(hk, pw, 2.9, 2.7), rmp, round=2, bias=-0.06, noise=0.04)
        paw(pw, math.atan2(pw[1] - hk[1], pw[0] - hk[0]), rmp)

    sm = Pz.get('smear')
    if sm and sm[0] == 0:                                           # the lunge: streaks behind it
        streaks(cv, [(bp(-6, o), bp(-6 - ln, o + 7), wd) for (o, ln, wd) in [(-9, 46, 2.0), (1, 60, 2.8), (9, 40, 1.8)]], R['glowwhite'])

    foreleg(Pz['fF2'], True); hindleg(Pz['fB2'], True)

    # the tail: a heavy brush, carried low
    tb = bp(-8.5, -3.0); tv = Pz.get('tail', (-20, 17)); tc = Pz.get('tcurl', 5.0)
    tip = _floor((tb[0] + tv[0] + w * 5, tb[1] + tv[1] + 1.6 * sn(1.2)), -2.5)
    u, d = _unit(tb, tip); n = (-u[1], u[0])
    c1 = (tb[0] + (tip[0] - tb[0]) * 0.33 - n[0] * tc, tb[1] + (tip[1] - tb[1]) * 0.33 - n[1] * tc)
    c2 = (tb[0] + (tip[0] - tb[0]) * 0.7 - n[0] * tc * 0.5 + 1.0 * sn(0.4), tb[1] + (tip[1] - tb[1]) * 0.7 - n[1] * tc * 0.5 + 1.0 * sn(2.0))
    tail = cv.um([jag(ribbon([tb, c1, c2, tip], [4.0, 6.6, 7.6, 5.6, 1.2], 7), 1.8, 11, every=2)])
    cv.add(tail, F, round=6, contrast=0.95, bias=-0.1, frame=cv.fr(tb, math.atan2(u[1], u[0])), noise=0.2, nscale=2.6, dither=0.07, folds=[(0.2, 0.5, 0.06, ph)])

    # the body: haunch, barrel, deep chest, neck and ruff as one shape
    nk0, nk1 = bp(BL + 1.5, -4.0), hp(-5.5, 3.2)
    ruff = jag([bp(BL + 2, -12), bp(BL + 9, -9), bp(BL + 13.5, -2), bp(BL + 13, 5), bp(BL + 10.5, 9.5), bp(BL + 10, 14.5), bp(BL + 5.5, 13), bp(BL + 2.5, 17), bp(BL - 1.5, 12.5), bp(BL - 6, 13), bp(BL - 8, 4)], 1.6, 7)
    hack = [bp(BL - 14, -9), bp(BL - 9, -14.5), bp(BL - 5, -11.5), bp(BL - 1, -16.5), bp(BL + 2.5, -12.5), bp(BL + 6, -15), bp(BL + 7, -6), bp(BL - 10, -5)]   # the hackles
    body = cv.ulimb(H, C, 9.6, 12.6) | cv.um(circles=[(*bp(0.5, 0.6), 10.8)]) | cv.ulimb(nk0, nk1, 10.4, 7.0) | cv.um([ruff, hack])
    cv.add(body, F, round=9, contrast=0.9, bias=-0.06, frame=cv.fr(H, ba), **FUR)
    cv.add(band(body, 0, 1, 3) & cv.ulimb(bp(4, 6), bp(BL - 12, 8), 6, 6), [F[2]], line=False)                         # the belly's shade
    cv.add(cv.um([ruff]) & ~cv.ulimb(H, C, 7.0, 9.6), F, line=False, round=3, bias=0.08, noise=0.2, nscale=2.2, dither=0.08, cast=False)
    # the ice along its back: splinters that stand in the fur, the largest lit
    for i, (x, ln, wd) in enumerate([(BL + 1, 11, 2.3), (BL - 7, 13.5, 2.7), (BL - 15, 10, 2.2), (BL - 23, 8, 1.9), (BL - 30, 6.5, 1.7), (3, 5.5, 1.5)]):
        o = bp(x, -(8.6 + 2.6 * _clamp(x / BL))); crystal(cv, o, ba - math.radians(112 + 6 * math.sin(i * 2.1)), ln, wd, GL if (i < 3 and lit > 0.3) else None, cast=False)
    rime(cv, body, H, w=2, seed=7, thr=0.0, pal=ramp('#cfe6f6', '#f4fbff'))

    pF = foreleg(Pz['fF'], False); hindleg(Pz['fB'], False)

    # the head: a long muzzle, a dark mask round a white eye
    ed = (-0.14 * ears - 0.95 * (1 - ears), -1.0 * ears - 0.3 * (1 - ears)); el = math.hypot(*ed); ed = (ed[0] / el, ed[1] / el); en = (-ed[1], ed[0])
    def ear(bx, by, rmp, inner):
        t = (bx + ed[0] * 13.0, by + ed[1] * 13.0)
        m = cv.um([[hp(bx - en[0] * 3.6, by - en[1] * 3.6), hp(*t), hp(bx + en[0] * 3.6, by + en[1] * 3.6)]])
        cv.add(m, rmp, round=2, bias=0.0, noise=0.06)
        if inner: cv.add(cv.um([[hp(bx - en[0] * 1.6 + ed[0] * 2, by - en[1] * 1.6 + ed[1] * 2), hp(bx + ed[0] * 10, by + ed[1] * 10), hp(bx + en[0] * 2.2 + ed[0] * 2, by + en[1] * 2.2 + ed[1] * 2)]]) & m, [F[1]], line=False)
    ear(1.0, -5.6, FD, False)
    jo = (3.0, 4.0); ja = mouth * 0.6
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(4.5, 3.0), hp(19.5, 2.6), jw(18, 4.0), jw(5, 4.6)]]), [(60, 26, 66), (104, 42, 84)], line=False, cast=False)
    cv.add(cv.um([spline([jw(2.6, 3.0), jw(11, 3.4), jw(18.6, 3.2), jw(18.2, 5.0), jw(9, 6.6), jw(2.4, 7.4)], 4)]), F, round=2, bias=-0.12, noise=0.04)
    if mouth > 0.3:
        cv.add(cv.um([[hp(16.0, 2.6), hp(17.8, 2.6), hp(16.9, 5.8)], [hp(12.2, 2.9), hp(13.6, 2.9), hp(12.9, 4.9)], [jw(14.6, 3.6), jw(16.2, 3.6), jw(15.4, 0.8)]]), [(255, 255, 255)], line=False, cast=False)
    cheek = jag([hp(2.0, 3.2), hp(4.6, 6.0), hp(2.2, 10.6), hp(-0.8, 8.2), hp(-3.2, 12.6), hp(-6.2, 8.0), hp(-10.0, 9.4), hp(-8.4, 1.6)], 0.8, 5)
    head = cv.um(circles=[(*hp(0, 0), 7.8)]) | cv.um([spline([hp(2, -6.6), hp(10, -4.0), hp(18.6, -2.0), hp(21.6, 0.2), hp(20.4, 2.8), hp(10, 3.9), hp(2, 5.8)], 5)]) | cv.um([cheek])
    cv.add(head, F, round=6, contrast=0.95, bias=-0.02, frame=cv.fr(G, ha), noise=0.08, nscale=2.6)
    cv.add(cv.um([cheek]) & ~cv.um(circles=[(*hp(0, 0), 6.2)]), F, line=False, round=3, bias=0.1, noise=0.18, nscale=2.0, cast=False)
    cv.add(cv.um(circles=[(*hp(20.8, 0.6), 1.7)]), [(26, 18, 44)], line=False)                                          # the nose
    if mouth <= 0.12: cv.add(cv.um([[hp(8, 3.0), hp(19, 2.6), hp(19, 3.3), hp(8, 3.7)]]) & head, [F[1]], line=False)
    ear(-3.2, -6.0, F, True)
    cv.add(cv.um([spline([hp(1.6, -4.4), hp(8.4, -4.2), hp(10.4, -1.6), hp(5, 0.4), hp(1.2, -0.8)], 4)]) & head, [F[1]], line=False)       # the mask
    if lit > 0.3: cv.add(cv.um([[hp(3.4, -3.6), hp(8.0, -3.9), hp(8.6, -2.0), hp(4.2, -1.2)]]) & head, GL, line=False, emissive=True)
    else: cv.add(cv.um([[hp(3.4, -2.8), hp(8.0, -3.1), hp(8.0, -2.3), hp(3.4, -2.0)]]) & head, [F[0]], line=False)
    # the howl: its breath rises white
    amt = _charge(Pz, 'howl')
    if amt > 0.05:
        m0 = hp(22, 1)
        for i in range(int(3 + 4 * amt)):
            q = rot((7 + i * 6.5 * amt, 2.5 * math.sin(i * 1.9 + ph)), ha, m0); cv.add(cv.um(circles=[(q[0], q[1], (1.6 + 0.9 * i) * (0.6 + 0.5 * amt))]), GL, line=False, emissive=True, cast=False)
        sparkle(cv, rot((14 + 44 * amt, 0), ha, m0), 3 + 3 * amt, GL)
    if sm and sm[0] == 1: crescent(cv, hp(13, 2), 17, math.degrees(ha), 170, 8, R['glowwhite'])                        # the snap
    cv.glowc = GLOWC['glowwhite']; cv.glowa = Pz.get('glow', 115) * (0.35 + 0.65 * lit)
    b.points = dict(tip=hp(21, 1.5), hand=pF, head=G, chest=C, eye=hp(6, -2.6))
    return b

def QP(**kw):
    d = dict(head=0, tcurl=5.0, ears=1.0, mouth=0.0, sway=0.0, lit=1.0, howl=0.0); d.update(kw); return d

WOLF_POSES = dict(
    guard=QP(hip=(-22, -41), off=(15, -42), grip=(36, -53), head=4, fF=(21, -2.6), fF2=(13, -2.6), fB=(-27, -2.6), fB2=(-17, -2.6), tail=(-20, 17), mouth=0.2),
    wind=QP(hip=(-30, -30), off=(5, -27), grip=(25, -34), head=10, fF=(20, -2.6), fF2=(14, -2.6), fB=(-30, -2.6), fB2=(-22, -2.6), tail=(-24, -4), ears=0.4, mouth=0.35, sway=0.6),
    swing=QP(hip=(-12, -52), off=(24, -62), grip=(46, -72), head=-6, fF=(58, -50), fF2=(52, -42), fB=(-36, -22), fB2=(-28, -16), tail=(-28, 12), ears=0.3, mouth=0.8, sway=-0.6),
    hit=QP(hip=(4, -40), off=(41, -37), grip=(62, -42), head=18, fF=(56, -2.6), fF2=(50, -4), fB=(-18, -12), fB2=(-10, -8), tail=(-30, -6), ears=0.2, mouth=1.0, sway=-1.2),
    back=QP(hip=(-10, -37), off=(27, -36), grip=(48, -44), head=6, fF=(36, -2.6), fF2=(28, -2.6), fB=(-14, -2.6), fB2=(-5, -2.6), tail=(-24, 8), ears=0.7, mouth=0.3, sway=-0.4),
    cast=QP(hip=(-20, -36), off=(12, -48), grip=(24, -74), head=-62, fF=(18, -2.6), fF2=(11, -2.6), fB=(-22, -2.6), fB2=(-13, -2.6), tail=(-22, -14), ears=0.4, mouth=0.8, sway=0.5, howl=1.0),
    hurt=QP(hip=(-30, -38), off=(6, -44), grip=(20, -62), head=-28, fF=(14, -2.6), fF2=(24, -14), fB=(-32, -2.6), fB2=(-24, -2.6), tail=(-14, 22), ears=0.0, mouth=0.6, sway=1.2),
    dash=QP(hip=(-18, -38), off=(20, -38), grip=(44, -44), head=6, fF=(58, -14), fF2=(50, -9), fB=(-58, -14), fB2=(-50, -9), tail=(-30, 2), ears=0.15, mouth=0.25, sway=-1.4),
    block=QP(hip=(-24, -30), off=(13, -28), grip=(32, -36), head=12, fF=(27, -2.6), fF2=(20, -2.6), fB=(-27, -2.6), fB2=(-19, -2.6), tail=(-20, 10), ears=0.0, mouth=0.5),
    kneel=QP(hip=(-22, -30), off=(13, -15), grip=(33, -12), head=20, fF=(36, -2.6), fF2=(30, -2.6), fB=(-24, -2.6), fB2=(-16, -2.6), tail=(-22, 20), ears=0.3, lit=0.5),
    down=QP(hip=(-20, -10.5), off=(17, -10.5), grip=(38, -8), head=16, fF=(48, -3), fF2=(44, -9), fB=(12, -3), fB2=(8, -9), tail=(-34, 7), tcurl=-2, ears=0.0, lit=0.0),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 1, 1.0),
)

SNOW_WOLF = dict(stance='custom', glow='glowwhite', pal=P(glow='glowwhite'), builder=wolf, poses=WOLF_POSES, bob=0.7,
                 portrait=portrait_of(wolf, dict(WOLF_POSES['guard'], head=-2), zoom=0.62, at=(0.40, 0.52)), body_box=dict(top=92, w=120, cx=10, cy=56))

# =====================================================================================
# robed figures (the Choir's singers, the abbot): a tall robe on a base point, a hood or a head on top
# =====================================================================================
CHOIR = ramp('#0a0c18', '#12172a', '#1b2440', '#27345a', '#364a76', '#4e6694', '#7088b0')              # the singers' robes
VEST = ramp('#0a1218', '#10202a', '#183440', '#224c58', '#30686e', '#4a8a88', '#74b0a6')               # the abbot's vestments: frozen sea-green
STOLE = ramp('#3a4266', '#5a668e', '#8490b4', '#b0bcd6', '#d6deee', '#f4f6fc')                         # pale cloth
BELLPTS = [(-23, 0.5), (-22.6, -3.6), (-18.6, -7.5), (-15.6, -18), (-14.2, -31), (-13.2, -41), (-10, -48.5), (-4, -52), (4, -52), (10, -48.5), (13.2, -41),
           (14.2, -31), (15.6, -18), (18.6, -7.5), (22.6, -3.6), (23, 0.5), (12, 3.0), (0, 3.6), (-12, 3.0)]

def _robe(cv, B, h, la, bw, sw, pal, ph=0.0, w=0.0, seed=1, hem=None, flat=1.0):
    """a long robe from the shoulders (h above the base B) to the ground; returns its mask and its own frame"""
    bw, sw = bw * flat, sw * flat
    def rp(x, y): return rot((x, y), la, B)
    up = abs(la) < 0.9
    def gp(x, y): q = rp(x, y); return (q[0], min(q[1], 0.5)) if up else q
    s = lambda o: 1.2 * math.sin(ph + o)
    pts = [gp(-bw - w * 3 + s(2.6), 0), rp(-bw * 0.84 - w * 2, -h * 0.3), rp(-sw * 1.2, -h * 0.62), rp(-sw, -h * 0.79), rp(-sw * 0.3, -h * 0.845), rp(sw * 0.5, -h * 0.84),
           rp(sw, -h * 0.78), rp(sw * 1.25, -h * 0.6), rp(bw * 0.74 + w, -h * 0.3), gp(bw + w * 2 + s(0.3), 0), gp(bw * 0.4 + s(1.0), 1.2), gp(-bw * 0.4 + s(1.8), 1.2)]
    m = cv.um([spline(pts, 6)])
    cv.add(m, pal, round=9, contrast=0.95, bias=-0.12, frame=cv.fr(B, la), noise=0.08, nscale=5, seed=seed,
           folds=[(0.06, 0.5 / max(0.6, flat), 0.14, ph + seed), (-0.12, 0.27, 0.07, 1 + ph + seed)])
    if hem is not None and up: cv.add(band(m, 0, 1, 2) & m, hem, line=False, round=2, bias=-0.1, noise=0.05)
    return m, rp

def _cowl(cv, hc, ha, pal, mouth=0.5, lit=1.0, GL=None, z=1.15, sq=1.0, ph=0.0, w=0.0):
    """a deep hood with no face in it: only a mouth of light, open in song"""
    def hd(x, y): return rot((x * z, y * z * sq), ha, hc)
    cv.add(cv.um([ribbon([hd(-5, -11), hd(-12.5, -11.5), hd(-18 - w * 2, -6 + 1.2 * math.sin(ph + 1.4))], [4.4 * z, 3.0 * z, 0.3])]), pal, round=3, bias=-0.12, noise=0.06)
    hood = cv.um([spline([hd(9.4, -5), hd(6.4, -11.6), hd(-1, -13.6), hd(-9, -11), hd(-12.6, -3), hd(-11.6, 6), hd(-5, 10.5), hd(3, 9.6), hd(8, 6.4), hd(10.4, 1)], 6)])
    cv.add(hood, pal, round=7, bias=-0.1, frame=cv.fr(hc, ha), noise=0.08, folds=[(math.radians(60), 0.7 / z, 0.12, 0.4)])
    void = cv.um([spline([hd(9.0, -5.6), hd(10.0, -0.5), hd(8.4, 5.4), hd(4.4, 7.4), hd(1.4, 3.4), hd(1.0, -3), hd(4.0, -7.8)], 5)]) & hood
    cv.add(void, [VOID], line=False)
    if lit > 0.25 and GL is not None and mouth > 0.05:
        cv.add(cv.um([_ellipse(hd(6.4, 1.6), (1.2 + 1.3 * mouth) * z, (1.0 + 3.0 * mouth) * z, ha, 10)]) & void, _dim(GL, lit), line=False, emissive=True)
    rime(cv, hood, hc, w=2, seed=9, thr=0.0)
    return hd

def _sleeve(cv, sh, hand, pal, l1, l2, r=(5.5, 5.0, 6.4), bend=-1, hang=9.0, cuff=HEM, skin=BONE, w=0.0, ph=0.0):
    """an arm in a wide sleeve that hangs from the forearm; a pale hand at its end"""
    hand = reach(sh, hand, l1 + l2 - 0.6); el = ik(sh, hand, l1, l2, bend); fa = math.atan2(hand[1] - el[1], hand[0] - el[0])
    cv.add(cv.ulimb(sh, el, r[0], r[1]), pal, round=4, bias=-0.04, noise=0.07)
    q = lambda x, y: rot((x, y), fa, el)
    drop = _floor((hand[0] - 3 - w * 2, hand[1] + hang + 0.8 * math.sin(ph + 1)), -0.6)
    sl = cv.um([spline([q(-2, -r[1]), q(l2 - 2, -r[2] * 0.7), q(l2 - 1, r[2] * 0.5), drop, _floor((el[0] - 1, el[1] + hang * 0.75), -0.6)], 5)])
    cv.add(sl, pal, round=5, bias=-0.08, frame=cv.fr(el, fa), noise=0.07, folds=[(1.3, 0.6, 0.1, ph)])
    if cuff is not None: cv.add(band(sl, 1, 1, 2) & sl, cuff, line=False, round=2, bias=-0.12, noise=0.04)
    cv.add(cv.um(circles=[(hand[0], hand[1], r[2] * 0.5)]), skin, round=2, bias=0.0, noise=0)
    return el, hand, sl

# =====================================================================================
# The Choir: three hooded singers who move as one; a pale stole lies across all three, and the last holds the hymn book
# =====================================================================================
def choir(cv, spec, Pz, ph=0.0):
    """pose keys (each a triple: the singer at the back, the tall one in the middle, the one in front): ln (lean), hn (the hood's nod),
    kh (height), dx (a step aside), mo (mouth), ay (the front hand's height); hip (the three together), lit, ring (the hymn gathering), fall"""
    b = _Body(); w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    lit = Pz.get('lit', 1.0); GL0 = R['cyan']; GL = _dim(GL0, lit); on = lit > 0.25
    hip = Pz['hip']; fall = Pz.get('fall', 0.0); bust = Pz.get('bust')
    order = (1, 0, 2); HS = (128, 150, 112); XS = (-25, 0, 25); necks = {}; hds = {}; hands = {}
    for i in order:
        h = HS[i] * Pz['kh'][i] - hip[1] * (1 - fall); la = math.radians(Pz['ln'][i]); bw = HS[i] * 0.165; flat = 1 - 0.2 * fall
        B = (hip[0] + XS[i] + Pz['dx'][i], -bw * flat * 0.86 * abs(math.sin(la)) if abs(la) > 0.9 else 0.0)
        pal = CHOIR if i == 2 else dark(CHOIR, 7, 0.9 if i == 0 else 0.8)
        m, rp = _robe(cv, B, h, la, bw, HS[i] * 0.082, pal, ph + i * 1.7, w, seed=i + 2, hem=dark(STOLE, 6, 0.8 if i < 2 else 1.0), flat=flat)
        hc = rp(2, -h * 0.80 - 9.5); ha = la * 0.5 + math.radians(Pz['hn'][i])
        mo = Pz['mo'][i] * (0.8 + 0.2 * sn(i * 2.1)) if on else 0
        hd = _cowl(cv, hc, ha, pal, mo, lit, GL0, z=1.12 + 0.06 * (i == 1), sq=1 - 0.35 * fall, ph=ph + i, w=w)
        rime(cv, m, B, w=2, seed=11 + i, thr=0.05)
        sh = rp(-HS[i] * 0.03, -h * 0.74); L = HS[i] * 0.2
        tgt = rp(HS[i] * 0.105, -h * Pz['ay'][i]) if not fall else rp(HS[i] * 0.2, -h * 0.5)
        el, hand, _ = _sleeve(cv, sh, tgt, pal, L, L * 0.95, r=(5.0, 4.6, 6.0), cuff=dark(STOLE, 6, 0.8 if i < 2 else 1.0), w=w, ph=ph + i)
        necks[i] = (rp(-HS[i] * 0.075, -h * 0.74), rp(HS[i] * 0.085, -h * 0.73), rp); hds[i] = (hc, hd, ha); hands[i] = hand
    # the stole: one band of pale cloth from shoulder to shoulder to shoulder, its ends hanging, marked with light
    def sag(a, c, d): md = _lerp(a, c, 0.5); return [a, _floor((md[0] - w * 2, md[1] + d + 1.2 * sn(1.0))), c]
    if not fall:
        a0, a1, rp0 = necks[0]; b0, b1, rp1 = necks[1]; c0, c1, rp2 = necks[2]
        end0 = _floor((a0[0] - 5 - w * 4 + 1.5 * sn(2), a0[1] + 44)); end2 = _floor((c1[0] + 3 - w * 3 + 1.5 * sn(0.6), c1[1] + 40))
        path = [end0, _floor((a0[0] - 3 - w * 2, a0[1] + 20)), a0] + sag(a0, a1, 7)[1:] + sag(a1, b0, 11)[1:] + sag(b0, b1, 8)[1:] + sag(b1, c0, 12)[1:] + sag(c0, c1, 6)[1:] + [_floor((c1[0] + 2.5 - w, c1[1] + 20)), end2]
        st = cv.um([ribbon(path, [3.4] * len(path), 5)])
        cv.add(st, STOLE, round=3, bias=-0.1, noise=0.05, folds=[(0.3, 0.5, 0.08, ph)])
        for e in (end0, end2):
            cv.add(cv.um([[(e[0] - 3.6, e[1] - 1), (e[0] + 3.6, e[1] - 1), (e[0] + 3.2, e[1] + 4), (e[0] + 1, e[1] + 2.4), (e[0] - 1, e[1] + 4.4), (e[0] - 3.2, e[1] + 2.4)]]), STOLE, round=2, bias=-0.16, noise=0)
            if on: cv.add(cv.um([[(e[0] - 0.7, e[1] - 12), (e[0] + 0.7, e[1] - 12), (e[0] + 0.7, e[1] - 4), (e[0] - 0.7, e[1] - 4)], [(e[0] - 2.4, e[1] - 9.6), (e[0] + 2.4, e[1] - 9.6), (e[0] + 2.4, e[1] - 8.2), (e[0] - 2.4, e[1] - 8.2)]]) & st, GL, line=False, emissive=True)
    # the hymn book, open in the front singer's hand
    hb = hands[2]; bk = (hb[0] + 5, hb[1] - 4) if not fall else (hip[0] + 108, -3.0); ba = math.radians(-16 if not fall else 4)
    q = lambda x, y: rot((x, y), ba, bk)
    cv.add(cv.um([[q(-10.5, 1.6), q(0, 3.6), q(10.5, 1.6), q(10.5, 3.6), q(0, 5.6), q(-10.5, 3.6)]]), ramp('#1a1014', '#2c1a24', '#452a3a', '#603d52'), round=2, bias=0, noise=0)
    pages = cv.um([[q(-9.6, -1.4), q(-4, -2.6), q(0, 2.6), q(4, -2.6), q(9.6, -1.4), q(9.6, 1.6), q(0, 3.8), q(-9.6, 1.6)]])
    cv.add(pages, STOLE, round=2, bias=0.06, noise=0)
    if on: cv.add(cv.um([[q(x, -0.6 - abs(x) * 0.05), q(x + 2.6, -0.9 - abs(x) * 0.05), q(x + 2.6, -0.1), q(x, 0.2)] for x in (-8, -4.4, 2, 5.6)]) & pages, GL, line=False, emissive=True)
    if not fall: cv.add(cv.um(circles=[(hb[0], hb[1], 3.2)]), BONE, round=2, bias=0, noise=0)
    # the hymn: light gathers over the book while they hold the note
    amt = _charge(Pz, 'ring'); tip = q(0, -8)
    if amt > 0.05:
        c = q(2, -16 - 10 * amt); r = 3 + 7.5 * amt; tip = c
        for k in range(8):
            a = k * math.pi / 4 + ph * 0.3; l0, l1 = r + 2.5, r + 5 + (9 if k % 2 == 0 else 4) * amt
            cv.add(cv.um([[rot((l0, -1.1), a, c), rot((l1, 0), a, c), rot((l0, 1.1), a, c)]]), GL, line=False, emissive=True, cast=False)
        cv.add(cv.um(circles=[(c[0], c[1], r)]), _hot(GL0)[1:], line=False, emissive=True, round=4, bias=0.2, noise=0, cast=False)
        for i in order:
            hc, hd, ha = hds[i]; m0 = hd(8, 1.6); d = math.atan2(c[1] - m0[1], c[0] - m0[0])
            for t in (0.3, 0.55, 0.8):
                pq = _lerp(m0, c, t * (0.5 + 0.5 * amt)); cv.add(cv.um(circles=[(pq[0] + 1.5 * math.sin(t * 9 + i), pq[1], 1.0 + 0.9 * amt)]), GL, line=False, emissive=True, cast=False)
    # three voices: waves of sound leave the three mouths together
    sm = Pz.get('smear')
    if sm:
        for i in order:
            hc, hd, ha = hds[i]; o = hd(2, 1.6); k = 1.0 if sm[0] == 0 else 1.6
            crescent(cv, o, 15 * k, math.degrees(ha) + 4, 96, 3.6 * k, GL0)
            if sm[0] == 1: crescent(cv, o, 31, math.degrees(ha) + 4, 70, 3.2, GL0)
    cv.glowc = GLOWC['cyan']; cv.glowa = Pz.get('glow', 115) * (0.35 + 0.65 * lit)
    hc, hd, ha = hds[1]
    b.points = dict(tip=tip, hand=hb, head=hc, chest=(hip[0], -78), eye=hd(6, 1.5), front=hds[2][0], back=hds[0][0])
    return b

def CH(**kw):
    d = dict(hip=(0, 0), grip=(0, 0), ln=(2, 3, 5), hn=(0, 0, 0), kh=(1, 1, 1), dx=(0, 0, 0), mo=(0.6, 0.8, 0.6), ay=(0.56, 0.56, 0.52), sway=0.0, lit=1.0, ring=0.0, fall=0.0); d.update(kw); return d

CHOIR_POSES = dict(
    guard=CH(),
    wind=CH(hip=(-5, 0), ln=(-10, -8, -6), hn=(-12, -14, -10), mo=(0.2, 0.25, 0.2), ay=(0.6, 0.6, 0.56), sway=0.7),
    swing=CH(hip=(5, 0), ln=(12, 14, 16), hn=(-4, -6, -2), mo=(1, 1, 1), dx=(0, 2, 4), sway=-0.6),
    hit=CH(hip=(10, 0), ln=(20, 23, 26), hn=(2, 0, 4), mo=(1, 1, 1), dx=(0, 3, 7), kh=(0.97, 0.96, 0.95), sway=-1.2),
    back=CH(hip=(5, 0), ln=(11, 13, 14), hn=(2, 2, 4), mo=(0.4, 0.5, 0.4), dx=(0, 2, 4), sway=-0.4),
    cast=CH(hip=(-2, 0), ln=(-5, -3, 0), hn=(-26, -30, -22), mo=(1, 1, 1), ay=(0.7, 0.72, 0.66), sway=0.5, ring=1.0),
    hurt=CH(hip=(-9, 0), ln=(-18, -13, -9), hn=(16, 20, 12), mo=(0.3, 0.9, 0.5), dx=(-4, 0, 3), ay=(0.62, 0.66, 0.6), sway=1.3),
    dash=CH(hip=(10, 0), ln=(24, 27, 30), hn=(-10, -12, -8), mo=(0.8, 0.9, 0.8), dx=(-2, 3, 9), kh=(0.96, 0.95, 0.94), sway=-1.5),
    block=CH(hip=(-2, 0), ln=(7, 2, -5), hn=(18, 22, 18), mo=(0.1, 0.1, 0.1), dx=(3, 0, -3), ay=(0.62, 0.64, 0.66), sway=0.1),
    kneel=CH(hip=(-2, 0), ln=(14, 10, 18), hn=(34, 38, 30), kh=(0.62, 0.6, 0.6), mo=(0.15, 0, 0.15), dx=(2, 0, -2), ay=(0.4, 0.4, 0.36), sway=0.2, lit=0.45),
    down=CH(hip=(0, 0), ln=(-80, 76, 84), hn=(-10, 10, 14), kh=(0.62, 0.6, 0.66), dx=(12, -12, 4), mo=(0, 0, 0), lit=0.0, fall=1.0),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 1, 1.0),
)

THE_CHOIR = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=choir, poses=CHOIR_POSES, bob=1.0,
                 canvas=dict(W=600, H=420, ox=290, gy=366, k=1.38),
                 portrait=portrait_of(choir, CHOIR_POSES['guard'], zoom=0.5, at=(0.44, 0.42)), body_box=dict(top=226, w=150, cx=4, cy=110))

# =====================================================================================
# The White Hart: a great stag of ice and hoarfrost, antlers like icicle branches, mist on its breath
# =====================================================================================
HART = ramp('#27305a', '#465488', '#7284b2', '#a2b4d6', '#cedcf0', '#eef4fc', '#ffffff')
GLASS = ramp('#16386a', '#22589a', '#3a86c6', '#6ab6e4', '#a6dcf6', '#dcf6ff')                         # legs and antlers of clear ice

def hart(cv, spec, Pz, ph=0.0):
    """pose keys: hip (the body's centre), hr (its pitch; negative rears), hn, hh (neck and head angles), fN, fF, hN, hF (hooves: near and far,
    fore and hind), lk (legs folded), ant (the antlers alight), lit, ring (hoarfrost gathering), mist"""
    b = _Body(); w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    lit = Pz.get('lit', 1.0); GL0 = R['glowwhite']; GL = _dim(GL0, lit); on = lit > 0.25
    B = Pz['hip']; a = math.radians(Pz.get('hr', 0)); lk = Pz.get('lk', 1.0)
    def hp(x, y): return rot((x, y), a, B)
    C = HART; Cf = dark(HART, 7, 0.84); Gf = dark(GLASS, 6, 0.82); BF = cv.fr(B, a)

    def leg(top, hoof, front, near):
        col = C if near else Cf; ice = GLASS if near else Gf
        if front: l1, l2, bend, r = 31 * lk, 29 * lk, -1, (8.0, 4.4, 3.0)
        else: l1, l2, bend, r = 34 * lk, 32 * lk, 1, (11.0, 5.0, 3.2)
        d0 = math.hypot(hoof[0] - top[0], hoof[1] - top[1]) or 1.0
        tgt = (hoof[0] - (hoof[0] - top[0]) / d0 * 5.5, hoof[1] - (hoof[1] - top[1]) / d0 * 5.5)
        tgt = reach(top, tgt, l1 + l2 - 0.5); k = ik(top, tgt, l1, l2, bend)
        cv.add(cv.ulimb(top, k, r[0], r[1]), col, round=5, bias=-0.06, noise=0.08, nscale=4)
        cv.add(cv.ulimb(k, tgt, r[1] * 0.8, r[2]), ice, round=3, contrast=1.3, bias=0.0, noise=0.03)                    # the cannon: clear ice
        cv.add(cv.um(circles=[(k[0], k[1], r[1])]), col, round=3, bias=-0.02, noise=0)
        ha2 = math.atan2(hoof[1] - tgt[1], hoof[0] - tgt[0])
        cv.add(cv.um([[rot((-0.8, -3.4), ha2, tgt), rot((6.4, -4.4), ha2, tgt), rot((6.8, 4.6), ha2, tgt), rot((-0.8, 3.6), ha2, tgt)]]), ice, round=2, bias=0.14, noise=0, contrast=1.3)
        for i, t in enumerate((0.25, 0.6)):                                                                             # frost feathers at the fetlock
            p = _lerp(k, tgt, t + 0.3); cv.add(cv.um([shard(p, ha2 + math.pi * 0.72, 5 - i, 1.2)]), RIME, line=False, cast=False, noise=0)
        return tgt

    def antler(root, ha, far, glowing):
        pal = Gf if far else GLASS; z = 0.92 if far else 1.0; hot = GL if (glowing and not far) else None
        beam = [(0, 0), (-5, -12), (-13, -23), (-24, -31), (-37, -35)]
        pts = [rot((x * z, y * z), ha, root) for x, y in beam]
        cv.add(cv.um([ribbon(pts, [2.6, 2.4, 2.1, 1.7, 0.4])]), pal, round=3, contrast=1.3, bias=0.02, noise=0)
        for i, (t, ang, ln) in enumerate([(0, -52, 15), (1, -84, 22), (2, -92, 25), (3, -102, 20), (4, -150, 9), (1, -20, 10)]):
            crystal(cv, pts[t], ha + math.radians(ang + 2 * sn(i)), ln * z, 2.0 if ln > 12 else 1.5, hot, pal, cast=False)

    def tail():
        root = hp(-41, -9); tp = _floor((root[0] - 9 - w * 3, root[1] + 13 + sn(1)), -2)
        cv.add(cv.um([jag(ribbon([root, _lerp(root, tp, 0.5), tp], [3.6, 5.2, 1.0]), 1.5, 3)]), C, round=3, bias=0.04, noise=0.12, nscale=2.4)

    sm = Pz.get('smear')
    shN, shF, hiN, hiF = hp(27, 5), hp(31, 3), hp(-31, 3), hp(-27, 1)
    tail()
    leg(hiF, Pz['hF'], False, False); leg(shF, Pz['fF'], True, False)
    body = cv.um([spline([hp(32, -18), hp(17, -19.5), hp(0, -16.5), hp(-20, -18.5), hp(-35, -16), hp(-43, -5), hp(-42, 8), hp(-32, 15), hp(-12, 14.5), hp(10, 17), hp(27, 15), hp(38, 5), hp(40, -8)], 7)])
    cv.add(body, C, round=14, contrast=1.0, bias=-0.08, frame=BF, noise=0.1, nscale=6)
    cv.add(band(body, 0, 1, 3) & body & cv.um([[hp(-28, 4), hp(28, 4), hp(28, 20), hp(-28, 20)]]), [C[2]], line=False)
    for (x, y, ln, an) in [(-30, 2, 9, 2.4), (-22, -4, 7, 2.2), (-10, 3, 8, 2.5), (6, -2, 7, 2.3), (16, 5, 9, 2.6)]:    # facets: the flank is cut ice
        cv.add(cv.um([shard(hp(x, y), a + an, ln, 1.1)]) & body, [C[3]], line=False)
    hiNt = leg(hiN, Pz['hN'], False, True); foreN = leg(shN, Pz['fN'], True, True)
    # the neck and the head
    na = a * 0.6 + math.radians(Pz.get('hn', -62) + 1.0 * sn(0.8)); nd = (math.cos(na), math.sin(na)); nn = (-nd[1], nd[0])
    nb = hp(30, -9); poll = (nb[0] + nd[0] * 38, nb[1] + nd[1] * 38)
    c0, t0 = hp(14, -19), hp(38, 6); c1 = (poll[0] - nn[0] * 6.4, poll[1] - nn[1] * 6.4); t1 = (poll[0] + nn[0] * 5.6, poll[1] + nn[1] * 5.6)
    cm = _lerp(c0, c1, 0.5); cm = (cm[0] - nn[0] * 3, cm[1] - nn[1] * 3); tm = _lerp(t0, t1, 0.5); tm = (tm[0] - nn[0] * 2, tm[1] - nn[1] * 2)
    neck = cv.um([spline([c0, cm, c1, (poll[0] + nd[0] * 4, poll[1] + nd[1] * 4), t1, tm, t0, hp(27, 12), hp(16, -2)], 6)])
    cv.add(neck, C, round=10, bias=-0.08, frame=cv.fr(nb, na), noise=0.08, nscale=6)
    # the ruff: a mane of hoarfrost needles down the throat and chest
    for i in range(9):
        t = i / 8.0; p = _lerp(t1, t0, t); p = (p[0] - nn[0] * 2, p[1] - nn[1] * 2); p = _lerp(p, hp(30, 14), max(0, t - 0.75) * 2)
        crystal(cv, p, na + math.radians(118 - 16 * t + 4 * sn(i)), 9 + 5 * math.sin(t * math.pi), 2.0, None, RIME + [(255, 255, 255)], cast=False)
    ha = a * 0.3 + math.radians(Pz.get('hh', 30) + 0.8 * sn(1.6))
    def hx(x, y): return rot((x, y), ha, poll)
    glowing = on
    antler(hx(-1, -5), ha + math.radians(8), True, glowing)
    cv.add(cv.um([[hx(-4, -3), hx(-12, -9), hx(-5, 1)]]), Cf, round=2, bias=0.0, noise=0)                              # the far ear
    head = cv.um([spline([hx(-5, -6), hx(6, -7), hx(16, -4.6), hx(24, -3.6), hx(27, -0.4), hx(25.4, 4), hx(18, 4.6), hx(10, 8), hx(2, 9), hx(-5, 5)], 6)])
    cv.add(head, C, round=7, bias=-0.04, frame=cv.fr(poll, ha), noise=0.05)
    cv.add(head & cv.um([[hx(21.4, -6), hx(30, -6), hx(30, 7), hx(22.4, 7)]]), GLASS, line=False, round=3, bias=0.0, noise=0)                    # the muzzle: ice
    cv.add(cv.um(circles=[(*hx(25.6, -0.6), 1.0)]) & head, [GLASS[0]], line=False)
    cv.add(cv.um([[hx(-6, -2), hx(-15, -7), hx(-7, 3)]]), C, round=2, bias=-0.04, noise=0)                             # the near ear
    if on: cv.add(cv.um([[hx(6.6, -3.8), hx(10.6, -4.2), hx(11.2, -1.8), hx(7.2, -1.2)]]) & head, GL, line=False, emissive=True)
    else: cv.add(cv.um([[hx(6.6, -3.0), hx(10.6, -3.3), hx(10.6, -2.4), hx(6.6, -2.1)]]) & head, [C[0]], line=False)
    antler(hx(1, -6), ha, False, glowing)
    rime(cv, body | neck, B, w=2, seed=13, thr=-0.02, pal=ramp('#dcecf8', '#ffffff'))
    for i, (x, ln) in enumerate([(22, 9), (12, 11), (2, 8), (-10, 10), (-22, 8), (-33, 7)]):                           # ice standing along the spine
        crystal(cv, hp(x, -17.5 + (1.5 if x in (2, -10) else 0)), a - math.radians(104 + 8 * math.sin(i * 2.3)), ln, 2.0, GL if (on and i % 2 == 0) else None, cast=False)
    # the breath: mist
    mz = hx(28, 1); mist = Pz.get('mist', 1.0)
    if on and mist > 0.05:
        for i in range(3):
            q = (mz[0] + 4 + i * 5 * mist - w * 2, mz[1] + 1 - i * 2.2 + 1.2 * sn(i * 1.7)); cv.add(cv.um(circles=[(q[0], q[1], (1.5 + 0.8 * i) * mist)]), GL, line=False, emissive=True, cast=False)
    # hoarfrost: the cast. Needles of white grow in the air round the antlers; the Whiteout is its last frame
    amt = _charge(Pz, 'ring'); tip = hx(-8, -34)
    if amt > 0.05:
        c = hx(-10, -30)
        for k in range(10):
            an = k * math.pi / 5 + 0.3; r0 = 26 + 10 * amt + 3 * math.sin(k * 2.2)
            o = (c[0] + math.cos(an) * r0, c[1] + math.sin(an) * r0 * 0.8)
            cv.add(cv.um([shard(o, an, 5 + 12 * amt, 1.4 + amt)]), GL, line=False, emissive=True, cast=False)
            if k % 3 == 0: sparkle(cv, (c[0] + math.cos(an + 0.3) * (r0 + 22 * amt), c[1] + math.sin(an + 0.3) * (r0 + 22 * amt) * 0.8), 2 + 3 * amt, GL)
        if amt > 0.8: cv.add(cv.um([_ellipse(c, 46, 37, 0)]) & ~cv.um([_ellipse(c, 44, 35.4, 0)]), GL, line=False, emissive=True, cast=False)
    if sm and sm[0] == 0:                                           # the charge: the antlers' sweep
        arc(cv, poll, 44, math.degrees(ha) - 200, math.degrees(ha) - 70, 0.8, GL0, depth=0.42)
    if sm and sm[0] == 1:                                           # the hooves come down: frost breaks from the ground
        arc(cv, poll, 46, math.degrees(ha) - 150, math.degrees(ha) - 20, 1.0, GL0, depth=0.42)
        for h_ in (Pz['fN'], Pz['fF']):
            for an, ln in ((-2.6, 13), (-2.0, 18), (-1.3, 20), (-0.8, 15), (-0.35, 11)):
                cv.add(cv.um([shard((h_[0] + 4 + math.cos(an) * 5, -1.5), an, ln, 1.8)]), GL0, line=False, emissive=True, cast=False)
    cv.glowc = GLOWC['glowwhite']; cv.glowa = Pz.get('glow', 115) * (0.35 + 0.65 * lit)
    b.points = dict(tip=hx(-8, -34) if not amt > 0.05 else tip, hand=foreN, head=poll, chest=hp(20, 0), eye=hx(9, -3))
    return b

def HP(**kw):
    d = dict(hip=(0, -92), grip=(0, 0), hr=0, hn=-62, hh=30, fN=(34, 0), fF=(26, 0), hN=(-38, 0), hF=(-30, 0), lk=1.0, sway=0.0, lit=1.0, ring=0.0, mist=1.0); d.update(kw); return d

HART_POSES = dict(
    guard=HP(),
    wind=HP(hip=(-8, -104), hr=-34, hn=-70, hh=44, fN=(40, -62), fF=(52, -78), hN=(-30, 0), hF=(-20, 0), sway=0.8),                 # it rears
    swing=HP(hip=(0, -100), hr=-16, hn=-40, hh=62, fN=(48, -34), fF=(56, -48), hN=(-32, 0), hF=(-22, 0), sway=-0.5),
    hit=HP(hip=(12, -86), hr=12, hn=-8, hh=74, fN=(50, 0), fF=(42, 0), hN=(-30, 0), hF=(-20, -4), sway=-1.2),                       # down on the hooves, the antlers through
    back=HP(hip=(6, -90), hr=6, hn=-30, hh=56, fN=(42, 0), fF=(34, 0), hN=(-32, 0), hF=(-24, 0), sway=-0.4),
    cast=HP(hip=(-2, -93), hr=-5, hn=-80, hh=-6, fN=(32, 0), fF=(38, -16), hN=(-38, 0), hF=(-30, 0), sway=0.5, ring=1.0, mist=1.6),
    hurt=HP(hip=(-10, -92), hr=-9, hn=-96, hh=8, fN=(22, 0), fF=(38, -18), hN=(-46, 0), hF=(-36, 0), sway=1.3, mist=0.4),
    dash=HP(hip=(6, -84), hr=4, hn=-14, hh=66, fN=(74, -12), fF=(62, -4), hN=(-78, -12), hF=(-66, -20), sway=-1.5, mist=1.5),
    block=HP(hip=(-4, -88), hr=5, hn=-24, hh=84, fN=(40, 0), fF=(30, 0), hN=(-44, 0), hF=(-34, 0), sway=0.1),
    kneel=HP(hip=(2, -62), hr=20, hn=-30, hh=64, fN=(16, 1), fF=(24, 1), hN=(-42, 0), hF=(-32, 0), sway=0.2, lit=0.45, mist=0.5),
    down=HP(hip=(0, -21), hr=2, hn=-4, hh=10, lk=0.72, fN=(60, -1), fF=(66, -9), hN=(4, -1), hF=(12, -8), lit=0.0, mist=0.0),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 1, 1.0),
)

WHITE_HART = dict(stance='custom', glow='glowwhite', pal=P(glow='glowwhite'), builder=hart, poses=HART_POSES, bob=0.9,
                  canvas=dict(W=760, H=540, ox=350, gy=470, k=1.38),
                  portrait=portrait_of(hart, dict(HART_POSES['guard'], mist=0.6), zoom=0.42, at=(0.42, 0.62)), body_box=dict(top=236, w=170, cx=6, cy=124))

# =====================================================================================
# Abbot Severin, the Unheard: gaunt, in vestments stiff with ice; a tall mitre; a crozier taller than he is, a great silent bell hung from its crook
# =====================================================================================
IRON = ramp('#0b0d16', '#141826', '#20263a', '#303a52', '#46546e', '#64748e', '#8e9eb4')

def severin(cv, spec, Pz, ph=0.0):
    """pose keys: hip (where he stands; its height is his breath), lean, head, kh (his height: under 1 he sinks), grip and wang (the crozier hand,
    the crozier's angle), off (the far hand), bsw (the bell's swing, degrees from hanging), cape (the cope's swing), lit, ring (the bell tolls unheard)"""
    b = _Body(); w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    lit = Pz.get('lit', 1.0); GL0 = R['cyan']; GL = _dim(GL0, lit); on = lit > 0.25
    hip = Pz['hip']; la = math.radians(Pz.get('lean', 0)); lying = abs(la) > 0.9
    h = 186 * Pz.get('kh', 1.0) - hip[1]; bw, sw = 34.0, 17.0
    B = (hip[0], -bw * 0.5 if lying else 0.0)
    def rp(x, y): return rot((x, y), la, B)
    def light(m, **kw):
        if on: cv.add(m, GL, line=False, emissive=True, **kw)
        else: cv.add(m, [VEST[0]], line=False)
    D = dark(VEST, 7, 0.78)
    # the cope's fall behind him
    ca = math.radians(Pz.get('cape', 0.0)) + la
    N = rp(-4, -h * 0.80)
    def cp(x, y, k=1.0, o=0.0):
        q = rot((x, y), ca * k); return _floor((N[0] + q[0] - w * 5 * k + 2.0 * k * sn(o), N[1] + q[1]), 0.5 if not lying else -1)
    L = h * 0.80
    cope = [cp(6, 0, 0), cp(-16, 2, 0), cp(-26, L * 0.3, .4, .5), cp(-34, L * 0.62, .8, 1.3), cp(-40, L * 0.98, 1.0, 2.2)]
    cope += ragged(cp(-40, L * 0.98, 1.0, 2.2), cp(-12, L * 1.0, 1.0, 3.0), 4, 9, 41, rot((0, -1), ca))[1:] + [cp(-6, L * 0.5, .5)]
    cm = cv.um([cope])
    cv.add(cm, D, round=11, contrast=0.9, bias=-0.06, frame=cv.fr(N, ca), noise=0.1, nscale=7, folds=[(0.08, 0.3, 0.15, ph), (0.22, 0.17, 0.08, 1 + ph * 0.7)])
    cv.add(band(cm, -1, 0, 3) & cm, dark(HEM, 5, 0.7), line=False, round=2, bias=-0.1, noise=0.05)
    # the far arm
    shF = rp(sw * 0.7, -h * 0.765)
    elF, g2, _ = _sleeve(cv, shF, Pz['off'], D, 36, 34, r=(8.0, 7.4, 10.0), bend=1, hang=22, cuff=dark(HEM, 5, 0.8), skin=dark(BONE, 6, 0.86), w=w, ph=ph + 2)
    # the robe, and the orphrey down its front: a pale band, marked with light
    robe, _ = _robe(cv, B, h, la, bw, sw, VEST, ph, w, seed=5, hem=HEM)
    orp = cv.um([[rp(4, -h * 0.82), rp(13, -h * 0.82), rp(21 + w * 2, 0.5), rp(9 + w * 2, 0.5)]]) & robe
    cv.add(orp, STOLE, line=False, round=3, bias=-0.14, noise=0.06, frame=cv.fr(B, la))
    cv.add(orp & ~ndi.binary_erosion(orp, iterations=max(1, int(_ps(cv)))), [STOLE[1]], line=False)
    mk = []
    for i in range(6):
        y = -h * (0.70 - 0.115 * i); x = 8.5 + (0.70 - (0.70 - 0.115 * i)) * 9.4
        mk += [[rp(x - 0.9, y - 5), rp(x + 0.9, y - 5), rp(x + 0.9, y + 5), rp(x - 0.9, y + 5)], [rp(x - 3.2, y - 2.4), rp(x + 3.2, y - 2.4), rp(x + 3.2, y - 0.8), rp(x - 3.2, y - 0.8)]]
    light(cv.um(mk) & orp)
    if not lying: icicles(cv, rp(-bw * 0.8, -h * 0.3), rp(-sw * 1.2, -h * 0.6), 4, 9, seed=3)
    # the mantle: a collar of hoarfrost over the shoulders
    mant = cv.um([jag(spline([rp(-sw * 1.7, -h * 0.75), rp(-sw * 1.2, -h * 0.835), rp(0, -h * 0.86), rp(sw * 1.3, -h * 0.83), rp(sw * 1.8, -h * 0.75), rp(sw * 1.3, -h * 0.70), rp(0, -h * 0.685), rp(-sw * 1.3, -h * 0.70)], 5), 3.6, 5)])
    cv.add(mant, SNOW, round=5, contrast=1.0, bias=-0.16, noise=0.22, nscale=2.6, seed=9, frame=cv.fr(N, la), dither=0.08)
    # the head: a gaunt face, a beard of icicles, the mitre
    hc = rp(4, -h * 0.80 - 17) if not Pz.get('hd') else Pz['hd']; ha = la * 0.4 + math.radians(Pz.get('head', 0)); z = 1.75
    def hd(x, y): return rot((x * z, y * z), ha, hc)
    HF = cv.fr(hc, ha)
    # lappets
    for i, (y0, o) in enumerate([(-4, 0.4), (-1, 1.6)]):
        r0 = hd(-8, y0); cs = [r0, _floor((r0[0] - 9 - w * 4, r0[1] + 12)), _floor((r0[0] - 14 - w * 7 + 2 * sn(o), r0[1] + 30))]
        cv.add(cv.um([ribbon(cs, [2.6, 2.8, 3.0])]), dark(STOLE, 6, 0.8), round=2, bias=-0.1, noise=0.04)
    cv.add(cv.ulimb(rp(3, -h * 0.82), hd(-0.5, 5), 6.0, 5.2), FROZEN, round=3, bias=-0.3, noise=0)                                             # the neck
    for i, (x, ln, wd) in enumerate([(1.0, 13, 1.7), (3.0, 19, 2.0), (5.0, 24, 2.2), (6.8, 20, 2.0), (8.2, 13, 1.6)]):                         # the beard
        crystal(cv, hd(x, 6.5), ha + math.radians(86 - 4 * i + 2 * sn(i)), ln, wd, None, RIME + [(255, 255, 255)], cast=False)
    face = cv.um([spline([hd(2, -8.4), hd(5.8, -6.8), hd(7.6, -3.6), hd(8.0, -1.0), hd(10.6, 1.9), hd(8.4, 2.9), hd(8.2, 4.6), hd(7.0, 8.6), hd(3, 9.4), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(face, FROZEN, round=8, contrast=0.9, bias=-0.14, noise=0.03, frame=HF)
    cv.add(cv.um([spline([hd(1.6, 1.4), hd(5.6, 2.4), hd(6.2, 6.4), hd(2.6, 7.4), hd(0.6, 4)], 4)]) & face, [FROZEN[1]], line=False)           # the hollow cheek
    cv.add(cv.um([spline([hd(3.4, -4.2), hd(7.8, -4.4), hd(8.0, -0.6), hd(4.0, 0.2)], 4)]) & face, [FROZEN[0]], line=False)                    # the socket
    if on: cv.add(cv.um([[hd(4.8, -2.9), hd(7.5, -3.1), hd(7.5, -1.3), hd(5.0, -1.1)]]) & face, GL, line=False, emissive=True)
    cv.add(cv.um([[hd(3.2, -5.4), hd(8.2, -5.9), hd(8.2, -4.7), hd(3.2, -4.3)]]) & face, RIME, line=False)                                    # a brow white with frost
    cv.add(cv.um([[hd(6.0, 5.0), hd(8.6, 4.8), hd(8.6, 5.6), hd(6.0, 5.8)]]) & face, [FROZEN[0]], line=False)                                  # the mouth: shut
    cv.add(cv.um([spline([hd(-3.6, 0.6), hd(-0.6, -5.6), hd(0.8, -1.0), hd(-0.4, 6.4), hd(-3.4, 6.6)], 4)]), RIME + [(255, 255, 255)], round=3, bias=-0.1, noise=0.1, nscale=2)   # white hair at the temple
    mit = cv.um([spline([hd(8.6, -6.6), hd(9.6, -11), hd(6.0, -19), hd(1.0, -27.5), hd(-1.6, -21), hd(-6.0, -27), hd(-9.6, -17), hd(-10.0, -8), hd(-9.0, -5.2), hd(-1, -6.6)], 5)])
    cv.add(mit, STOLE, round=8, contrast=1.0, bias=-0.14, noise=0.05, frame=HF)
    cv.add(cv.um([[hd(-10.6, -9.6), hd(10, -11.2), hd(9.6, -6.4), hd(-10.2, -5.0)]]) & mit, HEM, line=False, round=2, bias=-0.1, noise=0.04)
    cv.add(cv.um([[hd(-0.4, -26), hd(2.0, -26), hd(3.4, -11), hd(0.6, -10.8)]]) & mit, HEM, line=False, round=2, bias=-0.06, noise=0.04)
    light(cv.um([[hd(1.0, -19.5), hd(2.6, -17), hd(1.4, -14.5), hd(-0.2, -17)], [hd(4.6, -9.9), hd(6.2, -8.4), hd(4.8, -7.0), hd(3.2, -8.4)], [hd(-4.6, -8.9), hd(-3.0, -7.6), hd(-4.4, -6.2), hd(-6.0, -7.6)]]) & mit)
    rime(cv, mit, hc, w=2, seed=3, thr=0.0)
    # the crozier
    shN = rp(-sw * 0.5, -h * 0.76); g1 = reach(shN, Pz['grip'], 69); wa = math.radians(Pz.get('wang', -84))
    def wp(x, y=0): return (g1[0] + math.cos(wa) * x - math.sin(wa) * y, g1[1] + math.sin(wa) * x + math.cos(wa) * y)
    LT, LB = 112, 96
    cv.add(cv.ulimb(wp(-LB), wp(LT), 2.0, 1.8), IRON, round=2, bias=0.1, noise=0, linec=(10, 8, 18))
    cv.add(cv.um([[wp(-LB, -2.2), wp(-LB - 8, 0), wp(-LB, 2.2)]]), IRON, round=2, bias=0.16, noise=0)
    for x0 in (-LB + 3, -40, 20, 60, LT - 6): cv.add(cv.ulimb(wp(x0), wp(x0 + 3), 3.0, 3.0), HEM, round=2, bias=-0.06, noise=0)
    crook = [wp(LT, 0), wp(LT + 12, -2), wp(LT + 22, 5), wp(LT + 24, 16), wp(LT + 17, 25), wp(LT + 8, 24), wp(LT + 5, 17), wp(LT + 10, 13)]
    cv.add(cv.um([ribbon(crook, [2.2, 2.4, 2.4, 2.3, 2.1, 1.8, 1.4, 0.8], 6)]), IRON, round=2, bias=0.12, noise=0)
    light(cv.um(circles=[(*wp(LT + 10, 13), 1.9)]))
    K = wp(LT + 21, 20)
    if K[1] < -30 and abs(math.sin(wa)) > 0.5: icicles(cv, wp(LT + 8, 26), wp(LT + 20, 26), 3, 8, seed=8)
    # the bell: it hangs from the crook; it has no clapper
    ba = math.radians(Pz.get('bsw', 0.0) + 2.0 * sn(0.7)); zb = 0.78
    top = (K[0] + math.sin(-ba) * 7, K[1] + math.cos(ba) * 7)
    if top[1] > -44 * abs(math.cos(ba)) - 2: top = (top[0], -44 * abs(math.cos(ba)) - 2 - 18 * abs(math.sin(ba)))
    def bq(x, y): return rot((x * zb, (y + 52) * zb), ba, top)
    for t in (0.2, 0.5, 0.8): c = _lerp(K, top, t); cv.add(cv.um(circles=[(c[0], c[1], 1.3)]), IRON, round=1, bias=0.2, noise=0, cast=False)
    cv.add(cv.um(circles=[(*bq(0, -55), 4.0)]) & ~cv.um(circles=[(*bq(0, -55), 1.8)]), BELL, round=2, bias=0, noise=0)
    bell = cv.um([spline([bq(x, y) for x, y in BELLPTS], 6)])
    cv.add(bell, BELL, round=9, contrast=1.2, bias=-0.06, frame=cv.fr(top, ba), noise=0.09, nscale=4.5, grad=(-0.5, 0.07))
    cv.add(cv.um([ribbon([bq(-24, -2.6), bq(0, -0.6), bq(24, -2.6)], [1.5, 1.5, 1.5])]) & bell, BELL, line=False, round=2, bias=0.2, noise=0.04)
    for (y0, y1) in [(-7, -4.8), (-42.6, -41)]: cv.add(cv.um([ribbon([bq(-30, y0), bq(0, y1), bq(30, y0)], [0.6, 0.6, 0.6])]) & bell, [BELL[1]], line=False)
    light(cv.um([[bq(x, -27 - 3.4), bq(x + 2.2, -27), bq(x, -27 + 3.4), bq(x - 2.2, -27)] for x in (-8, -1, 6)]) & bell)
    rime(cv, bell, top, w=2, seed=5, thr=0.0)
    if abs(ba) < 0.6: icicles(cv, bq(-20, 2), bq(20, 2), 5, 8, seed=12)
    # the near arm over the shaft
    elN, g1, _ = _sleeve(cv, shN, g1, VEST, 36, 34, r=(8.4, 7.6, 10.4), bend=-1, hang=24, cuff=HEM, w=w, ph=ph)
    if not lying and elN[1] < -40: icicles(cv, (elN[0], elN[1] + 17), (g1[0] - 3, g1[1] + 22), 3, 8, seed=6)
    # the toll nobody hears: rings of light from the bell's mouth
    amt = _charge(Pz, 'ring'); bm = bq(0, 2)
    if amt > 0.05:
        for (k, th) in ((1.0, 2.0), (0.62, 1.6), (0.3, 1.2)):
            rx = (20 + 52 * amt) * k; ry = rx * 0.3; c = bq(0, 4 + 14 * amt * k)
            cv.add(cv.um([_ellipse(c, rx, ry, ba)]) & ~cv.um([_ellipse(c, rx - th, ry - th * 0.75, ba)]), GL, line=False, emissive=True, cast=False)
        light(cv.um([_ellipse(bq(0, 1.5), 17 * zb, 2.4, ba)]))
    sm = Pz.get('smear')
    if sm: arc(cv, g1, LT + 22, sm[0], sm[1], sm[2], GL0, depth=0.3)
    if Pz.get('slam', 0) > 0.5 and sm:                               # kneel: where the crozier lands the ground breaks into light
        gx = wp(LT + 20)[0]
        for an, ln in ((-2.7, 14), (-2.1, 22), (-1.5, 26), (-0.9, 20), (-0.4, 13)): cv.add(cv.um([shard((gx + math.cos(an) * 6, -1.5), an, ln, 2.2)]), GL0, line=False, emissive=True, cast=False)
    cv.glowc = GLOWC['cyan']; cv.glowa = Pz.get('glow', 115) * (0.35 + 0.65 * lit)
    b.points = dict(tip=bm, hand=g1, head=hc, chest=rp(4, -h * 0.55), eye=hd(6.2, -2.2), bell=bq(0, -26))
    return b

def SV(**kw):
    d = dict(hip=(0, 0), lean=3, head=0, kh=1.0, wang=-84, bsw=0.0, cape=0.0, sway=0.0, lit=1.0, ring=0.0, slam=0); d.update(kw); return d

SEVERIN_POSES = dict(
    guard=SV(grip=(34, -97), off=(30, -72)),
    wind=SV(hip=(-6, 0), lean=-8, head=4, grip=(-6, -168), wang=-128, off=(10, -150), bsw=-24, cape=-8, sway=0.8),
    swing=SV(hip=(4, 0), lean=9, head=-2, grip=(24, -178), wang=-66, off=(40, -160), bsw=30, cape=8, sway=-0.6),
    hit=SV(hip=(12, 0), lean=20, head=-6, grip=(58, -92), wang=24, off=(46, -110), bsw=-28, cape=4, sway=-1.3, slam=1),
    back=SV(hip=(6, 0), lean=13, head=-2, grip=(48, -96), wang=4, off=(40, -104), bsw=-10, cape=8, sway=-0.4),
    cast=SV(hip=(-2, 0), lean=-4, head=-12, grip=(30, -158), wang=-88, off=(52, -150), bsw=14, cape=-6, sway=0.5, ring=1.0),
    hurt=SV(hip=(-10, 0), lean=-14, head=14, grip=(6, -112), wang=-112, off=(-10, -128), bsw=-30, cape=-22, sway=1.4),
    dash=SV(hip=(10, 0), lean=24, head=-12, kh=0.95, grip=(26, -92), wang=-14, off=(56, -100), bsw=34, cape=12, sway=-1.6),
    block=SV(hip=(-3, 0), lean=0, head=4, grip=(36, -104), wang=-90, off=(38, -138), bsw=6),
    kneel=SV(hip=(-4, 0), lean=12, head=26, kh=0.62, grip=(40, -97), wang=-86, off=(14, -22), bsw=4, cape=6, sway=0.3, lit=0.45),
    down=SV(hip=(60, 0), lean=-86, head=-8, grip=(-30, -5), wang=2, off=(-70, -8), bsw=84, cape=0, lit=0.0),
    smear_swing=(-200, -66, 0.6), smear_hit=(-110, 24, 0.9),
)

SEVERIN = dict(stance='custom', glow='cyan', pal=P(glow='cyan'), builder=severin, poses=SEVERIN_POSES, bob=1.0,
               canvas=dict(W=900, H=640, ox=400, gy=560, k=1.38),
               portrait=portrait_of(severin, SEVERIN_POSES['guard'], zoom=0.5, at=(0.44, 0.56)), body_box=dict(top=290, w=130, cx=4, cy=140))

# ~~~ more foes are added above this line ~~~
CAST = dict(bell_wraith=BELL_WRAITH, frost_novice=FROST_NOVICE, snow_wolf=SNOW_WOLF, the_choir=THE_CHOIR, white_hart=WHITE_HART, severin=SEVERIN)
