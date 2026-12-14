# Port Vesper: a harbour of wrecks under a dusk that never ends. Five who join there:
# Jory (cutlass), Marisol (flintlock), Old Tam (net and trident), Pearl (sea-witch), Kit (boat hooks).
from kit import *
import stances

def P(**kw): return kw
F = stances.F

# ---- the harbour's own colours ------------------------------------------------------------------
SEAFOAM = ramp('#0e2a36', '#16454e', '#24686a', '#3f9288', '#74bfa8', '#b4e4cc', '#eafff0')
SEAHAIR = ramp('#123842', '#1c5a5e', '#30847c', '#56ac98', '#8ed0b4', '#c8eed8', '#f4fff6')
ORCHID = ramp('#241440', '#3a2062', '#573088', '#7846ac', '#9c66cc', '#c294e6', '#e4c8f8')
CORAL = ramp('#4a1420', '#7a2030', '#b03a44', '#de6660', '#f79a88', '#ffd0bc')
ROPE = ramp('#2c2028', '#4a3634', '#6e5444', '#927658', '#b89c74', '#dcc49c')
SAIL = ramp('#3a3448', '#5c5468', '#847c8a', '#aea6a8', '#d4ccc4', '#f2ece0')
DRIFT = ramp('#2a2430', '#463c46', '#6a5c5e', '#8e7e76', '#b4a492', '#d8ccb4')
BRASS = ramp('#3a2410', '#6a4416', '#9c6c20', '#cc9a34', '#ecc866', '#fff0b0')
SEATEAL = ramp('#062028', '#0a3540', '#0f5158', '#187478', '#2aa09a', '#62ccb8')
SMOKE = ramp('#6a6480', '#9a94aa', '#c8c4d0', '#eceaf0')
POWDER = ramp('#ff4a2a', '#ff9a5a', '#ffe9c8')
PEARLW = ramp('#5a4c86', '#8a7cb4', '#bcb0dc', '#e4dcf4', '#ffffff')

def _chest(f):
    """the torso's chest shape (the same outline kit.torso draws)"""
    tor = f.tor; bk = f.bk; TL = f.TL
    pts = [tor(-6 * bk, -5), tor(-7.8 * bk, -14), tor(-7.6 * bk, -TL + 6), tor(-4, -TL), tor(3.6, -TL), tor(8.6 * bk, -TL + 5), tor(9.6 * bk, -TL + 12), tor(7 * bk, -8.4), tor(5.6 * bk, -4), tor(-5 * bk, -3.6)]
    return f.cv.um([spline(pts, 7)])

# =====================================================================================
# Jory: a cutlass duellist
# =====================================================================================
def w_cutlass(f, L=46):
    """a broad curved blade with a brass knuckle-bow"""
    w_sword(f, L=L, wide=3.6, guard=4.6, curve=0.78)
    cv, wp = f.cv, f.wp
    bow = cv.um([ribbon([wp(4.4, 3.0), wp(3.0, 7.6), wp(-4.6, 7.8), wp(-8.8, 2.4)], [1.2, 1.3, 1.3, 1.1])])
    cv.add(bow, f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(2.2, -5.4), wp(5.2, -5.4), wp(5.6, 3.6), wp(2.6, 3.6)]]), f.pal('trim'), round=2, bias=-0.06, noise=0)

def coat_tails(f, pal='cloth', L=1.0, seed=61):
    """the long coat's tails, flying out behind the hips"""
    cv, tor, hip, w, ph = f.cv, f.tor, f.hip, f.w, f.ph
    a, b = tor(-7.5 * f.bk, -7), tor(-1, -4)
    pts = [a, b, (b[0] - 4 - w * 3, b[1] + 15 * L), (hip[0] - 10 - w * 6 + 1.5 * f.sn(1), hip[1] + 31 * L)]
    pts += ragged(pts[-1], (hip[0] - 30 - w * 9 + 2.4 * f.sn(2), hip[1] + 25 * L), 2, 4, seed, (0.4, -1))[1:]
    pts += [(hip[0] - 21 - w * 5 + 1.2 * f.sn(1.4), hip[1] + 9 * L)]
    m = cv.um([pts])
    cv.add(m, f.pal(pal, True), round=5, folds=[(math.radians(24), 0.7, 0.14, ph)], bias=-0.04, frame=cv.fr(hip, 0), noise=0.07)
    cv.add(band(m, -1, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.16, noise=0.05)

def coat_front(f, pal='cloth'):
    """an open coat over the shirt: its back half, a turned lapel and a standing collar"""
    cv, tor, N = f.cv, f.tor, f.neck; bk = f.bk; TL = f.TL
    m = cv.um([spline([tor(-8 * bk, -7), tor(-8.4 * bk, -15), tor(-8 * bk, -TL + 5), tor(-3.4, -TL + 0.2), tor(1.6, -TL + 0.6), tor(3.4, -TL + 9), tor(2.2, -15), tor(0.6, -7)], 6)])
    cv.add(m, f.pal(pal), round=6, bias=-0.1, frame=f.TF, noise=0.07, folds=[(0.3, 0.6, 0.06, 0)])
    cv.add(band(m, 1, 0, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    for y in (-TL + 12, -TL + 17): cv.add(cv.um(circles=[(*tor(0.2, y), 1.1)]) & m, f.pal('trim'), line=False, bias=0.1, noise=0)
    col = cv.um([spline([(N[0] - 8.4, N[1] + 3), (N[0] - 7.4, N[1] - 4.4), (N[0] - 2, N[1] - 5.4), (N[0] + 2.6, N[1] - 1.6), (N[0] + 3.4, N[1] + 4), (N[0] - 3, N[1] + 5.6)], 5)])
    cv.add(col, f.pal(pal), round=4, bias=-0.04, frame=cv.fr(N, 0), noise=0.05)
    cv.add(band(col, 0, -1, 2) & col, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)

def tricorne(f, pal='hat'):
    cv, hd = f.cv, f.hd; H = f.pal(pal)
    crown = cv.um([spline([hd(-7, -8), hd(-6.2, -13.8), hd(0, -15.8), hd(6, -13.6), hd(7.4, -8)], 6)])
    cv.add(crown, H, round=5, bias=-0.12, frame=f.HF, noise=0.05)
    side = cv.um([spline([hd(16.5, -6.0), hd(9, -11.2), hd(1, -13.4), hd(-8, -12.6), hd(-15.5, -8.6), hd(-9, -5.8), hd(2, -6.6)], 6)])
    cv.add(side, H, round=4, bias=0.0, frame=f.HF, noise=0.05)
    cv.add(band(side, 0, -1, 2) & side, f.pal('trim'), line=False, round=2, bias=-0.04, noise=0.04)
    cv.add(cv.um(circles=[(*hd(-1.5, -9.6), 1.5)]), f.pal('trim'), line=False, bias=0.1, noise=0)          # the cockade

def earring(f):
    c = f.hd(-2.4, 4.6)
    f.cv.add(f.cv.um(circles=[(c[0], c[1], 1.15 * f.hs)]) & ~f.cv.um(circles=[(c[0], c[1], 0.45 * f.hs)]), [f.pal('trim')[4]], line=False)

JORY_POSES = dict(stances.SWORD,
    guard=dict(hip=(0, -40), lean=4, footF=(23, F), footB=(-22, F), head=-3, grip=(20, -45), wang=-12, lead=None, off=(-9, -35), sway=0.0),
    back=dict(hip=(5, -37), lean=18, footF=(30, F), footB=(-26, F), head=-4, grip=(24, -38), wang=22, lead=None, off=(-10, -33), sway=-0.4),
    block=dict(hip=(-3, -38), lean=2, footF=(22, F), footB=(-26, F), head=4, grip=(15, -46), wang=-74, lead=None, off=(-8, -34), sway=0.2),
)

JORY = dict(stance='sword', poses=JORY_POSES, glow='glowgold',
    pal=P(armor=SAIL, cloth='wine', trim=BRASS, skin='skin', hair='hbrown', steel='steel', leather='leather', suit='suit', legs='navy', boot='leather',
          sleeve='wine', glove='leather', hat='night', glow='glowgold', eye='hbrown'),
    hair='tail', body=('leather', {}), flaps=P(pal='cloth', L=1.25), tail=(True, P(pal='cloth', L=1.1)),
    weapon=(w_cutlass, {}), collar=(coat_front, {}), arms='sleeve', pauldron=None, legs='boots', kneepad=False,
    face=P(eye='eye'), belt=P(pouch=False), behind=[coat_tails], headgear=[tricorne, earring],
    build=P(bulk=0.97, shoulders=1.0))

# =====================================================================================
# Marisol: a gunner
# =====================================================================================
def w_flintlock(f, L=50):
    """a long flintlock: walnut stock, steel barrel, brass lock and bands; the shot's frame shows the flash"""
    cv, wp = f.cv, f.wp
    stock = cv.um([spline([wp(-17, 0.6), wp(-16, 6.8), wp(-7, 4.0), wp(3, 2.8), wp(20, 2.3), wp(20, -0.2), wp(2, -1.8), wp(-7, -1.4)], 5)])
    cv.add(stock, f.pal('wood'), round=3, bias=0.1, frame=f.WF, noise=0.06)
    cv.add(cv.um([[wp(-17.4, 0.2), wp(-15.6, 0.2), wp(-14.8, 7.0), wp(-16.6, 7.2)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)     # the butt plate
    cv.add(cv.ulimb(wp(5, -1.3), wp(L, -1.3), 1.5, 1.25), f.pal('steel'), round=2, bias=-0.02, noise=0, frame=f.WF)
    cv.add(cv.ulimb(wp(20, 1.6), wp(L - 6, 0.8), 0.6, 0.5), f.pal('wood'), round=1, bias=0.16, noise=0, line=False)                     # the ramrod
    for x0 in (19, 33, L - 3): cv.add(cv.ulimb(wp(x0, -0.5), wp(x0 + 1.8, -0.5), 2.2, 2.1), f.pal('trim'), round=2, bias=-0.04, noise=0)
    cv.add(cv.um([[wp(1.4, -2.8), wp(9, -3.0), wp(9, 0.4), wp(1.4, 0.8)]]), f.pal('trim'), round=2, bias=-0.06, noise=0)                # the lock plate
    cv.add(cv.um([[wp(2.4, -2.8), wp(3.2, -7.0), wp(6.0, -6.6), wp(5.2, -2.8)]]), f.pal('steel'), round=2, bias=0.0, noise=0)           # the cock
    cv.add(cv.um([ribbon([wp(-1, 2.6), wp(1.2, 6.0), wp(5.6, 5.6), wp(6.6, 2.6)], [0.6, 0.6, 0.6, 0.6])]), f.pal('trim'), line=False, bias=0, noise=0)   # trigger guard
    f.points['tip'] = wp(L + 2, -1.3); f.reach = L + 2
    if f.P.get('flash', 0) > 0.5:
        m = wp(L + 1.5, -1.3); a = f.wa
        for (x, y, r) in [(6, -10, 4.0), (12, -15, 3.2), (-1, -12, 3.0), (5, 9, 2.6), (15, -8, 2.4)]:
            q = rot((x, y), a, m); cv.add(cv.um(circles=[(q[0], q[1], r)]), SMOKE, line=False, round=3, bias=0.12, noise=0.12, cast=False)
        star = [rot(p, a, m) for p in [(0, -2.6), (9, -10.5), (7.5, -3.0), (25, 0), (7.5, 3.0), (9, 10.5), (0, 2.6)]]
        cv.add(cv.um([star]), f.pal('glow'), line=False, emissive=True, round=4, bias=0.1)
        q = rot((3.6, -4.6), a, wp(4, -3)); cv.add(cv.um(circles=[(q[0], q[1], 2.0)]), f.pal('glow'), line=False, emissive=True)        # the pan's spark
        f.points['tip'] = rot((14, 0), a, m)

def wide_hat(f, pal='hat', feather='feather'):
    """a wide-brimmed hat, one side pinned up, a long feather sweeping back"""
    cv, hd = f.cv, f.hd; H = f.pal(pal)
    q0, q1, q2, q3 = hd(-1, -12.5), hd(-9, -20.5), hd(-20, -21.5), hd(-30, -15.5)
    cs = [q0, q1, (q2[0] + f.w * 3, q2[1] + 1.2 * f.sn(0.6)), (q3[0] + f.w * 6, q3[1] + 2.4 * f.sn(1.5))]
    cv.add(cv.um([ribbon(cs, [1.2, 3.3, 3.8, 0.4])]), f.pal(feather), round=3, bias=-0.04, noise=0.1, nscale=2.5, frame=f.HF, folds=[(1.2, 1.2, 0.1, 0)])
    crown = cv.um([spline([hd(-7.4, -8), hd(-6.8, -14.2), hd(0, -15.8), hd(6.2, -14.2), hd(7.6, -8)], 6)])
    cv.add(crown, H, round=5, bias=-0.1, frame=f.HF, noise=0.05)
    cv.add(cv.um([[hd(-7.6, -10.8), hd(7.8, -10.4), hd(7.8, -8.2), hd(-7.6, -8.6)]]) & crown, f.pal('trim'), line=False, round=2, bias=-0.08, noise=0.04)
    brim = cv.um([spline([hd(-18, -9.6), hd(-9, -9.8), hd(4, -9.0), hd(17.5, -6.0), hd(19, -4.6), hd(6, -6.0), hd(-8, -6.4), hd(-18.5, -7.2)], 6)])
    cv.add(brim, H, round=3, bias=0.04, frame=f.HF, noise=0.05)

def gunner_trim(f, pal='cloth'):
    """gold buttons and a lapel edge down the coat, a wine sash at the waist with a hanging end"""
    cv, tor, w = f.cv, f.tor, f.w; bk = f.bk; TL = f.TL
    chest = _chest(f)
    cv.add(cv.um([[tor(3.0, -TL + 0.4), tor(4.6, -TL + 0.4), tor(6.6 * bk, -6), tor(5.0 * bk, -6)]]) & chest, f.pal('trim'), line=False, round=2, bias=-0.08, noise=0.04)
    for y in (-TL + 6.5, -TL + 11.5, -TL + 16.5): cv.add(cv.um(circles=[(*tor(1.6, y), 1.2)]) & chest, f.pal('trim'), line=False, bias=0.12, noise=0)
    end = [tor(-5.6 * bk, -4), tor(-1.6, -3.6), (f.hip[0] - 4 - w * 3 + 0.8 * f.sn(1), f.hip[1] + 11), (f.hip[0] - 9.5 - w * 4 + 1.2 * f.sn(1.8), f.hip[1] + 13.5), (f.hip[0] - 8.5 - w * 2, f.hip[1] + 4)]
    cv.add(cv.um([end]), f.pal(pal), round=3, bias=-0.1, noise=0.06, folds=[(0.2, 0.9, 0.1, f.ph)], frame=cv.fr(f.hip, 0))
    sash = cv.um([spline([tor(-7.2 * bk, -7.6), tor(8.0 * bk, -7.0), tor(8.0 * bk, -2.2), tor(-7.2 * bk, -2.8)], 4)])
    cv.add(sash, f.pal(pal), round=3, bias=-0.06, frame=f.TF, noise=0.06, folds=[(0.15, 1.3, 0.09, 0)])
    cv.add(cv.um(circles=[(*tor(-4.6 * bk, -5), 2.3)]), f.pal(pal), round=2, bias=0.04, noise=0)                                        # the knot

MARISOL_POSES = dict(stances.AIM,
    cast=dict(hip=(-1, -42), lean=-2, footF=(16, F), footB=(-19, F), head=-10, grip=(13, -60), wang=-80, lead=13, sway=0.5),
    block=dict(hip=(-2, -39), lean=2, footF=(17, F), footB=(-21, F), head=3, grip=(8, -40), wang=-58, lead=15, sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=22, grip=(3, -22), wang=10, lead=15, sway=0.2),
)

MARISOL = dict(stance='aim', poses=MARISOL_POSES, glow=POWDER, glowc=(255, 104, 60), glowhex='#ff683c',
    pal=P(armor='navy', cloth='wine', trim=BRASS, skin='skintan', hair='hblack', steel='steel', leather='leather', suit='suit', legs='night', boot='leather',
          sleeve='navy', glove='leather', wood='wood', hat='night', feather='crimson', glow=POWDER, eye='hbrown'),
    hair='long', body=('leather', {}), flaps=P(pal='armor', L=1.5), tail=(True, P(pal='armor', L=1.25)),
    weapon=(w_flintlock, {}), weapon_front=True, collar=(gunner_trim, {}), arms='sleeve', pauldron=None, legs='boots', kneepad=False,
    face=P(eye='eye'), belt=P(pouch=False, buckle=False), headgear=[wide_hat],
    build=P(bulk=0.94, shoulders=0.95))

# =====================================================================================
# Old Tam: net and trident
# =====================================================================================
def w_trident(f, glow=True):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-26), wp(74), 1.2, 1.2), f.pal('wood'), round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-24, 14, 38, 64): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-26, -1.8), wp(-34, 0), wp(-26, 1.8)]]), f.pal('steel'), round=2, noise=0)
    polys = [ribbon([wp(72, 0), wp(90, 0), wp(105, 0)], [2.0, 1.7, 0.3]), [wp(105, 0), wp(96.5, -3.6), wp(98, 0), wp(96.5, 3.6)]]
    for s in (-1, 1):
        polys.append(ribbon([wp(73, 0), wp(75.5, 7.4 * s), wp(84, 9.4 * s), wp(98, 8.4 * s)], [1.8, 1.9, 1.6, 0.3]))
        polys.append([wp(98, 8.4 * s), wp(90.5, 4.6 * s), wp(92, 8.4 * s)])
    head = cv.um(polys)
    cv.add(head, f.pal('steel'), round=3, contrast=1.2, bias=-0.08, frame=f.WF, noise=0.05)
    cv.add(cv.um(circles=[(*wp(73, 0), 3.0)]), f.pal('trim'), round=2, bias=-0.02, noise=0)
    if glow:
        tips = cv.um([[wp(97, -1.3), wp(105, 0), wp(97, 1.3)], [wp(91, -9.6), wp(98, -8.4), wp(91, -7.6)], [wp(91, 9.6), wp(98, 8.4), wp(91, 7.6)]])
        cv.add(tips & head, f.pal('glow'), line=False, emissive=True)
        cv.add(cv.um(circles=[(*wp(73, 0), 1.3)]), f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(104, 0); f.reach = 104

def net_back(f, pal='rope'):
    """a weighted casting net slung over the shoulder and down the back"""
    cv, N, w = f.cv, f.neck, f.w
    def q(x, y, k=1.0, o=0.0): return (N[0] + x - w * k * 4, N[1] + y + k * 1.4 * f.sn(o))
    top = [q(4, 0, 0), q(-5, -3, 0), q(-14, 1, .3, .4), q(-20, 13, .6, 1.0), q(-24, 28, 1.0, 1.8), q(-23, 41, 1.2, 2.6)]
    hem = [q(-16, 46, 1.2, 3.0), q(-10, 41, 1.0, 3.4), q(-4, 45, .8, 3.9), q(1, 35, .4, 4.2), q(4, 14, 0)]
    m = cv.um([spline(top + hem, 5)])
    lattice = lambda u, v: -0.26 * ((np.abs(np.sin((u + v) * 0.62)) < 0.34) | (np.abs(np.sin((u - v) * 0.62)) < 0.34))
    cv.add(m, f.pal(pal), round=6, bias=0.0, frame=cv.fr(N, 0), noise=0.05, tex=lattice)
    for (x, y, k, o) in [(-23, 42, 1.2, 2.6), (-16, 47, 1.2, 3.0), (-10, 42, 1.0, 3.4), (-4, 46, 0.8, 3.9)]:
        c = q(x, y, k, o); cv.add(cv.um(circles=[(c[0], c[1] + 1.0, 1.9)]), f.pal('steel'), round=2, bias=-0.05, noise=0)

def net_strap(f, pal='rope'):
    """the net's rope over the near shoulder, and a knot of it at the collar"""
    cv, tor, N = f.cv, f.tor, f.neck; TL = f.TL
    chest = _chest(f)
    cv.add(cv.um([[tor(-8 * f.bk, -TL + 9), tor(-6 * f.bk, -TL + 5.6), tor(4, -TL + 0.2), tor(6, -TL + 1.8)]]) & chest, f.pal(pal), line=False, round=2, bias=0.02, noise=0.08, nscale=1.6)
    cv.add(cv.um([spline([(N[0] - 9, N[1] + 2.6), (N[0] - 6, N[1] - 3.2), (N[0] - 1, N[1] - 3.6), (N[0] + 3, N[1] + 0.6), (N[0] - 2, N[1] + 4.6)], 5)]), f.pal(pal), round=3, bias=-0.04, noise=0.12, nscale=1.6)

def old_fringe(f, pal='hair'):
    """a bald crown (the skull the hair would have covered) with white hair round the back of it"""
    cv, hd = f.cv, f.hd; S = f.pal('skin')
    dome = cv.um([spline([hd(7.4, -6.8), hd(5.2, -10.8), hd(-1, -12.6), hd(-7.6, -10.2), hd(-10.4, -4), hd(-9.6, 2.4), hd(-6.6, 6.2), hd(-3.4, 5.4), hd(-2.6, 0.4), hd(-0.4, -3.8), hd(3, -5.6), hd(6, -5.8)], 6)])
    cv.add(dome, S, round=7, contrast=0.85, bias=-0.04, noise=0.03, frame=f.HF, line=False)
    cv.add(cv.um(circles=[(*hd(-2.6, 0.8), 1.7 * f.hs)]), [S[2]], line=False)                                                           # the ear
    fr = cv.um([spline([hd(-3.4, 2.6), hd(-5.6, -1.4), hd(-9.2, -2.4), hd(-11.0, 1.4), hd(-9.8, 6), hd(-6.8, 7.8), hd(-3.8, 6.4)], 5)])
    cv.add(fr, f.pal(pal), round=3, bias=-0.06, noise=0.12, nscale=2.2, frame=f.HF)
    cv.add(cv.um([[hd(3.0, -5.2), hd(8.2, -5.9), hd(8.4, -3.9), hd(3.2, -3.3)]]), [f.pal(pal)[4]], line=False)                          # heavy white brows

TAM_POSES = dict(stances.POLE,
    cast=dict(hip=(-2, -42), lean=2, footF=(20, F), footB=(-22, F), head=-10, grip=(13, -61), wang=-82, lead=20, sway=0.5),
    kneel=dict(hip=(-6, -24), lean=22, footF=(16, F), footB=(-24, -3), head=24, grip=(19, -30), wang=-86, lead=14, sway=0.3),
)

TAM = dict(stance='pole', poses=TAM_POSES, glow='cyan',
    pal=P(armor=SAIL, cloth='teal', trim=BRASS, skin='skintan', hair='hwhite', steel='steel', leather='leather', suit='suit', legs=SEATEAL, boot='leather',
          glove='leather', wood='wood', rope=ROPE, glow='cyan', eye='hgrey'),
    hair='bald', body=('leather', {}), flaps=P(pal='legs', L=0.8),
    weapon=(w_trident, {}), collar=(net_strap, {}), arms='bare', pauldron=None, legs='boots', kneepad=False, hand='bare',
    face=P(eye='eye', beard='hair', scar=True), belt=P(pouch=True), behind=[net_back], headgear=[old_fringe],
    build=P(bulk=1.12, shoulders=1.12, head=1.3, torso=28))

# =====================================================================================
# Pearl: a sea-witch
# =====================================================================================
def w_pearlstaff(f, L=50, down=44):
    """a driftwood staff: its forked head holds a great pearl; a strand of weed hangs from it"""
    cv, wp, w = f.cv, f.wp, f.w
    cs = [wp(-down, 0), wp(-down * 0.5, 1.3), wp(0, -0.4), wp(L * 0.5, 1.1), wp(L, 0)]
    cv.add(cv.um([ribbon(cs, [0.9, 1.4, 1.3, 1.5, 1.5])]), f.pal('wood'), round=2, bias=0.1, linec=(14, 9, 22), noise=0.1, nscale=2)
    cv.add(cv.um([ribbon([wp(L * 0.62, 0.6), wp(L * 0.72, 5.2), wp(L * 0.86, 7.4)], [1.1, 0.9, 0.2])]), f.pal('wood'), round=2, bias=0.1, noise=0.06)   # a broken twig
    c = wp(L + 7.5, 0)
    s0 = wp(L + 1, 3.6)
    cv.add(cv.um([ribbon([s0, (s0[0] - 1.5 - w * 2, s0[1] + 7), (s0[0] - 0.5 - w * 4 + 1.2 * f.sn(1.2), s0[1] + 14), (s0[0] - 2.5 - w * 5 + 1.8 * f.sn(2.0), s0[1] + 20)], [1.1, 1.3, 1.0, 0.2])]),
           f.pal('weed'), round=2, bias=-0.04, noise=0.06)
    for s in (-1, 1):
        cv.add(cv.um([ribbon([wp(L - 3, 0), wp(L + 1.5, 6.2 * s), wp(L + 8, 7.8 * s), wp(L + 14, 4.6 * s)], [1.5, 1.4, 1.2, 0.3])]), f.pal('wood'), round=2, bias=0.1, noise=0.06)
    cv.add(cv.um(circles=[(*c, 5.6)]), f.pal('glow'), line=False, emissive=True, round=4, bias=0.02)
    cv.add(cv.um(circles=[(c[0] - 1.6, c[1] - 1.8, 1.5)]), [(255, 255, 255)], line=False, emissive=True)
    f.points['tip'] = c; f.reach = L + 14

def sea_shawl(f, pal='shawl'):
    """a ragged sailcloth shawl over the shoulders, a string of shells at the throat"""
    cv, N, w = f.cv, f.neck, f.w; S = f.pal('shell')
    top = spline([(N[0] + 9.4, N[1] + 2), (N[0] + 5.4, N[1] - 4.2), (N[0] - 2, N[1] - 5.4), (N[0] - 10, N[1] - 3.4), (N[0] - 15.5 - w * 1.5, N[1] + 5)], 5, closed=False)
    a = (N[0] - 17.5 - w * 3 + 0.8 * f.sn(0.5), N[1] + 20); b = (N[0] - 3, N[1] + 13.5); c = (N[0] + 9.4, N[1] + 8.6)
    hem = ragged(a, b, 3, 3.6, 71, (0.2, -1)) + ragged(b, c, 2, 3.0, 72, (-0.1, -1))[1:]
    m = cv.um([top + hem])
    cv.add(m, f.pal(pal), round=5, bias=-0.1, frame=cv.fr(N, 0), noise=0.1, nscale=2.4, folds=[(1.0, 0.8, 0.09, f.ph)])
    for (x, y, r) in [(1.6, 1.2, 1.5), (4.4, 3.0, 1.6), (7.4, 3.4, 1.5)]:
        cv.add(cv.um(circles=[(N[0] + x, N[1] + y, r)]), [S[4]], line=False)
    c = (N[0] + 5.2, N[1] + 7.6)
    cv.add(cv.um([spline([(c[0] - 3.0, c[1] - 2.0), (c[0] + 3.0, c[1] - 2.0), (c[0] + 3.4, c[1] + 0.6), (c[0], c[1] + 3.8), (c[0] - 3.4, c[1] + 0.6)], 4)]), S, round=3, bias=0.14, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1] + 0.2, 1.0)]), f.pal('glow'), line=False, emissive=True)

def coral_crown(f, pal='coral'):
    """a circlet with branches of red coral standing up from it"""
    cv, hd = f.cv, f.hd; C = f.pal(pal)
    for (x0, y0, x1, y1, wd) in [(4.6, -10.4, 9.0, -17.0, 1.3), (0.8, -12.0, 0.4, -21.5, 1.5), (-3.6, -11.6, -8.0, -18.6, 1.3), (2.0, -15.6, 5.0, -20.6, 1.0), (-2.4, -15.2, -5.2, -21.6, 1.0), (-6.0, -14.6, -10.6, -15.4, 0.9)]:
        b, t = hd(x0, y0), hd(x1, y1)
        cv.add(cv.um([ribbon([b, ((b[0] + t[0]) / 2 + 0.6, (b[1] + t[1]) / 2), t], [wd, wd * 0.9, 0.45])]), C, round=2, bias=0.04, noise=0, frame=f.HF)
    cv.add(cv.um([[hd(8.0, -8.0), hd(-9.0, -10.8), hd(-9.2, -8.8), hd(8.0, -6.2)]]), C, round=2, bias=0.06, noise=0, frame=f.HF)
    cv.add(cv.um(circles=[(*hd(6.4, -7.4), 1.3 * f.hs / 1.3)]), [f.pal('shell')[4]], line=False)

PEARL = dict(stance='staff', glow='glowviolet',
    pal=P(armor='violet', robe='violet', cloth='wine', trim='bone', skin='skinpale', hair=SEAHAIR, steel='steel', leather=ROPE, suit='suit', sleeve=ORCHID, shawl=SAIL,
          boot='skinpale', wood=DRIFT, weed=SEAFOAM, coral=CORAL, shell=PEARLW, glow='glowviolet', eye=ramp('#1c8e86', '#39b8a8')),
    hair='mane', body=('robe', {}), skirt=P(pal='robe'), weapon=(w_pearlstaff, {}), front=[sea_shawl],
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='eye'), belt=P(pouch=False, buckle=False), headgear=[coral_crown],
    build=P(bulk=0.9, shoulders=0.9))

# =====================================================================================
# Kit: a cabin-girl with two boat hooks
# =====================================================================================
def _hook(cv, wpf, WF, wood, trim, steel, glowr, L=21, glow=True):
    cv.add(cv.ulimb(wpf(-6, 0), wpf(L, 0), 1.35, 1.25), wood, round=2, bias=0.12, noise=0)
    cv.add(cv.ulimb(wpf(L - 3.4, 0), wpf(L - 1, 0), 2.0, 2.0), trim, round=2, noise=0)
    spike = cv.um([[wpf(L - 1, -1.6), wpf(L + 10, 0), wpf(L - 1, 1.6)]])
    hook = cv.um([ribbon([wpf(L - 1, 0), wpf(L + 5.6, -3.6), wpf(L + 7.4, -9.6), wpf(L + 2.0, -13.4), wpf(L - 4.4, -10.4)], [1.7, 1.8, 1.7, 1.4, 0.3])])
    cv.add(spike | hook, steel, round=3, contrast=1.2, bias=-0.04, noise=0.04, frame=WF)
    if glow: cv.add(cv.um([[wpf(L - 4.4, -10.4), wpf(L - 0.6, -13.2), wpf(L + 0.6, -11.4)]]), glowr, line=False, emissive=True)

def w_hook(f, L=21):
    _hook(f.cv, f.wp, f.WF, f.pal('wood'), f.pal('trim'), f.pal('steel'), f.pal('glow'), L)
    f.points['tip'] = f.wp(L + 9, 0); f.reach = L + 10

def hook_far(f, L=21):
    """the second hook, in the far hand, swung opposite the near one"""
    if f.P.get('bust'): return
    a = math.radians(f.P.get('hook2', 150)); g = f.g2; u = (math.cos(a), math.sin(a))
    def wp2(x, y=0): return (g[0] + u[0] * x - u[1] * y, g[1] + u[1] * x + u[0] * y)
    _hook(f.cv, wp2, f.cv.fr(g, a), f.pal('wood', True), f.pal('trim', True), dark(f.pal('steel'), 6, 0.82), f.pal('glow'), L, glow=True)

def striped_shirt(f, pal='stripe'):
    """a sailor's shirt: the chest redrawn in sailcloth with dark bands across it"""
    cv, tor = f.cv, f.tor; TL = f.TL
    chest = _chest(f) & cv.um([[tor(-14, -TL - 3), tor(16, -TL - 3), tor(16, -7.6), tor(-14, -8.0)]])
    cv.add(chest, f.pal('armor'), round=7, bias=-0.08, frame=f.TF, noise=0.05, line=False)
    bars = []; y = -TL + 2.6
    while y < -9.4:
        bars.append([tor(-12, y - 0.3), tor(14, y + 0.3), tor(14, y + 2.3), tor(-12, y + 1.7)]); y += 4.3
    cv.add(cv.um(bars) & chest, f.pal(pal), line=False, round=7, bias=-0.02, frame=f.TF, noise=0.04)
    N = f.neck
    cv.add(cv.um([spline([(N[0] - 6.4, N[1] + 1.6), (N[0] - 2, N[1] - 2.6), (N[0] + 4.6, N[1] + 0.4), (N[0] + 2.4, N[1] + 4.6), (N[0] - 3, N[1] + 5.0)], 5)]), f.pal('bandana'), round=3, bias=-0.06, noise=0.05)   # a neckerchief

def bandana(f, pal='bandana'):
    cv, hd = f.cv, f.hd; B = f.pal(pal); k0 = hd(-9.8, -4.6)
    for (dx, dy, o) in [(-13, 2, 0.4), (-11, 8.5, 1.3)]:
        t = (k0[0] + dx + f.w * 4, k0[1] + dy + 1.5 * f.sn(o))
        cv.add(cv.um([ribbon([k0, ((k0[0] + t[0]) / 2, (k0[1] + t[1]) / 2 - 1.2), t], [1.7, 2.2, 0.3])]), B, round=2, bias=-0.1, noise=0.04)
    m = cv.um([spline([hd(8.0, -6.4), hd(5.4, -11.4), hd(-1, -13.2), hd(-7.8, -10.8), hd(-10.6, -5.6), hd(-9.0, -3.0), hd(-2, -5.2), hd(4, -6.4)], 6)])
    cv.add(m, B, round=6, bias=-0.04, frame=f.HF, noise=0.06, folds=[(0.5, 0.9, 0.08, 0)])
    cv.add(band(m, 0, 1, 2) & m, f.pal(pal, True), line=False, bias=-0.08, noise=0.03)
    cv.add(cv.um(circles=[(k0[0], k0[1], 2.0 * f.hs / 1.3)]), B, round=2, bias=0.02, noise=0)

KS = 0.84
KIT_POSES = stances.scaled(stances.TWIN, KS)
for _n, _a in dict(guard=150, wind=-15, swing=160, hit=172, back=160, cast=-120, hurt=-160, dash=176, block=-72, kneel=-160, down=160).items():
    KIT_POSES[_n] = dict(KIT_POSES[_n], hook2=_a)                 # hook2: where the far hook points (degrees)
KIT_POSES['cast'] = dict(KIT_POSES['cast'], grip=(13, -50), off=(-9, -36))
KIT_POSES['block'] = dict(KIT_POSES['block'], off=(11, -33))

KIT_GIRL = dict(stance='twin', poses=KIT_POSES, glow='cyan',
    pal=P(armor=SAIL, cloth='navy', trim=BRASS, skin='skin', hair='hred', steel='steel', leather='leather', suit='suit', legs='sand', boot='leather',
          glove='leather', wood='wood', stripe='navy', bandana=SEATEAL, glow='cyan', eye=ramp('#1f6f8a')),
    hair='bob', body=('leather', {}), flaps=P(pal='armor', L=0.7),
    weapon=(w_hook, {}), weapon_front=True, collar=(striped_shirt, {}), arms='bare', pauldron=None, legs='boots', kneepad=False, hand='bare',
    face=P(eye='eye'), belt=P(pouch=True), behind=[hook_far], headgear=[bandana],
    build=P(torso=23.5, thigh=19.3, shin=19.3, uarm=12.2, farm=11.3, head=1.26, bulk=0.88, shoulders=0.9))

CAST = dict(jory=JORY, marisol=MARISOL, tam=TAM, pearl=PEARL, kit=KIT_GIRL)
