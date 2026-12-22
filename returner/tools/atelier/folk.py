# folk.py: the people and soldiers of the first chapter, each on the same skeleton as the heroes.
import math
import numpy as np
from geo import *
from body import Fig
from heroes import hood, emblem

def helm(f, mat, rows, seg=30, group='helm'):
    """a helmet turned round the head: rows (height, front, back, half-width) in head space"""
    hs = f.s * f.B['head']; q = interp(rows, np.linspace(rows[0][0], rows[-1][0], 22)); zs = np.linspace(rows[0][0], rows[-1][0], 22)
    f.loft([f.hpt(((a + b) / 2, 0, z)) for z, (a, b, w) in zip(zs, q)], f.Rh, np.stack([(q[:, 0] - q[:, 1]) / 2, q[:, 2]], 1) * hs, mat, seg, .92, group)
CLOSE = [(-10.5, 6.4, -4.5, 4.6), (-8, 8.6, -7, 6.6), (-3, 9.3, -9.2, 7.9), (2, 8.9, -9.8, 8.3), (6, 8.0, -9.6, 7.9), (9.5, 5.2, -7, 5.8), (11.4, 1.0, -2.6, 1.8)]
CAPH = [(1.8, 9.3, -10.0, 8.5), (3.5, 9.1, -10.0, 8.4), (7, 7.8, -9.2, 7.6), (10, 4.8, -6.4, 5.4), (11.8, .6, -2.0, 1.4)]
def ring(f, z, a, b, w, r, mat, group, rh=None): hs = f.s * f.B['head']; f.torus(f.hpt(((a + b) / 2, 0, z)), f.Rh, (a - b) / 2 * hs, w * hs, r * hs, mat, 34, group, (rh or r) * hs)
def slit(f, pts, r, mat, out=9.2, group='slit'): f.tube([f.hpt((out - abs(y) * .28, y, z)) for y, z in pts], r * f.s, mat, seg=8, group=group)
def plume(f, mat, base, L=20, n=16, back=1.0, up=11, group='plume'):
    w = f.P['wind']; ph = f.P['ph']
    for i in range(n):
        t = i / (n - 1); a = V(base[0] - 9 * t * base[1], 0, up - 3.5 * t * t); f.lock(a, a + V(-L * (.45 + .5 * w) * back - 3, (hash1(i) - .5) * 5, 7 - 15 * t + 1.2 * math.sin(ph + i * .6)), 2.5, mat, (1, 0, 8 - 5 * t), .7, group + str(i % 5), n=10, belly=.5)
def shaft(f, a, b, r, mat, group='shaft'): f.tube([f.wp(x) for x in np.linspace(a, b, 12)], r * f.s, mat, seg=8, group=group)
def sword(f, L, w, hilt='leather', guard='gold', bl='blade', ed=None, gw=7, off=None, taper=.8, teeth=None):
    if off is not None: keep = f.grip, f.Rw, f.wd; f.grip, f.Rw = off; f.wd = f.Rw[:, 0]
    s = f.s; g = '' if off is None else 'o'; f.tube([f.wp(-8), f.wp(3.6)], 1.25 * s, hilt, seg=8, group='hilt' + g); f.ball(f.wp(-9), 1.8 * s, guard, group='pom' + g); f.tube([f.wp(4, 0, -gw), f.wp(4.4), f.wp(4, 0, gw)], np.array([1, 1.7, 1]) * s, guard, seg=8, group='grd' + g)
    f.blade(f.wp(5), f.wd, f.Rw[:, 2], L * s, [(0, w * s), (.1, w * .92 * s), (.8, w * taper * s), (.93, w * taper * .68 * s), (1, .1)], bl, ed or bl, 1.1 * s, 'blade' + g, teeth=teeth)
    if off is None: f.pts.update(tip=f.wp(5 + L), base=f.wp(9))
    else: f.grip, f.Rw, f.wd = keep
def curved(f, L, w, bl, ed, guard='gold', off=None, bend=.35, hilt='leather'):
    """a curved blade, broad toward its tip"""
    g, R = (f.grip, f.Rw) if off is None else off; s = f.s; X, Y, Z = R[:, 0], R[:, 1], R[:, 2]; at = lambda x, z=0: g + (X * x + Z * z) * s; q = 'c' + ('' if off is None else 'o'); f.tube([at(-8), at(3.4)], 1.25 * s, hilt, seg=8, group='h' + q); f.tube([at(3.6, -4.5), at(4), at(3.6, 4.5)], np.array([.9, 1.5, .9]) * s, guard, seg=8, group='g' + q)
    n = 22; t = np.linspace(0, 1, n); c = np.array([at(5 + L * u, bend * L * u * u * .8) for u in t]); wd = interp([(0, .75), (.5, 1), (.8, .95), (1, .05)], t)[:, 0] * w * s; T = norm(np.gradient(c, axis=0)); N = np.cross(T, Y)
    for sg in (1, -1): P = np.stack([c + N * (wd * e)[:, None] * -1 + Y * sg * h * s for e, h in ((-1, 0), (-.3, 1.1), (.45, .6), (1, 0))], 1); f.grid(P if sg > 0 else P[:, ::-1], (lambda i, j, k=(2 if sg > 0 else 0): ed if j == k else bl), group='b' + q)
    if off is None: f.pts.update(tip=c[-1], base=at(8))
def offhand(f, pitch=0, yaw=0): S = f.side['F']; return S['hand'], rz(yaw) @ ry(-pitch)
def kit_legs(f, cloth, boot, cuff, straps='black', loose=.4, knee=None):
    for k in 'NF':
        f.leg(k, cloth, loose=loose, boot=boot, cuff=cuff); S = f.side[k]; d = S['knee'] - S['ank']
        if straps:
            for t in (.28, .52): fr = basis(d, S['Rf'][:, 0]); f.torus(S['ank'] + d * t + fr[:, 0] * .5, fr, 5.0 * f.s, 4.8 * f.s, .7, straps, rh=1.0, group='bs%s%d' % (k, int(t * 9)))
        if knee: f.shell(S['knee'] + S['Rf'][:, 0] * .6, basis(norm(S['knee'] - S['ank']), S['Rf'][:, 0]), [(4.6, 3.4), (2, 5.6), (-2, 5.8), (-5, 4.6)], -80, 80, .8, knee, 'black', 14, 'kp' + k)
def shield(f, prof, hgt, wid, face, rim, bulge=4.6, top=0.0, r=1.35, wood=None):
    """a shield on the far arm; returns its centre point and axes for a device"""
    S = f.side['F']; sy, sp = f.P.get('shield', (-34, 4)); s = f.s; Rs = rz(sy) @ ry(sp); nor, ax, up = Rs[:, 0], Rs[:, 1], Rs[:, 2]; c = S['hand'] + nor * 5.5 + up * f.P.get('sup', 0); ts = np.linspace(0, 1, 22); us = np.linspace(-1, 1, 15); w = interp(prof, ts)[:, 0]; G = np.zeros((22, 15, 3))
    for i, t in enumerate(ts):
        for j, u in enumerate(us): G[i, j] = c + up * (hgt * (.52 - t) + top * (1 - abs(u)) * (1 - t) ** 4) * s + ax * u * wid * w[i] * s + nor * bulge * (1 - u * u * .95) * s
    f.sheet(G, face, 1.6 * s, 'shield'); f.tube(np.array([*G[0, :], *G[1:, -1], *G[::-1, 0][:-1]]) + nor * .5, r * s, rim, seg=8, group='srim'); return G, ax, up, nor
HEATER = [(0, 1), (.1, 1), (.45, .96), (.7, .72), (.9, .30), (1, .02)]
def crown(f, c, ax, up, nor, r, mat, g='cr'):
    q = lambda x, y: c + ax * x * r + up * y * r + nor * .8
    f.sheet(np.array([[q(x, -.55), q(x, .05 + h)] for x, h in ((-1, .75), (-.5, 0), (0, .95), (.5, 0), (1, .75))]), mat, .9, g)

def selene(P, detail=False):
    """violet hair under a cloak of dusk; two curved blades that hold a violet edge"""
    f = Fig(P, dict(H=.99, shoulder=11.4, fem=1.3, waist=.82, chest=.88, hip=1.0, arm=.84, leg=.90, head=1.12, neck=.8, bulk=.95)); ph = f.P['ph']; w = f.P['wind']
    kit_legs(f, 'black', 'leather', 'violet', 'gold', .1); f.torso('black', .1); f.torso('violet', .9, 9, 29, group='bod')
    for a in (-1, 1): f.strap([(30, 32 * a), (22, 16 * a), (12, 5 * a)], .7, 'gold', .9, out=1.8, group='tr%d' % a)
    f.strap([(33, 40), (24, 4), (15, -44), (9, -90)], .8, 'leather', 2.4, out=1.9, group='bald'); f.skirt(7, 25, 'violet', 34, 326, 1.4, 5, 1.0, tears=.25, teeth=7, seed=4, grow=1.4, trim='gold', group='sk'); f.belt(8, 'leather', 3.2, 1.0, 'gold'); f.belt(5.4, 'gold', .8, .7, tilt=-2, group='ch')
    f.ball(f.on(4, -80, 3), (2.4, 2, 3), 'leather', group='pc')
    f.cape([f.on(33, a, 2.2) for a in (-100, -140, 180, 140, 100)], 80, lambda u, v: 'violet' if u > .08 else 'night', folds=5, amp=4.0, flare=2.8, tears=.24, teeth=8, seed=5, fan=.8, trim='gold', hem=0)
    c, fr = f.trunk(35.5); f.torus(c + fr[:, 0] * .5, fr @ ry(15), 7.4, 7.8, 3.0, 'violet', group='sc1', rh=2.4); f.torus(c + fr[:, 2] * 2.6, fr @ ry(-6), 6.2, 6.4, 2.4, 'violet', group='sc2', rh=2.0); f.ball(f.on(31.5, 8, 3.2), 1.7, 'gviolet3', group='br')
    for k in 'NF': f.arm(k, 'black', .95); f.vambrace(k, 'leather', 'gold', .84, 1.05); f.fist(k, 'leather', r=.88, axis=None if k == 'N' else offhand(f, f.P.get('ow', 20), 20)[1][:, 0]); f.pauldron(k, 'iron', 'gold', 2, .76)
    f.skull('skin', iris='gviolet2', brow='hairviolet', mood=.55, fem=1, detail=detail, closed=f.P['closed'], mouth=f.P['mouth']); H = 'hairviolet'; f.cap(H, 1.0, front=5.4, nape=-7.5); ww = w * 7
    for i in range(11): y = (i - 5) * 1.15; L = 27 + 8 * hash1(i, 3); sw = 1.4 * math.sin(ph + i * .7); f.lock((-5.6, y, 5 - abs(y) * .5), (-8 - ww * (1.4 + .9 * hash1(i, 1)), y * 2 + sw, 4 - L * (1 - w * .42)), 3.1, H, (-3, 0, 5 * w + sw), .5, 'lg%d' % (i % 7), n=11, belly=.35)
    for sg in (-1, 1): f.lock((2, 6.4 * sg, 6), (2.2 - ww * .25, 7.5 * sg, -11), 2.2, H, (1.5, 1.2 * sg, 1), .5, 'fr%d' % sg, n=10, belly=.4)
    for i, (y, x, ln) in enumerate(((-4.8, 5.8, 6.4), (-2.2, 7.6, 5.0), (.4, 8.0, 6.2), (3.2, 7.0, 4.6))): f.lock((x - 2.4, y * .5, 9.6), (x + .8, y * 1.35 - .8, 8.6 - ln), 2.4, H, (2.2, 0, 1.2), .5, 'bg%d' % i, belly=.5)
    curved(f, 36, 2.6, 'blade', 'gviolet3'); curved(f, 30, 2.4, 'blade', 'gviolet3', off=offhand(f, f.P.get('ow', 20), 20)); return f

def bandit(P, detail=False):
    """a road thief: hood, masked mouth, patched leathers and a rusted chopper"""
    f = Fig(P, dict(H=.97, shoulder=13.8, head=1.12, bulk=1.04)); kit_legs(f, 'olive', 'leather', 'fur', 'tan', .9); f.torso('olive', .3); f.torso('leather', 1.1, 5, 31, group='jk')
    f.strap([(33, 36), (24, 0), (14, -46), (8, -92)], .9, 'tan', 3, out=2.0, group='bald')
    for i in range(4): q = f.on(27 - i * 4.6, 14 - i * 15, 3.0); f.spike(q + f.Rc[:, 2] * 1.6, q - f.Rc[:, 2] * 5, 1.2, 'steel', None, .6, 5, group='kn%d' % i)
    f.skirt(7, 21, 'leather', -84, 84, 1.35, 4, .8, tears=.3, teeth=5, seed=4, grow=1.8, cols=36, group='t1'); f.skirt(7, 25, 'olive', 80, 280, 1.4, 5, 1, tears=.35, teeth=6, seed=7, grow=1.4, cols=40, group='t2'); f.belt(7.5, 'tan', 3.8, 1.2, 'iron'); f.ball(f.on(5, -64, 3.4), (3, 2.5, 3.6), 'leather', group='pc')
    f.cape([f.on(33, a, 2.4) for a in (-100, -140, 180, 140, 100)], 52, 'olive', folds=4, amp=3.2, flare=2.0, tears=.45, teeth=7, seed=6, fan=.7)
    for k in 'NF': f.arm(k, 'olive', 1.02, loose=.4); f.vambrace(k, 'leather', 'tan', 1.0, 1.0); f.fist(k, 'black', axis=None if k == 'N' else f.Rc[:, 2])
    f.pauldron('N', 'leather', 'tan', 3, .98); f.fur([f.on(35, a, 2) for a in (-40, -110, 180, 110, 40)], 3.0, 'fur', 60, 4.6, seed=3)
    f.skull('skin', iris='ggold1', mood=1.2, stern=.6, detail=detail, closed=f.P['closed'], nose=False)
    hs = f.s * f.B['head']; q = interp([(z, a + .55, b, w + .4) for z, a, b, w in Fig.HEAD], np.linspace(-9.4, -1.6, 10)); zs = np.linspace(-9.4, -1.6, 10); f.loft([f.hpt(((a + b) / 2, 0, z)) for z, (a, b, w) in zip(zs, q)], f.Rh, np.stack([(q[:, 0] - q[:, 1]) / 2 + .5 * (zs < -2.6), q[:, 2]], 1) * hs, 'rust', 26, .84, 'mask')
    hood(f, 'olive', 'black', open_=.85, hollow=False, peak=.5)
    for i, y in enumerate((-3.6, -1, 2)): f.lock((5.5, y, 8.5), (8.0, y * 1.3 - 1, 3.6), 2.0, 'hairbrown', (2, 0, 1), .6, 'bg%d' % i, belly=.5)
    curved(f, 42, 4.2, 'rust', 'steel', 'iron', bend=.16); return f

def fallen(P, detail=False):
    """an adventurer who did not stay dead: grey-green skin, one light in the eyes, torn sea-green cloth, half a sword"""
    f = Fig(P, dict(H=1.0, shoulder=13.0, head=1.12, waist=.9, bulk=.94, arm=.9)); kit_legs(f, 'olive', 'leather', 'olive', 'black', .4); f.torso('olive', 0); f.torso('leather', .9, 6, 30, group='jk')
    for z in (23, 19, 15): f.strap([(z, -50), (z - 1, -20), (z, 4)], .6, 'skindead', 1.2, out=1.7, group='rb%d' % z)
    f.strap([(33, 40), (24, 6), (14, -44), (8, -92)], .8, 'black', 2.6, out=1.8, group='bald'); f.skirt(7, 27, 'sea', -180, 180, 1.4, 7, 1.2, tears=.55, teeth=11, seed=9, grow=1.4, group='tab'); f.belt(7.5, 'leather', 3.2, 1.0, 'iron')
    f.cape([f.on(33, a, 2.2) for a in (-100, -140, 180, 140, 100)], 66, 'sea', folds=4.5, amp=3.8, flare=2.4, tears=.7, teeth=9, seed=12, fan=.75)
    c, fr = f.trunk(35.5); f.torus(c + fr[:, 0] * .8, fr @ ry(16), 8.0, 8.2, 2.8, 'sea', group='sc1', rh=2.3); f.torus(c + fr[:, 2] * 2.6, fr @ ry(-8), 6.6, 6.8, 2.2, 'sea', group='sc2', rh=1.9)
    f.arm('N', 'olive', .98, fore='skindead'); f.arm('F', 'olive', .98); f.vambrace('F', 'leather', 'tan', .92); f.fist('N', 'skindead'); f.palm('F', 'skindead', curl=.6); f.pauldron('N', 'rust', 'iron', 3, .9)
    f.skull('skindead', iris='ggreen3', brow='hairgrey', glow=True, mood=.5, detail=detail, closed=0, mouth=.6); H = 'olive'; f.cap(H, .9, front=5.2, nape=-7); w = f.P['wind']; ph = f.P['ph']
    for i in range(13): a = (i / 12 - .5) * 2.9; y = math.sin(a) * 6; x = -6 * math.cos(a); f.lock((x, y, 5), (x * 1.5 - 7 * w, y * 1.45, -10 - 5 * hash1(i) + math.sin(ph + i)), 2.7, H, (-1.5, 0, 2), .55, 'hr%d' % (i % 6), n=9)
    for i, (y, ln) in enumerate(((-5, 11), (-2.4, 6), (.4, 8), (3.4, 6))): f.lock((5, y * .6, 9), (8.2 - abs(y) * .25, y * 1.2, 8 - ln), 2.2, H, (2, 0, 1), .5, 'bg%d' % i, belly=.5)
    for i in range(4): a = ph + i * 1.6; f.ball(f.chest + V(-14 + 9 * math.sin(i * 2.3), -10 + 4 * i, 8 + 8 * i + 2 * math.sin(a)), .85, 'ggreen2', group='mote%d' % i, seg=6)
    sword(f, 30, 3.0, guard='rust', bl='ash', taper=1.0, teeth=lambda t, e: (.9 * math.sin(t * 40 + e)) if t > .2 else 0); return f

def squire(P, detail=False):
    """an ash-grey squire burnt from inside: kettle hat, mail, red light in the cracks"""
    f = Fig(P, dict(H=1.0, shoulder=14.6, head=1.08, bulk=1.06)); 
    for k in 'NF': f.leg(k, 'mail', boot='ash', cuff='ash'); f.greave(k, 'ash', 'iron', r=1.05)
    f.torso('mail', .4); f.torso('ash', 1.3, 12, 32, group='cuir'); f.skirt(8, 28, 'crimson', -180, 180, 1.35, 7, 1.2, tears=.5, teeth=11, seed=3, grow=1.4, group='tab'); f.skirt(8, 36, 'crimson', -20, 20, 1.3, 1, .4, tears=.3, teeth=3, grow=3, cols=16, group='tb'); f.belt(8.5, 'leather', 3.6, 1.1, 'iron')
    for i, pts in enumerate((((28, -30), (24, -14), (21, -22), (17, -8)), ((30, 26), (25, 12), (20, 20)))): f.strap(pts, .5, 'gred2', .9, out=2.0, group='crk%d' % i)
    for k in 'NF': f.arm(k, 'mail', 1.04); f.vambrace(k, 'ash', 'iron', 1.06, 1.15); f.fist(k, 'black', axis=None if k == 'N' else f.Rc[:, 2]); f.pauldron(k, 'ash', 'iron', 3, 1.08); S = f.side[k]; o = f.Rc @ V(0, S['sg'], 0); q = S['sh'] + o * 8.6 + f.Rc[:, 2] * 2; f.tube([q + f.Rc[:, 0] * 3 + V(0, 0, 3), q + V(0, 0, .5), q + f.Rc[:, 0] * -1 - V(0, 0, 3)], .55, 'gred2', seg=5, group='pc' + k)
    f.ball(f.hpt((-.6, 0, -.6)), np.array([7.6, 6.9, 9.4]) * f.B['head'], 'void', f.Rh, 20, 'hollow'); f.cap('mail', 1.5, front=5, nape=-10, group='coif'); f.torus(f.hpt((-.6, 0, -9.4)), f.Rh @ ry(12), 7.6, 7.8, 2.2, 'mail', group='cfr', rh=2.8)
    for sg in (-1, 1): f.ball(f.hpt((7.4, 2.9 * sg, -.4)), (.8, 1.9, 1.0), 'gred3', f.Rh @ rx(-14 * sg), 8, 'ey%d' % sg)
    f.tube([f.hpt((7.8, .6, -3)), f.hpt((7.6, -1, -5)), f.hpt((6.6, .4, -7))], .5, 'gred2', seg=5, group='fcrk')
    helm(f, 'ash', CAPH, group='dome'); f.shell(f.hpt((-.4, 0, 3.6)), f.Rh, [(1.4, 9.2 * 1.08), (.3, 12 * 1.08), (-1.7, 15.4 * 1.08)], 0, 359, 1.0, 'ash', None, 34, 'brim', squash=.94); ring(f, 2.0, 14.2, -15.0, 13.8, .7, 'iron', 'brr'); f.tube([f.hpt((x, 0, z)) for x, z in ((9.4, 3.2), (7.8, 8.6), (3, 12), (-3, 12.2), (-8, 9), (-10, 3.4))], .9, 'iron', seg=6, group='comb')
    G, ax, up, nor = shield(f, HEATER, 28, 13, 'crimson', 'ash'); f.tube([G[2, 3] + nor, G[6, 6] + nor, G[9, 5] + nor, G[14, 8] + nor], .6, 'gred2', seg=5, group='scr'); f.ball(G[8, 7] + nor, 2.6, 'ash', group='boss')
    sword(f, 46, 3.2, guard='iron', bl='ash', ed='gred1', taper=.95, teeth=lambda t, e: (1.0 * abs(math.sin(t * 26 + e))) if t > .1 else 0); return f

def shade(P, detail=False):
    """what is left of a standard-bearer: a hollow robe that floats, two eyes, and the banner it will not drop"""
    f = Fig(P, dict(H=1.10, shoulder=12.6, bulk=.94, head=1.0, arm=.8)); ph = f.P['ph']; w = f.P['wind']; f.torso('black', 1.5, 6, 34)
    up = f.Rp[2, 2]; L = 62; f.skirt(12, L, 'black', -180, 180, 1.25, 7, 2.0, tears=.55, teeth=13, seed=6, grow=2.6, cols=90, rows=30, group='robe', cling=0, sway=.35 + w * .7, thick=.8); f.skirt(10, 50, 'night', 40, 320, 1.6, 6, 2.0, tears=.6, teeth=10, seed=9, grow=3.6, cols=70, group='robe2', cling=0, sway=.5 + w * .8)
    f.strap([(33, 42), (24, 6), (14, -44)], .8, 'crimson', 3.4, out=3.0, group='sash'); f.belt(11, 'leather', 2.4, 1.2, 'rust')
    f.cape([f.on(34, a, 2.4) for a in (-100, -140, 180, 140, 100)], 60, 'black', folds=4, amp=3.6, flare=2.2, tears=.6, teeth=9, seed=4, fan=.8)
    for k in 'NF':
        S = f.side[k]; f.arm(k, 'black', .9); n = 8; d = S['hand'] - S['elb']; f.loft([S['elb'] + d * t + V(0, 0, -1) * 4 * t * t for t in np.linspace(-.1, .9, n)], basis(d, V(0, 0, -1)), np.stack([np.linspace(4, 7.5, n), np.linspace(3.6, 4.6, n)], 1), 'black', 16, 1, 'slv' + k, caps=False); f.fist(k, 'ash', r=1.0) if k == 'N' else f.palm(k, 'ash', 1.4, .5)
    hood(f, 'black', 'night'); c, fr = f.trunk(35.5); f.torus(c, fr @ ry(12), 8.6, 9.6, 4.2, 'black', group='cowl', rh=3.6); f.torus(c + fr[:, 2] * 4.2, fr @ ry(6), 7.0, 7.4, 3.4, 'black', group='cowl2', rh=3.2)
    for sg in (-1, 1): f.ball(f.hpt((7.2, 2.9 * sg, .2)), (.8, 1.9, .85), 'gred3', f.Rh @ rx(18 * sg), 10, 'ey%d' % sg)
    a, b = -40, 100; shaft(f, a, b, 1.35, 'wood'); f.blade(f.wp(b), f.wd, f.Rw[:, 2], 15, [(0, 1.4), (.3, 3.4), (1, .1)], 'ash', 'steel', 1.2, 'spr'); f.ball(f.wp(b), 2.0, 'rust', group='kn')
    # the banner hangs from the shaft and blows back
    R0 = rz(f.P['yaw']); back = R0 @ V(-1, .1, 0); n, m = 24, 22; G = np.zeros((n, m, 3)); top = b - 4; H = 36
    for j in range(m):
        u = j / (m - 1); ln = 1 if u < .7 else 1
        for i in range(n):
            v = i / (n - 1); e = 34 * u * (1 - .28 * abs(math.sin(v * 9.5)) * (u > .8) - .18 * hash1(int(v * 7), 2) * u); dr = 7 * u * u * (1.1 - w); G[i, j] = f.wp(top - v * H) + back * e * (.55 + .45 * w) + V(0, 0, -1) * dr * (1 if f.wd[2] > 0 else 0) + (R0 @ V(.1, -1, 0)) * math.sin(u * 6 - ph + v) * 2.6 * u + V(0, 0, 1) * math.sin(u * 5 - ph) * 1.4 * u
    f.sheet(G, lambda i, j: 'gold' if i in (0, 1) and j < m else 'crimson', .8, 'flag'); c = G[12, 10]; e1 = norm(G[12, 14] - G[12, 6]); e2 = norm(G[8, 10] - G[16, 10]); nn = np.cross(e1, e2); nn = nn if (rz(-f.P['yaw']) @ nn)[1] < 0 else -nn
    f.torus(c + nn * 1.4, np.stack([e1, e2, np.cross(e1, e2)], 1), 6.4, 6.4, 1.0, 'gred2', 22, 'mark'); f.tube([c + nn * 1.6 + e2 * 10, c + nn * 1.6 - e2 * 10], .9, 'gred2', seg=6, group='mark2'); f.pts.update(tip=f.wp(b + 15), base=f.wp(b)); return f

def soldier(P, detail=False):
    """a soldier of the crown: white and blue, a tall spear and the crowned shield"""
    f = Fig(P, dict(H=1.0, shoulder=14.2, head=1.10)); 
    for k in 'NF': f.leg(k, 'navy', .98, boot='leather', cuff='gold'); f.greave(k, 'steel', 'gold', r=1.0)
    f.torso('mail', .3); f.torso('steel', 1.3, 17, 33, group='cuir'); f.torso('bone', 1.2, 4, 17, group='srk'); f.skirt(8, 27, lambda u, v: 'navy' if int(v * 12) % 2 else 'bone', -180, 180, 1.4, 6, .9, grow=1.4, cols=73, trim='gold', group='tab'); f.skirt(8, 33, 'navy', -17, 17, 1.3, 1, .2, grow=3, cols=14, trim='gold', group='tb'); f.belt(8.5, 'leather', 3.4, 1.0, 'gold'); f.strap([(32, 0), (18, 0)], .7, 'gold', 1.1, out=2.1, group='rg')
    for k in 'NF': f.arm(k, 'navy', 1.0); f.vambrace(k, 'steel', 'gold', 1.0, 1.1); f.fist(k, 'leather', axis=None if k == 'N' else f.Rc[:, 2]); f.pauldron(k, 'steel', 'gold', 3, 1.02)
    c, fr = f.trunk(35.5); f.torus(c, fr @ ry(10), 7.0, 7.4, 2.4, 'navy', group='sc', rh=2.4)
    f.skull('skinbrown', iris='gcyan1', brow='hairblack', mood=.8, stern=.4, detail=detail, closed=f.P['closed'], mouth=f.P['mouth']); helm(f, 'steel', CAPH, group='dome'); ring(f, 2.4, 9.7, -10.4, 8.8, .9, 'gold', 'hb'); f.tube([f.hpt((x, 0, z)) for x, z in ((9.6, 3), (8, 8.4), (3, 11.8), (-3, 12), (-8, 9), (-10.2, 3))], .9, 'gold', seg=6, group='comb')
    for sg in (-1, 1): f.shell(f.hpt((-1, 0, 2.4)), f.Rh, [(0, 8.6), (-4, 9.0), (-8.6, 7.6)], 52 * sg - 34, 52 * sg + 34, .7, 'steel', 'gold', 10, 'chk%d' % sg, .4, squash=.92) if False else f.shell(f.hpt((-2.2, 0, 2.2)), f.Rh, [(0, 8.4), (-4.5, 8.7), (-9, 7.0)], 95 * sg - 32, 95 * sg + 32, .7, 'steel', 'gold', 10, 'chk%d' % sg, .4, squash=.97)
    f.shell(f.hpt((-3, 0, 2)), f.Rh, [(0, 8.2), (-6, 9.4), (-10, 12)], 128, 232, .7, 'steel', 'gold', 16, 'nape', .4)
    G, ax, up, nor = shield(f, HEATER, 31, 14, lambda i, j: 'navy' if 4 <= j <= 9 else 'bone', 'gold', top=1.5); crown(f, G[7, 7] + nor * .8, ax, up, nor, 5.0, 'gold')
    shaft(f, -46, 52, 1.3, 'wood'); f.tube([f.wp(48), f.wp(54)], 1.9, 'gold', seg=8, group='sok'); f.blade(f.wp(53), f.wd, f.Rw[:, 2], 19, [(0, 1.5), (.28, 3.8), (.6, 2.6), (1, .1)], 'blade', 'blade', 1.3, 'spr'); f.pts.update(tip=f.wp(72), base=f.wp(50)); return f

def inquisitor(P, detail=False):
    """the crown's judge: closed helm and blue plume, white plate edged in gold, a gilded halberd"""
    f = Fig(P, dict(H=1.08, shoulder=15.2, head=1.0, bulk=1.05)); 
    for k in 'NF': f.leg(k, 'mail', boot='steel', cuff='gold'); f.greave(k, 'steel', 'gold', r=1.08)
    f.torso('mail', .3); f.torso('steel', 1.4, 11, 33, group='cuir'); f.strap([(32, 0), (12, 0)], .8, 'gold', 1.2, out=2.2, group='rg')
    for a in (-1, 1): f.strap([(31, 34 * a), (23, 24 * a), (15, 10 * a)], .6, 'gold', .8, out=2.1, group='rl%d' % a); f.skirt(9, 20, 'steel', 32 if a > 0 else -88, 88 if a > 0 else -32, 1.28, 1, .1, grow=3, cols=14, trim='gold', group='tas%d' % a, sway=0, thick=1.1)
    f.skirt(8, 40, 'navy', 30, 330, 1.5, 7, 1.4, seed=3, grow=1.6, trim='gold', group='coat'); f.skirt(8, 46, lambda u, v: 'navy' if .3 < v < .7 else 'bone', -18, 18, 1.3, 1, .3, grow=3.6, cols=18, trim='gold', group='tb'); f.belt(9, 'leather', 3.6, 1.2, 'gold')
    f.cape([f.on(33.5, a, 2.4) for a in (-100, -140, 180, 140, 100)], 82, 'navy', folds=5, amp=4.0, flare=2.6, tears=.05, teeth=6, seed=5, fan=.75, trim='gold', hem=1)
    for k in 'NF': f.arm(k, 'mail', 1.04); f.vambrace(k, 'steel', 'gold', 1.06, 1.2); f.fist(k, 'steel'); f.pauldron(k, 'steel', 'gold', 3, 1.2, drop=.95)
    c, fr = f.trunk(36); f.torus(c, fr, 6.8 * f.s, 7.0 * f.s, 1.8 * f.s, 'gold', group='gor', rh=2.6)
    helm(f, 'steel', CLOSE); slit(f, [(y, 1.0) for y in np.linspace(-5.4, 5.4, 9)], 1.5, 'void', 10.0); [f.ball(f.hpt((10.3, 2.7 * sg, 1.0)), (.8, 1.6, .75), 'ggold3', f.Rh, 8, 'ey%d' % sg) for sg in (-1, 1)]; ring(f, 3.2, 9.4, -10.4, 8.8, .75, 'gold', 'hb'); f.tube([f.hpt((x, 0, z)) for x, z in ((9.9, -7.4), (10.6, -3), (10, .2))], .8, 'gold', seg=6, group='nas'); f.tube([f.hpt((x, 0, z)) for x, z in ((9.4, 4), (7.8, 9), (3, 12), (-3, 12.2), (-8.4, 9))], 1.0, 'gold', seg=6, group='comb')
    for i in range(3): slit(f, [(-3.6, -4 - 1.6 * i), (-1.6, -4.4 - 1.6 * i)], .4, 'void', 9.5, 'br%d' % i); slit(f, [(3.6, -4 - 1.6 * i), (1.6, -4.4 - 1.6 * i)], .4, 'void', 9.5, 'bq%d' % i)
    plume(f, 'navy', (2, 1), 22)
    a, b = -44, 58; s = f.s; shaft(f, a, b, 1.35, 'navy'); [f.tube([f.wp(x - 1.4), f.wp(x + 1.4)], 2.0 * s, 'gold', seg=8, group='bd%d' % x) for x in (-12, 14, 40, 55)]; f.spike(f.wp(a), f.wp(a - 8), 2 * s, 'gold', None, 1, 5, group='but'); f.blade(f.wp(b - 2), f.wd, f.Rw[:, 2], 26 * s, [(0, 1.5 * s), (.3, 2.8 * s), (1, .1)], 'blade', 'blade', 1.2 * s, 'spr')
    X, Y, Z = f.Rw[:, 0], f.Rw[:, 1], f.Rw[:, 2]; ed = [(-9, 13.5), (-5.5, 16.2), (0, 17.4), (5.5, 16.6), (10.5, 14.4)]; c = f.wp(b - 8)
    f.sheet(np.array([[c + (X * x0 - Z * 1.5) * s, c + (X * (x0 * .75 + x1 * .25) - Z * (1.5 + (z1 - 1.5) * .5)) * s, c + (X * x1 - Z * (z1 - 1.6)) * s, c + (X * x1 * 1.05 - Z * z1) * s] for (x1, z1), x0 in zip(ed, (-4, -2, 0, 2, 4))]), lambda i, j: 'blade' if j == 2 else 'steel' if j == 1 else 'iron', 1.4 * s, 'axe'); f.spike(c + Z * 1.5 * s, c + (Z * 13 - X * 4) * s, 2.4 * s, 'steel', X * 2, .6, 7, group='hook'); f.pts.update(tip=f.wp(b + 22), base=f.wp(b - 16)); return f

def gatekeeper(P, detail=False):
    """a tower that walks: a helm like a keep with fire behind its bars, and a torn-out portcullis for a weapon"""
    f = Fig(P, dict(H=1.34, bulk=1.42, shoulder=20.5, chest=1.12, waist=1.2, hip=1.15, arm=1.5, leg=1.34, head=1.24, neck=1.2)); s = f.s
    for k in 'NF': f.leg(k, 'black', boot='iron', cuff='bronze'); f.greave(k, 'iron', 'bronze', r=1.3)
    f.torso('mail', .5); f.torso('iron', 2.0, 10, 34, group='cuir'); [f.strap([(z, -80), (z - 1.5, 0), (z, 80)], .9, 'bronze', 1.3, out=2.9, group='bn%d' % z) for z in (13, 19, 26)]; [f.ball(f.on(z, a, 3.4), 1.1, 'gold', group='rv%d%d' % (z, a)) for z in (13, 19, 26) for a in (-64, -40, -16, 16, 40, 64)]
    f.skirt(8, 40, 'wine', -180, 180, 1.35, 9, 1.8, tears=.3, teeth=12, seed=3, grow=1.6, group='tab', cols=80); [f.skirt(9, 20, 'iron', a, a + 52, 1.25, 1, .1, grow=3.4, cols=12, trim='bronze', group='fl%d' % a, sway=0, thick=1.4) for a in (-146, -88, -28, 32, 92)]; f.skirt(8, 46, 'wine', -20, 20, 1.2, 1, .4, tears=.2, teeth=3, grow=5, cols=16, trim='gold', group='tb'); f.belt(9, 'leather', 5, 1.8, 'gold')
    f.cape([f.on(33, a, 3) for a in (-96, -140, 180, 140, 96)], 78, 'wine', folds=5, amp=4, flare=1.9, tears=.4, teeth=9, seed=8, fan=.8, wind=f.P['wind'] * .8)
    for k in 'NF': f.arm(k, 'mail', 1.0); f.vambrace(k, 'iron', 'bronze', 1.56, 1.15); f.fist(k, 'iron', r=1.4, axis=None if k == 'N' else f.Rc[:, 2]); f.pauldron(k, 'iron', 'bronze', 3, 1.72, drop=.9); S = f.side[k]; q = S['sh'] + f.Rc @ V(0, S['sg'] * 6, 12) * s; [f.tube([q + f.Rc[:, 0] * x * s, q + (f.Rc[:, 0] * x + f.Rc[:, 2] * 4.5) * s], 2.1 * s, 'iron', seg=16, group='mr%s%d' % (k, x), power=.35) for x in (-5, 0, 5)]
    # the keep
    B = [(-9.5, 8.6, -8.6, 8.4), (-6, 9.0, -9.0, 8.8), (9, 8.8, -8.8, 8.6), (12, 8.9, -8.9, 8.7)]; helm(f, 'iron', B, 32)
    for z, r in ((-8.6, 1.0), (5.0, .9), (11.4, 1.2)): ring(f, z, 9.3, -9.3, 9.1, r, 'bronze', 'kb%d' % z)
    for i in range(8): t = math.radians(i * 45 + 22); q = f.hpt((8.3 * math.cos(t), 8.1 * math.sin(t), 13)); f.tube([q, q + f.Rh[:, 2] * 4.4 * s], 2.7 * s, 'iron', seg=16, group='mer%d' % i, power=.35)
    f.shell(f.hpt((0, 0, 0)), f.Rh, [(3.6 * s * 1.2, 9.05 * s * 1.24), (-5.4 * s * 1.2, 9.2 * s * 1.24)], -44, 44, .4, 'ggold2', None, 12, 'fire'); f.shell(f.hpt((0, 0, 0)), f.Rh, [(1.6 * s * 1.2, 9.25 * s * 1.24), (-3.4 * s * 1.2, 9.35 * s * 1.24)], -30, 30, .4, 'ggold4', None, 12, 'fire')
    for a in (-44, -26, -9, 9, 26, 44): t = math.radians(a); f.tube([f.hpt((9.7 * math.cos(t), 9.7 * math.sin(t), z)) for z in (4, -6)], .95 * s, 'blackiron', seg=6, group='bar%d' % a)
    f.tube([f.hpt((9.8 * math.cos(t), 9.8 * math.sin(t), -1)) for t in np.radians(np.linspace(-46, 46, 9))], .8 * s, 'blackiron', seg=6, group='barh')
    # the portcullis
    X, Y, Z = f.Rw[:, 0], f.Rw[:, 1], f.Rw[:, 2]; f.torus(f.wp(3), np.stack([X, Z, Y], 1), 5.5 * s, 5.5 * s, 1.2 * s, 'iron', 20, 'rg'); L = 66; W = 21
    for z in (-1, -.34, .34, 1): f.tube([f.wp(9, 0, z * W), f.wp(9 + L, 0, z * W)], 2.1 * s, 'wood', seg=8, group='gv%d' % (z * 10), power=.6); f.spike(f.wp(8 + L, 0, z * W), f.wp(22 + L, 0, z * W), 2.9 * s, 'steel', None, 1, 5, group='gs%d' % (z * 10), belly=.2)
    for x in (13, 34, 55, 70): f.tube([f.wp(x, -1.6, -W - 3), f.wp(x, -1.6, W + 3)], 1.9 * s, 'wood', seg=8, group='gh%d' % x, power=.6); [f.ball(f.wp(x, -3.4, z * W), 1.9 * s, 'bronze', group='gr%d%d' % (x, z * 10)) for z in (-1, -.34, .34, 1)]
    f.pts.update(tip=f.wp(80), base=f.wp(16)); return f

def knight(P, detail=False):
    """the knight from a thousand years ago: green-gold armour gone dull, a horsehair crest, blood that will not dry"""
    f = Fig(P, dict(H=1.02, shoulder=14.8, head=1.0, bulk=1.04)); w = f.P['wind']; ph = f.P['ph']
    for k in 'NF': f.leg(k, 'leather', boot='leather', cuff='bronze'); f.greave(k, 'bronze', 'gold', r=1.04)
    f.torso('leather', .3); f.torso('bronze', 1.4, 10, 33, group='cuir'); f.strap([(24, -46), (21, -20), (21, 0), (21, 20), (24, 46)], .6, 'gold', .9, out=2.0, group='pec'); f.strap([(30, 0), (12, 0)], .5, 'gold', .7, out=2.0, group='lin'); f.ball(f.on(26, 0, 2.2), (1.2, 2.6, 2.6), 'gcyan2', f.Rc, group='sun')
    [f.skirt(8, 22, 'leather', a, a + 20, 1.3, 1, .1, grow=2.2 + (i % 2) * .6, cols=8, trim='bronze', group='pt%d' % (i % 5), sway=.1) for i, a in enumerate(range(-180, 180, 24))]; f.skirt(8, 28, 'rust', -180, 180, 1.35, 8, 1.2, tears=.4, teeth=10, seed=4, grow=1, group='un'); f.belt(9, 'bronze', 3.2, 1.2, 'gold')
    for i, (z, a) in enumerate(((17, -34), (15, -22), (13, -38), (19, -24))): q = f.on(z, a, 1.9); f.ball(q, (1.3, 2.0, 2.8 + i * .4), 'crimson', f.Rc, 8, 'bl')
    f.cape([f.on(33, a, 2.4) for a in (-100, -140, 180, 140, 100)], 72, 'rust', folds=5, amp=4, flare=2.4, tears=.55, teeth=10, seed=11, fan=.8)
    for k in 'NF': f.arm(k, 'leather', 1.02); f.vambrace(k, 'bronze', 'gold', 1.02, 1.1); f.fist(k, 'leather'); f.pauldron(k, 'bronze', 'gold', 4, 1.06)
    # the helm: cheeks almost meeting over a dark T, and the crest
    helm(f, 'bronze', CLOSE); slit(f, [(y, 1.0) for y in np.linspace(-4.6, 4.6, 7)], 1.5, 'void', 9.0); f.tube([f.hpt((x, 0, z)) for x, z in ((8.9, 0), (9.3, -4), (8.0, -9))], 1.15, 'void', seg=8, group='slit'); f.tube([f.hpt((x, 0, z)) for x, z in ((9.8, 4), (10.3, -2.4))], .8, 'gold', seg=6, group='nas')
    [f.ball(f.hpt((9.6, 2.7 * sg, 1.0)), (.7, 1.3, .8), 'gcyan3', f.Rh, 8, 'ey%d' % sg) for sg in (-1, 1)]; ring(f, 3.4, 9.5, -10.5, 8.9, .7, 'gold', 'hb')
    n = 26; G = np.zeros((n, 7, 3))
    for i in range(n):
        t = math.radians(lerp(38, 205, i / (n - 1))); 
        for j in range(7): r = 10.8 + (1.6 + 7.4 * (.75 + .25 * math.sin(i * 1.9))) * j / 6; G[i, j] = f.hpt((-1 + r * math.cos(t) - .12 * w * j * j, math.sin(i * 1.3 + ph) * .10 * j, 1.0 + r * math.sin(t)))
    f.sheet(G, lambda i, j: 'gold' if j == 0 else 'crimson', 2.6, 'crest')
    s = f.s; sword(f, 50, 3.6, guard='bronze', bl='bronze', ed='steel', gw=5, taper=1.05); [f.ball(f.wp(x, -1.1, z), (3.2, .7, 1.8), 'crimson', f.Rw, 8, 'bb') for x, z in ((34, 1), (41, -1), (48, .6))]; return f

def veteran(P, detail=False):
    """an old campaigner: grey beard, green cloak, a notched greatsword nearly his own height"""
    f = Fig(P, dict(H=1.03, shoulder=15.6, head=1.08, bulk=1.12, arm=1.14, neck=1.2)); kit_legs(f, 'olive', 'leather', 'tan', 'black', .6, 'iron'); f.torso('olive', .3); f.torso('mail', 1.0, 8, 32, group='ml'); f.torso('leather', 1.7, 12, 31, group='jk'); f.strap([(33, 40), (24, 4), (14, -44), (8, -92)], 1, 'tan', 3.4, out=2.6, group='bald')
    f.skirt(8, 27, 'mail', -180, 180, 1.3, 6, .6, grow=1.6, group='mls'); f.skirt(8, 32, 'green', -26, 26, 1.3, 2, .4, tears=.3, teeth=4, grow=3, cols=18, group='tb'); f.belt(8.5, 'leather', 4, 1.3, 'bronze'); f.ball(f.on(5, -70, 4), (3, 2.6, 3.8), 'leather', group='pc')
    f.cape([f.on(33, a, 2.4) for a in (-100, -140, 180, 140, 100)], 76, 'green', folds=4.6, amp=4, flare=2.4, tears=.35, teeth=8, seed=7, fan=.8)
    for k in 'NF': f.arm(k, 'olive', 1.0, loose=.3); f.vambrace(k, 'iron' if k == 'N' else 'leather', 'tan', 1.14, 1.05); f.fist(k, 'leather', r=1.1)
    f.pauldron('N', 'steel', 'iron', 3, 1.2); f.pauldron('F', 'leather', 'tan', 3, 1.1); f.fur([f.on(35, a, 2.2) for a in (-34, -80, -130, 180, 130, 80, 34)], 3.8, 'fur', 90, 5.4, seed=5, droop=.6)
    f.skull('skin', iris='gcyan1', brow='hairgrey', mood=1.0, stern=.8, eg=1.12, detail=detail, closed=f.P['closed']); H = 'hairgrey'; f.cap(H, .9, front=5.8, nape=-7); w = f.P['wind']
    f.tube([f.hpt((f.facex(y, z, .3), y, z)) for y, z in ((-4.6, 4), (-3.6, 0), (-3.9, -4))], .35, 'lip', seg=5, group='scar')
    for i in range(13): a = (i / 12 - .5) * 2.8; y = math.sin(a) * 6; x = -6 * math.cos(a); f.lock((x * .8, y, 7), (x * 1.6 - 6 * w - 2, y * 1.35, -3 - 6 * hash1(i) + 4 * (abs(a) < .6)), 2.7, H, (-2, 0, 3), .6, 'hr%d' % (i % 6))
    for i, y in enumerate((-4, -1.4, 1.4, 4)): f.lock((4.6, y, 8.2), (-3, y * 1.5, 12.5), 2.2, H, (1.5, 0, 2.2), .6, 'ht%d' % i)
    f.ball(f.hpt((3.4, 0, -8)), np.array([4.2, 5.0, 3.6]) * 1.08, H, f.Rh, 14, 'brd')
    for i in range(11): a = (i / 10 - .5) * 2.6; y = math.sin(a) * 5.8; x = 1.2 + 6.4 * math.cos(a); f.lock((x, y, -5.4 + abs(a) * 1.7), (x * .75 + 1.2, y * .5, -17 + abs(a) * 4.6), 2.5, H, (1.6, 0, 0), .6, 'bd%d' % (i % 5), belly=.4)
    for sg in (-1, 1): f.lock((7.9, .4 * sg, -4.5), (6.2, 5.0 * sg, -8.4), 1.3, H, (1.0, 0, 1.3), .7, 'mus%d' % sg)
    s = f.s; f.tube([f.wp(-17), f.wp(6)], 1.5 * s, 'leather', seg=8, group='hilt'); f.ball(f.wp(-18.5), 2.4 * s, 'iron', group='pom'); f.tube([f.wp(7, 0, -11), f.wp(7.6), f.wp(7, 0, 11)], np.array([1.3, 2.2, 1.3]) * s, 'iron', seg=8, group='grd'); f.blade(f.wp(8), f.wd, f.Rw[:, 2], 78 * s, [(0, 4.6 * s), (.1, 4.4 * s), (.82, 4.0 * s), (.94, 2.4 * s), (1, .1)], 'blade', 'steel', 1.5 * s, 'blade', n=70, teeth=lambda t, e: -1.5 if any(abs(t - q) < .014 for q in ((.3, .52, .71) if e > 0 else (.4, .63))) else 0); f.pts.update(tip=f.wp(86), base=f.wp(16)); return f
