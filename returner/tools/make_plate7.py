"""Five region backgrounds: Emberfall, the Mirror Marsh, the Winter Abbey, Port Vesper and the
Starless Steppe.

Like the Archive, the Moon-Throne and the Depths, these are built offline (no image generator).
Each plate is painted at the plates' art-pixel size (3 screen pixels) with hard edges and short
colour ramps, then scaled up whole; only mist and glow are soft. The floor keeps the layout of the
drowned-ruins plate (the same mirrored field: the far edge of the floor at y = 546) and takes its
grain from that plate's own floor (its tile lines and sheen, as a light/dark texture), so sprites
and their reflections sit on it as they do in the ruins and the Archive.

The looks are proposals (the outline names the places only). No text, names or emblems are drawn.
Writes assets/bg/<name>.png (1672 x 941) and <name>_wide.png (2272 x 941, the game draws it at
x = -300; the normal plate is exactly the middle of the wide one).
Run: python3 tools/make_plate7.py [name ...]
"""
import os, sys, math
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = os.path.join(ROOT, 'assets', 'bg')
PX, PAD, W0, H = 3, 300, 1672, 941
WW = W0 + 2 * PAD
AW, AH = (WW + PX - 1) // PX, (H + PX - 1) // PX      # the art canvas: 758 x 314
HZ = 546 // PX                                        # the far edge of the floor (art row 182)
CX = AW // 2
YY, XX = np.mgrid[0:AH, 0:AW]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16
DITH = BAYER[YY % 4, XX % 4]
F32 = np.float32

def hexs(*cs): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], F32)
def hx(c): return hexs(c)[0]

def pick(R, t, dith=1.0):
    """A ramp in hard steps; neighbouring steps meet in an ordered dither."""
    n = len(R)
    i = np.floor(np.clip(t, 0, 1) * (n - 1) + DITH * dith + (1 - dith) / 2)
    return R[np.clip(i, 0, n - 1).astype(int)]

def noise(seed, sx, sy, w=AW, h=AH):
    r = np.random.default_rng(seed).random((h // sy + 3, w // sx + 3)).astype(F32)
    n = cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
    return np.clip((n - n.min()) / (n.max() - n.min() + 1e-6), 0, 1)

def noise1(seed, sx, amp=1.0):
    return noise(seed, sx, 4, AW, 8)[3] * amp

def M(): return np.zeros((AH, AW), np.uint8)
def rect(m, x0, y0, x1, y1, v=1):
    cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), int(v), -1)
def poly(m, pts, v=1):
    cv2.fillPoly(m, [np.array(pts, np.int32)], int(v), lineType=cv2.LINE_8)
def line(m, x0, y0, x1, y1, th=1, v=1):
    cv2.line(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), int(v), int(max(1, th)), lineType=cv2.LINE_8)
def disc(m, x, y, r, v=1):
    cv2.circle(m, (int(x), int(y)), int(r), int(v), -1, lineType=cv2.LINE_8)

def arch(m, xc, yb, hw, hrect, hpoint, v=1, power=1.7):
    """A pointed (gothic) opening: a rectangle with an ogive head. power=2+ gives a round head."""
    rect(m, xc - hw, yb - hrect, xc + hw, yb, v)
    for i in range(int(hpoint) + 1):
        k = 1 - (i / max(1.0, hpoint)) ** power
        a = int(round(hw * max(0.0, k)))
        m[max(0, int(yb - hrect - i)), max(0, int(xc - a)):max(0, int(xc + a + 1))] = v

def solid(img, m, R, base, seed=0, brick=(5, 3), var=0.6, haze=None, hk=0.0, edges=True, lit=1):
    """Fill a silhouette from a ramp: brick-sized tone changes, a lit top/left edge, a dark right edge."""
    m = m.astype(bool)
    bw, bh = brick
    rows = YY // bh
    cols = (XX + (rows % 2) * (bw // 2)) // bw
    tab = np.random.default_rng(seed).random((AH // bh + 2, AW // bw + 3))
    n = tab[rows, cols]
    idx = base + (n > 1 - var * 0.25) * 1.0 - (n < var * 0.25) * 1.0
    if edges:
        idx = idx + (m & ~np.roll(m, 1, 0)) * lit + (m & ~np.roll(m, 1, 1)) * lit - (m & ~np.roll(m, -1, 1)) * 1.0
    col = R[np.clip(idx, 0, len(R) - 1).astype(int)]
    if hk: col = col * (1 - hk) + haze * hk
    img[m] = col[m]

def put(img, m, c, k=1.0):
    m = m.astype(bool)
    img[m] = img[m] * (1 - k) + np.asarray(c, F32) * k

def glow(G, x, y, rx, ry, col, k):
    """A soft light, added after the picture is scaled up."""
    x0, x1 = int(max(0, x - 3 * rx)), int(min(AW, x + 3 * rx + 1))
    y0, y1 = int(max(0, y - 3 * ry)), int(min(AH, y + 3 * ry + 1))
    if x1 <= x0 or y1 <= y0: return
    g = np.exp(-((XX[y0:y1, x0:x1] - x) / rx) ** 2 - ((YY[y0:y1, x0:x1] - y) / ry) ** 2)
    G[y0:y1, x0:x1] += g[..., None] * np.asarray(col, F32) * k

def lamp(G, x, y, r, col, k, refl=0.45, hz=HZ):
    """A light and its long reflection on the floor."""
    glow(G, x, y, r, r, col, k)
    if refl: glow(G, x, hz + (hz - y) * 0.9 + 4, r * 0.8, r * 2.2, col, k * refl)

def mist(img, yc, sig, col, k, seed, sx=70):
    n = noise(seed, sx, 10)
    b = np.clip(np.exp(-((YY - yc) / sig) ** 2) * (0.45 + 0.55 * n) * k, 0, 0.9)[..., None]
    img[:] = img * (1 - b) + np.asarray(col, F32) * b

def persp(hz=HZ):
    """Ground plane under a camera 40 units up: depth Z and sideways X for every floor pixel."""
    d = np.clip(YY - hz + 0.5, 0.5, None).astype(F32)
    Z = 12000.0 / d
    X = (XX - CX) * Z / 300.0
    return d, Z, X

def hash2(a, b, s):
    v = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)

def voronoi(X, Z, cell, seed):
    gx, gz = X / cell, Z / cell
    ix, iz = np.floor(gx), np.floor(gz)
    d1 = np.full(X.shape, 9.0, F32); d2 = d1.copy(); cid = np.zeros(X.shape, F32)
    for ox in (-1, 0, 1):
        for oz in (-1, 0, 1):
            cx_, cz_ = ix + ox, iz + oz
            px = cx_ + 0.15 + 0.7 * hash2(cx_, cz_, seed); pz = cz_ + 0.15 + 0.7 * hash2(cx_, cz_, seed + 7)
            dd = np.hypot(gx - px, gz - pz)
            near = dd < d1
            d2 = np.where(near, d1, np.minimum(d2, dd))
            cid = np.where(near, hash2(cx_, cz_, seed + 3), cid)
            d1 = np.where(near, dd, d1)
    return (d2 - d1) * cell, cid

def crack_mask(cell, seed, thick=1.0, hz=HZ, part=1.0):
    d, Z, X = persp(hz)
    edge, cid = voronoi(X, Z, cell, seed)
    fx, fz = Z / 300.0, Z * Z / 12000.0
    foot = np.maximum(fx, 0.45 * fz)
    m = (edge < thick * foot) & (fz < cell * 0.45) & (YY >= hz)
    if part < 1: m &= hash2(np.floor(X / cell * 0.5), np.floor(Z / cell * 0.5), seed + 11) < part
    return m, cid

def grid_lines(cellx, cellz, hz=HZ, stagger=True, seed=0):
    """Paving or planks in perspective: lines one art pixel wide; they fade where they would merge."""
    d, Z, X = persp(hz)
    fx, fz = Z / 300.0, Z * Z / 12000.0
    row = np.floor(Z / cellz)
    zl = (np.abs(Z / cellz - np.round(Z / cellz)) * cellz < 0.5 * fz) & (fz < cellz * 0.4)
    xo = hash2(row, 0, seed) * cellx if stagger else 0
    u = (X + xo) / cellx
    xl = (np.abs(u - np.round(u)) * cellx < 0.5 * fx) & (fz < cellz * 0.25)
    tile = hash2(np.floor(u), row, seed + 5)
    return zl & (YY >= hz), xl & (YY >= hz), tile

def mirror(art, base, k, dark=0.7, stretch=1.0, ripple=1.0, seed=0, hz=HZ):
    """The floor reflects what stands above it, row by row, with small sideways steps (ripples)."""
    rng = np.random.default_rng(seed)
    out = art.copy()
    for y in range(hz, AH):
        d = y - hz
        sy = max(0, hz - 1 - int(d * stretch))
        dx = int(round(ripple * math.sin(d * 0.8 + rng.uniform(0, 1.5)) * (0.4 + d / 45.0)))
        kk = k(d) if callable(k) else k
        out[y] = base[y] * (1 - kk) + np.roll(art[sy], dx, 0) * dark * kk
    return out

def dashes(img, n, col, seed, y0, y1, k=0.6, lmin=3, lmax=14, grow=True):
    """Short horizontal strokes: ripples, sheen, dust."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        y = int(rng.integers(y0, y1)); x = int(rng.integers(0, AW))
        f = (y - y0) / max(1, y1 - y0) if grow else 0.5
        ln = int(lmin + (lmax - lmin) * f * rng.uniform(0.3, 1))
        img[y, x:x + ln] = img[y, x:x + ln] * (1 - k) + np.asarray(col, F32) * k

def specks(img, pts, cols, rng, tall=0.0):
    for x, y in pts:
        x, y = int(x), int(y)
        if 0 <= x < AW and 1 <= y < AH:
            c = cols[rng.integers(len(cols))]
            img[y, x] = c
            if rng.random() < tall: img[y - 1, x] = c

_tex = None
def floor_texture():
    """The ruins plate's own floor as light and dark (its tiles and wet sheen), without its colour or mist."""
    global _tex
    if _tex is None:
        src = np.array(Image.open(os.path.join(BG, 'ruins_wide.png')).convert('RGB')).astype(F32)
        lum = 0.3 * src[..., 0] + 0.55 * src[..., 1] + 0.15 * src[..., 2]
        hp = lum / (cv2.GaussianBlur(lum, (0, 0), 26) + 8.0)
        hp = cv2.resize(cv2.resize(hp, (WW // PX, H // PX), interpolation=cv2.INTER_AREA), (WW // PX * PX, H // PX * PX), interpolation=cv2.INTER_NEAREST)
        t = np.ones((H, WW), F32); t[:hp.shape[0], :hp.shape[1]] = hp
        _tex = np.clip(t, 0.6, 1.5)
    return _tex

def finish(name, art, G, tex_k=0.45, bottom=0.8, side=0.62, hz=HZ):
    big = np.kron(art, np.ones((PX, PX, 1), F32))[:H, :WW]
    y0 = hz * PX
    fade = np.clip((np.arange(H) - y0) / 40.0, 0, 1)[:, None]            # none above the floor's far edge
    big *= (1 + tex_k * fade * (floor_texture() - 1))[..., None]
    Gb = cv2.resize(G, (AW * PX, AH * PX), interpolation=cv2.INTER_LINEAR)[:H, :WW]
    big += Gb
    # the near floor sinks into the dark, as in the other plates; the wide strips fade a little outward
    yy = np.arange(H, dtype=F32)[:, None]
    big *= (1 - (1 - bottom) * np.clip((yy - 760) / 180.0, 0, 1) ** 1.3)[..., None]
    xx = np.arange(WW, dtype=F32)[None, :]
    edge = np.clip(np.minimum(xx, WW - 1 - xx) / PAD, 0, 1)
    big *= (side + (1 - side) * edge ** 0.8)[..., None]
    out = np.clip(big, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(os.path.join(BG, name + '_wide.png'))
    Image.fromarray(out[:, PAD:PAD + W0]).save(os.path.join(BG, name + '.png'))
    print(name, 'written', (W0, H), (WW, H))

# ------------------------------------------------------------------------------------------------
# Emberfall: a forge-city at night
# ------------------------------------------------------------------------------------------------
def emberfall():
    rng = np.random.default_rng(71)
    SL = hexs('#07060c', '#0e0c16', '#171420', '#221e2c', '#2f2a3a', '#3f394c', '#554e62', '#70687e')
    FI = hexs('#2a0810', '#5a1018', '#8e1c1a', '#c33a1a', '#e8701e', '#f8a030', '#ffd060', '#fff0b0')
    SKY = hexs('#06050a', '#0a0810', '#120b14', '#1e0e16', '#32121a', '#521a1a', '#7a2a1a', '#a8401c')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    t = YY / HZ
    art[:] = pick(SKY, np.clip(t, 0, 1) ** 2.4 * 0.92)
    # smoke banks under the sky, lit from below
    n = noise(1, 46, 12) * 0.6 + noise(2, 13, 5) * 0.4
    cloud = (n + (1 - t) * 0.12 > 0.6) & (YY < HZ - 46)
    art[cloud] = pick(hexs('#0b0910', '#12101a', '#1c1822'), n * 1.4 - 0.5)[cloud]
    for k, c in ((3, '#2a1016'), (2, '#4a1818'), (1, '#8a3018')):
        u = cloud & ~np.roll(cloud, -k, 0) & (YY > 64) & (DITH < 0.2 + t * 0.9)
        art[u] = hx(c)

    # the far city: a wall of roofs and stacks, sunk in the ember haze
    far = M()
    x = -6
    while x < AW:
        w = int(rng.integers(8, 26)); hgt = int(rng.integers(26, 70))
        rect(far, x, HZ - hgt, x + w, HZ)
        if rng.random() < 0.5: poly(far, [(x, HZ - hgt), (x + w, HZ - hgt), (x + w, HZ - hgt - w // 2)])
        if rng.random() < 0.6:
            cw = int(rng.integers(2, 5)); cx = x + int(rng.integers(1, max(2, w - cw))); ch = int(rng.integers(20, 62))
            rect(far, cx, HZ - hgt - ch, cx + cw, HZ - hgt); rect(far, cx - 1, HZ - hgt - ch, cx + cw + 1, HZ - hgt - ch + 1)
        x += w + int(rng.integers(0, 5))
    solid(art, far, SL, 2, 3, haze=hx('#4a181a'), hk=0.42, lit=0)
    win = far.astype(bool) & (rng.random((AH, AW)) < 0.035) & (XX % 3 == 0) & (YY % 4 == 1) & (YY > HZ - 60)
    art[win] = FI[4] * 0.8
    mist(art, HZ - 14, 30, hx('#6a2218'), 0.5, 4)

    # the foundries: big halls with furnace mouths and tall stacks
    halls, x = [], -30
    while x < AW + 10:
        big = abs(x + 60 - (CX + 60)) < 60
        w = int(rng.integers(110, 135)) if big else int(rng.integers(52, 96))
        hgt = int(rng.integers(100, 112)) if big else int(rng.integers(46, 88))
        halls.append((x, w, hgt, big, int(rng.integers(0, 3)))); x += w + int(rng.integers(6, 30))
    mouths, stacks = [], []
    mid = M(); stk = M()
    for (x, w, hgt, big, roof) in halls:
        top = HZ - hgt
        rect(mid, x, top, x + w, HZ)
        if roof == 0:                                           # saw-tooth roof
            s = 14
            for i in range(0, w, s): poly(mid, [(x + i, top), (x + i + s, top), (x + i, top - 9)])
        elif roof == 1:                                         # gable
            poly(mid, [(x - 2, top), (x + w + 2, top), (x + w // 2, top - w // 5)])
        else:                                                   # parapet
            for i in range(0, w, 8): rect(mid, x + i, top - 3, x + i + 4, top)
        rect(mid, x - 2, HZ - 9, x + w + 2, HZ)                 # plinth
        nst = 2 if big or w > 80 else 1
        for j in range(nst):
            cw = int(rng.integers(7, 11)) + (3 if big else 0)
            cx = x + int(w * (0.22 + 0.56 * j + rng.uniform(-0.06, 0.06))) if nst == 2 else x + int(w * rng.uniform(0.2, 0.8))
            ctop = max(8, top - int(rng.integers(34, 80)))
            poly(stk, [(cx - cw // 2 - 2, top + 2), (cx + cw // 2 + 2, top + 2), (cx + cw // 2, ctop), (cx - cw // 2, ctop)])
            rect(stk, cx - cw // 2 - 1, ctop, cx + cw // 2 + 1, ctop + 2)
            rect(stk, cx - cw // 2 - 1, ctop + 12, cx + cw // 2 + 1, ctop + 13)
            stacks.append((cx, ctop, cw))
        mw = 20 if big else int(rng.integers(8, 13)); mh = 26 if big else int(rng.integers(12, 18))
        mouths.append((x + w // 2 + (0 if big else int(rng.integers(-10, 10))), mw, mh, big))
    # smoke from every stack (behind the halls)
    for (cx, ctop, cw) in stacks:
        sm = M(); px, py, r = cx, ctop - 2, cw * 0.45
        for i in range(int(rng.integers(7, 12))):
            disc(sm, px, py, r); px += rng.uniform(1.5, 5); py -= rng.uniform(3.5, 6); r += rng.uniform(0.3, 1.2)
        smb = sm.astype(bool) & (YY < ctop + 2)
        art[smb] = pick(hexs('#15121c', '#1e1a26', '#2a2430'), noise(abs(int(cx)) + 100, 9, 6) + 0.1)[smb]
        u = smb & ~np.roll(smb, -1, 0) & (YY > ctop - 26); art[u] = FI[3] * 0.8
        u = smb & ~np.roll(smb, 1, 1) & (YY > ctop - 40); art[u] = art[u] * 0.5 + FI[2] * 0.5
        art[max(0, ctop - 2):ctop, cx - cw // 2 + 1:cx + cw // 2] = FI[5]
        glow(G, cx, ctop - 4, 9, 9, FI[4], 0.4)
    solid(art, stk, SL, 2, 9, brick=(4, 3), haze=hx('#3a1418'), hk=0.18)
    solid(art, mid, SL, 3, 5, brick=(6, 3), haze=hx('#3a1418'), hk=0.12)
    # the fire lights every wall from below
    midb = mid.astype(bool) | stk.astype(bool)
    warm = np.clip((YY - (HZ - 60)) / 60.0, 0, 1) ** 1.5
    art[midb] = art[midb] + (FI[2] * 0.55)[None, :] * warm[midb][:, None] * (0.5 + 0.5 * (DITH[midb] > 0.5))[:, None]
    for (x, w, hgt, big, roof) in halls:
        top = HZ - hgt
        # rows of small lit windows, some dark
        for wy in range(top + 8, HZ - 30, 11):
            for wx in range(x + 5, x + w - 5, 7):
                if rng.random() < 0.5: art[wy:wy + 3, wx:wx + 2] = FI[int(rng.choice((3, 4, 4, 5)))] * rng.uniform(0.7, 1)
                else: art[wy:wy + 3, wx:wx + 2] = SL[1]
        art[HZ - 10:HZ - 9, max(0, x - 2):x + w + 3] = SL[5]
    for (mx, mw, mh, big) in mouths:
        mm = M(); arch(mm, mx, HZ - 2, mw, mh * 0.55, mh * 0.6, power=2.2)
        fr = cv2.dilate(mm, np.ones((3, 3), np.uint8)).astype(bool) & ~mm.astype(bool)
        r = np.hypot((XX - mx) / (mw * 1.05), (YY - (HZ - 2)) / (mh * 1.15))
        fire = pick(FI, 1.02 - r * 0.72, 0.8)
        art[mm.astype(bool)] = fire[mm.astype(bool)]
        bars = mm.astype(bool) & ((XX - mx) % 5 == 0) & (YY > HZ - 2 - mh * 0.75)
        art[bars] = SL[1]
        art[fr] = SL[6]
        art[HZ - 2 - int(mh * 0.75), mx - mw:mx + mw + 1][mm[HZ - 2 - int(mh * 0.75), mx - mw:mx + mw + 1] > 0] = SL[1]
        lamp(G, mx, HZ - mh * 0.5, mw * 1.6, FI[4], 0.42 if big else 0.36, refl=0.7)
        pts = [(mx + rng.normal(0, mw * 1.2), HZ - mh - abs(rng.normal(0, 26))) for _ in range(34 if big else 14)]
        specks(art, pts, FI[4:8], rng, 0.3)
    # pipes between the halls, and a crane with a ladle of molten metal
    pm = M()
    for i in range(len(halls) - 1):
        x0 = halls[i][0] + halls[i][1]; x1 = halls[i + 1][0]; y = HZ - int(rng.integers(22, 40))
        rect(pm, x0 - 4, y, x1 + 4, y + 1); rect(pm, (x0 + x1) // 2, y, (x0 + x1) // 2 + 1, HZ)
        y2 = y - int(rng.integers(8, 14)); rect(pm, x0 - 4, y2, x1 + 4, y2)
    solid(art, pm, SL, 4, 2, edges=False)
    art[np.roll(pm.astype(bool), 1, 0) & ~pm.astype(bool) & midb == True] = SL[1]
    cm = M(); kx = CX - 118
    for xx_ in (kx, kx + 9): rect(cm, xx_, HZ - 128, xx_ + 1, HZ)
    for y in range(HZ - 128, HZ - 6, 9):
        line(cm, kx, y, kx + 10, y + 9); line(cm, kx + 10, y, kx, y + 9); rect(cm, kx, y, kx + 10, y)
    line(cm, kx - 16, HZ - 122, kx + 86, HZ - 140, 2); line(cm, kx + 5, HZ - 150, kx + 86, HZ - 140); line(cm, kx + 5, HZ - 150, kx - 16, HZ - 122)
    rect(cm, kx + 4, HZ - 150, kx + 6, HZ - 128)
    hx_ = kx + 70
    for y in range(HZ - 138, HZ - 76, 2): cm[y, hx_] = 1
    solid(art, cm, SL, 3, 6, edges=False)
    lad = M(); poly(lad, [(hx_ - 7, HZ - 76), (hx_ + 7, HZ - 76), (hx_ + 5, HZ - 64), (hx_ - 5, HZ - 64)])
    solid(art, lad, SL, 2, 8)
    art[HZ - 77:HZ - 75, hx_ - 6:hx_ + 7] = FI[6]; art[HZ - 78, hx_ - 4:hx_ + 5] = FI[7]
    for y in range(HZ - 64, HZ - 40, 1):
        if rng.random() < 0.6: art[y, hx_ + 5] = FI[5 if y % 2 else 6]
    lamp(G, hx_, HZ - 76, 16, FI[4], 0.45, refl=0.5)
    # the quay: a low wall whose slots show the slag running behind it
    art[HZ - 8:HZ] = SL[1]; art[HZ - 8] = SL[4]; art[HZ - 7] = SL[2]
    slot = (hash2(XX // 7, 0, 2) > 0.4) & (XX % 7 < 4) & (YY >= HZ - 5) & (YY < HZ - 3)
    art[slot] = pick(FI, 0.38 + 0.3 * noise(8, 20, 3), 1.0)[slot]
    for mx, mw, mh, big in mouths:                               # the mouths stand in front of the wall
        mm = M(); arch(mm, mx, HZ - 2, mw, mh * 0.55, mh * 0.6, power=2.2)
        keep = mm.astype(bool) & (YY >= HZ - 8)
        r = np.hypot((XX - mx) / (mw * 1.05), (YY - (HZ - 2)) / (mh * 1.15))
        art[keep] = pick(FI, 1.02 - r * 0.72, 0.8)[keep]
        art[keep & ((XX - mx) % 5 == 0)] = SL[1]
    glow(G, CX, HZ - 2, AW, 10, FI[3], 0.22)
    # sparks on the air
    ys = HZ - np.abs(rng.normal(0, 60, 230)); xs = rng.uniform(0, AW, 230)
    specks(art, zip(xs, ys), FI[4:8], rng, 0.25)

    # the floor: dark paving, warm where the fire reaches
    d, Z, X = persp()
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    base = pick(SL, 0.46 - s * 0.08 + (noise(11, 30, 6) - 0.5) * 0.1)
    zl, xl, tile = grid_lines(64, 60, seed=3)
    base[(tile > 0.85) & (YY >= HZ)] *= 1.15
    base[(tile < 0.12) & (YY >= HZ)] *= 0.85
    base[zl | xl] = SL[0]
    hl = np.roll(zl, 1, 0) & ~zl & (YY > HZ + 30); base[hl] = base[hl] * 0.6 + SL[5] * 0.4
    base += (FI[2] * 0.5)[None, None, :] * np.exp(-(YY - HZ) / 30.0)[..., None] * (YY >= HZ)[..., None]
    art = mirror(art, base, lambda dd: 0.5 - 0.38 * min(1, dd / 45.0), dark=0.75, stretch=0.75, ripple=0.3, seed=5)
    dashes(art, 90, FI[3], 13, HZ + 4, AH - 30, k=0.35)
    finish('emberfall', art, G, tex_k=0.45)

# ------------------------------------------------------------------------------------------------
# The Mirror Marsh
# ------------------------------------------------------------------------------------------------
def tree(m, x, y, h, w, rng, lean=0.0, depth=5, moss=None):
    """A dead tree: crooked limbs that taper, each ending in a fork."""
    def br(x, y, ang, ln, th, dp):
        steps = max(2, int(ln / 5)); kids = []
        for i in range(steps):
            ang += rng.uniform(-0.2, 0.2)
            x2, y2 = x + math.cos(ang) * ln / steps, y - math.sin(ang) * ln / steps
            line(m, x, y, x2, y2, max(1, round(th * (1 - 0.4 * i / steps))))
            x, y = x2, y2
            if dp > 0 and steps // 3 <= i < steps - 1 and rng.random() < 0.32:
                kids.append((x, y, ang + rng.choice((-1, 1)) * rng.uniform(0.5, 1.1), ln * rng.uniform(0.35, 0.6), max(1, th * 0.4)))
        if moss is not None and dp < depth - 1 and rng.random() < 0.5:
            for k in range(int(rng.integers(3, 4 + int(ln * 0.5)))):
                if k % 3 != 2: moss[min(AH - 1, int(y) + k), int(np.clip(x, 0, AW - 1))] = 1
        if dp > 0 and ln >= 4:
            for _ in range(int(rng.integers(2, 4))):
                kids.append((x, y, ang + rng.uniform(-0.8, 0.8) + (math.pi / 2 - ang) * 0.12, ln * rng.uniform(0.55, 0.8), max(1, th * 0.6)))
        for kd in kids: br(*kd, dp - 1)
    poly(m, [(x - w * 1.4, y), (x + w * 1.4, y), (x + w * 0.5, y - h * 0.1), (x - w * 0.5, y - h * 0.1)])
    br(x, y, math.pi / 2 + lean, h * 0.4, w, depth)

def reeds(m, x, y, n, rng, hmin=5, hmax=16, spread=10, heads=None):
    for _ in range(n):
        rx = x + rng.normal(0, spread); hgt = rng.uniform(hmin, hmax); ln = rng.uniform(-0.25, 0.25)
        line(m, rx, y, rx + ln * hgt, y - hgt)
        if heads is not None and rng.random() < 0.4:
            line(heads, rx + ln * hgt * 0.85, y - hgt * 0.85, rx + ln * hgt, y - hgt - 1, 1)
            heads[int(np.clip(y - hgt, 1, AH - 1)), int(np.clip(rx + ln * hgt + 1, 0, AW - 1))] = 1

def marsh():
    rng = np.random.default_rng(72)
    MS = hexs('#04060a', '#070d14', '#0b1720', '#11252e', '#1a3a40', '#2a5654', '#467872', '#75a49a', '#b4d6cc')
    VI = hexs('#0c0a18', '#161330', '#231e46', '#342c60', '#4a3f80')
    MIST = hx('#6c9c96')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    t = np.clip(YY / HZ, 0, 1)
    art[:] = pick(MS[:7], t ** 1.5 * 0.92)
    # violet cloud bars high up
    n = noise(1, 90, 7) * 0.7 + noise(2, 24, 4) * 0.3
    bar = (n > 0.63) & (YY < HZ - 64)
    art[bar] = pick(VI, t * 1.1 + (n - 0.63) * 1.6)[bar]
    glow(G, CX - 70, HZ - 34, 150, 46, hx('#9ad0c8'), 0.3)
    # the far shore: a low line of dead wood, almost lost in the mist
    far = M(); prof = 6 + noise1(3, 30, 16) + noise1(4, 7, 5)
    far[(YY >= HZ - prof[None, :]) & (YY < HZ)] = 1
    for _ in range(150):
        x = int(rng.integers(0, AW)); hgt = int(rng.integers(8, 34)); far[HZ - int(prof[x]) - hgt:HZ, x] = 1
        if rng.random() < 0.6:
            dx = int(rng.choice((-1, 1))) * int(rng.integers(2, 6)); yb = HZ - int(prof[x]) - int(hgt * rng.uniform(0.4, 0.9))
            line(far, x, yb, x + dx, yb - abs(dx))
    put(art, far, MS[4] * 0.55 + MIST * 0.45)
    mist(art, HZ - 10, 16, MIST, 0.6, 5)
    # dead trees standing in the water, nearer and darker
    midm = M(); moss = M()
    for x in np.arange(30, AW, 74):
        tree(midm, x + rng.uniform(-22, 22), HZ + 1, rng.uniform(75, 130), rng.uniform(3, 5.5), rng, rng.uniform(-0.18, 0.18), 4, moss)
    put(art, moss, MS[3] * 0.7 + MIST * 0.3)
    put(art, midm, MS[1] * 0.8 + MIST * 0.2)
    lit = midm.astype(bool) & ~np.roll(midm.astype(bool), 1, 1)
    put(art, lit & (DITH > 0.25), MS[3] * 0.8 + MIST * 0.2)
    mist(art, HZ - 5, 11, MIST, 0.5, 6)
    # will-o'-wisps over the water
    wisps = []
    for i in range(18):
        x = int(rng.integers(8, AW - 8)); y = int(HZ - rng.integers(6, 64)); c = hx('#59d4ff') if i % 3 else hx('#a98cff')
        wisps.append((x, y, c))
    # the near trees: black, huge, framing the field
    nearm = M(); moss2 = M()
    for (x, hgt, w, ln) in ((34, 250, 11, 0.1), (128, 215, 8, -0.14), (300, 185, 6, 0.08), (476, 200, 6, -0.1), (628, 230, 9, 0.16), (724, 255, 11, -0.08)):
        tree(nearm, x, HZ + 3, hgt, w, rng, ln, 5, moss2)
    put(art, moss2, MS[2])
    put(art, nearm, MS[0])
    nb = nearm.astype(bool)
    put(art, nb & ~np.roll(nb, 1, 1) & (DITH > 0.3), MS[3])
    put(art, nb & ~np.roll(nb, -1, 1) & ~np.roll(nb, -2, 1) & (YY % 5 == 0), MS[2])
    for x, y, c in wisps:
        art[y, x] = hx('#e8fff8'); art[y - 1, x] = c; art[y + 1, x] = c; art[y, x - 1] = c; art[y, x + 1] = c
        lamp(G, x, y, 7, c, 0.42, refl=0.6)
    # reeds along the water's far edge
    rm = M(); hd = M()
    for x in np.arange(0, AW, 23):
        if rng.random() < 0.8: reeds(rm, x + rng.uniform(-8, 8), HZ + 1, int(rng.integers(5, 14)), rng, 5, 17, 7, hd)
    put(art, rm, MS[1]); put(art, hd, MS[3])

    # the water: black and still, a mirror
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    base = pick(MS[:5], 0.5 - s * 0.08)
    art = mirror(art, base, lambda dd: 0.88 - 0.42 * min(1, dd / 110.0), dark=0.66, stretch=1.0, ripple=0.45, seed=4)
    dashes(art, 150, MS[5], 21, HZ + 3, AH - 20, k=0.35, lmin=3, lmax=26)
    dashes(art, 60, MS[0], 22, HZ + 3, AH - 20, k=0.6, lmin=5, lmax=30)
    art[HZ] = art[HZ] * 0.5 + MS[7] * 0.5                       # the bright thread where water meets shore
    mist(art, HZ + 3, 9, MIST, 0.55, 8)
    mist(art, HZ + 46, 14, MIST * 0.6, 0.22, 9, sx=120)
    # reeds and lily leaves near the lens, at the sides only
    fm = M(); fh = M()
    for x, n in ((14, 40), (60, 22), (118, 10), (650, 12), (700, 24), (746, 40)):
        reeds(fm, x, AH - 1, n, rng, 20, 62, 14, fh)
    put(art, fm, MS[0] * 0.6); put(art, fh, MS[2])
    for _ in range(46):
        x = int(rng.integers(0, AW)); y = int(rng.integers(HZ + 14, AH - 12)); w = int(2 + (y - HZ) / 30)
        if abs(x - CX) < 230 and rng.random() < 0.7: continue
        art[y, x:x + w] = MS[4]; art[y + 1, x:x + w + 1] = MS[2]
    finish('marsh', art, G, tex_k=0.2)

# ------------------------------------------------------------------------------------------------
# The Winter Abbey
# ------------------------------------------------------------------------------------------------
def abbey():
    rng = np.random.default_rng(73)
    IC = hexs('#0e1424', '#182238', '#243450', '#35506e', '#507294', '#7a9cba', '#a8c6dc', '#d4e6f2', '#f6fbff')
    ST = hexs('#0c1220', '#141d30', '#1e2a42', '#2b3b58', '#3d5070', '#55698a', '#7488a6', '#98acc4')
    SKY = hexs('#111a30', '#182642', '#223454', '#30476a', '#435c80', '#5c7898', '#7c98b4', '#a2bcd0', '#c4d8e6')
    SNOW = hexs('#8fb0cc', '#c4d8e8', '#e6f1f8', '#ffffff')
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    t = np.clip(YY / HZ, 0, 1)
    n = noise(1, 110, 6) * 0.7 + noise(2, 30, 4) * 0.3
    art[:] = pick(SKY, t ** 1.25 * 0.86 + (n - 0.5) * 0.22)
    glow(G, CX + 118, HZ - 70, 130, 80, hx('#cfe6ff'), 0.2)
    # mountains: faceted snow
    ridge = HZ - 44 - noise1(3, 60, 50) - noise1(4, 14, 18) - noise1(5, 5, 5)
    mt = YY >= ridge[None, :]
    sx = np.clip(XX - ((YY - ridge[None, :]) * 0.7).astype(int), 0, AW - 1)
    slope = np.gradient(cv2.GaussianBlur(ridge[None, :].astype(F32), (0, 0), 2)[0])
    face = slope[sx] + (noise(6, 14, 14) - 0.5) * 0.3
    mcol = np.where((face > 0.05)[..., None], IC[5], np.where((face > -0.25)[..., None], IC[6], IC[7]))
    mcol = mcol * 0.5 + pick(SKY, t * 0.86)[..., :] * 0.5
    art[mt & (YY < HZ)] = mcol[mt & (YY < HZ)]
    mist(art, HZ - 22, 24, hx('#b8cfe0'), 0.6, 7)
    # a line of snowed pines under the mountains
    pm = M(); ps = M()
    x = -4
    while x < AW:
        w = int(rng.integers(3, 6)); hgt = int(rng.integers(10, 24))
        poly(pm, [(x - w, HZ), (x + w, HZ), (x, HZ - hgt)])
        for k in range(2, hgt, 5): line(ps, x - 1, HZ - hgt + k, x - 1 - k // 4, HZ - hgt + k + 1)
        x += int(rng.integers(4, 11))
    put(art, pm, ST[3] * 0.6 + hx('#b8cfe0') * 0.4); put(art, ps & pm, IC[7] * 0.85)
    mist(art, HZ - 6, 10, hx('#c4d8e6'), 0.5, 8)

    # the abbey: a broken nave arcade, a west front with a rose window, the bell tower
    m = M()
    x0, bay, nb = CX - 180, 42, 6
    top = HZ - 118 + (noise1(9, 30, 40) - 20) + noise1(10, 4, 8)          # the broken wall head
    for i in range(nb + 1): rect(m, x0 + i * bay - 5, HZ - 76, x0 + i * bay + 5, HZ)
    wall = (XX >= x0 - 5) & (XX <= x0 + nb * bay + 5) & (YY >= np.maximum(top[None, :], HZ - 168)) & (YY <= HZ - 70)
    fallen = (XX > x0 + 3.1 * bay) & (XX < x0 + 3.9 * bay) | (XX > x0 + 5.15 * bay) & (XX < x0 + 5.9 * bay)
    m[wall & ~fallen] = 1
    op = M()
    for i in range(nb):
        xc = x0 + i * bay + bay // 2
        arch(op, xc, HZ, bay // 2 - 6, 62, 32, power=1.6)                 # the arcade
        arch(op, xc - 7, HZ - 112, 3, 16, 8); arch(op, xc + 7, HZ - 112, 3, 16, 8)   # clerestory lancets
    m[op > 0] = 0
    for i in range(nb + 1):                                                # pier caps
        rect(m, x0 + i * bay - 6, HZ - 79, x0 + i * bay + 6, HZ - 76); rect(m, x0 + i * bay - 7, HZ - 5, x0 + i * bay + 7, HZ)
    # west front (left end): gable, rose window, door
    gx = x0 - 44
    gm = M(); rect(gm, gx - 34, HZ - 118, gx + 34, HZ); poly(gm, [(gx - 34, HZ - 118), (gx + 34, HZ - 118), (gx, HZ - 178)])
    rect(gm, gx - 40, HZ - 150, gx - 33, HZ); rect(gm, gx + 33, HZ - 132, gx + 40, HZ)
    poly(gm, [(gx - 40, HZ - 150), (gx - 33, HZ - 150), (gx - 37, HZ - 170)])
    brk = (XX > gx + 2) & (YY < HZ - 152 + (XX - gx) * 0.55 + noise(11, 5, 5) * 10)      # its right shoulder has fallen
    gm[brk] = 0
    rose = M(); disc(rose, gx, HZ - 108, 19); gm[rose > 0] = 0
    ring = M(); cv2.circle(ring, (gx, HZ - 108), 19, 1, 1); cv2.circle(ring, (gx, HZ - 108), 7, 1, 1)
    for a in range(0, 360, 45):
        if a in (45, 90): continue                                         # spokes lost
        line(ring, gx + 7 * math.cos(math.radians(a)), HZ - 108 - 7 * math.sin(math.radians(a)), gx + 19 * math.cos(math.radians(a)), HZ - 108 - 19 * math.sin(math.radians(a)))
    gm[(ring > 0) & ~brk] = 1
    dm = M(); arch(dm, gx, HZ, 10, 28, 18); gm[dm > 0] = 0
    arch(dm, gx - 22, HZ - 40, 3, 20, 9); arch(dm, gx + 22, HZ - 40, 3, 20, 9); gm[dm > 0] = 0
    m[gm > 0] = 1
    # the bell tower (right of the middle)
    tx, tw, ev = CX + 118, 23, 76
    tm = M(); rect(tm, tx - tw, ev, tx + tw, HZ)
    for (yy_, e) in ((HZ - 40, 6), (HZ - 16, 10)):                         # stepped buttresses
        rect(tm, tx - tw - e, yy_, tx - tw, HZ); rect(tm, tx + tw, yy_, tx + tw + e, HZ)
    poly(tm, [(tx - tw - 2, ev), (tx + tw + 2, ev), (tx + 4, 12), (tx + 1, 20), (tx - 3, 7), (tx - 5, 18)])   # the spire, its tip broken
    for sxp in (-tw, tw):
        poly(tm, [(tx + sxp - 4, ev), (tx + sxp + 4, ev), (tx + sxp, ev - 24)])
    bel = M()
    for sxp in (-11, 11): arch(bel, tx + sxp, ev + 48, 7, 22, 12)
    arch(bel, tx, HZ - 24, 4, 16, 9); arch(bel, tx, HZ, 8, 16, 10)
    tm[bel > 0] = 0
    m[tm > 0] = 1
    mb = m.astype(bool)
    solid(art, mb, ST, 3, 12, brick=(7, 4), var=0.7, haze=hx('#9ab4cc'), hk=0.16)
    # courses and shade: the faces turned from the light are darker
    for yy_ in (ev + 7, ev + 53, HZ - 18): art[yy_, tx - tw:tx + tw + 1][mb[yy_, tx - tw:tx + tw + 1]] = ST[6]
    shade = mb & (XX > tx + 6) & (XX <= tx + tw + 12); art[shade] *= 0.8
    art[mb & (YY > HZ - 77) & (YY < HZ - 74)] = ST[5]
    inner = mb & np.roll(op.astype(bool) | bel.astype(bool), 2, 1) ; art[inner] = ST[1]        # the depth of each opening
    # the bell, and glass still hanging in a few windows
    bx_, yb = tx - 11, ev + 38
    bm = M(); poly(bm, [(bx_ - 3, yb), (bx_ + 3, yb), (bx_ + 4, yb - 4), (bx_ + 2, yb - 11), (bx_ - 2, yb - 11), (bx_ - 4, yb - 4)])
    art[yb - 22:yb - 11, bx_] = ST[1]
    put(art, bm, hx('#a07828')); art[yb - 10:yb - 3, bx_ - 2] = hx('#ffd27a'); art[yb, bx_ - 4:bx_ + 5] = hx('#5a4010')
    art[yb + 1:yb + 3, bx_] = hx('#5a4010')
    GL = hexs('#6a46c8', '#3fd2f2', '#c32f63', '#453d6e', '#a98cff')
    for i in (0, 2, 4):
        xc = x0 + i * bay + bay // 2
        for sxp in (-7, 7):
            g = M(); arch(g, xc + sxp, HZ - 112, 3, 16, 8)
            gb = g.astype(bool) & ~fallen & (YY > top[None, :] + 4) & (hash2(XX // 2, YY // 3, i) > 0.45)
            art[gb] = GL[(hash2(XX // 2, YY // 3, i + 9)[gb] * 5).astype(int)] * 0.75
    g = M(); disc(g, gx, HZ - 108, 6)
    gb = g.astype(bool) & (hash2(XX // 2, YY // 2, 4) > 0.3); art[gb] = GL[(hash2(XX // 2, YY // 2, 14)[gb] * 5).astype(int)] * 0.8
    # snow on every ledge, and drifts against the walls
    cap = mb & ~np.roll(mb, 1, 0)
    art[cap] = SNOW[2]
    cap2 = np.roll(cap, 1, 0) & mb & (hash2(XX // 2, 0, 5) > 0.35); art[cap2] = SNOW[1]
    cap3 = np.roll(cap2, 1, 0) & mb & (hash2(XX, 0, 6) > 0.7); art[cap3] = SNOW[0]
    dr = M()
    for _ in range(46):
        x = int(rng.integers(-20, AW + 20)); r = int(rng.integers(12, 34)); cv2.ellipse(dr, (x, HZ + 1), (r, int(r * rng.uniform(0.22, 0.4))), 0, 0, 360, 1, -1)
    drb = dr.astype(bool) & (YY < HZ)
    art[drb] = SNOW[1]; art[drb & ~np.roll(drb, 1, 0)] = SNOW[3]
    art[drb & (noise(13, 12, 4) > 0.62)] = SNOW[0]
    # near: snowed column stumps at the sides
    cm = M()
    for (x, w, hgt) in ((26, 9, 92), (84, 8, 52), (160, 6, 30), (604, 6, 26), (668, 8, 60), (730, 9, 104)):
        rect(cm, x - w, HZ + 6 - hgt, x + w, HZ + 6); rect(cm, x - w - 2, HZ + 1, x + w + 2, HZ + 6); rect(cm, x - w - 1, HZ + 6 - hgt, x + w + 1, HZ + 9 - hgt)
        cm[(YY < HZ + 6 - hgt + (hash2(XX // 3, 0, x) * 8)) & (XX >= x - w - 1) & (XX <= x + w + 1)] = 0
    cb = cm.astype(bool)
    solid(art, cb, ST, 3, 15, brick=(18, 5), var=0.5)
    art[cb & ((XX % 5) == 2) & (YY < HZ)] *= 0.8                                           # fluting
    cc = cb & ~np.roll(cb, 1, 0); art[cc] = SNOW[3]; art[np.roll(cc, 1, 0) & cb] = SNOW[1]

    # the floor: ice
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    base = pick(IC[:6], 0.62 - s * 0.36 + (noise(16, 60, 5) - 0.5) * 0.12)
    art = mirror(art, base, lambda dd: 0.42 - 0.2 * min(1, dd / 100.0), dark=0.6, stretch=0.85, ripple=0.3, seed=6)
    cr, cid = crack_mask(70, 4, 1.0, part=0.55)
    art[cr] = art[cr] * 0.45 + IC[6] * 0.55
    dashes(art, 110, IC[6], 31, HZ + 3, AH - 20, k=0.3, lmin=3, lmax=20)
    sn = (noise(17, 34, 5) > 0.66) & (YY >= HZ) & (YY < HZ + 26) & (np.abs(XX - CX) > 60)     # blown snow on the ice
    art[sn] = SNOW[1] * 0.8; art[sn & ~np.roll(sn, 1, 0)] = SNOW[2] * 0.9
    # falling snow
    k = 620
    xs, ys = rng.uniform(0, AW, k), rng.uniform(0, AH, k) ** 1.0
    keep = (ys < HZ + 6) | (rng.random(k) < 0.22)
    for x, y, b in zip(xs[keep], ys[keep], rng.uniform(0.55, 1, k)[keep]):
        x, y = int(x), int(y); art[y, x] = art[y, x] * (1 - b) + SNOW[3] * b
        if b > 0.92 and y + 1 < AH and x + 1 < AW: art[y + 1, x] = SNOW[2]; art[y, x + 1] = SNOW[2]
    finish('abbey', art, G, tex_k=0.4, bottom=0.62)

# ------------------------------------------------------------------------------------------------
# Port Vesper: a drowned harbour at dusk
# ------------------------------------------------------------------------------------------------
def vesper():
    rng = np.random.default_rng(74)
    DUSK = hexs('#0d0d22', '#141338', '#201a4a', '#35235c', '#552c68', '#80386a', '#b04a62', '#d86a58', '#f09a58', '#ffc878')
    SEA = hexs('#060a14', '#0a1422', '#102232', '#183446', '#224e5c', '#35787e', '#5ab0b0')
    WD = hexs('#07080e', '#0d0f18', '#151824', '#1e2330', '#2a303e', '#3a4250', '#505a68')
    GOLD = hexs('#c3742a', '#f0a030', '#ffd27a', '#fff2c0')
    HAZE = hx('#7a3a6a')
    SH = HZ - 30                                                # the sea's horizon
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    t = np.clip(YY / SH, 0, 1)
    sun = np.exp(-((XX - (CX - 150)) / 260.0) ** 2)
    art[:] = pick(DUSK, t ** 1.9 * (0.72 + 0.28 * sun))
    n = noise(1, 80, 5) * 0.7 + noise(2, 20, 3) * 0.3
    cl = (n > 0.6) & (YY > 14) & (YY < SH - 8)
    art[cl] = pick(DUSK[:5], t * 0.55 + 0.05)[cl]
    u = cl & ~np.roll(cl, -1, 0); art[u] = pick(DUSK, t * 1.0 * (0.75 + 0.25 * sun))[u]
    glow(G, CX - 150, SH - 4, 190, 26, hx('#f08a4a'), 0.22)
    # the sea out to the horizon
    sea = (YY >= SH) & (YY < HZ)
    art[sea] = pick(SEA[:5], 0.75 - (YY - SH) / 60.0 + (noise(3, 40, 2) - 0.5) * 0.3)[sea]
    art[SH] = pick(DUSK, 0.6 + 0.35 * sun)[SH]
    for _ in range(260):
        y = int(rng.integers(SH + 1, HZ - 1)); x = int(rng.integers(0, AW)); ln = int(rng.integers(2, 9))
        w = math.exp(-((x - (CX - 150)) / 120.0) ** 2)
        c = DUSK[int(rng.integers(6, 10))] if rng.random() < w else (SEA[6] if rng.random() < 0.25 else SEA[4])
        art[y, x:x + ln] = c
    # the headland and its lighthouse
    hd = M(); prof = np.clip((XX[0] - (CX + 96)) / 4.0, 0, 34) + noise1(5, 18, 14) * (XX[0] > CX + 96)
    hd[(YY >= SH + 6 - prof[None, :]) & (YY < SH + 10) & (XX > CX + 92)] = 1
    solid(art, hd, hexs('#141230', '#1c1840', '#28204e', '#382a5e'), 1, 3, brick=(9, 4), haze=HAZE, hk=0.25)
    lx, lb, lt = CX + 150, SH - 6, 52
    lm = M(); poly(lm, [(lx - 9, lb), (lx + 9, lb), (lx + 5, lt + 14), (lx - 5, lt + 14)])
    rect(lm, lx - 8, lt + 11, lx + 8, lt + 13); rect(lm, lx - 4, lt, lx + 4, lt + 10)
    poly(lm, [(lx - 6, lt), (lx + 6, lt), (lx, lt - 8)]); rect(lm, lx, lt - 13, lx, lt - 8)
    lmb = lm.astype(bool)
    LH = hexs('#1a1838', '#2a2450', '#453d6e', '#6e6690', '#a39cbc', '#d8d2e8')
    band = ((YY - lt) // 16) % 2 == 0
    art[lmb] = np.where(band[..., None], LH[3], hx('#6e1f3a'))[lmb]
    art[lmb & (XX < lx - 2)] *= 1.25; art[lmb & (XX > lx + 3)] *= 0.62
    art[lmb & (YY <= lt + 13) & (YY >= lt + 11)] = LH[1]; art[lmb & (YY < lt)] = LH[1]
    art[lt + 2:lt + 10, lx - 3:lx + 4] = GOLD[2]; art[lt + 4:lt + 8, lx - 1:lx + 2] = GOLD[3]
    art[lt + 2:lt + 10, lx - 4] = LH[0]; art[lt + 2:lt + 10, lx + 4] = LH[0]
    for wy in range(lt + 30, lb - 8, 22): art[wy:wy + 3, lx - 1:lx + 1] = GOLD[1]
    # its beams: hard wedges, thinning with distance
    for sgn, ln in ((-1, 250), (1, 200)):
        dx = (XX - lx) * sgn; yc = lt + 6 - dx * 0.03; half = 1.5 + dx * 0.05
        wed = (dx > 6) & (dx < ln) & (np.abs(YY - yc) < half) & ~lmb
        a = np.floor(np.clip(1 - dx / ln, 0, 1) ** 1.3 * 7) / 7 * 0.3
        art[wed] = art[wed] * (1 - a[wed])[:, None] + hx('#ffe8a8') * a[wed][:, None]
        core = wed & (np.abs(YY - yc) < half * 0.35); art[core] = art[core] * (1 - a[core] * 0.5)[:, None] + hx('#fff2c0') * (a[core] * 0.5)[:, None]
    lamp(G, lx, lt + 6, 20, hx('#ffc060'), 0.6, refl=0.35)
    mist(art, SH + 2, 9, HAZE, 0.42, 6)

    # the old town on its stilts (left), two rows of houses
    lamps = []
    for row, (hk, base_y, col) in enumerate(((0.35, HZ - 16, 2), (0.08, HZ - 9, 1))):
        tm = M(); wins = []
        x = -8
        lim = CX - 150 - row * 26
        while x < lim:
            w = int(rng.integers(18, 34)); hgt = int(rng.integers(30, 66)) + (22 if row == 0 else 0) - int(max(0, x - (lim - 120)) * 0.22)
            hgt = max(14, hgt); top = base_y - hgt
            rect(tm, x, top, x + w, base_y)
            poly(tm, [(x - 2, top), (x + w + 2, top), (x + w // 2, top - int(w * rng.uniform(0.35, 0.6)))])
            if rng.random() < 0.5: rect(tm, x + 3, top - 12, x + 5, top)                        # chimney
            if rng.random() < 0.35: rect(tm, x + w, top + 10, x + w + 5, top + 12)              # jetty beam
            for sx_ in range(x + 2, x + w, 7): rect(tm, sx_, base_y, sx_, HZ)                   # stilts
            line(tm, x + 2, base_y + 1, x + w - 2, HZ - 1); rect(tm, x, base_y, x + w, base_y + 1)
            for wy in range(top + 5, base_y - 6, 10):
                for wx in range(x + 4, x + w - 4, 8):
                    if rng.random() < 0.55: wins.append((wx, wy, rng.random()))
            x += w + int(rng.integers(-3, 4))
        solid(art, tm, WD, col + 1, 20 + row, brick=(3, 4), var=0.8, haze=HAZE, hk=hk)
        for wx, wy, r in wins:
            if wx < 1 or wx >= AW - 2: continue
            c = GOLD[1] if r < 0.6 else (GOLD[2] if r < 0.85 else hx('#59d4ff'))
            if r > 0.3:
                art[wy:wy + 3, wx:wx + 2] = c * (0.6 if row == 0 else 1.0)
                if row == 1 and r > 0.5: lamps.append((wx + 1, wy + 1, c))
            else: art[wy:wy + 3, wx:wx + 2] = WD[0]
    # a few roofs and masts across the water on the right, far and small
    fm = M()
    for x in range(CX + 210, AW + 10, 17):
        hgt = int(rng.integers(8, 22)); rect(fm, x, HZ - 18 - hgt, x + 12, HZ - 12); poly(fm, [(x - 1, HZ - 18 - hgt), (x + 13, HZ - 18 - hgt), (x + 6, HZ - 25 - hgt)])
        for sx_ in range(x + 1, x + 12, 5): rect(fm, sx_, HZ - 12, sx_, HZ)
    solid(art, fm, WD, 2, 30, brick=(3, 4), haze=HAZE, hk=0.3)
    for x in range(CX + 212, AW, 17):
        if rng.random() < 0.7: art[HZ - 24:HZ - 21, x + 3:x + 5] = GOLD[1] * 0.8; lamps.append((x + 4, HZ - 23, GOLD[1]))

    # the wreck: a hull down by the stern, three masts and what is left of the rigging
    wm = M(); rig = M(); sail = M()
    hx0, hx1 = CX - 96, CX + 58
    poly(wm, [(hx0, HZ - 14), (hx0 + 14, HZ - 30), (hx0 + 40, HZ - 26), (hx1 - 26, HZ - 34), (hx1, HZ - 50), (hx1 + 30, HZ - 58), (hx1 + 12, HZ - 30), (hx1 - 4, HZ - 4), (hx0 + 20, HZ - 2)])
    line(wm, hx1 + 20, HZ - 54, hx1 + 66, HZ - 78, 2)                                            # bowsprit
    masts = []
    for (bx, by, hgt, ln) in ((hx0 + 34, HZ - 26, 118, 0.10), (CX - 16, HZ - 32, 150, 0.085), (hx1 - 8, HZ - 44, 112, 0.07)):
        txp, typ = bx + math.sin(ln) * hgt, by - math.cos(ln) * hgt
        line(wm, bx, by, txp, typ, 2); line(wm, bx + 1, by, bx + 1 + math.sin(ln) * hgt * 0.5, by - math.cos(ln) * hgt * 0.5, 2)
        masts.append((bx, by, txp, typ, ln, hgt))
        for f, yl in ((0.48, 30), (0.74, 22), (0.92, 12)):                                       # yards
            if rng.random() < 0.15: continue
            mx_, my_ = bx + math.sin(ln) * hgt * f, by - math.cos(ln) * hgt * f
            ax, ay = math.cos(ln) * yl, math.sin(ln) * yl
            brokeL = rng.uniform(0.5, 1); brokeR = rng.uniform(0.6, 1)
            line(wm, mx_ - ax * brokeL, my_ - ay * brokeL, mx_ + ax * brokeR, my_ + ay * brokeR)
            # rags of sail hanging from the yard
            for _ in range(int(rng.integers(1, 4))):
                u0 = rng.uniform(-brokeL, brokeR - 0.25); u1 = min(brokeR, u0 + rng.uniform(0.2, 0.5)); dl = rng.uniform(8, 22)
                p0 = (mx_ + ax * u0, my_ + ay * u0 + 1); p1 = (mx_ + ax * u1, my_ + ay * u1 + 1)
                poly(sail, [p0, p1, (p1[0] - 1, p1[1] + dl * rng.uniform(0.4, 1)), ((p0[0] + p1[0]) / 2, p0[1] + dl * 0.6), (p0[0] + 2, p0[1] + dl)])
        rect(wm, mx_ - 3, my_ + 4, mx_ + 3, my_ + 6)                                             # the top
        # shrouds with ratlines
        for side in (-1, 1):
            fx_, fy_ = bx + side * 17, by + 3
            sx_, sy_ = bx + math.sin(ln) * hgt * 0.74, by - math.cos(ln) * hgt * 0.74
            line(rig, fx_, fy_, sx_, sy_); line(rig, bx + side * 10, by + 3, sx_, sy_)
            for k in np.arange(0.12, 0.9, 0.09):
                xa, ya = fx_ + (sx_ - fx_) * k, fy_ + (sy_ - fy_) * k; xb = bx + side * 10 + (sx_ - bx - side * 10) * k
                line(rig, xa, ya, xb, ya)
    for a, b in ((0, 1), (1, 2)):                                                                # stays, mast to mast
        line(rig, masts[a][2], masts[a][3], masts[b][0], masts[b][1] - masts[b][5] * 0.3)
        line(rig, masts[a][2], masts[a][3], masts[b][2], masts[b][3])
    line(rig, masts[2][2], masts[2][3], hx1 + 66, HZ - 78); line(rig, masts[2][0] + 4, masts[2][1] - 60, hx1 + 50, HZ - 70)
    line(rig, masts[0][2], masts[0][3], hx0 + 2, HZ - 16)
    put(art, rig, WD[1] * 0.75 + HAZE * 0.25)
    sb = sail.astype(bool)
    SAIL = hexs('#2a2448', '#3e3766', '#5a5390', '#857ab0')
    art[sb] = pick(SAIL, 0.35 + 0.4 * (np.sin(XX * 0.9 + YY * 0.3) > 0) * 1.0 - 0.0, 0.6)[sb]
    art[sb & ~np.roll(sb, -1, 0)] = SAIL[0]
    solid(art, wm, WD, 1, 40, brick=(8, 2), var=0.7)
    wb_ = wm.astype(bool)
    art[wb_ & ~np.roll(wb_, 1, 0) & (YY > HZ - 62)] = hx('#b04a62') * 0.7                        # the dusk on the rail
    for px_ in range(hx0 + 22, hx1 - 6, 9):
        if rng.random() < 0.6 and wb_[HZ - 18, px_]: art[HZ - 20:HZ - 17, px_:px_ + 2] = WD[0]   # gunports
    # two lone masts out of the water, leaning the other way
    om = M()
    for (bx, hgt, ln) in ((CX + 100, 84, -0.2), (CX + 246, 96, -0.13), (CX - 300, 70, 0.16)):
        txp, typ = bx + math.sin(ln) * hgt, HZ - 6 - math.cos(ln) * hgt
        line(om, bx, HZ - 2, txp, typ, 2)
        for f, yl in ((0.55, 16), (0.85, 9)):
            mx_, my_ = bx + math.sin(ln) * hgt * f, HZ - 6 - math.cos(ln) * hgt * f
            line(om, mx_ - math.cos(ln) * yl, my_ - math.sin(ln) * yl, mx_ + math.cos(ln) * yl, my_ + math.sin(ln) * yl)
        line(rig := M(), txp, typ, bx + 22, HZ - 2); put(art, rig, WD[2] * 0.7 + HAZE * 0.3)
    solid(art, om, WD, 1, 41, edges=False)
    # strings of lanterns: town to wreck, mast to mast, wreck to the lighthouse side
    def string(xa, ya, xb, yb, sag, k0=0):
        npt = int(abs(xb - xa))
        for i in range(npt + 1):
            f = i / max(1, npt); x = int(xa + (xb - xa) * f); y = int(ya + (yb - ya) * f + sag * 4 * f * (1 - f))
            if 0 <= x < AW and 0 <= y < AH:
                art[y, x] = WD[1]
                if i % 11 == 5:
                    c = hx('#59d4ff') if ((i // 11) + k0) % 3 == 0 else GOLD[2]
                    art[y + 1:y + 3, x] = c; art[y + 2, x - 1:x + 2] = c * 0.8
                    lamps.append((x, y + 2, c))
    string(CX - 178, HZ - 60, masts[0][0] + 6, masts[0][1] - 70, 16)
    string(masts[0][0] + 9, masts[0][1] - 86, masts[1][0] + 9, masts[1][1] - 100, 14, 1)
    string(masts[1][0] + 10, masts[1][1] - 108, masts[2][0] + 6, masts[2][1] - 74, 12, 2)
    string(masts[2][0] + 6, masts[2][1] - 60, CX + 100 - 12, HZ - 66, 12)
    for x, y, c in lamps: lamp(G, x, y, 5, c, 0.3, refl=0.5)
    # the quay's edge: bollards, a sagging rope, two lamp posts
    art[HZ - 2:HZ] = WD[1]; art[HZ - 3] = WD[4]
    q = M()
    for x in range(14, AW, 52):
        rect(q, x, HZ - 10, x + 3, HZ); rect(q, x - 1, HZ - 11, x + 4, HZ - 9)
        for i in range(52):
            f = i / 52.0; y = int(HZ - 8 + 5 * 4 * f * (1 - f)); q[y, min(AW - 1, x + 3 + i)] = 1
    solid(art, q, WD, 2, 44, edges=False); qb = q.astype(bool); art[qb & ~np.roll(qb, 1, 0)] = WD[5]
    for x in (CX - 262, CX + 214):
        p = M(); rect(p, x, HZ - 62, x + 1, HZ); rect(p, x - 2, HZ - 4, x + 3, HZ); line(p, x, HZ - 62, x + 8, HZ - 66); rect(p, x + 8, HZ - 66, x + 8, HZ - 62)
        solid(art, p, WD, 1, 45, edges=False)
        art[HZ - 62:HZ - 56, x + 6:x + 11] = GOLD[2]; art[HZ - 60:HZ - 58, x + 7:x + 10] = GOLD[3]; art[HZ - 63, x + 5:x + 12] = WD[0]; art[HZ - 56, x + 6:x + 11] = WD[0]
        lamp(G, x + 8, HZ - 59, 22, hx('#f0a030'), 0.5, refl=0.6)

    # the floor: wet planks
    s = np.clip((YY - HZ) / float(AH - HZ), 0, 1)
    zl, xl, tile = grid_lines(70, 9, seed=6)
    base = pick(WD, 0.5 - s * 0.18 + (tile - 0.5) * 0.14 * (s > 0.2))
    base[zl] = WD[0]; base[xl & (s > 0.25)] = WD[0]
    hl = np.roll(zl, 1, 0) & ~zl; base[hl] = base[hl] * 0.65 + WD[5] * 0.35
    base += (hx('#3a1a3a') * 0.5)[None, None, :] * np.exp(-(YY - HZ) / 26.0)[..., None] * (YY >= HZ)[..., None]
    art = mirror(art, base, lambda dd: 0.5 - 0.22 * min(1, dd / 90.0), dark=0.72, stretch=0.8, ripple=0.35, seed=7)
    dashes(art, 90, SEA[5], 41, HZ + 3, AH - 24, k=0.4, lmin=2, lmax=12)
    dashes(art, 40, hx('#d86a58'), 42, HZ + 2, HZ + 60, k=0.3, lmin=2, lmax=10)
    cy = rng.integers(HZ + 6, AH - 30, 26); cxs = rng.integers(0, AW, 26)
    for x, y in zip(cxs, cy): art[y, x] = hx('#59d4ff')
    finish('vesper', art, G, tex_k=0.4)

# ------------------------------------------------------------------------------------------------
# The Starless Steppe
# ------------------------------------------------------------------------------------------------
def banner(cloth, fold, x, y, ln, hh, rng, way=1, kind=None):
    """A torn war banner streaming from the top of its pole: a pennon, a swallowtail or a ragged flag.
    fold marks its lit folds."""
    kind = int(rng.integers(0, 3)) if kind is None else kind
    ph = rng.uniform(0, 6); wav = rng.uniform(0.2, 0.3)
    ragged = 0.62 + 0.38 * np.random.default_rng(int(rng.integers(1 << 30))).random(int(hh) + 2)
    ragged[::max(2, int(hh) // 4)] = 1.0                           # a few threads keep their length
    for i in range(int(ln)):
        f = i / float(ln)
        yt = y + math.sin(i * wav + ph) * (0.6 + f * 2.2) + f * f * hh * 0.5
        h_i = hh * (1 - 0.72 * f) if kind == 0 else hh * (1 - 0.12 * f)
        xx_ = int(x + way * i)
        if not 0 <= xx_ < AW: continue
        for j in range(int(max(1, h_i))):
            v = j / max(1.0, h_i)
            if kind == 1 and f > 0.6 and abs(v - 0.5) < (f - 0.6) / 0.4 * 0.42: continue      # the swallowtail's notch
            if kind == 2 and f > ragged[j]: continue
            yy_ = int(yt + j + (hh - h_i) * 0.5 * (kind == 0))
            if 0 <= yy_ < AH:
                cloth[yy_, xx_] = 1
                if math.sin(i * wav + ph + 1.0) > 0.25: fold[yy_, xx_] = 1
    for _ in range(int(ln * hh / 110)):                              # holes
        hx_, hy_ = int(x + way * rng.uniform(4, ln * 0.8)), int(y + rng.uniform(3, hh * 0.8))
        if 0 <= hx_ < AW - 3 and 0 <= hy_ < AH - 3: cloth[hy_:hy_ + int(rng.integers(1, 3)), hx_:hx_ + int(rng.integers(1, 3))] = 0

def spear(m, x, y, hgt, ln, tip=True):
    tx_, ty_ = x + math.sin(ln) * hgt, y - math.cos(ln) * hgt
    line(m, x, y, tx_, ty_)
    if tip:
        ux, uy = math.sin(ln), -math.cos(ln)
        poly(m, [(tx_ - uy * 1.6, ty_ + ux * 1.6), (tx_ + uy * 1.6, ty_ - ux * 1.6), (tx_ + ux * 6, ty_ + uy * 6)])
    return tx_, ty_

def steppe():
    rng = np.random.default_rng(75)
    SKY = hexs('#030305', '#040306', '#060409', '#09050c', '#0e0710', '#150914', '#200b18', '#300d1c')
    EA = hexs('#08070b', '#0f0c12', '#17131a', '#211a22', '#2e2329', '#3d2e32', '#4f3c3c', '#665048')
    CR = hexs('#1c0610', '#3a0a1c', '#5e0f2a', '#8e1a45', '#c32f63')
    GD = hexs('#2a1c0c', '#4a3414', '#7a5a1e', '#b08a30')
    VIO = hexs('#120e22', '#1e1836', '#2e2450', '#45387a')
    DUST = hx('#4a3038')
    FH = HZ - 12                                                 # the true horizon, far beyond the field
    art = np.zeros((AH, AW, 3), F32); G = np.zeros_like(art)
    t = np.clip(YY / FH, 0, 1)
    mid = np.exp(-((XX - (CX + 40)) / 300.0) ** 2)
    art[:] = pick(SKY, t ** 2.3 * (0.6 + 0.4 * mid))
    # the one line of light: crimson, then gold where it is strongest
    band = (YY >= FH - 5) & (YY < FH)
    art[band] = pick(hexs('#200b18', '#3a0a1c', '#5e0f2a', '#8e1a45'), (1 - (FH - 1 - YY) / 5.0) * (0.25 + 0.75 * mid) + 0.05)[band]
    art[FH - 1] = pick(hexs('#3a0a1c', '#8e1a45', '#c32f63', '#f0703a', '#ffb040', '#ffe08a'), mid ** 1.4 * 1.05 - 0.05)[FH - 1]
    art[FH - 2] = pick(hexs('#200b18', '#5e0f2a', '#8e1a45', '#c32f63', '#e8504a'), mid ** 2 - 0.02)[FH - 2]
    glow(G, CX + 40, FH - 2, 300, 9, hx('#c32f63'), 0.3); glow(G, CX + 40, FH - 1, 150, 4, hx('#f0a030'), 0.3)
    # the far plain, and low tablelands breaking the line
    art[FH:] = EA[1]
    ms = M()
    for (x, w, hgt) in ((40, 90, 5), (210, 60, 3), (300, 34, 7), (520, 120, 4), (590, 40, 9), (700, 80, 5)):
        poly(ms, [(x, FH), (x + w, FH), (x + w - 5, FH - hgt), (x + 6, FH - hgt)])
    put(art, ms, SKY[1])
    # what an army left standing, small on the horizon
    fs = M(); fc = M(); ff = M()
    for _ in range(170):
        x = rng.integers(0, AW); y = int(rng.integers(FH, HZ)); k = (y - FH + 3) / 14.0
        line(fs, x, y, x + rng.uniform(-3, 3) * k, y - rng.uniform(4, 16) * k)
    for _ in range(26):
        x = int(rng.integers(0, AW)); y = int(rng.integers(FH + 1, HZ)); k = (y - FH + 4) / 14.0; hgt = int(rng.uniform(14, 26) * k)
        line(fs, x, y, x, y - hgt); banner(fc, ff, x + 1, y - hgt, int(8 * k) + 3, int(6 * k) + 2, rng)
    put(art, fs, SKY[0]); put(art, fc, CR[1]); put(art, ff & fc, CR[2])
    # dust lying low
    mist(art, HZ - 8, 13, DUST, 0.5, 4, sx=110)
    dashes(art, 140, DUST, 5, FH - 30, HZ + 4, k=0.4, lmin=8, lmax=40)

    # the ground: dry, cracked earth
    d, Z, X = persp(FH)
    s = np.clip((YY - FH) / float(AH - FH), 0, 1)
    ground = pick(EA, 0.64 - 0.42 * np.abs(s - 0.42) + (noise(6, 50, 6) - 0.5) * 0.18 + (noise(7, 9, 2) - 0.5) * 0.08)
    cr, cid = crack_mask(44, 3, 1.1, hz=FH)
    ground = ground * (0.9 + 0.22 * (cid > 0.6) - 0.1 * (cid < 0.2))[..., None]
    cr2, _ = crack_mask(150, 9, 1.6, hz=FH)
    ground[cr] = EA[0]; ground[cr2] = SKY[0]
    hl = np.roll(cr | cr2, 1, 0) & ~(cr | cr2) & (YY > FH + 20); ground[hl] = ground[hl] * 0.55 + EA[6] * 0.45
    peb = (hash2(XX, YY, 3) > 0.992) & (YY > FH + 14); ground[peb] = EA[6]; ground[np.roll(peb, 1, 0)] = EA[0]
    fl = YY >= HZ - 4
    art[fl] = (art * 0.25 + ground * 0.75)[fl] if False else ground[fl]
    far = (YY >= FH) & (YY < HZ - 4)
    art[far] = art[far] * 0.55 + ground[far] * 0.45
    art += (hx('#5e0f2a') * 0.45)[None, None, :] * (np.exp(-np.clip(YY - FH, 0, None) / 22.0) * (YY >= FH) * (0.4 + 0.6 * mid))[..., None]

    # the standing banners and spears of the field
    def stand(x, y, hgt, ln, hh, cols, dark, pole=1, way=1, kind=None):
        pm_ = M(); cl = M(); fo = M()
        tx_, ty_ = x + math.sin(0.03 * way) * hgt, y - hgt
        line(pm_, x, y, tx_, ty_, pole)
        if pole > 1: rect(pm_, tx_ - 1, ty_ - 3, tx_ + 1, ty_)
        poly(pm_, [(tx_ - 1, ty_), (tx_ + 2, ty_), (tx_ + 0.5, ty_ - 7)])
        banner(cl, fo, int(tx_) + (pole if way > 0 else -1), int(ty_) + 3, ln, hh, rng, way, kind)
        clb = cl.astype(bool); fob = fo.astype(bool) & clb
        art[clb] = cols[0] * dark; art[fob] = cols[1] * dark
        art[clb & ~np.roll(clb, -1, 0)] = cols[2] * dark                        # the under edge catches the horizon's light
        stripe = clb & (np.roll(clb, 3, 0) & ~np.roll(clb, 4, 0) | np.roll(clb, 4, 0) & ~np.roll(clb, 5, 0))
        if hh > 16: art[stripe] = cols[3] * dark
        put(art, pm_, EA[0] if dark < 0.8 else EA[1])
        pb = pm_.astype(bool); art[pb & ~np.roll(pb, -1, 1) & (YY > y - 40)] = CR[2] * 0.8
    sp = M()
    for _ in range(70):
        x = rng.uniform(0, AW); y = HZ - rng.uniform(-4, 4); spear(sp, x, y, rng.uniform(16, 40), rng.uniform(-0.35, 0.35), rng.random() < 0.7)
    put(art, sp, EA[0] * 0.5 + SKY[2] * 0.5)
    sets = ((CR[1], CR[2], CR[3], CR[4]), (GD[0], GD[1], GD[2], GD[3]), (VIO[0], VIO[1], VIO[2], VIO[3]), (EA[2], EA[3], EA[5], EA[4]))
    for x in np.arange(24, AW, 62):
        xx_ = x + rng.uniform(-20, 20)
        stand(xx_, HZ + rng.uniform(-2, 5), rng.uniform(52, 108), rng.uniform(24, 44), rng.uniform(12, 22), sets[int(rng.choice((0, 0, 1, 2, 3, 3)))], 1.0, 1, 1 if rng.random() < 0.85 else -1)
    sp2 = M(); tips = []
    for cx_ in np.arange(10, AW, 47):
        for _ in range(int(rng.integers(2, 6))):
            x = cx_ + rng.normal(0, 12); y = HZ + rng.uniform(2, 10)
            tips.append(spear(sp2, x, y, rng.uniform(34, 76), rng.uniform(-0.3, 0.3)))
    put(art, sp2, EA[0])
    s2 = sp2.astype(bool); art[s2 & ~np.roll(s2, -1, 1) & (DITH > 0.7) & (YY < HZ - 20)] = CR[1]
    for tx_, ty_ in tips:
        if rng.random() < 0.35 and 2 < ty_ < AH - 12 and 2 < tx_ < AW - 3:
            art[int(ty_) + 8:int(ty_) + 12, int(tx_) + 1] = CR[3]; art[int(ty_) + 8:int(ty_) + 10, int(tx_) + 2] = CR[2]
    # the great standards near the lens, left and right of the field
    for (x, hgt, ln, hh, st, way, kd) in ((66, 182, 84, 46, 0, 1, 1), (190, 150, 70, 34, 3, 1, 2), (584, 160, 76, 36, 2, 1, 0), (712, 186, 80, 46, 0, -1, 2)):
        stand(x, HZ + 12, hgt, ln, hh, sets[st], 0.85, 3, way, kd)
    # dust over the feet of everything, and motes on the air
    mist(art, HZ + 2, 9, DUST, 0.42, 8, sx=90)
    mist(art, HZ + 40, 16, DUST * 0.7, 0.16, 9, sx=140)
    ys = HZ - rng.uniform(-30, 80, 120); xs = rng.uniform(0, AW, 120)
    for x, y in zip(xs, ys): art[int(y), int(x)] = art[int(y), int(x)] * 0.5 + hx('#8a5a50') * 0.5
    dashes(art, 70, EA[6], 51, HZ + 6, AH - 20, k=0.25, lmin=2, lmax=9)
    finish('steppe', art, G, tex_k=0.22, hz=HZ)

PLATES = {'emberfall': emberfall, 'marsh': marsh, 'abbey': abbey, 'vesper': vesper, 'steppe': steppe}
if __name__ == '__main__':
    for name in (sys.argv[1:] or PLATES):
        PLATES[name]()
