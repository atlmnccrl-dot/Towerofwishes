"""Where the World Ends: the forgotten world beyond the final gateway, where generations lived without
the sun.

Built offline in code, in the house style of make_plate7.py (whose helpers this imports, with a few
from make_plate8a.py and make_plate10.py): art at 3 screen pixels per art pixel, hard edges, short
ramps that meet in an ordered dither; only mist, smoke, ash and glow are soft. No picture is read and
no image generator is used. No text or emblems. The look is a PROPOSAL awaiting the author.

A dark without stars: the sky is a starless black, smoke drifting in long bands lit from below. On
the horizon, in the middle, stands a colossal ancient gateway of carved stone, its opening full of
pale gold-white light that throws long rays over the land and rims everything that faces it. Both
sides of the picture are a dim city the abandoned armies built: walls of piled stone and stakes,
watchtowers, tents and long halls, a siege tower turned into a keep, a broken trebuchet, tattered
grey standards; its own small amber lamps are its only other light. The land is war-scarred:
craters, a trench line with stakes, spent arrows, planted spears and a broken wheel in the near
corners. The battle floor is scorched packed earth with a worn road toward the gateway, lit a little
in the middle and kept even so units read on it; its far edge is at screen y = 546, as in the other
field plates.

Writes assets/bg/worldsend.png (1672 x 941) and worldsend_wide.png (2272 x 941; the normal plate is
the middle of the wide one). Run: python3 tools/make_plate13.py (prints the light positions).

Lights, in normal-plate pixels (x 0..1671, y 0..940; art pixel centres), as the script prints them:
  gateway (the light)        838  313
  gateway (the light)        838  439
  lamp                       448  484
  lamp                       610  508
  lamp                      1084  508
  lamp                      1246  484
  lamp                      1414  478
  lamp                      1426  370
  lamp                      1438  430
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate7 as P
from make_plate7 import *
from make_plate8a import edge, clouds, hanging
from make_plate10 import blend, vnoise

LIGHTS = []                                   # (kind, art x, art y)
def light(kind, x, y): LIGHTS.append((kind, x, y))

# ------------------------------------------------------------------------------------------------
# palettes
# ------------------------------------------------------------------------------------------------
SKY = hexs('#030304', '#050507', '#08070a', '#0c0a0e', '#110e12', '#171317', '#1e181c', '#272024',
           '#33292c')
GL = hexs('#4a3e34', '#76664e', '#a8946e', '#d2c294', '#ece0b8', '#faf4da', '#fffef4')
ST = hexs('#07070a', '#0d0c10', '#141217', '#1c191e', '#252126', '#2f2a2f', '#3b3539', '#4a4246',
          '#5c5356')
EA = hexs('#0a0908', '#110f0d', '#181512', '#201b17', '#28221c', '#312921', '#3b3127', '#46392d',
          '#544433')
WD = hexs('#0e0908', '#170f0b', '#22160f', '#2e1d13', '#3c2618', '#4c301d')
CL = hexs('#141214', '#1e1a1c', '#2a2426', '#383030', '#463c3a', '#564a44', '#6a5a50')
FI = hexs('#3e120c', '#6e2810', '#a04614', '#d06c1c', '#ee9430', '#ffbe58', '#ffe49c', '#fff6d8')
HAZE = hx('#2a2422'); RIM = hx('#e8dcb4'); GATEC = hx('#fff2c8')
GX, GY = 379, 104                            # the gateway's arch centre
GB = 176                                     # the gateway's foot

def haze(art, m, col, k):
    m = m.astype(bool)
    art[m] = art[m] * (1 - k) + np.asarray(col, F32) * k

def rim_toward_gate(art, mb, k=0.7, k2=0.3, only_above=AH):
    """Light from the gateway: the edges that face it catch a pale gold rim."""
    l = edge(mb, 0, 1) & (XX < GX - 1) & (YY < only_above)
    r = edge(mb, 0, -1) & (XX > GX + 1) & (YY < only_above)
    t = edge(mb, 1, 0) & (YY < only_above)
    e = l | r
    art[e] = art[e] * (1 - k) + RIM * k
    near = np.exp(-((XX - GX) / 220.0) ** 2)
    tt = t & ~e & (hash2(XX, YY, 3) < 0.25 + near * 0.6)
    art[tt] = art[tt] * (1 - k * 0.5) + RIM * k * 0.5
    e2 = (np.roll(l, 1, 1) | np.roll(r, -1, 1)) & mb & ~e & (DITH > 0.5)
    art[e2] = art[e2] * (1 - k2) + RIM * k2

# ------------------------------------------------------------------------------------------------
# pieces
# ------------------------------------------------------------------------------------------------
def building(m, x, yb, w, h, kind, rng):
    top = yb - h
    if kind == 0:                                         # a hall with battlements
        rect(m, x, top, x + w, yb)
        for bx in range(int(x), int(x + w + 1), 3): rect(m, bx, top - 2, bx + 1, top - 1)
    elif kind == 1:                                       # a tent: a cone of cloth on a pole
        poly(m, [(x - 1, yb), (x + w + 1, yb), (x + w / 2 + 0.5, top)])
        line(m, x + w / 2, top, x + w / 2, top - 3)
    elif kind == 2:                                       # a watchtower on legs, a hut on top
        line(m, x + 1, yb, x + 2, top + 5); line(m, x + w - 1, yb, x + w - 2, top + 5)
        line(m, x + 1, yb - 2, x + w - 1, top + 7); line(m, x + w - 1, yb - 2, x + 1, top + 7)
        rect(m, x, top + 1, x + w, top + 5)
        poly(m, [(x - 1, top + 1), (x + w + 1, top + 1), (x + w / 2, top - 3)])
    elif kind == 3:                                       # a long hall, a pitched roof
        rect(m, x, top + 2, x + w, yb)
        poly(m, [(x - 1, top + 2), (x + w + 1, top + 2), (x + w - 2, top - 1), (x + 2, top - 1)])
    else:                                                 # a ruined block, its top broken
        rect(m, x, top, x + w, yb)
        m[(YY < top + 2 + (hash2(XX, 0, x) * 5).astype(int)) & (XX >= x) & (XX <= x + w) & (YY >= top - 1)] = 0

def standard(art, x, yb, h, w, L, seed, hk=0.0):
    """A pole with a tattered grey standard hanging from a crossbar."""
    x, yb = int(x), int(yb)
    if not (2 <= x < AW - w - 2): return np.zeros((AH, AW), bool)
    art[yb - h:yb, x] = WD[2] * (1 - hk) + HAZE * hk
    art[yb - h + 1, x - 1:x + w + 1] = WD[3] * (1 - hk) + HAZE * hk
    m = M()
    for i in range(w):
        ln = int(L * (0.55 + 0.45 * hash2(i // 2, seed, 3)))
        for j in range(ln):
            if hash2(x + i, j, seed) > 0.9 and j > 3: continue        # holes
            yy = yb - h + 2 + j; xx = x + i + int(0.4 * j * 0.15)
            if 0 <= yy < AH and 0 <= xx < AW: m[yy, xx] = 1
    mb = m.astype(bool)
    art[mb] = pick(CL, 0.35 + (hash2(XX // 2, YY // 3, seed) - 0.5) * 0.3 - (XX - x) / max(1.0, w) * 0.1, 0.6)[mb] * (1 - hk) + HAZE * hk
    return mb

def lamp_post(art, G, x, yb, h, k=0.32):
    x, yb = int(x), int(yb)
    art[yb - h:yb, x] = WD[2]; art[yb - h, x:x + 4] = WD[3]
    lx = x + 3; ly = yb - h + 2
    art[ly - 1, lx - 1:lx + 2] = WD[1]; art[ly:ly + 3, lx - 1:lx + 2] = FI[4]; art[ly + 1, lx] = FI[6]
    art[ly + 3, lx - 1:lx + 2] = WD[1]
    glow(G, lx, ly + 1, 3, 3, FI[5], k); glow(G, lx, ly + 2, 14, 10, FI[3], k * 0.3)
    glow(G, lx, HZ + (HZ - ly) * 0.9 + 4, 4, 10, FI[3], k * 0.2)
    light('lamp', lx, ly + 1)

def spear(m, x, yb, L, ang, th=2):
    ex, ey = x + math.cos(ang) * L, yb - math.sin(ang) * L
    line(m, x, yb, ex, ey, th)
    return ex, ey

# ------------------------------------------------------------------------------------------------
# the plate
# ------------------------------------------------------------------------------------------------
def worldsend():
    rng = np.random.default_rng(131)
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)

    # --- the starless sky: black above, a dull bloom over the gateway ----------------------------
    t = np.clip(YY / HZ, 0, 1)
    bloom = np.exp(-((XX - GX) / 200.0) ** 2 - ((YY - (GY + 20)) / 110.0) ** 2)
    low = np.exp(-((YY - 168) / 46.0) ** 2) * (0.7 + 0.3 * noise(4, 50, 10))
    art[:] = pick(SKY, t ** 1.6 * 0.4 + bloom * 0.55 + low * 0.3 + (noise(3, 60, 20) - 0.5) * 0.06)
    # smoke drifting in long bands, lit from below near the gateway
    litc = RIM[None, None, :] * (0.02 + 0.55 * bloom ** 1.5)[..., None] + hx('#2a201c') * 0.6
    clouds(art, 4, 140, hexs('#0a0809', '#100d0e', '#171214', '#1f181a', '#2a2022'), litc, 7, k=0.6, sx=140, sy=7, litk=litc, edge_dith=0.8)
    clouds(art, 40, 160, hexs('#0e0b0c', '#151012', '#1d1618', '#271e1e', '#342826'), litc * 1.1, 11, k=0.67, sx=90, sy=4, litk=litc, edge_dith=0.9)

    # --- rays: hard-edged beams fanning out of the gateway, stepped in a dither -----------------
    a = np.arctan2(YY - (GY + 40), XX - GX)
    beam = hash2(np.floor(a * 26), 0, 4)
    dist = np.hypot(XX - GX, (YY - GY) * 1.4)
    fall = np.clip(1 - dist / 380.0, 0, 1) ** 1.4
    ray = (beam > 0.55) * fall * (YY < GB) * (0.6 + 0.4 * noise(6, 40, 20))
    rm = ray * 0.55 > DITH * 0.9 + 0.08
    art[rm] = art[rm] * 0.72 + hx('#5a4c3c') * 0.28
    G += (hx('#c8b48a') * 0.06)[None, None, :] * (ray * (dist > 40))[..., None]

    # --- the far land: a low black ridge, broken towers on it, the gateway's light along it -----
    prof = GB - 4 - noise1(21, 40) * 10 - noise1(22, 9) * 3
    rd = YY >= prof[None, :]
    art[rd] = pick(ST, 0.15 + (noise(23, 10, 3) - 0.5) * 0.1 + np.exp(-((XX - GX) / 60.0) ** 2) * 0.2, 0.7)[rd]
    art[rd & ~np.roll(rd, 1, 0)] = art[rd & ~np.roll(rd, 1, 0)] * 0.3 + RIM * 0.7 * np.exp(-((XX - GX) / 160.0) ** 2)[rd & ~np.roll(rd, 1, 0)][:, None] + ST[3] * 0.3

    # --- the gateway: a colossal arch of carved stone, its opening full of light -----------------
    ro, ri = 60, 38
    gm = M(); op = M()
    rect(gm, GX - ro, GY, GX + ro, GB); disc(gm, GX, GY, ro)
    rect(op, GX - ri, GY, GX + ri, GB); disc(op, GX, GY, ri)
    # a crown of blocks on the top, a capital line at the springing
    for k in range(-3, 4):
        aa = math.pi / 2 + k * 0.32
        bx, by = GX + math.cos(aa) * (ro + 2), GY - math.sin(aa) * (ro + 2)
        rect(gm, bx - 3, by - 3, bx + 3, by + 3)
    rect(gm, GX - ro - 4, GY - 2, GX - ri + 2, GY + 3); rect(gm, GX + ri - 2, GY - 2, GX + ro + 4, GY + 3)
    rect(gm, GX - ro - 6, GB - 10, GX - ri + 2, GB); rect(gm, GX + ri - 2, GB - 10, GX + ro + 6, GB)
    # a bite broken out of the upper right
    br = M(); poly(br, [(GX + 32, GY - 70), (GX + 70, GY - 30), (GX + 54, GY - 34), (GX + 44, GY - 46), (GX + 36, GY - 52)])
    gm[br > 0] = 0
    gb = gm.astype(bool) & ~op.astype(bool)
    ob = op.astype(bool)
    # the light: white at the core, gold toward the rim, faint bands rolling in it
    rr = np.hypot((XX - GX) / ri, (YY - (GB - 22)) / (GB - GY + ri))
    lt = 0.95 - rr * 0.85 + (noise(31, 12, 4) - 0.5) * 0.08 + (((YY // 3) % 5) == 0) * -0.04
    art[ob] = pick(GL, lt, 0.8)[ob]
    # the frame: voussoirs (radial joints) and courses, lit on the faces turned inward
    ang = np.arctan2(YY - GY, XX - GX)
    rad = np.hypot(XX - GX, YY - GY)
    jt = (((np.floor((ang + math.pi) / (math.pi / 15))) % 2) == 0)
    vjoint = (np.abs(((ang + math.pi) / (math.pi / 15)) % 1.0 - 0.5) > 0.46) & (YY < GY)
    course = (((YY - GB) % 9) == 0) & (YY >= GY)
    inward = np.clip(1 - (rad - ri) / (ro - ri), 0, 1)
    ft = 0.26 + inward * 0.2 + jt * 0.04 * (YY < GY) + (noise(32, 4, 4) - 0.5) * 0.1
    fc = pick(ST, ft, 0.8)
    fc[vjoint | course] = ST[0]
    # carved bands of sigil-like notches (not letters): small regular cuts along the arch
    notch = (np.abs(rad - (ri + 9)) < 1.0) & (((np.floor((ang + math.pi) * 40)) % 3) == 0) & (YY < GY + 60)
    fc[notch] = ST[6]
    art[gb] = fc[gb]
    inner = edge(gb, 0, 1) & (XX > GX) | edge(gb, 0, -1) & (XX < GX) | (gb & ~np.roll(ob, 1, 0) & np.roll(ob, -1, 0))
    ie = gb & cv2.dilate(op, np.ones((3, 3), np.uint8)).astype(bool)
    art[ie] = GL[5]
    ie2 = gb & cv2.dilate(op, np.ones((5, 5), np.uint8)).astype(bool) & ~ie
    art[ie2] = art[ie2] * 0.4 + GL[3] * 0.6
    art[edge(gb, 1, 0)] = art[edge(gb, 1, 0)] * 0.5 + GL[2] * 0.5
    glow(G, GX, GB - 30, ri * 0.8, 44, GATEC, 0.32)
    glow(G, GX, GB - 20, 110, 70, hx('#e8c890'), 0.22)
    glow(G, GX, GB, 260, 20, hx('#c8a878'), 0.18)
    light('gateway (the light)', GX, GB - 30)
    light('gateway (the light)', GX, GY)
    # figures walking toward it: tiny dark shapes against the light
    for (fx, h_) in ((GX - 8, 4), (GX - 4, 4), (GX + 6, 3), (GX + 14, 3)):
        art[GB - h_ - 1:GB - 1, fx] = ST[1]; art[GB - h_ - 2, fx] = ST[1]
    mist(art, GB - 2, 6, hx('#6a5a48'), 0.45, 33, sx=60)

    # --- the city of the abandoned armies, far rows then near rows, both sides -------------------
    for row, (hk_, yb0, hmin, hmax, xs) in enumerate(((0.4, GB - 2, 10, 26, 0), (0.14, GB + 2, 14, 40, 1), (0.0, HZ - 2, 18, 58, 2))):
        bm = M(); wins = []; banners = []
        for side in (-1, 1):
            x = GX + side * (ro + 10 + row * 22)
            while 0 - 10 < x < AW + 10:
                w = int(rng.integers(5, 13 + row * 3))
                kind = int(rng.choice([0, 0, 1, 2, 3, 3, 4]))
                h = int(rng.uniform(hmin, hmax) * (0.6 + abs(x - GX) / 300.0))
                bx = x if side > 0 else x - w
                building(bm, bx, yb0, w, h, kind, rng)
                if kind in (0, 3, 4):
                    for wy_ in range(yb0 - h + 3, yb0 - 2, 3 + row):
                        for wx_ in range(bx + 1 + row % 2, bx + w - 1, 3):
                            if hash2(wx_, wy_, 11) < 0.22 + row * 0.04: wins.append((wx_, wy_))
                if kind == 2 and rng.random() < 0.7: wins.append((bx + w // 2, yb0 - h + 3))
                if rng.random() < 0.18 and row > 0: banners.append((bx + w // 2, yb0 - h))
                x += side * (w + int(rng.integers(-3, 2)))
        # a wall of piled stone with stakes in front of each row
        wh = 4 + row * 3
        for xx in range(AW):
            if abs(xx - GX) < ro + 6 + row * 18: continue
            hh = wh + int(hash2(xx // 4, row, 9) * 2)
            bm[yb0 - hh:yb0 + 1, xx] = 1
            if xx % (4 + row) == 0: line(bm, xx, yb0 - hh, xx + (1 if xx < GX else -1), yb0 - hh - 3 - row)
        bb = bm.astype(bool)
        solid(art, bb, ST, 2 - row, 41 + row, brick=(5 + row, 3), var=0.6, haze=HAZE, hk=hk_, edges=False)
        rim_toward_gate(art, bb, k=0.32 - row * 0.06, k2=0.12)
        for (wx, wy) in wins:
            if not (0 <= wy < AH and 0 <= wx < AW and bb[wy, wx]): continue
            c = FI[5] if hash2(wx, wy, 2) > 0.3 else FI[4]
            art[wy, wx] = c * (1 - hk_ * 0.4) + HAZE * hk_ * 0.4
            if row == 2 and hash2(wx, wy, 5) > 0.5 and wx + 1 < AW: art[wy, wx + 1] = c * 0.8
            glow(G, wx, wy, 2 + row, 2 + row, FI[4], 0.04 + row * 0.02)
        for (sx, sy) in banners:
            standard(art, sx, sy, 8 + row * 4, 3 + row, 5 + row * 3, int(sx) + row, hk=hk_ * 0.8)
        mist(art, yb0 - 2, 3 + row, hx('#2e2624'), 0.3 - row * 0.08, 50 + row, sx=70)

    # a siege tower made into a keep (right) and a broken trebuchet (left)
    sm = M()
    poly(sm, [(560, HZ - 2), (590, HZ - 2), (584, HZ - 76), (566, HZ - 76)])
    rect(sm, 562, HZ - 82, 588, HZ - 76)
    for bx in range(562, 589, 4): rect(sm, bx, HZ - 85, bx + 1, HZ - 82)
    smb = sm.astype(bool)
    st = 0.3 + (((YY - HZ) % 6) == 0) * -0.12 + (((XX - 560) % 7) == 0) * -0.08 + (noise(61, 3, 6) - 0.5) * 0.12
    art[smb] = pick(WD, st, 0.6)[smb]
    rim_toward_gate(art, smb, k=0.3)
    for (wx, wy) in ((574, HZ - 60), (578, HZ - 40), (570, HZ - 24)):
        art[wy:wy + 2, wx:wx + 2] = FI[5]; glow(G, wx + 1, wy + 1, 4, 4, FI[4], 0.14); light('lamp', wx + 1, wy + 1)
    standard(art, 576, HZ - 85, 16, 5, 14, 77)
    tm = M()
    line(tm, 156, HZ - 2, 172, HZ - 34, 2); line(tm, 188, HZ - 2, 172, HZ - 34, 2); rect(tm, 150, HZ - 4, 194, HZ - 2)
    line(tm, 172, HZ - 34, 214, HZ - 66, 2); line(tm, 172, HZ - 34, 158, HZ - 26, 1)          # the arm, snapped short
    rect(tm, 154, HZ - 28, 162, HZ - 20)                                                  # the counterweight
    line(tm, 214, HZ - 66, 218, HZ - 52, 1)
    tmb = tm.astype(bool)
    art[tmb] = WD[2]; rim_toward_gate(art, tmb, k=0.3)

    # --- the floor: scorched earth, cracks, craters, a worn road toward the gateway -------------
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    fl = YY >= HZ
    d, Z, X = persp()
    vn = vnoise(X / 200.0, Z / 160.0, 3) * 0.6 + vnoise(X / 60.0, Z / 50.0, 4) * 0.4
    pool = np.exp(-((XX - CX) / 260.0) ** 2 - ((YY - (HZ + 44)) / 80.0) ** 2)
    road = np.exp(-(X / 70.0) ** 2)
    ft = 0.42 - s * 0.24 + (vn - 0.5) * 0.14 + pool * 0.1 + road * 0.07
    scorch = (vn < 0.36) & (YY > HZ + 6)
    ft = ft - scorch * 0.12
    base = pick(EA, ft, 0.8)
    # ruts along the road
    rut = (np.abs(np.abs(X) - 26) < np.maximum(Z / 300.0, 0.6) * 1.2) & (YY > HZ + 4)
    base[rut] = base[rut] * 0.8
    cr, _ = crack_mask(70, 6, 1.0, part=0.5)
    base[cr] = EA[0]
    base[np.roll(cr, 1, 0) & ~cr & fl] = base[np.roll(cr, 1, 0) & ~cr & fl] * 0.85 + EA[6] * 0.15
    art[fl] = base[fl]
    # the gateway's light laid along the floor's far edge and down the road
    gl = np.exp(-((XX - GX) / (30 + (YY - HZ) * 0.9)) ** 2) * np.clip(1 - (YY - HZ) / 110.0, 0, 1) * fl
    art[:] = art * (1 - gl[..., None] * 0.2) + hx('#b89c70')[None, None, :] * gl[..., None] * 0.2
    art[HZ] = art[HZ] * 0.6 + hx('#4a3c30') * 0.4
    # craters at the sides: a dark bowl, a lit lip toward the gateway
    for _ in range(10):
        y = rng.uniform(HZ + 8, AH - 50); sc = 1 + (y - HZ) / 34.0
        x = rng.uniform(80, 680)
        if abs(x - CX) < 130 + (y - HZ) * 1.2: continue
        w_, h_ = rng.uniform(4, 8) * sc, rng.uniform(1.2, 2.2) * sc
        bm = M(); cv2.ellipse(bm, (int(x), int(y)), (int(w_), max(1, int(h_))), 0, 0, 360, 1, -1); b_ = bm.astype(bool)
        lp = M(); cv2.ellipse(lp, (int(x), int(y)), (int(w_ + 2), max(1, int(h_ + 1))), 0, 0, 360, 1, -1); lb = lp.astype(bool) & ~b_
        art[lb] = art[lb] * 0.6 + EA[6] * 0.4
        art[b_] = pick(EA, 0.12 + (YY - y) / max(1.0, h_) * 0.12, 0.6)[b_]
        art[b_ & np.roll(edge(b_, -1, 0), 0, 0)] = EA[4]
    # a trench line with stakes along the floor's far edge, at both sides
    for (x0, x1) in ((60, 290), (470, 700)):
        art[HZ + 3:HZ + 5, x0:x1] = EA[0]; art[HZ + 2, x0:x1] = EA[5]
        stk = M()
        for x in range(x0 + 2, x1 - 2, 6):
            line(stk, x, HZ + 3, x + (3 if x < GX else -3), HZ - 4)
            line(stk, x + 3, HZ + 3, x + (0 if x < GX else 0), HZ - 4)
        sb_ = stk.astype(bool); art[sb_] = WD[2]; rim_toward_gate(art, sb_, k=0.22)
    # spent arrows and dropped blades scattered at the sides
    am = M()
    for _ in range(70):
        y = rng.uniform(HZ + 6, AH - 20); x = rng.uniform(60, 700)
        if abs(x - CX) < 110 + (y - HZ) * 1.0: continue
        sc = 1 + (y - HZ) / 40.0; a_ = rng.uniform(1.1, 2.0)
        line(am, x, y, x + math.cos(a_) * 4 * sc, y - math.sin(a_) * 4 * sc)
    amb = am.astype(bool); art[amb] = WD[3]; art[amb & ~np.roll(amb, 1, 0)] = CL[5]
    # lamp posts along the floor's edge
    for (x, h_) in ((246, 26), (512, 26), (300, 18), (458, 18)):
        lamp_post(art, G, x, HZ + 2, h_, 0.32)
    mist(art, HZ + 2, 6, hx('#3a2e28'), 0.45, 19)
    mist(art, HZ + 50, 18, hx('#1e1816'), 0.25, 20, sx=120)
    glow(G, CX, HZ + 44, 220, 36, hx('#5a4a3a'), 0.12)

    # --- the near corners: planted spears with a standard, a broken wheel, a shield, a helm -----
    sp = M()
    for (x, yb, L, a_) in ((110, AH + 2, 120, 1.42), (126, AH + 2, 100, 1.62), (96, AH + 2, 90, 1.25), (150, AH + 2, 70, 1.5), (70, AH + 2, 130, 1.55),
                           (660, AH + 2, 110, 1.7), (676, AH + 2, 86, 1.45), (640, AH + 2, 64, 1.62)):
        ex, ey = spear(sp, x, yb, L, a_)
        tp = M(); poly(tp, [(ex - 1.5, ey + 2), (ex + 1.5, ey + 2), (ex + math.cos(a_) * 6, ey - math.sin(a_) * 6)])
        art[tp.astype(bool)] = ST[6]; art[edge(tp.astype(bool), 0, 1 if x < GX else -1)] = RIM * 0.6 + ST[6] * 0.4
    spb = sp.astype(bool)
    art[spb] = WD[4]; art[spb & edge(spb, 0, -1)] = WD[5]; rim_toward_gate(art, spb, k=0.3, k2=0.0)
    sm2 = M()
    x0, y0 = 110 + math.cos(1.42) * 120, int(AH + 2 - math.sin(1.42) * 120)
    for i in range(16):
        ln = int(30 * (0.5 + 0.5 * hash2(i // 2, 3, 7)))
        for j in range(ln):
            if hash2(i, j, 4) > 0.92 and j > 4: continue
            xx = int(x0 + 1 + i + j * 0.12); yy = int(y0 + 8 + j - i * 0.05)
            if 0 <= xx < AW and 0 <= yy < AH: sm2[yy, xx] = 1
    s2 = sm2.astype(bool)
    art[s2] = pick(CL, 0.3 + (hash2(XX // 2, YY // 3, 2) - 0.5) * 0.3 - (XX - x0) / 16.0 * 0.15, 0.6)[s2]
    art[y0 + 7:y0 + 8, int(x0) - 1:int(x0) + 18] = WD[3]
    # the broken wheel at the right
    wm = M(); cv2.ellipse(wm, (606, AH - 18), (26, 22), -8, 0, 360, 1, 3)
    for k in range(8):
        aa = k * math.pi / 4 + 0.2
        if k == 3: continue
        line(wm, 606, AH - 18, 606 + math.cos(aa) * 24, AH - 18 + math.sin(aa) * 20, 2)
    cv2.ellipse(wm, (606, AH - 18), (5, 4), 0, 0, 360, 1, -1)
    wm[(XX > 620) & (YY < AH - 30)] = 0                                         # a broken rim
    wb = wm.astype(bool)
    art[wb] = pick(WD, 0.45 + (hash2(XX // 2, YY, 4) - 0.5) * 0.2, 0.6)[wb]
    art[edge(wb, 0, -1)] = RIM * 0.5 + WD[4] * 0.5; art[edge(wb, 0, 1)] = WD[0]
    # a shield face-down and a helm at the left
    shm = M(); cv2.ellipse(shm, (168, AH - 14), (18, 6), 0, 0, 360, 1, -1); shb = shm.astype(bool)
    art[shb] = pick(ST, 0.62 - (XX - 168) / 18.0 * 0.2, 0.6)[shb]
    rg = M(); cv2.ellipse(rg, (168, AH - 14), (14, 4), 0, 0, 360, 1, 1); art[rg.astype(bool)] = WD[4]
    art[edge(shb, 1, 0)] = RIM * 0.5 + ST[6] * 0.5
    art[AH - 15:AH - 13, 165:171] = ST[7]
    art[AH - 7:AH - 5, 150:188] *= 0.55
    hm = M(); cv2.ellipse(hm, (196, AH - 24), (7, 6), 0, 180, 360, 1, -1); rect(hm, 189, AH - 24, 203, AH - 21)
    hmb = hm.astype(bool); art[hmb] = pick(ST, 0.5 - (XX - 196) / 7.0 * 0.25, 0.6)[hmb]
    art[AH - 25, 191:197] = ST[1]; art[edge(hmb, 1, 0)] = RIM * 0.45 + ST[6] * 0.55

    # --- ash falling, and the near dark pressing in at the top corners ---------------------------
    for _ in range(260):
        x = int(rng.uniform(0, AW)); y = int(rng.uniform(0, AH - 4))
        c = hexs('#5a5048', '#7a6e62', '#a89a88')[int(rng.integers(3))]
        art[y, x] = art[y, x] * 0.5 + c * 0.5
        if rng.random() < 0.3 and x + 1 < AW: art[y + 1, x + 1] = art[y + 1, x + 1] * 0.7 + c * 0.3
    vig = np.clip((np.abs(XX - CX) / 380.0) ** 2 * 0.5 + np.clip((60 - YY) / 60.0, 0, 1) * 0.3, 0, 0.6)
    art[:] = art * (1 - vig[..., None])
    finish('worldsend', art, G, tex_k=0.25, bottom=0.6, side=0.6)
    pts = sorted(set((k, int(round(x * PX - PAD + 1)), int(round(y * PX + 1))) for k, x, y in LIGHTS),
                 key=lambda p: (p[0], p[1]))
    print('lights (normal plate px, x in 0..1671):')
    for k, x, y in pts:
        if -20 <= x <= W0 + 20: print(f'  {k:24s} {x:5d} {y:4d}')

if __name__ == '__main__':
    worldsend()
