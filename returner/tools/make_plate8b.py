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

# ------------------------------------------------------------------------------------------------
# The Hollow Archive: halls of shelves rising into the dark, at night
# ------------------------------------------------------------------------------------------------
def column(m, x, w, top, yb, cap=4, base=5):
    rect(m, x - w, top, x + w, yb)
    rect(m, x - w - 2, top, x + w + 2, top + cap); rect(m, x - w - 1, top + cap, x + w + 1, top + cap + 1)
    rect(m, x - w - 2, yb - base, x + w + 2, yb); rect(m, x - w - 1, yb - base - 2, x + w + 1, yb - base)

def archive():
    rng = np.random.default_rng(82)
    VI = hexs('#050309', '#0a0612', '#110b1d', '#19112a', '#221838', '#2e2148', '#3c2c5a', '#4e3a70', '#664e8a', '#8670a6')
    WARM = hexs('#2a120c', '#5a2810', '#9a4a16', '#d07a24', '#f6a83e', '#ffd47e', '#fff2c8')
    CY = hexs('#07161f', '#0b2a36', '#124656', '#1b6a7a', '#2c96a4', '#5ccad0', '#a6f0ee', '#e6ffff')
    CRM = hexs('#2a0612', '#4e0c20', '#7a1430', '#a82444')
    BK = hexs('#3a2a5e', '#2a2248', '#4a3a72', '#5e1830', '#7a2036', '#1e3e4a', '#2a5058', '#5e4424', '#3e2c22', '#263a2c', '#6e6084', '#46304e')
    HAZE = hx('#3a2a5c')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    DX, DY = A(1100), AY(300)                                    # the cyan light deep in
    art[:] = pick(VI, 0.05 + 0.25 * np.clip(YY / HZ, 0, 1) ** 1.5)

    # the deeper hall, seen through the great doorway: shelves receding into cyan light
    door = M(); arch(door, DX, HZ, 34, 92, 44, power=1.7)
    db = door.astype(bool)
    r = np.hypot((XX - DX) / 60.0, (YY - DY) / 70.0)
    deep = pick(CY, 0.95 - r * 0.75, 0.9)
    art[db] = deep[db]
    for k in range(6, 0, -1):                                    # stacks of shelves, far to near
        f = k / 6.0                                              # 1 = far
        hw = 34 * (1 - f) + 5
        top = DY - 40 * (1 - f) - 28
        yb = HZ - 14 * f
        for side in (-1, 1):
            xa = DX + side * (hw + 2); xb = DX + side * (hw + 6 + 10 * (1 - f))
            sm = M(); rect(sm, min(xa, xb), top, max(xa, xb), yb)
            smb = sm.astype(bool) & db
            c = CY[int(round(5 - (1 - f) * 4.5))]
            art[smb] = c * 0.9
            for yy_ in range(int(top) + 3, int(yb), max(3, int(6 - 3 * f))):
                row = smb & (YY == yy_); art[row] = c * 0.55
        # an arch rib across the far hall
        rb = M(); cv2.ellipse(rb, (int(DX), int(top + 2)), (int(hw + 8), int(hw * 0.9 + 6)), 0, 180, 360, 1, 1)
        art[rb.astype(bool) & db] = CY[int(round(5 - (1 - f) * 4.5))] * 0.6
    # its floor and the light source itself
    fl = db & (YY > HZ - 14)
    art[fl] = pick(CY, 0.7 - (YY - (HZ - 14)) / 30.0)[fl]
    art[db & (np.abs(XX - DX) < 4) & (np.abs(YY - DY) < 6)] = CY[7]
    glow(G, DX, DY, 40, 50, CY[6], 0.45)
    glow(G, DX, DY, 12, 14, CY[7], 0.4)
    deep_ = art.copy()

    # the back wall: bays of shelves between columns, two galleries, ribs of arches above
    wall = (YY < HZ) & ~db
    COLS = [DX - 48 - 84 * i for i in range(6)][::-1] + [DX + 48 + 84 * i for i in range(4)]
    shelf = np.zeros((AH, AW), bool)
    rail = M(); boards = M()
    for i in range(len(COLS) - 1):
        x0, x1 = COLS[i] + 9, COLS[i + 1] - 9
        if x1 <= 0 or x0 >= AW: continue
        for (g0, g1) in ((HZ - 62, HZ), (HZ - 126, HZ - 66), (0, HZ - 130)):
            y = g1 - 3
            while y > g0 + 6:
                hgt = int(rng.integers(11, 15))
                books(art, x0, y - hgt + 1, x1, y, rng, BK, 0.75, 0.05)
                rect(boards, x0, y, x1, y + 1)
                y -= hgt + 2
        # the galleries: a walkway and a rail of balusters
        for gy in (HZ - 64, HZ - 128):
            rect(boards, x0 - 9, gy - 1, x1 + 9, gy + 2)
            rect(rail, x0 - 9, gy - 11, x1 + 9, gy - 10)
            for bx in range(int(x0) - 7, int(x1) + 9, 4): rect(rail, bx, gy - 10, bx, gy - 1)
        shelf[max(0, HZ - 200):HZ, max(0, int(x0)):min(AW, int(x1) + 1)] = True
        # a ladder leaning on the lower shelves, now and then
        if rng.random() < 0.7:
            lx = x0 + rng.uniform(10, x1 - x0 - 20); lm = M()
            line(lm, lx, HZ, lx + 8, HZ - 62); line(lm, lx + 7, HZ, lx + 15, HZ - 62)
            for k in range(2, 60, 5): line(lm, lx + k * 8 / 62, HZ - k, lx + 7 + k * 8 / 62, HZ - k)
            put(art, lm & ~db, WARM[1] * 0.6)
    shelf &= ~db
    art[db] = deep_[db]                                            # the books stop at the doorway
    bo = boards.astype(bool) & ~db
    art[bo] = VI[5]; art[bo & ~np.roll(bo, 1, 0)] = VI[7]; art[bo & ~np.roll(bo, -1, 0)] = VI[1]
    # the bays' backs where no book stands
    gapm = shelf & ~bo & (art.sum(-1) < 30)
    art[gapm] = VI[1]
    # columns and the arches they carry
    cm = M(); am = M()
    for x in COLS:
        column(cm, x, 8, 0, HZ, 5, 6)
        for gy in (HZ - 64, HZ - 128): rect(cm, x - 10, gy - 2, x + 10, gy + 2)
    for i in range(len(COLS) - 1):
        xc = (COLS[i] + COLS[i + 1]) / 2.0; hw = (COLS[i + 1] - COLS[i]) / 2.0
        if abs(xc - DX) < 10: continue
        a1 = M(); arch(a1, xc, HZ - 132, hw + 2, 0, 46, power=1.6)
        a2 = M(); arch(a2, xc, HZ - 132, hw - 5, 0, 40, power=1.6)
        am[(a1 > 0) & ~(a2 > 0)] = 1
        am[(YY < HZ - 132 - 40) & (np.abs(XX - xc) <= hw)] = 1          # the wall over the arch
    # the doorway's own frame: a deep moulded arch with crimson hangings
    fr = M(); arch(fr, DX, HZ, 44, 92, 52, power=1.7); fr[db] = 0
    fr2 = M(); arch(fr2, DX, HZ, 39, 92, 48, power=1.7); fr2[db] = 0
    cmb = cm.astype(bool); amb = am.astype(bool) & ~db
    solid(art, amb, VI, 3, 7, brick=(8, 3), var=0.6)
    art[amb & ~np.roll(amb, -1, 0)] = VI[5]
    frb = fr.astype(bool) & ~cmb
    solid(art, frb, VI, 4, 8, brick=(5, 3), var=0.5)
    art[(fr2.astype(bool) & ~db) & ~(np.roll(fr2, 1, 1).astype(bool))] = VI[6]
    inner = frb & np.roll(db, 2, 1) | frb & np.roll(db, -2, 1)
    art[inner] = CY[3] * 0.7                                      # the cyan on the doorway's reveals
    solid(art, cmb, VI, 5, 9, brick=(17, 4), var=0.4)
    art[cmb & (((XX + 1) % 4) == 0) & (YY > 6)] *= 0.78             # fluting
    art[cmb & ~np.roll(cmb, -1, 1)] = VI[2]
    art[cmb & ~np.roll(cmb, 1, 1)] = VI[8]
    rl = rail.astype(bool) & ~db & ~cmb
    art[rl] = VI[6]; art[rl & ~np.roll(rl, 1, 0)] = VI[8]
    # crimson curtains drawn to the sides of the doorway
    cu = M(); cf = M()
    for side in (-1, 1):
        x0 = DX + side * 38
        for j in range(84):
            y = HZ - 150 + j
            wdt = 4 + int(6 * math.exp(-((j - 20) / 18.0) ** 2)) if j < 60 else 4 + (j - 60) // 6
            xs_ = x0 if side < 0 else x0 - wdt
            rect(cu, xs_, y, xs_ + wdt, y)
            for k in range(wdt):
                if (k + j // 9) % 3 == 0: cf[y, int(xs_ + k)] = 1
    cub = cu.astype(bool)
    art[cub] = CRM[1]; art[cf.astype(bool) & cub] = CRM[2]; art[cub & ~np.roll(cub, 1, 1)] = CRM[3]
    art[HZ - 152:HZ - 150, int(DX) - 46:int(DX) + 47] = WARM[2] * 0.6

    # the dark: the walls rise into it
    up = np.floor(np.clip((YY - 4) / 150.0, 0, 1) ** 0.8 * 6 + DITH) / 6.0
    wb = wall
    art[wb] = art[wb] * (0.12 + 0.88 * up[wb])[:, None]

    # the far wall sits back in the violet air
    art[wb] = art[wb] * 0.8 + HAZE * 0.2
    # a great near arch frames the hall: its dark spandrels fill the upper corners
    ga = M(); rect(ga, -10, -10, AW + 10, HZ - 100)
    gi = M(); arch(gi, CX, HZ - 96, 272, 0, 178, power=1.45)
    ga[gi > 0] = 0
    gi2 = M(); arch(gi2, CX, HZ - 96, 262, 0, 170, power=1.45)
    mould = (gi > 0) & ~(gi2 > 0)
    gab = ga.astype(bool)
    solid(art, gab, VI, 2, 21, brick=(10, 4), var=0.5)
    art[mould & (YY < HZ - 96)] = VI[4]
    art[np.roll(mould, 1, 0) & ~mould & (gi2 > 0) & (YY < HZ - 96)] = VI[1]
    ed = gab & ~np.roll(gab, -1, 0); art[ed] = VI[6]
    # coffers in the spandrels
    cof = gab & ((XX // 12 + YY // 10) % 2 == 0) & ((XX % 12) > 2) & ((YY % 10) > 2) & ~np.roll(gab & ~np.roll(gab, -1, 0), 0, 0)
    cof &= np.roll(gab, -6, 0) & np.roll(gab, 6, 1) & np.roll(gab, -6, 1)
    art[cof] *= 0.7
    # hanging lanterns and the warm pools they make on the shelves
    LAMPS = ((58, 92), (150, 64), (226, 112), (318, 74), (392, 120), (548, 90), (616, 60), (688, 112), (756, 70))
    Lm = np.zeros((AH, AW), F32)
    for (x, y) in LAMPS:
        Lm += np.exp(-((XX - x) / 34.0) ** 2 - ((YY - y) / 40.0) ** 2)
    Lq = np.floor(np.clip(Lm, 0, 1) * 4 + DITH * 0.9) / 4.0
    art[wb] = art[wb] * (1 + 0.9 * Lq[wb])[:, None] + (WARM[3] * 0.18)[None, :] * Lq[wb][:, None]
    cn = M(); lm = M()
    for (x, y) in LAMPS:
        for yy_ in range(0, y - 6):
            if yy_ % 3: cn[yy_, x] = 1
        poly(lm, [(x - 3, y - 6), (x + 3, y - 6), (x + 4, y - 3), (x + 4, y + 4), (x + 2, y + 6), (x - 2, y + 6), (x - 4, y + 4), (x - 4, y - 3)])
        rect(lm, x - 1, y - 8, x + 1, y - 6); rect(lm, x - 1, y + 6, x + 1, y + 8)
    put(art, cn, VI[4])
    lmb = lm.astype(bool); art[lmb] = VI[2]
    for (x, y) in LAMPS:
        art[y - 3:y + 4, x - 2:x + 3] = WARM[4]; art[y - 2:y + 3, x - 1:x + 2] = WARM[5]; art[y - 1:y + 1, x] = WARM[6]
        art[y - 3:y + 4, x] = art[y - 3:y + 4, x] * 0.7                # the frame's middle bar
        art[y + 8:y + 11, x] = CRM[3]                                   # a crimson tassel
        lamp(G, x, y, 13, WARM[4], 0.5, refl=0.55)
        glow(G, x, y, 4, 4, WARM[6], 0.35)
    # candles along the lower gallery's rail
    for x in range(10, AW, 23):
        if db[HZ - 76, min(AW - 1, x)] or rng.random() < 0.45: continue
        y = HZ - 75
        art[y - 3:y, x] = hx('#d8cbb8'); art[y - 5, x] = WARM[5]; art[y - 4, x] = WARM[6]
        glow(G, x, y - 5, 5, 5, WARM[4], 0.28)
    # the mist of the hall, violet, and a little cyan spilling from the door
    mist(art, HZ - 8, 26, HAZE, 0.45, 12, sx=90)
    mist(art, 40, 50, VI[1], 0.4, 13, sx=120)
    glow(G, DX, HZ - 10, 70, 18, CY[4], 0.22)

    # the near edges: two great columns and stacks of fallen books
    nm = M()
    for (x, w) in ((32, 16), (108, 12), (650, 12), (726, 16)):
        column(nm, x, w, -8, AH + 8, 0, 10)
    nb = nm.astype(bool)
    solid(art, nb, VI, 2, 14, brick=(30, 5), var=0.4)
    art[nb & (((XX + 2) % 5) == 0)] *= 0.72
    for (x, w) in ((32, 16), (108, 12), (650, 12), (726, 16)):
        side = 1 if x < CX else -1                                       # the edge turned to the hall's light
        e = nb & (np.abs(XX - (x + side * (w - 1))) <= 1)
        art[e] = art[e] * 0.5 + WARM[2] * 0.4

    # the floor: polished dark stone, a mirror
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    zl, xl, tile = grid_lines(36, 30, seed=11, stagger=False)
    d, Z, X = persp()
    chk = ((np.floor(X / 36.0) + np.floor(Z / 30.0)) % 2 == 0)
    base = pick(VI, 0.34 - s * 0.16 + chk * 0.06 + (noise(15, 50, 5) - 0.5) * 0.06)
    base[zl | xl] = VI[1]
    art = mirror(art, base, lambda dd: 0.5 - 0.25 * min(1, dd / 90.0), dark=0.72, stretch=1.0, ripple=0.0, seed=12)
    art[HZ] = art[HZ] * 0.5 + VI[6] * 0.5
    mist(art, HZ + 6, 12, HAZE * 1.2, 0.42, 16, sx=100)
    mist(art, AY(640), 20, HAZE, 0.2, 17, sx=140)
    # books and loose leaves on the floor near the columns
    bm = M()
    for (x, y) in ((70, HZ + 30), (150, HZ + 18), (128, HZ + 64), (600, HZ + 22), (680, HZ + 50), (14, HZ + 70), (744, HZ + 76)):
        sc = 1 + (y - HZ) / 50.0
        for k in range(int(rng.integers(2, 6))):
            bw = int(rng.uniform(8, 13) * sc); bh = max(2, int(2 * sc)); ox = int(rng.uniform(-3, 3) * sc)
            yy_ = int(y - k * bh)
            c = BK[int(rng.integers(len(BK)))]
            art[yy_ - bh:yy_, x + ox:x + ox + bw] = c * 0.9
            art[yy_ - bh, x + ox:x + ox + bw] = c * 1.3
            if x + ox + bw - 1 < AW: art[yy_ - bh + 1:yy_, x + ox + bw - 1] = hx('#c8bca8') * 0.6     # the page edges
    for _ in range(40):
        x = rng.uniform(0, AW); y = rng.uniform(HZ + 8, AH - 10)
        if abs(x - CX) < 200 and y < HZ + 90 and rng.random() < 0.8: continue
        w = int(2 + (y - HZ) / 25); art[int(y), int(x):int(x) + w] = hx('#a898a8') * 0.7
    # dust in the lamplight
    for (x, y) in LAMPS:
        motes(art, rng, 10, x - 26, x + 26, y - 20, y + 40, [WARM[5], WARM[4]])
    motes(art, rng, 60, DX - 50, DX + 50, DY - 40, HZ, [CY[6], CY[5]])
    finish('archive', art, G, tex_k=0.18, bottom=0.5)

# ------------------------------------------------------------------------------------------------
# Inside the Moon: a pale sea of the forgotten under a drowned city hanging upside down
# ------------------------------------------------------------------------------------------------
def flipped_city(rng, n, x0, x1, hfun, wmin, wmax, base, kinds=(0, 1, 1, 1, 2, 3, 4)):
    """Towers built standing on a ground line, then turned over: they hang from the sky.
    hfun(x) gives the height range at x. Windows are plain slits."""
    m = M(); h = M(); shd = M(); wins = []
    gy = AH - 1 - base                                       # their ground before turning over
    rect(m, x0 - 20, gy, x1 + 20, AH - 1)
    x = x0
    while x < x1:
        lo, hi = hfun(x)
        w = int(rng.integers(wmin, wmax + 1)); top = gy - int(rng.uniform(lo, hi))
        tower(m, h, x, w, top, gy, rng, int(rng.choice(kinds)), win=False)
        rect(shd, x + max(1, w // 3), top - w * 3, x + w + 3, gy)
        for wy in range(int(top) + 6, gy - 4, int(rng.integers(7, 11))):
            for wx in range(x - w + 2, x + w - 1, 4):
                if rng.random() < 0.55: rect(h, wx, wy, wx, wy + 2); wins.append((wx, wy + 1))
        if rng.random() < 0.6:                               # a low house beside it
            hw = int(rng.integers(5, 12)); hh = int(rng.integers(6, 18))
            rect(m, x + w, gy - hh, x + w + hw * 2, gy); poly(m, [(x + w - 1, gy - hh), (x + w + hw * 2 + 1, gy - hh), (x + w + hw, gy - hh - hw)])
        x += int(rng.integers(n[0], n[1]))
    land = M()
    prof = noise1(int(rng.integers(1000)), 14, 10)          # the land's broken underside
    land[(YY >= gy - prof[None, :].astype(int))] = 1
    for _ in range(40):                                      # roots and rock hanging from it
        rx = int(rng.integers(0, AW)); rl = int(rng.uniform(4, 16))
        poly(land, [(rx - 3, gy), (rx + 3, gy), (rx, gy - rl)])
    m[land > 0] = 1
    shd[land > 0] = 0
    wins = [(xx, AH - 1 - yy) for xx, yy in wins]
    f = lambda a: np.flipud(a).copy()
    return f(m), f(h), wins, f(shd).astype(bool), f(land).astype(bool)

def moon():
    rng = np.random.default_rng(84)
    PL = hexs('#1e1a30', '#2e2846', '#433a62', '#5c5282', '#786ea0', '#958cbc', '#b2aad2', '#cec8e4', '#e6e2f2', '#f6f4fb', '#ffffff')
    SIL = hexs('#9aa4c8', '#c0c8e0', '#e4ecf8')
    ROSE = hx('#e8c8dc')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    GX, GY = A(760), AY(420)
    t = np.clip(YY / HZ, 0, 1)
    hot = np.exp(-((XX - GX) / 210.0) ** 2 - ((YY - GY) / 70.0) ** 2)
    n = noise(1, 120, 30) * 0.6 + noise(2, 40, 10) * 0.4
    art[:] = pick(PL, 0.34 + 0.32 * t ** 1.6 + 0.24 * hot + (n - 0.5) * 0.1)
    # soft veils of light
    nv = noise(3, 160, 14)
    v = (nv > 0.58) & (YY < HZ - 30)
    art[v] = pick(PL, 0.42 + 0.32 * t ** 1.6 + 0.24 * hot + 0.06)[v]
    glow(G, GX, GY, 120, 30, hx('#fffaf0'), 0.22)
    glow(G, GX, GY + 14, 300, 22, hx('#f0e6ff'), 0.12)

    # the far drowned city, hanging, faint in the light
    m, h, wf, sh1, ld1 = flipped_city(rng, (9, 22), -10, AW + 10, lambda x: (26, 44 + 40 * min(1, abs(x - GX) / 300.0)), 3, 6, 8)
    mb = m.astype(bool)
    solid(art, mb, PL, 5, 3, brick=(4, 2), var=0.35, haze=PL[7], hk=0.45, lit=0)
    art[mb & sh1] = art[mb & sh1] * 0.9 + PL[3] * 0.1
    art[mb & ~np.roll(mb, -1, 0)] = PL[9]
    art[h.astype(bool) & mb == False] = art[h.astype(bool) & mb == False]
    # the near city, larger and greyer, longest at the sides
    m2, h2, wins, sh2, ld2 = flipped_city(rng, (16, 34), -20, AW + 20, lambda x: (24 + 90 * min(1, abs(x - GX) / 330.0) ** 1.3, 40 + 110 * min(1, abs(x - GX) / 330.0) ** 1.3), 6, 12, 14)
    m2b = m2.astype(bool)
    solid(art, m2b, PL, 4, 5, brick=(4, 2), var=0.35, haze=PL[6], hk=0.2)
    art[m2b & sh2] = art[m2b & sh2] * 0.84 + PL[2] * 0.16
    rk = m2b & ld2
    art[rk] = pick(PL, 0.2 + 0.18 * noise(77, 10, 5) + 0.1 * (YY / 30.0))[rk]
    art[m2b & ~np.roll(m2b, -1, 0)] = PL[9]                     # light on their downturned tips
    art[m2b & ~np.roll(m2b, -2, 0) & np.roll(m2b, -1, 0)] = PL[7]
    art[m2b & ~np.roll(m2b, 1, 1)] = PL[6]
    hb2 = h2.astype(bool) & ~m2b & (YY < HZ - 20)
    art[hb2] = PL[3]
    hb1 = h.astype(bool) & ~mb & ~m2b & (YY < HZ - 20); art[hb1] = PL[5]
    for x, y in wins:
        if 0 <= x < AW and 2 < y < AH - 4 and rng.random() < 0.12:
            art[y - 1:y + 2, x] = SIL[2]; glow(G, x, y, 4, 4, SIL[2], 0.12)
    # strands of water falling from the hanging city, thinning out
    st = M()
    tips = m2b & ~np.roll(m2b, -1, 0)
    ys, xs = np.nonzero(tips)
    for i in rng.choice(len(xs), min(70, len(xs)), replace=False):
        x, y = xs[i], ys[i]; ln = int(rng.uniform(6, 40))
        for k in range(1, ln):
            if (k < 4 or hash2(x, k, 2) > 0.3 + k / ln * 0.5) and y + k < HZ: st[y + k, x] = 1
    put(art, st, PL[9], 0.7)

    # far horizon: the light lies along the sea
    mist(art, HZ - 8, 20, PL[9], 0.45, 5, sx=120)
    # what was forgotten: shapes half sunk along the horizon
    fm = M()
    def frame(x, w, hgt, lean=0.0):
        pts = [(x - w, HZ), (x - w + lean * hgt, HZ - hgt), (x + w + lean * hgt, HZ - hgt), (x + w, HZ)]
        poly(fm, pts); inner = M(); poly(inner, [(x - w + 2, HZ), (x - w + 2 + lean * (hgt - 2), HZ - hgt + 2), (x + w - 2 + lean * (hgt - 2), HZ - hgt + 2), (x + w - 2, HZ)]); fm[inner > 0] = 0
    frame(62, 7, 26, 0.0); frame(690, 9, 34, 0.0)
    cv2.ellipse(fm, (600, HZ - 12), (15, 14), 0, 180, 360, 1, 4); rect(fm, 584, HZ - 12, 587, HZ); rect(fm, 613, HZ - 12, 616, HZ)
    cv2.circle(fm, (232, HZ - 4), 9, 1, 1); line(fm, 223, HZ - 4, 241, HZ - 4); line(fm, 232, HZ - 13, 232, HZ)  # a wheel
    poly(fm, [(470, HZ), (474, HZ - 5), (500, HZ - 7), (514, HZ - 3), (516, HZ)])                         # a hull
    line(fm, 492, HZ - 7, 488, HZ - 24); poly(fm, [(489, HZ - 23), (499, HZ - 12), (490, HZ - 12)])
    poly(fm, [(346, HZ), (348, HZ - 7), (360, HZ - 9), (363, HZ)])                                        # a sunk chest
    rect(fm, 726, HZ - 40, 727, HZ); rect(fm, 722, HZ - 41, 731, HZ - 40); rect(fm, 729, HZ - 40, 730, HZ - 36)                     # a lamp post
    poly(fm, [(118, HZ), (121, HZ - 8), (125, HZ - 11), (129, HZ - 8), (132, HZ)]); rect(fm, 124, HZ - 13, 126, HZ - 11)            # a bell
    for x in (400, 412): rect(fm, x, HZ - 6, x + 1, HZ)
    rect(fm, 398, HZ - 7, 416, HZ - 6)                                                                   # a table
    fmb = fm.astype(bool)
    art[fmb] = PL[4] * 0.8 + PL[8] * 0.2
    art[fmb & ~np.roll(fmb, 1, 1)] = PL[8]
    mist(art, HZ - 2, 6, PL[9], 0.5, 6, sx=80)

    # drifting pale shapes in the air: leaves of paper, feathers, small stones
    dm = M(); dl = M()
    for _ in range(70):
        x = rng.uniform(0, AW); y = rng.uniform(20, HZ - 6)
        if 200 < x < 583 and y > HZ - 30: continue
        sz = rng.uniform(1.5, 4.5) * (1.2 if y > 100 else 0.8); a = rng.uniform(0, math.pi)
        kind = rng.random()
        if kind < 0.5:                                           # a leaf of paper, tilted
            ca, sa = math.cos(a) * sz, math.sin(a) * sz
            pts = [(x - ca - sa * 0.7, y - sa + ca * 0.7), (x + ca - sa * 0.7, y + sa + ca * 0.7), (x + ca + sa * 0.7, y + sa - ca * 0.7), (x - ca + sa * 0.7, y - sa - ca * 0.7)]
            poly(dm, pts); line(dl, pts[0][0], pts[0][1], pts[1][0], pts[1][1])
        elif kind < 0.8:                                         # a feather
            line(dm, x, y, x + math.cos(a) * sz * 2, y + math.sin(a) * sz * 0.8, 1)
        else:                                                    # a stone
            disc(dm, x, y, max(1, sz * 0.6)); dl[int(y) + 1, int(x)] = 1
    dmb = dm.astype(bool)
    art[dmb] = SIL[2]; art[dl.astype(bool)] = PL[6]
    # two larger drifting things: a lantern and an overturned boat
    big = M()
    poly(big, [(150, 68), (186, 68), (180, 76), (156, 76)]); line(big, 168, 76, 168, 92); poly(big, [(168, 90), (178, 84), (168, 84)])
    poly(big, [(624, 40), (632, 40), (634, 44), (634, 52), (630, 55), (626, 55), (622, 52), (622, 44)]); rect(big, 627, 34, 629, 40)
    bb = big.astype(bool)
    solid(art, bb, PL, 6, 61, brick=(4, 2), haze=PL[8], hk=0.3)
    art[50:53, 626:631] = hx('#fff6dc'); glow(G, 628, 48, 9, 9, hx('#fff0d0'), 0.35)

    # the sea: pale and still, holding the whole sky
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    base = pick(PL, 0.7 - s * 0.38 + (noise(9, 70, 6) - 0.5) * 0.08)
    art = mirror(art, base, lambda dd: 0.84 - 0.6 * min(1, dd / 100.0), dark=0.86, stretch=0.72, ripple=0.4, seed=8)
    dashes(art, 170, PL[9], 71, HZ + 2, AH - 20, k=0.35, lmin=3, lmax=30)
    dashes(art, 60, PL[4], 72, HZ + 4, AH - 20, k=0.3, lmin=4, lmax=24)
    art[HZ] = art[HZ] * 0.3 + PL[10] * 0.7
    mist(art, HZ + 4, 9, PL[9], 0.4, 73, sx=100)
    mist(art, AY(640), 18, ROSE, 0.14, 74, sx=150)
    glow(G, GX, HZ + 6, 240, 10, hx('#ffffff'), 0.12)
    # near the lens: pale things floating on the sea at the edges
    nm = M()
    for (x, y, w) in ((116, HZ + 40, 26), (44, HZ + 82, 40), (648, HZ + 36, 22), (716, HZ + 80, 42), (600, HZ + 94, 18)):
        poly(nm, [(x - w, y), (x - w * 0.6, y - w * 0.22), (x + w * 0.4, y - w * 0.28), (x + w, y - 2), (x + w * 0.8, y + 2), (x - w * 0.8, y + 2)])
    nmb = nm.astype(bool)
    solid(art, nmb, PL, 4, 75, brick=(8, 3), var=0.6)
    art[nmb & ~np.roll(nmb, 1, 0)] = PL[9]
    rl = np.roll(nmb, 2, 0) & ~nmb; art[rl] = art[rl] * 0.6 + PL[3] * 0.4
    # specks of silver rising
    motes(art, rng, 160, 0, AW, 10, AH - 30, [PL[10], SIL[2], PL[9]], 0.2)
    finish('moon', art, G, tex_k=0.12, bottom=0.72, side=0.8)

# ------------------------------------------------------------------------------------------------
# The Moonwell Depths: flooded halls far under water, one shaft of moonlight from above
# ------------------------------------------------------------------------------------------------
def depths():
    rng = np.random.default_rng(85)
    AB = hexs('#010508', '#030d14', '#05161e', '#081f28', '#0c2a32', '#11363c', '#184448', '#215558', '#2e6a6a', '#428482', '#62a29c', '#90c8bc')
    MOON = hexs('#5a8a90', '#86b4b6', '#b4dad6', '#dcf2ec', '#f6fffc')
    BK = hexs('#102428', '#18302c', '#24343a', '#2a2432', '#1c2c38', '#302c24', '#203a30')
    WEED = hexs('#06140f', '#0b2018', '#123024', '#1c4232')
    HAZE = hx('#1c4a4c')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    SX = A(820)                                            # where the shaft lands, near the middle
    t = np.clip(YY / HZ, 0, 1)
    band = np.exp(-((YY - (HZ - 40)) / 70.0) ** 2)
    n = noise(1, 90, 40) * 0.6 + noise(2, 26, 12) * 0.4
    art[:] = pick(AB, 0.1 + 0.34 * band + 0.1 * np.exp(-((XX - SX) / 160.0) ** 2) + (n - 0.5) * 0.1)

    # the far hall: rows of round arches, almost gone in the water
    fm = M(); fh = M()
    rect(fm, -10, HZ - 120, AW + 10, HZ)
    for xc in range(-6, AW + 20, 34):
        arch(fh, xc, HZ, 12, 60, 12, power=2.4)
        arch(fh, xc, HZ - 92, 5, 14, 5, power=2.4)
    fm[fh > 0] = 0
    jag_top(fm, -10, AW + 10, HZ - 120, 30, 5)
    fb = fm.astype(bool)
    solid(art, fb, AB, 4, 3, brick=(6, 3), haze=HAZE, hk=0.5, lit=0)
    # through the far arches, a second hall further still
    inner = fh.astype(bool) & (YY > HZ - 50) & ((XX // 4) % 3 == 0)
    art[inner] = art[inner] * 0.7 + AB[5] * 0.3
    mist(art, HZ - 30, 40, HAZE, 0.42, 4, sx=110)
    # the middle hall: a colonnade carrying round arches, broken, some columns fallen against others
    mm = M(); mh = M()
    xs_ = list(range(214, 590, 46))
    rect(mm, 200, HZ - 138, 600, HZ - 112)
    for i, x in enumerate(xs_):
        column(mm, x, 5, HZ - 112, HZ, 3, 4)
        if i < len(xs_) - 1:
            cv2.ellipse(mh, (x + 23, HZ - 112), (17, 18), 0, 180, 360, 1, -1)
    rect(mh, 200, HZ - 112, 600, HZ - 112)
    mm[(mh > 0) & (YY < HZ - 111)] = 0
    for g0, g1, dep in ((250, 300, 40), (380, 430, 46), (470, 520, 30)):    # where the vault has gone
        prof = np.sin(np.clip((XX - g0) / float(g1 - g0), 0, 1) * math.pi)
        mm[(XX > g0) & (XX < g1) & (YY < HZ - 138 + prof * dep) & (YY < HZ - 6)] = 0
    for x in (xs_[3], xs_[5]):                                         # two columns snapped off
        mm[(np.abs(XX - x) < 9) & (YY < HZ - 50 - (hash2(XX, 0, x) * 10))] = 0
    jag_top(mm, 196, 604, HZ - 138, 10, 15)
    tl = M(); poly(tl, [(xs_[3] - 4, HZ - 50), (xs_[3] + 4, HZ - 52), (xs_[4] - 4, HZ - 106), (xs_[4] - 12, HZ - 104)])   # one leans on its neighbour
    mm[tl > 0] = 1
    mmb = mm.astype(bool)
    solid(art, mmb, AB, 4, 17, brick=(7, 3), var=0.6, haze=HAZE, hk=0.3)
    art[mmb & ~np.roll(mmb, 1, 0)] = AB[7]
    art[mmb & ~np.roll(mmb, -1, 1)] = AB[2]
    mist(art, HZ - 14, 24, HAZE, 0.34, 5, sx=100)

    # the near halls: sunken shelves, broken columns and a fallen arch, at both sides
    nm = M(); nh = M(); sh = []
    # the left: a wall of shelves, leaning, its top broken
    sm = M(); poly(sm, [(96, HZ), (98, HZ - 150), (204, HZ - 132), (206, HZ)])
    jag_top(sm, 96, 206, HZ - 152, 30, 9, 0.12)
    nm[sm > 0] = 1
    for (x0, x1) in ((104, 148), (154, 198)):
        y = HZ - 6
        while y > HZ - 128:
            hgt = int(rng.integers(10, 14))
            sh.append((x0, y - hgt + 1, x1, y)); y -= hgt + 2
    # the right: a broken arch with its column, and a toppled column lying on the floor's edge
    rect(nm, 590, HZ - 140, 606, HZ); rect(nm, 678, HZ - 112, 694, HZ)
    ab_ = M(); cv2.ellipse(ab_, (642, HZ - 112), (52, 46), 0, 180, 360, 1, -1)
    ai = M(); cv2.ellipse(ai, (642, HZ - 112), (36, 32), 0, 180, 360, 1, -1); ab_[ai > 0] = 0
    ab_[(XX > 650) & (XX < 668)] = 0                         # the arch has broken here
    nm[ab_ > 0] = 1
    rect(nm, 586, HZ - 144, 610, HZ - 138); rect(nm, 674, HZ - 116, 698, HZ - 110)
    rect(nm, 588, HZ - 6, 608, HZ); rect(nm, 676, HZ - 6, 696, HZ)
    poly(nm, [(530, HZ), (540, HZ - 12), (590, HZ - 9), (588, HZ)])           # a fallen drum
    # shelves inside the arch
    for y in range(HZ - 10, HZ - 100, -14): sh.append((610, y - 11, 676, y))
    # far left, at the plate's edge, a tall broken tower of shelves
    poly(nm, [(-10, HZ), (-10, HZ - 182), (70, HZ - 170), (72, HZ)])
    for y in range(HZ - 6, HZ - 160, -14): sh.append((4, y - 11, 64, y))
    rect(nm, 720, HZ - 170, AW + 10, HZ)
    for y in range(HZ - 6, HZ - 150, -14): sh.append((728, y - 11, AW, y))
    nb = nm.astype(bool)
    solid(art, nb, AB, 3, 7, brick=(8, 3), var=0.6, haze=HAZE, hk=0.12)
    for (x0, y0, x1, y1) in sh:
        art[int(y0) - 1:int(y1) + 2, int(x0):int(x1)] = AB[1]
        books(art, x0, y0, x1, y1, rng, BK, 1.0, 0.25)
        art[int(y1) + 1, int(x0):int(x1)] = AB[5]
    # some books have slid out and lie slanted
    for _ in range(14):
        x0, y0, x1, y1 = sh[int(rng.integers(len(sh)))]
        bx = int(rng.uniform(x0, x1 - 6)); line(art_m := M(), bx, y1, bx + 5, y1 - 6, 2); put(art, art_m, BK[int(rng.integers(len(BK)))] * 1.2)
    # the light from above catches the tops and the near edges
    topl = nb & ~np.roll(nb, 1, 0); art[topl] = AB[8]
    # weed growing up from the rubble, swaying
    wd = M()
    for x in list(rng.uniform(0, 220, 22)) + list(rng.uniform(560, AW, 22)):
        hgt = rng.uniform(10, 60); ph = rng.uniform(0, 6)
        for k in range(int(hgt)):
            xx_ = int(x + math.sin(k * 0.18 + ph) * (k / 18.0))
            if 0 <= xx_ < AW and k % 7 != 6: wd[HZ - k, xx_] = 1
            if k % 6 == 3 and 0 <= xx_ + 1 < AW: wd[HZ - k, xx_ + 1] = 1
    wdb = wd.astype(bool); art[wdb] = pick(WEED, 0.3 + 0.7 * noise(21, 4, 6))[wdb]
    # chains hanging from the dark
    ch = M()
    for (x, ln) in ((240, 120), (512, 90), (556, 140)):
        for y in range(0, ln):
            if y % 4 != 3: ch[y, x + (1 if (y // 4) % 2 else 0)] = 1
    put(art, ch, AB[3])
    mist(art, HZ - 8, 18, HAZE, 0.36, 6, sx=90)

    # the shaft of moonlight: from far above to the floor near the middle
    TX = SX + 34
    beam(art, TX, -10, SX, HZ + 10, 34, 64, MOON[2], 0.3, 0.42)
    beam(art, TX - 2, -10, SX - 1, HZ + 10, 16, 32, MOON[3], 0.26, 0.36)
    beam(art, TX - 3, -10, SX - 2, HZ + 10, 5, 10, MOON[4], 0.3, 0.4)
    for k, off in enumerate((-26, 22, -42, 40)):                # thin strays around it
        beam(art, TX + off * 0.4, -10, SX + off, HZ + 10, 2, 5, MOON[2], 0.18, 0.06)
    glow(G, TX, 4, 40, 18, MOON[3], 0.3)
    glow(G, SX, HZ - 30, 40, 70, MOON[2], 0.12)

    # the floor: wet flagstones, shining
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    zl, xl, tile = grid_lines(52, 50, seed=13)
    base = pick(AB, 0.4 - s * 0.24 + (tile - 0.5) * 0.12 * (YY > HZ + 4) + (noise(24, 40, 5) - 0.5) * 0.08)
    base[zl | xl] *= 0.72
    hl = np.roll(zl, 1, 0) & ~zl & (YY > HZ + 8); base[hl] = base[hl] * 0.82 + AB[8] * 0.18
    art = mirror(art, base, lambda dd: 0.6 - 0.32 * min(1, dd / 100.0), dark=0.75, stretch=0.9, ripple=0.4, seed=14)
    # the pool of light where the shaft lands, with caustics
    d, Z, X = persp()
    cx_ = (SX - CX) * 12000.0 / (14 * 300.0)                  # its place on the floor
    pool = np.exp(-(((X - cx_) / 55.0) ** 2 + ((Z - 12000.0 / 14) / 260.0) ** 2)) * (YY >= HZ)
    caus = (np.abs(np.sin(X * 0.11 + noise(25, 8, 3) * 6) + np.sin(Z * 0.05 + X * 0.03 + noise(26, 10, 3) * 5)) < 0.35)
    q = np.floor(np.clip(pool * 1.1, 0, 1) * 4 + DITH) / 4.0
    art += (MOON[1] * 0.45)[None, None, :] * q[..., None]
    cm_ = caus & (pool > 0.2); art[cm_] = art[cm_] * 0.4 + MOON[3] * 0.6
    lamp(G, SX, HZ + 12, 40, MOON[2], 0.22, refl=0.0)
    glow(G, SX, HZ + 12, 70, 10, MOON[3], 0.2)
    dashes(art, 140, AB[9], 31, HZ + 3, AH - 20, k=0.35, lmin=2, lmax=18)
    art[HZ] = art[HZ] * 0.6 + AB[7] * 0.4
    mist(art, HZ + 4, 10, HAZE, 0.4, 32, sx=90)
    # near the lens: rubble and a fallen shelf, at the sides
    rm = M()
    for (x, y, w, hh) in ((96, HZ + 36, 30, 12), (30, HZ + 72, 44, 20), (150, HZ + 92, 26, 10), (650, HZ + 30, 26, 10), (720, HZ + 70, 44, 22), (600, HZ + 100, 22, 8)):
        poly(rm, [(x - w, y), (x - w + 5, y - hh), (x - w * 0.2, y - hh - 4), (x + w * 0.5, y - hh + 1), (x + w, y)])
    rb = rm.astype(bool)
    solid(art, rb, AB, 2, 41, brick=(7, 3), var=0.6)
    art[rb & ~np.roll(rb, 1, 0)] = AB[7]
    wd = M()
    for (x, y) in ((96, HZ + 26), (40, HZ + 56), (700, HZ + 52), (650, HZ + 22)):
        for j in range(5):
            xx0 = x + rng.uniform(-14, 14); hgt = rng.uniform(16, 44); ph = rng.uniform(0, 6)
            for k in range(int(hgt)):
                xx_ = int(xx0 + math.sin(k * 0.16 + ph) * (k / 14.0))
                if 0 <= xx_ < AW and 0 <= y - k < AH: wd[int(y - k), xx_] = 1; wd[int(y - k), min(AW - 1, xx_ + 1)] = k % 5 < 3
    wdb = wd.astype(bool); art[wdb] = pick(WEED, 0.2 + 0.6 * noise(27, 4, 6))[wdb]
    # sinking motes: pale flecks, brighter in the shaft
    for _ in range(420):
        x = rng.uniform(0, AW); y = rng.uniform(0, AH - 10)
        inb = abs(x - (TX + (SX - TX) * y / (HZ + 10))) < 30
        if not inb and rng.random() < 0.4: continue
        c = MOON[3] if inb else (AB[10] if rng.random() < 0.5 else AB[9])
        k = 0.9 if inb else rng.uniform(0.35, 0.8)
        xi, yi = int(x), int(y)
        art[yi, xi] = art[yi, xi] * (1 - k) + c * k
        if rng.random() < 0.35 and yi > 0: art[yi - 1, xi] = art[yi - 1, xi] * (1 - k * 0.5) + c * k * 0.5
    finish('depths', art, G, tex_k=0.14, bottom=0.45)

PLATES = {'ruins': ruins, 'archive': archive, 'moon': moon, 'depths': depths}
if __name__ == '__main__':
    for name in (sys.argv[1:] or PLATES):
        PLATES[name]()
