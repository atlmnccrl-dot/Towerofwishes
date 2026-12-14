# The Starless Steppe: an army that marches forever. Dust-sand, rust, night blue, worn gold, felt and fur.
from kit import *
import kit, stances

def P(**kw): return kw

# ---- colours of the steppe ---------------------------------------------------------------------------
DUST = ramp('#2c1f22', '#48322e', '#69493a', '#8c6648', '#ae875c', '#cba978', '#e6cf9e')          # felt, dry grass
FELT = ramp('#141526', '#1f2238', '#2c3150', '#3b4368', '#4f5a82', '#6a779c', '#8e9bb8')          # night-blue felt
OXRED = ramp('#22090f', '#3e0f17', '#621821', '#89242a', '#b03a34', '#d05c44', '#ec8a62')         # lacquer and plumes
WORN = ramp('#33200f', '#573816', '#80561d', '#ab7b2a', '#d0a244', '#ecc870', '#fbe9a8')          # worn gold
DUN = ramp('#2a1a1c', '#44282a', '#66402f', '#8a5c3a', '#ad7c4c', '#c99c66', '#e2bd8a')           # a dun horse's coat
MANE = ramp('#0d0a12', '#18121c', '#261b26', '#382832', '#4e3a40', '#6a5254')                     # mane, tail, stockings
DRUMHEAD = ramp('#4a3a36', '#6e5848', '#94795e', '#b89c7a', '#d8c09a', '#f0e0bc', '#fff6dc')

def lit_step(f, k=165): return f.P.get('glow', 0) >= k      # the frames the game shows as the blow lands (and the cast)

# =====================================================================================
# Asha: a sabre rider on foot
# =====================================================================================
def fur_cap(f, pal='cap', fur='fur', knob='trim'):
    """a round felt cap with a wide fur band and a small knob on the crown"""
    cv, hd = f.cv, f.hd
    dome = cv.um([spline([hd(8.2, -7), hd(6.4, -12.6), hd(-1, -15.6), hd(-8.6, -13), hd(-11.4, -7), hd(-2, -6)], 6)])
    cv.add(dome, f.pal(pal), round=6, bias=-0.06, frame=f.HF, noise=0.06, folds=[(math.radians(75), 0.9, 0.07, 0.4)])
    cv.add(cv.um(circles=[(*hd(-1.6, -16.4), 1.7 * f.hs)]), f.pal(knob), round=2, bias=0.0, noise=0)
    ring = spline([hd(10.2, -8.4), hd(10.4, -5.0), hd(3, -3.9), hd(-6, -3.4), hd(-12.6, -4.2), hd(-13.2, -8.2), hd(-6, -9.4), hd(3, -9.8)], 4)
    cv.add(cv.um([jag(ring, 1.7, 7)]), f.pal(fur), round=3, bias=-0.08, noise=0.22, nscale=2.2, seed=4, frame=f.HF, dither=0.08)
    flap = cv.um([jag(spline([hd(-6.4, -4.4), hd(-3.6, -4.0), hd(-3.6, 2.0), hd(-5.8, 4.0), hd(-8.4, 1)], 4), 1.0, 9)])     # the ear flap
    cv.add(flap, f.pal(fur), round=3, bias=-0.14, noise=0.2, nscale=2.2, seed=6, frame=f.HF, dither=0.08)

def braid(f, pal='hair', tie='cloth', L=1.0):
    """one long braid down the back, a cloth tie at its end; it swings with the body"""
    cv, hd, w = f.cv, f.hd, f.w
    root = hd(-8.6, 1.0)
    cs = [root, (root[0] - 7 + w * 3, root[1] + 9 * L + 1.0 * f.sn(.4)), (root[0] - 12 + w * 6, root[1] + 22 * L + 1.8 * f.sn(1.2)),
          (root[0] - 14 + w * 9 + 1.6 * f.sn(2.0), root[1] + 35 * L), (root[0] - 17 + w * 12 + 2.6 * f.sn(2.7), root[1] + 46 * L)]
    C = spline(cs, 6, closed=False)
    cv.add(cv.um([ribbon(cs, [2.1, 2.3, 2.1, 1.8, 1.0])]), f.pal(pal), round=3, bias=-0.02, noise=0.05, frame=cv.fr(root, 0),
           folds=[(math.radians(92), 1.7, 0.2, 0.0)])
    t = C[-4]; e = C[-1]
    cv.add(cv.ulimb(t, C[-3], 2.3, 2.3), f.pal(tie), round=2, bias=0.0, noise=0)
    cv.add(cv.um([[(e[0] - 1.6, e[1] - 1), (e[0] + 1.8, e[1] - 1.4), (e[0] + 0.6, e[1] + 4.6), (e[0] - 2.6, e[1] + 4.2)]]), f.pal(pal), round=2, bias=-0.1, noise=0.04)

def sash(f, pal='sash', tails=True):
    """a wide cloth sash over the belt, knotted at the back with two short tails"""
    cv, tor, w = f.cv, f.tor, f.w; bk = f.bk
    m = cv.um([spline([tor(-7.4 * bk, -8.2), tor(8.2 * bk, -7.6), tor(8.4 * bk, -2.2), tor(-7.4 * bk, -2.6)], 4)])
    if tails:
        k = tor(-7.2 * bk, -5.2)
        for i, (dx, dy, o) in enumerate([(-9, 9, 0.6), (-5, 13, 1.7)]):
            cs = [k, (k[0] + dx * 0.5 + w * 2, k[1] + dy * 0.5), (k[0] + dx + w * 4 + 1.2 * f.sn(o), k[1] + dy)]
            cv.add(cv.um([ribbon(cs, [2.2, 2.2, 0.5])]), f.pal(pal, True), round=2, bias=-0.1, noise=0.04)
    cv.add(m, f.pal(pal), round=3, bias=-0.06, frame=f.TF, noise=0.05, folds=[(math.radians(8), 1.5, 0.1, 0.0)])

ASHA_POSES = dict(stances.SWORD,
    guard=dict(hip=(0, -38), lean=14, footF=(25, stances.F), footB=(-27, stances.F), head=-2, grip=(13, -45), wang=-34, lead=None, off=(-9, -30), sway=0.0),
    back=dict(hip=(5, -36), lean=22, footF=(30, stances.F), footB=(-28, stances.F), head=-4, grip=(22, -36), wang=24, lead=None, off=(-9, -30), sway=-0.4),
    block=dict(hip=(-3, -36), lean=6, footF=(22, stances.F), footB=(-28, stances.F), head=4, grip=(13, -50), wang=-78, lead=None, off=(8, -38), sway=0.2),
)

ASHA = dict(stance='sword', poses=ASHA_POSES, glow='glowred',
    pal=P(armor='rust', sleeve='rust', cloth=OXRED, sash=WORN, trim='trim', skin='skintan', hair='hblack', steel='steel', leather='leather', suit='suit',
          legs='night', boot='leather', glove='leather', fur='furtan', cap=FELT, glow='glowred', eye='hbrown'),
    hair='bob', behind=[lambda f: braid(f)], body=('leather', {}), flaps=P(pal='armor', L=1.75), tail=(True, P(pal='armor', L=1.05, seed=27)),
    weapon=('sword', P(L=60, wide=2.3, curve=0.85, glow=True, guard=4.4)), collar=('fur', P(pal='fur', size=0.72, seed=3)),
    arms='sleeve', pauldron='pad', legs='boots', kneepad=False, face=P(eye='eye'), belt=P(pouch=False),
    mid=[lambda f: sash(f)], headgear=[lambda f: fur_cap(f)], build=P(bulk=0.96, shoulders=0.95))

# =====================================================================================
# Ilsabet: a field surgeon
# =====================================================================================
def w_lancet(f, L=54):
    """a long thin surgeon's blade with a small cup guard; its point carries the light"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-6.5), wp(2), 1.2, 1.2), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-7.8, 0), 1.8)]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.um([spline([wp(1.4, -4.4), wp(5.4, -3.2), wp(6.6, 0), wp(5.4, 3.2), wp(1.4, 4.4), wp(3.2, 0)], 4)]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    blade = cv.um([[wp(5, -1.15), wp(L * 0.72, -0.95), wp(L, 0), wp(L * 0.72, 0.95), wp(5, 1.15)]])
    cv.add(blade, f.pal('steel'), round=2, contrast=1.2, bias=0.08, frame=f.WF, noise=0)
    cv.add(cv.um([[wp(L * 0.6, -1.0), wp(L + 0.6, 0), wp(L * 0.6, 0.15)]]), f.pal('glow'), line=False, emissive=True)
    if f.P.get('flash', 0) > 0.5 and lit_step(f):                 # the thrust: a needle of light past the point
        cv.add(cv.um([[wp(L - 34, -0.4), wp(L + 6, -1.5), wp(L + 22, 0), wp(L + 6, 1.5), wp(L - 34, 0.6)]]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L, 0); f.reach = L + 2

def cloth_mask(f, pal='mask'):
    """a cloth tied over the mouth and nose"""
    cv, hd = f.cv, f.hd
    cv.add(cv.um([[hd(3.6, 1.1), hd(-4.4, -0.3), hd(-4.4, 1.0), hd(3.6, 2.6)]]), [f.pal(pal)[2]], line=False)
    m = cv.um([spline([hd(3.0, 1.0), hd(8.6, 0.4), hd(10.4, 1.9), hd(9.2, 5.2), hd(7.2, 8.9), hd(2.2, 9.3), hd(-1.4, 6.4)], 5)])
    cv.add(m, f.pal(pal), round=3, bias=-0.02, frame=f.HF, noise=0.03, folds=[(math.radians(20), 1.3, 0.07, 0.0)])
    kn = hd(-5.0, 0.4)
    for dx, dy, o in [(-5, 3.4, 0.5), (-3.2, 6.2, 1.5)]:
        cv.add(cv.um([ribbon([kn, (kn[0] + dx * 0.5, kn[1] + dy * 0.5), (kn[0] + dx + f.w * 2 + 0.8 * f.sn(o), kn[1] + dy)], [1.1, 1.0, 0.3])]), f.pal(pal), round=1, bias=-0.1, noise=0)

def satchel(f, pal='bag'):
    """a surgeon's bag on the hip, a lit vial in its loop"""
    cv, tor = f.cv, f.tor
    c = tor(-7.5 * f.bk, 2.5)
    def sp(x, y): return (c[0] + x, c[1] + y)
    bag = cv.um([spline([sp(-6, -4.5), sp(5.5, -4.5), sp(6.6, 5), sp(4.6, 8.4), sp(-5, 8.4), sp(-7, 5)], 4)])
    cv.add(bag, f.pal(pal), round=4, bias=-0.04, noise=0.08, nscale=3)
    flap = cv.um([spline([sp(-6.4, -5.2), sp(5.9, -5.2), sp(6.2, 0.2), sp(0, 2.4), sp(-6.6, 0.2)], 4)])
    cv.add(flap, f.pal(pal), round=3, bias=0.06, noise=0.06)
    cv.add(cv.um([[sp(-1.2, 0.2), sp(1.2, 0.2), sp(1.2, 3.2), sp(-1.2, 3.2)]]), f.pal('trim'), round=1, bias=0.0, noise=0)
    cv.add(cv.um([[sp(6.4, -2.4), sp(8.6, -2.4), sp(8.6, 4.4), sp(6.4, 4.4)]]), f.pal('glow'), line=False, emissive=True)     # the vial
    cv.add(cv.um([[sp(6.2, -3.6), sp(8.8, -3.6), sp(8.8, -2.4), sp(6.2, -2.4)]]), [f.pal('leather')[3]], line=False)

def rolled_sleeves(f):
    """the forearms bare, the sleeve rolled to the elbow (drawn over the kit's sleeve)"""
    cv = f.cv; bk = f.bk; elN, g1 = f.elN, f.g1
    fa = math.atan2(g1[1] - elN[1], g1[0] - elN[0]); Sk = f.pal('skin')
    cv.add(cv.ulimb(rot((2.6, 0), fa, elN), g1, 3.3 * bk, 2.9 * bk), Sk, round=4, bias=-0.1, noise=0.03)
    cv.add(cv.um(circles=[(*g1, 3.1 * bk)]), Sk, round=3, bias=-0.04, noise=0)
    cv.add(cv.ulimb(rot((-0.6, 0), fa, elN), rot((3.2, 0), fa, elN), 4.5 * bk, 4.3 * bk), f.pal('sleeve'), round=2, bias=0.08, noise=0.04)

ILSABET_POSES = dict(stances.SWORD,
    guard=dict(hip=(0, -41), lean=3, footF=(19, stances.F), footB=(-17, stances.F), head=0, grip=(15, -47), wang=-7, lead=None, off=(-9, -34), sway=0.0),
    wind=dict(hip=(-4, -41), lean=-4, footF=(17, stances.F), footB=(-19, stances.F), head=3, grip=(-6, -52), wang=-12, lead=None, off=(8, -46), sway=0.6),
    swing=dict(hip=(3, -39), lean=8, footF=(24, stances.F), footB=(-20, stances.F), head=0, grip=(10, -52), wang=-5, lead=None, off=(-6, -38), sway=-0.3),
    hit=dict(hip=(11, -33), lean=24, footF=(37, stances.F), footB=(-27, stances.F), head=-8, grip=(38, -47), wang=1, lead=None, off=(-16, -40), sway=-1.2, flash=1),
    back=dict(hip=(5, -37), lean=12, footF=(28, stances.F), footB=(-24, stances.F), head=-3, grip=(22, -46), wang=4, lead=None, off=(-10, -36), sway=-0.4),
    block=dict(hip=(-3, -39), lean=2, footF=(18, stances.F), footB=(-20, stances.F), head=3, grip=(13, -50), wang=-72, lead=None, off=(-6, -36), sway=0.2),
    kneel=dict(hip=(-6, -24), lean=20, footF=(16, stances.F), footB=(-24, -3), head=22, grip=(13, -30), wang=-80, lead=None, off=(-12, -12), sway=0.3),
    smear_swing=None, smear_hit=None,
)

ILSABET = dict(stance='sword', poses=ILSABET_POSES, glow='glowgreen',
    pal=P(armor='bone', sleeve='bone', cloth='bone', mask=ramp('#12202a', '#1b3340', '#27505a', '#387274', '#58988e', '#8cc0ae'), bag='hide', trim='trim',
          skin='skin', hair='hgrey', steel='steel', leather='leather', suit='suit', legs='night', boot='leather', glove='leather', glow='glowgreen', eye='hgrey'),
    hair='bun', body=('leather', {}), flaps=P(pal='armor', L=1.95), tail=(True, P(pal='armor', L=1.1, seed=33)),
    weapon=(w_lancet, {}), arms='sleeve', pauldron=None, legs='boots', kneepad=False, hand='bare', face=P(eye='eye'), belt=P(pouch=False),
    mid=[satchel], headgear=[cloth_mask], front=[rolled_sleeves], build=P(bulk=0.88, shoulders=0.88, torso=29))

# =====================================================================================
# Goran: behind a tower shield
# =====================================================================================
def w_spear(f, L=48, back=22):
    """a short thrusting spear: a leaf head with a lit edge, a horsehair tassel under it"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-back), wp(L), 1.2, 1.15), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    cv.add(cv.um([[wp(-back, -1.7), wp(-back - 5.5, 0), wp(-back, 1.7)]]), f.pal('trim'), round=2, noise=0)
    t0 = wp(L - 3, 1.4)
    cs = [t0, (t0[0] - 3 + f.w * 2, t0[1] + 5), (t0[0] - 5 + f.w * 4 + 1.2 * f.sn(1.0), t0[1] + 10)]
    cv.add(cv.um([ribbon(cs, [1.6, 2.0, 0.4])]), f.pal('plume'), round=2, bias=-0.08, noise=0.1, nscale=2)
    for x0 in (L - 5.5, L - 1.6): cv.add(cv.ulimb(wp(x0), wp(x0 + 1.8), 2.0, 2.0), f.pal('trim'), round=2, bias=-0.02, noise=0)
    head = cv.um([spline([wp(L + 1, -1.5), wp(L + 7, -4.4), wp(L + 21, 0), wp(L + 7, 4.4), wp(L + 1, 1.5)], 5)])
    cv.add(head, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.04)
    core = cv.um([spline([wp(L + 1, -6), wp(L + 7, -6), wp(L + 19.4, -0.6), wp(L + 7, 2.8), wp(L + 1, 0.4)], 5)])
    kit._glow_edge(f, head, core)
    if f.P.get('flash', 0) > 0.5 and lit_step(f):
        cv.add(cv.um([[wp(L - 20, -0.6), wp(L + 22, -2.4), wp(L + 40, 0), wp(L + 22, 2.4), wp(L - 20, 0.8)]]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 20, 0); f.reach = L + 21

def tower_shield(f, pal='shield'):
    """a tall board shield from the shoulder to the shin: iron straps, studs, a worn gold sun"""
    cv = f.cv; c = f.g2
    def sp(x, y): return (c[0] + x, c[1] + y)
    m = cv.um([spline([sp(-10.5, -27.5), sp(0, -30), sp(10.5, -27.5), sp(12, -10), sp(12, 12), sp(10.5, 25.5), sp(0, 27.5), sp(-10.5, 25.5), sp(-12, 12), sp(-12, -10)], 6)])
    SF = cv.fr(c, 0)
    cv.add(m, f.pal(pal), round=10, contrast=1.05, bias=-0.1, frame=SF, noise=0.09, nscale=5)
    inner = ndi.binary_erosion(m, iterations=2)
    for y0 in (-17.5, 15.5):
        cv.add(cv.um([[sp(-13, y0), sp(13, y0), sp(13, y0 + 2.6), sp(-13, y0 + 2.6)]]) & inner, f.pal('steel'), line=False, round=2, bias=-0.16, noise=0.05)
    # the sun: worn away in patches (the wear rides the shield)
    rays = []
    for i in range(12):
        a = i * math.pi / 6; r0, r1 = 6.6, (11.4 if i % 2 == 0 else 9.0); wd = 0.2
        rays.append([sp(math.cos(a - wd) * r0, -1 + math.sin(a - wd) * r0), sp(math.cos(a) * r1, -1 + math.sin(a) * r1), sp(math.cos(a + wd) * r0, -1 + math.sin(a + wd) * r0)])
    sun = (cv.um(rays, [(*sp(0, -1), 4.9)]) & ~cv.um(circles=[(*sp(0, -1), 2.6)])) | cv.um(circles=[(*sp(0, -1), 1.3)])
    cx, cy = cv.T(c); yy, xx = np.mgrid[0:cv.H, 0:cv.W]
    worn = vnoise((xx - cx) / 3.3, (yy - cy) / 3.3, 12) > -0.2
    cv.add(sun & inner & worn, f.pal('sun'), line=False, round=2, bias=-0.04, noise=0.08, frame=SF)
    cv.add(m & ~inner, f.pal('steel'), line=True, round=2, bias=-0.12, noise=0.05)
    studs = [(x, y) for x in (-8.6, 8.6) for y in (-22.5, -4, 9, 22)] + [(0, -24.5), (0, 23.5)]
    cv.add(cv.um(circles=[(*sp(x, y), 1.25) for (x, y) in studs]) & m, f.pal('trim'), line=False, bias=0.1, noise=0)
    return m

def great_helm(f, pal='armor', plume='plume'):
    """a full helm with a lit eye slit and a horsehair plume that streams behind"""
    cv, hd, w = f.cv, f.hd, f.w
    root = hd(-2.0, -14.2)
    for i, (ln, dy, wd, o, bi) in enumerate([(0.82, 5.0, 3.4, 1.2, -0.2), (1.0, 0.0, 4.6, 0.0, -0.08)]):
        cs = [root, (root[0] - 7 * ln + w * 3, root[1] - 7.5 + dy * 0.2 + 1.2 * f.sn(.4 + o)), (root[0] - 21 * ln + w * 6, root[1] - 6 + dy * 0.6 + 2.2 * f.sn(1.3 + o)),
              (root[0] - 35 * ln + w * 9, root[1] + 3 + dy + 3.0 * f.sn(2.2 + o)), (root[0] - 46 * ln + w * 11, root[1] + 16 + dy + 3.6 * f.sn(3.0 + o))]
        cv.add(cv.um([ribbon(cs, [2.0, wd, wd * 1.1, wd * 0.8, 0.3])]), f.pal(plume), round=4, bias=bi, noise=0.14, nscale=2.4, frame=cv.fr(root, 0),
               folds=[(math.radians(82), 0.9, 0.13, i * 2.0 + f.ph * 0.5)])
    m = cv.um([spline([hd(9.6, -6), hd(6.6, -12.6), hd(-1, -14.8), hd(-9, -12.6), hd(-12.2, -4), hd(-11, 5.4), hd(-6.4, 9.8), hd(2, 10.6), hd(8.4, 9.6), hd(11, 4.4), hd(11, -1)], 6)])
    A = f.pal(pal)
    cv.add(m, A, round=8, contrast=1.15, bias=-0.08, frame=f.HF, noise=0.04)
    cv.add(cv.um([[hd(-13, -5.9), hd(11, -6.6), hd(11, -4.6), hd(-13, -3.9)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.08, noise=0.04)
    cv.add(cv.um([[hd(-9.6, -13.4), hd(5.6, -13.6), hd(7.0, -11.8), hd(-10.4, -11.4)]]), f.pal('trim'), round=2, bias=-0.02, noise=0)                   # the crest that holds the plume
    cv.add(cv.um([[hd(2.6, -2.9), hd(11.4, -3.3), hd(11.4, -0.5), hd(2.6, -0.2)]]) & m, [(12, 8, 20)], line=False)                                     # the slit
    cv.add(cv.um([[hd(5.6, -2.4), hd(9.6, -2.6), hd(9.6, -1.1), hd(5.6, -0.9)]]) & m, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[hd(8.2, -4.6), hd(9.6, -4.6), hd(9.9, 9.4), hd(8.4, 9.6)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.03)         # the nose bar
    for x in (2.6, 4.4, 6.2): cv.add(cv.um([[hd(x, 2.4), hd(x + 0.8, 2.4), hd(x + 0.8, 6.6), hd(x, 6.6)]]) & m, [A[0]], line=False)                    # breaths
    cv.add(band(m, 0, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)

GORAN_POSES = dict(stances.SHIELD,
    guard=dict(hip=(0, -39), lean=8, footF=(22, stances.F), footB=(-26, stances.F), head=0, grip=(-9, -53), wang=-3, lead=None, off=(18, -37), sway=0.0),
    wind=dict(hip=(-5, -40), lean=-2, footF=(20, stances.F), footB=(-26, stances.F), head=4, grip=(-20, -59), wang=-7, lead=None, off=(15, -38), sway=0.7),
    swing=dict(hip=(4, -38), lean=12, footF=(27, stances.F), footB=(-26, stances.F), head=-1, grip=(-6, -61), wang=-2, lead=None, off=(12, -37), sway=-0.5),
    hit=dict(hip=(10, -35), lean=24, footF=(31, stances.F), footB=(-26, stances.F), head=-7, grip=(19, -57), wang=5, lead=None, off=(9, -35), sway=-1.1, flash=1),
    back=dict(hip=(5, -37), lean=14, footF=(27, stances.F), footB=(-26, stances.F), head=-3, grip=(4, -54), wang=1, lead=None, off=(13, -36), sway=-0.3),
    dash=dict(hip=(8, -33), lean=28, footF=(28, stances.F), footB=(-34, -8), head=-12, grip=(-8, -46), wang=-2, lead=None, off=(24, -36), sway=-1.4),
    block=dict(hip=(-2, -35), lean=10, footF=(22, stances.F), footB=(-28, stances.F), head=2, grip=(-11, -42), wang=-82, lead=None, off=(23, -38), sway=0.1),
    kneel=dict(hip=(-6, -24), lean=20, footF=(16, stances.F), footB=(-24, -3), head=22, grip=(-2, -32), wang=-86, lead=None, off=(18, -27), sway=0.3),
    smear_swing=None, smear_hit=None,
)

GORAN = dict(stance='shield', poses=GORAN_POSES, glow='glowwhite',
    pal=P(armor='navy', cloth=OXRED, plume=OXRED, shield=FELT, sun=WORN, trim=WORN, skin='skintan', hair='hblack', steel='steel', leather='leather', suit='suit',
          wood='wood', glow='glowwhite'),
    hair='bald', body=('heavy', {}), tail=(True, P(pal='cloth', L=0.85, seed=29)), tabard=(True, P(pal='cloth', L=0.7, point=False, marks=False)),
    weapon=(w_spear, {}), arms='plate', pauldron='round', legs='greaves', face=P(eye='glow', glow=True),
    mid=[tower_shield], headgear=[great_helm], build=P(bulk=1.3, shoulders=1.3, head=1.3, torso=29))

# =====================================================================================
# Bao: a war-drummer
# =====================================================================================
def w_stick(f, L=19):
    """a drumstick with a padded head"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-4), wp(L), 1.1, 1.0), f.pal('wood'), round=2, bias=0.14, noise=0)
    cv.add(cv.ulimb(wp(L - 1.5), wp(L), 1.7, 1.7), f.pal('plume'), round=2, bias=0.0, noise=0)
    cv.add(cv.um(circles=[(*wp(L + 3, 0), 3.3)]), f.pal('pad'), round=3, bias=-0.02, noise=0.1, nscale=2)
    f.points['tip'] = wp(L + 3, 0); f.reach = L + 6

def far_stick(f, L=19):
    cv = f.cv; a = math.radians(f.P.get('st2', 80)); g = f.g2
    def q(x, y=0): return (g[0] + math.cos(a) * x - math.sin(a) * y, g[1] + math.sin(a) * x + math.cos(a) * y)
    cv.add(cv.ulimb(q(-4), q(L), 1.1, 1.0), dark(f.pal('wood')), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*q(L + 3), 3.1)]), dark(f.pal('pad'), 7), round=3, bias=-0.06, noise=0.1, nscale=2)

def shaved_head(f):
    """a shaved scalp, a tied topknot, a long drooping moustache"""
    cv, hd = f.cv, f.hd; S = f.pal('skin'); H = f.pal('hair')
    pts = [(7.2, -6.8), (4.6, -11), (-2, -12.6), (-8.4, -10), (-10.6, -3), (-9.2, 4.6), (-6.4, 7.6), (-3.6, 6.0), (-3.2, 1), (-0.6, -3), (2.6, -4.6), (5.4, -4.4)]
    m = cv.um([spline([hd(*q) for q in pts], 6)])
    cv.add(m, S, round=7, contrast=0.9, bias=-0.16, frame=f.HF, noise=0.03)
    cv.add(band(m, -1, 0, 3) & m, [S[1]], line=False)                                           # the stubble's shade at the back
    cv.add(cv.um(circles=[(*hd(-2.4, 0.6), 1.8 * f.hs)]), [S[2]], line=False)                    # the ear
    cv.add(cv.um([[hd(-13, -5.2), hd(8.4, -6.2), hd(8.4, -4.6), hd(-13, -3.4)]]) & (m | cv.um(circles=[(*hd(3, -5), 6)])), f.pal('plume'), line=False, round=2, bias=-0.04, noise=0.04)   # a headband
    k = hd(-4.4, -14.6)
    cv.add(cv.um(circles=[(k[0], k[1], 3.5 * f.hs)]), H, round=3, bias=0.02, frame=f.HF, noise=0.06)
    cv.add(cv.ulimb(hd(-4.0, -11.4), hd(-3.6, -12.4), 2.2, 2.2), f.pal('plume'), round=1, bias=0.05, noise=0)
    cv.add(cv.um([spline([hd(6.0, 3.3), hd(9.6, 3.5), hd(10.0, 5.4), hd(9.2, 10.4), hd(8.0, 10.4), hd(8.0, 5.6), hd(6.0, 4.9)], 4)]), H, round=2, bias=0.06, noise=0)
    cv.add(cv.um([[hd(5.6, 7.4), hd(7.6, 7.6), hd(7.0, 11.4), hd(5.2, 10.6)]]), H, round=2, bias=0.02, noise=0)   # the chin tuft

def belly(f):
    """a great round belly, bare under an open vest"""
    cv, tor = f.cv, f.tor; bk = f.bk; S = f.pal('skin')
    m = cv.um([spline([tor(1.5, -f.TL + 3), tor(7.4 * bk, -f.TL + 7), tor(11.4 * bk, -15), tor(11.0 * bk, -7), tor(6.5 * bk, -2.6), tor(0.5, -3.4), tor(1.2, -14)], 6)])
    cv.add(m, S, round=9, contrast=0.9, bias=-0.1, frame=f.TF, noise=0.03)
    cv.add(cv.um([[tor(7.2 * bk, -9.4), tor(8.0 * bk, -9.4), tor(8.0 * bk, -8.2), tor(7.2 * bk, -8.2)]]) & m, [S[1]], line=False)
    cv.add(band(m, -1, 0, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)   # the vest's gold edge

DZ = 1.34                # the drum's size
def drum_frame(f):
    """where the great drum hangs: its centre and the way its head faces (up and forward)"""
    D = f.tor(15.5 * f.bk, 0.5); a = math.radians(-50) + f.la * 0.8
    return D, a

def drum_strap(f):
    cv, tor = f.cv, f.tor; bk = f.bk; D, a = drum_frame(f)
    top = rot((2 * DZ, -11.5 * DZ), a, D)
    cv.add(cv.um([[tor(-5.5 * bk, -f.TL + 2.5), tor(-2.6 * bk, -f.TL + 1.2), (top[0] + 2.2, top[1] + 1), (top[0] - 1.6, top[1] + 2.4)]]), f.pal('leather'), round=2, bias=0.08, noise=0.05)

def drum(f):
    """a great war drum slung in front: a lacquered shell, a painted head, gold tacks"""
    cv = f.cv; D, a = drum_frame(f)
    def dp(x, y): return rot((x * DZ, y * DZ), a, D)
    DF = cv.fr(D, a)
    shell = cv.um([spline([dp(-10, -11.5), dp(-1, -13.6), dp(8.5, -12), dp(8.5, 12), dp(-1, 13.6), dp(-10, 11.5), dp(-11.4, 0)], 6)])
    cv.add(shell, f.pal('drum'), round=9, contrast=1.1, bias=-0.1, frame=DF, noise=0.08, nscale=4, folds=[(math.pi / 2, 0.9, 0.05, 0.0)])
    for x0 in (-8.6, 5.4):
        cv.add(cv.um([[dp(x0, -14), dp(x0 + 2.2, -14), dp(x0 + 2.2, 14), dp(x0, 14)]]) & shell, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.05)
    cv.add(cv.um(circles=[(*dp(2.0, y), 1.1) for y in (-9.6, -5, 0, 5, 9.6)]) & shell, f.pal('trim'), line=False, bias=0.14, noise=0)
    def ell0(rx, ry, n=12): return spline([dp(8.5 + math.cos(i * 2 * math.pi / n) * rx, math.sin(i * 2 * math.pi / n) * ry) for i in range(n)], 3)
    head = cv.um([ell0(5.0, 12)])
    cv.add(head, f.pal('head'), round=5, bias=0.02, frame=DF, noise=0.05)
    cv.add(head & ~ndi.binary_erosion(head, iterations=1), f.pal('trim'), line=False, bias=-0.06, noise=0)
    mark = cv.um([ell0(2.9, 7.0)]); hole = cv.um([ell0(1.7, 4.2)])
    cv.add(mark & ~hole & head, f.pal('plume'), line=False, round=2, bias=-0.02, noise=0.05)
    cv.add(cv.um([ell0(0.6, 1.5, 8)]) & head, f.pal('plume'), line=False, bias=0.0, noise=0)
    if lit_step(f):                                               # the beat: a ring of light off the head
        g = (f.P.get('glow', 0) - 150) / 85.0; c = dp(12.5 + 5 * g, 0)
        def ell(rx, ry): return spline([rot((math.cos(t) * rx, math.sin(t) * ry), a, c) for t in [i * math.pi / 6 for i in range(12)]], 3)
        rx, ry = 5.4 + 3.0 * g, 17 + 9 * g
        ring = cv.um([ell(rx, ry)]) & ~cv.um([ell(rx - 1.3, ry - 1.9)])
        cv.add(ring & ~head, f.pal('glow'), line=False, emissive=True)
    f.points['drum'] = dp(8.5, 0)

BAO_POSES = dict(stances.SWORD,
    guard=dict(hip=(0, -40), lean=2, footF=(18, stances.F), footB=(-19, stances.F), head=0, grip=(15, -66), wang=58, lead=None, off=(30, -68), st2=112, sway=0.0),
    wind=dict(hip=(-3, -41), lean=-7, footF=(17, stances.F), footB=(-20, stances.F), head=-8, grip=(-7, -82), wang=-112, lead=None, off=(28, -68), st2=110, sway=0.7),
    swing=dict(hip=(1, -40), lean=2, footF=(18, stances.F), footB=(-18, stances.F), head=-2, grip=(8, -76), wang=-36, lead=None, off=(24, -66), st2=60, sway=-0.4),
    hit=dict(hip=(3, -38), lean=9, footF=(21, stances.F), footB=(-19, stances.F), head=6, grip=(19, -64), wang=60, lead=None, off=(24, -78), st2=-64, sway=-1.0),
    back=dict(hip=(1, -39), lean=5, footF=(19, stances.F), footB=(-19, stances.F), head=3, grip=(15, -70), wang=30, lead=None, off=(27, -72), st2=40, sway=-0.3),
    cast=dict(hip=(-1, -41), lean=-3, footF=(18, stances.F), footB=(-20, stances.F), head=-12, grip=(2, -82), wang=-84, lead=None, off=(29, -68), st2=110, sway=0.5),
    hurt=dict(hip=(-8, -38), lean=-15, footF=(13, stances.F), footB=(-27, stances.F), head=14, grip=(-12, -58), wang=-30, lead=None, off=(10, -68), st2=-50, sway=1.3),
    dash=dict(hip=(6, -35), lean=22, footF=(27, stances.F), footB=(-32, -8), head=-10, grip=(-10, -50), wang=128, lead=None, off=(24, -52), st2=84, sway=-1.4),
    block=dict(hip=(-2, -37), lean=5, footF=(19, stances.F), footB=(-22, stances.F), head=4, grip=(17, -64), wang=-52, lead=None, off=(22, -60), st2=-118, sway=0.2),
    kneel=dict(hip=(-5, -26), lean=14, footF=(16, stances.F), footB=(-22, -3), head=20, grip=(12, -42), wang=66, lead=None, off=(22, -44), st2=96, sway=0.3),
    down=dict(hip=(-8, -9), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-6, -5), wang=10, lead=None, off=(-30, -4), st2=170, sway=0.0),
    smear_swing=(-150, -36, 0.9), smear_hit=(-70, 54, 1.2),
)

BAO = dict(stance='sword', poses=BAO_POSES, glow='glowgold',
    pal=P(armor='rust', cloth=DUST, legs=DUST, boot='leather', sash=WORN, trim=WORN, skin='skintan', hair='hblack', steel='steel', leather='leather', suit='suit',
          wood='wood', drum=OXRED, head=DRUMHEAD, plume=OXRED, pad=DUST, glow='glowgold', eye='hbrown'),
    hair='bald', body=('leather', {}), flaps=P(pal='armor', L=0.9), weapon=(w_stick, {}), weapon_front=True,
    arms='bare', pauldron=None, legs='boots', kneepad=False, hand='bare', face=P(eye='eye'), belt=P(pouch=False),
    mid=[belly, far_stick, lambda f: sash(f, tails=False), drum_strap, drum], headgear=[shaved_head], build=P(bulk=1.42, shoulders=1.26, head=1.34, torso=29))

# =====================================================================================
# Temur: a horse-archer
# =====================================================================================
def _rp(spec, name, far=False):
    r = spec['pal'][name]; r = R[r] if isinstance(r, str) else r
    return dark(r) if far else r

def horse(cv, spec, P, ph):
    """a sturdy steppe horse in profile. The pose places its body (hb, hr), neck and head (hn, hh), tail (ht: 0 hangs,
    1 streams) and each hoof (fN, fF, hN, hF: near and far, fore and hind); lk shortens the legs (lying on its side)"""
    B = P.get('hb', (0, -53)); a = math.radians(P.get('hr', 0)); w = P.get('sway', 0.0); lk = P.get('lk', 1.0)
    def hp(x, y): return rot((x, y), a, B)
    def sn(o=0.0): return math.sin(ph + o)
    C = _rp(spec, 'coat'); Cf = dark(C, 7, 0.8); M = _rp(spec, 'mane'); Lr = _rp(spec, 'leather'); T = _rp(spec, 'trim')
    BF = cv.fr(B, a); ht = max(0.0, min(1.0, P.get('ht', 0.0)))

    def tail():
        root = hp(-34, -7)
        for i, (wd, o, bi, dx) in enumerate([(3.4, 1.1, -0.16, -2), (4.6, 0.0, -0.04, 0)]):
            hang = [(0, 0), (-7, 4), (-11, 17), (-12, 31), (-14 + dx, 43)]
            fly = [(0, 0), (-12, -4), (-27, -3), (-41, 3), (-54 + dx, 12)]
            cs = []
            for j, (h, fl) in enumerate(zip(hang, fly)):
                x = h[0] * (1 - ht) + fl[0] * ht; y = h[1] * (1 - ht) + fl[1] * ht; k = j / 4.0
                cs.append((root[0] + x + w * 6 * k + 1.6 * k * sn(o + j * 0.7), min(-1.5, root[1] + y + (1.2 + 2.2 * ht) * k * sn(o + 1 + j * 0.8))))
            cv.add(cv.um([ribbon(cs, [2.4, wd, wd * 1.15, wd * 0.9, 0.4])]), M, round=4, bias=bi, noise=0.12, nscale=2.6, frame=cv.fr(root, 0),
                   folds=[(math.radians(80), 0.9, 0.13, i * 2.0)])

    def leg(top, hoof, front, near):
        col = C if near else Cf; dk = M if near else dark(M)
        if front: l1, l2, bend, r = 23.5 * lk, 20.5 * lk, -1, (6.4, 3.7, 2.7)
        else: l1, l2, bend, r = 25.5 * lk, 23.5 * lk, 1, (8.6, 4.2, 2.9)
        d0 = math.hypot(hoof[0] - top[0], hoof[1] - top[1]) or 1.0
        tgt = (hoof[0] - (hoof[0] - top[0]) / d0 * 4.6, hoof[1] - (hoof[1] - top[1]) / d0 * 4.6)       # the fetlock, above the hoof
        k = ik(top, tgt, l1, l2, bend)
        ua = math.atan2(k[1] - top[1], k[0] - top[0]); la2 = math.atan2(tgt[1] - k[1], tgt[0] - k[0])
        cv.add(cv.ulimb(top, k, r[0], r[1]), col, round=5, bias=-0.08 if near else 0.0, noise=0.05, frame=cv.fr(top, ua))
        cv.add(cv.ulimb(k, tgt, r[1] * 0.84, r[2]), col, round=3, bias=-0.16 if near else -0.02, noise=0.04, frame=cv.fr(k, la2))
        mid = (k[0] * 0.45 + tgt[0] * 0.55, k[1] * 0.45 + tgt[1] * 0.55)
        cv.add(cv.ulimb(mid, tgt, r[2] * 1.02, r[2] * 1.05), dk, round=3, bias=0.1, noise=0.04)           # the dark stocking
        cv.add(cv.um(circles=[(k[0], k[1], r[1] * 0.98)]), col, round=3, bias=-0.04 if near else 0.0, noise=0)   # the knee, the hock
        ha2 = math.atan2(hoof[1] - tgt[1], hoof[0] - tgt[0])
        hf = cv.um([[rot((-0.6, -2.7), ha2, tgt), rot((5.2, -3.5), ha2, tgt), rot((5.4, 3.6), ha2, tgt), rot((-0.6, 2.8), ha2, tgt)]])
        cv.add(hf, [(16, 11, 22), (30, 22, 36), (52, 40, 54), (78, 62, 74)], round=2, bias=0.0, noise=0)

    shN, shF, hiN, hiF = hp(22.5, 3), hp(25.5, 2), hp(-25, 1), hp(-21.5, 0)
    tail()
    leg(hiF, P.get('hF', (-23, 0)), False, False); leg(shF, P.get('fF', (21, 0)), True, False)
    body = cv.um([spline([hp(26, -13.5), hp(14, -14.8), hp(0, -12.6), hp(-16, -14.2), hp(-28, -12.4), hp(-35.5, -4), hp(-35, 6), hp(-27, 12.2),
                          hp(-10, 13.8), hp(8, 13.2), hp(22, 10.4), hp(31.5, 3), hp(32.5, -6)], 7)])
    cv.add(body, C, round=13, contrast=1.0, bias=-0.1, frame=BF, noise=0.06, nscale=6)
    cv.add(band(body, 0, 1, 3) & body & cv.um([[hp(-24, 4), hp(24, 4), hp(24, 16), hp(-24, 16)]]), [C[1]], line=False)   # the belly's shade
    leg(hiN, P.get('hN', (-29, 0)), False, True); leg(shN, P.get('fN', (27, 0)), True, True)
    # the neck and head
    na = a + math.radians(P.get('hn', -55) + 1.2 * sn(0.8)); nd = (math.cos(na), math.sin(na)); nn = (-nd[1], nd[0])     # nn: the throat's side
    nb = hp(25, -7); poll = (nb[0] + nd[0] * 27, nb[1] + nd[1] * 27)
    c0, t0 = hp(12, -14.6), hp(31, 3); c1 = (poll[0] - nn[0] * 5.4, poll[1] - nn[1] * 5.4); t1 = (poll[0] + nn[0] * 5.0, poll[1] + nn[1] * 5.0)
    cm = ((c0[0] + c1[0]) / 2 - nn[0] * 2.6, (c0[1] + c1[1]) / 2 - nn[1] * 2.6); tm = ((t0[0] + t1[0]) / 2 - nn[0] * 1.4, (t0[1] + t1[1]) / 2 - nn[1] * 1.4)
    neck = cv.um([spline([c0, cm, c1, (poll[0] + nd[0] * 3.4, poll[1] + nd[1] * 3.4), t1, tm, t0, hp(22, 8), hp(14, -2)], 6)])
    cv.add(neck, C, round=9, bias=-0.08, frame=cv.fr(nb, na), noise=0.05, nscale=6)
    ha = a * 0.4 + math.radians(P.get('hh', 38) + 1.0 * sn(1.6))
    def hx(x, y): return rot((x, y), ha, poll)
    HFr = cv.fr(poll, ha)
    cv.add(cv.um([[hx(0.6, -4.2), hx(4.4, -11.4), hx(6.0, -4.2)]]), Cf, round=2, bias=0.0, noise=0)                         # the far ear
    head = cv.um([spline([hx(-3.4, -4.6), hx(6, -5.6), hx(15, -3.9), hx(21.4, -3.5), hx(23.6, -0.4), hx(22, 3.6), hx(16.4, 4.0), hx(9.4, 6.8), hx(2, 7.6), hx(-3.4, 4.2)], 6)])
    cv.add(head, C, round=6, bias=-0.06, frame=HFr, noise=0.04)
    cv.add(head & cv.um([[hx(17.2, -6), hx(26, -6), hx(26, 6), hx(18.4, 6)]]), M, line=False, round=3, bias=0.16, noise=0.04, frame=HFr)        # the dark muzzle
    cv.add(cv.um([[hx(21.0, -1.6), hx(22.4, -1.4), hx(22.2, 0.2), hx(21.0, 0.0)]]) & head, [(14, 9, 20)], line=False)                            # the nostril
    cv.add(cv.um([[hx(-1.6, -4.2), hx(1.4, -12.4), hx(3.8, -4.6)]]), C, round=2, bias=-0.04, noise=0)                       # the near ear
    cv.add(cv.um([[hx(6.6, -3.1), hx(9.2, -3.3), hx(9.4, -1.3), hx(6.8, -1.1)]]) & head, [(18, 11, 24)], line=False)
    cv.add(cv.um([[hx(7.2, -2.9), hx(8.9, -3.0), hx(8.9, -1.6), hx(7.2, -1.5)]]) & head, _rp(spec, 'glow'), line=False, emissive=True)           # the lit eye
    # the bridle: a noseband, a cheek strap, a boss, the rein lying back to the saddle
    cv.add(cv.um([[hx(15.0, -4.6), hx(16.6, -4.6), hx(17.0, 4.6), hx(15.4, 4.6)]]) & head, Lr, line=False, bias=0.12, noise=0)
    cv.add(cv.um([[hx(15.6, 0.2), hx(15.4, 1.6), hx(1.0, -2.0), hx(1.2, -3.4)]]) & head, Lr, line=False, bias=0.12, noise=0)
    cv.add(cv.um(circles=[(*hx(15.8, 1.0), 1.5)]), T, round=1, bias=0.1, noise=0)
    rs, re = hx(16.4, 3.6), hp(8.6, -18.5); rm = ((rs[0] + re[0]) / 2 + 1, (rs[1] + re[1]) / 2 + 6 + 0.8 * sn(2))
    cv.add(cv.um([ribbon([rs, rm, re], [0.55, 0.55, 0.55])]), Lr, line=False, bias=0.2, noise=0, cast=False)
    # the mane: tufts along the crest that lift and fly, a forelock
    for i in range(7):
        t = i / 6.0; r0 = (c1[0] + (c0[0] - c1[0]) * t + nn[0] * 1.2, c1[1] + (c0[1] - c1[1]) * t + nn[1] * 1.2 - 2.6 * math.sin(t * math.pi))
        ln = 9.5 + 2.5 * math.sin(i * 1.7); fl = 0.35 + 0.65 * ht
        tip = (r0[0] - ln * (0.55 + 0.5 * fl) + w * 4 + 1.2 * sn(i * 0.9), r0[1] + ln * (0.85 - 0.75 * fl) + 1.4 * sn(1 + i * 0.8))
        midp = ((r0[0] + tip[0]) / 2 - 1.2, (r0[1] + tip[1]) / 2 - 2.4)
        cv.add(cv.um([ribbon([r0, midp, tip], [2.8, 2.6, 0.3])]), M, round=3, bias=-0.02 - 0.03 * (i % 2), noise=0.1, nscale=2.4)
    fk = hx(-1.0, -4.8)
    cv.add(cv.um([ribbon([fk, hx(3.4, -6.6), hx(8.4 + 0.6 * sn(0.5), -4.0)], [2.2, 2.2, 0.3])]), M, round=2, bias=0.0, noise=0.08)
    # the blanket, the saddle, the girth, the breast strap with its tassel
    blanket = cv.um([spline([hp(-14.5, -15.4), hp(11.5, -16), hp(13.4, -3), hp(12.4, 6.4), hp(0, 7.6), hp(-13, 6.4), hp(-15.4, -4)], 5)])
    girth = cv.um([[hp(0.5, 5), hp(3.6, 5), hp(3.8, 14.2), hp(0.8, 14.4)]]) & body
    cv.add(girth, Lr, line=False, round=2, bias=0.1, noise=0.04)
    cv.add(blanket, _rp(spec, 'blanket'), round=6, bias=-0.1, frame=BF, noise=0.08, folds=[(0.1, 0.7, 0.07, 0.0)])
    inner = ndi.binary_erosion(blanket, iterations=2)
    cv.add(blanket & ~inner & ~band(blanket, 0, -1, 3), T, line=False, round=2, bias=-0.1, noise=0.05)
    marks = []
    for x0 in (-8.5, -1, 6.5): marks += [[hp(x0, 0.6), hp(x0 + 1.6, -1.4), hp(x0 + 3.2, 0.6), hp(x0 + 1.6, 2.6)]]
    cv.add(cv.um(marks) & inner, T, line=False, bias=0.0, noise=0)
    bs = cv.um([[hp(10, -11.4), hp(31.6, -3.2), hp(31.8, -0.8), hp(10, -9)]]) & (body | neck)
    cv.add(bs, Lr, line=False, round=2, bias=0.12, noise=0.04)
    cv.add(cv.um(circles=[(*hp(x, -10.4 + (x - 12) * 0.39), 0.9) for x in (15, 20, 25, 29.5)]) & bs, T, line=False, bias=0.2, noise=0)
    tk = hp(30.4, 0.4)
    cv.add(cv.um([ribbon([tk, (tk[0] - 0.6 + w * 1.5, tk[1] + 5), (tk[0] - 1.6 + w * 3 + 1.0 * sn(1.2), tk[1] + 10.5)], [1.5, 2.4, 0.5])]), _rp(spec, 'plume'), round=2, bias=-0.06, noise=0.1, nscale=2)
    saddle = cv.um([spline([hp(-11, -15.6), hp(-12.6, -21.4), hp(-8.4, -20.4), hp(-3, -18.2), hp(4, -18), hp(7.6, -20.2), hp(10.4, -22.6), hp(11, -15.6)], 6)])
    cv.add(saddle, Lr, round=4, bias=0.06, frame=BF, noise=0.06)
    cv.add(band(saddle, 0, -1, 2) & saddle, T, line=False, round=2, bias=-0.1, noise=0.04)
    # the stirrup leather down to the rider's foot
    ft = P['footF']; st = hp(4, -13)
    cv.add(cv.um([[st, (st[0] + 1.6, st[1]), (ft[0] + 1.8, ft[1] + 2.0), (ft[0] + 0.2, ft[1] + 2.0)]]), Lr, line=False, bias=0.16, noise=0, cast=False)
    cv.add(cv.um([[(ft[0] - 4.4, ft[1] + 3.2), (ft[0] + 9.4, ft[1] + 3.2), (ft[0] + 9.4, ft[1] + 5.0), (ft[0] - 4.4, ft[1] + 5.0)]]), T, round=1, bias=0.0, noise=0)

def spiked_hat(f, pal='cap', fur='fur'):
    """a pointed felt cap over a fur brim, a red horsehair tuft at its spike"""
    cv, hd, w = f.cv, f.hd, f.w
    tipp = hd(-2.2, -22.5)
    cs = [tipp, (tipp[0] - 5 + w * 3, tipp[1] + 0.5 + 1.0 * f.sn(.6)), (tipp[0] - 10 + w * 5, tipp[1] + 5 + 1.6 * f.sn(1.5))]
    cv.add(cv.um([ribbon(cs, [1.2, 2.2, 0.3])]), f.pal('plume'), round=2, bias=-0.04, noise=0.1, nscale=2)
    cone = cv.um([spline([hd(8.2, -7), hd(4.8, -13.4), hd(-0.6, -18.6), hd(-2.2, -22.8), hd(-4.0, -18.4), hd(-9.4, -12.6), hd(-11.4, -7), hd(-2, -6)], 5)])
    cv.add(cone, f.pal(pal), round=6, bias=-0.06, frame=f.HF, noise=0.06)
    cv.add(cv.um([[hd(-1.6, -22), hd(-0.2, -18.6), hd(3.6, -8), hd(2.2, -8), hd(-1.4, -18.4), hd(-2.8, -22)]]) & cone, f.pal('trim'), line=False, bias=-0.06, noise=0)
    ring = spline([hd(10.4, -8.2), hd(10.6, -5.0), hd(3, -3.8), hd(-6, -3.4), hd(-12.8, -4.2), hd(-13.4, -8.0), hd(-6, -9.2), hd(3, -9.6)], 4)
    cv.add(cv.um([jag(ring, 1.6, 17)]), f.pal(fur), round=3, bias=-0.08, noise=0.22, nscale=2.2, seed=14, frame=f.HF, dither=0.08)
    cv.add(cv.um([spline([hd(6.4, 3.3), hd(9.8, 3.5), hd(10.0, 5.0), hd(8.8, 8.0), hd(7.8, 7.6), hd(8.0, 5.2), hd(6.4, 4.8)], 4)]), f.pal('hair'), round=2, bias=0.06, noise=0)   # a thin moustache

def quiver(f, pal='leather'):
    """a quiver at the back of the belt, the fletchings standing out of it"""
    cv, tor = f.cv, f.tor
    c = tor(-7.5 * f.bk, -6); a = f.la + math.radians(-118)
    def q(x, y): return rot((x, y), a, c)
    for i, dy in enumerate((-1.6, 0.2, 1.9)):
        cv.add(cv.ulimb(q(14, dy), q(20 + i, dy), 0.5, 0.5), f.pal('wood'), round=1, bias=0.2, noise=0, cast=False)
        cv.add(cv.um([[q(18 + i, dy - 1.3), q(23.4 + i, dy - 1.5), q(24.6 + i, dy), q(23.4 + i, dy + 1.5), q(18 + i, dy + 1.3)]]), f.pal('plume' if i == 1 else 'fletch'), round=1, bias=0.0, noise=0)
    m = cv.um([spline([q(-6, -3.2), q(15, -3.8), q(16, 0), q(15, 3.8), q(-6, 3.2), q(-7.4, 0)], 4)])
    cv.add(m, f.pal(pal), round=3, bias=0.02, frame=cv.fr(c, a), noise=0.07, nscale=3)
    for x0 in (-3, 12): cv.add(cv.um([[q(x0, -4), q(x0 + 1.6, -4), q(x0 + 1.6, 4), q(x0, 4)]]) & m, f.pal('trim'), line=False, bias=-0.04, noise=0)

def temur_builder(cv, spec, P, ph):
    if not P.get('bust'): horse(cv, spec, P, ph)
    return kit.figure(cv, spec, P, ph)

def _tp(hb=(0, -53), hr=0, hn=-55, hh=38, ht=0.0, fN=(27, 0), fF=(21, 0), hN=(-29, 0), hF=(-23, 0), lk=1.0, seat=(0, 0), lean=4, head=0, grip=(8, -5), off=(19, -9), wang=10, sway=0.0, **kw):
    """a mounted pose: the horse first, then the rider placed on its saddle (grip and off are measured from the rider's hip)"""
    a = math.radians(hr); hip = rot((-1 + seat[0], -22.5 + seat[1]), a, hb); foot = rot((6.5, 4.5), a, hb)
    d = dict(hip=hip, lean=lean, head=head, grip=(hip[0] + grip[0], hip[1] + grip[1]), off=(hip[0] + off[0], hip[1] + off[1]), wang=wang, lead=None, sway=sway,
             footF=foot, footB=(foot[0] + 2, foot[1] - 1), hb=hb, hr=hr, hn=hn, hh=hh, ht=ht, fN=fN, fF=fF, hN=hN, hF=hF, lk=lk)
    d.update(kw); return d

TEMUR_POSES = dict(
    guard=_tp(),
    wind=_tp(hb=(-3, -52), hr=-5, hn=-62, hh=42, fN=(24, 0), fF=(28, -9), hN=(-23, 0), hF=(-17, 0), lean=-2, head=2, grip=(10, -16), off=(28, -16), wang=0, sway=0.3, arrow=1),
    swing=_tp(hb=(-4, -55), hr=-14, hn=-60, hh=40, ht=0.4, fN=(30, -14), fF=(36, -23), hN=(-22, 0), hF=(-15, 0), lean=0, head=3, grip=(-5, -17), off=(29, -17), wang=0, sway=0.5, arrow=1),
    hit=_tp(hb=(-6, -60), hr=-30, hn=-50, hh=48, ht=0.85, fN=(35, -40), fF=(43, -51), hN=(-20, 0), hF=(-12, 0), lean=6, head=0, grip=(9, -15), off=(28, -16), wang=6, sway=-0.6),
    back=_tp(hb=(-3, -55), hr=-11, hn=-56, hh=40, ht=0.4, fN=(31, -7), fF=(35, -15), hN=(-24, 0), hF=(-17, 0), lean=4, head=0, grip=(4, -9), off=(24, -13), wang=10, sway=-0.2),
    cast=_tp(hr=-3, hn=-66, hh=30, fF=(26, -12), lean=-2, head=-12, grip=(6, -22), off=(21, -33), wang=-80, sway=0.5),
    hurt=_tp(hb=(-5, -55), hr=-10, hn=-80, hh=18, ht=0.5, fN=(34, 0), fF=(28, -8), hN=(-31, 0), hF=(-23, 0), lean=-15, head=12, grip=(-8, -9), off=(13, -23), wang=40, sway=1.2),
    dash=_tp(hb=(4, -50), hr=3, hn=-22, hh=22, ht=1.0, fN=(56, -10), fF=(48, -3), hN=(-56, -10), hF=(-48, -16), seat=(2, -2), lean=28, head=-10, grip=(5, -7), off=(23, -5), wang=20, sway=-1.3),
    block=_tp(hb=(-2, -51), hr=3, hn=-28, hh=64, fN=(31, 0), fF=(23, 0), hN=(-33, 0), hF=(-25, 0), lean=10, head=4, grip=(6, -12), off=(20, -21), wang=-20, sway=0.1),
    kneel=_tp(hb=(2, -36), hr=20, hn=-36, hh=58, fN=(9, 1), fF=(14, 1), hN=(-30, 0), hF=(-23, 0), lean=30, head=22, grip=(10, 2), off=(17, 0), wang=60, sway=0.2),
    down=_tp(hb=(0, -17), hr=2, hn=-6, hh=14, lk=0.72, fN=(47, -1), fF=(52, -7), hN=(2, -1), hF=(9, -6), lean=62, head=16, grip=(14, 6), off=(18, 4), wang=60, sway=0.0),
    smear_swing=None, smear_hit=None,
)

TEMUR = dict(stance='bow', poses=TEMUR_POSES, builder=temur_builder, glow='glowgold',
    pal=P(armor=FELT, sleeve=FELT, cloth=FELT, sash=WORN, trim=WORN, skin='skintan', hair='hblack', steel='steel', leather='leather', suit='suit', legs='night', boot='leather',
          glove='leather', wood='wood', fur='furtan', cap=OXRED, plume=OXRED, fletch='bone', coat=DUN, mane=MANE, blanket=OXRED, glow='glowgold', eye='hbrown'),
    hair='tail', body=('leather', {}), flaps=P(pal='armor', L=1.25), weapon=None, collar=('fur', P(pal='fur', size=0.66, seed=8)),
    arms='sleeve', pauldron='pad', legs='none', kneepad=False, face=P(eye='eye'), belt=P(pouch=False),
    behind=[quiver, lambda f: leg(f, True, 'boots')], mid=[lambda f: sash(f, tails=False), lambda f: bow_far(f, size=0.96, glow=True)], headgear=[spiked_hat],
    build=P(bulk=0.98, thigh=20, shin=20), body_box=dict(top=172, w=138, cx=0, cy=86))

CAST = dict(asha=ASHA, temur=TEMUR, bao=BAO, ilsabet=ILSABET, goran=GORAN)
