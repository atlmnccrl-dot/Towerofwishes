# The Starless Steppe's foes: the army that marches forever, and what marches with it.
#   dust_rider (a lancer half made of blowing dust) · banner_ghoul (a soldier shrouded in its colours)
#   war_drum (a field drum that walks and beats itself) · the_standard (a war banner that fights)
#   iron_horse (a riderless armoured charger) · roderic (Marshal Roderic, the Last March)
# Gold light: the rider, the drum, the horse. Crimson light: the ghoul, the standard, the marshal.
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw
F = stances.F

# ---- the colours of the march ------------------------------------------------------------------------
PALEDUST = ramp('#3a2c2a', '#5a4638', '#7e6448', '#a2855c', '#c2a676', '#dcc696', '#f2e4be')     # dust, dry bone-sand
DUSTDARK = ramp('#1e1618', '#33262a', '#4c3a36', '#685244', '#866c54', '#a48a68')                # dust in shadow
NIGHTLAC = ramp('#0c0d1c', '#14172c', '#1e2340', '#2b3358', '#3c4772', '#55628e', '#7a88ac')     # night-blue lacquer and felt
WORNGOLD = ramp('#2e1c0c', '#523414', '#7c521c', '#a87828', '#cea042', '#eac66e', '#fbe8a6')     # worn gold
OLDIRON = ramp('#0c0b12', '#15141e', '#21202e', '#302f40', '#434356', '#5c5d72', '#80829a', '#aeb1c4')   # campaign iron
HIDE = ramp('#463830', '#6a5644', '#90785c', '#b49a78', '#d4be98', '#ece0bc', '#fff6dc')         # a drumhead
RUSTRED = ramp('#1e080c', '#380e14', '#5a161c', '#802226', '#a63630', '#c85640', '#e6845e')      # cords, plumes, old lacquer
BANNER = ramp('#1c060e', '#340a16', '#541022', '#781830', '#9e2440', '#c23a54', '#e0627a')       # the regiment's crimson
BANNERDK = ramp('#12040a', '#22060e', '#380a16', '#521020', '#70182c', '#8e263c')                # its shadowed side
BONE = ramp('#2e2836', '#4c4452', '#706672', '#968c92', '#bcb4b0', '#dcd6cc', '#f4f0e4')         # skulls, teeth, claws
GHOUL = ramp('#17131f', '#262033', '#383148', '#4e4760', '#68627c', '#888398', '#aeaab8')        # dead grey skin
ROPE = ramp('#3a2a22', '#5c4434', '#806248', '#a6845e', '#c8a87a', '#e4cc9c')
BLACKCOAT = ramp('#07060c', '#0e0c16', '#171422', '#221e30', '#2f2a40', '#403a54', '#585270')    # a black charger
HOOF = [(16, 11, 22), (30, 22, 36), (52, 40, 54), (78, 62, 74)]
GOLDL, REDL = R['glowgold'], R['glowred']

class _Body:
    """what a custom builder hands back: the named points of the frame"""
    def __init__(s): s.points = {}

def _rp(spec, name, far=False):
    r = spec['pal'][name]; r = R[r] if isinstance(r, str) else r
    return dark(r) if far else r

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _dim(r, f=0.6): return [tuple(int(c * f) for c in t) for t in r]
def _hot(G): return [tuple(int(c * 0.55) for c in G[0])] + list(G) + [(255, 255, 255)]

def ell(c, rx, ry, a=0.0, n=20, t0=0.0, t1=2 * math.pi):
    """the points of an ellipse (or an arc of one) about c, turned by a"""
    return [rot((math.cos(t0 + (t1 - t0) * i / n) * rx, math.sin(t0 + (t1 - t0) * i / n) * ry), a, c) for i in range(n + (0 if t1 - t0 >= 2 * math.pi - 1e-6 else 1))]

def arc_band(c, rx, ry, a, t0, t1, th, n=14):
    """a band along an arc of an ellipse, th thick (inward)"""
    o = ell(c, rx, ry, a, n, t0, t1); i = ell(c, max(0.2, rx - th), max(0.2, ry - th), a, n, t0, t1)
    return o + i[::-1]

def arc_smear(cv, c, r, sm, G, wid=0.36):
    """a swing's trail about any centre: from angle sm[0] to sm[1] (degrees), thin where it began"""
    a0, a1, k = math.radians(sm[0]), math.radians(sm[1]), sm[2]; n = 18; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r)); inner.append((c[0] + math.cos(a) * (r - r * wid * th), c[1] + math.sin(a) * (r - r * wid * th)))
    cv.add(cv.um([outer + inner[::-1]]), _hot(G), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(c, 0), dither=0.2, cast=False)

def ring(cv, c, rx, ry, th, a, G, clip=None):
    """a ring of light (a shockwave seen edge-on when rx is small)"""
    m = cv.um([ell(c, rx, ry, a)]) & ~cv.um([ell(c, max(0.1, rx - th), max(0.1, ry - th * 1.4), a)])
    if clip is not None: m = m & clip
    cv.add(m, G, line=False, emissive=True, cast=False)
    return m

def puff(cv, c, r, rmp, seed=1, squash=0.72, bias=-0.04, n=5):
    """a billow of dust: a clump of rounds"""
    rs = np.random.RandomState(seed); cs = [(c[0], c[1], r * 0.72)]
    for i in range(n):
        a = math.pi + (i + 0.5) * math.pi / n + 0.3 * (rs.rand() - 0.5); rr = r * (0.42 + 0.3 * rs.rand()); d = r * (0.62 + 0.2 * rs.rand())
        cs.append((c[0] + math.cos(a) * d, c[1] + math.sin(a) * d * squash, rr))
    cs = [(x, min(y, -rr * 0.55), rr) for (x, y, rr) in cs]
    return cv.add(cv.um(circles=cs), rmp, round=5, contrast=0.8, bias=bias, noise=0.16, nscale=3.4, seed=seed, dither=0.08)

def motes(cv, pts, G, r=0.9):
    cv.add(cv.um(circles=[(x, y, r) for (x, y) in pts]), G, line=False, emissive=True, cast=False)

def portrait_of(builder, pose, focus, zoom=1.0, at=(0.47, 0.5), ph=0.9, glow=140):
    """a portrait for a body that is not the kit's figure: the same parts drawn larger about a point of the pose"""
    def fn(spec, k, W, H):
        kk = k * zoom; cv = Cv(W, H); cv.ps = k / 1.38
        cv.frame(W * at[0] - focus[0] * kk, H * at[1] - focus[1] * kk, kk)
        f = builder(cv, spec, dict(pose, glow=glow, bust=1), ph)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points.get('eye', focus))
    return fn

# =====================================================================================
# War Drum: a regimental field drum on two stubby legs; its sticks beat by themselves
# =====================================================================================
def _stick(cv, o, a, L, wood, pad, band, G, far=False, lit=True):
    q = lambda x, y=0: rot((x, y), a, o)
    cv.add(cv.ulimb(q(-3), q(L), 1.25, 1.1), dark(wood) if far else wood, round=2, bias=0.14, noise=0, linec=(14, 9, 22))
    cv.add(cv.ulimb(q(L - 2.2), q(L - 0.4), 1.9, 1.9), dark(band, 7) if far else band, round=2, bias=0.0, noise=0)
    cv.add(cv.um(circles=[(*q(L + 3.2), 3.9)]), dark(pad, 7) if far else pad, round=3, bias=-0.02, noise=0.1, nscale=2)
    if lit:                                                     # the light that holds it up
        cv.add(cv.um(circles=[(*q(-4.6), 1.7)]), G, line=False, emissive=True, cast=False)
        cv.add(cv.um(circles=[(*q(-8.6, 1.0), 0.9), (*q(-11.6, -1.2), 0.7)]), G, line=False, emissive=True, cast=False)
    return q(L + 3.2)

def war_drum(cv, spec, P, ph=0.0):
    b = _Body(); sn = lambda o=0.0: math.sin(ph + o)
    D = P['hip']; a = math.radians(P.get('lean', -10)); w = P.get('sway', 0.0); dead = P.get('dead', 0) > 0.5
    glow = P.get('glow', 115); beat = P.get('beat', 0) > 0.5
    SH, GD, HD, IR, RD, RP, WD = NIGHTLAC, WORNGOLD, HIDE, OLDIRON, RUSTRED, ROPE, R['wood']
    G = GOLDL
    def dp(x, y): return rot((x, y), a, D)
    DF = cv.fr(D, a)

    def leg(hp, an, far):
        C = dark(IR, 8, 0.8) if far else IR
        kn = ik(hp, an, 12.5, 12.5, -1); kn = (kn[0], min(kn[1], -5))
        cv.add(cv.ulimb(hp, kn, 6.0, 5.2), C, round=4, bias=-0.02, noise=0.05)
        cv.add(cv.ulimb(kn, an, 5.2, 4.3), C, round=4, bias=-0.06, noise=0.05)
        cv.add(cv.um(circles=[(kn[0] + 0.8, kn[1], 4.6)]), dark(GD, 7, 0.8) if far else GD, round=3, bias=-0.06, noise=0.04)
        ft = cv.um([spline([(an[0] - 4.6, an[1] - 3.2), (an[0] + 3.6, an[1] - 3.8), (an[0] + 8.4, an[1] - 0.6), (an[0] + 13.5, an[1] + 2.2), (an[0] + 14.5, an[1] + 4), (an[0] - 5.4, an[1] + 4), (an[0] - 6, an[1] + 0.6)], 5)])
        cv.add(ft, C, round=3, bias=-0.1)
        if not far: cv.add(band(ft, 0, 1, 2) & ft, GD, line=False, bias=-0.14, noise=0.04)

    hF, hB = dp(9, 21), dp(-9, 20)
    # the standard pole on its back: a horsehair tuft
    p0, p1 = dp(-17, -22), (dp(-23, -47) if not dead else dp(-46, -32))
    cv.add(cv.ulimb(p0, p1, 1.2, 1.1), WD, round=2, bias=0.14, noise=0, linec=(14, 9, 22))
    droop = 1.0 if dead else 0.0
    for i, (ln, o, wd, bi) in enumerate([(15, 1.3, 2.6, -0.14), (19, 0.0, 3.4, -0.04)]):
        cs = [p1, (p1[0] - 5 - i * 1.5 + w * 3, p1[1] + ln * 0.45 + 1.0 * sn(o)), (p1[0] - 8 - i * 2 + w * 6 + 1.6 * sn(o + 1), min(-1.5, p1[1] + ln + droop * 4))]
        cv.add(cv.um([ribbon(cs, [1.6, wd, 0.4])]), RD, round=3, bias=bi, noise=0.14, nscale=2.4, folds=[(math.radians(80), 0.9, 0.12, i * 2.0)])
    cv.add(cv.um(circles=[(p1[0], p1[1] - 1.4, 2.3)]), GD, round=2, bias=0.0, noise=0)
    leg(hB, P['footB'], True)
    far_tip = None
    # the far stick (behind the drum's head when it crosses it)
    st2 = math.radians(P.get('st2', 165)); wa = math.radians(P.get('wang', 135)); g1, g2 = P['grip'], P['off']
    tap = 0.0 if (dead or P.get('still', 0) > 0.5) else 1.0
    wa += math.radians(7 * sn(0.0)) * tap; st2 += math.radians(7 * sn(math.pi)) * tap
    if beat and glow >= 190:                                      # the roll: the sticks strike by turns
        hc = dp(30, 0)
        if glow < 220: wa = math.atan2(hc[1] - 3 - g1[1], hc[0] - g1[0]) + 0.04; st2 -= 0.5
        else: st2 = math.atan2(hc[1] + 3 - g2[1], hc[0] - g2[0]) - 0.04; wa -= 0.5
    _stick(cv, g2, st2, 25, WD, PALEDUST, RD, G, far=True, lit=not dead)
    # the shell
    shell = cv.um([spline([dp(-24, -21), dp(-12, -25.6), dp(4, -27), dp(18, -25.4), dp(25, -22), dp(27, 0), dp(25, 22), dp(18, 25.4), dp(4, 27), dp(-12, 25.6), dp(-24, 21), dp(-27.5, 0)], 7)])
    cv.add(shell, SH, round=14, contrast=1.1, bias=-0.1, frame=DF, noise=0.08, nscale=5, folds=[(math.pi / 2, 0.55, 0.05, 0.0)])
    # rope tension: a zigzag between the hoops
    zz = []
    for i in range(6):
        y0 = -24 + i * 9.6; x0, x1 = -17.5, 14.5
        zz.append([dp(x0, y0), dp(x0, y0 + 1.3), dp(x1, y0 + 6.1), dp(x1, y0 + 4.8)])
        zz.append([dp(x1, y0 + 4.8), dp(x1, y0 + 6.1), dp(x0, y0 + 10.9), dp(x0, y0 + 9.6)])
    cv.add(cv.um(zz) & shell, [RP[2], RP[3], RP[4]], line=False, round=3, bias=-0.06, noise=0.06, frame=DF, cast=False)
    for i in range(5):                                            # the leather ears that pull the ropes tight
        c = dp(-1.5 + 0.0, -19.2 + i * 9.6)
        cv.add(cv.um([[dp(-4.5, -20.6 + i * 9.6), dp(1.5, -20.6 + i * 9.6), dp(1.5, -16.6 + i * 9.6), dp(-4.5, -16.6 + i * 9.6)]]) & shell, [RD[2], RD[3], RD[4]], line=False, bias=0.0, noise=0.05, cast=False)
    for (cx, th) in ((-17.5, 3.4), (17.0, 3.4)):                  # the hoops
        hoop = cv.um([arc_band(dp(cx + 4.5, 0), 7.5, 27.6, a, math.pi / 2, 3 * math.pi / 2, th)]) & shell
        cv.add(hoop, GD, line=False, round=2, bias=-0.1, noise=0.06, frame=DF)
    head_c = dp(24.5, 0)
    head = cv.um([ell(head_c, 9.6, 23.6, a)])
    rim = cv.um([ell(head_c, 11.2, 25.4, a)])
    cv.add(rim, GD, round=3, bias=-0.08, noise=0.05, frame=DF)
    cv.add(head, HD if not dead else dark(HD, 7, 0.78), round=6, contrast=0.8, bias=0.0, frame=DF, noise=0.06)
    cv.add(cv.um(circles=[(*rot((math.cos(t) * 10.4, math.sin(t) * 24.5), a, head_c), 0.95) for t in [math.pi / 2 + i * math.pi / 8 for i in range(1, 8)]]) & rim, [GD[6]], line=False, cast=False)   # tacks
    # the painted eye on the head: the regiment's sun, and it sees
    sun_o = cv.um([ell(head_c, 5.4, 13.4, a)]); sun_i = cv.um([ell(head_c, 3.5, 9.4, a)]); pupil = cv.um([ell(head_c, 1.1, 6.4, a)])
    rays = []
    for i in range(8):
        t = i * math.pi / 4 + math.pi / 8
        rays.append([rot((math.cos(t - 0.22) * 6.2, math.sin(t - 0.22) * 15.2), a, head_c), rot((math.cos(t) * 8.6, math.sin(t) * 21.4), a, head_c), rot((math.cos(t + 0.22) * 6.2, math.sin(t + 0.22) * 15.2), a, head_c)])
    sigil = ((sun_o & ~sun_i) | pupil | cv.um(rays)) & head
    if dead:
        cv.add(sigil, [GD[2], GD[3]], line=False, bias=0.0, noise=0.05)
        tear = [rot(q, a, head_c) for q in [(-1.5, -17), (1.6, -9), (-0.6, -3), (2.6, 4), (0.2, 12), (2.2, 19), (-1.2, 12), (-2.6, 4), (-2.0, -3), (-3.0, -9)]]
        cv.add(cv.um([tear]) & head, [(14, 9, 22)], line=False)
    else:
        cv.add(sigil, G, line=False, emissive=True)
    # the ring on its flank, and the cords
    rc = dp(-3, 6)
    cv.add(cv.um(circles=[(rc[0], rc[1], 2.4)]), GD, round=2, bias=0.02, noise=0)
    rg = (rc[0] - w * 1.2, rc[1] + 5.2)
    cv.add(cv.um(circles=[(rg[0], rg[1], 4.4)]) & ~cv.um(circles=[(rg[0], rg[1], 2.7)]), IR[3:], round=2, bias=0.0, noise=0)
    for i, (x0, ln, o) in enumerate([(-19, 17, 0.5), (-14.5, 13, 1.7)]):
        k0 = dp(x0, 24.5)
        cs = [k0, (k0[0] - 1 + w * 2, k0[1] + ln * 0.5), (k0[0] - 2 + w * 4 + 1.2 * sn(o), min(-1.5, k0[1] + ln))]
        cv.add(cv.um([ribbon(cs, [1.0, 1.0, 1.0])]), RD, round=1, bias=0.04, noise=0)
        e = cs[-1]
        cv.add(cv.um([[(e[0] - 1.8, e[1] - 1), (e[0] + 1.8, e[1] - 1), (e[0] + 2.4 + w, min(-0.5, e[1] + 5.4)), (e[0] - 2.4 + w, min(-0.5, e[1] + 5.4))]]), RD, round=2, bias=-0.08, noise=0.1, nscale=2)
    leg(hF, P['footF'], False)
    cv.add(cv.um([spline([dp(3, 19), dp(15, 18.4), dp(16.4, 25.5), dp(9, 28.6), dp(2, 26)], 5)]), IR, round=4, bias=0.02, noise=0.05)      # the hip plate
    cv.add(cv.um(circles=[(*dp(9, 23), 1.6)]), GD, line=False, bias=0.1, noise=0)
    # the beat: rings of light off the head
    if not dead and (P.get('ringk', 0) > 0.05 or (beat and glow >= 190)):
        g = P.get('ringk', 0) if not beat else (0.7 if glow < 220 else 1.0)
        for j, (dx, s, th) in enumerate([(16, 0.62, 1.8), (28, 0.9, 1.5), (41, 1.16, 1.2)][:2 + (1 if g > 0.8 else 0)]):
            c = dp(24.5 + dx * (0.55 + 0.45 * g), 0)
            ring(cv, c, 5.5 * s * (0.6 + 0.4 * g), 30 * s * (0.6 + 0.4 * g), th, a, G, clip=~head)
    tip = _stick(cv, g1, wa, 25, WD, PALEDUST, RD, G, lit=not dead)
    if P.get('smear'): arc_smear(cv, g1, 31.5, P['smear'], G, wid=0.3)
    if P.get('quick', 0) > 0.5 and glow >= 190:                   # sparks thrown off the roll
        motes(cv, [dp(40 + 9 * i + 3 * sn(i), -26 + 13 * i - 40 * (i % 2) + 2 * sn(i * 2.0)) for i in range(4)], G, 1.1)
    cv.glowc = GLOWC['glowgold']; cv.glowa = 0 if dead else glow
    b.points = dict(tip=tip, hand=g1, head=dp(0, -27), chest=D, eye=head_c)
    return b

def _dr(hip=(0, -48), lean=-10, footF=(15, F), footB=(-15, F), grip=(52, -80), wang=132, off=(57, -60), st2=168, sway=0.0, **kw):
    d = dict(hip=hip, lean=lean, footF=footF, footB=footB, grip=grip, wang=wang, off=off, st2=st2, sway=sway, ringk=0.0, beat=0, dead=0, still=0); d.update(kw); return d

DRUM_POSES = dict(
    guard=_dr(),
    wind=_dr(hip=(-4, -49), lean=-22, footF=(13, F), footB=(-17, F), grip=(56, -80), wang=252, off=(56, -62), st2=176, sway=0.7, still=1),
    swing=_dr(hip=(2, -48), lean=-12, footF=(17, F), footB=(-15, F), grip=(56, -80), wang=196, off=(58, -62), st2=180, sway=-0.4, still=1),
    hit=_dr(hip=(7, -46), lean=-2, footF=(22, F), footB=(-15, F), grip=(57, -76), wang=146, off=(62, -70), st2=214, sway=-1.0, ringk=0.75, still=1),
    back=_dr(hip=(3, -47), lean=-6, footF=(18, F), footB=(-15, F), grip=(55, -80), wang=140, off=(60, -66), st2=190, sway=-0.3, still=1),
    cast=_dr(hip=(-2, -50), lean=-17, footF=(14, F), footB=(-16, F), grip=(58, -86), wang=238, off=(64, -70), st2=226, sway=0.5, beat=1, quick=1, still=1),
    hurt=_dr(hip=(-10, -47), lean=-30, footF=(14, -9), footB=(-22, F), grip=(44, -100), wang=40, off=(66, -50), st2=215, sway=1.3, still=1),
    dash=_dr(hip=(9, -44), lean=13, footF=(26, F), footB=(-29, -11), grip=(18, -92), wang=28, off=(32, -98), st2=20, sway=-1.4, still=1),
    block=_dr(hip=(-3, -46), lean=-6, footF=(17, F), footB=(-16, F), grip=(53, -72), wang=118, off=(53, -34), st2=242, sway=0.1, still=1),
    kneel=_dr(hip=(4, -35), lean=22, footF=(6, F), footB=(-26, -3.5), grip=(52, -34), wang=84, off=(62, -24), st2=100, sway=0.3, still=1),
    down=_dr(hip=(-2, -24), lean=5, footF=(30, -3), footB=(-36, -3), grip=(40, -3.4), wang=4, off=(54, -2.6), st2=-6, sway=0.0, dead=1),
    smear_swing=(256, 196, 0.8), smear_hit=(212, 146, 1.1),
)

WAR_DRUM = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=war_drum, poses=DRUM_POSES, bob=0.7,
    portrait=portrait_of(war_drum, _dr(), (18, -56), 0.62, at=(0.46, 0.5)),
    body_box=dict(top=110, w=96, cx=4, cy=62))

# =====================================================================================
# Banner Ghoul: a gaunt soldier wound in what is left of its regiment's colours
# =====================================================================================
ROT = ramp('#120c10', '#20151a', '#322126', '#483032', '#604440', '#7c5c50', '#987a66')          # a rotted gambeson
RUSTIRON = ramp('#150f14', '#261a1e', '#3a2828', '#523a34', '#6e5244', '#8c6e58', '#ac9074')    # a rusted helm

def claws(f, L=18):
    """long bone claws on the near hand, along the weapon's line; their points light as they strike"""
    cv, wp = f.cv, f.wp; lit = f.P.get('glow', 0) >= 165 and not f.P.get('dead')
    for (dy, ln, cu) in [(-2.8, L - 3, -3.4), (-1.0, L, -1.4), (0.9, L - 1, 0.8), (2.7, L - 5, 3.4)]:
        cs = [wp(1.0, dy), wp(ln * 0.55, dy * 1.6 + cu * 0.25), wp(ln, dy * 2.0 + cu)]
        cv.add(cv.um([ribbon(cs, [1.35, 1.05, 0.25])]), BONE, round=2, bias=0.04, noise=0)
        if lit: cv.add(cv.um([ribbon([wp(ln * 0.6, dy * 1.65 + cu * 0.3), wp(ln, dy * 2.0 + cu)], [0.7, 0.25])]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L, 0); f.reach = L + 16

def far_claws(f, L=15):
    cv = f.cv; a = math.atan2(f.g2[1] - f.elF[1], f.g2[0] - f.elF[0]) + 0.25
    for (dy, ln, cu) in [(-2.2, L - 2, -2.6), (0.0, L, 0.0), (2.2, L - 3, 2.6)]:
        cs = [rot((1, dy), a, f.g2), rot((ln * 0.55, dy * 1.6 + cu * 0.25), a, f.g2), rot((ln, dy * 2 + cu), a, f.g2)]
        cv.add(cv.um([ribbon(cs, [1.25, 1.0, 0.25])]), dark(BONE, 7, 0.8), round=2, bias=0.0, noise=0)

def pole_stub(f):
    """the broken staff of its colours, still lashed across its back"""
    cv, tor = f.cv, f.tor; TL = f.TL
    a, b = tor(-3, -8), tor(-15, -TL - 21)
    cv.add(cv.ulimb(a, b, 1.5, 1.3), f.pal('wood'), round=2, bias=0.12, noise=0, linec=(14, 9, 22))
    d = math.atan2(b[1] - a[1], b[0] - a[0])
    cv.add(cv.um([[rot((-1, -1.5), d, b), rot((3.6, -0.4), d, b), rot((1.2, 0.3), d, b), rot((4.4, 1.6), d, b), rot((-1, 1.5), d, b)]]), f.pal('wood'), round=1, bias=0.2, noise=0)   # the splintered end
    c = rot((-7, 0), d, b)
    cv.add(cv.ulimb(rot((-1.4, 0), d, c), rot((1.4, 0), d, c), 2.3, 2.3), f.pal('trim'), round=2, bias=-0.04, noise=0)
    cs = [c, (c[0] - 7 + f.w * 3, c[1] + 4 + 1.2 * f.sn(.6)), (c[0] - 12 + f.w * 5, c[1] + 11 + 1.8 * f.sn(1.5)), (c[0] - 12 + f.w * 6 + 1.5 * f.sn(2.2), c[1] + 19)]
    cv.add(cv.um([ribbon(cs, [2.6, 3.4, 2.6, 0.4])]), f.pal('cloth', True), round=3, bias=-0.06, noise=0.08, folds=[(1.3, 0.8, 0.12, f.ph)])

def shroud(f):
    """the colours themselves, hung from the shoulders: torn, the gold fringe and the sun on them worn thin"""
    cv = f.cv
    i0 = len(cv.parts)
    m = cloak(f, pal='cloth', L=0.9, flow=0.5, teeth=13, shreds=True, seed=37)
    fl = int(cv.gy + 2)                                            # it lies on the ground, never under it
    for p in cv.parts[i0:]: p['mask'][fl:] = False
    m[fl:] = False
    cv.add(band(m, -1, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.12, dither=0.1)
    ys, xs = np.where(m)
    if len(xs):
        c = ((xs.mean() - cv.ox) / cv.k - 2, (ys.mean() - cv.gy) / cv.k + 2); rays = []
        for i in range(8):
            t = i * math.pi / 4
            rays.append([(c[0] + math.cos(t - 0.25) * 5, c[1] + math.sin(t - 0.25) * 5), (c[0] + math.cos(t) * 9.5, c[1] + math.sin(t) * 9.5), (c[0] + math.cos(t + 0.25) * 5, c[1] + math.sin(t + 0.25) * 5)])
        sun = (cv.um(rays, [(c[0], c[1], 4.6)]) & ~cv.um(circles=[(c[0], c[1], 2.6)]))
        yy, xx = np.mgrid[0:cv.H, 0:cv.W]
        worn = vnoise((xx - cv.ox) / cv.k / 2.4 - c[0], (yy - cv.gy) / cv.k / 2.4 - c[1], 5) > -0.12
        cv.add(sun & ndi.binary_erosion(m, iterations=2) & worn, [f.pal('trim')[2], f.pal('trim')[3]], line=False, bias=0.0, noise=0.1, cast=False)
    return m

def ghoul_head(f):
    """a dead soldier's head: sunken, lipless, a lit socket, under a rusted kettle helm"""
    cv, hd = f.cv, f.hd; S = f.pal('skin'); jaw = f.P.get('jaw', 0.25); dead = f.P.get('dead', 0) > 0.5
    for (x0, ln, o) in [(-8.6, 11, 0.3), (-6.6, 14, 1.4), (-10.0, 8, 2.2)]:
        r0 = hd(x0, 2.5); cs = [r0, (r0[0] - 2 + f.w * 2, r0[1] + ln * 0.5), (r0[0] - 3 + f.w * 4 + 0.8 * f.sn(o), r0[1] + ln)]
        cv.add(cv.um([ribbon(cs, [1.3, 1.1, 0.3])]), f.pal('hair'), round=1, bias=-0.1, noise=0)
    jo = (-3.0, 3.6); ja = jaw * 0.55
    def jw(x, y): return hd(*rot((x - jo[0], y - jo[1]), ja, jo))
    if jaw > 0.12:
        mouth = cv.um([[hd(0.5, 5.2), hd(8.6, 5.0), jw(8.2, 7.6), jw(0.5, 7.2)]])
        if f.P.get('howl', 0) > 0.5 and f.P.get('glow', 0) >= 190: cv.add(mouth, f.pal('glow'), line=False, emissive=True)
        else: cv.add(mouth, [(40, 8, 20)], line=False, cast=False)
    jawm = cv.um([spline([jw(-4.6, 3.4), jw(0, 6.6), jw(5, 7.2), jw(8.4, 7.0), jw(8.9, 9.0), jw(6.6, 11.4), jw(1.5, 10.8), jw(-3.6, 8.0)], 5)])
    cv.add(jawm, S, round=3, bias=-0.16, noise=0.04, frame=f.HF)
    cv.add(cv.um([[jw(3.0, 5.4), jw(8.2, 5.2), jw(8.2, 7.2), jw(3.0, 7.4)]]), BONE[3:], line=False, bias=0.0, noise=0, cast=False)
    for x in (4.3, 5.7, 7.1): cv.add(cv.um([[jw(x, 5.3), jw(x + 0.55, 5.3), jw(x + 0.55, 7.3), jw(x, 7.3)]]), [(60, 40, 56)], line=False, cast=False)
    sk = cv.um([spline([hd(8.8, -6.6), hd(6.6, -11.2), hd(0, -13.2), hd(-7, -11.6), hd(-10.8, -5), hd(-10.4, 1.5), hd(-7, 5.4), hd(-2, 6.0), hd(3, 5.0), hd(8.4, 5.0), hd(9.2, 3.2), hd(10.3, 1.6), hd(9.2, -1.0), hd(8.8, -3.8)], 6)])
    cv.add(sk, S, round=7, contrast=1.0, bias=-0.08, noise=0.05, frame=f.HF)
    cv.add(cv.um([spline([hd(0.6, 0.8), hd(4.6, 1.4), hd(6.6, 4.4), hd(2.6, 4.8), hd(-0.6, 3.6)], 4)]) & sk, [S[1]], line=False)                # the hollow cheek
    cv.add(cv.um(circles=[(*hd(-3.8, -0.2), 1.5 * f.hs)]) & sk, [S[1]], line=False)
    cv.add(cv.um([spline([hd(2.8, -3.8), hd(6.0, -4.8), hd(8.8, -3.4), hd(8.4, -0.4), hd(5.0, 0.6), hd(2.8, -1.0)], 4)]) & sk, [(14, 9, 22)], line=False)
    if not dead: cv.add(cv.um([[hd(5.0, -3.0), hd(7.8, -3.4), hd(8.0, -1.4), hd(5.4, -1.0)]]) & sk, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[hd(3.2, 3.6), hd(8.6, 3.4), hd(8.6, 5.4), hd(3.2, 5.6)]]), BONE[3:], line=False, bias=0.05, noise=0, cast=False)           # the bared teeth
    for x in (4.4, 5.8, 7.2): cv.add(cv.um([[hd(x, 3.7), hd(x + 0.55, 3.7), hd(x + 0.55, 5.5), hd(x, 5.5)]]), [(60, 40, 56)], line=False, cast=False)
    H = f.pal('helm')
    dome = cv.um([spline([hd(9.6, -7.2), hd(7.0, -12.6), hd(0.5, -15.6), hd(-7, -13.8), hd(-11.8, -7.2), hd(-2, -6.0)], 6)])
    cv.add(dome, H, round=6, contrast=1.15, bias=-0.06, frame=f.HF, noise=0.16, nscale=2.6, seed=4)
    cv.add(cv.um([[hd(-1.0, -15), hd(0.2, -15), hd(2.2, -10.6), hd(0.8, -9.0), hd(1.6, -7), hd(0.6, -7), hd(-0.4, -9.2), hd(1.0, -10.8)]]) & dome, [H[0]], line=False)   # a split in it
    brim = cv.um([spline([hd(15.0, -5.4), hd(9, -8.6), hd(0, -8.0), hd(-9, -6.6), hd(-15.5, -2.6), hd(-9, -4.0), hd(0, -5.2), hd(9, -5.4)], 5)])
    cv.add(brim, H, round=3, bias=0.06, frame=f.HF, noise=0.14, nscale=2.6, seed=6)

GH = stances.TWIN
GHOUL_POSES = dict(GH,
    guard=dict(hip=(0, -35), lean=27, footF=(22, F), footB=(-25, F), head=-16, grip=(25, -31), wang=34, lead=None, off=(12, -22), sway=0.0, jaw=0.25, howl=0),
    wind=dict(hip=(-6, -37), lean=6, footF=(20, F), footB=(-27, F), head=-4, grip=(-17, -58), wang=-140, lead=None, off=(18, -38), sway=0.8, jaw=0.6, howl=0),
    swing=dict(hip=(6, -35), lean=26, footF=(30, F), footB=(-26, F), head=-10, grip=(12, -64), wang=-62, lead=None, off=(-6, -28), sway=-0.6, jaw=0.8, howl=0),
    hit=dict(hip=(13, -30), lean=42, footF=(35, F), footB=(-26, F), head=-20, grip=(36, -32), wang=34, lead=None, off=(-16, -40), sway=-1.3, jaw=1.0, howl=0),
    back=dict(hip=(6, -33), lean=32, footF=(29, F), footB=(-26, F), head=-14, grip=(26, -26), wang=50, lead=None, off=(20, -42), sway=-0.4, jaw=0.5, howl=0),
    cast=dict(hip=(-3, -39), lean=-10, footF=(19, F), footB=(-23, F), head=-34, grip=(-12, -28), wang=128, lead=None, off=(24, -34), sway=0.6, jaw=1.0, howl=1),
    hurt=dict(hip=(-10, -36), lean=-14, footF=(14, F), footB=(-31, F), head=18, grip=(4, -56), wang=-50, lead=None, off=(-18, -44), sway=1.4, jaw=0.9, howl=0),
    dash=dict(hip=(10, -27), lean=56, footF=(32, F), footB=(-38, -9), head=-36, grip=(36, -30), wang=8, lead=None, off=(30, -16), sway=-1.7, jaw=0.8, howl=0),
    block=dict(hip=(-3, -35), lean=14, footF=(22, F), footB=(-27, F), head=4, grip=(15, -52), wang=-76, lead=None, off=(13, -46), sway=0.2, jaw=0.1, howl=0),
    kneel=dict(hip=(-6, -23), lean=34, footF=(16, F), footB=(-24, -3), head=26, grip=(20, -6), wang=14, lead=None, off=(-12, -8), sway=0.3, jaw=0.5, howl=0),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-20, -4), wang=176, lead=None, off=(-30, -4), sway=0.0, jaw=0.7, howl=0, dead=1),
    smear_swing=(-175, -62, 0.7), smear_hit=(-100, 34, 1.0),
)

def ghoul(cv, spec, P, ph=0.0):
    mark = {}
    sp = dict(spec, behind=list(spec.get('behind', [])) + [lambda f: mark.setdefault('i', len(f.cv.parts))])
    sm = P.get('smear'); Pz = {k: v for k, v in P.items() if k != 'smear'}
    f = kit.figure(cv, sp, Pz, ph)
    sk = dark(f.pal('skin'), 7, 0.78)
    for p in cv.parts[mark['i']:mark['i'] + 2]: p['ramp'] = sk                    # the far arm is bare as well
    if sm:                                                                         # three claws, three trails
        for (r, k) in [(f.reach, 1.0), (f.reach - 6, 0.8), (f.reach - 12, 0.6)]: arc_smear(cv, f.g1, r, (sm[0], sm[1], sm[2] * k), REDL, wid=0.24)
    g = P.get('glow', 0)
    if P.get('howl', 0) > 0.5 and g >= 190:                                        # the howl: rings of it off the open mouth
        d = f.ha - 0.2; o = f.hd(9, 5)
        for j in range(2 if g < 220 else 3):
            c = rot((7 + 9 * j + (0 if g < 220 else 3), 0), d, o)
            cv.add(cv.um([arc_band(c, 3.0 + 1.2 * j, 8 + 5 * j, d, -1.15, 1.15, 1.5)]), REDL, line=False, emissive=True, cast=False)
    if P.get('dead'): cv.glowa = 0
    return f

BANNER_GHOUL = dict(stance='twin', poses=GHOUL_POSES, builder=ghoul, glow='glowred',
    pal=P(armor=ROT, cloth=BANNER, trim=WORNGOLD, skin=GHOUL, hair='hgrey', steel='steel', leather='leather', suit='suit', legs='night', boot='hide', glove='leather',
          wood='wood', helm=RUSTIRON, glow='glowred'),
    cape=(shroud, {}), hair='bald', body=('leather', {}), tabard=(True, P(pal='cloth', L=1.12, marks=True, point=True)), tail=(True, P(pal='cloth', L=1.0, seed=43)),
    weapon=(claws, {}), collar=('scarf', P(pal='cloth', big=1.3, tail=True)), arms='bare', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(eye='glow', glow=True), belt=P(pouch=False, buckle=False), behind=[pole_stub, far_claws], headgear=[ghoul_head],
    build=P(bulk=0.84, shoulders=1.02, uarm=16.5, farm=17, torso=28, head=1.22))

# =====================================================================================
# steeds: one horse's bones for the Dust Rider's mount (half of it blown away) and the Iron Horse
# =====================================================================================
def _streaks(cv, o, d, reach, spread, ph=0.0, seed=7):
    """a wind-torn edge: True where a thing that streams from o along d is still whole (per pixel)"""
    yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    ux = (xx - cv.ox) / cv.k - o[0]; uy = (yy - cv.gy) / cv.k - o[1]
    s = ux * d[0] + uy * d[1]; t = -ux * d[1] + uy * d[0]
    return s + spread * 2 * vnoise(s / 13.0 + 0.6 * math.sin(ph), t / 2.3, seed) < reach

def wisps(cv, roots, ph, w=0.0, L=40, seed=3, drift=0.0, wd=1.0):
    """streamers of dust that blow back from the given roots"""
    rs = np.random.RandomState(seed)
    for i, (x0, y0) in enumerate(roots):
        ln = L * (0.7 + 0.6 * rs.rand()); wv = (2.2 + 2.0 * rs.rand()) * wd; o = rs.rand() * 6.28; up = drift + (rs.rand() - 0.5) * 0.3
        cs = [(x0 - ln * j / 4 + w * 3 * j, min(-1.2, y0 + up * ln * j / 4 + (0.5 + 0.8 * j) * math.sin(ph + o + j * 0.9))) for j in range(5)]
        cv.add(cv.um([ribbon(cs, [wv * 0.7, wv, wv * 0.85, wv * 0.5, 0.25])]), DUSTDARK if i % 2 else PALEDUST, round=3, bias=-0.06, noise=0.12, nscale=3, folds=[(math.radians(85), 0.8, 0.1, o)])

MANEDK = ramp('#0d0a12', '#18121c', '#261b26', '#382832', '#4e3a40', '#6a5254')

def steed(cv, spec, P, ph, Z=1.0, kind='dust'):
    """a horse in profile, Z times a steppe pony. Pose: hb (body), hr (its turn), hn, hh (neck, head), ht (tail: 0 hangs, 1 streams),
    fN, fF, hN, hF (hooves, near and far), lk (legs shortened: lying). kind 'dust': the hindquarters are blowing dust; 'iron': full barding"""
    B = P['hb']; a = math.radians(P.get('hr', 0)); w = P.get('sway', 0.0); lk = P.get('lk', 1.0); dead = P.get('dead', 0) > 0.5
    glow = P.get('glow', 115); iron = kind == 'iron'; rz = Z ** 0.7
    def hp(x, y): return rot((x * Z, y * Z), a, B)
    def sn(o=0.0): return math.sin(ph + o)
    C = BLACKCOAT if iron else PALEDUST; Cf = dark(C, 7, 0.78); M = RUSTRED if iron else DUSTDARK
    Lr = R['leather']; T = WORNGOLD; G = GOLDL; I = OLDIRON; If = dark(OLDIRON, 8, 0.78); NB = NIGHTLAC
    BF = cv.fr(B, a); ht = max(0.0, min(1.0, P.get('ht', 0.0))); pts = {}

    def tail():
        root = hp(-34, -7)
        for i, (wd, o, bi, dx) in enumerate([(3.4, 1.1, -0.16, -2), (4.6, 0.0, -0.04, 0)]):
            hang = [(0, 0), (-7, 4), (-11, 17), (-12, 31), (-14 + dx, 45)]
            fly = [(0, 0), (-12, -4), (-27, -3), (-41, 3), (-54 + dx, 12)]
            cs = []
            for j, (h, fl) in enumerate(zip(hang, fly)):
                x = (h[0] * (1 - ht) + fl[0] * ht) * Z; y = (h[1] * (1 - ht) + fl[1] * ht) * Z; k = j / 4.0
                cs.append((root[0] + x + w * 6 * k * Z + 2.2 * Z * k * sn(o + j * 0.7), min(-1.5, root[1] + y + (1.2 + 2.2 * ht) * Z * k * sn(o + 1 + j * 0.8))))
            cv.add(cv.um([ribbon(cs, [2.4 * Z, wd * Z, wd * 1.15 * Z, wd * 0.9 * Z, 0.4])]), M, round=4 * rz, bias=bi, noise=0.14, nscale=2.8, frame=cv.fr(root, 0),
                   folds=[(math.radians(80), 0.9 / rz, 0.13, i * 2.0)])
        if iron:
            c = hp(-38, -3)
            cv.add(cv.um(circles=[(c[0], c[1], 3.4 * Z)]), T, round=3, bias=-0.04, noise=0.04)

    def leg(top, hoof, front, near):
        col = C if near else Cf; dk = (MANEDK if near else dark(MANEDK)) if not iron else (I if near else If)
        if front: l1, l2, bend, r = 23.5 * lk * Z, 20.5 * lk * Z, -1, (6.4 * Z, 3.7 * Z, 2.7 * Z)
        else: l1, l2, bend, r = 25.5 * lk * Z, 23.5 * lk * Z, 1, (8.6 * Z, 4.2 * Z, 2.9 * Z)
        d0 = math.hypot(hoof[0] - top[0], hoof[1] - top[1]) or 1.0
        tgt = (hoof[0] - (hoof[0] - top[0]) / d0 * 4.6 * Z, hoof[1] - (hoof[1] - top[1]) / d0 * 4.6 * Z)
        k = ik(top, tgt, l1, l2, bend)
        ua = math.atan2(k[1] - top[1], k[0] - top[0]); la2 = math.atan2(tgt[1] - k[1], tgt[0] - k[0])
        cv.add(cv.ulimb(top, k, r[0], r[1]), col, round=5 * rz, bias=-0.08 if near else 0.0, noise=0.05, frame=cv.fr(top, ua))
        cv.add(cv.ulimb(k, tgt, r[1] * 0.84, r[2]), col, round=3 * rz, bias=-0.16 if near else -0.02, noise=0.04, frame=cv.fr(k, la2))
        mid = (k[0] * 0.45 + tgt[0] * 0.55, k[1] * 0.45 + tgt[1] * 0.55)
        if iron:                                                   # a greave on the cannon bone, a cop on the knee, long feather at the fetlock
            g0 = (k[0] * 0.8 + tgt[0] * 0.2, k[1] * 0.8 + tgt[1] * 0.2); g1 = (k[0] * 0.25 + tgt[0] * 0.75, k[1] * 0.25 + tgt[1] * 0.75)
            gm = cv.ulimb(g0, g1, r[1] * 0.98, r[2] * 1.25)
            cv.add(gm, dk, round=3 * rz, contrast=1.15, bias=0.0, noise=0.05, frame=cv.fr(k, la2))
            if near: cv.add(band(gm, 0, 1, 2) & gm, T, line=False, bias=-0.1, noise=0.04)
            fe = [(tgt[0] - 2.4 * Z, tgt[1] - 3 * Z), (tgt[0] + 2.6 * Z, tgt[1] - 3 * Z), (tgt[0] + 3.4 * Z, tgt[1] + 2 * Z), (tgt[0] - 1 * Z + w * Z, tgt[1] + 4.4 * Z), (tgt[0] - 5.6 * Z + w * 2 * Z, tgt[1] + 3.6 * Z)]
            cv.add(cv.um([jag(spline(fe, 3), 1.2 * Z, 5)]), M if near else dark(M, 7, 0.8), round=3, bias=-0.06, noise=0.14, nscale=2.6)
            cv.add(cv.um(circles=[(k[0], k[1], r[1] * 1.22)]), dk, round=3 * rz, contrast=1.2, bias=0.02, noise=0.04)
            if near: cv.add(cv.um(circles=[(k[0], k[1], r[1] * 0.4)]), T, line=False, bias=0.1, noise=0)
        else:
            cv.add(cv.ulimb(mid, tgt, r[2] * 1.02, r[2] * 1.05), dk, round=3, bias=0.1, noise=0.04)
            cv.add(cv.um(circles=[(k[0], k[1], r[1] * 0.98)]), col, round=3, bias=-0.04 if near else 0.0, noise=0)
        ha2 = math.atan2(hoof[1] - tgt[1], hoof[0] - tgt[0])
        hf = cv.um([[rot((-0.6 * Z, -2.7 * Z), ha2, tgt), rot((5.2 * Z, -3.5 * Z), ha2, tgt), rot((5.4 * Z, 3.6 * Z), ha2, tgt), rot((-0.6 * Z, 2.8 * Z), ha2, tgt)]])
        cv.add(hf, HOOF, round=2 * rz, bias=0.0, noise=0)
        if iron and near: cv.add(band(hf, 0, 1, 2) & hf, T, line=False, bias=-0.1, noise=0)

    shN, shF, hiN, hiF = hp(22.5, 3), hp(25.5, 2), hp(-25, 1), hp(-21.5, 0)
    fN, fF, hN, hF = P.get('fN', (27 * Z, 0)), P.get('fF', (21 * Z, 0)), P.get('hN', (-29 * Z, 0)), P.get('hF', (-23 * Z, 0))
    body_pts = [hp(26, -13.5), hp(14, -14.8), hp(0, -12.6), hp(-16, -14.2), hp(-28, -12.4), hp(-35.5, -4), hp(-35, 6), hp(-27, 12.2),
                hp(-10, 13.8), hp(8, 13.2), hp(22, 10.4), hp(31.5, 3), hp(32.5, -6)]
    body = cv.um([spline(body_pts, 7)])
    if iron:
        tail(); leg(hiF, hF, False, False); leg(shF, fF, True, False)
    else:
        # where the hindquarters were: dust, streaming back and rolling along the ground
        st = 0.6 + 0.4 * ht
        wisps(cv, [hp(-24, y) for y in (-12, -7, -2, 3, 8, 12)], ph, w, L=40 * st + 8, seed=11, drift=0.06)
        low = lk < 0.9
        for j, (x, y, r, sd) in enumerate([(-50, 40, 7.5, 3), (-40, 22, 10.5, 4), (-30, 6, 12.5, 6), (-33, 44, 10.5, 5), (-17, 46, 7.0, 8)]):
            c = hp(x, y if not low else y * 0.3); c = (c[0] + 1.5 * sn(j * 1.7) - w * 3, min(c[1], -r * 0.5))
            puff(cv, c, r * (1 + 0.08 * sn(j * 2.1 + 1)), DUSTDARK if j % 2 == 0 else PALEDUST, seed=sd, bias=-0.1 + 0.04 * j)
        leg(shF, fF, True, False)
        keep = ~_streaks(cv, hp(-19, 0), (-math.cos(a), -math.sin(a)), 0.0, 5.0, ph, 9)
        body = body & keep
    cv.add(body, C, round=13 * rz, contrast=1.0, bias=-0.1, frame=BF, noise=0.06, nscale=6)
    cv.add(band(body, 0, 1, 3) & body & cv.um([[hp(-24, 4), hp(24, 4), hp(24, 16), hp(-24, 16)]]), [C[1]], line=False)
    # the neck and head
    na = a + math.radians(P.get('hn', -55) + (2.2 if iron else 1.2) * sn(0.8)); nd = (math.cos(na), math.sin(na)); nn = (-nd[1], nd[0])
    nb = hp(25, -7); poll = (nb[0] + nd[0] * 27 * Z, nb[1] + nd[1] * 27 * Z)
    c0, t0 = hp(12, -14.6), hp(31, 3); c1 = (poll[0] - nn[0] * 5.4 * Z, poll[1] - nn[1] * 5.4 * Z); t1 = (poll[0] + nn[0] * 5.0 * Z, poll[1] + nn[1] * 5.0 * Z)
    cm = ((c0[0] + c1[0]) / 2 - nn[0] * 2.6 * Z, (c0[1] + c1[1]) / 2 - nn[1] * 2.6 * Z); tm = ((t0[0] + t1[0]) / 2 - nn[0] * 1.4 * Z, (t0[1] + t1[1]) / 2 - nn[1] * 1.4 * Z)
    neck = cv.um([spline([c0, cm, c1, (poll[0] + nd[0] * 3.4 * Z, poll[1] + nd[1] * 3.4 * Z), t1, tm, t0, hp(22, 8), hp(14, -2)], 6)])
    ha = a * 0.4 + math.radians(P.get('hh', 38) + (1.8 if iron else 1.0) * sn(1.6))
    def hx(x, y): return rot((x * Z, y * Z), ha, poll)
    HFr = cv.fr(poll, ha)
    head_pts = [hx(-3.4, -4.6), hx(6, -5.6), hx(15, -3.9), hx(21.4, -3.5), hx(23.6, -0.4), hx(22, 3.6), hx(16.4, 4.0), hx(9.4, 6.8), hx(2, 7.6), hx(-3.4, 4.2)]
    def crest(t, off=1.2): return (c1[0] + (c0[0] - c1[0]) * t + nn[0] * off * Z, c1[1] + (c0[1] - c1[1]) * t + nn[1] * off * Z - 2.6 * Z * math.sin(t * math.pi))

    if iron:
        caparison(cv, hp, body, BF, ph, w, Z, sn)
        leg(hiN, hN, False, True); leg(shN, fN, True, True)
        plates(cv, hp, body, BF, Z, glow, dead)
        cv.add(neck, C, round=9 * rz, bias=-0.08, frame=cv.fr(nb, na), noise=0.05, nscale=6)
        # the mane: a cropped crest of rust horsehair standing between the lames
        for i in range(9):
            t = i / 8.0; r0 = crest(t)
            ln = (8.0 + 2.0 * math.sin(i * 1.7)) * Z; fl = 0.3 + 0.7 * ht
            tip = (r0[0] - nn[0] * ln * (1 - 0.5 * fl) - nd[0] * ln * 0.2 - ln * 0.6 * fl + w * 4 + 1.6 * Z * sn(i * 0.9), r0[1] - nn[1] * ln * (1 - 0.5 * fl) + 1.6 * Z * sn(1 + i * 0.8))
            cv.add(cv.um([ribbon([r0, _lerp(r0, tip, 0.5), tip], [2.8 * Z, 2.4 * Z, 0.3])]), M, round=3, bias=-0.02 - 0.04 * (i % 2), noise=0.12, nscale=2.6)
        # the crinet: lames down the crest of the neck
        for i in range(5):
            t = 0.08 + i * 0.2; p0 = crest(t, -0.5); p1 = crest(t + 0.2, -0.5)
            q0 = (p0[0] + nn[0] * 12.5 * Z, p0[1] + nn[1] * 12.5 * Z); q1 = (p1[0] + nn[0] * (13.5 + i) * Z, p1[1] + nn[1] * (13.5 + i) * Z)
            lame = cv.um([spline([p0, _lerp(p0, p1, 0.5), p1, q1, _lerp(q1, q0, 0.5), q0], 4)]) & neck
            cv.add(lame, I, round=4 * rz, contrast=1.2, bias=-0.04 + 0.02 * (i % 2), frame=cv.fr(nb, na), noise=0.05)
            cv.add(band(lame, 0, 1, 2) & lame, T, line=False, bias=-0.1, noise=0.04)
        cv.add(cv.um([[hx(0.6, -4.2), hx(4.4, -11.4), hx(6.0, -4.2)]]), If, round=2, bias=0.0, noise=0)
        head = cv.um([spline(head_pts, 6)])
        cv.add(head, C, round=6 * rz, bias=-0.06, frame=HFr, noise=0.04)
        # the chanfron: a faceplate from the poll to the nose, a spike on the brow, the eye's opening
        ch = cv.um([spline([hx(-4.0, -5.2), hx(6, -6.4), hx(15, -4.6), hx(21.6, -4.0), hx(23.2, -1.6), hx(19.5, 0.2), hx(13, 0.6), hx(8.4, 3.4), hx(2.4, 4.4), hx(-4.0, 2.0)], 6)])
        cv.add(ch, I, round=5 * rz, contrast=1.25, bias=-0.02, frame=HFr, noise=0.05)
        cv.add(band(ch, 0, 1, 2) & ch, T, line=False, bias=-0.1, noise=0.04)
        cv.add(cv.um([[hx(4.4, -6.0), hx(8.6, -13.5), hx(8.8, -5.8)]]), T, round=2, bias=0.0, noise=0)                     # the spike
        cv.add(cv.um([[hx(-1.6, -4.6), hx(1.2, -13.4), hx(3.8, -5.0)]]), I, round=2, bias=-0.04, noise=0)                  # the near ear's guard
        eye = cv.um([spline([hx(5.4, -3.6), hx(8.4, -4.4), hx(10.6, -2.6), hx(8.6, -0.8), hx(5.8, -1.0)], 4)])
        cv.add(eye & ch, [(14, 9, 22)], line=False)
        if not dead:
            cv.add(cv.um([[hx(6.4, -3.3), hx(9.4, -3.6), hx(9.6, -1.6), hx(6.8, -1.4)]]), G, line=False, emissive=True)
            cv.add(cv.um(circles=[(*hx(21.6, 1.0), 1.25 * Z)]), G, line=False, emissive=True)                               # the nostril's fire
            br = 0.5 + 0.5 * sn(2.0) + (0.8 if glow >= 190 else 0)
            motes(cv, [hx(25 + 2.5 * br, 1.4 + 1.0 * br), hx(27.5 + 4 * br, 3.6 + 2.0 * br)] + ([hx(31 + 5 * br, 2.0 + 4 * br)] if br > 0.9 else []), G, 0.9 * Z ** 0.5)
        else:
            cv.add(cv.um(circles=[(*hx(21.6, 1.0), 1.2 * Z)]), [(14, 9, 22)], line=False)
        cv.add(cv.um(circles=[(*hx(14, -1.8), 1.3 * Z), (*hx(18.4, -1.6), 1.1 * Z)]) & ch, [T[5]], line=False, cast=False)
        # the plume on the poll
        pr = hx(-2.5, -5.5)
        for i, (ln, o, wd) in enumerate([(17, 1.1, 2.6), (22, 0.0, 3.4)]):
            cs = [pr, (pr[0] - 3 * Z + w * 2, pr[1] - ln * 0.5 * Z), (pr[0] - (9 + 8 * ht) * Z + w * 5 + 1.5 * Z * sn(o), pr[1] - ln * (0.8 - 0.3 * ht) * Z), (pr[0] - (17 + 14 * ht) * Z + w * 8 + 2.4 * Z * sn(o + 1), pr[1] - ln * (0.5 - 0.5 * ht) * Z + 2 * Z * sn(o + 2))]
            cv.add(cv.um([ribbon(cs, [1.6 * Z, wd * Z, wd * Z, 0.4])]), M, round=3 * rz, bias=-0.1 + 0.08 * i, noise=0.14, nscale=2.6, folds=[(math.radians(80), 0.8 / rz, 0.12, i * 2.0)])
        # the bit, and the reins flying loose
        bit = hx(17.5, 3.4)
        for i, (o, up) in enumerate([(0.0, 0.0), (1.6, 5.0)]):
            fl = 0.45 + 0.55 * ht
            cs = [bit, (bit[0] - 10 * Z + w * 3, bit[1] + (7 - up) * Z * (1 - fl) - 3 * Z * fl + 1.5 * Z * sn(o)), (bit[0] - 24 * Z * (0.6 + 0.4 * fl) + w * 6, bit[1] + (9 - up) * Z * (1 - fl) - (7 + up) * Z * fl + 2.5 * Z * sn(o + 1.1)),
                  (bit[0] - 38 * Z * (0.55 + 0.45 * fl) + w * 9, bit[1] + (2 - up) * Z * (1 - fl) - (4 + up) * Z * fl + 3.2 * Z * sn(o + 2.2))]
            cv.add(cv.um([ribbon(cs, [0.75 * Z, 0.75 * Z, 0.7 * Z, 0.5 * Z])]), dark(Lr) if i else Lr, round=1, bias=0.16, noise=0, cast=False)
        cv.add(cv.um(circles=[(bit[0], bit[1], 1.6 * Z)]), T, round=1, bias=0.1, noise=0)
        pts.update(eye=hx(8, -2.5), head=hx(8, 0), nose=hx(22, 0))
    else:
        leg(shN, fN, True, True)
        cv.add(neck, C, round=9, bias=-0.08, frame=cv.fr(nb, na), noise=0.05, nscale=6)
        cv.add(cv.um([[hx(0.6, -4.2), hx(4.4, -11.4), hx(6.0, -4.2)]]), Cf, round=2, bias=0.0, noise=0)
        head = cv.um([spline(head_pts, 6)])
        cv.add(head, C, round=6, bias=-0.06, frame=HFr, noise=0.04)
        cv.add(head & cv.um([[hx(17.2, -6), hx(26, -6), hx(26, 6), hx(18.4, 6)]]), DUSTDARK, line=False, round=3, bias=0.1, noise=0.04, frame=HFr)
        cv.add(cv.um([[hx(21.0, -1.6), hx(22.4, -1.4), hx(22.2, 0.2), hx(21.0, 0.0)]]) & head, [(14, 9, 20)], line=False)
        cv.add(cv.um([[hx(-1.6, -4.2), hx(1.4, -12.4), hx(3.8, -4.6)]]), C, round=2, bias=-0.04, noise=0)
        cv.add(cv.um([spline([hx(5.6, -3.8), hx(8.4, -4.4), hx(10.4, -2.8), hx(8.8, -0.8), hx(6.0, -1.0)], 4)]) & head, [(18, 11, 24)], line=False)
        if not dead: cv.add(cv.um([[hx(6.6, -3.3), hx(9.2, -3.5), hx(9.4, -1.5), hx(6.8, -1.3)]]) & head, G, line=False, emissive=True)
        cv.add(cv.um([[hx(15.0, -4.6), hx(16.6, -4.6), hx(17.0, 4.6), hx(15.4, 4.6)]]) & head, Lr, line=False, bias=0.12, noise=0)
        cv.add(cv.um([[hx(15.6, 0.2), hx(15.4, 1.6), hx(1.0, -2.0), hx(1.2, -3.4)]]) & head, Lr, line=False, bias=0.12, noise=0)
        cv.add(cv.um(circles=[(*hx(15.8, 1.0), 1.5)]), T, round=1, bias=0.1, noise=0)
        rs_, re = hx(16.4, 3.6), hp(8.6, -18.5); rm = ((rs_[0] + re[0]) / 2 + 1, (rs_[1] + re[1]) / 2 + 6 + 0.8 * sn(2))
        cv.add(cv.um([ribbon([rs_, rm, re], [0.55, 0.55, 0.55])]), Lr, line=False, bias=0.2, noise=0, cast=False)
        # the mane: dust that blows off the crest
        for i in range(7):
            t = i / 6.0; r0 = crest(t)
            ln = 13 + 4 * math.sin(i * 1.7); fl = 0.55 + 0.45 * ht
            tip = (r0[0] - ln * (0.6 + 0.7 * fl) + w * 4 + 1.4 * sn(i * 0.9), r0[1] + ln * (0.7 - 0.75 * fl) + 1.8 * sn(1 + i * 0.8))
            midp = ((r0[0] + tip[0]) / 2 - 1.2, (r0[1] + tip[1]) / 2 - 2.4)
            cv.add(cv.um([ribbon([r0, midp, tip], [2.8, 2.4, 0.3])]), DUSTDARK if i % 2 else PALEDUST, round=3, bias=-0.06, noise=0.1, nscale=2.4)
        fk = hx(-1.0, -4.8)
        cv.add(cv.um([ribbon([fk, hx(3.4, -6.6), hx(8.4 + 0.6 * sn(0.5), -4.0)], [2.2, 2.2, 0.3])]), DUSTDARK, round=2, bias=0.0, noise=0.08)
        # a felt blanket under the saddle, the girth
        blanket = cv.um([spline([hp(-14.5, -15.4), hp(11.5, -16), hp(13.4, -3), hp(12.4, 6.4), hp(0, 7.6), hp(-13, 6.4), hp(-15.4, -4)], 5)]) & (keep | ~cv.um([[hp(-60, -30), hp(-19, -30), hp(-19, 30), hp(-60, 30)]]))
        cv.add(cv.um([[hp(0.5, 5), hp(3.6, 5), hp(3.8, 14.2), hp(0.8, 14.4)]]) & body, Lr, line=False, round=2, bias=0.1, noise=0.04)
        cv.add(blanket, NB, round=6, bias=-0.1, frame=BF, noise=0.08, folds=[(0.1, 0.7, 0.07, 0.0)])
        cv.add(blanket & ~ndi.binary_erosion(blanket, iterations=2) & ~band(blanket, 0, -1, 3), T, line=False, round=2, bias=-0.1, noise=0.05)
        saddle = cv.um([spline([hp(-11, -15.6), hp(-12.6, -21.4), hp(-8.4, -20.4), hp(-3, -18.2), hp(4, -18), hp(7.6, -20.2), hp(10.4, -22.6), hp(11, -15.6)], 6)])
        cv.add(saddle, Lr, round=4, bias=0.06, frame=BF, noise=0.06)
        if P.get('footF'):
            ft = P['footF']; s0 = hp(4, -13)
            cv.add(cv.um([[s0, (s0[0] + 1.6, s0[1]), (ft[0] + 1.8, ft[1] + 2.0), (ft[0] + 0.2, ft[1] + 2.0)]]), Lr, line=False, bias=0.16, noise=0, cast=False)
            cv.add(cv.um([[(ft[0] - 4.4, ft[1] + 3.2), (ft[0] + 9.4, ft[1] + 3.2), (ft[0] + 9.4, ft[1] + 5.0), (ft[0] - 4.4, ft[1] + 5.0)]]), T, round=1, bias=0.0, noise=0)
        # loose dust over where the body tears away
        wisps(cv, [hp(-19, y) for y in (-9, 0, 9)], ph + 2, w, L=26 * (0.6 + 0.4 * ht) + 6, seed=23, drift=-0.04, wd=0.8)
        pts.update(eye=hx(8, -2.4), head=hx(8, 0), nose=hx(22, 0))
    pts.update(fN=fN, fF=fF, hN=hN, hF=hF, chest=hp(20, 0), back=hp(0, -15))
    return pts

# =====================================================================================
# Dust Rider: a lancer and his horse, the back half of both blowing away
# =====================================================================================
DUSTBRONZE = ramp('#241a14', '#3c2c1e', '#5a442a', '#7c6038', '#9e8050', '#bea26e', '#dcc694', '#f2e6c0')

def w_dustlance(f, L=70, back=26):
    """a long lance: a narrow lit head, a torn pennant; levelled for the charge, the whole head burns"""
    cv, wp, w = f.cv, f.wp, f.w; g = f.P.get('glow', 0); dead = f.P.get('dead', 0) > 0.5
    cv.add(cv.ulimb(wp(-back), wp(L), 1.35, 1.05), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    cv.add(cv.um([[wp(-back, -1.7), wp(-back - 5.5, 0), wp(-back, 1.7)]]), f.pal('trim'), round=2, noise=0)
    b0, b1 = wp(L - 3, 0), wp(L - 13, 0); mid = _lerp(b0, b1, 0.5)
    t0 = (mid[0] - 19 + w * 4, mid[1] + 4 + 2.2 * f.sn(0.6)); t1 = (mid[0] - 15 + w * 4, mid[1] + 12 + 2.6 * f.sn(1.4)); nt = (mid[0] - 10 + w * 3, mid[1] + 7 + 1.6 * f.sn(1.0))
    cv.add(cv.um([[b0, t0, nt, t1, b1]]), f.pal('plume'), round=3, bias=-0.06, noise=0.08, folds=[(0.3, 0.7, 0.1, f.ph)])
    for x0 in (L - 14.5, L - 2.5): cv.add(cv.ulimb(wp(x0), wp(x0 + 1.8), 1.9, 1.9), f.pal('trim'), round=2, bias=-0.02, noise=0)
    head = cv.um([spline([wp(L, -1.4), wp(L + 6, -3.6), wp(L + 13, -2.4), wp(L + 25, 0), wp(L + 13, 2.4), wp(L + 6, 3.6), wp(L, 1.4)], 5)])
    cv.add(head, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.04)
    charge = f.P.get('lit', 0) > 0.5 and g >= 150
    if not dead:
        if charge:
            cv.add(head, f.pal('glow'), line=False, emissive=True, round=3, bias=0.1, noise=0)
            k = (g - 140) / 95.0
            cv.add(cv.um([[wp(L - 30 * k, -0.5), wp(L + 20, -2.2 - 1.6 * k), wp(L + 26 + 22 * k, 0), wp(L + 20, 2.2 + 1.6 * k), wp(L - 30 * k, 0.7)]]), f.pal('glow'), line=False, emissive=True)
            motes(cv, [wp(L + 8 - 13 * j - 5 * f.sn(j), (5 + 2.5 * j) * (1 if j % 2 else -1)) for j in range(1 + int(k * 4))], f.pal('glow'), 0.9)
        else:
            core = cv.um([spline([wp(L, -0.3), wp(L + 6, -2.0), wp(L + 13, -1.0), wp(L + 21.5, 0), wp(L + 13, 1.0), wp(L + 6, 2.0), wp(L, 0.3)], 5)])
            kit._glow_edge(f, head, core)
    f.points['tip'] = wp(L + 24, 0); f.reach = L + 25

def dust_cloak(f):
    """a cloak the colour of the plain: its end has already blown away"""
    cv = f.cv; i0 = len(cv.parts); N = f.neck
    cloak(f, pal='cloth', L=0.72, flow=0.85, teeth=9, shreds=True, seed=53)
    keep = _streaks(cv, N, (-1.0, 0.12), 36, 8, f.ph, 5); fl = int(cv.gy + 2)
    for p in cv.parts[i0:]: p['mask'] = p['mask'] & keep; p['mask'][fl:] = False
    wisps(cv, [(N[0] - 33 + f.w * 6, N[1] + y) for y in (6, 16, 26)], f.ph + 1, f.w, L=26, seed=31, drift=0.1, wd=0.8)

def dust_helm(f):
    """a pointed iron helm over a face wound in cloth: only one lit eye shows"""
    cv, hd, w, N = f.cv, f.hd, f.w, f.neck; H = f.pal('helm'); Wr = f.pal('wrap'); dead = f.P.get('dead', 0) > 0.5
    k0 = hd(-8, 2)
    for (dx, dy, o) in [(-17, 8, 0.5), (-22, 1, 1.6)]:
        cs = [k0, (k0[0] + dx * 0.5 + w * 3, k0[1] + dy * 0.5 + 1.0 * f.sn(o)), (k0[0] + dx + w * 6 + 1.6 * f.sn(o + 1), k0[1] + dy)]
        cv.add(cv.um([ribbon(cs, [2.0, 2.2, 0.3])]), dark(Wr, 7), round=2, bias=-0.06, noise=0.06)
    tipp = hd(-1.0, -23.5)
    cs = [tipp, (tipp[0] - 6 + w * 3, tipp[1] - 1 + 1.0 * f.sn(.6)), (tipp[0] - 13 + w * 5, tipp[1] + 4 + 1.6 * f.sn(1.5)), (tipp[0] - 18 + w * 7, tipp[1] + 11 + 2.0 * f.sn(2.3))]
    cv.add(cv.um([ribbon(cs, [1.2, 2.6, 2.2, 0.3])]), f.pal('plume'), round=2, bias=-0.04, noise=0.12, nscale=2)
    wrap = cv.um([spline([hd(-9.6, -3), hd(-2, -4.6), hd(4, -1.0), hd(9.8, 0.2), hd(10.8, 2.6), hd(9.6, 6.4), hd(7.0, 9.8), (N[0] + 6.5, N[1] + 3), (N[0] - 7, N[1] + 3.6), hd(-10.6, 4)], 5)])
    cv.add(wrap, Wr, round=5, bias=-0.06, frame=f.HF, noise=0.06, folds=[(math.radians(15), 1.3, 0.11, 0)])
    cv.add(cv.um([[hd(1.6, -5.2), hd(9.8, -5.8), hd(10.0, -0.4), hd(2.6, -0.8)]]), [(16, 11, 24)], line=False)
    if not dead: cv.add(cv.um([[hd(4.6, -3.7), hd(8.4, -4.0), hd(8.6, -1.9), hd(5.0, -1.7)]]), f.pal('glow'), line=False, emissive=True)
    av = cv.um([spline([hd(-3, -6), hd(-11.8, -6), hd(-13.4, 1), hd(-11.4, 7.6), hd(-6.6, 6.6), hd(-4.4, 0)], 5)])             # the neck guard
    cv.add(av, H, round=4, bias=-0.04, frame=f.HF, noise=0.08, folds=[(math.radians(90), 2.2, 0.16, 0)])
    cone = cv.um([spline([hd(10.2, -5.6), hd(7.2, -11.6), hd(2.2, -17.0), hd(-1.0, -24), hd(-3.8, -17), hd(-9.0, -11.6), hd(-11.8, -5.2), hd(-2, -4.6)], 5)])
    cv.add(cone, H, round=6, contrast=1.2, bias=-0.04, frame=f.HF, noise=0.06)
    cv.add(cv.um([[hd(-12.4, -6.6), hd(10.6, -7.4), hd(10.6, -4.9), hd(-12.4, -4.1)]]) & cone, f.pal('trim'), line=False, round=2, bias=-0.08, noise=0.04)
    cv.add(cv.um([[hd(-1.8, -23), hd(-0.4, -23), hd(1.6, -7.4), hd(0.2, -7.4)]]) & cone, f.pal('trim'), line=False, bias=-0.06, noise=0)
    cv.add(cv.um([[hd(8.4, -5.4), hd(10.0, -5.4), hd(10.6, 1.6), hd(9.2, 1.8)]]), H, round=1, bias=0.1, noise=0)                 # the nasal

def dust_rider(cv, spec, P, ph=0.0):
    if not P.get('bust'): steed(cv, spec, P, ph, 1.0, 'dust')
    f = kit.figure(cv, spec, P, ph)
    if P.get('dead'): cv.glowa = 0
    return f

def _mp(hb=(0, -53), hr=0, hn=-55, hh=38, ht=0.0, fN=(27, 0), fF=(21, 0), lk=1.0, seat=(0, 0), lean=4, head=0, grip=(9, -6), off=(19, -9), wang=-30, sway=0.0, **kw):
    """a mounted pose: the horse, then the rider on its saddle (grip and off are measured from his hip)"""
    a = math.radians(hr); hip = rot((-1 + seat[0], -22.5 + seat[1]), a, hb); foot = rot((6.5, 4.5), a, hb)
    d = dict(hip=hip, lean=lean, head=head, grip=(hip[0] + grip[0], hip[1] + grip[1]), off=(hip[0] + off[0], hip[1] + off[1]), wang=wang, lead=None, sway=sway,
             footF=foot, footB=(foot[0] + 2, foot[1] - 1), hb=hb, hr=hr, hn=hn, hh=hh, ht=ht, fN=fN, fF=fF, lk=lk, dead=0, lit=0)
    d.update(kw); return d

RIDER_POSES = dict(
    guard=_mp(),
    wind=_mp(hb=(-3, -53), hr=-7, hn=-62, hh=42, ht=0.2, fN=(24, 0), fF=(29, -10), lean=-8, head=3, grip=(-7, -19), off=(18, -12), wang=-142, sway=0.6),
    swing=_mp(hb=(-2, -55), hr=-12, hn=-58, hh=40, ht=0.5, fN=(30, -12), fF=(36, -21), lean=6, head=0, grip=(5, -24), off=(17, -11), wang=-66, sway=-0.4),
    hit=_mp(hb=(5, -52), hr=2, hn=-36, hh=30, ht=0.9, fN=(45, -3), fF=(37, 0), seat=(2, -1), lean=24, head=-8, grip=(17, -9), off=(21, -7), wang=10, sway=-1.2),
    back=_mp(hb=(2, -53), hr=-2, hn=-50, hh=36, ht=0.5, fN=(32, 0), fF=(27, -5), lean=12, head=-3, grip=(13, -7), off=(20, -9), wang=-6, sway=-0.4),
    cast=_mp(hb=(-2, -54), hr=-9, hn=-66, hh=40, ht=0.4, fN=(25, 0), fF=(33, -17), lean=8, head=-4, grip=(5, -12), off=(19, -11), wang=-2, sway=0.5, lit=1),
    hurt=_mp(hb=(-5, -55), hr=-10, hn=-80, hh=18, ht=0.5, fN=(34, 0), fF=(28, -8), lean=-16, head=12, grip=(-8, -13), off=(13, -23), wang=-78, sway=1.2),
    dash=_mp(hb=(4, -50), hr=3, hn=-22, hh=22, ht=1.0, fN=(56, -10), fF=(48, -3), seat=(2, -2), lean=28, head=-10, grip=(7, -5), off=(23, -5), wang=6, sway=-1.3),
    block=_mp(hb=(-2, -51), hr=3, hn=-28, hh=64, fN=(31, 0), fF=(23, 0), lean=8, head=4, grip=(13, -15), off=(20, -19), wang=-82, sway=0.1),
    kneel=_mp(hb=(2, -36), hr=20, hn=-36, hh=58, fN=(9, 1), fF=(14, 1), lean=30, head=22, grip=(14, -4), off=(17, 0), wang=-74, sway=0.2),
    down=_mp(hb=(0, -17), hr=2, hn=-6, hh=14, lk=0.72, fN=(47, -1), fF=(52, -7), lean=62, head=16, grip=(16, 9), off=(18, 4), wang=3, sway=0.0, dead=1),
    smear_swing=(-150, -66, 0.7), smear_hit=(-90, 10, 1.0),
)

DUST_RIDER = dict(stance='pole', poses=RIDER_POSES, builder=dust_rider, glow='glowgold',
    pal=P(armor=DUSTBRONZE, sleeve=PALEDUST, cloth=PALEDUST, trim=WORNGOLD, skin=DUSTDARK, hair='hblack', steel='steel', leather='leather', suit='suit', legs=DUSTDARK, boot='leather',
          glove='leather', wood='wood', plume=RUSTRED, helm=OLDIRON, wrap=PALEDUST, glow='glowgold'),
    cape=(dust_cloak, {}), hair='bald', body=('plate', {}), weapon=(w_dustlance, {}), arms='plate', pauldron='lames', legs='none',
    face=P(eye='glow', glow=True, shadow=True), belt=P(pouch=False), behind=[lambda f: kit.leg(f, True, 'boots')], headgear=[dust_helm],
    build=P(thigh=20, shin=20), canvas=dict(W=640, H=440, ox=300, gy=380, k=1.38), body_box=dict(top=172, w=130, cx=4, cy=86))

# =====================================================================================
# The Iron Horse: a riderless charger in full barding, the saddle empty, the reins flying
# =====================================================================================
def caparison(cv, hp, body, BF, ph, w, Z, sn):
    """the trapper under the plates: night-blue cloth to below the belly, a gold border, a torn hem"""
    top = [hp(-31, -11), hp(-16, -14.6), hp(0, -13), hp(14, -15), hp(27, -12)]
    hem = ragged((hp(29, 15)[0] + w * 3, hp(29, 15)[1] + 1.5 * Z * sn(0.4)), (hp(-33, 17)[0] + w * 5, hp(-33, 17)[1] + 1.5 * Z * sn(1.6)), 7, 5.0 * Z, 71, (0, -1))
    m = cv.um([top + [hp(31, 2)] + hem + [hp(-35, 2)]])
    cv.add(m, NIGHTLAC, round=7 * Z ** 0.7, bias=-0.1, frame=BF, noise=0.08, nscale=5, folds=[(0.12, 0.5 / Z ** 0.5, 0.1, ph), (-0.2, 0.27, 0.05, 1.0)])
    lo = band(m, 0, 1, 3) & m
    cv.add(lo, WORNGOLD, line=False, round=2, bias=-0.12, noise=0.08)
    dm = []
    for x0 in (-24, -12, 12, 22): dm.append([hp(x0, 8.5), hp(x0 + 2.2, 5.8), hp(x0 + 4.4, 8.5), hp(x0 + 2.2, 11.2)])
    cv.add(cv.um(dm) & m & ~lo, [WORNGOLD[3], WORNGOLD[4]], line=False, bias=0.0, noise=0.05, cast=False)
    return m

def plates(cv, hp, body, BF, Z, glow, dead):
    """crupper, peytral, the war saddle and its empty stirrup; the plates' inlay lights when it gathers itself"""
    I, T = OLDIRON, WORNGOLD; rz = Z ** 0.7; lit = glow >= 150 and not dead
    cr = cv.um([spline([hp(-12, -15.6), hp(-22, -16.4), hp(-31, -14), hp(-37.5, -6), hp(-37.5, 3), hp(-31, 7.5), hp(-22, 3.5), hp(-13, 4.5)], 6)])
    cv.add(cr, I, round=9 * rz, contrast=1.2, bias=-0.06, frame=BF, noise=0.06, nscale=5)
    cv.add(band(cr, 0, 1, 2) & cr, T, line=False, round=2, bias=-0.1, noise=0.05)
    cv.add(cv.um([[hp(-36, -6.6), hp(-13, -9.4), hp(-13, -7.8), hp(-36, -5.0)]]) & cr, [I[2]], line=False)
    cv.add(cv.um(circles=[(*hp(x, y), 0.9 * Z) for (x, y) in [(-33, -2), (-28, 1.5), (-17, -1), (-17, -12), (-27, -12.5)]]) & cr, [T[5]], line=False, cast=False)
    pe = cv.um([spline([hp(13, -15.6), hp(24, -14.6), hp(31, -9), hp(34.5, -1), hp(32, 8), hp(24, 12), hp(15, 8), hp(13, -2)], 6)])
    cv.add(pe, I, round=9 * rz, contrast=1.2, bias=-0.04, frame=BF, noise=0.06, nscale=5)
    cv.add(band(pe, 0, 1, 2) & pe, T, line=False, round=2, bias=-0.1, noise=0.05)
    cv.add(cv.um(circles=[(*hp(x, y), 0.9 * Z) for (x, y) in [(17, -11), (17, 3), (29, 5)]]) & pe, [T[5]], line=False, cast=False)
    sun = cv.um([arc_band(hp(24.5, -3), 4.6 * Z, 4.6 * Z, 0, 0, 2 * math.pi, 1.1 * Z, 16)]) | cv.um(circles=[(*hp(24.5, -3), 1.3 * Z)])
    run = cv.um([[hp(-34, -9.4), hp(-15, -11.6), hp(-15, -10.6), hp(-34, -8.4)]]) & cr
    if lit: cv.add((sun & pe) | run, GOLDL, line=False, emissive=True)
    else: cv.add(sun & pe, [T[3], T[4]], line=False, cast=False)
    Lr = R['leather']
    cv.add(cv.um([[hp(1, 2), hp(4.6, 2), hp(4.8, 14.0), hp(1.2, 14.2)]]) & body, Lr, line=False, round=2, bias=0.1, noise=0.04)
    sd = cv.um([spline([hp(-12, -15.4), hp(-14.6, -24.5), hp(-10.4, -24.0), hp(-5, -18.6), hp(4, -18.2), hp(8.4, -21.4), hp(11.6, -23.6), hp(12.6, -15.4), hp(9, -9), hp(-9, -9)], 6)])
    cv.add(sd, Lr, round=5 * rz, bias=0.06, frame=BF, noise=0.08, nscale=3)
    cv.add(band(sd, 0, -1, 2) & sd, T, line=False, round=2, bias=-0.1, noise=0.04)
    s0 = hp(3, -10); s1 = hp(3.6, 9)
    cv.add(cv.ulimb(s0, s1, 0.7 * Z, 0.7 * Z), Lr, round=1, bias=0.16, noise=0, cast=False)
    cv.add(cv.um([arc_band(s1, 3.4 * Z, 3.8 * Z, 0, 0, 2 * math.pi, 1.0 * Z, 14)]), T, round=1, bias=0.0, noise=0)

def iron_horse(cv, spec, P, ph=0.0):
    b = _Body(); Z = IZ; Pz = dict(P, hb=P['hip']); g = P.get('glow', 115); dead = P.get('dead', 0) > 0.5
    sn = lambda o=0.0: math.sin(ph + o)
    for j, key in enumerate(('hF', 'fF', 'hN', 'fN')):               # the dust it stands in
        h = P[key]
        if h[1] > -4 and not dead:
            puff(cv, (h[0] - 5 * Z + 2 * sn(j * 1.9), -1.0), (4.2 + 1.2 * sn(j * 2.3 + 1) + 2.5 * P.get('ht', 0)) * Z, DUSTDARK if j < 2 else PALEDUST, seed=3 + j, bias=-0.1, n=4)
    pts = steed(cv, spec, Pz, ph, Z, 'iron')
    fN = P['fN']
    if P.get('smear'): arc_smear(cv, rot((22.5 * Z, 3 * Z), math.radians(P.get('hr', 0)), P['hip']), 47 * Z, P['smear'], GOLDL, wid=0.22)
    if P.get('lit', 0) > 0.5 and g >= 150:                           # pawing the ground: sparks off the hoof, light drawn in
        k = (g - 140) / 95.0
        motes(cv, [(fN[0] + 6 * Z + 5 * j, -2 - 3.5 * j * (1 + k)) for j in range(1, 4)] + [(fN[0] - 5 - 6 * j, -1.5 - 2.5 * j * k) for j in range(1, 3)], GOLDL, 1.2)
        c = pts['chest']
        for j in range(3 + int(k * 4)):
            t = j * 2.4 + ph; r = (46 - 24 * k) * Z * (0.6 + 0.4 * ((j * 7) % 5) / 4)
            q = (c[0] + math.cos(t) * r, min(-2, c[1] - 6 * Z + math.sin(t) * r * 0.7))
            cv.add(cv.um([[q, _lerp(q, c, 0.16), (q[0] + 1.2, q[1] + 1.2)]], [(q[0], q[1], 1.3)]), GOLDL, line=False, emissive=True, cast=False)
    cv.glowc = GLOWC['glowgold']; cv.glowa = 0 if dead else g
    b.points = dict(tip=fN, hand=fN, head=pts['head'], chest=pts['chest'], eye=pts['eye'])
    return b

IZ = 1.8
def _ih(hb=(0, -53), hr=0, hn=-52, hh=42, ht=0.0, fN=(27, 0), fF=(21, 0), hN=(-29, 0), hF=(-23, 0), lk=1.0, sway=0.0, **kw):
    z = IZ; s2 = lambda q: (q[0] * z, q[1] * z)
    d = dict(hip=s2(hb), grip=s2(fN), hr=hr, hn=hn, hh=hh, ht=ht, fN=s2(fN), fF=s2(fF), hN=s2(hN), hF=s2(hF), lk=lk, sway=sway, dead=0, lit=0); d.update(kw); return d

IRON_POSES = dict(
    guard=_ih(),
    wind=_ih(hb=(-6, -61), hr=-33, hn=-46, hh=52, ht=0.8, fN=(34, -42), fF=(43, -53), hN=(-21, 0), hF=(-13, 0), sway=0.6),
    swing=_ih(hb=(-3, -58), hr=-20, hn=-48, hh=46, ht=0.6, fN=(42, -34), fF=(47, -22), hN=(-22, 0), hF=(-14, 0), sway=-0.4),
    hit=_ih(hb=(6, -50), hr=7, hn=-30, hh=50, ht=0.9, fN=(45, 0), fF=(37, 0), hN=(-27, 0), hF=(-17, -5), sway=-1.2),
    back=_ih(hb=(2, -52), hr=2, hn=-44, hh=44, ht=0.4, fN=(34, 0), fF=(28, -7), hN=(-27, 0), hF=(-21, 0), sway=-0.3),
    cast=_ih(hb=(-2, -52), hr=4, hn=-34, hh=68, ht=0.3, fN=(31, -13), fF=(20, 0), hN=(-30, 0), hF=(-23, 0), sway=0.4, lit=1),
    hurt=_ih(hb=(-6, -55), hr=-10, hn=-82, hh=16, ht=0.5, fN=(34, 0), fF=(28, -9), hN=(-32, 0), hF=(-24, 0), sway=1.2),
    dash=_ih(hb=(4, -50), hr=3, hn=-22, hh=22, ht=1.0, fN=(56, -10), fF=(48, -3), hN=(-56, -10), hF=(-48, -16), sway=-1.3),
    block=_ih(hb=(-3, -50), hr=4, hn=-26, hh=66, fN=(32, 0), fF=(24, 0), hN=(-34, 0), hF=(-26, 0), sway=0.1),
    kneel=_ih(hb=(2, -36), hr=20, hn=-36, hh=58, fN=(9, 1), fF=(14, 1), hN=(-30, 0), hF=(-23, 0), sway=0.2),
    down=_ih(hb=(0, -17), hr=2, hn=-6, hh=14, lk=0.72, fN=(47, -1), fF=(52, -7), hN=(2, -1), hF=(9, -6), dead=1),
    smear_swing=(-50, 22, 0.8), smear_hit=(-20, 62, 1.0),
)

IRON_HORSE = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=iron_horse, poses=IRON_POSES, bob=0.8,
    portrait=portrait_of(iron_horse, _ih(), (62, -150), 0.42, at=(0.47, 0.5)),
    canvas=dict(W=760, H=520, ox=370, gy=460, k=1.38), body_box=dict(top=232, w=250, cx=0, cy=120))

# =====================================================================================
# The Standard: the regiment's colours, fighting on by themselves. A spear for a pole, cloth for arms and a face
# =====================================================================================
def _skull(cv, c, z=1.0, far=False, a=0.0):
    B = dark(BONE, 7, 0.8) if far else BONE
    q = lambda x, y: rot((x * z, y * z), a, c)
    cv.add(cv.um([spline([q(-3.6, -1), q(-2.4, -4.2), q(1.4, -4.6), q(4.0, -2.2), q(4.2, 1.0), q(3.0, 2.2), q(3.0, 4.4), q(0, 4.8), q(-1.4, 2.6), q(-3.4, 1.6)], 4)]), B, round=3, bias=-0.04, noise=0.04)
    cv.add(cv.um(circles=[(*q(1.9, -0.6), 1.25 * z)]), [(20, 12, 30)], line=False)
    cv.add(cv.um([[q(3.4, 1.0), q(4.1, 1.6), q(3.4, 2.4)], [q(0.6, 3.0), q(1.1, 3.0), q(1.1, 4.6), q(0.6, 4.6)], [q(1.9, 3.0), q(2.4, 3.0), q(2.4, 4.6), q(1.9, 4.6)]]), [(40, 28, 48)], line=False)

def standard(cv, spec, P, ph=0.0):
    b = _Body(); sn = lambda o=0.0: math.sin(ph + o)
    Bp = P['hip']; la = math.radians(P.get('lean', 0)); w = P.get('sway', 0.0); dead = P.get('dead', 0) > 0.5; g = P.get('glow', 115)
    mouth = P.get('mouth', 0.3); G = REDL; C, Cd, T, WD = BANNER, BANNERDK, WORNGOLD, R['wood']
    def pp(x, y): return rot((x, -y), la, Bp)                     # x: forward of the pole, y: up it
    PL = 138.0; XB = 124.0
    top = pp(0, PL); xc = pp(0, XB); xa, xb = pp(-27, XB), pp(27, XB)
    grounded = Bp[1] > -3
    if grounded and not dead:                                     # where the butt is planted: dust
        puff(cv, (Bp[0] - 7 + 1.5 * sn(1), -1), 6.5 + sn(2), DUSTDARK, seed=4, n=4, bias=-0.1); puff(cv, (Bp[0] + 8 + 1.5 * sn(2.4), -1), 5 + sn(0.7), PALEDUST, seed=6, n=4, bias=-0.06)
    def hangpt(o, dx, dy):                                         # things on it hang down in the world, and lag behind it
        return (o[0] + dx - w * 7 * dy / 60.0 - math.sin(la) * dy * 0.18, min(-1.2, o[1] + dy))
    def trophy(o, ln, kind, far=False, o2=0.0):
        e = hangpt(o, 1.2 * sn(o2), ln)
        cv.add(cv.um([[(o[0] - 0.45, o[1]), (o[0] + 0.45, o[1]), (e[0] + 0.45, e[1]), (e[0] - 0.45, e[1])]]), [ROPE[2]], line=False, cast=False)
        if kind == 0: _skull(cv, (e[0], e[1] + 5.5), 1.9, far, 0.12 * sn(o2))
        elif kind == 1:                                            # a dented helm
            m = cv.um([spline([(e[0] - 5, e[1] + 6), (e[0] - 4.4, e[1] + 0.5), (e[0], e[1] - 1.6), (e[0] + 4.6, e[1] + 0.6), (e[0] + 5.6, e[1] + 6), (e[0] + 2, e[1] + 5), (e[0] + 1.4, e[1] + 8.5), (e[0] - 3, e[1] + 8)], 4)])
            cv.add(m, dark(OLDIRON, 8, 0.85) if far else OLDIRON, round=3, contrast=1.2, bias=0.0, noise=0.08)
            cv.add(cv.um([[(e[0] + 1.6, e[1] + 2.6), (e[0] + 5.2, e[1] + 2.4), (e[0] + 5.2, e[1] + 3.8), (e[0] + 1.6, e[1] + 4.0)]]) & m, [(14, 9, 22)], line=False)
        else:                                                      # a medal on its ribbon
            cv.add(cv.um([[(e[0] - 1.6, e[1] - 5), (e[0] + 1.6, e[1] - 5), (e[0] + 1.2, e[1]), (e[0] - 1.2, e[1])]]), RUSTRED, round=1, bias=0, noise=0)
            cv.add(cv.um(circles=[(e[0], e[1] + 2.4, 2.7)]), T, round=2, bias=-0.02, noise=0)
    # behind the cloth: the far trophies, the far arm, the pole's tails
    if not dead:
        trophy(pp(-24, XB), 30, 0, True, 1.0); trophy(pp(-13, XB), 19, 2, True, 2.2)
    for i, (y0, ln, o) in enumerate([(46, 30, 0.4), (40, 22, 1.7)]):
        r0 = pp(0, y0)
        cs = [r0, (r0[0] - ln * 0.4 + w * 3, r0[1] + 3 + 1.2 * sn(o)), (r0[0] - ln * 0.75 + w * 5, r0[1] + 9 + 2 * sn(o + 1)), (r0[0] - ln + w * 7, min(-1.5, r0[1] + 18 + 2.6 * sn(o + 2)))]
        cv.add(cv.um([ribbon(cs, [2.4, 3.0, 2.6, 0.4])]), Cd, round=3, bias=-0.04, noise=0.08, folds=[(1.3, 0.8, 0.12, ph + i)])
    # the cloth's own shape: hung from the crossbar, a torn hem
    CL = P.get('cl', 72.0)
    def cl(u, t, bulge=0.0):                                       # u: -1 back edge .. 1 front edge; t: 0 at the bar .. 1 at the hem
        o = _lerp(xa, xb, (u + 1) / 2)
        wav = (1.6 + 2.2 * t) * sn(u * 1.3 + t * 2.4) * t
        return hangpt(o, wav + u * 3.5 * t + bulge, CL * t)
    def arm(sh, hand, far, o2):
        d = math.hypot(hand[0] - sh[0], hand[1] - sh[1]) or 1.0; n = (-(hand[1] - sh[1]) / d, (hand[0] - sh[0]) / d)
        sag = max(4.0, 46 - d * 0.5) * (1 if far else -1)
        el = (sh[0] + (hand[0] - sh[0]) * 0.5 + n[0] * sag * 0.5, sh[1] + (hand[1] - sh[1]) * 0.5 + n[1] * sag * 0.5 + 1.5 * sn(o2))
        rm = Cd if far else C
        cv.add(cv.um([ribbon([sh, _lerp(sh, el, 0.6), el, _lerp(el, hand, 0.6), hand], [8.5, 7.5, 6.0, 5.4, 4.6])]), rm, round=5, bias=-0.1, noise=0.08, nscale=4, frame=cv.fr(sh, math.atan2(hand[1] - sh[1], hand[0] - sh[0])),
               folds=[(math.pi / 2, 0.45, 0.14, o2), (math.pi / 2 + 0.4, 0.8, 0.07, 1.0)])
        a = math.atan2(hand[1] - el[1], hand[0] - el[0])
        for (da, ln) in [(-0.6, 11), (-0.18, 14), (0.24, 13), (0.66, 9)]:      # the torn end: claws of gold-fringed cloth
            tipc = rot((ln, 0), a + da, hand)
            cv.add(cv.um([ribbon([rot((-2, 0), a, hand), rot((ln * 0.5, 0), a + da * 1.3, hand), tipc], [2.2, 1.7, 0.25])]), dark(T, 7, 0.8) if far else T, round=2, bias=-0.06, noise=0.05)
        return a
    if dead:
        # fallen: the cloth in a heap over the bar
        hc = (xc[0], -1)
        heap = cv.um([jag(spline([(hc[0] - 34, -1), (hc[0] - 27, -9), (hc[0] - 12, -15), (hc[0] + 2, -12), (hc[0] + 15, -17), (hc[0] + 27, -9), (hc[0] + 36, -1)], 5, closed=False) + [(hc[0] + 36, 1), (hc[0] - 34, 1)], 1.6, 9, every=3)])
        cv.add(cv.ulimb(pp(0, -4), pp(0, PL), 1.6, 1.4), WD, round=2, bias=0.12, noise=0, linec=(14, 9, 22))
        hd0 = pp(0, PL)
        cv.add(cv.um([spline([pp(-1.6, PL), pp(-5, PL + 7), pp(0, PL + 24), pp(5, PL + 7), pp(1.6, PL)], 4)]), R['steel'], round=3, contrast=1.2, bias=-0.1, noise=0.04)
        cv.add(heap, C, round=6, bias=-0.14, noise=0.1, nscale=4, folds=[(0.5, 0.6, 0.16, 0.0), (2.2, 0.4, 0.1, 1.0)])
        cv.add(band(heap, 0, -1, 2) & heap, T, line=False, bias=-0.16, noise=0.1, dither=0.1)
        cv.add(cv.um([[(hc[0] + 4, -9.4), (hc[0] + 10, -8.8), (hc[0] + 10, -7.8), (hc[0] + 4, -8.4)], [(hc[0] - 10, -10), (hc[0] - 4, -9.4), (hc[0] - 4, -8.4), (hc[0] - 10, -9)]]) & heap, [(20, 6, 14)], line=False)
        _skull(cv, (hc[0] + 46, -7), 1.9, False, 1.3); _skull(cv, (hc[0] - 44, -7), 1.9, True, -0.5)
        cv.glowc = GLOWC['glowred']; cv.glowa = 0
        b.points = dict(tip=hd0, hand=hc, head=(hc[0], -14), chest=hc, eye=(hc[0] + 7, -9))
        return b
    shF_, shN_ = cl(-0.9, 0.2), cl(0.9, 0.2)
    arm(shF_, P['off'], True, 1.3)
    # the pole: a spear, gold-banded; its head lit
    cv.add(cv.ulimb(pp(0, -5), pp(0, PL), 1.7, 1.4), WD, round=2, bias=0.12, noise=0, linec=(14, 9, 22))
    cv.add(cv.um([[pp(-1.8, -4), pp(0, -11), pp(1.8, -4)]]), OLDIRON[3:], round=1, bias=0, noise=0)
    for y0 in (8, 30, 52): cv.add(cv.ulimb(pp(0, y0), pp(0, y0 + 2.6), 2.3, 2.3), T, round=2, bias=-0.04, noise=0)
    tk = pp(0, PL - 3)                                             # the horsehair under the head
    for i, (dx, o) in enumerate([(-5, 0.3), (4, 1.6)]):
        cv.add(cv.um([ribbon([tk, hangpt(tk, dx * 0.6, 7), hangpt(tk, dx + 1.2 * sn(o), 15)], [1.6, 2.6, 0.4])]), MANEDK, round=2, bias=0.02, noise=0.12, nscale=2)
    head = cv.um([spline([pp(-1.6, PL), pp(-5.4, PL + 7), pp(-3, PL + 15), pp(0, PL + 25), pp(3, PL + 15), pp(5.4, PL + 7), pp(1.6, PL)], 5)])
    cv.add(head, R['steel'], round=3, contrast=1.25, bias=-0.08, noise=0.04, frame=cv.fr(top, la))
    core = cv.um([spline([pp(-0.4, PL), pp(-3.2, PL + 7), pp(-1.4, PL + 15), pp(0, PL + 21.5), pp(1.4, PL + 15), pp(3.2, PL + 7), pp(0.4, PL)], 5)])
    cv.add(head & ~core, G, line=False, emissive=True, round=2, bias=0.15, noise=0)
    cv.add(cv.ulimb(pp(0, PL - 2.6), pp(0, PL), 2.4, 2.4), T, round=2, bias=-0.04, noise=0)
    # the cloth
    hemL, hemR = cl(-1, 1), cl(1, 1)
    edge = [cl(-1, 0)] + [cl(-1 - 0.1 * math.sin(t * 3.1), t) for t in (0.25, 0.5, 0.75)]
    hem = ragged(hemL, cl(-0.3, 1.12), 3, 9, 81, (0.1, -1)) + ragged(cl(-0.3, 1.12), cl(0.35, 1.2), 2, 8, 82, (0, -1))[1:] + ragged(cl(0.35, 1.2), hemR, 3, 9, 83, (-0.1, -1))[1:]
    front = [cl(1 + 0.1 * math.sin(t * 3.1), t) for t in (0.75, 0.5, 0.25)] + [cl(1, 0)]
    cloth = cv.um([edge + hem + front])
    CF = cv.fr(xc, 0)
    cv.add(cloth, C, round=10, contrast=0.95, bias=-0.1, frame=CF, noise=0.09, nscale=5, folds=[(0.05, 0.42, 0.13, ph), (-0.2, 0.2, 0.07, 1.0 + ph * 0.6)])
    inner = ndi.binary_erosion(cloth, iterations=3)
    cv.add(cloth & ~inner & ~band(cloth, 0, -1, 4), T, line=False, round=2, bias=-0.14, noise=0.1, dither=0.08)
    # its face: a brow of folds, two lit slits, a torn mouth
    fc = cl(0.22, 0.36)
    def fp(x, y): return (fc[0] + x, fc[1] + y)
    brow = [[fp(-15, -9.5), fp(-3, -4.0), fp(-3, -1.4), fp(-15, -5.5)], [fp(17, -10.5), fp(4, -4.0), fp(4, -1.4), fp(17, -6.5)]]
    cv.add(cv.um(brow) & cloth, [Cd[1], Cd[2]], line=False, bias=0.0, noise=0.05, cast=False)
    eyes = [[fp(-13, -3.6), fp(-4, -0.6), fp(-4.6, 2.6), fp(-11.4, 0.8)], [fp(15, -4.6), fp(5, -0.6), fp(5.6, 2.6), fp(12.8, 0.6)]]
    cv.add(cv.um(eyes) & cloth, G, line=False, emissive=True)
    mo = 3.0 + 8.0 * mouth
    lipu = [fp(-13, 9), fp(-9, 11.6), fp(-5.5, 8.6), fp(-2, 11.8), fp(1.5, 8.8), fp(5, 12), fp(8.5, 9), fp(12, 11.6), fp(15, 8.4)]
    lipd = [fp(15, 8.4 + mo * 0.5), fp(11, 9.5 + mo), fp(7.5, 13 + mo), fp(4, 10.4 + mo), fp(0.5, 13.6 + mo), fp(-3, 10.6 + mo), fp(-6.5, 13.4 + mo), fp(-10, 10 + mo), fp(-13, 9.6 + mo * 0.5)]
    maw = cv.um([lipu + lipd]) & cloth
    if g >= 190 and P.get('lit', 0) > 0.5: cv.add(maw, G, line=False, emissive=True)
    else: cv.add(maw, [(20, 6, 14), (44, 8, 22)], line=False, cast=False)
    # the regiment's device under the face, worn thin
    dc = cl(0.0, 0.84); dv = []
    for k in range(3): dv.append([(dc[0] - 9, dc[1] - 5 + k * 5), (dc[0], dc[1] - 9 + k * 5), (dc[0] + 9, dc[1] - 5 + k * 5), (dc[0] + 9, dc[1] - 2.6 + k * 5), (dc[0], dc[1] - 6.6 + k * 5), (dc[0] - 9, dc[1] - 2.6 + k * 5)])
    yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    worn = vnoise((xx - cv.ox) / cv.k / 2.6 - dc[0], (yy - cv.gy) / cv.k / 2.6 - dc[1], 8) > -0.16
    cv.add(cv.um(dv) & inner & worn, [T[2], T[3]], line=False, bias=0.0, noise=0.08, cast=False)
    # the crossbar, its finials, the near trophies
    cv.add(cv.ulimb(xa, xb, 1.7, 1.7), WD, round=2, bias=0.12, noise=0, linec=(14, 9, 22))
    for q in (xa, xb): cv.add(cv.um(circles=[(q[0], q[1], 2.7)]), T, round=2, bias=-0.02, noise=0)
    for x0 in (-18, -9, 9, 18): cv.add(cv.ulimb(pp(x0, XB - 1.5), pp(x0, XB + 1.5), 1.5, 1.5), ROPE, round=1, bias=0.0, noise=0)
    trophy(pp(25, XB), 24, 0, False, 0.3); trophy(pp(-19, XB), 40, 1, False, 1.9); trophy(pp(15, XB), 13, 2, False, 2.8)
    a = arm(shN_, P['grip'], False, 0.4)
    hand = P['grip']
    if P.get('smear'):                                             # the whip's trail: it ends where the claws are
        a1 = math.degrees(math.atan2(hand[1] - shN_[1], hand[0] - shN_[0])); sm = P['smear']
        arc_smear(cv, shN_, math.hypot(hand[0] - shN_[0], hand[1] - shN_[1]) + 13, (a1 - sm[0], a1, sm[2]), G, wid=0.3)
    if P.get('lit', 0) > 0.5 and g >= 150:                          # the dust march: the plain rises about it
        k = (g - 140) / 95.0
        for j in range(3):
            c = (Bp[0] - 34 + 34 * j + 3 * sn(j * 2.0), -1); puff(cv, c, (7 + 5 * k) * (1 - 0.15 * abs(j - 1)), PALEDUST if j % 2 else DUSTDARK, seed=20 + j, bias=-0.08)
        motes(cv, [(Bp[0] - 40 + 13 * j + 4 * sn(j * 1.3), -14 - (9 + 26 * k) * ((j * 5) % 4) / 3.0) for j in range(7)], G, 1.1)
    cv.glowc = GLOWC['glowred']; cv.glowa = g
    b.points = dict(tip=rot((14, 0), a, hand), hand=hand, head=xc, chest=cl(0, 0.5), eye=fp(9, 0), spear=pp(0, PL + 24))
    return b

def _st(hip=(0, 0), lean=2, grip=(34, -74), off=(-24, -72), mouth=0.3, sway=0.0, **kw):
    d = dict(hip=hip, lean=lean, grip=grip, off=off, mouth=mouth, sway=sway, dead=0, lit=0, cl=72.0); d.update(kw); return d

STANDARD_POSES = dict(
    guard=_st(),
    wind=_st(hip=(-6, -6), lean=-14, grip=(-30, -150), off=(-38, -84), mouth=0.7, sway=0.8),
    swing=_st(hip=(2, -10), lean=6, grip=(34, -150), off=(-22, -96), mouth=0.9, sway=-0.5),
    hit=_st(hip=(10, 0), lean=24, grip=(92, -46), off=(8, -120), mouth=1.0, sway=-1.2),
    back=_st(hip=(6, 0), lean=12, grip=(62, -56), off=(-10, -84), mouth=0.6, sway=-0.4),
    cast=_st(hip=(0, 0), lean=-3, grip=(46, -132), off=(-50, -128), mouth=1.0, sway=0.5, lit=1),
    hurt=_st(hip=(-10, -3), lean=-24, grip=(-6, -40), off=(-70, -96), mouth=0.8, sway=1.3),
    dash=_st(hip=(12, -9), lean=34, grip=(88, -92), off=(70, -70), mouth=0.8, sway=-1.5),
    block=_st(hip=(-2, 0), lean=-2, grip=(28, -96), off=(22, -70), mouth=0.1, sway=0.1),
    kneel=_st(hip=(0, 0), lean=30, grip=(78, -8), off=(40, -6), mouth=0.15, sway=0.3, cl=60.0),
    down=_st(hip=(-84, -3), lean=88.5, grip=(30, -4), off=(10, -4), mouth=0.0, dead=1),
    smear_swing=(80, 0, 0.8), smear_hit=(95, 0, 1.1),
)

THE_STANDARD = dict(stance='custom', glow='glowred', pal=P(glow='glowred'), builder=standard, poses=STANDARD_POSES, bob=1.4,
    portrait=portrait_of(standard, _st(), (6, -100), 0.6, at=(0.47, 0.52)),
    canvas=dict(W=640, H=480, ox=300, gy=420, k=1.38), body_box=dict(top=226, w=96, cx=0, cy=120))

# =====================================================================================
# Marshal Roderic, the Last March: an old marshal in battered parade armour who will not halt
# =====================================================================================
COATRED = ramp('#16060c', '#2a0a14', '#44101e', '#62182a', '#822438', '#a2364a', '#c05464')      # a campaign coat, long faded
PARADE = ramp('#101019', '#1b1c2a', '#2a2c40', '#3e4258', '#585e78', '#7a829c', '#a6aec4', '#d6dcea')   # parade steel, dulled
RZ = 1.72

def w_sabre(f, L=64):
    """a long cavalry sabre, its edge lit; when he gives the order, the light runs out past its point"""
    w_sword(f, L=L, wide=2.7, glow=not f.P.get('dead'), guard=5.2, curve=0.7)
    cv, wp = f.cv, f.wp
    cv.add(cv.um([ribbon([wp(4.4, 3.0), wp(3.0, 8.0), wp(-4.6, 8.2), wp(-9.0, 2.4)], [1.2, 1.3, 1.3, 1.1])]), f.pal('trim'), round=2, bias=-0.02, noise=0)        # the knuckle bow
    k0 = wp(-9, 1)
    cv.add(cv.um([ribbon([k0, (k0[0] - 1 + f.w * 2, k0[1] + 6), (k0[0] - 2 + f.w * 3 + 0.8 * f.sn(1), k0[1] + 12)], [0.8, 1.6, 0.4])]), f.pal('plume'), round=1, bias=0, noise=0.08)   # the sword knot
    g = f.P.get('glow', 0)
    if f.P.get('order', 0) > 0.5 and g >= 190:
        k = (g - 180) / 55.0; c = 0.7 * 12
        cv.add(cv.um([[wp(L - 16, -c * 0.8), wp(L + 8, -c - 1.6), wp(L + 14 + 22 * k, -c - 1.0), wp(L + 8, -c + 1.4)]]), f.pal('glow'), line=False, emissive=True)
        motes(cv, [wp(L + 10 + 9 * j, -c - 5 + 9 * (j % 2) + 2 * f.sn(j)) for j in range(1 + int(k * 3))], f.pal('glow'), 0.8)

def marshal_shield(f, pal='shield'):
    """a tower shield as tall as a soldier: hacked, studded, the regiment's sun all but gone from it"""
    cv = f.cv; c = f.g2
    def sp(x, y): return (c[0] + x, c[1] + y)
    m = cv.um([spline([sp(-11.5, -29), sp(0, -32.5), sp(11.5, -29), sp(13, -10), sp(13, 12), sp(11, 24), sp(0, 31), sp(-11, 24), sp(-13, 12), sp(-13, -10)], 6)])
    SF = cv.fr(c, 0)
    cv.add(m, f.pal(pal), round=10, contrast=1.05, bias=-0.1, frame=SF, noise=0.1, nscale=5)
    inner = ndi.binary_erosion(m, iterations=3)
    cv.add(cv.um([[sp(-1.6, -33), sp(1.6, -33), sp(1.6, 31), sp(-1.6, 31)], [sp(-14, -12), sp(14, -12), sp(14, -9), sp(-14, -9)]]) & inner, f.pal('steel'), line=False, round=2, bias=-0.16, noise=0.06)
    rays = []
    for i in range(12):
        a = i * math.pi / 6; r0, r1 = 6.0, (10.6 if i % 2 == 0 else 8.4)
        rays.append([sp(math.cos(a - 0.2) * r0, -10.5 + math.sin(a - 0.2) * r0), sp(math.cos(a) * r1, -10.5 + math.sin(a) * r1), sp(math.cos(a + 0.2) * r0, -10.5 + math.sin(a + 0.2) * r0)])
    sun = (cv.um(rays, [(*sp(0, -10.5), 4.6)]) & ~cv.um(circles=[(*sp(0, -10.5), 2.4)]))
    cx, cy = cv.T(c); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    worn = vnoise((xx - cx) / 4.6, (yy - cy) / 4.6, 12) > -0.12
    cv.add(sun & inner & worn, f.pal('trim'), line=False, round=2, bias=-0.02, noise=0.08, frame=SF)
    cv.add(cv.um([[sp(-9, 6), sp(-7.6, 5.4), sp(4, 17), sp(2.8, 18)], [sp(5, -24), sp(6, -24.6), sp(10, -17), sp(9, -16.4)], [sp(-10, -22), sp(-9, -22.6), sp(-6, -19), sp(-7, -18.4)]]) & inner, [f.pal(pal)[0]], line=False)   # old cuts
    cv.add(m & ~inner, f.pal('steel'), line=True, round=2, bias=-0.1, noise=0.06)
    studs = [(x, y) for x in (-9.6, 9.6) for y in (-24, -4, 10, 20)] + [(0, -29), (0, 27)]
    cv.add(cv.um(circles=[(*sp(x, y), 1.3) for (x, y) in studs]) & m, f.pal('trim'), line=False, bias=0.1, noise=0)
    return m

def medals(f):
    """a breast of decorations: ribbons and discs in two rows, a sash across them"""
    cv, tor = f.cv, f.tor; bk, TL = f.bk, f.TL
    a, b = tor(-5.6 * bk, -TL + 4.4), tor(8.2 * bk, -7.5)
    cv.add(cv.um([[a, (a[0] + 3.4, a[1] - 1.0), (b[0] + 1.4, b[1] - 2.2), (b[0] - 1.6, b[1] + 1.6)]]), f.pal('sash'), round=2, bias=-0.06, noise=0.05, cast=False)
    for (x, y) in [(2.2, -TL + 8.6), (5.0, -TL + 8.9), (7.6, -TL + 9.6), (3.4, -TL + 13.4), (6.4, -TL + 13.9)]:
        q = tor(x * bk * 0.9, y)
        cv.add(cv.um([[(q[0] - 0.9, q[1] - 2.4), (q[0] + 0.9, q[1] - 2.4), (q[0] + 0.9, q[1]), (q[0] - 0.9, q[1])]]), [f.pal('plume')[4]], line=False, cast=False)
        cv.add(cv.um(circles=[(q[0], q[1] + 1.0, 1.25)]), [f.pal('trim')[5]], line=False, cast=False)

def epaulette(f):
    """gold fringe under the near shoulder plate"""
    cv = f.cv; s0 = f.shN
    for i in range(5):
        x = s0[0] - 6.4 + i * 2.6
        cv.add(cv.um([[(x, s0[1] + 3.5), (x + 1.7, s0[1] + 3.5), (x + 1.5 + f.w, s0[1] + 9.5 + 0.6 * f.sn(i)), (x + 0.2 + f.w, s0[1] + 9.5 + 0.6 * f.sn(i))]]), f.pal('trim'), round=1, bias=-0.08, noise=0.04)

def coat_skirts(f, pal='cloth'):
    """the long coat's skirts, open at the front, down to the boots"""
    cv, tor, hip, w, ph = f.cv, f.tor, f.hip, f.w, f.ph; bk = f.bk
    a, b = tor(-8 * bk, -6), tor(1.5, -3.6)
    lie = min(1.0, max(0.0, (abs(math.degrees(f.la)) - 40) / 30))
    L = min(37.0, -hip[1] - 5) * (1 - 0.4 * lie)
    back = [a, b, (b[0] - 1 - w * 2, b[1] + L * 0.5), (hip[0] - 3 - w * 4 + 1.2 * f.sn(1), min(-1.5, hip[1] + L))]
    back += ragged(back[-1], (hip[0] - 24 - w * 7 + 2 * f.sn(2), min(-1.5, hip[1] + L - 1)), 4, 4.6, 91, (0.2, -1))[1:] + [(hip[0] - 17 - w * 3, hip[1] + L * 0.4)]
    m = cv.um([back])
    cv.add(m, f.pal(pal, True), round=6, bias=-0.04, frame=cv.fr(hip, 0), noise=0.08, folds=[(math.radians(8), 0.6, 0.14, ph), (math.radians(-10), 0.33, 0.07, 1)])
    cv.add(band(m, -1, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.16, noise=0.08)

def coat_front(f, pal='cloth'):
    """the coat's front skirt over the near thigh, and its high collar"""
    cv, tor, hip, w, ph, N = f.cv, f.tor, f.hip, f.w, f.ph, f.neck; bk = f.bk
    lie = min(1.0, max(0.0, (abs(math.degrees(f.la)) - 40) / 30))
    L = min(31.0, -hip[1] - 7) * (1 - 0.5 * lie)
    a, b = tor(-3.6 * bk, -4), tor(8.4 * bk, -3.6)
    pts = [a, b, (b[0] + 3.5 + w * 2 + 0.8 * f.sn(.4), b[1] + L * 0.5), (b[0] + 4.5 + w * 4 + 1.2 * f.sn(1.0), min(-1.5, b[1] + L)), (a[0] - 1 + w * 4 + 1.2 * f.sn(1.8), min(-1.5, a[1] + L + 1.5)), (a[0] - 1.6, a[1] + L * 0.4)]
    m = cv.um([pts])
    cv.add(m, f.pal(pal), round=6, bias=-0.12, frame=cv.fr(a, 0), noise=0.08, folds=[(0.12, 0.55, 0.1, ph + 1)])
    cv.add(band(m, 1, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.06)
    for k in range(3):
        q = (b[0] - 2.6 + (w * 3 + 3.0) * (k + 0.6) / 4, b[1] + L * (0.18 + 0.2 * k))
        cv.add(cv.um(circles=[(q[0], q[1], 1.15)]) & m, [f.pal('trim')[5]], line=False, cast=False)
    col = cv.um([spline([(N[0] - 8.6, N[1] + 3.4), (N[0] - 8.0, N[1] - 5.6), (N[0] - 2, N[1] - 6.6), (N[0] + 4.6, N[1] - 3.6), (N[0] + 6.6, N[1] + 3), (N[0] - 1, N[1] + 5.6)], 5)])
    cv.add(col, f.pal(pal), round=4, bias=-0.04, frame=cv.fr(N, 0), noise=0.05)
    cv.add(band(col, 0, -1, 2) & col, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)

def parade_helm(f):
    """an open parade helm: a gold comb, a long horsehair plume; under it white hair and one lit eye"""
    cv, hd, w = f.cv, f.hd, f.w; A = f.pal('armor'); dead = f.P.get('dead', 0) > 0.5
    root = hd(-1.0, -17.5)
    for i, (ln, dy, wd, o, bi) in enumerate([(0.8, 6.0, 3.6, 1.2, -0.2), (1.0, 0.0, 5.0, 0.0, -0.08)]):
        cs = [root, (root[0] - 8 * ln + w * 3, root[1] - 6 + dy * 0.2 + 1.2 * f.sn(.4 + o)), (root[0] - 22 * ln + w * 6, root[1] - 3 + dy * 0.6 + 2.2 * f.sn(1.3 + o)),
              (root[0] - 35 * ln + w * 9, root[1] + 7 + dy + 3.0 * f.sn(2.2 + o)), (root[0] - 44 * ln + w * 11, min(-1.5, root[1] + 22 + dy + 3.6 * f.sn(3.0 + o)))]
        cv.add(cv.um([ribbon(cs, [2.2, wd, wd * 1.1, wd * 0.8, 0.3])]), f.pal('plume'), round=4, bias=bi, noise=0.14, nscale=2.4, frame=cv.fr(root, 0),
               folds=[(math.radians(82), 0.9, 0.13, i * 2.0 + f.ph * 0.5)])
    # white hair at the nape and the temple
    cv.add(cv.um([spline([hd(-3.6, -4), hd(-10.6, -3), hd(-11.6, 4), hd(-9.6, 9.4), hd(-5.6, 7), hd(-3.6, 2)], 5)]), f.pal('hair'), round=4, bias=-0.06, noise=0.1, nscale=2.4, frame=f.HF)
    if dead: cv.add(cv.um([[hd(4.4, -2.5), hd(7.9, -2.8), hd(7.9, -0.3), hd(4.4, -0.1)]]), [f.pal('skin')[1]], line=False)
    cv.add(cv.um([spline([hd(5.6, 3.0), hd(9.9, 3.2), hd(11.4, 5.4), hd(10.4, 8.6), hd(8.6, 7.0), hd(6.2, 5.4)], 4)]), f.pal('hair'), round=2, bias=0.08, noise=0.04)                  # the moustache
    dome = cv.um([spline([hd(9.4, -6.2), hd(7.4, -12.0), hd(0.5, -15.4), hd(-7.4, -13.4), hd(-11.6, -6.6), hd(-11.0, -2.4), hd(-4, -4.4), hd(2, -5.8)], 6)])
    cv.add(dome, A, round=7, contrast=1.25, bias=-0.02, frame=f.HF, noise=0.06)
    cv.add(band(dome, 0, 1, 2) & dome, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    cv.add(cv.um([spline([hd(8.4, -6.6), hd(12.6, -5.0), hd(12.2, -3.6), hd(7.6, -4.9)], 4)]), f.pal('trim'), round=2, bias=-0.04, noise=0)                              # the peak
    comb = cv.um([spline([hd(7.6, -11.6), hd(3.4, -17.0), hd(-2.6, -19.2), hd(-8.6, -16.0), hd(-11.2, -9.0), hd(-8.6, -11.6), hd(-2.6, -14.6), hd(3.0, -13.0)], 5)])
    cv.add(comb, f.pal('trim'), round=3, bias=-0.06, noise=0.05, frame=f.HF)
    cv.add(cv.um([spline([hd(-3.4, -3.6), hd(-0.6, -4.0), hd(0.2, 2.6), hd(-1.2, 6.6), hd(-3.6, 5.0)], 4)]), A, round=3, bias=0.0, noise=0.05, frame=f.HF)               # the cheek plate
    cv.add(cv.um(circles=[(*hd(-1.8, -1.6), 1.0 * f.hs)]), [f.pal('trim')[5]], line=False, cast=False)

def roderic(cv, spec, P, ph=0.0):
    if P.get('bust'): return kit.figure(cv, spec, P, ph)
    k0 = cv.k; cv.frame(cv.ox, cv.gy, k0 * RZ); cv.ps = 1.5
    f = kit.figure(cv, spec, P, ph)
    g = P.get('glow', 0)
    if P.get('order', 0) > 0.5 and g >= 190:                          # the Last March: the ground answers him
        k = (g - 180) / 55.0
        motes(cv, [(f.hip[0] - 26 + 11 * j + 3 * math.sin(ph + j), -3 - (6 + 20 * k) * ((j * 3) % 5) / 4.0) for j in range(7)], REDL, 0.7)
    cv.frame(cv.ox, cv.gy, k0)
    fl = int(cv.gy + 12)                                              # nothing of him hangs under the floor
    for p in cv.parts: p['mask'][fl:] = False
    f.points = {k: (v[0] * RZ, v[1] * RZ) for k, v in f.points.items()}
    if P.get('dead'): cv.glowa = 0
    return f

_S = stances.SHIELD
RODERIC_POSES = dict(_S,
    guard=dict(hip=(0, -45), lean=5, footF=(21, F), footB=(-25, F), head=0, grip=(-15, -40), wang=-118, lead=None, off=(18, -43), sway=0.0, order=0),
    wind=dict(hip=(-5, -46), lean=-6, footF=(19, F), footB=(-26, F), head=4, grip=(-20, -64), wang=-150, lead=None, off=(14, -44), sway=0.7, order=0),
    swing=dict(hip=(5, -44), lean=14, footF=(27, F), footB=(-26, F), head=-2, grip=(6, -70), wang=-66, lead=None, off=(9, -42), sway=-0.5, order=0),
    hit=dict(hip=(10, -40), lean=26, footF=(31, F), footB=(-26, F), head=-8, grip=(28, -42), wang=22, lead=None, off=(4, -40), sway=-1.1, order=0),
    back=dict(hip=(5, -43), lean=14, footF=(27, F), footB=(-26, F), head=-3, grip=(16, -38), wang=34, lead=None, off=(10, -42), sway=-0.3, order=0),
    cast=dict(hip=(-1, -46), lean=2, footF=(20, F), footB=(-23, F), head=-6, grip=(21, -66), wang=-16, lead=None, off=(13, -44), sway=0.5, order=1),
    hurt=dict(hip=(-8, -44), lean=-13, footF=(15, F), footB=(-30, F), head=12, grip=(-17, -38), wang=62, lead=None, off=(8, -50), sway=1.2, order=0),
    dash=dict(hip=(8, -39), lean=28, footF=(28, F), footB=(-35, -8), head=-12, grip=(-14, -36), wang=152, lead=None, off=(25, -42), sway=-1.4, order=0),
    block=dict(hip=(-2, -40), lean=9, footF=(22, F), footB=(-28, F), head=3, grip=(-13, -36), wang=48, lead=None, off=(24, -40), sway=0.1, order=0),
    kneel=dict(hip=(-6, -27), lean=20, footF=(17, F), footB=(-25, -3), head=22, grip=(17, -34), wang=82, lead=None, off=(20, -30), sway=0.3, order=0),
    down=dict(hip=(-8, -9), lean=-82, footF=(32, -3), footB=(24, -3.5), head=-6, grip=(-4, -5), wang=8, lead=None, off=(-32, -5), sway=0.0, order=0, dead=1),
    smear_swing=(-175, -66, 0.6), smear_hit=(-100, 26, 0.9),
)

def roderic_portrait(spec, k, W, H):
    sp = dict(spec); sp['weapon'] = None; sp['mid'] = [medals]
    Pz = dict(hip=(0, -45), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, -20), wang=90, lead=None, off=(4, -18), sway=0.25, bust=1, glow=140)
    kk = k * 0.9; cv = Cv(W, H); cv.ps = k / 1.38
    cv.frame(W * 0.47, H * 0.72 + (45 + 31) * kk, kk)
    f = kit.figure(cv, sp, Pz, 0.9)
    return render(cv, scale=1), cv.T(f.points['eye'])

RODERIC = dict(stance='shield', poses=RODERIC_POSES, builder=roderic, glow='glowred', portrait=roderic_portrait,
    pal=P(armor=PARADE, cloth=COATRED, sleeve=COATRED, trim=WORNGOLD, skin='skin', hair='hwhite', steel='steel', leather='leather', suit='suit', legs='night', boot='leather',
          glove='leather', wood='wood', plume=BANNER, sash=NIGHTLAC, shield=COATRED, glow='glowred'),
    cape=('cloak', P(pal='cloth', L=0.7, flow=0.3, teeth=7, shreds=False, seed=97)), hair='bald', body=('heavy', {}), weapon=(w_sabre, {}),
    arms='plate', pauldron='round', legs='greaves', face=P(eye='glow', glow=True, beard='hair', scar=True), belt=P(pouch=False),
    behind=[coat_skirts], mid=[coat_front, medals, marshal_shield], headgear=[parade_helm], front=[epaulette],
    build=P(bulk=1.26, shoulders=1.34, head=1.02, torso=31, thigh=26, shin=26, uarm=16, farm=15),
    canvas=dict(W=760, H=520, ox=340, gy=450, k=1.38), body_box=dict(top=276, w=150, cx=6, cy=140))

CAST = dict(dust_rider=DUST_RIDER, banner_ghoul=BANNER_GHOUL, war_drum=WAR_DRUM, the_standard=THE_STANDARD, iron_horse=IRON_HORSE, roderic=RODERIC)
