"""Four plates painted from scratch: the Drowned Ruins, the Hollow Archive, Inside the Moon and the
Moonwell Depths.

These replace the earlier plates of the same names, which were cut out of (or recoloured from) the
author's reference pictures. Nothing here reads a picture: every pixel is painted in code, in the
house style of tools/make_plate7.py (whose helpers it reuses): 3 screen pixels per art pixel, hard
edges, short colour ramps with ordered dither; only mist and glow are soft. The floor is the same
mirrored perspective plane (its far edge at screen y = 546).

No text, names, letters, runes or emblems are drawn; books have plain coloured spines.
Writes assets/bg/<name>.png (1672 x 941) and <name>_wide.png (2272 x 941; the normal plate is the
middle of the wide one).
Run: python3 tools/make_plate8b.py [ruins archive moon depths]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_plate7 import *          # noqa: F401,F403  (canvas, ramps, masks, mirror, finish ...)

def A(sx): return (sx + PAD) / PX      # a screen x on the normal plate -> art x
def AY(sy): return sy / PX

# ------------------------------------------------------------------------------------------------
# shared pieces
# ------------------------------------------------------------------------------------------------
def blend(img, m, c, a):
    """Lay a colour over a mask at a stepped strength (an ordered dither between the steps)."""
    m = m.astype(bool)
    a = np.broadcast_to(np.asarray(a, F32), m.shape)
    q = np.floor(a * 6 + DITH) / 6.0
    q = np.clip(q, 0, 1)[m][:, None]
    img[m] = img[m] * (1 - q) + np.asarray(c, F32) * q

def beam(img, x0, y0, x1, y1, w0, w1, col, a0, a1=0.0, occ=None):
    """A shaft of light from (x0, y0) to (x1, y1), w0 wide at the top and w1 at the foot, its
    strength stepped from a0 to a1. Hard edges, as the lighthouse beams in Port Vesper."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    u = (XX - x0) * ux + (YY - y0) * uy                     # along the shaft
    v = -(XX - x0) * uy + (YY - y0) * ux                    # across
    f = np.clip(u / L, 0, 1)
    half = (w0 + (w1 - w0) * f) * 0.5
    m = (u >= 0) & (u <= L) & (np.abs(v) <= half)
    if occ is not None: m &= ~occ.astype(bool)
    a = a0 + (a1 - a0) * f
    a = a * (1 - 0.45 * (np.abs(v) / np.maximum(half, 0.5)) ** 2)
    blend(img, m, col, a)
    return m

def jag_top(m, x0, x1, top, depth, seed, slope=0.0):
    """Break the head of a wall or tower: knock out ragged steps from its top."""
    rng = np.random.default_rng(seed)
    x0, x1 = int(max(0, x0)), int(min(AW - 1, x1))
    d = 0.0
    for x in range(x0, x1 + 1):
        if rng.random() < 0.35: d = rng.uniform(0, depth)
        cut = int(d + slope * (x - x0))
        if cut > 0: m[max(0, int(top)):max(0, int(top) + cut), x] = 0

def tower(m, holes, x, w, top, yb, rng, kind, win=True, dark=None):
    """A tower: kind 0 broken head, 1 spire, 2 crenels, 3 dome, 4 broken spire. Its arched windows
    are cut through (holes); returns the window centres."""
    rect(m, x - w, top, x + w, yb)
    if kind == 1 or kind == 4:
        poly(m, [(x - w - 2, top), (x + w + 2, top), (x, top - w * 2.6)])
        rect(m, x - w - 2, top - 1, x + w + 2, top + 1)
        if kind == 4: jag_top(m, x - w - 2, x + w + 2, top - w * 2.6, w * 1.6, int(rng.integers(1 << 20)), 0.3)
    elif kind == 2:
        rect(m, x - w - 2, top - 3, x + w + 2, top + 2)
        for i in range(-w - 2, w + 2, 4): rect(m, x + i, top - 6, x + i + 1, top - 3)
    elif kind == 3:
        cv2.ellipse(m, (int(x), int(top)), (int(w), int(w * 0.9)), 0, 180, 360, 1, -1)
        rect(m, x, int(top - w * 0.9) - 5, x, int(top - w * 0.9))
    else:
        jag_top(m, x - w, x + w, top, max(4, w * 1.2), int(rng.integers(1 << 20)), rng.uniform(-0.4, 0.4))
    cs = []
    if win:
        ww = max(1, w // 3)
        for wy in range(int(top) + 10, int(yb) - 12, int(rng.integers(18, 26))):
            if rng.random() < 0.8:
                arch(holes, x, wy + ww * 3, ww, ww * 2, ww + 1, power=2.2); cs.append((x, wy + ww * 2))
    return cs

def ivy(m, src, rng, n, lmin, lmax):
    """Strands hanging from the ledges of a mask."""
    ledge = src.astype(bool) & ~np.roll(src.astype(bool), -1, 0)
    ys, xs = np.nonzero(ledge)
    if len(xs) == 0: return
    for i in rng.choice(len(xs), min(n, len(xs)), replace=False):
        x, y = xs[i], ys[i]; ln = int(rng.uniform(lmin, lmax)); sw = rng.uniform(-0.15, 0.15)
        for k in range(ln):
            xx_ = int(round(x + sw * k + 0.6 * math.sin(k * 0.5)))
            if 0 <= xx_ < AW and 0 <= y + k < AH and (k < ln - 2 or k % 2 == 0): m[y + k, xx_] = 1

def hang(cloth, fold, x, y, w, ln, rng):
    """A plain hanging banner: a cloth strip from a rod, swaying a little, its foot torn."""
    ph = rng.uniform(0, 6)
    foot = [ln - int(rng.uniform(0, ln * 0.25)) for _ in range(w + 1)]
    for j in range(int(ln)):
        off = math.sin(j * 0.13 + ph) * (j / ln) * 2.2
        for i in range(w):
            if j < foot[i]:
                xx_, yy_ = int(round(x + i + off)), int(y + j)
                if 0 <= xx_ < AW and 0 <= yy_ < AH:
                    cloth[yy_, xx_] = 1
                    if (i + int(off * 1.5)) % 4 in (0, 1) and i > 0: fold[yy_, xx_] = 1
    rect(cloth, x - 2, y - 1, x + w + 1, y)

def books(img, x0, y0, x1, y1, rng, pal, dark=1.0, gap=0.06):
    """One shelf of books: plain spines, 1-3 art pixels wide, of varied height and colour; some lean."""
    x = int(x0)
    hgt = y1 - y0
    while x < x1:
        bw = int(rng.choice((1, 2, 2, 2, 3)))
        if rng.random() < gap: x += bw; continue
        bh = int(hgt * rng.uniform(0.62, 1.0))
        c = pal[int(rng.integers(len(pal)))] * dark * rng.uniform(0.75, 1.1)
        xe = min(int(x1), x + bw)
        if xe <= x: break
        img[int(y1) - bh:int(y1), x:xe] = c
        img[int(y1) - bh, x:xe] = c * 1.35                             # the lit top
        if bw >= 2: img[int(y1) - bh:int(y1), xe - 1] = c * 0.7        # its shaded side
        if bw >= 2 and bh > 5 and rng.random() < 0.5:                  # a band across the spine
            by = int(y1) - int(bh * rng.uniform(0.25, 0.75)); img[by, x:xe] = c * 0.55
        x += bw

def motes(img, rng, n, x0, x1, y0, y1, cols, tall=0.0):
    pts = [(rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(n)]
    specks(img, pts, cols, rng, tall)

# ------------------------------------------------------------------------------------------------
# The Drowned Ruins: a sunken city in teal daylight mist
# ------------------------------------------------------------------------------------------------
def ruins():
    rng = np.random.default_rng(81)
    SKY = hexs('#0b1d22', '#10282d', '#17363a', '#1f4546', '#2a5856', '#386c68', '#4c827a', '#66998e', '#86b2a4', '#aacbbc', '#d0e4d8')
    ST = hexs('#071114', '#0c1a1e', '#122428', '#1a3033', '#233d3e', '#2f4d4c', '#3e5f5c', '#52746e', '#6b8b82', '#8ea898')
    CR = hexs('#22060e', '#460b18', '#721324', '#a01e34', '#cc3650', '#f06a78')
    GRN = hexs('#0b1a16', '#12261e', '#1b3628', '#284a34', '#3a6040')
    LT = hexs('#7fd8d0', '#aaf0e6', '#e0fff8')
    MIST = hx('#8fc0b4')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    LX, LY = A(1140), AY(120)
    t = np.clip(YY / HZ, 0, 1)
    sun = np.exp(-((XX - LX) / 220.0) ** 2 - ((YY - LY) / 120.0) ** 2)
    n = noise(1, 120, 9) * 0.7 + noise(2, 30, 5) * 0.3
    art[:] = pick(SKY, t ** 1.15 * 0.78 + sun * 0.22 + (n - 0.5) * 0.12)
    # long bars of cloud, lit underneath
    n2 = noise(3, 150, 20) * 0.7 + noise(4, 40, 8) * 0.3
    cl = (n2 > 0.58) & (YY < HZ - 60)
    art[cl] = pick(SKY, t * 0.55 + 0.04 + sun * 0.18 + (n2 - 0.58) * 0.5)[cl]
    u = cl & ~np.roll(cl, -2, 0) & (n2 > 0.66); art[u] = pick(SKY, t * 0.8 + 0.14 + sun * 0.3)[u]
    glow(G, LX, LY, 110, 80, hx('#9ff0e6'), 0.28)
    glow(G, CX, HZ - 20, 300, 50, hx('#bfe8dc'), 0.16)

    # 1. the far city: pale towers and domes lost in the mist
    far = M(); fh = M()
    x = -10
    while x < AW + 10:
        w = int(rng.integers(3, 9)); top = HZ - int(rng.integers(50, 150))
        tower(far, fh, x, w, top, HZ, rng, int(rng.choice((0, 0, 1, 2, 3, 4))))
        if rng.random() < 0.5: rect(far, x - w - int(rng.integers(6, 20)), HZ - int(rng.integers(10, 26)), x + w, HZ)
        x += int(rng.integers(12, 34))
    far[fh > 0] = 0
    solid(art, far, ST, 5, 5, brick=(4, 3), haze=MIST, hk=0.5, lit=0)
    mist(art, HZ - 26, 30, MIST, 0.42, 5)

    # 2. the aqueduct: two tiers of arches across the middle distance, broken in places
    aq = M(); ah = M()
    ax0, ax1, abay = 120, 650, 30
    atop = HZ - 86
    rect(aq, ax0, atop, ax1, HZ)
    rect(aq, ax0 - 2, atop - 3, ax1 + 2, atop)                        # the channel's lip
    for xc in range(ax0 + abay // 2, ax1, abay):
        arch(ah, xc, HZ, abay // 2 - 5, 28, 12, power=2.4)
        arch(ah, xc - abay // 4 + 1, atop + 30, abay // 4 - 3, 10, 5, power=2.4)
        arch(ah, xc + abay // 4, atop + 30, abay // 4 - 3, 10, 5, power=2.4)
    aq[ah > 0] = 0
    gaps = ((228, 268), (300, 318), (528, 570))                     # where it has fallen
    for g0, g1 in gaps:
        prof = (noise1(int(g0), 5, 1.0) * 30 + 40)
        cut = (XX >= g0) & (XX <= g1) & (YY < HZ - prof[None, :] * np.sin(np.clip((XX - g0) / (g1 - g0), 0, 1) * math.pi) * 0.9 + 0 * YY)
        aq[cut & (YY >= atop - 4)] = 0
    jag_top(aq, ax0 - 2, ax1 + 2, atop - 3, 4, 11)
    aqb = aq.astype(bool)
    solid(art, aqb, ST, 4, 12, brick=(6, 3), haze=MIST, hk=0.34)
    art[aqb & (YY == atop + 18)] = ST[3] * 0.6 + MIST * 0.4
    art[aqb & np.roll(ah.astype(bool), 2, 1) & ~np.roll(ah.astype(bool), 0, 1)] = ST[3] * 0.6 + MIST * 0.4
    # water still running off the broken channel ends
    for g0, g1 in gaps[::2]:
        for xs_ in (g0 + 1, g1 - 2):
            for y in range(atop, HZ):
                if aqb[min(AH - 1, y), xs_ - 1 if xs_ == g0 + 1 else xs_ + 1] or y > atop:
                    if hash2(xs_, y // 2, 3) > 0.25: art[y, xs_] = art[y, xs_] * 0.4 + LT[0] * 0.6 * (0.7 + 0.3 * MIST[0] / 255)
    # crimson banners hanging in the aqueduct's arches
    cb = M(); cf = M(); banners = []
    for xc in (ax0 + abay * 2 + abay // 2, ax0 + abay * 4 + abay // 2, ax0 + abay * 10 + abay // 2, ax0 + abay * 13 + abay // 2):
        if any(g0 - 4 <= xc <= g1 + 4 for g0, g1 in gaps): continue
        hang(cb, cf, xc - 3, HZ - 46, 6, int(rng.uniform(16, 26)), rng); banners.append((xc, HZ - 36, 0.6))
    cbb = cb.astype(bool)
    art[cbb] = CR[1] * 0.65 + MIST * 0.18; art[cf.astype(bool) & cbb] = CR[2] * 0.65 + MIST * 0.18
    mist(art, HZ - 10, 16, MIST, 0.36, 6)

    # 3. the light breaking through upper right, in hard shafts across the mist
    for (x1_, w0, w1, a) in ((LX - 150, 6, 34, 0.42), (LX - 95, 4, 26, 0.34), (LX - 40, 5, 30, 0.3), (LX - 215, 3, 22, 0.26)):
        beam(art, LX - 20, LY + 20, x1_, HZ + 6, w0, w1, hx('#d8fff6'), a, 0.06)

    # 4. the great arch (right of the middle), with a gallery above it and the waterfall inside
    WX = A(1110)                                                        # the waterfall's centre
    gm = M(); gh = M()
    gx0, gx1 = WX - 50, WX + 50
    gtop = int(LY) - 6
    rect(gm, gx0, gtop, gx1, HZ)
    arch(gh, WX, HZ, 26, 82, 34, power=2.3)                             # the great opening
    for xc in (gx0 + 10, gx1 - 10):
        arch(gh, xc, HZ - 40, 4, 22, 6, power=2.2)                      # niches in the piers
    for i, xc in enumerate(range(int(gx0) + 10, int(gx1) - 4, 14)):     # the gallery: the light comes through it
        arch(gh, xc, gtop + 24, 4, 10, 6, power=2.2)
    rect(gm, gx0 - 4, gtop - 2, gx1 + 4, gtop + 1)
    rect(gm, gx0 - 3, HZ - 126, gx1 + 3, HZ - 124)
    rect(gm, gx0 - 3, gtop + 27, gx1 + 3, gtop + 29)
    jag_top(gm, gx0 - 4, gx1 + 4, gtop - 2, 9, 21, -0.05)
    # a broken buttress tower against its right side
    tower(gm, gh, gx1 + 12, 8, gtop + 10, HZ, rng, 4)
    gm[gh > 0] = 0
    gb = gm.astype(bool)
    # what shows through the gallery: the bright sky
    gal = gh.astype(bool) & (YY < gtop + 26)
    art[gal] = pick(LT, 0.4 + 0.6 * np.exp(-((XX - LX) / 30.0) ** 2))[gal]
    solid(art, gb, ST, 3, 22, brick=(7, 3), var=0.7, haze=MIST, hk=0.14)
    art[gb & np.roll(gh.astype(bool), 2, 1)] = ST[2]
    art[gb & np.roll(gh.astype(bool), -1, 0) & ~gh.astype(bool)] = ST[2]
    # light spilling over the gallery's sills and the right faces
    sill = gb & np.roll(gal, -1, 0) & ~gal
    art[sill] = LT[1] * 0.8
    rim = gb & np.roll(gal, 1, 1) & ~gal; art[rim] = art[rim] * 0.4 + LT[0] * 0.6
    # the waterfall: from the channel above the arch down into the opening
    WW_ = 7
    fall_ = (np.abs(XX - WX) <= WW_) & (YY >= HZ - 116) & (YY < HZ)
    fall_ &= ~(gb & (YY > HZ - 116))
    fall_ |= (np.abs(XX - WX) <= WW_ - 2) & (YY >= gtop + 29) & (YY < HZ - 116)
    sh = noise(31, 3, 9)
    fc = pick(hexs('#1e4c4c', '#2f6a68', '#4c9690', '#7cc4bc', '#b6e8e0', '#eafffa'), 0.15 + 0.75 * sh * (0.6 + 0.4 * (1 - np.abs(XX - WX) / WW_)))
    art[fall_] = fc[fall_]
    art[fall_ & (np.abs(XX - WX) == WW_)] = art[fall_ & (np.abs(XX - WX) == WW_)] * 0.75
    # the spill: foam and spray at its foot
    for _ in range(80):
        sx_ = WX + rng.normal(0, 8); sy_ = HZ - abs(rng.normal(0, 6))
        if 0 <= int(sy_) < AH: art[int(sy_), int(sx_)] = LT[2] if rng.random() < 0.5 else LT[1]
    mist(art, HZ - 4, 6, hx('#c8ece4'), 0.0, 7)
    glow(G, WX, HZ - 4, 20, 6, hx('#bff6ee'), 0.22)
    glow(G, WX, HZ - 60, 10, 50, hx('#8fe0d8'), 0.04)
    # banners hanging in the great arch's piers
    cb = M(); cf = M()
    for xc in (gx0 + 10, gx1 - 10):
        hang(cb, cf, xc - 3, HZ - 128 + 4, 7, 44, rng); banners.append((xc, HZ - 100, 1.0))
    cbb = cb.astype(bool); art[cbb] = CR[2]; art[cf.astype(bool) & cbb] = CR[3]
    art[cbb & ~np.roll(cbb, 1, 1)] = CR[4]

    # 5. the near ruins: tall broken towers and an arcade at both sides
    nm = M(); nh = M(); wins = []
    LEFT = ((44, 15, 26, 0), (82, 10, 64, 4), (150, 13, 14, 0), (198, 7, 88, 1))
    RIGHT = ((612, 9, 60, 1), (660, 16, 18, 0), (708, 11, 40, 2), (744, 14, 8, 0))
    for (x, w, top, k) in LEFT + RIGHT:
        wins += tower(nm, nh, x, w, top, HZ, rng, k)
    # arcades linking them, round arches, one storey up broken
    for (x0_, x1_, top_) in ((44, 198, HZ - 72), (612, 744, HZ - 64)):
        rect(nm, x0_, top_, x1_, HZ)
        for xc in range(x0_ + 12, x1_ - 6, 20): arch(nh, xc, HZ, 7, 30, 8, power=2.4)
        for xc in range(x0_ + 12, x1_ - 6, 10): arch(nh, xc, top_ + 18, 3, 6, 4, power=2.4)
        jag_top(nm, x0_, x1_, top_, 14, x0_)
    nm[nh > 0] = 0
    nb = nm.astype(bool)
    solid(art, nb, ST, 2, 33, brick=(6, 3), var=0.7, haze=MIST, hk=0.04)
    art[nb & np.roll(nh.astype(bool), 2, 1)] = ST[1]
    art[nb & np.roll(nh.astype(bool), -1, 0) & ~nh.astype(bool)] = ST[1]
    for xs_, ys_ in wins:
        if rng.random() < 0.25: art[ys_:ys_ + 2, xs_] = CR[3]; banners.append((xs_, ys_, 0.35))
    # the light from the right grazes their right-hand faces
    rf = nb & ~np.roll(nb, -1, 1) & (XX > 120)
    art[rf] = art[rf] * 0.5 + LT[0] * 0.4
    # ivy and moss, hanging from every ledge
    iv = M(); ivy(iv, nm, rng, 260, 3, 20); ivy(iv, gm, rng, 90, 3, 16); ivy(iv, aq, rng, 120, 2, 9)
    ivb = iv.astype(bool)
    art[ivb] = pick(GRN, noise(41, 6, 6) * 0.9 + 0.1 * (YY < HZ - 80))[ivb]
    top_moss = (nb | gb) & ~np.roll(nb | gb, 1, 0)
    art[top_moss & (hash2(XX, 1, 7) > 0.3)] = GRN[3]
    # banners on the near towers
    cb = M(); cf = M()
    for (x, y, ln) in ((82, 98, 60), (198, 118, 44), (612, 110, 48), (708, 70, 70), (150, 60, 30)):
        hang(cb, cf, x - 4, y, 8, ln, rng); banners.append((x, y + ln * 0.45, 1.0))
    cbb = cb.astype(bool); art[cbb] = CR[1]; art[cf.astype(bool) & cbb] = CR[2]
    art[cbb & ~np.roll(cbb, 1, 1)] = CR[3]; art[cbb & ~np.roll(cbb, -1, 0)] = CR[0]
    for x, y, k in banners: glow(G, x, y, 9, 12, CR[4], 0.16 * k)
    # the water line: a bright thread and the mist banks lying on the water
    art[HZ - 1] = art[HZ - 1] * 0.6 + MIST * 0.4

    # 6. the floor: shallow water over old paving, a clear mirror
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    zl, xl, tile = grid_lines(40, 26, seed=8)
    base = pick(SKY[:7], 0.56 - s * 0.32 + (tile - 0.5) * 0.12 * (YY > HZ + 6))
    base[zl | xl] *= 0.72
    art = mirror(art, base, lambda dd: 0.82 - 0.3 * min(1, dd / 120.0), dark=0.8, stretch=1.0, ripple=0.5, seed=9)
    # drowned rubble breaking the surface, at the sides
    rb = M()
    for (x, y, w, hh) in ((112, HZ + 9, 16, 6), (150, HZ + 26, 22, 7), (70, HZ + 48, 30, 10), (628, HZ + 14, 18, 6), (600, HZ + 34, 14, 5), (690, HZ + 52, 28, 9), (8, HZ + 30, 22, 8), (742, HZ + 30, 22, 8)):
        poly(rb, [(x - w, y), (x - w + 3, y - hh), (x + w * 0.2, y - hh - 2), (x + w - 2, y - hh + 2), (x + w, y)])
    rbb = rb.astype(bool)
    solid(art, rbb, ST, 3, 51, brick=(5, 2), haze=MIST, hk=0.05)
    art[rbb & ~np.roll(rbb, 1, 0)] = GRN[3]
    rl = np.roll(rbb, 1, 0) & ~rbb; art[rl] = LT[0] * 0.5 + art[rl] * 0.5          # a ring of light at the waterline
    dashes(art, 160, SKY[8], 61, HZ + 3, AH - 20, k=0.35, lmin=3, lmax=24)
    dashes(art, 50, SKY[0], 62, HZ + 3, AH - 20, k=0.5, lmin=4, lmax=26)
    art[HZ] = art[HZ] * 0.4 + SKY[9] * 0.6
    mist(art, AY(520), 10, MIST, 0.62, 63, sx=90)
    mist(art, AY(575), 8, MIST, 0.4, 64, sx=70)
    mist(art, AY(470), 9, MIST, 0.35, 65, sx=110)
    # the shafts reach the water: bright patches where they land
    for (x1_, w1) in ((LX - 150, 34), (LX - 95, 26), (LX - 40, 30)):
        m_ = (np.abs(XX - x1_) < w1 * 0.6) & (np.abs(YY - (HZ + 8)) < 3); blend(art, m_, LT[1], 0.22)
    # the near edges: two drowned column stumps in the water
    cm = M()
    for (x, w, hgt) in ((104, 10, 118), (668, 9, 96), (14, 12, 150), (750, 12, 150)):
        rect(cm, x - w, AH - hgt, x + w, AH); rect(cm, x - w - 2, AH - hgt, x + w + 2, AH - hgt + 3)
        cm[(YY < AH - hgt + hash2(XX // 2, 0, x) * 12) & (np.abs(XX - x) <= w + 2)] = 0
    cmb = cm.astype(bool)
    solid(art, cmb, ST, 2, 71, brick=(20, 5), var=0.5)
    art[cmb & ((XX % 5) == 1)] *= 0.8
    art[cmb & ~np.roll(cmb, 1, 0)] = GRN[3]
    art[cmb & ~np.roll(cmb, -1, 1)] = art[cmb & ~np.roll(cmb, -1, 1)] * 0.4 + LT[0] * 0.5
    # motes of spray drifting in the light
    motes(art, rng, 140, LX - 260, LX + 60, LY + 10, HZ + 10, [LT[1], LT[2], SKY[9]])
    lamp(G, LX, LY + 14, 26, hx('#c6fff6'), 0.4, refl=0.3)
    finish('ruins', art, G, tex_k=0.25, bottom=0.55)

PLATES = {'ruins': ruins}
if __name__ == '__main__':
    for name in (sys.argv[1:] or PLATES):
        PLATES[name]()
