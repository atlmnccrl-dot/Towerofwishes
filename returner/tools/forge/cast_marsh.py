# The Mirror Marsh: Nettle (a poisoner), Brannoch (a ferryman's pole), Liesel (a mirror-mage),
# Dagny (a knight on a great toad), Moss (a marsh healer in a reed mask).
import math
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw

HPLUM = ramp('#220a1e', '#3c1030', '#5c1a46', '#82285e', '#aa4178', '#cf6a96', '#eaa0b8')        # berry hair
REED = ramp('#1c1a12', '#33301c', '#4f4a26', '#706a34', '#948c48', '#b8b064', '#d8d48c')         # dry reeds
REEDPALE = ramp('#3a3424', '#5c5436', '#857a4c', '#ada266', '#cfc888', '#ebe6b0', '#fbf8d8')     # a woven mask
OILSKIN = ramp('#15130f', '#25211a', '#393226', '#504634', '#6a5c44', '#877658')                 # a ferryman's cape
MOSSIRON = ramp('#141a1e', '#222d32', '#35464c', '#4f646a', '#70888c', '#98adae', '#c4d2d0', '#e8f0ec')        # pale verdigris steel
TOAD = ramp('#0b130d', '#132016', '#1d3221', '#2b472d', '#3f603a', '#5a7c4a', '#7e9a5e')
TOADBELLY = ramp('#2a3324', '#46523a', '#6a7850', '#92a06c', '#bcc48e', '#e0e2b4')
MAW = ramp('#2a0816', '#4a0d22', '#721430', '#9c1c3e')

# =====================================================================================
# Nettle
# =====================================================================================
def vials(f):
    """a bandolier of vials across the chest, and a round flask in the far hand"""
    cv, tor = f.cv, f.tor; bk, TL = f.bk, f.TL
    a, b = tor(-5.6 * bk, -TL + 5.4), tor(8 * bk, -9)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    for t in (0.2, 0.46, 0.72):
        c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        cv.add(cv.ulimb(c, rot((4.4, 0), ang, c), 1.5, 1.5), f.pal('glow'), line=False, emissive=True)
        cv.add(cv.ulimb(rot((-1.6, 0), ang, c), rot((-0.4, 0), ang, c), 1.6, 1.6), f.pal('trim'), round=1, bias=0, noise=0)

def flask(f):
    cv = f.cv; c = f.g2
    cv.add(cv.um([[(c[0] - 1.2, c[1] - 7), (c[0] + 1.2, c[1] - 7), (c[0] + 1.2, c[1] - 3), (c[0] - 1.2, c[1] - 3)]]), f.pal('trim'), round=1, bias=0, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1] - 0.5, 3.7)]), f.pal('steel'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1] + 0.1, 2.7)]), f.pal('glow'), line=False, emissive=True)

def kerchief(f, pal='cloth'):
    """a cloth tied over the nose and mouth"""
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(-3.4, 1.6), hd(3, 1.0), hd(8.4, 0.6), hd(10.4, 2.2), hd(9.4, 6.4), hd(6.6, 9.4), hd(1.6, 9.4), hd(-3.0, 6.0)], 5)])
    cv.add(m, f.pal(pal), round=4, bias=-0.04, frame=f.HF, noise=0.06, folds=[(1.2, 1.1, 0.1, 0)])
    cv.add(cv.um([[hd(-3.4, 1.4), hd(8.6, 0.4), hd(8.8, 1.5), hd(-3.4, 2.5)]]) & m, f.pal(pal, True), line=False, bias=-0.1, noise=0)

NETTLE = dict(stance='twin', glow='glowgreen',
    pal=P(armor='night', cloth='moss', trim='trim', skin='skin', hair=HPLUM, steel='steel', leather='leather', suit='suit', legs='night', boot='hide',
          glove='leather', glow='glowgreen', eye='glowgreen'),
    cape=('cloak', P(pal='cloth', L=0.6, teeth=7, seed=23, shreds=False)), hair='bob', body=('leather', {}), flaps=P(pal='cloth'),
    weapon=('dagger', P(L=31, curve=0.75)), collar=('hood', P(pal='cloth')), arms='bare', pauldron=None, legs='boots',
    face=P(eye='eye'), belt=P(pouch=True), build=P(bulk=0.86, shoulders=0.9),
    mid=[vials, flask], headgear=[kerchief])

# =====================================================================================
# Brannoch
# =====================================================================================
def w_ferrypole(f):
    """a long plain pole ending in an iron hook; a lantern hangs from it and always hangs straight down"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-30), wp(78), 1.35, 1.15), f.pal('wood'), round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-28, -4, 22): cv.add(cv.ulimb(wp(x0), wp(x0 + 3.0), 1.9, 1.9), f.pal('leather'), round=2, bias=0.06, noise=0)
    cv.add(cv.ulimb(wp(72), wp(77), 2.0, 2.0), f.pal('steel'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([ribbon([wp(76, 0), wp(86, -2.0), wp(92, 3.6), wp(88, 9.6), wp(82.6, 8.0)], [1.5, 1.5, 1.4, 1.2, 0.5])]), f.pal('steel'), round=2, bias=0.02, noise=0)
    cv.add(cv.um([[wp(77, -1.5), wp(90, -6.5), wp(79, 0.6)]]), f.pal('steel'), round=2, bias=0.04, noise=0)         # the spike beside the hook
    h = wp(73.5, 0)                                                                                                    # the lantern's ring
    top = min(h[1] + 5.5, -10.5); lx = h[0] - f.w * 2.6 + 0.7 * f.sn(1.3)
    cv.add(cv.um([[(h[0] - 0.5, h[1]), (h[0] + 0.5, h[1]), (lx + 0.5, top), (lx - 0.5, top)]]), [(40, 34, 60)], line=False, cast=False)
    cv.add(cv.um([[(lx - 2.2, top), (lx + 2.2, top), (lx + 4.2, top + 2.6), (lx - 4.2, top + 2.6)]]), f.pal('steel'), round=2, bias=0.0, noise=0)
    cv.add(cv.um([[(lx - 3.6, top + 2.6), (lx + 3.6, top + 2.6), (lx + 3.6, top + 9.4), (lx - 3.6, top + 9.4)]]), f.pal('steel'), round=2, bias=-0.1, noise=0)
    cv.add(cv.um([[(lx - 2.5, top + 3.4), (lx + 2.5, top + 3.4), (lx + 2.5, top + 8.6), (lx - 2.5, top + 8.6)]]), f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[(lx - 0.35, top + 3.4), (lx + 0.35, top + 3.4), (lx + 0.35, top + 8.6), (lx - 0.35, top + 8.6)]]), [(60, 40, 40)], line=False, cast=False)
    cv.add(cv.um([[(lx - 4.2, top + 9.4), (lx + 4.2, top + 9.4), (lx + 3.2, top + 10.8), (lx - 3.2, top + 10.8)]]), f.pal('steel'), round=2, bias=0.0, noise=0)
    f.points['tip'] = wp(90, 2); f.points['lamp'] = (lx, top + 6); f.reach = 92

def brim_hat(f, pal='hat'):
    """a wide-brimmed ferryman's hat, the brim dipped over the eyes"""
    cv, hd = f.cv, f.hd
    crown = cv.um([spline([hd(-9.4, -6.4), hd(-8.6, -13.4), hd(-3.6, -17.2), hd(3.4, -16.6), hd(7.2, -12.6), hd(8.2, -6.4)], 6)])
    cv.add(crown, f.pal(pal), round=6, bias=-0.1, frame=f.HF, noise=0.1, nscale=3)
    cv.add(cv.um([[hd(-9.2, -9.8), hd(8.2, -9.4), hd(8.2, -7.0), hd(-9.2, -7.2)]]) & crown, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.04)
    brim = cv.um([spline([hd(-19, -5.6), hd(-10, -8.4), hd(0, -8.2), hd(11, -7.2), hd(19.6, -3.4), hd(11, -3.6), hd(0, -4.8), hd(-10, -4.8)], 6)])
    cv.add(brim, f.pal(pal), round=3, bias=0.04, frame=f.HF, noise=0.08, nscale=3)

BRANNOCH = dict(stance='pole', glow='glowgold',
    pal=P(armor='moss', cloth=OILSKIN, hat=OILSKIN, trim='trim', skin='skintan', hair='hgrey', steel='iron', leather='leather', suit='suit', legs='hide', boot='leather',
          sleeve='moss', glove='hide', wood='wood', glow='glowgold', scarf='sand', eye='hbrown'),
    cape=('cloak', P(pal='cloth', L=0.6, flow=0.4, teeth=4, shreds=False, seed=71)), hair='short', body=('leather', {}), flaps=P(pal='armor', L=1.5),
    tail=(True, P(pal='armor', L=0.9, seed=73)),
    weapon=(w_ferrypole, {}), collar=('scarf', P(pal='scarf', big=1.3)), arms='sleeve', pauldron=None, legs='boots', kneepad=False,
    face=P(eye='eye', beard='hair'), belt=P(pouch=True), headgear=[brim_hat],
    build=P(bulk=1.2, shoulders=1.2, torso=29))

# =====================================================================================
# Liesel
# =====================================================================================
def w_mirror(f, L=38, down=41):
    """an oval mirror on a long silver handle; its face is lit"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.15, 1.0), f.pal('steel'), round=2, bias=0.0, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 7): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('violet'), round=2, bias=0.1, noise=0)
    cv.add(cv.um([[wp(L - 3, -2.6), wp(L + 4, -6.0), wp(L + 2.4, 0), wp(L + 4, 6.0), wp(L - 3, 2.6)]]), f.pal('steel'), round=2, bias=0.06, noise=0)
    c = wp(L + 14.5, 0)
    def el(rx, ry, n=22): return [rot((math.cos(2 * math.pi * i / n) * rx, math.sin(2 * math.pi * i / n) * ry), f.wa, c) for i in range(n)]
    rim = cv.um([el(12.6, 9.0)]); glass = cv.um([el(10.2, 6.7)])
    cv.add(rim, f.pal('steel'), round=3, contrast=1.2, bias=0.02, noise=0.04, frame=f.WF)
    cv.add(glass, f.pal('glow'), line=False, emissive=True, round=6, bias=0.1, noise=0)
    cv.add(cv.um([[rot((-6.4, -5), f.wa, c), rot((-3.4, -5), f.wa, c), rot((2.6, 5), f.wa, c), rot((-0.4, 5), f.wa, c)], [rot((0.6, -5), f.wa, c), rot((1.8, -5), f.wa, c), rot((7.8, 5), f.wa, c), rot((6.6, 5), f.wa, c)]]) & glass, [(255, 255, 255)], line=False)
    cv.add(cv.um([[wp(L + 26.6, -1.8), wp(L + 31.6, 0), wp(L + 26.6, 1.8)]]), f.pal('steel'), round=1, bias=0.1, noise=0)
    f.points['tip'] = c; f.reach = L + 28

def shards(f):
    """three slivers of mirror that hang in the air behind her"""
    cv, N = f.cv, f.neck
    for i, (dx, dy, s, a0) in enumerate([(-19, -15, 3.4, 0.5), (-27, 3, 2.6, 2.2), (-18, 20, 3.0, 4.0)]):
        c = (N[0] + dx - f.w * 3.5, N[1] + dy + 2.0 * f.sn(a0))
        a = 0.45 + i * 0.85 + 0.25 * f.sn(a0 + 1)
        m = cv.um([[rot((0, -s * 1.7), a, c), rot((s * 0.85, 0), a, c), rot((0, s * 1.7), a, c), rot((-s * 0.85, 0), a, c)]])
        cv.add(m, f.pal('steel'), round=2, bias=0.1, noise=0)
        cv.add(ndi.binary_erosion(m) & m, f.pal('glow'), line=False, emissive=True)

LIESEL = dict(stance='staff', glow='glowviolet',
    pal=P(armor='bone', robe='bone', coat='violet', cloth='violet', violet='violet', trim='steel', skin='skin', hair='hblack', steel='steel', leather='leather', suit='suit',
          sleeve='bone', boot='leather', wood='wood', glow='glowviolet', eye='glowviolet'),
    hair='bun', body=('robe', P(emblem='gem')), skirt=P(pal='robe', open_coat='coat'), weapon=(w_mirror, {}), collar=('scarf', P(pal='cloth', big=0.95)),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='eye'), belt=P(pouch=False),
    build=P(bulk=0.9, shoulders=0.9), behind=[shards])

# =====================================================================================
# Moss
# =====================================================================================
def reed_cape(f, pal='reed'):
    """a cape of hanging reeds over a short backing"""
    cv, N, w = f.cv, f.neck, f.w
    cloak(f, pal=pal, L=0.62, flow=0.22, teeth=5, shreds=False, lit=False, seed=61)
    for i in range(10):
        x0 = N[0] + 3 - i * 2.0; y0 = N[1] + 1 + abs(i - 3) * 0.5
        ln = 40 + (i * 7 % 11) + i * 1.2
        cs = [(x0, y0), (x0 - 2 - i * 0.5 - w * 1.5, y0 + ln * 0.35), (x0 - 4 - i * 0.9 - w * 3 + 0.8 * f.sn(i), y0 + ln * 0.7), (x0 - 5 - i * 1.2 - w * 5 + 1.6 * f.sn(i + 0.8), y0 + ln)]
        cv.add(cv.um([ribbon(cs, [1.5, 1.6, 1.3, 0.35])]), f.pal(pal, i % 2 == 1), round=2, bias=-0.06 if i % 2 else 0.02, noise=0.04)

def reed_mask(f):
    """a woven reed mask over the whole face: two lit eye holes, a crest of reeds"""
    cv, hd = f.cv, f.hd
    for i, (x0, x1, y1, wd, o) in enumerate([(2.0, -1.6, -21, 0.9, 0.2), (4.0, 3.0, -24.5, 0.9, 1.1), (6.0, 7.6, -22, 0.9, 2.0), (7.4, 11.6, -18, 0.8, 2.8)]):
        b = hd(x0, -9); t = hd(x1, y1); t = (t[0] - f.w * 2 + 0.8 * f.sn(o), t[1])
        cv.add(cv.um([ribbon([b, ((b[0] + t[0]) / 2, (b[1] + t[1]) / 2), t], [wd, wd, 0.5])]), f.pal('reed'), round=1, bias=0.05, noise=0)
        if i in (1, 2): cv.add(cv.ulimb(((b[0] + t[0] * 3) / 4, (b[1] + t[1] * 3) / 4), t, 1.5, 1.4), f.pal('wood'), round=2, bias=0.1, noise=0)       # cattail heads
    m = cv.um([spline([hd(1.0, -10.4), hd(7.6, -9.8), hd(11.2, -3), hd(10.8, 4.4), hd(7.8, 11.4), hd(3.2, 12.6), hd(0.4, 5.4), hd(0.0, -4)], 6)])
    cv.add(m, f.pal('mask'), round=5, bias=-0.04, frame=f.HF, noise=0.04, folds=[(0.0, 2.4, 0.2, 0)])
    for y0 in (-6.6, 6.8): cv.add(cv.um([[hd(-0.4, y0), hd(11.6, y0), hd(11.6, y0 + 1.3), hd(-0.4, y0 + 1.3)]]) & m, f.pal('leather'), line=False, bias=0.06, noise=0)
    cv.add(cv.um([spline([hd(3.4, -1.4), hd(5.2, -3.4), hd(7.4, -3.0), hd(7.6, -0.8), hd(5.4, 0.2)], 4)]) & m, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[hd(9.6, -3.0), hd(10.8, -2.6), hd(10.6, -0.6), hd(9.6, -0.4)]]) & m, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[hd(7.4, 3.4), hd(10.4, 3.0), hd(10.2, 3.9), hd(7.4, 4.3)]]) & m, [f.pal('mask')[0]], line=False)                                   # a breathing slit

def w_wisp(f, L=50, down=44):
    """a gnarled crook; a bundle of herbs tied under it, a wisp light hanging from its end"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.35, 1.15), f.pal('wood'), round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-6, 7): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), f.pal('leather'), round=2, bias=0.06, noise=0)
    cv.add(cv.um([ribbon([wp(L, 0), wp(L + 9, -3), wp(L + 15, 3.4), wp(L + 11, 10.4), wp(L + 4.6, 8.6)], [1.5, 1.5, 1.4, 1.2, 0.7])]), f.pal('wood'), round=2, bias=0.14, noise=0)
    b = wp(L - 9, 0)                                                                                      # the herbs
    for i, (dx, ln) in enumerate([(-3.2, 9), (-0.6, 11.5), (2.2, 8.5)]):
        cv.add(cv.um([ribbon([b, (b[0] + dx * 0.6 - f.w, b[1] + ln * 0.5), (b[0] + dx - f.w * 2 + 0.5 * f.sn(i), b[1] + ln)], [1.0, 1.5, 0.3])]), f.pal('herb'), round=2, bias=0.02 - i * 0.05, noise=0)
    cv.add(cv.ulimb(wp(L - 10.2), wp(L - 7.8), 1.9, 1.9), f.pal('leather'), round=2, bias=0.06, noise=0)
    h = wp(L + 5, 9)
    top = min(h[1] + 4.5, -9.5); c = (h[0] - f.w * 2.4 + 0.7 * f.sn(1.1), top + 5.6)
    cv.add(cv.um([[(h[0] - 0.45, h[1]), (h[0] + 0.45, h[1]), (c[0] + 0.45, top), (c[0] - 0.45, top)]]), [(60, 56, 86)], line=False, cast=False)
    fl = 1.2 * f.sn(2.3)
    cv.add(cv.um([spline([(c[0] + fl * 0.4, c[1] - 6.6 - abs(fl)), (c[0] + 3.4, c[1] - 0.4), (c[0] + 2.4, c[1] + 2.8), (c[0], c[1] + 3.8), (c[0] - 2.4, c[1] + 2.8), (c[0] - 3.4, c[1] - 0.4)], 5)]), f.pal('glow'), line=False, emissive=True, round=4, bias=0.1, noise=0)
    f.points['tip'] = c; f.reach = L + 14

MOSS = dict(stance='staff', glow='glowwhite',
    pal=P(armor='sand', robe='sand', cloth='moss', reed=REED, mask=REEDPALE, herb='moss', trim=REED, skin='skindark', hair='hbrown', steel='steel', leather='leather', suit='suit',
          sleeve='sand', boot='hide', wood='wood', glow='glowwhite'),
    cape=(reed_cape, {}), hair='bald', hood=P(pal='cloth'), body=('robe', {}), skirt=P(pal='robe'), weapon=(w_wisp, {}),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='glowwhite', glow=True), belt=P(pouch=True),
    headgear=[reed_mask])

# =====================================================================================
# Dagny and her toad
# =====================================================================================
PLUME = ramp('#3a3350', '#5a5072', '#847a98', '#b0a6ba', '#d6cdd6', '#efe8e6', '#fffaf2')

def _pal(spec, name, far=False):
    r = spec['pal'][name]; r = R[r] if isinstance(r, str) else r
    return dark(r) if far else r

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def toad(cv, spec, P, ph, rein_to=None):
    """the great toad under the saddle (the rider's hip). Pose flags: lift (belly off the ground), tl (tilt in
    degrees, negative lifts the nose), leap (hind legs thrown back), maw (mouth open), puff (throat), flat (down)"""
    S = P['hip']; lift = P.get('lift', 0.0); tl = math.radians(P.get('tl', 0.0)); leap = max(0.0, min(1.0, P.get('leap', 0.0)))
    maw = P.get('maw', 0.0); puff = P.get('puff', 0.0); flat = max(0.0, min(1.0, P.get('flat', 0.0)))
    sx, sy = S[0], S[1] + 4.0
    h = max(16.0, -sy - lift)
    L = max(82.0, min(112.0, 90.0 * (44.0 / h) ** 0.45))
    A, Af, B = _pal(spec, 'toad'), _pal(spec, 'toad', True), _pal(spec, 'belly')
    O = (sx, sy)
    def tp(x, y): return rot((x * L, y * h), tl, O)
    def sp(x, y): return rot((x, y), tl, O)
    gy = -2.6                                                    # where a planted foot's bones lie
    sn = lambda o=0.0: math.sin(ph + o)

    def hind(far):
        dx = 6.0 if far else 0.0; C = Af if far else A
        J = tp(-0.25, 0.60); J = (J[0] + dx, J[1] - (1.5 if far else 0))
        Kg = (sx - 0.42 * L + dx, gy - 0.6); Tg = (Kg[0] + 21, gy)
        Kl = rot((-33, 13), tl, J); Tl = (Kl[0] - 15, Kl[1] + 7)
        Kf = (sx - 0.56 * L + dx, gy - 0.4); Tf = (Kf[0] - 17, gy)
        K = _lerp(_lerp(Kg, Kl, leap), Kf, flat); T = _lerp(_lerp(Tg, Tl, leap), Tf, flat)
        K = (K[0], min(K[1], gy)) if leap < 0.3 else K
        kn = ik(J, K, 27, 26, -1); kn = (kn[0], min(kn[1], -4.5 - (lift if leap < 0.3 else 0) * 0.3))
        cv.add(cv.ulimb(J, kn, 11.5, 8.0), C, round=7, bias=-0.06, noise=0.14, nscale=4, seed=3)
        cv.add(cv.ulimb(kn, K, 6.2, 4.0), C, round=4, bias=-0.1, noise=0.1, nscale=4, seed=4)
        cv.add(cv.ulimb(K, T, 3.6, 2.4), C, round=3, bias=-0.04, noise=0.05)
        a = math.atan2(T[1] - K[1], T[0] - K[0])
        for da in (-0.5, 0.0, 0.5):
            q = rot((7.5, 0), a + da, T); q = (q[0], min(q[1], 0.6) if leap < 0.3 else q[1])
            cv.add(cv.ulimb(T, q, 1.8, 1.3), C, round=2, bias=0.02, noise=0)

    def fore(far):
        dx = 7.0 if far else 0.0; C = Af if far else A
        Q = tp(0.30, 0.80); Q = (Q[0] + dx, Q[1] - (1.5 if far else 0))
        Hg = (sx + 0.37 * L + dx, gy); Hl = rot((19, 9), tl, Q); Hf = (sx + 0.54 * L + dx, gy)
        H = _lerp(_lerp(Hg, Hl, leap), Hf, flat)
        el = ik(Q, H, 13.5, 13.0, 1); el = (el[0], min(el[1], -3.6) if leap < 0.3 else el[1])
        cv.add(cv.ulimb(Q, el, 6.2, 4.6), C, round=4, bias=-0.06, noise=0.12, nscale=4, seed=5)
        cv.add(cv.ulimb(el, H, 4.4, 3.2), C, round=3, bias=-0.08, noise=0.08)
        a = 0.0 if leap < 0.3 else math.atan2(H[1] - el[1], H[0] - el[0])
        for da in (-0.55, 0.0, 0.5):
            q = rot((6.4, 0), a + da, H); q = (q[0], min(q[1], 0.6) if leap < 0.3 else q[1])
            cv.add(cv.ulimb(H, q, 1.7, 1.2), C, round=2, bias=0.02, noise=0)

    hind(True); fore(True)
    body = cv.um([spline([tp(-0.43, 0.66), tp(-0.37, 0.28), tp(-0.18, 0.04), tp(0.04, 0.0), tp(0.24, 0.02), tp(0.42, 0.05), tp(0.56, 0.15), tp(0.645, 0.34),
                          tp(0.63, 0.52), tp(0.52, 0.74), tp(0.30, 0.97), tp(-0.02, 1.0), tp(-0.34, 0.96)], 7)])
    BF = cv.fr(O, tl)
    cv.add(body, A, round=13, contrast=1.05, bias=-0.04, frame=BF, noise=0.2, nscale=4.5, seed=13)
    belly = cv.um([[tp(0.68, 0.50), tp(0.50, 0.56), tp(0.24, 0.70), tp(-0.08, 0.80), tp(-0.46, 0.84), tp(-0.5, 1.3), tp(0.7, 1.3)]]) & body
    cv.add(belly, B, round=8, contrast=0.9, bias=-0.2, frame=BF, noise=0.1, nscale=5, line=False, cast=False)
    # darker blotches down the back, then warts
    for (x, y, r) in [(-0.27, 0.36, 5.0), (0.24, 0.20, 4.4), (-0.36, 0.62, 3.6), (0.14, 0.46, 3.4), (0.40, 0.26, 3.6), (0.54, 0.26, 2.6)]:
        cv.add(cv.um(circles=[(*tp(x, y), r)]) & body & ~belly, [A[1]], line=False)
    for (x, y, r) in [(-0.30, 0.30, 2.1), (-0.22, 0.48, 1.6), (-0.37, 0.52, 1.8), (0.22, 0.16, 2.0), (0.31, 0.36, 1.6), (0.17, 0.42, 1.5), (-0.12, 0.58, 1.8), (0.05, 0.62, 1.4), (0.47, 0.22, 1.8), (0.55, 0.34, 1.4), (-0.29, 0.72, 1.5), (0.38, 0.46, 1.4)]:
        c = tp(x, y)
        cv.add(cv.um(circles=[(c[0], c[1], r)]) & body, [A[5]], line=False)
        cv.add(cv.um(circles=[(c[0] - 0.4, c[1] - 0.5, r * 0.45)]) & body, [A[6]], line=False)
    # the throat: a pale pouch that swells
    tr = 4.8 + 1.6 * sn() + 6.0 * puff
    tc = tp(0.495, 0.67); tc = (tc[0], min(tc[1] + tr * 0.2, -tr - 0.5))
    cv.add(cv.um(circles=[(tc[0], tc[1], tr)]), B, round=6, contrast=0.9, bias=-0.02, noise=0.05, line=False)
    # the mouth
    if maw > 0.3:
        jaw = cv.um([spline([tp(0.36, 0.50), tp(0.52, 0.52 + 0.10 * maw), tp(0.66, 0.50 + 0.30 * maw), tp(0.60, 0.62 + 0.30 * maw), tp(0.46, 0.80)], 5)])
        cv.add(jaw, B, round=5, contrast=0.9, bias=-0.1, noise=0.05)
        gap = cv.um([spline([tp(0.345, 0.47), tp(0.50, 0.44), tp(0.655, 0.44), tp(0.64, 0.46 + 0.26 * maw), tp(0.50, 0.50 + 0.10 * maw)], 5)])
        cv.add(gap, MAW, line=False, round=3, bias=-0.1, noise=0)
        cv.add(cv.um([spline([tp(0.47, 0.48 + 0.08 * maw), tp(0.56, 0.47 + 0.10 * maw), tp(0.63, 0.47 + 0.20 * maw), tp(0.55, 0.50 + 0.16 * maw)], 4)]) & gap, [(214, 110, 130)], line=False)
    else:
        cv.add(cv.um([ribbon([tp(0.65, 0.44), tp(0.52, 0.50), tp(0.38, 0.50), tp(0.32, 0.44)], [0.7, 0.7, 0.7, 0.4])]) & body, [A[0]], line=False)
    cv.add(cv.um(circles=[(*tp(0.60, 0.27), 0.9)]) & body, [A[0]], line=False)                     # the nostril
    # the eye: a bump on the head, lit
    ec = tp(0.43, 0.03)
    cv.add(cv.um(circles=[(ec[0], ec[1], 7.4)]), A, round=5, bias=0.0, noise=0.1, nscale=3)
    e2 = (ec[0] + 1.2, ec[1] - 0.6)
    cv.add(cv.um(circles=[(e2[0], e2[1], 4.6)]), [A[0]], line=False)
    cv.add(cv.um(circles=[(e2[0], e2[1], 3.7)]), _pal(spec, 'glow'), line=False, emissive=True)
    cv.add(cv.um([[rot((-3.1, -0.8), tl, e2), rot((3.1, -0.8), tl, e2), rot((3.1, 0.8), tl, e2), rot((-3.1, 0.8), tl, e2)]]), [(16, 22, 16)], line=False)
    # the bridle, the girth, the blanket, the saddle
    Lr = _pal(spec, 'leather')
    cv.add(cv.um([[tp(0.505, 0.12), tp(0.535, 0.14), tp(0.525, 0.64), tp(0.495, 0.68)]]) & body, Lr, line=False, round=2, bias=0.1, noise=0)
    bit = tp(0.515, 0.47)
    cv.add(cv.um(circles=[(bit[0], bit[1], 1.7)]), _pal(spec, 'trim'), round=1, bias=0, noise=0)
    cv.add(cv.um([[sp(-3, 12), sp(2.5, 12), sp(4, h * 0.99), sp(-1.5, h * 0.99)]]) & body, Lr, line=False, round=2, bias=0.08, noise=0.04)
    bl = cv.um([[sp(-15, 0.6), sp(13.5, 0.6), sp(15.5, 15)] + ragged(sp(15.5, 15), sp(-16.5, 16), 4, 3.0, 77, (0, -1))[1:]])
    cv.add(bl, _pal(spec, 'cloth'), round=5, bias=-0.12, frame=BF, noise=0.08, folds=[(0.1, 0.6, 0.08, ph)])
    cv.add(band(bl, 0, 1, 2) & bl, _pal(spec, 'trim'), line=False, round=2, bias=-0.12, noise=0.04)
    seat = cv.um([spline([sp(-14, -6.5), sp(-10.5, -1.4), sp(0, 0.2), sp(9.5, -1.6), sp(12.5, -5.5), sp(13, 2.6), sp(0, 4.6), sp(-13.6, 2.6)], 6)])
    cv.add(seat, Lr, round=4, bias=0.08, frame=BF, noise=0.06)
    hind(False); fore(False)
    if rein_to is not None:
        a = math.atan2(rein_to[1] - bit[1], rein_to[0] - bit[0]); n = (-math.sin(a) * 0.5, math.cos(a) * 0.5)
        cv.add(cv.um([[(bit[0] + n[0], bit[1] + n[1]), (rein_to[0] + n[0], rein_to[1] + n[1]), (rein_to[0] - n[0], rein_to[1] - n[1]), (bit[0] - n[0], bit[1] - n[1])]]), [Lr[1]], line=False, cast=False)
    return dict(mount_eye=e2, mount_mouth=tp(0.62, 0.48))

def w_lance(f):
    """a rider's lance: a guard plate before the hand, a lit head, a split pennant"""
    cv, wp, w = f.cv, f.wp, f.w
    cv.add(cv.ulimb(wp(-24), wp(70), 1.5, 1.05), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    cv.add(cv.ulimb(wp(-25.5), wp(-23), 2.0, 2.0), f.pal('trim'), round=2, noise=0)
    b0, b1 = wp(65, 0), wp(54, 0); mid = _lerp(b0, b1, 0.5)
    t0 = (mid[0] - 20 + w * 4, mid[1] + 3 + 2.2 * f.sn(0.6)); t1 = (mid[0] - 17 + w * 4, mid[1] + 11 + 2.6 * f.sn(1.4)); nt = (mid[0] - 11 + w * 3, mid[1] + 6 + 1.6 * f.sn(1.0))
    cv.add(cv.um([[b0, t0, nt, t1, b1]]), f.pal('cloth'), round=3, bias=-0.06, noise=0.06, folds=[(0.3, 0.7, 0.1, f.ph)])
    cv.add(cv.um([[wp(5, -1.5), wp(9, -5.6), wp(11.2, -5.6), wp(11.2, 5.6), wp(9, 5.6), wp(5, 1.5)]]), f.pal('armor'), round=3, bias=0.02, frame=f.WF)
    cv.add(cv.ulimb(wp(66), wp(69), 1.9, 1.9), f.pal('trim'), round=2, noise=0)
    head = cv.um([spline([wp(69, -1.3), wp(74, -4.0), wp(80, -2.8), wp(91, 0), wp(80, 2.8), wp(74, 4.0), wp(69, 1.3)], 5)])
    cv.add(head, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.04)
    core = cv.um([spline([wp(69, -0.3), wp(74, -2.2), wp(80, -1.3), wp(87.6, 0), wp(80, 1.3), wp(74, 2.2), wp(69, 0.3)], 5)])
    kit._glow_edge(f, head, core)
    f.points['tip'] = wp(90, 0); f.reach = 91

def buckler(f, pal='shield', r=9.6):
    cv = f.cv; c = f.g2
    m = cv.um(circles=[(c[0], c[1], r)])
    cv.add(m, f.pal(pal), round=7, contrast=1.1, bias=-0.08, noise=0.06, frame=cv.fr(c, 0))
    cv.add(m & ~ndi.binary_erosion(m, iterations=2), f.pal('steel'), round=2, bias=-0.1, noise=0.04)
    for i in range(4):
        q = rot((r * 0.58, 0), math.pi / 4 + i * math.pi / 2, c); cv.add(cv.um(circles=[(q[0], q[1], 1.1)]), f.pal('trim'), line=False, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1], 2.9)]), f.pal('trim'), round=2, bias=0, noise=0)
    cv.add(cv.um(circles=[(c[0], c[1], 1.3)]), f.pal('glow'), line=False, emissive=True)

def sallet(f):
    """an open helm with a brow rim and a ridge, a pale plume streaming back"""
    cv, hd, w = f.cv, f.hd, f.w
    root = hd(-5, -12.4)
    cs = [root, (root[0] - 9 + w * 3, root[1] - 5 + 1.2 * f.sn(.4)), (root[0] - 20 + w * 5, root[1] - 2 + 2.2 * f.sn(1.3)), (root[0] - 29 + w * 7, root[1] + 7 + 3.0 * f.sn(2.2))]
    cv.add(cv.um([ribbon(cs, [2.0, 3.6, 3.2, 0.4])]), f.pal('plume'), round=3, bias=-0.1, noise=0.06, folds=[(1.3, 0.8, 0.1, f.ph)])
    m = cv.um([spline([hd(9.0, -5.4), hd(6.6, -11.8), hd(-1, -14.0), hd(-8.8, -11.4), hd(-11.6, -4), hd(-10.6, 3.4), hd(-6.6, 5.2), hd(-3.6, 2.2), hd(-2.6, -2.4), hd(1.4, -4.6), hd(6, -4.4)], 6)])
    cv.add(m, f.pal('armor'), round=7, contrast=1.2, bias=-0.02, frame=f.HF)
    cv.add(band(m, 0, 1, 2) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    cv.add(cv.um([[hd(-9.4, -11.4), hd(-1, -15.6), hd(7, -12.4), hd(6.2, -11.0), hd(-1, -13.6), hd(-8.6, -10.2)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)

def dagny(cv, spec, P, ph):
    if P.get('bust'): return kit.figure(cv, spec, P, ph)
    g = Fig(cv, spec, P, ph)                                    # only to learn where the rein hand is
    pts = toad(cv, spec, P, ph, rein_to=g.g2)
    f = kit.figure(cv, spec, P, ph)
    f.points.update(pts)
    return f

def _ride(hip, lean, head, grip, wang, off, sway=0.0, **toadflags):
    d = dict(hip=hip, lean=lean, head=head, grip=grip, wang=wang, lead=None, off=off, sway=sway,
             footF=(hip[0] + 4.5, hip[1] + 29.0), footB=(hip[0] + 2.5, hip[1] + 28.0), lift=0.0, tl=0.0, leap=0.0, maw=0.0, puff=0.0, flat=0.0)
    d.update(toadflags); return d

RIDE = dict(
    guard=_ride((-6, -48), 4, 0, (6, -56), -60, (15, -61)),
    wind=_ride((-11, -43), -8, 4, (-15, -62), -12, (12, -56), 0.8, tl=4, puff=0.4),
    swing=_ride((0, -51), 14, -2, (6, -63), -6, (10, -59), -0.5, lift=3, tl=-9, leap=0.45),
    hit=_ride((15, -53), 26, -8, (31, -59), 4, (6, -55), -1.3, lift=6, tl=-5, leap=0.95, maw=1.0),
    back=_ride((6, -49), 14, -3, (20, -57), -8, (10, -59), -0.4, lift=1, tl=-2, leap=0.25),
    cast=_ride((-6, -49), -2, -10, (3, -78), -86, (15, -63), 0.5, puff=1.0),
    hurt=_ride((-14, -46), -16, 12, (-10, -61), -104, (4, -65), 1.4, tl=-9),
    dash=_ride((8, -68), 30, -12, (-2, -68), -2, (23, -72), -1.6, lift=18, tl=-17, leap=1.0),
    block=_ride((-6, -40), 6, 3, (-5, -50), -82, (20, -56), 0.1, tl=2),
    kneel=_ride((-8, -37), 24, 24, (13, -47), -86, (10, -36), 0.3, tl=6, flat=0.4),
    down=_ride((-10, -26), 64, 18, (20, -13), 5, (26, -11), 0.0, flat=1.0),
    smear_swing=None, smear_hit=None,
)

DAGNY = dict(stance='pole', glow='glowgreen', builder=dagny, poses=RIDE,
    pal=P(armor=MOSSIRON, cloth='violet', trim='trim', skin='skin', hair='hblond', steel='steel', leather='leather', suit='suit', shield='teal', plume=PLUME,
          wood='wood', glow='glowgreen', toad=TOAD, belly=TOADBELLY, eye='glowgreen'),
    hair='tail', body=('plate', P(emblem='gem')), tabard=(True, P(pal='cloth', L=0.55, marks=False)),
    weapon=(w_lance, {}), collar=('scarf', P(pal='cloth')), arms='plate', pauldron='round', legs='greaves',
    face=P(eye='eye'), mid=[buckler], headgear=[sallet], belt=P(pouch=False),
    build=P(thigh=20, shin=20), body_box=dict(top=146, w=124, cx=12, cy=68))

CAST = dict(nettle=NETTLE, brannoch=BRANNOCH, liesel=LIESEL, dagny=DAGNY, moss=MOSS)
