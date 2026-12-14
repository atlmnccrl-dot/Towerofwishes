"""The Frontier: a small frontier town on the night of the Adventurer's Gathering.

Built offline in code, in the house style of make_plate7.py (whose helpers this imports): art at
3 screen pixels per art pixel, hard edges, short ramps that meet in an ordered dither; only mist,
smoke and glow are soft. No picture is read and no image generator is used. No text or emblems
that read as words: the tavern's sign carries a plain tankard shape, the contract notices are
blank sheets with a few unreadable strokes.

Dusk turning to night: a deep blue-violet sky with the last warm light low behind the hills,
where the road leaves the palisade gate for the wild lands. The town is lit by strings of
festival lanterns, bunting and banners: the tavern on the left, the market stalls in the middle,
the gate and its watchtower, the guild hall and its contract board on the right. The lower part
of the plate is open packed earth and worn cobbles with an even tone, so sprites read on it.
The floor's far edge is at screen y = 546, as in the other field plates.

Writes assets/bg/frontier.png (1672 x 941) and frontier_wide.png (2272 x 941).
Run: python3 tools/make_plate9.py   (prints the plate-space positions of its lights)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate7 as P
from make_plate7 import *
from make_plate8a import clouds, hanging, edge

LIGHTS = []                                   # (kind, art x, art y)

def light(kind, x, y): LIGHTS.append((kind, x, y))

# ------------------------------------------------------------------------------------------------
# palettes
# ------------------------------------------------------------------------------------------------
SKY = hexs('#06061a', '#0a0922', '#0f0c2c', '#161136', '#1f1640', '#2b1b4a', '#3c2252', '#552a58',
           '#743458', '#984456', '#bc5c52', '#da7e50')
ST = hexs('#0c0b18', '#141322', '#1d1b2e', '#272439', '#332e46', '#423a54', '#544a64', '#6a5e76')
PL = hexs('#231c2c', '#2e2434', '#3a2d3c', '#483744', '#58434c', '#6a5052', '#7e5e58', '#946e60')
WD = hexs('#0a070e', '#120c14', '#1c1218', '#28191c', '#372220', '#4a2e26', '#603c2e')
RF = hexs('#08071a', '#0e0c22', '#15122c', '#1d1836', '#272042', '#322a4e', '#40365c', '#52466c')
RT = hexs('#140a14', '#200e18', '#2e141c', '#3e1a20', '#522226', '#682c2c', '#803832')
FI = hexs('#4a1410', '#7e2a12', '#b44a16', '#e0721c', '#f69a30', '#ffc45a', '#ffe8a0', '#fff8dc')
EA = hexs('#0e0b16', '#15111e', '#1d1726', '#261e2e', '#302636', '#3b2f3e', '#483846', '#56444e', '#665252')
HAZE = hx('#2c2048'); WARM = hx('#ff9a40'); DUSK = hx('#d86a50')
GX = 486                                      # the gate (and the last light behind the hills)

def art_new():
    return np.zeros((AH, AW, 3), F32), np.zeros((AH, AW, 3), F32)

def haze(art, m, col, k):
    m = m.astype(bool)
    art[m] = art[m] * (1 - k) + np.asarray(col, F32) * k

# ------------------------------------------------------------------------------------------------
# building pieces
# ------------------------------------------------------------------------------------------------
def stone(art, x0, y0, x1, y1, seed, hk=0.0, base=3):
    m = M(); rect(m, x0, y0, x1, y1)
    solid(art, m, ST, base, seed, brick=(6, 3), var=0.8, haze=HAZE, hk=hk)
    mb = m.astype(bool)
    art[mb & (((YY - y0) % 3) == 0) & (DITH > 0.35)] *= 0.84               # mortar courses
    return mb

def timber(art, x0, y0, x1, y1, seed, hk=0.0, bay=12, brace=True):
    """Plaster between dark beams: posts every bay, a sill and a head beam, braces in the bays."""
    m = M(); rect(m, x0, y0, x1, y1)
    mb = m.astype(bool)
    n = noise(seed, 7, 5)
    t = 0.38 + (n - 0.5) * 0.22 + np.clip((YY - y0) / max(1.0, y1 - y0), 0, 1) * 0.12
    art[mb] = pick(PL, t)[mb]
    bm = M()
    rect(bm, x0, y0, x1, y0 + 1); rect(bm, x0, y1 - 1, x1, y1)
    mid = (y0 + y1) // 2
    xs = list(range(x0, x1 - 2, bay)) + [x1 - 1]
    for i, x in enumerate(xs):
        rect(bm, x, y0, x + 1, y1)
        if brace and i < len(xs) - 1 and (i + seed) % 3 != 2:
            xn = xs[i + 1]
            if (i + seed) % 2: line(bm, x + 1, y1 - 1, xn - 1, mid)
            else: line(bm, xn - 1, y1 - 1, x + 1, mid)
    if y1 - y0 > 22: rect(bm, x0, mid, x1, mid)
    bb = bm.astype(bool) & mb
    art[bb] = WD[2]
    art[bb & ~np.roll(bb, 1, 0)] = WD[4]
    if hk: haze(art, mb, HAZE, hk)
    return mb

def roof(art, pts, R, seed, hk=0.0, ridge_lit=None, row=3, tone=0.0):
    """A roof of shingles in rows: each row a little lighter toward the eave, the tiles stepped."""
    m = M(); poly(m, pts)
    mb = m.astype(bool)
    ys = [p[1] for p in pts]; top, bot = min(ys), max(ys)
    r = (YY - top) // row
    off = (r % 2) * 2
    tile = hash2((XX + off) // 4, r, seed)
    t = 0.22 + 0.3 * (YY - top) / max(1.0, bot - top) + (tile - 0.5) * 0.22 + tone
    col = pick(R, t, 0.6)
    col = np.where((((YY - top) % row) == row - 1)[..., None], col * 0.72, col)
    art[mb] = col[mb]
    art[edge(mb, -1, 0)] = R[0]                                           # the eave's shadow line
    if ridge_lit is not None:
        u = edge(mb, 1, 0); art[u] = art[u] * 0.4 + np.asarray(ridge_lit, F32) * 0.6
    if hk: haze(art, mb, HAZE, hk)
    return mb

def window(art, G, x, y, w, h, lit, k=0.1, hk=0.0):
    art[y - 1:y + h + 1, x - 1:x + w + 1] = WD[0]
    if lit:
        c = pick(FI, 0.72 - (YY - y) / max(1.0, h) * 0.25 + lit * 0.1)[y:y + h, x:x + w]
        art[y:y + h, x:x + w] = c * (1 - hk) + HAZE * hk
        if k: glow(G, x + w / 2, y + h / 2, w * 0.9 + 2, h * 0.8 + 2, FI[4], k)
    else:
        art[y:y + h, x:x + w] = ST[1]
        art[y, x:x + w] = ST[2]
    if w >= 4: art[y:y + h, x + w // 2] = WD[1]
    if h >= 5: art[y + h // 2, x:x + w] = WD[1]
    art[y + h + 1, x - 2:x + w + 2] = ST[4] * (1 - hk) + HAZE * hk          # the sill

def lantern(art, G, x, y, kind, size=1, k=0.16, tag='lantern'):
    """A paper lantern hanging from a cord: a dark cap, a glowing body, a bright core."""
    pals = {0: ('#c44a1a', '#ff9a3a', '#ffe08a'), 1: ('#a8202a', '#f0484a', '#ffb0a0'),
            2: ('#b88020', '#ffc040', '#fff0b0'), 3: ('#a83a50', '#ff7a6a', '#ffd0b0')}
    a, b, c = hexs(*pals[kind % 4])
    x, y = int(round(x)), int(round(y))
    w, h = (2, 3) if size == 1 else (3, 5)
    if not (1 <= x < AW - w and 1 <= y < AH - h - 2): return
    art[y, x:x + w] = WD[0]
    art[y + 1:y + 1 + h, x:x + w] = b
    art[y + 1:y + 1 + h, x] = a
    if size > 1:
        art[y + 2:y + h, x + 1] = c; art[y + 1 + h, x:x + w] = WD[0]; art[y + 2 + h, x + 1] = a
    else:
        art[y + 2, x + 1] = c
    glow(G, x + w / 2, y + 1 + h / 2, 3 + size * 2, 3 + size * 2, b, k)
    light(tag, x + w / 2, y + 1 + h / 2)

def cord(x0, y0, x1, y1, sag):
    n = int(abs(x1 - x0)) + 1
    t = np.linspace(0, 1, n)
    return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)

def festoon(art, G, x0, y0, x1, y1, sag, step=9, kinds=(0, 2, 1, 0, 3), size=1, k=0.14, flags=False, seed=0):
    """A string of lanterns (or of bunting flags) between two points."""
    xs, ys = cord(x0, y0, x1, y1, sag)
    for x, y in zip(xs, ys):
        if 0 <= int(x) < AW and 0 <= int(y) < AH: art[int(y), int(x)] = WD[0]
    if size > 1:
        for x, y in zip(xs, ys):
            if 0 <= int(x) < AW and 0 <= int(y) + 1 < AH: art[int(y) + 1, int(x)] = WD[1]
    FL = hexs('#a8282e', '#d8a838', '#2e7270', '#d8c8a0', '#3a4a8a', '#c8503a')
    i = 0
    for j in range(step // 2, len(xs), step):
        x, y = xs[j], ys[j]
        if flags:
            c = FL[(i + seed) % len(FL)]; hh = 3 if size == 1 else 5
            for r in range(hh):
                hw = (hh - r) * (1 if size == 1 else 0.8)
                xa, xb = int(x - hw), int(x + hw)
                yy = int(y) + 1 + r
                if 0 <= yy < AH and xb > 0 and xa < AW:
                    art[yy, max(0, xa):min(AW, xb + 1)] = c * (0.85 if r == 0 else 1.0)
            if 0 <= int(y) + 1 < AH and 0 <= int(x - hh) and int(x + hh) < AW: art[int(y) + 1, int(x - hh):int(x + hh) + 1] = c * 0.65
        else:
            lantern(art, G, x - (1 if size == 1 else 1.5), y + 1, kinds[i % len(kinds)], size, k)
        i += 1

def smoke(art, x, y, seed, n=10, r0=2.0):
    rng = np.random.default_rng(seed)
    sm = M(); px, py, r = x, y, r0
    for _ in range(n):
        disc(sm, px, py, r); px += rng.uniform(1.5, 4.5); py -= rng.uniform(3, 5.5); r += rng.uniform(0.4, 1.0)
    smb = sm.astype(bool) & (YY < y + 1)
    nn = noise(seed + 5, 6, 5)
    k = np.clip(0.5 - (y - YY) / 120.0, 0.1, 0.5)
    sel = smb & (nn > 0.3)
    art[sel] = art[sel] * (1 - k[sel][:, None]) + hx('#4a3a5e') * k[sel][:, None]
    u = sel & ~np.roll(sel, -1, 0) & (YY > y - 16) & (DITH < 0.5)
    art[u] = art[u] * 0.5 + hx('#a0604a') * 0.5

def crate(art, x, yb, w, h, seed):
    art[yb - h:yb, x:x + w] = WD[4]
    art[yb - h:yb, x] = WD[5]; art[yb - h, x:x + w] = WD[6]
    art[yb - h:yb, x + w - 1] = WD[2]
    for yy in range(yb - h + 2, yb - 1, 2): art[yy, x + 1:x + w - 1] = WD[3]
    if w > 4: line_px(art, x + 1, yb - 2, x + w - 2, yb - h + 1, WD[2])

def line_px(art, x0, y0, x1, y1, c):
    m = M(); line(m, x0, y0, x1, y1); art[m.astype(bool)] = c

def barrel(art, x, yb, w, h):
    for j in range(h):
        bulge = 1 if 1 <= j <= h - 2 else 0
        art[yb - h + j, x - bulge:x + w + bulge] = WD[4]
        art[yb - h + j, x - bulge] = WD[6]; art[yb - h + j, x + w + bulge - 1] = WD[2]
    for j in (1, h - 2): art[yb - h + j, x - 1:x + w + 1] = ST[2]
    art[yb - h, x:x + w] = WD[5]

# ------------------------------------------------------------------------------------------------
# the plate
# ------------------------------------------------------------------------------------------------
def frontier():
    rng = np.random.default_rng(91)
    art, G = art_new()

    # --- the sky: night above, the last warm light low over the hills behind the gate ----------
    t = np.clip(YY / HZ, 0, 1)
    near = np.exp(-((XX - GX) / 230.0) ** 2 - ((YY - HZ) / 95.0) ** 2)
    wide = np.exp(-((XX - GX) / 420.0) ** 2)
    art[:] = pick(SKY, t ** 1.8 * (0.5 + 0.3 * wide) + near * 0.55)
    for _ in range(260):
        x = int(rng.integers(0, AW)); y = int(rng.integers(0, HZ - 50))
        if rng.random() < (y / (HZ - 50.0)) * 1.4: continue
        art[y, x] = hexs('#6a6a9a', '#9a96c0', '#d8d0ec')[int(rng.integers(3))] * rng.uniform(0.55, 1)
    for (x, y) in ((150, 14), (612, 22), (330, 9), (700, 40)):
        art[y, x] = hx('#f0e8ff'); art[y - 1, x] = art[y + 1, x] = art[y, x - 1] = art[y, x + 1] = hx('#7a76a8')
    litc = (np.asarray(DUSK, F32)[None, None, :] * (0.25 + 0.95 * near)[..., None]
            + hx('#3a2a5a')[None, None, :] * (1 - near)[..., None] * 0.7)
    clouds(art, 24, HZ - 52, hexs('#0e0b26', '#151030', '#1d143a', '#271844', '#331c4c'), litc, 31,
           k=0.6, sx=120, sy=6, litk=litc, edge_dith=0.9)
    glow(G, GX, HZ - 18, 180, 26, hx('#e0603a'), 0.16)
    glow(G, GX, HZ - 10, 90, 12, hx('#ffa050'), 0.12)

    # --- the hills of the wild lands, three ridges ----------------------------------------------
    ridges = [(HZ - 26, 26, 91, hexs('#3a2650', '#432c56', '#4c325c'), 0.0),
              (HZ - 16, 16, 92, hexs('#24193c', '#2a1d42', '#322248'), 0.35),
              (HZ - 7, 9, 93, hexs('#16112a', '#1a1430', '#1f1736'), 0.7)]
    hill_any = np.zeros((AH, AW), bool)
    for (base, amp, sd, R, trees) in ridges:
        top = base - amp * (noise1(sd, 110) * 0.75 + noise1(sd + 10, 26) * 0.25)
        if trees:
            fz = noise1(sd + 20, 3) * (noise1(sd + 30, 40) > 0.45)
            top = top - fz * 5 * trees
        hm = YY >= top[None, :]
        hn = noise(sd, 30, 8)
        art[hm] = pick(R, 0.3 + (YY - base) / 60.0 + (hn - 0.5) * 0.4)[hm]
        warm = np.exp(-((XX - GX) / 230.0) ** 2)
        rim = hm & ~np.roll(hm, 1, 0)
        art[rim] = art[rim] * 0.35 + (DUSK * (0.25 + 0.6 * warm[rim][:, None]) + hx('#4a3a6a') * (1 - warm[rim][:, None]) * 0.6) * 0.65
        hill_any |= hm
        mist(art, base + 2, 7, hx('#4a3060') * 0.9 + DUSK * 0.1, 0.32, sd + 40, sx=90)
    # the road out, winding up into the hills from the gate
    rd = M()
    pts = [(GX, HZ), (GX + 5, HZ - 5), (GX - 6, HZ - 9), (GX + 10, HZ - 14), (GX + 30, HZ - 19), (GX + 22, HZ - 24), (GX + 44, HZ - 30)]
    for i in range(len(pts) - 1):
        line(rd, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 2 if i < 2 else 1)
    rdb = rd.astype(bool) & hill_any & (DITH > (YY < HZ - 20) * 0.4)
    art[rdb] = art[rdb] * 0.4 + hx('#7a5a6c') * 0.6
    # one far homestead fire out in the wild
    art[HZ - 17, GX + 40] = FI[5]; glow(G, GX + 40, HZ - 17, 3, 3, FI[4], 0.2); light('far fire', GX + 40, HZ - 17)

    # --- the floor: packed earth, worn cobbles, the road to the gate -----------------------------
    d, Z, X = persp()
    fl = YY >= HZ
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    zl, xl, tile = grid_lines(15.0, 9.0, seed=4)
    patch = noise(61, 40, 9) * 0.7 + noise(62, 12, 4) * 0.3
    dirt = patch > 0.6
    tt = 0.5 - s * 0.18 + (noise(63, 50, 8) - 0.5) * 0.08 + (noise(64, 6, 2) - 0.5) * 0.05
    tt = tt + np.where(dirt, 0.02, (tile - 0.5) * 0.14)
    # the road: a little paler and smoother, two ruts in it
    cxr = GX - (YY - HZ) * 0.62
    hw = 2 + (YY - HZ) * 0.5
    road = fl & (np.abs(XX - cxr) < hw + (DITH - 0.5) * 3)
    tt = np.where(road, tt + 0.05, tt)
    fl_col = pick(EA, tt)
    jt = (zl | xl) & ~dirt & ~road & fl
    js = np.clip((YY - HZ - 14) / 70.0, 0, 1)
    fl_col[jt] = fl_col[jt] * (1 - 0.38 * js[jt])[:, None]
    hl = np.roll(zl, 1, 0) & ~zl & ~dirt & ~road & fl & (DITH > 0.4)
    fl_col[hl] = fl_col[hl] * 0.75 + EA[7] * 0.25
    for side in (-0.42, 0.42):
        rut = fl & (np.abs(XX - (cxr + side * hw)) < 0.5 + (YY - HZ) * 0.012) & (YY > HZ + 4)
        fl_col[rut] = fl_col[rut] * 0.78
    # pebbles and straw
    peb = fl & (hash2(XX, YY, 7) > 0.994) & (YY > HZ + 10)
    fl_col[peb] = EA[7]; fl_col[np.roll(peb, 1, 0) & fl] = EA[1]
    straw = fl & (hash2(XX // 2, YY, 8) > 0.998) & (YY > HZ + 4)
    fl_col[straw] = hx('#7a6440')
    # warm town light lying on the near ground, cooler toward the lens
    warmk = np.exp(-(YY - HZ) / 26.0) * 0.34
    fl_col = fl_col + (hx('#c0683a') * 0.5)[None, None, :] * warmk[..., None]
    fl_col = fl_col * (1 - 0.16 * s)[..., None] + hx('#141a34')[None, None, :] * (0.16 * s)[..., None]
    art[fl] = fl_col[fl]
    dashes(art, 90, EA[7], 71, HZ + 6, AH - 20, k=0.22, lmin=2, lmax=10)

    # --- the palisade, the gate and the watchtower ------------------------------------------------
    tw = M(); twx = 516
    for lx in (twx - 7, twx + 7): rect(tw, lx, 70, lx + 1, HZ)
    for y in range(78, HZ - 6, 14):
        line(tw, twx - 7, y, twx + 8, y + 14); line(tw, twx + 8, y, twx - 7, y + 14)
    rect(tw, twx - 10, 66, twx + 11, 69)                                       # the platform
    rect(tw, twx - 9, 52, twx - 8, 66); rect(tw, twx + 9, 52, twx + 10, 66)    # the cabin's posts
    rect(tw, twx - 10, 62, twx + 11, 63)                                       # its rail
    twb = tw.astype(bool)
    art[twb] = WD[2]; art[edge(twb, 0, 1)] = WD[4] * 0.6 + DUSK * 0.4 * 0.6
    tr = roof(art, [(twx - 13, 53), (twx + 14, 53), (twx + 0.5, 36)], RF, 5, ridge_lit=DUSK * 0.8)
    # the beacon in the cabin
    art[63:65, twx - 3:twx + 5] = WD[1]; art[63, twx - 3:twx + 5] = WD[5]        # the brazier's bowl
    art[65, twx:twx + 2] = WD[1]
    for j in range(8):
        hw_ = max(0, int(2.6 - j * 0.38 + (hash2(j, 1, 2) - 0.5) * 0.8))
        sway = 1 if j > 4 else 0
        art[62 - j, twx - hw_ + sway:twx + hw_ + 2 + sway] = FI[min(6, max(2, 5 - j // 2 + (j < 2)))]
        if hw_ > 0: art[62 - j, twx - hw_ + sway] = FI[2]
    glow(G, twx + 0.5, 58, 7, 7, FI[4], 0.24); glow(G, twx + 0.5, 58, 26, 22, FI[3], 0.1)
    light('beacon', twx + 0.5, 58)
    # stakes
    pm = M(); tips = M()
    for x in range(436, 576, 3):
        if GX - 13 < x < GX + 12: continue
        hgt = 22 + int(hash2(x, 3, 1) * 4)
        rect(pm, x, HZ - hgt, x + 1, HZ)
        poly(pm, [(x, HZ - hgt), (x + 2, HZ - hgt), (x + 1, HZ - hgt - 3)])
    rect(pm, 436, HZ - 14, 578, HZ - 13); rect(pm, 436, HZ - 6, 578, HZ - 5)  # rails
    pm[(XX > GX - 13) & (XX < GX + 12)] = 0
    # the gate posts, the lintel, the doors swung open
    for gx in (GX - 15, GX + 11):
        rect(pm, gx, HZ - 34, gx + 3, HZ)
        rect(pm, gx - 1, HZ - 36, gx + 4, HZ - 35)
    rect(pm, GX - 16, HZ - 31, GX + 15, HZ - 29)
    poly(pm, [(GX - 12, HZ - 28), (GX - 7, HZ - 24), (GX - 7, HZ + 1), (GX - 12, HZ)])
    poly(pm, [(GX + 11, HZ - 28), (GX + 6, HZ - 24), (GX + 6, HZ + 1), (GX + 11, HZ)])
    pb = pm.astype(bool)
    solid(art, pb, WD, 3, 7, brick=(3, 6), var=0.7, edges=False)
    art[pb & ~np.roll(pb, 1, 1)] = WD[5]
    art[pb & ~np.roll(pb, 1, 0)] = WD[6] * 0.5 + DUSK * 0.5
    warm = np.clip((YY - (HZ - 18)) / 18.0, 0, 1)
    art[pb] = art[pb] + (FI[2] * 0.35)[None, :] * warm[pb][:, None]
    for gx in (GX - 15, GX + 14):
        art[HZ - 40:HZ - 36, gx] = WD[0]
        for j in range(5):
            art[HZ - 41 - j, gx - (1 if j < 2 else 0):gx + 1 + (1 if j < 2 else 0)] = FI[min(7, 6 - j)]
        glow(G, gx, HZ - 42, 6, 6, FI[4], 0.36); glow(G, gx, HZ - 40, 16, 12, FI[3], 0.1)
        light('gate torch', gx, HZ - 42)
        lamp(G, gx, HZ - 42, 7, FI[3], 0.0, refl=0.25)

    # --- the far town behind the market: a hall with a bell turret, rows of houses --------------
    far = M()
    rect(far, 330, 96, 384, HZ); poly(far, [(326, 96), (388, 96), (357, 70)])
    rect(far, 350, 44, 364, 72); poly(far, [(348, 44), (366, 44), (357, 28)])
    for (x, w, top) in ((240, 30, 116), (268, 26, 110), (296, 36, 104), (390, 28, 108), (414, 22, 120)):
        rect(far, x, top, x + w, HZ); poly(far, [(x - 2, top), (x + w + 2, top), (x + w // 2, top - w // 2 - 2)])
    fb = far.astype(bool)
    rf_ = np.zeros((AH, AW), bool)
    for (x, w, top) in ((240, 30, 116), (268, 26, 110), (296, 36, 104), (390, 28, 108), (414, 22, 120)):
        rf_ |= (YY < top) & (XX >= x - 2) & (XX <= x + w + 2)
    rf_ |= (YY < 96) & (XX >= 326) & (XX <= 388) & ~((XX >= 350) & (XX <= 364))
    art[fb] = pick(hexs('#221a40', '#281e48', '#2e2350', '#352856', '#3c2c5c'), 0.45 + (YY - 40) / 300.0 + (hash2(XX // 5, YY // 3, 4) - 0.5) * 0.25)[fb]
    art[fb & rf_] = pick(hexs('#120e28', '#171230', '#1c1638'), 0.4 + (hash2(XX // 3, YY // 2, 5) - 0.5) * 0.5)[fb & rf_]
    art[edge(fb, 1, 0)] = hx('#6a4466')
    art[edge(fb, 0, -1)] = hx('#3e2a54')
    for (x, w, top) in ((240, 30, 116), (268, 26, 110), (296, 36, 104), (390, 28, 108), (414, 30, 114), (330, 54, 98)):
        for wy in range(top + 6, HZ - 28, 9):
            for wx in range(x + 4, x + w - 3, 7):
                if hash2(wx, wy, 6) < 0.3:
                    art[wy:wy + 3, wx:wx + 2] = FI[4] * 0.6 + HAZE * 0.4
                    glow(G, wx + 1, wy + 1, 3, 3, FI[4], 0.05)
    art[52:56, 355:359] = FI[4] * 0.6 + HAZE * 0.4                            # the bell turret's opening
    mist(art, HZ - 20, 14, hx('#3a2650'), 0.3, 22, sx=80)

    # --- banner poles in the market -------------------------------------------------------------
    BN = [hexs('#2a0810', '#4a0e18', '#741822', '#9a2428', '#c03a32', '#e0604a'),
          hexs('#2a1a08', '#4a300c', '#7a5014', '#a8781e', '#d0a038', '#f0cc6a'),
          hexs('#06161c', '#0c2a30', '#144448', '#1e5e5e', '#2c7a74', '#4aa094')]
    ROD = hexs('#140c12', '#6a4a36')
    poles = [(318, 70, 0), (412, 76, 2)]
    for (x, top, ci) in poles:
        pm2 = M(); rect(pm2, x, top, x + 1, HZ + 4)
        art[pm2.astype(bool)] = WD[2]; art[top:HZ + 4, x] = WD[4]
        art[top - 3:top, x:x + 2] = FI[5] * 0.8                                 # a gilt finial
        hanging(art, x - 5, top + 4, 11, 44, BN[ci], ROD, 40 + x, sway=1.2, lit=1, tail=2)

    # --- the market stalls ------------------------------------------------------------------------
    AW_ = [(hexs('#5a1418', '#8a2428', '#b23a34'), hexs('#8a7a5a', '#c0ac82', '#e0cfa4')),
           (hexs('#0e2a2c', '#1a4a4a', '#2a6a66'), hexs('#8a7a5a', '#c0ac82', '#e0cfa4')),
           (hexs('#4a300c', '#8a5c18', '#c08a2a'), hexs('#3a0c14', '#6a1a22', '#9a2a2e')),
           (hexs('#1a1a40', '#2a3070', '#3c4c96'), hexs('#8a7a5a', '#c0ac82', '#e0cfa4'))]
    GOODS = hexs('#c03a2a', '#e07a2a', '#d8b040', '#6a9a3a', '#8a5aa0', '#d8d0b0', '#4a7aa8', '#a86a3a')
    stalls = [(258, 42, 0), (304, 40, 1), (352, 44, 2), (400, 42, 3)]
    for (x, w, ci) in stalls:
        yb = HZ + 4
        A, B = AW_[ci]
        # back cloth, posts and counter
        art[yb - 34:yb - 13, x + 2:x + w - 2] = WD[1]
        sm = M()
        for px_ in (x + 1, x + w - 2): rect(sm, px_, yb - 36, px_ + 1, yb)
        art[sm.astype(bool)] = WD[3]
        art[yb - 14:yb - 12, x:x + w] = WD[5]; art[yb - 12:yb, x + 1:x + w - 1] = WD[3]
        for yy in range(yb - 10, yb, 3): art[yy, x + 2:x + w - 2] = WD[2]
        art[yb - 14, x:x + w] = WD[6]
        # goods on the counter: heaps and jars
        for gx_ in range(x + 3, x + w - 3, 3):
            hgt = int(1 + hash2(gx_, ci, 3) * 3)
            c = GOODS[int(hash2(gx_ // 6, ci, 5) * len(GOODS))]
            art[yb - 14 - hgt:yb - 14, gx_:gx_ + 3] = c * 0.85
            art[yb - 14 - hgt, gx_ + 1] = np.minimum(c * 1.35, 255)
        # things hanging inside: pots, herbs, cloth
        for gx_ in range(x + 5, x + w - 5, 5):
            ln = int(2 + hash2(gx_, 9, ci) * 5)
            art[yb - 33:yb - 33 + ln, gx_] = GOODS[int(hash2(gx_, ci, 11) * len(GOODS))] * 0.6
        # the striped awning, sloping toward us, with a scalloped valance
        am = M(); poly(am, [(x - 3, yb - 30), (x + w + 2, yb - 30), (x + w, yb - 40), (x - 1, yb - 40)])
        amb = am.astype(bool)
        stripe = ((XX - x) // 4) % 2 == 0
        shade = np.clip((YY - (yb - 40)) / 10.0, 0, 1)
        art[amb & stripe] = pick(A, 0.35 + shade * 0.6)[amb & stripe]
        art[amb & ~stripe] = pick(B, 0.25 + shade * 0.6)[amb & ~stripe]
        art[edge(amb, 1, 0)] = np.where(stripe[edge(amb, 1, 0)][:, None], A[2], B[2]) * 0.6 + DUSK * 0.4
        for vx in range(x - 3, x + w + 3):
            dep = 2 + (1 if (vx - x) % 4 in (1, 2) else 0)
            c = A[1] if ((vx - x) // 4) % 2 == 0 else B[1]
            art[yb - 30:yb - 30 + dep, vx] = c
        art[yb - 30 + 3, x - 3:x + w + 3] = np.where(((np.arange(x - 3, x + w + 3) - x) % 4 == 2)[:, None], WD[1], art[yb - 30 + 3, x - 3:x + w + 3])
        # a lantern under each awning's corner, the counter lit warm
        lantern(art, G, x + (w - 4 if ci % 2 else 3), yb - 27, ci, 1, 0.2, tag='stall lantern')
        lx = x + (w - 3 if ci % 2 else 4)
        glow(G, lx, yb - 16, 14, 7, FI[3], 0.12)
        lamp(G, lx, yb - 20, 6, FI[3], 0.0, refl=0.3)
        art[yb + 1:yb + 3, x - 1:x + w + 1] = art[yb + 1:yb + 3, x - 1:x + w + 1] * 0.6   # its shadow
    # crates, barrels and sacks between the stalls
    for (x, kind, w, h) in ((300, 0, 5, 5), (296, 1, 4, 7), (348, 0, 6, 6), (344, 0, 4, 4), (396, 1, 4, 7), (444, 0, 6, 7), (450, 1, 4, 6), (441, 0, 4, 4)):
        yb = HZ + 6
        if kind == 0: crate(art, x, yb, w, h, x)
        else: barrel(art, x, yb, w, h)
        art[yb:yb + 1, x - 1:x + w + 1] *= 0.6

    # --- the guild hall on the right --------------------------------------------------------------
    gb = HZ + 10
    hall_x0, hall_x1 = 552, 668
    tm = timber(art, hall_x0 + 2, 104, hall_x1 - 2, 148, 3, bay=11)
    sm = stone(art, hall_x0, 148, hall_x1, gb, 13, base=3)
    art[148, hall_x0:hall_x1 + 1] = WD[5]; art[149, hall_x0:hall_x1 + 1] = WD[1]
    ghr = roof(art, [(hall_x0 - 6, 105), (hall_x1 + 6, 105), (610, 40)], RT, 17, ridge_lit=DUSK * 0.9)
    # the gable's barge boards and a round window in the gable
    line_px(art, hall_x0 - 6, 105, 610, 40, WD[4]); line_px(art, 610, 40, hall_x1 + 6, 105, WD[3])
    disc(om := M(), 610, 78, 7); omb = om.astype(bool)
    art[omb] = WD[1]
    disc(om2 := M(), 610, 78, 5); om2b = om2.astype(bool)
    art[om2b] = pick(FI, 0.7 - np.hypot(XX - 610, YY - 78) / 10.0)[om2b]
    art[73:84, 610] = WD[1]; art[78, 605:616] = WD[1]
    glow(G, 610, 78, 9, 9, FI[4], 0.18); light('hall gable window', 610, 78)
    # the side wing, further right (seen in the wide plate)
    stone(art, hall_x1 + 1, 128, AW, gb, 14, base=2)
    roof(art, [(hall_x1 + 1, 129), (AW + 4, 129), (AW + 4, 84), (hall_x1 + 16, 84)], RT, 18, tone=-0.08)
    for wx in (690, 716, 742): window(art, G, wx, 146, 6, 9, 1, k=0.08)
    # upper windows
    for wx in (566, 588, 626, 648):
        window(art, G, wx, 116, 6, 10, 1 if wx != 588 else 0, k=0.1)
    # the door: a round-headed arch, open, firelight inside
    dm = M(); arch(dm, 610, gb, 10, 18, 9, power=2.2)
    dmb = dm.astype(bool)
    fr = cv2.dilate(dm, np.ones((3, 3), np.uint8)).astype(bool) & ~dmb
    art[fr] = ST[6]
    art[dmb] = pick(FI, 0.38 + (YY - (gb - 28)) / 28.0 * 0.45 + (DITH - 0.5) * 0.1)[dmb]
    art[dmb & (XX >= 612)] = WD[3]                                              # one leaf of the door, open inward
    art[dmb & (XX >= 612) & ((XX - 612) % 3 == 0)] = WD[2]
    glow(G, 606, gb - 10, 12, 14, FI[4], 0.24); light('hall door', 606, gb - 12)
    glow(G, 606, gb + 6, 30, 7, FI[3], 0.16)
    # lanterns on brackets either side of the door
    for sx in (590, 630):
        art[gb - 34, sx - 3:sx + 4] = WD[1]; art[gb - 33:gb - 31, sx] = WD[1]
        lantern(art, G, sx - 1.5, gb - 31, 2, 2, 0.26, tag='hall lantern')
    # banners down the hall's front
    hanging(art, 560, 108, 10, 52, BN[1], ROD, 51, sway=0.6, lit=1, tail=1)
    hanging(art, 650, 108, 10, 52, BN[0], ROD, 52, sway=0.6, lit=-1, tail=1)
    # firelight on the stone from below
    hb = sm | tm
    warm = np.clip((YY - (gb - 50)) / 50.0, 0, 1) ** 1.4
    art[hb] = art[hb] + (FI[2] * 0.35)[None, :] * warm[hb][:, None] * (0.6 + 0.4 * (DITH[hb] > 0.5))[:, None]
    art[gb:gb + 2, hall_x0 - 2:AW] *= 0.55

    # --- the contract board, between the gate and the hall --------------------------------------
    nb = HZ + 9; nx0, nx1 = 524, 548
    bm = M()
    rect(bm, nx0, nb - 30, nx0 + 1, nb); rect(bm, nx1 - 1, nb - 30, nx1, nb)
    art[bm.astype(bool)] = WD[3]; art[nb - 30:nb, nx0] = WD[5]
    roof(art, [(nx0 - 3, nb - 28), (nx1 + 3, nb - 28), (nx1, nb - 33), (nx0, nb - 33)], RF, 23, ridge_lit=DUSK * 0.6, row=2)
    art[nb - 27:nb - 10, nx0 + 2:nx1 - 1] = WD[4]
    for yy in range(nb - 25, nb - 10, 3): art[yy, nx0 + 2:nx1 - 1] = WD[3]
    art[nb - 27, nx0 + 2:nx1 - 1] = WD[1]; art[nb - 10, nx0 + 1:nx1] = WD[6]
    PAPER = hexs('#bfae86', '#d8c8a0', '#a89874', '#e4d8b4')
    notes = [(nx0 + 3, nb - 26, 5, 6), (nx0 + 9, nb - 25, 4, 5), (nx0 + 14, nb - 26, 6, 7), (nx0 + 3, nb - 18, 4, 6),
             (nx0 + 8, nb - 19, 5, 7), (nx0 + 15, nb - 17, 5, 5)]
    for i, (x, y, w, h) in enumerate(notes):
        c = PAPER[i % len(PAPER)]
        art[y:y + h, x:x + w] = c
        art[y + h - 1, x:x + w] = c * 0.8; art[y:y + h, x + w - 1] = c * 0.85
        for ly in range(y + 2, y + h - 1, 2):                                   # unreadable strokes
            for lx in range(x + 1, x + w - 1):
                if hash2(lx, ly, i) > 0.4: art[ly, lx] = c * 0.55
        art[y, x + w // 2] = hx('#b02a2a') if i % 2 == 0 else hx('#3a2a2a')     # pins and seals
    lantern(art, G, nx1 - 3, nb - 38 + 3, 0, 1, 0.22, tag='board lantern')
    art[nb - 36, nx1 - 4:nx1 + 1] = WD[1]
    glow(G, (nx0 + nx1) / 2, nb - 18, 12, 10, FI[4], 0.06)
    art[nb:nb + 1, nx0 - 1:nx1 + 2] *= 0.5

    # --- the tavern on the left -------------------------------------------------------------------
    tb = HZ + 12
    # the house beyond it, far left (seen in the wide plate)
    stone(art, 0, 140, 50, tb - 2, 31, base=2)
    roof(art, [(-4, 141), (56, 141), (40, 96), (-4, 96)], RF, 32, tone=-0.06)
    window(art, G, 14, 152, 6, 9, 1, k=0.08); window(art, G, 32, 152, 6, 9, 0)
    sm = stone(art, 60, 160, 238, tb, 33, base=3)
    tm = timber(art, 56, 118, 242, 159, 34, bay=12)
    art[159, 56:243] = WD[5]; art[160, 56:243] = WD[1]                        # the jetty's beam and its shadow
    for jx in range(60, 240, 12): art[160:163, jx:jx + 2] = WD[3]            # joist ends
    # chimney and its smoke (before the roof hides its foot)
    smoke(art, 103, 44, 7, n=11)
    trf = roof(art, [(48, 120), (250, 120), (232, 66), (66, 66)], RF, 35, ridge_lit=hx('#7a5070'), tone=0.1)
    cm = M(); rect(cm, 96, 44, 108, 80)
    solid(art, cm, ST, 2, 36, brick=(4, 3), var=0.7)
    art[44:46, 95:110] = ST[5]
    art[44, 98:107] = hx('#a0503a')
    # dormers
    for dx in (124, 176):
        dmk = M(); rect(dmk, dx - 8, 88, dx + 8, 112)
        art[dmk.astype(bool)] = PL[3]
        art[88:113, dx - 8] = WD[2]; art[88:113, dx + 8] = WD[2]
        roof(art, [(dx - 11, 90), (dx + 11, 90), (dx, 78)], RF, dx, ridge_lit=hx('#6a4a6a'), row=2, tone=0.05)
        window(art, G, dx - 3, 95, 6, 9, 1, k=0.1)
        art[113, dx - 9:dx + 10] = RF[0]
    # upper floor windows with shutters
    for wx in (70, 98, 150, 202, 226):
        lit = 0 if wx == 98 else 1
        window(art, G, wx, 128, 7, 11, lit, k=0.12)
        art[127:141, wx - 3:wx - 1] = WD[3]; art[127:141, wx + 8:wx + 10] = WD[3]
        art[127:141:2, wx - 3:wx - 1] = WD[2]; art[127:141:2, wx + 8:wx + 10] = WD[2]
        if lit:                                                                     # a box of flowers
            art[141:143, wx - 1:wx + 8] = WD[4]
            for fx in range(wx - 1, wx + 8):
                if hash2(fx, wx, 2) > 0.4: art[140, fx] = GOODS[int(hash2(fx, 1, 3) * 3)]
    # ground floor: wide many-paned windows and the open door
    for wx in (72, 112, 152):
        window(art, G, wx, 168, 14, 12, 1, k=0.16)
        art[168:180, wx + 4] = WD[1]; art[168:180, wx + 9] = WD[1]
        light('tavern window', wx + 7, 174)
    dm = M(); rect(dm, 194, 166, 212, tb)
    dmb = dm.astype(bool)
    art[164:166, 191:216] = WD[3]; art[164:tb, 191:194] = WD[3]; art[164:tb, 212:215] = WD[3]
    art[dmb] = pick(FI, 0.5 + (YY - 166) / 26.0 * 0.35 + (DITH - 0.5) * 0.08)[dmb]
    sil = (XX >= 200) & (XX <= 205) & (YY >= 172) & dmb                         # a figure inside, in silhouette
    sil &= ~((YY < 175) & ((XX < 201) | (XX > 204)))
    art[sil] = WD[2]
    art[dmb & (XX < 197)] = WD[3]
    glow(G, 203, 180, 12, 14, FI[4], 0.26); light('tavern door', 203, 180)
    glow(G, 203, tb + 6, 34, 7, FI[3], 0.2)
    # the hanging sign on an iron bracket: a plain board with a gilt tankard
    art[132, 242:266] = WD[0]; line_px(art, 243, 142, 254, 132, WD[0])
    art[131, 264:266] = WD[0]
    for cx_ in (248, 261): art[133:137, cx_] = ST[3]
    art[137:151, 245:265] = WD[4]
    art[137, 245:265] = WD[6]; art[150, 245:265] = WD[1]; art[137:151, 245] = WD[5]; art[137:151, 264] = WD[2]
    art[138:150, 246:264] = art[138:150, 246:264] * 0.9
    GOLD = hexs('#7a5418', '#c08a2a', '#f0c050')
    art[140:148, 251:257] = GOLD[1]; art[140, 251:257] = GOLD[2]; art[141:148, 256] = GOLD[0]
    art[142:146, 257:259] = GOLD[1]; art[142, 258] = art[145, 258] = GOLD[1]; art[143:145, 257] = WD[4] * 0.9
    art[139, 250:258] = hx('#e8dcc0')                                           # the foam
    art[148, 251:257] = GOLD[0]
    lantern(art, G, 256, 154, 0, 2, 0.28, tag='tavern lantern')
    art[150:154, 257] = WD[0]
    # benches and a barrel table outside
    barrel(art, 226, tb + 4, 5, 8); art[tb - 5, 224:233] = WD[5]
    art[tb - 3:tb + 5, 236:248][::3] = WD[4]
    art[tb - 3, 236:248] = WD[5]; art[tb - 2:tb + 5, 237] = WD[2]; art[tb - 2:tb + 5, 246] = WD[2]
    tvb = sm | tm
    warm = np.clip((YY - 120) / 80.0, 0, 1) ** 1.3 * np.clip((XX - 60) / 180.0, 0.3, 1)
    art[tvb] = art[tvb] + (FI[2] * 0.4)[None, :] * warm[tvb][:, None] * (0.6 + 0.4 * (DITH[tvb] > 0.5))[:, None]
    art[tb:tb + 2, 0:252] *= 0.5

    # --- strings of festival lanterns and bunting across the square ------------------------------
    festoon(art, G, 250, 122, 318, 74, 12, step=8, kinds=(0, 2, 1))
    festoon(art, G, 319, 74, 412, 80, 16, step=8, kinds=(2, 3, 0, 1))
    festoon(art, G, 413, 80, 506, 67, 14, step=8, kinds=(1, 0, 2))
    festoon(art, G, 527, 67, 562, 104, 6, step=8, kinds=(0, 2))
    festoon(art, G, 236, 100, 357, 60, 22, step=5, flags=True, seed=1)
    festoon(art, G, 358, 60, 506, 63, 22, step=5, flags=True, seed=3)
    # the near string across the top of the picture, larger: lanterns and flags
    festoon(art, G, -6, 6, 300, 18, 22, step=17, kinds=(1, 2, 0, 3), size=2, k=0.22)
    festoon(art, G, 300, 18, 764, 2, 16, step=17, kinds=(0, 3, 2, 1), size=2, k=0.22)
    festoon(art, G, -6, 2, 300, 12, 26, step=6, flags=True, size=2, seed=4)
    festoon(art, G, 300, 12, 764, -2, 20, step=6, flags=True, size=2, seed=0)

    # --- the air: smoke haze over the roofs, sparks rising, a little warm dust over the ground ---
    mist(art, HZ - 4, 6, hx('#5a3a5a'), 0.22, 81, sx=90)
    for _ in range(70):
        x = rng.uniform(150, 620); y = HZ - abs(rng.normal(0, 50))
        if 0 <= int(y) < AH and rng.random() < 0.7:
            art[int(y), int(x)] = art[int(y), int(x)] * 0.3 + FI[int(rng.integers(4, 7))] * 0.7
    mist(art, HZ + 30, 16, hx('#2a2036'), 0.12, 82, sx=140)

    # general warm wash of the lamps on the lower part of the town
    glow(G, 380, HZ - 10, 260, 20, FI[3], 0.05)
    P._tex = np.ones((H, WW), F32)
    finish('frontier', art, G, tex_k=0.0, bottom=0.62, side=0.6)
    P._tex = None
    pts = sorted(set((k, int(round(x * PX - PAD + 1)), int(round(y * PX + 1))) for k, x, y in LIGHTS),
                 key=lambda p: (p[0], p[1]))
    print('lights (normal plate px, x in 0..1671):')
    for k, x, y in pts:
        if -20 <= x <= W0 + 20: print(f'  {k:18s} {x:5d} {y:4d}')

if __name__ == '__main__':
    frontier()
