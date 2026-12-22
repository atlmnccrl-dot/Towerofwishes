# beast.py: four-legged creatures: a spine, four jointed legs, neck, head and tail, posed by numbers.
import math
import numpy as np
from geo import *
from body import ik

QREST = dict(yaw=22, rear=(-27, 47), fore=(23, 50), arch=2.0, hN=(-31, 0), hF=(-20, 0), gN=(20, 0), gF=(31, 0), neck=(16, 14), head=-8.0, jaw=.12, tail=(-24, -14), ph=0.0, wind=.4, hy=0.0, lie=0.0)
class Beast(Model):
    """hN hF: the hind feet, near and far; gN gF: the fore feet (x, height)"""
    def __init__(self, pose, s=1.0, wide=8.0):
        super().__init__(); self.P = P = {**QREST, **pose}; self.s = s; self.B = dict(head=1.0); q = lambda v, y=0: V(v[0], y, v[1]) * s
        self.rear, self.fore = q(P['rear']), q(P['fore']); d = self.fore - self.rear; self.dir = norm(d); mid = (self.rear + self.fore) / 2 + V(0, 0, P['arch']) * s; self.spine = bez([self.rear, mid * 2 - (self.rear + self.fore) / 2, self.fore], 15); self.chest = self.fore - self.dir * 6 * s
        self.nk = self.fore + V(P['neck'][0], P['hy'], P['neck'][1]) * s; self.Rh = rz(P['hy'] * 2) @ ry(-P['head']); self.head = self.nk + self.Rh @ V(4, 0, 0) * s; self.legs = {}
        for n, hip, sg, hind in (('hN', self.rear, -1, 1), ('hF', self.rear, 1, 1), ('gN', self.fore, -1, 0), ('gF', self.fore, 1, 0)):
            a = hip + V(3 if hind else -2, sg * wide * .72, -5) * s; ft = V(P[n][0], sg * wide * .8, P[n][1] + 2.2) * s; back = V(-1, 0, 0) if hind else V(1, 0, 0)
            lift = min(1, max(0, P[n][1]) / 10); pas = ft + V(-4.5 if hind else -1.5, 0, 13.5 if hind else 10) * s * (1 - .35 * lift) + V(-6, 0, 0) * s * lift; kn, pas = ik(a, pas, (20 if hind else 18) * s, (17 if hind else 16) * s, V(1, 0, .1) if hind else V(-1, 0, 0)); self.legs[n] = (a, kn, pas, ft, hind, sg)
        self.grip = self.legs['gN'][3]; self.wd = V(1, 0, 0)
    def hpt(self, p): return self.head + self.Rh @ (np.asarray(p, float) * self.s)
    def done(self, turn=0):
        R = rz(-self.P['yaw']); 
        for p in self.parts: p['v'] = p['v'] @ R.T
        self.pts = {k: R @ np.asarray(v, float) for k, v in self.pts.items()}; self.R = R; return self
    def tuft(self, a, b, r, mat, bend=(0, 0, 0), flat=.6, group=None, n=7): self.spike(self.hpt(a), self.hpt(b), r * self.s, mat, self.Rh @ np.asarray(bend, float) * self.s, flat, n, self.Rh @ V(1, 0, 0), group, 7, .35)

def wolf(P, detail=False):
    """a starved wolf of the frontier: ribs, a ragged ruff, amber eyes"""
    f = Beast(P); s = f.s; ph = P['ph']; A, D = 'fur', 'furbrown'; sp = f.spine; n = len(sp); t = np.linspace(0, 1, n); T = norm(np.gradient(sp, axis=0))
    fr = [np.stack([V(0, 1, 0), np.cross(T[i], V(0, 1, 0)), T[i]], 1) for i in range(n)]; p = interp([(0, 5, 6.5), (.14, 7.2, 8.5), (.34, 5.8, 6.6), (.55, 7.6, 9.6), (.8, 8.8, 12.0), (1, 7, 10)], t); up = np.array([-(x[:, 1][2]) for x in fr])
    f.loft([sp[i] - V(0, 0, (p[i, 1] - 7) * .75) for i in range(n)], fr, p, A, 22, .95, 'body')
    for i in range(5):
        c = sp[7 + i] - V(0, 0, (p[7 + i, 1] - 7) * .75); f.tube([c + V(-1.5, -p[7 + i, 0] - .1, 4), c + V(0, -p[7 + i, 0] - .7, -1), c + V(-1, -p[7 + i, 0] + .6, -7)], .75, D, seg=6, group='rib%d' % i)
    for n_, (a, kn, pas, ft, hind, sg) in f.legs.items():
        m = A if sg < 0 else D; g = 'l' + n_
        f.limb(a, kn, [(0, 7.4, 4.6), (.35, 6.8, 4.2), (1, 3.1, 2.6)] if hind else [(0, 6.2, 4.4), (.4, 4.8, 3.6), (1, 2.9, 2.5)], m, group=g); f.ball(a + V(0, 0, 1), (7.6, 4.7, 7.6) if hind else (6.4, 4.5, 7.0), m, group=g); f.ball(kn, 2.9, m, group=g); f.limb(kn, pas, [(0, 2.9, 2.5), (.3, 2.7, 2.3), (1, 1.9, 1.8)], m, group=g); f.ball(pas, 2.0, m, group=g); f.limb(pas, ft + V(0, 0, .6), [(0, 1.9, 1.8), (1, 2.0, 2.0)], m, group=g)
        f.ball(ft + V(2.2, 0, -.4), (4.4, 2.9, 2.0), m, group=g + 'p'); [f.spike(ft + V(5, y, -.3), ft + V(8.6, y * 1.1, -1.9), .9, 'bone', None, 1, 5, group=g + 'c') for y in (-1.6, 0, 1.6)]
        if hind: f.spike(pas + V(0, 0, 1), pas + V(-5, 0, 4), 1.6, m, None, .6, 5, group=g)
    # the ruff along neck and back
    nk = bez([f.fore + V(-2, 0, 0), (f.fore + f.nk) / 2 + V(-2, 0, 2), f.nk], 8); f.tube(nk, [9.6, 9.0, 8.2, 7.4, 6.6, 6.0, 5.6, 5.0], A, seg=16, flat=.72, up=(0, 0, 1), group='neck')
    for i in range(64):
        u = hash1(i, 1); a = (hash1(i, 2) - .5) * 4.6; b = nk[min(7, int(u * 8))]; o = V(-.25, math.sin(a), math.cos(a)); f.spike(b + o * 5, b + o * 6.5 + V(-8 - 3 * f.P['wind'], math.sin(a) * 3, 2.4 * math.cos(a) - 2.2 + .7 * math.sin(ph + i)), 2.2, D if hash1(i, 3) > .55 else A, V(0, 0, 1.2), .6, 6, group='rf%d' % (i % 6), seg=6)
    for i in range(20): q = sp[int(i / 20 * 14)]; f.spike(q + V(0, (hash1(i) - .5) * 3, 5), q + V(-6, (hash1(i, 5) - .5) * 5, 10.5 + 2 * hash1(i, 7)), 1.8, D, None, .6, 5, group='mn%d' % (i % 4), seg=6)
    # tail
    tx, tz = f.P['tail']; tl = bez([f.rear + V(-3, 0, 2), f.rear + V(tx * .5, 0, tz * .1 + 4), f.rear + V(tx, 3 * math.sin(ph), tz + 2 * math.sin(ph))], 12); f.tube(tl, [2.4, 3.4, 4.2, 4.8, 5.1, 5.2, 5.0, 4.5, 3.8, 2.9, 1.8, .4], D, seg=12, group='tail')
    for i in range(16): j = 2 + i % 9; a = i * 2.4; o = V(0, math.cos(a), math.sin(a)); f.spike(tl[j] + o * 3, tl[j] + (tl[j + 1] - tl[j]) * 2.6 + o * 5.2, 1.7, A, None, .6, 5, group='tt%d' % (i % 3), seg=6)
    # head: skull, long muzzle, a jaw that opens on its teeth
    hs = f.s; prof = [(-9, 4.2, 5.4, .6), (-5, 5.8, 6.4, .6), (0, 5.8, 6.0, .4), (3.4, 4.6, 5.0, -.4), (6, 3.4, 3.6, -1.4), (12, 2.7, 2.9, -2.2), (16.5, 2.2, 2.3, -2.4), (18, 1.0, 1.2, -2.2)]; x = np.linspace(-9, 18, 22); q = interp(prof, x); hf = np.stack([f.Rh[:, 1], f.Rh[:, 2], f.Rh[:, 0]], 1)
    f.loft([f.hpt((a, 0, r[2])) for a, r in zip(x, q)], hf, q[:, :2] * hs, A, 20, .92, 'head'); f.ball(f.hpt((18, 0, -1.2)), (1.6, 1.7, 1.4), 'black', f.Rh, 10, 'nose')
    j = f.P['jaw']; Rj = f.Rh @ ry(38 * j); jp = lambda p_: f.hpt((1, 0, -3)) + Rj @ (V(*p_) * hs); f.tube([jp((0, 0, -1)), jp((7, 0, -1.8)), jp((14.5, 0, -1.2))], [3.0, 2.3, 1.1], D, seg=10, flat=.95, group='jaw')
    if j > .3: f.tube([jp((3, 0, .4)), jp((9, 0, .3)), jp((13, 0, .8 - j))], [1.6, 1.6, .8], 'gred0', seg=8, flat=1.0, group='tongue')
    for sg in (-1, 1):
        for i, (a, L) in enumerate(((15.6, 3.6), (12.6, 2.0), (10.4, 1.8), (8.2, 1.6))): f.spike(f.hpt((a, 1.7 * sg, -3.6)), f.hpt((a + .3, 1.9 * sg, -4.0 - L)), .75, 'bone', None, 1, 4, group='th%d' % i, seg=6)
        for i, (a, L) in enumerate(((13, 3.2), (10, 1.7), (7.6, 1.6))): f.spike(jp((a, 1.5 * sg, -.2)), jp((a, 1.7 * sg, L)), .7, 'bone', None, 1, 4, group='tj%d' % i, seg=6)
        f.ball(f.hpt((4.6, 3.7 * sg, 1.9)), (1.9, .9, 1.0), 'void', f.Rh @ rz(18 * sg) @ ry(14), 8, 'soc%d' % sg); f.ball(f.hpt((4.9, 4.2 * sg, 1.9)), np.array([1.35, .7, .75]) * (1 if detail else 1.25), 'ggold3', f.Rh @ rz(18 * sg) @ ry(14), 8, 'eye%d' % sg)
        f.tuft((2.0, 3.6 * sg, 3.6), (8.4, 3.2 * sg, 2.9), 1.1, D, (0, .6 * sg, .8), .7, 'brw%d' % sg); f.spike(f.hpt((-3.5, 3.4 * sg, 4.6)), f.hpt((-8.5 - 2 * f.P['wind'], 5.8 * sg, 13.0)), 2.7, D, f.Rh @ V(1.6, 0, 1), .5, 7, f.Rh @ V(1, 0, 0), 'ear%d' % sg, 8, .3)
        for i in range(6): f.tuft((-2, 4.6 * sg, 1 - i * 1.3), (-9.5, 6.6 * sg, -2 - i * 2.2), 1.9, A if i % 2 else D, (0, 1.2 * sg, 0), .6, 'ck%d%d' % (sg, i % 3))
    f.pts.update(tip=f.hpt((17, 0, -4)), base=f.hpt((4, 0, -4))); return f

def Q(**k): return {**QREST, **k}
WOLF = dict(
    guard=Q(rear=(-27, 43), fore=(22, 41), arch=5, neck=(17, 5), head=-6, jaw=.22),
    wind=Q(rear=(-32, 35), fore=(12, 40), arch=8, hN=(-33, 0), hF=(-24, 0), gN=(14, 0), gF=(23, 0), neck=(13, 13), head=4, jaw=.5, tail=(-22, -4)),
    mid=Q(rear=(-16, 47), fore=(34, 60), arch=-1, hN=(-36, 1), hF=(-29, 0), gN=(44, 30), gF=(54, 36), neck=(17, 9), head=-4, jaw=1.1, tail=(-26, 0), wind=.9),
    hit=Q(rear=(-6, 49), fore=(42, 40), arch=4, hN=(-20, 5), hF=(-12, 2), gN=(52, 0), gF=(60, 2), neck=(16, -6), head=-24, jaw=.10, tail=(-24, 8), wind=1),
    cast=Q(rear=(-26, 40), fore=(20, 48), arch=2, neck=(8, 20), head=52, jaw=.8, tail=(-23, -18)),
    hurt=Q(rear=(-32, 41), fore=(14, 47), arch=6, hN=(-36, 0), hF=(-27, 0), gN=(22, 6), gF=(32, 10), neck=(9, 16), head=34, jaw=.9, hy=-4, tail=(-20, -22)),
    dash=Q(rear=(-26, 46), fore=(28, 45), arch=-3, hN=(-52, 12), hF=(-46, 8), gN=(50, 14), gF=(58, 18), neck=(20, 3), head=-2, jaw=.6, tail=(-28, 5), wind=1.1),
    block=Q(rear=(-28, 42), fore=(18, 33), arch=8, neck=(16, 0), head=-6, jaw=.7, tail=(-22, -14)),
    kneel=Q(rear=(-27, 32), fore=(20, 23), arch=4, hN=(-24, 0), hF=(-16, 0), gN=(30, 0), gF=(38, 0), neck=(15, -4), head=-20, jaw=.3, tail=(-22, -20)),
    down=Q(rear=(-28, 11), fore=(18, 10), arch=0, hN=(-10, 0), hF=(-4, 2), gN=(34, 0), gF=(40, 1), neck=(18, -4), head=-10, jaw=.45, tail=(-26, -7), wind=0),
    win=Q(rear=(-26, 42), fore=(20, 49), arch=2, neck=(7, 21), head=58, jaw=.7, tail=(-23, -16)),
    beast=True, glow='gwhite')
def gallop(i, n=8):
    p = 2 * math.pi * i / n; leg = lambda c, a, r=26: (c + r * math.cos(a), max(0, -math.sin(a)) * 16); return Q(rear=(-26, 45 + 3 * math.sin(p)), fore=(24, 45 - 3 * math.sin(p + .5)), arch=3 + 6 * math.sin(p), hN=leg(-24, p), hF=leg(-22, p + .7), gN=leg(24, p + 2.7), gF=leg(28, p + 3.4), neck=(18, 6 + 2 * math.sin(p)), head=-4, jaw=.45, tail=(-27, 3 + 4 * math.sin(p)), ph=p, wind=1.0)
def qclips(st):
    from moves import HOLD; from body import mixpose; mx = lambda a, b, t: {k: (tuple(x + (y - x) * t for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * t) for k in QREST}; g = st['guard']; out = []; tau = 2 * math.pi
    for i in range(8): a = tau * i / 8; b = math.sin(a); out.append(('idle', dict(g, ph=a, rear=(g['rear'][0], g['rear'][1] + .8 * b), fore=(g['fore'][0], g['fore'][1] + 1.2 * math.sin(a - .5)), head=g['head'] + 2 * b, jaw=g['jaw'] + .06 * b, neck=(g['neck'][0], g['neck'][1] + math.sin(a - .8))), None))
    for r in HOLD:
        if r: out.append(('hold', dict(mx(g, st['wind'], (r / -1.25) ** .8) if r < 0 else mx(g, st['hit'], min(1, r / .85) ** .8), ph=2 * r), None))
    for t in (.3, .5, .78, 1): out.append(('swing', dict(mx(st['wind'], st['mid'], t * 2) if t <= .5 else mx(st['mid'], st['hit'], t * 2 - 1), ph=t * 4), None))
    for t, p in ((.5, .6), (.85, 1.5), (1, 2.4), (1, 3.6)): out.append(('cast', dict(mx(g, st['cast'], t), ph=p), None))
    for k, p in (('hurt', 2.0), ('dash', 3.0), ('block', .4), ('kneel', 1.0), ('down', 0.0)): out.append((k, dict(st[k], ph=p), None))
    for i in range(8): out.append(('run', gallop(i), None))
    out += [('fall', dict(mx(st['hurt'], st['kneel'], .55), ph=2.4), None), ('fall', dict(mx(st['kneel'], st['down'], .5), ph=.8), None)] + [('win', dict(mx(g, st['win'], t), ph=p), None) for t, p in ((.5, .5), (1, 1.4), (1, 3.0), (1, 4.6))] + [('recover', dict(mx(st['hurt'], g, .6), ph=2.6), None)]; return out
