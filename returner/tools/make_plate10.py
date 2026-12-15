"""The Jungle: a rainforest gorge at nightfall, home of the jungle tribes.

Built offline in code, in the house style of make_plate7.py (whose helpers this imports): art at
3 screen pixels per art pixel, hard edges, short ramps that meet in an ordered dither; only mist,
spray and glow are soft. No picture is read and no image generator is used. No text or emblems.

Night falling over the rainforest: a deep teal sky seen through a gap in the canopy, a low moon.
Huge buttressed trunks frame the sides, the canopy hangs over the top of the picture and lianas
and vines dangle into the upper frame (rope-swing height). In the middle distance a cliff with a
waterfall pouring into a river gorge, the spray lit cool by the moon; firelit cave mouths in the
cliff; tree-platform huts with rope bridges between the trunks, torches on the platforms. Mist
lies between the layers of forest. Giant leaves, ferns and flowers fill the lower corners only.
The battle floor is a mossy clearing of packed earth, lit a little in the middle, kept even so
units read on it; its far edge is at screen y = 546, as in the other field plates.

Writes assets/bg/jungle.png (1672 x 941) and jungle_wide.png (2272 x 941; the normal plate is the
middle of the wide one). Run: python3 tools/make_plate10.py (prints the light positions).

Lights, in normal-plate pixels (x 0..1671, y 0..940; art pixel centres), as the script prints them:
  moon (cool)              649   88
  waterfall (cool)         928  382 (the fall)    928  508 (its foot: spray and pool)
  cave fire (warm)         649  316    757  381   1105  353
  hut door (warm)          295  307    487  296   1312  316   1477  308
  torch (warm)             274  301    514  286   1354  310   1438  298 (platforms)
                           853  499   1012  493 (by the river, with a reflection on the floor)
  firefly (yellow-green, small), 46 points (x, y):
    (-20, 532) (46, 556) (46, 574) (166, 619) (202, 349) (322, 460) (334, 418) (397, 619)
    (403, 337) (457, 598) (466, 391) (499, 292) (526, 340) (595, 541) (607, 427) (649, 325)
    (676, 496) (709, 385) (757, 391) (826, 331) (856, 397) (856, 286) (889, 409) (925, 286)
    (1144, 352) (1174, 328) (1207, 403) (1210, 559) (1246, 298) (1258, 493) (1264, 343)
    (1273, 577) (1282, 298) (1339, 337) (1342, 337) (1342, 580) (1363, 409) (1390, 319)
    (1402, 493) (1408, 457) (1438, 511) (1546, 577) (1594, 604) (1603, 445) (1624, 346)
    (1672, 586)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate7 as P
from make_plate7 import *
from make_plate8a import edge, moon

LIGHTS = []                                   # (kind, art x, art y)
def light(kind, x, y): LIGHTS.append((kind, x, y))

# ------------------------------------------------------------------------------------------------
# palettes
# ------------------------------------------------------------------------------------------------
SKY = hexs('#04060d', '#060a14', '#08101c', '#0b1724', '#0f202c', '#142a34', '#1a343c', '#223e44',
           '#2c4a4c', '#3a5852')
LEAF = hexs('#020507', '#050c0c', '#081410', '#0c1d15', '#11281a', '#183420', '#214228', '#2c5230',
            '#3a6638')
BARK = hexs('#050608', '#0a0c0e', '#101316', '#171a1c', '#1f2222', '#292b28', '#35362f', '#444238')
ROCK = hexs('#080b11', '#0d121a', '#131a24', '#1a242e', '#223038', '#2c3c42', '#3a4a4e', '#4c5c5c')
MOSS = hexs('#0a160f', '#0f2014', '#152c18', '#1d3a1e', '#274a24', '#33602c', '#447a36')
WATER = hexs('#183c48', '#25586a', '#3a7a88', '#5ea4aa', '#8ccac8', '#c4ece6', '#f2fffb')
FI = hexs('#4a1410', '#7e2a12', '#b44a16', '#e0721c', '#f69a30', '#ffc45a', '#ffe8a0', '#fff8dc')
TH = hexs('#0e0a08', '#18100a', '#24180e', '#322012', '#422a16', '#56361a', '#6c4620')
EA = hexs('#08090a', '#0c0e0e', '#111412', '#161a16', '#1c2119', '#23281d', '#2b3022', '#353927',
          '#40432d')
MIST = hx('#3e6a68'); HAZE = hx('#1c3438'); MOONC = hx('#cfe8e0'); WARM = hx('#ff9a40')
WX = 409                                      # the waterfall's middle (art x)
MX, MY = 316, 29                              # the moon

def blend(art, m, c, k):
    m = m.astype(bool)
    art[m] = art[m] * (1 - k) + np.asarray(c, F32) * k

def vnoise(u, v, seed):
    """Smooth value noise at any coordinates (used on the floor's perspective plane)."""
    iu, iv = np.floor(u), np.floor(v)
    fu, fv = u - iu, v - iv
    fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv)
    a = hash2(iu, iv, seed); b = hash2(iu + 1, iv, seed); c = hash2(iu, iv + 1, seed); d = hash2(iu + 1, iv + 1, seed)
    return a * (1 - fu) * (1 - fv) + b * fu * (1 - fv) + c * (1 - fu) * fv + d * fu * fv

# ------------------------------------------------------------------------------------------------
# foliage: clumps of leaves as scalloped discs, each lit from the upper left
# ------------------------------------------------------------------------------------------------
def clumps(discs, seed, lobes=(5, 8)):
    """Paint discs (cx, cy, r, tone offset) in order; returns the tone T (nan = empty) and the dark
    rims where a clump lies over the one behind it."""
    rng = np.random.default_rng(seed)
    T = np.full((AH, AW), np.nan, F32); D = np.zeros((AH, AW), bool)
    for (cx, cy, r, off) in discs:
        x0, x1 = int(max(0, cx - r * 1.25 - 1)), int(min(AW, cx + r * 1.25 + 2))
        y0, y1 = int(max(0, cy - r * 1.25 - 1)), int(min(AH, cy + r * 1.25 + 2))
        if x1 <= x0 or y1 <= y0: continue
        dx = XX[y0:y1, x0:x1] - cx; dy = YY[y0:y1, x0:x1] - cy
        a = np.arctan2(dy, dx)
        k = int(rng.integers(lobes[0], lobes[1] + 1)); ph = rng.uniform(0, 6); ph2 = rng.uniform(0, 6)
        rr = r * (1 + 0.12 * np.sin(a * k + ph) + 0.05 * np.sin(a * (2 * k + 1) + ph2))
        d = np.hypot(dx, dy)
        ins = d < rr
        tone = 0.6 - (dx * 0.5 + dy * 0.85) / max(1.0, r) * 0.34 + off
        rim = ins & (d > rr - 1.3) & (dy * 0.85 + dx * 0.5 > -r * 0.2)
        sub = T[y0:y1, x0:x1]; sub[ins] = tone[ins]
        ds = D[y0:y1, x0:x1]; ds[ins] = False; ds[rim] = True
    return T, D

def paint_clumps(art, T, D, R, base=0.0, span=1.0, hazec=None, hk=0.0, sparkle=True, seed=0):
    m = ~np.isnan(T)
    t = np.nan_to_num(T, nan=0.0) * span + base
    if sparkle:                                                   # single lit leaves on the lit side
        sp = m & (hash2(XX, YY, seed) > 0.86) & (np.nan_to_num(T) > 0.5)
        t = t + sp * 0.16
        sh = m & (hash2(XX, YY, seed + 3) > 0.9) & (np.nan_to_num(T) < 0.45)
        t = t - sh * 0.12
    col = pick(R, t, 0.8)
    col[D] = R[0] * 0.6 + col[D] * 0.4
    if hk: col = col * (1 - hk) + np.asarray(hazec, F32) * hk
    art[m] = col[m]
    return m

def crown_discs(rng, cx, cy, w, h, n, rmin, rmax, off=0.0):
    """A tree crown: discs piled from the back (top) to the front (bottom)."""
    out = []
    for _ in range(n):
        x = cx + rng.normal(0, w * 0.35); y = cy + rng.normal(0, h * 0.3)
        out.append((x, y, rng.uniform(rmin, rmax), off + rng.uniform(-0.05, 0.05)))
    out.sort(key=lambda d: d[1])
    return out

# ------------------------------------------------------------------------------------------------
# trunks, vines, platforms
# ------------------------------------------------------------------------------------------------
def trunk(art, xc, w, ytop, ybot, seed, R=BARK, hk=0.0, hazec=HAZE, fins=2, lean=0.0, lit=1,
          tone=0.0, moss=True, flare=1.0, rim=None):
    """A rainforest giant: a ribbed trunk that flares into buttress roots at its foot."""
    rng = np.random.default_rng(seed)
    wob = (noise(seed, 30, 24)[:, 7] - 0.5) * 3.0
    m = M(); U = np.zeros((AH, AW), F32)
    fh = w * 1.8 * flare
    cen = np.zeros(AH, F32); hws = np.zeros(AH, F32)
    for y in range(max(0, int(ytop)), min(AH, int(ybot) + 1)):
        f = np.clip((y - (ybot - fh)) / fh, 0, 1)
        hw = w / 2.0 * (1 + 1.5 * f ** 2.4)
        c = xc + wob[y] + lean * (ybot - y)
        cen[y], hws[y] = c, hw
        x0, x1 = int(round(c - hw)), int(round(c + hw))
        m[y, max(0, x0):max(0, min(AW, x1 + 1))] = 1
    mb = m.astype(bool)
    U = np.where(mb, (XX - cen[:, None]) / np.maximum(hws[:, None], 1), 0)
    t = 0.46 - U * 0.3 * lit + tone + (noise(seed + 1, 5, 18) - 0.5) * 0.12
    off = (noise(seed + 2, 4, 22) * 7).astype(int)
    grv = mb & (((XX + off) % 5) == 0) & (np.abs(U) < 0.92)
    t = t - grv * 0.2 + (mb & (((XX + off) % 5) == 4) & (U * lit < 0.2)) * 0.07
    col = pick(R, t, 0.7)
    # buttress roots: the flare is a dark cavity; plank-like fins stand out of it, lit on top
    fins_l = []
    for side in (-1, 1):
        for k in range(fins):
            f_ = k / max(1, fins - 1)                                  # 0 = the outermost
            h = w * (1.5 + 0.8 * f_) * flare * rng.uniform(0.9, 1.1)
            spread = w * (1.25 - 0.6 * f_) * flare * rng.uniform(0.9, 1.1)
            fins_l.append((side, k, h, spread, 2.0 + w * 0.14 * (1 - 0.4 * f_)))
    def fin_curve(side, h, spread, inset=0.0):
        yt = ybot - h; pts = []
        for i in range(15):
            f = i / 14.0; y = yt + h * f
            c = xc + wob[int(np.clip(y, 0, AH - 1))] + lean * (ybot - y)
            hw0 = w / 2.0
            pts.append((c + side * (hw0 * 0.7 + (hw0 * 0.3 + spread - inset * f) * f ** 2.3), y))
        return pts
    cav = M()
    for (side, k, h, spread, th) in fins_l:
        po = fin_curve(side, h, spread)
        poly(cav, po + [(xc, ybot), (xc, ybot - h)])
    cvb = cav.astype(bool) & ~mb
    col[cvb] = pick(R, 0.16 + tone + (noise(seed + 8, 3, 6) - 0.5) * 0.1, 0.6)[cvb]
    mb = mb | cvb
    for (side, k, h, spread, th) in sorted(fins_l, key=lambda f: -f[2] * 0 + f[1]):
        po = fin_curve(side, h, spread)
        pi = fin_curve(side, h * 0.92, spread, inset=0)[::-1]
        pi = [(x - side * th * ((y - (ybot - h)) / h) ** 1.2, y + 0.0) for (x, y) in pi]
        fm = M(); poly(fm, po + [(po[-1][0], ybot + 1), (pi[0][0], ybot + 1)] + pi); fb = fm.astype(bool)
        ft = 0.4 - side * lit * 0.1 + tone + (noise(seed + 9 + k, 3, 8) - 0.5) * 0.1 + 0.04 * k
        col[fb] = pick(R, ft + (YY - ybot) * 0.0, 0.7)[fb]
        top = edge(fb, 1, 0) | edge(fb, 0, side)
        col[top & fb] = R[6 if side * lit < 0 else 4]
        col[edge(fb, 0, -side) & fb & ~top] = R[1]
        mb = mb | fb
    # a front fin coming toward us
    fr = M(); poly(fr, [(xc - 1.2, ybot - w * 1.6), (xc + 1.2, ybot - w * 1.6), (xc + 2.6, ybot + 2), (xc - 2.6, ybot + 2)])
    frb = fr.astype(bool)
    col[frb] = pick(R, 0.48 + tone - (XX - xc) * 0.08 * lit, 0.6)[frb]
    col[edge(frb, 0, 1 if lit > 0 else -1) & frb] = R[min(len(R) - 1, 5)]
    mb = mb | frb
    if moss:
        mo = mb & (noise(seed + 4, 3, 7) * 0.7 + noise(seed + 6, 2, 2) * 0.3 > 0.62) & (U * lit < -0.35) & (YY > ytop + 4)
        col[mo] = pick(MOSS, 0.3 + tone + (noise(seed + 5, 2, 3) - 0.5) * 0.5, 0.8)[mo]
    # the shadow edge, and the lit rim
    col[edge(mb, 0, -1 if lit > 0 else 1)] = R[0]
    if rim is not None:                                             # the cool light from the clearing
        re_ = edge(mb, 0, 1 if lit > 0 else -1) & (YY > ytop + 6)
        col[re_] = col[re_] * 0.35 + np.asarray(rim, F32) * 0.65
        re2 = np.roll(re_, 1 if lit > 0 else -1, 1) & mb & (DITH > 0.5) & ~re_
        col[re2] = col[re2] * 0.7 + np.asarray(rim, F32) * 0.3
    if hk: col = col * (1 - hk) + np.asarray(hazec, F32) * hk
    art[mb] = col[mb]
    return mb, cen, hws

def vine(m, lv, x0, y0, L, sway, seed, leaf_every=4):
    """A vine hanging from the canopy, swaying a little, with small leaves along it."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6)
    px, py = x0, y0
    for j in range(1, int(L)):
        f = j / L
        x = x0 + sway * math.sin(f * 2.2 + ph) * f + sway * 0.4 * f * f
        y = y0 + j
        line(m, px, py, x, y)
        if lv is not None and j % leaf_every == 0 and j < L - 2:
            s = 1 if (j // leaf_every) % 2 else -1
            xi, yi = int(round(x)), int(y)
            if 1 <= xi < AW - 2 and 0 <= yi < AH - 1:
                lv[yi, xi + s] = 1; lv[yi + 1, xi + s] = 1
                if rng.random() < 0.5 and 0 <= xi + 2 * s < AW: lv[yi + 1, xi + 2 * s] = 1
        px, py = x, y
    return px, py

def catenary(x0, y0, x1, y1, sag):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    t = np.linspace(0, 1, n)
    return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)

def liana(art, x0, y0, x1, y1, sag, th, R, lv=None, seed=0):
    """A thick liana looping between two points: twisted (lit and dark pixels alternating)."""
    xs, ys = catenary(x0, y0, x1, y1, sag)
    m = M(); hi = M()
    for i in range(len(xs) - 1):
        line(m, xs[i], ys[i], xs[i + 1], ys[i + 1], th)
        if i % 4 < 2: hi[int(np.clip(round(ys[i]), 0, AH - 1)), int(np.clip(round(xs[i]), 0, AW - 1))] = 1
    mb = m.astype(bool)
    art[mb] = R[1]
    art[edge(mb, 1, 0)] = R[3]
    art[hi.astype(bool) & mb] = R[4]
    if lv is not None:
        rng = np.random.default_rng(seed)
        for i in range(3, len(xs) - 3, 5):
            if rng.random() < 0.6:
                x, y = int(xs[i]), int(ys[i]) + th
                L = int(rng.integers(3, 9))
                for j in range(L):
                    if 0 <= y + j < AH and 0 <= x < AW: lv[y + j, x] = 1
                if 0 <= y + L < AH and 0 < x < AW - 1: lv[y + L, x - 1:x + 2] = 1
    return mb

def hut(art, G, xc, py, w, seed, hk=0.0, door=True):
    """A hut on a platform: woven walls, a tall thatched cone, a firelit doorway."""
    rng = np.random.default_rng(seed)
    hw = w // 2; wh = int(w * 0.55)
    # walls: woven reeds
    wm = M(); rect(wm, xc - hw + 1, py - wh, xc + hw - 1, py - 1)
    wb = wm.astype(bool)
    weave = ((XX + (YY // 2) % 2) % 2 == 0)
    art[wb] = np.where(weave[..., None], TH[3], TH[2])[wb]
    art[wb & (((YY - (py - wh)) % 4) == 0)] = TH[1]
    art[wb & (XX < xc - hw + 3)] = art[wb & (XX < xc - hw + 3)] * 1.18
    art[wb & (XX > xc + hw - 4)] = art[wb & (XX > xc + hw - 4)] * 0.7
    dx = xc + int(rng.integers(-2, 3))
    if door:
        dm = M(); rect(dm, dx - 2, py - wh + 3, dx + 2, py - 1); db = dm.astype(bool)
        art[db] = pick(FI, 0.42 + (YY - (py - wh + 3)) / max(1.0, wh - 3) * 0.4 + (DITH - 0.5) * 0.1)[db]
        art[py - wh + 2, dx - 3:dx + 4] = TH[0]
        glow(G, dx, py - wh / 2, 5, 5, FI[4], 0.22); light('hut door', dx, py - wh / 2)
        glow(G, dx, py + 2, 10, 3, FI[3], 0.12)
    # the roof: a cone of thatch with a ragged eave
    rh = int(w * 0.75); ey = py - wh + 1
    rm = M(); poly(rm, [(xc - hw - 4, ey), (xc + hw + 4, ey), (xc + 1, ey - rh), (xc, ey - rh)])
    rb = rm.astype(bool)
    rows = (YY - (ey - rh)) // 2
    ttt = 0.28 + (YY - (ey - rh)) / max(1.0, rh) * 0.38 + (hash2(XX // 2, rows, seed) - 0.5) * 0.22 - (XX - xc) / max(1.0, hw) * 0.12
    col = pick(TH, ttt, 0.6)
    col = np.where(((YY - ey) % 3 == 0)[..., None], col * 0.75, col)
    art[rb] = col[rb]
    art[edge(rb, 1, 0)] = TH[5]
    for x in range(int(xc - hw - 4), int(xc + hw + 5)):                       # the fringe
        ln = int(1 + hash2(x, 1, seed) * 3)
        if 0 <= x < AW: art[ey:ey + ln, x] = TH[2] if x % 2 else TH[1]
    art[ey - rh - 3:ey - rh, xc] = TH[1]                                     # the top knot
    if hk: blend(art, wb | rb, HAZE, hk)
    return dx

def platform(art, x0, x1, py, cen_x, seed, hk=0.0):
    """Planks on beams around a trunk, braced to it from below, a rope rail."""
    m = M(); rect(m, x0, py, x1, py + 2)
    br = M()
    for x in (x0 + 2, x1 - 2):
        line(br, x, py + 2, cen_x + (3 if x < cen_x else -3), py + 16)
    rect(br, x0 + 1, py + 3, x0 + 2, py + 5); rect(br, x1 - 2, py + 3, x1 - 1, py + 5)
    mb = m.astype(bool)
    art[br.astype(bool)] = TH[1]
    art[mb] = TH[3]
    art[py, x0:x1 + 1] = TH[5]
    art[mb & ((XX % 3) == 0) & (YY > py)] = TH[2]
    art[py + 2, x0:x1 + 1] = TH[0]
    # rail posts and the rope
    for x in range(x0, x1 + 1, 5): art[py - 5:py, x] = TH[2]
    xs, ys = catenary(x0, py - 5, x1, py - 5, 1.2)
    for x, y in zip(xs, ys): art[int(y), int(x)] = TH[4]
    if hk: blend(art, mb, HAZE, hk)

def bridge(art, x0, y0, x1, y1, sag, hk=0.0, R=TH):
    """A rope bridge: a deck of slats on two ropes, hand ropes above, stays between them."""
    xs, ys = catenary(x0, y0, x1, y1, sag)
    hx_, hy_ = catenary(x0, y0 - 6, x1, y1 - 6, sag * 0.75)
    m = M()
    for i, (x, y) in enumerate(zip(xs, ys)):
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < AW and 0 <= yi < AH - 1:
            art[yi, xi] = R[4] if i % 3 else R[2]
            art[yi + 1, xi] = R[1]
            m[yi:yi + 2, xi] = 1
            if i % 4 == 0:
                hyi = int(round(hy_[min(i, len(hy_) - 1)]))
                art[min(hyi, yi):yi, xi] = R[2] * 0.8 + art[min(hyi, yi):yi, xi] * 0.2
    for x, y in zip(hx_, hy_):
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < AW and 0 <= yi < AH: art[yi, xi] = R[3]
    if hk: blend(art, m, HAZE, hk)

def torch(art, G, x, y, k=0.32, refl=0.0):
    """A torch on a pole: a small flame, a hot core, its glow."""
    x, y = int(x), int(y)
    art[y:y + 7, x] = TH[2]; art[y, x - 1:x + 2] = TH[1]
    art[y - 1, x - 1:x + 2] = FI[3]; art[y - 2, x - 1:x + 2] = FI[4]; art[y - 2, x] = FI[6]
    art[y - 3, x] = FI[5]; art[y - 4, x + (1 if (x + y) % 2 else 0)] = FI[3]
    glow(G, x, y - 2, 4, 4, FI[5], k); glow(G, x, y - 1, 14, 12, FI[3], k * 0.32)
    if refl: glow(G, x, HZ + (HZ - y) * 0.9 + 4, 5, 12, FI[3], k * refl)
    light('torch', x, y - 2)

# ------------------------------------------------------------------------------------------------
# near plants
# ------------------------------------------------------------------------------------------------
def big_leaf(art, x, y, L, Wd, ang, R, seed, droop=0.35, stalk=None):
    """An elephant-ear leaf: a heart-shaped blade with two lobes at its foot and a pointed tip, on a
    midrib that droops toward the tip; the upper half lit, the lower in shade, veins out from the rib."""
    ca, sa = math.cos(ang), math.sin(ang)
    rib = []
    for i in range(17):
        t = i / 16.0; d = t * L
        rib.append((x + ca * d, y - sa * d + droop * L * t * t))
    left, right = [], []
    for i in range(17):
        t = i / 16.0
        j0, j1 = max(0, i - 1), min(16, i + 1)
        tx_, ty_ = rib[j1][0] - rib[j0][0], rib[j1][1] - rib[j0][1]
        n_ = math.hypot(tx_, ty_) or 1.0
        nx, ny = -ty_ / n_, tx_ / n_                                    # the normal, turning with the rib
        wv = Wd * (0.5 + 0.5 * math.sin(math.pi * min(1.0, 0.2 + t * 1.1))) * (1 - t) ** 0.55
        left.append((rib[i][0] + nx * wv, rib[i][1] + ny * wv)); right.append((rib[i][0] - nx * wv, rib[i][1] - ny * wv))
    tx0, ty0 = (rib[1][0] - rib[0][0]), (rib[1][1] - rib[0][1]); n0 = math.hypot(tx0, ty0) or 1.0
    tx0, ty0 = tx0 / n0, ty0 / n0
    lobeL = (rib[0][0] - tx0 * Wd * 0.45 - ty0 * Wd * 0.4, rib[0][1] - ty0 * Wd * 0.45 + tx0 * Wd * 0.4)
    lobeR = (rib[0][0] - tx0 * Wd * 0.45 + ty0 * Wd * 0.4, rib[0][1] - ty0 * Wd * 0.45 - tx0 * Wd * 0.4)
    a = M(); poly(a, [rib[0], lobeL] + left[1:] + rib[::-1]); b = M(); poly(b, [rib[0], lobeR] + right[1:] + rib[::-1])
    ab, bb = a.astype(bool), b.astype(bool)
    up = ab if (left[8][1] < right[8][1]) else bb                    # the upper half catches the light
    lo = bb if up is ab else ab
    lo = lo & ~up
    art[up] = pick(R, 0.6 + (noise(seed, 4, 4) - 0.5) * 0.1, 0.6)[up]
    art[lo] = pick(R, 0.3 + (noise(seed + 1, 4, 4) - 0.5) * 0.1, 0.6)[lo]
    vm = M()
    for i in range(1, 15, 2):
        px, py = rib[i]
        for side in (left, right):
            ex, ey = side[min(16, i + 2)]
            mx_, my_ = (px + ex) / 2 + (rib[min(16, i + 2)][0] - px) * 0.3, (py + ey) / 2 + (rib[min(16, i + 2)][1] - py) * 0.3
            line(vm, px, py, mx_, my_); line(vm, mx_, my_, px + (ex - px) * 0.9, py + (ey - py) * 0.9)
    vb = vm.astype(bool) & (ab | bb)
    art[vb & up] = R[min(len(R) - 1, 5)] * 0.5 + art[vb & up] * 0.5
    art[vb & lo] = R[2] * 0.6 + art[vb & lo] * 0.4
    rm = M()
    for i in range(16): line(rm, rib[i][0], rib[i][1], rib[i + 1][0], rib[i + 1][1])
    art[rm.astype(bool)] = R[min(len(R) - 1, 7)]
    full = ab | bb
    art[edge(full, -1, 0) & full] = R[0]
    art[edge(full, 1, 0) & full] = R[min(len(R) - 1, 7)]
    if stalk is not None:
        sm = M(); line(sm, stalk[0], stalk[1], rib[0][0], rib[0][1], 2 if L > 30 else 1)
        sb = sm.astype(bool) & ~full; art[sb] = R[2]; art[edge(sb, 0, 1) & sb] = R[5]
    return full

def fern(m, hi, x, y, L, ang, curl, rng, pinna=1.0, every=1):
    """A fern frond: an arched spine, leaflets that shorten toward the tip (every n-th step)."""
    px, py = x, y; a = ang
    n = int(L / 2)
    for i in range(n):
        f = i / n
        a += curl / n
        nx, ny = px + math.cos(a) * 2, py - math.sin(a) * 2
        line(m, px, py, nx, ny)
        ln = (1 - f) * L * 0.22 * pinna + 1
        if i % every:
            if hi is not None and every > 1: line(hi, px, py, nx, ny)
            px, py = nx, ny; continue
        for s in (1, -1):
            ex = nx + math.cos(a + s * 1.15) * ln; ey = ny - math.sin(a + s * 1.15) * ln + ln * 0.25
            line(m, nx, ny, ex, ey)
            if s == 1 and hi is not None: hi[int(np.clip(ny, 0, AH - 1)), int(np.clip(nx, 0, AW - 1))] = 1
        px, py = nx, ny

def fall(art, G, x0, y0, y1, w, seed, spread=4):
    """A waterfall: columns of water of different tone, light streaks running down them in broken
    lengths, darker sides; it widens a little as it falls."""
    m = np.zeros((AH, AW), bool)
    for y in range(int(y0), int(y1)):
        f = (y - y0) / max(1.0, y1 - y0)
        a, b = int(round(x0 - spread * f * 0.5)), int(round(x0 + w - 1 + spread * f * 0.5))
        m[y, max(0, a):min(AW, b + 1)] = True
    u = np.clip((XX - x0) / max(1.0, w - 1), -0.3, 1.3)
    colt = hash2(XX // 2, 0, seed)
    seg = hash2(XX, (YY + (hash2(XX, 1, seed) * 60).astype(int)) // (4 + (XX % 3) * 2), seed + 1)
    core = 1 - np.abs(u - 0.45) * 1.5
    t = 0.18 + colt * 0.22 + core * 0.3 + (seg > 0.62) * 0.18 + (seg > 0.88) * 0.2
    t = t + (1 - np.clip((YY - y0) / 5.0, 0, 1)) * 0.3
    art[m] = pick(WATER, t, 0.7)[m]
    art[edge(m, 0, 1)] = WATER[1]; art[edge(m, 0, -1)] = WATER[0]
    glow(G, x0 + w / 2, (y0 + y1) / 2, w * 1.4 + 2, (y1 - y0) / 2.2, hx('#8ad8d0'), 0.12)
    return m

def flowers(art, G, pts, rng, kind):
    """Small blooms on stems: red-orange heliconia bracts (kind 0) or glowing pink blooms (kind 1)."""
    for (x, y) in pts:
        sm = M(); line(sm, x + rng.uniform(-6, 6), AH + 2, x, y + 1); art[sm.astype(bool)] = LEAF[3]
    if kind == 0:
        C = hexs('#5a0e14', '#a01e22', '#e0482a', '#ffb040')
        for (x, y) in pts:
            x, y = int(x), int(y)
            for j in range(4):
                xx = x + (1 if j % 2 else -1); yy = y + j * 2
                if 1 <= xx < AW - 2 and 0 <= yy < AH - 1:
                    art[yy, xx - 1:xx + 1] = C[2]; art[yy + 1, xx - 1:xx + 1] = C[1]; art[yy, xx + (1 if j % 2 else -2)] = C[3]
            if 0 <= x < AW and 0 <= y - 2 < AH: art[y - 2:y, x] = C[0]
    else:
        C = hexs('#4a1440', '#9a2a7a', '#e05aa8', '#ffb0e0', '#fff0fa')
        for (x, y) in pts:
            x, y = int(x), int(y)
            if not (2 <= x < AW - 2 and 2 <= y < AH - 2): continue
            art[y - 1, x] = C[3]; art[y + 1, x] = C[2]; art[y, x - 1] = C[2]; art[y, x + 1] = C[3]
            art[y, x] = C[4]; art[y + 1, x + 1] = C[1]; art[y + 1, x - 1] = C[1]
            glow(G, x, y, 3, 3, hx('#ff70c0'), 0.08)

# ------------------------------------------------------------------------------------------------
# the plate
# ------------------------------------------------------------------------------------------------
def jungle():
    rng = np.random.default_rng(101)
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)

    # --- the sky through the canopy: night above, a cool teal glow low over the gorge ------------
    t = np.clip(YY / HZ, 0, 1)
    low = np.exp(-((XX - WX) / 240.0) ** 2 - ((YY - (HZ - 40)) / 110.0) ** 2)
    art[:] = pick(SKY, t ** 1.5 * 0.72 + low * 0.3)
    for _ in range(150):
        x = int(rng.integers(150, 620)); y = int(rng.integers(8, 90))
        art[y, x] = hexs('#5a7a86', '#8aa8b0', '#cfe4e6')[int(rng.integers(3))] * rng.uniform(0.5, 0.9)
    # thin cloud bars, lit from the moon below them
    n = noise(5, 80, 5) * 0.7 + noise(6, 20, 3) * 0.3
    cl = (n > 0.64) & (YY > 30) & (YY < 110)
    art[cl] = pick(hexs('#0a121c', '#0e1822', '#13202a', '#1a2a32'), (n - 0.64) * 3 + t * 0.6)[cl]
    u = cl & ~np.roll(cl, -1, 0) & (DITH < 0.7)
    art[u] = art[u] * 0.4 + hx('#4a7472') * 0.6
    moon(art, G, MX, MY, 9, hexs('#5a6e70', '#7e9494', '#a8bcb8', '#cfe0da', '#eef8f2'), 17, halo=MOONC)
    glow(G, MX, MY, 40, 40, hx('#7aa8a4'), 0.06)
    light('moon', MX, MY)

    # --- the far forest: emergent crowns over a sea of canopy, deep in haze ---------------------
    far = []
    x = -10
    while x < AW + 10:
        cy = HZ - 52 - noise1(41, 60)[int(np.clip(x, 0, AW - 1))] * 26
        far += crown_discs(rng, x, cy, 18, 10, 4, 5, 10, off=0.05)
        x += int(rng.integers(10, 18))
    T, D = clumps(sorted(far, key=lambda d: d[1]), 3)
    m = ~np.isnan(T)
    T[m & (YY > HZ - 50)] = T[m & (YY > HZ - 50)]
    filled = m | ((YY > HZ - 40) & (YY < HZ))
    T = np.where(filled & np.isnan(T), 0.3, T)
    paint_clumps(art, T, D & m, LEAF, base=0.05, span=0.55, hazec=hx('#294a4c'), hk=0.62, sparkle=False)
    # a few tall emergents breaking the line
    em = []
    for (x, y, h) in ((150, 92, 0), (262, 86, 0), (560, 82, 0), (640, 94, 0), (700, 88, 0)):
        tm = M(); rect(tm, x - 1, y, x + 1, HZ); line(tm, x, y + 14, x - 8, y + 4); line(tm, x, y + 10, x + 9, y + 2)
        blend(art, tm, hx('#1e3a3e'), 1.0)
        em += crown_discs(rng, x, y, 26, 7, 9, 5, 9, off=0.08)
    T, D = clumps(em, 4)
    paint_clumps(art, T, D, LEAF, base=0.05, span=0.6, hazec=hx('#2a4c4e'), hk=0.55, sparkle=False)
    mist(art, HZ - 44, 18, MIST, 0.42, 7, sx=90)

    # --- the cliff, its caves and the waterfall -------------------------------------------------
    cx0, cx1 = 286, 536
    prof = 66 + noise1(51, 30) * 22 + noise1(52, 7) * 6
    prof = prof + np.clip(np.abs(XX[0] - (cx0 + cx1) / 2) - 100, 0, None) ** 1.25 * 0.9   # falls off at the ends
    notch = (XX[0] > WX - 12) & (XX[0] < WX + 12)
    prof[notch] = prof[notch] + 5 - np.abs(XX[0][notch] - WX) * 0.2                       # the notch
    cm = (YY >= prof[None, :]) & (YY < HZ - 6)
    # faces: steps of light by a slanted noise, strata lines and cracks
    face = noise(53, 18, 26) * 0.6 + noise(54, 6, 9) * 0.4
    sl = (XX - (YY - prof[None, :]) * 0.35)
    ct = 0.42 + (face - 0.5) * 0.5 - np.clip((YY - prof[None, :]) / 140.0, 0, 1) * 0.2 - (XX > WX) * 0.06
    ct = ct + 0.12 * np.exp(-((XX - WX) / 34.0) ** 2) * (YY > 90)                        # the fall's light on the rock
    col = pick(ROCK, ct, 0.8)
    strata = (((YY + (noise(55, 20, 6) * 6).astype(int)) % 11) == 0) & (DITH > 0.2)
    col[strata] = col[strata] * 0.62
    col[np.roll(strata, 1, 0)] = col[np.roll(strata, 1, 0)] * 1.25
    cr_ = (((sl + (noise(56, 4, 12) * 8)).astype(int) % 23) == 0) & (hash2(XX // 23, YY // 9, 5) > 0.45)
    col[cr_] = ROCK[0]
    blend_c = col * 0.86 + hx('#24404a') * 0.14
    art[cm] = blend_c[cm]
    art[cm & ~np.roll(cm, 1, 0)] = ROCK[6]
    # caves: arched mouths with firelight inside, ledges under them, a ladder between
    caves = [(316, 109, 7, 10), (352, 130, 5, 8), (468, 121, 6, 9)]
    for (x, yb, hw, hh) in caves:
        am = M(); arch(am, x, yb, hw, hh * 0.45, hh * 0.6, power=2.4); ab = am.astype(bool)
        fr = cv2.dilate(am, np.ones((3, 3), np.uint8)).astype(bool) & ~ab
        art[fr] = ROCK[1]
        r = np.hypot((XX - x) / (hw * 1.1), (YY - yb) / (hh * 1.2))
        art[ab] = pick(FI, 0.95 - r * 0.85, 0.8)[ab]
        art[ab & (YY < yb - hh * 0.6)] = art[ab & (YY < yb - hh * 0.6)] * 0.55
        # a figure by the fire in the big one
        if hw >= 7: art[yb - 6:yb, x + 2] = FI[0] * 0.6; art[yb - 7, x + 2] = FI[0] * 0.6; art[yb - 5:yb - 1, x + 3] = FI[0] * 0.6
        art[yb:yb + 2, x - hw - 5:x + hw + 6] = ROCK[5]; art[yb + 2, x - hw - 5:x + hw + 6] = ROCK[1]
        art[yb, x - hw:x + hw + 1] = FI[3] * 0.7 + ROCK[5] * 0.3                            # fire on the lip
        glow(G, x, yb - hh * 0.4, hw * 1.1, hh * 0.7, FI[4], 0.36); glow(G, x, yb, hw * 3, 5, FI[3], 0.14)
        light('cave fire', x, yb - hh * 0.4)
    ld = M()
    for lx in (336, 340): rect(ld, lx, 110, lx, 130)
    for ly in range(112, 130, 3): rect(ld, 336, ly, 340, ly)
    art[ld.astype(bool)] = TH[3]
    # vegetation on top of the cliff and hanging down its face
    top = []
    for x in range(cx0 - 30, cx1 + 30, 6):
        if abs(x - WX) < 10: continue
        y = prof[int(np.clip(x, 0, AW - 1))]
        top += crown_discs(rng, x, y - 2, 8, 3, 2, 4, 8, off=0.06)
    T, D = clumps(top, 6)
    paint_clumps(art, T, D, LEAF, base=0.06, span=0.65, hazec=hx('#22403e'), hk=0.42, seed=6)
    cv = M(); cl_ = M()
    for x in range(cx0 - 20, cx1 + 20, 3):
        if abs(x - WX) < 14 or hash2(x, 3, 9) < 0.45: continue
        y0 = prof[int(np.clip(x, 0, AW - 1))] + 2
        vine(cv, cl_, x, y0, rng.uniform(6, 34), rng.uniform(-1, 1), int(x) + 7, 3)
    blend(art, cv, hx('#16302c'), 1.0); blend(art, cl_, hx('#24443a'), 1.0)

    # the waterfall: a wide fall from the notch, a thin one to its right
    ftop = int(prof[WX]) - 1
    fall(art, G, WX - 9, ftop, HZ - 13, 19, 61, spread=8)
    for i, xx in enumerate(range(WX - 10, WX + 11)):                        # the lip, curving over
        art[ftop - 1, xx] = WATER[4] if 1 < i < 19 else WATER[2]
        art[ftop, xx] = WATER[6] if (i % 4) else WATER[5]
    tx_ = 486; ttop = int(prof[tx_]) + 1
    fall(art, G, tx_, ttop, HZ - 12, 3, 62, spread=1)
    light('waterfall', WX, (ftop + HZ - 13) / 2)

    # the gorge's river below the falls, between dark banks
    rv = (YY >= HZ - 13) & (YY < HZ - 4) & (XX > 210) & (XX < 600)
    rt = 0.15 + np.exp(-((XX - WX) / 60.0) ** 2) * 0.55 + (noise(63, 30, 2) - 0.5) * 0.2
    art[rv] = pick(WATER[:5], rt * 0.9, 0.9)[rv]
    for _ in range(140):
        y = int(rng.integers(HZ - 12, HZ - 4)); x = int(rng.integers(215, 595)); ln = int(rng.integers(2, 8))
        w_ = math.exp(-((x - WX) / 70.0) ** 2)
        art[y, x:x + ln] = WATER[5] * (0.5 + 0.5 * w_) if rng.random() < 0.3 + 0.6 * w_ else WATER[1]
    # foam and spray at the foot: piled puffs, lit on top
    fo = [(WX + rng.normal(0, 9), HZ - 12 + rng.uniform(-3, 2), rng.uniform(2, 5), 0.1) for _ in range(26)]
    fo.sort(key=lambda d: d[1])
    T, D = clumps(fo, 63, lobes=(4, 6))
    paint_clumps(art, T, D, WATER, base=0.25, span=0.85, sparkle=False)
    for _ in range(160):
        fx = WX + rng.normal(0, 12); fy = HZ - 12 + abs(rng.normal(0, 2.0)) - abs(rng.normal(0, 4)) * 0.6
        if 0 <= int(fx) < AW and 0 <= int(fy) < AH: art[int(fy), int(fx)] = WATER[int(rng.integers(4, 7))]
    sp = np.exp(-((XX - WX) / 26.0) ** 2 - ((YY - (HZ - 16)) / 10.0) ** 2) * (0.5 + 0.5 * noise(64, 8, 5))
    art[:] = art * (1 - sp[..., None] * 0.75) + hx('#a8d8d2')[None, None, :] * sp[..., None] * 0.75
    glow(G, WX, HZ - 14, 30, 10, hx('#9ae0d8'), 0.24)
    lamp(G, WX, HZ - 14, 14, hx('#7ad0c8'), 0.0, refl=0.4)
    light('waterfall', WX, HZ - 13)
    # rocks along both banks
    rk = M()
    for x in range(180, 640, 7):
        if abs(x - WX) < 8: continue
        w_ = int(rng.integers(4, 10)); h_ = int(rng.integers(2, 5))
        cv2.ellipse(rk, (x, HZ - 3), (w_, h_), 0, 180, 360, 1, -1)
        if rng.random() < 0.35: cv2.ellipse(rk, (x + 3, HZ - 13), (w_ - 1, h_), 0, 180, 360, 1, -1)
    rkb = rk.astype(bool)
    art[rkb] = pick(ROCK, 0.3 + (hash2(XX // 4, YY // 2, 3) - 0.5) * 0.3, 0.6)[rkb]
    art[edge(rkb, 1, 0)] = ROCK[6] * 0.7 + hx('#9ae0d8') * 0.3 * (1.0)
    mist(art, HZ - 10, 9, hx('#4e7c78'), 0.5, 8, sx=80)

    # --- the nearer forest wings left and right (in front of the cliff's ends) ------------------
    wing = []
    for x in range(-10, 318, 8):
        lift = max(0, x - 250) * 0.5
        for row, dy in enumerate((-58, -38, -20)):
            wing += crown_discs(rng, x, HZ + dy + lift + abs(x - 150) * 0.05 + rng.normal(0, 5), 16, 8, 2, 6, 12, off=0.03 - row * 0.05)
    for x in range(506, AW + 10, 8):
        lift = max(0, 570 - x) * 0.5
        for row, dy in enumerate((-60, -40, -20)):
            wing += crown_discs(rng, x, HZ + dy + lift + abs(x - 640) * 0.05 + rng.normal(0, 5), 16, 8, 2, 6, 12, off=0.03 - row * 0.05)
    wing.sort(key=lambda d: d[1])
    T, D = clumps(wing, 8)
    paint_clumps(art, T, D, LEAF, base=0.04, span=0.6, hazec=hx('#1f3c3c'), hk=0.4, seed=8)
    mist(art, HZ - 22, 12, MIST, 0.36, 9, sx=70)

    # --- the tribe: trunks with platforms, huts, rope bridges and torches -----------------------
    mids = [(206, 11, 109, 3), (262, 8, 104, 2), (536, 11, 112, 3), (590, 9, 108, 2)]
    tk = {}
    for (x, w, py, fins) in mids:
        mb, cen, hws = trunk(art, x, w, 0, HZ - 3, 200 + x, hk=0.38, fins=fins, tone=0.06, lit=1)
        tk[x] = (cen, hws)
    # bridges first (they run behind the huts), then the platforms and huts
    bridge(art, 206 + 22, 109 - 1, 262 - 12, 104 - 1, 7, hk=0.25)
    bridge(art, 536 + 20, 112 - 1, 590 - 15, 108 - 1, 6, hk=0.25)
    bridge(art, 262 + 13, 104 + 1, 316 - 12, 109, 10, hk=0.3)            # to the cave's ledge
    bridge(art, 468 + 11, 121, 536 - 16, 112 - 1, 7, hk=0.3)
    huts = [(206, 109, -6, 28, 26), (262, 104, 0, 22, 20), (536, 112, 2, 28, 26), (590, 108, 0, 22, 20)]
    for (x, py, ho, pw, hw_) in huts:
        platform(art, x - pw // 2, x + pw // 2, py, x, x, hk=0.2)
        hut(art, G, x + ho, py, hw_, x + 5, hk=0.18)
    torch(art, G, 206 - 15, 109 - 7, 0.34); torch(art, G, 262 + 9, 104 - 7, 0.3)
    torch(art, G, 536 + 15, 112 - 7, 0.34); torch(art, G, 590 - 11, 108 - 7, 0.3)
    torch(art, G, 384, HZ - 14, 0.3, refl=0.3); torch(art, G, 437, HZ - 16, 0.3, refl=0.3)   # by the river
    # a few hanging rope ladders down from the platforms
    for (x, py) in ((206 + 10, 112), (590 - 8, 111)):
        for yy in range(py, HZ - 6):
            art[yy, x] = TH[2]; art[yy, x + 3] = TH[2]
            if yy % 3 == 0: art[yy, x:x + 4] = TH[3]
    mist(art, HZ - 4, 8, hx('#3a5e5a'), 0.35, 10, sx=80)

    # --- the far canopy over the top, hazed (behind the hanging vines) --------------------------
    bc = []
    for x in range(-10, AW + 10, 7):
        gap = math.exp(-((x - 370) / 120.0) ** 2)
        y = 12 + (1 - gap) * 24 - gap * 26 + rng.normal(0, 4)
        bc += crown_discs(rng, x, y, 12, 8, 2, 8, 15, off=0.04)
    bc.sort(key=lambda d: d[1])
    T, D = clumps(bc, 10)
    paint_clumps(art, T, D, LEAF, base=0.05, span=0.7, hazec=hx('#1a3234'), hk=0.32, seed=10)

    # --- the floor: a mossy clearing, packed earth, a little moonlight in the middle ------------
    d, Z, X = persp()
    fl = YY >= HZ
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    vn = vnoise(X / 300.0, Z / 220.0, 3) * 0.65 + vnoise(X / 90.0, Z / 70.0, 4) * 0.35
    vis = np.clip((d - 3) / 10.0, 0, 1)                                    # no detail where it would alias
    mossm = fl & (vn > 0.56) & (vis > 0.5)
    mossm &= ~((np.abs(XX - CX) < 120 + (YY - HZ) * 0.6) & (YY > HZ + 40))     # the near middle stays bare
    pool = np.exp(-((XX - (CX + 10)) / 280.0) ** 2 - ((YY - (HZ + 40)) / 70.0) ** 2)
    tt = 0.5 - s * 0.22 + (noise(65, 40, 7) - 0.5) * 0.08 + (noise(66, 6, 2) - 0.5) * 0.05 + pool * 0.04
    base = pick(EA, tt)
    mcol = pick(MOSS[:6], tt * 1.0 + 0.02 + (vn - 0.56) * 0.5)
    base[mossm] = mcol[mossm]
    mrim = mossm & ~np.roll(mossm, 1, 0) & (YY > HZ + 6)
    base[mrim] = base[mrim] * 0.7 + MOSS[5] * 0.3
    mlow = ~mossm & np.roll(mossm, 1, 0) & fl & (YY > HZ + 10)
    base[mlow] = base[mlow] * 0.72
    tuft = np.roll(mrim, -1, 0) & (hash2(XX, YY, 21) > 0.55) & ~mossm & (YY > HZ + 8)    # blades of moss over its edge
    base[tuft] = MOSS[3] * 0.8 + base[tuft] * 0.2
    tuft2 = np.roll(tuft, -1, 0) & (hash2(XX, YY, 22) > 0.6) & (YY > HZ + 30)
    base[tuft2] = MOSS[2] * 0.7 + base[tuft2] * 0.3
    # pebbles and fallen leaves
    peb = fl & (hash2(XX, YY, 7) > 0.993) & (YY > HZ + 8)
    base[peb] = EA[7]; base[np.roll(peb, 1, 0) & fl] = EA[1]
    lf = fl & (hash2(XX // 2, YY, 9) > 0.997) & (YY > HZ + 6)
    base[lf] = hx('#5a3a1c')
    base[fl] = base[fl] * (1 - 0.14 * s[fl])[:, None] + hx('#0c1820') * (0.14 * s[fl])[:, None]
    base += (hx('#3a6460') * 0.35)[None, None, :] * (np.exp(-(YY - HZ) / 18.0) * fl)[..., None]
    art = mirror(art, base, lambda dd: 0.2 - 0.16 * min(1, dd / 40.0), dark=0.6, stretch=0.8, ripple=0.8, seed=11)
    dashes(art, 70, EA[7], 71, HZ + 6, AH - 20, k=0.2, lmin=2, lmax=10)
    dashes(art, 30, hx('#4a7a70'), 72, HZ + 2, HZ + 50, k=0.18, lmin=3, lmax=12)
    # a fringe of low ferns and bushes along the far edge of the clearing, in clusters
    ff = M(); fh = M(); bush = []
    x = -6
    while x < AW + 6:
        near_fall = abs(x - WX) < 40
        if not near_fall or rng.random() < 0.3:
            bush += crown_discs(rng, x, HZ - 1, 7, 2, int(rng.integers(2, 5)), 2.5, 5.5 if not near_fall else 3.5, off=0.0)
        if rng.random() < 0.45 and not near_fall:
            for _ in range(int(rng.integers(2, 4))):
                fern(ff, fh, x + rng.normal(0, 3), HZ + 1, rng.uniform(9, 15), rng.uniform(1.3, 1.85), rng.uniform(-0.7, 0.7), rng, 1.2)
        x += int(rng.integers(7, 15))
    bush.sort(key=lambda d: d[1])
    T, D = clumps(bush, 77)
    paint_clumps(art, T, D, LEAF, base=0.05, span=0.55, hazec=hx('#1e3836'), hk=0.3, seed=77)
    ffb = ff.astype(bool)
    art[ffb] = pick(LEAF, 0.24 + (hash2(XX, YY, 2) - 0.5) * 0.1)[ffb] * 0.7 + hx('#1e3836') * 0.3
    art[fh.astype(bool) & ffb] = LEAF[5] * 0.7 + hx('#2a4a46') * 0.3
    # --- stones and roots on the clearing, at its sides -----------------------------------------
    stn = M(); st_hi = M()
    for _ in range(26):
        y = int(rng.uniform(HZ + 8, AH - 30)); sc = 1 + (y - HZ) / 26.0
        x = int(rng.uniform(100, 660))
        if abs(x - CX) < 150 + (y - HZ) * 0.8 and rng.random() < 0.85: continue
        w_, h_ = int(rng.uniform(1.5, 3.2) * sc), int(rng.uniform(0.7, 1.4) * sc)
        cv2.ellipse(stn, (x, y), (max(1, w_), max(1, h_)), 0, 0, 360, 1, -1)
        cv2.ellipse(st_hi, (x - 1, y - max(1, h_) // 2), (max(1, w_ - 1), max(1, h_ // 2)), 0, 180, 360, 1, -1)
        art[y + max(1, h_):y + max(1, h_) + 1, x - w_:x + w_ + 1] *= 0.55
    sb_ = stn.astype(bool)
    art[sb_] = pick(ROCK, 0.3 + (hash2(XX // 3, YY // 2, 4) - 0.5) * 0.2, 0.6)[sb_]
    art[st_hi.astype(bool) & sb_] = ROCK[5]
    art[sb_ & np.roll(edge(sb_, 1, 0), 0, 0)] = ROCK[6]
    mo = sb_ & (hash2(XX // 2, YY, 5) > 0.6) & ~np.roll(sb_, 2, 0)
    art[mo] = MOSS[4]

    # --- the near giants: buttressed trunks framing the field ------------------------------------
    nears = [(24, 30, HZ + 30, 3, -0.02, -1), (128, 22, HZ + 14, 3, 0.03, -1),
             (642, 24, HZ + 16, 3, -0.03, 1), (738, 32, HZ + 32, 3, 0.02, 1)]
    roots = M(); roots_hi = M()
    near_geo = []
    for (x, w, yb, fins, ln, lit) in nears:
        _, cen_, hws_ = trunk(art, x, w, -2, yb, 300 + x, fins=fins, lean=ln, lit=lit, tone=-0.02, flare=1.15, rim=hx('#4a7a74'))
        near_geo.append((cen_, hws_))
        # surface roots snaking out over the floor
        for k in range(3):
            side = 1 if (x < CX) else -1
            if k == 2: side = -side
            px, py = x + side * w * 0.8, yb - 1
            ang = (0.1 + 0.35 * k) * side
            for i in range(int(rng.integers(8, 14))):
                nx = px + side * rng.uniform(4, 9) * (1 + (py - HZ) / 60.0); ny = py + rng.uniform(-0.5, 2.5) + k * 0.8
                th = max(1, int(2.5 - i * 0.2 + (py - HZ) / 40.0))
                line(roots, px, py, nx, ny, th)
                line(roots_hi, px, py - th // 2 - 0.5, nx, ny - th // 2 - 0.5)
                px, py = nx, ny
    rb = roots.astype(bool) & (YY >= HZ - 2)
    art[np.roll(rb, 1, 0) & ~rb & (YY > HZ)] *= 0.55                          # their shadow
    art[rb] = pick(BARK, 0.36 + (hash2(XX // 3, YY, 2) - 0.5) * 0.2, 0.6)[rb]
    art[roots_hi.astype(bool) & rb] = BARK[6]
    art[rb & (noise(81, 4, 3) > 0.62)] = MOSS[3]
    # strangler vines wrapping the near trunks
    sv = M()
    for (x, w, yb, _, ln, lit), (cen, hws) in zip(nears, near_geo):
        y0 = int(rng.uniform(40, 70)); turn = rng.uniform(26, 34)
        for i in range(0, 120):                                   # a spiral: only its front strokes show
            yy = y0 + i; ph = ((i / turn) % 1.0)
            if ph > 0.75: continue
            xx = cen[yy] - hws[yy] + 2 * hws[yy] * ph / 0.75
            sv[yy:yy + 2, int(round(xx)):int(round(xx)) + 2] = 1
    svb = sv.astype(bool)
    art[svb] = BARK[3]; art[edge(svb, 0, 1) & svb] = BARK[6]; art[edge(svb, -1, 0) & svb] = BARK[0]

    # --- the near canopy across the top and its hanging vines and lianas -----------------------
    nc = []
    for x in range(-10, AW + 10, 6):
        gap = math.exp(-((x - 370) / 105.0) ** 2)
        y = 2 + (1 - gap) * 18 - gap * 24 + rng.normal(0, 3)
        if x < 170 or x > 600: y += 6
        nc += crown_discs(rng, x, y, 10, 8, 2, 9, 17, off=0.0)
    for (x, w, *_r) in nears:                                                 # the crowns over the giants
        nc += crown_discs(rng, x, 22, 40, 14, 10, 9, 16, off=-0.02)
    nc.sort(key=lambda d: d[1])
    T, D = clumps(nc, 12)
    paint_clumps(art, T, D, LEAF, base=0.0, span=0.62, seed=12)
    # hanging vines: many thin ones, a few long ones down into the upper field
    vm = M(); vl = M()
    for x in range(-4, AW + 4, 4):
        if hash2(x, 7, 3) < 0.35 or abs(x - MX) < 12: continue
        gap = math.exp(-((x - 370) / 130.0) ** 2)
        y0 = 6 + (1 - gap) * 14 - gap * 20
        L = rng.uniform(10, 60) * (1.2 if (x < 200 or x > 560) else 0.8)
        if hash2(x, 2, 5) > 0.9: L = rng.uniform(80, 130)
        vine(vm, vl, x + rng.uniform(-1, 1), max(0, y0), L, rng.uniform(-2, 2), x + 999, int(rng.integers(3, 6)))
    vb_ = vm.astype(bool); vlb = vl.astype(bool)
    art[vb_] = LEAF[2]; art[edge(vb_, 0, 1) & vb_ & (DITH > 0.4)] = LEAF[4]
    art[vlb] = LEAF[4]; art[vlb & (hash2(XX, YY, 6) > 0.6)] = LEAF[6]
    # thick lianas: loops from crown to crown, good for a swing
    LI = hexs('#06080a', '#0e1210', '#181c18', '#262a22', '#3a3c2e')
    lv = M()
    for (a, b, sag, th) in (((40, 10), (150, 22), 46, 2), ((128, 30), (236, 14), 58, 2), ((236, 14), (318, 4), 30, 1),
                            ((430, 4), (530, 18), 40, 1), ((530, 18), (648, 28), 62, 2), ((640, 24), (744, 12), 40, 2),
                            ((90, 20), (170, 40), 34, 1), ((600, 30), (700, 18), 30, 1)):
        liana(art, a[0], a[1], b[0], b[1], sag, th, LI, lv, seed=a[0])
    # long single lianas hanging straight down to swing on
    for (x, L) in ((176, 150), (300, 112), (468, 104), (606, 146)):
        lm = M(); vine(lm, None, x, 8, L, 1.5, x, 99)
        lb = lm.astype(bool); art[lb] = LI[2]; art[edge(lb, 0, 1) & lb] = LI[4]
        art[int(8 + L - 2):int(8 + L + 1), x - 1:x + 2] = LI[3]                 # a knot at its end
    lvb = lv.astype(bool); art[lvb] = LEAF[3]; art[lvb & (hash2(XX, YY, 8) > 0.6)] = LEAF[5]
    # big leaves hanging from the canopy at the top corners
    for (x, y, L, W_, a) in ((60, 34, 34, 11, -1.25), (100, 46, 28, 9, -1.0), (160, 30, 24, 8, -1.45),
                             (700, 36, 34, 11, -1.9), (660, 46, 28, 9, -2.1), (598, 34, 24, 8, -1.65)):
        big_leaf(art, x, y, L, W_, a, LEAF, int(x), droop=0.1)

    # --- foreground plants in the lower corners -------------------------------------------------
    PL = hexs('#020504', '#061008', '#0a180c', '#0f2210', '#152e16', '#1c3a1c', '#264a22', '#335c2a', '#467038')
    fm = M(); fh2 = M()
    for (x, n) in ((40, 5), (96, 6), (146, 5), (612, 5), (662, 6), (718, 5)):
        for _ in range(n):
            out = -1 if x < CX else 1                                  # arching out of the picture
            a = math.pi / 2 - out * rng.uniform(-0.15, 0.55)
            fern(fm, fh2, x + rng.normal(0, 6), AH + 2, rng.uniform(30, 58), a, -out * rng.uniform(0.3, 0.9), rng, 0.8, every=2)
    fmb = fm.astype(bool)
    art[fmb] = pick(PL, 0.38 + (hash2(XX, YY, 3) - 0.5) * 0.14 + (AH - YY) / 240.0)[fmb]
    art[fh2.astype(bool) & fmb] = PL[7]
    # elephant-ear leaves: big blades on stalks, the field's corners only
    leaves = [(30, AH + 2, 44, 60, 21, 0.3, 0.3), (74, AH + 2, 20, 64, 22, 0.72, 0.45), (128, AH + 2, 2, 46, 16, 1.08, 0.5), (164, AH + 2, -10, 34, 12, 1.25, 0.5),
              (728, AH + 2, 44, 60, 21, 2.84, 0.3), (684, AH + 2, 20, 64, 22, 2.42, 0.45), (630, AH + 2, 2, 46, 16, 2.06, 0.5), (594, AH + 2, -10, 34, 12, 1.89, 0.5)]
    for (x, y, sh_, L, W_, a, dr) in leaves:
        bx = x + math.cos(a) * 8; by = y - 34 - sh_
        big_leaf(art, bx, by, L, W_, a, PL, int(x) + 40, droop=dr, stalk=(x, y))
    # blooms
    flowers(art, G, [(64, 266), (138, 284), (30, 236), (694, 262), (626, 286), (742, 232)], rng, 0)
    flowers(art, G, [(96, 280), (44, 292), (118, 262), (668, 280), (716, 294), (640, 266), (176, 300), (586, 302)], rng, 1)
    # glowing mushrooms on the near roots
    for (x, y) in ((150, HZ + 16), (160, HZ + 19), (612, HZ + 18), (620, HZ + 21), (100, HZ + 34), (668, HZ + 36)):
        art[y - 1, x - 1:x + 2] = hx('#7af0e0'); art[y - 2, x] = hx('#c8fff4'); art[y, x] = hx('#3a8078')
        glow(G, x, y - 1, 4, 3, hx('#5ae0d0'), 0.16)

    # --- fireflies and drifting spores ----------------------------------------------------------
    FF = hexs('#6a9a2a', '#b8e04a', '#f0ffa0')
    for i in range(62):
        x = rng.uniform(8, AW - 8); y = rng.uniform(90, HZ + 30)
        if abs(x - CX) < 110 and y > HZ - 30 and rng.random() < 0.7: continue
        xi, yi = int(x), int(y)
        art[yi, xi] = FF[2]
        if i % 3 == 0:
            art[yi, xi - 1] = FF[1]; art[yi, xi + 1] = FF[1]; art[yi - 1, xi] = FF[0]; art[yi + 1, xi] = FF[0]
        glow(G, xi, yi, 3.5, 3.5, FF[1], 0.22 if i % 3 == 0 else 0.12)
        light('firefly', xi, yi)
    sp_ = hexs('#3ab0a8', '#7ae0d4')
    for _ in range(90):
        x = int(rng.uniform(0, AW)); y = int(rng.uniform(40, HZ - 2))
        art[y, x] = art[y, x] * 0.4 + sp_[int(rng.integers(2))] * 0.6

    # the moon's light: a soft cool shaft down through the canopy gap onto the clearing
    sh = np.exp(-((XX - (CX - 10 + (YY - 60) * 0.18)) / (36 + YY * 0.2)) ** 2) * np.clip((YY - 30) / 80.0, 0, 1) * (YY < HZ + 40)
    G += (hx('#5a8a86') * 0.05)[None, None, :] * sh[..., None]
    glow(G, CX + 10, HZ + 40, 200, 34, hx('#4a7a76'), 0.12)

    # the floor's grain: soft, earthy (no paving lines)
    tex = 1.0 + 0.16 * (noise(91, 60, 6) - 0.5) + 0.1 * (noise(92, 9, 3) - 0.5)
    P._tex = np.clip(np.kron(tex, np.ones((PX, PX), F32))[:H, :WW], 0.6, 1.5).astype(F32)
    finish('jungle', art, G, tex_k=0.35, bottom=0.62, side=0.6)
    P._tex = None
    pts = sorted(set((k, int(round(x * PX - PAD + 1)), int(round(y * PX + 1))) for k, x, y in LIGHTS),
                 key=lambda p: (p[0], p[1]))
    print('lights (normal plate px, x in 0..1671):')
    for k, x, y in pts:
        if -20 <= x <= W0 + 20: print(f'  {k:18s} {x:5d} {y:4d}')

if __name__ == '__main__':
    jungle()
