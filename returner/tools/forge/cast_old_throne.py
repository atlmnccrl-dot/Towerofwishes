# The Moon-Throne and the last fight, redrawn in the forge from the older cut-out sprites
# (assets/chars/act4, act5). The designs are the old ones; only the drawing is new.
#   lantern_bearer  (a hooded, masked attendant in crimson with a lantern on a crook)
#   hollow_knight   (a faceless knight in dark plate, wild black hair, a long thin sword)
#   collector_mask  (a cracked white mask that floats, weeping red, over a torn crimson veil)
#   moon_moth       (a ragged violet moth, a crimson spot on each wing)
#   collector       (the Moon-Throne's keeper: hood and mask, fur and gold, four arms, four lanterns, a crimson halo)
#   unreturned      (the king who never came back: hood and crown, fur, grey plate, a starry cloak, a pale great sword)
#   unreturned_p3   (the same, coming apart: gold light in the cracks)
from kit import *
import kit, stances
from stances import F

def P(**kw): return kw

class _Pts:
    def __init__(s): s.points = {}

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _fl(p, y=-1.2): return (p[0], min(p[1], y))
def _hot(GL): return [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]
def _dimmed(P_): return P_.get('dim', 0) > 0.5
def _gather(P_):
    """0..1 through the cast frames (0 when not casting)"""
    return max(0.05, min(1.0, (P_.get('glow', 150) - 140) / 95.0)) if P_.get('gather') else 0.0

def _line(cv, pts, r):
    out = np.zeros((cv.H, cv.W), bool)
    for a, b in zip(pts, pts[1:]): out |= cv.ulimb(a, b, r, r)
    return out

def _union(cv):
    A = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts:
        if not p.get('emissive'): A |= p['mask']
    return A

def arc(cv, o, r, a0, a1, k, GL, depth=0.36):
    """the trail of a strike: an arc about o, thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); n = 18; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((o[0] + math.cos(a) * r, o[1] + math.sin(a) * r)); inner.append((o[0] + math.cos(a) * (r - r * depth * th), o[1] + math.sin(a) * (r - r * depth * th)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(o, 0), dither=0.2, cast=False)

def mote(cv, c, r, GL):
    if c[1] < -1 and r > 0.45: cv.add(cv.um(circles=[(c[0], c[1], r)]), GL, line=False, emissive=True, cast=False, noise=0)

def darken(cv, f=0.7, n0=0):
    for p in cv.parts[n0:]:
        if not p.get('emissive'): p['ramp'] = dark(p['ramp'], len(p['ramp']), f)

def giant(S, after=None):
    """the kit's figure drawn larger (every part with it); `after(f)` adds what the kit cannot"""
    def build(cv, spec, Pz, ph=0.0):
        bust = Pz.get('bust')
        if not bust: cv.frame(cv.ox, cv.gy, cv.k * S); cv.ps = getattr(cv, 'ps', 1.0) * S
        f = after(cv, spec, Pz, ph) if after else figure(cv, spec, Pz, ph)
        if not bust: f.points = {k: (v[0] * S, v[1] * S) for k, v in f.points.items()}
        return f
    return build

def portrait_at(builder, pose, at, kk=2.3):
    """a portrait of a creature that is not a person: the unit point `at` in the middle of the card"""
    def por(spec, k, W, H):
        cv = Cv(W, H); cv.ps = kk / 1.38
        cv.frame(W * 0.5 - at[0] * kk, H * 0.47 - at[1] * kk, kk)
        f = builder(cv, spec, dict(pose, glow=140, bust=1), 0.9)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])
    return por

RED = R['glowred']
BONE = ramp('#4a4060', '#7a7088', '#aaa2ae', '#d2ccd0', '#ece8e6', '#fffdf8')
VOID = ramp('#0b0816', '#110d20', '#18132c', '#201a3a', '#2a2248', '#342b56')
GOLDC = ramp('#5a3210', '#8a5416', '#b87a1e', '#dca234', '#f4c95c', '#ffe9a0')
TEAR = ramp('#7a1030', '#a81840', '#d02850')

# =====================================================================================
# the white mask (the Lantern Bearer and the Collector wear it under a hood)
# =====================================================================================
def worn_mask(f):
    cv, hd = f.cv, f.hd; lit = not _dimmed(f.P)
    m = cv.um([spline([hd(3.4, -8.8), hd(7.6, -7.4), hd(9.9, -3.2), hd(10.3, 1.4), hd(8.9, 6.0), hd(5.8, 9.6), hd(2.6, 8.8), hd(0.8, 4.2), hd(0.4, -3), hd(1.2, -7)], 6)])
    cv.add(m, BONE, round=6, contrast=0.9, bias=0.02, noise=0.03, frame=f.HF)
    cv.add(cv.um([[hd(0.4, -8), hd(2.8, -8.6), hd(2.6, 9), hd(0.6, 8)]]) & m, [BONE[2]], line=False, cast=False)                      # the side that turns away
    eyes = cv.um([[hd(3.6, -2.8), hd(6.0, -2.2), hd(5.8, -0.6), hd(3.8, -1.2)], [hd(7.4, -2.3), hd(9.6, -3.0), hd(9.6, -1.4), hd(7.6, -0.7)]]) & m
    cv.add(eyes, [(24, 12, 34)], line=False)
    marks = cv.um([[hd(4.2, -0.2), hd(5.4, 0.0), hd(5.9, 5.2), hd(5.1, 5.2)], [hd(8.0, -0.2), hd(9.2, -0.5), hd(8.8, 4.6), hd(8.0, 4.6)],
                   [hd(6.2, -8.0), hd(7.2, -7.8), hd(6.9, -4.2), hd(6.3, -4.2)]]) & m
    if lit: cv.add(marks, RED, line=False, emissive=True)
    else: cv.add(marks, [TEAR[0]], line=False)

def tall_hood(f, pal='cloth', peak=1.0):
    """a raised hood that comes to a point, and the mask in its shadow"""
    cv, hd, N = f.cv, f.hd, f.neck; C = f.pal(pal)
    m = cv.um([spline([hd(9.4, -5.8), hd(7.2, -11.8), hd(1.6, -15.5 - 2 * peak), hd(-5, -15 - 6 * peak), hd(-6.5, -12.5 - 2 * peak), hd(-10.6, -9), hd(-13, -2),
                       (N[0] - 11, N[1] + 6), (N[0] - 2, N[1] + 7), hd(-0.6, 8), hd(0.4, 2), hd(1.4, -4.4), hd(5, -6.2)], 6)])
    cv.add(m, C, round=7, bias=-0.12, frame=f.HF, noise=0.08, folds=[(math.radians(60), 0.7, 0.12, 0.4)])
    cv.add(cv.um([spline([hd(9.6, -5.4), hd(6.8, -11), hd(3.6, -4.6), hd(1.6, 1.6), hd(2.8, 2), hd(4.8, -3.4), hd(7.6, -3.8)], 5)]) & m, dark(C), line=False, bias=-0.1, noise=0.04)
    worn_mask(f)

# =====================================================================================
# lanterns
# =====================================================================================
def lantern(cv, top, s, GL, lit=1.0, g=0.0, frame_pal=GOLDC):
    """a small caged lantern hanging from `top`; returns the middle of its light"""
    top = (top[0], min(top[1], -15.5 * s))
    def q(x, y): return (top[0] + x * s, top[1] + y * s)
    ring = cv.um(circles=[(*q(0, 1.2), 1.7 * s)]) & ~cv.um(circles=[(*q(0, 1.2), 0.8 * s)])
    cv.add(ring, frame_pal, round=1, bias=0.0, noise=0)
    cage = cv.um([[q(-2.2, 2.6), q(2.2, 2.6), q(4.2, 5.2), q(4.2, 10.6), q(2.6, 13.2), q(-2.6, 13.2), q(-4.2, 10.6), q(-4.2, 5.2)]])
    cv.add(cage, frame_pal, round=3, contrast=1.1, bias=-0.08, noise=0.03)
    pane = cv.um([[q(-2.9, 5.6), q(2.9, 5.6), q(2.9, 10.4), q(-2.9, 10.4)]])
    if lit > 0.3:
        cv.add(pane, GL, line=False, emissive=True, round=3, bias=-0.1, noise=0)
        cv.add(cv.um([[q(0, 6.0), q(1.9, 8.0), q(0, 10.0), q(-1.9, 8.0)]]), [(255, 255, 255)], line=False, emissive=True)
        if g > 0:
            cv.add(cv.um(circles=[(*q(0, 8), (3.2 + 4.0 * g) * s)]), GL, line=False, emissive=True, round=4, bias=0.1, noise=0, cast=False)
            cv.add(cv.um(circles=[(*q(0, 8), (1.2 + 2.2 * g) * s)]), [(255, 255, 255)], line=False, emissive=True, cast=False)
    else: cv.add(pane, [(30, 22, 44)], line=False)
    cv.add(cv.um([[q(-0.5, 5.6), q(0.5, 5.6), q(0.5, 10.4), q(-0.5, 10.4)]]) & ~(pane if lit > 0.3 else ~pane), frame_pal, line=False, noise=0)
    cv.add(cv.um([[q(-3.2, 13.2), q(3.2, 13.2), q(2.0, 14.8), q(-2.0, 14.8)]]), frame_pal, round=1, bias=-0.1, noise=0)
    return q(0, 8)

# =====================================================================================
# Lantern Bearer
# =====================================================================================
LB_ROBE = ramp('#2a0a1e', '#45102c', '#66183a', '#8a2148', '#ac2f58', '#c84c70', '#e07c94')
LB_HOOD = ramp('#0f0c1e', '#19152e', '#262042', '#362e5a', '#4a4074', '#64588f', '#8478a8')
LB_DARK = ramp('#160c18', '#261424', '#3a1e32', '#522c42', '#6e4054', '#8c5a68')
LB_WOOD = ramp('#1c1016', '#301a1e', '#4a2a26', '#684030', '#885a40')

def w_lantern_pole(f, L=50, down=44):
    cv, wp = f.cv, f.wp; lit = not _dimmed(f.P); g = _gather(f.P)
    cv.add(cv.ulimb(wp(-down), wp(L), 1.25, 1.1), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -5, 7, L - 6): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    hook = cv.um([ribbon([wp(L - 1, 0), wp(L + 6, 0.6), wp(L + 9.4, 5), wp(L + 7, 9.6), wp(L + 3, 9.4)], [1.2, 1.3, 1.3, 1.2, 0.8])])
    cv.add(hook, f.pal('trim'), round=2, bias=-0.04, noise=0)
    e = wp(L + 3, 9.4)
    top = (e[0], min(e[1] + 2.5, -15.5))
    if top[1] - e[1] > 0.5: cv.add(cv.ulimb(e, top, 0.5, 0.5), [f.pal('trim')[1]], line=False, cast=False)
    c = lantern(cv, top, 1.0, RED, lit=1.0 if lit else 0.0, g=g)
    if lit and f.P.get('smear'): g = max(g, 0.5)
    f.points['tip'] = c; f.reach = math.hypot(c[0] - f.g1[0], c[1] - f.g1[1]) + 3
    if g > 0:
        for i in range(int(3 + 6 * g)):
            a = i * 1.1 + f.ph; r = (17 - 8 * g) * (0.7 + 0.3 * math.sin(i * 2.1))
            mote(cv, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r), 1.2 if i % 2 else 0.8, RED)

def bearer_hood(f): tall_hood(f, 'cloth', peak=1.0)

def bearer(cv, spec, Pz, ph=0.0):
    f = figure(cv, spec, Pz, ph)
    if _dimmed(Pz): darken(cv, 0.72)
    return f

_ST = stances.STAFF
BEARER_POSES = dict(_ST,
    wind=dict(_ST['wind'], grip=(-2, -54), wang=-126),
    swing=dict(_ST['swing'], grip=(14, -58), wang=-66),
    hit=dict(hip=(7, -38), lean=20, footF=(21, F), footB=(-16, F), head=-6, grip=(26, -44), wang=-14, lead=None, off=(14, -40), sway=-1.0),
    back=dict(_ST['back'], grip=(22, -44), wang=-40),
    cast=dict(_ST['cast'], gather=1),
    down=dict(_ST['down'], dim=1),
    smear_swing=(-150, -52, 0.7), smear_hit=(-96, 0, 1.0))

LANTERN_BEARER = dict(stance='staff', poses=BEARER_POSES, builder=bearer, glow='glowred',
    pal=P(armor=LB_ROBE, robe=LB_ROBE, sleeve=LB_ROBE, cloth=LB_HOOD, trim=GOLDC, skin=VOID, hair='hblack', steel='steel', leather=LB_DARK, suit='suit',
          wood=LB_WOOD, boot=LB_DARK, glove=LB_DARK, glow='glowred'),
    cape=('cloak', P(pal='cloth', L=0.98, flow=0.5, teeth=10, seed=13)), hair='bald', body=('robe', {}), skirt=P(pal='robe'),
    weapon=(w_lantern_pole, {}), arms='wide', pauldron=None, legs='feet', face=P(eye=[(20, 12, 30)]), belt=P(pouch=False), headgear=[bearer_hood],
    build=P(bulk=0.96, shoulders=0.96),
    render=dict(rimc=(255, 150, 160)), bg=((74, 30, 58), (26, 14, 34)), edge=(255, 120, 140))

# =====================================================================================
# Hollow Knight
# =====================================================================================
HK_ARM = ramp('#121019', '#1d1b28', '#2c2a3a', '#403e50', '#58566a', '#757388', '#9a98aa', '#c4c2d0')
HK_TRIM = ramp('#24222e', '#3a3848', '#565466', '#787688', '#a09eae', '#cccad6')
HK_CLOAK = ramp('#0a0814', '#120e20', '#1b1530', '#261e42', '#342a56', '#463a6c')
HK_DARK = ramp('#0c0a12', '#16131e', '#221e2c', '#302a3c', '#423a50', '#584e66')
HK_STEEL = ramp('#1c1a2a', '#343246', '#545268', '#7c7a90', '#aaa8ba', '#dcdae6')
HK_HAIR = ramp('#07060e', '#0e0c18', '#171426', '#221e36', '#302a4a', '#443c62')

def hollow_head(f):
    """nothing where the face was; the hair it still has stands in wild points"""
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.3, -0.8), hd(9.4, 1.5), hd(8.4, 3.0), hd(8.4, 4.8), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(m, VOID, round=7, contrast=0.7, bias=-0.2, noise=0.02, frame=f.HF)
    for (x0, y0, x1, y1, wd, o) in [(-6, -11, -17, -22, 3.2, 0.2), (-10, -5, -25, -8, 3.4, 1.5), (3, -12, 2, -22, 2.6, 2.2), (-9, 2, -21, 4, 2.8, 2.9)]:
        b = hd(x0, y0); t = hd(x1, y1); t = (t[0] + f.w * 4, t[1] + 1.2 * f.sn(o))
        cv.add(cv.um([ribbon([b, ((b[0] + t[0]) / 2, (b[1] + t[1]) / 2 - 1.0), t], [wd, wd * 0.8, 0.2])]), f.pal('hair'), round=3, bias=-0.1, noise=0.04, frame=f.HF)
    hair_top(f, 'spiky', 'hair')
    cv.add(cv.um([[hd(7.0, -5.0), hd(11.6, -1.0), hd(8.4, -3.0), hd(7.8, 0.6), hd(5.6, -3.6)], [hd(3.4, -4.6), hd(5.4, -3.6), hd(4.6, 2.6), hd(2.6, -1.0)]]), f.pal('hair'), round=3, bias=-0.06, noise=0.04, frame=f.HF)

def hk_wisp(f): hair_back(f, 'wisp', 'hair')

def hk_glints(f):
    if _dimmed(f.P): return
    cv, tor = f.cv, f.tor; TL = f.TL
    ms = [[tor(2.0, -TL + 11), tor(3.6, -TL + 10.6), tor(4.0, -TL + 12.6), tor(2.4, -TL + 13)], [tor(6.6, -TL + 15.4), tor(8.0, -TL + 15.2), tor(8.2, -TL + 16.8), tor(6.8, -TL + 17)]]
    cv.add(cv.um(ms), RED, line=False, emissive=True)
    k = f.knF
    cv.add(cv.um([[(k[0] + 1, k[1] + 3.4), (k[0] + 2.6, k[1] + 3.4), (k[0] + 2.6, k[1] + 5.0), (k[0] + 1, k[1] + 5.0)]]), RED, line=False, emissive=True)

def w_longsword(f, L=68, wide=1.9):
    """long and thin, plain dark steel; one red glint at the guard"""
    cv, wp = f.cv, f.wp; lit = not _dimmed(f.P)
    cv.add(cv.ulimb(wp(-8), wp(2), 1.3, 1.3), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um([[wp(-11.4, 0), wp(-9.2, -2.0), wp(-7.4, 0), wp(-9.2, 2.0)]]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.um([[wp(2, -6.0), wp(3.2, -6.6), wp(5.0, -1.6), wp(5.0, 1.6), wp(3.2, 6.6), wp(2, 6.0)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    m = cv.um([[wp(4.6, -wide), wp(L * 0.84, -wide * 0.8), wp(L + 6, 0), wp(L * 0.84, wide * 0.8), wp(4.6, wide)]])
    cv.add(m, f.pal('steel'), round=3, contrast=1.25, bias=-0.08, frame=f.WF, noise=0.06, tex=lambda uu, vv: -0.07 * vv)
    cv.add(cv.um([[wp(8, -0.4), wp(L * 0.78, -0.3), wp(L * 0.78, 0.3), wp(8, 0.4)]]) & m, [f.pal('steel')[1]], line=False)
    if lit:
        cv.add(cv.um([[wp(6, -1.0), wp(9.6, -0.8), wp(9.6, 0.8), wp(6, 1.0)]]) & m, RED, line=False, emissive=True)
        g = _gather(f.P)
        if g > 0:
            cv.add(cv.um([[wp(9.6, -0.6), wp(9.6 + (L - 8) * g, -0.5), wp(9.6 + (L - 8) * g, 0.5), wp(9.6, 0.6)]]) & m, RED, line=False, emissive=True)
            if g > 0.8:
                t = wp(L + 4, 0)
                cv.add(cv.um([[(t[0] - 7, t[1]), (t[0], t[1] - 1.4), (t[0] + 7, t[1]), (t[0], t[1] + 1.4)], [(t[0], t[1] - 8), (t[0] + 1.4, t[1]), (t[0], t[1] + 8), (t[0] - 1.4, t[1])]]),
                       RED, line=False, emissive=True, cast=False)
    f.points['tip'] = wp(L + 5, 0); f.reach = L + 6

def knight(cv, spec, Pz, ph=0.0):
    f = figure(cv, spec, Pz, ph)
    if _dimmed(Pz): darken(cv, 0.7)
    return f

_SW = stances.SWORD
KNIGHT_POSES = dict(_SW,
    guard=dict(hip=(0, -35), lean=22, footF=(28, F), footB=(-30, F), head=-6, grip=(20, -31), wang=22, lead=None, off=(-10, -28), sway=0.0),    # low, the point forward and down
    cast=dict(_SW['cast'], gather=1),
    down=dict(_SW['down'], dim=1))

HOLLOW_KNIGHT = dict(stance='sword', poses=KNIGHT_POSES, builder=knight, glow='glowred',
    pal=P(armor=HK_ARM, cloth=HK_CLOAK, trim=HK_TRIM, skin=VOID, hair=HK_HAIR, steel=HK_STEEL, leather=HK_DARK, suit='suit', glow='glowred'),
    cape=('cloak', P(pal='cloth', L=0.92, teeth=12, seed=37)), hair='bald', body=('plate', {}), tail=(True, P(pal='cloth', L=0.9)),
    weapon=(w_longsword, {}), collar=('scarf', P(pal='cloth', big=1.25)), arms='plate', pauldron='lames', legs='greaves',
    face=P(eye=[(10, 8, 18)]), belt=P(pouch=False), behind=[hk_wisp], mid=[hk_glints], headgear=[hollow_head],
    render=dict(rimc=(190, 186, 214)), bg=((56, 50, 78), (20, 16, 32)), edge=(214, 100, 150))

# =====================================================================================
# Collector's Mask: a cracked white mask, floating; a torn crimson veil hangs from behind it
# =====================================================================================
MV = ramp('#2a0818', '#460e26', '#6a1636', '#8e2046', '#b02c56', '#cc4a6e')
MV_FAR = dark(MV, 6, 0.66)

def mask_foe(cv, spec, Pz, ph=0.0):
    """pose keys: hip (the mask's middle), tilt (degrees, + nods forward), drift (how far the veil trails: - behind), drop (its length),
    open (the eyes: 0 shut, 1 open and lit), wrap (1: the veil drawn up before the mask), gather, dim"""
    o = _Pts(); sn = lambda q=0.0: math.sin(ph + q)
    C = Pz['hip']; ta = math.radians(Pz.get('tilt', 0)); dim = _dimmed(Pz); g = _gather(Pz); w = Pz.get('sway', 0.0)
    drift, drop, opn = Pz.get('drift', -6), Pz.get('drop', 60), Pz.get('open', 0.0)
    if Pz.get('bust'): drop = 30
    def mp(x, y): return (C[0] + rot((x, y), ta)[0], C[1] + rot((x, y), ta)[1])
    MF = cv.fr(C, ta)
    # the veil
    strands = [(-12, 2, 0.74, 5.5, 1), (10, 4, 0.66, 5.0, 1), (-7, 8, 0.92, 7.0, 0), (6, 9, 0.84, 6.4, 1), (-2, 10, 1.0, 7.6, 0), (2, 6, 0.6, 5.6, 0)]
    def veil(sel):
        for i, (x, y, ln, wd, far) in enumerate(strands):
            if far != sel: continue
            a = mp(x, y); t = (C[0] + x * 1.25 + drift * (0.5 + 0.5 * ln) - w * 6 * ln + 2.2 * sn(i * 1.3), C[1] + y + drop * ln)
            m1 = (a[0] + (t[0] - a[0]) * 0.3 + 1.4 * sn(i + 0.6), a[1] + (t[1] - a[1]) * 0.36)
            m2 = (a[0] + (t[0] - a[0]) * 0.72 - 2.4 * sn(i + 1.7), a[1] + (t[1] - a[1]) * 0.72)
            cs = [_fl(q_, -1.6) for q_ in (a, m1, m2, t)]
            if cs[3][1] >= -1.7: cs[3] = (cs[3][0] + drift * 0.5 - 6, -1.6)                   # what reaches the floor lies along it
            rb = ribbon(cs, [wd * 0.9, wd, wd * 0.62, 0.3], 7)
            cv.add(cv.um([jag(rb, 1.5, 11 + i, every=2)]), MV_FAR if far else MV, round=5, contrast=0.9, bias=-0.08, noise=0.12, nscale=4, seed=i,
                   frame=cv.fr(a, math.atan2(t[1] - a[1], t[0] - a[0])), folds=[(math.pi / 2, 0.5, 0.12, ph + i)])
            if i % 2 == 0 and not Pz.get('bust'):
                q = _fl((cs[3][0] - 3 + 1.5 * sn(i), cs[3][1] + 4), -1.4)
                cv.add(cv.um([[(q[0] - 2.2, q[1] - 0.8), (q[0] + 1.2, q[1] - 1.6), (q[0] + 1.8, q[1] + 1.0)]]), MV_FAR, round=2, noise=0)
    veil(1)
    if not Pz.get('wrap'): veil(0)
    # gold threads from its temples
    for (x, y, ln) in [(-12.6, -3, 17), (12.2, -5, 15)]:
        a = mp(x, y); b = _fl((a[0] - w * 2 + 0.8 * sn(x), a[1] + ln), -2.5)
        cv.add(cv.ulimb(a, b, 0.5, 0.5), [GOLDC[3]], line=False, cast=False)
        cv.add(cv.um(circles=[(b[0], b[1], 1.3)]), GOLDC, round=1, bias=0.1, noise=0)
    # the mask
    m = cv.um([spline([mp(0, -20), mp(8, -17.4), mp(12.6, -8), mp(13.2, 2), mp(10.4, 12), mp(4.6, 19), mp(-1.6, 19.6), mp(-8, 13.4), mp(-12.2, 3), mp(-12.2, -8), mp(-7.4, -17)], 7)])
    cv.add(m, BONE if not dim else dark(BONE, 6, 0.66), round=10, contrast=0.9, bias=0.0, noise=0.04, frame=MF, grad=(math.pi, 0.05))
    ink = (40, 26, 48)
    ck = [mp(-2.6, -20), mp(-1.2, -15), mp(-3.2, -11.4), mp(-0.6, -8), mp(-1.8, -4.6)]
    cv.add((_line(cv, ck, 0.55) | _line(cv, [mp(-3.2, -11.4), mp(-6.4, -9.4), mp(-7.4, -6.4)], 0.4) | _line(cv, [mp(-0.6, -8), mp(2.6, -9.6)], 0.4)) & m, [ink], line=False)
    if Pz.get('crack'): cv.add(_line(cv, [mp(-1.8, -4.6), mp(0.4, 0), mp(-1.4, 5), mp(1, 10)], 0.5) & m, [ink], line=False)
    for ex in (-2.6, 7.4):                                                                    # brows, eyes, the tears
        s = 0.86 if ex > 0 else 1.0
        cv.add(cv.um([ribbon([mp(ex - 3.6 * s, -5.6), mp(ex, -7.0), mp(ex + 3.6 * s, -5.8)], [0.4, 0.65, 0.4])]) & m, [BONE[2]], line=False)
        if opn > 0.5 and not dim:
            eye = cv.um([spline([mp(ex - 3.4 * s, -2.2), mp(ex, -4.2), mp(ex + 3.4 * s, -2.4), mp(ex, -0.6)], 5)]) & m
            cv.add(eye, [ink], line=False)
            cv.add(cv.um([spline([mp(ex - 2.0 * s, -2.3), mp(ex, -3.4), mp(ex + 2.0 * s, -2.4), mp(ex, -1.3)], 4)]) & eye, RED, line=False, emissive=True)
        else:
            cv.add(cv.um([ribbon([mp(ex - 3.4 * s, -3.0), mp(ex, -1.6), mp(ex + 3.4 * s, -3.2)], [0.45, 0.8, 0.45])]) & m, [ink], line=False)
        tear = cv.um([ribbon([mp(ex - 0.4, -1.0), mp(ex - 0.2, 3.6), mp(ex + 0.5, 8.4 + 1.0 * sn(ex))], [0.7, 0.85, 0.3])]) & m
        if dim: cv.add(tear, [TEAR[0]], line=False)
        else: cv.add(tear, RED if (opn > 0.5 or g > 0) else TEAR, line=False, emissive=True, bias=-0.1, noise=0)
    cv.add(cv.um([ribbon([mp(3.4, -1), mp(4.6, 4.6), mp(3.2, 5.6)], [0.3, 0.45, 0.3])]) & m, [BONE[2]], line=False)                      # the nose
    cv.add(cv.um([ribbon([mp(0.2, 11.8), mp(3.2, 11.0), mp(6.2, 11.9)], [0.35, 0.55, 0.35])]) & m, [ink], line=False)                     # the mouth
    if Pz.get('wrap'): veil(0)
    tip = mp(22, 0)
    if not dim:
        sm = Pz.get('smear')
        if sm: arc(cv, mp(-4, 0), 30, math.degrees(ta) + sm[0], math.degrees(ta) + sm[1], sm[2], RED)
        if g > 0:
            c = mp(24, -2)
            cv.add(cv.um(circles=[(c[0], c[1], 2.0 + 5.4 * g)]), RED, line=False, emissive=True, round=4, bias=0.1, noise=0, cast=False)
            cv.add(cv.um(circles=[(c[0], c[1], 0.8 + 2.4 * g)]), [(255, 255, 255)], line=False, emissive=True, cast=False)
            for i in range(int(3 + 7 * g)):
                a = i * 0.9 + ph; r = (17 - 7 * g) * (0.7 + 0.3 * math.sin(i * 2.1))
                mote(cv, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r), 1.3 if i % 2 else 0.8, RED)
            tip = c
    cv.glowc = GLOWC['glowred']; cv.glowa = 0 if dim else Pz.get('glow', 115)
    o.points.update(head=mp(0, -8), chest=mp(0, 8), eye=mp(4, -2.6), tip=tip, hand=mp(12, 4))
    return o

def MK(**kw):
    d = dict(hip=(0, -74), grip=(12, -70), tilt=0, drift=-6, drop=62, open=0.0, sway=0.0)
    d.update(kw); d['grip'] = (d['hip'][0] + 12, d['hip'][1] + 4); return d

MASK_POSES = dict(
    guard=MK(),
    wind=MK(hip=(-10, -82), tilt=-20, drift=8, drop=66, open=1.0, sway=0.6),
    swing=MK(hip=(6, -74), tilt=12, drift=-18, open=1.0, sway=-0.6),
    hit=MK(hip=(24, -62), tilt=30, drift=-32, drop=54, open=1.0, sway=-1.2),
    back=MK(hip=(12, -68), tilt=14, drift=-16, open=1.0, sway=-0.4),
    cast=MK(hip=(-3, -80), tilt=-7, drift=-2, drop=66, open=1.0, gather=1, sway=0.4),
    hurt=MK(hip=(-13, -72), tilt=-30, drift=18, drop=58, crack=1, sway=1.2),
    dash=MK(hip=(18, -56), tilt=38, drift=-38, drop=46, open=1.0, sway=-1.5),
    block=MK(hip=(-2, -68), tilt=10, drift=2, drop=56, wrap=1),
    kneel=MK(hip=(-2, -32), tilt=24, drift=-10, drop=30, crack=1, sway=0.3),
    down=MK(hip=(0, -15), tilt=78, drift=-20, drop=12, crack=1, dim=1),
    smear_swing=(-80, -10, 0.7), smear_hit=(-50, 46, 1.0))

COLLECTOR_MASK = dict(stance='custom', glow='glowred', pal=P(glow='glowred'), builder=mask_foe, poses=MASK_POSES, bob=2.2,
    portrait=portrait_at(mask_foe, MK(hip=(0, -74)), (0, -72), 2.9),
    canvas=dict(W=420, H=330, ox=190, gy=290, k=1.38), body_box=dict(top=132, w=42, cx=0, cy=100),
    render=dict(rimc=(255, 170, 180)), bg=((84, 30, 56), (28, 12, 30)), edge=(255, 110, 140))

# =====================================================================================
# Moon Moth
# =====================================================================================
MW = ramp('#221e40', '#353060', '#4c4680', '#67619e', '#857fb8', '#a8a3d0', '#cdc9e6')
MW_FAR = dark(MW, 7, 0.76)
MB = ramp('#3c3048', '#5e4c62', '#86707e', '#ae969c', '#d2bfc0', '#efe4e0')
MFUR = ramp('#3a3558', '#5d5884', '#8a86b0', '#b9b6d6', '#e2e0f2', '#ffffff')
W_UP = [(0, -3), (6, -12), (14, -21), (24, -30), (36, -36), (46, -37), (42, -30), (51, -28), (45, -21), (53, -16), (44, -11), (48, -4), (38, -4), (40, 3), (30, 0), (28, 7), (19, 2), (14, 7), (8, 2), (2, 4)]
W_LO = [(0, -1), (10, 0), (22, 3), (32, 9), (38, 17), (31, 18), (36, 27), (28, 25), (30, 35), (22, 30), (21, 40), (14, 31), (10, 36), (8, 25), (3, 26), (2, 12)]

def moth(cv, spec, Pz, ph=0.0):
    """pose keys: hip (the thorax), lean (the body's tilt from upright), wu / wl (how far the upper and lower wings are raised, degrees),
    ws (how wide they are open: the beat), still (1: no beat), dust, gather, dim"""
    o = _Pts(); sn = lambda q=0.0: math.sin(ph + q)
    H = Pz['hip']; la = math.radians(Pz.get('lean', 8)); dim = _dimmed(Pz); g = _gather(Pz); w = Pz.get('sway', 0.0)
    ws = Pz.get('ws', 1.0) * (1.0 if (dim or Pz.get('still')) else 0.84 + 0.16 * math.cos(ph))
    wu, wl = Pz.get('wu', 0.0), Pz.get('wl', 0.0)
    if Pz.get('bust'): ws = 1.0
    lo = -1.0
    def bp(x, y): return _fl((H[0] + rot((x, y), la)[0], H[1] + rot((x, y), la)[1]), lo)
    spots = []
    def wing(side, shape, root, raise_, sx, spot, r):
        a = -math.radians(raise_) * side; far = side < 0
        def q(x, y):
            p = rot((side * x * sx * (0.9 if far else 1.0), y), a); return bp(root[0] * side + p[0], root[1] + p[1])
        C = MW_FAR if far else MW
        m = cv.um([[q(*p_) for p_ in shape]])
        rt = q(0, 0)
        cv.add(m, C if not dim else dark(C, 7, 0.6), round=8, contrast=0.9, bias=-0.04, frame=cv.fr(rt, la + a + (math.pi if far else 0)), noise=0.14, nscale=3.5, seed=3,
               tex=lambda u, v: 0.1 * np.sin(np.arctan2(v, np.abs(u) + 5.0) * 13.0))
        edge = m & ~ndi.binary_erosion(m, iterations=max(2, int(round(2 * getattr(cv, 'ps', 1.0))))) & ~cv.um(circles=[(rt[0], rt[1], 16)])
        cv.add(edge, [C[5] if not dim else C[2]], line=False, cast=False)
        e = q(*spot)
        cv.add(cv.um(circles=[(e[0], e[1], r + 1.3)]) & m, [C[0]], line=False, cast=False)
        if dim: cv.add(cv.um(circles=[(e[0], e[1], r)]) & m, [TEAR[0]], line=False, cast=False)
        else:
            cv.add(cv.um(circles=[(e[0], e[1], r * (1.0 + 0.5 * g))]) & m, RED, line=False, emissive=True, round=3, bias=0.0, noise=0)
            spots.append(e)
    for side in (-1, 1):
        wing(side, W_LO, (2.2, 2.5), wl, ws, (20, 15), 2.5)
        wing(side, W_UP, (2.4, -4.5), wu, ws, (31, -22), 3.0)
    # the thread it trails, the body
    t0 = bp(0, 22); t1 = _fl((t0[0] - 2 - w * 4 + 1.2 * sn(1), t0[1] + 10), -1.5); t2 = _fl((t1[0] - 1 - w * 3 + 1.6 * sn(2), t1[1] + 8), -1.5)
    cv.add(_line(cv, [t0, t1, t2], 0.45), [MB[2]], line=False, cast=False)
    for (side, tx, ty, o_) in [(-1, -9, -24, 0.4), (1, 10, -25, 1.5)]:
        a0 = bp(side * 1.2, -11.5); a2 = bp(tx - w * 2, ty + 1.0 * sn(o_)); a1 = bp(tx * 0.45, ty * 0.78)
        cv.add(cv.um([ribbon([a0, a1, a2], [0.7, 0.7, 0.35])]), MB if not dim else dark(MB, 6, 0.6), round=1, bias=-0.1, noise=0)
        cv.add(cv.um(circles=[(a2[0], a2[1], 1.0)]), MB if not dim else dark(MB, 6, 0.6), round=1, bias=0.1, noise=0)
    ab = cv.um([ribbon([bp(0, 0), bp(0.4, 8), bp(0.2, 16), bp(0, 23)], [3.6, 4.0, 2.9, 0.7], 6)])
    cv.add(ab, MB if not dim else dark(MB, 6, 0.6), round=4, contrast=1.0, bias=-0.04, noise=0.04, frame=cv.fr(bp(0, 0), la + math.pi / 2),
           tex=lambda u, v: -0.2 * ((u % 4.4) < 1.5))
    th = cv.um([jag(spline([bp(-4.4, -3), bp(-3, -8), bp(0, -9.4), bp(3, -8), bp(4.4, -3), bp(3, 2), bp(0, 3.4), bp(-3, 2)], 4), 1.2, 5)])
    cv.add(th, MFUR if not dim else dark(MFUR, 6, 0.6), round=4, bias=-0.14, noise=0.2, nscale=2.2, seed=9, dither=0.08)
    hc = bp(0.6, -11)
    cv.add(cv.um(circles=[(hc[0], hc[1], 3.0)]), MB if not dim else dark(MB, 6, 0.6), round=3, bias=-0.1, noise=0.04)
    eyes = cv.um(circles=[(*bp(-0.9, -11.4), 0.9), (*bp(2.3, -11.2), 0.9)])
    if dim: cv.add(eyes, [(30, 20, 40)], line=False)
    else: cv.add(eyes, RED, line=False, emissive=True)
    tip = bp(4, -18)
    if not dim:
        for j in range(5 + int(Pz.get('dust', 0) * (6 + 14 * g))):                           # dust off the wings
            t = ((ph / (2 * math.pi)) + j * 0.381) % 1.0; s = spots[j % len(spots)] if spots else H
            c = (s[0] + 9 * math.sin(j * 2.4) - 4 * t, s[1] + 6 * math.cos(j * 1.7) + 22 * t)
            mote(cv, c, (0.7 + 0.4 * (j % 3)) * min(1.0, 4 * (1 - t)), RED)
        sm = Pz.get('smear')
        if sm:
            for e in spots[-2:]: arc(cv, (e[0] - 20, e[1] - 4), 24, math.degrees(la) + sm[0], math.degrees(la) + sm[1], sm[2], RED)
        if g > 0:
            c = bp(2, -24)
            cv.add(cv.um(circles=[(c[0], c[1], 1.6 + 4.6 * g)]), RED, line=False, emissive=True, round=4, bias=0.1, noise=0, cast=False)
            cv.add(cv.um(circles=[(c[0], c[1], 0.6 + 2.0 * g)]), [(255, 255, 255)], line=False, emissive=True, cast=False)
            tip = c
    cv.glowc = GLOWC['glowred']; cv.glowa = 0 if dim else Pz.get('glow', 115)
    o.points.update(head=hc, chest=bp(0, -3), eye=bp(1, -11.3), tip=tip, hand=bp(4, -6))
    return o

def MO(**kw):
    d = dict(hip=(0, -62), lean=8, wu=0.0, wl=0.0, ws=1.0, dust=0.0, sway=0.0)
    d.update(kw); d['grip'] = (d['hip'][0] + 4, d['hip'][1] - 6); return d

MOTH_POSES = dict(
    guard=MO(),
    wind=MO(hip=(-10, -70), lean=-16, wu=30, wl=12, ws=0.82, still=1, sway=0.7),
    swing=MO(hip=(6, -60), lean=42, wu=-16, wl=-8, still=1, sway=-0.6),
    hit=MO(hip=(22, -50), lean=66, wu=-44, wl=-28, ws=0.92, still=1, sway=-1.3),
    back=MO(hip=(10, -57), lean=32, wu=-10, still=1, sway=-0.4),
    cast=MO(hip=(0, -68), lean=0, wu=16, wl=-6, ws=1.1, still=1, dust=1.0, gather=1, sway=0.4),
    hurt=MO(hip=(-12, -58), lean=-30, wu=38, wl=22, ws=0.66, still=1, sway=1.2),
    dash=MO(hip=(16, -48), lean=74, wu=-58, wl=-42, ws=0.86, still=1, sway=-1.5),
    block=MO(hip=(-2, -58), lean=2, wu=34, wl=30, ws=0.42, still=1),
    kneel=MO(hip=(-2, -22), lean=28, wu=-36, wl=-14, ws=0.9, still=1, sway=0.3),
    down=MO(hip=(-4, -5), lean=84, wu=-62, wl=-50, ws=0.5, dim=1),
    smear_swing=(-70, 10, 0.7), smear_hit=(-40, 50, 1.0))

MOON_MOTH = dict(stance='custom', glow='glowred', pal=P(glow='glowred'), builder=moth, poses=MOTH_POSES, bob=2.6,
    portrait=portrait_at(moth, MO(hip=(0, -62), lean=4, still=1), (0, -66), 1.9),
    canvas=dict(W=460, H=320, ox=210, gy=280, k=1.38), body_box=dict(top=118, w=44, cx=0, cy=86),
    render=dict(rimc=(220, 214, 246)), bg=((60, 52, 96), (22, 18, 44)), edge=(200, 190, 240))

# =====================================================================================
# The Collector
# =====================================================================================
CO_ARM = ramp('#260a20', '#401032', '#621846', '#86225a', '#aa306c', '#c84e86', '#e482a8')
CO_SUIT = ramp('#14060f', '#220a1a', '#341026', '#481834', '#5e2244')
CO_CLOAK = ramp('#0b0918', '#131026', '#1c1838', '#28224e', '#372f66', '#4a4080', '#62569a')
CO_FUR = ramp('#6a2e50', '#a45878', '#d490a6', '#f2c6ce', '#fdeaec', '#ffffff')
CO_LEATHER = ramp('#1a0814', '#2c0e20', '#441630', '#5e2040', '#7a3054', '#98486c')
CO_GLOVE = ramp('#5a4a62', '#8a7a8c', '#b6aab2', '#dcd4d6', '#f4f0ee', '#ffffff')
HALO = ramp('#6e1238', '#96184a', '#be285e', '#e04e7e', '#f58aa6', '#ffc4d0')
CY, VI, GO = R['cyan'], R['glowviolet'], R['glowgold']
CG = 1.74                      # the giant's scale
CB = 1.15                      # and its build, on top

def _rings(u, v): return -0.17 * ((u % 4.4) < 1.4)

def co_halo(f):
    """the halo behind its head: a ring of crimson blocks that turns, a thin ring of light inside it"""
    Pz = f.P; h = Pz.get('halo', 1.0)
    if h <= 0.05 or _dimmed(Pz) or Pz.get('bust'): return
    cv = f.cv; g = _gather(Pz); c = (f.neck[0] - 3, f.neck[1] - 5); r1 = 33 * (1 + 0.1 * g) * (0.9 + 0.1 * h); r0 = r1 - 6.4
    n = 26; t0 = f.ph / (2 * math.pi) * (2 * math.pi / n) * 2
    A, B = [], []
    for i in range(n):
        a0 = t0 + 2 * math.pi * i / n + 0.03; a1 = t0 + 2 * math.pi * (i + 1) / n - 0.03
        quad = [(c[0] + math.cos(a0) * r0, c[1] + math.sin(a0) * r0), (c[0] + math.cos(a0) * r1, c[1] + math.sin(a0) * r1),
                (c[0] + math.cos(a1) * r1, c[1] + math.sin(a1) * r1), (c[0] + math.cos(a1) * r0, c[1] + math.sin(a1) * r0)]
        (A if i % 2 else B).append(quad)
    lit = g > 0 or Pz.get('smear')
    cv.add(cv.um(A), HALO[:4] if h > 0.7 else HALO[:3], round=3, bias=0.05, noise=0.04, linec=HALO[0])
    if lit: cv.add(cv.um(B), HALO[3:], line=False, emissive=True, round=3, bias=0.0, noise=0)
    else: cv.add(cv.um(B), HALO[2:] if h > 0.7 else HALO[1:4], round=3, bias=0.1, noise=0.04, linec=HALO[0])
    ring = cv.um(circles=[(c[0], c[1], r0 - 2.2)]) & ~cv.um(circles=[(c[0], c[1], r0 - 3.1)])
    if h > 0.7: cv.add(ring, RED, line=False, emissive=True, noise=0)
    else: cv.add(ring, [HALO[1]], line=False)
    dots = [(c[0] + math.cos(-t0 + 2 * math.pi * i / 12) * (r0 - 5.4), c[1] + math.sin(-t0 + 2 * math.pi * i / 12) * (r0 - 5.4), 0.6) for i in range(12)]
    cv.add(cv.um(circles=dots), [GOLDC[4]], line=False, cast=False)

def _hand_lantern(f, hand, GL, ang=90.0, ln=3.0, s=0.82):
    """a lantern held by its ring; flung, it flies out along `ang` on its chain"""
    cv = f.cv; lit = not _dimmed(f.P); g = _gather(f.P)
    a = math.radians(ang); top = (hand[0] + math.cos(a) * ln, hand[1] + math.sin(a) * ln)
    if abs(ang - 90) > 12:
        top = (hand[0] + math.cos(a) * (ln + 9), hand[1] + math.sin(a) * (ln + 9))
        cv.add(cv.ulimb(hand, top, 0.5, 0.5), [GOLDC[2]], line=False, cast=False)
    return lantern(cv, top, s, GL, lit=1.0 if lit else 0.0, g=g)

def co_back_arms(f):
    """the second pair of arms, out behind it: violet above, crimson below"""
    cv, Pz = f.cv, f.P; bk = f.bk; S = f.pal('sleeve', True)
    sh0 = f.tor(-6.0 * f.sw, -f.TL + 4.5)
    for i, (key, dflt, GL) in enumerate([('b2', (-40, -40), RED), ('b1', (-38, -74), VI)]):
        sh = (sh0[0], sh0[1] + (5 if i == 0 else 0))
        hand = reach(sh, Pz.get(key, (f.hip[0] + dflt[0], dflt[1] * CB)), f.UA + f.FA - 0.6)
        hand = _fl(hand, -4)
        el = ik(sh, hand, f.UA, f.FA, 1 if i == 0 else -1); el = _fl(el, -4)
        ua = math.atan2(el[1] - sh[1], el[0] - sh[0]); fa = math.atan2(hand[1] - el[1], hand[0] - el[0])
        cv.add(cv.ulimb(sh, el, 4.3 * bk, 3.8 * bk), S, round=4, bias=-0.04, frame=cv.fr(sh, ua), noise=0.06, tex=_rings)
        cv.add(cv.ulimb(el, hand, 3.8 * bk, 3.1 * bk), S, round=4, bias=-0.04, frame=cv.fr(el, fa), noise=0.06, tex=_rings)
        _hand_lantern(f, hand, GL)
        cv.add(cv.um(circles=[(*hand, 3.0 * bk)]), f.pal('glove', True), round=2, bias=0.1, noise=0)

def w_gold_lantern(f):
    """the lantern in its striking hand"""
    c = _hand_lantern(f, f.g1, GO, ang=math.degrees(f.wa))
    f.points['tip'] = c; f.reach = 0.01; f.lan = c

def co_far_lantern(f): _hand_lantern(f, f.g2, CY)

def co_collar(f):
    fur_mantle(f, 'fur', size=1.5, seed=5)
    scarf(f, 'gold', big=1.25)

def co_hood(f): tall_hood(f, 'hoodc', peak=0.6)

def co_cloak(f, **kw):
    m = cloak(f, **kw)
    w = max(1, int(round(f.cv.ps)))
    f.cv.add((band(m, -1, 1, w) | band(m, 0, 1, w)) & m, [GOLDC[2]], line=False, cast=False)

def collector_fig(cv, spec, Pz, ph=0.0):
    mark = {}
    sp = dict(spec, behind=list(spec.get('behind', [])) + [lambda f: mark.setdefault('far', len(f.cv.parts))],
              headgear=list(spec.get('headgear', [])) + [lambda f: mark.setdefault('near', len(f.cv.parts))])
    f = figure(cv, sp, Pz, ph)
    def ring(i, a, b):
        if i < len(cv.parts): cv.parts[i]['frame'] = cv.fr(a, math.atan2(b[1] - a[1], b[0] - a[0])); cv.parts[i]['tex'] = _rings
    ring(mark['far'], f.shF, f.elF); ring(mark['far'] + 1, f.elF, f.g2)
    ring(mark['near'], f.shN, f.elN); ring(mark['near'] + 1, f.elN, f.g1)
    if not _dimmed(Pz):
        sm = Pz.get('smear')
        if sm:
            c = f.lan; r = math.hypot(c[0] - f.shN[0], c[1] - f.shN[1])
            arc(cv, f.shN, r + 3, sm[0], sm[1], sm[2], GO)
        g = _gather(Pz)
        if g > 0:
            for i in range(int(4 + 10 * g)):
                a = i * 0.8 + ph; r = (44 - 14 * g) * (0.7 + 0.3 * math.sin(i * 2.1)); c = (f.neck[0] - 3 + math.cos(a) * r, f.neck[1] - 5 + math.sin(a) * r)
                mote(cv, c, 1.2 if i % 2 else 0.8, [RED, GO, CY, VI][i % 4])
    else: darken(cv, 0.7)
    return f

def _co(S):
    out = stances.scaled(S, CB)
    for k, v in out.items():
        if isinstance(v, dict):
            for key in ('b1', 'b2'):
                if key in v: v[key] = (v[key][0] * CB, v[key][1] * CB)
    return out

COLLECTOR_POSES = _co(dict(
    guard=dict(hip=(0, -42), lean=2, footF=(13, F), footB=(-14, F), head=0, grip=(31, -66), wang=90, lead=None, off=(34, -40), b1=(-36, -76), b2=(-40, -42), sway=0.0),
    wind=dict(hip=(-4, -42), lean=-8, footF=(12, F), footB=(-15, F), head=4, grip=(-10, -96), wang=-120, lead=None, off=(26, -46), b1=(-40, -70), b2=(-42, -38), sway=0.8),
    swing=dict(hip=(4, -41), lean=10, footF=(16, F), footB=(-14, F), head=-2, grip=(20, -98), wang=-60, lead=None, off=(26, -40), b1=(-38, -66), b2=(-42, -40), sway=-0.5),
    hit=dict(hip=(8, -38), lean=22, footF=(20, F), footB=(-14, F), head=-8, grip=(44, -48), wang=30, lead=None, off=(24, -34), b1=(-36, -60), b2=(-40, -36), sway=-1.1),
    back=dict(hip=(4, -40), lean=12, footF=(17, F), footB=(-14, F), head=-3, grip=(38, -52), wang=64, lead=None, off=(30, -38), b1=(-36, -70), b2=(-40, -40), sway=-0.3),
    cast=dict(hip=(-1, -43), lean=-3, footF=(13, F), footB=(-14, F), head=-12, grip=(24, -98), wang=90, lead=None, off=(40, -66), b1=(-26, -104), b2=(-44, -70), sway=0.5, gather=1),
    hurt=dict(hip=(-8, -40), lean=-15, footF=(10, F), footB=(-19, F), head=14, grip=(8, -88), wang=130, lead=None, off=(26, -56), b1=(-46, -62), b2=(-42, -30), sway=1.2, halo=0.6),
    dash=dict(hip=(7, -37), lean=26, footF=(22, F), footB=(-26, -7), head=-12, grip=(42, -62), wang=20, lead=None, off=(36, -44), b1=(-44, -54), b2=(-42, -32), sway=-1.4),
    block=dict(hip=(-2, -40), lean=2, footF=(14, F), footB=(-16, F), head=4, grip=(18, -64), wang=90, lead=None, off=(22, -54), b1=(-18, -90), b2=(-24, -48), sway=0.1),
    kneel=dict(hip=(-5, -25), lean=20, footF=(15, F), footB=(-21, -3), head=24, grip=(26, -22), wang=90, lead=None, off=(24, -26), b1=(-36, -34), b2=(-36, -18), sway=0.2, halo=0.5),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -18), wang=90, lead=None, off=(-30, -4), b1=(-58, -18), b2=(-66, -18), sway=0.0, dim=1, halo=0.0),
    smear_swing=(-170, -72, 0.8), smear_hit=(-80, 26, 1.1)))

COLLECTOR = dict(stance='custom', poses=COLLECTOR_POSES, builder=giant(CG, collector_fig), glow='glowred', bob=0.6,
    canvas=dict(W=760, H=520, ox=330, gy=468, k=1.38),
    pal=P(armor=CO_ARM, cloth=CO_CLOAK, tab=CO_ARM, hoodc=CO_ARM, trim=GOLDC, gold=GOLDC, skin=VOID, hair='hblack', steel='steel', leather=CO_LEATHER, suit=CO_SUIT,
          sleeve=CO_ARM, glove=CO_GLOVE, fur=CO_FUR, glow='glowred'),
    cape=(co_cloak, P(pal='cloth', L=1.12, flow=0.42, teeth=12, seed=19)), hair='bald', body=('plate', P(emblem='gem')),
    tail=(True, P(pal='tab', L=1.5)), tabard=(True, P(pal='tab', L=1.42)), flaps=P(pal='armor', L=1.6),
    weapon=(w_gold_lantern, {}), collar=(co_collar, {}), arms='sleeve', pauldron='round', legs='greaves',
    face=P(eye=[(20, 12, 30)]), belt=P(pouch=False), behind=[co_halo, co_back_arms], mid=[co_far_lantern], headgear=[co_hood],
    build=P(torso=28 * CB, thigh=23 * CB, shin=23 * CB, uarm=19 * CB, farm=18 * CB, bulk=1.12, shoulders=1.2, head=1.14),
    render=dict(rimc=(255, 196, 120)), bg=((90, 28, 60), (30, 12, 32)), edge=(255, 110, 140))

# =====================================================================================
# The Unreturned
# =====================================================================================
UN_ARM = ramp('#15132a', '#232041', '#35315c', '#4c4778', '#676296', '#8985b4', '#b3afd4', '#dcd9f0')
UN_TRIM = ramp('#3a3660', '#5a5688', '#827eae', '#aeaad0', '#d6d3ea', '#f6f5fd')
UN_CLOAK = ramp('#141030', '#1e1846', '#2b2360', '#3c327c', '#524698', '#6e62b2', '#9086c8')
UN_HOOD = ramp('#232042', '#35315c', '#4c4778', '#676296', '#8985b4', '#aba7cc', '#cfcce4')
UN_TAB = ramp('#1a1834', '#28254c', '#3a3668', '#504c86', '#6c68a2', '#8e8abc')
UN_FUR = ramp('#353058', '#585284', '#847eae', '#aea9d0', '#d4d0ea', '#f2f0fb')
UN_SKIN = ramp('#12102a', '#1c1a40', '#2a2858', '#3c3a72', '#52508c', '#6c6aa4')
UN_BLADE = ramp('#5a5688', '#8480b0', '#aeaad2', '#d2cfea', '#eceafa', '#ffffff')
UN_LEATHER = ramp('#100e20', '#1c1934', '#2c284a', '#403a62', '#58507c', '#746a96')
UG = 1.74
UB = 1.15

def un_crown(f):
    """a small gold crown, worn over the hood"""
    cv, hd = f.cv, f.hd; G = f.pal('gold')
    if _dimmed(f.P): o = (f.hc[0] - 22, -1.0); q = lambda x, y: rot((x * f.hs, (y + 7.0) * f.hs), -1.95, o)
    else: q = hd
    def yb(x): return -8.6 - (9.4 - x) * 0.36
    pts = [[q(x - 1.5, yb(x) + 0.6), q(x + 0.3, yb(x) - h), q(x + 1.6, yb(x) + 0.6)] for (x, h) in [(8.0, 5.6), (4.6, 4.2), (1.2, 4.6), (-2.0, 3.8)]]
    m = cv.um(pts + [[q(9.6, -8.8), q(-3.6, -13.4), q(-3.4, -10.6), q(9.6, -5.9)]])
    cv.add(m, G, round=3, contrast=1.2, bias=0.02, noise=0.04, frame=f.HF)
    cv.add(cv.um([[q(9.6, -6.9), q(-3.5, -11.5), q(-3.4, -10.6), q(9.6, -5.9)]]) & m, [G[1]], line=False)
    gem = cv.um([[q(6.2, -8.6), q(7.3, -7.7), q(6.3, -6.7), q(5.2, -7.6)]]) & m
    if _dimmed(f.P): cv.add(gem, [G[0]], line=False)
    else: cv.add(gem, f.pal('glow'), line=False, emissive=True)

def un_cloak(f, **kw):
    """the cloak, and the stars in it"""
    cv = f.cv; m = cloak(f, **kw)
    yy, xx = np.mgrid[0:cv.H, 0:cv.W]; nx, ny = cv.T(f.neck); nx, ny = int(nx), int(ny)
    h = vnoise((xx - nx).astype(np.float64), (yy - ny).astype(np.float64), 9)
    inner = ndi.binary_erosion(m, iterations=3)
    cv.add(inner & (h > 0.488), [(214, 206, 246)], line=False, cast=False)
    cv.add(inner & (h < -0.492), [(232, 130, 190)], line=False, cast=False)

def un_collar(f): fur_mantle(f, 'fur', size=1.62, seed=5)

def w_unsword(f, L=76):
    """the great sword: a pale broad blade with barbs at its root, a gold guard of horns round a light"""
    cv, wp = f.cv, f.wp; g = _gather(f.P); dim = _dimmed(f.P); T = f.pal('gold'); GL = f.pal('glow'); BF = f.pal('steel')
    cv.add(cv.ulimb(wp(-9), wp(4), 1.6, 1.6), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um([[wp(-14.5, 0), wp(-11.5, -2.8), wp(-8.6, 0), wp(-11.5, 2.8)]]), T, round=2, bias=0.0, noise=0)
    blade = cv.um([spline([wp(14, -4.4), wp(28, -5.4), wp(L * 0.72, -4.4), wp(L * 0.92, -2.8), wp(L + 7, 0), wp(L * 0.92, 2.8), wp(L * 0.72, 4.4), wp(28, 5.4), wp(14, 4.4)], 5)])
    for s in (-1, 1):
        for x0 in (22, 32): blade |= cv.um([[wp(x0 - 3.6, 4.8 * s), wp(x0 + 3.0, 10.0 * s), wp(x0 + 3.6, 5.0 * s)]])
    cv.add(blade, BF, round=5, contrast=1.2, bias=-0.04 if not dim else -0.3, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.05 * vv)
    cv.add(cv.um([[wp(20, -0.7), wp(L * 0.8, -0.5), wp(L * 0.8, 0.5), wp(20, 0.7)]]) & blade, [BF[1]], line=False)
    if not dim and (g > 0 or f.P.get('smear')):
        gg = 1.0 if f.P.get('smear') else g
        core = ndi.binary_erosion(blade, iterations=max(1, int(round(cv.ps * 0.8))))
        core |= ~cv.um([[wp(14, -13), wp(14 + (L - 6) * min(1.0, gg * 1.25), -13), wp(14 + (L - 6) * min(1.0, gg * 1.25), 13), wp(14, 13)]])
        cv.add(blade & ~core, GL, line=False, emissive=True, round=3, bias=0.12, noise=0)
        if g > 0.8:
            t = wp(L + 6, 0)
            cv.add(cv.um([[(t[0] - 11, t[1]), (t[0], t[1] - 1.7), (t[0] + 11, t[1]), (t[0], t[1] + 1.7)], [(t[0], t[1] - 14), (t[0] + 1.7, t[1]), (t[0], t[1] + 14), (t[0] - 1.7, t[1])]]),
                   GL, line=False, emissive=True, cast=False)
    c = wp(10, 0)
    horns = []
    for s in (-1, 1):
        horns.append(ribbon([wp(8, 3 * s), wp(9, 9 * s), wp(13, 14 * s), wp(19, 15.6 * s)], [2.0, 1.9, 1.4, 0.3]))
        horns.append(ribbon([wp(8, 4 * s), wp(4, 9 * s), wp(-1, 11.5 * s)], [1.6, 1.3, 0.3]))
        horns.append([wp(10.5, 8.4 * s), wp(15.5, 8.6 * s), wp(11.5, 11.4 * s)])
    guard = cv.um(horns) | (cv.um(circles=[(*c, 6.4)]) & ~cv.um(circles=[(*c, 3.4)]))
    cv.add(guard, T, round=3, contrast=1.2, bias=0.0, noise=0.04)
    gem = cv.um(circles=[(*c, 2.6)])
    if dim: cv.add(gem, [T[1]], line=False)
    else: cv.add(gem, GL, line=False, emissive=True)
    f.points['tip'] = wp(L + 6, 0); f.reach = L + 7

def _cracks(cv, f, ph, body):
    """the last form: it is coming apart, and gold light runs in the cracks and leaps off them"""
    GL = f.pal('glow'); rs = np.random.RandomState(41); near = ndi.binary_dilation(body, iterations=int(round(5 * cv.ps)))
    starts = [f.hd(2, -9), f.neck, f.shN, f.tor(6, -f.TL + 10), f.tor(-4, -14), f.tor(5, -6), f.hip, f.knF, f.knB, f.elN, f.g1, f.elF,
              _lerp(f.hpF, f.knF, 0.5), _lerp(f.knF, f.ftF, 0.6), (f.neck[0] - 20, f.neck[1] + 16), (f.neck[0] - 30, f.neck[1] + 40), f.wp(24, 0), f.wp(52, 0)]
    m = np.zeros((cv.H, cv.W), bool); leap = np.zeros((cv.H, cv.W), bool)
    for i, s in enumerate(starts):
        a = rs.uniform(0.6, 2.4); n = rs.randint(4, 8); step = rs.uniform(4.5, 7.5); pts = [s]; wob = rs.uniform(0, 6.28)
        for j in range(n):
            a += rs.uniform(-0.9, 0.9) + 0.22 * math.sin(ph + wob + j)
            pts.append(_fl((pts[-1][0] + math.cos(a) * step, pts[-1][1] + math.sin(a) * step), -1.0))
            if rs.rand() < 0.3:
                b = a + rs.choice([-1, 1]) * rs.uniform(0.7, 1.2)
                m |= _line(cv, [pts[-1], _fl((pts[-1][0] + math.cos(b) * step * 0.9, pts[-1][1] + math.sin(b) * step * 0.9), -1.0)], 0.3)
        ln = _line(cv, pts, 0.42)
        if i % 5 == 2: leap |= ln
        else: m |= ln
    cv.add(m & body, GL, line=False, emissive=True, cast=False)
    cv.add(leap & near, GL, line=False, emissive=True, cast=False)
    for i in range(12):
        s = starts[(i * 5) % len(starts)]; t = (ph / (2 * math.pi) + rs.rand()) % 1.0
        mote(cv, (s[0] + rs.uniform(-8, 8) - 3 * t, s[1] + rs.uniform(-4, 4) - 22 * t), 1.0 if t < 0.5 else 0.6, GL)

def unreturned_fig(cv, spec, Pz, ph=0.0):
    sp = spec
    if _dimmed(Pz): sp = dict(spec, face=dict(spec['face'], glow=False, eye=[(40, 36, 70)]), body=('plate', {}))
    f = figure(cv, sp, Pz, ph)
    if _dimmed(Pz): darken(cv, 0.72)
    elif spec.get('cracks'): _cracks(cv, f, ph, _union(cv))
    return f

_UH = stances.scaled(stances.HEAVY, UB)
UNRETURNED_POSES = dict(_UH,
    guard=dict(hip=(0, -48), lean=3, footF=(18, F), footB=(-19, F), head=0, grip=(14, -47), wang=52, lead=None, off=(-6, -40), sway=0.0),       # the sword low at its side, the point by its foot
    cast=dict(_UH['cast'], gather=1),
    kneel=dict(hip=(-7, -28), lean=24, footF=(18, F), footB=(-28, -3), head=24, grip=(12, -32), wang=70, lead=None, off=(-14, -14), sway=0.3),  # on one knee, leaning on the sword
    down=dict(_UH['down'], dim=1),
    smear_swing=(-170, -64, 0.8), smear_hit=(-105, 30, 1.1))

UNRETURNED = dict(stance='heavy', poses=UNRETURNED_POSES, builder=giant(UG, unreturned_fig), glow='glowgold', bob=0.6,
    canvas=dict(W=820, H=540, ox=360, gy=486, k=1.38),
    pal=P(armor=UN_ARM, cloth=UN_CLOAK, hoodc=UN_HOOD, tab=UN_TAB, trim=UN_TRIM, skin=UN_SKIN, hair='hblack', steel=UN_BLADE, leather=UN_LEATHER, suit='suit',
          fur=UN_FUR, gold='gold', glow='glowgold'),
    cape=(un_cloak, P(pal='cloth', L=1.16, flow=0.5, teeth=12, seed=11)), hair='bald', hood=P(pal='hoodc'),
    body=('plate', P(emblem='gem')), tail=(True, P(pal='tab', L=1.3)), tabard=(True, P(pal='tab', L=1.4)),
    weapon=(w_unsword, {}), collar=(un_collar, {}), arms='plate', pauldron='lames', legs='greaves',
    face=P(eye='glow', glow=True), headgear=[un_crown],
    build=P(torso=28.5 * UB, thigh=23 * UB, shin=23 * UB, uarm=14.5 * UB, farm=13.5 * UB, bulk=1.22, shoulders=1.28, head=1.16),
    render=dict(rimc=(255, 200, 110)), bg=((62, 56, 104), (22, 18, 46)), edge=(255, 206, 110))

UNRETURNED_P3 = dict(UNRETURNED, cracks=True, bg=((92, 70, 70), (30, 20, 40)))

CAST = dict(collector=COLLECTOR, collector_mask=COLLECTOR_MASK, lantern_bearer=LANTERN_BEARER, moon_moth=MOON_MOTH, hollow_knight=HOLLOW_KNIGHT,
            unreturned=UNRETURNED, unreturned_p3=UNRETURNED_P3)
