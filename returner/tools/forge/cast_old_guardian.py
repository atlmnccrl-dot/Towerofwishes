# The Ancient Guardian, boss of the Drowned Ruins, redrawn in the forge from the author's picture
# (art_source/ref_guardian.png) and the older cut-out sprite (assets/chars/act2/guardian_*.png, guardian_halo.png).
# The design is the old one; only the drawing is new:
#   guardian  (a hunched machine of grey stone plates that walks on its fists like an ape: a domed helm of teal
#              plates with a red cross for an eye, a spine of red-lit vents down its chest, segmented stone
#              forearms and long stone claws, roots and cables hanging off it, moss on its shoulders, and a
#              broken halo of cyan stone blocks over its head)
# Everything faces right, like the heroes (the game mirrors enemies).
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances

def P(**kw): return kw

class _Pts:
    def __init__(s): s.points = {}

def _l(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])
def _d(a, b): return math.hypot(b[0] - a[0], b[1] - a[1])
def _fl(p, y=-1.2): return (p[0], min(p[1], y))
def _dimmed(Pz): return Pz.get('dim', 0) > 0.5
def _gather(Pz):
    """how far a cast has gathered: 0 (not casting) to 1 (the last, brightest frame)"""
    return 0.0 if not Pz.get('gather') else max(0.2, min(1.0, (Pz.get('glow', 200) - 130) / 105.0))

def path(cv, pts, r0, r1=None):
    """a line through pts, r0 thick at its start and r1 at its end (cracks, seams, cables)"""
    r1 = r0 if r1 is None else r1; out = np.zeros((cv.H, cv.W), bool); n = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        out |= cv.ulimb(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    return out

def mote(cv, c, r, GL):
    if c[1] < -1 and r > 0.45: cv.add(cv.um(circles=[(c[0], c[1], r)]), GL, line=False, emissive=True, cast=False, noise=0)

def _hot(GL): return [tuple(int(c * 0.55) for c in GL[0])] + list(GL) + [(255, 255, 255)]

def arc(cv, o, r, a0, a1, k, GL, depth=0.36):
    """the trail of a strike: an arc about o, thin where it began"""
    a0, a1 = math.radians(a0), math.radians(a1); n = 20; outer, inner = [], []
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t; th = (0.04 + 0.6 * t ** 2.2) * k
        outer.append((o[0] + math.cos(a) * r, o[1] + math.sin(a) * r)); inner.append((o[0] + math.cos(a) * (r - r * depth * th), o[1] + math.sin(a) * (r - r * depth * th)))
    outer = [_fl(q, -1.0) for q in outer]; inner = [_fl(q, -1.0) for q in inner]
    cv.add(cv.um([outer + inner[::-1]]), _hot(GL), line=False, emissive=True, round=7, bias=0.12, noise=0.16, nscale=6, frame=cv.fr(o, 0), dither=0.2, cast=False)

# ---- colours ------------------------------------------------------------------------------------------
G_STONE = ramp('#1e1a24', '#302a38', '#463e4e', '#5e5564', '#7a6f7a', '#988b90', '#b8aca8', '#d6ccc2')      # weathered grey-mauve stone
G_STONE_FAR = dark(G_STONE, 8, 0.7)
G_IRON = ramp('#08090f', '#10121a', '#191c26', '#242a36', '#323a48', '#46505e')                              # the dark machine under the plates
G_IRON_FAR = dark(G_IRON, 6, 0.75)
G_TEAL = ramp('#08262c', '#0e3a40', '#155656', '#1f7470', '#30948c', '#52b4a8', '#88d6c8', '#c4f2e6')        # the helm's teal plates
G_HALO = ramp('#0e3a3c', '#17605c', '#24887e', '#3aaa9c', '#62cabb', '#9ae6d8')                              # the halo's stone
G_MOSS = ramp('#121c0e', '#1f3016', '#30481e', '#466226', '#607c2e', '#82983a')
G_ROOT = ramp('#0c0a10', '#17131a', '#231d26', '#312834', '#433844')
G_VOID = [(10, 8, 14)]
EYE = ramp('#ff1e34', '#ff6a72', '#ffd8d8')                                                                  # the red cross and the vents
EYE_DIM = [(70, 22, 30)]
CYAN = ramp('#40e0d0', '#9af6ea', '#eafffb')                                                                 # rune light, the halo's seams, the smear
GLC = (94, 232, 220)
GS = 1.2                       # the giant's scale (drawn larger, every part with it)

def _bricks(u, v):
    row = np.floor(v / 11.0)
    return -0.2 * ((((u + row * 8.0) % 17) < 1.1) | ((v % 11.0) < 1.1))
def _bands(u, v): return -0.24 * ((u % 8.6) < 1.5) + 0.06 * ((u % 8.6) > 7.2)

# =====================================================================================
# parts
# =====================================================================================
def halo(cv, c, r, ph, h, lit, g):
    """the broken halo: blocks of teal stone on an arc over the head, gaps where blocks have fallen"""
    if h <= 0.05: return
    r1 = r * (1 + 0.08 * g); r0 = r1 - 6.2 * (0.8 + 0.2 * h)
    spin = 0.05 * math.sin(ph * 0.5)
    # (start, end) in degrees, -90 is straight up; the gaps are where the old halo is broken
    segs = [(-196, -184), (-180, -168), (-162, -146), (-140, -126), (-121, -104), (-99, -80), (-76, -62), (-57, -44), (-39, -29), (-25, -12), (-7, 4)]
    blocks, seams = [], []
    for i, (a0, a1) in enumerate(segs):
        if h < 0.7 and i % 3 == 1: continue                                    # cracked: some blocks gone dark and fallen out
        a0 = math.radians(a0) + spin; a1 = math.radians(a1) + spin
        rr0 = r0 + (1.2 if i % 2 else 0); rr1 = r1 + (1.4 if i % 4 == 0 else 0)
        q = [(c[0] + math.cos(a0 + (a1 - a0) * t) * rr1, c[1] + math.sin(a0 + (a1 - a0) * t) * rr1) for t in np.linspace(0, 1, 5)]
        q += [(c[0] + math.cos(a1 - (a1 - a0) * t) * rr0, c[1] + math.sin(a1 - (a1 - a0) * t) * rr0) for t in np.linspace(0, 1, 5)]
        blocks.append(q)
        am = (a0 + a1) / 2; rm = (rr0 + rr1) / 2
        seams.append([(c[0] + math.cos(a0 + 0.04) * rm, c[1] + math.sin(a0 + 0.04) * rm), (c[0] + math.cos(am) * (rm + 0.4), c[1] + math.sin(am) * (rm + 0.4)),
                      (c[0] + math.cos(a1 - 0.04) * rm, c[1] + math.sin(a1 - 0.04) * rm)])
    m = cv.um(blocks)
    cv.add(m, G_HALO if h > 0.7 else dark(G_HALO, 6, 0.7), round=3, contrast=1.1, bias=0.02, noise=0.1, nscale=2.5, linec=(8, 30, 34))
    if lit:
        sm = np.zeros((cv.H, cv.W), bool)
        for s in seams: sm |= path(cv, s, 0.55 + 0.5 * g)
        cv.add(sm & m, CYAN, line=False, emissive=True, noise=0, bias=0.1 + 0.2 * g)

def cable(cv, a, drop, drift, ph, i, wd, pal):
    """a root or cable hanging from a, swaying"""
    t = _fl((a[0] + drift + 2.0 * math.sin(ph + i * 1.3), a[1] + drop), -1.4)
    m1 = (a[0] + (t[0] - a[0]) * 0.35 + 1.4 * math.sin(ph + i), a[1] + (t[1] - a[1]) * 0.45)
    m2 = (a[0] + (t[0] - a[0]) * 0.75 - 1.6 * math.sin(ph + i * 0.7), a[1] + (t[1] - a[1]) * 0.8)
    rb = ribbon([a, m1, m2, t], [wd, wd * 0.9, wd * 0.7, wd * 0.3], 6)
    cv.add(cv.um([rb]), pal, round=2, bias=0.0, noise=0.06, cast=False)

def moss(cv, c, w, h, seed, drips=3, drop=8):
    rs = np.random.RandomState(seed)
    o = spline([(c[0] - w, c[1] + h * 0.3), (c[0] - w * 0.6, c[1] - h * 0.7), (c[0], c[1] - h), (c[0] + w * 0.7, c[1] - h * 0.6), (c[0] + w, c[1] + h * 0.2),
                (c[0] + w * 0.3, c[1] + h * 0.6), (c[0] - w * 0.4, c[1] + h * 0.6)], 4)
    m = cv.um([jag(o, 2.2, seed)])
    for j in range(drips):
        x = c[0] - w * 0.7 + rs.rand() * w * 1.4; ln = drop * (0.5 + rs.rand())
        m |= cv.um([ribbon([(x, c[1]), (x + 0.6, c[1] + ln * 0.6), (x + 0.2, c[1] + ln)], [0.9, 0.6, 0.2])])
    cv.add(m, G_MOSS, round=3, bias=0.04, noise=0.3, nscale=1.6, seed=seed, dither=0.12, linec=(14, 22, 10))

def claw(cv, wrist, ang, curl, spread, C, CI, planted, fist=0.0, dim=False, sz=1.3):
    """a stone hand: a knuckled palm and four long segmented fingers (and a thumb on the far side).
    ang: where the palm points (degrees, 90 = straight down); curl: how far each joint bends; planted: tips on the floor"""
    a = math.radians(ang); pts = {}
    def h(x, y): return rot((x * sz, y * sz), a, wrist)
    ln = 12 * (1 - 0.25 * fist)
    palm = cv.um([spline([h(-2, -8), h(ln * 0.6, -9.5), h(ln + 1, -7), h(ln + 2, 6), h(ln * 0.5, 8.5), h(-2, 7)], 4)])
    fingers = []
    offs = [-7.2, -2.6, 2.0, 6.4]
    for i, oy in enumerate(offs):
        b = h(ln, oy); fa = a + math.radians(spread * (i - 1.5) * 0.25)
        L1, L2 = ((9.5, 9.0) if fist < 0.5 else (6.5, 5.5)); L1 *= sz; L2 *= sz
        c1 = curl * (1 + 0.15 * i) + (1.4 if fist > 0.5 else 0)
        j = (b[0] + math.cos(fa) * L1, b[1] + math.sin(fa) * L1)
        fa2 = fa + c1 * 0.5
        t = (j[0] + math.cos(fa2) * L2, j[1] + math.sin(fa2) * L2)
        if planted:
            j = _fl(j, -2.6); t = _fl(t, -0.8)
        fingers.append((b, j, t))
    # the far fingers first (they sit behind)
    for i, (b, j, t) in enumerate(fingers):
        r = (2.9 - 0.15 * i) * sz
        m1 = cv.ulimb(b, j, r, r * 0.92); m2 = cv.ulimb(j, t, r * 0.86, r * 0.42)
        cv.add(m1, C, round=2, contrast=1.15, bias=0.0, noise=0.05, frame=cv.fr(b, _ang(b, j)))
        cv.add(m2, C, round=2, contrast=1.15, bias=0.06, noise=0.05, frame=cv.fr(j, _ang(j, t)))
        cv.add(cv.um(circles=[(j[0], j[1], r * 0.5)]) & (m1 | m2), [C[1]], line=False, cast=False)
    cv.add(palm, C, round=4, contrast=1.1, bias=-0.04, noise=0.08, frame=cv.fr(wrist, a), tex=_bricks)
    for i in range(4):                                                                    # the knuckle studs
        k_ = h(ln - 1.5, offs[i]); cv.add(cv.um(circles=[(k_[0], k_[1], 2.0 * sz)]), C, round=2, bias=0.1, noise=0)
    pts['tip'] = fingers[1][2]; pts['mid'] = h(ln * 0.6, 0)
    return pts

def forearm(cv, el, wr, r0, r1, C, CI, lit, ph, seed):
    """a stone gauntlet: banded cylinder plates over the dark machine, runes in its cracks"""
    fa = _ang(el, wr); L = _d(el, wr)
    cv.add(cv.ulimb(el, wr, r0 * 0.7, r1 * 0.7), CI, round=3, bias=-0.1, noise=0.04)
    def q(x, y): return rot((x, y), fa, el)
    plates = []
    n = 4
    for i in range(n):
        x0 = L * (0.06 + i / n * 0.92); x1 = L * (0.06 + (i + 1) / n * 0.92) - 1.4
        rr0 = r0 + (r1 - r0) * i / n + 1.0; rr1 = r0 + (r1 - r0) * (i + 1) / n + 1.6
        plates.append([q(x0, -rr0), q(x1, -rr1), q(x1 + 1.2, 0), q(x1, rr1 * 0.9), q(x0, rr0 * 0.9), q(x0 - 1.0, 0)])
    m = cv.um(plates)
    cv.add(m, C, round=6, contrast=1.1, bias=-0.02, noise=0.12, nscale=3, seed=seed, frame=cv.fr(el, fa), tex=_bands)
    if lit:
        rs = np.random.RandomState(seed); rn = np.zeros((cv.H, cv.W), bool)
        for i in range(3):
            x = L * (0.2 + 0.25 * i) + rs.rand() * 3; y = (rs.rand() - 0.5) * r0
            rn |= path(cv, [q(x, y - 3), q(x + 2.2, y - 0.5), q(x + 0.6, y + 2.5), q(x + 3.4, y + 4)], 0.5)
        cv.add(rn & ndi.binary_erosion(m, iterations=1), CYAN[:2], line=False, emissive=True, noise=0)
    return m

def pauldron(cv, s, ang, w, C, lit, seed, far=False):
    """the great shoulder plate: a curved shell of stone, layered, its lower edge cut in teeth"""
    def q(x, y): return rot((x, y), ang, s)
    shells = []
    for j, (sx, sy, k) in enumerate([(0, 0, 1.0), (-2, 6, 0.86)]):
        shells.append(cv.um([spline([q(sx - w * k, sy + 6), q(sx - w * 0.85 * k, sy - 8 * k), q(sx - w * 0.2 * k, sy - 15 * k), q(sx + w * 0.55 * k, sy - 13 * k),
                                     q(sx + w * k, sy - 4 * k), q(sx + w * 0.9 * k, sy + 6), q(sx + w * 0.3 * k, sy + 4), q(sx - w * 0.4 * k, sy + 7.5)], 5)]))
    for m in shells[::-1]:
        cv.add(m, C, round=7, contrast=1.15, bias=0.04, noise=0.12, nscale=3, seed=seed, frame=cv.fr(s, ang), tex=_bricks)
    if lit and not far:
        cv.add(path(cv, [q(-w * 0.6, -6), q(-w * 0.1, -10.5), q(w * 0.5, -9), q(w * 0.8, -3)], 0.5) & ndi.binary_erosion(shells[0], iterations=1),
               CYAN[:2], line=False, emissive=True, noise=0)
    return shells[0]

# =====================================================================================
# the Guardian
# =====================================================================================
def guardian_fig(cv, spec, Pz, ph=0.0):
    """pose keys: hip (the pelvis), lean (degrees, + pitches the trunk forward), head (degrees, + nods down),
    grip / off (the near and far hand), hn / hf (their palm angles, 90 = down), cn / cf (finger curl), fist (the near hand closed),
    halo (0..1), gather, dim, smear, sway"""
    o = _Pts(); dim = _dimmed(Pz); g = _gather(Pz); lit = not dim; w = Pz.get('sway', 0.0); bust = Pz.get('bust')
    cv.ps = getattr(cv, 'ps', 1.0) * (1.0 if bust else 1.2 * GS)
    if not bust: cv.frame(cv.ox, cv.gy, cv.k * GS)
    H = Pz['hip']; la = math.radians(Pz.get('lean', 0)); sn = lambda q=0.0: math.sin(ph + q)
    def t(x, y): return (H[0] + rot((x, y), la)[0], H[1] + rot((x, y), la)[1])
    TF = cv.fr(H, la)
    eye_hot = 0.5 + 0.5 * max(0.0, min(1.0, (Pz.get('glow', 115) - 90) / 80.0))
    # where the head sits: low and forward, between the shoulders
    ha = la + math.radians(Pz.get('head', 0))
    hc = t(68, -72); HS = 1.22
    def hd(x, y): return (hc[0] + rot((x * HS, y * HS), ha)[0], hc[1] + rot((x * HS, y * HS), ha)[1])
    shN, shF = t(46, -56), t(26, -62)
    UA, FA = 50, 66

    # ---- the halo (behind it all)
    if not bust or True:
        halo(cv, hd(-8, 4), 56, ph, 0.0 if dim else Pz.get('halo', 1.0), lit, g)

    # ---- arms: solve both
    def arm(sh, target, bend):
        d = _d(sh, target); mx = UA + FA - 0.5
        if d > mx: target = _l(sh, target, mx / d)
        el = ik(sh, target, UA, FA, bend)
        return _fl(el, -6), target
    hN = _fl(Pz['grip'], -2.0); hF = _fl(Pz['off'], -2.0)
    if bust: hN = (hc[0] + 30, hc[1] + 70); hF = (hc[0] + 10, hc[1] + 70)
    elN, hN = arm(shN, hN, Pz.get('bendN', -1)); elF, hF = arm(shF, hF, Pz.get('bendF', -1))

    # ---- the far side: cables, leg, arm and claw
    for i, (x, y, dr, df) in enumerate([(-24, -40, 46, -6), (-14, -20, 30, -3), (2, -6, 20, -2)]):
        cable(cv, t(x, y), dr, df - w * 4, ph, i, 1.6, dark(G_ROOT, 5, 0.8))
    knF = t(-8, 16); ftF = (H[0] - 2, -3)
    cv.add(cv.ulimb(t(-6, 2), knF, 12, 10), G_IRON_FAR, round=4, noise=0.06)
    cv.add(cv.ulimb(knF, ftF, 10, 8), G_IRON_FAR, round=4, noise=0.06)
    cv.add(cv.um([spline([(ftF[0] - 9, -1), (ftF[0] - 7, -9), (ftF[0] + 9, -10), (ftF[0] + 13, -1)], 4)]), G_STONE_FAR, round=3, noise=0.08, tex=_bricks)
    cv.add(cv.ulimb(shF, elF, 10, 9), G_IRON_FAR, round=4, noise=0.05)
    forearm(cv, _l(shF, elF, 0.25), _l(shF, elF, 1.05), 9, 10, G_STONE_FAR, G_IRON_FAR, False, ph, 16)
    forearm(cv, elF, hF, 13, 15, G_STONE_FAR, G_IRON_FAR, False, ph, 4)
    claw(cv, hF, Pz.get('hf', 82), Pz.get('cf', 0.5), 30, G_STONE_FAR, [G_IRON_FAR[0]], hF[1] > -30, dim=dim)
    pauldron(cv, shF, la - 0.35, 18, G_STONE_FAR, lit, 6, far=True)

    # ---- the near leg (short, crouched, mostly hidden)
    knN = t(8, 16); ftN = (H[0] + 14, -3)
    cv.add(cv.ulimb(t(6, 2), knN, 13, 11), G_IRON, round=4, noise=0.06)
    cv.add(cv.ulimb(knN, ftN, 11, 9), G_IRON, round=4, noise=0.06)
    cv.add(cv.um([[t(-2, -2), t(18, -4), (knN[0] + 8, knN[1] - 4), (knN[0] - 6, knN[1] + 2)]]), G_STONE, round=4, noise=0.1, tex=_bricks)      # the thigh plate
    cv.add(cv.um([spline([(ftN[0] - 10, -1), (ftN[0] - 8, -10), (ftN[0] + 10, -11), (ftN[0] + 15, -1)], 4)]), G_STONE, round=3, noise=0.08, tex=_bricks)

    # ---- the trunk: a dark frame, the back's great plates over it
    core = cv.um([spline([t(-12, 8), t(-24, -14), t(-22, -40), t(-6, -58), t(20, -70), t(44, -66), t(60, -50), t(58, -28), t(44, -10), t(22, 8)], 6)])
    cv.add(core, G_IRON, round=8, bias=-0.06, noise=0.06, frame=TF)
    ribs = np.zeros((cv.H, cv.W), bool)
    for j in range(5):                                                                     # the open chest: ribs of dark iron round the vents
        y = -56 + j * 8
        ribs |= path(cv, [t(34, y - 1), t(46 - j * 1.2, y + 1), t(56 - j * 2.2, y + 5)], 1.8, 1.2)
    cv.add(ribs & core, G_IRON[1:], round=2, bias=0.1, noise=0.02, cast=False)
    back = cv.um([spline([t(-16, 6), t(-28, -16), t(-28, -40), t(-14, -60), t(8, -74), t(32, -78), t(48, -68), t(40, -56), t(24, -52), t(14, -34), t(6, -14), t(-4, 4)], 6)])
    cv.add(back, G_STONE, round=10, contrast=1.05, bias=0.02, noise=0.12, nscale=3.5, seed=2, frame=TF, tex=_bricks)
    # the plate seams of the back (it is built of courses, like a wall)
    seams = np.zeros((cv.H, cv.W), bool)
    for pts in ([(-27, -28), (-12, -34), (4, -32), (13, -28)], [(-20, -50), (-2, -58), (18, -60), (36, -60)], [(2, -70), (18, -74), (38, -72)], [(-25, -10), (-8, -16), (5, -14)]):
        seams |= path(cv, [t(*p) for p in pts], 0.8)
    cv.add(seams & back, [G_STONE[1]], line=False, cast=False)
    if lit:
        rn = path(cv, [t(-18, -42), t(-10, -46), t(-4, -40), t(4, -44)], 0.55) | path(cv, [t(14, -66), t(22, -70), t(28, -64)], 0.55) | path(cv, [t(-22, -22), t(-14, -26)], 0.5)
        cv.add(rn & ndi.binary_erosion(back, iterations=1), CYAN[:2], line=False, emissive=True, noise=0)
    pelvis = cv.um([spline([t(-16, 6), t(-12, -10), t(10, -12), t(26, -4), t(22, 10), t(2, 14)], 5)])
    cv.add(pelvis, G_STONE, round=5, bias=-0.06, noise=0.1, frame=TF, tex=_bricks)
    moss(cv, t(14, -76), 16, 4, 3, drips=4, drop=12)
    moss(cv, t(-26, -30), 6, 3.5, 8, drips=2, drop=10)

    # ---- the spine of vents down its chest
    vents = []
    for j in range(7):
        y = -52 + j * 6.2; x = 50 - j * 1.4
        vents.append([t(x - 5, y), t(x + 5, y - 0.6), t(x + 5, y + 2.6), t(x - 5, y + 3.0)])
    vm = cv.um(vents) & core
    if lit:
        hot = min(1.0, 0.45 + 0.35 * eye_hot + 0.5 * g + (0.3 if Pz.get('smear') else 0))
        cv.add(vm, EYE if hot > 0.7 else EYE[:2], line=False, emissive=True, noise=0, bias=-0.2 + 0.3 * hot)
    else: cv.add(vm, EYE_DIM, line=False)

    # ---- the head: a dome of teal plates, a dark face, the red cross
    dome = cv.um([spline([hd(-19, 4), hd(-20, -8), hd(-13, -19), hd(0, -23), hd(12, -20), hd(20, -10), hd(22, 3), hd(18, 13), hd(7, 17), hd(-7, 16), hd(-16, 12)], 6)])
    cv.add(cv.um([spline([hd(-14, 6), hd(14, 4), hd(18, 18), hd(4, 24), hd(-10, 20)], 4)]), G_IRON, round=4, noise=0.04)                 # the jaw-frame under it
    cv.add(dome, G_TEAL, round=9, contrast=1.1, bias=0.04, noise=0.1, nscale=3, seed=5, frame=cv.fr(hc, ha))
    pl = np.zeros((cv.H, cv.W), bool)
    for x0 in (-11, -3, 5):                                                                 # the plates of the dome, like the segments of a shell
        pl |= path(cv, [hd(x0 - 4, -21), hd(x0 + 1, -10), hd(x0 + 3, 2), hd(x0 + 2, 14)], 0.75)
    pl |= path(cv, [hd(-19, -2), hd(-6, -6), hd(8, -6), hd(21, -4)], 0.7)
    cv.add(pl & dome, [G_TEAL[1]], line=False, cast=False)
    if lit:
        glint = path(cv, [hd(-8, -19), hd(-4, -13)], 0.45) | path(cv, [hd(2, -21), hd(5, -16)], 0.45) | path(cv, [hd(-17, -6), hd(-13, -9)], 0.45)
        cv.add(glint & dome, CYAN[:2], line=False, emissive=True, noise=0)
    face = cv.um([spline([hd(6, -10), hd(18, -10), hd(22, -2), hd(21, 8), hd(16, 14), hd(8, 14), hd(5, 4)], 5)]) & ndi.binary_dilation(dome, iterations=1)
    cv.add(face, G_IRON[:4], round=4, bias=-0.2, noise=0.04)
    cv.add(path(cv, [hd(5, -10), hd(20, -9)], 1.3) & dome, G_TEAL[2:6], round=2, bias=0.1, noise=0, cast=False)                               # the brow plate
    cross = path(cv, [hd(14.5, -21), hd(15, -8), hd(15, 12)], 0.85 * (1 + 0.6 * g)) | path(cv, [hd(9, -0.5), hd(21.5, -0.5)], 0.85 * (1 + 0.6 * g))
    cross &= ndi.binary_dilation(dome | face, iterations=1)
    if lit: cv.add(cross, EYE, line=False, emissive=True, noise=0, bias=-0.25 + 0.4 * eye_hot + 0.3 * g)
    else: cv.add(cross, EYE_DIM, line=False)
    eye = hd(15, -0.5)

    # ---- the near arm
    cv.add(cv.ulimb(shN, elN, 11, 10), G_IRON, round=4, bias=-0.02, noise=0.05)
    forearm(cv, _l(shN, elN, 0.25), _l(shN, elN, 1.05), 10, 11, G_STONE, G_IRON, False, ph, 15)
    for i, (x, dr) in enumerate([(0.35, 26), (0.7, 18)]):
        cable(cv, _l(shN, elN, x), dr, -3 - w * 4, ph, 10 + i, 1.4, G_ROOT)
    fm = forearm(cv, elN, hN, 14, 17, G_STONE, G_IRON, lit, ph, 9)
    fist = Pz.get('fist', 0.0)
    cp = claw(cv, hN, Pz.get('hn', 82), Pz.get('cn', 0.5), 30, G_STONE, [G_IRON[0]], hN[1] > -30, fist=fist, dim=dim)
    moss(cv, _l(elN, hN, 0.25), 7, 4, 11, drips=3, drop=9)
    for i, (x, dr) in enumerate([(0.15, 34), (0.5, 22)]):                                   # roots trailing off the gauntlet
        cable(cv, _l(elN, hN, x), dr * (0.6 if hN[1] < -40 else 1.0), -4 - w * 4, ph, 20 + i, 1.5, G_ROOT)
    pd = pauldron(cv, shN, la - 0.25, 22, G_STONE, lit, 7)
    moss(cv, (shN[0] - 4, shN[1] - 14), 13, 3.5, 13, drips=4, drop=14)
    for i, (x, y, dr) in enumerate([(14, -40, 30), (24, -22, 22), (6, -6, 16)]):          # roots off the chest and belly
        cable(cv, t(x, y), dr, -2 - w * 5, ph, 30 + i, 1.7, G_ROOT)

    # ---- light: the strike's trail, the gathering
    tip = cp['tip']
    if lit:
        sm = Pz.get('smear')
        if sm:
            r = _d(shN, hN) + 8
            arc(cv, shN, r, sm[0], sm[1], sm[2], CYAN)
        if g > 0:
            c = hd(34, -2)
            cv.add(cv.um(circles=[(c[0], c[1], 2.4 + 6.4 * g)]), EYE, line=False, emissive=True, round=4, bias=0.1, noise=0, cast=False)
            cv.add(cv.um(circles=[(c[0], c[1], 1.0 + 2.8 * g)]), [(255, 255, 255)], line=False, emissive=True, cast=False)
            if g > 0.8:
                cv.add(cv.um([[(c[0] - 15, c[1]), (c[0], c[1] - 1.8), (c[0] + 15, c[1]), (c[0], c[1] + 1.8)], [(c[0], c[1] - 15), (c[0] + 1.8, c[1]), (c[0], c[1] + 15), (c[0] - 1.8, c[1])]]),
                       EYE, line=False, emissive=True, cast=False)
            hcen = hd(-4, -2)
            for i in range(int(4 + 12 * g)):                                                # the halo's light drawn in to the eye
                a = i * 0.77 + ph; rr = (52 - 20 * g) * (0.7 + 0.3 * math.sin(i * 2.1))
                mote(cv, (hcen[0] + math.cos(a) * rr, hcen[1] + math.sin(a) * rr * 0.8), 1.3 if i % 2 else 0.8, CYAN if i % 3 else EYE)
            tip = c
    else:
        for p in cv.parts:
            if not p.get('emissive'): p['ramp'] = dark(p['ramp'], len(p['ramp']), 0.72)
        if not bust:                                                                        # its halo, fallen: blocks on the floor
            rs = np.random.RandomState(3)
            for i in range(5):
                x = H[0] - 40 + i * 24 + rs.rand() * 8; ww = 6 + rs.rand() * 4; a = (rs.rand() - 0.5) * 0.8
                q = [rot(p_, a, (x, -3.4)) for p_ in [(-ww, -3), (ww, -3.6), (ww, 3), (-ww, 3)]]
                q = [_fl(p_, -0.4) for p_ in q]
                cv.add(cv.um([q]), dark(G_HALO, 6, 0.6), round=2, noise=0.1)
    cv.glowc = GLC; cv.glowa = 0 if dim else Pz.get('glow', 115)
    o.points.update(head=hc, chest=t(30, -40), eye=eye, tip=tip, hand=hN)
    if not bust: o.points = {k_: (v[0] * GS, v[1] * GS) for k_, v in o.points.items()}
    return o

def guardian_portrait(spec, k, W, H):
    kk = 1.75; cv = Cv(W, H); cv.ps = kk / 1.38
    Pz = dict(GUARDIAN_POSES['guard'], glow=140, bust=1)
    hc = (Pz['hip'][0] + 68, Pz['hip'][1] - 72)
    cv.frame(W * 0.42 - hc[0] * kk, H * 0.5 - hc[1] * kk, kk)
    f = guardian_fig(cv, spec, Pz, 0.9)
    return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points['eye'])

def GP(**kw):
    d = dict(hip=(-22, -48), lean=0, head=0, grip=(90, -20), off=(62, -20), hn=55, hf=55, cn=1.0, cf=1.0, fist=0.0, sway=0.0)
    d.update(kw); return d

GUARDIAN_POSES = dict(
    guard=GP(),
    wind=GP(hip=(-34, -58), lean=-24, head=-12, grip=(-12, -160), hn=-60, cn=1.0, fist=1.0, sway=0.8),                     # rears back, the near fist raised over its head
    swing=GP(hip=(-20, -54), lean=2, head=-2, grip=(88, -138), hn=-10, cn=1.0, fist=1.0, sway=-0.4),
    hit=GP(hip=(-6, -42), lean=22, head=8, grip=(118, -12), hn=60, cn=1.0, fist=1.0, off=(62, -20), sway=-1.1),             # the fist hammers the floor
    back=GP(hip=(-12, -46), lean=12, head=4, grip=(110, -26), hn=40, cn=1.0, fist=1.0, sway=-0.3),
    cast=GP(hip=(-28, -58), lean=-14, head=-10, gather=1, grip=(78, -20), sway=0.4),                                          # rises; light gathers in the cross
    hurt=GP(hip=(-38, -50), lean=-22, head=-18, grip=(62, -34), hn=40, cn=0.9, off=(40, -20), sway=1.2, halo=0.6),
    dash=GP(hip=(2, -40), lean=24, head=6, grip=(140, -34), hn=10, cn=0.2, off=(78, -20), sway=-1.4),                        # lunges, the claw open
    block=GP(hip=(-28, -54), lean=-10, head=10, grip=(82, -150), hn=-80, cn=1.0, fist=1.0, bendN=-1, sway=0.1),             # the near gauntlet up before its face
    kneel=GP(hip=(-24, -30), lean=20, head=26, grip=(60, -18), off=(36, -18), hn=70, cn=0.6, cf=0.6, sway=0.2, halo=0.5),     # sags to the floor, the halo cracked
    down=GP(hip=(-34, -20), lean=60, head=20, grip=(84, -2), off=(16, -2), hn=110, hf=120, cn=-0.2, cf=-0.2, dim=1, halo=0.0),
    smear_swing=(-130, -30, 0.8), smear_hit=(-70, 40, 1.1))

GUARDIAN = dict(stance='custom', poses=GUARDIAN_POSES, builder=guardian_fig, glow='cyan', glowhex='#5ee8dc', pal=P(glow='cyan'), bob=1.2,
    portrait=guardian_portrait, canvas=dict(W=820, H=480, ox=360, gy=430, k=1.38), body_box=dict(top=232, w=190, cx=40, cy=118),
    render=dict(rimc=(150, 236, 222)), bg=((26, 64, 70), (10, 22, 30)), edge=(94, 232, 220))

CAST = dict(guardian=GUARDIAN)
