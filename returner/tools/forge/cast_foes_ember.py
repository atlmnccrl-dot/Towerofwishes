# Emberfall's foes: the forge city under ash snow, turned against the party.
#   cinder_smith (a burnt-out smith) · slag_golem (cooled slag, molten seams) · bellows_imp (a sooty imp and its bellows)
#   anvil_saint (boss: a kneeling iron statue on an anvil) · huff_and_rook (boss: twin bellows-golems)
#   aldren (the Ember King: the region's ruler)
# The smith is a kit humanoid; the rest stand on this file's own rig (a pelvis, a leaning torso, a head, arms and
# legs found by ik) and are drawn slab by slab. Gold light for the smith, the imp, the saint and the king; crimson
# for the golems.
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw

# ---- palettes ---------------------------------------------------------------------------------------
BURNT = ramp('#0c090c', '#161014', '#22181b', '#312224', '#43302e', '#59403a', '#73564a')                  # soot-black skin
CHARCLOTH = ramp('#0b090d', '#131017', '#1d1820', '#29222b', '#383039', '#4a4049', '#5f545c')              # scorched cloth
HIDE = ramp('#170d10', '#2a1716', '#43241c', '#5e3624', '#7c4c30', '#9c6842', '#bb8a5c')                   # apron leather
SLAG = ramp('#08060a', '#100d14', '#1a161e', '#27212b', '#37303b', '#4a4250', '#625867', '#7f7482')        # cooled slag
POTIRON = ramp('#0d0c12', '#17161f', '#24232f', '#343342', '#484758', '#616071', '#82808f', '#aaa8b2')     # cast iron
STATUE = ramp('#0f1016', '#1a1c26', '#282b38', '#3a3e4e', '#515666', '#6e7484', '#9499a8', '#c2c6d0')      # a saint's iron
KINGPLATE = ramp('#09080c', '#110f16', '#1b1822', '#28232f', '#38313f', '#4c4354', '#665a6e', '#8a7c90')   # blackened royal plate
ASH = ramp('#2a2630', '#403a46', '#5a535e', '#787078', '#989094', '#b8b0b0', '#d8d2cc', '#f0ece4')         # a mantle of ash
BRASS = ramp('#2e1a10', '#553218', '#825320', '#b07c2c', '#d8a844', '#f2d47a', '#fff3c0')
BELLOWS = ramp('#1a0d0e', '#2e1614', '#48221a', '#663222', '#86482e', '#a66440', '#c48658')                # bellows leather
BOARD = ramp('#170f12', '#281a18', '#3e2920', '#573b2a', '#735238', '#916e4c')                             # bellows boards
IMPSKIN = ramp('#0e0b14', '#18131f', '#251d2d', '#35293c', '#483a4c', '#5f4e60', '#7c6876')                # a sooty imp
IMPBELLY = ramp('#231a26', '#392b38', '#55424c', '#745c62', '#957a7a', '#b69a94')
GOLD, RED = R['glowgold'], R['glowred']
GOLDC, REDC = GLOWC['glowgold'], GLOWC['glowred']

# ---- small helpers ----------------------------------------------------------------------------------
def _l(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])
def _d(a, b): return math.hypot(b[0] - a[0], b[1] - a[1])
def _pal(spec, name, far=False):
    r = spec['pal'][name]; r = R[r] if isinstance(r, str) else r
    return dark(r, len(r)) if far else r
def _it(cv, n=1): return max(1, int(round(n * getattr(cv, 'ps', 1.0))))

def path(cv, pts, r0, r1=None):
    """a line through pts, r0 thick at its start and r1 at its end (cracks, seams, straps)"""
    r1 = r0 if r1 is None else r1; out = np.zeros((cv.H, cv.W), bool); n = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        out |= cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    return out

def fire(cv, m, fam, heat=1.0, core=False):
    """molten light at a heat: 0 is cold and dark, 0.3 a dull glow, 1 lit, 1.5 near white"""
    if heat < 0.15: cv.add(m, [(24, 16, 24)], line=False, cast=False)
    elif heat < 0.6: cv.add(m, [tuple(int(c * (0.5 if core else 0.4)) for c in fam[0])], line=False, cast=False)
    elif heat < 1.3: cv.add(m, [fam[1] if core else fam[0]], line=False, emissive=True)
    else: cv.add(m, [fam[2] if core else fam[1]], line=False, emissive=True)

def glowball(cv, c, r, fam, heat=1.0):
    """a round light: its rim in the family's colour, its heart paler"""
    fire(cv, cv.um(circles=[(c[0], c[1], r)]), fam, heat)
    if r > 1.4: fire(cv, cv.um(circles=[(c[0], c[1], r * 0.55)]), fam, heat, core=True)

def block(p0, p1, r0, r1, seed=1, e0=0.45, e1=0.45, jit=0.16):
    """an angular slab about the bone p0 -> p1 (half-widths r0, r1), its corners knocked about. The same seed gives
    the same slab in every frame (the jitter lives in the bone's own frame)"""
    rs = np.random.RandomState(seed); a = _ang(p0, p1); L = _d(p0, p1)
    loc = [(-e0 * r0, -r0 * 0.55), (L * 0.18, -r0), (L * 0.82, -r1), (L + e1 * r1, -r1 * 0.55),
           (L + e1 * r1, r1 * 0.55), (L * 0.82, r1), (L * 0.18, r0), (-e0 * r0, r0 * 0.55)]
    out = []
    for (x, y) in loc:
        rr = r0 + (r1 - r0) * max(0.0, min(1.0, x / max(L, 1e-6)))
        out.append(rot((x + (rs.rand() - 0.5) * 2 * jit * rr, y + (rs.rand() - 0.5) * 2 * jit * rr), a, p0))
    return out

def chunk(c, r, seed=1, n=7, a0=0.0, sq=1.0):
    """a rough boulder about c"""
    rs = np.random.RandomState(seed); out = []
    for i in range(n):
        a = a0 + 2 * math.pi * (i + 0.5 * (rs.rand() - 0.5)) / n; rr = r * (0.82 + 0.3 * rs.rand())
        out.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr * sq))
    return out

ROCKK = dict(round=6, contrast=1.3, noise=0.26, nscale=3.2)
IRONK = dict(round=6, contrast=1.2, noise=0.08, nscale=4.0)

def arc_smear(cv, c, r, a0, a1, k, fam, wide=0.36):
    """the trail of a blow: an arc about c from a0 to a1 (degrees), thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); n = 18; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r)); inner.append((c[0] + math.cos(a) * (r - r * wide * th), c[1] + math.sin(a) * (r - r * wide * th)))
    cv.add(cv.um([outer + inner[::-1]]), [tuple(int(v * 0.55) for v in fam[0])] + list(fam) + [(255, 255, 255)], line=False, emissive=True, round=7, bias=0.12,
           noise=0.16, nscale=6, frame=cv.fr(c, 0), dither=0.2, cast=False)

def burst(cv, c, r, fam, n=7, a0=-math.pi, a1=0.0, seed=3, thick=0.16):
    """a spray of light from c (an impact on the ground, a shower of sparks): n rays between the angles a0 and a1"""
    rs = np.random.RandomState(seed); polys = []
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5 + 0.5 * (rs.rand() - 0.5)) / n; ln = r * (0.55 + 0.45 * rs.rand()); w = r * thick
        b = (c[0] + math.cos(a) * r * 0.22, c[1] + math.sin(a) * r * 0.22); t = (c[0] + math.cos(a) * ln, c[1] + math.sin(a) * ln)
        nx, ny = -math.sin(a) * w, math.cos(a) * w
        polys.append([(b[0] + nx, b[1] + ny), t, (b[0] - nx, b[1] - ny)])
    cv.add(cv.um(polys), [fam[0], fam[1], fam[2]], line=False, emissive=True, round=2, bias=0.2, noise=0.1, nscale=3, cast=False)

def motes(cv, base, fam, ph, n=4, rise=26.0, spread=10.0, r=0.9, seed=0, heat=1.0):
    """embers that drift up from a point and die: each one climbs with the phase and starts again"""
    if heat < 0.6: return
    cs = []
    for i in range(n):
        t = ((ph / (2 * math.pi)) + i / n + seed * 0.37) % 1.0
        x = base[0] + spread * math.sin(i * 2.4 + seed) + 3.0 * math.sin(ph + i * 1.9 + seed); y = base[1] - rise * t
        cs.append((x, y, r * (1.15 - 0.7 * t)))
    cv.add(cv.um(circles=cs), [fam[0], fam[1]], line=False, emissive=True, cast=False)

# ---- the rig ------------------------------------------------------------------------------------------
class Rig:
    """a posed construct: a pelvis, a leaning torso, a head, two arms and two legs found by ik (unit space, ground at
    y=0, facing right). B is the build; sfx reads a second body's keys from the same pose (hip2, grip2 ...).
    It answers to the names the kit's parts use (cv, neck, tor, hd, wp, pal, sn, w, ph), so the kit's cloak and smear
    can be hung on it."""
    def __init__(s, cv, spec, Pz, ph, B, sfx='', dy=0.0):
        s.cv, s.spec, s.P, s.ph, s.B, s.sfx = cv, spec, Pz, ph, B, sfx
        g = s.g
        h = g('hip'); s.hip = (h[0], h[1] + dy); s.la = math.radians(g('lean', 0.0))
        s.TL = B['torso'] * g('stretch', 1.0)
        s.neck = s.tor(B.get('neckx', 0.5), -s.TL)
        s.ha = s.la * B.get('nod', 0.35) + math.radians(g('head', 0.0)); s.hs = B.get('hs', 1.0)
        s.hc = rot(B.get('headat', (2.4, -12)), s.ha, s.neck)
        s.shN = s.tor(B['shN'][0], -s.TL + B['shN'][1]); s.shF = s.tor(B['shF'][0], -s.TL + B['shF'][1])
        s.UA, s.FA, s.TH, s.SH = B['uarm'], B['farm'], B['thigh'], B['shin']
        s.wa = math.radians(g('wang', 0.0)); s.u = (math.cos(s.wa), math.sin(s.wa))
        fl = -B.get('fist', 3.0)                                   # a hand never sinks under the floor
        gr = g('grip'); s.g1 = reach(s.shN, (gr[0], min(gr[1] + dy * 0.8, fl)), s.UA + s.FA - 0.6)
        if g('lead') is not None: of = s.wp(g('lead'))
        else:
            of = g('off') or (s.shF[0] + 3, s.shF[1] + s.UA + s.FA - 4); of = (of[0], of[1] + dy * 0.8)
        s.g2 = reach(s.shF, (of[0], min(of[1], fl)), s.UA + s.FA - 0.6)
        s.elN = ik(s.shN, s.g1, s.UA, s.FA, g('bendN', 1)); s.elF = ik(s.shF, s.g2, s.UA, s.FA, g('bendF', 1))
        s.hpF = (s.hip[0] + B['hipF'][0], s.hip[1] + B['hipF'][1]); s.hpB = (s.hip[0] + B['hipB'][0], s.hip[1] + B['hipB'][1])
        s.ftF = reach(s.hpF, g('footF'), s.TH + s.SH - 0.3); s.ftB = reach(s.hpB, g('footB'), s.TH + s.SH - 0.3)
        s.knF, s.knB = s.knee(s.hpF, s.ftF, g('kbF', -1)), s.knee(s.hpB, s.ftB, g('kbB', -1))
        s.w = Pz.get('sway', 0.0); s.heat = g('heat', 1.0)
        s.HF = cv.fr(s.hc, s.ha); s.TF = cv.fr(s.hip, s.la); s.WF = cv.fr(s.g1, s.wa)
        s.points = {}
    def g(s, key, default=None): return s.P.get(key + s.sfx, default)
    def knee(s, hp, ft, bend=-1):
        k = ik(hp, ft, s.TH, s.SH, bend); return (k[0], min(k[1], -s.B.get('kneeR', 4.0)))
    def tor(s, x, y): return rot((x, y), s.la, s.hip)
    def hd(s, x, y): return rot((x * s.hs, y * s.hs), s.ha, s.hc)
    def wp(s, x, y=0): return (s.g1[0] + s.u[0] * x - s.u[1] * y, s.g1[1] + s.u[1] * x + s.u[0] * y)
    def pal(s, name, far=False): return _pal(s.spec, name, far)
    def sn(s, o=0.0): return math.sin(s.ph + o)

def bust_of(builder, pose, at, zoom=1.0, **flags):
    """a portrait: the builder's own figure in `pose`, the unit point `at` (the head) in the middle of the card"""
    def por(spec, k, W, H):
        kk = k * zoom; cv = Cv(W, H); cv.ps = kk / 1.38
        cv.frame(W * 0.48 - at[0] * kk, H * 0.47 - at[1] * kk, kk)
        f = builder(cv, spec, dict(pose, glow=140, **flags), 0.9)
        return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])
    return por

# =====================================================================================
# Cinder Smith: a smith the forge burnt out. Soot-black skin split by ember light, a scorched apron,
# a short forge hammer with a hot face, tongs that hold a live coal (the cast clip throws it)
# =====================================================================================
def smith_figure(cv, spec, Pz, ph):
    """the kit's figure, its far arm bare and burnt like the near one (the kit draws that arm as armour)"""
    mark = {}
    sp = dict(spec, behind=list(spec.get('behind', [])) + [lambda f: mark.setdefault('i', len(f.cv.parts))])
    f = figure(cv, sp, Pz, ph)
    sk = dark(f.pal('skin'), 7, 0.84)
    for p in cv.parts[mark['i']:mark['i'] + 2]: p['ramp'] = sk
    return f

def burnt_skull(f):
    """the back of his bald head"""
    hd = f.hd
    m = f.cv.um([spline([hd(5, -9.6), hd(0, -12.0), hd(-6.4, -10.8), hd(-10.0, -5), hd(-9.6, 1.5), hd(-6.4, 6), hd(-2, 6.4), hd(1, 0), hd(3, -5)], 6)])
    f.cv.add(m, f.pal('skin'), round=7, contrast=1.0, bias=-0.1, noise=0.12, nscale=2.4, frame=f.HF)

def cinder_head(f):
    """skin over the seam of face and skull, a heavy brow, and the cracks: light from inside the head"""
    cv, hd = f.cv, f.hd; S = f.pal('skin'); G = f.pal('glow'); hot = f.P.get('heat', 1.0)
    top = cv.um([spline([hd(3.2, -9.4), hd(-2, -11.2), hd(-6.8, -9.6), hd(-9.0, -4), hd(-8.4, 1.5), hd(-5.6, 4.6), hd(-2.6, 4.4), hd(-0.6, 0), hd(0.6, -5)], 6)])
    cv.add(top, S, round=7, contrast=1.0, bias=-0.06, noise=0.12, nscale=2.4, frame=f.HF, line=False, cast=False)
    cv.add(cv.um(circles=[(*hd(-2.6, 0.8), 1.8 * f.hs)]), [S[3]], line=False)                                               # the ear
    cv.add(cv.um(circles=[(*hd(-2.2, 0.8), 0.9 * f.hs)]), [S[1]], line=False)
    cv.add(cv.um([[hd(2.6, -5.9), hd(8.6, -4.6), hd(8.6, -3.2), hd(2.8, -3.9)]]), [S[0]], line=False)                       # the brow's shadow
    head = top | cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.2, -0.8), hd(8.4, 2.7), hd(8.6, 4.5), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    inner = ndi.binary_erosion(head, iterations=_it(cv))
    cr = path(cv, [hd(-5.4, -10.4), hd(-3.2, -6.4), hd(-5.2, -2.6), hd(-3.4, 1.6)], 0.62, 0.4)
    cr |= path(cv, [hd(-3.2, -6.4), hd(0.4, -8.0), hd(2.4, -10.6)], 0.5, 0.35)
    cr |= path(cv, [hd(-5.2, -2.6), hd(-8.4, -1.6)], 0.45, 0.3)
    cr |= path(cv, [hd(4.6, 1.2), hd(3.4, 3.6), hd(4.8, 6.4)], 0.5, 0.35)
    fire(cv, cr & inner, G, hot)
    fire(cv, cv.um([[hd(6.0, 4.5), hd(8.5, 4.3), hd(8.5, 5.3), hd(6.0, 5.5)]]) & inner, G, hot)                             # the mouth, lit from the throat
    if hot < 0.15: cv.add(cv.um([[hd(4.2, -2.8), hd(8.0, -3.0), hd(8.0, -0.1), hd(4.2, 0.1)]]) & inner, [S[0]], line=False)      # the eye gone out
    motes(cv, hd(-3.6, -12.5), G, f.ph, n=3, rise=11, spread=3.0, r=0.75, seed=2, heat=hot)

def cinder_apron(f, pal='apron'):
    """a long leather apron: a bib on the chest, a panel to the shins, its hem burnt ragged and still smouldering"""
    cv, tor, w, bk, TL = f.cv, f.tor, f.w, f.bk, f.TL; A = f.pal(pal); G = f.pal('glow'); hot = f.P.get('heat', 1.0)
    bib = cv.um([[tor(-0.6 * bk, -TL + 8.6), tor(8.7 * bk, -TL + 9.6), tor(8.4 * bk, -3), tor(-3.6 * bk, -3.4)]])
    cv.add(bib, A, round=5, bias=-0.1, frame=f.TF, noise=0.14, nscale=3.5)
    cv.add(cv.um([[tor(-0.6 * bk, -TL + 8.6), tor(8.7 * bk, -TL + 9.6), tor(8.7 * bk, -TL + 11.2), tor(-0.8 * bk, -TL + 10.2)]]) & bib, [A[5]], line=False)   # the bib's rolled edge
    cv.add(cv.ulimb(tor(0.8 * bk, -TL + 9), tor(-2.4, -TL + 0.6), 0.9, 0.9), f.pal('leather'), round=1, bias=0.1, noise=0)                                    # the neck strap
    th = _ang(f.hpF, f.knF); lie = min(1.0, max(0.0, (abs(math.degrees(f.la)) - 30) / 40))
    wv = 0.55 * (1 - lie); dx, dy = math.cos(th) * (1 - wv), math.sin(th) * (1 - wv) + wv; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    a, b = tor(-4.6 * bk, -4), tor(8.5 * bk, -3.6)
    def dn(p, d, side=0.0): return (p[0] + dx * d - dy * side + w * d * 0.12, min(-1.0, p[1] + dy * d + dx * side))
    hem = ragged(dn(b, 30, -1.4 + 0.9 * f.sn(1.0)), dn(a, 31, 1.0 + 0.9 * f.sn(1.8)), 5, 5.0, 37, (-dx, -dy))
    sk = cv.um([[a, b, dn(b, 13, -2.6 + 0.5 * f.sn(.4))] + hem + [dn(a, 12, 1.6)]])
    cv.add(sk, A, round=6, bias=-0.14, frame=cv.fr(a, math.atan2(dy, dx) - math.pi / 2), noise=0.14, nscale=3.5, folds=[(0.12, 0.5, 0.08, f.ph)])
    low = sk & ~cv.um([[a, b, dn(b, 22, -6), dn(a, 23, 6)]])                                                             # the last hand's breadth: charred
    cv.add(low, [A[0], A[1], A[2]], line=False, round=3, bias=-0.1, noise=0.2, nscale=2.2, cast=False)
    fire(cv, band(sk, 0, 1, 1) & low & cv.um(circles=[(*dn(_l(a, b, t), 29.5, 0), 2.4) for t in (0.14, 0.52, 0.86)]), G, hot)   # embers along the hem
    for (t, d, r) in [(0.3, 15, 1.7), (0.72, 20, 1.3)]:                                                                  # scorch holes
        cv.add(cv.um(circles=[(*dn(_l(a, b, t), d, 0), r)]) & sk, [A[0]], line=False)
    cv.add(cv.ulimb(tor(-6.6 * bk, -4.8), tor(8.7 * bk, -4.2), 1.6, 1.6), f.pal('leather'), round=2, bias=0.08, noise=0)          # the tie
    cv.add(cv.um([[tor(3.6 * bk, -6.2), tor(6.6 * bk, -6.0), tor(6.8 * bk, -2.6), tor(3.6 * bk, -2.8)]]), f.pal('steel'), round=2, bias=-0.05, noise=0)

def cinder_hammer(f, L=25, back=7, hy=9.0):
    """a short, heavy forge hammer: a square face still hot from the fire, a blunt peen behind it"""
    cv, wp = f.cv, f.wp; G = f.pal('glow'); hot = f.P.get('heat', 1.0)
    cv.add(cv.ulimb(wp(-back), wp(L), 1.6, 1.5), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    cv.add(cv.um(circles=[(*wp(-back - 0.6, 0), 2.1)]), f.pal('steel'), round=2, noise=0)
    for x0 in (-2.6, 2.2): cv.add(cv.ulimb(wp(x0), wp(x0 + 1.4), 2.0, 2.0), f.pal('leather'), round=1, bias=0.06, noise=0)
    x0, x1 = L - 6, L + 7
    head = cv.um([[wp(x0 + 2.2, -hy - 4.4), wp(x1 - 2.2, -hy - 4.4), wp(x1 - 0.6, -hy + 3), wp(x1 + 1, -2), wp(x1 + 1.4, hy - 3), wp(x1 + 1.4, hy), wp(x0 - 1.4, hy), wp(x0 - 1.4, hy - 3), wp(x0 - 1, -2), wp(x0 + 0.6, -hy + 3)]])
    cv.add(head, f.pal('steel'), round=5, contrast=1.25, bias=-0.1, noise=0.12, frame=f.WF)
    cv.add(cv.um([[wp(x0 - 1.4, -2.4), wp(x1 + 1.4, -2.4), wp(x1 + 1.4, 1.6), wp(x0 - 1.4, 1.6)]]) & head, [f.pal('steel')[1]], line=False)       # the eye band
    faceh = cv.um([[wp(x0 - 1.4, hy - 3.4), wp(x1 + 1.4, hy - 3.4), wp(x1 + 1.4, hy + 1), wp(x0 - 1.4, hy + 1)]]) & head
    if hot >= 0.6: cv.add(faceh, G, line=False, emissive=True, round=2, bias=0.1, noise=0)
    else: fire(cv, faceh, G, hot)
    fire(cv, cv.um([[wp(x0 + 2.6, hy - 3.4), wp(x0 + 3.8, hy - 3.4), wp(x0 + 5.2, 2.8), wp(x0 + 4.4, 2.8)],
                    [wp(x1 - 3.2, hy - 3.4), wp(x1 - 2.0, hy - 3.4), wp(x1 - 4.2, 4.2), wp(x1 - 5.0, 4.2)]]) & head, G, hot)                      # the heat creeping up the head
    f.points['tip'] = wp(L + 1, hy); f.reach = L + 10

def coal_tongs(f):
    """long tongs in the other hand, a live coal in their jaws; it flares when he means to throw it"""
    cv = f.cv; g, e = f.g2, f.elF; G = f.pal('glow'); hot = f.P.get('heat', 1.0); gl = f.P.get('glow', 115)
    a = _ang(e, g) - 0.35
    def q(x, y=0.0): return rot((x, y), a, g)
    for s in (-1, 1):
        cv.add(cv.um([ribbon([q(-6, 0.9 * s), q(4, 0.5 * s), q(10, 1.9 * s), q(14.5, 1.3 * s)], [0.6, 0.6, 0.6, 0.5])]), f.pal('steel', True), round=1, bias=0.1, noise=0, linec=(14, 9, 22))
    cv.add(cv.um(circles=[(*q(4, 0), 0.9)]), f.pal('steel'), line=False, bias=0.2, noise=0)
    c = q(15.5, 0); big = 1.0 if gl < 145 else (1.35 if gl < 190 else 1.7)
    if hot >= 0.6 and big > 1.0:                                                    # the flare: a tongue of flame and a halo of sparks
        tip = (c[0] - f.w * 3 + 1.2 * f.sn(1.1), c[1] - 9.5 * big)
        cv.add(cv.um([spline([(c[0] - 3.4 * big, c[1] + 1), (c[0] - 2.6 * big, c[1] - 4 * big), tip, (c[0] + 2.8 * big, c[1] - 3.6 * big), (c[0] + 3.4 * big, c[1] + 1), (c[0], c[1] + 3.4 * big)], 5)]),
               [G[0], G[1]], line=False, emissive=True, round=3, bias=0.05, noise=0.2, nscale=2.2)
        burst(cv, c, 9.5 * big, G, n=8, a0=-math.pi * 1.15, a1=math.pi * 0.15, seed=5, thick=0.1)
    rock = cv.um([chunk(c, 3.5 * (1 + (big - 1) * 0.4), seed=7, n=6, a0=a)])
    if hot >= 0.6:
        cv.add(rock, [G[0], G[1], G[2]], line=False, emissive=True, round=3, bias=0.12 + 0.1 * (big - 1), noise=0.25, nscale=1.6)
        cv.add(cv.um(circles=[(c[0] - 1.2, c[1] + 0.9, 1.2), (c[0] + 1.5, c[1] - 0.6, 0.8)]) & rock, [(92, 34, 20)], line=False)          # the coal's dark crust
    else: cv.add(rock, SLAG, round=2, bias=0.0, noise=0.2, nscale=1.6)
    cv.add(cv.um(circles=[(*g, 2.9 * f.bk)]), dark(f.pal('skin'), 7, 0.9), round=2, bias=0.02, noise=0)
    f.points['coal'] = c

def arm_cracks(f):
    """the same light in his arm: a split from the shoulder to the wrist"""
    cv = f.cv; G = f.pal('glow'); hot = f.P.get('heat', 1.0); s, e, g = f.shN, f.elN, f.g1
    ua, fa = _ang(s, e), _ang(e, g)
    pts = [rot((3.5, -0.8), ua, s), rot((7.5, 1.1), ua, s), rot((11, -0.6), ua, s), rot((1.5, 0.9), fa, e), rot((5, -0.8), fa, e), rot((8.6, 0.6), fa, e)]
    fire(cv, path(cv, pts, 0.55, 0.4) | path(cv, [pts[1], rot((9, 3.0), ua, s)], 0.4, 0.3) | path(cv, [pts[4], rot((6.4, -2.6), fa, e)], 0.4, 0.3), G, hot)

_SW = stances.SWORD; _F = stances.F
SMITH_POSES = dict(_SW,
    guard=dict(_SW['guard'], hip=(0, -37), lean=21, head=-8, grip=(11, -27), wang=-30, off=(25, -52), heat=1.0),
    wind=dict(_SW['wind'], grip=(-17, -60), wang=-146, off=(17, -40), heat=1.0),
    swing=dict(_SW['swing'], off=(4, -36), heat=1.0),
    hit=dict(_SW['hit'], grip=(31, -33), wang=34, off=(-8, -36), heat=1.0),
    back=dict(_SW['back'], off=(-4, -36), heat=1.0),
    cast=dict(hip=(-4, -40), lean=-8, footF=(20, _F), footB=(-23, _F), head=-10, grip=(-13, -31), wang=64, lead=None, off=(23, -90), sway=0.5, heat=1.0),
    hurt=dict(_SW['hurt'], off=(6, -62), heat=1.0),
    dash=dict(_SW['dash'], off=(22, -38), heat=1.0),
    block=dict(_SW['block'], grip=(15, -47), wang=-78, off=(14, -34), heat=1.0),
    kneel=dict(_SW['kneel'], off=(12, -9), heat=0.4),
    down=dict(_SW['down'], heat=0.0),
    smear_swing=(-190, -70, 0.8), smear_hit=(-110, 34, 1.1),
)

CINDER_SMITH = dict(stance='sword', poses=SMITH_POSES, builder=smith_figure, glow='glowgold',
    pal=P(armor=BURNT, cloth=CHARCLOTH, trim='iron', skin=BURNT, hair=BURNT, steel='iron', leather='leather', suit='suit', legs=CHARCLOTH, boot='leather',
          glove=BURNT, wood='wood', apron=HIDE, glow='glowgold'),
    hair='bald', body=('leather', {}), weapon=(cinder_hammer, {}), weapon_front=True,
    arms='bare', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(eye='glow', glow=True), belt=P(pouch=False, buckle=False),
    behind=[burnt_skull], mid=[cinder_apron, coal_tongs], headgear=[cinder_head], front=[arm_cracks],
    build=P(bulk=1.16, shoulders=1.2, torso=29, head=1.3))

# =====================================================================================
# Slag Golem: slabs of cooled slag over a molten heart; the light shows in every seam between them.
# Its fist is the weapon (an overhead slam); to harden it curls up behind its plates and the seams go dull
# =====================================================================================
GOLEM_B = dict(torso=50, uarm=31, farm=31, thigh=21, shin=21, shN=(-17, 7), shF=(19, 6), hipF=(8, 2), hipB=(-9, 2), neckx=2, headat=(10, -5), nod=0.3,
               kneeR=6, fist=10)
_GT = dict(a=(-20, -2), b=(-28, -20), c=(-32, -40), d=(-27, -55), e=(-13, -63), f=(5, -60), g=(21, -52), h=(31, -38), i=(29, -20), j=(21, -4), k=(0, 2),
           p=(-10, -18), q=(8, -20), r=(-14, -40), s=(4, -36), t=(18, -36), u=(-4, -52), v=(12, -50))
_GTILES = ['abpk', 'kpqj', 'jqti', 'bcrp', 'qst', 'cdur', 'defu', 'ruvs', 'ufgv', 'vghts', 'thi']

def tiles(f, verts, names, rmp, fam, heat, skip=(), seed0=20, kw=ROCKK):
    """plates that share their corners, each shrunk a little: the gaps between them show the fire underneath"""
    cv = f.cv; ms = [cv.um([[f.tor(*verts[ch]) for ch in nm]]) for nm in names]
    allm = np.zeros((cv.H, cv.W), bool)
    for m in ms: allm |= m
    fire(cv, ndi.binary_erosion(allm, iterations=_it(cv)), fam, heat)
    for n, (nm, m) in enumerate(zip(names, ms)):
        if n in skip: continue
        cx = sum(verts[ch][0] for ch in nm) / len(nm); cy = sum(verts[ch][1] for ch in nm) / len(nm)
        cv.add(ndi.binary_erosion(m, iterations=_it(cv)), rmp, frame=f.TF, seed=seed0 + n, bias=-0.1 + 0.004 * cx + 0.004 * (-cy - 30), **kw)
    return allm

def rock_limb(f, a, b, r0, r1, rmp, seed, e0=0.4, e1=0.4, bias=-0.04):
    m = f.cv.um([block(a, b, r0, r1, seed, e0, e1)])
    f.cv.add(m, rmp, frame=f.cv.fr(a, _ang(a, b)), seed=seed, bias=bias, **ROCKK)
    return m

def rock_fist(f, e, g, r, rmp, fam, heat, seed):
    cv = f.cv; a = _ang(e, g)
    m = cv.um([[rot(p, a, g) for p in [(-r * 0.8, -r * 0.75), (r * 0.2, -r), (r * 0.95, -r * 0.6), (r * 1.1, 0.1 * r), (r * 0.9, r * 0.75), (0, r), (-r * 0.85, r * 0.7)]]])
    cv.add(m, rmp, frame=cv.fr(g, a), seed=seed, bias=0.0, **ROCKK)
    inner = ndi.binary_erosion(m, iterations=_it(cv))
    fire(cv, (path(cv, [rot((r * 0.35, -r * 0.8), a, g), rot((r * 0.2, -r * 0.2), a, g), rot((r * 0.45, r * 0.3), a, g), rot((r * 0.25, r * 0.8), a, g)], 0.6, 0.5)
              | path(cv, [rot((r * 0.2, -r * 0.2), a, g), rot((-r * 0.5, -r * 0.1), a, g)], 0.5, 0.35)) & inner, fam, heat)

def slag_golem(cv, spec, Pz, ph):
    f = Rig(cv, spec, Pz, ph, GOLEM_B); heat = f.heat; G = RED; S = SLAG; SF = dark(SLAG, 8, 0.78); tor, hd = f.tor, f.hd
    apart = Pz.get('apart', 0) > 0.5; jaw = Pz.get('jaw', 0.0)
    def arm(sh, el, g, rmp, seed, near):
        glowball(cv, sh, 6.5, G, heat)
        rock_limb(f, sh, el, 9.5, 8.0, rmp, seed, bias=-0.06)
        glowball(cv, el, 5.0, G, heat)
        rock_limb(f, _l(el, g, 0.12), g, 8.0, 10.0, rmp, seed + 1, e1=0.1)
        rock_fist(f, el, g, 11.5, rmp, G, heat, seed + 2)
    def leg(hp, kn, ft, rmp, seed):
        glowball(cv, hp, 6.0, G, heat)
        rock_limb(f, hp, kn, 10.0, 8.5, rmp, seed, bias=-0.06)
        glowball(cv, kn, 4.6, G, heat)
        rock_limb(f, _l(kn, ft, 0.1), ft, 8.5, 9.0, rmp, seed + 1, e1=0.0)
        foot = cv.um([[(ft[0] - 10, ft[1] + 5), (ft[0] - 11, ft[1] - 3), (ft[0] - 3, ft[1] - 6), (ft[0] + 8, ft[1] - 4), (ft[0] + 16, ft[1] + 1), (ft[0] + 17, ft[1] + 5)]])
        cv.add(foot, rmp, seed=seed + 2, bias=0.0, **ROCKK)
    # the far side
    arm(f.shF, f.elF, f.g2, SF, 40, False)
    leg(f.hpB, f.knB, f.ftB, SF, 50)
    leg(f.hpF, f.knF, f.ftF, S, 54)
    # the crags on its back
    for n, tri in enumerate([[(-28, -50), (-33, -69), (-19, -59)], [(-17, -60), (-14, -76), (-4, -60)], [(-3, -59), (2, -68), (7, -58)]]):
        cv.add(cv.um([[tor(*p) for p in tri]]), S, seed=60 + n, bias=0.0, **ROCKK)
    # the pelvis, then the trunk: plates over the fire
    cv.add(cv.um([[tor(*p) for p in [(-17, 5), (-20, -6), (-10, -12), (12, -12), (20, -6), (17, 6), (0, 10)]]]), S, frame=f.TF, seed=66, bias=-0.08, **ROCKK)
    tiles(f, _GT, _GTILES, S, G, heat, skip=(4, 6) if apart else (4,))
    # the heart: the plate that never closed
    hc = tor(10, -31)
    if heat >= 0.6:
        hr = 5.6 + 0.6 * f.sn() + (2.0 if heat > 1.3 else 0)
        cv.add(cv.um(circles=[(hc[0], hc[1], hr)]), [G[0], G[1], G[2]], line=False, emissive=True, round=4, bias=0.16, noise=0.2, nscale=2)
    # the head, sunk between the shoulders: a jaw that drops, one long eye
    glowball(cv, _l(f.neck, f.hc, 0.4), 6.0, G, heat)
    jo = 4.5 * jaw
    if jaw > 0.2: fire(cv, cv.um([[hd(-3, 2), hd(9, 1.5), hd(8, 5 + jo), hd(-3, 5 + jo)]]), G, heat, core=True)
    cv.add(cv.um([[hd(-7, 3.5 + jo), hd(4, 2.6 + jo), hd(10.5, 3.4 + jo), hd(9.5, 8 + jo), hd(1, 10.5 + jo), hd(-7, 8 + jo)]]), S, frame=f.HF, seed=70, bias=-0.1, **ROCKK)
    skull = cv.um([[hd(-10, -5), hd(-5, -10.5), hd(5, -9.5), hd(12, -3.5), (hd(11.5, 2.4)), hd(2, 3.4), hd(-9, 3.4)]])
    cv.add(skull, S, frame=f.HF, seed=71, bias=0.0, **ROCKK)
    cv.add(cv.um([[hd(0, -5.4), hd(12.2, -3.6), hd(11.8, -1.8), hd(0.4, -3.2)]]) & skull, [S[0]], line=False)
    fire(cv, cv.um([[hd(2.6, -3.3), hd(10.6, -2.2), hd(10.4, -0.4), hd(3.0, -1.2)]]) & skull, G, heat, core=heat > 1.3)
    # the near arm, its shoulder a boulder with a crest
    sh = cv.um([chunk(f.shN, 13.5, seed=5, n=8)]) | cv.um([[(f.shN[0] - 9, f.shN[1] - 8), (f.shN[0] - 7, f.shN[1] - 21), (f.shN[0] + 2, f.shN[1] - 11)]])
    arm(f.shN, f.elN, f.g1, S, 80, True)
    cv.add(sh, S, seed=84, bias=0.04, **ROCKK)
    fire(cv, path(cv, [(f.shN[0] - 6, f.shN[1] - 5), (f.shN[0] + 1, f.shN[1] - 1), (f.shN[0] - 1, f.shN[1] + 7)], 0.6, 0.45) & ndi.binary_erosion(sh, iterations=_it(cv)), G, heat)
    if apart:                                                       # slabs that have slid off it
        for n, (x, y, r) in enumerate([(-58, -6, 7), (-44, -4.5, 5), (96, -5, 5.5)]):
            cv.add(cv.um([chunk((x, y), r, seed=90 + n, n=6, sq=0.75)]), S, seed=90 + n, bias=0.0, **ROCKK)
    sm = Pz.get('smear')
    if sm:
        arc_smear(cv, f.shN, f.UA + f.FA + 9, sm[0], sm[1], sm[2], G)
        if sm[1] > 0: burst(cv, (f.g1[0] + 6, -1), 30, G, n=8, a0=-math.pi * 0.95, a1=-math.pi * 0.05, seed=9)
    motes(cv, tor(-12, -66), G, ph, n=4, rise=24, spread=12, seed=1, heat=heat)
    cv.glowc = REDC; cv.glowa = Pz.get('glow', 115) * (1.0 if heat >= 0.6 else 0.5)
    f.points.update(tip=f.g1, hand=f.g1, head=f.hc, chest=tor(4, -32), eye=hd(6, -1.8))
    return f

def GP(**kw):
    d = dict(lean=0, head=0, heat=1.0, jaw=0.0, sway=0.0, bendN=1, bendF=1, apart=0); d.update(kw); return d

GOLEM_POSES = dict(
    guard=GP(hip=(0, -44), lean=12, grip=(-14, -26), off=(36, -40), footF=(17, -5), footB=(-21, -5)),
    wind=GP(hip=(-6, -45), lean=-8, head=-10, grip=(-34, -150), off=(32, -58), footF=(16, -5), footB=(-24, -5), heat=1.2, jaw=0.5),
    swing=GP(hip=(4, -42), lean=16, head=-4, grip=(40, -130), off=(8, -44), footF=(24, -5), footB=(-22, -5), heat=1.2, jaw=0.8),
    hit=GP(hip=(10, -37), lean=36, head=6, grip=(58, -12), off=(-10, -44), footF=(28, -5), footB=(-24, -5), heat=1.4, jaw=1.0),
    back=GP(hip=(5, -41), lean=24, head=2, grip=(44, -30), off=(2, -38), footF=(24, -5), footB=(-22, -5)),
    cast=GP(hip=(-2, -45), lean=-6, head=-16, grip=(-36, -140), off=(44, -132), footF=(18, -5), footB=(-22, -5), heat=1.6, jaw=1.0),
    hurt=GP(hip=(-9, -42), lean=-18, head=16, grip=(-44, -56), off=(12, -96), footF=(13, -5), footB=(-28, -5), heat=0.8, jaw=0.7),
    dash=GP(hip=(10, -38), lean=38, head=-12, grip=(-26, -40), off=(56, -56), footF=(28, -5), footB=(-34, -12)),
    block=GP(hip=(-3, -32), lean=26, head=26, grip=(26, -70), off=(34, -50), footF=(18, -5), footB=(-22, -5), heat=0.3, bendN=1),
    kneel=GP(hip=(-4, -27), lean=32, head=30, grip=(30, -11), off=(40, -20), footF=(18, -5), footB=(-27, -5), heat=0.4, kbB=1),
    down=GP(hip=(-14, -33), lean=80, head=14, grip=(84, -11), off=(66, -11), footF=(-40, -6), footB=(-48, -6), heat=0.0, apart=1),
    smear_swing=(-150, -50, 0.8), smear_hit=(-75, 48, 1.1),
)

SLAG_GOLEM = dict(stance='custom', glow='glowred', pal=P(glow='glowred'), builder=slag_golem, poses=GOLEM_POSES, bob=0.6,
                  portrait=bust_of(slag_golem, GOLEM_POSES['guard'], (10, -96), 0.62), body_box=dict(top=162, w=112, cx=4, cy=84))

# =====================================================================================
# Bellows Imp: a sooty imp half the size of its bellows. It hugs the thing by its two handles: opening them
# draws breath, slamming them shut blows a gust (the swing); pointed at the sky and pumped, it stokes an ally
# =====================================================================================
IMP_B = dict(torso=15, uarm=11, farm=11, thigh=9, shin=9, shN=(-4, 3), shF=(4, 3), hipF=(3, 1), hipB=(-3, 1), neckx=0.5, headat=(2.5, -8.5), nod=0.4,
             kneeR=2.5, fist=2.5)

def bellows_imp(cv, spec, Pz, ph):
    A = Pz['grip']; wa = math.radians(Pz.get('wang', 0.0)); heat = Pz.get('heat', 1.0); G = GOLD; gl = Pz.get('glow', 115)
    op = max(0.02, min(1.0, Pz.get('open', 0.6) + (0.12 * math.sin(ph) if 'smear' not in Pz and heat >= 0.6 and gl < 140 else 0.0) + (0.25 * math.sin(ph * 2.4) if gl >= 190 else 0.0)))
    hsp = 3.5 + 12.5 * op                                            # how far each handle stands from the axis
    def bp(x, y=0.0): return rot((x, y), wa, A)
    top, bot = bp(-5, -hsp), bp(-5, hsp)
    f = Rig(cv, spec, dict(Pz, grip=top, off=bot, lead=None), ph, IMP_B)
    S, SF, BL = IMPSKIN, dark(IMPSKIN, 7, 0.8), IMPBELLY; tor, hd = f.tor, f.hd; ears = Pz.get('ears', 1.0); w = f.w
    SK = dict(round=4, noise=0.12, nscale=2.4)
    # the tail: thin, a barb at its end
    tb = tor(-4.5, -1); tv = Pz.get('tail', (-17, -9))
    tip = (tb[0] + tv[0] + w * 3, min(-1.5, tb[1] + tv[1] + 1.4 * f.sn(1.2)))
    cv.add(cv.um([ribbon([tb, (tb[0] + tv[0] * 0.5, min(-1.2, tb[1] + 5 + tv[1] * 0.1)), (tb[0] + tv[0] * 0.95, min(-1.2, tb[1] + tv[1] * 0.4 + 3)), tip], [1.5, 1.2, 0.9, 0.7])]), SF, round=2, bias=0.0, noise=0)
    ta = _ang((tb[0] + tv[0] * 0.95, tb[1] + tv[1] * 0.4 + 3), tip)
    cv.add(cv.um([[rot((-1, -2.6), ta, tip), rot((4.6, 0), ta, tip), rot((-1, 2.6), ta, tip)]]), SF, round=1, bias=0.1, noise=0)
    def limb2(a, b, c, r, rmp):
        cv.add(cv.ulimb(a, b, r, r * 0.85), rmp, bias=-0.04, **SK); cv.add(cv.ulimb(b, c, r * 0.85, r * 0.75), rmp, bias=-0.04, **SK)
    def leg(hp, kn, ft, rmp):
        limb2(hp, kn, ft, 3.3, rmp)
        cv.add(cv.um([spline([(ft[0] - 2.6, ft[1] - 2), (ft[0] + 2.6, ft[1] - 2.4), (ft[0] + 7.6, ft[1] + 0.6), (ft[0] + 8.4, ft[1] + 2.6), (ft[0] - 3, ft[1] + 2.6)], 4)]), rmp, round=2, bias=0.04, noise=0)
        for dx in (4.2, 6.6): cv.add(cv.um([[(ft[0] + dx, ft[1] + 0.2), (ft[0] + dx + 2.6, ft[1] + 1.4), (ft[0] + dx, ft[1] + 2.4)]]), [(196, 186, 190)], line=False, cast=False)     # claws
    limb2(f.shF, f.elF, f.g2, 2.7, SF)
    leg(f.hpB, f.knB, f.ftB, SF); leg(f.hpF, f.knF, f.ftF, S)
    body = cv.um([spline([tor(-6.4, 1.5), tor(-7.4, -7), tor(-5.6, -14.6), tor(0, -16.6), tor(5.4, -14), tor(7.8, -6.5), tor(6.4, 1.5), tor(0, 4)], 6)])
    cv.add(body, S, frame=f.TF, bias=-0.06, **dict(SK, round=6))
    cv.add(cv.um([spline([tor(1, -12.5), tor(6.6, -9.5), tor(7.4, -3), tor(4.6, 2.4), tor(0, 1.5), tor(-0.6, -6)], 5)]) & body, BL, line=False, round=4, bias=-0.06, noise=0.08, cast=False)
    # ---- the bellows: two boards hinged at the nozzle, pleated leather between them
    Ln = 40.0; hinge = bp(Ln); FRM = cv.fr(A, wa)
    if Pz.get('smear'):                                              # the gust: a cone of lit air out of the nozzle
        k = Pz['smear'][2]; n0 = bp(Ln + 15); L2 = 44 * k; wd = 15 * k
        cone = [bp(Ln + 15, -1.6)] + [bp(Ln + 15 + L2 * t, -(1.6 + wd * t ** 0.8) + 2.6 * math.sin(t * 9 + ph)) for t in (0.3, 0.55, 0.8, 1.0)]
        cone += [bp(Ln + 15 + L2 * 1.12, 0)] + [bp(Ln + 15 + L2 * t, (1.6 + wd * t ** 0.8) + 2.6 * math.sin(t * 9 + ph + 2)) for t in (1.0, 0.8, 0.55, 0.3)] + [bp(Ln + 15, 1.6)]
        cv.add(cv.um([spline(cone, 4)]), [tuple(int(v * 0.55) for v in G[0])] + list(G) + [(255, 255, 255)], line=False, emissive=True, round=7, bias=0.1, noise=0.3, nscale=5, frame=FRM, dither=0.25, cast=False,
               tex=lambda uu, vv: 0.12 * np.sin(uu * 0.5 + vv * 0.25))
    pl = []
    n = 5
    for i in range(n + 1):                                           # the rear edge, folded
        t = i / n; y = -hsp * 0.92 + 2 * hsp * 0.92 * t
        pl.append(bp(3 + (0 if i % 2 == 0 else 3.4 * (0.3 + op)), y))
    leather = cv.um([[bp(Ln - 2, -1.8)] + pl + [bp(Ln - 2, 1.8)]])
    cv.add(leather, BELLOWS, round=5, bias=-0.06, noise=0.1, nscale=3, frame=FRM, tex=lambda uu, vv: 0.11 * np.sin(vv * (5.2 / max(3.0, hsp * 1.38)) * 2.2))
    for i in range(1, n):                                            # the pleats, converging on the hinge
        t = i / n; y = -hsp * 0.92 + 2 * hsp * 0.92 * t
        cv.add(path(cv, [bp(4, y), bp(Ln - 6, y * 0.1)], 0.45, 0.3) & leather, [BELLOWS[1] if i % 2 else BELLOWS[5]], line=False, cast=False)
    for sgn, far in ((1, True), (-1, False)):                        # the boards and their handles
        e = bp(2, sgn * hsp); h = bp(-9, sgn * hsp * 1.04)
        cv.add(cv.um([ribbon([bp(Ln + 1, sgn * 1.6), bp(Ln * 0.55, sgn * (1.6 + (hsp - 1.6) * 0.5)), e], [1.5, 2.3, 2.0])]), dark(BOARD, 6, 0.85) if far else BOARD, round=2, bias=0.06, noise=0.1, frame=FRM)
        cv.add(cv.ulimb(e, h, 1.5, 1.2), dark(BOARD, 6, 0.85) if far else BOARD, round=2, bias=0.1, noise=0)
        cv.add(cv.um(circles=[(*bp(Ln * 0.72, sgn * (1.6 + (hsp - 1.6) * 0.3)), 0.9), (*bp(Ln * 0.3, sgn * (1.6 + (hsp - 1.6) * 0.74)), 0.9)]), [BRASS[5]], line=False, cast=False)
    cv.add(cv.um([[bp(Ln - 3, -3.4), bp(Ln + 3, -3.0), bp(Ln + 3, 3.0), bp(Ln - 3, 3.4)]]), BRASS, round=2, bias=-0.04, noise=0, frame=FRM)                       # the collar
    cv.add(cv.um([[bp(Ln + 3, -2.2), bp(Ln + 14, -1.2), bp(Ln + 15.5, -1.9), bp(Ln + 15.5, 1.9), bp(Ln + 14, 1.2), bp(Ln + 3, 2.2)]]), BRASS, round=2, contrast=1.2, bias=0.0, noise=0, frame=FRM)
    fire(cv, cv.um(circles=[(*bp(Ln + 15.6, 0), 1.5)]), G, heat, core=gl >= 150)                                                                            # the ember in its throat
    fire(cv, cv.um(circles=[(*bp(Ln * 0.42, 0), 2.1)]) & leather, G, heat)                                                                                    # the valve
    if heat >= 0.6 and gl >= 145:                                    # stoking: sparks stream from the nozzle
        big = 1.0 if gl < 190 else 1.5
        burst(cv, bp(Ln + 17), 13 * big, G, n=6, a0=wa - 0.7, a1=wa + 0.7, seed=4, thick=0.09)
        motes(cv, bp(Ln + 22), G, ph, n=5, rise=20 * big, spread=7, r=1.0, seed=3)
    # ---- the head: long ears, two stub horns, a lamp of an eye, a grin
    ed = (-0.86 + 0.5 * ears, -0.25 - 0.7 * ears)
    def ear(bx, by, rmp, inner):
        t = (bx + ed[0] * 15, by + ed[1] * 15); nx, ny = -ed[1], ed[0]
        m = cv.um([[hd(bx - nx * 3.0, by - ny * 3.0), hd(t[0] + 1.2 * f.sn(0.7) * 0.3, t[1]), hd(bx + nx * 3.0, by + ny * 3.0)]])
        cv.add(m, rmp, round=2, bias=0.0, noise=0.06)
        if inner: cv.add(cv.um([[hd(bx - nx * 1.3 + ed[0] * 2, by - ny * 1.3 + ed[1] * 2), hd(bx + ed[0] * 11, by + ed[1] * 11), hd(bx + nx * 1.5 + ed[0] * 2, by + ny * 1.5 + ed[1] * 2)]]) & m, [(110, 58, 70)], line=False)
    ear(-1.5, -4.5, SF, False)
    cv.add(cv.um([[hd(1.5, -8.6), hd(3.4, -14.2), hd(5.6, -7.8)]]), [(60, 50, 60), (120, 108, 112), (186, 176, 172)], round=2, bias=0.0, noise=0)             # horns
    head = cv.um([spline([hd(-8.6, -1), hd(-6.6, -7.4), hd(0, -9.8), hd(6.4, -7.6), hd(9.4, -2), hd(10.6, 1.6), hd(8.4, 6.2), hd(2, 8.2), hd(-5.6, 6.2)], 6)])
    cv.add(head, S, frame=f.HF, bias=-0.04, **dict(SK, round=6))
    cv.add(cv.um([[hd(-3.4, -9), hd(-1.6, -13.6), hd(0.8, -8.4)]]), [(60, 50, 60), (120, 108, 112), (186, 176, 172)], round=2, bias=0.0, noise=0)
    ear(-5.6, -3.0, S, True)
    inner = ndi.binary_erosion(head, iterations=_it(cv))
    mouth = cv.um([spline([hd(1.6, 3.0), hd(5.6, 4.4), hd(9.8, 2.4), hd(8.6, 5.9), hd(4.4, 6.8)], 4)]) & inner
    cv.add(mouth, [(40, 14, 28)], line=False)
    cv.add(cv.um([[hd(x, 3.5 + 0.12 * (x - 3)), hd(x + 1.5, 3.6 + 0.1 * (x - 3)), hd(x + 0.75, 5.4)] for x in (3.2, 5.4, 7.6)]) & mouth, [(236, 228, 214)], line=False)
    if Pz.get('shut', 0) > 0.5: cv.add(cv.um([[hd(2.4, -2.6), hd(7.6, -2.2), hd(7.6, -1.3), hd(2.4, -1.7)]]) & inner, [S[0]], line=False)
    else:
        cv.add(cv.um(circles=[(*hd(5.0, -2.2), 3.3)]) & inner, [S[0]], line=False)
        fire(cv, cv.um(circles=[(*hd(5.2, -2.2), 2.6)]) & inner, G, max(heat, 0.61))
        cv.add(cv.um([[hd(6.1, -4.2), hd(7.0, -4.2), hd(7.0, -0.3), hd(6.1, -0.3)]]) & inner, [(40, 20, 12)], line=False)                                     # the slit pupil
        cv.add(cv.um([[hd(1.6, -5.6), hd(8.6, -3.9), hd(8.6, -4.9), hd(1.8, -6.8)]]) & inner, [S[0]], line=False)                                             # a scowling brow
    limb2(f.shN, f.elN, f.g1, 2.9, S)
    for hnd, rmp in ((f.g1, S),): cv.add(cv.um(circles=[(hnd[0], hnd[1], 2.6)]), rmp, round=2, bias=0.06, noise=0)
    motes(cv, hd(-2, -12), G, ph, n=2, rise=9, spread=3, r=0.7, seed=5, heat=heat)
    cv.glowc = GOLDC; cv.glowa = gl * (1.0 if heat >= 0.6 else 0.5)
    f.points.update(tip=bp(Ln + 15.5), hand=f.g1, head=f.hc, chest=tor(1, -8), eye=hd(5.2, -2.2))
    return f

def IP(**kw):
    d = dict(lean=0, head=0, heat=1.0, sway=0.0, wang=0, open=0.6, ears=1.0, shut=0, tail=(-17, -9), bendN=-1, bendF=1); d.update(kw); return d

IMP_POSES = dict(
    guard=IP(hip=(-13, -19), lean=10, grip=(-5, -26), wang=7, open=0.6, footF=(-6, -3), footB=(-19, -3)),
    wind=IP(hip=(-17, -19), lean=-12, head=-8, grip=(-9, -31), wang=-12, open=1.0, footF=(-9, -3), footB=(-23, -3), tail=(-14, -15)),
    swing=IP(hip=(-9, -19), lean=16, grip=(-2, -26), wang=2, open=0.42, footF=(-1, -3), footB=(-17, -3), ears=0.6),
    hit=IP(hip=(-7, -18), lean=26, head=-6, grip=(1, -24), wang=4, open=0.04, footF=(2, -3), footB=(-17, -3), ears=0.3, tail=(-20, -2)),
    back=IP(hip=(-10, -19), lean=14, grip=(-3, -25), wang=6, open=0.3, footF=(-3, -3), footB=(-18, -3)),
    cast=IP(hip=(-10, -19), lean=-14, head=-22, grip=(-6, -37), wang=-64, open=0.5, footF=(-3, -3), footB=(-17, -3), tail=(-12, -17)),
    hurt=IP(hip=(-19, -20), lean=-26, head=18, grip=(-13, -41), wang=-38, open=0.7, footF=(-12, -3), footB=(-27, -6), ears=0.0, tail=(-12, 2)),
    dash=IP(hip=(-2, -17), lean=36, head=-14, grip=(8, -17), wang=10, open=0.25, footF=(4, -3), footB=(-16, -8), ears=0.2, tail=(-22, -4)),
    block=IP(hip=(-17, -14), lean=16, head=14, grip=(-4, -17), wang=-58, open=0.85, footF=(-10, -3), footB=(-23, -3), ears=0.3, tail=(-12, 0)),
    kneel=IP(hip=(-15, -10), lean=24, head=30, grip=(-4, -9), wang=5, open=0.12, footF=(-7, -3), footB=(-22, -3), ears=0.15, heat=0.4, tail=(-14, 4)),
    down=IP(hip=(-21, -5.5), lean=82, head=12, grip=(2, -5.5), wang=3, open=0.02, footF=(-36, -3), footB=(-33, -3), ears=0.0, shut=1, heat=0.0, tail=(-16, 3), kbF=1, kbB=1, bendN=1, bendF=-1),
    smear_swing=(0, 0, 0.55), smear_hit=(0, 0, 1.0),
)

BELLOWS_IMP = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=bellows_imp, poses=IMP_POSES, bob=0.5,
                   portrait=bust_of(bellows_imp, IMP_POSES['guard'], (-9, -42), 1.15), body_box=dict(top=84, w=96, cx=14, cy=36))

# =====================================================================================
# The Anvil Saint (boss): an iron saint's statue, kneeling in prayer on an anvil with its hands on a great hammer.
# It only rises to strike. A halo of hot iron behind its cowl; every joint glows where the iron has to bend.
# Its poses are measured from the anvil's face (AT above the floor)
# =====================================================================================
AT = 30.0
SAINT_B = dict(torso=46, uarm=25, farm=23, thigh=37, shin=37, shN=(-9, 6), shF=(9, 5), hipF=(4, 2), hipB=(-5, 2), neckx=0.5, headat=(5, -18), nod=0.35, hs=1.6,
               kneeR=8, fist=5)

def anvil(cv, heat, G=GOLD):
    I = POTIRON
    base = cv.um([[(-34, 0), (-31, -9), (-17, -12), (-15, -20), (15, -20), (17, -12), (31, -9), (34, 0)]])
    cv.add(base, I, round=7, contrast=1.2, bias=-0.1, noise=0.12, nscale=4, seed=3)
    cv.add(cv.um([[(-34, -3.2), (34, -3.2), (34, -1.8), (-34, -1.8)]]) & base, [I[1]], line=False)
    top = cv.um([[(-46, -30), (40, -30), (52, -29), (68, -25.5), (52, -21.5), (38, -19), (-30, -19), (-34, -23), (-46, -23)]])
    cv.add(top, I, round=6, contrast=1.3, bias=-0.02, noise=0.1, nscale=4, seed=4)
    cv.add(cv.um([[(-46, -30), (52, -29.4), (52, -27.6), (-46, -28)]]) & top, [I[6]], line=False)                    # the worn face
    inner = ndi.binary_erosion(top, iterations=_it(cv))
    fire(cv, (path(cv, [(-20, -28), (-17, -24), (-21, -20)], 0.55, 0.4) | path(cv, [(24, -28), (27, -23.5), (23, -20)], 0.55, 0.4)) & inner, G, heat)
    fire(cv, cv.um([[(-3.4, -16), (0, -18.6), (3.4, -16), (0, -8)]]) & base, G, heat)                                 # a maker's mark

def saint_hammer(f, G, heat, L=64):
    cv, wp = f.cv, f.wp; I = STATUE
    cv.add(cv.ulimb(wp(-9), wp(L), 2.1, 1.9), POTIRON, round=2, bias=0.14, linec=(14, 9, 22), noise=0)
    for x0 in (-9, 14, 36, L - 13): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.6), 2.9, 2.9), BRASS, round=2, bias=-0.04, noise=0)
    cv.add(cv.um(circles=[(*wp(-11, 0), 3.2)]), BRASS, round=2, noise=0)
    x0, x1, hy = L - 9, L + 11, 17.0
    head = cv.um([[wp(x0 + 2, -hy), wp(x1 - 2, -hy), wp(x1, -hy + 3), wp(x1 - 1.5, -5), wp(x1 - 1.5, 5), wp(x1, hy - 3), wp(x1, hy), wp(x0, hy), wp(x0, hy - 3), wp(x0 + 1.5, 5), wp(x0 + 1.5, -5), wp(x0, -hy + 3)]])
    cv.add(head, I, frame=f.WF, bias=-0.06, **dict(IRONK, noise=0.12))
    cv.add(cv.um([[wp(x0, -4.4), wp(x1, -4.4), wp(x1, 4.4), wp(x0, 4.4)]]) & head, BRASS, line=False, round=2, bias=-0.1, noise=0.04)
    hotm = cv.um([[wp(x0, hy - 5), wp(x1, hy - 5), wp(x1, hy + 1), wp(x0, hy + 1)]]) & head
    if heat >= 0.6: cv.add(hotm, [G[0], G[1], G[2]] if heat < 1.3 else [G[1], G[2], (255, 255, 255)], line=False, emissive=True, round=3, bias=0.12, noise=0)
    else: fire(cv, hotm, G, heat)
    fire(cv, cv.um([[wp(x0 + 4, hy - 5), wp(x0 + 5.6, hy - 5), wp(x0 + 7.4, 6), wp(x0 + 6.4, 6)], [wp(x1 - 5.6, hy - 5), wp(x1 - 4, hy - 5), wp(x1 - 7, 7.6), wp(x1 - 8, 7.6)],
                    [wp(x0 + 9.4, -hy + 2), wp(x0 + 10.8, -hy + 2), wp(x0 + 10.8, -6), wp(x0 + 9.4, -6)]]) & head, G, heat)
    f.points['tip'] = wp(L + 1, hy); f.reach = L + 12

def halo_ring(cv, c, r, tilt, G, heat, broken=False, sq=None):
    I = POTIRON; sq = (1.0 - 0.55 * abs(math.sin(tilt))) if sq is None else sq
    def hp(a, rr): return rot((math.cos(a) * rr, math.sin(a) * rr * sq), tilt, c)
    n = 40; a0, a1 = (0.5, 2 * math.pi - 0.35) if broken else (0.0, 2 * math.pi)
    ring = cv.um([[hp(a0 + (a1 - a0) * i / n, r + 2.4) for i in range(n + 1)] + [hp(a1 - (a1 - a0) * i / n, r - 2.4) for i in range(n + 1)]])
    sp = []
    for i in range(12):
        a = i * math.pi / 6 + 0.26
        if broken and not (a0 + 0.2 < a < a1 - 0.2): continue
        ln = 9.5 if i % 2 == 0 else 5.5
        sp.append([hp(a - 0.11, r + 1.6), hp(a, r + 2 + ln), hp(a + 0.11, r + 1.6)])
    cv.add(cv.um(sp), I, round=2, bias=0.06, noise=0)
    cv.add(ring, I, round=3, contrast=1.2, bias=0.0, noise=0.06)
    fire(cv, cv.um([[hp(a0 + (a1 - a0) * i / n, r + 0.75) for i in range(n + 1)] + [hp(a1 - (a1 - a0) * i / n, r - 0.75) for i in range(n + 1)]]), G, heat, core=heat > 1.3)
    if heat > 1.3: fire(cv, cv.um([[hp(i * math.pi / 3 + 0.26 - 0.07, r + 3), hp(i * math.pi / 3 + 0.26, r + 9.5), hp(i * math.pi / 3 + 0.26 + 0.07, r + 3)] for i in range(6)]), G, heat)

def anvil_saint(cv, spec, Pz, ph):
    heat = Pz.get('heat', 1.0); G = GOLD; gl = Pz.get('glow', 115); bustp = Pz.get('bust', 0)
    if not bustp: anvil(cv, heat)
    gy0 = cv.gy; cv.gy = gy0 - AT * cv.k                               # from here on, y=0 is the anvil's face
    f = Rig(cv, spec, Pz, ph, SAINT_B); I, IF = STATUE, dark(STATUE, 8, 0.74); tor, hd = f.tor, f.hd; w = f.w
    def seg(a, b, r0, r1, rmp, bias=-0.06): cv.add(cv.ulimb(a, b, r0, r1), rmp, frame=cv.fr(a, _ang(a, b)), bias=bias, **IRONK)
    def leg(hp, kn, ft, rmp, near):
        glowball(cv, kn, 5.2, G, heat)
        seg(hp, _l(hp, kn, 0.88), 10.0, 8.0, rmp)
        seg(_l(kn, ft, 0.14), ft, 7.6, 5.8, rmp)
        sa = _ang(kn, ft)
        kc = cv.um([spline([rot((-6, -3), sa, kn), rot((-1, -10), sa, kn), rot((5, -11.5), sa, kn), rot((9, -5), sa, kn), rot((9, 2), sa, kn), rot((0, 5), sa, kn)], 5)])
        cv.add(kc, rmp, bias=0.04, **IRONK)
        if near: cv.add(band(kc, 0, 1, _it(cv, 2)) & kc, BRASS, line=False, round=2, bias=-0.12, noise=0.04)
        fa = 0.0 if (ft[1] > -12 and abs(f.la) < 1.2 and abs(sa - math.pi / 2) < 1.0) else sa - math.pi / 2
        def fq(x, y): return rot((x, y), fa, ft)
        cv.add(cv.um([spline([fq(-6.4, -5), fq(5.4, -5.6), fq(12, -0.6), fq(21, 3.4), fq(22.6, 6.4), fq(-7.4, 6.4), fq(-8, 1)], 5)]), rmp, bias=-0.04, **dict(IRONK, round=4))
    def halo_at():
        if Pz.get('hfall', 0) > 0.5: return None
        o = Pz.get('halo', (0.0, 0.0)); c = hd(-3.5, -2.5)
        return (c[0] + o[0] - w * 2, c[1] + o[1] + 0.8 * f.sn(0.6))
    hc = halo_at()
    if hc: halo_ring(cv, hc, 21.0, math.radians(Pz.get('htilt', 0.0)), G, heat * (1.0 if gl < 190 else 1.5))
    else:
        cv.gy = gy0; halo_ring(cv, (-66, -8), 21.0, 0.06, G, 0.0, broken=True, sq=0.3); cv.gy = gy0 - AT * cv.k
    # the far arm, the legs
    glowball(cv, f.shF, 5.5, G, heat); seg(f.shF, f.elF, 7.4, 6.2, IF); glowball(cv, f.elF, 4.4, G, heat); seg(_l(f.elF, f.g2, 0.14), f.g2, 6.4, 5.2, IF)
    leg(f.hpB, f.knB, f.ftB, IF, False)
    # the back of the robe: an iron fall behind the legs
    a0, b0 = tor(-11, -4), tor(2, -3)
    bk = [a0, b0, (b0[0] - 4 - w * 2, min(-2, b0[1] + 20)), (f.hip[0] - 12 - w * 3, min(-1.5, f.hip[1] + 36))] + \
         ragged((f.hip[0] - 12 - w * 3, min(-1.5, f.hip[1] + 36)), (f.hip[0] - 31 - w * 5, min(-1.5, f.hip[1] + 38)), 3, 5, 19, (0.3, -1))[1:] + [(a0[0] - 9 - w * 2, min(-2, a0[1] + 14))]
    cv.add(cv.um([bk]), IF, frame=cv.fr(f.hip, 0), bias=-0.04, folds=[(math.radians(8), 0.5, 0.12, 0.4)], **IRONK)
    leg(f.hpF, f.knF, f.ftF, I, True)
    # the trunk: a fluted robe under a breastplate, the forge's mark cut through it
    cv.add(cv.um([spline([tor(-12, -4), tor(12.5, -4), tor(13.5, 5), tor(0.5, 9), tor(-13, 5)], 6)]), IF, bias=0.0, **IRONK)
    chest = cv.um([spline([tor(-11, -5), tor(-14, -22), tor(-13.6, -40), tor(-7, -46), tor(6.4, -46), tor(15, -39), tor(17, -26), tor(12.6, -13), tor(10.4, -5), tor(-9, -4)], 7)])
    cv.add(chest, I, frame=f.TF, bias=-0.08, **dict(IRONK, round=10), folds=[(0.0, 0.42, 0.06, 0.6)])
    plate = cv.um([spline([tor(-3, -45), tor(8, -45.4), tor(16.4, -37), tor(17.6, -25), tor(8, -20), tor(-4, -24)], 6)]) & chest
    cv.add(plate, I, frame=f.TF, bias=0.02, cast=False, **IRONK)
    cv.add(band(plate, 0, 1, _it(cv, 2)) & plate, BRASS, line=False, round=2, bias=-0.1, noise=0.05)
    cv.add(cv.um([[tor(-13.6, -15.6), tor(13.6, -15), tor(13.2, -11.6), tor(-13.4, -12.2)]]) & chest, BRASS, line=False, round=2, bias=-0.14, noise=0.04)            # the girdle
    mk = cv.um([[tor(6, -41), tor(9.4, -36), tor(7.2, -36), tor(10.4, -29.6), tor(4.2, -34.4), tor(6.6, -34.4), tor(3.6, -39)]]) & plate                                # the mark: a falling spark
    fire(cv, mk, G, heat, core=heat > 1.3)
    # the front fall of the robe, from the girdle over the forward thigh
    th = _ang(f.hpF, f.knF); lie = min(1.0, max(0.0, (abs(math.degrees(f.la)) - 40) / 30)); wv = 0.6 * (1 - lie)
    dx, dy = math.cos(th) * (1 - wv), math.sin(th) * (1 - wv) + wv; nn = math.hypot(dx, dy); dx, dy = dx / nn, dy / nn
    a1, b1 = tor(-3, -4), tor(12.6, -3.4)
    def dn(p, d, side=0.0): return (p[0] + dx * d - dy * side + w * d * 0.1, min(-1.5, p[1] + dy * d + dx * side))
    fall = cv.um([[a1, b1, dn(b1, 18, -3), dn(b1, 35, -2), dn(_l(a1, b1, 0.5), 41, 0), dn(a1, 35, 2), dn(a1, 16, 2)]])
    cv.add(fall, I, frame=cv.fr(a1, math.atan2(dy, dx) - math.pi / 2), bias=-0.1, folds=[(0.1, 0.5, 0.1, 0.3)], **IRONK)
    inn = ndi.binary_erosion(fall, iterations=_it(cv, 2))
    cv.add(fall & ~inn & ~band(fall, 0, -1, _it(cv, 3)), BRASS, line=False, round=2, bias=-0.14, noise=0.05)
    fire(cv, cv.um([[dn(_l(a1, b1, 0.5), 12, 0), dn(_l(a1, b1, 0.5), 17, -3), dn(_l(a1, b1, 0.5), 22, 0), dn(_l(a1, b1, 0.5), 17, 3)]]) & inn, G, heat)
    # the cowl and the mask
    glowball(cv, _l(f.neck, f.hc, 0.3), 5.0, G, heat)
    cowl = cv.um([spline([hd(7.4, -6.4), hd(5, -11.4), hd(-1.5, -13.4), hd(-8.6, -11), hd(-12, -4), tor(-16, -43), tor(-17, -33), tor(-6, -35), tor(8, -41), hd(6.5, 9.5), hd(9.6, 6.6)], 6)])
    cv.add(cowl, I, frame=f.HF, bias=-0.04, folds=[(math.radians(70), 0.5, 0.08, 0.2)], **dict(IRONK, round=9))
    mask = cv.um([spline([hd(1.0, -8.6), hd(6.6, -7.4), hd(9.6, -2.6), hd(11.6, 1.6), hd(9.8, 6.4), hd(6.4, 10.4), hd(1.4, 8.4), hd(-1.4, 1.0)], 6)])
    cv.add(mask, STATUE[3:], frame=f.HF, bias=0.0, **dict(IRONK, round=6, noise=0.04))
    cv.add(cv.um([spline([hd(7.6, -6.4), hd(4.6, -11.0), hd(1.4, -8.6), hd(-2.4, 1.0), hd(0.4, 8.6), hd(1.6, 8.0), hd(-0.6, 1.0), hd(1.6, -7.4)], 5)]) & cowl, [I[1]], line=False)   # the cowl's shadow on the brow
    mi = ndi.binary_erosion(mask, iterations=_it(cv))
    cv.add(cv.um([[hd(2.6, -4.6), hd(9.4, -3.6), hd(9.4, -2.8), hd(2.6, -3.6)]]) & mi, [I[2]], line=False)
    fire(cv, cv.um([[hd(3.4, -2.6), hd(8.8, -1.9), hd(8.8, -0.5), hd(3.4, -1.2)]]) & mi, G, heat, core=heat > 1.3)                                                             # a shut, lit eye
    fire(cv, path(cv, [hd(6.2, -1.2), hd(5.6, 2.0), hd(6.6, 4.6), hd(5.8, 7.4)], 0.42, 0.3) & mi, G, heat)                                                                     # the tear that cracked the mask
    cv.add(cv.um([[hd(7.4, 4.6), hd(9.4, 4.5), hd(9.4, 5.2), hd(7.4, 5.3)]]) & mi, [I[1]], line=False)
    # the hammer and the near arm
    saint_hammer(f, G, heat * (1.0 if gl < 190 else 1.5))
    cv.add(cv.um(circles=[(*f.g2, 5.6)]), IF, bias=0.1, **dict(IRONK, round=3))
    glowball(cv, f.elN, 4.6, G, heat)
    seg(f.shN, f.elN, 7.8, 6.6, I); seg(_l(f.elN, f.g1, 0.14), f.g1, 6.8, 5.6, I, bias=-0.02)
    fa = _ang(f.elN, f.g1)
    for x0 in (5.5, 16.5): cv.add(cv.ulimb(rot((x0, 0), fa, f.elN), rot((x0 + 0.8, 0), fa, f.elN), 6.6 - x0 * 0.05, 6.5 - x0 * 0.05), BRASS[:5], round=2, bias=-0.12, noise=0.04)
    cv.add(cv.um(circles=[(*f.g1, 6.2)]), I, bias=0.1, **dict(IRONK, round=3))
    pa = (_ang(f.shN, f.elN) - math.pi / 2) * 0.5
    def pd(x, y): return rot((x, y), pa, f.shN)
    p1 = cv.um([spline([pd(-11.5, 1), pd(-8, -8.6), pd(1, -12), pd(10, -8.4), pd(12.6, 1), pd(9, 8.6), pd(0, 10.4), pd(-9.4, 7.6)], 6)])
    cv.add(p1, I, frame=cv.fr(f.shN, pa), bias=0.0, **dict(IRONK, round=8, contrast=1.3))
    cv.add(band(p1, 0, 1, _it(cv, 2)) & p1, BRASS, line=False, round=2, bias=-0.1, noise=0.05)
    fire(cv, path(cv, [pd(-5, -7), pd(-1, -2), pd(-4, 3)], 0.5, 0.4) & ndi.binary_erosion(p1, iterations=_it(cv)), G, heat)
    sm = Pz.get('smear')
    if sm:
        arc_smear(cv, f.g1, f.reach, sm[0], sm[1], sm[2], G, wide=0.4)
        if sm[1] > 0: burst(cv, (f.points['tip'][0] + 2, AT - 1), 36, G, n=9, a0=-math.pi * 0.95, a1=-math.pi * 0.05, seed=11)
    if heat >= 0.6 and gl >= 145 and not sm:                         # the shower of sparks from the raised hammer
        big = 1.0 if gl < 190 else 1.45; t = f.points['tip']
        burst(cv, t, 26 * big, G, n=11, a0=-math.pi * 1.25, a1=math.pi * 0.25, seed=13, thick=0.07)
        cs = [(t[0] + 34 * big * math.sin(i * 2.3 + 1), t[1] + 12 + (i * 17 % 60) * big, 1.1 - 0.05 * (i % 4)) for i in range(int(9 * big))]
        cv.add(cv.um(circles=cs), [G[0], G[1]], line=False, emissive=True, cast=False)
    if hc: motes(cv, (hc[0], hc[1] - 22), G, ph, n=3, rise=16, spread=9, seed=4, heat=heat)
    cv.gy = gy0
    cv.glowc = GOLDC; cv.glowa = gl * (1.0 if heat >= 0.6 else 0.5)
    sh = lambda p: (p[0], p[1] - AT)
    f.points = dict(tip=sh(f.points['tip']), hand=sh(f.g1), head=sh(f.hc), chest=sh(tor(3, -28)), eye=sh(hd(6.2, -1.6)))
    return f

def SP(**kw):
    d = dict(lean=0, head=0, heat=1.0, sway=0.0, wang=90, lead=11, bendN=1, bendF=1, halo=(0.0, 0.0), htilt=0.0, hfall=0); d.update(kw); return d

SAINT_POSES = dict(
    guard=SP(hip=(-6, -40), lean=6, head=16, grip=(31, -78), wang=90, footF=(20, -6), footB=(-31, -6)),
    wind=SP(hip=(-6, -71), lean=-9, head=-8, grip=(-20, -120), wang=-122, lead=13, footF=(18, -6), footB=(-24, -6), heat=1.2, bendN=-1, bendF=-1),
    swing=SP(hip=(2, -66), lean=14, head=-2, grip=(18, -124), wang=-58, lead=13, footF=(24, -6), footB=(-26, -6), heat=1.2, bendN=-1, bendF=-1),
    hit=SP(hip=(8, -41), lean=34, head=4, grip=(42, -48), wang=55, lead=13, footF=(27, -6), footB=(-31, -6), heat=1.4),
    back=SP(hip=(2, -41), lean=20, head=8, grip=(38, -60), wang=62, lead=12, footF=(24, -6), footB=(-31, -6)),
    cast=SP(hip=(-6, -42), lean=-5, head=-16, grip=(2, -126), wang=-86, lead=12, footF=(20, -6), footB=(-31, -6), heat=1.4, bendN=-1, bendF=-1),
    hurt=SP(hip=(-13, -42), lean=-17, head=14, grip=(12, -98), wang=-34, lead=12, footF=(16, -6), footB=(-31, -6), heat=0.8, halo=(-5, 3), htilt=-14),
    dash=SP(hip=(9, -52), lean=30, head=-12, grip=(26, -62), wang=8, lead=13, footF=(28, -6), footB=(-34, -8)),
    block=SP(hip=(-6, -38), lean=10, head=18, grip=(27, -38), wang=-88, lead=24, footF=(20, -6), footB=(-31, -6)),
    kneel=SP(hip=(-6, -33), lean=31, head=30, grip=(38, -46), wang=82, lead=10, footF=(22, -6), footB=(-31, -6), heat=0.4, halo=(-9, 9), htilt=26),
    down=SP(hip=(-22, -15), lean=84, head=8, grip=(62, -6), wang=24, lead=None, off=(52, -6), footF=(-62, -7), footB=(-70, -7), heat=0.0, hfall=1, kbF=1, kbB=1),
    smear_swing=(-165, -58, 0.8), smear_hit=(-75, 55, 1.1),
)

ANVIL_SAINT = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold'), builder=anvil_saint, poses=SAINT_POSES, bob=0.6,
                   canvas=dict(W=540, H=470, ox=220, gy=410, k=1.38),
                   portrait=bust_of(anvil_saint, dict(SAINT_POSES['guard'], bust=1), (6, -137), 0.6), body_box=dict(top=212, w=130, cx=0, cy=106))

# =====================================================================================
# Huff and Rook (boss): twin bellows-golems that fight as one. Huff is a squat boiler with a furnace mouth in its
# belly and a bellows humped on its back; Rook is a tall tower of a thing whose whole chest is a bellows, a brass
# nozzle at its collar. They breathe by turns. Huff's keys are the plain ones; Rook's end in 2
# =====================================================================================
HUFF_B = dict(torso=34, uarm=21, farm=21, thigh=14, shin=14, shN=(-21, 9), shF=(23, 9), hipF=(10, 2), hipB=(-11, 2), neckx=3, headat=(5, -5), nod=0.3, kneeR=5, fist=8)
ROOK_B = dict(torso=58, uarm=35, farm=35, thigh=37, shin=37, shN=(-9, 5), shF=(10, 4), hipF=(4, 2), hipB=(-5, 2), neckx=1, headat=(2, -13), nod=0.3, kneeR=5, fist=7)

def _iron_arm(f, sh, el, g, r, rmp, G, heat, fist, seed):
    cv = f.cv
    glowball(cv, sh, r * 0.8, G, heat)
    cv.add(cv.ulimb(sh, _l(sh, el, 0.9), r, r * 0.85), rmp, frame=cv.fr(sh, _ang(sh, el)), bias=-0.06, **IRONK)
    glowball(cv, el, r * 0.72, G, heat)
    a = _ang(el, g)
    cv.add(cv.um([[rot(q, a, el) for q in [(r * 0.6, -r * 0.8), (_d(el, g) - fist * 0.3, -r * 1.25), (_d(el, g) - fist * 0.3, r * 1.25), (r * 0.6, r * 0.8)]]]), rmp, frame=cv.fr(el, a), bias=-0.04, **IRONK)
    m = cv.um([[rot(q, a, g) for q in [(-fist * 0.7, -fist), (fist * 0.8, -fist), (fist * 1.1, -fist * 0.5), (fist * 1.1, fist * 0.5), (fist * 0.8, fist), (-fist * 0.7, fist)]]])
    cv.add(m, rmp, frame=cv.fr(g, a), bias=0.02, **IRONK)
    cv.add(cv.um([[rot((-fist * 0.7, -fist), a, g), rot((-fist * 0.3, -fist), a, g), rot((-fist * 0.3, fist), a, g), rot((-fist * 0.7, fist), a, g)]]) & m, BRASS[:5], line=False, round=2, bias=-0.1, noise=0.04)
    fire(cv, cv.um([[rot((fist * 0.2, -fist * 0.55 + i * fist * 0.5), a, g), rot((fist * 0.95, -fist * 0.55 + i * fist * 0.5), a, g), rot((fist * 0.95, -fist * 0.3 + i * fist * 0.5), a, g), rot((fist * 0.2, -fist * 0.3 + i * fist * 0.5), a, g)] for i in range(3)]) & ndi.binary_erosion(m, iterations=_it(cv)), G, heat)

def _iron_leg(f, hp, kn, ft, r, rmp, G, heat, foot=1.0):
    cv = f.cv
    cv.add(cv.ulimb(hp, _l(hp, kn, 0.9), r, r * 0.85), rmp, frame=cv.fr(hp, _ang(hp, kn)), bias=-0.06, **IRONK)
    glowball(cv, kn, r * 0.72, G, heat)
    cv.add(cv.ulimb(_l(kn, ft, 0.12), ft, r * 0.8, r * 1.05), rmp, frame=cv.fr(kn, _ang(kn, ft)), bias=-0.04, **IRONK)
    z = foot
    cv.add(cv.um([[(ft[0] - 8 * z, ft[1] + 5), (ft[0] - 8.5 * z, ft[1] - 1), (ft[0] - 3 * z, ft[1] - 5 * z), (ft[0] + 7 * z, ft[1] - 4 * z), (ft[0] + 15 * z, ft[1] + 1), (ft[0] + 16 * z, ft[1] + 5)]]), rmp, bias=0.0, **dict(IRONK, round=4))

def _jet(cv, o, a, L, wd, G, ph):
    """a blast of fire out of a mouth or a nozzle"""
    def q(x, y): return rot((x, y), a, o)
    pts = [q(0, -wd * 0.25)] + [q(L * t, -(wd * 0.25 + wd * t ** 0.7) + 2.2 * math.sin(t * 8 + ph)) for t in (0.3, 0.6, 0.85)] + [q(L * 1.1, 0)] + \
          [q(L * t, (wd * 0.25 + wd * t ** 0.7) + 2.2 * math.sin(t * 8 + ph + 2)) for t in (0.85, 0.6, 0.3)] + [q(0, wd * 0.25)]
    cv.add(cv.um([spline(pts, 4)]), [tuple(int(v * 0.55) for v in G[0])] + list(G) + [(255, 255, 255)], line=False, emissive=True, round=7, bias=0.1, noise=0.3, nscale=5, frame=cv.fr(o, a), dither=0.25, cast=False,
           tex=lambda uu, vv: 0.12 * np.sin(uu * 0.5 + vv * 0.25))

def rook(cv, spec, Pz, ph, heat, gl):
    idle = 'smear' not in Pz and gl < 140 and heat >= 0.6
    f = Rig(cv, spec, dict(Pz, stretch2=Pz.get('stretch2', 1.0) + (0.035 * math.sin(ph + math.pi) if idle else 0.0)), ph, ROOK_B, sfx='2'); G = RED; I, IF = POTIRON, dark(POTIRON, 8, 0.74); tor, hd = f.tor, f.hd; TL = f.TL
    _iron_arm(f, f.shF, f.elF, f.g2, 4.6, IF, G, heat, 6.5, 1)
    _iron_leg(f, f.hpB, f.knB, f.ftB, 5.2, IF, G, heat, 0.8); _iron_leg(f, f.hpF, f.knF, f.ftF, 5.4, I, G, heat, 0.8)
    cv.add(cv.um([[tor(-11, 5), tor(-12, -7), tor(12, -7), tor(11, 6), tor(0, 9)]]), I, frame=f.TF, bias=-0.06, **IRONK)                                   # the hip plate
    # the chest: a bellows between the hip plate and the yoke
    n = 5; top = -TL + 13; bot = -8; pts = []
    for i in range(n + 1):
        y = bot + (top - bot) * i / n; pts.append(tor(-10.5 - (3.2 if i % 2 else 0), y))
    for i in range(n, -1, -1):
        y = bot + (top - bot) * i / n; pts.append(tor(11 + (3.2 if i % 2 else 0), y))
    lea = cv.um([pts])
    cv.add(lea, BELLOWS, frame=f.TF, round=6, bias=-0.06, noise=0.1, nscale=3, tex=lambda uu, vv: 0.13 * np.sin(vv * 2 * math.pi * n / max(8.0, (bot - top) * 1.38 * 2)))
    for i in range(1, n, 2):
        y = bot + (top - bot) * i / n
        fire(cv, cv.um([[tor(-9, y - 0.5), tor(9.5, y - 0.5), tor(9.5, y + 0.5), tor(-9, y + 0.5)]]) & lea, G, heat)
    yoke = cv.um([[tor(-15, -TL + 14), tor(-17, -TL + 3), tor(-10, -TL - 3), tor(10, -TL - 3), tor(18, -TL + 3), tor(16, -TL + 14)]])
    cv.add(yoke, I, frame=f.TF, bias=-0.02, **IRONK)
    cv.add(band(yoke, 0, 1, _it(cv, 2)) & yoke, BRASS[:6], line=False, round=2, bias=-0.1, noise=0.05)
    cv.add(cv.um(circles=[(*tor(x, -TL + 5), 1.0) for x in (-11, -4, 3, 10)]) & yoke, [I[6]], line=False)
    nz = tor(16, -TL + 7); na = f.la + 0.18                                                                                                              # the nozzle
    cv.add(cv.um([[rot(q, na, nz) for q in [(-2, -4), (10, -2.6), (16, -3.4), (16, 3.4), (10, 2.6), (-2, 4)]]]), BRASS, round=2, contrast=1.2, bias=0.0, noise=0, frame=cv.fr(nz, na))
    fire(cv, cv.um(circles=[(*rot((16.4, 0), na, nz), 2.3)]), G, heat, core=gl >= 145)
    if heat >= 0.6 and gl >= 145: _jet(cv, rot((17, 0), na, nz), na, 30 * (1.0 if gl < 190 else 1.5), 8 * (1.0 if gl < 190 else 1.45), G, ph)
    # the head: a little tower, one slit for an eye
    glowball(cv, _l(f.neck, f.hc, 0.35), 4.0, G, heat)
    hm = cv.um([[hd(-8, 8), hd(-8.6, -8), hd(-8.6, -13), hd(-4.6, -13), hd(-4.6, -9.6), hd(-1.6, -9.6), hd(-1.6, -13), hd(2.6, -13), hd(2.6, -9.6), hd(5.6, -9.6), hd(5.6, -13), hd(9.6, -13), hd(9.6, -8), hd(9, 8), hd(0, 10)]])
    cv.add(hm, I, frame=f.HF, bias=0.0, **dict(IRONK, noise=0.14))
    cv.add(cv.um([[hd(-8.6, -8.6), hd(9.6, -8.6), hd(9.6, -7.2), hd(-8.6, -7.2)], [hd(-8.2, 4.6), hd(9.2, 4.6), hd(9.2, 6), hd(-8.2, 6)]]) & hm, BRASS[:5], line=False, round=2, bias=-0.1, noise=0.04)
    cv.add(cv.um([[hd(0, -4.2), hd(9.6, -4.2), hd(9.6, -0.6), hd(0, -0.6)]]) & hm, [I[0]], line=False)
    fire(cv, cv.um([[hd(2, -3.4), hd(9.0, -3.4), hd(9.0, -1.5), hd(2, -1.5)]]) & hm, G, heat, core=gl >= 190)
    _iron_arm(f, f.shN, f.elN, f.g1, 5.0, I, G, heat, 7.0, 2)
    cv.add(cv.um([chunk(f.shN, 8.5, seed=3, n=8)]), I, bias=0.04, **IRONK)
    return f

def huff(cv, spec, Pz, ph, heat, gl):
    f = Rig(cv, spec, Pz, ph, HUFF_B); G = RED; I, IF = POTIRON, dark(POTIRON, 8, 0.74); tor, hd = f.tor, f.hd
    idle = 'smear' not in Pz and gl < 140 and heat >= 0.6
    pump = max(0.0, min(1.0, Pz.get('pump', 0.6) + (0.3 * math.sin(ph) if idle else 0.0)))
    _iron_arm(f, f.shF, f.elF, f.g2, 7.0, IF, G, heat, 9.5, 4)
    _iron_leg(f, f.hpB, f.knB, f.ftB, 7.0, IF, G, heat); _iron_leg(f, f.hpF, f.knF, f.ftF, 7.4, I, G, heat)
    # the bellows on its back: boards and pleats, swelling and sinking
    ex = 9 + 15 * pump; n = 4; pts = [tor(-18, -4)]
    for i in range(n + 1):
        t = i / n; pts.append(tor(-22 - ex * math.sin(math.pi * (0.15 + 0.7 * t)) - (2.6 if i % 2 else 0), -6 - 36 * t))
    pts.append(tor(-16, -44))
    lea = cv.um([pts])
    cv.add(lea, BELLOWS, frame=f.TF, round=6, bias=-0.04, noise=0.1, nscale=3, tex=lambda uu, vv: 0.13 * np.sin(vv * 0.5))
    for i in (1, 3):
        t = i / n; fire(cv, path(cv, [tor(-20, -6 - 36 * t), tor(-21 - ex * math.sin(math.pi * (0.15 + 0.7 * t)), -6 - 36 * t)], 0.5) & lea, G, heat)
    cv.add(cv.um([ribbon([tor(-14, -47), tor(-24 - ex * 0.5, -46), tor(-26 - ex * 0.9, -41)], [2.4, 2.4, 1.8])]), BOARD, round=2, bias=0.06, noise=0.1)
    # the boiler
    R0 = 27.0; c = tor(1, -23)
    pot = cv.um([spline([tor(1 + R0 * math.cos(a) * 1.02, -23 + R0 * math.sin(a) * (0.98 if math.sin(a) < 0 else 0.86)) for a in [i * math.pi / 8 for i in range(16)]], 4)])
    cv.add(pot, I, frame=f.TF, bias=-0.08, **dict(IRONK, round=14, contrast=1.3, noise=0.12))
    for yb in (-38, -8):
        cv.add(cv.um([[tor(-30, yb - 1.6), tor(32, yb - 1.6), tor(32, yb + 1.6), tor(-30, yb + 1.6)]]) & pot, BRASS[:6], line=False, round=2, bias=-0.1, noise=0.05)
        cv.add(cv.um(circles=[(*tor(x, yb), 0.8) for x in (-18, -8, 2, 12, 22)]) & pot, [BRASS[1]], line=False)
    mo = tor(13, -22)                                                                                                    # the furnace mouth
    mm = cv.um(circles=[(mo[0], mo[1], 10.5)]) & pot
    cv.add(mm, I, bias=0.06, **dict(IRONK, round=3)); mi = cv.um(circles=[(mo[0], mo[1], 8.0)]) & pot
    if heat >= 0.6: cv.add(mi, [G[0], G[1], G[2]], line=False, emissive=True, round=5, bias=0.1 + (0.12 if gl >= 190 else 0), noise=0.2, nscale=2)
    else: fire(cv, mi, G, heat)
    if not (heat >= 0.6 and gl >= 145):
        cv.add(cv.um([[tor(13 + x - 0.9, -31), tor(13 + x + 0.9, -31), tor(13 + x + 0.9, -13), tor(13 + x - 0.9, -13)] for x in (-4.5, 0, 4.5)]) & mi, [I[1]], line=False)   # the grate, until it blows open
    else: _jet(cv, tor(19, -22), f.la - 0.05, 42 * (1.0 if gl < 190 else 1.45), 11 * (1.0 if gl < 190 else 1.4), G, ph + 1)
    fire(cv, path(cv, [tor(-14, -30), tor(-9, -24), tor(-13, -17)], 0.55, 0.4) & pot, G, heat)
    # the stack on its shoulder, the dome of a head
    st = cv.um([[tor(-13, -44), tor(-14, -60), tor(-16.5, -60), tor(-16.5, -64), tor(-5.5, -64), tor(-5.5, -60), tor(-8, -60), tor(-7, -44)]])
    cv.add(st, I, bias=0.0, **IRONK)
    motes(cv, tor(-11, -66), G, ph, n=4, rise=22, spread=5, seed=2, heat=heat)
    glowball(cv, _l(f.neck, f.hc, 0.5), 5.0, G, heat)
    dome = cv.um([spline([hd(-10, 6), hd(-10, -3), hd(-5, -9.6), hd(3, -10), hd(10, -5), hd(11, 6), hd(0, 8)], 6)])
    cv.add(dome, I, frame=f.HF, bias=0.0, **dict(IRONK, round=7))
    cv.add(cv.um([[hd(-10.4, 2.4), hd(11.2, 2.4), hd(11.2, 4.2), hd(-10.4, 4.2)]]) & dome, BRASS[:5], line=False, round=2, bias=-0.1, noise=0.04)
    for ex2 in (2.0, 7.0): fire(cv, cv.um(circles=[(*hd(ex2, -2.6), 1.9)]) & dome, G, heat, core=gl >= 190)
    cv.add(cv.um([[hd(-0.5, -6.2), hd(10, -4.6), hd(10, -5.6), hd(-0.3, -7.4)]]) & dome, [I[1]], line=False)
    _iron_arm(f, f.shN, f.elN, f.g1, 7.6, I, G, heat, 10.5, 5)
    cv.add(cv.um([chunk(f.shN, 11.5, seed=6, n=9)]), I, bias=0.04, **IRONK)
    return f

def huff_and_rook(cv, spec, Pz, ph):
    heat = Pz.get('heat', 1.0); gl = Pz.get('glow', 115); sm = Pz.get('smear')
    r = rook(cv, spec, Pz, ph, heat, gl)
    if sm: arc_smear(cv, r.shN, r.UA + r.FA + 8, sm[0] - 8, sm[1] - 14, sm[2], RED, wide=0.26)
    h = huff(cv, spec, Pz, ph, heat, gl)
    if sm: arc_smear(cv, h.shN, h.UA + h.FA + 11, sm[0], sm[1], sm[2], RED, wide=0.4)
    cv.glowc = REDC; cv.glowa = gl * (1.0 if heat >= 0.6 else 0.5)
    h.points.update(tip=h.g1, hand=h.g1, head=r.hc, chest=h.tor(4, -22), eye=r.hd(5.5, -2.4), head_huff=h.hc, tip_rook=r.g1)
    return h

def HR(h, r):
    d = dict(lean=0, head=0, heat=1.0, sway=0.0, pump=0.6, bendN=1, bendF=1, lean2=0, head2=0, stretch2=1.0, bendN2=1, bendF2=1); d.update(h)
    d.update({k + '2': v for k, v in r.items()}); return d

HR_POSES = dict(
    guard=HR(dict(hip=(34, -30), lean=8, grip=(12, -20), off=(72, -32), footF=(46, -5), footB=(22, -5)),
             dict(hip=(-38, -73), lean=6, grip=(-50, -58), off=(-6, -74), footF=(-26, -5), footB=(-50, -5))),
    wind=HR(dict(hip=(30, -31), lean=-10, head=-8, grip=(-4, -84), off=(66, -44), footF=(44, -5), footB=(18, -5), pump=1.0, heat=1.2),
            dict(hip=(-42, -73), lean=-9, head=-8, grip=(-78, -176), off=(-10, -92), footF=(-28, -5), footB=(-54, -5), stretch=1.1)),
    swing=HR(dict(hip=(38, -30), lean=14, grip=(60, -74), off=(50, -30), footF=(52, -5), footB=(24, -5), pump=0.5, heat=1.2),
             dict(hip=(-34, -72), lean=12, grip=(-2, -184), off=(-26, -80), footF=(-20, -5), footB=(-48, -5), stretch=1.0)),
    hit=HR(dict(hip=(44, -28), lean=26, head=-6, grip=(92, -30), off=(30, -34), footF=(60, -5), footB=(28, -5), pump=0.15, heat=1.4),
           dict(hip=(-28, -68), lean=26, head=-8, grip=(58, -98), off=(-34, -74), footF=(-10, -5), footB=(-46, -5), stretch=0.86)),
    back=HR(dict(hip=(40, -29), lean=18, grip=(76, -34), off=(40, -32), footF=(54, -5), footB=(26, -5), pump=0.4),
            dict(hip=(-32, -71), lean=18, grip=(30, -92), off=(-24, -74), footF=(-16, -5), footB=(-48, -5), stretch=0.94)),
    cast=HR(dict(hip=(32, -29), lean=14, head=-10, grip=(4, -34), off=(62, -14), footF=(48, -5), footB=(18, -5), pump=0.05, heat=1.4),
            dict(hip=(-40, -72), lean=10, head=-6, grip=(-62, -92), off=(-20, -106), footF=(-26, -5), footB=(-54, -5), stretch=0.74, bendN=-1)),
    hurt=HR(dict(hip=(27, -30), lean=-16, head=14, grip=(-8, -44), off=(60, -70), footF=(40, -5), footB=(14, -5), pump=0.8, heat=0.8),
            dict(hip=(-46, -72), lean=-14, head=16, grip=(-84, -90), off=(-20, -138), footF=(-34, -5), footB=(-60, -5), stretch=1.06)),
    dash=HR(dict(hip=(44, -29), lean=30, head=-10, grip=(14, -26), off=(88, -44), footF=(58, -5), footB=(22, -11), pump=0.3),
            dict(hip=(-24, -66), lean=30, head=-12, grip=(-52, -76), off=(34, -100), footF=(-6, -5), footB=(-52, -12), stretch=0.95)),
    block=HR(dict(hip=(32, -26), lean=14, head=16, grip=(64, -62), off=(72, -40), footF=(46, -5), footB=(20, -5), pump=0.3),
             dict(hip=(-36, -52), lean=30, head=10, grip=(6, -86), off=(-2, -60), footF=(-22, -5), footB=(-52, -5), stretch=0.8)),
    kneel=HR(dict(hip=(32, -24), lean=26, head=28, grip=(62, -9), off=(74, -14), footF=(46, -5), footB=(18, -5), pump=0.1, heat=0.4),
             dict(hip=(-38, -42), lean=34, head=30, grip=(-10, -9), off=(8, -56), footF=(-22, -5), footB=(-58, -5), stretch=0.76)),
    down=HR(dict(hip=(26, -28), lean=80, head=10, grip=(84, -9), off=(76, -9), footF=(8, -6), footB=(0, -6), pump=0.0, heat=0.0),
            dict(hip=(-34, -11), lean=-84, head=-8, grip=(-70, -8), off=(-60, -8), footF=(6, -6), footB=(14, -6), stretch=0.72, kbF=1, kbB=1)),
    smear_swing=(-150, -50, 0.8), smear_hit=(-72, 30, 1.1),
)

HUFF_AND_ROOK = dict(stance='custom', glow='glowred', pal=P(glow='glowred'), builder=huff_and_rook, poses=HR_POSES, bob=0.6,
                     canvas=dict(W=520, H=370, ox=250, gy=320, k=1.38),
                     portrait=bust_of(huff_and_rook, HR_POSES['guard'], (4, -106), 0.36), body_box=dict(top=236, w=210, cx=0, cy=118))

# =====================================================================================
# Aldren, the Ember King (the region's ruler): twice a hero's height. Blackened royal plate with the forge's light in
# every seam, a crown of hot iron grown into his helm, a mantle of ash, and the Brand: a greatsword whose head is
# a branding iron, dragged glowing along the ground
# =====================================================================================
KING_B = dict(torso=54, uarm=29, farm=27, thigh=46, shin=46, shN=(-11, 7), shF=(12, 6), hipF=(5, 2), hipB=(-6, 2), neckx=0.5, headat=(4, -18), nod=0.35, hs=1.7,
              kneeR=9, fist=6)

def _kp(cv, m, G, heat, frame=None, bias=-0.06, seam=True, rmp=KINGPLATE, **kw):
    """a plate of the king's armour: black iron, and under its lower edge the light of the seam"""
    cv.add(m, rmp, frame=frame, bias=bias, **dict(IRONK, **kw))
    if seam: fire(cv, band(m, 0, 1, _it(cv)) & m, G, heat)
    return m

def brand_sword(f, G, heat, at=None, ang=None, L=118):
    cv = f.cv; o = f.g1 if at is None else at; a = f.wa if ang is None else ang; I = KINGPLATE
    def wp(x, y=0.0): return rot((x, y), a, o)
    FR = cv.fr(o, a)
    cv.add(cv.ulimb(wp(-17), wp(8), 2.2, 2.2), HIDE, round=2, bias=0.06, noise=0.06)
    cv.add(cv.um([chunk(wp(-20), 4.4, seed=2, n=6)]), BRASS, round=2, bias=0, noise=0)
    cv.add(cv.um([[wp(7, -15), wp(10, -17), wp(13, -15), wp(13.5, -3), wp(13.5, 3), wp(13, 15), wp(10, 17), wp(7, 15), wp(8.4, 0)]]), I, frame=FR, bias=0.04, **IRONK)
    blade = cv.um([[wp(13, -9.0), wp(L * 0.5, -8.2), wp(L - 17, -7.4), wp(L - 12, -13.5), wp(L + 9, -13.5), wp(L + 15, -6), wp(L + 15, 6), wp(L + 9, 13.5), wp(L - 12, 13.5), wp(L - 17, 7.4), wp(L * 0.5, 8.2), wp(13, 9.0)]])
    cv.add(blade, I, frame=FR, bias=-0.04, tex=lambda uu, vv: -0.02 * vv, **dict(IRONK, contrast=1.35))
    inner = ndi.binary_erosion(blade, iterations=_it(cv))
    if heat >= 0.6:
        hotm = cv.um([[wp(L * 0.3, 5.6), wp(L - 16, 4.6), wp(L - 11, 11.0), wp(L + 8, 11.0), wp(L + 12.6, 5), wp(L + 16, 6), wp(L + 9, 14), wp(L - 13, 14), wp(L - 17, 8.0), wp(L * 0.3, 9.4)]]) & blade
        cv.add(hotm, [G[0], G[1]] if heat < 1.3 else [G[1], G[2]], line=False, emissive=True, round=2, bias=0.1, noise=0)                                   # the leading edge, hot
    fire(cv, cv.um([[wp(18, -0.7), wp(L - 20, -0.6), wp(L - 20, 0.6), wp(18, 0.7)]]) & inner, G, heat)                                                    # the fuller, a line of fire
    sig = [[wp(L - 7, -7.6), wp(L - 3.4, -1.4), wp(L - 0.4, -6.4), wp(L + 2.6, -1.4), wp(L + 6.6, -7.6), wp(L + 7.4, 5.6), wp(L - 7.6, 5.6)]]
    fire(cv, cv.um(sig) & inner, G, heat, core=True)                                                                                                         # the brand: a crown
    cv.add(cv.um([[wp(L - 6, 2.0), wp(L + 6.2, 2.0), wp(L + 6.2, 3.3), wp(L - 6, 3.3)]]) & inner, [I[0]], line=False)
    f.points['tip'] = wp(L + 14, 4); f.reach = L + 14

def aldren(cv, spec, Pz, ph):
    heat = Pz.get('heat', 1.0); gl = Pz.get('glow', 115); G = GOLD
    f = Rig(cv, spec, Pz, ph, KING_B); I, IF = KINGPLATE, dark(KINGPLATE, 8, 0.72); tor, hd = f.tor, f.hd; w = f.w; cast_hot = heat >= 0.6 and gl >= 145 and not Pz.get('smear')
    hh = heat * (1.5 if gl >= 190 else 1.0)
    # the mantle of ash, crumbling at its hem
    fallen = Pz.get('drop', 0) > 0.5
    if not fallen: kit.cloak(f, pal='ash', L=1.9, flow=Pz.get('flow', 0.45), teeth=15, shreds=True, seed=29, drop=4.0)
    if heat >= 0.15:
        cs = []
        for i in range(9):
            t = ((ph / (2 * math.pi)) + i / 9.0) % 1.0
            cs.append((f.neck[0] - 46 - 60 * ((i * 37 % 100) / 100.0) - 26 * t + w * 8, min(-2, f.neck[1] + 70 + 55 * ((i * 53 % 100) / 100.0) + 18 * t - 30 * Pz.get('flow', 0.45)), 1.25 - 0.6 * t))
        cv.add(cv.um(circles=cs), [ASH[3], ASH[5]], line=False, cast=False)
    def seg(a, b, r0, r1, rmp, seam=True, bias=-0.06): return _kp(cv, cv.ulimb(a, b, r0, r1), G, heat, frame=cv.fr(a, _ang(a, b)), bias=bias, seam=seam, rmp=rmp)
    def leg(hp, kn, ft, rmp, near):
        glowball(cv, kn, 6.0, G, heat)
        seg(hp, _l(hp, kn, 0.9), 13.5, 10.4, rmp)
        seg(_l(kn, ft, 0.12), ft, 10.0, 7.6, rmp)
        sa = _ang(kn, ft)
        _kp(cv, cv.um([[rot(q, sa, kn) for q in [(-7, -3), (-3, -12), (4, -16), (10, -8), (11, 3), (0, 6)]]]), G, heat, bias=0.04, rmp=rmp)                  # a peaked knee
        if near: fire(cv, cv.um([[rot((6, -1.0), sa, kn), rot((36, -0.7), sa, kn), rot((36, 0.7), sa, kn), rot((6, 1.0), sa, kn)]]), G, heat)
        fa = 0.0 if (ft[1] > -14 and abs(f.la) < 1.2 and abs(sa - math.pi / 2) < 1.0) else sa - math.pi / 2
        def fq(x, y): return rot((x, y), fa, ft)
        _kp(cv, cv.um([[fq(-8, -6), fq(6, -7), fq(15, -1), fq(27, 3.6), fq(29, 7.6), fq(-9, 7.6), fq(-10, 1)]]), G, heat, bias=-0.02, rmp=rmp, seam=False, round=4)
    def arm(sh, el, g, rmp, near):
        glowball(cv, sh, 6.0, G, heat); seg(sh, _l(sh, el, 0.9), 11.0, 9.0, rmp)
        glowball(cv, el, 5.4, G, heat); seg(_l(el, g, 0.12), g, 9.6, 7.6, rmp)
        fa = _ang(el, g)
        _kp(cv, cv.um([[rot(q, fa, el) for q in [(-6, -2), (-2, -9), (5, -8), (7, 3), (0, 7), (-7, 4)]]]), G, heat, bias=0.04, rmp=rmp, seam=False)          # the couter
        cv.add(cv.um(circles=[(g[0], g[1], 7.2)]), rmp, bias=0.1, **dict(IRONK, round=3))
        fire(cv, cv.um([[rot((-4 + i * 3, -6.6), fa, g), rot((-3 + i * 3, -6.6), fa, g), rot((-3 + i * 3, 6.6), fa, g), rot((-4 + i * 3, 6.6), fa, g)] for i in range(3)]) & cv.um(circles=[(g[0], g[1], 6.0)]), G, heat)
    arm(f.shF, f.elF, f.g2, IF, False)
    _kp(cv, cv.um([chunk((f.shF[0] + 3, f.shF[1] - 3), 13.5, seed=12, n=9)]), G, heat, bias=0.0, rmp=IF, round=7)                                       # the far pauldron
    if cast_hot and Pz.get('lead') is None:                          # the raised hand holds the court's fire
        big = 1.0 if gl < 190 else 1.5; c = (f.g2[0] + 2, f.g2[1] - 13 * big)
        cv.add(cv.um([spline([(c[0] - 8 * big, c[1] + 6), (c[0] - 6 * big, c[1] - 6 * big), (c[0] - w * 3 + 2 * f.sn(1), c[1] - 20 * big), (c[0] + 6 * big, c[1] - 5 * big), (c[0] + 8 * big, c[1] + 6), (c[0], c[1] + 10)], 5)]),
               [G[0], G[1], G[2]], line=False, emissive=True, round=5, bias=0.08, noise=0.22, nscale=2.4)
        burst(cv, c, 24 * big, G, n=10, a0=-math.pi * 1.2, a1=math.pi * 0.2, seed=17, thick=0.07)
    leg(f.hpB, f.knB, f.ftB, IF, False)
    a0, b0 = tor(-13, -4), tor(3, -3)                                # the skirt of mail and cloth behind the legs
    bk = [a0, b0, (b0[0] - 4 - w * 3, min(-2, b0[1] + 26)), (f.hip[0] - 10 - w * 4, min(-1.5, f.hip[1] + 50))] + \
         ragged((f.hip[0] - 10 - w * 4, min(-1.5, f.hip[1] + 50)), (f.hip[0] - 34 - w * 7, min(-1.5, f.hip[1] + 52)), 4, 7, 23, (0.3, -1))[1:] + [(a0[0] - 10 - w * 3, min(-2, a0[1] + 18))]
    cv.add(cv.um([bk]), CHARCLOTH, frame=cv.fr(f.hip, 0), round=6, bias=-0.06, noise=0.1, folds=[(math.radians(8), 0.5, 0.12, ph)])
    leg(f.hpF, f.knF, f.ftF, I, True)
    # faulds, cuirass, gorget
    cv.add(cv.um([spline([tor(-14, -5), tor(15, -5), tor(16, 6), tor(0.5, 11), tor(-15, 6)], 6)]), IF, bias=0.0, **IRONK)
    th = _ang(f.hpF, f.knF); lie = min(1.0, max(0.0, (abs(math.degrees(f.la)) - 40) / 30)); wv = 0.6 * (1 - lie)
    dx, dy = math.cos(th) * (1 - wv), math.sin(th) * (1 - wv) + wv; nn = math.hypot(dx, dy); dx, dy = dx / nn, dy / nn
    def dn(p_, d, side=0.0): return (p_[0] + dx * d - dy * side + w * d * 0.08, min(-1.5, p_[1] + dy * d + dx * side))
    for i, (x0, x1, ln) in enumerate([(-15, -2, 22), (2, 17, 24)]):                                                    # two tassets
        a1, b1 = tor(x0, -4), tor(x1, -3.6)
        for j in (2, 1, 0):
            _kp(cv, cv.um([[dn(a1, ln * j / 3.0 - 1, 0), dn(b1, ln * j / 3.0 - 1, 0), dn(b1, ln * (j + 1) / 3.0, -1.5), dn(_l(a1, b1, 0.5), ln * (j + 1) / 3.0 + 3, 0), dn(a1, ln * (j + 1) / 3.0, 1.5)]]), G, heat,
                bias=-0.08 + 0.03 * j, rmp=I if i else IF, round=4)
    tab = cv.um([[tor(-2.5, -4), tor(6.5, -4), dn(tor(6.5, -4), 44, -1), dn(tor(2, -4), 52, 0), dn(tor(-2.5, -4), 44, 1)]])                                  # a narrow tabard of ash-grey
    cv.add(tab, ASH[:6], round=4, bias=-0.1, noise=0.1, folds=[(0.1, 0.5, 0.08, ph)])
    fire(cv, cv.um([[dn(tor(2, -4), 16, 0), dn(tor(2, -4), 22, -3), dn(tor(2, -4), 28, 0), dn(tor(2, -4), 22, 3)]]) & ndi.binary_erosion(tab, iterations=_it(cv)), G, heat)
    chest = cv.um([spline([tor(-15, -5), tor(-21, -26), tor(-22, -46), tor(-12, -56), tor(10, -56), tor(24, -47), tor(26, -30), tor(19, -15), tor(15, -5), tor(-13, -4)], 7)])
    _kp(cv, chest, G, heat, frame=f.TF, bias=-0.08, seam=False, round=11)
    for j, (yt, yb) in enumerate([(-22, -14), (-14, -5)]):                                                               # the belly lames
        _kp(cv, cv.um([[tor(-23, yt), tor(26, yt + 1), tor(22, yb + 1), tor(0, yb + 3), tor(-20, yb)]]) & chest, G, heat, frame=f.TF, bias=-0.06 + 0.03 * j, cast=False)
    brp = cv.um([spline([tor(-8, -55), tor(10, -55.4), tor(25, -46), tor(27, -31), tor(10, -22), tor(-10, -26)], 6)]) & chest
    _kp(cv, brp, G, heat, frame=f.TF, bias=0.02, cast=False)
    bi = ndi.binary_erosion(brp, iterations=_it(cv, 2))
    fire(cv, (path(cv, [tor(7, -48), tor(7.6, -27)], 0.55) | path(cv, [tor(-2, -40), tor(7.4, -34), tor(17, -39)], 0.5, 0.4)) & bi, G, heat)                 # the breast's seams
    if heat >= 0.6: cv.add(cv.um(circles=[(*tor(7.4, -34), 3.0 + 0.4 * f.sn())]) & bi, [G[1], G[2]], line=False, emissive=True)
    glowball(cv, _l(f.neck, f.hc, 0.3), 5.5, G, heat)
    _kp(cv, cv.um([[tor(-9, -52), tor(-7, -60), tor(9, -60), tor(12, -52), tor(2, -49)]]), G, heat, frame=f.TF, bias=0.0, seam=False)                    # the gorget
    # the helm, and the crown grown out of it
    def crown(at=None, ang=0.0, hot=heat):
        def cq(x, y): return hd(x, y) if at is None else rot((x * f.hs, y * f.hs), ang, at)
        sp = [(-8.6, -14.5, 1.9), (-4.6, -18.5, 2.0), (0.2, -21.5, 2.2), (5.0, -18.0, 2.0), (8.8, -13.5, 1.8)]
        for (x, y, wd) in sp:
            cv.add(cv.um([[cq(x - wd, -6.6), cq(x - wd * 0.4 - (x * 0.06), y), cq(x + wd, -6.6)]]), I, round=2, bias=0.06, noise=0.06)
            fire(cv, cv.um([[cq(x - wd * 0.55, -6.6 + (y + 6.6) * 0.45), cq(x - wd * 0.4 - (x * 0.06), y), cq(x + wd * 0.55, -6.6 + (y + 6.6) * 0.45)]]), G, hot, core=hot > 1.3)
        cv.add(cv.um([[cq(-10.8, -8.8), cq(10.2, -8.0), cq(10.2, -5.2), cq(-10.8, -5.8)]]), I, round=2, bias=0.06, noise=0.06)
        fire(cv, cv.um([[cq(-10, -7.5), cq(9.6, -6.8), cq(9.6, -6.1), cq(-10, -6.8)]]), G, hot)
    helm = cv.um([spline([hd(-9.8, 7), hd(-10.6, -3), hd(-7.6, -9.6), hd(0, -11.6), hd(7.6, -9.4), hd(11.2, -3), hd(12.6, 4.4), hd(8.4, 10.4), hd(0.6, 9.6)], 6)])
    _kp(cv, helm, G, heat, frame=f.HF, bias=0.0, seam=False, round=8)
    hi = ndi.binary_erosion(helm, iterations=_it(cv))
    cv.add(cv.um([[hd(0.6, -4.0), hd(12.4, -2.8), hd(12.4, 0.2), hd(0.6, -0.6)]]) & hi, [I[0]], line=False)                                                  # the sight
    fire(cv, cv.um([[hd(2.6, -3.0), hd(11.2, -2.1), hd(11.2, -0.5), hd(2.6, -1.3)]]) & hi, G, max(heat, 0.0), core=hh > 1.3)
    fire(cv, (path(cv, [hd(6.4, -0.4), hd(6.6, 9.4)], 0.42) | cv.um([[hd(8.2 + i * 1.5, 2.4), hd(8.8 + i * 1.5, 2.4), hd(8.4 + i * 1.5, 7.0), hd(7.8 + i * 1.5, 7.0)] for i in range(3)])) & hi, G, heat)   # the breaths
    if Pz.get('crownoff', 0) > 0.5: crown(at=(104, -9), ang=0.5, hot=0.0)
    else:
        crown(hot=hh)
        if cast_hot:                                                  # the molten crown: it burns
            big = 1.0 if gl < 190 else 1.5
            for (x, o) in [(-5, 0.0), (0.2, 1.3), (5.2, 2.6)]:
                b = hd(x, -15); t = (b[0] - w * 4 + 2.4 * f.sn(o), b[1] - 20 * big - 4 * f.sn(o + 1))
                cv.add(cv.um([spline([(b[0] - 4, b[1] + 3), (b[0] - 3.4, b[1] - 8 * big), t, (b[0] + 3.4, b[1] - 7 * big), (b[0] + 4, b[1] + 3)], 4)]), [G[0], G[1], G[2]], line=False, emissive=True, round=4, bias=0.06, noise=0.22, nscale=2.2)
        motes(cv, hd(0, -22), G, ph, n=4, rise=20, spread=10, seed=6, heat=heat)
    # the far pauldron's edge, the Brand, the near arm under a great pauldron and its collar of ash
    brand_sword(f, G, hh) if Pz.get('drop', 0) < 0.5 else None
    if Pz.get('lead') is not None: cv.add(cv.um(circles=[(*f.g2, 6.6)]), IF, bias=0.1, **dict(IRONK, round=3))
    arm(f.shN, f.elN, f.g1, I, True)
    pa = (_ang(f.shN, f.elN) - math.pi / 2) * 0.5
    def pd(x, y): return rot((x * 1.3, y * 1.3), pa, f.shN)
    for (dyy, sc, b) in [(13.0, 0.74, -0.1), (6.5, 0.88, -0.06)]:
        _kp(cv, cv.um([spline([pd(-14 * sc, dyy - 6), pd(0, dyy - 9), pd(15 * sc, dyy - 6), pd(13.4 * sc, dyy + 2.4), pd(0, dyy + 5.4), pd(-13 * sc, dyy + 2.4)], 5)]), G, heat, frame=cv.fr(f.shN, pa), bias=b, round=5)
    p1 = cv.um([spline([pd(-14, -1), pd(-10, -10.6), pd(1, -14.6), pd(11, -12), pd(18.6, -17.6), pd(15.4, -4), pd(13, 5.4), pd(0, 8), pd(-12.6, 5.4)], 6)])
    _kp(cv, p1, G, heat, frame=cv.fr(f.shN, pa), bias=0.0, round=8, contrast=1.3)
    fire(cv, path(cv, [pd(-6, -9), pd(-1, -3), pd(-5, 3)], 0.55, 0.4) & ndi.binary_erosion(p1, iterations=_it(cv)), G, heat)
    N = f.neck
    ring = spline([(N[0] - 22, N[1] + 6), (N[0] - 16, N[1] - 7), (N[0] - 3, N[1] - 9), (N[0] + 9, N[1] - 5), (N[0] + 15, N[1] + 3), (N[0] + 9, N[1] + 10), (N[0] - 4, N[1] + 12), (N[0] - 17, N[1] + 13)], 5)
    cv.add(cv.um([jag(ring, 4.6, 7)]) & ~helm, ASH, round=5, bias=-0.16, noise=0.24, nscale=2.4, seed=9, frame=cv.fr(N, 0), dither=0.08)
    if fallen:                                                        # the mantle lies over him, the Brand beside him, cold
        hx, hy = f.hip
        dr = cv.um([spline([(hx + 34, hy - 26), (hx - 10, hy - 27), (hx - 60, hy - 16), (hx - 112, hy + 2), (hx - 134, -2)] + ragged((hx - 134, -2), (hx - 30, -2), 5, 5, 31, (0, -1))[1:] + [(hx + 6, hy + 4)], 4)])
        cv.add(dr, ASH, round=8, bias=-0.14, noise=0.12, nscale=5, folds=[(math.radians(80), 0.4, 0.12, 0.5)])
        brand_sword(f, G, 0.0, at=(66, -8), ang=math.radians(181))
    sm = Pz.get('smear')
    if sm:
        arc_smear(cv, f.g1, f.reach, sm[0], sm[1], sm[2], G, wide=0.4)
        if sm[1] > 0: burst(cv, (f.points['tip'][0] - 4, -1), 40, G, n=10, a0=-math.pi * 0.95, a1=-math.pi * 0.05, seed=21)
    elif heat >= 0.6 and f.points['tip'][1] > -8 and Pz.get('drop', 0) < 0.5:
        t = f.points['tip']; burst(cv, (t[0] - 6, -1), 11 + 2 * f.sn(), G, n=5, a0=-math.pi * 0.9, a1=-math.pi * 0.1, seed=int(ph * 3) % 5, thick=0.1)    # where the Brand rests, the ground smokes
    if cast_hot:                                                      # the ash storm: cinders wheel about him
        big = 1.0 if gl < 190 else 1.4; cs = []
        for i in range(int(14 * big)):
            a = i * 2.4 + ph; rr = (58 + (i * 29 % 40)) * big
            cs.append((f.hip[0] + math.cos(a) * rr, min(-3, f.hip[1] - 20 + math.sin(a) * rr * 0.9), 1.3 - 0.05 * (i % 5)))
        cv.add(cv.um(circles=cs), [G[0], G[1]], line=False, emissive=True, cast=False)
    cv.glowc = GOLDC; cv.glowa = gl * (1.0 if heat >= 0.6 else 0.5)
    f.points.update(hand=f.g1, head=f.hc, chest=tor(4, -34), eye=hd(7, -1.8))
    return f

def KP(**kw):
    d = dict(lean=0, head=0, heat=1.0, sway=0.0, wang=40, lead=17, bendN=1, bendF=1, flow=0.45, drop=0, crownoff=0); d.update(kw); return d

KING_POSES = dict(
    guard=KP(hip=(0, -88), lean=4, grip=(16, -93), wang=38, footF=(24, -8), footB=(-28, -8)),
    wind=KP(hip=(-8, -93), lean=-9, head=-6, grip=(-22, -168), wang=-140, lead=18, footF=(20, -8), footB=(-30, -8), heat=1.2, bendN=-1, bendF=-1, flow=0.6),
    swing=KP(hip=(6, -90), lean=14, head=-2, grip=(26, -160), wang=-42, lead=18, footF=(32, -8), footB=(-28, -8), heat=1.2, bendN=-1, bendF=-1, flow=0.75),
    hit=KP(hip=(16, -80), lean=30, head=-6, grip=(54, -86), wang=39, lead=18, footF=(42, -8), footB=(-32, -8), heat=1.4, flow=0.95),
    back=KP(hip=(8, -86), lean=20, head=-2, grip=(42, -90), wang=36, lead=18, footF=(36, -8), footB=(-30, -8), flow=0.7),
    cast=KP(hip=(-4, -93), lean=-5, head=-10, grip=(-18, -100), wang=62, lead=None, off=(44, -196), footF=(20, -8), footB=(-28, -8), heat=1.4, bendF=-1, flow=0.7),
    hurt=KP(hip=(-14, -90), lean=-16, head=12, grip=(-2, -122), wang=-52, lead=17, footF=(14, -8), footB=(-36, -8), heat=0.8, flow=0.3),
    dash=KP(hip=(16, -76), lean=34, head=-16, grip=(12, -84), wang=3, lead=18, footF=(44, -8), footB=(-44, -15), flow=1.05),
    block=KP(hip=(-4, -86), lean=6, head=6, grip=(26, -66), wang=-86, lead=30, footF=(24, -8), footB=(-30, -8), flow=0.4),
    kneel=KP(hip=(-8, -50), lean=22, head=26, grip=(36, -92), wang=83, lead=12, footF=(26, -8), footB=(-44, -8), heat=0.4, flow=0.25),
    down=KP(hip=(-24, -19), lean=84, head=6, grip=(74, -8), wang=0, lead=None, off=(60, -8), footF=(-96, -9), footB=(-106, -9), heat=0.0, flow=1.0, drop=1, crownoff=1, kbF=1, kbB=1),
    smear_swing=(-160, -42, 0.8), smear_hit=(-80, 39, 1.1),
)

ALDREN = dict(stance='custom', glow='glowgold', pal=P(glow='glowgold', ash=ASH), builder=aldren, poses=KING_POSES, bob=0.7,
              canvas=dict(W=620, H=490, ox=270, gy=440, k=1.38),
              portrait=bust_of(aldren, KING_POSES['guard'], (5, -166), 0.52), body_box=dict(top=282, w=150, cx=0, cy=140))

CAST = dict(cinder_smith=CINDER_SMITH, slag_golem=SLAG_GOLEM, bellows_imp=BELLOWS_IMP, anvil_saint=ANVIL_SAINT, huff_and_rook=HUFF_AND_ROOK, aldren=ALDREN)
