# heroes.py: the cast, one function each: the figure's design, built on a pose.
import math
import numpy as np
from geo import *
from body import Fig

def ronan(P, detail=False, sky=False):
    """the young swordsman: spiky black hair, a crimson scarf that becomes a torn cape, dark leathers, a long straight blade"""
    f = Fig(P, dict(H=1.0, shoulder=13.6, head=1.13)); s = 1.0; ph = f.P['ph']
    for k in 'NF':
        f.leg(k, 'night', loose=.5, boot='leather', cuff='tan')
        S = f.side[k]; c, d = S['ank'], S['knee'] - S['ank']
        for t in (.28, .52): fr = basis(d, S['Rf'][:, 0]); f.torus(c + d * t + fr[:, 0] * .5, fr, 5.0, 4.8, .7, 'black', rh=1.0, group='bs%s%d' % (k, int(t * 9)))
        f.shell(S['knee'] + S['Rf'][:, 0] * .6, basis(norm(S['knee'] - S['ank']), S['Rf'][:, 0]), [(4.6, 3.4), (2, 5.6), (-2, 5.8), (-5, 4.6)], -80, 80, .8, 'iron', 'black', 14, 'kp' + k)
    f.torso('night', 0.0)
    # a fitted leather jerkin, laced, with a crossing strap and layered tassets
    f.torso('leather', .9, 3, 31, group='jerkin')
    for a, b in ((-24, -8), (24, 8)): f.strap([(31, a), (22, a * .8), (12, b), (4, b * .6)], .7, 'tan', 1.3, out=1.6, group='lace%d' % a)
    f.strap([(33, 42), (26, 8), (17, -32), (9, -78), (6, -120)], .9, 'black', 3.0, out=1.9, group='bald'); q = f.on(23.5, -3, 2.9); f.ball(q, 1.5, 'steel', group='bbk')
    f.skirt(7, 21, 'night', -76, -22, 1.32, 3, .5, tears=.18, teeth=3, seed=4, grow=2.0, cols=20, trim='leather', group='tasN'); f.skirt(7, 21, 'night', 22, 76, 1.32, 3, .5, tears=.18, teeth=3, seed=5, grow=2.0, cols=20, trim='leather', group='tasF')
    f.skirt(7, 24, 'night', 100, 260, 1.35, 5, 1.0, tears=.3, teeth=6, seed=7, grow=1.5, cols=40, group='tasB')
    f.belt(7.5, 'leather', 3.6, 1.2, 'gold'); f.belt(5.0, 'black', 1.8, .9, tilt=-1.5, group='belt2')
    f.ball(f.on(5, -66, 3.2), (2.6, 2.2, 3.2), 'leather', group='pouch'); f.ball(f.on(7, -66, 3.8), (2.7, 2.2, 1.2), 'tan', group='pflap')
    for k in 'NF':
        S = f.side[k]; f.arm(k, 'night', .98, loose=.3)
        f.vambrace(k, 'leather', 'tan', .96, 1.05); f.fist(k, 'leather') if k == 'N' or f.P.get('two') else f.fist(k, 'leather', axis=f.Rc[:, 2])
    f.pauldron('N', 'iron', 'steel', 3, .92); f.pauldron('F', 'iron', 'steel', 2, .86)
    # the scarf: two thick turns round the neck, then the cape
    c, fr = f.trunk(35.5); R = fr @ ry(14); f.torus(c + fr[:, 0] * .6, R, 8.2, 8.6, 3.3, 'crimson', group='sc1', rh=2.7); f.torus(c + fr[:, 2] * 3.2 + fr[:, 0] * .5, fr @ ry(-9) @ rx(6), 6.9, 7.2, 2.9, 'crimson', group='sc2', rh=2.4)
    f.torus(c - fr[:, 2] * 2.4 + fr[:, 0] * 1.2, fr @ ry(22) @ rx(-7), 9.4, 10.0, 2.4, 'crimson', group='sc3', rh=2.2)
    top = [f.on(33, a, 2.6) for a in (-108, -140, 180, 140, 108)]
    f.cape(top, 76, 'crimson', folds=4.6, amp=4.4, flare=3.0, tears=.46, teeth=9, seed=3, fan=.85)
    tail = f.trunk(35)[0] - f.Rc[:, 0] * 7 + f.Rc[:, 1] * -3; f.cape([tail - f.Rc[:, 1] * 2.5, tail + f.Rc[:, 1] * 2.5], 50, 'crimson', wind=min(1.05, f.P['wind'] + .32), folds=1, amp=2.0, flare=3.0, tears=.3, teeth=3, seed=8, cols=12, group='tail', curl=1.5)
    f.skull('skin', iris='gred1', mood=1.1, stern=.5, detail=detail, mouth=f.P.get('mouth', 0), closed=f.P.get('closed', 0))
    # hair: a close cap and swept spikes; the wind lifts them
    f.cap('hairblack', .9, front=5.2, nape=-6.5); w = f.P['wind'] * 1.6; sw = math.sin(ph) * .5
    L = [((-3, -5, 6), (-13, -9, 11), 3.4), ((-3, 0, 8.5), (-14, -1, 15), 3.8), ((-3, 5, 6), (-13, 9, 11), 3.4), ((0, -3, 9), (-7, -5, 18.5), 3.6), ((0, 3, 9), (-6, 6, 18), 3.4), ((3, -1, 9), (0, -2, 19), 3.3), ((4, 3, 8.5), (5, 6, 16.5), 3.0), ((4, -4, 8), (3, -9, 16), 3.2),
         ((-6, -4, 2), (-16.5, -7, 3.5), 3.6), ((-6, 0, 3), (-17.5, 0, 6), 3.8), ((-6, 4, 2), (-16, 7, 3), 3.6), ((-6, -3, -3), (-14, -5, -5), 3.2), ((-6, 3, -3), (-14, 5, -5), 3.2), ((-6, 0, -4), (-14.5, 0, -8), 3.2), ((-1, -6, 4), (-7, -12.5, 7), 3.0), ((-2, -6.4, 0), (-8, -10.5, -3), 2.8), ((-1, 6.4, 3), (-7, 12, 6), 3.0)]
    for i, (a, b, r) in enumerate(L): f.lock(a, (b[0] - w, b[1], b[2] + sw + .4 * math.sin(ph + i)), r, 'hairblack', (0, 0, 1.6), .7, 'hr%d' % i)
    for i, (y, z, x, ln) in enumerate(((-5.4, 5.6, 5.2, 6.2), (-2.9, 6.8, 7.4, 4.6), (-.3, 7.4, 8.0, 6.6), (2.1, 7.0, 7.8, 4.4), (4.8, 5.8, 6.1, 6.4))): f.lock((x - 2.2, y * .8, z + 1.8), (x + .9 - w * .25, y * 1.12 - .7, z - ln + sw * .5), 2.3, 'hairblack', (2.0, 0, 1.6), .55, 'bg%d' % i, belly=.45)
    for sg in (-1, 1): f.lock((1.2, 6.4 * sg, 5), (1.2 - w * .3, 7.4 * sg, -4.6), 1.9, 'hairblack', (1, sg * .8, 0), .6, 'sd%d' % sg)
    # the sword
    hot = f.P.get('hot', 0); bl, ed = ('ggold2', 'ggold4') if sky else ('gred3', 'gred2') if hot else ('blade', 'blade'); L0 = 62
    f.tube([f.wp(-9), f.wp(3.6)], 1.25, 'leather', seg=8, group='hilt'); f.ball(f.wp(-9.8), 1.9, 'gold', group='pom')
    f.tube([f.wp(4.0, 0, -7.5), f.wp(4.6, 0, -3.5), f.wp(4.2), f.wp(4.6, 0, 3.5), f.wp(4.0, 0, 7.5)], [1.0, 1.3, 1.9, 1.3, 1.0], 'gold', seg=8, group='guard')
    f.blade(f.wp(5), f.wd, f.Rw[:, 2], L0, [(0, 3.2), (.1, 2.7), (.8, 2.5), (.93, 1.8), (1, .1)], bl, ed, 1.0, 'blade')
    f.pts.update(tip=f.wp(5 + L0), base=f.wp(8)); return f

def emblem(f, P0, ax, up, nor, r, mat, group):
    """the kingdom's three-pronged mark"""
    q = lambda x, y: P0 + ax * x * r + up * y * r + nor * .5
    f.tube([q(0, -1.25), q(0, 1.3)], .75, mat, seg=6, group=group)
    for sg in (-1, 1): f.tube(bez([q(sg * .12, -.35), q(sg * .75, -.2), q(sg * .72, .95)], 8), .68, mat, seg=6, group=group)
    f.tube([q(-.42, -.75), q(.42, -.75)], .6, mat, seg=6, group=group)

def lys(P, detail=False):
    """the seer: long white hair, lilac skin, eyes of light; a white mantle over navy robes, and a staff that holds a small star"""
    f = Fig(P, dict(H=.985, shoulder=11.0, fem=1.3, waist=.80, chest=.86, hip=.98, arm=.82, leg=.86, head=1.13, neck=.8, bulk=.94)); ph = f.P['ph']; w = f.P['wind']
    for k in 'NF': f.leg(k, 'navy', boot='leather', cuff='gold')
    f.torso('navy', .2)
    f.torso('bone', 1.0, 12, 32, group='bodice'); f.strap([(32, -30), (24, -13), (14, -5)], .8, 'gold', 1.0, out=1.9, group='tr1'); f.strap([(32, 30), (24, 13), (14, 5)], .8, 'gold', 1.0, out=1.9, group='tr2')
    f.skirt(9, 66, 'navy', flare=1.95, folds=7, amp=1.6, seed=2, grow=.8, trim='gold', cols=80, hem=1, sway=w * .35)
    f.skirt(9.5, 63, 'bone', 42, 318, 2.2, folds=6, amp=1.8, seed=5, grow=1.7, trim='gold', cols=76, group='coat', sway=w * .7)
    c0 = f.on(9, 0, 1.6); f.skirt(9, 50, 'violet', -13, 13, 1.9, 1, .3, grow=2.8, cols=12, trim='gold', group='sash', hem=1, sway=w * .3)
    f.belt(10, 'leather', 3.4, 1.0, 'gold'); f.belt(7.2, 'gold', 1.0, .8, tilt=-2.5, group='chain')
    # the mantle: a long white cloak with a fur-soft collar
    top = [f.on(33.5, a, 1.8) for a in (-86, -130, 180, 130, 86)]
    f.cape(top, 84, lambda u, v: 'bone', folds=5.4, amp=4.4, flare=2.3, tears=.06, teeth=5, seed=6, trim='gold', hem=1, fan=.7)
    f.shell(f.trunk(29)[0], f.trunk(31)[1], [(6.5, 6.0), (4.0, 10.2), (0, 13.2), (-6, 14.4)], 28, 332, .8, 'bone', 'gold', 30, 'capelet', .6)
    c, fr = f.trunk(36); f.fur([f.on(35.5, a, 1.0) for a in (24, 70, 120, 180, 240, 290, 336)], 2.4, 'furwhite', 46, 3.2, seed=4, droop=.2); f.ball(f.on(32.5, 0, 1.8), (1.9, 1.9, 1.9), 'gcyan3', group='brooch'); f.torus(f.on(32.5, 0, 1.6), np.stack([fr[:, 1], fr[:, 2], fr[:, 0]], 1), 2.4, 2.4, .55, 'gold', group='brr')
    for k in 'NF':
        S = f.side[k]; f.arm(k, 'navy', .95); d = norm(S['hand'] - S['elb']); fr = basis(d, V(0, 0, -1))
        n = 9; cen = [S['elb'] + (S['hand'] - S['elb']) * t + V(0, 0, -1) * 3.2 * t * t for t in np.linspace(-.1, .92, n)]          # wide sleeves
        f.loft(cen, fr, np.stack([np.linspace(3.6, 6.8, n) + np.linspace(0, 1, n) ** 2 * 2.5, np.linspace(3.5, 4.6, n)], 1), lambda i, j: 'gold' if i == n - 2 else 'bone', 18, 1, 'slv' + k, caps=False)
        f.fist(k, 'skinlilac', r=.84) if k == 'N' else f.palm(k, 'skinlilac')
    f.skull('skinlilac', iris='gcyan3', brow='hairwhite', mood=.1, fem=1, glow=True, detail=detail, closed=f.P.get('closed', 0), mouth=f.P.get('mouth', 0))
    f.cap('hairwhite', 1.0, front=5.6, nape=-7.5); ww = w * 7; H = 'hairwhite'
    for i in range(13):                                                                     # the long fall down the back, blown out
        y = (i - 6) * 1.05; L = 36 + 9 * hash1(i, 3); sw = 1.6 * math.sin(ph + i * .7); f.lock((-5.6 - .2 * abs(y) * -.6, y, 5 - abs(y) * .5), (-9 - ww * (1.5 + .9 * hash1(i, 1)), y * 2.2 + sw, 4 - L * (1 - w * .42)), 3.1, H, (-3 - ww * .1, 0, 5 * w + sw), .5, 'lg%d' % (i % 7), n=12, belly=.35)
    for sg in (-1, 1): f.lock((2.4, 6.3 * sg, 6), (3.0 - ww * .25, 7.4 * sg, -17), 2.2, H, (1.5, 1.2 * sg, 1), .5, 'fr%d' % sg, n=10, belly=.4); f.lock((.6, 6.8 * sg, 5), (-.5 - ww * .4, 8.4 * sg, -13), 2.3, H, (.5, 1.2 * sg, 1), .5, 'fs%d' % sg, n=10)
    for i, (y, x, ln) in enumerate(((-4.4, 6.0, 5.6), (-1.8, 7.8, 5.2), (.9, 8.0, 4.4), (3.6, 6.8, 5.4))): f.lock((x - 2.6, y * .5, 9.4), (x + .8, y * 1.35, 9 - ln - 1.2), 2.4, H, (2.2, 0, 1.2), .5, 'bg%d' % i, belly=.5)
    for sg in (-1, 1): f.lock((1, 5.5 * sg, 8.2), (6.8, 3.0 * sg, 8.0), .8, 'gold', (3, 1.6 * sg, .5), .8, 'circ%d' % sg)          # a thin circlet
    f.ball(f.hpt((8.4, 0, 7.6)), (.9, 1.0, 1.4), 'gcyan3', group='gem')
    # the staff: a ringed star
    a, b = -46, 52; f.tube([f.wp(x, 0, .5 * math.sin(x * .11)) for x in np.linspace(a, b, 24)], np.linspace(1.0, 1.35, 24), 'wood', seg=8, group='staff')
    for x in (-10, 10, 40): f.tube([f.wp(x - 1.2), f.wp(x + 1.2)], 1.8, 'gold', seg=10, group='stb%d' % x)
    f.tube([f.wp(a - 2.5), f.wp(a + 4)], [.4, 1.7], 'gold', seg=8, group='stf'); c = f.wp(b + 11); X, Z = f.Rw[:, 0], f.Rw[:, 2]; fr = np.stack([X, Z, np.cross(X, Z)], 1)
    f.torus(c, fr, 9.5, 9.5, .95, 'gold', 34, 'ring'); f.torus(c, fr, 6.4, 6.4, .5, 'gold', 26, 'ring2')
    for i in range(8): t = math.radians(i * 45); d = X * math.cos(t) + Z * math.sin(t); f.spike(c + d * 9, c + d * (15.5 if i % 2 == 0 else 12.4), 1.15, 'gold', None, 1, 5, group='ray%d' % i)
    f.ball(c, 3.6, 'gcyan3', group='star'); f.ball(c - V(0, 3, 0), 1.8, 'gcyan4', group='starc')
    for i in range(4): t = math.radians(i * 90); d = X * math.cos(t) + Z * math.sin(t); f.spike(c + d * 2, c + d * (8.2 + math.sin(ph * 2 + i)), 1.0, 'gcyan2', None, .5, 5, group='sg')
    f.pts.update(tip=c, base=f.wp(b)); return f

def baird(P, detail=False):
    """the wall: a broad, bearded veteran in heavy iron, a fur mantle, a kite shield as tall as his chest and a flanged mace"""
    f = Fig(P, dict(H=1.02, bulk=1.36, shoulder=18.6, chest=1.12, waist=1.16, hip=1.12, arm=1.42, leg=1.28, head=1.12, neck=1.5)); ph = f.P['ph']
    for k in 'NF': f.leg(k, 'black', boot='blackiron', cuff='bronze'); f.greave(k, 'iron', 'bronze', r=1.22)
    f.torso('black', 0)
    f.torso('iron', 1.4, 11, 33, group='cuir'); f.strap([(33, 0), (22, 0), (12, 0)], .8, 'bronze', 1.6, out=2.2, group='ridge')
    for z in (14, 18): f.belt(z, 'blackiron', .7, .6, tilt=1, group='ln%d' % z) if False else f.strap([(z, -70), (z - 1.5, 0), (z, 70)], .5, 'bronze', .8, out=1.9, group='ln%d' % z)
    f.skirt(8, 30, 'wine', -180, 180, 1.3, 8, 1.2, tears=.16, teeth=11, seed=3, grow=1.4, group='tab')
    for a0, a1 in ((-88, -34), (-30, 30), (34, 88), (92, 178), (182, 268)): f.skirt(9, 17, 'iron', a0, a1, 1.28, 1, .1, seed=1, grow=3.0, cols=14, trim='bronze', group='fld%d' % a0, thick=1.2, sway=0)
    f.skirt(8, 36, 'violet', -17, 17, 1.25, 1, .3, tears=.1, teeth=3, grow=4.0, cols=14, trim='gold', group='tabard')
    f.belt(9, 'leather', 5.0, 1.6, 'gold'); f.ball(f.on(6, -75, 5), (3.6, 3.0, 4.4), 'leather', group='pch')
    f.cape([f.on(33, a, 2.4) for a in (-100, -140, 180, 140, 100)], 64, 'wine', folds=4, amp=3.0, flare=1.7, tears=.22, teeth=7, seed=4, wind=f.P['wind'] * .8, fan=.8)
    f.fur([f.on(35, a, 2.4) for a in (-28, -70, -120, 180, 120, 70, 28)], 5.0, 'furbrown', 120, 6.4, seed=5, droop=.7)
    for k in 'NF': f.arm(k, 'black', 1.0); f.vambrace(k, 'iron', 'bronze', 1.42, 1.1); f.fist(k, 'leather', r=1.32, axis=None if k == 'N' else f.Rc[:, 2]); f.pauldron(k, 'iron', 'bronze', 3, 1.5)
    f.skull('skin', iris='ggold1', brow='hairbrown', mood=.95, stern=.8, eg=1.08, detail=detail, closed=f.P.get('closed', 0), mouth=0)
    f.cap('hairbrown', .9, front=6.2, nape=-6); H = 'hairbrown'
    for i in range(15): a = (i / 14 - .5) * 2.5; y = math.sin(a) * 5.6; x = -2 - 4.5 * math.cos(a); f.lock((x * .5 + 1.5, y, 8.4 - abs(y) * .3), (x * 2.0 - 1.5 - 1.5 * hash1(i), y * 1.3, 9 + 3 * hash1(i, 2) - abs(a) * 7), 2.7, H, (0, 0, 2.6), .6, 'hb%d' % (i % 6))
    for i, y in enumerate((-4.2, -1.6, 1.2, 4)): f.lock((4.5, y, 8.4), (-1.5, y * 1.4, 13.2 - abs(y) * .4), 2.3, H, (1.5, 0, 2.4), .6, 'ht%d' % i)
    # the beard: a full mass, then locks
    f.ball(f.hpt((3.4, 0, -8.2)), np.array([4.3, 5.2, 3.7]) * f.B['head'], H, f.Rh, 14, 'brd')
    for i in range(13): a = (i / 12 - .5) * 2.6; y = math.sin(a) * 6.0; x = 1.2 + 6.4 * math.cos(a); f.lock((x, y, -5.6 + abs(a) * 1.7), (x * .80 + 1.4, y * .66, -14.5 + abs(a) * 3.6 - 1.2 * hash1(i)), 2.5, H, (1.6, 0, 0), .6, 'bd%d' % (i % 5), belly=.4)
    for sg in (-1, 1): f.lock((7.9, .4 * sg, -4.5), (6.5, 4.8 * sg, -7.4), 1.35, H, (1.0, 0, 1.3), .7, 'mus%d' % sg)
    # the mace
    f.tube([f.wp(-12), f.wp(30)], 1.6, 'leather', seg=8, group='haft'); f.tube([f.wp(12), f.wp(33)], 1.9, 'bronze', seg=8, group='haft2'); f.ball(f.wp(-13), 2.5, 'bronze', group='pom')
    c = f.wp(38); X = f.wd; Y = f.Rw[:, 1]; Z = f.Rw[:, 2]; f.ball(c, 3.9, 'steel', group='mh')
    for i in range(7): t = 2 * math.pi * i / 7; d = Y * math.cos(t) + Z * math.sin(t); f.sheet(np.array([[c + X * x + d * r0, c + X * x + d * r1] for x, r0, r1 in ((-7.5, 1.5, 2.6), (-3, 2, 8.4), (2.5, 2, 8.8), (6.5, 1.5, 3))]), 'steel', 1.2, 'fl%d' % i)
    f.spike(f.wp(43), f.wp(50), 2.2, 'gold', None, 1, 5, group='mt')
    # the kite shield, square to the foe
    S = f.side['F']; sy, sp = f.P.get('shield', (-34, 4)); Rs = rz(sy) @ ry(sp); nor, ax, up = Rs[:, 0], Rs[:, 1], Rs[:, 2]; c = S['hand'] + nor * 5.5 + up * f.P.get('sup', 0); hgt, wid = 32, 16.5
    ts = np.linspace(0, 1, 22); prof = interp([(0, .86), (.08, .97), (.3, 1.0), (.55, .80), (.8, .42), (.95, .1), (1, .01)], ts)[:, 0]; us = np.linspace(-1, 1, 15); G = np.zeros((22, 15, 3))
    for i, t in enumerate(ts):
        for j, u in enumerate(us): top = 2.6 * (1 - abs(u)) * (1 - t) ** 4; G[i, j] = c + up * (hgt * (.52 - t) + top) + ax * u * wid * prof[i] + nor * (4.6 * (1 - u * u * .95) - .5 * abs(t - .4) * 4)
    f.sheet(G, lambda i, j: 'violet', 1.6, 'shield'); rim = [*G[0, :], *G[1:, -1], *G[::-1, 0][:-1]]; f.tube(np.array(rim) + nor * .5, 1.45, 'steel', seg=8, group='srim')
    m = us.size // 2; emblem(f, G[8, m] + nor * 1.0, ax, up, nor, 8.4, 'steel', 'semb')
    for i, j in ((1, 2), (1, 12), (10, 1), (10, 13)): f.ball(G[i, j] + nor * 1.2, 1.1, 'gold', group='riv%d%d' % (i, j))
    f.pts.update(tip=f.wp(46), base=f.wp(12)); return f

def varric(P, detail=False, sword='sun'):
    """the Returner: a hood with nothing in it but two red eyes, a mantle of pale fur, black plate edged in gold,
    a cape burning to crimson at its torn hem, and Skybreaker"""
    f = Fig(P, dict(H=1.36, bulk=1.06, shoulder=17.0, chest=1.05, arm=1.08, leg=1.08, head=1.04)); s = f.s; ph = f.P['ph']; w = f.P['wind']
    for k in 'NF': f.leg(k, 'black', boot='blackiron', cuff='gold'); f.greave(k, 'blackiron', 'gold', r=1.05)
    f.torso('black', 0); f.torso('blackiron', 1.2, 10, 33, group='cuir')
    for a in (-1, 1): f.strap([(33, 34 * a), (26, 20 * a), (20, 4 * a), (14, 0)], .7, 'gold', .8, out=1.9, group='tr%d' % a); f.strap([(17, 80 * a), (13, 30 * a), (11, 0)], .7, 'gold', .7, out=1.9, group='tl%d' % a)
    f.ball(f.on(22, 0, 2.0), (1.4, 2.0, 2.4), 'gred2', group='heart')
    f.skirt(8, 46, 'black', 18, 342, 1.5, 7, 1.5, tears=.4, teeth=11, seed=3, grow=1.4, group='coat')
    f.skirt(8, 52, 'night', -19, 19, 1.35, 1, .3, tears=.12, teeth=1, seed=2, grow=3.0, cols=16, trim='gold', group='tabard', hem=1)
    for a in (-1, 1): f.skirt(8, 27, 'blackiron', 28 * a if a > 0 else -86, 86 if a > 0 else -28, 1.25, 1, .2, seed=2, grow=3.2, cols=14, trim='gold', group='tas%d' % a, sway=.1, thick=1.2)
    for i in range(3): c = f.on(8, 0, 4) - V(0, 0, 1) * (13 + i * 9) * s; 
    f.belt(9, 'leather', 4.0, 1.4, 'gold'); f.belt(6, 'gold', .9, .8, tilt=-2, group='chain')
    burn = lambda u, v: 'crimson' if u + .13 * math.sin(v * 23) + .10 * math.sin(v * 51 + 2) > .56 else 'violet' if u + .1 * math.sin(v * 17 + 1) > .50 else 'black'
    f.cape([f.on(33.5, a, 2.2) for a in (-104, -140, 180, 140, 104)], 84, burn, folds=5, amp=4.2, flare=3.1, tears=.55, teeth=12, seed=9, cols=84, rows=44, fan=.85)
    for i, y in enumerate((-6, 6)): q = f.trunk(34)[0] - f.Rc[:, 0] * 9 * s + f.Rc[:, 1] * y * s; f.cape([q - f.Rc[:, 1] * 3 * s, q + f.Rc[:, 1] * 3 * s], 66 - i * 12, 'crimson', wind=min(1.1, w + .3 + .1 * i), folds=1, amp=2.4, flare=2.6, tears=.45, teeth=3, seed=8 + i, cols=14, group='tl%d' % i, curl=1.4, fan=.2)
    f.fur([f.on(35, a, 3.4) for a in (-20, -60, -110, 180, 110, 60, 20)], 4.6, 'furwhite', 150, 7.6, seed=5, droop=.45)
    for k in 'NF':
        f.arm(k, 'black', 1.0); f.vambrace(k, 'blackiron', 'gold', 1.08, 1.15); f.fist(k, 'leather', axis=None if k == 'N' or f.P.get('two') else f.Rc[:, 2]); f.pauldron(k, 'blackiron', 'gold', 3, 1.12, drop=1)
        S = f.side[k]; q = S['sh'] + f.Rc[:, 2] * 5 * s; f.fur([q + f.Rc[:, 0] * -6 * s, q + f.Rc @ V(0, S['sg'] * 5, 1.5) * s, q + f.Rc[:, 0] * 6 * s], 3.6, 'furwhite', 34, 6.6, seed=7 + S['sg'], droop=.75, group='fs' + k)
    c, fr = f.trunk(37); f.torus(c + fr[:, 0] * 1.5 * s, fr @ ry(16), 7.4 * s, 7.6 * s, 2.6 * s, 'crimson', group='sc', rh=2.4 * s)
    hood(f, 'wine', 'black')
    for sg in (-1, 1):                                                                      # two slits, slanting in
        for m, dx, r in (('gred0', 6.0, (.8, 2.7, 1.25)), ('gred2', 6.5, (.8, 2.2, .8)), ('gred4', 7.0, (.6, 1.2, .42))): f.ball(f.hpt((dx, 3.0 * sg, .5)), np.array(r) * s * (1 if detail else 1.25), m, f.Rh @ rx(20 * sg), 10, 'eye%d%s' % (sg, m))
    iron_sword(f) if sword == 'iron' else skybreaker(f, sword == 'broken'); return f

def skybreaker(f, broken=False, L=84):
    """a sun for a guard, and a blade of light with a sawn edge"""
    X, Y, Z = f.Rw[:, 0], f.Rw[:, 1], f.Rw[:, 2]; s = f.s; fr = np.stack([X, Z, Y], 1)
    f.tube([f.wp(-13), f.wp(5)], 1.5 * s, 'leather', seg=8, group='hilt'); f.spike(f.wp(-12), f.wp(-19), 2.4 * s, 'gold', None, 1, 6, group='pom'); c = f.wp(13)
    f.torus(c, fr, 9.2 * s, 9.2 * s, 1.35 * s, 'gold', 34, 'sun'); f.torus(c, fr, 5.4 * s, 5.4 * s, .8 * s, 'gred1' if broken else 'ggold2', 24, 'sun2'); f.ball(c, 3.1 * s, 'gred3' if broken else 'ggold4', group='core')
    for i in range(12):
        t = math.radians(i * 30 + 15); d = X * math.cos(t) + Z * math.sin(t)
        if math.cos(t) > .8: continue
        f.spike(c + d * 9 * s, c + d * (17.5 if i % 2 else 13.4) * s, 1.7 * s, 'gold', None, .8, 5, group='ry%d' % i)
    for sg in (-1, 1): f.tube(bez([c + Z * sg * 8 * s, c + X * 4 * s + Z * sg * 15 * s, c + X * 13 * s + Z * sg * 13.5 * s], 9), np.linspace(1.7, .4, 9) * s, 'gold', seg=8, group='horn%d' % sg)
    saw = lambda t, e: (max(0, 1 - ((t * 11 + (.4 if e > 0 else 0)) % 1) * 1.25) * 3.6 * (1 - t) ** .5 if .1 < t < .92 else 0) * s
    b = f.wp(20); f.blade(b, X, Z, L, [(0, 4.6 * s), (.12, 6.0 * s), (.5, 4.9 * s), (.85, 3.2 * s), (1, .1)], *(('gviolet2', 'gred2') if broken else ('ggold2', 'ggold1')), 1.6 * s, 'edge', teeth=saw, n=90)
    f.blade(b - V(0, .9, 0) * s, X, Z, L * .95, [(0, 2.8 * s), (.12, 3.9 * s), (.5, 3.0 * s), (.85, 1.8 * s), (1, .1)], *(('gviolet4', 'gviolet3') if broken else ('ggold4', 'ggold3')), 2.2 * s, 'edge2', n=40)
    f.pts.update(tip=f.wp(20) + X * L, base=f.wp(24))

def iron_sword(f, L=88):
    """the blade Varric carries when Skybreaker is not his"""
    s = f.s; f.tube([f.wp(-13), f.wp(5)], 1.5 * s, 'leather', seg=8, group='hilt'); f.ball(f.wp(-14), 2.6 * s, 'iron', group='pom'); f.tube([f.wp(6.5, 0, -13), f.wp(7.5, 0, -5), f.wp(7), f.wp(7.5, 0, 5), f.wp(6.5, 0, 13)], np.array([1.4, 1.8, 2.6, 1.8, 1.4]) * s, 'gold', seg=8, group='guard')
    f.blade(f.wp(8), f.wd, f.Rw[:, 2], L, [(0, 5.2 * s), (.1, 4.6 * s), (.7, 4.0 * s), (.9, 2.8 * s), (1, .1)], 'blade', 'steel', 1.7 * s, 'blade'); f.pts.update(tip=f.wp(8) + f.wd * L, base=f.wp(14))

def hood(f, mat, rim, open_=0.0, hollow=True, peak=1.0):
    """a cowl round the head; open_ draws it back to show the face"""
    s = f.s * f.B['head'] / 1.04; n, m = 20, 26; G = np.zeros((n, m, 3))
    if hollow: f.ball(f.hpt((-.4, 0, -.5)), np.array([6.2, 6.6, 8.6]) * s, 'void', f.Rh, 20, 'hollow')
    for i in range(n):
        t = i / (n - 1)                                                                     # 0 at the opening, 1 at the back of the head
        x = lerp(8.6 - 4.6 * open_, -13.5, t ** 1.1); r = interp([(0, .76 + .20 * open_), (.12, .90 + .08 * open_), (.4, 1.0), (.75, .80), (.93, .40), (1, .05)], [t])[0, 0]; zc = .2 - 1.0 * t + 5.0 * max(0, t - .55) / .45
        for j in range(m):
            a = lerp(-250, 70, j / (m - 1)); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); cr = 1 + .07 * math.sin(a * .11 + t * 9) * min(1, t * 4) * (1 - t); ca *= cr; sa *= cr; pk = max(sa, 0) ** 6
            G[i, j] = f.hpt((x + (1 - t) ** 2 * (pk * 4.4 * peak - max(-sa, 0) * 3.4), 8.9 * r * ca * (1 - .18 * max(sa, 0) ** 2), zc + (12.2 if sa > 0 else 10.6) * r * sa + pk * (1 - t) * .8))
    f.sheet(G, mat, 1.3 * s, 'hood'); f.tube(G[0], .75 * s, rim, seg=8, group='hrim')
