# The forge: characters drawn from scratch as pixel art. A character is a posed skeleton with
# vector parts (splines, limbs, plates); every frame is rasterised fresh at the art's pixel grid
# (no rotated bitmaps), shaded per part with a hue-shifted colour ramp, outlined and rim-lit,
# then scaled up without smoothing. Output: real PNG sprite sheets.
import math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

SS = 4
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def ramp(*hs): return [hexc(h) for h in hs]

class Cv:
    def __init__(s, W, H): s.W, s.H = W, H; s.parts = []; s.glows = []
    def mask(s, polys, circles=()):
        # rasterised 4x supersampled inside the shapes' own bounding box only (the result is the same
        # as drawing on the whole canvas, and many times faster)
        out = np.zeros((s.H, s.W), bool)
        xs, ys = [], []
        for p in polys:
            if len(p) >= 3: xs += [q[0] for q in p]; ys += [q[1] for q in p]
        for (x, y, r) in circles: xs += [x - r, x + r]; ys += [y - r, y + r]
        if not xs: return out
        x0, y0 = max(0, int(math.floor(min(xs))) - 1), max(0, int(math.floor(min(ys))) - 1)
        x1, y1 = min(s.W, int(math.ceil(max(xs))) + 2), min(s.H, int(math.ceil(max(ys))) + 2)
        if x1 <= x0 or y1 <= y0: return out
        w, h = x1 - x0, y1 - y0
        im = Image.new('L', (w * SS, h * SS), 0); d = ImageDraw.Draw(im)
        for p in polys:
            if len(p) >= 3: d.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in p], fill=255)
        for (x, y, r) in circles: d.ellipse([(x - r - x0) * SS, (y - r - y0) * SS, (x + r - x0) * SS, (y + r - y0) * SS], fill=255)
        a = np.asarray(im, dtype=np.float32).reshape(h, SS, w, SS).mean(axis=(1, 3)) / 255
        out[y0:y1, x0:x1] = a >= 0.5
        return out
    def frame(s, ox, gy, k): s.ox, s.gy, s.k = ox, gy, k
    def T(s, p): return (s.ox + s.k * p[0], s.gy + s.k * p[1])
    def um(s, polys=(), circles=()):
        return s.mask([[s.T(p) for p in poly] for poly in polys], [(*s.T((x, y)), r * s.k) for (x, y, r) in circles])
    def fr(s, o, ang=0.0): return (s.T(o), ang)
    def ulimb(s, p0, p1, r0, r1):
        q, c = limb(p0, p1, r0, r1); return s.um(q, c)
    def add(s, mask, rmp, **kw):
        if mask.any(): s.parts.append(dict(mask=mask, ramp=rmp, ps=getattr(s, 'ps', 1.0), **kw))
        return mask

def spline(pts, n=8, closed=True):
    P = [np.array(p, float) for p in pts]; out = []; N = len(P)
    def g(i): return P[i % N] if closed else P[max(0, min(N - 1, i))]
    for i in (range(N) if closed else range(N - 1)):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    if not closed: out.append(tuple(P[-1]))
    return out

def ribbon(cs, ws, n=6):
    """a tapering band along a centre line (hair, tails, straps)"""
    C = spline(cs, n, closed=False); m = len(C)
    W = np.interp(np.linspace(0, len(ws) - 1, m), range(len(ws)), ws)
    L, R = [], []
    for i, (x, y) in enumerate(C):
        x0, y0 = C[max(0, i - 1)]; x1, y1 = C[min(m - 1, i + 1)]
        a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a)
        L.append((x + nx * W[i], y + ny * W[i])); R.append((x - nx * W[i], y - ny * W[i]))
    return L + R[::-1]

def ragged(p0, p1, n, depth, seed, inward):
    """a torn edge from p0 to p1: n teeth cut towards `inward` (a unit vector)"""
    rs = np.random.RandomState(seed); out = [p0]
    for i in range(n):
        a = (i + 0.3 + 0.4 * rs.rand()) / n; b = (i + 0.75 + 0.2 * rs.rand()) / n
        d = depth * (0.35 + 0.65 * rs.rand())
        out.append((p0[0] + (p1[0] - p0[0]) * a + inward[0] * d, p0[1] + (p1[1] - p0[1]) * a + inward[1] * d))
        out.append((p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b))
    out.append(p1); return out

def limb(p0, p1, r0, r1):
    (x0, y0), (x1, y1) = p0, p1; a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a)
    quad = [(x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1), (x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0)]
    return [quad], [(x0, y0, r0), (x1, y1, r1)]

def ik(a, b, l1, l2, bend):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; d = max(1e-6, math.hypot(dx, dy)); d2 = min(d, l1 + l2 - 0.01)
    k = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2); h = math.sqrt(max(0, l1 * l1 - k * k)) * bend
    ux, uy = dx / d, dy / d
    return (ax + ux * k - uy * h, ay + uy * k + ux * h)

def rot(p, a, o=(0, 0)):
    c, s = math.cos(a), math.sin(a); x, y = p[0], p[1]
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47

def vnoise(u, v, seed=0):
    """smooth value noise in [-0.5, 0.5] at lattice spacing 1"""
    iu, iv = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64); fu, fv = u - iu, v - iv
    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535.0
    fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv)
    return (h(iu, iv) * (1 - fu) + h(iu + 1, iv) * fu) * (1 - fv) + (h(iu, iv + 1) * (1 - fu) + h(iu + 1, iv + 1) * fu) * fv - 0.5

def local(p, xx, yy):
    """pixel coordinates in the part's own frame (origin, angle), so textures ride the part"""
    f = p.get('frame')
    if not f: return xx, yy
    (ox, oy), a = f; c, s = math.cos(-a), math.sin(-a)
    return (xx - ox) * c - (yy - oy) * s, (xx - ox) * s + (yy - oy) * c

def shade_part(p, W, H, L):
    """the part's colours, computed inside its bounding box: returns (slice_y, slice_x, colours)"""
    M = p['mask']; rmp = np.array(p['ramp'], np.float32); n = len(rmp)
    ys, xs = np.where(M); pad = 4
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1), max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    sy, sx = slice(y0, y1), slice(x0, x1); m = M[sy, sx]
    ps = p.get('ps', 1.0)                           # pixel scale: >1 when the same part is drawn larger (portraits)
    rnd = p.get('round', 5.0) * ps
    d = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
    h = np.clip(d / rnd, 0, 1); h = (1 - (1 - h) ** 2) * rnd * p.get('bulge', 1.0)
    h = ndi.gaussian_filter(h, p.get('soft', 0.8) * ps)
    gy, gx = np.gradient(h)
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    lum = (-gx * L[0] - gy * L[1] + L[2]) * nz
    lum = 0.5 + (lum - L[2]) * p.get('contrast', 1.0) + p.get('bias', -0.08)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u, v = local(p, xx.astype(np.float32), yy.astype(np.float32))
    u, v = u / ps, v / ps
    for (ang, freq, amp, ph) in p.get('folds', ()):
        lum = lum + amp * np.sin((u * math.cos(ang) + v * math.sin(ang)) * freq + ph + 0.6 * vnoise(u * 0.11, v * 0.11, 5))
    if p.get('grad'):                               # (angle, amount): a slow gradient across the part
        ang, amt = p['grad']; g = xx * math.cos(ang) + yy * math.sin(ang)
        mu = g[m]; lum = lum + amt * ((g - mu.mean()) / (mu.std() + 1e-3))
    nz_amp = p.get('noise', 0.09)
    if nz_amp:
        sc = p.get('nscale', 4.5); sd = p.get('seed', 1)
        lum = lum + nz_amp * (vnoise(u / sc, v / sc, sd) * 1.3 + vnoise(u / (sc * 0.45), v / (sc * 0.45), sd + 7) * 0.7)
    if p.get('tex') is not None: lum = lum + p['tex'](u, v)
    lum = lum + BAYER[(yy % 4), (xx % 4)] * p.get('dither', 0.035)
    idx = np.clip(np.floor(lum * n), 0, n - 1).astype(int)
    col = rmp[idx]
    if p.get('line', True):                         # the part's own dark edge
        edge = m & ~ndi.binary_erosion(np.pad(m, 2), iterations=max(1, int(round(ps * 0.8))))[2:-2, 2:-2]
        lc = np.array(p.get('linec', rmp[0] * 0.82), np.float32)
        col[edge] = lc
    return sy, sx, m, col

def shift(m, dx, dy):
    o = np.zeros_like(m); H, W = m.shape
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    o[yd, xd] = m[ys, xs]; return o

def band(m, dx, dy, w=2):
    """the strip of a part along the edge that faces (dx, dy): hems, cuffs, plate rims"""
    return m & ~shift(m, -dx * w, -dy * w)

def render(cv, L=(0.42, -0.72, 0.55), rimdir=(-0.2, -0.98), rimc=(255, 160, 150), outc=(14, 9, 24), scale=2, rim_thr=0.105):
    W, H = cv.W, cv.H
    ln = math.sqrt(sum(v * v for v in L)); L = tuple(v / ln for v in L)
    rgb = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), bool); emis = np.zeros((H, W), bool)
    for p in cv.parts:
        m = p['mask']
        if p.get('clip') is not None: m = m & p['clip']; p = dict(p, mask=m)
        if not m.any(): continue
        sy, sx, mm, col = shade_part(p, W, H, L)
        if p.get('cast', p.get('line', True)) and not p.get('emissive'):
            # the part's shadow on what lies under it (the light comes from the upper right)
            cx, cy = p.get('castd', (-1, 2))
            cx, cy = int(round(cx * p.get('ps', 1.0))), int(round(cy * p.get('ps', 1.0)))
            sh = (shift(m, cx, cy) | shift(m, cx, cy // 2)) & ~m & A & ~emis
            rgb[sh] = rgb[sh] * np.array([0.68, 0.64, 0.78], np.float32)
        rgb[sy, sx][mm] = col[mm]; A |= m
        if p.get('emissive'): emis |= m
        else: emis &= ~m
    # the outer line: dark, and warm where it faces the rim light (the top edges)
    ps = getattr(cv, 'ps', 1.0); lw = max(1, int(round(ps * 0.8)))
    out = ndi.binary_dilation(A, iterations=lw) & ~A
    soft = ndi.gaussian_filter(A.astype(np.float32), 1.3 * ps); gy, gx = np.gradient(soft); gx, gy = gx * ps, gy * ps
    face = -(gx * rimdir[0] + gy * rimdir[1])
    lit = out & (face > rim_thr)
    # break the rim up a little, so it reads as light catching edges and not as a second outline
    yy, xx = np.mgrid[0:H, 0:W]
    lit &= (vnoise(xx / 9.0, yy / 9.0, 3) > -0.22)
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = rgb; img[..., 3] = A * 255
    img[out] = (*outc, 255)
    img[lit] = (*rimc, 255)
    gc = np.array(getattr(cv, 'glowc', rimc), np.float32)
    near = ndi.binary_dilation(emis, iterations=1) & out
    img[near, :3] = gc * 0.92
    im = Image.fromarray(img.astype(np.uint8), 'RGBA')
    if emis.any():                                  # a soft glow behind the emissive parts
        e = emis.astype(np.float32)
        gl = ndi.gaussian_filter(e, 2.6) * 1.5 + ndi.gaussian_filter(e, 6.5) * 1.3
        gimg = np.zeros((H, W, 4), np.float32); gimg[..., :3] = gc; gimg[..., 3] = np.clip(gl, 0, 1) * getattr(cv, 'glowa', 150)
        gim = Image.fromarray(gimg.astype(np.uint8), 'RGBA'); gim.alpha_composite(im); im = gim
    return im.resize((W * scale, H * scale), Image.NEAREST)

def jag(pts, amp, seed, every=1):
    """push the points of an outline out and in by turns: fur, torn cloth"""
    rs = np.random.RandomState(seed); P = np.array(pts, float); c = P.mean(axis=0); out = []
    for i, p in enumerate(P):
        d = p - c; d = d / (np.linalg.norm(d) + 1e-6)
        k = (amp * (0.4 + 0.6 * rs.rand())) if (i // every) % 2 == 0 else -amp * 0.25 * rs.rand()
        out.append(tuple(p + d * k))
    return out

def sheet(frames):
    w, h = frames[0].size; s = Image.new('RGBA', (w * len(frames), h))
    for i, f in enumerate(frames): s.paste(f, (i * w, 0))
    return s
