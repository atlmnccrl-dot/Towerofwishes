# body.py: a posable figure (skeleton, anatomy, face, hair, clothes, cloth in the wind, weapons).
# A pose is plain numbers in the figure's own space: x forward, y to its left (away), z up.
import math
import numpy as np
from geo import *

BUILD = dict(H=1.0, bulk=1.0, shoulder=14.0, chest=1.0, waist=1.0, hip=1.0, arm=1.0, leg=1.0, head=1.0, neck=1.0, fem=0.0)
REST = dict(yaw=34, pel=(0, 0, 62), pr=(6, 0, 0), sp=(12, 0, 0), hd=(0, 0, 0), fN=(16, -9, 0, 8, 0), fF=(-16, 9, 0, -8, 0), kN=(1, -.25, 0), kF=(1, .3, 0),
            hN=(20, -14, 66), hF=(4, 18, 62), eN=(-.6, -.7, -.35), eF=(-.6, .7, -.35), w=(0, 0, 0), wind=0.6, ph=0.0, closed=0.0, mouth=0.0, hot=0, sup=0.0, lead=0.0)

def mixpose(a, b, t):
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k, REST.get(k)), b.get(k, REST.get(k))
        if x is None or y is None or isinstance(x, (str, bool)): out[k] = x if t < 0.5 else y
        elif isinstance(x, (tuple, list)): out[k] = tuple(p + (q - p) * t for p, q in zip(x, y))
        else: out[k] = x + (y - x) * t
    return out

def ik(a, c, l1, l2, pole):
    """two bones from a toward c; the joint bends toward the pole"""
    a = np.asarray(a, float); c = np.asarray(c, float); d = c - a; L = np.linalg.norm(d); M = (l1 + l2) * 0.995
    if L > M: c = a + d / L * M; L = M
    u = norm(c - a); p = np.asarray(pole, float); p = norm(p - u * p.dot(u)); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0))
    return a + u * x + p * h, c

class Fig(Model):
    def __init__(self, pose, build=None):
        super().__init__(); self.P = P = {**REST, **pose}; self.B = B = {**BUILD, **(build or {})}; s = B['H']; self.s = s
        self.pel = V(*P['pel']); self.pel[2] *= s; self.Rp = rz(P['pr'][2]) @ ry(P['pr'][0]) @ rx(P['pr'][1])
        self.Rc = rz(P['sp'][2]) @ ry(P['sp'][0]) @ rx(P['sp'][1])
        up0, up1 = self.Rp[:, 2], self.Rc[:, 2]; b = self.pel
        self.waist = b + up0 * 9 * s; self.chest = self.waist + (up0 * .35 + up1 * .65) * 14 * s; self.neck = self.chest + up1 * 15.5 * s
        hp, hy, hr = P['hd']; self.Rh = rz(P['sp'][2] * .5 + hy) @ ry(P['sp'][0] * .35 + hp) @ rx(hr); self.head = self.neck + up1 * 3.2 * s + self.Rh @ V(1.8, 0, 9.6) * s * B['head']
        sh = B['shoulder'] * s; self.side = {}; w = P['w']; Rw = rz(w[1]) @ ry(-w[0]) @ rx(w[2] if len(w) > 2 else 0); P = dict(P)
        if abs(P['lead']) > 1: P['hF'] = tuple(V(*P['hN']) + Rw[:, 0] * P['lead'])                  # the far hand is on the weapon's shaft
        for k, sg in (('N', -1), ('F', 1)):
            hipj = b + self.Rp @ V(0, sg * 6.6 * B['hip'], -1) * s; f = P['f' + k]; foot = V(f[0], f[1], f[2]) * s; Rf = rz(f[3]) @ ry(f[4]); ank = foot + Rf @ V(-1, 0, 6.5) * s
            knee, ank = ik(hipj, ank, 30.5 * s, 29 * s, P['k' + k])
            shj = self.chest + self.Rc @ V(0, sg * sh, 11.0 * s); hand, elb = V(*P['h' + k]) * s, None
            elb, hand = ik(shj, hand, 20.5 * s, 19 * s, P['e' + k])
            self.side[k] = dict(sg=sg, hip=hipj, knee=knee, ank=ank, foot=foot, Rf=Rf, sh=shj, elb=elb, hand=hand)
        w = P['w']; self.Rw = rz(w[1]) @ ry(-w[0]) @ rx(w[2] if len(w) > 2 else 0)          # the weapon's frame: x along it
        self.wd = self.Rw[:, 0]; self.grip = self.side['N']['hand']
    # ---- anatomy ----------------------------------------------------------------------------------
    def leg(self, k, mat, r=1.0, boot=None, cuff=None, boot_top=0.32, loose=0.0):
        S = self.side[k]; s = self.s; r = r * s * self.B['leg']
        th = [(0, 7.0 * r, 7.0 * r), (.3, 6.9 * r, 6.4 * r), (.7, 5.0 * r + loose, 4.7 * r + loose), (1, 4.2 * r + loose, 4.2 * r + loose)]
        self.limb(S['hip'], S['knee'], th, mat, group='leg' + k)
        self.ball(S['knee'], 4.3 * r + loose, mat, group='leg' + k)
        self.limb(S['knee'], S['ank'], [(0, 4.2 * r + loose, 4.1 * r + loose), (.28, 4.9 * r, 4.5 * r), (.7, 3.2 * r, 3.0 * r), (1, 2.7 * r, 2.7 * r)], mat, group='leg' + k, off=[(0, 0), (.3, -1.2 * s), (.8, -.2), (1, 0)])
        if boot: self.boot(k, boot, cuff, boot_top)
    def boot(self, k, mat, cuff=None, top=0.32, sole='black', r=1.0):
        S = self.side[k]; s = self.s * r; Rf = S['Rf']; a = S['ank']; g = 'boot' + k
        x = np.linspace(0, 1, 11); base = a + Rf @ V(0, 0, -6.5 * s)
        prof = interp([(0, 5.2, 2.7), (.18, 6.4, 3.1), (.38, 6.0, 3.2), (.6, 4.2, 3.5), (.82, 3.1, 3.5), (.95, 2.3, 2.7), (1, 1.2, 1.4)], x)
        cen = [base + Rf @ V(lerp(-5.2, 11.2, t), 0, 0) * s + Rf @ V(0, 0, prof[i][0] / 2 * s) for i, t in enumerate(x)]
        fr = np.stack([Rf[:, 2], Rf[:, 1], Rf[:, 0]], 1); self.loft(cen, fr, np.stack([prof[:, 0] / 2 + .3, prof[:, 1]], 1) * s, mat, 14, .8, group=g)
        self.loft([c - Rf[:, 2] * (prof[i][0] / 2 - .2) * s for i, c in enumerate(cen)], fr, np.stack([np.full(11, .9), prof[:, 1] + .35], 1) * s, sole, 12, .8, group='sole' + k)
        self.limb(a, S['knee'], [(-.05, 3.9 * s, 3.6 * s), (.25, 4.0 * s, 3.8 * s), (.6, 5.5 * s, 5.1 * s), (.9, 5.4 * s, 5.2 * s)], mat, t0=-.05, t1=top + .45, group=g, off=[(0, 0), (.6, 1.1 * s), (1, .4)])
        if cuff:
            u = norm(S['knee'] - a); fr2 = basis(u, Rf[:, 0]); c = a + (S['knee'] - a) * (top + .43)
            self.torus(c - fr2[:, 0] * .8, fr2, 5.4 * s, 5.2 * s, 1.0 * s, cuff, group='cuff' + k, rh=1.5 * s)
    def arm(self, k, mat, r=1.0, fore=None, loose=0.0, bare=None):
        S = self.side[k]; r = r * self.s * self.B['arm']; g = 'arm' + k; fore = fore or mat
        self.ball(S['sh'], 5.5 * r + loose, mat, group=g)
        self.limb(S['sh'], S['elb'], [(0, 5.2 * r + loose, 5.0 * r + loose), (.35, 4.8 * r + loose, 4.4 * r + loose), (.8, 3.6 * r + loose, 3.4 * r + loose), (1, 3.4 * r + loose, 3.3 * r + loose)], mat, group=g)
        self.ball(S['elb'], 3.45 * r + loose, mat, group=g)
        self.limb(S['elb'], S['hand'], [(0, 3.4 * r + loose, 3.4 * r + loose), (.25, 4.0 * r + loose, 3.7 * r + loose), (.8, 2.7 * r, 2.5 * r), (1, 2.3 * r, 2.2 * r)], fore, group=g)
    def fist(self, k, mat, axis=None, r=1.0):
        """a hand closed round an axis (the weapon's, or straight on from the forearm)"""
        S = self.side[k]; s = self.s * r; d = norm(S['hand'] - S['elb']); ax = self.wd if axis is None else norm(axis); g = 'hand' + k
        if abs(ax.dot(d)) > .93: ax = norm(np.cross(d, self.Rc[:, 1])) if axis is None else ax
        a2 = norm(ax - d * ax.dot(d)); n = np.cross(d, a2); c = S['hand']
        self.ball(c + d * .4 * s, (3.1 * s, 2.9 * s, 2.3 * s), mat, np.stack([d, a2, n], 1), group=g)
        for i in range(4):
            q = c + a2 * (i - 1.5) * 1.45 * s + d * 2.0 * s; self.tube(bez([q + n * 2.0 * s, q + d * 2.2 * s + n * 1.0 * s, q + d * 1.4 * s - n * 2.0 * s], 5), 0.92 * s, mat, seg=6, group=g + 'f%d' % (i % 2))
        self.tube(bez([c + a2 * 2.2 * s - n * 1.6 * s, c + a2 * 2.6 * s + d * 2.0 * s - n * 2.4 * s, c + d * 3.4 * s - n * 1.6 * s + a2 * .6 * s], 5), 1.0 * s, mat, seg=6, group=g + 't')
    def palm(self, k, mat, spread=1.0, curl=.25, face=None):
        S = self.side[k]; s = self.s; d = norm(S['hand'] - S['elb']); up = self.Rc[:, 2] if face is None else np.asarray(face, float); n = norm(up - d * up.dot(d)); a = np.cross(n, d); c = S['hand']; g = 'hand' + k
        self.ball(c + d * 1.4 * s, (3.2 * s, 2.8 * s, 1.5 * s), mat, np.stack([d, a, n], 1), group=g)
        for i in range(4):
            q = c + d * 3.6 * s + a * (i - 1.5) * 1.35 * s; e = q + norm(d + a * (i - 1.5) * .22 * spread) * (5.6 - abs(i - 1.4) * .7) * s - n * curl * 6 * s
            self.tube(bez([q, (q + e) / 2 + n * curl * 2.4 * s, e], 5), [.95 * s, .95 * s, .85 * s, .75 * s, .5 * s], mat, seg=6, group=g + 'f%d' % (i % 2))
        self.tube([c + a * -2.4 * s, c + a * -4.2 * s + d * 2.6 * s, c + a * -4.4 * s + d * 4.6 * s], [1.1 * s, 1.0 * s, .6 * s], mat, seg=6, group=g)
    def trunk(self, z):
        """centre and frame of the torso at height z: 0 pelvis, 9 waist, 23 chest, 38 neck"""
        zz = np.array([-6, 0, 9, 23, 38.5]); c = np.stack([self.pel - self.Rp[:, 2] * 6 * self.s, self.pel, self.waist, self.chest, self.neck]); t = float(z)
        p = np.array([np.interp(t, zz, c[:, i]) for i in range(3)]); u = sstep(2, 22, t); R = self.Rp * (1 - u) + self.Rc * u; x = norm(R[:, 0]); zc = norm(R[:, 2] - x * x.dot(R[:, 2])); return p, np.stack([x, np.cross(zc, x), zc], 1)
    def torso(self, mat, grow=0.0, z0=-5, z1=36, keys=None, n=20, group='torso', seg=26, wob=None):
        B = self.B; s = self.s; b = B['bulk']; f = B['fem']; sh = B['shoulder']
        K = keys or [(-6, 5.2, 5.6, 8.0), (0, 6.4, 6.6, 9.8 * B['hip']), (4, 6.0, 6.2, 9.4 * B['hip']), (10, 5.2 * B['waist'], 5.4 * B['waist'], (7.9 - f) * B['waist']), (17, 6.4 * B['chest'], (7.4 + f * .4) * B['chest'], 9.8 * B['chest']),
                     (24, 7.2 * B['chest'], (8.4 + f * 1.8) * B['chest'], 11.6 * B['chest']), (30, 7.0 * B['chest'], 7.0 * B['chest'], (sh - 2.2)), (34, 5.4, 5.0, sh - 5.6), (37, 3.8, 3.8, 5.2), (40, 3.2, 3.2, 3.3)]
        zs = np.linspace(z0, z1, n); p = interp(K, zs) * b; cen, fr = zip(*[self.trunk(z) for z in zs])
        self.loft(cen, list(fr), np.stack([(p[:, 0] + grow) * s, (p[:, 2] + grow) * s], 1), mat, seg, .86, group, front=(p[:, 1] + grow) * s, wob=wob)
        self.tk = K
    def girth(self, z, grow=0.0):
        p = interp(self.tk, [z])[0] * self.B['bulk'] * self.s; return p[0] + grow, p[1] + grow, p[2] + grow
    def on(self, z, ang, out=0.0):
        """a point on the torso's surface: ang 0 = front, -90 = near side"""
        c, fr = self.trunk(z); b, f, y = self.girth(z, out); a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); pw = lambda q: math.copysign(abs(q) ** .86, q)
        return c + fr[:, 0] * pw(ca) * (f if ca > 0 else b) + fr[:, 1] * pw(sa) * y
    def strap(self, pts, r, mat, h=None, out=.7, group=None, n=24):
        """a band laid over the torso through (height, angle) points"""
        t = np.linspace(0, 1, n); q = interp([(i / (len(pts) - 1), *p) for i, p in enumerate(pts)], t); path = np.array([self.on(z, a, out) for z, a in q]); cen = np.array([self.trunk(z)[0] for z, a in q])
        T = norm(np.gradient(path, axis=0)); nrm = norm(path - cen); side = np.cross(T, nrm); hh = (h or r * 2.2) * self.s; P = np.stack([path - side * hh / 2, path + nrm * r * .5 - side * hh * .3, path + nrm * r * .5 + side * hh * .3, path + side * hh / 2], 1)
        self.sheet(P, mat, r, group)
    def belt(self, z, mat, h=2.4, r=1.0, buckle=None, group='belt', tilt=0):
        self.strap([(z + tilt * math.cos(math.radians(a)), a) for a in range(-180, 181, 30)], r, mat, h, out=1.0, group=group, n=40)
        if buckle: c, fr = self.trunk(z); q = self.on(z, 0, 2.0); self.torus(q, np.stack([fr[:, 1], fr[:, 2], fr[:, 0]], 1), 2.3 * self.s, 1.9 * self.s, .62 * self.s, buckle, seg=14, group='buckle')
    # ---- head -------------------------------------------------------------------------------------
    HEAD = [(-9.6, 4.8, 1.6, 1.0), (-9.0, 6.2, .4, 2.3), (-7.6, 7.0, -1.4, 3.8), (-5.2, 7.2, -4.2, 5.4), (-3, 7.3, -6.8, 6.35), (0, 6.9, -8.2, 6.9), (1.6, 7.0, -8.7, 7.05), (3.4, 7.7, -8.9, 7.15), (6, 7.3, -8.4, 6.8), (8.3, 5.4, -6.6, 5.4), (9.8, 2.4, -3.6, 3.0), (10.2, .6, -1.6, 1.0)]
    def hpt(self, p): return self.head + self.Rh @ (np.asarray(p, float) * self.s * self.B['head'])
    def facex(self, y, z, out=0.0):
        f, b, w = interp(self.HEAD, [z])[0]; c = (f + b) / 2 if b > -2 else f - 6.5; r = f - c; q = np.clip(abs(y) / w, 0, .98); return c + r * (1 - q ** (2 / .84)) ** (.84 / 2) + out
    def skull(self, mat, eye='#', iris='gcyan1', brow='hairblack', lid=None, mood=0.0, closed=0.0, nose=True, ear=True, fem=0.0, glow=False, mouth=0.0, stern=0.0, detail=False, eg=1.3):
        eg = 1.0 if detail else eg
        """the head and an anime face: eyes are laid on the skull as thin shapes; mood lowers the brows"""
        hs = self.s * self.B['head']; zs = np.linspace(-10, 10.2, 30); K = [(z, f, b, w * (1 - .07 * fem * (z < -2))) for z, f, b, w in self.HEAD]; q = interp(K, zs); cen = []; hf = []; hb = []; hy = []
        for z, (f, b, w) in zip(zs, q): c = (f + b) / 2 if b > -2 else f - 6.5; cen.append(self.hpt((c, 0, z))); hf.append((f - c) * hs); hb.append((c - b) * hs); hy.append(w * hs)
        self.loft(cen, self.Rh, np.stack([hb, hy], 1), mat, 32, .84, 'head', front=np.array(hf))
        self.tube([self.neck - self.Rc[:, 2] * 4 * self.s, self.hpt((-2, 0, -6))], [4.3 * self.s * self.B['neck'], 3.9 * self.s * self.B['neck']], mat, group='neck')
        def patch(pts, m, out=.12, grp=None):
            P = np.array([[self.hpt((self.facex(y, z, out), y, z)) for y, z in row] for row in pts]); self.grid(P, m, group=grp, shadow=False)
        if nose:
            n0 = 1 - .25 * fem
            self.grid(np.array([[self.hpt((self.facex(y * .5, z, -.2) + o * n0 * max(0, 1 - abs(y) / 1.5) ** .8, y, z)) for y in np.linspace(-1.5, 1.5, 7) * w] for z, o, w in ((1.8, .25, .55), (0, .75, .6), (-1.8, 1.45, .8), (-2.7, 1.75, 1.0), (-3.3, .95, 1.1), (-3.7, 0, 1.0))]), mat, group='head')
        for sg in (-1, 1):
            y0 = 3.15 * sg; w = (1.95 + .15 * fem) * (1 + (eg - 1) * .5); h = (1.55 + .3 * fem) * (1 - .8 * closed) * eg; u = np.linspace(-1, 1, 11); zc = -.15; tilt = .22 * sg
            top = zc + h * (1 - abs(u) ** 2.2) * (1 - .42 * mood * (1 - u * sg) / 2 - .10 * mood) + u * tilt + .1; bot = zc - h * .82 * (1 - abs(u) ** 2.6) + u * tilt
            ys = y0 + u * w
            if glow:
                patch([[(y, lerp(b, t, v)) for y, b, t in zip(ys, bot, top)] for v in np.linspace(0, 1, 5)], iris[:-1] + '3', .25, 'eye%d' % sg)
            else:
                patch([[(y, lerp(b, t, v)) for y, b, t in zip(ys, bot, top)] for v in np.linspace(0, 1, 5)], 'eyewhite', .12, 'eye%d' % sg)
                iy = y0 + .10 * sg - .25; a = np.linspace(0, 2 * np.pi, 13)
                for rr, m, o in ((1.18, 'eyedark', .22), (.92, iris, .30), (.46, 'eyedark', .36)):
                    c = [[(iy + rr * q_ * math.cos(t) * .92, np.clip(zc + .12 + rr * eg * q_ * math.sin(t) * 1.25, bot.min(), top.max() - .05)) for t in a] for q_ in (0.02, 1)]; patch(c, m, o, 'eye%d' % sg)
                patch([[(iy + .35 + .30 * math.cos(t) * q_, zc + .75 * (1 - closed) + .34 * math.sin(t) * q_) for t in a] for q_ in (.02, 1)], 'eyewhite', .44, 'eye%d' % sg)
            lash = [self.hpt((self.facex(y, t, .22), y, t + .12)) for y, t in zip(ys, top)]; self.tube(lash, np.interp(u * sg, [-1, 0, 1], [.28, .48, .56]) * hs * eg, 'eyedark', seg=6, group='lash%d' % sg, shadow=False)
            if detail: self.tube([self.hpt((self.facex(y, b, .12), y, b)) for y, b in zip(ys, bot)], .16 * hs, 'eyedark', seg=5, group='lash%d' % sg, shadow=False)
            bz = 2.75 + .35 * fem + (eg - 1) * 1.4; inner = -.95 * mood - .5 * stern; bp = [(y0 - sg * 2.0, bz + inner), (y0 + sg * .4, bz + .45), (y0 + sg * 2.5, bz - .15 + .25 * mood)]; bb = bez([(0, *p) for p in bp], 7)[:, 1:]
            self.tube([self.hpt((self.facex(y, z, .28), y, z)) for y, z in bb], np.array([.42, .62, .66, .6, .5, .38, .2]) * eg * (1.05 - .4 * fem) * hs, brow, seg=6, group='brow%d' % sg, shadow=False)
            if ear:
                R = self.Rh @ rz(12 * sg); self.ball(self.hpt((-1.4, 6.9 * sg, -.6)), np.array([1.9, .9, 2.7]) * hs, mat, R, 12, 'ear%d' % sg); self.ball(self.hpt((-1.1, 7.5 * sg, -.4)), np.array([1.0, .5, 1.6]) * hs, 'lip', R, 8, 'ear%d' % sg)
        mw = 1.55 - .3 * fem; my = np.linspace(-mw, mw, 7); mz = -5.9 - .22 * (my / mw) ** 2 * (1 + stern)
        if mouth > .1:
            patch([[(y * (1 - .1 * j), z - j * mouth * 1.8 * (1 - (y / mw) ** 2)) for y, z in zip(my, mz)] for j in (0, .5, 1)], 'eyedark', .2, 'mouth')
        self.tube([self.hpt((self.facex(y, z, .1), y, z)) for y, z in zip(my, mz)], np.array([.12, .26, .30, .30, .30, .26, .12]) * hs, 'lip' if not detail else 'eyedark', seg=5, group='mouth', shadow=False)
    def cap(self, mat, grow=.7, z0=-4.0, front=4.6, group='cap', nape=-6.0, side=None):
        """hair close to the skull: covers the back and top, open at the face"""
        n, m = 16, 34; P = np.zeros((n, m, 3)); A = np.linspace(-1, 1, m)
        for j, a in enumerate(A):
            ang = a * math.pi; fr = math.cos(ang); lo = lerp(nape, front, sstep(-.35, .55, fr))
            for i in range(n):
                z = lerp(lo, 10.2 + grow, (i / (n - 1)) ** .8); f, b, w = interp(self.HEAD, [min(z, 10.1)])[0]; c = (f + b) / 2 if b > -2 else f - 6.5
                top = 1 if z < 10 else 0.25; ca, sa = math.cos(ang), math.sin(ang); pw = lambda q: math.copysign(abs(q) ** .84, q)
                P[i, j] = self.hpt((c + pw(ca) * ((f - c) if ca > 0 else (c - b)) * top + ca * grow * top, pw(sa) * w * top + sa * grow * top, z))
        self.sheet(P, mat, .5 * self.s, group)
    def lock(self, a, b, r, mat, bend=(0, 0, 0), flat=.55, group=None, n=9, up=(1, 0, 0), belly=.3):
        """one lock of hair, in head space, from a to b"""
        k = self.s * self.B['head']; self.spike(self.hpt(a), self.hpt(b), r * k, mat, self.Rh @ np.asarray(bend, float) * k, flat, n, self.Rh @ np.asarray(up, float), group, 8, belly)
    # ---- cloth ------------------------------------------------------------------------------------
    def cape(self, top, L, mat, wind=None, folds=5, amp=2.6, flare=1.5, tears=.0, teeth=7, seed=1, rows=34, cols=46, thick=.7, drop=0.0, lift=0.0, trim=None, hem=0.0, back=0.0, group='cape', curl=1.0, swirl=0.0, fan=.5):
        """cloth hung from a curve (top: points), blown back by the wind; its hem is torn by `tears`"""
        P = self.P; s = self.s; w = P['wind'] if wind is None else wind; ph = P['ph']; T = bez(top, cols) if len(top) <= 4 else interp([(i / (len(top) - 1), *p) for i, p in enumerate(top)], np.linspace(0, 1, cols)); mid = T.mean(0); G = np.zeros((rows, cols, 3)); du = L * s / (rows - 1)
        sc = rz(P['yaw']) @ V(-1, .12, 0); bk = -self.Rc[:, 0]; bk = norm(norm(V(bk[0], bk[1], 0)) * .35 + sc); sd = np.cross(V(0, 0, 1), bk)
        for j in range(cols):
            v = j / (cols - 1); p = T[j].copy(); G[0, j] = p; off = (T[j] - mid) @ sd
            for i in range(1, rows):
                u = i / (rows - 1); a = math.radians(lerp(12, 88, w) * lerp(1 - fan, 1 + fan * .35, v) * sstep(-.1, .55, u + w * .35) + lift * u + 11 * math.sin(u * 5.2 * curl - ph + v * 1.3) * (.25 + w) * u)
                d = -V(0, 0, 1) * math.cos(a) + bk * math.sin(a); f = v * folds * 2 * math.pi + seed + u * 1.1 * math.sin(seed)
                p = p + d * du + sd * off * (flare - 1) / (rows - 1) + sd * swirl * du * u
                fold = (math.sin(f) + .45 * math.sin(f * 1.73 + 1.1 + ph)) * amp * s * (.15 + u ** .8); nrm = norm(np.cross(sd, d)); G[i, j] = p + nrm * fold + sd * math.cos(f) * amp * .5 * s * u + bk * back * u
                G[i, j, 2] = max(G[i, j, 2], .8 + .5 * math.sin(j * .7))
        # the torn hem: each column has its own length
        ln = np.ones(cols)
        if tears:
            for j in range(cols):
                x = j / (cols - 1) * teeth; k = int(x); fx = x - k; tooth = abs(fx - .35 - .3 * hash1(k, seed)) * 1.7; ln[j] = 1 - tears * (.25 + .75 * hash1(k, seed, 3)) * min(1, tooth) - .035 * hash1(j, seed, 5)
        lim = ln * (rows - 1); Q = G.copy()
        for j in range(cols):                                      # squeeze each column's rows into its own length, so the tears have clean edges
            r = np.linspace(0, lim[j], rows); i0 = np.minimum(r.astype(int), rows - 2); f = (r - i0)[:, None]; Q[:, j] = G[i0, j] * (1 - f) + G[i0 + 1, j] * f
        m = mat if not callable(mat) else (lambda i, j: mat(i / (rows - 1), j / (cols - 1)))
        if trim and hem: base = m; m = lambda i, j: trim if i > rows - 2 - hem else (base(i, j) if callable(base) else base)
        self.sheet(Q, m, thick * s, group); return Q
    def skirt(self, z, L, mat, a0=-180, a1=180, flare=1.35, folds=8, amp=1.0, tears=0.0, teeth=9, seed=3, grow=1.0, rows=20, cols=60, sway=None, group='skirt', trim=None, thick=.6, cling=1.0, hem=1):
        """cloth hung from the belt round the legs: it follows both thighs and moves with the wind"""
        s = self.s; ph = self.P['ph']; w = self.P['wind'] if sway is None else sway; G = np.zeros((rows, cols, 3)); c0, fr = self.trunk(z)
        ks = [self.side[k] for k in 'NF']; full = a1 - a0 >= 360; flat = self.Rp[2, 2] < .5; dn = -self.Rp[:, 2]
        for j in range(cols):
            v = j / (cols - 1); a = lerp(a0, a1, v); st = self.on(z, a, grow); d0 = norm(st - c0); G[0, j] = st; f = math.radians(a) * folds + seed
            for i in range(1, rows):
                u = i / (rows - 1); zz = st[2] - L * s * u; axis = c0 + V(0, 0, 1) * (zz - c0[2]); q = np.dot(st - c0, d0) * (1 + (flare - 1) * u)
                if flat: p = c0 + dn * L * s * u + d0 * (q * (.9 if d0[2] > 0 else 1) + math.sin(f + u) * amp * s * u); p[2] = max(p[2], .7); G[i, j] = p; continue
                if cling:                                          # stay outside both legs at this height
                    for S in ks:
                        A, B = (S['hip'], S['knee']) if zz > S['knee'][2] else (S['knee'], S['ank']); t = np.clip((A[2] - zz) / max(A[2] - B[2], 1e-3), 0, 1); lp = A + (B - A) * t; h = lp - axis; h[2] = 0; q = max(q, (h @ d0 + (5.6 if zz > S['knee'][2] else lerp(5.6, 9.5 if L > 48 else 6.2, 1 - np.clip((zz - S['ank'][2]) / max(S['knee'][2] - S['ank'][2], 1), 0, 1))) * s * self.B['leg'] + grow) if h @ d0 > 0 else 0)
                p = axis + d0 * (q + math.sin(f + u * 1.2 + math.sin(ph) * .4) * amp * s * u) - self.Rc[:, 0] * w * 9 * s * u ** 1.6 * (1 + .25 * math.sin(ph + u * 2)); p[2] = max(p[2], .7); G[i, j] = p
        if tears:
            for j in range(cols):
                x = j / (cols - 1) * teeth; k = int(x); ln = 1 - tears * (.3 + .7 * hash1(k, seed)) * min(1, abs(x - k - .5) * 2); r = np.linspace(0, ln * (rows - 1), rows); i0 = np.minimum(r.astype(int), rows - 2); f = (r - i0)[:, None]; G[:, j] = G[i0, j] * (1 - f) + G[i0 + 1, j] * f
        m = mat
        if trim: m = lambda i, j: trim if (i >= rows - 1 - hem or (not full and (j < 2 or j > cols - 4))) else (mat(i / (rows - 1), j / (cols - 1)) if callable(mat) else mat)
        elif callable(mat): m = lambda i, j: mat(i / (rows - 1), j / (cols - 1))
        self.sheet(G, m, thick * s, group); return G
    def fur(self, path, r, mat, n=60, L=5.0, seed=2, dirs=None, group='fur', droop=.5, core=True):
        """a fur roll: a soft core with tufts standing off it"""
        s = self.s; path = np.asarray(path, float); t = np.linspace(0, 1, 30); c = interp([(i / (len(path) - 1), *p) for i, p in enumerate(path)], t)
        if core: self.tube(c, r * s * (.75 + .25 * np.sin(np.pi * t)), mat, seg=12, group=group)
        T = norm(np.gradient(c, axis=0))
        for i in range(n):
            u = hash1(i, seed); a = hash1(i, seed, 2) * 2 * math.pi; k = int(u * 29); fr = basis(T[k]); o = fr[:, 0] * math.cos(a) + fr[:, 1] * math.sin(a); b = c[k] + o * r * s * .7; l = L * s * (.6 + .7 * hash1(i, seed, 4))
            self.spike(b, b + (o + V(0, 0, -droop) - self.Rc[:, 0] * .25 + T[k] * (hash1(i, 9) - .5) * .8) * l, 1.55 * s, mat, V(0, 0, 1) * .8 * s, .7, 5, group=group + str(i % 5), seg=6)
    # ---- armour -----------------------------------------------------------------------------------
    def pauldron(self, k, mat, rim, lames=3, size=1.0, tilt=0, spike=None, drop=.8):
        S = self.side[k]; s = self.s * size; sg = S['sg']; out = self.Rc @ V(0, sg, 0); ax = norm(self.Rc[:, 2] * 1.0 + out * .55); arm = norm(S['sh'] - S['elb']); c = S['sh'] + self.Rc[:, 2] * 1.0 * s
        for i in reversed(range(lames)):
            z = norm(ax * (1 - i * .28) + arm * i * .28); fr = basis(z, out); q = c - z * i * 3.4 * drop * s; r = 8.2 - i * .55
            self.shell(q - z * 1.0 * s, fr, [(6.2 * s, .8 * s), (5.6 * s, 3.4 * s), (3.8 * s, 6.0 * s), (.8 * s, r * s), (-1.8 * s, (r + .7) * s)] if i == 0 else [(2.4 * s, (r - 1.4) * s), (0, r * s), (-2.0 * s, (r + .6) * s)], -125, 125, .8 * s, mat, rim, 20, 'pau%s%d' % (k, i), .5 * s, squash=1.0)
        if spike: b = c + ax * 5 * s; self.spike(b, b + norm(ax + out * .3) * spike * s, 2.0 * s, rim, None, 1, 6, group='pspk' + k)
    def plate(self, a, b, prof, mat, rim=None, face=(1, 0, 0), arc=115, group=None, thick=.8, t0=0., t1=1., rimr=.5):
        """a plate on a limb from a to b, opening away from `face`"""
        a = np.asarray(a, float); d = np.asarray(b, float) - a; L = np.linalg.norm(d); fr = basis(d, face); p = interp(prof, np.linspace(t0, t1, 9))[:, 0]
        self.shell(a, fr, [(L * t, r * self.s) for t, r in zip(np.linspace(t0, t1, 9), p)], -arc, arc, thick * self.s, mat, rim, 18, group, rimr * self.s)
    def greave(self, k, mat, rim, knee=True, r=1.0):
        S = self.side[k]; self.plate(S['knee'], S['ank'], [(0, 5.6 * r), (.3, 6.4 * r), (.75, 4.5 * r), (1, 4.9 * r)], mat, rim, norm(np.cross(np.cross(S['ank'] - S['knee'], S['hip'] - S['knee']), S['ank'] - S['knee'])) * -1 if False else S['Rf'][:, 0], 105, 'gre' + k, t0=.1, t1=.94)
        if knee:
            f = norm(S['knee'] - (S['hip'] + S['ank']) / 2 + S['Rf'][:, 0] * 3); c = S['knee'] + f * 1.6 * self.s; fr = basis(f, V(0, 0, 1)); self.shell(c, fr, [(4.6 * self.s, .5 * self.s), (3.8 * self.s, 2.8 * self.s), (1.6 * self.s, 4.6 * self.s), (-1.2 * self.s, 5.2 * self.s)], 0, 359, .7 * self.s, mat, None, 18, 'kneep' + k); self.torus(c - f * 1.1 * self.s, fr, 5.2 * self.s, 5.2 * self.s, .5 * self.s, rim, group='kneer' + k)
    def vambrace(self, k, mat, rim, r=1.0, flare=1.3):
        S = self.side[k]; o = self.Rc @ V(-.3, S['sg'], .4); self.plate(S['elb'], S['hand'], [(0, 5.2 * r * flare), (.25, 4.9 * r), (.7, 3.7 * r), (1, 3.5 * r)], mat, rim, o, 140, 'vam' + k, t0=.04, t1=.88)
    # ---- weapons ----------------------------------------------------------------------------------
    def wp(self, x, y=0, z=0): return self.grip + self.Rw @ (V(x, y, z) * self.s)
    def sweep(self, tips, bases, glow, group='smear', n=None, inner=.0):
        """the trail of a swing: the surface the blade passed through, brightest at its newest, outer edge"""
        A = np.asarray(tips, float); Bq = np.asarray(bases, float); n = len(A); m = 25; G = np.zeros((n, m, 3))
        for i in range(n):
            u = i / (n - 1); w = (1 - inner) * u ** 1.15
            for j in range(m): G[i, j] = lerp(A[i], Bq[i], j / (m - 1) * w)
        def mt(i, j):                                              # hot along the outer edge and at the blade, with a few long streaks
            u = (i + .5) / (n - 1); e = 1 - (j + .5) / (m - 1); st = .55 * (hash1(j, 3) - .5) * (1 - e)
            return '%s%d' % (glow, int(np.clip(e ** 1.6 * 3.0 * u ** .5 + u ** 3 * 2.0 + st + .1, 0, 4)))
        self.grid(G, mt, group=group, shadow=False)
    # ---- finish -----------------------------------------------------------------------------------
    def done(self, turn=0):
        R = rz(-(self.P['yaw'] + turn))
        for p in self.parts: p['v'] = p['v'] @ R.T
        self.pts = {k: R @ np.asarray(v, float) for k, v in self.pts.items()}; self.R = R; return self
