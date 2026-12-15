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

def leg2(cv, top, foot, l1, l2, bend, r0, r1, r2, rmp, frame_kw=None, furry=None):
    """a two-bone limb from top to foot (foot clamped to reach); returns the joint and the foot. furry=seed: the upper
    part has no line of its own (it grows out of the body) and a shaggy edge"""
    foot = reach(top, foot, l1 + l2 - 0.4); j = ik(top, foot, l1, l2, bend)
    kw = dict(round=5, bias=-0.04, noise=0.14, nscale=2.4, dither=0.06); kw.update(frame_kw or {})
    um = cv.ulimb(top, j, r0, r1)
    if furry is not None:
        um = shag(cv, um, top, furry, out=1.8)
        cv.add(um, rmp, frame=cv.fr(top, _ang(top, j)), line=False, **kw)
    else: cv.add(um, rmp, frame=cv.fr(top, _ang(top, j)), **kw)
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
    block=BP(hip=(-32, -44), off=(10, -44), grip=(38, -38), head=30, fF=(36, -40), fF2=(20, -3), fB=(-24, -3), fB2=(-34, -3), mouth=0.5),
    kneel=BP(hip=(-30, -36), off=(12, -28), grip=(42, -20), head=30, fF=(36, -3), fF2=(26, -3), fB=(-14, -3), fB2=(-24, -3), mouth=0.2, lit=0.5),
    down=BP(hip=(-34, -20), off=(14, -20), grip=(46, -14), head=16, fF=(52, -4), fF2=(46, -12), fB=(4, -4), fB2=(-2, -12), mouth=0.1, lit=0.0, dead=1),
)

def _beast_clips(poses, bob=0.8):
    """the 22 frames of a beast, in the same order as the humanoids' (export.clips_for)"""
    def run(spec):
        S = spec['poses']; k = spec.get('canvas', {}).get('k', 1.38); g = S['guard']; out = []
        for Pz, a in stances.idle_cycle(S, 8, k, spec.get('bob', bob)): out.append(('idle', Pz, a))
        out += [('hold', S['wind'], 1.0), ('hold', stances.mix(g, S['wind'], 0.55), 0.5), ('hold', S['back'], 5.1), ('hold', dict(S['hit'], sway=-0.3, smear=None), 4.1)]
        out += [('swing', S['swing'], 2.2), ('swing', dict(S['hit'], glow=170), 3.0)]
        out += [('cast', dict(stances.mix(g, S['cast'], 0.6), glow=150), 0.8), ('cast', dict(S['cast'], glow=200), 1.6), ('cast', dict(S['cast'], glow=235, sway=0.8), 2.6)]
        out += [('hurt', S['hurt'], 2.0), ('dash', S['dash'], 3.0), ('block', S['block'], 0.4), ('kneel', S['kneel'], 1.0), ('down', S['down'], 0.0)]
        return out
    return run

JUNGLE_BEAR = dict(stance='custom', glowc=WHITEGOLDC, glowhex='#f0c878', pal=P(glow=WHITEGOLD), builder=jungle_bear, poses=BEAR_POSES, bob=0.9,
                   clips=_beast_clips(BEAR_POSES), canvas=dict(W=600, H=440, ox=290, gy=390, k=1.38),
                   portrait=portrait_at(jungle_bear, dict(BEAR_POSES['guard'], head=4), (48, -56), 0.62, at=(0.42, 0.5)),
                   body_box=dict(top=110, w=150, cx=8, cy=62),
                   bg=((58, 44, 30), (22, 16, 14)), edge=(220, 170, 90))

CAST = dict(jungle_bear=JUNGLE_BEAR)
