# Loose props, drawn from scratch in the forge (no pixels taken from any picture): the swords the bosses and
# heroes carry as separate sprites, halos, the Moon-Throne, the Archivist's book and the rubble that falls in fights.
#   python3 tools/forge/props.py            writes every prop over its file in assets/chars
#   python3 tools/forge/props.py sheet.png  ... and a contact sheet (x2) to look them over
# Each file keeps the size, orientation and anchor the game expects (assets/chars/*rigs.json: a weapon's grip and
# tip; the throne stands on its bottom edge). The swords are the very parts the forge characters hold
# (cast_old_varric.skybreaker, cast_old_throne.w_unsword, cast_old_archive.w_quill, kit.w_sword), laid along the rig's
# grip-to-tip line.
import math, os, sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from forge import *
import kit
from kit import R, GLOWC, dark, w_sword
import cast_old_varric as OV
import cast_old_archive as OA
import cast_old_throne as OT

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CH = os.path.join(ROOT, 'assets', 'chars')
LIGHT_TL = dict(L=(-0.55, -0.7, 0.55), rimdir=(-0.7, -0.7))          # props lit from the upper left (the rubble)

# =====================================================================================
# a weapon on its own: the kit's weapon parts need only the frame of the hand
# =====================================================================================
class Lone:
    """a stand-in for kit.Fig that carries only the weapon's frame: the hand at unit (0, 0), the blade along `wa`"""
    def __init__(s, cv, pal, wa, P=None, ph=0.6):
        s.cv, s.spec, s.P, s.ph, s.w = cv, dict(pal=pal), dict(P or {}), ph, 0.0
        s.wa = wa; s.u = (math.cos(wa), math.sin(wa)); s.g1 = (0.0, 0.0); s.WF = cv.fr(s.g1, wa)
        s.points = {}; s.reach = 0
    def wp(s, x, y=0): return (s.g1[0] + s.u[0] * x - s.u[1] * y, s.g1[1] + s.u[1] * x + s.u[0] * y)
    def pal(s, name, far=False):
        r = s.spec['pal'][name]; r = R[r] if isinstance(r, str) else r
        return dark(r) if far else r
    def sn(s, o=0.0): return math.sin(s.ph + o)

def lone_weapon(draw, W, H, grip, tip, tipu, pal, at=0.0, glow='glowgold', P=None, ps=None, after=None, rkw=None):
    """draw(f) lays a weapon whose hand is wp(0) and whose point is wp(tipu); the rig's grip pixel is wp(at)"""
    wa = math.atan2(tip[1] - grip[1], tip[0] - grip[0]); d = math.hypot(tip[0] - grip[0], tip[1] - grip[1])
    k = d / (tipu - at)
    cv = Cv(W, H); cv.frame(grip[0] - math.cos(wa) * at * k, grip[1] - math.sin(wa) * at * k, k)
    cv.ps = ps if ps is not None else k / 1.38
    cv.glowc = GLOWC[glow] if isinstance(glow, str) else glow; cv.glowa = 150
    f = Lone(cv, pal, wa, P); draw(f)
    if after: after(f)
    return render(cv, scale=1, **(rkw or {}))

V_GRIP, V_TIP = (206, 45), (1, 175)                                   # rigs.json: varric, archivist, unreturned
SKY_L = 86

def skybreaker_img(sc=1.0, p2=False):
    sp = OV.VARRIC_P2 if p2 else OV.VARRIC
    W, H = int(round(212 * sc)), int(round(178 * sc))
    def pale(f):                                                      # lifted a step: the prop is seen alone, the blade reads pale
        for p in f.cv.parts:
            if p.get('frame') is f.WF and p['ramp'] is f.pal('blade'): p['bias'] = 0.2
    return lone_weapon(lambda f: OV.skybreaker(f, L=SKY_L, p2=p2), W, H, (V_GRIP[0] * sc, V_GRIP[1] * sc), (V_TIP[0] * sc, V_TIP[1] * sc),
                       SKY_L + 7.5, sp['pal'], at=0.0, after=pale, ps=1.6 * sc, glow='glowred' if p2 else 'glowgold', rkw=dict(rimc=(255, 196, 110) if not p2 else (255, 150, 180)))

IRON = ramp('#0c0d16', '#171a28', '#232838', '#30384c', '#434d64', '#5e6982', '#8590a8')

def grave_iron_notched(f, L=84):
    """the plain iron greatsword: dark, no light, its edges bitten by old fights"""
    n0 = len(f.cv.parts)
    w_sword(f, L=L, wide=4.6, guard=9.0, blade='steel')
    cv, wp = f.cv, f.wp
    bites = []
    for (x, s, dpt, wd) in [(18, -1, 1.5, 2.6), (31, 1, 1.9, 3.0), (44, -1, 1.2, 2.0), (52, 1, 1.4, 2.2), (63, -1, 1.8, 2.8), (74, 1, 1.1, 1.8), (29, -1, 0.9, 1.6)]:
        e = 4.6 * (0.95 if x < 0.5 * L else 0.85)
        bites.append([wp(x - wd, s * (e + 2)), wp(x + wd, s * (e + 2)), wp(x + wd * 0.4, s * (e - dpt)), wp(x - wd * 0.3, s * (e - dpt * 0.8))])
    cut = cv.um(bites)
    for p in cv.parts[n0:]:
        if p['ramp'] is f.pal('steel') or p.get('frame') == f.WF:
            p['mask'] = p['mask'] & ~cut; p['bias'] = p.get('bias', -0.08) + 0.08
    # a few scratches down the flat
    sc = np.zeros((cv.H, cv.W), bool)
    for (x0, y0, x1, y1) in [(22, -2.2, 30, -0.6), (40, 1.8, 47, 0.4), (58, -1.6, 66, -2.6)]: sc |= cv.ulimb(wp(x0, y0), wp(x1, y1), 0.35, 0.3)
    blade = cv.parts[n0 + 3]['mask'] if len(cv.parts) > n0 + 3 else sc
    cv.add(sc & ndi.binary_erosion(blade, iterations=1), [IRON[1]], line=False, cast=False)

def iron_img():
    pal = dict(OV.VARRIC_IRON['pal'], steel=IRON, trim=ramp('#1c161c', '#30262c', '#463840', '#5e4e54', '#7a686c'), leather=ramp('#120c12', '#20161e', '#30222c', '#42303a', '#56404a'))
    return lone_weapon(grave_iron_notched, 212, 178, V_GRIP, V_TIP, 84 + 5.5, pal, at=0.0, glow=(200, 200, 220), rkw=dict(rimc=(170, 168, 196)))

def mask_of(im):
    a = np.asarray(im)[..., 3] == 255
    out = np.zeros((im.height, im.width, 4), np.uint8); out[a] = (255, 255, 255, 255)
    return Image.fromarray(out, 'RGBA')

def ronan_img():
    pal = kit_ronan_pal()
    return lone_weapon(lambda f: w_sword(f, L=60, wide=2.7), 153, 90, (17, 22), (152, 91), 60 + 5, pal, at=0.0, glow='glowred', rkw=dict(rimc=(255, 160, 150)))

def kit_ronan_pal():
    import cast
    return cast.RONAN['pal']

def unreturned_img():
    sp = OT.UNRETURNED
    return lone_weapon(lambda f: OT.w_unsword(f, L=80), 212, 178, V_GRIP, V_TIP, 80 + 6, sp['pal'], at=0.0, glow='glowgold', rkw=dict(rimc=(255, 200, 110)))

def archivist_img():
    sp = OA.ARCHIVIST
    # the quill held as a staff: the hand at the ferrule, the feather back up to the rig's grip, the nib down to its tip
    d = math.hypot(V_TIP[0] - V_GRIP[0], V_TIP[1] - V_GRIP[1]); k = 2.3; FL = 0.56 * d / k - 5; L = 0.44 * d / k - 5
    return lone_weapon(lambda f: OA.w_quill(f, L=L, FL=FL), 212, 178, V_GRIP, V_TIP, L + 5, sp['pal'], at=-FL - 5, glow='cyan',
                       P=dict(lit=1.0, glow=140), rkw=sp.get('render', {}))

# =====================================================================================
# halos
# =====================================================================================
G_HALO = ramp('#0e3a3c', '#17605c', '#24887e', '#3aaa9c', '#62cabb', '#9ae6d8')
CYAN = ramp('#40e0d0', '#9af6ea', '#eafffb')

def guardian_halo():
    """a broken arc of teal stone blocks, light in the seams; two blocks have fallen out, chips drift from the breaks"""
    W, H = 300, 130; cv = Cv(W, H); k = 3.3; cv.frame(148, 143, k); cv.ps = 1.6
    cv.glowc = (94, 232, 220); cv.glowa = 150
    r1 = 39.0; r0 = r1 - 6.4
    segs = [(-196, -185), (-181, -168), (-163, -150), (-145, -131), None, (-108, -96), (-92, -76), (-72, -60), None, (-36, -25), (-21, -10), (-6, 3)]
    blocks, seams = [], []
    for i, sg in enumerate(segs):
        if sg is None: continue
        a0, a1 = map(math.radians, sg)
        rr0 = r0 + (0.9 if i % 2 else 0); rr1 = r1 + (1.1 if i % 3 == 0 else 0)
        q = [(math.cos(a0 + (a1 - a0) * t) * rr1, math.sin(a0 + (a1 - a0) * t) * rr1) for t in np.linspace(0, 1, 6)]
        q += [(math.cos(a1 - (a1 - a0) * t) * rr0, math.sin(a1 - (a1 - a0) * t) * rr0) for t in np.linspace(0, 1, 6)]
        if i in (3, 9):                                                   # a broken corner beside each gap
            q[-1 if i == 3 else 0] = (q[-1 if i == 3 else 0][0] * 0.96, q[-1 if i == 3 else 0][1] * 0.96)
        blocks.append(q)
        am = (a0 + a1) / 2; rm = (rr0 + rr1) / 2
        seams.append([(math.cos(a0 + 0.03) * rm, math.sin(a0 + 0.03) * rm), (math.cos(am) * (rm + 0.5), math.sin(am) * (rm + 0.5)), (math.cos(a1 - 0.03) * rm, math.sin(a1 - 0.03) * rm)])
    m = cv.um(blocks)
    cv.add(m, G_HALO, round=3, contrast=1.1, bias=0.02, noise=0.12, nscale=2.5, linec=(8, 30, 34))
    sm = np.zeros((H, W), bool)
    for s in seams: sm |= OA_path(cv, s, 0.42)
    cv.add(sm & ndi.binary_erosion(m, iterations=2), CYAN, line=False, emissive=True, noise=0, bias=0.15)
    # chips and motes where blocks have fallen
    chips = []
    rs = np.random.RandomState(5)
    for gap, n in ((-120, 4), (-48, 3)):
        for j in range(n):
            a = math.radians(gap + rs.uniform(-7, 7)); rr = r0 + rs.uniform(-4, 5); s_ = rs.uniform(0.7, 1.4)
            c = (math.cos(a) * rr, math.sin(a) * rr + j * 1.4)
            chips.append([(c[0] - s_, c[1] - s_ * 0.6), (c[0] + s_ * 0.8, c[1] - s_), (c[0] + s_, c[1] + s_ * 0.7), (c[0] - s_ * 0.5, c[1] + s_)])
    cv.add(cv.um(chips), G_HALO[1:], round=1, bias=0.1, noise=0, linec=(8, 30, 34))
    motes = [(math.cos(math.radians(a)) * rr, math.sin(math.radians(a)) * rr, 0.45) for a, rr in ((-118, 30), (-126, 41), (-50, 29), (-44, 42), (-160, 30), (-80, 43))]
    cv.add(cv.um(circles=motes), CYAN, line=False, emissive=True, cast=False, noise=0)
    return render(cv, scale=1, rimc=(150, 240, 228))

def OA_path(cv, pts, r):
    out = np.zeros((cv.H, cv.W), bool)
    for a, b in zip(pts, pts[1:]): out |= cv.ulimb(a, b, r, r)
    return out

HALO = OT.HALO
def collector_halo():
    """a crescent Moon for a halo: a ring of crimson blocks, broad on one side and thinning to a horn on the other,
    the lit blocks glowing; a thin ring of red light and gold studs inside"""
    W = H = 190; cv = Cv(W, H); cv.frame(95, 95, 1.0); cv.ps = 1.5
    cv.glowc = GLOWC['glowred']; cv.glowa = 140
    R1 = 90.0; R0 = 76.0; off = (19.0, -16.0)                         # the inner circle pushed toward the upper right
    outer = cv.um(circles=[(0, 0, R1)]); inner = cv.um(circles=[(off[0], off[1], R0)])
    band_ = outer & ~inner
    n = 28; A = []; B = []
    for i in range(n):
        a0 = 2 * math.pi * i / n + 0.035; a1 = 2 * math.pi * (i + 1) / n - 0.035
        wedge = [(0, 0), (math.cos(a0) * 120, math.sin(a0) * 120), (math.cos((a0 + a1) / 2) * 120, math.sin((a0 + a1) / 2) * 120), (math.cos(a1) * 120, math.sin(a1) * 120)]
        (A if i % 2 else B).append(wedge)
    mA = cv.um(A) & band_; mB = cv.um(B) & band_
    cv.add(mA, HALO[:4], round=4, bias=0.06, noise=0.05, linec=(52, 8, 30))
    cv.add(mB, HALO[2:], line=False, emissive=True, round=4, bias=0.0, noise=0)
    # the horn tips, sharpened
    ring = cv.um(circles=[(off[0], off[1], R0 - 3.2)]) & ~cv.um(circles=[(off[0], off[1], R0 - 4.6)])
    cv.add(ring, OT.RED, line=False, emissive=True, noise=0)
    dots = [(off[0] + math.cos(2 * math.pi * i / 14 + 0.2) * (R0 - 9), off[1] + math.sin(2 * math.pi * i / 14 + 0.2) * (R0 - 9), 1.1) for i in range(14)]
    cv.add(cv.um(circles=dots), OT.GOLDC[2:], round=1, bias=0.1, noise=0, linec=OT.GOLDC[0])
    return render(cv, scale=1, rimc=(255, 170, 190))

# =====================================================================================
# the Moon-Throne
# =====================================================================================
TSTONE = ramp('#16121e', '#241e2e', '#352c42', '#4a3f58', '#62566f', '#7e7189', '#9d90a6', '#c0b4c6')     # silver-mauve stone
TINLAY = ramp('#3a0a1c', '#5e1028', '#861838', '#ae244a', '#d23c5e')
TVOID = ramp('#0e0a14', '#16101e', '#1e1628', '#281d34', '#332540')

def _bricks(rh=11.0, bw=19.0):
    def t(u, v):
        row = np.floor(v / rh)
        return -0.16 * ((((u + row * bw * 0.5) % bw) < 1.0) | ((v % rh) < 1.0))
    return t

def collector_throne():
    W, H = 300, 420; cv = Cv(W, H); cv.frame(0, 0, 1.0); cv.ps = 1.5
    cv.glowc = GLOWC['glowred']; cv.glowa = 120
    cx, base = 150, 400
    # the dais: three steps
    steps = [(4, 296, 380, 400), (18, 282, 362, 380), (32, 268, 346, 362)]
    for i, (x0, x1, y0, y1) in enumerate(steps):
        top = cv.um([[(x0 + 3, y0), (x1 - 3, y0), (x1, y0 + 4), (x0, y0 + 4)]])
        face = cv.um([[(x0, y0 + 3), (x1, y0 + 3), (x1, y1), (x0, y1)]])
        cv.add(face, TSTONE[:6], round=3, bias=-0.06, noise=0.08, nscale=3, tex=_bricks(9, 24), frame=cv.fr((0, y0), 0), grad=(0, 0.25))
        cv.add(top, TSTONE[3:], round=2, bias=0.1, noise=0.05, line=False)
        cv.add(cv.um([[(x0 + 6, y0 + 7), (x1 - 6, y0 + 7), (x1 - 6, y0 + 9), (x0 + 6, y0 + 9)]]), TINLAY[1:4], line=False, round=1, noise=0)
    # the back: a pointed arch
    def arch(x0, x1, ytop, ybot, peak):
        pts = [(x0, ybot), (x0, ytop + 40)]
        for t in np.linspace(0, 1, 14)[1:]:
            pts.append((x0 + (cx - x0) * t, ytop + 40 - (40 + peak) * math.sin(t * math.pi / 2)))
        for t in np.linspace(1, 0, 14)[1:]:
            pts.append((x1 - (x1 - cx) * t, ytop + 40 - (40 + peak) * math.sin(t * math.pi / 2)))
        pts += [(x1, ytop + 40), (x1, ybot)]
        return pts
    back = cv.um([arch(72, 228, 60, 348, 22)])
    cv.add(back, TSTONE, round=7, contrast=1.0, bias=-0.04, noise=0.08, nscale=3, tex=_bricks(12, 22))
    panel = cv.um([arch(90, 210, 82, 300, 18)])
    cv.add(panel, TVOID, round=6, bias=-0.04, noise=0.05, cast=False, linec=TSTONE[0])
    # crimson inlay: a lattice of thin lines down the panel, and a border inside the arch
    lat = np.zeros((H, W), bool)
    for x in range(98, 205, 14):
        lat |= cv.ulimb((x, 84), (x + 30, 300), 0.6, 0.6) | cv.ulimb((x + 30, 84), (x, 300), 0.6, 0.6)
    inner_panel = ndi.binary_erosion(panel, iterations=5)
    cv.add(lat & inner_panel, TINLAY[1:3], line=False, cast=False, noise=0)
    rim = ndi.binary_erosion(panel, iterations=2) & ~ndi.binary_erosion(panel, iterations=4)
    cv.add(rim, TINLAY[2:], line=False, cast=False, noise=0)
    # a red stone at the arch's peak
    cv.add(cv.um([[(cx, 30), (cx + 6, 40), (cx, 50), (cx - 6, 40)]]), TINLAY[2:], round=2, bias=0.1, noise=0)
    cv.add(cv.um([[(cx, 35), (cx + 2.5, 40), (cx, 45), (cx - 2.5, 40)]]), OT.RED, line=False, emissive=True, noise=0)
    # the spires
    for (x0, x1) in ((38, 64), (236, 262)):
        m = cv.um([[(x0, 346), (x0, 70), ((x0 + x1) / 2, 6), (x1, 70), (x1, 346)]])
        cv.add(m, TSTONE, round=6, contrast=1.1, bias=-0.02, noise=0.08, nscale=3, tex=_bricks(14, 40), frame=cv.fr((x0, 0), 0))
        cap = cv.um([[(x0 - 3, 64), (x1 + 3, 64), (x1 + 3, 72), (x0 - 3, 72)]]) | cv.um([[(x0 - 3, 250), (x1 + 3, 250), (x1 + 3, 258), (x0 - 3, 258)]])
        cv.add(cap, TSTONE[1:], round=3, bias=0.05, noise=0.05)
        mx = (x0 + x1) / 2
        slots = cv.um([[(mx - 2.5, y), (mx + 2.5, y), (mx + 2.5, y + 14), (mx - 2.5, y + 14)] for y in range(86, 240, 24)] + [[(mx - 2.5, y), (mx + 2.5, y), (mx + 2.5, y + 12), (mx - 2.5, y + 12)] for y in range(272, 336, 22)])
        cv.add(slots, TINLAY, round=2, bias=0.0, noise=0, linec=TVOID[0])
        cv.add(cv.um([[(mx, 22), (mx + 2, 34), (mx, 46), (mx - 2, 34)]]), TINLAY[2:], line=False, cast=False)
    # the seat and the arms
    seat_face = cv.um([[(82, 316), (218, 316), (218, 346), (82, 346)]])
    cv.add(seat_face, TSTONE[:6], round=3, bias=-0.1, noise=0.06, tex=_bricks(10, 34))
    cushion = cv.um([spline([(84, 300), (150, 296), (216, 300), (218, 316), (150, 319), (82, 316)], 5)])
    cv.add(cushion, TINLAY, round=6, bias=0.02, noise=0.06, folds=[(0.0, 0.6, 0.08, 0)])
    for (x0, x1) in ((64, 92), (208, 236)):
        arm = cv.um([[(x0, 346), (x0, 272), (x0 + 4, 266), (x1 - 4, 266), (x1, 272), (x1, 346)]])
        cv.add(arm, TSTONE, round=5, bias=0.0, noise=0.07, tex=_bricks(12, 30), frame=cv.fr((x0, 0), 0))
        cv.add(cv.um([[(x0 - 2, 262), (x1 + 2, 262), (x1 + 2, 270), (x0 - 2, 270)]]), TSTONE[2:], round=3, bias=0.08, noise=0.04)
        mx = (x0 + x1) / 2
        cv.add(cv.um([[(mx, 282), (mx + 5, 292), (mx, 302), (mx - 5, 292)]]), TINLAY, round=2, noise=0, linec=TVOID[0])
    return render(cv, scale=1, rimc=(210, 190, 230))

# =====================================================================================
# the Archivist's book
# =====================================================================================
COVER = ramp('#120e2c', '#1e1846', '#2e2666', '#423a88', '#5a52a6')
PAGE = ramp('#22384e', '#2e4c64', '#3c627a', '#4e7a90', '#6896a8', '#8ab2c0')

def archivist_book():
    W, H = 64, 40; cv = Cv(W, H); cv.frame(0, 0, 1.0); cv.ps = 0.9
    cv.glowc = (90, 228, 255); cv.glowa = 110
    cover = cv.um([[(1, 10), (12, 6.5), (31, 10.5), (33, 10.5), (52, 6.5), (63, 10), (62, 34), (52, 31.5), (33, 36.5), (31, 36.5), (12, 31.5), (2, 34)]])
    cv.add(cover, COVER, round=2, bias=0.0, noise=0.04)
    for s in (-1, 1):
        def q(x, y): return (32 + s * x, y)
        pg = cv.um([spline([q(1.2, 9.8), q(8, 5.6), q(18, 3.6), q(28.4, 5.8), q(28.6, 31.2), q(18, 29), q(8, 31.2), q(1.2, 34.2)], 5)])
        cv.add(pg, PAGE, round=3, contrast=0.9, bias=0.12 if s > 0 else -0.02, noise=0.03, frame=cv.fr((32, 0), 0), tex=lambda u, v, s=s: -0.25 * np.exp(-np.abs(u) / 3.0))
        lines = []
        for j, y in enumerate(np.arange(10.0, 28.5, 3.0)):
            x0, x1 = 4.5, 25.5 - (6 if j % 3 == 2 else 0) - (j % 2) * 2
            dip = lambda x: -2.0 * math.sin(math.pi * min(1, x / 26.0))
            lines.append([q(x0, y + dip(x0) - 0.45), q(x1, y + dip(x1) - 0.45), q(x1, y + dip(x1) + 0.45), q(x0, y + dip(x0) + 0.45)])
        lm = cv.um(lines) & ndi.binary_erosion(pg, iterations=1)
        rs = np.random.RandomState(3 + s); gaps = rs.rand(H, W) < 0.16                     # broken into dashes: lines, never letters
        gaps = ndi.binary_dilation(gaps, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))
        cv.add(lm & ~gaps, CYAN, line=False, emissive=True, noise=0)
    cv.add(cv.um([[(31.4, 6), (32.6, 6), (32.6, 35), (31.4, 35)]]), [COVER[0]], line=False, cast=False)
    return render(cv, scale=1, rimc=(150, 236, 255))

# =====================================================================================
# rubble
# =====================================================================================
STONE = ramp('#0d0c20', '#171633', '#22214a', '#302f64', '#40457e', '#535f9a', '#6c7eb6', '#93a6d4')

def rubble(i, size, box):
    """a broken chunk of stone: a few flat facets round a peak, the ones facing the upper left lit, a crack or two"""
    W = H = size; cv = Cv(W, H); cv.frame(0, 0, 1.0); cv.ps = 1.0
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    rs = np.random.RandomState(20 + i * 7)
    n = rs.randint(6, 9)
    angs = np.linspace(0, 2 * math.pi, n, endpoint=False) + rs.uniform(-0.25, 0.25, n) + rs.uniform(0, 6.28)
    pts = [(cx + math.cos(a) * rx * rs.uniform(0.8, 1.0), cy + math.sin(a) * ry * rs.uniform(0.8, 1.0)) for a in angs]
    peak = (cx - rx * rs.uniform(0.05, 0.3), cy - ry * rs.uniform(0.05, 0.3))           # the chunk's high point, toward the light
    body = cv.um([pts])
    cv.add(body, STONE[:4], round=2, bias=0.0, noise=0.06, seed=i)                       # (under the facets: only its outline shows)
    lx, ly = -0.62, -0.78
    for j in range(n):
        a, b = pts[j], pts[(j + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - peak[0], (a[1] + b[1]) / 2 - peak[1]; d = math.hypot(mx, my) + 1e-6
        lit = (mx * lx + my * ly) / d                                                     # -1 (in shade) .. 1 (facing the light)
        tone = 0.5 + 0.42 * lit
        lo = int(np.clip(round(tone * 5), 0, 4)); rmp = STONE[lo:lo + 3]
        cv.add(cv.um([[peak, a, b]]) & body, rmp, round=2.5, contrast=0.6, bias=0.02, noise=0.14, nscale=2.0, seed=i * 9 + j, line=False, cast=False)
    # the ridges between facets catch a little light on the lit side
    rid = np.zeros((H, W), bool)
    for j in range(n):
        a = pts[j]
        if (a[0] - peak[0]) * lx + (a[1] - peak[1]) * ly > 0: rid |= OA_path(cv, [peak, a], 0.4)
    cv.add(rid & ndi.binary_erosion(body, iterations=1), [STONE[7]], line=False, cast=False)
    cr = np.zeros((H, W), bool)
    for j in range(rs.randint(1, 3)):
        p = (cx + rs.uniform(-0.2, 0.5) * rx, cy + rs.uniform(0.0, 0.5) * ry); q = [p]
        ang = rs.uniform(0, 6.28)
        for _ in range(3):
            ang += rs.uniform(-0.8, 0.8); p = (p[0] + math.cos(ang) * rx * 0.3, p[1] + math.sin(ang) * ry * 0.3); q.append(p)
        cr |= OA_path(cv, q, 0.45)
    cv.add(cr & ndi.binary_erosion(body, iterations=2), [STONE[0]], line=False, cast=False)
    return render(cv, scale=1, rimc=(170, 190, 240), **LIGHT_TL)

RUBBLE = [(48, (7, 9, 43, 43)), (47, (6, 5, 40, 41)), (36, (5, 6, 35, 34)), (53, (6, 8, 50, 52)), (58, (6, 2, 53, 45)), (41, (2, 4, 37, 37))]

# =====================================================================================
def build():
    out = {}
    sky = skybreaker_img()
    out['varric_weapon.png'] = sky
    out['varric_weapon_p2.png'] = skybreaker_img(p2=True)
    out['varric_weapon_iron.png'] = iron_img()
    out['varric_weapon_mask.png'] = mask_of(sky)
    out['ronan_weapon.png'] = ronan_img()
    out['ronan_weapon_skybreaker.png'] = skybreaker_img(sc=0.62)
    out['guardian_halo.png'] = guardian_halo()
    out['act4/collector_halo.png'] = collector_halo()
    out['act4/collector_throne.png'] = collector_throne()
    out['act3/archivist_book.png'] = archivist_book()
    out['act3/archivist_weapon.png'] = archivist_img()
    out['act5/unreturned_weapon.png'] = unreturned_img()
    for i, (s, box) in enumerate(RUBBLE): out['rubble_%d.png' % i] = rubble(i, s, box)
    return out

if __name__ == '__main__':
    out = build()
    for name, im in out.items():
        path = os.path.join(CH, name)
        old = Image.open(path).size if os.path.exists(path) else None
        if old and old != im.size: raise SystemExit('%s: drawn %s, the game expects %s' % (name, im.size, old))
        im.convert('RGBA').save(path); print('  wrote', name, im.size)
    if len(sys.argv) > 1:
        ims = [im.resize((im.width * 2, im.height * 2), Image.NEAREST) for im in out.values()]
        Wd = 1400; x = y = rh = 0; pos = []
        for im in ims:
            if x + im.width > Wd: x = 0; y += rh + 8; rh = 0
            pos.append((x, y)); x += im.width + 8; rh = max(rh, im.height)
        S = Image.new('RGBA', (Wd, y + rh), (58, 52, 84, 255))
        for im, p in zip(ims, pos):
            bg = Image.new('RGBA', im.size, (78, 72, 108, 255)); bg.alpha_composite(im); S.alpha_composite(bg, p)
        S.save(sys.argv[1]); print('saved', sys.argv[1], S.size)
