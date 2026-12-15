"""The Black Crown: the hidden underground kingdom of a thousand-year-old king.

Built offline in code, in the house style of make_plate7.py (whose helpers this imports, with a few
from make_plate8a.py and make_plate10.py): art at 3 screen pixels per art pixel, hard edges, short
ramps that meet in an ordered dither; only mist, smoke and glow are soft. No picture is read and no
image generator is used. No text or emblems. The look is a PROPOSAL awaiting the author.

A vast cavern under the world. Stalactites hang from a ceiling lost in the dark. Far off, a city of
black stone and iron climbs in terraces up a great stair to a throne on a stepped dais; over the
throne hangs a colossal black crown sculpture on three chains, its rim of tarnished gold catching
the braziers below it. Massive pillars banded in iron line the hall left and right, oxblood banners
hang between them and iron cages hang on chains along the walls. The torches burn cold (pale
blue-white), the braziers low and amber. The battle floor is polished black flagstone with a worn
oxblood runner down the middle, lit a little in the middle and kept even so units read on it; its
far edge is at screen y = 546, as in the other field plates.

Writes assets/bg/crown.png (1672 x 941) and crown_wide.png (2272 x 941; the normal plate is the
middle of the wide one). Run: python3 tools/make_plate11.py (prints the light positions).

Lights, in normal-plate pixels (x 0..1671, y 0..940; art pixel centres), as the script prints them:
  brazier                    487  487
  brazier                    772  280
  brazier                    904  280
  brazier                   1189  487
  cold torch                  19  349
  cold torch                 202  355
  cold torch                 352  358
  cold torch                 472  364
  cold torch                1204  364
  cold torch                1324  358
  cold torch                1474  355
  cold torch                1657  349
  crown rim (gold glint)     838  175
  stair lamp                 793  352
  stair lamp                 796  400
  stair lamp                 796  448
  stair lamp                 796  496
  stair lamp                 877  448
  stair lamp                 877  496
  stair lamp                 880  352
  stair lamp                 880  400
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate7 as P
from make_plate7 import *
from make_plate8a import edge, hanging, clouds
from make_plate10 import blend, catenary

LIGHTS = []                                   # (kind, art x, art y)
def light(kind, x, y): LIGHTS.append((kind, x, y))

# ------------------------------------------------------------------------------------------------
# palettes
# ------------------------------------------------------------------------------------------------
CAVE = hexs('#020203', '#040406', '#06060a', '#09090f', '#0d0d15', '#12121b', '#181822', '#1f1e2a')
ST = hexs('#050508', '#09090e', '#0e0e15', '#15141d', '#1d1b26', '#272431', '#33303e', '#433f4e',
          '#575264', '#6e687c')
IR = hexs('#060709', '#0d0f13', '#16191e', '#21252b', '#2e3339', '#3e444b', '#555b62')
GD = hexs('#1a1206', '#2e200a', '#47320e', '#644814', '#82601c', '#a07c2a', '#bc9a40', '#d8bc66',
          '#f0dc98')
OX = hexs('#0e0307', '#1a050b', '#2a0810', '#3c0c16', '#50121c', '#661a24', '#7c262e', '#923636')
CO = hexs('#08202a', '#123c4a', '#24667a', '#4a98a8', '#86cad2', '#c4f0f2', '#f2ffff')
FI = hexs('#3e120c', '#6e2810', '#a04614', '#d06c1c', '#ee9430', '#ffbe58', '#ffe49c', '#fff6d8')
HAZE = hx('#1a2a34'); COLDC = hx('#7ac8d4'); WARM = hx('#ff9a40')
TX = 379                                     # the throne (art x)
THY = 104                                    # the throne's seat (art y)
CRY = 40                                     # the crown's band (art y)

def fillmask(art, m, R, t, dith=0.8):
    m = m.astype(bool)
    art[m] = pick(R, t, dith)[m] if np.ndim(t) else R[int(np.clip(t, 0, 1) * (len(R) - 1))]

# ------------------------------------------------------------------------------------------------
# pieces
# ------------------------------------------------------------------------------------------------
def stalactites(art, base_y, n, lmin, lmax, R, seed, tone=0.3, hk=0.0, x0=-4, x1=AW + 4, wmin=3, wmax=9):
    """Teeth of rock hanging from the ceiling: lit a little on their left, dark on the right."""
    rng = np.random.default_rng(seed)
    m = M(); U = np.zeros((AH, AW), F32)
    for _ in range(n):
        x = rng.uniform(x0, x1); w = rng.uniform(wmin, wmax); L = rng.uniform(lmin, lmax)
        yb = base_y(x) if callable(base_y) else base_y
        pts = [(x - w, yb - 2), (x + w, yb - 2), (x + w * 0.35, yb + L * 0.6), (x + 0.5, yb + L), (x - w * 0.3, yb + L * 0.55)]
        poly(m, pts)
        x_lo, x_hi = int(max(0, x - w - 1)), int(min(AW, x + w + 2))
        sub = U[:, x_lo:x_hi]
        sub[:] = np.where(m[:, x_lo:x_hi] > 0, (XX[:, x_lo:x_hi] - x) / max(1.0, w), sub)
    mb = m.astype(bool)
    t = tone - U * 0.16 + (noise(seed + 1, 3, 9) - 0.5) * 0.14
    col = pick(R, t, 0.7)
    col[edge(mb, 0, 1)] = R[0]
    if hk: col = col * (1 - hk) + HAZE * hk
    art[mb] = col[mb]
    return mb

def building(m, x, yb, w, h, kind, rng):
    """A block of the black city: a tower, a hall with a pitched roof, or a battlemented keep."""
    rect(m, x, yb - h, x + w, yb)
    top = yb - h
    if kind == 0:                                         # a spire
        poly(m, [(x - 1, top), (x + w + 1, top), (x + w / 2 + 0.5, top - w * rng.uniform(1.4, 2.6) - 2)])
    elif kind == 1:                                       # a pitched hall
        poly(m, [(x - 1, top), (x + w + 1, top), (x + w / 2 + 0.5, top - w * 0.45)])
    elif kind == 2:                                       # battlements
        rect(m, x - 1, top - 1, x + w + 1, top)
        for bx in range(int(x), int(x + w + 1), 3): rect(m, bx, top - 3, bx + 1, top - 1)
    else:                                                 # a flat tower with a spiked cap
        rect(m, x - 1, top - 1, x + w + 1, top)
        for bx in (x, x + w / 2, x + w): line(m, bx, top - 1, bx, top - 4)

def cage(art, G, x, top, w, h, cy0, seed, hk=0.0, body=True):
    """An iron cage on a chain: a domed top, bars all round, hoops, a weighted foot."""
    rng = np.random.default_rng(seed)
    x = int(x); top = int(top)
    ch = M()
    for y in range(int(cy0), top - 3):
        if (y - cy0) % 3 != 2: ch[y, x] = 1
        else: ch[y, x - 1] = 1; ch[y, x + 1] = 1
    art[ch.astype(bool)] = IR[3] * (1 - hk) + HAZE * hk
    art[top - 3:top, x] = IR[4]
    hw = w // 2; dome = max(3, w // 3)
    # the inside darkens what is behind it
    inn = M(); rect(inn, x - hw, top + dome, x + hw, top + h); cv2.ellipse(inn, (x, top + dome), (hw, dome), 0, 180, 360, 1, -1)
    ib = inn.astype(bool)
    art[ib] = art[ib] * 0.45
    if body:                                                            # a slumped shape inside
        bm = M()
        cv2.ellipse(bm, (x - 1, top + h - 4), (max(2, hw - 3), max(2, h // 5)), 0, 180, 360, 1, -1)
        disc(bm, x - hw // 3, top + h - h // 3 - 1, max(1, w // 7))
        bb = bm.astype(bool) & ib
        art[bb] = ST[2] * (1 - hk) + HAZE * hk
        art[edge(bb, 1, 0)] = ST[4] * (1 - hk) + HAZE * hk
    bars = M()
    for bx in range(x - hw, x + hw + 1, 2):
        dy = int(round(dome * (1 - ((bx - x) / max(1, hw)) ** 2) ** 0.5))
        rect(bars, bx, top + dome - dy, bx, top + h)
    cv2.ellipse(bars, (x, top + dome), (hw, dome), 0, 180, 360, 1, 1)
    for hy in (top + dome, top + dome + (h - dome) // 2, top + h):
        rect(bars, x - hw, hy, x + hw, hy)
    rect(bars, x - hw - 1, top + h, x + hw + 1, top + h + 1)
    bb = bars.astype(bool)
    t = 0.45 - (XX - x) / max(1.0, hw) * 0.22
    col = pick(IR, t, 0.5)
    col[edge(bb, 1, 0)] = IR[6]
    if hk: col = col * (1 - hk) + HAZE * hk
    art[bb] = col[bb]
    art[top + h + 2:top + h + 4, x] = IR[2]
    return bb

def torch(art, G, x, y, k=0.3, refl=0.0, hk=0.0):
    """A cold torch in an iron sconce: a pale blue-white flame."""
    x, y = int(x), int(y)
    art[y:y + 5, x] = IR[3]; art[y + 1, x - 1] = IR[4]; art[y + 1, x + 1] = IR[2]
    art[y, x - 1:x + 2] = IR[4]
    art[y - 1, x - 1:x + 2] = CO[3]; art[y - 2, x - 1:x + 2] = CO[4]; art[y - 2, x] = CO[6]
    art[y - 3, x] = CO[5]; art[y - 4, x + (1 if (x + y) % 2 else 0)] = CO[3]
    glow(G, x, y - 2, 4, 4, CO[5], k); glow(G, x, y - 1, 14, 12, CO[3], k * 0.35)
    if refl: glow(G, x, HZ + (HZ - y) * 0.9 + 4, 4, 12, CO[3], k * refl)
    light('cold torch', x, y - 2)

def brazier(art, G, x, yb, s, k=0.4):
    """A tall iron brazier on three legs: a wide bowl of coals, low amber fire, sparks."""
    x, yb = int(x), int(yb)
    m = M()
    line(m, x, yb - s * 6, x - s * 3, yb); line(m, x, yb - s * 6, x + s * 3, yb); line(m, x, yb - s * 6, x, yb)
    rect(m, x - 1, yb - s * 9, x + 1, yb - s * 6)
    mb = m.astype(bool)
    art[mb] = IR[2]; art[edge(mb, 0, -1)] = IR[4]
    bw = s * 4 + 1
    bowl = M(); cv2.ellipse(bowl, (x, yb - s * 10), (bw, s * 2 + 1), 0, 0, 180, 1, -1)
    rect(bowl, x - bw - 1, yb - s * 10 - 1, x + bw + 1, yb - s * 10)
    bb = bowl.astype(bool)
    art[bb] = pick(IR, 0.35 - (XX - x) / max(1.0, bw) * 0.2, 0.5)[bb]
    art[bb & ~np.roll(bb, 1, 0)] = GD[5]                                # the gilded lip
    art[bb & (YY == yb - s * 10 + 1)] = GD[3]
    # coals and the fire
    fy = yb - s * 10 - 2
    for i in range(-bw + 1, bw):
        hh = int((1 - (abs(i) / bw) ** 1.6) * s * 4 * (0.6 + 0.4 * hash2(i, x, 3))) + 1
        for j in range(hh):
            f = j / max(1, hh)
            art[fy - j, x + i] = FI[int(np.clip(6 - f * 5 - (abs(i) / bw) * 2 + (hash2(i, j, x) - 0.5) * 1.5, 1, 7))]
    art[fy + 1, x - bw + 1:x + bw] = FI[2]
    glow(G, x, fy - s * 2, s * 4, s * 4, FI[5], k); glow(G, x, fy, s * 16, s * 12, FI[3], k * 0.35)
    glow(G, x, HZ + (HZ - fy) * 0.9 + 4, s * 4, s * 14, FI[3], k * 0.3)
    light('brazier', x, fy - s * 2)
    rng = np.random.default_rng(x)
    for _ in range(int(6 * s)):
        sx, sy = x + rng.normal(0, s * 2), fy - s * 4 - abs(rng.normal(0, s * 8))
        if 0 <= int(sy) < AH and 0 <= int(sx) < AW: art[int(sy), int(sx)] = FI[int(rng.integers(4, 7))]

def chain_line(m, xa, ya, xb, yb, sag=0.0):
    xs, ys = catenary(xa, ya, xb, yb, sag)
    for i, (x, y) in enumerate(zip(xs, ys)):
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < AW and 0 <= yi < AH:
            if i % 3 != 2: m[yi, xi] = 1
            elif 0 < xi < AW - 1: m[yi, xi - 1] = 1; m[yi, xi + 1] = 1

def pillar(art, G, x, w, ytop, yb, seed, lit=1, hk=0.0, cap_y=None):
    """A massive pillar of black stone: round shading, iron bands, a gilded capital and a plinth."""
    m = M(); rect(m, x - w, ytop, x + w, yb)
    rect(m, x - w - 3, yb - 8, x + w + 3, yb); rect(m, x - w - 2, yb - 11, x + w + 2, yb - 8)
    cy = ytop if cap_y is None else cap_y
    rect(m, x - w - 3, cy, x + w + 3, cy + 5); rect(m, x - w - 2, cy + 5, x + w + 2, cy + 8)
    mb = m.astype(bool)
    u = np.clip((XX - x) / (w + 3.0), -1, 1)
    nrm = np.sqrt(np.clip(1 - u * u, 0, 1))
    lam = np.clip(-u * lit * 0.45 + nrm * 0.45, 0, 1)
    blocks = (((YY + (hash2(x, 0, seed) * 9).astype(int)) % 11) == 0)
    t = 0.08 + lam * 0.5 - blocks * 0.1 + (noise(seed, 4, 8) - 0.5) * 0.08
    col = pick(ST, t, 0.8)
    # iron bands
    band = np.zeros((AH, AW), bool)
    for by in range(int(cy) + 20, int(yb) - 14, 26):
        band |= (YY >= by) & (YY < by + 3)
    bcol = pick(IR, 0.2 + lam * 0.7, 0.6)
    col = np.where((band & mb)[..., None], bcol, col)
    rivet = band & ((YY - 1) % 26 == 0) & ((XX - x) % 4 == 0)
    col[rivet & mb] = IR[6]
    # gilded capital and plinth trims
    trim = mb & (((YY >= cy) & (YY < cy + 8)) | ((YY >= yb - 11) & (YY < yb - 8)))
    gcol = pick(GD, 0.08 + lam * 0.6, 0.6)
    col[trim] = gcol[trim]
    col[trim & ~np.roll(trim, 1, 0)] = GD[min(8, 4 + int(lam.max() * 3))]
    col[edge(mb, 0, -lit)] = ST[0]
    if hk: col = col * (1 - hk) + HAZE * hk
    art[mb] = col[mb]
    return mb

# ------------------------------------------------------------------------------------------------
# the plate
# ------------------------------------------------------------------------------------------------
def crown():
    rng = np.random.default_rng(111)
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)

    # --- the cavern's dark: a far back wall of rock, a cold breath of light around the throne ----
    t = np.clip(YY / HZ, 0, 1)
    rise = np.exp(-((XX - TX) / 170.0) ** 2 - ((YY - 110) / 90.0) ** 2)
    rockn = noise(3, 24, 10) * 0.6 + noise(4, 6, 3) * 0.4
    art[:] = pick(CAVE, t * 0.45 + rise * 0.4 + (rockn - 0.5) * 0.25)
    strata = (((YY + (noise(5, 30, 8) * 10).astype(int)) % 9) == 0) & (DITH > 0.35) & (YY < HZ)
    art[strata] = art[strata] * 0.7
    # far cavern wall: shelves of rock that step down toward the middle
    for i, (y0, k_) in enumerate(((58, 0.32), (82, 0.3), (104, 0.28))):
        prof = y0 + noise1(20 + i, 40) * 18 + np.abs(XX[0] - TX) * -0.08
        sh = (YY >= prof[None, :]) & (YY < prof[None, :] + 2)
        art[sh] = art[sh] * 0.6 + hx('#2a3440') * 0.4 * k_ * 3

    # --- the far ceiling: haze-thick stalactites -------------------------------------------------
    stalactites(art, lambda x: 4 + 8 * math.sin(x * 0.02), 120, 14, 46, CAVE, 7, tone=0.5, hk=0.3)

    # --- the city: terraces of black stone climbing to the dais, lit windows ---------------------
    def terrace_y(x): return HZ - 8 - max(0, 70 - abs(x - TX) * 0.32)
    for row, (hk_, step, hmin, hmax) in enumerate(((0.5, 7, 8, 22), (0.36, 8, 6, 20), (0.22, 9, 5, 16))):
        bm = M(); wins = []
        x = 96 - row * 30
        while x < AW - 96 + row * 30:
            w = int(rng.integers(4, 10 - row))
            if abs(x + w / 2 - TX) < 44 - row * 4: x += w + 2; continue
            yb = int(terrace_y(x + w / 2) + row * 9)
            h = int(rng.uniform(hmin, hmax))
            building(bm, x, yb, w, h, int(rng.integers(0, 4)), rng)
            for _ in range(int(rng.integers(0, 4))):
                wins.append((x + int(rng.integers(1, max(2, w - 1))), yb - int(rng.integers(2, max(3, h - 2)))))
            x += w + int(rng.integers(0, 4))
        bb = bm.astype(bool)
        solid(art, bb, ST, 2 + row, 31 + row, brick=(6, 3), var=0.5, haze=HAZE, hk=hk_, edges=False)
        art[edge(bb, 1, 0)] = ST[5] * (1 - hk_) + hx('#3a5a66') * hk_
        art[edge(bb, 0, 1)] = ST[0] * (1 - hk_) + HAZE * hk_
        for (wx, wy) in wins:
            if not bb[wy, wx]: continue
            c = CO[4] if hash2(wx, wy, 2) > 0.45 else GD[6]
            art[wy, wx] = c * (1 - hk_ * 0.5) + HAZE * hk_ * 0.5
            if hash2(wx, wy, 3) > 0.7 and bb[wy + 1, wx]: art[wy + 1, wx] = c * 0.6
            glow(G, wx, wy, 2, 2, c, 0.08)
        # the terrace walls under each row
        tw = M()
        for xx in range(0, AW):
            yy = int(terrace_y(xx) + row * 9)
            tw[yy:yy + 3, xx] = 1
        twb = tw.astype(bool)
        art[twb] = ST[3] * (1 - hk_) + HAZE * hk_
        art[twb & ~np.roll(twb, 1, 0)] = ST[6] * (1 - hk_) + hx('#3a5a66') * hk_
        mist(art, terrace_y(TX + 160) + row * 9, 6, hx('#22343e'), 0.35, 40 + row, sx=60)

    # the great stair and the stepped dais, the throne on top
    dm = M()
    for k in range(9):
        hw = 70 - k * 6.5; y1 = HZ - 4 - k * 8; y0 = y1 - 8
        rect(dm, TX - hw, y0, TX + hw, y1)
    db = dm.astype(bool)
    rows8 = (HZ - 4 - YY) // 8
    dt = 0.3 + rows8 * 0.02 + (noise(61, 8, 4) - 0.5) * 0.1
    art[db] = pick(ST, dt, 0.7)[db] * 0.8 + HAZE * 0.2
    stepedge = db & (((HZ - 4 - YY) % 8) == 7)
    art[stepedge] = ST[6] * 0.7 + hx('#4a7080') * 0.3
    art[db & (((HZ - 4 - YY) % 8) == 0)] = ST[1]
    art[edge(db, 0, -1)] = ST[0]
    # the stair: a lighter run up the middle, with lamps on both sides
    sm = db & (np.abs(XX - TX) <= 10 + (YY - 100) * 0.04)
    art[sm & (((HZ - 4 - YY) % 2) == 0)] = ST[5] * 0.8 + HAZE * 0.2
    art[sm & (((HZ - 4 - YY) % 2) == 1)] = ST[3] * 0.8 + HAZE * 0.2
    for k in range(1, 9, 2):
        y = HZ - 4 - k * 8 - 1
        for sx in (-1, 1):
            lx = int(TX + sx * (13 + k * 0.2)); art[y - 3:y, lx] = IR[3]
            art[y - 4, lx] = CO[5]; art[y - 5, lx] = CO[4]
            glow(G, lx, y - 4, 3, 3, CO[4], 0.18)
            light('stair lamp', lx, y - 4)
    # the throne: black, high-backed, gold-rimmed, two braziers beside it
    th = M(); sy = THY
    rect(th, TX - 7, sy - 8, TX + 7, sy)
    rect(th, TX - 9, sy - 12, TX - 6, sy); rect(th, TX + 6, sy - 12, TX + 9, sy)
    poly(th, [(TX - 6, sy - 8), (TX + 6, sy - 8), (TX + 5, sy - 34), (TX, sy - 42), (TX - 5, sy - 34)])
    for s_ in (-1, 1):
        poly(th, [(TX + s_ * 6, sy - 8), (TX + s_ * 9, sy - 8), (TX + s_ * 8, sy - 30), (TX + s_ * 7, sy - 36)])
    tb = th.astype(bool)
    art[tb] = ST[0]
    art[edge(tb, 0, 1) | edge(tb, 0, -1)] = GD[4]; art[edge(tb, 1, 0)] = GD[6]
    art[sy - 30:sy - 10, TX] = OX[3]                                    # a strip of oxblood up the back
    # a seated shadow in it: the king, hardly more than a darker shape
    km = M(); rect(km, TX - 3, sy - 16, TX + 3, sy - 4); disc(km, TX, sy - 19, 2)
    art[km.astype(bool) & tb] = CAVE[0]
    art[sy - 22, TX - 2:TX + 3] = GD[5]                                 # a glint on the brow
    brazier(art, G, TX - 22, THY + 3, 1, 0.34); brazier(art, G, TX + 22, THY + 3, 1, 0.34)

    # --- the hanging crown: a colossus of black iron on three chains ---------------------------
    chm = M()
    for (ax_, bx_) in ((TX - 90, TX - 42), (TX, TX), (TX + 90, TX + 42)):
        chain_line(chm, ax_, -2, bx_, CRY - 6, 0)
    art[chm.astype(bool)] = IR[3]
    art[chm.astype(bool) & (DITH > 0.6)] = GD[2]
    cm = M(); hw = 48
    cv2.ellipse(cm, (TX, CRY + 12), (hw, 7), 0, 0, 180, 1, -1)               # the band's lower curve
    rect(cm, TX - hw, CRY, TX + hw, CRY + 12)
    # the tines: five, the middle tallest, each with a ball at its tip
    tines = [(-40, 18), (-20, 28), (0, 38), (20, 28), (40, 18)]
    for (dx, hgt) in tines:
        bw = 7 if dx else 9
        poly(cm, [(TX + dx - bw, CRY + 1), (TX + dx + bw, CRY + 1), (TX + dx + 1, CRY - hgt), (TX + dx, CRY - hgt)])
        disc(cm, TX + dx, CRY - hgt - 2, 2 if dx else 3)
    # arches between the tines
    for dx in (-30, -10, 10, 30):
        cv2.ellipse(cm, (TX + dx, CRY + 1), (6, 6), 0, 180, 360, 1, -1)
    cb = cm.astype(bool)
    glow(G, TX, CRY - 4, 80, 34, hx('#2a4a58'), 0.16)
    halo = cv2.dilate(cm, np.ones((3, 3), np.uint8)).astype(bool) & ~cb
    art[halo] = art[halo] * 0.6 + hx('#24384a') * 0.4
    u = (XX - TX) / float(hw)
    nrm = np.sqrt(np.clip(1 - u * u, 0, 1))
    ct = 0.18 + nrm * 0.4 - u * 0.14 + (noise(71, 5, 5) - 0.5) * 0.1 + np.clip((YY - CRY) / 20.0, 0, 1) * 0.12
    art[cb] = pick(IR, ct, 0.7)[cb]
    # the gold: the band's rims, a row of studs, the tines' edges and balls; lit from below
    band = cb & (YY >= CRY) & (YY <= CRY + 13 + 7 * nrm)
    rimtop = band & (np.abs(YY - CRY) <= 1)
    lowrim = cb & ~np.roll(cb, -1, 0)
    lowrim2 = np.roll(lowrim, -1, 0) & cb
    gt = 0.3 + nrm * 0.45 - u * 0.12
    art[rimtop] = pick(GD, gt, 0.6)[rimtop]
    art[lowrim] = pick(GD, gt + 0.25, 0.6)[lowrim]
    art[lowrim2] = pick(GD, gt, 0.6)[lowrim2]
    stud_y = CRY + 6
    for sx_ in range(-hw + 5, hw - 3, 8):
        yy = int(stud_y + 4 * math.sqrt(max(0, 1 - (sx_ / hw) ** 2)))
        xx = TX + sx_
        art[yy - 1:yy + 2, xx - 1:xx + 2] = GD[4]; art[yy, xx] = OX[6] if (sx_ // 8) % 2 else GD[7]
        art[yy - 1, xx - 1] = GD[7]
    tedge = cb & (YY < CRY) & (edge(cb, 0, 1) | edge(cb, 0, -1))
    art[tedge] = GD[3]
    tin = cb & (YY < CRY) & (np.roll(edge(cb, 0, -1), 1, 1))
    art[tin & (DITH > 0.4)] = GD[2]
    art[cb & (YY < CRY) & edge(cb, 0, -1)] = GD[5]
    for (dx, hgt) in tines:
        r_ = 2 if dx else 3
        art[CRY - hgt - 2 - r_ // 2, TX + dx - 1] = GD[8]
        glow(G, TX + dx, CRY - hgt - 2, 3, 3, GD[7], 0.1)
    # the braziers' light under its rim
    glow(G, TX, CRY + 18, 60, 8, FI[4], 0.14)
    glow(G, TX, CRY + 6, 90, 50, hx('#2a1a10'), 0.3)
    light('crown rim (gold glint)', TX, CRY + 18)
    # a long drip of chain hanging from the crown's middle down toward the throne
    dch = M(); chain_line(dch, TX, CRY + 20, TX, THY - 48, 0)
    art[dch.astype(bool)] = IR[2]
    mist(art, 70, 22, hx('#0e161c'), 0.35, 8, sx=100)

    # --- the hall: walls, pillars, banners and cages --------------------------------------------
    # the side walls of the hall, receding to the city
    for side in (-1, 1):
        wm = M()
        xo = TX + side * 150
        poly(wm, [(xo, HZ - 60), (xo + side * 400, HZ - 220), (xo + side * 400, HZ + 4), (xo, HZ + 1)])
        wb = wm.astype(bool)
        wt = 0.18 + (noise(81 + side, 10, 6) - 0.5) * 0.12 + np.clip(np.abs(XX - TX) / 600.0, 0, 1) * 0.1
        col = pick(ST, wt, 0.7)
        course = wb & ((((YY - HZ) * 1.0 + (XX - xo) * side * 0.4).astype(int) % 7) == 0)
        col[course] = col[course] * 0.7
        art[wb] = (col * 0.85 + HAZE * 0.15)[wb]
    # pillars, far to near, both sides
    pl = [(-1, 250, 5, HZ + 1, 120), (-1, 208, 7, HZ + 3, 160), (-1, 156, 9, HZ + 6, 210), (-1, 92, 12, HZ + 10, 260), (-1, 20, 15, HZ + 16, 300),
          (1, 508, 5, HZ + 1, 120), (1, 550, 7, HZ + 3, 160), (1, 602, 9, HZ + 6, 210), (1, 666, 12, HZ + 10, 260), (1, 738, 15, HZ + 16, 300)]
    tops = {}
    for (side, x, w, yb, hgt) in pl:
        hk_ = max(0.0, 0.32 - w * 0.022)
        pillar(art, G, x, w, -4, yb, x, lit=-side, hk=hk_, cap_y=max(-4, yb - hgt))
        tops[x] = max(-4, yb - hgt)
    # oxblood banners hung between the pillars
    for (x, y, w, L, tail) in ((226, 50, 11, 84, 2), (178, 34, 14, 112, 2), (120, 16, 18, 150, 1),
                               (522, 50, 11, 84, 2), (568, 34, 14, 112, 2), (626, 16, 18, 150, 1)):
        mb = hanging(art, x, y, w, L, OX, (IR[1], GD[4]), x, sway=0.8, lit=1 if x < TX else -1, tail=tail)
        # a gold hem near the foot and a gold stripe down the middle
        hem = mb & (YY > y + L - w * 0.9 - 4) & (YY < y + L - w * 0.9 - 2)
        art[hem] = GD[4]
        stripe = mb & (np.abs(XX - (x + w // 2)) < 1) & (YY < y + L - w)
        art[stripe] = OX[5]
    # cages on chains along the walls, some hanging from the pillars' heads
    cages = [(232, 92, 9, 16, 0.3), (190, 112, 11, 20, 0.22), (136, 60, 14, 24, 0.12), (66, 92, 18, 30, 0.0),
             (528, 96, 9, 16, 0.3), (572, 70, 11, 20, 0.22), (622, 110, 14, 24, 0.12), (694, 78, 18, 30, 0.0)]
    for i, (x, top, w, h, hk_) in enumerate(cages):
        cage(art, G, x, top, w, h, -2, 400 + i, hk=hk_, body=(i % 3 != 1))
    # cold torches on the pillars
    for (side, x, w, yb, hgt) in pl:
        if 40 < x < 720:
            tx_ = x - side * (w + 2)
            torch(art, G, tx_, yb - 50 - w * 2, 0.26 + w * 0.01, refl=0.25)
    # the far edge of the floor: a low black step with a gold line
    art[HZ - 2:HZ, :] = ST[2]; art[HZ - 2, :] = GD[3] * 0.6 + ST[2] * 0.4
    mist(art, HZ - 6, 10, hx('#1c2c36'), 0.45, 9, sx=90)

    # --- the floor: polished black flagstones, an oxblood runner, reflections -------------------
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    zl, xl, tile = grid_lines(48, 34, seed=13)
    d, Z, X = persp()
    pool = np.exp(-((XX - CX) / 250.0) ** 2 - ((YY - (HZ + 46)) / 70.0) ** 2)
    base = pick(ST, 0.42 - s * 0.18 + (tile - 0.5) * 0.1 + (noise(31, 50, 6) - 0.5) * 0.05 + pool * 0.14, 0.8)
    js = np.clip((YY - HZ - 10) / 90.0, 0, 1)
    jt = (zl | xl) & (YY > HZ + 8)
    base = np.where(jt[..., None], base * (1 - 0.45 * js)[..., None], base)
    hl = np.roll(zl, 1, 0) & ~zl & (YY > HZ + 20) & (DITH > 0.3); base[hl] = base[hl] * 0.7 + ST[7] * 0.3
    # the runner: a band in perspective, worn, a gold border
    rw = np.abs(X) < 44
    rb = np.abs(np.abs(X) - 44) < np.maximum(Z / 300.0 * 2.2, 0.5) * 1.6
    fl = YY >= HZ
    rt = 0.34 - s * 0.18 + (noise(33, 6, 3) - 0.5) * 0.12 + pool * 0.08
    run = pick(OX, rt, 0.8) * 0.72 + pick(ST, rt + 0.1, 0.8) * 0.28
    worn = (noise(34, 18, 5) > 0.66) & (YY > HZ + 20)
    run[worn] = run[worn] * 0.8 + ST[3] * 0.2
    base[rw & fl] = run[rw & fl]
    base[rb & fl & (YY > HZ + 1)] = (pick(GD, 0.26 - s * 0.16 + pool * 0.14, 0.6) * 0.8 + ST[3] * 0.2)[rb & fl & (YY > HZ + 1)]
    cr, _ = crack_mask(80, 6, 1.0, part=0.35)
    base[cr & ~rw] = ST[0]
    refl = mirror(art, base, 1.0, dark=0.75, stretch=0.9, ripple=0.3, seed=12)
    wet = np.clip(0.5 - 0.3 * np.clip((YY - HZ) / 110.0, 0, 1) - rw * 0.3 - pool * 0.2, 0, 0.8)[..., None]
    art[fl] = (base * (1 - wet) + refl * wet)[fl]
    dashes(art, 70, ST[7], 41, HZ + 3, AH - 30, k=0.25, lmin=2, lmax=12)
    dashes(art, 30, CO[3], 42, HZ + 3, HZ + 60, k=0.2, lmin=2, lmax=10)
    # braziers along the floor's far edge, cold mist lying low
    for (x, s_) in ((262, 2), (496, 2)):
        brazier(art, G, x, HZ + 6, s_, 0.42)
    mist(art, HZ + 8, 8, hx('#1e3440'), 0.4, 17)
    mist(art, HZ + 60, 18, hx('#16242e'), 0.2, 18, sx=120)
    glow(G, CX, HZ + 44, 220, 36, hx('#3a5462'), 0.14)
    glow(G, CX, HZ + 60, 120, 28, hx('#5a3a2a'), 0.08)

    # --- the near corners: fallen cages, chains, stalagmites, rubble ----------------------------
    sg = M()
    for (x, yb, w, h) in ((14, AH + 2, 18, 120), (56, AH + 2, 10, 60), (104, AH + 2, 7, 34), (700, AH + 2, 12, 70), (746, AH + 2, 18, 130), (656, AH + 2, 7, 30)):
        poly(sg, [(x - w, yb), (x + w, yb), (x + w * 0.3, yb - h * 0.6), (x + 1, yb - h), (x - w * 0.4, yb - h * 0.5)])
    sgb = sg.astype(bool)
    sgt = 0.24 - (XX - CX) * 0.0 + (noise(91, 3, 8) - 0.5) * 0.14 + np.where(XX < CX, 0.08, -0.04)
    art[sgb] = pick(ST, sgt, 0.7)[sgb]
    art[edge(sgb, 0, 1) & (XX < CX)] = ST[0]; art[edge(sgb, 0, -1) & (XX > CX)] = ST[0]
    art[edge(sgb, 0, -1) & (XX > CX) & (DITH > 0.5)] = ST[0]
    art[edge(sgb, 0, 1) & (XX > CX)] = ST[5] * 0.6 + CO[3] * 0.4
    art[edge(sgb, 0, -1) & (XX < CX)] = ST[5] * 0.6 + CO[3] * 0.4
    # broken drums of a fallen pillar, gold-trimmed, at the near corners; a planted blade
    fm = M()
    for (x, y, w, h_) in ((140, 282, 34, 30), (176, 296, 20, 18), (108, 262, 22, 54), (628, 284, 30, 28), (660, 258, 24, 58), (596, 300, 16, 14)):
        poly(fm, [(x - w // 2, y + h_), (x + w // 2, y + h_), (x + w // 2 - 2, y + 3), (x + 3, y), (x - w // 2 + 1, y + 5)])
    fb = fm.astype(bool)
    solid(art, fb, ST, 2, 51, brick=(12, 5), var=0.6, edges=False)
    art[edge(fb, 1, 0)] = GD[4]; art[np.roll(edge(fb, 1, 0), 1, 0) & fb] = GD[2]
    art[edge(fb, 0, -1) & (XX < CX)] = ST[6] * 0.6 + CO[3] * 0.4; art[edge(fb, 0, 1) & (XX > CX)] = ST[6] * 0.6 + CO[3] * 0.4
    for (x, y, L) in ((196, 270, 30), (574, 276, 26)):
        bl = M(); rect(bl, x, y, x + 1, y + L); bb_ = bl.astype(bool)
        art[bb_] = IR[5]; art[bb_ & (XX == x + 1)] = IR[3]
        art[y - 1, x - 3:x + 5] = GD[4]; art[y - 6:y - 1, x:x + 2] = OX[3]; art[y - 7, x:x + 2] = GD[5]
        art[y + L:y + L + 1, x - 3:x + 5] *= 0.5
    # chains on the floor
    ch = M()
    chain_line(ch, 100, AH - 6, 190, AH - 12, 4); chain_line(ch, 570, AH - 10, 680, AH - 4, 5)
    chb = ch.astype(bool); art[chb] = IR[4]; art[chb & (DITH > 0.5)] = IR[6]
    # rubble and bones
    rb_ = M()
    for _ in range(30):
        x = rng.uniform(100, 660); y = rng.uniform(HZ + 20, AH - 6)
        if abs(x - CX) < 140 + (y - HZ) * 0.9: continue
        sc = 1 + (y - HZ) / 30.0
        cv2.ellipse(rb_, (int(x), int(y)), (max(1, int(rng.uniform(1.5, 3) * sc)), max(1, int(rng.uniform(0.6, 1.2) * sc))), 0, 0, 360, 1, -1)
    rbb = rb_.astype(bool)
    art[np.roll(rbb, 1, 0) & ~rbb] *= 0.5
    art[rbb] = pick(ST, 0.35 + (hash2(XX // 3, YY // 2, 4) - 0.5) * 0.2, 0.6)[rbb]
    art[edge(rbb, 1, 0)] = ST[7]

    # --- the near ceiling: black teeth over the top of the picture -------------------------------
    stalactites(art, lambda x: -2 + 6 * math.sin(x * 0.05) + max(0, abs(x - TX) - 200) * 0.1, 70, 10, 40, CAVE, 9, tone=0.35, wmin=4, wmax=12)
    stalactites(art, lambda x: -2, 26, 30, 70, CAVE, 10, tone=0.3, wmin=6, wmax=14, x0=-10, x1=170)
    stalactites(art, lambda x: -2, 26, 30, 70, CAVE, 11, tone=0.3, wmin=6, wmax=14, x0=590, x1=AW + 10)

    # dust and cold motes drifting
    for _ in range(110):
        x = int(rng.uniform(0, AW)); y = int(rng.uniform(20, HZ + 10))
        art[y, x] = art[y, x] * 0.4 + (CO[3] if rng.random() < 0.6 else GD[5]) * 0.6
    tex = 1.0 + 0.1 * (noise(95, 60, 6) - 0.5)
    finish('crown', art, G, tex_k=0.3, bottom=0.6, side=0.6)
    pts = sorted(set((k, int(round(x * PX - PAD + 1)), int(round(y * PX + 1))) for k, x, y in LIGHTS),
                 key=lambda p: (p[0], p[1]))
    print('lights (normal plate px, x in 0..1671):')
    for k, x, y in pts:
        if -20 <= x <= W0 + 20: print(f'  {k:24s} {x:5d} {y:4d}')

if __name__ == '__main__':
    crown()
