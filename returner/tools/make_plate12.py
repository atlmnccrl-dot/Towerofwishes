"""The Exiled Isles: an island civilisation erased from history, at dawn.

Built offline in code, in the house style of make_plate7.py (whose helpers this imports, with a few
from make_plate8a.py and make_plate10.py): art at 3 screen pixels per art pixel, hard edges, short
ramps that meet in an ordered dither; only mist, haze and glow are soft. No picture is read and no
image generator is used. No text or emblems. The look is a PROPOSAL awaiting the author.

Dawn over a sea-glass ocean: the sun just clear of the horizon, pale gold light, soft cloud bars
lit from below. Cliff islands rise out of the sea on both sides, terraced in white marble, with
temples, a dome, colonnades and dark cypresses; a colossal ivory statue of a robed guardian with a
spear stands on the right-hand headland looking toward the sun. Rocks float far off in the haze,
with ruins on their tops and threads of water falling from them. Sea mist lies on the water and a
glitter path runs from the sun toward us. The battle floor is a marble terrace open to the sea in
the middle, balustraded at the sides, framed by near columns hung with pale flowering vines; it is
lit a little in the middle and kept even so units read on it, and its far edge is at screen
y = 546, as in the other field plates.

Writes assets/bg/isles.png (1672 x 941) and isles_wide.png (2272 x 941; the normal plate is the
middle of the wide one). Run: python3 tools/make_plate12.py (prints the light positions).

Lights, in normal-plate pixels (x 0..1671, y 0..940; art pixel centres), as the script prints them:
  bronze brazier             505  466
  bronze brazier            1171  466
  spear head (gold glint)   1247   49
  sun                        601  373
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate7 as P
from make_plate7 import *
from make_plate8a import edge, clouds
from make_plate10 import blend, clumps, paint_clumps, crown_discs, vnoise

LIGHTS = []                                   # (kind, art x, art y)
def light(kind, x, y): LIGHTS.append((kind, x, y))

# ------------------------------------------------------------------------------------------------
# palettes
# ------------------------------------------------------------------------------------------------
SKY = hexs('#2e4a68', '#3c5a78', '#4e6c88', '#648096', '#7e92a2', '#9aa4ae', '#b8b4b2', '#d2c2ae',
           '#e6cca4', '#f2d89e', '#f8e4b4', '#fdf0d0')
SEA = hexs('#0e2e38', '#14404a', '#1c5458', '#286a68', '#368078', '#4a9a8a', '#66b49e', '#8ccab2',
           '#b8e0c8', '#e4f4dc', '#fffbe8')
MA = hexs('#3a3a50', '#4a4a60', '#5c5a70', '#706c80', '#868090', '#9c96a0', '#b4acb0', '#cac0bc',
          '#ddd2c6', '#ece2d2', '#f8f0e0', '#fffaee')
RK = hexs('#2e2a3a', '#3c3646', '#4c4452', '#5e525c', '#726266', '#887470', '#9e867a', '#b69a86', '#ccb096')
CY = hexs('#0c1a18', '#12241e', '#1a3026', '#223c2c', '#2c4a32', '#3a5a3a', '#4c6c44')
GO = hexs('#5a3e14', '#86601e', '#b4882e', '#dab450', '#f4dc8a')
FL = hexs('#5a4a74', '#7e6a9a', '#a690bc', '#cab8d8', '#ece2f2')   # pale lilac blooms
HAZE = hx('#a8b4b8'); SEAHAZE = hx('#9cc4bc'); SUN = hx('#fff0c4')
SX, SY = 300, 124                           # the sun
SEAY = 136                                  # the sea's horizon (art row)

def haze(art, m, col, k):
    m = m.astype(bool)
    art[m] = art[m] * (1 - k) + np.asarray(col, F32) * k

def shade_marble(m, x0, x1, lit=0.0, base=0.62, span=0.3, seed=0):
    """Marble lit from the left (the sun): bright on the left, cool on the right."""
    u = np.clip((XX - x0) / max(1.0, x1 - x0), 0, 1)
    return base + span * (0.5 - u) + lit + (noise(seed, 5, 5) - 0.5) * 0.06

# ------------------------------------------------------------------------------------------------
# pieces
# ------------------------------------------------------------------------------------------------
def temple(art, x, yb, w, h, hk, seed, ncol=None, dome=False):
    """A small temple: three steps, a row of columns, an entablature and a pediment (or a dome)."""
    m = M(); cols = M(); sh = M()
    for k in range(3): rect(m, x - w // 2 - 3 + k, yb - k, x + w // 2 + 3 - k, yb - k)
    top = yb - 2 - h
    rect(m, x - w // 2 - 1, top - 3, x + w // 2 + 1, top)                    # the entablature
    if dome:
        rect(m, x - w // 2 + 2, top - 7, x + w // 2 - 2, top - 3)
        cv2.ellipse(m, (x, top - 7), (w // 2 - 2, w // 2 - 3), 0, 180, 360, 1, -1)
        rect(m, x, top - 7 - (w // 2 - 3) - 3, x, top - 7 - (w // 2 - 3))
    else:
        poly(m, [(x - w // 2 - 2, top - 3), (x + w // 2 + 2, top - 3), (x, top - 3 - max(3, w // 5))])
    rect(sh, x - w // 2 + 1, top, x + w // 2 - 1, yb - 3)                    # the shade behind the columns
    n = ncol or max(3, w // 4)
    for i in range(n):
        cx = int(round(x - w // 2 + 1 + i * (w - 2) / max(1, n - 1)))
        rect(cols, cx, top, cx + (1 if w > 16 else 0), yb - 3)
    shb = sh.astype(bool) & ~cols.astype(bool)
    art[shb] = MA[2]
    mb = (m | cols).astype(bool)
    t = shade_marble(mb, x - w // 2 - 3, x + w // 2 + 3, seed=seed)
    art[mb] = pick(MA, t, 0.6)[mb]
    cb = cols.astype(bool)
    art[cb & edge(cb, 0, -1)] = MA[5]
    art[edge(mb, 1, 0)] = MA[11]
    art[mb & (YY == top - 1)] = MA[4]
    if dome:
        dm = mb & (YY < top - 7)
        art[dm] = pick(MA, 0.75 - (XX - x) / max(1.0, w) * 0.9 + (YY - top) * 0.0, 0.6)[dm]
        art[dm & (YY < top - 7 - (w // 2 - 3) + 2)] = GO[3]
    haze(art, mb | shb, HAZE, hk)
    return mb

def cypress(art, x, yb, h, hk, seed):
    """A cypress: a tall dark flame of a tree, lit a little on its left."""
    rng = np.random.default_rng(seed)
    m = M(); U = np.zeros((AH, AW), F32)
    w = max(2, h * 0.16)
    for y in range(int(yb - h), int(yb) + 1):
        f = (y - (yb - h)) / h
        hw = w * (math.sin(min(1.0, f * 1.25) * math.pi * 0.5) ** 0.8) * (1 - 0.25 * f)
        hw += (hash2(y, x, seed) - 0.5) * 1.2
        if hw > 0.2:
            m[y, int(round(x - hw)):int(round(x + hw)) + 1] = 1
    mb = m.astype(bool)
    t = 0.45 - (XX - x) / max(1.0, w) * 0.3 + (hash2(XX // 2, YY // 2, seed) - 0.5) * 0.2
    col = pick(CY, t, 0.6)
    art[mb] = col[mb] * (1 - hk) + HAZE * hk
    art[edge(mb, 0, -1)] = (CY[6] * 0.6 + hx('#e8c890') * 0.4) * (1 - hk) + HAZE * hk
    return mb

def statue(art, G, x, yb, h, hk=0.0):
    """A colossal robed guardian: a long robe, a cloak, a hand on a tall spear, the head lifted
    toward the sun (left). Ivory marble with gold at the spear head and the circlet."""
    s = h / 100.0
    def P_(px, py): return (x + px * s, yb - py * s)
    m = M()
    # the plinth
    rect(m, *P_(-18, 10), *P_(18, 0)); rect(m, *P_(-15, 14), *P_(15, 10))
    # the robe and the body
    poly(m, [P_(-14, 14), P_(14, 14), P_(10, 50), P_(9, 70), P_(-9, 70), P_(-11, 50)])
    poly(m, [P_(-9, 70), P_(9, 70), P_(11, 76), P_(8, 80), P_(-8, 80), P_(-11, 76)])   # the shoulders
    # the cloak falling from the right shoulder
    poly(m, [P_(7, 78), P_(12, 74), P_(16, 40), P_(18, 14), P_(11, 14), P_(10, 50)])
    # the neck and the head, turned toward the sun
    rect(m, *P_(-2, 84), *P_(2, 80))
    cv2.ellipse(m, (int(x - 0.5 * s), int(yb - 89 * s)), (max(2, int(4.2 * s)), max(2, int(5.4 * s))), 0, 0, 360, 1, -1)
    # the left arm reaching out to hold the spear
    poly(m, [P_(-9, 76), P_(-7, 70), P_(-16, 58), P_(-20, 60)])
    # the right arm down along the side
    poly(m, [P_(8, 76), P_(11, 74), P_(13, 50), P_(10, 50)])
    mb = m.astype(bool)
    # folds: vertical stripes in the robe that fan out downward
    fold = np.sin((XX - x) / max(1.0, s * 2.2) * (1.0 + (YY - (yb - 70 * s)) / (60 * s) * 0.3)) * 0.5 + 0.5
    t = 0.66 - (XX - x) / (16 * s) * 0.32 + (fold - 0.5) * 0.18 * (YY > yb - 72 * s)
    col = pick(MA, t, 0.7)
    art[mb] = col[mb]
    # plinth darker, its top lit
    pl = mb & (YY > yb - 14 * s)
    art[pl] = pick(MA, 0.5 - (XX - x) / (18 * s) * 0.3, 0.6)[pl]
    art[pl & (np.abs(YY - (yb - 10 * s)) < 1)] = MA[3]
    art[edge(mb, 0, -1)] = MA[11]
    art[edge(mb, 0, 1)] = MA[2]
    art[edge(mb, 1, 0)] = MA[10]
    # the face: a shadow under the brow, and the gold circlet
    hy = int(yb - 89 * s)
    art[hy - int(2 * s), int(x - 4 * s):int(x + 3 * s) + 1] = GO[3]
    art[hy + 1:hy + int(2 * s) + 1, int(x - 4.5 * s)] = MA[7]
    # the spear: a long shaft past the hand, a gold head
    sp = M(); line(sp, x - 19 * s, yb - 4 * s, x - 19 * s, yb - 112 * s, max(1, int(s * 1.4)))
    spb = sp.astype(bool) & ~mb | (sp.astype(bool) & (YY < yb - 58 * s) & (YY > yb - 62 * s))
    art[spb] = MA[6]; art[spb & (XX >= x - 19 * s + 0.5)] = MA[3]
    hd = M(); poly(hd, [P_(-22, 112), P_(-16, 112), P_(-19, 124)]); hb = hd.astype(bool)
    art[hb] = GO[3]; art[edge(hb, 0, 1)] = GO[1]; art[edge(hb, 0, -1)] = GO[4]
    glow(G, x - 19 * s, yb - 118 * s, 4, 5, GO[4], 0.2)
    light('spear head (gold glint)', x - 19 * s, yb - 118 * s)
    haze(art, mb | spb | hb, HAZE, hk)
    # the hand over the shaft
    hnd = M(); cv2.ellipse(hnd, (int(x - 19 * s), int(yb - 60 * s)), (max(1, int(2.4 * s)), max(1, int(2 * s))), 0, 0, 360, 1, -1)
    art[hnd.astype(bool)] = MA[8] * (1 - hk) + HAZE * hk
    return mb

def floating_rock(art, G, x, ytop, w, hk, seed, ruin=True):
    """A rock adrift in the sky: a flat lit top, a jagged cone beneath, roots and a thread of water."""
    rng = np.random.default_rng(seed)
    m = M()
    pts = [(x - w, ytop + 2)]
    n = 9
    for i in range(1, n):
        f = i / n
        px = x - w + 2 * w * f
        depth = (1 - abs(f - 0.45) * 2) ** 0.8 * w * 1.3
        pts.append((px, ytop + 3 + depth * rng.uniform(0.6, 1.0)))
    pts += [(x + w, ytop + 2), (x + w - 1, ytop), (x - w + 1, ytop)]
    poly(m, pts)
    mb = m.astype(bool)
    t = 0.55 - (XX - x) / max(1.0, w) * 0.3 - np.clip((YY - ytop) / (w * 1.3), 0, 1) * 0.35 + (noise(seed, 3, 4) - 0.5) * 0.15
    col = pick(RK, t, 0.7)
    col[edge(mb, 0, -1)] = RK[7]
    gr = mb & (YY <= ytop + 1)
    col[gr] = CY[5]; col[gr & (DITH > 0.5)] = CY[6]
    art[mb] = col[mb]
    # roots and a falling thread of water
    rm = M()
    for i in range(int(w // 2)):
        rx = x - w * 0.6 + rng.uniform(0, w * 1.2)
        base = ytop + 4 + w * 0.6 * (1 - abs(rx - x) / w)
        line(rm, rx, base, rx + rng.uniform(-1, 1), base + rng.uniform(3, w * 0.5))
    art[rm.astype(bool) & ~mb] = RK[1]
    if ruin:
        temple(art, int(x - w * 0.2), ytop - 1, max(8, int(w * 0.8)), max(4, int(w * 0.45)), 0.0, seed + 1, ncol=max(3, int(w * 0.25)))
    wx = int(x + w * 0.45); wy = int(ytop + 3)
    L = int(w * 2.4)
    for j in range(L):
        if 0 <= wy + j < AH: art[wy + j, wx + (1 if j > L * 0.5 and j % 3 == 0 else 0)] = SEA[9] * (1 - j / L * 0.7) + art[wy + j, wx] * (j / L * 0.7)
    allm = mb | rm.astype(bool)
    haze(art, allm, HAZE, hk)
    return allm

def island(art, G, prof_pts, terraces, seed, hk, lit_side=-1):
    """A cliff island: a rock mass from the sea, its upper levels walled in marble."""
    m = M(); poly(m, prof_pts)
    mb = m.astype(bool)
    top = np.where(mb.any(0), mb.argmax(0), AH)
    jit = noise1(seed + 5, 9) * 5 + noise1(seed + 6, 3) * 2 + (hash2(XX[0] // 3, 0, seed) > 0.8) * 2
    mb &= YY >= (top + jit)[None, :]
    xs = [p[0] for p in prof_pts]; x0, x1 = min(xs), max(xs)
    face = noise(seed, 8, 10) * 0.6 + noise(seed + 1, 3, 4) * 0.4
    crag = noise(seed + 3, 2, 14)
    t = 0.5 + (face - 0.5) * 0.3 + (crag - 0.5) * 0.4 - (XX - x0) / max(1.0, x1 - x0) * 0.2 - np.clip((YY - 60) / 90.0, 0, 1) * 0.2
    col = pick(RK, t, 0.8)
    strata = (((YY + (noise(seed + 2, 20, 6) * 5).astype(int)) % 7) == 0) & (DITH > 0.3)
    col[strata] = col[strata] * 0.8
    art[mb] = col[mb]
    art[edge(mb, 0, -1) | edge(mb, 1, 0)] = RK[7]
    # the terraces: retaining walls of marble blocks, a lit coping, gardens on top
    for (tx0, tx1, ty, th) in terraces:
        wm = M(); rect(wm, tx0, ty, tx1, ty + th); wb = wm.astype(bool)
        rows = (YY - ty) // 3; cc = (XX + (rows % 2) * 3) // 6
        tt = 0.6 - (XX - tx0) / max(1.0, tx1 - tx0) * 0.22 + (hash2(cc, rows, seed) - 0.5) * 0.12
        art[wb] = pick(MA, tt, 0.5)[wb]
        art[wb & (((YY - ty) % 3) == 2)] = art[wb & (((YY - ty) % 3) == 2)] * 0.86
        art[ty, tx0:tx1 + 1] = MA[11]; art[ty + 1, tx0:tx1 + 1] = MA[8]
        art[ty + th + 1:ty + th + 2, tx0:tx1 + 1] *= 0.7
    haze(art, mb, HAZE, hk)
    return mb

# ------------------------------------------------------------------------------------------------
# the plate
# ------------------------------------------------------------------------------------------------
def isles():
    rng = np.random.default_rng(121)
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)

    # --- the dawn sky: cool blue above, peach and pale gold down to the horizon ------------------
    t = np.clip(YY / float(SEAY), 0, 1)
    near = np.exp(-((XX - SX) / 220.0) ** 2 - ((YY - SY) / 90.0) ** 2)
    art[:] = pick(SKY, t ** 1.25 * 0.86 + near * 0.18)
    for _ in range(40):                                                   # the last stars, high up
        x = int(rng.integers(0, AW)); y = int(rng.integers(0, 26))
        if abs(x - SX) > 160: art[y, x] = art[y, x] * 0.5 + hx('#c8d4e4') * 0.5
    # cloud bars: dark-violet above, lit gold on their undersides near the sun
    litc = hx('#fff0c0')[None, None, :] * (0.4 + 0.6 * near)[..., None] + hx('#e8a890') * (1 - near)[..., None] * 0.6
    clouds(art, 14, 70, hexs('#4a5a78', '#5a6682', '#6e748c', '#867f92', '#a08e98'), litc, 5, k=0.62, sx=110, sy=5, litk=litc, edge_dith=0.9)
    clouds(art, 62, 118, hexs('#7a7a90', '#8e8a98', '#a89a9e', '#c4aaa0', '#dab8a0'), litc, 9, k=0.66, sx=130, sy=4, litk=litc, edge_dith=0.95)
    # the sun: a pale disc just clear of the sea, banded by thin cloud
    sun = np.hypot(XX - SX, YY - SY) < 9
    art[sun] = pick(hexs('#ffe6a8', '#fff2c8', '#fffbe8'), 1 - np.hypot(XX - SX, YY - SY) / 9.0 + 0.2)[sun]
    band = sun & ((YY - SY) % 5 == 3) & (YY > SY - 2)
    art[band] = hx('#f4c890')
    glow(G, SX, SY, 18, 18, SUN, 0.35); glow(G, SX, SY, 54, 30, hx('#ffd898'), 0.18); glow(G, SX, SEAY, 200, 22, hx('#ffcc88'), 0.1)
    light('sun', SX, SY)

    # --- floating rocks, far off in the haze -----------------------------------------------------
    for (x, y, w, hk_, s_) in ((420, 44, 16, 0.55, 1), (196, 30, 11, 0.6, 2), (612, 18, 9, 0.62, 3),
                               (470, 74, 7, 0.66, 4), (138, 66, 7, 0.66, 5), (690, 50, 12, 0.56, 6)):
        floating_rock(art, G, x, y, w, hk_, 300 + s_, ruin=(w > 8))

    # --- the sea: sea-glass green, a glitter path from the sun, swells --------------------------
    sea = (YY >= SEAY) & (YY < HZ + 1)
    d = np.clip((YY - SEAY) / float(HZ - SEAY), 0, 1)
    path = np.exp(-((XX - SX - (YY - SEAY) * 0.5) / (10 + d * 34)) ** 2)
    sw = noise(41, 40, 2) * 0.6 + noise(42, 10, 2) * 0.4
    st_ = 0.62 - d * 0.32 + (sw - 0.5) * 0.18 + path * 0.18
    art[sea] = pick(SEA, st_, 0.8)[sea]
    art[SEAY] = art[SEAY] * 0.3 + hx('#f8e8c0') * 0.7
    for _ in range(520):
        y = int(rng.integers(SEAY + 1, HZ)); dd = (y - SEAY) / float(HZ - SEAY)
        x = int(SX + (y - SEAY) * 0.5 + rng.normal(0, 8 + dd * 34))
        ln = int(rng.integers(1, 3 + int(dd * 7)))
        if 0 <= x < AW: art[y, x:x + ln] = SEA[int(rng.integers(9, 11))]
    for _ in range(260):
        y = int(rng.integers(SEAY + 2, HZ)); dd = (y - SEAY) / float(HZ - SEAY)
        x = int(rng.integers(0, AW)); ln = int(rng.integers(2, 4 + int(dd * 10)))
        art[y, x:x + ln] = SEA[6] if rng.random() < 0.6 else SEA[2]
    glow(G, SX + 12, SEAY + 18, 40, 22, hx('#ffe8b0'), 0.18)
    mist(art, SEAY + 3, 6, hx('#e8dcc4'), 0.55, 43, sx=80)

    # a far island on the horizon, small and pale
    fi = M(); poly(fi, [(430, SEAY + 1), (444, SEAY - 6), (462, SEAY - 9), (476, SEAY - 5), (490, SEAY + 1)])
    fib = fi.astype(bool); art[fib] = hx('#a6a8b0'); haze(art, fib, hx('#c8c4bc'), 0.3)
    temple(art, 460, SEAY - 9, 10, 5, 0.5, 51, ncol=3)

    # --- the left island: terraces climbing to a domed temple -----------------------------------
    lprof = [(0, SEAY + 4), (0, 84), (30, 80), (60, 70), (92, 60), (120, 50), (150, 44), (176, 48),
             (204, 62), (232, 80), (258, 98), (276, 114), (290, SEAY + 4)]
    island(art, G, lprof, [(44, 246, 104, 8), (80, 216, 82, 7), (114, 192, 62, 6), (0, 60, 92, 7)], 61, 0.34)
    cypress(art, 74, 104, 22, 0.32, 1); cypress(art, 84, 104, 16, 0.32, 2); cypress(art, 236, 104, 18, 0.32, 3)
    cypress(art, 108, 82, 18, 0.34, 4); cypress(art, 204, 82, 14, 0.34, 5)
    temple(art, 152, 62, 36, 14, 0.3, 62, dome=True)
    temple(art, 192, 82, 18, 9, 0.32, 63); temple(art, 112, 104, 30, 11, 0.3, 64, ncol=7)
    temple(art, 40, 92, 18, 9, 0.34, 65)
    # stairs down the terraces toward the sea
    stm = M()
    for k in range(18): rect(stm, 236 + k, 104 + k * 1.6, 240 + k, 105 + k * 1.6)
    stb = stm.astype(bool); art[stb] = MA[7]; art[stb & (DITH > 0.6)] = MA[4]; haze(art, stb, HAZE, 0.3)
    mist(art, SEAY - 2, 7, hx('#d8d4c8'), 0.45, 44, sx=60)

    # --- the right island: a long headland, terraces, the colossus ------------------------------
    rprof = [(470, SEAY + 4), (486, 120), (506, 108), (530, 100), (560, 90), (590, 78), (620, 70),
             (652, 64), (690, 60), (730, 58), (758, 58), (758, SEAY + 4)]
    island(art, G, rprof, [(498, 758, 108, 9), (560, 758, 88, 8), (620, 758, 68, 7)], 71, 0.24)
    cypress(art, 560, 108, 20, 0.24, 11); cypress(art, 568, 108, 14, 0.24, 12); cypress(art, 640, 88, 22, 0.24, 13)
    cypress(art, 712, 68, 24, 0.26, 14); cypress(art, 724, 68, 18, 0.26, 15)
    temple(art, 606, 108, 34, 13, 0.22, 72, ncol=8)
    temple(art, 680, 88, 40, 16, 0.22, 73, ncol=9)
    temple(art, 676, 68, 24, 10, 0.26, 74, dome=True)
    statue(art, G, 530, 108, 78, hk=0.16)
    mist(art, SEAY + 2, 8, hx('#d0d8cc'), 0.4, 45, sx=70)
    # waves breaking white at the foot of both cliffs
    for (xa, xb) in ((0, 296), (466, 758)):
        for _ in range(140):
            x = int(rng.uniform(xa, xb)); y = SEAY + 3 + int(abs(rng.normal(0, 2)))
            art[y, x:x + int(rng.integers(1, 4))] = SEA[9] if rng.random() < 0.7 else SEA[7]

    # birds over the sea
    for (bx, by) in ((340, 70), (352, 64), (364, 74), (250, 96), (560, 40), (572, 46)):
        art[by, bx] = hx('#3a3a48'); art[by - 1, bx - 1] = hx('#3a3a48'); art[by - 1, bx + 1] = hx('#3a3a48')
        art[by - 2, bx - 2] = hx('#4a4a58'); art[by - 2, bx + 2] = hx('#4a4a58')

    # --- the terrace's far edge: a marble lip, balustrades at the sides --------------------------
    lip = (YY >= HZ - 2) & (YY < HZ + 1)
    art[lip] = pick(MA, 0.64 - np.abs(XX - CX) / 800.0, 0.5)[lip]
    art[HZ - 2] = MA[10]
    for (x0, x1) in ((0, 268), (490, 758)):
        bm = M(); rect(bm, x0, HZ - 13, x1, HZ - 11); rect(bm, x0, HZ - 3, x1, HZ - 1)
        for bx in range(x0, x1, 4):
            cv2.ellipse(bm, (bx + 1, HZ - 7), (1, 4), 0, 0, 360, 1, -1)
        for px in range(x0, x1 + 1, 32):
            rect(bm, px - 2, HZ - 15, px + 2, HZ - 1)
        bb = bm.astype(bool)
        art[bb] = pick(MA, 0.62 - (XX % 4 > 1) * 0.12 + (DITH - 0.5) * 0.05, 0.4)[bb]
        art[edge(bb, 1, 0)] = MA[11]
        art[bb & edge(bb, 0, 1)] = MA[4]
    # bronze braziers at the balustrade ends, burning small in the dawn
    for x in (268, 490):
        art[HZ - 22:HZ - 15, x - 1:x + 2] = GO[1]; art[HZ - 24, x - 3:x + 4] = GO[2]; art[HZ - 23, x - 2:x + 3] = GO[1]
        art[HZ - 26, x - 2:x + 3] = hx('#f09a40'); art[HZ - 27, x - 1:x + 2] = hx('#ffc860'); art[HZ - 28, x] = hx('#fff0c0')
        glow(G, x, HZ - 27, 4, 4, hx('#ffb060'), 0.3); glow(G, x, HZ - 26, 12, 10, hx('#ff9a40'), 0.08)
        light('bronze brazier', x, HZ - 27)

    # --- the floor: polished marble flags, pale gold in the middle -------------------------------
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    fl = YY >= HZ + 1
    zl, xl, tile = grid_lines(56, 40, seed=17)
    dd, Z, X = persp()
    pool = np.exp(-((XX - (CX - 20)) / 260.0) ** 2 - ((YY - (HZ + 40)) / 80.0) ** 2)
    vein = vnoise(X / 70.0, Z / 50.0, 5)
    ft = 0.29 - s * 0.2 + (tile - 0.5) * 0.08 + (vein - 0.5) * 0.08 + pool * 0.08
    base = pick(MA, ft, 0.8)
    base = base * 0.92 + hx('#6a6476') * 0.08
    js = np.clip((YY - HZ - 6) / 90.0, 0, 1)
    jt = (zl | xl) & (YY > HZ + 6)
    base = np.where(jt[..., None], base * (1 - 0.3 * js)[..., None], base)
    hl = np.roll(zl, 1, 0) & ~zl & (YY > HZ + 20) & (DITH > 0.3); base[hl] = base[hl] * 0.75 + MA[9] * 0.25
    # a band of inlay: a gold-veined border running across under the balustrades' line
    cr, _ = crack_mask(110, 8, 0.8, part=0.3)
    base[cr] = base[cr] * 0.82
    refl = mirror(art, base, 1.0, dark=0.85, stretch=0.9, ripple=0.3, seed=18)
    wet = np.clip(0.22 - 0.18 * np.clip((YY - HZ) / 70.0, 0, 1), 0, 0.5)[..., None]
    art[fl] = (base * (1 - wet) + refl * wet)[fl]
    # the sun's warmth on the floor, a cool shade toward the sides
    warm = np.exp(-((XX - (SX + (YY - HZ) * 0.6)) / np.maximum(60 + (YY - HZ) * 0.8, 1)) ** 2) * fl * np.clip(1 - s * 1.2, 0, 1)
    art[:] = art * (1 - warm[..., None] * 0.12) + hx('#f4dcaa')[None, None, :] * warm[..., None] * 0.12
    dashes(art, 50, MA[10], 41, HZ + 3, AH - 30, k=0.18, lmin=2, lmax=12)
    mist(art, HZ + 3, 4, hx('#d4ccc0'), 0.25, 19)
    glow(G, CX - 20, HZ + 46, 220, 40, hx('#7a6a50'), 0.1)

    # --- near columns framing both sides, an architrave, flowering vines ------------------------
    def column(x, w, yb, seed, lit):
        m = M(); rect(m, x - w, -4, x + w, yb)
        rect(m, x - w - 4, yb - 6, x + w + 4, yb); rect(m, x - w - 3, yb - 9, x + w + 3, yb - 6)
        mb = m.astype(bool)
        u = np.clip((XX - x) / (w + 4.0), -1, 1)
        nrm = np.sqrt(np.clip(1 - u * u, 0, 1))
        lam = np.clip(-u * 0.5 + nrm * 0.45, 0, 1)
        flute = (np.floor((u + 1) * w * 0.45) % 2 == 1) & (YY < yb - 9)
        tt = 0.12 + lam * 0.66 - flute * 0.06 + (noise(seed, 4, 9) - 0.5) * 0.06
        col = pick(MA, tt, 0.8)
        art[mb] = col[mb]
        art[edge(mb, 0, 1)] = MA[1]
        art[edge(mb, 1, 0)] = MA[10]
        return mb
    cols = M().astype(bool)
    for (x, w, yb) in ((30, 16, HZ + 40), (118, 12, HZ + 22), (640, 12, HZ + 22), (728, 16, HZ + 40)):
        cols |= column(x, w, yb, x, 1)
    # the architrave over each pair
    am = M(); rect(am, -4, -4, 140, 14); rect(am, 618, -4, AW + 4, 14)
    rect(am, -4, 14, 140, 17); rect(am, 618, 14, AW + 4, 17)
    ab = am.astype(bool)
    art[ab] = pick(MA, 0.36 + (hash2(XX // 9, YY // 6, 3) - 0.5) * 0.08 + (YY > 13) * 0.18, 0.5)[ab]
    art[ab & (YY == 13)] = MA[1]; art[ab & (YY == 17)] = MA[1]
    dent = ab & (YY >= 6) & (YY <= 9) & ((XX % 4) < 2); art[dent] = MA[6]
    # vines with pale lilac blooms hanging from the architrave and climbing the columns
    vm = M(); bl = []
    for x in list(range(0, 142, 3)) + list(range(618, AW, 3)):
        L = rng.uniform(8, 50) * (1.4 if hash2(x, 1, 2) > 0.8 else 1.0)
        px, py = x, 16
        for j in range(int(L)):
            nx = px + math.sin(j * 0.3 + x) * 0.4; ny = py + 1
            line(vm, px, py, nx, ny); px, py = nx, ny
            if j % 3 == 0: bl.append((px + rng.uniform(-2, 2), py, rng.uniform(1.2, 2.6) * (1 - j / (L + 1)) + 0.6))
    vb = vm.astype(bool); art[vb] = CY[3]; art[vb & (DITH > 0.6)] = CY[5]
    T, D = clumps([(x, y, r, 0.1) for (x, y, r) in bl], 31, lobes=(4, 6))
    paint_clumps(art, T, D, FL, base=0.1, span=0.8, seed=31)
    # great amphorae with olive shrubs at the near corners, in the shade, a warm rim on the left
    for (x, yb) in ((186, AH - 20), (574, AH - 20)):
        T, D = clumps(crown_discs(rng, x, yb - 36, 18, 8, 16, 3, 6, off=0.0), 33 + x)
        paint_clumps(art, T, D, hexs('#1a2420', '#24302a', '#2e3c32', '#3a4a3a', '#4a5a44', '#5e6c50', '#76805e'), base=0.04, span=0.7, seed=33)
        sm = M(); line(sm, x, yb - 24, x - 4, yb - 34); line(sm, x, yb - 24, x + 5, yb - 33); art[sm.astype(bool)] = hx('#3a3028')
        um = M()
        poly(um, [(x - 5, yb - 26), (x + 5, yb - 26), (x + 6, yb - 22), (x + 13, yb - 14), (x + 13, yb - 4), (x + 8, yb + 6), (x + 5, yb + 9),
                  (x - 5, yb + 9), (x - 8, yb + 6), (x - 13, yb - 4), (x - 13, yb - 14), (x - 6, yb - 22)])
        rect(um, x - 7, yb - 28, x + 7, yb - 26); rect(um, x - 6, yb + 9, x + 6, yb + 12)
        for sd in (-1, 1):
            cv2.ellipse(um, (x + sd * 11, yb - 19), (3, 4), 0, 0, 360, 1, 1)
        ub = um.astype(bool)
        art[ub] = pick(MA, 0.42 - (XX - x) / 13.0 * 0.26, 0.6)[ub]
        art[ub & (np.abs(YY - (yb - 6)) < 1)] = GO[2]; art[ub & (np.abs(YY - (yb - 3)) < 1)] = GO[1]
        art[ub & edge(ub, 0, -1)] = MA[9]
        art[edge(ub, 1, 0)] = MA[8]
        art[yb + 13:yb + 15, x - 12:x + 13] *= 0.6
    # a fallen ivory head of a statue, half sunk, at the right; a broken drum at the left
    hm = M(); rect(hm, 600, AH - 30, 660, AH - 6)
    cv2.ellipse(hm, (600, AH - 18), (6, 12), 0, 0, 360, 1, -1)
    hb = hm.astype(bool)
    endf = M(); cv2.ellipse(endf, (600, AH - 18), (6, 12), 0, 0, 360, 1, -1); eb = endf.astype(bool)
    art[hb] = pick(MA, 0.48 - (YY - (AH - 30)) / 24.0 * 0.32 - ((YY % 4) < 2) * 0.05, 0.6)[hb]
    art[eb] = pick(MA, 0.58 - (XX - 594) / 12.0 * 0.2, 0.6)[eb]
    ring = M(); cv2.ellipse(ring, (600, AH - 18), (4, 9), 0, 0, 360, 1, 1); art[ring.astype(bool)] = MA[5]
    art[hb & (np.abs(XX - 628) < 1)] = GO[1]; art[hb & (np.abs(XX - 630) < 1)] = GO[2]
    art[edge(hb, 1, 0)] = MA[9]
    art[AH - 5:AH - 3, 596:662] *= 0.55
    dm = M(); poly(dm, [(100, AH + 2), (146, AH + 2), (144, AH - 24), (122, AH - 28), (102, AH - 22)])
    db = dm.astype(bool)
    art[db] = pick(MA, 0.6 - (XX - 100) / 46.0 * 0.4 - ((XX % 5) < 2) * 0.06, 0.6)[db]
    art[edge(db, 1, 0)] = MA[11]
    fb = [(rng.uniform(80, 200), rng.uniform(AH - 40, AH - 2)) for _ in range(30)] + [(rng.uniform(560, 680), rng.uniform(AH - 40, AH - 2)) for _ in range(30)]
    for (x, y) in fb:
        x, y = int(x), int(y)
        if hb[min(y, AH - 1), x] or db[min(y, AH - 1), x]: continue
        art[y, x] = hx('#fff8ec'); art[y + 1, x] = hx('#c8c0c8'); art[y, x + 1] = hx('#e8e0e4')

    # motes of gold in the light
    for _ in range(80):
        x = int(rng.uniform(120, 640)); y = int(rng.uniform(20, HZ + 20))
        art[y, x] = art[y, x] * 0.5 + hx('#fff0c0') * 0.5
    # a soft shaft of the sun across the field from the left
    sh = np.exp(-(((XX - SX) - (YY - SY) * 0.9) / 50.0) ** 2) * (YY > SY) * np.clip((HZ + 30 - YY) / 40.0, 0, 1)
    G += (hx('#ffe0a0') * 0.05)[None, None, :] * sh[..., None]
    finish('isles', art, G, tex_k=0.22, bottom=0.62, side=0.62)
    pts = sorted(set((k, int(round(x * PX - PAD + 1)), int(round(y * PX + 1))) for k, x, y in LIGHTS),
                 key=lambda p: (p[0], p[1]))
    print('lights (normal plate px, x in 0..1671):')
    for k, x, y in pts:
        if -20 <= x <= W0 + 20: print(f'  {k:24s} {x:5d} {y:4d}')

if __name__ == '__main__':
    isles()
