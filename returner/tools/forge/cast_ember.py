# Emberfall: a forge city under ash snow. The five who join there.
#   hale (a smith, a forge hammer) · cindra (a dancer, two brands) · ottoline (a tinker, a clockwork owl)
#   garrick (behind a slag shield) · pip (a bellows-boy, firecrackers)
from kit import *
import stances

def P(**kw): return kw

SOOT = ramp('#0e0b0f', '#18131a', '#241d24', '#332a30', '#463a3e', '#5d4e50', '#7a6a68')
CINDER = ramp('#120e14', '#1f1820', '#2f252e', '#43343c', '#5a474c', '#766060', '#9a8480', '#c4b0a8')   # warm, scorched iron
BRASS = ramp('#2e1a10', '#553218', '#825320', '#b07c2c', '#d8a844', '#f2d47a', '#fff3c0')
SLAG = ramp('#060508', '#0c0a10', '#141118', '#1e1a23', '#2a2530', '#3a333f', '#4c4350')
APRON = ramp('#1c0f12', '#301a1a', '#4a2a22', '#67402c', '#855a3a', '#a67a50', '#c69c6c')
COAT = ramp('#2a1c1c', '#46302a', '#67483a', '#8a664c', '#ad8a64', '#cfae84', '#ecd4a8')
EMBER = ramp('#ff3a22', '#ff8a3c', '#ffe09a')                       # fire: the red light of the forges
FIRE = ramp('#e8301a', '#ff6a24', '#ffae3c', '#ffe890')
LENS = ramp('#16405c', '#2f8fb4', '#8fe4f6', '#e6fdff')
EMBERC = (255, 104, 58)

def bare_figure(cv, spec, Pz, ph):
    """the kit's figure with the far arm bare as well (the kit draws that arm in the armour's colour)"""
    mark = {}
    sp = dict(spec, behind=list(spec.get('behind', [])) + [lambda f: mark.setdefault('i', len(f.cv.parts))])
    f = figure(cv, sp, Pz, ph)
    sk = dark(f.pal('skin'), 6, 0.84)
    for p in cv.parts[mark['i']:mark['i'] + 2]: p['ramp'] = sk
    return f

def with_keys(S, key, vals, **flags):
    """a stance with one more value in every pose (where a companion flies, pose by pose)"""
    out = dict(S)
    for name, v in vals.items(): out[name] = dict(S[name], **{key: v})
    for name, fl in flags.items(): out[name] = dict(out[name], **fl)
    return out

# =====================================================================================
# Hale: a smith, bald, a red beard, a leather apron, a forge hammer with a hot face
# =====================================================================================
def skull(f, pal='skin'):
    """the back of a bald head (the kit's face is only the front of it)"""
    hd = f.hd
    m = f.cv.um([spline([hd(5, -9.4), hd(0, -11.6), hd(-6, -10.4), hd(-9.6, -5), hd(-9.4, 1.5), hd(-6.4, 6), hd(-2, 6.4), hd(1, 0), hd(3, -5)], 6)])
    f.cv.add(m, f.pal(pal), round=7, contrast=0.9, bias=-0.16, noise=0.03, frame=f.HF)

def bald_top(f):
    """skin over the seam between the face and the skull, and the ear again"""
    hd = f.hd; S = f.pal('skin')
    m = f.cv.um([spline([hd(3.2, -9.2), hd(-2, -10.8), hd(-6.6, -9.2), hd(-8.6, -4), hd(-8.2, 1.5), hd(-5.6, 4.6), hd(-2.6, 4.4), hd(-0.6, 0), hd(0.6, -5)], 6)])
    f.cv.add(m, S, round=7, contrast=0.9, bias=-0.12, noise=0.03, frame=f.HF, line=False, cast=False)
    f.cv.add(f.cv.um(circles=[(*hd(-2.6, 0.6), 1.8 * f.hs)]), [S[2]], line=False)
    f.cv.add(f.cv.um(circles=[(*hd(-2.2, 0.6), 0.9 * f.hs)]), [S[1]], line=False)

def apron(f, pal='apron'):
    """a smith's apron: a bib on the chest, a long panel over the thighs"""
    cv, tor, w, bk, TL = f.cv, f.tor, f.w, f.bk, f.TL; A = f.pal(pal)
    bib = cv.um([[tor(-1.0 * bk, -TL + 9), tor(8.6 * bk, -TL + 10), tor(8.4 * bk, -3), tor(-3.4 * bk, -3.4)]])
    cv.add(bib, A, round=5, bias=-0.1, frame=f.TF, noise=0.12, nscale=3.5)
    cv.add(cv.ulimb(tor(0.5 * bk, -TL + 9), tor(-2.6, -TL + 0.6), 0.9, 0.9), f.pal('leather'), round=1, bias=0.1, noise=0)       # the neck strap
    # the panel follows the thigh when he kneels or lies, and hangs when he stands
    th = math.atan2(f.knF[1] - f.hpF[1], f.knF[0] - f.hpF[0]); lie = min(1.0, max(0.0, (abs(math.degrees(f.la)) - 30) / 40))
    wv = 0.55 * (1 - lie); dx, dy = math.cos(th) * (1 - wv), math.sin(th) * (1 - wv) + wv; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    a, b = tor(-4.4 * bk, -4), tor(8.4 * bk, -3.6)
    def dn(p, d, side=0.0): return (p[0] + dx * d - dy * side + w * d * 0.12, min(-1.0, p[1] + dy * d + dx * side))
    low = [a, b, dn(b, 12, -2.4 + 0.5 * f.sn(.4)), dn(b, 25, -1.6 + 0.9 * f.sn(1.0)), dn(a, 26, 0.8 + 0.9 * f.sn(1.8)), dn(a, 11, 1.4)]
    sk = cv.um([low])
    cv.add(sk, A, round=6, bias=-0.14, frame=cv.fr(a, math.atan2(dy, dx) - math.pi / 2), noise=0.12, nscale=3.5, folds=[(0.12, 0.5, 0.08, f.ph)])
    cv.add(band(sk, 0, 1, 2) & sk, [A[1]], line=False)
    # a pocket with the handles of his tongs
    pk = cv.um([[dn(b, 5, 3.5), dn(b, 5, 9.5), dn(b, 12, 9.0), dn(b, 12, 4.0)]]) & sk
    cv.add(pk, A, line=False, bias=0.1, noise=0.08)
    cv.add(cv.um([[dn(b, 5, 3.5), dn(b, 5, 9.5), dn(b, 6.2, 9.4), dn(b, 6.2, 3.6)]]) & sk, [A[1]], line=False)
    cv.add(cv.ulimb(tor(-6.4 * bk, -4.8), tor(8.6 * bk, -4.2), 1.6, 1.6), f.pal('leather'), round=2, bias=0.08, noise=0)            # the tie
    cv.add(cv.um([[tor(3.4 * bk, -6.2), tor(6.6 * bk, -6.0), tor(6.8 * bk, -2.6), tor(3.4 * bk, -2.8)]]), f.pal('trim'), round=2, bias=-0.05, noise=0)

def forge_hammer(f, L=44, back=16, hy=10.0):
    """a long sledge: the face that leads the swing is still hot from the forge"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-back), wp(L), 1.5, 1.4), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-back, -3, 10, L - 9): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 2.0, 2.0), f.pal('trim'), round=2, bias=-0.02, noise=0)
    x0, x1 = L - 5, L + 8
    head = cv.um([[wp(x0, -hy + 2), wp(x0 + 1.5, -hy), wp(x1 - 1.5, -hy), wp(x1, -hy + 2), wp(x1 + 1, hy - 3), wp(x1, hy), wp(x0, hy), wp(x0 - 1, hy - 3)]])
    cv.add(head, f.pal('steel'), round=5, contrast=1.25, bias=-0.1, noise=0.1, frame=f.WF)
    cv.add(cv.um([[wp(x0 - 1, -2.4), wp(x1 + 1, -2.4), wp(x1 + 1, 2.4), wp(x0 - 1, 2.4)]]) & head, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.04)
    hot = cv.um([[wp(x0 - 1, hy - 3.2), wp(x1 + 1, hy - 3.2), wp(x1 + 1, hy + 1), wp(x0 - 1, hy + 1)]]) & head
    cv.add(hot, f.pal('glow'), line=False, emissive=True, round=2, bias=0.1, noise=0)
    cv.add(cv.um([[wp(x0 + 3, hy - 3.2), wp(x0 + 4.3, hy - 3.2), wp(x0 + 5.6, 3.6), wp(x0 + 4.8, 3.6)],
                  [wp(x1 - 3.6, hy - 3.2), wp(x1 - 2.4, hy - 3.2), wp(x1 - 4.4, 4.8), wp(x1 - 5.2, 4.8)]]) & head, f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 2, hy); f.reach = L + 11

_H = stances.HEAVY
HALE_POSES = dict(_H,
    guard=dict(_H['guard'], grip=(3, -33), wang=-34, lead=15),
    back=dict(_H['back'], grip=(12, -32), wang=20),
    block=dict(_H['block'], grip=(8, -32), wang=-80, lead=20),
    cast=dict(_H['cast'], grip=(6, -60), wang=-84))

HALE = dict(stance='heavy', poses=HALE_POSES, builder=bare_figure,
    pal=P(armor=SOOT, cloth='rust', trim='trim', skin='skintan', hair='hred', steel='iron', leather='leather', suit='suit', legs=SOOT, boot='leather',
          glove='leather', wood='wood', apron=APRON, glow='glowgold', eye='hbrown'),
    hair='bald', body=('leather', {}), weapon=(forge_hammer, {}), weapon_front=True, collar=('scarf', P(pal='cloth', big=1.12)),
    arms='bare', pauldron=None, hand='glove', legs='boots', kneepad=False,
    face=P(eye='eye', beard='hair', scar=True), belt=P(pouch=False, buckle=False),
    behind=[skull], mid=[apron], headgear=[bald_top],
    build=P(bulk=1.2, shoulders=1.22, torso=29, head=1.3))

# =====================================================================================
# Cindra: a dancer; a burning brand in each hand, long sashes, gold at the brow and arm
# =====================================================================================
def _brand(f, o, a, L, near=True, o2=0.0):
    cv = f.cv; q = lambda x, y=0: rot((x, y), a, o)
    cv.add(cv.ulimb(q(-5), q(L), 1.2, 1.1), f.pal('steel', not near), round=2, bias=0.02, noise=0)
    cv.add(cv.ulimb(q(-5), q(3.6), 1.7, 1.7), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.ulimb(q(L - 9), q(L - 1), 2.1, 2.6), f.pal('wood'), round=2, bias=-0.02, noise=0.12, nscale=2)       # the charred binding
    fl = f.sn(1.3 + o2); w = f.w
    tip = q(L + 10 + 1.6 * fl, -2.0 * fl - w * 2.5)
    flame = cv.um([spline([q(L - 7, -3.0), q(L - 1, -4.6), q(L + 4, -3.2 - fl), tip, q(L + 3, 3.4), q(L - 2, 4.2), q(L - 7, 2.8)], 5)])
    cv.add(flame, FIRE, line=False, emissive=True, round=4, bias=0.02, noise=0.22, nscale=2.2, seed=int(o2 * 3) + 2)
    core = cv.um([spline([q(L - 5.5, -1.5), q(L, -2.2), q(L + 5 + fl, -0.6), q(L, 2.0), q(L - 5.5, 1.3)], 4)])
    cv.add(core & flame, [(255, 246, 204)], line=False, emissive=True)
    return q(L + 5, 0)

def w_brand(f, L=27):
    f.points['tip'] = _brand(f, f.g1, f.wa, L, True); f.reach = L + 9

def brand_far(f, L=23):
    """the second brand, in the far hand: held like a torch, up and away from the body"""
    fx, fy = f.g2[0] - f.elF[0], f.g2[1] - f.elF[1]; n = math.hypot(fx, fy) or 1.0
    a = math.atan2(fy / n * 0.9 - 0.9, fx / n * 0.9 - 0.15)
    _brand(f, f.g2, a, L, False, 1.7)
    f.cv.add(f.cv.um(circles=[(*f.g2, 2.8 * f.bk)]), dark(f.pal('skin'), 6, 0.9), round=2, bias=0.0, noise=0)

def sashes(f, pal='cloth'):
    """two long ribbons from the waist that fly behind her"""
    cv, w, ph = f.cv, f.w, f.ph; r0 = f.tor(-6 * f.bk, -4)
    for i, (ln, dy, wd, o, far) in enumerate([(1.0, 3, 3.0, 0.0, True), (0.78, 13, 2.6, 1.4, False)]):
        cs = [r0, (r0[0] - 12 * ln + w * 3, r0[1] + dy * 0.3 + 1.6 * f.sn(.5 + o)), (r0[0] - 26 * ln + w * 6, r0[1] + dy * 0.7 - 2 + 2.8 * f.sn(1.4 + o)),
              (r0[0] - 40 * ln + w * 9, r0[1] + dy + 3.4 * f.sn(2.4 + o)), (r0[0] - 54 * ln + w * 12, r0[1] + dy + 6 + 3.8 * f.sn(3.3 + o))]
        cs = [(x, min(y, -1.5)) for (x, y) in cs]
        cv.add(cv.um([ribbon(cs, [wd * 0.8, wd, wd * 0.95, wd * 0.8, 0.3])]), f.pal(pal, far), round=3, bias=-0.1, noise=0.06, frame=cv.fr(r0, 0), folds=[(math.radians(80), 0.6, 0.12, ph + i)])

def circlet(f):
    hd = f.hd
    f.cv.add(f.cv.um([[hd(7.9, -7.4), hd(-9.6, -5.6), hd(-9.5, -4.3), hd(8.0, -6.1)]]), f.pal('trim'), line=False, round=2, bias=-0.02, noise=0)
    f.cv.add(f.cv.um([[hd(6.2, -8.6), hd(7.6, -7.0), hd(6.4, -5.2), hd(5.0, -7.0)]]), f.pal('glow'), line=False, emissive=True)
    f.cv.add(f.cv.um(circles=[(*hd(-2.0, 3.6), 1.5 * f.hs)]) & ~f.cv.um(circles=[(*hd(-2.0, 3.2), 0.7 * f.hs)]), f.pal('trim'), line=False, bias=0.05, noise=0)   # an earring

def bangles(f):
    """gold on the near arm, and a ribbon from the wrist"""
    cv = f.cv; s, e, g = f.shN, f.elN, f.g1; bk = f.bk
    def at(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    cv.add(cv.ulimb(at(s, e, 0.52), at(s, e, 0.64), 4.3 * bk, 4.2 * bk), f.pal('trim'), round=2, bias=-0.04, noise=0)
    cs = [at(e, g, 0.78), (g[0] - 7 + f.w * 4, g[1] + 5 + 1.4 * f.sn(.8)), (g[0] - 13 + f.w * 7, g[1] + 3 + 2.2 * f.sn(1.8)), (g[0] - 19 + f.w * 9, g[1] + 8 + 2.6 * f.sn(2.8))]
    cv.add(cv.um([ribbon(cs, [1.5, 1.7, 1.4, 0.2])]), f.pal('cloth'), round=2, bias=-0.06, noise=0.04)

CINDRA = dict(stance='twin', builder=bare_figure, glowc=EMBERC, glowhex='#ff683a',
    pal=P(armor='wine', cloth='crimson', trim='gold', skin='skindark', hair='hblack', steel='iron', leather='leather', suit='suit', legs='night', boot='leather',
          glove='leather', wood=SOOT, glow=EMBER, eye='glowgold'),
    hair='tail', body=('leather', {}), flaps=P(pal='cloth', L=1.2), weapon=(w_brand, {}),
    arms='bare', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(eye='eye'), belt=P(pouch=False), behind=[sashes], mid=[brand_far], headgear=[circlet], front=[bangles],
    build=P(bulk=0.9, shoulders=0.9))

# =====================================================================================
# Ottoline: a tinker; goggles on her brow, a wrench as long as a staff, a clockwork owl
# =====================================================================================
def cog(c, r, n=8, a0=0.0, tooth=1.5):
    pts = []
    for i in range(n * 4):
        a = a0 + 2 * math.pi * i / (n * 4); rr = r + (tooth if (i % 4) in (0, 1) else 0)
        pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
    return pts

def wrench(f, L=47, down=40):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.3, 1.6), f.pal('steel'), round=2, bias=0.06, linec=(14, 9, 22), noise=0)
    for x0 in (-down, -8, 7): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.6), 1.9, 1.9), f.pal('brass'), round=2, bias=-0.02, noise=0)
    cv.add(cv.ulimb(wp(-5.4), wp(5.4), 1.7, 1.7), f.pal('leather'), round=2, bias=0.1, noise=0)
    g = wp(L - 9, 0)                                                # a cog under the head, turning
    cv.add(cv.um([cog(g, 3.6, 7, f.wa + f.ph * 0.5)]), f.pal('brass'), round=3, bias=-0.02, noise=0.04)
    cv.add(cv.um(circles=[(*g, 1.3)]), [f.pal('brass')[0]], line=False)
    c = wp(L + 5.5, 0)
    jaw = (cv.um(circles=[(*c, 7.4)]) & ~cv.um(circles=[(*c, 3.4)])) & ~cv.um([[wp(L + 5.5, -3.0), wp(L + 15, -3.8), wp(L + 15, 3.8), wp(L + 5.5, 3.0)]])
    jaw |= cv.um([[wp(L - 4, -2.0), wp(L + 0.6, -3.6), wp(L + 0.6, 3.6), wp(L - 4, 2.0)]])
    cv.add(jaw, f.pal('steel'), round=3, contrast=1.25, bias=-0.04, noise=0.05, frame=f.WF)
    cv.add(cv.um([[wp(L + 3.2, 0), wp(L + 6.0, -2.4), wp(L + 10.4, 0), wp(L + 6.0, 2.4)]]), f.pal('glow'), line=False, emissive=True)   # the spark in its jaws
    f.points['tip'] = wp(L + 7, 0); f.reach = L + 13

def goggles(f):
    cv, hd = f.cv, f.hd
    cv.add(cv.um([[hd(7.6, -8.0), hd(-9.8, -5.8), hd(-9.9, -4.0), hd(7.8, -6.2)]]), f.pal('leather'), round=2, bias=0.08, noise=0)
    for (x, y, r) in [(1.4, -8.8, 2.5), (6.2, -8.0, 2.9)]:
        cv.add(cv.um(circles=[(*hd(x, y), r * f.hs)]), f.pal('brass'), round=2, bias=0.0, noise=0)
        cv.add(cv.um(circles=[(*hd(x, y), (r - 1.05) * f.hs)]), LENS, line=False, round=2, bias=0.1, noise=0)

def owl(f):
    """a brass clockwork owl: it hovers behind her shoulder, and flies ahead when she casts or strikes"""
    cv, Pz, ph = f.cv, f.P, f.ph
    rest = Pz.get('owlrest', 0) > 0.5; o = Pz.get('owl')
    if Pz.get('bust'): o = (f.hc[0] + 17, f.hc[1] + 12); rest = True
    elif o is None: o = (f.hc[0] - 16, f.hc[1] - 9)
    if not rest: o = (o[0], o[1] + 1.4 * math.sin(ph + 0.7))
    B = BRASS; D = dark(BRASS, 7, 0.7)
    q = lambda x, y: (o[0] + x, o[1] + y)
    t = (1 - math.sin(ph * 2.0 + 0.4)) / 2                                  # the wing beat: 0 up, 1 down
    def wing(root, ramp_, k=1.0):
        a = math.radians(96) if rest else math.radians(246 - 124 * t)
        loc = [(0, -2.8), (5, -4.6), (10.5, -3.4), (14.5, 0.6), (11, 1.4), (11.5, 3.6), (7.5, 3.0), (7, 5.0), (3.4, 3.8), (0, 2.8)]
        if rest: loc = [(0, -2.6), (5, -3.4), (10, -1.2), (11, 1.2), (6, 3.0), (0, 2.6)]
        m = cv.um([[rot((x * k, y * k), a, root) for (x, y) in loc]])
        cv.add(m, ramp_, round=3, bias=-0.02, noise=0.05, frame=cv.fr(root, a), tex=lambda uu, vv: 0.07 * np.sin(uu * 1.5))
    if not rest: wing(q(0.5, -1.5), D, 0.92)
    cv.add(cv.um([[q(-2.6, 4.6), q(-8.4, 9.6), q(-4.6, 9.8), q(-1.6, 9.0), q(1.0, 6.0)]]), D, round=2, bias=0.0, noise=0.04)                  # the tail
    cv.add(cv.ulimb(q(-5.4, -1.0), q(-9.2, -2.6), 0.8, 0.8), f.pal('steel'), round=1, bias=0.1, noise=0)                                      # the key in its back
    cv.add(cv.um(circles=[(*q(-10.8, -3.2), 2.3)]) & ~cv.um(circles=[(*q(-10.8, -3.2), 1.0)]), f.pal('steel'), round=2, bias=0.1, noise=0)
    body = cv.um([spline([q(0, -7.4), q(5.2, -5.8), q(6.6, 0), q(4.6, 6.2), q(0, 7.8), q(-4.8, 5.8), q(-6.2, 0), q(-4.8, -5.6)], 6)])
    body |= cv.um([[q(-5.0, -4.6), q(-6.0, -10.6), q(-1.4, -6.8)], [q(1.6, -7.0), q(5.2, -11.0), q(5.6, -5.0)]])                                # the ear tufts
    cv.add(body, B, round=6, contrast=1.15, bias=-0.06, noise=0.05)
    cv.add(cv.um([spline([q(0.4, 1.0), q(5.2, 1.4), q(4.2, 6.2), q(0.4, 7.4), q(-2.0, 4.4)], 4)]) & body, B, line=False, bias=0.12, noise=0.03, tex=lambda uu, vv: 0.09 * np.sin(vv * 2.2))
    cv.add((cv.um(circles=[(*q(3.6, -2.6), 3.5)]) | cv.um(circles=[(*q(-1.8, -2.9), 2.9)])) & body, [B[5]], line=False)                         # the face discs
    cv.add(cv.um(circles=[(*q(3.7, -2.6), 2.1)]) & body, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um(circles=[(*q(-1.7, -2.9), 1.6)]) & body, f.pal('glow'), line=False, emissive=True)
    cv.add(cv.um([[q(0.4, -1.6), q(2.2, -1.6), q(1.5, 1.6)]]), [D[1]], line=False)                                                            # the beak
    if rest: cv.add(cv.um([[q(-2.4, 7.2), q(-1.4, 7.2), q(-1.6, 9.4), q(-3.0, 9.4)], [q(1.6, 7.2), q(2.6, 7.2), q(2.8, 9.4), q(1.2, 9.4)]]), [D[1]], line=False)
    wing(q(-1.4, -0.6), B)
    f.points['owl'] = o

_S = stances.STAFF
OTT_POSES = with_keys(_S, 'owl', dict(guard=(-18, -92), wind=(-24, -96), swing=(26, -97), hit=(52, -74), back=(34, -88), cast=(44, -90),
                                      hurt=(-28, -99), dash=(-18, -80), block=(-17, -89), kneel=(-17, -64), down=(-21, -26)), down=dict(owlrest=1))

OTTOLINE = dict(stance='staff', poses=OTT_POSES,
    pal=P(armor=COAT, cloth='rust', trim='trim', skin='skin', hair='hblond', steel='steel', leather='leather', suit='suit', legs='night', boot='leather',
          sleeve=COAT, glove='leather', wood='wood', brass=BRASS, glow='cyan', eye='cyan'),
    hair='bun', body=('leather', {}), flaps=P(pal='armor', L=1.5), tail=(True, P(pal='armor', L=1.05)), weapon=(wrench, {}),
    collar=('scarf', P(pal='cloth', big=0.95)), arms='sleeve', pauldron=None, legs='boots', kneepad=False,
    face=P(eye='eye'), belt=P(pouch=True), headgear=[goggles], front=[owl],
    build=P(bulk=0.92, shoulders=0.92))

# =====================================================================================
# Garrick: scorched plate, a bucket helm, a slab of black slag for a shield
# =====================================================================================
def bucket_helm(f):
    cv, hd = f.cv, f.hd; A = f.pal('armor')
    mail = cv.um([[hd(-9.4, 6), hd(9.0, 6), (f.neck[0] + 9, f.neck[1] + 3.5), (f.neck[0] - 9, f.neck[1] + 4)]])
    cv.add(mail, SOOT, round=3, bias=0.0, noise=0.3, nscale=1.2, dither=0.2)
    m = cv.um([[hd(-10.6, -12.8), hd(8.8, -12.8), hd(10.4, -10.8), hd(11.0, 6.8), hd(9.4, 9.0), hd(-8.8, 9.6), hd(-10.8, 7.2), hd(-11.6, -10.6)]])
    cv.add(m, A, round=8, contrast=1.15, bias=-0.06, frame=f.HF, noise=0.07)
    cv.add(cv.um([[hd(-11.6, -10.8), hd(10.6, -11.0), hd(10.7, -9.3), hd(-11.5, -9.1)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.14, noise=0.04)
    cv.add(cv.um([[hd(-11, 5.6), hd(11.0, 5.2), hd(10.4, 7.0), hd(-11, 7.4)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.18, noise=0.04)
    cv.add(cv.um([[hd(5.0, -12.8), hd(6.9, -12.8), hd(7.5, 6), hd(5.6, 6)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)                    # the brass cross
    cv.add(cv.um([[hd(-0.5, -3.9), hd(11.0, -4.3), hd(11.0, -1.7), hd(-0.5, -1.4)]]) & m, [(10, 6, 12)], line=False)                                          # the sight
    cv.add(cv.um([[hd(1.6, -3.4), hd(4.6, -3.5), hd(4.6, -2.2), hd(1.6, -2.1)], [hd(8.0, -3.6), hd(10.4, -3.7), hd(10.4, -2.3), hd(8.0, -2.2)]]) & m, f.pal('glow'), line=False, emissive=True)
    dots = [(*hd(x, y), 0.62) for (x, y) in [(8.6, 0.6), (10.0, 0.6), (8.6, 2.6), (10.0, 2.6), (2.0, 0.8), (3.6, 0.8), (2.0, 2.8), (3.6, 2.8)]]
    cv.add(cv.um(circles=dots) & m, [(12, 8, 16)], line=False)                                                                                                  # the breaths
    cv.add(cv.um(circles=[(*hd(x, -10.0), 0.7) for x in (-8, -4, 0, 9)]) & m, [f.pal('trim')[5]], line=False)

def slag_shield(f, size=1.0):
    """a slab of black slag carried as a shield; the forge still burns in its cracks"""
    cv = f.cv; c = f.g2; z = size
    def sp(x, y): return (c[0] + x * z, c[1] + y * z)
    m = cv.um([[sp(-10, -25), sp(-2, -28), sp(7, -26), sp(13, -19), sp(14.5, -6), sp(12, 8), sp(13.5, 17), sp(7, 27), sp(-3, 29), sp(-11, 22), sp(-13.5, 9), sp(-12, -4), sp(-14, -15)]])
    SF = cv.fr(c, 0); G = f.pal('slag')
    cv.add(m, G, round=9, contrast=1.3, bias=-0.04, frame=SF, noise=0.26, nscale=3.2, seed=4)
    for poly, b in [([sp(-10, -25), sp(-2, -28), sp(7, -26), sp(3, -18), sp(-7, -16)], 0.16), ([sp(12, 8), sp(13.5, 17), sp(7, 27), sp(3, 16)], -0.12),
                    ([sp(-13.5, 9), sp(-11, 22), sp(-3, 29), sp(-5, 15)], -0.16), ([sp(13, -19), sp(14.5, -6), sp(8, -9), sp(6, -17)], 0.1)]:
        cv.add(cv.um([poly]) & m, G, line=False, cast=False, round=6, bias=b, frame=SF, noise=0.2, nscale=3.2, seed=6)
    inner = ndi.binary_erosion(m, iterations=1)
    def crack(pts, r0, r1):
        out = np.zeros_like(m)
        for i in range(len(pts) - 1):
            t0, t1 = i / (len(pts) - 1), (i + 1) / (len(pts) - 1)
            out |= cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1)
        return out
    cm = crack([sp(-9, -15), sp(-3, -10), sp(-5, -2), sp(1, 5), sp(-2, 14), sp(3, 23)], 1.0, 0.55)
    cm |= crack([sp(-3, -10), sp(4, -13), sp(9.5, -18)], 0.7, 0.4) | crack([sp(1, 5), sp(7.5, 3), sp(11, 8)], 0.7, 0.4)
    cm |= crack([sp(-5, -2), sp(-10.5, 2)], 0.6, 0.4) | crack([sp(-2, 14), sp(-8, 17)], 0.6, 0.4)
    cv.add(cm & inner, f.pal('glow'), line=False, emissive=True, round=2, bias=0.05, noise=0)
    cv.add(cv.um(circles=[(*sp(-3, -10), 1.5), (*sp(1, 5), 1.7)]) & inner, [(255, 244, 200)], line=False, emissive=True)
    return m

GARRICK = dict(stance='shield', glowc=EMBERC, glowhex='#ff683a',
    pal=P(armor=CINDER, cloth='rust', trim='trim', skin='skintan', hair='hblack', steel='iron', leather='leather', suit='suit', wood='wood', slag=SLAG, glow=EMBER, eye='hbrown'),
    hair='bald', body=('heavy', {}), tail=(True, P(pal='cloth', L=0.75)), tabard=(True, P(pal='cloth', L=0.62, marks=False, point=False)),
    weapon=('mace', P(head='hammer', L=24)), arms='plate', pauldron='spike', legs='greaves',
    face=P(eye='eye'), mid=[slag_shield], headgear=[bucket_helm],
    build=P(bulk=1.28, shoulders=1.3, head=1.3, torso=29))

# =====================================================================================
# Pip: a bellows-boy; a flat cap, a scarf too big for him, a string of firecrackers
# =====================================================================================
CRACKER = ramp('#4a0d16', '#7a1420', '#b0202a', '#de3a34', '#f8704c')

def _spark(f, c, r, o=0.0):
    a0 = f.ph * 1.3 + o; pts = []
    for i in range(8):
        a = a0 + i * math.pi / 4; rr = r * (1.0 + 0.25 * math.sin(f.ph * 3 + i + o)) if i % 2 == 0 else r * 0.34
        pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
    f.cv.add(f.cv.um([pts]), f.pal('glow'), line=False, emissive=True, round=2, bias=0.15, noise=0)
    f.cv.add(f.cv.um(circles=[(c[0], c[1], r * 0.3)]), [(255, 252, 230)], line=False, emissive=True)

def _cracker(f, a, b, r=1.5):
    cv = f.cv
    cv.add(cv.ulimb(a, b, r, r), CRACKER, round=2, bias=0.0, noise=0)
    mx = (a[0] + (b[0] - a[0]) * 0.5, a[1] + (b[1] - a[1]) * 0.5)
    cv.add(cv.ulimb((mx[0] - (b[0] - a[0]) * 0.08, mx[1] - (b[1] - a[1]) * 0.08), (mx[0] + (b[0] - a[0]) * 0.08, mx[1] + (b[1] - a[1]) * 0.08), r + 0.2, r + 0.2), f.pal('trim'), line=False, round=1, bias=0.0, noise=0)

def crackers(f, L=21):
    """a string of firecrackers swung by its cord; the last one is lit"""
    cv, wp = f.cv, f.wp
    sag = 1.6 + 0.8 * f.sn(1.0)
    cv.add(cv.um([ribbon([wp(0, 0), wp(L * 0.35, sag * 0.7), wp(L * 0.7, sag), wp(L, sag * 0.4)], [0.55, 0.55, 0.55, 0.5])]), f.pal('leather'), round=1, bias=0.2, noise=0, linec=(14, 9, 22))
    for i, x in enumerate((5.5, 10, 14.5, 19)):
        side = 1 if i % 2 == 0 else -1; y0 = sag * min(1.0, x / (L * 0.7))
        _cracker(f, wp(x, y0 + side * 0.6), wp(x + 1.4 * side, y0 + side * 6.2))
    s = wp(L + 3.5, sag * 0.4)
    _cracker(f, wp(L - 0.5, sag * 0.4), wp(L + 2.5, sag * 0.4), 1.4)
    _spark(f, s, 4.6)
    f.points['tip'] = s; f.reach = L + 6

def lit_cracker(f):
    """one more in the other hand, its fuse burning"""
    g = f.g2; top = (g[0] + 1.6, g[1] - 6.4)
    _cracker(f, (g[0] + 0.4, g[1] + 1.5), top, 1.5)
    _spark(f, (top[0] + 0.8, top[1] - 2.6), 3.0, 2.0)
    f.cv.add(f.cv.um(circles=[(*g, 2.5 * f.bk)]), dark(f.pal('skin'), 6, 0.9), round=2, bias=0.0, noise=0)

def flat_cap(f):
    cv, hd, w = f.cv, f.hd, f.w
    for (x0, y0, x1, y1, wd, o) in [(-7.6, -4.4, -16.6, -7.4, 2.8, 0.3), (-8.6, -0.6, -17.6, 0.4, 2.8, 1.1), (-7.6, 3.2, -14.4, 7.0, 2.4, 1.9)]:      # red tufts out the back
        b = hd(x0, y0); t = hd(x1, y1); t = (t[0] + w * 4, t[1] + 1.0 * f.sn(o))
        cv.add(cv.um([ribbon([b, ((b[0] + t[0]) / 2, (b[1] + t[1]) / 2 - 0.8), t], [wd, wd * 0.8, 0.2])]), f.pal('hair'), round=3, bias=-0.12, noise=0.04, frame=f.HF)
    C = f.pal('cap')
    cv.add(cv.um([spline([hd(6.6, -8.0), hd(11.6, -8.6), hd(14.6, -6.6), hd(13.6, -5.4), hd(7.0, -5.8)], 4)]), f.pal('leather'), round=2, bias=0.02, noise=0.05)   # the peak
    m = cv.um([spline([hd(-10.4, -6.2), hd(-9.6, -11.4), hd(-3, -14.6), hd(5, -13.6), hd(9.6, -10.2), hd(10.2, -7.4), hd(4, -6.6), hd(-3, -6.4)], 6)])
    cv.add(m, C, round=6, bias=-0.06, frame=f.HF, noise=0.24, nscale=2.6, seed=8, folds=[(math.radians(100), 0.7, 0.07, 0.4)])
    cv.add(band(m, 0, 1, 2) & m, [C[1]], line=False)
    cv.add(cv.um(circles=[(*hd(-1.6, -14.2), 1.2)]), [C[4]], line=False)
    S = f.pal('skin')
    cv.add(cv.um([[hd(1.6, 1.4), hd(4.8, 0.9), hd(5.6, 2.9), hd(2.4, 3.9)]]), [S[2]], line=False)                                                  # soot on his cheek
    cv.add(cv.um([[hd(6.6, -0.2), hd(8.0, 0.2), hd(7.6, 1.3)]]), [S[2]], line=False)

def bellows(f):
    """a small hand bellows strapped on his back"""
    cv = f.cv; c = f.tor(-11.5 * f.bk, -f.TL * 0.6); a = f.la - 0.3
    q = lambda x, y: rot((x, y), a, c)
    cv.add(cv.ulimb(q(0, 7), q(0, 13.5), 1.5, 0.9), f.pal('steel'), round=2, bias=0.05, noise=0)
    cv.add(cv.ulimb(q(0, -8), q(0, -14), 1.5, 1.3), f.pal('wood'), round=2, bias=0.1, noise=0)
    body = cv.um([spline([q(0, -9.4), q(5.8, -6), q(6.2, 0), q(2.6, 7.6), q(-2.6, 7.6), q(-6.2, 0), q(-5.8, -6)], 5)])
    cv.add(body, f.pal('wood'), round=4, bias=0.06, noise=0.12, frame=cv.fr(c, a))
    cv.add(cv.um([[q(-7, -3.4), q(7, -3.4), q(6, 3.0), q(-6, 3.0)]]) & body, f.pal('leather'), line=False, round=2, bias=0.1, noise=0.05, tex=lambda uu, vv: 0.1 * np.sin(vv * 2.4))
    cv.add(cv.um(circles=[(*q(0, -6.2), 1.1), (*q(0, 5.2), 1.0)]) & body, f.pal('trim'), line=False, noise=0)

PIP = dict(stance='twin', poses=stances.scaled(stances.TWIN, 0.76),
    pal=P(armor=SOOT, cloth='sand', trim='trim', skin='skin', hair='hred', steel='iron', leather='leather', suit='suit', legs='night', boot='leather',
          sleeve='rust', glove='leather', wood='wood', cap=SOOT, glow='glowgold', eye='hbrown'),
    hair='short', body=('leather', {}), flaps=P(pal='armor', L=0.8), weapon=(crackers, {}), collar=('scarf', P(pal='cloth', big=1.15, tail=True)),
    arms='sleeve', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(eye='eye'), belt=P(pouch=True), behind=[bellows], mid=[lit_cracker], headgear=[flat_cap],
    build=P(torso=21.5, thigh=17.5, shin=17.5, uarm=11, farm=10.5, head=1.2, bulk=0.86, shoulders=0.86))

CAST = dict(hale=HALE, cindra=CINDRA, ottoline=OTTOLINE, garrick=GARRICK, pip=PIP)
