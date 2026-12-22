# The atelier: characters built as real 3D figures, posed, lit by Blender, and turned into pixel art.
# geo.py makes shapes (numpy only). Space: x forward (screen right), y away from the viewer, z up;
# one unit is one art pixel for a hero of ordinary size, who stands about 122 units tall.
import math
import numpy as np

V = lambda *a: np.array(a, float)
def norm(v): v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.maximum(n, 1e-9)
def lerp(a, b, t): return a + (b - a) * t
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rx(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def basis(z, x=(1, 0, 0)):
    """a frame (columns x, y, z) whose z runs along the given axis and whose x leans toward the hint"""
    z = norm(z); x = np.asarray(x, float); x = x - z * x.dot(z)
    if np.linalg.norm(x) < 1e-6: x = V(0, 1, 0) - z * z[1]
    x = norm(x); return np.stack([x, np.cross(z, x), z], 1)
def interp(keys, t):
    """keys: rows (t, a, b, ...), smooth between them"""
    k = np.asarray(keys, float); t = np.atleast_1d(t); out = np.zeros((len(t), k.shape[1] - 1))
    for j in range(1, k.shape[1]):
        i = np.clip(np.searchsorted(k[:, 0], t) - 1, 0, len(k) - 2)
        u = np.clip((t - k[i, 0]) / np.maximum(k[i + 1, 0] - k[i, 0], 1e-9), 0, 1)
        m = np.gradient(k[:, j], k[:, 0]); h = k[i + 1, 0] - k[i, 0]
        out[:, j - 1] = (2*u**3-3*u**2+1)*k[i, j] + (u**3-2*u**2+u)*h*m[i] + (-2*u**3+3*u**2)*k[i+1, j] + (u**3-u**2)*h*m[i+1]
    return out
def bez(p, n):
    p = np.asarray(p, float); t = np.linspace(0, 1, n)[:, None]
    while len(p) > 4: p = np.vstack([p[:3], p[3:]]); break
    if len(p) == 2: return p[0] * (1 - t) + p[1] * t
    if len(p) == 3: return p[0]*(1-t)**2 + 2*p[1]*t*(1-t) + p[2]*t*t
    return p[0]*(1-t)**3 + 3*p[1]*t*(1-t)**2 + 3*p[2]*t*t*(1-t) + p[3]*t**3
def hash1(*a):
    x = math.sin(sum((i + 1.37) * 127.1 * v for i, v in enumerate(a))) * 43758.5453; return x - math.floor(x)

class Model:
    """a bag of parts: each has its own number, so the inker can draw a line where two parts meet"""
    def __init__(self): self.parts = []; self.pts = {}
    def add(self, v, f, mat, group=None, shadow=True):
        self.parts.append(dict(v=np.asarray(v, float).reshape(-1, 3), f=f, mat=mat, group=group, shadow=shadow))
    def grid(self, P, mat, wrap=False, caps=False, group=None, shadow=True, keep=None):
        """a sheet or tube from a rows x cols grid; mat may be a function (row, col) -> material"""
        P = np.asarray(P, float); R, C = P.shape[:2]; F = []; M = []
        for i in range(R - 1):
            for j in range(C if wrap else C - 1):
                if keep is not None and not keep(i, j): continue
                a, b = i * C + j, i * C + (j + 1) % C
                F.append((a, b, b + C, a + C)); M.append(mat(i, j) if callable(mat) else mat)
        if caps:
            F.append(tuple(range(C))[::-1]); M.append(M[0]); F.append(tuple((R - 1) * C + j for j in range(C))); M.append(M[-1])
        self.add(P.reshape(-1, 3), F, M, group, shadow)
    # -- round things ------------------------------------------------------------------------------
    def loft(self, cen, frames, half, mat, seg=20, power=1.0, group=None, caps=True, front=None, wob=None):
        """rings along a spine: half = (n,2) half-widths along each frame's x and y; front = x half-width on the +x side"""
        cen = np.asarray(cen, float); half = np.asarray(half, float); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        ca, sa = np.cos(a), np.sin(a); cx = np.sign(ca) * abs(ca) ** power; sy = np.sign(sa) * abs(sa) ** power
        P = np.zeros((len(cen), seg, 3))
        for i in range(len(cen)):
            fr = frames[i] if isinstance(frames, (list, tuple)) or getattr(frames, 'ndim', 2) == 3 else frames
            hx = np.where(cx > 0, half[i][0] if front is None else front[i], half[i][0]); k = 1 if wob is None else wob(i, a)
            P[i] = cen[i] + np.outer(cx * hx * k, fr[:, 0]) + np.outer(sy * half[i][1] * k, fr[:, 1])
        self.grid(P, mat, wrap=True, caps=caps, group=group); return P
    def tube(self, path, rad, mat, seg=12, flat=1.0, up=(1, 0, 0), group=None, caps=True, power=1.0, shadow=True):
        """a tube along a path; rad per point; flat squeezes it across"""
        path = np.asarray(path, float); n = len(path); rad = np.broadcast_to(np.asarray(rad, float), (n,)) if np.ndim(rad) < 2 else np.asarray(rad)
        T = norm(np.gradient(path, axis=0)); fr = [basis(T[i], up) for i in range(n)]
        half = np.stack([rad, rad * flat], 1) if rad.ndim == 1 else rad
        self.loft(path, fr, half, mat, seg, power, group, caps)
        if not shadow: self.parts[-1]['shadow'] = False
    def limb(self, a, b, prof, mat, up=(1, 0, 0), seg=16, n=14, flat=1.0, t0=0.0, t1=1.0, group=None, off=None, power=1.0):
        """a limb from a to b with a radius profile [(t, r) or (t, rx, ry)] """
        t = np.linspace(t0, t1, n); p = interp(prof, t); a = np.asarray(a, float); b = np.asarray(b, float)
        path = a + (b - a) * t[:, None]; fr = basis(b - a, up)
        if off is not None: path = path + np.outer(interp(off, t)[:, 0], fr[:, 0])
        half = p if p.shape[1] == 2 else np.stack([p[:, 0], p[:, 0] * flat], 1)
        self.loft(path, fr, half, mat, seg, power, group); return fr
    def ball(self, c, r, mat, R=None, seg=16, group=None):
        r = np.broadcast_to(np.asarray(r, float), (3,)); R = np.eye(3) if R is None else R
        t = np.linspace(0.02, np.pi - 0.02, seg // 2 + 2); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        P = np.stack([np.outer(np.sin(t), np.cos(a)) * r[0], np.outer(np.sin(t), np.sin(a)) * r[1], np.outer(np.cos(t), np.ones(seg)) * r[2]], -1)
        self.grid(np.asarray(c) + P @ R.T, mat, wrap=True, caps=True, group=group)
    def torus(self, c, fr, rx_, ry_, r, mat, seg=26, group=None, rh=None, a0=0, a1=360):
        full = a1 - a0 >= 360; a = np.radians(np.linspace(a0, a1, seg, endpoint=not full)); b = np.linspace(0, 2 * np.pi, 8, endpoint=False); rh = rh or r
        P = np.zeros((seg, 8, 3))
        for i, t in enumerate(a):
            d = fr[:, 0] * math.cos(t) + fr[:, 1] * math.sin(t); c0 = np.asarray(c) + fr[:, 0] * math.cos(t) * rx_ + fr[:, 1] * math.sin(t) * ry_
            P[i] = c0 + np.outer(np.cos(b) * r, d) + np.outer(np.sin(b) * rh, fr[:, 2])
        if full: P = np.concatenate([P, P[:1]])
        self.grid(P, mat, wrap=True, caps=not full, group=group)
    # -- hard things -------------------------------------------------------------------------------
    def shell(self, c, fr, prof, a0, a1, thick, mat, rim=None, seg=18, group=None, rimr=0.55, squash=1.0, point=0.0):
        """a plate curved round an axis: prof rows (height, radius) along fr z, from angle a0 to a1 (0 = fr x).
        point pulls the middle of its last edge further out (a pointed lame)"""
        prof = np.asarray(prof, float); a = np.radians(np.linspace(a0, a1, seg)); n = len(prof); O = np.zeros((n, seg, 3)); mid = 1 - abs(np.linspace(-1, 1, seg))
        for i, (h, r) in enumerate(prof):
            hh = h + point * mid * (i / (n - 1)) ** 2
            d = np.outer(np.cos(a), fr[:, 0]) + np.outer(np.sin(a) * squash, fr[:, 1]); O[i] = np.asarray(c) + d * r + np.outer(np.broadcast_to(hh, (seg,)), fr[:, 2])
        self.sheet(O, mat, thick, group)
        if rim:
            for e in (O[0], O[-1]): self.tube(e, rimr, rim, seg=6, group=group)
            for e in (O[:, 0], O[:, -1]): self.tube(e, rimr, rim, seg=6, group=group)
        return O
    def sheet(self, P, mat, thick=0.5, group=None, keep=None, shadow=True):
        """a sheet with a little thickness (both faces, so it shades properly from either side)"""
        P = np.asarray(P, float); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = norm(np.cross(du, dv)) * thick / 2
        self.grid(P + N, mat, group=group, keep=keep, shadow=shadow); g = len(self.parts)
        self.grid((P - N)[:, ::-1], (lambda i, j, m=mat, C=P.shape[1]: m(i, C - 2 - j)) if callable(mat) else mat, group=group, shadow=shadow,
                  keep=None if keep is None else (lambda i, j, C=P.shape[1]: keep(i, C - 2 - j)))
        self.parts[-1]['same'] = True
    def blade(self, base, d, side, L, prof, mat, edge=None, thick=1.0, group=None, n=40, teeth=None):
        """a blade: prof rows (t, half-width); side = the direction of its edge; a ridge down the middle"""
        d = norm(d); side = norm(np.asarray(side, float) - d * np.dot(side, d)); nor = np.cross(d, side); t = np.linspace(0, 1, n); w = interp(prof, t)[:, 0].clip(0.05)
        cols = [-1, -0.62, 0, 0.62, 1]; th = [0, 0.72, 1, 0.72, 0]
        for s in (1, -1):
            P = np.zeros((n, 5, 3))
            for i in range(n):
                ww = w[i]
                for j in range(5):
                    ex = cols[j] * ww
                    if teeth and abs(cols[j]) == 1: ex += cols[j] * teeth(t[i], cols[j])
                    P[i, j] = np.asarray(base) + d * L * t[i] + side * ex + nor * s * th[j] * thick * min(1, (1 - t[i]) * 6 + 0.1)
            m = (lambda i, j: (edge if edge and j in (0, 3) else mat))
            self.grid(P if s > 0 else P[:, ::-1], m, group=group)
            if s < 0: self.parts[-1]['same'] = True
    def spike(self, a, b, r, mat, bend=None, flat=1.0, n=7, up=(1, 0, 0), group=None, seg=8, belly=0.25):
        a = np.asarray(a, float); b = np.asarray(b, float); m = (a + b) / 2 + (0 if bend is None else np.asarray(bend, float)); path = bez([a, m, b], n)
        t = np.linspace(0, 1, n); rr = r * np.where(t < belly, 0.75 + 0.25 * t / belly, 1 - np.clip((t - belly) / (1 - belly), 0, 1) ** 1.4).clip(0.03)
        self.tube(path, rr, mat, seg=seg, flat=flat, up=up, group=group)
