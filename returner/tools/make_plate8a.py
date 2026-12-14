"""Two boss plates painted from scratch: the Courtyard (Act I) and the Moon-Throne (Act IV).

Built offline in code, in the house style of make_plate7.py (whose helpers this imports): art at
3 screen pixels per art pixel, hard edges, short ramps that meet in an ordered dither; only mist
and glow are soft. No picture is read and no image generator is used. No text, names or emblems.

The Courtyard keeps a higher horizon (the far edge of the floor at screen y = 410) and is not a
mirrored field; the Moon-Throne keeps the usual one (y = 546).
Writes assets/bg/<name>.png (1672 x 941) and <name>_wide.png (2272 x 941).
Run: python3 tools/make_plate8a.py [courtyard] [throne]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate7 as P
from make_plate7 import *

def ax(sx): return (sx + PAD) / PX          # screen x (normal plate) -> art x
def ay(sy): return sy / PX

def paving_texture(hz, cellx=46.0, cellz=30.0, seed=5):
    """The floor's grain (as make_plate7's floor_texture), but starting at this plate's horizon."""
    zl, xl, tile = grid_lines(cellx, cellz, hz=hz, seed=seed)
    fl = YY >= hz
    t = 1.0 + 0.16 * (noise(91, 60, 6) - 0.5) + 0.10 * (noise(92, 9, 3) - 0.5)
    t = t + 0.08 * (tile - 0.5) * fl
    js = np.clip((YY - hz - 20) / 90.0, 0, 1)
    t = np.where(zl | xl, t * (1 - 0.18 * js), t)
    t = np.where(np.roll(zl, 1, 0) & ~zl & fl, t * (1 + 0.08 * js), t)
    big = np.kron(t, np.ones((PX, PX), F32))[:H, :WW]
    return np.clip(big, 0.6, 1.5).astype(F32)

def edge(m, dy=0, dx=0):
    m = m.astype(bool)
    return m & ~np.roll(np.roll(m, dy, 0), dx, 1)

def moon(art, G, mx, my, r, R, seed, light=(-0.55, -0.45), halo=None, tk=0.0):
    """A full moon: limb shading, maria in hard steps, a few craters with a lit rim, a bright edge."""
    dx, dy = (XX - mx) / r, (YY - my) / r
    d = np.hypot(dx, dy)
    inside = d < 1.0
    z = np.sqrt(np.clip(1 - d * d, 0, 1))
    lam = np.clip(-(dx * light[0] + dy * light[1]) * 0.55 + z * 0.75, 0, 1)
    mare = noise(seed, max(4, int(r * 0.55)), max(4, int(r * 0.45))) * 0.65 + noise(seed + 1, max(3, int(r * 0.2)), max(3, int(r * 0.16))) * 0.35
    t = 0.18 + lam * 0.78 - (mare > 0.56) * 0.16 - (mare > 0.68) * 0.1
    rng = np.random.default_rng(seed)
    cr = np.zeros((AH, AW), F32)
    for _ in range(int(r * 0.3)):
        a = rng.uniform(0, 2 * math.pi); rr = r * math.sqrt(rng.uniform(0, 0.85))
        cx_, cy_ = mx + rr * math.cos(a), my + rr * math.sin(a); cr_ = rng.uniform(1.5, max(2.0, r * 0.075))
        dd = np.hypot(XX - cx_, YY - cy_)
        bowl = dd < cr_
        cr[bowl & ((XX - cx_) * light[0] + (YY - cy_) * light[1] < 0)] -= 0.12      # the shade inside the bowl
        cr[(dd >= cr_) & (dd < cr_ + 1.2) & ((XX - cx_) * light[0] + (YY - cy_) * light[1] > 0)] += 0.1
    t = t + cr + tk
    col = pick(R, t)
    art[inside] = col[inside]
    rim = inside & (d > 1 - 1.6 / r)
    art[rim] = R[-2] * 0.6 + art[rim] * 0.4
    if halo is not None:
        glow(G, mx, my, r * 1.25, r * 1.25, halo, 0.28)
        glow(G, mx, my, r * 0.8, r * 0.8, halo, 0.16)
    return inside

def clouds(art, top, bot, R, lit, seed, k=0.62, sx=90, sy=6, litk=None, edge_dith=0.6):
    """Long dark cloud bars with lit under-edges."""
    n = noise(seed, sx, sy) * 0.7 + noise(seed + 1, sx // 4, max(2, sy // 2)) * 0.3
    t = np.clip((YY - top) / float(bot - top), 0, 1)
    cl = (n > k) & (YY >= top) & (YY < bot)
    art[cl] = pick(R, (n - k) * 2.2 + t * 0.5)[cl]
    lk = lit if litk is None else litk
    u = cl & ~np.roll(cl, -1, 0) & (DITH < edge_dith)
    art[u] = art[u] * 0.35 + np.broadcast_to(lk, art.shape)[u] * 0.65
    return cl

def waterfall(art, G, x, y0, y1, w, seed, R, glowc=None, gk=0.25, foam=True):
    """A thin fall: streaks running down, a lighter core, foam and mist where it lands."""
    m = M(); rect(m, x, y0, x + w - 1, y1)
    mb = m.astype(bool)
    n = noise(seed, 1, 9) * 0.6 + noise(seed + 1, 2, 4) * 0.4
    u = (XX - x) / max(1.0, w - 1.0)
    core = 1 - np.abs(u - 0.4) * 1.4
    t = 0.1 + n * 0.55 + core * 0.25 + (1 - np.clip((YY - y0) / 4.0, 0, 1)) * 0.2
    art[mb] = (pick(R, t) * 0.8 + art * 0.2)[mb]
    art[mb & ((XX == x) | (XX == x + w - 1))] *= 0.75
    streak = mb & (hash2(XX, (YY + XX * 7) // 4, seed) > 0.9)
    art[streak] = R[-1]
    if foam:
        rng = np.random.default_rng(seed)
        for _ in range(int(14 + w * 6)):
            fx_ = x + w / 2 + rng.normal(0, w * 0.9 + 1.5); fy_ = y1 - abs(rng.normal(0, 2.5))
            if 0 <= int(fx_) < AW and 0 <= int(fy_) < AH: art[int(fy_), int(fx_)] = R[int(rng.integers(len(R) - 2, len(R)))]
    if glowc is not None:
        glow(G, x + w / 2, (y0 + y1) / 2, w * 1.5 + 2, (y1 - y0) / 2.2, glowc, gk * 0.5)
        glow(G, x + w / 2, y1, w * 2 + 6, 4, glowc, gk)

def hanging(art, x, y0, w, L, CL, rod, seed, sway=1.2, lit=1, tail=1):
    """A plain cloth banner hanging from a rod: soft folds, a pointed or forked foot, a lit edge."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6)
    m = M(); fo = np.zeros((AH, AW), F32)
    tip = w * 0.9
    for j in range(int(L)):
        f = j / L
        dx = sway * math.sin(j * 0.07 + ph) * f + f * f * sway * 0.8
        for i in range(int(w)):
            v = i / max(1.0, w - 1)
            # the foot: a point (tail 1) or a swallowtail (tail 2)
            rem = L - j
            if rem < tip:
                k = 1 - rem / tip
                if tail == 1 and abs(v - 0.5) > 0.5 * (1 - k): continue
                if tail == 2 and abs(v - 0.5) < 0.5 * k: continue
            xx_, yy_ = int(round(x + i + dx)), int(y0 + j)
            if 0 <= xx_ < AW and 0 <= yy_ < AH:
                m[yy_, xx_] = 1
                fo[yy_, xx_] = 0.5 + 0.5 * math.sin(v * math.pi * 2.6 + 0.6 + j * 0.015)
    mb = m.astype(bool)
    lightx = (XX - x) / max(1.0, w) if lit > 0 else 1 - (XX - x) / max(1.0, w)
    t = 0.18 + fo * 0.42 + np.clip(lightx, 0, 1) * 0.22 * 0 + 0.12 * (YY - y0 < 4)
    art[mb] = pick(CL, t)[mb]
    side = edge(mb, 0, -1 if lit > 0 else 1)
    art[side] = CL[-2]
    art[mb & ~np.roll(mb, -1, 0)] = CL[0]
    art[mb & ~np.roll(mb, 1, 1 if lit > 0 else -1)] = art[mb & ~np.roll(mb, 1, 1 if lit > 0 else -1)] * 0.7
    # the rod and its cords
    rect(r := M(), x - 3, y0 - 2, x + w + 2, y0 - 1)
    art[r.astype(bool)] = rod[0]
    art[y0 - 2, x - 3:x + w + 3] = rod[1]
    art[y0 - 3:y0, x - 4] = rod[1]; art[y0 - 3:y0, x + w + 3] = rod[1]
    return mb

# ------------------------------------------------------------------------------------------------
# The Courtyard: a ruined castle courtyard under the crimson Moon (Act I)
# ------------------------------------------------------------------------------------------------
def courtyard():
    hz = 410 // PX
    rng = np.random.default_rng(81)
    SKY = hexs('#06051a', '#0a0822', '#0f0b2c', '#170f38', '#211444', '#2e184e', '#3e1d56', '#53235c', '#6c2a60')
    ST = hexs('#08081a', '#0e0f24', '#161832', '#202442', '#2c3154', '#3b4168', '#4f557e', '#686e96', '#8a8eb2')
    CR = hexs('#1a0410', '#32081c', '#520c28', '#7a1434', '#a82040', '#d23a52', '#ee6476', '#ff9aa2')
    MO = hexs('#5a1430', '#7e1c3a', '#a42a46', '#c43c50', '#de5a62', '#f07e7a', '#fca698', '#ffd0c0')
    WA = hexs('#262a5a', '#3c4282', '#5a62a6', '#8890c8', '#b8bce4', '#e6e6fa')
    LEAF = hexs('#1c0414', '#34081e', '#520c28', '#741430', '#9a1e3a', '#c43048', '#e8566a', '#ff8a90')
    PINK = hx('#e0607a'); HAZE = hx('#3a2450'); MIST = hx('#5a3a6e')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    mx, my, mr = ax(1040), ay(64), 74
    near = np.exp(-((XX - mx) / 230.0) ** 2 - ((YY - my) / 160.0) ** 2)
    t = np.clip(YY / hz, 0, 1)
    art[:] = pick(SKY, t ** 1.6 * 0.8 + near * 0.28)
    # stars in the dark top corners
    for _ in range(170):
        x = int(rng.integers(0, AW)); y = int(rng.integers(0, hz - 30))
        if math.hypot(x - mx, y - my) < mr * 1.7: continue
        art[y, x] = hexs('#7a7aa8', '#a8a0c8', '#e0d0e8')[int(rng.integers(3))] * rng.uniform(0.6, 1)
    # high cloud bars, their undersides lit pink by the Moon
    lit = (PINK * (0.35 + 0.65 * near))[..., None].transpose(2, 0, 1) if False else None
    litc = np.asarray(PINK, F32)[None, None, :] * (0.35 + 0.75 * near)[..., None] + hx('#2a1a4a') * (1 - near)[..., None] * 0.6
    clouds(art, 4, hz - 50, hexs('#100c2a', '#181236', '#221642', '#2e1a4e', '#3c2058'), litc, 3, k=0.6, sx=110, sy=7, litk=litc, edge_dith=0.95)
    # the Moon
    moon(art, G, mx, my, mr, MO, 7, light=(-0.4, -0.35), halo=hx('#ff5a7a'))
    # thin clouds drawn across the Moon's face
    n = noise(11, 80, 4)
    band = (n > 0.66) & (np.abs(YY - (my + 30)) < 22) & (np.hypot(XX - mx, YY - my) < mr + 30)
    art[band] = art[band] * 0.55 + hx('#3a1838') * 0.45
    u = band & ~np.roll(band, -1, 0); art[u] = MO[6] * 0.8

    # the bridge-castle, far away: a long bridge on tall arches, a cluster of towers on it
    far = M()
    deck = 100
    rect(far, 214, deck, AW + 10, deck + 4)
    for px_ in range(222, AW + 20, 30):
        rect(far, px_ - 3, deck, px_ + 3, hz)
    op = M()
    for px_ in range(222, AW + 20, 30): arch(op, px_ + 15, hz + 4, 11, 14, 12, power=2.2)
    far[(op > 0) & (YY > deck + 4)] = 0
    rect(far, 214, deck - 3, AW + 10, deck)                                   # the parapet
    for x in range(214, AW, 4): far[deck - 5:deck - 3, x:x + 2] = 1
    towers = ((456, 66, 5), (480, 52, 6), (502, 38, 8), (526, 54, 6), (552, 68, 5), (580, 48, 7), (608, 72, 5), (262, 78, 4), (238, 84, 3))
    rect(far, 474, 82, 590, deck)                                             # the hall on the bridge
    poly(far, [(472, 82), (592, 82), (532, 74)])
    for (tx, tt, tw) in towers:
        rect(far, tx - tw // 2, tt, tx + tw // 2, deck)
        poly(far, [(tx - tw // 2 - 1, tt), (tx + tw // 2 + 1, tt), (tx, tt - tw * 2 - 3)])
        rect(far, tx - tw // 2 - 1, tt + 3, tx + tw // 2 + 1, tt + 3)
    rect(far, 502, 14, 502, 26); rect(far, 580, 28, 580, 36)                  # needle spires
    fb = far.astype(bool)
    FC = hexs('#1a1030', '#201438', '#281842', '#321c4a')
    art[fb] = pick(FC, 0.35 + (YY - 40) / 160.0)[fb]
    art[fb & (XX > 360) & (np.hypot(XX - mx, YY - my) < mr + 2)] = hexs('#3a1a40')[0]   # against the Moon's face
    art[edge(fb, 0, -1) & (XX < mx + 40)] = hx('#7a3462')                     # the Moon's light on their edges
    art[edge(fb, 0, 1) & (XX > mx + 40)] = hx('#6a2e5c')
    art[edge(fb, 1, 0)] = hx('#6a2e5c')
    for (tx, tt, tw) in towers:
        for wy in range(tt + 6, deck - 4, 7):
            if rng.random() < 0.45: art[wy:wy + 2, tx] = hx('#ff8a7a') * rng.uniform(0.55, 0.9)
    for wx in range(480, 588, 6):
        if rng.random() < 0.4: art[86:88, wx] = hx('#ff8a7a') * 0.65
    mist(art, 92, 10, hx('#4a2a5e'), 0.2, 3, sx=60)
    # the chasm under the bridge fills with mist
    mist(art, hz - 4, 12, MIST, 0.45, 4)
    mist(art, deck + 6, 10, hx('#6a3a70'), 0.35, 5, sx=50)
    # a long fall from the bridge into the mist
    waterfall(art, G, 300, deck + 4, hz - 4, 2, 21, hexs('#3a3a6a', '#585a8c', '#8080b0', '#a8a8d0'), hx('#a0a0e0'), 0.12, foam=False)
    waterfall(art, G, 640, deck + 4, hz - 6, 2, 22, hexs('#3a3a6a', '#585a8c', '#8080b0', '#a8a8d0'), hx('#a0a0e0'), 0.12, foam=False)

    # the courtyard's back wall: two broken arcades, a low parapet between them
    bw = M()
    def arcade(x0, x1, top0, top1, seed):
        top = top0 + (top1 - top0) * np.clip((XX[0] - x0) / float(x1 - x0), 0, 1) + noise1(seed, 9, 10) + noise1(seed + 1, 3, 4) - 7
        wall = (XX >= x0) & (XX <= x1) & (YY >= top[None, :]) & (YY <= hz)
        bw[wall] = 1
        o = M()
        for xc in range(x0 + 17, x1 - 8, 34):
            arch(o, xc, hz, 12, 30, 18, power=1.6)
            arch(o, xc, hz - 58, 3, 6, 5)                                     # a small lancet above each bay
        bw[o > 0] = 0
        for xp in range(x0, x1 + 1, 34):
            rect(bw, xp - 5, hz - 33, xp + 5, hz - 30)                        # capitals
            rect(bw, xp - 6, hz - 4, xp + 6, hz)                              # bases
            poly(bw, [(xp - 3, hz - 33), (xp + 3, hz - 33), (xp, max(0, int(top[min(AW - 1, xp)]) - 6))]) if rng.random() < 0.4 else None
        return o
    o1 = arcade(160, 364, 40, 74, 31)
    o2 = arcade(560, 664, 70, 50, 32)
    # the low parapet with broken balusters in the middle
    rect(bw, 364, hz - 12, 560, hz); rect(bw, 362, hz - 14, 562, hz - 12)
    gap = (XX > 400) & (XX < 432) & (YY < hz - 6) | (XX > 506) & (XX < 520) & (YY < hz - 8)
    bw[gap] = 0
    bal = (YY > hz - 11) & (YY < hz - 3) & ((XX - 364) % 6 >= 3) & (XX > 364) & (XX < 560)
    bw[bal] = 0
    for (xs, h_) in ((388, 30), (452, 18), (542, 26)):                       # stumps of columns
        rect(bw, xs - 4, hz - h_, xs + 4, hz)
        bw[(YY < hz - h_ + hash2(XX, 0, xs) * 6) & (XX >= xs - 4) & (XX <= xs + 4)] = 0
    braz = [(370, hz - 22), (556, hz - 22)]
    for (bx_, by_) in braz:
        rect(bw, bx_ - 3, by_ + 4, bx_ + 3, hz - 12); rect(bw, bx_ - 4, by_ + 2, bx_ + 4, by_ + 4)
    bb = bw.astype(bool)
    solid(art, bb, ST, 3, 12, brick=(7, 4), var=0.7, haze=HAZE, hk=0.22)
    art[bb & ((YY - hz) % 4 == 0) & (DITH > 0.4)] *= 0.86
    art[edge(bb, 1, 0)] = ST[6] * 0.6 + CR[5] * 0.4                          # moonlit tops
    art[edge(bb, 0, 1) & (XX > mx)] = ST[6] * 0.5 + CR[5] * 0.5
    art[edge(bb, 0, -1) & (XX < mx)] = ST[5] * 0.6 + CR[4] * 0.4
    FL = hexs('#7a1430', '#c42a44', '#ff6a6a', '#ffb08a', '#fff0d0')
    for (bx_, by_) in braz:
        art[by_ + 1, bx_ - 5:bx_ + 6] = ST[1]; art[by_, bx_ - 5:bx_ + 6] = ST[5]
        for j in range(9):
            hw_ = max(0, int(3.5 - j * 0.4 + (hash2(j, bx_, 2) - 0.5) * 1.5))
            art[by_ - j, bx_ - hw_:bx_ + hw_ + 1] = FL[min(4, max(0, 3 - j // 3 + (1 if j < 3 else 0)))]
            if hw_ > 0: art[by_ - j, bx_ - hw_] = FL[1]; art[by_ - j, bx_ + hw_] = FL[1]
        for _ in range(8):
            sx_, sy_ = bx_ + int(rng.normal(0, 3)), by_ - 10 - int(abs(rng.normal(0, 8)))
            art[sy_, sx_] = FL[int(rng.integers(2, 5))]
        lamp(G, bx_, by_ - 4, 12, hx('#ff5a6a'), 0.42, refl=0.7, hz=hz)
    inner = bb & (np.roll(o1 > 0, 2, 1) | np.roll(o2 > 0, 2, 1)); art[inner] = ST[1]
    art[bb & (YY == hz - 30)] = ST[5]

    # the near walls: the left a tall gothic face (the tree stands on it), the right a broken tower
    lw = M()
    top = 34 + (XX[0] / 168.0) * 18 + noise1(41, 8, 10) + noise1(42, 3, 3)
    lw[(XX < 168) & (YY >= top[None, :]) & (YY <= hz + 8)] = 1
    rect(lw, 160, 62, 172, hz + 8); poly(lw, [(160, 62), (172, 62), (166, 48)])           # a buttress with a pinnacle
    rect(lw, 158, hz - 14, 176, hz + 8)
    lo = M()
    for xc in (34, 96, 136):
        arch(lo, xc, hz - 6, 11, 38, 20, power=1.6)
    lw[lo > 0] = 0
    tr = M()
    for xc in (34, 96, 136):                                                   # tracery left in the windows
        line(tr, xc, hz - 6, xc, hz - 58)
        line(tr, xc - 11, hz - 26, xc + 11, hz - 26)
    tr[(hash2(XX // 4, YY // 4, 9) > 0.7) & (XX > 80)] = 0
    lw[(tr > 0) & (lo > 0)] = 1
    rw = M()
    top = 4 + np.clip((660 - XX[0]) * 0.55, 0, 60) + noise1(43, 6, 8) + noise1(44, 3, 3)
    rw[(XX >= 616) & (YY >= top[None, :]) & (YY <= hz + 8)] = 1
    ro = M(); arch(ro, 690, hz - 10, 16, 52, 30, power=1.5); arch(ro, 640, hz - 50, 5, 18, 9)
    rw[ro > 0] = 0
    rect(rw, 610, hz - 18, 624, hz + 8)
    for (wm_, sd) in ((lw, 51), (rw, 52)):
        wb = wm_.astype(bool)
        solid(art, wb, ST, 2, sd, brick=(8, 4), var=0.7, haze=HAZE, hk=0.08)
        art[wb & ((YY % 4) == 0) & (DITH > 0.5)] *= 0.82
        art[edge(wb, 1, 0)] = ST[6] * 0.5 + CR[5] * 0.5
        art[edge(wb, 0, 1) & (XX > 300)] = ST[3]
    lwb = lw.astype(bool); rwb = rw.astype(bool)
    art[edge(lwb, 0, -1) & (YY > 20)] = ST[5] * 0.5 + CR[5] * 0.5              # its right face sees the Moon
    art[edge(lwb, 0, -1) & np.roll(edge(lwb, 0, -1), 1, 1) & (YY > 20)] = ST[4]
    art[lwb & np.roll(lo > 0, 2, 1) & (lo == 0)] = ST[0]
    art[rwb & np.roll(ro > 0, -2, 1) & (ro == 0)] = ST[0]
    # ivy-dark moss on the wall's foot
    mo = (lwb | rwb) & (noise(45, 10, 6) > 0.62) & (YY > hz - 40)
    art[mo] = art[mo] * 0.6 + hx('#1a2238') * 0.4

    # the waterfalls: from a broken spout on the left wall, from the arcade, from the right tower
    WR = hexs('#1c1e46', '#2c3266', '#444c8a', '#626cac', '#8e96cc', '#c4c8ec')
    falls = [(158, 66, hz + 6, 6), (228, 62, hz, 3), (622, 40, hz + 6, 5)]
    for i, (x, y0, y1, w) in enumerate(falls):
        rect(sp := M(), x - 2, y0 - 2, x + w + 1, y0); art[sp.astype(bool)] = ST[1]; art[y0 - 2, x - 2:x + w + 2] = ST[6]
        waterfall(art, G, x, y0, y1, w, 60 + i, WR, hx('#8a90ff'), 0.1)

    # banners: plain crimson cloth hanging from the arcade and the right tower
    ROD = hexs('#1a1424', '#8a6a5a')
    banners = [(188, 48, 12, 72, 1), (290, 64, 11, 58, 2), (604, 58, 12, 66, 1)]
    for i, (x, y0, w, L, tl) in enumerate(banners):
        hanging(art, x, y0, w, L, CR, ROD, 70 + i, sway=1.6, lit=1 if x < mx else -1, tail=tl)

    # the crimson tree on top of the left wall
    tm = M(); lv = np.zeros((AH, AW), F32); lm = M()
    def limb(x, y, ang, ln, th, dp):
        steps = max(2, int(ln / 4))
        for i in range(steps):
            ang += rng.uniform(-0.18, 0.18)
            x2, y2 = x + math.cos(ang) * ln / steps, y - math.sin(ang) * ln / steps
            line(tm, x, y, x2, y2, max(1, round(th * (1 - 0.35 * i / steps)))); x, y = x2, y2
        if dp > 0:
            for _ in range(int(rng.integers(2, 4))):
                limb(x, y, ang + rng.uniform(-0.9, 0.9), ln * rng.uniform(0.5, 0.75), max(1, th * 0.6), dp - 1)
        else:
            clumps.append((x, y))
    clumps = []
    poly(tm, [(110, 58), (152, 58), (140, 50), (122, 50)])
    limb(131, 54, math.pi / 2 - 0.12, 30, 7, 3)
    limb(128, 50, math.pi / 2 + 0.6, 26, 4, 3)
    limb(136, 46, 0.4, 46, 4, 3)
    for (x, y) in clumps + [(150, 4), (182, 10), (110, 6), (210, 18), (86, 12), (236, 24), (160, 22)]:
        for _ in range(4):
            cx_, cy_ = x + rng.normal(0, 7), y + rng.normal(0, 4); r = rng.uniform(5, 11)
            dd = np.hypot((XX - cx_) / 1.25, YY - cy_) / r
            lv = np.maximum(lv, np.clip(1 - dd, 0, 1) * (0.7 + 0.3 * hash2(XX // 2, YY // 2, int(cx_))))
    leafy = noise(47, 3, 3)
    canopy = (lv + (leafy - 0.5) * 0.45 + (noise(48, 2, 2) - 0.5) * 0.3 > 0.2)
    canopy &= ~((XX > 256) | (YY > 50))
    # trailing leaves that hang from the canopy's underside
    for x in range(70, 250):
        col = np.where(canopy[:, x])[0]
        if len(col) and hash2(x, 0, 3) > 0.5:
            yb = col.max(); ln = int(hash2(x, 1, 4) * 9)
            canopy[yb:min(AH, yb + ln), x] = (np.arange(yb, min(AH, yb + ln)) % 3 != 2)
    lvb = cv2.GaussianBlur(lv, (0, 0), 1.2)
    litv = lvb - np.roll(np.roll(lvb, 3, 0), -3, 1)
    shade = 0.12 + lvb * 0.3 + litv * 1.5 + (leafy - 0.5) * 0.35 + (noise(49, 3, 3) - 0.5) * 0.2 - np.clip((YY - 30) / 50.0, 0, 1) * 0.15
    tb = tm.astype(bool)
    art[tb] = ST[1]; art[edge(tb, 0, -1)] = CR[2]
    art[canopy] = pick(LEAF, shade)[canopy]
    art[canopy & ~np.roll(canopy, 1, 0) & (DITH > 0.3) & (litv > 0.0) & (YY > 0)] = LEAF[7]
    art[canopy & ~np.roll(canopy, -1, 0)] = LEAF[1]
    holes = canopy & (hash2(XX // 2, YY // 2, 13) > 0.93) & (lv < 0.5); art[holes] = SKY[2]
    art[tb & (lv > 0.25) & (hash2(XX // 2, YY // 3, 5) > 0.55)] = ST[0]      # branches seen through the leaves
    glow(G, 170, 20, 80, 30, hx('#c0304a'), 0.06)
    # leaves drifting across the courtyard
    leaves = []
    for _ in range(70):
        x = rng.uniform(60, 640); y = rng.uniform(10, hz + 60) if rng.random() < 0.6 else rng.uniform(10, 80)
        if x > 260 and y > hz - 4: continue
        leaves.append((x, y))
    specks(art, leaves, LEAF[3:7], rng, 0.4)
    # rubble at the walls' feet
    rb = M()
    for _ in range(40):
        x = rng.choice((rng.uniform(150, 260), rng.uniform(560, 640))); w = rng.uniform(2, 6)
        poly(rb, [(x - w, hz + 2), (x + w, hz + 2), (x + w * 0.6, hz - w * 0.8), (x - w * 0.3, hz - w)])
    solid(art, rb, ST, 2, 55, brick=(3, 2), var=0.9, lit=2)
    mist(art, hz - 2, 6, MIST, 0.38, 8)

    # the floor: wet paving that holds the whole picture
    d, Z, X = persp(hz)
    s = np.clip((YY - hz) / float(AH - hz), 0, 1)
    zl, xl, tile = grid_lines(64, 44, hz=hz, seed=8)
    base = pick(ST, 0.46 - s * 0.26 + (tile - 0.5) * 0.3 + (noise(12, 40, 6) - 0.5) * 0.12)
    jt = (zl | xl) & (YY > hz + 20)
    js = np.clip((YY - hz - 20) / 90.0, 0, 1)
    base = np.where(jt[..., None], base * (1 - 0.55 * js)[..., None], base)
    hl = np.roll(zl, 1, 0) & ~zl & (YY > hz + 10) & (DITH > 0.3); base[hl] = base[hl] * 0.7 + ST[5] * 0.3
    base += (CR[3] * 0.3)[None, None, :] * np.exp(-((XX - mx) / 120.0) ** 2 - ((YY - hz) / 60.0) ** 2)[..., None] * (YY >= hz)[..., None]
    refl = mirror(art, base, 1.0, dark=0.72, stretch=1.0, ripple=0.6, seed=9, hz=hz)
    refl *= (1 - 0.35 * np.clip((YY - hz) / 170.0, 0, 1))[..., None]
    pud = noise(13, 60, 12) * 0.75 + noise(17, 18, 5) * 0.25 + (DITH - 0.5) * 0.1
    pm_ = pud > 0.58
    wet = 0.34 + 0.46 * pm_ - 0.16 * np.clip((YY - hz) / 170.0, 0, 1) + 0.12 * (tile - 0.5) + 0.3 * np.exp(-(YY - hz) / 18.0)
    wet = np.where(jt & ~pm_, wet * (1 - 0.6 * js), wet)
    wet = np.clip(wet, 0, 0.88)[..., None]
    fl = YY >= hz
    art[fl] = (base * (1 - wet) + refl * wet)[fl]
    prim = fl & pm_ & ~np.roll(pm_, 1, 0) & (YY > hz + 8) & (DITH > 0.5); art[prim] = art[prim] * 0.7 + ST[6] * 0.3
    dashes(art, 140, ST[7], 91, hz + 3, AH - 30, k=0.3, lmin=2, lmax=16)
    dashes(art, 60, CR[5], 92, hz + 3, hz + 90, k=0.28, lmin=2, lmax=10)
    art[hz] = art[hz] * 0.6 + ST[6] * 0.4
    mist(art, hz + 4, 7, MIST, 0.4, 15)
    mist(art, hz + 80, 22, hx('#3a2450'), 0.18, 16, sx=130)
    # waterfalls' runoff on the floor: bright streaks below each fall
    for (x, y0, y1, w) in falls:
        for k in range(1, 26):
            yy_ = y1 + k
            if yy_ < AH and hash2(k, x, 1) > 0.35: art[yy_, x - 1:x + w + 1] = art[yy_, x - 1:x + w + 1] * 0.6 + WR[3] * 0.4
        lamp(G, x + w / 2, y1 - 6, 6, hx('#a0a8ff'), 0.25, refl=0.6, hz=hz)
    # the Moon's light on the wet stone
    lamp(G, mx, my + 20, 60, hx('#ff5a78'), 0.06, refl=0.5, hz=hz)
    glow(G, mx, hz + 2, 140, 6, hx('#ff6a80'), 0.18)

    # near rubble and a fallen column at the frame's edges
    fm = M()
    rect(fm, 92, 196, 116, AH); rect(fm, 88, 190, 120, 197)
    fm[(YY < 190 + hash2(XX // 2, 0, 3) * 10) & (XX >= 88) & (XX <= 120)] = 0
    for (x, y, w, h_) in ((76, 270, 30, 50), (118, 292, 26, 30), (132, 304, 18, 20), (640, 286, 30, 40), (668, 262, 34, 60), (700, 230, 30, 90)):
        poly(fm, [(x - w // 2, y + h_), (x + w // 2, y + h_), (x + w // 2 - 3, y + 4), (x + 4, y), (x - w // 2 + 2, y + 6)])
    rect(fm, 676, 200, 698, AH); rect(fm, 672, 194, 702, 201)
    fm[(YY < 194 + hash2(XX // 2, 1, 4) * 12) & (XX >= 672) & (XX <= 702)] = 0
    fb2 = fm.astype(bool)
    solid(art, fb2, ST, 1, 61, brick=(10, 5), var=0.6)
    art[fb2 & ((XX - 92) % 6 == 3) & (XX > 92) & (XX < 116) & (YY > 200)] *= 0.75
    art[edge(fb2, 1, 0)] = ST[5] * 0.5 + CR[5] * 0.5
    art[edge(fb2, 0, -1) & (XX < 300)] = ST[4]

    P._tex = paving_texture(hz, 58, 34, 8)
    finish('courtyard', art, G, tex_k=0.32, bottom=0.55, side=0.6, hz=hz)
    P._tex = None

# ------------------------------------------------------------------------------------------------
# The Moon-Throne: a silver-mauve court on the Moon's edge (Act IV)
# ------------------------------------------------------------------------------------------------
def throne():
    hz = HZ
    rng = np.random.default_rng(82)
    SKY = hexs('#030209', '#060410', '#0a0618', '#100a22', '#180c2c', '#221034', '#30143c')
    SV = hexs('#0c0a14', '#15121f', '#211c2e', '#2f2840', '#413854', '#564c6a', '#706584', '#8e83a0', '#b0a6c0', '#d6cde2')
    CR = hexs('#1e0410', '#3c081c', '#620e2c', '#8e1838', '#c02848', '#e84a5c', '#ff7c80', '#ffb4a8')
    MO = hexs('#4a0c22', '#6e142e', '#96203c', '#b8304a', '#d4485a', '#ea6a6c', '#f89484', '#ffbea8', '#ffe2d0')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    mx, my, mr = ax(640), ay(300), 124
    t = np.clip(YY / hz, 0, 1)
    nearm = np.exp(-((XX - mx) / 260.0) ** 2 - ((YY - my) / 200.0) ** 2)
    art[:] = pick(SKY, t ** 1.4 * 0.7 + nearm * 0.35)
    # a faint river of stars and dust across the sky
    band = np.exp(-((YY - (40 + (XX - 100) * 0.12)) / 26.0) ** 2) * (0.5 + 0.5 * noise(3, 30, 8))
    neb = band > 0.5
    art[neb] = art[neb] * 0.6 + pick(hexs('#140c2a', '#1e1238', '#2c1848', '#3c2058'), band * 1.1 - 0.4)[neb] * 0.4
    for i in range(520):
        x = int(rng.integers(0, AW)); y = int(rng.integers(0, hz))
        b = rng.random()
        if rng.random() < 0.55 and rng.random() > band[y, x] * 1.4: continue
        c = hexs('#6a6690', '#9a94bc', '#d8d0f0', '#ffd8e0', '#c0d8ff')[int(rng.integers(5))]
        art[y, x] = c * (0.45 + 0.55 * b)
        if b > 0.985 and 2 < x < AW - 2 and 2 < y < AH - 2:
            art[y - 1, x] = c * 0.6; art[y + 1, x] = c * 0.6; art[y, x - 1] = c * 0.6; art[y, x + 1] = c * 0.6
            glow(G, x, y, 3, 3, c, 0.25)
    # long wisps lit crimson
    litc = np.asarray(CR[4], F32)[None, None, :] * (0.25 + 0.8 * nearm)[..., None] + hx('#20143a') * 0.6
    clouds(art, 20, hz - 40, hexs('#0e0820', '#160c2a', '#201034', '#2c1440', '#3a1a4a'), litc, 5, k=0.63, sx=120, sy=6, litk=litc, edge_dith=0.95)
    # the Moon, huge and near, rising behind the court's far edge
    moon(art, G, mx, my, mr, MO, 9, light=(0.35, -0.5), halo=hx('#ff4a6a'), tk=-0.12)
    glow(G, mx, my, mr * 1.6, mr * 1.6, hx('#c02848'), 0.12)
    n = noise(15, 90, 4)
    cb_ = (n > 0.64) & (YY > my - 20) & (YY < my + 60) & (np.hypot(XX - mx, YY - my) < mr + 40)
    art[cb_] = art[cb_] * 0.5 + hx('#3c1030') * 0.5
    art[cb_ & ~np.roll(cb_, -1, 0)] = MO[7] * 0.85
    # far, low spires of the court on the Moon's limb (against its face)
    sp = M()
    x = int(mx - mr - 70)
    while x < mx + mr + 90:
        w = int(rng.integers(2, 7)); near_ = math.exp(-((x - mx) / 80.0) ** 2)
        h_ = int(rng.uniform(3, 16) + rng.uniform(0, 26) * near_ + (rng.uniform(8, 22) if rng.random() < 0.25 else 0))
        top_ = hz - 14 - h_
        rect(sp, x, top_, x + w, hz)
        kind = rng.random()
        if kind < 0.45: poly(sp, [(x - 1, top_), (x + w + 1, top_), (x + w / 2, top_ - w * rng.uniform(1.2, 2.6) - 2)])
        elif kind < 0.7: rect(sp, x - 1, top_ - 1, x + w + 1, top_)
        else: sp[(YY < top_ + 3 + hash2(XX, 0, x) * 3) & (XX >= x) & (XX <= x + w)] = 0      # broken
        if rng.random() < 0.3: rect(sp, x + w, hz - 14 - int(h_ * 0.4), x + w + int(rng.integers(4, 12)), hz)   # a low hall beside it
        x += w + int(rng.integers(3, 12))
    rect(sp, int(mx - mr - 80), hz - 16, int(mx + mr + 100), hz)
    spb = sp.astype(bool)
    art[spb] = hexs('#2a1028')[0] * 0.9 + art[spb] * 0.1
    art[edge(spb, 1, 0)] = CR[3]
    mist(art, hz - 14, 12, hx('#7a2440'), 0.55, 6)

    # the throne: a high-backed seat on a stepped dais, black against the Moon
    th = M(); tx = int(mx) + 2
    for k, (hw, hh) in enumerate(((34, 4), (27, 4), (20, 4))):
        rect(th, tx - hw, hz - 4 * (k + 1), tx + hw, hz - 4 * k)
    seat = hz - 12
    rect(th, tx - 10, seat - 12, tx + 10, seat)                                 # the seat
    rect(th, tx - 13, seat - 18, tx - 9, seat); rect(th, tx + 9, seat - 18, tx + 13, seat)   # arms
    rect(th, tx - 12, seat - 21, tx - 9, seat - 18); rect(th, tx + 9, seat - 21, tx + 12, seat - 18)
    poly(th, [(tx - 9, seat - 12), (tx + 9, seat - 12), (tx + 7, seat - 54), (tx, seat - 66), (tx - 7, seat - 54)])  # the high back
    for sxp in (-1, 1):
        poly(th, [(tx + sxp * 9, seat - 12), (tx + sxp * 12, seat - 12), (tx + sxp * 11, seat - 46), (tx + sxp * 10, seat - 56)])
    hole = M(); arch(hole, tx, seat - 22, 3, 12, 8); th[hole > 0] = 0
    tb = th.astype(bool)
    art[tb] = SV[0]
    art[edge(tb, 0, 1)] = CR[3]; art[edge(tb, 0, -1)] = CR[3]; art[edge(tb, 1, 0)] = CR[4]
    art[tb & (YY >= hz - 12) & ((YY - hz) % 4 == 0)] = SV[2]
    glow(G, tx, seat - 40, 40, 30, hx('#ff6a7a'), 0.1)

    # the colonnades: two rows of broken columns receding left and right of the court
    CU = np.full((AH, AW), np.nan, F32); CWd = np.zeros((AH, AW), F32); CX0 = np.zeros((AH, AW), F32)
    def column(m, x, base_y, h_, w, broken=True, seed=0):
        before = m.copy()
        m2 = M()
        rect(m2, x - w, base_y - h_, x + w, base_y)
        rect(m2, x - w - 2, base_y - 4, x + w + 2, base_y)
        rect(m2, x - w - 1, base_y - 6, x + w + 1, base_y - 4)
        if broken:
            m2[(YY < base_y - h_ + 3 + hash2(XX, 0, seed) * w * 1.4) & (XX >= x - w - 2) & (XX <= x + w + 2) & (YY >= base_y - h_ - 2)] = 0
        else:
            rect(m2, x - w - 3, base_y - h_ - 4, x + w + 3, base_y - h_)
            rect(m2, x - w - 1, base_y - h_ - 1, x + w + 1, base_y - h_ + 1)
        b2 = m2.astype(bool)
        CU[b2] = ((XX - x) / (w + 2.5))[b2]; CWd[b2] = w; CX0[b2] = x
        m[b2] = 1
        return
        rect(m, x - w, base_y - h_, x + w, base_y)
        rect(m, x - w - 2, base_y - 4, x + w + 2, base_y)
        rect(m, x - w - 1, base_y - 6, x + w + 1, base_y - 4)
        if broken:
            m[(YY < base_y - h_ + 3 + hash2(XX, 0, seed) * w * 1.4) & (XX >= x - w - 2) & (XX <= x + w + 2) & (YY >= base_y - h_ - 2)] = 0
        else:
            rect(m, x - w - 3, base_y - h_ - 4, x + w + 3, base_y - h_)
            rect(m, x - w - 1, base_y - h_ - 1, x + w + 1, base_y - h_ + 1)
    lamps = []
    cols = M()
    # left row (far to near)
    for i, (x, h_, w, br) in enumerate(((190, 120, 6, False), (160, 136, 7, True), (126, 164, 8, False), (84, 150, 9, True), (40, 190, 10, False), (0, 200, 11, False))):
        column(cols, x, hz + (1 if x > 200 else 2 + i * 2), h_, w, br, 100 + i)
    # an architrave over the unbroken ones (left), a fallen span
    poly(cols, [(-10, hz - 200), (70, hz - 172), (130, hz - 170), (132, hz - 162), (70, hz - 164), (-10, hz - 190)])
    rect(cols, 180, hz - 128, 202, hz - 123)
    # right row
    for i, (x, h_, w, br) in enumerate(((452, 96, 5, True), (488, 116, 6, False), (528, 136, 7, True), (574, 150, 8, False), (624, 178, 9, False), (690, 200, 11, False), (750, 210, 12, False))):
        column(cols, x, hz + (1 if x < 583 else 2 + i * 2), h_, w, br, 200 + i)
    poly(cols, [(566, hz - 158), (640, hz - 190), (770, hz - 214), (770, hz - 204), (640, hz - 180), (566, hz - 150)])
    cb = cols.astype(bool)
    solid(art, cb, SV, 3, 21, brick=(30, 6), var=0.5, edges=False)
    flute = cb & (((XX + 1) % 4) == 0) & (YY < hz - 8); art[flute] *= 0.78
    # the Moon's light: crimson on the faces that turn toward it
    tow = (XX < mx) & edge(cb, 0, -1) | (XX > mx) & edge(cb, 0, 1)
    art[tow] = CR[5]
    tow2 = np.roll(tow, -1 if True else 1, 1) & cb & (XX < mx) | np.roll(tow, 1, 1) & cb & (XX > mx)
    art[tow2 & (DITH > 0.4)] = CR[3]
    art[edge(cb, 1, 0)] = SV[7]
    away = cb & ((XX < mx) & ~np.roll(cb, 3, 1) | (XX > mx) & ~np.roll(cb, -3, 1))
    art[away] *= 0.6
    # the shafts are round: shade each across its width, crimson on the side that faces the Moon
    has = ~np.isnan(CU) & cb
    u = np.nan_to_num(CU); sgn = np.where(CX0 < mx, 1.0, -1.0)
    nrm = np.sqrt(np.clip(1 - u * u, 0, 1))
    lam = np.clip(u * sgn * 0.75 + nrm * 0.35, 0, 1)
    drum = (((YY + (hash2(CX0, 0, 3) * 13).astype(int)) % 13) == 0)
    flt = (np.floor((u + 1) * 3.5) % 2 == 1)
    tcol = 0.12 + lam * 0.62 - flt * 0.07 - drum * 0.12 + (noise(23, 8, 8) - 0.5) * 0.08
    colc = pick(SV, tcol)
    rim = np.clip((u * sgn - 0.6) / 0.3, 0, 1)[..., None]
    colc = colc * (1 - rim * 0.7) + CR[5] * rim * 0.7
    hz_k = np.clip((13 - CWd) / 9.0, 0, 1)[..., None] * 0.3
    colc = colc * (1 - hz_k) + hx('#6a2a4a') * hz_k
    art[has] = colc[has]
    art[has & edge(cb, 1, 0)] = SV[8] * 0.5 + CR[5] * 0.5
    # chains hanging between the column heads, swaying low, and lanterns on posts along the edge
    ch = M()
    def chain(xa, ya, xb, yb, sag):
        nn = int(abs(xb - xa) * 1.2) + 1
        for i in range(nn):
            f = i / max(1, nn - 1); x = xa + (xb - xa) * f; y = ya + (yb - ya) * f + sag * 4 * f * (1 - f)
            if i % 3 != 2: ch[int(y), int(x)] = 1
            if i % 3 == 0 and 0 <= int(y) + 1 < AH: ch[int(y) + 1, int(x)] = 1
    chain(40, hz - 192, 126, hz - 166, 40)
    chain(126, hz - 166, 190, hz - 130, 28)
    chain(574, hz - 152, 624, hz - 182, 22)
    chain(624, hz - 182, 690, hz - 200, 30)
    for (x, y0, ln) in ((84, hz - 150, 46), (160, hz - 136, 30), (528, hz - 136, 38), (690, hz - 200, 70)):
        for y in range(y0, y0 + ln):
            if (y - y0) % 3 != 2: ch[y, x] = 1
            else: ch[y, x - 1] = 1; ch[y, x + 1] = 1
    chb = ch.astype(bool)
    art[chb] = SV[1]; art[chb & (DITH > 0.6)] = CR[3]
    for (x, h_) in ((236, 40), (404, 34), (430, 30)):
        p = M(); rect(p, x, hz - h_, x + 1, hz); rect(p, x - 2, hz - 3, x + 3, hz); rect(p, x - 2, hz - h_ - 1, x + 3, hz - h_)
        solid(art, p, SV, 2, 30, edges=False)
        art[hz - h_ - 7:hz - h_ - 1, x - 2:x + 4] = CR[6]; art[hz - h_ - 5:hz - h_ - 3, x - 1:x + 3] = CR[7]
        art[hz - h_ - 8, x - 2:x + 4] = SV[1]; art[hz - h_ - 9, x:x + 2] = SV[1]
        lamps.append((x + 1, hz - h_ - 4))
    # hanging lanterns from the chains' drops
    for (x, y) in ((84, hz - 104), (160, hz - 106), (528, hz - 98), (690, hz - 130)):
        art[y:y + 6, x - 2:x + 3] = SV[1]; art[y + 1:y + 5, x - 1:x + 2] = CR[6]; art[y + 2:y + 4, x] = CR[7]
        lamps.append((x, y + 3))
    for (x, y) in lamps: lamp(G, x, y, 9, hx('#ff5a6a'), 0.4, refl=0.6, hz=hz)
    # the court's far edge: a low balustrade, broken, the Moon's lower limb sinking behind it
    bm = M(); rect(bm, 200, hz - 9, 450, hz); rect(bm, 198, hz - 11, 452, hz - 9)
    bm[(YY > hz - 9) & (YY < hz - 2) & ((XX - 200) % 5 >= 3)] = 0
    bm[(XX > 286) & (XX < 342) & (YY < hz - 3)] = 0                          # opened where the throne stands
    bm[(XX > 400) & (XX < 416) & (YY < hz - 5)] = 0
    bb = bm.astype(bool)
    art[bb] = SV[2]; art[edge(bb, 1, 0)] = CR[4]; art[bb & (YY >= hz - 2)] = SV[1]
    mist(art, hz - 3, 9, hx('#a02844'), 0.5, 7)

    # the floor: silver-mauve flagstones, wet, holding the Moon
    s = np.clip((YY - hz) / float(AH - hz), 0, 1)
    zl, xl, tile = grid_lines(52, 40, hz=hz, seed=11)
    base = pick(SV, 0.4 - s * 0.24 + (tile - 0.5) * 0.16 + (noise(31, 50, 6) - 0.5) * 0.08)
    jt = (zl | xl) & (YY > hz + 16)
    js = np.clip((YY - hz - 16) / 90.0, 0, 1)
    base = np.where(jt[..., None], base * (1 - 0.6 * js)[..., None], base)
    hl = np.roll(zl, 1, 0) & ~zl & (YY > hz + 30) & (DITH > 0.3); base[hl] = base[hl] * 0.6 + SV[6] * 0.4
    cr, _ = crack_mask(90, 6, 1.0, hz=hz, part=0.45)
    base[cr] = SV[0]
    refl = mirror(art, base, 1.0, dark=0.8, stretch=0.9, ripple=0.5, seed=12, hz=hz)
    wet = 0.55 + 0.3 * (noise(33, 80, 12) > 0.45) - 0.22 * np.clip((YY - hz) / 120.0, 0, 1)
    wet = np.where(jt | cr, wet * (1 - 0.6 * js), wet)
    wet = np.clip(wet, 0, 0.9)[..., None]
    fl = YY >= hz
    art[fl] = (base * (1 - wet) + refl * wet)[fl]
    dashes(art, 110, SV[7], 41, hz + 3, AH - 30, k=0.3, lmin=2, lmax=14)
    dashes(art, 80, CR[5], 42, hz + 3, AH - 60, k=0.3, lmin=2, lmax=12)
    art[hz] = art[hz] * 0.5 + CR[4] * 0.5
    # crimson mist lying on the floor
    mist(art, hz + 6, 9, hx('#8a2040'), 0.55, 17)
    mist(art, hz + 48, 16, hx('#6a1834'), 0.3, 18, sx=110)
    mist(art, hz + 100, 20, hx('#4a1030'), 0.22, 19, sx=150)
    glow(G, mx, hz + 4, 200, 10, hx('#ff4a6a'), 0.22)
    lamp(G, mx, my + 40, 70, hx('#ff4a6a'), 0.0, refl=0.0, hz=hz)
    glow(G, mx, hz + 50, 50, 40, hx('#ff5a70'), 0.1)
    # broken drums and blocks at the near corners
    fm = M()
    for (x, y, w, h_) in ((60, 268, 40, 50), (104, 290, 26, 30), (20, 240, 30, 80), (660, 276, 36, 40), (712, 250, 40, 70), (626, 298, 20, 18)):
        poly(fm, [(x - w // 2, y + h_), (x + w // 2, y + h_), (x + w // 2 - 2, y + 3), (x + 3, y), (x - w // 2 + 1, y + 5)])
    fb = fm.astype(bool)
    solid(art, fb, SV, 1, 51, brick=(12, 5), var=0.6, edges=False)
    art[edge(fb, 1, 0)] = CR[4]; art[edge(fb, 0, -1) & (XX < 300)] = CR[3]; art[edge(fb, 0, 1) & (XX > 300)] = CR[3]
    # sparks of moonlight drifting up
    for _ in range(90):
        x = rng.uniform(80, 680); y = rng.uniform(40, hz + 20)
        art[int(y), int(x)] = art[int(y), int(x)] * 0.4 + CR[int(rng.integers(5, 8))] * 0.6
    P._tex = None
    finish('throne', art, G, tex_k=0.3, bottom=0.6, side=0.6, hz=hz)

PLATES = {'courtyard': courtyard, 'throne': throne}
if __name__ == '__main__':
    for name in (sys.argv[1:] or PLATES):
        PLATES[name]()
