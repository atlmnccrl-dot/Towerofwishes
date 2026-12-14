# The old guard, redrawn in the forge from the author's pictures (art_source/ref_varric.png, ref_guardian.png and
# the cut-out sprites in assets/chars): the designs are theirs; only the drawing is new.
#   varric     (the Returner: a hooded knight in dark plate, a white fur mantle, a torn cloak that burns crimson at
#               its hem, the great sword Skybreaker. Red eyes, a gold blade)
#   varric_p2  (the same man, breaking: light splits his armour, the blade turns rose)
#   guardian   (the Ancient Guardian of the Drowned Ruins: a stone-plated machine that walks on its fists, a red
#               cross for an eye, a spine of burning vents, a broken halo of cyan stone)
# Everything faces right, like the heroes (the game mirrors enemies).
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances
from stances import F

def P(**kw): return kw

def _l(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])
def _d(a, b): return math.hypot(b[0] - a[0], b[1] - a[1])
def _it(cv, n=1): return max(1, int(round(n * getattr(cv, 'ps', 1.0))))

def path(cv, pts, r0, r1=None):
    """a line through pts, r0 thick at its start and r1 at its end (cracks, seams, cables)"""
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

# =====================================================================================
# Varric, the Returner
# =====================================================================================
V_PLATE = ramp('#0d0a16', '#161224', '#221b36', '#30274a', '#41355f', '#564878', '#72649a')            # dark violet plate
V_COAT = ramp('#0b0913', '#131020', '#1c172e', '#27203e', '#332a50', '#433864')                        # the long coat and tabard
V_TRIM = ramp('#3a1c14', '#6a3420', '#9c5630', '#c98048', '#eab070', '#ffdca0')                        # copper-gold edging
V_CLOAK = ramp('#0e0716', '#190b22', '#281033', '#3b1645', '#521d56', '#6e2766', '#93397a')            # a cloak the colour of wine at night
V_HEM = ramp('#4a0a26', '#7a1034', '#aa1844', '#d62a58', '#f25078', '#ff86a0')                         # ... and of fire at its hem
V_HOOD = ramp('#120a1e', '#1d1030', '#2c1746', '#40215e', '#562d76', '#703f90', '#8d58aa')
V_SCARF = ramp('#2a0818', '#4a0e26', '#721638', '#9c2048', '#c22e58', '#dc4c70')
V_BOOT = ramp('#1c0e12', '#32181a', '#4c2624', '#683830', '#864e40', '#a26a54')
V_VOID = [(9, 6, 14)] * 6                                                                               # no face: the dark under the hood
V_HILT = ramp('#1c0e10', '#34181a', '#522a22', '#74402c', '#98603c', '#bc8652')
V_BLADE = ramp('#a8743a', '#d8a85c', '#f4d68e', '#fff0c4', '#fffbe8', '#ffffff')                       # Skybreaker: pale gold, near white
V_BLADE2 = ramp('#7a2e86', '#b054b4', '#dc86d6', '#f4b4ea', '#ffdcf6', '#ffffff')                      # ... and rose, once he breaks
SPARK = ramp('#ffc850', '#fff0b0', '#ffffff')                                                           # the light that splits him

def torn_cloak(f, L=1.16, flow=1.0):
    """the kit's cloak, burning: crimson towards the hem, brightest at the tatters"""
    cv = f.cv; n0 = len(cv.parts)
    m = cloak(f, pal='cloth', L=L, flow=flow, teeth=13, seed=11)
    if f.P.get('dim', 0) > 0.5 or n0 >= len(cv.parts): return m
    CF = cv.parts[n0].get('frame'); N = cv.T(f.neck); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    d = np.hypot(xx - N[0], (yy - N[1]) * 1.15) / (cv.k * L) + 15 * vnoise(xx / (8 * cv.ps), yy / (8 * cv.ps), 5)
    inner = ndi.binary_erosion(m, iterations=1)
    for thr, bias in ((52, -0.2), (72, 0.02)):
        cv.add(inner & (d > thr), f.pal('hem'), line=False, cast=False, round=10, contrast=0.8, bias=bias, frame=CF, noise=0.16, nscale=6, dither=0.1,
               folds=[(math.pi / 2, 0.36, 0.17, f.ph), (math.pi / 2 + 0.25, 0.19, 0.10, 1.0 + f.ph * 0.7)])
    return m

def white_mantle(f):
    """a white fur mantle over both shoulders"""
    fur_mantle(f, 'fur', size=1.56, seed=5)

def returner_hood(f):
    """a deep peaked hood with nothing in it but two red eyes; a crimson scarf wound to the chin"""
    cv, hd, N = f.cv, f.hd, f.neck; Hd = f.pal('hood'); dim = f.P.get('dim', 0) > 0.5
    facem = cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.2, -0.8), hd(9.9, 1.5), hd(8.4, 2.7), hd(8.6, 4.5), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(ndi.binary_dilation(facem, iterations=1), [V_VOID[0]], line=False, cast=False)
    if not dim:
        E = f.pal('eye')
        cv.add(cv.um([[hd(4.0, -2.9), hd(7.0, -2.2), hd(7.0, -0.6), hd(4.2, -1.0)], [hd(8.2, -2.1), hd(9.7, -1.8), hd(9.6, -0.5), hd(8.2, -0.7)]]) & facem, E, line=False, emissive=True, noise=0)
    m = cv.um([spline([hd(10.4, -5.2), hd(8.6, -10.6), hd(3.6, -14.6), hd(-3.2, -16.8), hd(-9.4, -13), hd(-12.8, -4), (N[0] - 11.5, N[1] + 5), (N[0] - 1, N[1] + 7),
                       hd(3.2, 9.6), hd(1.6, 6.4), hd(0.6, 1), hd(2.6, -4.4), hd(6.4, -5.8)], 6)])
    cv.add(m, Hd, round=7, bias=-0.12, frame=f.HF, noise=0.08, folds=[(math.radians(60), 0.7, 0.12, 0.4)])
    cv.add(cv.um([spline([hd(10.4, -5.0), hd(8.2, -10.2), hd(5.6, -6.4), hd(2.2, -4.0), hd(0.4, 1.6), hd(1.6, 6.6), hd(2.6, 6.2), hd(1.8, 1.4), hd(3.4, -3.6), hd(6.6, -5.0)], 5)]) & m, dark(Hd), line=False, bias=-0.14, noise=0.04)
    scarf(f, 'scarf', big=1.34)
    # the scarf's fold up to the chin, and its loose end over the chest
    cv.add(cv.um([spline([(N[0] - 4, N[1] - 3), hd(1.6, 7.4), hd(7.4, 8.8), (N[0] + 10.5, N[1] - 1), (N[0] + 6, N[1] + 3), (N[0] - 3, N[1] + 2)], 5)]), f.pal('scarf'), round=4, bias=-0.04, noise=0.06,
           frame=cv.fr(N, 0), folds=[(math.radians(-20), 1.0, 0.12, 0.6)])

def fur_shoulder(f):
    """the mantle's fur lapping over the near pauldron"""
    cv = f.cv; s = f.shN
    o = spline([(s[0] - 9.5, s[1] + 0.5), (s[0] - 6.5, s[1] - 6.6), (s[0] + 0.5, s[1] - 8.4), (s[0] + 6.5, s[1] - 6.0), (s[0] + 8.4, s[1] - 1.6), (s[0] + 3.4, s[1] + 0.4), (s[0] - 3, s[1] + 2.2)], 5)
    cv.add(cv.um([jag(o, 3.2, 8)]), f.pal('fur'), round=5, contrast=1.0, bias=-0.14, noise=0.22, nscale=2.2, seed=12, frame=cv.fr(s, 0), dither=0.08)

def _gather(Pz):
    """how far a cast has gathered: 0 (not casting) to 1 (the last, brightest frame)"""
    return 0.0 if not Pz.get('gather') else max(0.25, min(1.0, (Pz.get('glow', 200) - 130) / 105.0))

def skybreaker(f, L=86, p2=False):
    """the great sword: a ring of sun rays for a guard, thorns down the root of a broad pale blade. Its edges are
    light; swung or raised, the whole blade is"""
    cv, wp, wa = f.cv, f.wp, f.wa; dim = f.P.get('dim', 0) > 0.5; g = _gather(f.P); hot = bool(f.P.get('smear')) or g > 0.6
    Hl, T, B, GL = f.pal('hilt'), f.pal('sun'), f.pal('blade'), f.pal('glow')
    cv.add(cv.ulimb(wp(-11), wp(5), 1.7, 1.7), Hl, round=2, bias=0.0, noise=0)
    for x0 in (-7.5, -3.5, 0.5): cv.add(cv.ulimb(wp(x0), wp(x0 + 1.1), 2.1, 2.1), T[:4], round=1, bias=0.0, noise=0)
    cv.add(cv.um([[wp(-17.5, 0), wp(-14.4, -1.5), wp(-13.4, -4.4), wp(-12.2, -1.5), wp(-10, 0), wp(-12.2, 1.5), wp(-13.4, 4.4), wp(-14.4, 1.5)]]), T[:5], round=2, bias=0.0, noise=0)   # a cross for a pommel
    c = wp(13.5, 0)
    rays = []
    for (a, r1, hw) in [(90, 19, 2.0), (-90, 19, 2.0), (45, 14, 1.7), (-45, 14, 1.7), (135, 14, 1.7), (-135, 14, 1.7), (180, 11, 1.5)]:
        a = wa + math.radians(a); rays.append([rot((7.0, -hw), a, c), rot((r1, 0), a, c), rot((7.0, hw), a, c)])
        if r1 > 15: rays.append([rot((r1 - 5.4, -3.0), a, c), rot((r1 - 4.2, -3.0), a, c), rot((r1 - 4.2, 3.0), a, c), rot((r1 - 5.4, 3.0), a, c)])     # the long rays end in small crosses
    blade = cv.um([spline([wp(19, -6.2), wp(32, -6.6), wp(L * 0.7, -5.2), wp(L * 0.92, -3.4), wp(L + 8, 0), wp(L * 0.92, 3.4), wp(L * 0.7, 5.2), wp(32, 6.6), wp(19, 6.2)], 5)])
    blade |= cv.um([[wp(17, -4.2), wp(24, -6.2), wp(24, 6.2), wp(17, 4.2)]])
    for (x0, ln, s, bk_) in [(25, 7.4, -1, 2.0), (33, 5.2, -1, 1.2), (43, 3.6, -1, 2.4), (27, 5.6, 1, 1.4), (36, 7.0, 1, 2.2), (47, 3.2, 1, 1.6), (58, 2.6, -1, 1.8)]:    # thorns, no two alike
        y0 = 5.6 if x0 < 50 else 5.0
        blade |= cv.um([[wp(x0 - 2.6, y0 * s), wp(x0 + bk_, (y0 + ln) * s), wp(x0 + 3.0, y0 * s)]])
    cv.add(blade, B, round=5, contrast=1.2, bias=(0.04 if hot else -0.08) if not dim else -0.42, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.04 * vv)
    cv.add(cv.um([[wp(24, -1.5), wp(L * 0.84, -0.5), wp(L * 0.84, 0.5), wp(24, 1.5)]]) & blade, [B[1] if not dim else B[0]], line=False)                 # the fuller
    if not dim:
        core = ndi.binary_erosion(blade, iterations=_it(cv, 1.4 if hot else 1.0))
        if g > 0: core = core & cv.um([[wp(19 + (L - 10) * min(1.0, g * 1.25), -14), wp(L + 10, -14), wp(L + 10, 14), wp(19 + (L - 10) * min(1.0, g * 1.25), 14)]])   # the light climbs from the guard to the point
        cv.add(blade & ~core, GL, line=False, emissive=True, round=3, bias=0.12, noise=0)
        if hot: cv.add(cv.um([[wp(24, -1.0), wp(L + 3, -0.5), wp(L + 3, 0.5), wp(24, 1.0)]]) & blade, [(255, 255, 255)], line=False, emissive=True)
        if p2:                                                                                              # the same breaking light, in the blade
            cr = np.zeros((cv.H, cv.W), bool)
            for pts in ([(26, -2.6), (31, 0.6), (35, -1.6), (40, 1.8)], [(46, 2.2), (51, -0.8), (55, 1.4)], [(61, -1.6), (66, 0.8), (70, -0.6), (75, 1.0)], [(31, 0.6), (33, 3.6)], [(51, -0.8), (53, -3.2)]):
                cr |= path(cv, [wp(*q) for q in pts], 0.62, 0.42)
            cv.add(cr & ndi.binary_erosion(blade, iterations=1), SPARK, line=False, emissive=True, noise=0, bias=0.2)
        if g > 0:
            rs = np.random.RandomState(7)
            cs = [(*wp(22 + rs.rand() * (L - 16), (1 if i % 2 else -1) * (8 + rs.rand() * 9) + 2 * f.sn(i)), 0.9 if i % 3 else 0.6) for i in range(int(3 + 9 * g))]
            cv.add(cv.um(circles=cs), GL, line=False, emissive=True, cast=False, noise=0)
            if g > 0.8:
                t = wp(L + 7, 0)
                cv.add(cv.um([[(t[0] - 13, t[1]), (t[0], t[1] - 1.8), (t[0] + 13, t[1]), (t[0], t[1] + 1.8)], [(t[0], t[1] - 16), (t[0] + 1.8, t[1]), (t[0], t[1] + 16), (t[0] - 1.8, t[1])]]),
                       GL, line=False, emissive=True, cast=False)
    ring = (cv.um(circles=[(*c, 8.2)]) & ~cv.um(circles=[(*c, 5.6)])) | cv.um(rays)
    spokes = cv.um([[rot((-5.8, -0.6), wa + a, c), rot((5.8, -0.6), wa + a, c), rot((5.8, 0.6), wa + a, c), rot((-5.8, 0.6), wa + a, c)] for a in (math.pi / 4, -math.pi / 4)])
    cv.add(ring | spokes, T, round=3, contrast=1.2, bias=0.0 if not dim else -0.2, noise=0.04)
    gem = cv.um(circles=[(*c, 2.5)])
    if dim: cv.add(gem, [T[1]], line=False)
    else: cv.add(gem, GL, line=False, emissive=True)
    f.points['tip'] = wp(L + 7, 0); f.reach = L + 8

def breaking_light(f):
    """the second phase: light splits the plate from the collar to the shin, and gathers in a coil on the tabard"""
    if f.P.get('dim', 0) > 0.5: return
    cv, tor, TL, bk = f.cv, f.tor, f.TL, f.bk; k = 1.0 + 0.16 * f.sn(0.7) + (0.25 if f.P.get('glow', 115) >= 150 else 0.0)
    body = solid(cv)
    m = np.zeros((cv.H, cv.W), bool)
    def bolt(pts, r0=0.9, r1=0.5):
        nonlocal m; m |= path(cv, pts, r0 * k, r1 * k)
    # the chest: a bolt from the collar, a crossed mark over the heart
    bolt([tor(7.6 * bk, -TL + 3), tor(4.2 * bk, -TL + 7), tor(6.6 * bk, -TL + 10), tor(2.6 * bk, -TL + 14.5), tor(4.6 * bk, -TL + 18)], 1.0, 0.6)
    bolt([tor(-1.6 * bk, -TL + 12), tor(2.6 * bk, -TL + 14.5), tor(7.4 * bk, -TL + 13)], 0.7, 0.45)
    bolt([tor(0.6 * bk, -TL + 20), tor(4.6 * bk, -TL + 18), tor(7.6 * bk, -TL + 21.5)], 0.7, 0.45)
    bolt([tor(4.6 * bk, -TL + 18), tor(3.2 * bk, -8), tor(5.6 * bk, -5)], 0.7, 0.5)
    # the tabard (it hangs with the kit's own sway): an X, and under it a coil
    f0, f1 = tor(0.5, -2.6), tor(8 * bk, -2.4); w = f.w
    mid = ((f0[0] + f1[0]) / 2 + 2 + w * 4 + 1.2 * f.sn(1.2), f1[1] + 30 * 1.5)
    pa = math.atan2(mid[1] - f0[1], mid[0] - f0[0]) - math.pi / 2
    def tb(x, y): return rot((x + 4.6 * bk, y), pa, f0)
    bolt([tb(-4.4, 5), tb(0, 10), tb(4.6, 16)], 0.9, 0.55); bolt([tb(4.4, 6), tb(0, 10), tb(-4.4, 15.5)], 0.9, 0.55)
    bolt([tb(5.4, 10.5), tb(9.5, 11.5)], 0.6, 0.4)
    bolt([tb(3.6, 24), tb(-1.4, 22.6), tb(-4.6, 25.6), tb(-3.2, 29.6), tb(1.6, 30.2), tb(5.0, 27.6), tb(8.6, 28.6)], 1.0, 0.6)
    # the forward thigh and shin
    ta = _ang(f.hpF, f.knF); sa = _ang(f.knF, f.ftF)
    bolt([rot((7, -2.6), ta, f.hpF), rot((12, 1.0), ta, f.hpF), rot((17, -1.6), ta, f.hpF), rot((2, 1.6), sa, f.knF), rot((7, -1.2), sa, f.knF), rot((13, 1.0), sa, f.knF)], 0.85, 0.5)
    bolt([rot((7, -1.2), sa, f.knF), rot((9.6, -3.4), sa, f.knF)], 0.5, 0.35)
    m &= body
    cv.add(m, [SPARK[0]], line=False, emissive=True, cast=False)
    cv.add(ndi.binary_erosion(m, iterations=1) | (m & ndi.binary_erosion(ndi.binary_dilation(m, iterations=1), iterations=_it(cv))), [SPARK[2]], line=False, emissive=True, cast=False)

def arm_light(f):
    """... and the sword arm"""
    if f.P.get('dim', 0) > 0.5: return
    cv = f.cv; fa = _ang(f.elN, f.g1)
    m = path(cv, [rot((-2, -1.6), fa, f.elN), rot((3, 1.2), fa, f.elN), rot((7, -1.4), fa, f.elN), rot((11, 0.8), fa, f.elN)], 0.7, 0.45) & solid(cv)
    cv.add(m, [SPARK[0]], line=False, emissive=True, cast=False)
    cv.add(ndi.binary_erosion(m, iterations=1), [SPARK[2]], line=False, emissive=True, cast=False)

def returner_knight(cv, spec, Pz, ph):
    """the kit's figure, larger (every part and its shading with it); fallen, his lights are out"""
    cv.ps = cv.k / 1.38
    f = figure(cv, spec, Pz, ph)
    if Pz.get('dim', 0) > 0.5:
        for p in cv.parts:
            if not p.get('emissive'): p['ramp'] = dark(p['ramp'], len(p['ramp']), 0.74)
    return f

def returner_portrait(spec, k, W, H):
    """head and shoulders, without the sword"""
    kk = k * 0.86; sp = dict(spec, weapon=None)
    Pz = dict(hip=(0, -46), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, -22), wang=90, lead=None, off=(4, -20), sway=0.25, bust=1, glow=140)
    cv = Cv(W, H); cv.frame(W * 0.45, H * 0.70 - (-46 - spec['build']['torso']) * kk, kk)
    f = returner_knight(cv, sp, Pz, 0.9)
    return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])

VS_ = 1.12
_VH = stances.scaled(stances.HEAVY, VS_)
VARRIC_POSES = dict(_VH,
    guard=dict(hip=(0, -48), lean=3, footF=(19, F), footB=(-20, F), head=0, grip=(13, -49.5), wang=31, lead=None, off=(-7, -40), sway=0.0),   # as the author drew him: the point resting on the stones
    cast=dict(_VH['cast'], gather=1),
    kneel=dict(hip=(-7, -27), lean=24, footF=(18, F), footB=(-27, -3), head=24, grip=(13, -34), wang=84, lead=-6, sway=0.3),                   # on one knee, both hands on the planted sword
    down=dict(_VH['down'], dim=1),
    smear_swing=(-170, -64, 0.8), smear_hit=(-105, 30, 1.1))

VARRIC = dict(stance='heavy', poses=VARRIC_POSES, builder=returner_knight, glow='glowgold', bob=0.6, portrait=returner_portrait,
    canvas=dict(W=860, H=540, ox=380, gy=470, k=1.84), body_box=dict(top=212, w=120, cx=4, cy=104),
    pal=P(armor=V_PLATE, cloth=V_CLOAK, hem=V_HEM, coat=V_COAT, trim=V_TRIM, skin=V_VOID, hair=V_VOID, steel='steel', leather='leather', suit='suit', fur='fur',
          hood=V_HOOD, scarf=V_SCARF, hilt=V_HILT, sun=R['gold'], blade=V_BLADE, eye='glowred', glow='glowgold'),
    cape=(torn_cloak, {}), hair='bald', body=('plate', {}), flaps=P(pal='coat', L=2.0), tail=(True, P(pal='coat', L=1.45)), tabard=(True, P(pal='coat', L=1.5)),
    weapon=(skybreaker, {}), weapon_front=True, collar=(white_mantle, {}), arms='plate', pauldron='lames', legs='greaves',
    face=P(skin='skin', shadow=True), headgear=[returner_hood], front=[fur_shoulder],
    build=P(torso=31.4, thigh=25.8, shin=25.8, uarm=16.2, farm=15.1, bulk=1.22, shoulders=1.3, head=1.15),
    bg=((70, 30, 70), (24, 12, 34)), edge=(255, 196, 110))

V_TRIM2 = ramp('#3a0c18', '#6a1426', '#9c2036', '#cc3448', '#ee5e66', '#ffa090')                       # the edging, gone red
V_CLOAK2 = ramp('#120614', '#200a20', '#34102e', '#4c163e', '#681c4e', '#88265e', '#aa3a70')
V_HEM2 = ramp('#6a0c30', '#9c1240', '#cc1e54', '#f2386c', '#ff6a90', '#ffa4b8')

VARRIC_P2 = dict(VARRIC, glow='glowred',
    pal=dict(VARRIC['pal'], trim=V_TRIM2, cloth=V_CLOAK2, hem=V_HEM2, blade=V_BLADE2, sun=V_TRIM2, eye=[(255, 150, 190), (255, 225, 235), (255, 255, 255)], glow='glowred'),
    weapon=(skybreaker, P(p2=True)), mid=[breaking_light], front=[fur_shoulder, arm_light],
    bg=((96, 22, 60), (30, 10, 30)), edge=(255, 120, 160))

def grave_iron(f, L=84):
    """the plain iron greatsword he carries when Skybreaker is in someone else's hands: dark, notched, no light"""
    w_sword(f, L=L, wide=4.6, guard=9.0, blade='steel')

VARRIC_IRON = dict(VARRIC, glow='glowred', weapon=(grave_iron, {}),
    pal=dict(VARRIC['pal'], glow='glowred'), bg=((54, 26, 60), (20, 10, 30)), edge=(210, 200, 230))

CAST = dict(varric=VARRIC, varric_p2=VARRIC_P2, varric_iron=VARRIC_IRON)
