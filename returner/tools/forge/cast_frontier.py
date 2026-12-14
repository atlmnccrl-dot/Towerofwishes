# The frontier (Chapter One): the road out to the old fortress, the kingdom's guard, the expedition.
#   highway_bandit     (a road robber: a mud-brown hood, a red rag over his mouth, a short chopping blade)
#   feral_wolf         (a starved frontier wolf: brown-grey, mangy, ribs showing, one ear torn)
#   fallen_adventurer  (an adventurer who died in the old fortress and rose: worn leather, a broken sword, pale, a grave-green light)
#   royal_inquisitor   (an officer of the modern royal guard: polished plate, a white-and-blue tabard edged in gold, a halberd)
#   royal_soldier      (the guard's rank and file: mail and a breastplate, the same tabard, a spear and a heater shield)
#   veteran            (the expedition's leader: grey, scarred, a travel cloak, a notched greatsword)
#   wounded_knight     (a knight of a civilisation gone a thousand years: bronze gone green, a fin-crested helm, a strange
#                       mark on his breast, dented and bloodied; he rests on one knee, leaning on a leaf-bladed sword)
# Everything faces right, like the heroes (the game mirrors enemies).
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
def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1e-6
    return (dx / d, dy / d), d
def _floor(p, y=-1.0): return (p[0], min(p[1], y))
def _ps(cv): return getattr(cv, 'ps', 1.0)

def path(cv, pts, r0, r1=None):
    """a line through pts, r0 thick at its start and r1 at its end"""
    r1 = r0 if r1 is None else r1; out = np.zeros((cv.H, cv.W), bool); n = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        out |= cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    return out

def solid(cv):
    """everything drawn so far that is not light"""
    A = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts:
        if not p.get('emissive'): A |= p['mask']
    return A

def visible(cv, rmp):
    """where parts drawn with this ramp still show (nothing drawn later covers them)"""
    vis = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts:
        m = p['mask'] if p.get('clip') is None else p['mask'] & p['clip']
        if p['ramp'] is rmp: vis |= m
        else: vis &= ~m
    return vis

def blotches(cv, o, sc, thr, seed):
    """a noise field that rides the point o: True where it rises over thr (patches, stains)"""
    ps = _ps(cv); cx, cy = cv.T(o); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    return vnoise((xx - cx) / (sc * ps), (yy - cy) / (sc * ps), seed) + 0.5 * vnoise((xx - cx) / (sc * 0.4 * ps), (yy - cy) / (sc * 0.4 * ps), seed + 3) > thr

def _hot(GL): return [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]

def crescent(cv, o, r, a, span, th, GL):
    """a lit crescent facing angle a (degrees): a bite, a cry"""
    a = math.radians(a); sp = math.radians(span); n = 14; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; b = a - sp / 2 + sp * t; d = th * (0.08 + 0.92 * math.sin(math.pi * t) ** 1.5)
        outer.append((o[0] + math.cos(b) * r, o[1] + math.sin(b) * r)); inner.append((o[0] + math.cos(b) * (r - d), o[1] + math.sin(b) * (r - d)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=5, bias=0.14, noise=0.12, nscale=5, dither=0.2, cast=False)

def streaks(cv, lines, GL):
    for (a, b, wd) in lines:
        d = math.atan2(b[1] - a[1], b[0] - a[0])
        cv.add(cv.um([[rot((0, -wd), d, a), b, rot((0, wd), d, a)]]), _hot(GL)[:-1], line=False, emissive=True, round=3, bias=0.1, noise=0.12, nscale=5, dither=0.2, cast=False)

def lights_out(cv, n0=0, c=(30, 26, 34)):
    for p in cv.parts[n0:]:
        if p.get('emissive'): p['emissive'] = False; p['ramp'] = [c]

def man(cv, spec, Pz, ph=0.0):
    """the kit's figure; with dead=1 in the pose its lights go out"""
    f = figure(cv, spec, Pz, ph)
    if Pz.get('dead', 0) > 0.5:
        lights_out(cv); cv.glowa = 0
    return f

def bust_keep(spec, k, W, H):
    """the kit's bust, but keeping the 'mid' parts that dress the body (a surcoat, blood); shields and weapons go"""
    sp = dict(spec); sp['weapon'] = None
    sp['mid'] = [fn for fn in spec.get('mid', []) if not getattr(fn, 'held', False)]
    Pz = dict(hip=(0, -41), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, -20), wang=90, lead=None, off=(4, -18), sway=0.25, bust=1, glow=140)
    cv = Cv(W, H); cv.ps = k / 1.38
    b = spec.get('build', {}); neck_y = -41 - b.get('torso', 28)
    cv.frame(W * 0.46, H * 0.66 - neck_y * k, k)
    f = (spec.get('builder') or figure)(cv, sp, Pz, 0.9)
    return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points.get('eye', f.points['head']))

def held(fn): fn.held = True; return fn

def scaled_build(k, **kw):
    b = dict(torso=28 * k, thigh=23 * k, shin=23 * k, uarm=14.5 * k, farm=13.5 * k); b.update(kw); return b

# =====================================================================================
# Highway Bandit
# =====================================================================================
HOODC = ramp('#100e0b', '#1c1913', '#2b261d', '#3c3528', '#4f4634', '#655a43', '#7f7257')            # mud-brown wool
RAG = ramp('#1a0c0b', '#2e1613', '#44221c', '#5c3026', '#743f32', '#8c5242')                          # a red rag gone brown
LINEN = ramp('#211c19', '#383029', '#52473b', '#6d5f4e', '#887862', '#a49279')                        # a shirt that was white once
JERKIN = ramp('#120c0b', '#201513', '#32211c', '#463026', '#5c4131', '#76563f')
TROUS = ramp('#0d0c10', '#16141a', '#221f27', '#2f2b35', '#3e3946')
DULL = ramp('#c9bfae', '#ece3d2', '#fffaf0'); DULLC = (226, 214, 194)                                  # no magic: the flash of a dull edge

def bandit_rag(f):
    """a rag tied over his nose and mouth, its knot at the back of the hood"""
    cv, hd = f.cv, f.hd; Rg = f.pal('rag')
    m = cv.um([spline([hd(2.0, 0.4), hd(6.0, 0.0), hd(9.4, 1.2), hd(9.8, 3.4), hd(8.2, 7.4), hd(3.8, 8.8), hd(0.8, 6.8), hd(0.6, 3.0)], 5)])
    cv.add(m, Rg, round=4, bias=-0.1, frame=f.HF, noise=0.12, nscale=2.0, folds=[(math.radians(-15), 1.1, 0.05, 0.4)])
    cv.add(band(m, 0, -1, 1) & m, [Rg[4]], line=False)
    k0 = hd(-7.6, 2.6)                                            # the knot's ends, loose on the shoulder
    for i, (dx, dy) in enumerate([(-6, 7), (-3, 9)]):
        cs = [k0, (k0[0] + dx * 0.5 + f.w * 2, k0[1] + dy * 0.5 + 0.8 * f.sn(i)), (k0[0] + dx + f.w * 4, k0[1] + dy + 1.2 * f.sn(i + 1))]
        cv.add(cv.um([ribbon(cs, [1.4, 1.2, 0.3])]), Rg, round=2, bias=-0.1, noise=0.05)

def chopper(f, L=31, wide=3.1):
    """a short, heavy chopping blade, the spine straight and the edge bellied; a cord wrap for a grip"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(2), 1.4, 1.4), f.pal('rag'), round=2, bias=0.0, noise=0.1)
    for x in (-5.5, -3, -0.5): cv.add(cv.ulimb(wp(x), wp(x + 0.6), 1.6, 1.6), [f.pal('rag')[1]], line=False)
    cv.add(cv.um(circles=[(*wp(-8, 0), 1.8)]), f.pal('steel'), round=2, noise=0)
    cv.add(cv.um([[wp(2, -3.6), wp(3.8, -3.6), wp(3.8, 3.6), wp(2, 3.6)]]), f.pal('steel'), round=2, bias=-0.1, noise=0)
    m = cv.um([spline([wp(3.6, -wide * 0.8), wp(L * 0.5, -wide * 0.8), wp(L, -wide * 0.9), wp(L + 2.6, -wide * 0.2), wp(L + 1.2, wide * 1.0), wp(L * 0.6, wide * 1.5), wp(L * 0.25, wide * 1.2), wp(3.6, wide * 0.8)], 5)])
    cv.add(m, f.pal('steel'), round=4, contrast=1.25, bias=-0.1, frame=f.WF, noise=0.12, nscale=2.5, tex=lambda uu, vv: 0.05 * vv)
    cv.add(m & blotches(cv, f.g1, 2.2, 0.22, 17), [f.pal('rag')[2]], line=False)                    # rust
    cv.add(band(m, 0, -1, 1) & m & cv.um([[wp(5, -9), wp(L, -9), wp(L, 9), wp(5, 9)]]), [f.pal('steel')[1]], line=False)
    f.points['tip'] = wp(L + 2, 0.5); f.reach = L + 3

_BT = stances.scaled(stances.TWIN, 0.96)
BANDIT_POSES = dict(_BT,
    guard=dict(_BT['guard'], lean=24, head=-2, grip=(16, -31), wang=-30, off=(-4, -27)),            # crouched, the blade low and forward
    cast=dict(_BT['cast'], head=-4),
    down=dict(_BT['down'], dead=1))

HIGHWAY_BANDIT = dict(stance='twin', poses=BANDIT_POSES, builder=man, glowc=DULLC, glowhex='#e2d6c2',
    pal=P(armor=JERKIN, cloth=HOODC, rag=RAG, trim=ramp('#2a1c14', '#46301f', '#644a30', '#846644', '#a4865c', '#c4a87a'), skin='skintan', hair='hbrown',
          steel='steel', leather='leather', suit='suit', legs=TROUS, boot='leather', sleeve=LINEN, glove='leather', glow=DULL, eye='hbrown'),
    cape=('cloak', P(pal='cloth', L=0.56, flow=0.45, teeth=8, seed=73, shreds=False)), hair='short', body=('leather', {}), flaps=P(pal='armor', L=0.9),
    weapon=(chopper, {}), hood=P(pal='cloth'), headgear=[bandit_rag], arms='sleeve', pauldron='pad', legs='boots', kneepad=False,
    face=P(eye='eye', skin='skin'), belt=P(pouch=True), portrait=bust_keep,
    build=scaled_build(0.96, bulk=0.92, shoulders=0.94),
    bg=((60, 46, 34), (24, 18, 16)), edge=(196, 168, 128))

# =====================================================================================
# Feral Wolf: starved, brown-grey and mangy; it slinks with its head low
# =====================================================================================
WFUR = ramp('#110d0b', '#1f1915', '#30271f', '#433629', '#574735', '#6d5a44', '#857057', '#9e8a70')   # dun and dirt-grey
WMUZ = ramp('#2c241e', '#463a2e', '#64553f', '#857456', '#a39274', '#bfb092')                          # the paler muzzle and throat
MANGE = ramp('#2a1a1c', '#432a2a', '#5e3d38', '#7a524a', '#94695c')                                    # bare, sore skin
AMBER = ramp('#e89a2a', '#ffd070', '#fff4c8'); AMBERC = (240, 168, 64)

def feral_wolf(cv, spec, Pz, ph=0.0):
    """pose keys: hip (pelvis), off (chest), grip (head centre), head (its angle), fF, fF2 (near and far fore paws), fB, fB2 (hind paws),
    tail (its tip from its root), ears (1 up, 0 flat), mouth (0 shut, 1 wide), lit, howl"""
    b = _Body(); Fr = WFUR; FD = dark(WFUR, 8, 0.8); lit = Pz.get('lit', 1.0)
    GL = AMBER if lit > 0.3 else [(40, 30, 24)]
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); ears = Pz.get('ears', 1.0); mouth = Pz.get('mouth', 0.0)
    def hp(x, y): return rot((x, y), ha, G)
    ba = math.atan2(C[1] - H[1], C[0] - H[0]); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.18, nscale=2.2, dither=0.08)

    def paw(pw, la, rmp):
        a = (la - math.pi / 2) * 0.7
        def q(x, y): return rot((x, y), a, pw)
        cv.add(cv.um([spline([q(-2.6, -2.2), q(2.0, -2.6), q(5.4, 0.3), q(6.0, 2.6), q(-2.8, 2.6)], 4)]), rmp, round=2, bias=0.0, noise=0)
        cv.add(cv.um([[q(2.8, 0.8), q(3.4, 0.8), q(3.8, 2.6), q(3.2, 2.6)]]), [rmp[1]], line=False)

    def foreleg(pw, far):
        sh = bp(BL - (0 if far else 2.0), 4.0); rmp = FD if far else Fr
        pw = reach(sh, pw, 33.0); el = ik(sh, pw, 17.0, 16.5, 1)
        cv.add(cv.ulimb(sh, el, 5.0, 2.9), rmp, round=4, bias=-0.04, **FUR)
        cv.add(cv.ulimb(el, pw, 2.5, 1.9), rmp, round=3, bias=-0.06, noise=0.06)
        paw(pw, math.atan2(pw[1] - el[1], pw[0] - el[0]), rmp)
        return pw

    def hindleg(pw, far):
        hj = bp(2.0 if far else 0.0, 3.6); rmp = FD if far else Fr
        u, d = _unit(pw, hj); t = _clamp((d - 30) / 10)
        dx, dy = (1 - t) * -0.34 + t * u[0], (1 - t) * -0.94 + t * u[1]; n = math.hypot(dx, dy) or 1
        hk = (pw[0] + dx / n * 12.5, pw[1] + dy / n * 12.5); hk = reach(hj, hk, 28.0); pw = reach(hk, pw, 12.6)
        kn = ik(hj, hk, 15.0, 13.5, -1)
        cv.add(cv.ulimb(hj, kn, 7.0, 3.8), rmp, round=5, bias=-0.04, **FUR)
        cv.add(cv.ulimb(kn, hk, 3.4, 2.2), rmp, round=3, bias=-0.06, noise=0.06)
        cv.add(cv.ulimb(hk, pw, 2.0, 1.9), rmp, round=2, bias=-0.06, noise=0.04)
        paw(pw, math.atan2(pw[1] - hk[1], pw[0] - hk[0]), rmp)

    sm = Pz.get('smear')
    if sm and sm[0] == 0:                                           # the lunge: streaks of dust behind it
        streaks(cv, [(bp(-5, o), bp(-5 - ln, o + 6), wd) for (o, ln, wd) in [(-7, 38, 1.6), (1, 50, 2.2), (8, 32, 1.4)]], AMBER)

    foreleg(Pz['fF2'], True); hindleg(Pz['fB2'], True)

    # the tail: thin and draggled, carried low
    tb = bp(-7.0, -2.0); tv = Pz.get('tail', (-14, 20)); tc = Pz.get('tcurl', 3.0)
    tip = _floor((tb[0] + tv[0] + w * 4, tb[1] + tv[1] + 1.4 * sn(1.2)), -2.5)
    u, d = _unit(tb, tip); n = (-u[1], u[0])
    c1 = (tb[0] + (tip[0] - tb[0]) * 0.35 - n[0] * tc, tb[1] + (tip[1] - tb[1]) * 0.35 - n[1] * tc)
    c2 = (tb[0] + (tip[0] - tb[0]) * 0.7 - n[0] * tc * 0.5 + 0.8 * sn(0.4), tb[1] + (tip[1] - tb[1]) * 0.7 - n[1] * tc * 0.5 + 0.8 * sn(2.0))
    tail = cv.um([jag(ribbon([tb, c1, c2, tip], [2.4, 3.4, 3.6, 2.4, 0.5], 7), 1.5, 23, every=1)])
    cv.add(tail, Fr, round=4, contrast=0.95, bias=-0.12, frame=cv.fr(tb, math.atan2(u[1], u[0])), noise=0.22, nscale=2.0, dither=0.08)

    # the body: bony haunch, a belly drawn up under the ribs, a deep narrow chest, a thin neck, a scruffy ruff
    nk0, nk1 = bp(BL + 1.0, -3.0), hp(-4.6, 2.4)
    waist = bp(BL * 0.45, -2.4)
    ruff = jag([bp(BL + 1, -9), bp(BL + 7, -7), bp(BL + 10.5, -1), bp(BL + 10, 5), bp(BL + 8, 9.6), bp(BL + 4, 11.4), bp(BL - 1, 10), bp(BL - 6, 9), bp(BL - 7, 2)], 2.0, 9)
    hack = jag([bp(BL - 16, -6.5), bp(BL - 11, -10), bp(BL - 6, -8.6), bp(BL - 2, -11.6), bp(BL + 2, -9.6), bp(BL + 5, -11.2), bp(BL + 6, -5), bp(BL - 12, -4)], 1.8, 13)
    body = (cv.ulimb(H, waist, 7.4, 5.0) | cv.ulimb(waist, C, 5.0, 9.6) | cv.um(circles=[(*bp(0.4, 0.4), 8.2)]) |
            cv.ulimb(nk0, nk1, 8.0, 5.2) | cv.um([ruff, hack]))
    cv.add(body, Fr, round=8, contrast=0.95, bias=-0.07, frame=cv.fr(H, ba), **FUR)
    cv.add(cv.um([ruff]) & ~cv.ulimb(H, C, 5.6, 7.6), WMUZ, line=False, round=3, bias=-0.02, noise=0.22, nscale=2.0, dither=0.08, cast=False)
    # the mange: bare sore patches over the flank and haunch
    patches = body & blotches(cv, H, 4.0, 0.30, 41) & ~cv.um([ruff]) & ndi.binary_erosion(body, iterations=max(1, int(round(_ps(cv)))))
    cv.add(patches, MANGE, line=False, round=2, bias=-0.04, noise=0.1, nscale=2.0, cast=False)
    cv.add(band(patches, 0, -1, 1) & patches, [Fr[1]], line=False)
    # the ribs: ridges down the side of the chest
    rib = np.zeros((cv.H, cv.W), bool); ribl = np.zeros((cv.H, cv.W), bool)
    for i in range(4):
        x = BL - 5.5 - i * 3.6
        rib |= path(cv, [bp(x, -2.5), bp(x - 1.2, 2.2), bp(x - 3.0, 6.0)], 0.55, 0.45)
        ribl |= path(cv, [bp(x + 1.3, -2.3), bp(x + 0.2, 2.2), bp(x - 1.6, 5.6)], 0.5, 0.4)
    inner = ndi.binary_erosion(body, iterations=max(1, int(round(_ps(cv)))))
    cv.add(rib & inner, [Fr[1]], line=False); cv.add(ribl & inner & ~rib, [Fr[5]], line=False)
    cv.add(band(body, 0, 1, 2) & cv.ulimb(bp(4, 5), bp(BL - 10, 4), 5, 5), [Fr[2]], line=False)                       # the tucked belly's shade
    cv.add(cv.um(circles=[(*bp(-1.0, -5.5), 1.4)]) & body, [Fr[5]], line=False)                                           # the hip bone

    pF = foreleg(Pz['fF'], False); hindleg(Pz['fB'], False)

    # the head: narrow, a long thin muzzle, a dark brow over a yellow eye; the near ear torn
    ed = (-0.18 * ears - 0.95 * (1 - ears), -1.0 * ears - 0.3 * (1 - ears)); el = math.hypot(*ed); ed = (ed[0] / el, ed[1] / el); en = (-ed[1], ed[0])
    def ear(bx, by, rmp, inner, torn=False):
        t = (bx + ed[0] * 11.0, by + ed[1] * 11.0)
        m = cv.um([[hp(bx - en[0] * 3.2, by - en[1] * 3.2), hp(*t), hp(bx + en[0] * 3.2, by + en[1] * 3.2)]])
        if torn: m &= ~cv.um(circles=[(*hp(bx + ed[0] * 7.4 + en[0] * 2.2, by + ed[1] * 7.4 + en[1] * 2.2), 1.9)])
        cv.add(m, rmp, round=2, bias=0.0, noise=0.06)
        if inner: cv.add(cv.um([[hp(bx - en[0] * 1.4 + ed[0] * 2, by - en[1] * 1.4 + ed[1] * 2), hp(bx + ed[0] * 8, by + ed[1] * 8), hp(bx + en[0] * 1.8 + ed[0] * 2, by + en[1] * 1.8 + ed[1] * 2)]]) & m, [MANGE[1]], line=False)
    ear(1.0, -4.8, FD, False)
    jo = (2.6, 3.4); ja = mouth * 0.62
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(4.0, 2.6), hp(17.5, 2.3), jw(16, 3.6), jw(4.5, 4.0)]]), [(54, 22, 30), (92, 36, 44)], line=False, cast=False)
    cv.add(cv.um([spline([jw(2.2, 2.6), jw(10, 3.0), jw(16.6, 2.8), jw(16.2, 4.4), jw(8, 5.6), jw(2.0, 6.4)], 4)]), WMUZ, round=2, bias=-0.14, noise=0.05)
    if mouth > 0.3:
        cv.add(cv.um([[hp(14.4, 2.3), hp(15.9, 2.3), hp(15.1, 5.2)], [hp(10.8, 2.6), hp(12.0, 2.6), hp(11.4, 4.3)], [jw(13.0, 3.2), jw(14.4, 3.2), jw(13.7, 0.8)]]), [(232, 222, 196)], line=False, cast=False)
    cheek = jag([hp(1.8, 2.8), hp(4.0, 5.2), hp(2.0, 9.4), hp(-0.8, 7.4), hp(-3.0, 11.0), hp(-5.6, 7.2), hp(-8.8, 8.4), hp(-7.4, 1.4)], 1.0, 15)
    head = cv.um(circles=[(*hp(0, 0), 6.4)]) | cv.um([spline([hp(1.6, -5.6), hp(9, -3.4), hp(16.6, -1.6), hp(19.2, 0.2), hp(18.2, 2.4), hp(9, 3.4), hp(1.6, 5.0)], 5)]) | cv.um([cheek])
    cv.add(head, Fr, round=5, contrast=0.95, bias=-0.02, frame=cv.fr(G, ha), noise=0.1, nscale=2.2)
    cv.add(cv.um([spline([hp(6, 0.6), hp(14, 0.6), hp(18.6, 1.0), hp(18, 2.6), hp(9, 3.2), hp(5, 3.0)], 4)]) & head, WMUZ, line=False, round=2, bias=-0.04, noise=0.06)
    cv.add(cv.um([cheek]) & ~cv.um(circles=[(*hp(0, 0), 5.0)]), WMUZ, line=False, round=3, bias=-0.06, noise=0.2, nscale=1.8, cast=False)
    cv.add(cv.um(circles=[(*hp(18.6, 0.5), 1.5)]), [(20, 14, 16)], line=False)                                          # the nose
    if mouth <= 0.12: cv.add(cv.um([[hp(7, 2.6), hp(17, 2.3), hp(17, 3.0), hp(7, 3.4)]]) & head, [Fr[1]], line=False)
    cv.add(cv.um([[hp(-2, 5.8), hp(1.6, 3.4), hp(2.6, 4.2), hp(-1.2, 6.8)]]) & head, [MANGE[2]], line=False)            # a bare scar on the jaw
    ear(-2.8, -5.2, Fr, True, torn=True)
    cv.add(cv.um([spline([hp(1.2, -4.4), hp(7.6, -3.8), hp(9.2, -1.6), hp(4.4, -0.2), hp(1.0, -1.2)], 4)]) & head, [Fr[1]], line=False)        # the brow's shadow
    if lit > 0.3: cv.add(cv.um([[hp(3.2, -3.0), hp(7.2, -3.4), hp(7.6, -1.8), hp(3.8, -1.2)]]) & head, GL, line=False, emissive=True)
    else: cv.add(cv.um([[hp(3.2, -2.4), hp(7.2, -2.7), hp(7.2, -2.0), hp(3.2, -1.8)]]) & head, [Fr[0]], line=False)
    # the howl: a thin cry, rings going out from the jaws
    amt = Pz.get('howl', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        m0 = hp(18, 1)
        for i in range(1 + int(2.6 * amt)):
            crescent(cv, m0, 7 + 7 * i, math.degrees(ha), 80, 2.6 - 0.4 * i, AMBER)
    if sm and sm[0] == 1: crescent(cv, hp(12, 2), 15, math.degrees(ha), 170, 7, AMBER)                            # the snap
    cv.glowc = AMBERC; cv.glowa = Pz.get('glow', 115) * (0.3 + 0.7 * lit)
    b.points = dict(tip=hp(19, 1.5), hand=pF, head=G, chest=C, eye=hp(5.4, -2.2))
    return b

def QP(**kw):
    d = dict(head=0, tcurl=3.0, ears=1.0, mouth=0.0, sway=0.0, lit=1.0, howl=0.0); d.update(kw); return d

FERAL_POSES = dict(
    guard=QP(hip=(-20, -36), off=(13, -36), grip=(31, -40), head=14, fF=(19, -2.6), fF2=(11, -2.6), fB=(-25, -2.6), fB2=(-15, -2.6), tail=(-14, 21), ears=0.55, mouth=0.35),
    wind=QP(hip=(-27, -27), off=(4, -25), grip=(22, -29), head=16, fF=(18, -2.6), fF2=(12, -2.6), fB=(-28, -2.6), fB2=(-20, -2.6), tail=(-16, 14), ears=0.2, mouth=0.5, sway=0.6),
    swing=QP(hip=(-11, -47), off=(21, -56), grip=(41, -64), head=-4, fF=(52, -46), fF2=(46, -38), fB=(-32, -20), fB2=(-25, -14), tail=(-24, 10), ears=0.2, mouth=0.85, sway=-0.6),
    hit=QP(hip=(3, -36), off=(36, -33), grip=(55, -37), head=18, fF=(50, -2.6), fF2=(44, -4), fB=(-16, -11), fB2=(-9, -7), tail=(-26, -2), ears=0.15, mouth=1.0, sway=-1.2),
    back=QP(hip=(-9, -34), off=(24, -33), grip=(42, -39), head=10, fF=(32, -2.6), fF2=(25, -2.6), fB=(-13, -2.6), fB2=(-5, -2.6), tail=(-18, 14), ears=0.5, mouth=0.4, sway=-0.4),
    cast=QP(hip=(-18, -33), off=(11, -43), grip=(22, -65), head=-60, fF=(16, -2.6), fF2=(10, -2.6), fB=(-20, -2.6), fB2=(-12, -2.6), tail=(-18, 6), ears=0.6, mouth=0.8, sway=0.5, howl=1.0),
    hurt=QP(hip=(-27, -34), off=(5, -39), grip=(18, -54), head=-26, fF=(12, -2.6), fF2=(21, -12), fB=(-29, -2.6), fB2=(-21, -2.6), tail=(-8, 18), ears=0.0, mouth=0.6, sway=1.2),
    dash=QP(hip=(-16, -34), off=(18, -34), grip=(39, -38), head=10, fF=(52, -12), fF2=(45, -8), fB=(-52, -12), fB2=(-45, -8), tail=(-28, 4), ears=0.1, mouth=0.3, sway=-1.4),
    block=QP(hip=(-22, -27), off=(11, -25), grip=(28, -30), head=14, fF=(24, -2.6), fF2=(18, -2.6), fB=(-24, -2.6), fB2=(-17, -2.6), tail=(-10, 16), tcurl=5, ears=0.0, mouth=0.6),
    kneel=QP(hip=(-20, -27), off=(11, -14), grip=(29, -11), head=20, fF=(32, -2.6), fF2=(26, -2.6), fB=(-22, -2.6), fB2=(-14, -2.6), tail=(-12, 20), ears=0.2, lit=0.5),
    down=QP(hip=(-18, -9.5), off=(15, -9.5), grip=(34, -7.5), head=16, fF=(43, -3), fF2=(39, -8), fB=(10, -3), fB2=(6, -8), tail=(-30, 6), tcurl=-2, ears=0.0, lit=0.0),
    smear_swing=(0, 0, 1.0), smear_hit=(1, 1, 1.0),
)

def wolf_portrait(spec, k, W, H):
    kk = k * 1.38 * 0.68; Pz = dict(FERAL_POSES['guard'], head=2, glow=140)
    dry = Cv(8, 8); dry.frame(0, 0, 0.01); G = feral_wolf(dry, spec, Pz, 0.9).points['head']
    cv = Cv(W, H); cv.ps = max(1.0, kk / 1.38)
    cv.frame(W * 0.40 - G[0] * kk, H * 0.52 - G[1] * kk, kk)
    f = feral_wolf(cv, spec, Pz, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

FERAL_WOLF = dict(stance='custom', glowc=AMBERC, glowhex='#f0a840', pal=P(glow=AMBER), builder=feral_wolf, poses=FERAL_POSES, bob=0.8,
                  portrait=wolf_portrait, body_box=dict(top=80, w=104, cx=8, cy=48),
                  bg=((58, 44, 30), (22, 16, 14)), edge=(220, 170, 90))

# =====================================================================================
# Fallen Adventurer: died in the old fortress and got up again
# =====================================================================================
CORPSE = ramp('#242a2c', '#3e4646', '#5e6764', '#828a84', '#a6ada4', '#c8ccc2')                       # grey-green dead skin
WORN = ramp('#110e0d', '#1e1916', '#2e2620', '#40342a', '#544535', '#6b5a45')                         # leather gone hard and pale with dust
DEADHAIR = ramp('#141212', '#221f1d', '#33302b', '#47423a', '#5e584c', '#787060')
GRAVEC = ramp('#1a2a28', '#283e3a', '#3a5650', '#507068', '#6c8c82', '#90ac9e')                        # a scarf, faded to the colour of moss on a tomb
GRAVE = ramp('#76dc9c', '#c0f4d2', '#f2fff6'); GRAVEGC = (120, 226, 160)
OLDIRON = ramp('#16161c', '#26262e', '#3c3b44', '#57555c', '#77737a', '#9c979a')

def broken_sword(f, L=27, wide=2.7):
    """an arming sword snapped two hands from the guard; the break jagged"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(2), 1.3, 1.3), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-8.4, 0), 2.1)]), f.pal('steel'), round=2, noise=0)
    cv.add(cv.um([[wp(2, -6), wp(4.4, -6), wp(5.2, 5), wp(2.8, 5)]]), f.pal('steel'), round=2, bias=-0.04, noise=0)
    m = cv.um([[wp(4.6, -wide), wp(L * 0.7, -wide * 0.96), wp(L - 1, -wide * 0.92), wp(L + 1.8, -1.4), wp(L - 0.6, -0.2), wp(L + 2.4, 0.8), wp(L + 0.2, wide * 0.94), wp(L * 0.6, wide), wp(4.6, wide)]])
    cv.add(m, f.pal('steel'), round=4, contrast=1.3, bias=-0.08, frame=f.WF, noise=0.1, nscale=2.5, tex=lambda uu, vv: -0.07 * vv)
    cv.add(cv.um([[wp(8, -0.4), wp(L - 2, -0.4), wp(L - 2, 0.5), wp(8, 0.5)]]) & m, [f.pal('steel')[1]], line=False)
    cv.add(m & blotches(cv, f.g1, 2.0, 0.2, 29), [WORN[2]], line=False)
    for (x, y) in [(L * 0.45, -wide), (L * 0.75, wide)]:
        for p in cv.parts[-3:]: p['mask'] = p['mask'] & ~cv.um(circles=[(*wp(x, y), 1.0)])
    f.points['tip'] = wp(L + 2, 0); f.reach = L + 3

def grave_wisps(f):
    """a pale green breath that lifts off him"""
    if f.P.get('dead', 0) > 0.5 or f.P.get('bust'): return
    cv, w = f.cv, f.w; o = (f.neck[0] - 4, f.neck[1] + 6)
    for i in range(4):
        t = ((f.ph / (2 * math.pi)) + i / 4) % 1.0
        x = o[0] - 12 * t - 2.6 * math.sin(i * 2.4) + 1.4 * math.sin(t * 6.3 + i) + w * 4 * t
        y = o[1] - 24 * t + 2.0 * math.cos(i * 1.7); rr = 0.75 * (1.0 - 0.5 * t)
        cv.add(cv.um([[(x - rr, y), (x, y - rr * 1.6), (x + rr, y), (x, y + rr)]]), GRAVE, line=False, emissive=True, cast=False, noise=0)

def torn_leather(f):
    """slashes through the jerkin where the dead flesh shows, and a dark old stain"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk
    A = solid(cv)
    cut = path(cv, [tor(1.0 * bk, -TL + 9), tor(4.4 * bk, -TL + 13), tor(7.4 * bk, -TL + 15)], 1.1, 0.5) | path(cv, [tor(-3 * bk, -13), tor(1 * bk, -10.5), tor(4 * bk, -9.4)], 0.9, 0.4)
    cv.add(cut & A, f.pal('skin'), line=False, round=2, bias=-0.2, noise=0)
    cv.add(band(cut & A, 0, -1, 1) & cut & A, [WORN[0]], line=False)
    cv.add(A & cv.ulimb(tor(-2, -TL + 15), tor(5, -10), 4, 3) & blotches(cv, f.hip, 2.5, 0.12, 51), [(34, 22, 20)], line=False)

_FA = stances.scaled(stances.SWORD, 0.97)
FALLEN_POSES = dict(_FA,
    guard=dict(_FA['guard'], lean=20, head=14, grip=(15, -31), wang=34, off=(-4, -24)),        # slack: the head hangs, the sword low
    cast=dict(_FA['cast'], head=-4),
    down=dict(_FA['down'], dead=1))

FALLEN_ADVENTURER = dict(stance='sword', poses=FALLEN_POSES, builder=man, glowc=GRAVEGC, glowhex='#78e2a0',
    pal=P(armor=WORN, cloth=GRAVEC, trim=ramp('#1e1814', '#33291f', '#4c3e2c', '#665640', '#807058', '#9a8a72'), skin=CORPSE, hair=DEADHAIR,
          steel=OLDIRON, leather=WORN, suit='suit', legs=ramp('#0e0d10', '#18171b', '#252328', '#343137', '#45414a'), boot=WORN, sleeve=WORN, glove=WORN,
          glow=GRAVE, eye=GRAVE),
    cape=('cloak', P(pal='cloth', L=0.6, flow=0.4, teeth=12, seed=91)), hair='long', body=('leather', {}), flaps=P(pal='armor', L=1.0),
    weapon=(broken_sword, {}), collar=('scarf', P(pal='cloth', big=1.1, tail=True)), arms='sleeve', pauldron='pad', legs='boots', kneepad=False,
    face=P(eye='glow', glow=True, skin='skin'), belt=P(pouch=True), behind=[grave_wisps], mid=[torn_leather], portrait=bust_keep,
    build=scaled_build(0.97, bulk=0.9, shoulders=0.95),
    bg=((34, 50, 46), (14, 20, 20)), edge=(140, 210, 170))

# =====================================================================================
# the Royal Guard: white and royal blue, edged in gold
# =====================================================================================
RWHITE = ramp('#353850', '#565c7c', '#8088a8', '#acb4cc', '#d2d8e6', '#eef1f8', '#ffffff')
RBLUE = ramp('#060a22', '#0b143c', '#112058', '#18307c', '#2244a2', '#3260c4', '#5284de')
RGOLD = ramp('#4a2808', '#7c4a10', '#b47c1c', '#e0ae32', '#f8d866', '#fff4b6')
PSTEEL = ramp('#11141f', '#1c2232', '#2e384e', '#465472', '#687a9a', '#94a4c0', '#c2d0e4', '#eaf2fc')  # polished, cold
MAIL = ramp('#12141c', '#20232e', '#323644', '#4a4f5e', '#666b7a', '#8a8f9c')
GAMB = ramp('#0a0e1e', '#121a32', '#1c2848', '#283a60', '#384e7a')                                     # the blue padded coat under the mail
ROYALGLOW = R['glowgold']

def royal_mark(cv, c, s, rmp):
    """the kingdom's mark: a sun with a crown of three points"""
    m = cv.um(circles=[(c[0], c[1] + 0.6 * s, 2.0 * s)])
    m |= cv.um([[(c[0] - 2.6 * s, c[1] - 0.4 * s), (c[0] - 2.4 * s, c[1] - 3.4 * s), (c[0] - 1.2 * s, c[1] - 1.6 * s), (c[0], c[1] - 3.9 * s),
                 (c[0] + 1.2 * s, c[1] - 1.6 * s), (c[0] + 2.4 * s, c[1] - 3.4 * s), (c[0] + 2.6 * s, c[1] - 0.4 * s)]])
    return m

def royal_surcoat(f):
    """the guard's surcoat over the breastplate: white, a royal-blue pale down the front, gold at the edges, the mark on the breast"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk
    pts = [tor(-6 * bk, -5), tor(-7.8 * bk, -14), tor(-7.6 * bk, -TL + 6), tor(-4, -TL), tor(3.6, -TL), tor(8.6 * bk, -TL + 5), tor(9.6 * bk, -TL + 12), tor(7 * bk, -8.4), tor(5.6 * bk, -4), tor(-5 * bk, -3.6)]
    chest = cv.um([spline(pts, 7)])
    sc = chest & cv.um([[tor(-12, -TL + 8.5), tor(14, -TL + 6.5), tor(14, -6.4), tor(-12, -6.6)]])
    cv.add(sc, f.pal('cloth'), round=6, bias=-0.1, frame=f.TF, noise=0.05, folds=[(0.1, 0.8, 0.06, 0)], cast=False)
    pale = sc & cv.um([[tor(2.2 * bk, -TL), tor(6.4 * bk, -TL), tor(6.2 * bk, -2), tor(2.4 * bk, -2)]])
    cv.add(pale, f.pal('blue'), line=False, round=3, bias=-0.06, noise=0.05, frame=f.TF)
    cv.add(band(sc, 0, -1, 1) & sc, f.pal('trim'), line=False, bias=-0.04, noise=0)
    cv.add(royal_mark(cv, tor(4.3 * bk, -TL + 13.5), 0.95, None) & sc, f.pal('trim'), line=False, round=2, bias=0.02, noise=0)

def royal_tabard(f, L=1.0):
    """the tabard's skirt: white with the blue pale and a gold edge"""
    cv, tor, w, bk = f.cv, f.tor, f.w, f.bk; n0 = len(cv.parts)
    tabard(f, pal='cloth', L=L, marks=False, point=True)
    if len(cv.parts) <= n0: return
    panel = cv.parts[n0]['mask']
    f0, f1 = tor(0.5, -2.6), tor(8 * bk, -2.4)
    mid = ((f0[0] + f1[0]) / 2 + 2 + w * 4 + 1.2 * f.sn(1.2), f1[1] + 30 * L)
    top = ((f0[0] + f1[0]) / 2, (f0[1] + f1[1]) / 2)
    pale = cv.ulimb(top, mid, 2.0 * bk, 2.6) & ndi.binary_erosion(panel, iterations=2)
    cv.add(pale, f.pal('blue'), line=False, round=3, bias=-0.08, noise=0.05, folds=[(0.15, 0.8, 0.1, f.ph + 1)])

def inquisitor_helm(f):
    """a closed helm polished like a mirror: a pointed visor with a dark slit (a gold light in it), a gold brow band, a blue plume"""
    cv, hd, N = f.cv, f.hd, f.neck; A = f.pal('armor'); dd = f.P.get('dead', 0) > 0.5
    # the plume, streaming back from the crest
    root = hd(-2, -13.4)
    cs = [root, (root[0] - 7 + f.w * 3, root[1] - 2 + 1.0 * f.sn(0.5)), (root[0] - 15 + f.w * 5, root[1] + 2 + 1.8 * f.sn(1.4)), (root[0] - 22 + f.w * 7, root[1] + 9 + 2.4 * f.sn(2.4))]
    pl = cv.um([jag(ribbon(cs, [2.0, 3.6, 3.2, 0.6], 6), 1.0, 33, every=1)])
    cv.add(pl, f.pal('blue'), round=4, bias=-0.06, noise=0.08, folds=[(math.radians(70), 1.0, 0.12, f.ph)])
    helm = cv.um([spline([hd(8.4, -6.4), hd(6.0, -11.4), hd(0.4, -13.8), hd(-6.4, -12.8), hd(-10.4, -7.6), hd(-11.0, -0.6), hd(-9.6, 5.6), (N[0] - 8.4, N[1] + 2.6),
                          (N[0] + 2, N[1] + 4.4), hd(6.6, 8.4), hd(10.0, 4.4), hd(11.2, 0.4), hd(10.4, -3.4)], 6)])
    cv.add(helm, A, round=7, contrast=1.3, bias=-0.04, frame=f.HF, noise=0.04, tex=lambda uu, vv: -0.05 * vv)
    cv.add(cv.um([[hd(-1.2, -14.2), hd(1.0, -14.2), hd(3.4, -6.4), hd(1.2, -6.4)]]) & helm, [A[6]], line=False)           # the crest ridge, catching the light
    cv.add(cv.um([[hd(-12.4, -6.8), hd(9.6, -6.0), hd(10.4, -4.4), hd(-12.4, -5.0)]]) & helm, f.pal('trim'), line=False, round=2, bias=0.0, noise=0)   # the gold brow band
    slit = cv.um([[hd(3.0, -3.4), hd(11.4, -2.6), hd(11.4, -1.3), hd(3.0, -1.8)]]) & helm
    cv.add(slit, [(10, 8, 16)], line=False)
    if not dd: cv.add(cv.um([[hd(6.2, -3.2), hd(9.6, -2.8), hd(9.6, -1.6), hd(6.2, -1.8)]]) & slit, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um(circles=[(*hd(x, y), 0.55) for (x, y) in [(8.6, 3.0), (10.0, 3.4), (8.0, 5.0), (9.4, 5.4)]]) & helm, [(10, 8, 16)], line=False)   # breaths
    cv.add(cv.um([[hd(3.4, 0.2), hd(11.6, 0.6), hd(11.2, 1.3), hd(3.2, 1.0)]]) & helm, [A[2]], line=False)                    # the visor's lower edge
    cv.add(cv.um(circles=[(*hd(-1.6, -1.2), 1.5)]), f.pal('trim'), round=2, bias=0.0, noise=0)                                  # the visor's pivot

def gorget(f):
    """a polished collar plate over the throat"""
    cv, N = f.cv, f.neck; A = f.pal('armor')
    m = cv.um([spline([(N[0] - 8, N[1] + 0.5), (N[0] - 2, N[1] - 3.6), (N[0] + 7, N[1] - 2.6), (N[0] + 9.4, N[1] + 2.2), (N[0] + 5, N[1] + 5.4), (N[0] - 6, N[1] + 4.6)], 5)])
    cv.add(m, A, round=4, contrast=1.2, bias=0.0, frame=cv.fr(N, 0), noise=0.03)
    cv.add(band(m, 0, 1, 1) & m, f.pal('trim'), line=False, bias=-0.06, noise=0)

def halberd(f, L=74, down=30):
    """the guard's halberd: a blue-lacquered haft with gold bands, a spike, an axe blade, a hook; a white-and-blue tassel"""
    cv, wp, ph = f.cv, f.wp, f.ph
    cv.add(cv.ulimb(wp(-down), wp(L), 1.25, 1.2), f.pal('blue'), round=2, bias=0.16, linec=(12, 10, 24), noise=0)
    for x0 in (-down, -10, 14, L - 4): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.9, 1.9), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-down, -1.6), wp(-down - 5, 0), wp(-down, 1.6)]]), f.pal('trim'), round=2, noise=0)
    S = f.pal('steel')
    head = cv.um([[wp(L - 6, -1.6), wp(L + 10, -1.8), wp(L + 25, 0), wp(L + 10, 1.8), wp(L - 6, 1.6)]])              # the spike
    axe = cv.um([spline([wp(L - 5, 1.2), wp(L - 9, 7), wp(L - 8.6, 13.6), wp(L - 2, 15.4), wp(L + 6, 14.6), wp(L + 10.4, 12.4), wp(L + 6, 7), wp(L + 6.6, 1.2)], 5)])
    hook = cv.um([spline([wp(L - 1, -1.2), wp(L - 2.4, -6), wp(L - 6.6, -10.6), wp(L - 2.0, -9.4), wp(L + 3.4, -4.0), wp(L + 3.6, -1.2)], 5)])
    cv.add(hook, S, round=3, contrast=1.3, bias=-0.06, frame=f.WF, noise=0.04)
    cv.add(axe, S, round=5, contrast=1.35, bias=-0.04, frame=f.WF, noise=0.03, tex=lambda uu, vv: 0.05 * vv)
    cv.add(band(axe, 0, 1, 1) & axe & cv.um([[wp(L - 12, 9), wp(L + 12, 9), wp(L + 12, 18), wp(L - 12, 18)]]), [S[5]], line=False)   # the bright edge
    cv.add(head, S, round=3, contrast=1.3, bias=-0.04, frame=f.WF, noise=0.03)
    cv.add(cv.um([[wp(L - 6.5, -2.6), wp(L - 1, -2.6), wp(L - 1, 2.6), wp(L - 6.5, 2.6)]]), f.pal('trim'), round=2, bias=-0.02, noise=0)   # the gold socket
    cv.add(royal_mark(cv, wp(L - 1.2, 9.6), 0.75, None) & axe, f.pal('trim'), line=False, noise=0)                                       # etched on the blade
    # the tassel under the socket
    t0 = wp(L - 7.5, 2.0)
    for i, (dx, c) in enumerate([(-0.9, 'cloth'), (0.9, 'blue')]):
        cs = [t0, (t0[0] + dx + f.w * 2, t0[1] + 4 + 0.6 * f.sn(i)), (t0[0] + dx * 1.4 + f.w * 4 + 1.0 * f.sn(i + 1), t0[1] + 8.4)]
        cv.add(cv.um([ribbon(cs, [1.0, 1.3, 0.5])]), f.pal(c), round=2, bias=-0.06, noise=0.05, cast=False)
    f.points['tip'] = wp(L + 24, 0); f.reach = L + 24

_IZ = 1.07
_IQ = stances.scaled(stances.POLE, _IZ)
INQ_POSES = dict(_IQ,
    guard=dict(_IQ['guard'], lean=6, head=4, grip=(-6, -46), wang=-28, lead=30),                   # upright, the halberd held across, its blade high
    down=dict(_IQ['down'], dead=1))

ROYAL_INQUISITOR = dict(stance='pole', poses=INQ_POSES, builder=man, glow='glowgold',
    pal=P(armor=PSTEEL, cloth=RWHITE, blue=RBLUE, trim=RGOLD, skin='skin', hair='hblack', steel=PSTEEL, leather=ramp('#0c0d18', '#151829', '#20243c', '#2d3352', '#3c4468', '#4f5a82'),
          suit=GAMB, glove=PSTEEL, wood='wood', glow='glowgold', eye='glowgold'),
    cape=('cloak', P(pal='blue', L=0.82, flow=0.55, teeth=2.5, seed=17, shreds=False)), hair='bald', body=('plate', {}),
    tail=(True, P(pal='blue', L=0.95, seed=3)), weapon=(halberd, {}), weapon_front=True,
    arms='plate', pauldron='lames', legs='greaves', face=P(eye='eye', skin='skin'), belt=P(pouch=False),
    mid=[lambda f: royal_tabard(f, L=1.05), royal_surcoat], collar=(gorget, {}), headgear=[inquisitor_helm], portrait=bust_keep,
    build=scaled_build(_IZ, bulk=1.1, shoulders=1.14, head=1.16),
    canvas=dict(W=560, H=390, ox=250, gy=335, k=1.38),
    bg=((40, 54, 108), (16, 20, 46)), edge=(248, 214, 110))

# ---- the Royal Soldier --------------------------------------------------------------------------------
def soldier_helm(f):
    """an open sallet: a polished bowl drawn out into a tail over the nape, a nasal bar, a gold rivet line"""
    cv, hd = f.cv, f.hd; A = f.pal('armor')
    m = cv.um([spline([hd(8.6, -4.8), hd(6.4, -9.8), hd(0.6, -12.4), hd(-5.8, -11.6), hd(-9.8, -7.4), hd(-11.8, -1.8), hd(-13.8, 2.6), hd(-9.8, 1.8), hd(-6.0, -1.8), hd(0, -4.4), hd(5.4, -4.8)], 6)])
    cv.add(m, A, round=6, contrast=1.25, bias=-0.12, frame=f.HF, noise=0.04, tex=lambda uu, vv: -0.05 * vv)
    cv.add(cv.um([[hd(-12, -5.6), hd(8.8, -5.6), hd(9.0, -4.2), hd(-12.6, -3.6)]]) & m, f.pal('trim'), line=False, noise=0)
    cv.add(cv.um([[hd(-0.6, -12.4), hd(1.2, -12.4), hd(3.2, -5.6), hd(1.6, -5.6)]]) & m, [A[5]], line=False)

def soldier_shield(f, size=1.0):
    """a heater shield: white, the blue pale, a gold rim and the mark"""
    cv = f.cv; c = f.g2; z = size
    def sp(x, y): return (c[0] + x * z, c[1] + y * z)
    m = cv.um([spline([sp(-9.6, -12.5), sp(0, -13.6), sp(9.6, -12.5), sp(10.4, -2), sp(7.8, 7.4), sp(0, 16), sp(-7.8, 7.4), sp(-10.4, -2)], 6)])
    SF = cv.fr(c, 0)
    cv.add(m, f.pal('cloth'), round=8, contrast=1.1, bias=-0.1, frame=SF, noise=0.05)
    inner = ndi.binary_erosion(m, iterations=2)
    cv.add(cv.um([[sp(-3.2, -15), sp(3.2, -15), sp(3.2, 17), sp(-3.2, 17)]]) & inner, f.pal('blue'), line=False, round=3, bias=-0.06, noise=0.05, frame=SF)
    cv.add(m & ~inner, f.pal('trim'), line=True, round=2, bias=-0.08, noise=0.03)
    cv.add(royal_mark(cv, sp(0, -3.4), 1.25, None) & inner, f.pal('trim'), line=False, round=2, bias=0.04, noise=0)
    return m
held(soldier_shield)

def spear(f, L=62, down=24):
    """a plain ash spear, a leaf head, a gold band at the socket"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.15, 1.1), f.pal('wood'), round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    cv.add(cv.ulimb(wp(L - 3), wp(L + 0.5), 1.8, 1.8), f.pal('trim'), round=2, noise=0)
    m = cv.um([spline([wp(L, -1.4), wp(L + 6, -3.4), wp(L + 13, -2.6), wp(L + 19, 0), wp(L + 13, 2.6), wp(L + 6, 3.4), wp(L, 1.4)], 5)])
    cv.add(m, f.pal('steel'), round=3, contrast=1.3, bias=-0.06, frame=f.WF, noise=0.03, tex=lambda uu, vv: -0.08 * vv)
    cv.add(cv.um([[wp(L + 2, -0.35), wp(L + 16, -0.2), wp(L + 16, 0.3), wp(L + 2, 0.35)]]) & m, [f.pal('steel')[2]], line=False)
    cv.add(cv.um([[wp(-down, -1.3), wp(-down - 3.4, 0), wp(-down, 1.3)]]), f.pal('steel'), round=2, noise=0)
    f.points['tip'] = wp(L + 18, 0); f.reach = L + 18

_SS = stances.SHIELD
SOLDIER_POSES = dict(_SS,
    guard=dict(_SS['guard'], grip=(-11, -34), wang=-96),                                         # the spear upright at his side
    block=dict(_SS['block'], grip=(-10, -32), wang=-100),
    kneel=dict(_SS['kneel'], grip=(-9, -22), wang=-98),
    down=dict(_SS['down'], dead=1))

ROYAL_SOLDIER = dict(stance='shield', poses=SOLDIER_POSES, builder=man, glow='glowwhite',
    pal=P(armor=PSTEEL, cloth=RWHITE, blue=RBLUE, trim=RGOLD, skin='skintan', hair='hbrown', steel=PSTEEL, leather='leather', suit=GAMB,
          legs=GAMB, boot='leather', sleeve=MAIL, glove='leather', wood='wood', glow='glowwhite', eye='hbrown'),
    hair='short', body=('plate', {}), flaps=P(pal='blue', L=0.9), weapon=(spear, {}), weapon_front=True,
    arms='sleeve', pauldron='round', legs='boots', kneepad=True, face=P(eye='eye', skin='skin'), belt=P(pouch=True),
    mid=[lambda f: royal_tabard(f, L=0.82), royal_surcoat, soldier_shield], headgear=[soldier_helm], portrait=bust_keep,
    build=P(bulk=1.0, shoulders=1.02),
    bg=((40, 54, 108), (16, 20, 46)), edge=(200, 214, 240))

# =====================================================================================
# the Expedition Veteran: grey and scarred, a travel cloak, a notched greatsword
# =====================================================================================
TRAVEL = ramp('#0d0f0b', '#161a13', '#21271c', '#2e3627', '#3d4733', '#4f5b41', '#677453')             # a cloak the colour of wet heath
VHIDE = ramp('#130d0b', '#211714', '#33231c', '#483226', '#5f4432', '#795a42')
VEMBER = ramp('#f28a3a', '#ffcf94', '#fff3e2'); VEMBERC = (246, 160, 90)

def scarred_greatsword(f, L=68, wide=3.9):
    """a long two-hander, its edge notched from years of use; a leather-wrapped ricasso"""
    cv, wp = f.cv, f.wp
    w_sword(f, L=L, wide=wide, guard=8.6, blade='steel')
    for (x, y, r) in [(L * 0.34, -wide, 1.2), (L * 0.52, wide, 1.0), (L * 0.66, -wide * 0.95, 1.4), (L * 0.8, wide * 0.85, 0.9)]:
        for p in cv.parts[-2:]: p['mask'] = p['mask'] & ~cv.um(circles=[(*wp(x, y), r)])
    cv.add(cv.ulimb(wp(5.4), wp(13), wide + 0.2, wide + 0.2), f.pal('leather'), round=2, bias=0.04, noise=0.08)          # the ricasso's wrap
    cv.add(cv.ulimb(wp(-14), wp(-7), 1.4, 1.4), f.pal('leather'), round=2, bias=0.1, noise=0)                              # the long grip
    cv.add(cv.um(circles=[(*wp(-15.4, 0), 2.4)]), f.pal('trim'), round=2, noise=0)
    f.points['tip'] = wp(L + 5, 0); f.reach = L + 6

def vet_mail(f):
    """mail showing under the jerkin at the arm and the hip"""
    cv, tor, bk = f.cv, f.tor, f.bk
    m = cv.um([[tor(-7.6 * bk, -4), tor(7.6 * bk, -4), tor(8.2 * bk, 1.4), tor(-8 * bk, 1.8)]])
    cv.add(m, f.pal('mail'), round=3, bias=-0.04, noise=0.35, nscale=1.1, dither=0.25)

def vet_pauldron(f):
    """one old steel pauldron, strapped over the near shoulder"""
    cv, s = f.cv, f.shN; bk = f.bk
    ua = math.atan2(f.elN[1] - s[1], f.elN[0] - s[0]); pa = (ua - math.pi / 2) * 0.55
    def pd(x, y): return rot((x * bk, y * bk), pa, s)
    p1 = cv.um([spline([pd(-7.2, 0.6), pd(-4.8, -5.8), pd(1, -7.6), pd(6.8, -5.2), pd(8.0, 1.6), pd(5.6, 5.6), pd(0, 6.0), pd(-6.0, 4.6)], 6)])
    cv.add(p1, f.pal('steel'), round=6, contrast=1.15, bias=-0.1, frame=cv.fr(s, pa), noise=0.1, nscale=2.5)
    cv.add(p1 & blotches(cv, s, 1.6, 0.28, 63), [f.pal('steel')[1]], line=False)                                          # dents
    cv.add(cv.ulimb(pd(-6.2, 2.2), pd(6.8, 3.0), 1.0, 1.0) & p1, f.pal('leather'), line=False, round=2, bias=0.06, noise=0)

_VZ = 1.04
_VT = stances.scaled(stances.HEAVY, _VZ)
VET_POSES = dict(_VT,
    guard=dict(_VT['guard'], lean=6, head=2, grip=(4, -40), wang=-62, lead=14))                    # easy, the blade up across his chest

VETERAN = dict(stance='heavy', poses=VET_POSES, builder=man, glowc=VEMBERC, glowhex='#f6a05a',
    pal=P(armor=VHIDE, cloth=TRAVEL, trim='trim', skin='skintan', hair=ramp('#1e1b1a', '#36312d', '#544c45', '#776c62', '#9c9084', '#c2b8aa'), steel='steel', leather='leather', suit='suit', mail=MAIL,
          legs=ramp('#100e0e', '#1b1817', '#2a2522', '#3a332e', '#4c433c'), boot='leather', sleeve=ramp('#141210', '#221e1a', '#332d26', '#463e34', '#5a5044', '#70655a'),
          glove='leather', glow=VEMBER, eye='hbrown'),
    cape=('cloak', P(pal='cloth', L=0.9, flow=0.55, teeth=7, seed=59, shreds=False)), hair='short', body=('leather', {}), flaps=P(pal='armor', L=1.1),
    weapon=(scarred_greatsword, {}), collar=('hood', P(pal='cloth')), arms='sleeve', pauldron='pad', legs='boots', kneepad=True,
    face=P(eye='eye', skin='skin', beard='hair', scar=True), belt=P(pouch=True), behind=[], mid=[vet_mail], front=[vet_pauldron], portrait=bust_keep,
    build=scaled_build(_VZ, bulk=1.12, shoulders=1.14, head=1.3),
    canvas=dict(W=560, H=380, ox=250, gy=330, k=1.38),
    bg=((58, 62, 44), (22, 24, 18)), edge=(236, 186, 120))

# =====================================================================================
# the Wounded Knight: of a kingdom gone a thousand years; bronze gone green, a fin-crested helm
# =====================================================================================
BRONZE = ramp('#140f0b', '#271c12', '#40301c', '#5e4626', '#806030', '#a47e40', '#c8a258', '#e8ca86')
VERDI = ramp('#0b1715', '#132a25', '#1c4037', '#285a4b', '#3a7a62', '#5a9c80')
SAFFRON = ramp('#1a0e08', '#2e180c', '#482612', '#663818', '#864e20', '#a6682c', '#c28840')            # a cloak once saffron, faded and torn
BLOOD = ramp('#200406', '#3a080c', '#560e12', '#701618')
OLDGLOW = ramp('#58dcc0', '#aef4e2', '#effffa'); OLDGLOWC = (100, 224, 196)
SKINW = ramp('#2e1e26', '#4e3036', '#74484a', '#98665e', '#b88a78', '#d4aa94')                          # pale from blood lost

def fin_helm(f):
    """a bronze helm with cheek plates and a tall swept fin for a crest, ribbed like a fish's; the face shows"""
    cv, hd, N = f.cv, f.hd, f.neck; A = f.pal('armor')
    fin = cv.um([spline([hd(3.4, -12.6), hd(1.6, -17.6), hd(-3.6, -20.8), hd(-10.4, -21.0), hd(-16.6, -18.2), hd(-19.0, -13.6), hd(-14.4, -14.4), hd(-9.0, -13.0)], 6)])
    cv.add(fin, A, round=4, contrast=1.2, bias=-0.06, frame=f.HF, noise=0.06)
    rib = np.zeros((cv.H, cv.W), bool)
    for i in range(5):
        a = hd(1.0 - i * 3.4, -13.0 + i * 0.1); b = hd(-1.4 - i * 3.9, -18.4 - 0.3 * i + (i * i) * 0.2)
        rib |= cv.ulimb(a, b, 0.5, 0.4)
    cv.add(rib & fin, [A[2]], line=False)
    bowl = cv.um([spline([hd(9.4, -5.0), hd(7.4, -11.0), hd(1.0, -14.2), hd(-6.6, -13.2), hd(-11.4, -8.0), hd(-12.0, 0), hd(-10.6, 6.6), hd(-6.8, 8.2), hd(-4.0, 2.0),
                          hd(-0.6, -2.6), hd(4.4, -4.4)], 6)])
    cheek = cv.um([spline([hd(-2.0, -3.6), hd(2.2, -3.4), hd(3.4, 1.6), hd(2.4, 7.2), hd(-0.6, 8.2), hd(-3.0, 4.4)], 5)])
    cv.add(bowl | cheek, A, round=6, contrast=1.2, bias=-0.06, frame=f.HF, noise=0.06)
    cv.add(cv.um([[hd(-12, -6.4), hd(9.4, -6.0), hd(9.8, -4.4), hd(-12, -4.8)]]) & bowl, [A[6]], line=False)                       # the brow ridge
    cv.add(cv.um(circles=[(*hd(x, -5.2), 0.55) for x in (-8, -3, 2, 7)]) & bowl, [A[2]], line=False)
    cv.add(cv.um(circles=[(*hd(-6.4, -1.6), 1.3)]) & bowl, [A[2]], line=False)                                                      # a dent
    # blood from under the brow, down the cheek
    cv.add(path(cv, [hd(6.2, -4.0), hd(6.8, -1.0), hd(7.6, 2.6), hd(7.2, 5.4)], 0.55, 0.35) & ~(bowl | cheek), f.pal('blood'), line=False, noise=0)

def leaf_sword(f, L=50, wide=3.2):
    """a broad leaf-bladed sword of bronze, a disc pommel, a crescent guard"""
    cv, wp = f.cv, f.wp; A = f.pal('armor')
    cv.add(cv.ulimb(wp(-8), wp(2), 1.4, 1.4), f.pal('leather'), round=2, bias=0.08, noise=0)
    cv.add(cv.um(circles=[(*wp(-9.6, 0), 2.7)]), A, round=2, bias=0.0, noise=0)
    cv.add(cv.um([spline([wp(1.4, -6.4), wp(4.4, -3.6), wp(4.6, 3.6), wp(1.4, 6.4), wp(3.0, 0)], 4)]), A, round=2, bias=-0.04, noise=0)
    m = cv.um([spline([wp(4.4, -wide * 0.7), wp(L * 0.35, -wide * 0.85), wp(L * 0.68, -wide * 1.3), wp(L * 0.9, -wide * 0.8), wp(L + 5, 0), wp(L * 0.9, wide * 0.8),
                       wp(L * 0.68, wide * 1.3), wp(L * 0.35, wide * 0.85), wp(4.4, wide * 0.7)], 5)])
    cv.add(m, A, round=4, contrast=1.3, bias=-0.02, frame=f.WF, noise=0.06, tex=lambda uu, vv: -0.08 * vv)
    cv.add(cv.um([[wp(6, -0.45), wp(L * 0.85, -0.3), wp(L * 0.85, 0.3), wp(6, 0.45)]]) & m, [A[7]], line=False)                    # the midrib
    cv.add(m & blotches(cv, f.g1, 3.0, 0.34, 77), VERDI, line=False, round=2, bias=-0.04, noise=0.1)
    cv.add(m & cv.um([[wp(L * 0.55, -9), wp(L + 6, -9), wp(L + 6, 9), wp(L * 0.55, 9)]]) & blotches(cv, f.g1, 1.6, 0.05, 81), f.pal('blood'), line=False, noise=0)
    f.points['tip'] = wp(L + 4, 0); f.reach = L + 5

def ancient_mark(f):
    """the knight's mark on his breast: a ring broken at the top, a falling point inside it, three short rays below; still faintly lit"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk
    c = tor(4.4 * bk, -TL + 12.6); r = 3.0
    ring = cv.um(circles=[(c[0], c[1], r)]) & ~cv.um(circles=[(c[0], c[1], r - 0.95)]) & ~cv.um([[(c[0] - 1.1, c[1] - 4), (c[0] + 1.1, c[1] - 4), (c[0] + 0.4, c[1]), (c[0] - 0.4, c[1])]])
    pt = cv.um([[(c[0] - 1.4, c[1] - 1.4), (c[0] + 1.4, c[1] - 1.4), (c[0], c[1] + 1.8)]])
    rays = path(cv, [(c[0] - 2.6, c[1] + 3.4), (c[0] - 3.6, c[1] + 5.2)], 0.45) | path(cv, [(c[0], c[1] + 3.6), (c[0], c[1] + 5.8)], 0.45) | path(cv, [(c[0] + 2.6, c[1] + 3.4), (c[0] + 3.6, c[1] + 5.2)], 0.45)
    m = (ring | pt | rays) & solid(cv)
    if f.P.get('dim', 0) > 0.5: cv.add(m, [f.pal('armor')[6]], line=False)
    else: cv.add(m, f.pal('glow'), line=False, emissive=True)

def patina_and_wounds(f):
    """verdigris in the bronze, dents, and blood: a wound under the near ribs, more down the thigh, a drip from the plate's edge"""
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk; A = f.pal('armor')
    vis = visible(cv, A)
    cv.add(vis & blotches(cv, f.hip, 4.2, 0.36, 13), VERDI, line=False, round=3, bias=-0.06, noise=0.12, cast=False)
    dents = vis & blotches(cv, f.neck, 1.8, 0.5, 7)
    cv.add(dents, [A[1]], line=False); cv.add(shift(dents, 1, 1) & vis & ~dents, [A[6]], line=False)
    S = solid(cv); Bl = f.pal('blood')
    w1 = cv.ulimb(tor(1.0 * bk, -11), tor(7.0 * bk, -15), 4.2, 3.0) & blotches(cv, f.hip, 1.6, -0.05, 91)
    w1 |= path(cv, [tor(4.6 * bk, -11), tor(5.4 * bk, -6), tor(4.8 * bk, -1.5), tor(5.6 * bk, 3)], 0.8, 0.5)
    ta = math.atan2(f.knF[1] - f.hpF[1], f.knF[0] - f.hpF[0])
    w2 = path(cv, [rot((3, -2), ta, f.hpF), rot((10, -1), ta, f.hpF), rot((16, -2.6), ta, f.hpF)], 1.3, 0.5) & blotches(cv, f.hpF, 1.4, -0.2, 93)
    cv.add((w1 | w2) & S, Bl, line=False, round=2, bias=-0.04, noise=0.12, nscale=1.5, cast=False)

def knight_cloak(f):
    """the faded saffron cloak, torn to rags"""
    cloak(f, pal='cloth', L=0.92, flow=0.4, teeth=15, seed=27, shreds=True)

_KZ = 1.03
_KS = stances.scaled(stances.SWORD, _KZ)
# at rest he is down on one knee, both hands on the hilt of the planted sword, the head hung
_KNEEL_REST = dict(hip=(-7, -26), lean=14, footF=(16, F), footB=(-25, -3), head=16, grip=(16, -40), wang=76, lead=-5.5, sway=0.3)
KNIGHT_POSES = dict(_KS,
    guard=_KNEEL_REST,
    kneel=dict(_KNEEL_REST, hip=(-7, -24), lean=26, head=30, grip=(17, -36), wang=70),
    hurt=dict(_KS['hurt'], head=20),
    down=dict(_KS['down'], dim=1))

def knight_builder(cv, spec, Pz, ph=0.0):
    f = figure(cv, spec, Pz, ph)
    if Pz.get('dim', 0) > 0.5:
        lights_out(cv); cv.glowa = 0
    return f

WOUNDED_KNIGHT = dict(stance='sword', poses=KNIGHT_POSES, builder=knight_builder, glowc=OLDGLOWC, glowhex='#64e0c4', bob=0.5,
    pal=P(armor=BRONZE, cloth=SAFFRON, trim=BRONZE, skin=SKINW, hair='hblack', steel=BRONZE, leather=ramp('#120b09', '#1f1410', '#311f17', '#452c1f', '#5b3c29', '#744e35'),
          suit=ramp('#0b0a0a', '#151312', '#201c1a', '#2c2724', '#39332e'), glove=BRONZE, blood=BLOOD, glow=OLDGLOW, eye='hbrown'),
    cape=(knight_cloak, {}), hair='bald', body=('plate', {}), flaps=P(pal='leather', L=1.15), tabard=(True, P(pal='cloth', L=0.9, marks=False)),
    weapon=(leaf_sword, {}), arms='plate', pauldron='lames', legs='greaves',
    face=P(eye='eye', skin='skin', brow='suit'), belt=P(pouch=False), mid=[ancient_mark, patina_and_wounds], headgear=[fin_helm], portrait=bust_keep,
    build=scaled_build(_KZ, bulk=1.06, shoulders=1.08, head=1.2),
    canvas=dict(W=540, H=390, ox=250, gy=335, k=1.38),
    bg=((30, 52, 50), (12, 20, 22)), edge=(214, 178, 104))

CAST = dict(highway_bandit=HIGHWAY_BANDIT, feral_wolf=FERAL_WOLF, fallen_adventurer=FALLEN_ADVENTURER, royal_inquisitor=ROYAL_INQUISITOR,
            royal_soldier=ROYAL_SOLDIER, veteran=VETERAN, wounded_knight=WOUNDED_KNIGHT)
