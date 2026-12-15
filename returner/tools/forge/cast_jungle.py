# The jungle: beasts of the deep green and the tribe that lives in its canopy.
#   jungle_bear    (a huge, heavy brown bear: shaggy, a scarred muzzle, big pale claws; it rears to swipe, charges on all fours)
#   fire_lion      (a lion whose mane is living flame; embers trail from the tip of its tail; it pounces and roars fire)
#   demon_gorilla  (a boss: a hulking black-red ape with small curved horns, red eyes and molten veins; it knuckle-walks,
#                   smashes the ground with both fists and beats its chest to send out a red shockwave)
#   vine_swinger   (a lean jungle warrior: war paint, feathers in wild hair, a bone knife, a coiled vine at the hip;
#                   its dash is a rope swing, hanging from a vine that comes down from the canopy, feet first)
#   cave_brute     (a hulking caveman: heavy brow, matted hair and beard, a fur pelt over one shoulder, a knotted club
#                   with stones lashed into it)
#   bone_shaman    (PROPOSAL, not asked for by name: a tribal shaman to fill out the tribe. A skull mask, a bone necklace,
#                   a feathered staff topped with a skull, green spirit light. Awaiting the author's approval.)
# All six are original characters drawn from scratch here. Everything faces right, like the heroes (the game mirrors enemies).
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances
from stances import F

def P(**kw): return kw

# ---- shared helpers ------------------------------------------------------------------------------
class _Body:
    def __init__(s): s.points = {}

def _l(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def _ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])
def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1e-6
    return (dx / d, dy / d), d
def _ps(cv): return getattr(cv, 'ps', 1.0)
def _it(cv, n=1): return max(1, int(round(n * _ps(cv))))
def _hot(GL): return [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]

def path(cv, pts, r0, r1=None):
    """a line through pts, r0 thick at its start and r1 at its end"""
    r1 = r0 if r1 is None else r1; out = np.zeros((cv.H, cv.W), bool); n = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        out |= cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    return out

def blotches(cv, o, sc, thr, seed):
    ps = _ps(cv); cx, cy = cv.T(o); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    return vnoise((xx - cx) / (sc * ps), (yy - cy) / (sc * ps), seed) + 0.5 * vnoise((xx - cx) / (sc * 0.4 * ps), (yy - cy) / (sc * 0.4 * ps), seed + 3) > thr

def crescent(cv, o, r, a, span, th, GL):
    """a lit crescent facing angle a (degrees): a roar, a cry, a shockwave seen side on"""
    a = math.radians(a); sp = math.radians(span); n = 16; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; b = a - sp / 2 + sp * t; d = th * (0.08 + 0.92 * math.sin(math.pi * t) ** 1.5)
        outer.append((o[0] + math.cos(b) * r, o[1] + math.sin(b) * r)); inner.append((o[0] + math.cos(b) * (r - d), o[1] + math.sin(b) * (r - d)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)

def streaks(cv, lines, GL):
    for (a, b, wd) in lines:
        d = math.atan2(b[1] - a[1], b[0] - a[0])
        cv.add(cv.um([[rot((0, -wd), d, a), b, rot((0, wd), d, a)]]), _hot(GL)[:-1], line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)

def dust(cv, pts, rmp, seed=1):
    """puffs of kicked-up dirt (not light)"""
    rs = np.random.RandomState(seed)
    for (x, y, r) in pts:
        poly = [(x + math.cos(a) * r * (0.8 + 0.3 * rs.rand()), y + math.sin(a) * r * 0.7 * (0.8 + 0.3 * rs.rand())) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        cv.add(cv.um([spline(poly, 4)]), rmp, round=4, bias=0.02, noise=0.16, nscale=2.5, cast=False, line=False)

def claw_marks(cv, o, a, L, GL, n=3, gap=5.0, curve=0.35):
    """a claw swipe: n parallel slashes of light through o, along angle a (radians), each bowed a little"""
    u = (math.cos(a), math.sin(a)); nv = (-u[1], u[0])
    for i in range(n):
        k = (i - (n - 1) / 2) * gap; c = (o[0] + nv[0] * k, o[1] + nv[1] * k)
        p0 = (c[0] - u[0] * L / 2, c[1] - u[1] * L / 2); p1 = (c[0] + u[0] * L / 2, c[1] + u[1] * L / 2)
        mid = (c[0] + nv[0] * L * curve * 0.25, c[1] + nv[1] * L * curve * 0.25)
        cv.add(cv.um([ribbon([p0, _l(p0, mid, 0.6), mid, _l(mid, p1, 0.5), p1], [0.2, 1.1, 1.8, 1.2, 0.2])]), _hot(GL), line=False, emissive=True, round=2, bias=0.18, noise=0.05, cast=False)

def lights_out(cv, n0=0, c=(30, 26, 34)):
    for p in cv.parts[n0:]:
        if p.get('emissive'): p['emissive'] = False; p['ramp'] = [c]

def portrait_at(builder, pose, focus, zoom=1.0, at=(0.47, 0.5)):
    """a portrait: the builder's figure in pose, the unit point `focus` on the card's point `at`"""
    def por(spec, k, W, H):
        kk = k * zoom; cv = Cv(W, H); cv.ps = max(1.0, kk / 1.38)
        cv.frame(W * at[0] - focus[0] * kk, H * at[1] - focus[1] * kk, kk)
        f = builder(cv, spec, dict(pose, glow=140), 0.9)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])
    return por

def leg2(cv, top, foot, l1, l2, bend, r0, r1, r2, rmp, frame_kw=None, furry=None, blend=False):
    """a two-bone limb from top to foot (foot clamped to reach); returns the joint and the foot. furry=seed: the upper
    part has no line of its own (it grows out of the body) and a shaggy edge"""
    foot = reach(top, foot, l1 + l2 - 0.4); j = ik(top, foot, l1, l2, bend)
    kw = dict(round=5, bias=-0.04, noise=0.14, nscale=2.4, dither=0.06); kw.update(frame_kw or {})
    um = cv.ulimb(top, j, r0, r1)
    if furry is not None:
        um = shag(cv, um, top, furry, out=1.8)
        cv.add(um, rmp, frame=cv.fr(top, _ang(top, j)), line=False, **kw)
    else: cv.add(um, rmp, frame=cv.fr(top, _ang(top, j)), line=not blend, **kw)
    cv.add(cv.ulimb(j, foot, r1, r2), rmp, frame=cv.fr(j, _ang(j, foot)), **dict(kw, bias=kw['bias'] - 0.02))
    return j, foot

def shag(cv, m, o, seed, out=2.2, sx=1.1, sy=3.6, thr=0.1, bite=-0.28):
    """roughen a furry mask: hanging tufts out past its edge, nicks into it (the noise rides the point o)"""
    ps = _ps(cv); cx, cy = cv.T(o); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    n = vnoise((xx - cx) / (sx * ps), (yy - cy) / (sy * ps), seed) + 0.35 * vnoise((xx - cx) / (sx * 0.5 * ps), (yy - cy) / (sy * 0.5 * ps), seed + 5)
    ring = ndi.binary_dilation(m, iterations=max(1, int(round(out * ps)))) & ~m
    rim = m & ~ndi.binary_erosion(m, iterations=_it(cv))
    return (m | (ring & (n > thr))) & ~(rim & (n < bite))

def strands(seed, sx=1.0, sy=4.2, amp=0.16):
    """a texture of long hanging strands (in the part's own frame)"""
    return lambda u, v: amp * (vnoise(u / sx, v / sy, seed) * 1.2 + vnoise(u / (sx * 0.5), v / (sy * 0.6), seed + 2) * 0.6)

# =====================================================================================
# Jungle Bear: a huge, heavy brown bear. Shaggy, a scarred muzzle, pale hooked claws.
# Its swing rears up and rakes down; its dash is a charge on all fours
# =====================================================================================
BFUR = ramp('#120a07', '#1f120c', '#2f1c11', '#412616', '#55321c', '#6b4124', '#84532e', '#a06a3e')    # deep brown, grizzled tips
BMUZ = ramp('#2e1d14', '#4c3020', '#6c4a2e', '#8c6640', '#aa8256', '#c49e70', '#dcbc8c')                          # the paler muzzle
SCAR = ramp('#5a3a36', '#7e5650', '#a2746a', '#c29488')                                                 # old healed scars
CLAW = ramp('#3a3230', '#6a5e56', '#a09484', '#d2c8b4', '#f2ead8')                                      # bone-pale claws
PAD = ramp('#0e0a0c', '#1c1418', '#2c2026')
WHITEGOLD = ramp('#e8b860', '#fff0b8', '#fffcf0'); WHITEGOLDC = (240, 200, 120)
DIRT = ramp('#2a2018', '#3e3022', '#54432f', '#6c583e')

def _paw(cv, at, a, rmp, size=1.0, claws=4, clawL=5.5, far=False):
    """a broad paw at `at`, its sole along angle a; hooked pale claws at its front"""
    def q(x, y): return rot((x * size, y * size), a, at)
    m = cv.um([spline([q(-6, -3.4), q(1, -5.4), q(7, -3.6), q(9, 0.4), q(8, 3.0), q(-6.4, 3.0), q(-7.4, 0)], 5)])
    cv.add(m, rmp, round=3, bias=-0.02, noise=0.12, nscale=2.0)
    C = dark(CLAW, 5, 0.75) if far else CLAW
    cv.add(cv.um([[q(-6, 0.6), q(8, 0.6), q(8.6, 3.0), q(-6.2, 3.0)]]) & m, [rmp[0], rmp[1]], line=False)          # the dark pads underneath
    for i in range(claws):
        bx = 5.0 + i * 1.5 * 4 / max(claws, 1); by = -0.6 + i * 0.5
        cs = [q(bx, by), q(bx + clawL * 0.55, by - 0.6), q(bx + clawL * 0.95, by + 1.6), q(bx + clawL, by + 3.2)]
        cv.add(cv.um([ribbon(cs, [1.35 * size, 1.1 * size, 0.6 * size, 0.15])]), C, round=1, bias=0.1, noise=0, cast=False)
    return m

def jungle_bear(cv, spec, Pz, ph=0.0):
    """pose keys: hip, off (shoulders), grip (head centre), head (degrees), fF, fF2 (near and far fore paws), fB, fB2 (hind paws),
    mouth (0 shut, 1 wide), roar, lit"""
    b = _Body(); Fr = BFUR; FD = dark(BFUR, 8, 0.72); lit = Pz.get('lit', 1.0)
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); mouth = Pz.get('mouth', 0.0)
    HS = 1.22
    def hp(x, y): return rot((x * HS, y * HS), ha, G)
    ba = _ang(H, C); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.16, nscale=2.0, dither=0.07)
    GL = WHITEGOLD

    def foreleg(pw, far):
        sh = bp(BL - (1 if far else 4), 7.0); rmp = FD if far else Fr
        el, pw = leg2(cv, sh, pw, 23, 22, 1, 12.5 if not far else 11, 8.0, 6.8, rmp, dict(tex=strands(31 + far)), furry=31 + far)
        la = _ang(el, pw)
        _paw(cv, pw, (la - math.pi / 2) * 0.75, rmp, size=1.12, claws=3, clawL=7.0, far=far)
        return pw

    def hindleg(pw, far):
        hj = bp(3.0 if far else 0.0, 6.0); rmp = FD if far else Fr
        heel = (pw[0] - 6, pw[1] - 4.5)
        kn, heel = leg2(cv, hj, heel, 22, 20, -1, 16 if not far else 14, 8.6, 6.4, rmp, dict(tex=strands(41 + far)), furry=41 + far)
        # a long flat foot, heel to toe
        sole = 0.0 if pw[1] > -8 else _ang(kn, heel) - math.pi / 2
        _paw(cv, (heel[0] + 6 * math.cos(sole), heel[1] + 6 * math.sin(sole)), sole, rmp, size=1.05, claws=3, clawL=4.6, far=far)

    sm = Pz.get('smear')
    if Pz.get('charge'):
        streaks(cv, [(bp(-14, o), bp(-14 - ln, o + 4), wd) for (o, ln, wd) in [(-14, 40, 1.6), (-2, 56, 2.2), (10, 36, 1.5)]], GL)

    foreleg(Pz['fF2'], True); hindleg(Pz['fB2'], True)

    # a stub of a tail
    tb = bp(-17, -3)
    cv.add(shag(cv, cv.um([spline([tb, bp(-24, -6 + w), bp(-26, -1), bp(-21, 3)], 4)]), tb, 5, out=1.5), Fr, round=3, bias=-0.06, **FUR)

    # the body: a great haunch, a sagging belly, the hump over the shoulders, a thick neck
    nk0, nk1 = bp(BL + 4, -2), hp(-7, 1)
    body = (cv.um(circles=[(*bp(-1, -1), 19.5)]) | cv.ulimb(bp(0, 0), C, 18.5, 20.5) | cv.um(circles=[(*bp(BL - 3, -12), 14.5)]) |
            cv.um([spline([bp(6, 6), bp(BL * 0.5, 21 + 0.6 * sn()), bp(BL - 2, 17), bp(BL - 4, 2), bp(8, 0)], 5)]) |
            cv.ulimb(nk0, nk1, 15.5, 12.0))
    body = shag(cv, body, H, 11, out=2.6)
    cv.add(body, Fr, round=12, contrast=1.0, bias=-0.05, frame=cv.fr(H, ba), tex=strands(13, sy=5.0), **FUR)
    # the grizzled top of the hump and back (paler tips), and the darker belly
    top = body & ~shift(body, 0, -_it(cv, 4)) & cv.um(circles=[(*bp(BL - 6, -14), 22)])
    cv.add(top & blotches(cv, H, 1.6, -0.05, 7), [Fr[6], Fr[7]], line=False, round=2, bias=0.2, noise=0.3, nscale=1.4, cast=False)
    cv.add(band(body, 0, 1, _it(cv, 3)) & cv.ulimb(bp(4, 12), bp(BL, 12), 12, 12), [Fr[1], Fr[2]], line=False, noise=0.3, nscale=1.6, cast=False)
    # a few dark clumps of matted fur on the flank
    for i, (x, y) in enumerate([(-8, -4), (6, 4), (BL * 0.45, -6), (BL - 14, 2), (-2, 10)]):
        o = bp(x, y); cs = [o, (o[0] - 2 + w, o[1] + 4), (o[0] - 1, o[1] + 8)]
        cv.add(cv.um([ribbon(cs, [0.9, 0.8, 0.2])]) & ndi.binary_erosion(body, iterations=_it(cv, 2)), [Fr[2]], line=False)

    hindleg(Pz['fB'], False)
    raised = Pz.get('paw_front', 0) > 0.5
    if not raised: pF = foreleg(Pz['fF'], False)

    # the head: a broad skull, small round ears, a heavy muzzle with old scars, a small amber eye
    for (ex, ey, r, rm) in [(-4.6, -10.4, 3.8, FD), (1.2, -11.4, 4.0, Fr)]:
        em = cv.um(circles=[(*hp(ex, ey), r)])
        cv.add(em, rm, round=3, bias=-0.02, noise=0.1)
        cv.add(cv.um(circles=[(*hp(ex + 0.5, ey + 0.5), r * 0.45)]) & em, [rm[1]], line=False)
    jo = (6.0, 5.0); ja = mouth * 0.55
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(6, 3.5), hp(20, 3.2), jw(19, 6.0), jw(7, 6.4)]]), [(50, 18, 22), (86, 30, 34)], line=False, cast=False)
        if mouth > 0.4: cv.add(cv.um([[jw(12, 6.0), jw(18, 5.6), jw(17, 7.0), jw(12, 7.2)]]), [(150, 70, 76)], line=False, cast=False)   # the tongue
    jaw = cv.um([spline([jw(4, 4.4), jw(12, 5.0), jw(19, 5.0), jw(19, 7.6), jw(11, 9.4), jw(3, 9.4)], 4)])
    cv.add(jaw, BMUZ, round=3, bias=-0.12, noise=0.08)
    if mouth > 0.3:
        fangs = [[hp(16.6, 3.2), hp(18.2, 3.2), hp(17.4, 6.6)], [hp(11, 3.4), hp(12.4, 3.4), hp(11.7, 5.6)], [jw(15.4, 5.0), jw(16.8, 5.0), jw(16.1, 2.0)]]
        cv.add(cv.um(fangs), [(222, 212, 188)], line=False, cast=False)
    skull = cv.um(circles=[(*hp(0, -1), 11.0)]) | cv.um([spline([hp(2, -8), hp(10, -6.4), hp(18, -3.6), hp(21.6, -0.6), hp(21.4, 3.6), hp(12, 4.6), hp(2, 7)], 5)])
    cheek = shag(cv, cv.um([spline([hp(-6, 3), hp(1, 6), hp(4, 10), hp(-2, 11), hp(-8, 9)], 4)]), G, 17, out=1.6)
    head = skull | cheek
    cv.add(head, Fr, round=7, contrast=1.0, bias=-0.02, frame=cv.fr(G, ha), noise=0.12, nscale=2.0)
    muz = cv.um([spline([hp(8, -3), hp(16, -3.2), hp(21.4, -0.6), hp(21, 3.6), hp(12, 4.4), hp(7, 3)], 4)]) & head
    cv.add(muz, BMUZ, line=False, round=3, bias=-0.02, noise=0.08)
    cv.add(cv.um([spline([hp(19.2, -2.6), hp(22.4, -1.6), hp(22.6, 1.4), hp(20, 1.6)], 3)]), [(16, 10, 12), (34, 24, 26), (64, 52, 54)], line=False, round=2)  # the nose
    if mouth <= 0.12: cv.add(cv.um([[hp(9, 3.6), hp(20, 3.0), hp(20, 3.9), hp(9, 4.4)]]) & head, [Fr[0]], line=False)
    # the scars: three old rakes across the muzzle and brow, and a notch from the near ear
    for (x0, y0, x1, y1) in [(9, -7.4, 15.5, 2.6), (12.2, -6.6, 18.2, 2.2), (4.0, -9.6, 8.6, -2.6)]:
        sc = path(cv, [hp(x0, y0), hp((x0 + x1) / 2 + 0.6, (y0 + y1) / 2), hp(x1, y1)], 0.55, 0.4) & head
        cv.add(sc, SCAR, line=False, round=1, bias=0.1, noise=0)
        cv.add(shift(sc, _it(cv), 0) & head & ~sc, [Fr[0]], line=False)
    cv.add(cv.um([spline([hp(2, -7.4), hp(8.4, -6.2), hp(9.6, -4.0), hp(4, -3.4), hp(1, -4.6)], 4)]) & head, [Fr[1]], line=False)   # the brow's shadow
    if lit > 0.3:
        cv.add(cv.um([[hp(5.0, -5.0), hp(7.6, -5.2), hp(7.8, -3.4), hp(5.2, -3.2)]]) & head, [(30, 14, 8)], line=False)
        cv.add(cv.um([[hp(6.2, -5.0), hp(7.6, -5.1), hp(7.6, -4.0), hp(6.2, -3.9)]]) & head, AMBER_EYE, line=False, emissive=True)
    else: cv.add(cv.um([[hp(4.6, -4.4), hp(7.8, -4.6), hp(7.8, -3.8), hp(4.6, -3.6)]]) & head, [Fr[0]], line=False)

    if raised: pF = foreleg(Pz['fF'], False)                       # a paw raised over the head is drawn in front of it
    # the roar and the rake
    amt = Pz.get('roar', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        for i in range(1 + int(2.6 * amt)): crescent(cv, hp(22, 3), 9 + 8 * i, math.degrees(ha), 84, 3.0 - 0.5 * i, GL)
    if sm: claw_marks(cv, sm[0], math.radians(sm[1]), sm[2], GL, gap=5.5)
    cv.glowc = WHITEGOLDC; cv.glowa = Pz.get('glow', 115) * (0.3 + 0.7 * lit)
    if Pz.get('dead', 0) > 0.5: lights_out(cv); cv.glowa = 0
    b.points = dict(tip=pF, hand=pF, head=G, chest=C, eye=hp(6.8, -4.4))
    return b

AMBER_EYE = ramp('#d88a2a', '#ffc860', '#fff0c0')

def BP(**kw):
    d = dict(head=0, mouth=0.15, sway=0.0, lit=1.0, roar=0.0); d.update(kw); return d

BEAR_POSES = dict(
    guard=BP(hip=(-30, -50), off=(16, -56), grip=(46, -52), head=16, fF=(26, -3), fF2=(15, -3), fB=(-22, -3), fB2=(-33, -3)),
    wind=BP(hip=(-30, -46), off=(-12, -94), grip=(2, -116), head=-14, paw_front=1, fF=(-20, -128), fF2=(14, -100), fB=(-18, -3), fB2=(-32, -3), mouth=0.75, sway=0.6),
    swing=BP(hip=(-22, -48), off=(2, -92), grip=(22, -108), head=4, paw_front=1, fF=(54, -92), fF2=(22, -82), fB=(-12, -3), fB2=(-28, -3), mouth=0.9, sway=-0.5,
             smear=((50, -100), 30, 34)),
    hit=BP(hip=(-16, -48), off=(26, -62), grip=(56, -56), head=24, fF=(66, -6), fF2=(42, -3), fB=(-6, -3), fB2=(-22, -3), mouth=1.0, sway=-1.1,
           smear=((66, -34), 70, 40)),
    back=BP(hip=(-24, -50), off=(20, -58), grip=(50, -56), head=18, fF=(36, -3), fF2=(24, -3), fB=(-14, -3), fB2=(-28, -3), mouth=0.4, sway=-0.4),
    cast=BP(hip=(-30, -50), off=(12, -64), grip=(42, -74), head=-26, fF=(26, -3), fF2=(16, -3), fB=(-22, -3), fB2=(-33, -3), mouth=1.0, roar=1.0, sway=0.4),
    hurt=BP(hip=(-36, -50), off=(4, -70), grip=(24, -86), head=-34, fF=(16, -14), fF2=(22, -3), fB=(-28, -3), fB2=(-40, -3), mouth=0.6, sway=1.2),
    dash=BP(hip=(-26, -46), off=(20, -48), grip=(52, -44), head=14, fF=(56, -12), fF2=(42, -3), fB=(-60, -12), fB2=(-48, -3), mouth=0.5, sway=-1.4, charge=1),
    block=BP(hip=(-32, -44), off=(10, -44), grip=(38, -38), head=30, paw_front=1, fF=(40, -46), fF2=(20, -3), fB=(-24, -3), fB2=(-34, -3), mouth=0.5),
    kneel=BP(hip=(-30, -36), off=(12, -28), grip=(42, -20), head=30, fF=(36, -3), fF2=(26, -3), fB=(-14, -3), fB2=(-24, -3), mouth=0.2, lit=0.5),
    down=BP(hip=(-36, -17), off=(12, -16), grip=(46, -11), head=22, fF=(60, -4), fF2=(52, -8), fB=(12, -4), fB2=(4, -8), mouth=0.1, lit=0.0, dead=1),
)

def _beast_clips(poses, bob=0.8):
    """the 22 frames of a beast, in the same order as the humanoids' (export.clips_for)"""
    def run(spec):
        S = spec['poses']; k = spec.get('canvas', {}).get('k', 1.38); g = S['guard']; out = []
        for Pz, a in stances.idle_cycle(S, 8, k, spec.get('bob', bob)): out.append(('idle', Pz, a))
        out += [('hold', S['wind'], 1.0), ('hold', stances.mix(g, S['wind'], 0.55), 0.5), ('hold', S['back'], 5.1), ('hold', dict(S['hit'], sway=-0.3, smear=None, smash=0.0), 4.1)]
        out += [('swing', S['swing'], 2.2), ('swing', dict(S['hit'], glow=170), 3.0)]
        out += [('cast', dict(stances.mix(g, S['cast'], 0.6), glow=150), 0.8), ('cast', dict(S['cast'], glow=200), 1.6), ('cast', dict(S['cast'], glow=235, sway=0.8), 2.6)]
        out += [('hurt', S['hurt'], 2.0), ('dash', S['dash'], 3.0), ('block', S['block'], 0.4), ('kneel', S['kneel'], 1.0), ('down', S['down'], 0.0)]
        return out + stances.motion_clips(S)
    return run

JUNGLE_BEAR = dict(stance='custom', glowc=WHITEGOLDC, glowhex='#f0c878', pal=P(glow=WHITEGOLD), builder=jungle_bear, poses=BEAR_POSES, bob=0.9,
                   clips=_beast_clips(BEAR_POSES), canvas=dict(W=600, H=440, ox=290, gy=390, k=1.38),
                   portrait=portrait_at(jungle_bear, dict(BEAR_POSES['guard'], head=4), (48, -56), 0.62, at=(0.42, 0.5)),
                   body_box=dict(top=114, w=150, cx=8, cy=58),
                   bg=((58, 44, 30), (22, 16, 14)), edge=(220, 170, 90))


# =====================================================================================
# Fire Lion: a lean tawny lion whose mane is living flame; its tail ends in a flame that sheds embers.
# It pounces with its claws out (the swing) and roars a blast of fire (the cast)
# =====================================================================================
LFUR = ramp('#22100a', '#3a1e0e', '#5a3214', '#7c481c', '#9e6226', '#bc7e34', '#d69c4a', '#ecbe6e')    # tawny, warm in the light
LBELLY = ramp('#5a3418', '#80522a', '#a6763e', '#c69a5a', '#e0bc80', '#f2d8a6')
FIRE = ramp('#7a1608', '#b8300e', '#e45418', '#f8842a', '#ffb844', '#ffe27e', '#fff8d8')              # the mane, rim to heart
FIREGL = ramp('#ff8a2a', '#ffd070', '#fff4cc'); FIREC = (255, 138, 50)
LEYE = ramp('#ffb02a', '#ffe680', '#fffbe0')

def flame(cv, b, a, L, wd, ph, seed=0, layer=0, curl=0.35, rise=0.45):
    """one tongue of flame from b along angle a (radians), length L; it bends upward and flickers with the phase"""
    rs = np.random.RandomState(seed); fl = 0.78 + 0.22 * math.sin(ph * 2 + seed * 1.7) + 0.08 * math.sin(ph * 5 + seed)
    L = L * fl; u = (math.cos(a), math.sin(a)); n = (-u[1], u[0]); wv = 0.18 * L * math.sin(ph * 3 + seed * 2.3) * (0.6 + 0.4 * rs.rand())
    p1 = (b[0] + u[0] * L * 0.35 + n[0] * wv * 0.5, b[1] + u[1] * L * 0.35 + n[1] * wv * 0.5 - L * rise * 0.15)
    p2 = (b[0] + u[0] * L * 0.7 - n[0] * wv * curl, b[1] + u[1] * L * 0.7 - n[1] * wv * curl - L * rise * 0.35)
    tip = (b[0] + u[0] * L + n[0] * wv, b[1] + u[1] * L + n[1] * wv - L * rise * 0.6)
    return ribbon([b, p1, p2, tip], [wd, wd * 0.95, wd * 0.55, 0.12])

def fire_mass(cv, base, tongues, ph, seed, heat=1.0, layers=3, core=0.0):
    """a body of flame: tongues (angle deg, length, width) from base, drawn in layers from the red rim to the pale heart"""
    if heat < 0.2:                                                      # spent: a smouldering, dark mass
        m = cv.um([flame(cv, base, math.radians(a), L * 0.5, wd, 0.0, seed + i) for i, (a, L, wd) in enumerate(tongues)])
        cv.add(m, [(40, 22, 20), (60, 30, 24), (84, 40, 28)], round=3, bias=0.0, noise=0.2, nscale=2)
        return m
    allm = np.zeros((cv.H, cv.W), bool)
    for k in range(layers):
        z = 1.0 - 0.22 * k
        m = cv.um([flame(cv, base, math.radians(a), L * z * heat, wd * z, ph + k * 0.7, seed + i * 3 + k) for i, (a, L, wd) in enumerate(tongues)],
                  circles=[(base[0], base[1], core * z)] if core else ())
        cv.add(m, [FIRE[0], FIRE[1], FIRE[2], FIRE[3]] if k == 0 else (FIRE[2:6] if k == 1 else FIRE[4:7]), line=False, emissive=True, round=3,
               bias=0.0 + 0.12 * k, noise=0.2, nscale=2.0, dither=0.15, cast=False)
        if k == 0: allm = m
    return allm

def embers(cv, base, ph, n=5, rise=30.0, drift=-14.0, spread=5.0, r=0.9, seed=0):
    """sparks that leave a point, drift back and up, and die"""
    cs = []
    for i in range(n):
        t = ((ph / (2 * math.pi)) + i / n + seed * 0.37) % 1.0
        x = base[0] + drift * t + spread * math.sin(i * 2.4 + seed) + 2.0 * math.sin(ph * 2 + i * 1.9)
        y = base[1] - rise * t
        cs.append((x, y, r * (1.2 - 0.75 * t)))
    cv.add(cv.um(circles=cs), FIREGL[:2], line=False, emissive=True, cast=False)

def fire_lion(cv, spec, Pz, ph=0.0):
    """pose keys: hip, off (chest), grip (head centre), head (degrees), fF, fF2, fB, fB2 (paws), tail (tip from root), mouth,
    claws (1 out), blast (the fire roar), lit"""
    b = _Body(); Fr = LFUR; FD = dark(LFUR, 8, 0.72); lit = Pz.get('lit', 1.0); heat = Pz.get('heat', 1.0)
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); mouth = Pz.get('mouth', 0.0); claws = Pz.get('claws', 0.0)
    HS = 1.2
    def hp(x, y): return rot((x * HS, y * HS), ha, G)
    ba = _ang(H, C); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.1, nscale=2.4, dither=0.05)

    def paw(pw, la, rmp, far, front):
        _paw(cv, pw, (la - math.pi / 2) * 0.7, rmp, size=0.68, claws=3 if (claws > 0.5 and front) else 0, clawL=6.0, far=far)

    def foreleg(pw, far):
        sh = bp(BL - (0 if far else 2.5), 4.5); rmp = FD if far else Fr
        el, pw = leg2(cv, sh, pw, 21, 20, 1, 9.0 if not far else 8.0, 4.4, 3.3, rmp, dict(noise=0.08), blend=not far)
        paw(pw, _ang(el, pw), rmp, far, True)
        return pw

    def hindleg(pw, far):
        hj = bp(2.0 if far else 0.0, 4.0); rmp = FD if far else Fr
        u, d = _unit(pw, hj); t = _clamp((d - 34) / 12)
        dx, dy = (1 - t) * -0.34 + t * u[0], (1 - t) * -0.94 + t * u[1]; nn = math.hypot(dx, dy) or 1
        hk = (pw[0] + dx / nn * 14.5, pw[1] + dy / nn * 14.5); hk = reach(hj, hk, 33.0); pw = reach(hk, pw, 14.6)
        kn = ik(hj, hk, 18.0, 16.0, -1)
        cv.add(cv.ulimb(hj, kn, 10.5 if not far else 9, 4.6), rmp, round=6, bias=-0.04, frame=cv.fr(hj, _ang(hj, kn)), line=far, **FUR)
        cv.add(cv.ulimb(kn, hk, 4.0, 2.4), rmp, round=3, bias=-0.06, noise=0.06)
        cv.add(cv.ulimb(hk, pw, 2.4, 2.4), rmp, round=2, bias=-0.06, noise=0.04)
        paw(pw, _ang(hk, pw), rmp, far, False)

    sm = Pz.get('smear')
    if Pz.get('leap'):
        streaks(cv, [(bp(-6, o), bp(-6 - ln, o + 7), wd) for (o, ln, wd) in [(-6, 40, 1.5), (3, 52, 2.0), (10, 34, 1.3)]], FIREGL)

    # the far side of the mane, behind everything
    mb = hp(-5, -1); mh = heat * lit
    fire_mass(cv, mb, [(-150, 26, 5.6), (-120, 30, 6.0), (-95, 26, 5.4), (-175, 24, 5.4), (160, 20, 5.0), (-70, 20, 4.6)], ph + 1.3, 70, heat=mh * 0.95, layers=2, core=12)

    foreleg(Pz['fF2'], True); hindleg(Pz['fB2'], True)

    # the tail: long and thin, a tuft of flame at its tip that sheds embers
    tb = bp(-6.0, -3.0); tv = Pz.get('tail', (-22, 18)); tc = Pz.get('tcurl', 5.0)
    tip = (tb[0] + tv[0] + w * 4 + 1.2 * sn(1.1), min(tb[1] + tv[1] + 1.5 * sn(2.0), -4))
    u, d = _unit(tb, tip); n = (-u[1], u[0])
    c1 = (tb[0] + (tip[0] - tb[0]) * 0.35 - n[0] * tc, tb[1] + (tip[1] - tb[1]) * 0.35 - n[1] * tc)
    c2 = (tb[0] + (tip[0] - tb[0]) * 0.7 + n[0] * tc * 0.6 + sn(0.4), tb[1] + (tip[1] - tb[1]) * 0.7 + n[1] * tc * 0.6)
    tend = (tip[0] + u[0] * 4 - n[0] * 3, tip[1] + u[1] * 4 - n[1] * 3)
    cv.add(cv.um([ribbon([tb, c1, c2, tip, tend], [2.6, 2.0, 1.6, 1.4, 1.2])]), Fr, round=3, bias=-0.06, noise=0.06)
    fire_mass(cv, tend, [(-90 + 20 * sn(0.3), 10, 3.2), (-130, 8, 2.6), (-55, 8, 2.6), (-160, 6, 2.0)], ph * 1.4, 90, heat=mh * 0.9)
    if mh > 0.2: embers(cv, tend, ph, n=5, rise=26, drift=-12 - 10 * abs(w), seed=2)

    # the body: deep chest, a narrow waist, powerful shoulders and haunch
    waist = bp(BL * 0.5, -1.0)
    body = (cv.um(circles=[(*bp(0, 0.5), 12.0)]) | cv.ulimb(bp(0, 0), waist, 11.5, 9.4) | cv.ulimb(waist, C, 9.4, 13.4) |
            cv.um(circles=[(*bp(BL - 2, -2.5), 12.8)]) | cv.ulimb(bp(BL + 2, -3), hp(-5, 2), 10.5, 8.0))
    cv.add(body, Fr, round=9, contrast=1.05, bias=-0.05, frame=cv.fr(H, ba), **FUR)
    cv.add(band(body, 0, 1, _it(cv, 3)) & cv.ulimb(bp(2, 8), bp(BL + 4, 10), 7, 9), LBELLY[1:5], line=False, round=2, bias=0.0, noise=0.1, cast=False)   # the pale belly
    cv.add(cv.um([spline([bp(BL - 10, -10), bp(BL - 4, -12.5), bp(BL + 2, -10), bp(BL - 2, -6), bp(BL - 9, -6)], 4)]) & body, [Fr[6]], line=False)   # the shoulder blade
    cv.add(cv.um(circles=[(*bp(-2, -6.5), 2.6)]) & body, [Fr[6]], line=False)                                                                         # the hip

    hindleg(Pz['fB'], False)
    pF = foreleg(Pz['fF'], False)

    # the near mane: flame wrapping the neck and chest, rising behind the head
    fire_mass(cv, hp(-6, 4), [(-95, 24, 6.0), (-125, 28, 6.6), (-155, 26, 6.4), (178, 24, 6.2), (150, 22, 6.0), (122, 22, 6.0), (96, 22, 6.0), (70, 18, 5.4), (-65, 18, 5.0), (45, 12, 4.4)], ph, 30, heat=mh, core=13)

    # the head: broad, a short muzzle, a dark nose pad, gold eyes
    jo = (3.0, 4.6); ja = mouth * 0.62
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(3, 3.6), hp(14, 3.4), jw(13, 5.0), jw(3, 5.6)]]), [(60, 14, 10), (110, 30, 16)], line=False, cast=False)
    cv.add(cv.um([spline([jw(1, 4.0), jw(8, 4.6), jw(13, 4.6), jw(13, 6.8), jw(6, 8.6), jw(0, 8.2)], 4)]), LBELLY, round=3, bias=-0.12, noise=0.04)
    if mouth > 0.3:
        cv.add(cv.um([[hp(11.6, 3.4), hp(13.0, 3.4), hp(12.2, 7.2)], [hp(6.6, 3.6), hp(7.8, 3.6), hp(7.2, 5.6)], [jw(10.8, 4.8), jw(12.0, 4.8), jw(11.4, 1.6)]]), [(236, 226, 200)], line=False, cast=False)
    head = cv.um(circles=[(*hp(0, -0.5), 8.8)]) | cv.um([spline([hp(2, -7), hp(9, -5.4), hp(14.6, -2.2), hp(15.4, 1.6), hp(13.6, 4.2), hp(4, 5.6), hp(-2, 7.4)], 5)])
    cv.add(head, Fr, round=6, contrast=1.05, bias=0.0, frame=cv.fr(G, ha), noise=0.06, nscale=2.2)
    muz = cv.um([spline([hp(7, -1.6), hp(13, -1.8), hp(15.4, 1.0), hp(14, 4.4), hp(8, 5.0), hp(5.6, 2.6)], 4)]) & head
    cv.add(muz, LBELLY, line=False, round=3, bias=0.0, noise=0.05)
    cv.add(cv.um([[hp(12.4, -2.0), hp(15.6, -0.8), hp(15.2, 1.4), hp(12.6, 0.4)]]), [(40, 18, 16), (78, 38, 34)], line=False, round=2)          # the nose pad
    cv.add(cv.um([spline([hp(3.6, -6.4), hp(9.6, -4.8), hp(12.6, -2.6), hp(8, -2.8), hp(3.6, -3.6)], 4)]) & head, [Fr[2]], line=False)       # the brow and the line down the nose
    cv.add(path(cv, [hp(8.4, -3.2), hp(12.2, -1.2)], 0.45) & head, [Fr[1]], line=False)
    if mouth <= 0.12: cv.add(cv.um([[hp(6, 4.0), hp(14, 3.6), hp(14, 4.3), hp(6, 4.8)]]) & head, [Fr[1]], line=False)
    for (x, y) in [(10.6, 2.0), (12.0, 2.6), (10.0, 3.4)]: cv.add(cv.um(circles=[(*hp(x, y), 0.45)]) & head, [Fr[2]], line=False)               # whisker spots
    ear = cv.um([spline([hp(-5.6, -6.4), hp(-3.6, -10.6), hp(-0.6, -10.2), hp(-0.6, -6.6)], 4)])
    cv.add(ear, Fr, round=2, bias=-0.04, noise=0.05)
    cv.add(cv.um(circles=[(*hp(-2.8, -8.2), 1.3)]) & ear, [Fr[1]], line=False)
    if lit > 0.3:
        cv.add(cv.um([[hp(3.8, -3.6), hp(8.0, -3.8), hp(8.2, -1.6), hp(4.4, -1.6)]]) & head, [(30, 10, 6)], line=False)
        cv.add(cv.um([[hp(4.6, -3.4), hp(7.6, -3.6), hp(7.6, -1.9), hp(4.8, -1.8)]]) & head, LEYE, line=False, emissive=True)
    else: cv.add(cv.um([[hp(3.8, -2.8), hp(8.0, -3.0), hp(8.0, -2.2), hp(3.8, -2.0)]]) & head, [Fr[0]], line=False)
    # the ruff of flame that frames the face (in front of the head's back edge)
    fire_mass(cv, hp(-6.5, 0.5), [(-115, 13, 3.8), (-145, 13, 3.8), (175, 12, 3.6), (145, 11, 3.4), (115, 10, 3.0), (-85, 10, 3.0)], ph + 2.1, 50, heat=mh, layers=3)

    # the roar of fire
    amt = Pz.get('blast', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        o = jw(14, 4.0); a0 = math.degrees(ha) + 8
        L = 20 + 46 * amt
        cone = [(a0 + d, L * (1 - abs(d) / 60), 4.5 + 4 * amt) for d in (-18, -9, 0, 9, 18)]
        cone += [(a0 + d, L * 0.7, 3.4 + 3 * amt) for d in (-26, 26)]
        for i, (a, ln, wd) in enumerate(cone):
            cv.add(cv.um([flame(cv, o, math.radians(a), ln, wd, ph + i, 200 + i, rise=0.12)]), FIRE[1:], line=False, emissive=True, round=4, bias=0.12 + 0.05 * (2 - abs(i - 2)), noise=0.2, nscale=2.6, dither=0.15, cast=False)
        cv.add(cv.um([flame(cv, o, math.radians(a0), L * 0.6, 3.4 + 2 * amt, ph, 260, rise=0.1)]), FIRE[4:], line=False, emissive=True, round=3, bias=0.1, noise=0.1, cast=False)
        embers(cv, (o[0] + L * 0.7, o[1]), ph, n=6, rise=22, drift=8, spread=8, r=1.0, seed=5)
    if sm: claw_marks(cv, sm[0], math.radians(sm[1]), sm[2], FIREGL, gap=4.6)
    cv.glowc = FIREC; cv.glowa = Pz.get('glow', 115) * (0.25 + 0.75 * lit) * (1.15 if mh > 0.2 else 0.0)
    if Pz.get('dead', 0) > 0.5: lights_out(cv); cv.glowa = 0
    b.points = dict(tip=pF, hand=pF, head=G, chest=C, eye=hp(6.2, -2.6))
    return b

def LP(**kw):
    d = dict(head=0, mouth=0.1, sway=0.0, lit=1.0, heat=1.0, claws=0, blast=0.0, tcurl=5.0); d.update(kw); return d

LION_POSES = dict(
    guard=LP(hip=(-22, -44), off=(14, -45), grip=(34, -54), head=10, fF=(22, -3), fF2=(13, -3), fB=(-26, -3), fB2=(-17, -3), tail=(-22, 20), mouth=0.2),
    wind=LP(hip=(-28, -34), off=(6, -32), grip=(26, -36), head=14, fF=(20, -3), fF2=(13, -3), fB=(-30, -3), fB2=(-22, -3), tail=(-26, 8), mouth=0.5, sway=0.6),
    swing=LP(hip=(-12, -52), off=(22, -62), grip=(42, -70), head=-6, fF=(62, -56), fF2=(55, -48), fB=(-34, -20), fB2=(-27, -14), tail=(-30, -6), mouth=0.9, sway=-0.6, claws=1, leap=1,
             smear=((64, -46), 100, 28)),
    hit=LP(hip=(2, -40), off=(36, -38), grip=(56, -44), head=18, fF=(60, -3), fF2=(52, -6), fB=(-18, -10), fB2=(-10, -6), tail=(-30, -4), mouth=1.0, sway=-1.2, claws=1,
           smear=((62, -22), 75, 30)),
    back=LP(hip=(-12, -42), off=(22, -43), grip=(42, -50), head=10, fF=(32, -3), fF2=(24, -3), fB=(-16, -3), fB2=(-8, -3), tail=(-22, 14), mouth=0.4, sway=-0.4),
    cast=LP(hip=(-24, -42), off=(12, -48), grip=(32, -56), head=-4, fF=(22, -3), fF2=(14, -3), fB=(-26, -3), fB2=(-18, -3), tail=(-24, 4), mouth=1.0, blast=1.0, sway=0.5),
    hurt=LP(hip=(-28, -42), off=(4, -52), grip=(20, -66), head=-30, fF=(12, -10), fF2=(18, -3), fB=(-30, -3), fB2=(-22, -3), tail=(-12, 18), mouth=0.6, sway=1.2, heat=0.6),
    dash=LP(hip=(-18, -40), off=(18, -40), grip=(38, -44), head=8, fF=(52, -14), fF2=(44, -8), fB=(-52, -12), fB2=(-44, -8), tail=(-30, -2), mouth=0.3, sway=-1.4, leap=1),
    block=LP(hip=(-26, -34), off=(8, -32), grip=(26, -36), head=20, fF=(26, -3), fF2=(16, -3), fB=(-26, -3), fB2=(-18, -3), tail=(-14, 14), tcurl=8, mouth=0.7),
    kneel=LP(hip=(-24, -28), off=(10, -16), grip=(28, -14), head=24, fF=(32, -3), fF2=(24, -3), fB=(-20, -3), fB2=(-12, -3), tail=(-22, 20), mouth=0.1, lit=0.6, heat=0.5),
    down=LP(hip=(-22, -11), off=(16, -11), grip=(36, -9), head=16, fF=(44, -3), fF2=(40, -8), fB=(10, -3), fB2=(6, -8), tail=(-32, 6), tcurl=-2, lit=0.0, heat=0.0, dead=1),
)

FIRE_LION = dict(stance='custom', glowc=FIREC, glowhex='#ff8a32', pal=P(glow=FIREGL), builder=fire_lion, poses=LION_POSES, bob=0.8,
                 clips=_beast_clips(LION_POSES), canvas=dict(W=560, H=400, ox=270, gy=350, k=1.38),
                 portrait=portrait_at(fire_lion, dict(LION_POSES['guard'], head=2), (34, -56), 0.7, at=(0.42, 0.5)),
                 body_box=dict(top=112, w=124, cx=10, cy=58),
                 bg=((70, 30, 18), (26, 12, 10)), edge=(240, 150, 70))


# =====================================================================================
# Demon Gorilla (a boss): a hulking ape, black-red hide, small curved horns, red eyes, cracked molten veins over the
# bare chest and down the arms. It knuckle-walks; its swing raises both fists and smashes the ground; its cast beats
# its chest and sends out a red shockwave
# =====================================================================================
GHIDE = ramp('#050405', '#0a0708', '#110b0c', '#191011', '#231415', '#2e1818', '#3c1d1c', '#4e2522')    # black fur, red beneath
GSKIN = ramp('#0e0608', '#1a0a0c', '#281010', '#371614', '#481c18', '#5c241e', '#723026')                # bare, leathery hide
GRIDGE = ramp('#2a0a0c', '#44100f', '#601614', '#7e1e18', '#9c2a1c')                                      # the red-tipped crest of the back
GHORN = ramp('#0e0a0a', '#221a18', '#3a2e28', '#56483c', '#786652', '#9c8a70')
MOLTEN = ramp('#a81a0a', '#f0401a', '#ff8a3a', '#ffd27a', '#fff4d0'); MOLTENC = (255, 72, 40)
GFANG = ramp('#5a4e44', '#9a8c78', '#d4c8b0', '#f2ead6')

def crack_paths(rs, o, a, L, n=3, depth=2):
    """a branching crack from o along angle a (unit space): a list of polylines"""
    out = []
    def grow(p, ang, ln, d):
        pts = [p]; q = p
        for i in range(3):
            ang += (rs.rand() - 0.5) * 0.9; seg = ln / 3
            q = (q[0] + math.cos(ang) * seg, q[1] + math.sin(ang) * seg); pts.append(q)
        out.append(pts)
        if d > 0:
            for k in range(rs.randint(1, 3)):
                grow(pts[1 + k % 3], ang + (rs.rand() - 0.5) * 2.2, ln * 0.55, d - 1)
    for i in range(n): grow(o, a + (rs.rand() - 0.5) * 1.2, L * (0.7 + 0.5 * rs.rand()), depth)
    return out

def molten(cv, polys, within, heat, w0=0.75, w1=0.35):
    """glowing veins: polylines of molten light, clipped to `within`"""
    m = np.zeros((cv.H, cv.W), bool)
    for pl in polys: m |= path(cv, pl, w0, w1)
    m &= within
    if heat < 0.15: cv.add(m, [(20, 10, 12)], line=False, cast=False); return m
    if heat < 0.6: cv.add(m, [(96, 24, 16), (120, 34, 20)], line=False, cast=False); return m
    halo = ndi.binary_dilation(m, iterations=_it(cv)) & within & ~m
    cv.add(halo, [(120, 26, 18), (150, 34, 20)], line=False, cast=False)
    cv.add(m, MOLTEN[1:] if heat > 1.2 else MOLTEN[:4], line=False, emissive=True, round=1, bias=0.1, noise=0.2, nscale=1.5, cast=False)
    return m

def ell_band(c, rx, ry, th, t0=0.0, t1=2 * math.pi, n=40):
    out, inn = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; k = math.sin(math.pi * i / n) ** 0.6 if (t1 - t0) < 6 else 1.0
        out.append((c[0] + math.cos(t) * rx, c[1] + math.sin(t) * ry)); inn.append((c[0] + math.cos(t) * (rx - th * k), c[1] + math.sin(t) * (ry - th * k * ry / rx)))
    return out + inn[::-1]

def demon_gorilla(cv, spec, Pz, ph=0.0):
    """pose keys: hip, off (the top of the chest, between the shoulders), grip (head centre), head (degrees), hN, hF (near and far
    fists), fN, fF (feet), mouth, heat (the veins), beat (the chest-beat shockwave), smash (the impact), lit"""
    b = _Body(); Fr = GHIDE; FD = dark(GHIDE, 8, 0.7); heat = Pz.get('heat', 1.0) * Pz.get('lit', 1.0); lit = Pz.get('lit', 1.0)
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); mouth = Pz.get('mouth', 0.0)
    HS = 1.15
    def hp(x, y): return rot((x * HS, y * HS), ha, G)
    ba = _ang(H, C); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.16, nscale=2.0, dither=0.07)
    rs = np.random.RandomState(5)

    def arm(sh, fist, far, seed):
        rmp = FD if far else Fr; sk = dark(GSKIN, 7, 0.7) if far else GSKIN
        fist = reach(sh, fist, 41 + 38 - 0.5); el = ik(sh, fist, 41, 38, 1)
        wr = _l(el, fist, 0.84)
        up = shag(cv, cv.ulimb(sh, el, 13 if not far else 11.5, 9.5), sh, seed, out=2.0)
        cv.add(up, rmp, round=7, bias=-0.04 if far else 0.03, frame=cv.fr(sh, _ang(sh, el)), tex=strands(seed, sy=4.5), **FUR)
        fo = shag(cv, cv.ulimb(el, wr, 9.5, 10.5), el, seed + 1, out=2.4, sx=1.0, sy=3.0)
        cv.add(fo, rmp, round=6, bias=-0.05 if far else 0.02, frame=cv.fr(el, _ang(el, wr)), tex=strands(seed + 1, sy=3.5), **FUR)
        # the fist: knuckles down, the fingers' backs bare
        fa = _ang(el, fist)
        def q(x, y): return rot((x, y), fa, fist)
        fm = cv.um([spline([q(-6, -8), q(3, -8.6), q(8.6, -5), q(9.4, 2), q(6.4, 7.6), q(-3, 8.2), q(-7.4, 4)], 5)])
        cv.add(fm, sk, round=5, bias=-0.02, noise=0.08, frame=cv.fr(fist, fa))
        for k in range(3): cv.add(path(cv, [q(2.6, -5 + k * 4.2), q(8.0, -3.6 + k * 3.8)], 0.4) & fm, [sk[0]], line=False)
        if not far:
            inner = ndi.binary_erosion(up | fo, iterations=_it(cv, 2))
            molten(cv, crack_paths(np.random.RandomState(seed), _l(sh, el, 0.3), _ang(sh, el), 22, n=1, depth=1) +
                   crack_paths(np.random.RandomState(seed + 7), _l(el, wr, 0.15), _ang(el, wr), 20, n=2, depth=1), inner, heat, 0.7, 0.3)
        return fist

    def leg(hj, ft, far, seed):
        rmp = FD if far else Fr; sk = dark(GSKIN, 7, 0.7) if far else GSKIN
        an = (ft[0] - 4, ft[1] - 5)
        kn, an = leg2(cv, hj, an, 24, 22, -1, 13 if not far else 11.5, 9, 7, rmp, dict(tex=strands(seed)), furry=seed if not far else None)
        def q(x, y): return (an[0] + x, an[1] + y)
        fm = cv.um([spline([q(-6, -3), q(4, -4), q(12, -1.6), q(17, 2.4), q(16, 5.4), q(-6, 5.4), q(-8, 1)], 5)])
        cv.add(fm, sk, round=3, bias=-0.04, noise=0.08)
        for x in (10.5, 13.5): cv.add(path(cv, [q(x, 1.4), q(x + 1.2, 5.2)], 0.35) & fm, [sk[0]], line=False)

    sm = Pz.get('smear')
    if Pz.get('charge'):
        streaks(cv, [(bp(4, o), bp(4 - ln, o + 3), wd) for (o, ln, wd) in [(-18, 46, 1.8), (-4, 60, 2.4), (10, 40, 1.6)]], MOLTEN[1:4])

    shN, shF = bp(BL - 13, 5), bp(BL - 5, -6)
    hjN, hjF = bp(2, 8), bp(5, -1)
    # the far side
    arm(shF, Pz['hF'], True, 21)
    leg(hjF, Pz['fF'], True, 31)
    leg(hjN, Pz['fN'], False, 33)

    # the trunk: a small pelvis, a vast chest, the hump of muscle behind the head
    nk0, nk1 = bp(BL + 2, -6), hp(-6, 3)
    body = (cv.um(circles=[(*bp(0, 0), 17)]) | cv.ulimb(bp(0, 0), bp(BL - 6, 2), 17, 26) | cv.um(circles=[(*bp(BL - 6, 5), 27)]) |
            cv.um(circles=[(*bp(BL - 6, -12), 20)]) | cv.ulimb(nk0, nk1, 16, 11))
    body = shag(cv, body, H, 17, out=2.4)
    cv.add(body, Fr, round=13, contrast=1.05, bias=-0.04, frame=cv.fr(H, ba), tex=strands(19, sy=5.0), **FUR)
    # the red crest along the back
    back = body & ~shift(body, _it(cv, 3), _it(cv, 4)) & cv.ulimb(bp(-6, -14), bp(BL + 2, -26), 16, 16)
    cv.add(back & blotches(cv, H, 1.5, -0.12, 9), GRIDGE, line=False, round=2, bias=0.04, noise=0.3, nscale=1.4, cast=False)
    # the bare chest: two great slabs of muscle, split by molten cracks
    cc = bp(BL - 6, 12)
    chest = cv.um([spline([bp(BL - 26, 12), bp(BL - 14, 6), bp(BL + 2, 4), bp(BL + 10, 10), bp(BL + 8, 24), bp(BL - 6, 30), bp(BL - 22, 25)], 5)]) & ndi.binary_erosion(body, iterations=_it(cv, 2))
    cv.add(chest, GSKIN, round=6, contrast=1.15, bias=-0.04, noise=0.1, nscale=2.2, frame=cv.fr(cc, ba), line=False, cast=False)
    cv.add(path(cv, [bp(BL - 3, 5), bp(BL - 7, 14), bp(BL - 13, 22)], 0.6) & chest, [GSKIN[0]], line=False)                         # the split between the pecs
    cv.add(band(chest, 0, 1, _it(cv, 2)) & chest, [GSKIN[1]], line=False)
    molten(cv, crack_paths(np.random.RandomState(3), bp(BL - 4, 12), ba + math.pi * 0.6, 14, n=3, depth=2) +
           crack_paths(np.random.RandomState(4), bp(BL - 14, 18), ba + math.pi * 0.2, 11, n=2, depth=1), ndi.binary_erosion(chest, iterations=_it(cv)), heat)
    # a few hanging strands of longer hair along the belly
    for (x, y) in [(6, 14), (14, 18), (BL * 0.5, 20)]:
        o = bp(x, y); cv.add(cv.um([ribbon([o, (o[0] - 1 + w, o[1] + 4), (o[0] - 2 + w * 2, o[1] + 8)], [1.4, 1.1, 0.2])]), Fr, round=2, bias=-0.06, noise=0.1)

    # the head: a peaked crest, a heavy brow over red eyes, a deep muzzle with fangs, two small curved horns
    def horn(base, far):
        rmp = dark(GHORN, 6, 0.7) if far else GHORN
        cs = [hp(*base), hp(base[0] - 1.5, base[1] - 4.5), hp(base[0] - 5.5, base[1] - 7.4), hp(base[0] - 10, base[1] - 6.6)]
        cv.add(cv.um([ribbon(cs, [2.4, 2.0, 1.2, 0.2])]), rmp, round=2, bias=0.04, noise=0.05)
        for t in (0.25, 0.5): cv.add(path(cv, [_l(cs[0], cs[1], t * 2), _l(cs[0], cs[1], t * 2 + 0.06)], 0.5) & cv.um([ribbon(cs, [2.4, 2.0, 1.2, 0.2])]), [rmp[1]], line=False)
    horn((3.6, -9.6), True)
    jo = (5.0, 5.0); ja = mouth * 0.5
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(6, 3.6), hp(15, 3.4), jw(14.4, 6.4), jw(6, 6.6)]]), [(60, 8, 10), (110, 20, 16)], line=False, cast=False)
    jaw = cv.um([spline([jw(2, 4.6), jw(10, 5.4), jw(15, 5.4), jw(15, 8.2), jw(8, 10.4), jw(1, 9.6)], 4)])
    cv.add(jaw, GSKIN, round=3, bias=-0.06, noise=0.06)
    if mouth > 0.3:
        cv.add(cv.um([[hp(12.2, 3.4), hp(14.0, 3.4), hp(13.2, 8.4)], [hp(8, 3.6), hp(9.4, 3.6), hp(8.8, 6.2)], [jw(10.8, 5.4), jw(12.4, 5.4), jw(11.6, 1.4)]]), GFANG, line=False, round=1, bias=0.1, cast=False)
    skull = (cv.um(circles=[(*hp(0, -0.5), 10.4)]) | cv.um([spline([hp(-9, -6), hp(-5, -15.4), hp(1, -11.6), hp(7, -7.4), hp(-2, -4)], 4)]))
    skull = shag(cv, skull, G, 23, out=1.6)
    cv.add(skull, Fr, round=6, bias=-0.04, frame=cv.fr(G, ha), noise=0.14, nscale=2.0)
    face = cv.um([spline([hp(2.4, -7), hp(10.6, -6.4), hp(12.6, -2.4), hp(15.6, 0.6), hp(15.8, 4.2), hp(9, 5.4), hp(3, 4.4), hp(1.2, -1)], 5)])
    cv.add(face, GSKIN, round=5, contrast=1.1, bias=-0.02, frame=cv.fr(G, ha), noise=0.08)
    cv.add(cv.um([spline([hp(2, -7.6), hp(11.8, -7.4), hp(13.2, -4.4), hp(11, -3.4), hp(3, -4.2)], 4)]), GSKIN, round=3, bias=0.08, noise=0.05)   # the brow ridge
    cv.add(cv.um([[hp(12.6, 0.2), hp(15.4, 1.2), hp(15.2, 2.6), hp(12.8, 2.0)]]) & face, [GSKIN[0]], line=False)                                 # the nostrils
    cv.add(path(cv, [hp(10.6, -2.0), hp(12.8, 0.4)], 0.4) & face, [GSKIN[1]], line=False)
    if mouth <= 0.12: cv.add(cv.um([[hp(6, 4.0), hp(15, 3.6), hp(15, 4.4), hp(6, 4.9)]]) & (face | jaw), [GSKIN[0]], line=False)
    cv.add(cv.um([[hp(4.4, -3.6), hp(10.6, -3.6), hp(10.6, -1.0), hp(4.6, -0.8)]]) & face, [(8, 2, 4)], line=False)                              # the deep sockets
    if lit > 0.3:
        cv.add(cv.um([[hp(6.0, -3.2), hp(10.0, -3.4), hp(10.0, -1.4), hp(6.2, -1.2)]]) & face, MOLTEN[1:], line=False, emissive=True, bias=0.1)
    horn((0.4, -9.0), False)
    molten(cv, [[hp(-4, -9), hp(-2, -5), hp(-4.6, -1)]], skull & ~face, heat * 0.8, 0.5, 0.3)

    # the near arm in front of everything
    hn = arm(shN, Pz['hN'], False, 25)

    # the beat and the smash
    amt = Pz.get('beat', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        c0 = bp(BL - 8, 12)
        for i in range(1 + int(2.6 * amt)):
            r = 30 + 14 * i + 8 * amt
            for a in (0, 180): crescent(cv, c0, r, a, 110 - 10 * i, 5.0 - 1.0 * i, MOLTEN[1:4])
        cv.add(cv.um(circles=[(c0[0], c0[1], 14 + 6 * amt)]) & ~cv.um(circles=[(c0[0], c0[1], 11 + 6 * amt)]), _hot(MOLTEN[1:4]), line=False, emissive=True, round=2, bias=0.1, noise=0.3, nscale=2, cast=False)
    smash = Pz.get('smash', 0.0)
    if smash > 0.05:
        g0 = (_l(Pz['hN'], Pz['hF'], 0.5)[0] + 4, -1.0)
        cv.add(cv.um([ell_band((g0[0], -2), 34 * smash, 7 * smash, 3.0, 0.0, math.pi)]), _hot(MOLTEN[1:4]), line=False, emissive=True, round=4, bias=0.1, noise=0.2, nscale=3, cast=False)
        cv.add(cv.um([ell_band((g0[0], -2), 52 * smash, 10 * smash, 2.4, 0.0, math.pi)]), _hot(MOLTEN[1:4]), line=False, emissive=True, round=4, bias=0.05, noise=0.2, nscale=3, cast=False)
        polys = []
        for i, a in enumerate([-160, -128, -100, -72, -46, -20]):
            ln = 24 + 14 * ((i * 37) % 5) / 4; aa = math.radians(a)
            bb = (g0[0] + math.cos(aa) * 5, -2 + math.sin(aa) * 5); tt = (g0[0] + math.cos(aa) * ln * smash, -2 + math.sin(aa) * ln * smash)
            nx, ny = -math.sin(aa) * 1.8, math.cos(aa) * 1.8
            polys.append([(bb[0] + nx, bb[1] + ny), tt, (bb[0] - nx, bb[1] - ny)])
        cv.add(cv.um(polys), MOLTEN[1:4], line=False, emissive=True, round=2, bias=0.2, noise=0.1, nscale=3, cast=False)
        for (x, y, r) in [(-16, -6, 3.2), (18, -10, 2.6), (-30, -3, 2.2), (30, -4, 2.8), (6, -16, 2.0)]:
            cv.add(cv.um([[(g0[0] + x - r, -1 + y), (g0[0] + x, -1 + y - r * 1.3), (g0[0] + x + r, -1 + y + 0.4), (g0[0] + x + r * 0.2, -1 + y + r)]]), dark(GSKIN, 7, 1.0), round=2, bias=0.02, noise=0.1)
    if sm:
        c0, rr, a0, a1, k = sm
        a0, a1 = math.radians(a0), math.radians(a1); outer, inner = [], []
        for i in range(19):
            t = i / 18; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
            outer.append((c0[0] + math.cos(a) * rr, c0[1] + math.sin(a) * rr)); inner.append((c0[0] + math.cos(a) * (rr - rr * 0.34 * th), c0[1] + math.sin(a) * (rr - rr * 0.34 * th)))
        cv.add(cv.um([outer + inner[::-1]]), _hot(MOLTEN[1:4]), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(c0, 0), dither=0.2, cast=False)
    cv.glowc = MOLTENC; cv.glowa = Pz.get('glow', 115) * (0.25 + 0.75 * min(1.0, heat))
    if Pz.get('dead', 0) > 0.5: lights_out(cv); cv.glowa = 0
    b.points = dict(tip=hn, hand=hn, head=G, chest=C, eye=hp(8, -2.2))
    return b

def GZ(**kw):
    d = dict(head=0, mouth=0.15, sway=0.0, lit=1.0, heat=1.0, beat=0.0, smash=0.0); d.update(kw); return d

GORILLA_POSES = dict(
    guard=GZ(hip=(-28, -56), off=(14, -92), grip=(40, -94), head=14, hN=(44, -8), hF=(30, -8), fN=(-12, -3), fF=(-30, -3), mouth=0.3),
    wind=GZ(hip=(-16, -58), off=(-6, -112), grip=(10, -126), head=-12, hN=(-12, -176), hF=(2, -172), fN=(4, -3), fF=(-26, -3), mouth=0.9, sway=0.6, heat=1.3),
    swing=GZ(hip=(-8, -56), off=(12, -106), grip=(32, -112), head=4, hN=(64, -126), hF=(56, -118), fN=(10, -3), fF=(-24, -3), mouth=1.0, sway=-0.5, heat=1.3,
             smear=((14, -96), 80, -120, -10, 0.9)),
    hit=GZ(hip=(0, -50), off=(30, -88), grip=(54, -84), head=28, hN=(70, -9), hF=(58, -9), fN=(8, -3), fF=(-22, -3), mouth=1.0, sway=-1.2, heat=1.5, smash=1.0),
    back=GZ(hip=(-20, -56), off=(22, -92), grip=(48, -94), head=14, hN=(54, -8), hF=(40, -8), fN=(-4, -3), fF=(-24, -3), mouth=0.5, sway=-0.4),
    cast=GZ(hip=(-14, -58), off=(-2, -114), grip=(14, -126), head=-16, hN=(14, -96), hF=(26, -106), fN=(8, -3), fF=(-26, -3), mouth=1.0, beat=1.0, sway=0.5, heat=1.4),
    hurt=GZ(hip=(-26, -54), off=(-8, -100), grip=(8, -110), head=-32, hN=(6, -40), hF=(30, -64), fN=(-10, -3), fF=(-36, -3), mouth=0.7, sway=1.2, heat=0.7),
    dash=GZ(hip=(-22, -48), off=(20, -84), grip=(44, -84), head=16, hN=(64, -16), hF=(52, -8), fN=(-44, -12), fF=(-34, -3), mouth=0.5, sway=-1.4, charge=1),
    block=GZ(hip=(-20, -50), off=(8, -92), grip=(28, -90), head=26, hN=(42, -92), hF=(40, -76), fN=(-8, -3), fF=(-30, -3), mouth=0.5, heat=0.8),
    kneel=GZ(hip=(-20, -36), off=(14, -72), grip=(36, -68), head=30, hN=(44, -8), hF=(32, -8), fN=(10, -3), fF=(-22, -3), mouth=0.2, heat=0.4, lit=0.6),
    down=GZ(hip=(-36, -16), off=(16, -22), grip=(46, -14), head=24, hN=(70, -6), hF=(62, -10), fN=(-64, -5), fF=(-70, -9), mouth=0.1, heat=0.0, lit=0.0, dead=1),
)

DEMON_GORILLA = dict(stance='custom', glowc=MOLTENC, glowhex='#ff4828', pal=P(glow=MOLTEN[1:4]), builder=demon_gorilla, poses=GORILLA_POSES, bob=1.0,
                     clips=_beast_clips(GORILLA_POSES), canvas=dict(W=780, H=600, ox=370, gy=540, k=1.56),
                     portrait=portrait_at(demon_gorilla, dict(GORILLA_POSES['guard'], head=4), (44, -98), 0.8, at=(0.40, 0.48)),
                     body_box=dict(top=180, w=152, cx=12, cy=90),
                     bg=((64, 18, 20), (20, 8, 10)), edge=(230, 80, 60))


# =====================================================================================
# The tribe: bare-skinned people of the canopy, drawn on the kit's skeleton with their own bare body, legs and gear
# =====================================================================================
LEAF = ramp('#081408', '#0f2410', '#183818', '#224e20', '#30682a', '#468636', '#62a446', '#88c060')
VINE = ramp('#0e1208', '#1a200e', '#283216', '#3a461e', '#4e5c28', '#687434')
LOIN = ramp('#1a0e0a', '#2c1810', '#422618', '#5a3622', '#74482e', '#90603e', '#ac7c54')                # tanned hide
BONEC = ramp('#3a3028', '#5e5246', '#8a7c68', '#b4a68c', '#d6caae', '#efe6d0', '#fffaee')
PAINTW = [(214, 206, 188), (236, 230, 214)]
PAINTO = [(168, 74, 34), (196, 98, 44)]
FEATHR = ramp('#2a0808', '#4c0e0c', '#781a12', '#a42a18', '#cc4422', '#e8703a')
FEATHT = ramp('#04141a', '#082630', '#0e3c48', '#145a64', '#1e7a80', '#3aa09c')
STONEC = ramp('#16161a', '#26262c', '#3a3a42', '#52525a', '#6e6e76', '#8e8e94')
SPIRIT = ramp('#3ce08a', '#a2ffcc', '#eefff4'); SPIRITC = (80, 236, 150)
DULLW = ramp('#cbbfa6', '#eee4cc', '#fffaee'); DULLWC = (226, 214, 190)

def leaf(cv, o, a, L, W, rmp, rib=True):
    """a pointed leaf from o along angle a"""
    def q(x, y): return rot((x, y), a, o)
    m = cv.um([spline([q(0, 0), q(L * 0.3, -W), q(L * 0.75, -W * 0.7), q(L, 0), q(L * 0.75, W * 0.7), q(L * 0.3, W)], 4)])
    cv.add(m, rmp, round=2, bias=-0.02, noise=0.08, nscale=1.6, frame=cv.fr(o, a))
    if rib: cv.add(path(cv, [q(0.5, 0), q(L * 0.85, 0)], 0.3) & m, [rmp[1]], line=False)
    return m

def bare_leg(f, near):
    cv = f.cv; hp, kn, an = (f.hpF, f.knF, f.ftF) if near else (f.hpB, f.knB, f.ftB); bk = f.bk
    S = f.pal('skin', not near)
    ta, sa = _ang(hp, kn), _ang(kn, an)
    cv.add(cv.ulimb(hp, kn, 5.9 * bk, 4.5 * bk), S, round=5, bias=-0.06, frame=cv.fr(hp, ta), noise=0.04)
    cv.add(cv.ulimb(kn, an, 4.4 * bk, 2.8 * bk), S, round=4, bias=-0.08, frame=cv.fr(kn, sa), noise=0.04)
    cv.add(cv.um(circles=[(*rot((6, -2.2 * bk), sa, kn), 3.6 * bk)]), S, round=4, bias=-0.06, noise=0.03, line=False)       # the calf
    cv.add(cv.um(circles=[(*rot((0.6, 1.2), sa, kn), 1.6 * bk)]), [S[1]], line=False) if near else None
    # a cord wound about the ankle
    cv.add(cv.ulimb(rot((15, 0), sa, kn), rot((17.4, 0), sa, kn), 3.1 * bk, 3.0 * bk), f.pal('leather', not near), round=2, bias=0.06, noise=0)
    ft = cv.um([spline([(an[0] - 3.4, an[1] - 2.6), (an[0] + 3.0, an[1] - 2.4), (an[0] + 7.6, an[1] + 0.6), (an[0] + 10.4, an[1] + 2.4), (an[0] + 10.6, an[1] + 4.0), (an[0] - 4.2, an[1] + 4.0), (an[0] - 4.6, an[1] + 0.4)], 5)])
    cv.add(ft, S, round=3, bias=-0.1, noise=0.03)
    cv.add(cv.um([[(an[0] + 7.6, an[1] + 2.4), (an[0] + 8.0, an[1] + 2.4), (an[0] + 8.0, an[1] + 4.0), (an[0] + 7.6, an[1] + 4.0)]]) & ft, [S[1]], line=False)

def bare_torso(f):
    cv, tor = f.cv, f.tor; bk = f.bk; TL = f.TL; S = f.pal('skin')
    cv.add(cv.um([spline([tor(-6.5 * bk, -5), tor(7 * bk, -5), tor(7.5 * bk, 2.5), tor(0.5, 5.5), tor(-7 * bk, 3)], 6)]), S, round=4, bias=-0.1)
    pts = [tor(-6 * bk, -5), tor(-7.2 * bk, -14), tor(-7.8 * bk, -TL + 6), tor(-4, -TL), tor(3.6, -TL), tor(8.8 * bk, -TL + 5), tor(10.0 * bk, -TL + 11), tor(8.2 * bk, -TL + 15),
           tor(6.6 * bk, -9), tor(5.8 * bk, -4), tor(-5 * bk, -3.6)]
    chest = cv.um([spline(pts, 7)])
    cv.add(chest, S, round=7, contrast=1.15, bias=-0.06, frame=f.TF, noise=0.04)
    inner = ndi.binary_erosion(chest, iterations=_it(cv))
    # the pectoral's lower edge, the line of the abdomen, the navel
    cv.add(path(cv, [tor(9.6 * bk, -TL + 14), tor(5.4 * bk, -TL + 16.2), tor(0.6, -TL + 14.6)], 0.55, 0.35) & inner, [S[1]], line=False)
    cv.add(path(cv, [tor(5.6 * bk, -TL + 17.5), tor(5.0 * bk, -6.5)], 0.4, 0.3) & inner, [S[2]], line=False)
    for y in (-TL + 20.5, -TL + 23.5): cv.add(path(cv, [tor(3.0 * bk, y), tor(6.4 * bk, y + 0.2)], 0.35) & inner, [S[2]], line=False)
    cv.add(cv.um(circles=[(*tor(5.2 * bk, -6.0), 0.7)]) & inner, [S[1]], line=False)
    cv.add(cv.um([spline([tor(-6.6 * bk, -TL + 8), tor(-4, -TL + 4), tor(-1, -TL + 9), tor(-3.4, -16), tor(-6.6 * bk, -13)], 4)]) & inner, [S[2]], line=False)   # the lat's shade
    f.chest = chest
    return chest

def tribal(cv, spec, Pz, ph=0.0):
    """the kit's skeleton dressed for the jungle: bare skin, a hide loincloth; spec lists of parts by layer:
    back (behind all), behind (behind the far arm), between (between the legs), waist (over the body), mid, collar, headgear, front"""
    f = Fig(cv, spec, Pz, ph); sp = spec
    for fn in sp.get('back', []): fn(f)
    hb = sp.get('hair', 'short'); back = dict(mane='mane', long='long', tail='tail', spiky='wisp').get(hb)
    if back: hair_back(f, back, 'hair')
    for fn in sp.get('behind', []): fn(f)
    Sf = f.pal('skin', True); bk = f.bk
    cv.add(cv.ulimb(f.shF, f.elF, 4.2 * bk, 3.5 * bk), Sf, round=4, bias=-0.1, noise=0.03)
    cv.add(cv.ulimb(f.elF, f.g2, 3.6 * bk, 3.0 * bk), Sf, round=4, bias=-0.12, noise=0.03)
    if Pz.get('lead') is None: cv.add(cv.um(circles=[(*f.g2, 3.0 * bk)]), Sf, round=2, bias=-0.04, noise=0)
    bare_leg(f, False)
    for fn in sp.get('between', []): fn(f)
    bare_leg(f, True)
    bare_torso(f)
    for fn in sp.get('waist', []): fn(f)
    wn, wo = sp.get('weapon', (None, {}))
    if wn and not sp.get('weapon_front'): wn(f, **wo)
    if Pz.get('lead') is not None: cv.add(cv.um(circles=[(*f.g2, 3.0 * bk)]), Sf, round=2, bias=-0.04, noise=0)
    for fn in sp.get('mid', []): fn(f)
    for fn in sp.get('collar', []): fn(f)
    face(f, **sp.get('face', {}))
    if Pz.get('cry', 0) > 0.3:                                       # the mouth thrown open
        cv.add(cv.um([spline([f.hd(5.6, 3.6), f.hd(8.8, 3.4), f.hd(9.0, 6.6), f.hd(6.6, 7.6), f.hd(5.2, 6.0)], 4)]), [(46, 12, 16), (90, 26, 30)], line=False, cast=False)
        cv.add(cv.um([[f.hd(6.2, 3.7), f.hd(8.6, 3.5), f.hd(8.6, 4.3), f.hd(6.2, 4.5)]]), [(226, 218, 200)], line=False, cast=False)
    if not sp.get('mask'): hair_top(f, hb, 'hair')
    for fn in sp.get('headgear', []): fn(f)
    if wn and sp.get('weapon_front'): wn(f, **wo)
    arm_near(f, 'bare', None, 'bare')
    for fn in sp.get('front', []): fn(f)
    if Pz.get('smear'): smear(f, Pz['smear'])
    amt = Pz.get('cry', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        for i in range(1 + int(2.6 * amt)): crescent(cv, f.hd(10, 5), 7 + 7 * i, math.degrees(f.ha) - 10, 80, 2.6 - 0.4 * i, f.pal('glow'))
    cv.glowc = sp.get('glowc', (255, 255, 255)); cv.glowa = Pz.get('glow', 115)
    f.points.setdefault('tip', f.g1); f.points['hand'] = f.g1; f.points['head'] = f.hc; f.points['chest'] = f.tor(2, -f.TL * 0.6); f.points['eye'] = f.hd(6, -1.4)
    if Pz.get('dead', 0) > 0.5: lights_out(cv); cv.glowa = 0
    return f

def tribe_bust(spec, k, W, H):
    sp = dict(spec); sp['weapon'] = (None, {}); sp['front'] = [fn for fn in spec.get('front', []) if not getattr(fn, 'held', False)]
    Pz = dict(hip=(0, -41), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, -20), wang=90, lead=None, off=(4, -18), sway=0.25, bust=1, glow=140)
    cv = Cv(W, H); cv.ps = k / 1.38
    b = spec.get('build', {}); neck_y = -41 - b.get('torso', 28)
    cv.frame(W * 0.46, H * 0.66 - neck_y * k, k)
    f = tribal(cv, sp, Pz, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

def held(fn): fn.held = True; return fn

def scaled_build(k, **kw):
    b = dict(torso=28 * k, thigh=23 * k, shin=23 * k, uarm=14.5 * k, farm=13.5 * k); b.update(kw); return b

def loincloth(L=1.0, leaves=True, seed=3, fur=False):
    """a hide flap before and behind (the back one drawn between the legs), a cord belt, leaves tucked into it"""
    def back(f):
        cv, tor, w = f.cv, f.tor, f.w; Lh = f.pal('cloth', True)
        a, b = tor(-7 * f.bk, -3), tor(-1, -2.6)
        pts = [a, b, (b[0] - 2 + w * 3, b[1] + 12 * L)] + ragged((b[0] - 3 + w * 4 + 0.8 * f.sn(1), b[1] + 15 * L), (a[0] - 4 + w * 5 + 0.8 * f.sn(2), a[1] + 14 * L), 3, 2.5, seed, (0, -1))
        m = cv.um([pts]); cv.add(shag(cv, m, a, seed, out=1.2) if fur else m, Lh, round=4, bias=-0.1, noise=0.12, nscale=2.0, frame=cv.fr(a, 0))
    def front(f):
        cv, tor, w = f.cv, f.tor, f.w; Lh = f.pal('cloth')
        a, b = tor(0.5, -3.4), tor(8 * f.bk, -3)
        mid = ((a[0] + b[0]) / 2 + w * 4 + 1.0 * f.sn(1.2), b[1] + 17 * L)
        pts = [a, b, (b[0] + 2.4 + w * 3, b[1] + 10 * L)] + ragged((b[0] + 1.6 + w * 4 + 0.8 * f.sn(.4), b[1] + 16 * L), (a[0] - 1.4 + w * 4 + f.sn(1.6), a[1] + 15 * L), 3, 2.6, seed + 4, (0, -1)) + [(a[0] - 1.6, a[1] + 6 * L)]
        m = cv.um([pts]); m = shag(cv, m, a, seed + 4, out=1.2) if fur else m
        cv.add(m, Lh, round=4, bias=-0.06, noise=0.12, nscale=2.0, frame=cv.fr(a, 0), folds=[(0.1, 0.9, 0.08, f.ph)])
        if leaves:
            for i, (x, ang, ln) in enumerate([(-6.2, 100, 10), (-3, 92, 12), (1.4, 84, 13), (5.4, 78, 11), (8.6, 70, 9)]):
                leaf(cv, tor(x * f.bk, -3.2), math.radians(ang + 10 * f.w + 3 * f.sn(i)), ln * L, 2.4, LEAF if i % 2 else dark(LEAF, 8, 0.85))
        cv.add(cv.ulimb(tor(-7 * f.bk, -4.4), tor(7.4 * f.bk, -4.0), 1.5, 1.5), f.pal('leather'), round=2, bias=0.04, noise=0)
        k0 = tor(6.6 * f.bk, -4.0)
        cv.add(cv.um([ribbon([k0, (k0[0] + 1 + w * 2, k0[1] + 4), (k0[0] + w * 3, k0[1] + 8)], [0.9, 0.7, 0.2])]), f.pal('leather'), round=1, bias=0.0, noise=0)
    return back, front

# ---- Vine Swinger ------------------------------------------------------------------------------------
def war_paint_face(f):
    cv, hd = f.cv, f.hd; face_m = cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.2, -0.8), hd(9.9, 1.5), hd(8.4, 2.7), hd(8.6, 4.5), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(cv.um([[hd(2.6, 0.6), hd(8.2, 0.4), hd(8.0, 1.5), hd(2.8, 1.8)], [hd(3.0, 2.6), hd(7.4, 2.6), hd(7.0, 3.4), hd(3.2, 3.6)]]) & face_m, PAINTW, line=False)
    cv.add(cv.um([[hd(3.0, -5.6), hd(4.2, -6.0), hd(4.6, -2.8), hd(3.4, -2.6)]]) & face_m, PAINTO, line=False)

def war_paint_body(f):
    cv, tor = f.cv, f.tor; bk = f.bk; TL = f.TL; m = ndi.binary_erosion(f.chest, iterations=_it(cv))
    for i in range(3):
        y = -TL + 6 + i * 3.4
        cv.add(path(cv, [tor(1.0, y), tor(4.6 * bk, y + 1.2), tor(8.6 * bk, y + 0.2)], 0.65, 0.45) & m, PAINTW, line=False)
    for (x, y) in [(-2.6, -12), (0.4, -10.6), (-1.2, -7.6)]: cv.add(cv.um(circles=[(*tor(x, y), 0.9)]) & m, PAINTO, line=False)

def feathers(f):
    cv, hd, w = f.cv, f.hd, f.w
    for i, (bx, by, dx, dy, L, rmp) in enumerate([(-5, -9, -0.6, -1.0, 15, FEATHR), (-7.6, -6, -1.0, -0.6, 13, FEATHT), (-8.4, -2, -1.0, -0.15, 11, FEATHR)]):
        b = hd(bx, by); t = (b[0] + dx * L + w * 4, b[1] + dy * L + 1.0 * f.sn(i))
        mdl = (b[0] + dx * L * 0.5 + w * 2 - dy * 1.4, b[1] + dy * L * 0.5 + dx * 1.4)
        m = cv.um([ribbon([b, mdl, t], [0.7, 2.0, 0.4])])
        cv.add(m, rmp, round=2, bias=0.02, noise=0.06, frame=cv.fr(b, _ang(b, t)), folds=[(math.pi / 2, 2.2, 0.1, 0)])
        cv.add(m & cv.um(circles=[(t[0], t[1], L * 0.25)]), [rmp[0], rmp[1]], line=False)                    # the dark tip
        cv.add(path(cv, [b, mdl, t], 0.3) & m, [rmp[-1]], line=False)
    cv.add(cv.ulimb(hd(-3.8, -8.4), hd(-5.6, -3.4), 1.0, 1.0), [(196, 64, 40), (232, 120, 70)], line=False, cast=False)   # a band of red cord

def bone_knife(f, L=19, wide=2.3):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(2), 1.5, 1.4), f.pal('leather'), round=2, bias=0.04, noise=0.1)
    for x in (-5.5, -3.2, -0.9): cv.add(cv.ulimb(wp(x), wp(x + 0.6), 1.7, 1.7), [f.pal('leather')[1]], line=False)
    cv.add(cv.um(circles=[(*wp(-8.2, 0), 2.0)]), BONEC, round=2, noise=0)
    m = cv.um([spline([wp(2, -wide), wp(L * 0.55, -wide * 1.05), wp(L, -wide * 0.3), wp(L + 2.5, wide * 0.9), wp(L * 0.6, wide * 0.9), wp(2, wide)], 5)])
    cv.add(m, BONEC, round=3, contrast=1.2, bias=-0.04, frame=f.WF, noise=0.12, nscale=1.6)
    for x in (5, 8, 11, 14): cv.add(cv.um([[wp(x, -wide * 1.05), wp(x + 1.2, -wide * 1.6), wp(x + 2.2, -wide * 1.0)]]), BONEC, round=1, noise=0)  # serrations on the spine
    cv.add(path(cv, [wp(3, 0.2), wp(L * 0.8, 0.0)], 0.35) & m, [BONEC[2]], line=False)
    f.points['tip'] = wp(L + 2, 0.4); f.reach = L + 3

def vine_coil(f):
    """a coiled vine rope hung on the near hip"""
    cv, tor = f.cv, f.tor; c = tor(-5.2 * f.bk, 3.0); rmp = VINE
    for i, (dx, dy, rx) in enumerate([(-0.8, 0.4, 6.2), (0, 0, 5.8), (0.8, -0.4, 5.4)]):
        cc = (c[0] + dx, c[1] + dy)
        cv.add(cv.um([ell_band(cc, rx, rx * 1.15, 1.7)]), rmp, round=2, bias=-0.04 + 0.04 * i, noise=0.14, nscale=1.4)
    tail = [(c[0] + 1, c[1] + 6.4), (c[0] + 2 + f.w * 3, c[1] + 11), (c[0] + 1 + f.w * 5, c[1] + 15 + f.sn(1))]
    cv.add(cv.um([ribbon(tail, [1.4, 1.3, 1.0])]), rmp, round=2, bias=-0.04, noise=0.1)
    leaf(cv, tail[-1], math.radians(100 + 20 * f.w), 5.5, 1.8, LEAF)
    leaf(cv, (c[0] - 5, c[1] - 3), math.radians(200), 5, 1.7, dark(LEAF, 8, 0.85))

def swing_vine(f):
    """the rope swing: a vine that comes down from the canopy to the hands"""
    if f.P.get('vine', 0) < 0.5: return
    cv = f.cv; h = _l(f.g1, f.g2, 0.5); top = (h[0] - 58, -238)
    mid = (_l(h, top, 0.5)[0] + 6, _l(h, top, 0.5)[1])
    cs = [(h[0] + 1, h[1] + 12), (h[0], h[1] + 4), h, _l(h, mid, 0.5), mid, _l(mid, top, 0.5), top]
    m = cv.um([ribbon(cs, [0.8, 1.3, 1.5, 1.6, 1.7, 1.8, 1.9])])
    cv.add(m, VINE, round=2, bias=0.0, noise=0.16, nscale=1.2)
    for t, sd in [(0.18, 1), (0.36, -1), (0.55, 1), (0.72, -1), (0.86, 1)]:
        p = _l(h, top, t); p = (p[0] + 3 * math.sin(t * 9), p[1])
        leaf(cv, p, math.radians(-90 + 60 * sd), 6.5, 2.2, LEAF if sd > 0 else dark(LEAF, 8, 0.82))
    # the branch it hangs from, at the top
    br = [(top[0] - 34, top[1] + 4), (top[0] - 8, top[1] - 1), (top[0] + 22, top[1] - 6)]
    cv.add(cv.um([ribbon(br, [3.4, 3.0, 1.6])]), f.pal('wood'), round=3, bias=-0.04, noise=0.14)
    for i, (dx, ang) in enumerate([(-30, 140), (-20, 70), (-10, 120), (2, 60), (12, 100), (20, 40), (-26, 200), (16, -20)]):
        leaf(cv, (top[0] + dx, top[1] + (2 if i % 2 else -1)), math.radians(ang), 9, 3.0, LEAF if i % 2 else dark(LEAF, 8, 0.82))
    # a rush of air behind the swing
    streaks(cv, [((f.hip[0] - 22, f.hip[1] + o), (f.hip[0] - 22 - ln, f.hip[1] + o + 14), wd) for (o, ln, wd) in [(-4, 26, 0.9), (8, 34, 1.1)]], f.pal('glow'))

_SW = stances.scaled(stances.TWIN, 0.98)
SWINGER_POSES = dict(_SW,
    guard=dict(_SW['guard'], lean=22, head=-4, grip=(18, -32), wang=-24, off=(-8, -30)),
    cast=dict(hip=(-2, -39), lean=-10, footF=(20, F), footB=(-22, F), head=-28, grip=(18, -66), wang=-70, lead=None, off=(-16, -62), sway=0.5, cry=1.0, bendN=1),
    dash=dict(hip=(8, -70), lean=-34, footF=(46, -62), footB=(38, -52), head=-6, grip=(-6, -112), wang=-95, lead=None, off=(-2, -110), sway=-1.6, vine=1, bendN=1, bendF=-1),
    down=dict(_SW['down'], dead=1))
LB, LF = loincloth(L=1.0, leaves=True, seed=7)

VINE_SWINGER = dict(stance='twin', poses=SWINGER_POSES, builder=tribal, glowc=DULLWC, glowhex='#e2d6be',
    pal=P(skin=ramp('#2a1410', '#4a2418', '#6e3a24', '#925432', '#b47044', '#d0905c'), hair=ramp('#0a0808', '#151010', '#221816', '#30221e', '#423028', '#584034'),
          cloth=LOIN, leather=ramp('#140c08', '#24160e', '#382214', '#4e301c', '#664026'), wood=ramp('#140c08', '#24160e', '#382416', '#4e3420', '#68462c'),
          eye='hbrown', glow=DULLW, armor=LOIN),
    hair='spiky', back=[swing_vine], between=[LB], waist=[war_paint_body, LF, vine_coil], weapon=(bone_knife, {}),
    face=P(eye='eye', skin='skin'), headgear=[war_paint_face, feathers], portrait=tribe_bust,
    build=scaled_build(0.98, bulk=0.9, shoulders=0.95, head=1.28), canvas=dict(W=520, H=400, ox=240, gy=348, k=1.38),
    bg=((34, 56, 30), (12, 22, 12)), edge=(150, 196, 110))


# ---- Cave Brute --------------------------------------------------------------------------------------
BRUTESKIN = ramp('#22130e', '#3c2218', '#5a3424', '#784a32', '#946242', '#ac7c56')
MATTED = ramp('#0c0908', '#16100c', '#221812', '#2e2018', '#3c2a1e', '#4c3626')
PELT = ramp('#14100c', '#241c14', '#382c1e', '#4e3e2a', '#665238', '#82694a', '#a0865e')
CLUB = ramp('#120a08', '#20140e', '#321f14', '#46301e', '#5e4228', '#785636', '#946e46')

def heavy_brow(f):
    cv, hd = f.cv, f.hd; S = f.pal('skin')
    cv.add(cv.um([spline([hd(1.6, -6.4), hd(6, -7.0), hd(9.6, -5.6), hd(9.6, -3.6), hd(5.6, -3.8), hd(1.6, -3.4)], 4)]), S, round=3, bias=0.06, noise=0.04)
    cv.add(cv.um([[hd(3.6, -3.8), hd(9.2, -3.9), hd(9.0, -2.8), hd(3.8, -2.6)]]), [S[0]], line=False, cast=False)             # the eye sunk in shadow
    cv.add(cv.um([[hd(6.2, -3.4), hd(7.6, -3.4), hd(7.6, -2.6), hd(6.2, -2.6)]]), [(200, 180, 150)], line=False, cast=False)
    cv.add(path(cv, [hd(-2, 0.6), hd(2, 2.2)], 0.4), [S[1]], line=False)                                                            # a scar

def matted_beard(f):
    cv, hd, w = f.cv, f.hd, f.w; Hr = f.pal('hair')
    m = cv.um([spline([hd(-3.6, 1.6), hd(1, 3.6), hd(5.6, 3.4), hd(9.4, 4.4), hd(10.0, 9.0), hd(7.4, 15.4 + f.sn()), hd(3.6, 12.6), hd(1.0, 16.0 + f.sn(1)), hd(-1.6, 11.0), hd(-3.8, 7)], 5)])
    m = shag(cv, m, f.hc, 61, out=1.4)
    cv.add(m, Hr, round=4, bias=-0.06, noise=0.16, nscale=1.6, frame=f.HF, tex=strands(61, sy=2.6, amp=0.12))
    cv.add(cv.um([[hd(6.2, 5.0), hd(9.0, 4.8), hd(9.0, 5.8), hd(6.2, 6.0)]]), [(40, 16, 16)], line=False, cast=False)

def matted_hair(f):
    cv, hd, w = f.cv, f.hd, f.w; Hr = f.pal('hair')
    m = cv.um([spline([hd(8.2, -6.0), hd(5, -11.6), hd(-2, -13.4), hd(-9.6, -10.6), hd(-12.6, -3), hd(-11.6, 6), hd(-8, 12 + f.sn()), hd(-5.4, 7.6), hd(-3.4, 1), hd(-0.4, -3.4), hd(3.4, -4.6), hd(6.0, -4.6)], 6)])
    m = shag(cv, m, f.hc, 63, out=1.8)
    cv.add(m, Hr, round=5, bias=-0.04, noise=0.16, nscale=1.6, frame=f.HF, tex=strands(63, sy=2.4, amp=0.14))
    for (x0, y0, x1, y1) in [(-9, 4, -15, 14), (-11, -2, -19, 4), (-6, 8, -9, 18)]:
        b, t = hd(x0, y0), hd(x1, y1); t = (t[0] + w * 4, t[1] + f.sn(x0))
        cv.add(cv.um([ribbon([b, _l(b, t, 0.5), t], [2.4, 1.8, 0.4])]), Hr, round=2, bias=-0.1, noise=0.12)

def pelt_back(f):
    """the pelt's tail end hanging down the back"""
    cv, tor, w = f.cv, f.tor, f.w
    a = tor(-7 * f.bk, -f.TL + 4); b = tor(-6 * f.bk, -10)
    pts = [a, (a[0] - 6 - w * 3, a[1] + 8), (b[0] - 6 - w * 4 + f.sn(1), b[1] + 4), (b[0] + 1, b[1])]
    m = shag(cv, cv.um([spline(pts, 4)]), a, 71, out=2.0)
    cv.add(m, f.pal('fur', True), round=5, bias=-0.08, noise=0.16, nscale=1.8, tex=strands(71))

def pelt_front(f):
    """a fur pelt slung over the near shoulder, across the chest to the far hip; a paw hangs at its corner"""
    cv, tor, w = f.cv, f.tor, f.w; bk = f.bk; TL = f.TL
    pts = [tor(-8 * bk, -TL + 2), tor(-2, -TL - 1.6), tor(5 * bk, -TL + 1), tor(9.8 * bk, -TL + 6), tor(9.4 * bk, -10), tor(5.6 * bk, -4.8), tor(2, -6), tor(5 * bk, -TL + 10), tor(-1, -TL + 7), tor(-8 * bk, -TL + 9)]
    m = shag(cv, cv.um([spline(pts, 5)]), f.hip, 73, out=2.0)
    cv.add(m, f.pal('fur'), round=6, bias=-0.04, noise=0.18, nscale=1.8, frame=f.TF, tex=strands(73, sy=3.0))
    cv.add(band(m, 0, 1, _it(cv, 2)) & m, [f.pal('fur')[1]], line=False)
    p0 = tor(9.2 * bk, -9); pw = (p0[0] + 1 + w * 3, p0[1] + 7 + f.sn())
    cv.add(cv.ulimb(p0, pw, 2.4, 2.0), f.pal('fur'), round=2, bias=-0.06, noise=0.14)
    for k in range(3): cv.add(cv.um([ribbon([(pw[0] - 1.6 + k * 1.4, pw[1] + 1.2), (pw[0] - 1.2 + k * 1.4, pw[1] + 3.4)], [0.6, 0.15])]), BONEC, line=False, cast=False)
    cv.add(cv.ulimb(tor(-7.6 * bk, -6), tor(7.8 * bk, -5.4), 1.9, 1.9), f.pal('leather'), round=2, bias=0.04, noise=0.06)   # a hide strap belt

def shoulder_pelt(f):
    """the pelt over the top of the near arm (in front of it)"""
    cv = f.cv; sh, el = f.shN, f.elN; a = _ang(sh, el)
    def q(x, y): return rot((x, y), a, sh)
    m = shag(cv, cv.um([spline([q(-4, -6.6 * f.bk), q(4, -6 * f.bk), q(9, -3), q(8, 4), q(1, 6.6 * f.bk), q(-5, 4.8)], 5)]), sh, 77, out=1.8)
    cv.add(m, f.pal('fur'), round=5, bias=0.0, noise=0.18, nscale=1.8, frame=cv.fr(sh, a), tex=strands(77, sy=3.0))

def knotted_club(f, L=50):
    """a huge knotted club: a gnarled shaft swelling to a head with stones lashed in with hide"""
    cv, wp = f.cv, f.wp; Wd = f.pal('wood'); bk = 1.0
    cv.add(cv.ulimb(wp(-9), wp(4), 1.9, 1.9), f.pal('leather'), round=2, bias=0.06, noise=0.08)
    for x in (-7, -4, -1, 2): cv.add(cv.ulimb(wp(x), wp(x + 0.6), 2.2, 2.2), [f.pal('leather')[1]], line=False)
    head = cv.um([spline([wp(4, -2.2), wp(L * 0.45, -3.4), wp(L * 0.75, -6.4), wp(L, -7.6), wp(L + 6, -4.4), wp(L + 7, 2.4), wp(L + 3, 7.4), wp(L * 0.75, 6.6), wp(L * 0.45, 3.4), wp(4, 2.2)], 6)])
    for (x, y, r) in [(L * 0.55, -4.0, 2.0), (L * 0.7, 5.4, 2.2), (L * 0.85, -7.0, 2.4), (L + 2, 6.0, 2.2), (L * 0.35, 3.0, 1.5)]: head |= cv.um(circles=[(*wp(x, y), r)])
    cv.add(head, Wd, round=6, contrast=1.15, bias=-0.04, frame=f.WF, noise=0.14, nscale=2.0, folds=[(0.05, 1.3, 0.1, 0)])
    inner = ndi.binary_erosion(head, iterations=_it(cv))
    for (x, y) in [(L * 0.55, -4.0), (L * 0.7, 5.4), (L * 0.85, -7.0)]: cv.add(cv.um(circles=[(*wp(x, y), 0.8)]) & inner, [Wd[0]], line=False)   # the knots' hearts
    for i, (x, y, r) in enumerate([(L * 0.8, -1.2, 3.6), (L - 1, 3.2, 3.2), (L + 3.6, -2.8, 3.0)]):                                           # stones, lashed in
        c = wp(x, y); poly = [rot((math.cos(t) * r * (0.85 + 0.25 * ((i + k) % 3) / 2), math.sin(t) * r * 0.8), f.wa, c) for k, t in enumerate(np.linspace(0, 2 * math.pi, 7)[:-1])]
        sm = cv.um([poly]); cv.add(sm, STONEC, round=3, contrast=1.3, bias=0.0, noise=0.1, frame=cv.fr(c, f.wa))
        cv.add(path(cv, [wp(x - r * 0.4, -8), wp(x + r * 0.2, 8)], 0.55) & (head | sm), f.pal('leather'), line=False, bias=0.06)
    f.points['tip'] = wp(L + 6, 0); f.reach = L + 8

_BH = stances.scaled(stances.HEAVY, 1.08)
BRUTE_POSES = dict(_BH,
    guard=dict(_BH['guard'], lean=16, head=4, grip=(4, -36), wang=-58),
    wind=dict(_BH['wind'], grip=(-10, -78), wang=-160, lean=-12, head=-2),
    swing=dict(_BH['swing'], grip=(8, -74), wang=-80),
    cast=dict(hip=(-2, -45), lean=-8, footF=(22, F), footB=(-24, F), head=-26, grip=(10, -76), wang=-100, lead=None, off=(-14, -70), sway=0.5, cry=1.0),
    down=dict(_BH['down'], dead=1))
BLB, BLF = loincloth(L=1.15, leaves=False, seed=11, fur=True)

CAVE_BRUTE = dict(stance='heavy', poses=BRUTE_POSES, builder=tribal, glowc=DULLWC, glowhex='#e2d6be',
    pal=P(skin=BRUTESKIN, hair=MATTED, cloth=PELT, fur=PELT, armor=PELT, leather=ramp('#120a08', '#20140c', '#321e12', '#462a1a', '#5c3a24'), wood=CLUB,
          eye='hbrown', glow=DULLW),
    hair='bald', mask=True, back=[pelt_back], between=[BLB], waist=[BLF, pelt_front], weapon=(knotted_club, {}),
    face=P(eye='eye', skin='skin', brow='hair'), headgear=[matted_hair, matted_beard, heavy_brow], front=[shoulder_pelt], portrait=tribe_bust,
    build=scaled_build(1.08, bulk=1.36, shoulders=1.32, head=1.3), canvas=dict(W=560, H=420, ox=260, gy=360, k=1.38),
    bg=((52, 40, 30), (20, 15, 12)), edge=(196, 160, 110))

# ---- Bone Shaman (a proposal) ------------------------------------------------------------------------
SHAMSKIN = ramp('#180c0e', '#2a1618', '#402224', '#583232', '#704440', '#8a5a50')
ASH = [(170, 166, 156), (200, 196, 186)]
GRASS = ramp('#1a160a', '#2c2610', '#423a18', '#5a5022', '#74682e', '#90843e')

def skull_mask(f):
    """a beast's skull worn over the face: deep sockets lit green, a row of teeth"""
    cv, hd = f.cv, f.hd; lit = f.P.get('dead', 0) < 0.5
    m = cv.um([spline([hd(-3, -10), hd(4, -11.4), hd(9.4, -8.4), hd(11.6, -3), hd(13.2, 2), hd(12.4, 5.4), hd(8.6, 6.8), hd(3, 7.2), hd(-1.4, 4), hd(-3.6, -3)], 6)])
    cv.add(m, BONEC, round=6, contrast=1.15, bias=-0.06, frame=f.HF, noise=0.08, nscale=1.8)
    inner = ndi.binary_erosion(m, iterations=_it(cv))
    sock = cv.um([spline([hd(4.0, -5.0), hd(8.6, -5.4), hd(9.2, -1.8), hd(6.6, -0.2), hd(4.0, -1.6)], 4)])
    cv.add(sock & inner, [(10, 8, 8), (22, 18, 16)], line=False, cast=False)
    if lit: cv.add(cv.um(circles=[(*hd(7.0, -2.8), 1.2)]), SPIRIT, line=False, emissive=True)
    cv.add(cv.um([[hd(11.2, 0.4), hd(12.6, 0.2), hd(12.2, 2.2)]]) & inner, [(20, 16, 14)], line=False)                       # the nose hole
    for i in range(5):
        x = 4.0 + i * 1.7; cv.add(cv.um([[hd(x, 5.0), hd(x + 1.2, 5.0), hd(x + 0.6, 7.4)]]), [BONEC[3], BONEC[5]], line=False, cast=False)
    cv.add(path(cv, [hd(1, -8), hd(3, -4), hd(2, 0)], 0.35) & inner, [BONEC[1]], line=False)                                      # a crack
    cv.add(path(cv, [hd(-1, -6), hd(6, -7.6), hd(11, -4)], 0.5) & inner, [PAINTO[0]], line=False)                                 # a stripe of red ochre
    # two short horns curling back off the brow
    for (bx, far) in [(1.6, True), (-0.6, False)]:
        cs = [hd(bx, -9.6), hd(bx - 3, -14), hd(bx - 8.5, -15.4), hd(bx - 12, -12)]
        cv.add(cv.um([ribbon(cs, [2.0, 1.7, 1.0, 0.2])]), dark(BONEC, 7, 0.7) if far else BONEC, round=2, bias=0.0, noise=0.05)

def headdress(f):
    """feathers fanning from behind the mask"""
    cv, hd, w = f.cv, f.hd, f.w
    for i, (ang, L, rmp) in enumerate([(-150, 17, FEATHT), (-128, 19, FEATHR), (-106, 18, FEATHT), (-172, 14, FEATHR), (168, 12, FEATHT)]):
        b = hd(-4, -4); a = math.radians(ang) + f.ha + 0.06 * w; t = (b[0] + math.cos(a) * L + w * 3, b[1] + math.sin(a) * L + 0.8 * f.sn(i))
        mdl = _l(b, t, 0.5)
        m = cv.um([ribbon([b, mdl, t], [0.8, 2.2, 0.4])]); cv.add(m, rmp, round=2, bias=0.02, noise=0.06, folds=[(math.pi / 2, 2.2, 0.1, 0)], frame=cv.fr(b, a))
        cv.add(m & cv.um(circles=[(t[0], t[1], L * 0.22)]), [BONEC[4], BONEC[5]], line=False)
        cv.add(path(cv, [b, t], 0.3) & m, [rmp[-1]], line=False)

def bone_necklace(f):
    cv, tor = f.cv, f.tor; bk = f.bk; TL = f.TL
    for i in range(7):
        t = i / 6; x = -3.6 + t * 12.4 * bk; y = -TL + 3.2 + 5.4 * math.sin(math.pi * t)
        p = tor(x, y)
        if i % 2 == 0:
            cv.add(cv.um([[(p[0] - 0.9, p[1] - 0.4), (p[0] + 0.9, p[1] - 0.4), (p[0] + 0.3, p[1] + 3.6), (p[0] - 0.3, p[1] + 3.6)]]), BONEC, round=1, bias=0.06, noise=0)   # a tooth
        else: cv.add(cv.um(circles=[(*p, 1.1)]), [(120, 40, 24), (170, 70, 40)], round=1, noise=0)
    cv.add(cv.um(circles=[(*tor(4.6 * bk, -TL + 9.6), 2.2)]), BONEC, round=2, bias=0.04, noise=0)                                    # a small skull at its centre
    cv.add(cv.um(circles=[(*tor(4.9 * bk, -TL + 9.3), 0.6), (*tor(4.0 * bk, -TL + 9.3), 0.6)]), [(16, 12, 12)], line=False, cast=False)

def ash_ribs(f):
    """ribs painted on the chest in white ash"""
    cv, tor = f.cv, f.tor; bk = f.bk; TL = f.TL; m = ndi.binary_erosion(f.chest, iterations=_it(cv))
    cv.add(path(cv, [tor(4.4 * bk, -TL + 8), tor(4.2 * bk, -8)], 0.5) & m, ASH, line=False)
    for i in range(4):
        y = -TL + 11 + i * 3.4
        cv.add(path(cv, [tor(4.6 * bk, y), tor(1.0, y + 1.2), tor(-3.4, y + 0.4)], 0.45, 0.3) & m, ASH, line=False)

def fringe_skirt(f):
    """a skirt of hide strips and dried grass from the waist to the shins"""
    cv, tor, w = f.cv, f.tor, f.w
    for i in range(11):
        t = i / 10; x = -7.2 * f.bk + t * 15.0 * f.bk; a = tor(x, -3.6)
        ln = 20 + 3 * math.sin(i * 2.1) ; dx = (t - 0.5) * 6 + w * 4
        e = (a[0] + dx + 0.8 * f.sn(i), a[1] + ln)
        rmp = (LOIN if i % 3 else GRASS) if i % 2 else dark(GRASS, 6, 0.85)
        cv.add(cv.um([ribbon([a, _l(a, e, 0.5), e], [1.8, 1.6, 0.6])]), rmp, round=2, bias=-0.06, noise=0.1, nscale=1.5)
    cv.add(cv.ulimb(tor(-7.4 * f.bk, -4.0), tor(7.6 * f.bk, -3.6), 1.8, 1.8), f.pal('leather'), round=2, bias=0.04, noise=0)

def skull_staff(f, L=56, down=40):
    """a crooked staff: feathers and bone charms under a skull that carries the spirit light"""
    cv, wp = f.cv, f.wp; Wd = f.pal('wood'); lit = f.P.get('dead', 0) < 0.5
    shaft = path(cv, [wp(-down), wp(-down * 0.4, 0.8), wp(10, -0.6), wp(30, 0.8), wp(L, 0)], 1.3, 1.6)
    cv.add(shaft, Wd, round=2, bias=0.08, noise=0.1, nscale=1.5)
    for x in (-8, 6, L - 6): cv.add(cv.ulimb(wp(x), wp(x + 2.2), 2.0, 2.0), f.pal('leather'), round=2, bias=0.04, noise=0)
    # the skull on top
    c = wp(L + 5, 0); a = f.wa
    def q(x, y): return rot((x, y), a, c)
    m = cv.um([spline([q(-6, -5.4), q(2, -6.6), q(7.6, -3.4), q(8.4, 2.4), q(4, 6.4), q(-3, 6.0), q(-6.8, 1)], 5)])
    cv.add(m, BONEC, round=4, contrast=1.15, bias=-0.04, noise=0.08, frame=cv.fr(c, a))
    for (x, y) in [(1.6, -2.2), (1.6, 2.6)]:
        cv.add(cv.um(circles=[(*q(x, y), 1.8)]) & m, [(10, 8, 8)], line=False, cast=False)
        if lit: cv.add(cv.um(circles=[(*q(x + 0.3, y), 0.9)]), SPIRIT, line=False, emissive=True)
    for k in range(4): cv.add(cv.um([[q(5.4, -2.4 + k * 1.6), q(6.8, -2.4 + k * 1.6), q(7.8, -1.6 + k * 1.6)]]) & m, [BONEC[2]], line=False)
    # feathers and charms hanging from a cord under the skull
    hang = wp(L - 3, 0)
    for i, (dx, ln, rmp) in enumerate([(-2, 13, FEATHR), (0.5, 15, FEATHT), (2.8, 11, FEATHR)]):
        b = (hang[0] + dx, hang[1] + 1); t = (b[0] + f.w * 4 - 1.4 + 0.8 * f.sn(i), b[1] + ln)
        cv.add(path(cv, [hang, b], 0.3), [(60, 40, 30)], line=False, cast=False)
        cv.add(cv.um([ribbon([b, _l(b, t, 0.5), t], [0.6, 1.6, 0.3])]), rmp, round=2, bias=0.04, noise=0.05)
        cv.add(cv.um(circles=[(t[0], t[1] - ln * 0.15, 1.0)]), BONEC, round=1, noise=0)
    f.points['tip'] = c; f.reach = L + 12

def spirit_light(f):
    """green spirits: wisps that wind about the staff's skull and rise from the open hand; brighter as the cast builds"""
    cv = f.cv; g = f.P.get('glow', 115); P0 = f.P
    if P0.get('dead', 0) > 0.5: return
    amt = _clamp((g - 95) / 140.0) * (1.0 if P0.get('spirit', 0) > 0.5 else 0.35)
    c = f.points.get('tip', f.g1)
    n = 2 + int(5 * amt)
    for i in range(n):
        t = (f.ph * 0.5 + i / n) % 1.0; a = 2 * math.pi * (i / n) + f.ph
        r = 7 + 9 * amt * (0.6 + 0.4 * math.sin(i * 1.7))
        p0 = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * 0.7 - 10 * t * amt)
        p1 = (c[0] + math.cos(a + 0.9) * r * 0.8, c[1] + math.sin(a + 0.9) * r * 0.55 - 10 * t * amt - 3)
        p2 = (c[0] + math.cos(a + 1.6) * r * 0.5, c[1] + math.sin(a + 1.6) * r * 0.4 - 10 * t * amt - 6)
        cv.add(cv.um([ribbon([p0, p1, p2], [0.3, 1.2 + amt, 0.2])]), _hot(SPIRIT)[1:], line=False, emissive=True, round=2, bias=0.1, noise=0.1, cast=False)
    if amt > 0.4:
        h = f.g2
        for i in range(3 + int(3 * amt)):
            t = ((f.ph / (2 * math.pi)) + i / 5) % 1.0
            cv.add(cv.um(circles=[(h[0] + 3 * math.sin(i * 2.3 + f.ph), h[1] - 4 - 26 * t * amt, 1.3 * (1.2 - 0.7 * t))]), SPIRIT[:2], line=False, emissive=True, cast=False)
        crescent(cv, c, 14 + 8 * amt, -90, 300, 1.6 + amt, SPIRIT)
    cv.glowc = SPIRITC

SHAMAN_POSES = dict(stances.STAFF,
    cast=dict(stances.STAFF['cast'], grip=(12, -66), off=(24, -50), head=-14, spirit=1),
    down=dict(stances.STAFF['down'], dead=1))

BONE_SHAMAN = dict(stance='staff', poses=SHAMAN_POSES, builder=tribal, glowc=SPIRITC, glowhex='#50ec96',
    pal=P(skin=SHAMSKIN, hair=MATTED, cloth=LOIN, armor=LOIN, fur=PELT, leather=ramp('#120a08', '#20140c', '#321e12', '#462a1a', '#5c3a24'),
          wood=ramp('#100a08', '#1e140e', '#2e2016', '#422e1e', '#583e28', '#704e32'), eye='hbrown', glow=SPIRIT),
    hair='bald', mask=True, back=[headdress], between=[], waist=[ash_ribs, fringe_skirt], weapon=(skull_staff, {}),
    collar=[bone_necklace], face=P(eye='eye', skin='skin'), headgear=[skull_mask], front=[spirit_light], portrait=tribe_bust,
    build=scaled_build(1.0, bulk=0.94, shoulders=0.96, head=1.2), canvas=dict(W=540, H=420, ox=250, gy=360, k=1.38),
    bg=((22, 48, 36), (8, 18, 14)), edge=(110, 220, 150))

CAST = dict(jungle_bear=JUNGLE_BEAR, fire_lion=FIRE_LION, demon_gorilla=DEMON_GORILLA, vine_swinger=VINE_SWINGER, cave_brute=CAVE_BRUTE, bone_shaman=BONE_SHAMAN)
