# The Exiled Isles (Chapter 10): the island people who would not take part in the ancient betrayal and were
# struck out of history for it; a thousand years of their own culture. White marble, sea-glass teal, pale gold,
# ivory and sky blue: serene, and proud.
#   exiled_guardian (a temple guard of the isles: white marble plate over teal, a crested helm, a tall leaf-bladed
#                    spear and a round shield shaped like a scallop shell with a sea-glass boss)
#   celestial_beast (a sacred four-legged beast of the isles: lean and lion-like, pale fur strewn with small star
#                    marks that shine, a mane of streaming sea-glass light, short swept-back gold horns, a long tail
#                    ending in a tuft of light; it pounces, and its cast is a breath of starlight)
#   wingless_seraph (a boss: a fallen celestial guardian. Pale-gold plate and torn white cloth, two ragged stumps of
#                    light where the wings were torn from its back, a cracked halo, a long thin blade)
#   ivory_dragon    (a boss: the last living dragon of the ancient world, protector of the isles. Ivory scales, a
#                    belly of pale plates, long swept gold horns and a gold-spined back, wings folded or half spread;
#                    it stands on all fours, rears to rake, bites, and breathes a beam of pale gold light)
#   seraphine       (hero, Warden: a guardian of the isles stripped of her divine status. White robes, a dimmed halo
#                    that no longer shines, a staff with a lantern hanging from its crook)
#   aerion          (hero, Vanguard: the last of an ancient order of dragon riders. Ivory dragon-scale armour, a
#                    horned riding helm, a sky-blue cape, a long lance with a dragon-fang head)
#   iona            (hero, Seer: a descendant of the island civilisation. Flowing teal garments, sea-glass jewellery
#                    and a circlet, a staff of pale coral that cradles a great pearl)
# EVERY LOOK HERE IS A PROPOSAL awaiting the author's approval (the author has not described these characters'
# appearance; colours, gear and shapes are suggestions drawn from their one-line descriptions).
# All seven are original characters drawn from scratch here. Everything faces right, like the heroes (the game
# mirrors enemies).
import math
import numpy as np
from scipy import ndimage as ndi
from kit import *
import kit, stances
from stances import F
from cast_jungle import (leg2, shag, _paw, flame, streaks, crescent, claw_marks, lights_out, portrait_at, _beast_clips,
                         path, strands, LION_POSES, _l, _ang, _unit, _clamp, _it, _hot)

def P(**kw): return kw

# ---- the colours of the isles -----------------------------------------------------------------------
MARBLE = ramp('#2a2a40', '#45465f', '#6a6c88', '#9496b0', '#bfc1d4', '#e2e3ee', '#fbfbff')      # white marble, cool shade
IVORY = ramp('#3a3029', '#5e5245', '#8a7c66', '#b4a68a', '#d8ccae', '#f0e8d0', '#fffbee')       # warm ivory
SEAG = ramp('#082a30', '#0e3e44', '#145a5c', '#20787a', '#389c98', '#62c2b4', '#a2e6d4')        # sea-glass teal
SEAGD = ramp('#061c22', '#0a2a30', '#10404a', '#185858', '#247474', '#3a9490')                  # teal cloth in shade
PGOLD = ramp('#4a3418', '#7a5a26', '#a88438', '#d0ae5a', '#ecd28a', '#fff0c4')                  # pale gold
SKY = ramp('#16264a', '#223c6a', '#32568c', '#4874ac', '#6894c8', '#94b8e0', '#c8dcf4')         # sky blue
CORALW = ramp('#4a2a34', '#74444c', '#a06a6a', '#c8948a', '#e6bcae', '#f8e0d4', '#fff6f0')      # pale coral
PEARLC = ramp('#5a5870', '#8a88a2', '#b8b6cc', '#dcdae8', '#f4f2fa', '#ffffff')
HSILVER = ramp('#2c2a44', '#46446a', '#6c6a94', '#9a98c0', '#c8c6e4', '#f0eeff')                # silver-white hair
HPALEG = ramp('#4a3a28', '#76603e', '#a48a5a', '#ccb47c', '#ecd8a6', '#fff4d8')                 # pale gold hair
HDEEP = ramp('#06080e', '#0c1220', '#142034', '#1e3048', '#2c4460', '#40607c')                  # sea-dark hair
SUITD = ramp('#0a0c16', '#121626', '#1a2036', '#242c48', '#30395a')
LEATHI = ramp('#1a1418', '#2c2228', '#44343a', '#5e4a4c', '#7a6260', '#987e74')
SEALIGHT = ramp('#5ee8d8', '#b4fff0', '#f0fffc'); SEALC = (100, 236, 216)                     # sea-glass light
STARL = ramp('#a8d8ff', '#e4f4ff', '#ffffff'); STARC = (190, 226, 255)                         # starlight
HOLY = ramp('#ffd27a', '#fff0c4', '#fffdf4'); HOLYC = (255, 222, 150)                          # the seraph's gold-white light
CLOTHW = ramp('#6a6c88', '#9496b0', '#bfc1d4', '#e2e3ee', '#fbfbff', '#ffffff')
SKINI = ramp('#4a3a40', '#7a6268', '#a88c8a', '#ccb2a8', '#e8d4c8', '#fbeee4')
DIMHALO = ramp('#6a5a3a', '#988458', '#c0ac7a', '#dccc9c')                                      # a halo with no light left

def _ps(cv): return getattr(cv, 'ps', 1.0)

def scales(sz=3.0, amp=0.16):
    """a texture of overlapping scales (in the part's own frame): each scale lit at its top, shaded at its rim"""
    def t(u, v):
        r = np.floor(v / sz); uu = u / sz + 0.5 * (r % 2); fu = uu - np.floor(uu); fv = v / sz - r
        return amp * (0.45 - fv * 0.9 - 1.4 * (fu - 0.5) ** 2)
    return t

def ring_mask(cv, c, r0, r1, t0=0.0, t1=2 * math.pi, n=36):
    out, inn = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        out.append((c[0] + math.cos(t) * r1, c[1] + math.sin(t) * r1)); inn.append((c[0] + math.cos(t) * r0, c[1] + math.sin(t) * r0))
    return cv.um([out + inn[::-1]])

def star(cv, c, r, rmp, emissive=True):
    """a four-pointed star mark"""
    a = r * 0.28
    cv.add(cv.um([[(c[0] - r, c[1]), (c[0] - a, c[1] - a), (c[0], c[1] - r), (c[0] + a, c[1] - a), (c[0] + r, c[1]), (c[0] + a, c[1] + a), (c[0], c[1] + r), (c[0] - a, c[1] + a)]]),
           rmp, line=False, emissive=emissive, cast=False)

# =====================================================================================
# shared humanoid gear
# =====================================================================================
def isle_man(cv, spec, Pz, ph=0.0):
    """the kit's figure; scale textures on the parts drawn in the spec's 'scaled' ramp; dead=1 puts the lights out"""
    f = figure(cv, spec, Pz, ph)
    sc = spec.get('scaled')
    if sc is not None:
        for p in cv.parts:
            if p['ramp'] is sc and not p.get('emissive') and p['mask'].sum() > 30 and 'tex' not in p: p['tex'] = scales(spec.get('scale_sz', 2.6), 0.15)
    if Pz.get('dead', 0) > 0.5: lights_out(cv); cv.glowa = 0
    return f

def halo(f, dim=True, r=11.5, crack=False):
    """a ring behind the head. dim: plain metal with no light (seraphine); crack: broken light (the seraph)"""
    cv = f.cv; c = f.hd(-1.6, -5.4); R0 = r * f.hs; dead = f.P.get('dead', 0) > 0.5
    if dim:
        m = ring_mask(cv, c, R0 - 1.6, R0 + 0.6)
        cv.add(m, DIMHALO, round=2, bias=0.05, noise=0.06, cast=False)
        # one last faint ember of light on its rim
        if not dead: cv.add(ring_mask(cv, c, R0 - 1.0, R0, -1.9, -1.2, 8), [DIMHALO[3], (246, 236, 200)], line=False, emissive=True, cast=False)
        return
    # broken: three arcs, a gap, one shard knocked out of line, a crack running through
    for (t0, t1, dx, dy) in [(-2.75, -0.55, 0, 0), (-0.38, 0.95, 0.8, 0.9), (1.25, 3.05, 0, 0)]:
        cc = (c[0] + dx, c[1] + dy)
        m = ring_mask(cv, cc, R0 - 1.6, R0 + 0.4, t0, t1, 14)
        cv.add(m, HOLY if not dead else [(70, 64, 60)], line=False, emissive=not dead, round=2, bias=0.1, noise=0, cast=False)
    for t in (-1.5, 2.2):
        p0 = (c[0] + math.cos(t) * (R0 - 1.4), c[1] + math.sin(t) * (R0 - 1.4)); p1 = (c[0] + math.cos(t + 0.08) * (R0 + 0.2), c[1] + math.sin(t + 0.08) * (R0 + 0.2))
        cv.add(path(cv, [p0, p1], 0.35), [(80, 60, 50)], line=False, cast=False)

def isle_helm(f, pal='armor', crest='trim', plume=None):
    """a close marble helm: a brow ridge, a cheek guard, a tall swept fin of gold along the crown"""
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(8.6, -6.4), hd(6, -11.6), hd(-1, -13.6), hd(-8.6, -11), hd(-11.4, -4), hd(-10.4, 3.4), hd(-6, 5.0), hd(-4.0, 1.4), hd(-1.2, -2.6), hd(2.6, -4.0), hd(2.4, 3.6), hd(5.0, 4.2), hd(5.6, -3.6), hd(8.8, -4.0)], 6)])
    cv.add(m, f.pal(pal), round=6, contrast=1.15, bias=-0.06, frame=f.HF, noise=0.05)
    cv.add(cv.um([[hd(9.2, -6.8), hd(9.4, -4.4), hd(-2, -3.2), hd(-2, -5.6)]]) & m, f.pal(crest), line=False, round=2, bias=-0.1, noise=0.04)
    fin = cv.um([spline([hd(5, -11.2), hd(0, -16.6), hd(-7, -18.6), hd(-15, -16.4), hd(-19, -11), hd(-11.6, -11.6), hd(-4, -12.6)], 5)])
    cv.add(fin, f.pal(crest), round=3, contrast=1.2, bias=-0.02, frame=f.HF, noise=0.04)
    for k in range(3): cv.add(path(cv, [hd(1 - k * 5, -12.6), hd(-3 - k * 5, -16.2 + k * 0.6)], 0.35) & fin, [f.pal(crest)[1]], line=False)
    if plume:
        w = f.w; b = hd(-12, -12)
        cs = [b, (b[0] - 7 + w * 3, b[1] + 3 + 1.2 * f.sn(.4)), (b[0] - 14 + w * 5, b[1] + 9 + 2 * f.sn(1.2)), (b[0] - 18 + w * 7, b[1] + 17 + 2.6 * f.sn(2))]
        cv.add(cv.um([ribbon(cs, [2.6, 3.4, 2.6, 0.3])]), f.pal(plume), round=3, bias=-0.08, noise=0.08, folds=[(1.2, 1.1, 0.1, 0)])

# =====================================================================================
# Exiled Guardian: a temple guard. Shield stance: the shell shield forward on the far arm, a tall spear in the near hand
# =====================================================================================
def w_isle_spear(f, L=58, down=30):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-down), wp(L), 1.15, 1.05), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -5, 6, L - 3): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-down, -1.6), wp(-down - 5, 0), wp(-down, 1.6)]]), f.pal('trim'), round=2, noise=0)
    blade = cv.um([spline([wp(L + 1, -1.4), wp(L + 6, -4.2), wp(L + 13, -3.6), wp(L + 24, 0), wp(L + 13, 3.6), wp(L + 6, 4.2), wp(L + 1, 1.4)], 5)])
    cv.add(blade, f.pal('steel'), round=3, contrast=1.2, bias=-0.06, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.06 * vv)
    cv.add(cv.um([[wp(L + 4, -0.45), wp(L + 18, -0.3), wp(L + 18, 0.4), wp(L + 4, 0.5)]]) & blade, f.pal('glow'), line=False, emissive=True)
    for s in (-1, 1): cv.add(cv.um([[wp(L - 1, 1.2 * s), wp(L + 4, 6.4 * s), wp(L + 2.6, 1.0 * s)]]), f.pal('trim'), round=1, bias=0.0, noise=0)
    f.points['tip'] = wp(L + 23, 0); f.reach = L + 24

@lambda fn: (setattr(fn, 'held', True), fn)[1]
def shell_shield(f, size=1.0):
    """a round shield shaped like a scallop shell, ribbed, rimmed in gold, a sea-glass boss at its hinge"""
    cv = f.cv; z = size; c = f.g2; o = (c[0] + 1, c[1] + 4 * z); R0 = 16 * z
    pts = []
    for i in range(41):
        a = math.radians(-196 + 212 * i / 40); rr = R0 * (1 + 0.045 * math.cos(13 * (a + 0.2)))
        pts.append((o[0] + math.cos(a) * rr, o[1] - 1 + math.sin(a) * rr * 1.02))
    pts += [(o[0] + 6 * z, o[1] + 3 * z), (o[0], o[1] + 4.6 * z), (o[0] - 6 * z, o[1] + 3 * z)]
    m = cv.um([pts])
    ps = _ps(cv)
    def ribs(u, v): return 0.13 * np.sin(np.arctan2(v, u) * 13 + 0.2) + 0.04 * np.sin(np.hypot(u, v) / (2.2 * ps))
    cv.add(m, f.pal('shield'), round=9, contrast=1.05, bias=-0.08, frame=cv.fr(o, 0), noise=0.05, tex=ribs)
    cv.add(m & ~ndi.binary_erosion(m, iterations=max(1, int(round(2 * ps)))), f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    ears = cv.um([[(o[0] - 9 * z, o[1] - 1), (o[0] + 9 * z, o[1] - 1), (o[0] + 7 * z, o[1] + 5 * z), (o[0] - 7 * z, o[1] + 5 * z)]])
    cv.add(ears, f.pal('trim'), round=2, bias=-0.04, noise=0.04)
    cv.add(cv.um(circles=[(o[0], o[1] + 0.6, 3.2 * z)]), SEAG, round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(o[0] + 0.6, o[1] - 0.2, 1.4 * z)]), f.pal('glow'), line=False, emissive=True)
    return m

GUARD_POSES = dict(stances.SHIELD,
    guard=dict(stances.SHIELD['guard'], grip=(-11, -38), wang=-100),
    down=dict(stances.SHIELD['down'], dead=1))

EXILED_GUARDIAN = dict(stance='shield', poses=GUARD_POSES, builder=isle_man, glowc=SEALC, glowhex='#64ecd8',
    pal=P(armor=MARBLE, cloth=SEAG, trim=PGOLD, skin='skintan', hair='hblack', steel=MARBLE, leather=LEATHI, suit=SUITD, shield=IVORY,
          wood=ramp('#1c1a22', '#2e2a34', '#48424a', '#645c62', '#82787a'), glow=SEALIGHT, eye=SEALIGHT, plume=SEAG),
    hair='bald', body=('plate', {}), tail=(True, P(pal='cloth', L=0.95)), tabard=(True, P(pal='cloth', L=0.95, marks=True)),
    weapon=(w_isle_spear, {}), mid=[shell_shield], collar=('scarf', P(pal='cloth', big=1.0)), arms='plate', pauldron='round', legs='greaves',
    face=P(eye='eye', glow=True), headgear=[lambda f: isle_helm(f, plume='plume')], belt=P(pouch=False),
    build=P(bulk=1.06, shoulders=1.08), canvas=dict(W=560, H=400, ox=250, gy=345, k=1.38),
    bg=((40, 66, 74), (14, 26, 32)), edge=(120, 220, 206))

# =====================================================================================
# Seraphine (Warden): white robes, a dimmed halo, a staff with a lantern hanging from its crook
# =====================================================================================
def w_lantern(f, L=50, down=44):
    cv, wp = f.cv, f.wp; dead = f.P.get('dead', 0) > 0.5
    cv.add(cv.ulimb(wp(-down), wp(L), 1.2, 1.1), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-down + 1, -6, 8, L - 5): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.2), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    hook = cv.um([ribbon([wp(L, 0), wp(L + 6, 1.4), wp(L + 9, 6), wp(L + 6.6, 10.6)], [1.3, 1.3, 1.2, 0.9])])
    cv.add(hook, f.pal('trim'), round=2, bias=0.0, noise=0.03)
    tipp = wp(L + 6.6, 10.6)
    # the lantern hangs straight down from the hook, swinging a little
    sw = 1.2 * f.sn(0.6) + 2 * f.w
    top = (tipp[0], tipp[1] + 1.5); c = (top[0] + sw * 0.6, top[1] + 8.5)
    cv.add(path(cv, [tipp, top], 0.3), [(120, 100, 70)], line=False, cast=False)
    cv.add(cv.um([[(c[0] - 2.2, c[1] - 7), (c[0] + 2.2, c[1] - 7), (c[0] + 3.8, c[1] - 4.6), (c[0] - 3.8, c[1] - 4.6)]]), f.pal('trim'), round=2, bias=0.02, noise=0)
    glass = cv.um([[(c[0] - 3.2, c[1] - 4.6), (c[0] + 3.2, c[1] - 4.6), (c[0] + 3.6, c[1] + 3.0), (c[0] - 3.6, c[1] + 3.0)]])
    if dead: cv.add(glass, [(70, 66, 60), (90, 84, 74)], round=2, bias=0, noise=0)
    else: cv.add(glass, f.pal('glow'), line=False, emissive=True, round=3, bias=0.05, noise=0)
    cv.add(cv.um([[(c[0] - 0.4, c[1] - 4.6), (c[0] + 0.4, c[1] - 4.6), (c[0] + 0.4, c[1] + 3), (c[0] - 0.4, c[1] + 3)]]), f.pal('trim'), line=False, cast=False)
    cv.add(cv.um([[(c[0] - 4.0, c[1] + 2.6), (c[0] + 4.0, c[1] + 2.6), (c[0] + 2.4, c[1] + 5.2), (c[0] - 2.4, c[1] + 5.2)]]), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[(c[0] - 0.6, c[1] + 5), (c[0] + 0.6, c[1] + 5), (c[0], c[1] + 7.4)]]), f.pal('trim'), round=1, noise=0)
    f.points['tip'] = c; f.reach = L + 12

def seraph_veil(f):
    """a short sheer veil from the back of the head over the shoulders"""
    cv, hd, w = f.cv, f.hd, f.w
    a = hd(-4, -10); pts = [a, hd(-10.6, -6), (a[0] - 12 + w * 3, a[1] + 14 + f.sn(.4)), (a[0] - 15 + w * 5, a[1] + 26 + 1.6 * f.sn(1.2)), (a[0] - 6 + w * 3, a[1] + 25), (a[0] - 3, a[1] + 14), hd(-2, -6)]
    cv.add(cv.um([spline(pts, 5)]), f.pal('veil', True), round=5, bias=-0.06, noise=0.06, folds=[(1.3, 0.9, 0.12, f.ph)], frame=cv.fr(a, 0))

def sash(f):
    """a sky-blue sash tied at the waist, its ends hanging"""
    cv, tor, w = f.cv, f.tor, f.w
    cv.add(cv.ulimb(tor(-7 * f.bk, -6), tor(7.4 * f.bk, -5.4), 2.6, 2.6), f.pal('sash'), round=2, bias=0.02, noise=0.05)
    k = tor(-6.4 * f.bk, -5.4)
    for i, (dx, ln) in enumerate([(-3, 16), (-0.5, 20)]):
        cs = [k, (k[0] + dx * 0.5 - w * 2, k[1] + ln * 0.5 + 0.6 * f.sn(i)), (k[0] + dx - w * 4 + f.sn(i + 1), k[1] + ln)]
        cv.add(cv.um([ribbon(cs, [1.8, 1.6, 1.3])]), f.pal('sash'), round=2, bias=-0.06, noise=0.05)

SERAPHINE = dict(stance='staff', poses=dict(stances.STAFF, down=dict(stances.STAFF['down'], dead=1)), builder=isle_man, glowc=(255, 232, 170), glowhex='#ffe8aa',
    pal=P(armor=SKY, robe=MARBLE, coat=IVORY, sleeve=MARBLE, cloth=SKY, sash=SKY, veil=MARBLE, trim=PGOLD, skin='skin', hair=HPALEG,
          wood=IVORY, steel='steel', leather=SKY, boot=IVORY, suit=SUITD, glow=ramp('#ffd890', '#fff2c8', '#fffdf2'), eye=SKY[3:]),
    hair='long', behind=[lambda f: halo(f, dim=True)], body=('robe', {}), skirt=P(pal='robe', open_coat='coat'),
    weapon=(w_lantern, {}), collar=(seraph_veil, {}), mid=[sash], arms='wide', pauldron=None, legs='feet', hand='bare',
    face=P(eye='eye'), belt=P(pouch=False, buckle=False), build=P(bulk=0.9, shoulders=0.9),
    bg=((70, 74, 100), (26, 28, 46)), edge=(236, 214, 150))

# =====================================================================================
# Aerion (Vanguard): the last dragon rider. Ivory scale armour, a horned helm, a long lance with a dragon-fang head
# =====================================================================================
def w_fang_lance(f, L=74):
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-30), wp(L), 1.35, 1.15), f.pal('wood'), round=2, bias=0.12, linec=(14, 9, 22), noise=0)
    for x0 in (-29, -10, 16, 44, L - 4): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.4), 1.9, 1.9), f.pal('trim'), round=2, bias=-0.02, noise=0)
    cv.add(cv.um([[wp(-30, -1.8), wp(-36, 0), wp(-30, 1.8)]]), f.pal('trim'), round=2, noise=0)
    # swept wing-fins at the head's collar
    for s in (-1, 1): cv.add(cv.um([spline([wp(L - 3, 1.2 * s), wp(L - 9, 7.4 * s), wp(L - 13, 9.4 * s), wp(L - 6, 5.4 * s), wp(L + 1, 1.6 * s)], 4)]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    blade = cv.um([spline([wp(L, -2.4), wp(L + 10, -3.8), wp(L + 22, -3.2), wp(L + 34, -0.6), wp(L + 22, 2.6), wp(L + 10, 3.4), wp(L, 2.4)], 5)])
    cv.add(blade, f.pal('fang'), round=4, contrast=1.25, bias=-0.04, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.06 * vv)
    cv.add(cv.um([[wp(L + 4, -0.5), wp(L + 26, -0.6), wp(L + 26, 0.3), wp(L + 4, 0.5)]]) & blade, f.pal('glow'), line=False, emissive=True)
    f.points['tip'] = wp(L + 33, -0.4); f.reach = L + 34

def rider_helm(f):
    """an open riding helm of ivory scale; two swept horns of gold off the temples like a dragon's"""
    cv, hd = f.cv, f.hd
    m = cv.um([spline([hd(8.8, -6.0), hd(6, -11.4), hd(-1, -13.4), hd(-8.6, -11), hd(-11.2, -4), hd(-10.0, 3.0), hd(-5.6, 4.4), hd(-3.8, 0.8), hd(-1.0, -3.0), hd(3.0, -4.2), hd(8.8, -4.0)], 6)])
    cv.add(m, f.pal('scale'), round=6, contrast=1.15, bias=-0.04, frame=f.HF, noise=0.04)
    cv.add(cv.um([[hd(9.2, -6.6), hd(9.4, -4.2), hd(-2, -3.0), hd(-2, -5.6)]]) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)
    for (bx, by, far) in [(0.6, -11.0, True), (-2.6, -10.0, False)]:
        cs = [hd(bx, by), hd(bx - 6, by - 4.4), hd(bx - 13, by - 5.4), hd(bx - 18.5, by - 3.2)]
        cv.add(cv.um([ribbon(cs, [2.2, 1.9, 1.2, 0.2])]), dark(PGOLD, 6, 0.72) if far else PGOLD, round=2, bias=0.02, noise=0.04)
    cv.add(cv.um([[hd(-0.4, -13), hd(1.2, -16.2), hd(2.6, -12.8)]]), f.pal('trim'), round=1, noise=0)

def rider_cape(f):
    m = cloak(f, pal='cloth', L=0.78, flow=0.75, teeth=0, shreds=False, seed=19)
    wd = max(2, int(round(2 * _ps(f.cv))))
    f.cv.add((band(m, -1, 1, wd) | band(m, 0, 1, wd)) & m, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.05)

AERION_POSES = dict(stances.POLE, down=dict(stances.POLE['down'], dead=1))
AERION = dict(stance='pole', poses=AERION_POSES, builder=isle_man, glowc=(150, 200, 255), glowhex='#96c8ff', scaled=IVORY, scale_sz=2.4,
    pal=P(armor=IVORY, scale=IVORY, cloth=SKY, trim=PGOLD, skin='skin', hair='hbrown', steel='steel', fang=PEARLC, leather=LEATHI, suit=SUITD,
          wood=ramp('#1a1420', '#2e2232', '#46343e', '#5e4a50', '#7a6264'), glow=ramp('#9cc8ff', '#dceaff', '#ffffff'), eye='hbrown'),
    cape=(rider_cape, {}), hair='short', body=('plate', P(emblem=None)), tail=(True, P(pal='cloth', L=0.9)),
    weapon=(w_fang_lance, {}), collar=('scarf', P(pal='cloth', big=1.0)), arms='plate', pauldron='lames', legs='greaves',
    face=P(eye='eye'), headgear=[rider_helm], belt=P(pouch=True),
    build=P(bulk=1.04, shoulders=1.06),
    bg=((54, 74, 112), (20, 26, 46)), edge=(200, 214, 250))

# =====================================================================================
# Iona (Seer): flowing teal garments, sea-glass jewellery and a circlet, a staff of pale coral cradling a great pearl
# =====================================================================================
def w_pearl_coral(f, L=48, down=44):
    cv, wp = f.cv, f.wp; C = f.pal('coral'); dead = f.P.get('dead', 0) > 0.5
    shaft = path(cv, [wp(-down), wp(-down * 0.5, 0.7), wp(0, -0.6), wp(L * 0.5, 0.7), wp(L, 0)], 1.25, 1.45)
    cv.add(shaft, C, round=2, bias=0.06, noise=0.12, nscale=1.4)
    for x0 in (-6, 8): cv.add(cv.ulimb(wp(x0), wp(x0 + 2.0), 1.8, 1.8), f.pal('trim'), round=2, bias=-0.02, noise=0)
    c = wp(L + 9, 0)
    # coral fingers curling up round the pearl like a cupped hand
    for pts, ws in [([wp(L - 2, 0), wp(L + 2, -5), wp(L + 8, -9.4), wp(L + 15, -8.6), wp(L + 18, -5.0)], [1.9, 1.7, 1.4, 1.0, 0.5]),
                    ([wp(L - 2, 0), wp(L + 2, 5), wp(L + 8, 9.4), wp(L + 15, 8.6), wp(L + 18, 5.0)], [1.9, 1.7, 1.4, 1.0, 0.5]),
                    ([wp(L + 3, -6), wp(L + 3, -11), wp(L + 6, -14)], [1.2, 1.0, 0.5]), ([wp(L + 3, 6), wp(L + 2.4, 11), wp(L + 5, 13.6)], [1.2, 1.0, 0.5])]:
        cv.add(cv.um([ribbon(pts, ws)]), C, round=2, bias=0.04, noise=0.08, nscale=1.6)
    pm = cv.um(circles=[(*c, 5.2)])
    if dead: cv.add(pm, PEARLC, round=4, bias=-0.1, noise=0)
    else:
        cv.add(pm, PEARLC, round=4, contrast=1.2, bias=0.06, noise=0.02, cast=False)
        cv.add(cv.um(circles=[(c[0] + 1.4, c[1] - 1.6, 1.7)]), [(255, 255, 255)], line=False, emissive=True, cast=False)
        cv.add(ring_mask(cv, c, 5.0, 5.9) & ~cv.um(circles=[(c[0] + 2, c[1] - 2, 5)]), f.pal('glow'), line=False, emissive=True, cast=False)
    # a string of small pearls and sea-glass beads hangs under the head
    h0 = wp(L - 4, 0)
    for i in range(5):
        q = (h0[0] - 0.5 * i + f.w * i * 0.8 + 0.5 * f.sn(i * 0.4), h0[1] + 2.2 + 2.1 * i)
        cv.add(cv.um(circles=[(q[0], q[1], 1.0 if i % 2 else 0.9)]), PEARLC if i % 2 == 0 else SEAG[3:], round=1, bias=0.1, noise=0)
    f.points['tip'] = c; f.reach = L + 15

def seaglass_jewels(f):
    """a circlet with a sea-glass drop on the brow, beads in the hair, an earring"""
    cv, hd = f.cv, f.hd
    cv.add(cv.um([[hd(8.2, -7.8), hd(8.4, -6.8), hd(-10.4, -4.6), hd(-10.6, -5.8)]]), PGOLD, round=1, bias=0.04, noise=0, frame=f.HF)
    cv.add(cv.um([[hd(6.4, -7.6), hd(8.0, -7.8), hd(7.6, -5.2), hd(6.6, -4.4)]]), SEALIGHT[:2] if f.P.get('dead', 0) < 0.5 else SEAG[2:4], line=False, emissive=f.P.get('dead', 0) < 0.5)
    cv.add(cv.um(circles=[(*hd(-2.0, 2.6), 0.8)]), PGOLD, line=False)
    cv.add(cv.um([[hd(-2.8, 3.4), hd(-1.2, 3.4), hd(-2.0, 6.0)]]), SEAG[4:], line=False, cast=False)
    for (x, y) in [(-9.0, 1.0), (-8.0, 5.0)]: cv.add(cv.um(circles=[(*hd(x, y), 1.1)]), SEAG[3:], round=1, bias=0.1, noise=0)

def seaglass_necklace(f):
    cv, N = f.cv, f.neck
    for i, (x, y) in enumerate([(-1.5, 6.8), (1.4, 8.6), (4.4, 9.4), (7.2, 8.2)]):
        cv.add(cv.um(circles=[(N[0] + x, N[1] + y, 1.35 if i == 2 else 1.0)]), SEAG[3:] if i != 2 else PEARLC, round=1, bias=0.12, noise=0)

def iona_hair(f):
    hair_top(f, 'long', 'hair')
    seaglass_jewels(f)

def wave_shawl(f):
    """a long sheer teal shawl over the shoulders, its ends trailing like a wave"""
    m = cloak(f, pal='cape', L=0.56, flow=0.45, teeth=3, shreds=False, seed=37)
    wd = max(1, int(round(1.4 * _ps(f.cv))))
    f.cv.add(band(m, -1, 1, wd) & m, f.pal('trim'), line=False, round=2, bias=-0.1, noise=0.04)

IONA_POSES = dict(stances.STAFF, down=dict(stances.STAFF['down'], dead=1))
IONA = dict(stance='staff', poses=IONA_POSES, builder=isle_man, glowc=SEALC, glowhex='#64ecd8',
    pal=P(armor=SEAG, robe=SEAG, sleeve=SEAG, cape=SEAG, coat=IVORY, cloth=SKY, coral=CORALW, trim=PGOLD, skin='skintan', hair=HDEEP,
          wood=CORALW, steel='steel', leather=LEATHI, boot=IVORY, suit=SUITD, glow=SEALIGHT, eye=SEAG[3:]),
    cape=(wave_shawl, {}), hair='bald', behind=[lambda f: hair_back(f, 'long', 'hair')], body=('robe', {}), skirt=P(pal='robe'),
    tabard=(True, P(pal='coat', L=0.9, marks=False)),
    weapon=(w_pearl_coral, {}), arms='wide', pauldron=None, legs='feet', hand='bare',
    headgear=[iona_hair], front=[seaglass_necklace], face=P(eye='eye'), belt=P(pouch=False, buckle=False),
    build=P(bulk=0.88, shoulders=0.88),
    bg=((30, 76, 84), (10, 28, 34)), edge=(120, 226, 206))

# =====================================================================================
# Wingless Seraph (a boss): a fallen celestial guardian. Two ragged stumps of light where the wings were, a cracked
# halo, a long thin blade. Drawn larger (k 1.88) on the kit's skeleton
# =====================================================================================
def wing_stumps(f):
    """what is left of the wings: two short torn stubs of light at the shoulder blades, shedding feathers"""
    cv = f.cv; dead = f.P.get('dead', 0) > 0.5; TL = f.TL; w = f.w
    L0 = HOLY if not dead else [(66, 60, 56), (88, 80, 72), (110, 100, 90)]
    for far, (bx, by, a0, ln) in [(True, (-1.0, -TL + 4, -122, 21)), (False, (-5.0, -TL + 6, -138, 24))]:
        b = f.tor(bx, by); a = math.radians(a0) + f.la * 0.4 + 0.05 * w
        u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
        def q(x, y): return (b[0] + u[0] * x + n[0] * y, b[1] + u[1] * x + n[1] * y)
        stub = [q(0, -5.4), q(ln * 0.55, -6.0), q(ln, -4.4)]
        # the torn end: ragged spikes of different lengths
        rs = np.random.RandomState(7 + far)
        for i in range(6):
            yy = -4.4 + 9.0 * i / 5; ext = ln + 3 + 10 * rs.rand() + 1.5 * f.sn(i + far)
            stub += [q(ln + 0.5, yy - 0.6), q(ext, yy + 0.2 * rs.randn())]
        stub += [q(ln, 4.8), q(ln * 0.5, 5.6), q(0, 4.6)]
        m = cv.um([stub])
        rmp = [tuple(int(c * (0.78 if far else 1.0)) for c in t) for t in L0]
        cv.add(m, rmp, line=False, emissive=not dead, round=3, bias=0.0, noise=0.16, nscale=2.0, dither=0.12, cast=False)
        cv.add(path(cv, [q(0, 0), q(ln * 0.9, 0.4)], 1.4, 0.8) & m, [(255, 255, 255)] if not dead else [L0[2]], line=False, emissive=not dead, cast=False)
        if not far and not dead:                                           # loose feathers of light drifting down
            for i in range(3):
                t = ((f.ph / (2 * math.pi)) * 0.6 + i / 3) % 1.0
                p = (q(ln, 0)[0] - 6 - 10 * t + 2 * math.sin(f.ph + i * 2), q(ln, 0)[1] + 4 + 26 * t)
                fa = 0.6 + 0.8 * math.sin(f.ph * 1.3 + i)
                cv.add(cv.um([ribbon([rot((-2.6, 0), fa, p), p, rot((2.6, 0), fa, p)], [0.2, 1.0 * (1.1 - 0.6 * t), 0.2])]), HOLY[:2], line=False, emissive=True, cast=False)

def seraph_hair(f): hair_back(f, 'long', 'hair')

def seraph_builder(cv, spec, Pz, ph):
    cv.ps = cv.k / 1.38
    return isle_man(cv, spec, Pz, ph)

def boss_bust(spec, k, W, H):
    """the bust a little smaller and lower, so the halo is in the picture"""
    sp = dict(spec); sp['weapon'] = None; sp.pop('mid', None)
    b = spec.get('build', {}); hy = spec.get('bust_hip', -41); kk = k * spec.get('bust_k', 0.84)
    Pz = dict(hip=(0, hy), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, hy + 22), wang=90, lead=None, off=(4, hy + 24), sway=0.25, bust=1, glow=140)
    cv = Cv(W, H); cv.ps = kk / 1.38
    cv.frame(W * 0.46, H * 0.74 - (hy - b.get('torso', 28)) * kk, kk)
    f = spec['builder'](cv, sp, Pz, 0.9)
    return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points.get('eye', f.points['head']))

_SS = stances.scaled(stances.SWORD, 1.14)
SERAPH_POSES = dict(_SS,
    guard=dict(hip=(0, -48), lean=10, footF=(22, F), footB=(-24, F), head=12, grip=(16, -46), wang=30, lead=None, off=(-8, -38), sway=0.0),
    cast=dict(_SS['cast'], head=-16),
    down=dict(_SS['down'], dead=1),
    smear_swing=(-190, -70, 0.7), smear_hit=(-110, 24, 1.0))

WINGLESS_SERAPH = dict(stance='sword', poses=SERAPH_POSES, builder=seraph_builder, glowc=HOLYC, glowhex='#ffde96', bob=0.6,
    portrait=boss_bust, bust_hip=-47, bust_k=0.8,
    canvas=dict(W=680, H=500, ox=310, gy=440, k=1.88),
    pal=P(armor=PGOLD, cloth=CLOTHW, trim=IVORY, skin=SKINI, hair=HSILVER, steel=IVORY, blade=IVORY, leather=LEATHI, suit=SUITD, legs=MARBLE, boot=PGOLD,
          glow=HOLY, eye=HOLY),
    cape=('cloak', P(pal='cloth', L=1.05, flow=0.55, teeth=10, shreds=True, seed=53)), hair='bald',
    behind=[seraph_hair, wing_stumps, lambda f: halo(f, dim=False, r=12.5)], body=('plate', P(emblem='gem')),
    tail=(True, P(pal='cloth', L=1.3)), tabard=(True, P(pal='cloth', L=1.25, marks=False)),
    weapon=('sword', P(L=82, wide=2.4, glow=True, guard=8.5, blade='blade')), collar=('scarf', P(pal='cloth', big=1.2)),
    arms='plate', pauldron='lames', legs='greaves', face=P(eye='eye', glow=True), headgear=[lambda f: hair_top(f, 'long', 'hair')],
    belt=P(pouch=False),
    build=P(torso=31, thigh=25.5, shin=25.5, uarm=16, farm=15, bulk=0.96, shoulders=1.04, head=1.16),
    render=dict(rimc=(255, 240, 200)), bg=((84, 76, 60), (28, 24, 22)), edge=(255, 226, 150))

# =====================================================================================
# Celestial Beast: a sacred beast of the isles. Lean and lion-like, pale fur strewn with star marks, a mane of streaming
# sea-glass light, short gold horns, a long tail with a tuft of light. Poses: the jungle lion's (same keys)
# =====================================================================================
CFUR = ramp('#262a44', '#3c4262', '#5a6284', '#7e88a8', '#a4aec8', '#c8d0e2', '#e6ecf6', '#fafcff')   # pale, cool fur
CBELLY = ramp('#4a5070', '#6e7896', '#96a0ba', '#bcc6da', '#dee4f0', '#f6f8fc')

def light_mass(cv, base, tongues, ph, seed, heat=1.0, layers=3, rise=0.15, RMP=None):
    """a streaming mass of light (the mane): tongues (deg, length, width) from base, rim to bright heart"""
    RMP = RMP or [SEAGD[3], SEAG[4], SEAG[5], SEALIGHT[0], SEALIGHT[1], SEALIGHT[2], (255, 255, 255)]
    if heat < 0.2:
        m = cv.um([flame(cv, base, math.radians(a), L * 0.5, wd, 0.0, seed + i, rise=rise) for i, (a, L, wd) in enumerate(tongues)])
        cv.add(m, [(60, 70, 84), (84, 96, 110), (110, 122, 136)], round=3, bias=0.0, noise=0.2, nscale=2)
        return m
    for k in range(layers):
        z = 1.0 - 0.24 * k
        m = cv.um([flame(cv, base, math.radians(a), L * z * heat, wd * z, ph + k * 0.7, seed + i * 3 + k, rise=rise) for i, (a, L, wd) in enumerate(tongues)])
        cv.add(m, RMP[0:4] if k == 0 else (RMP[2:5] if k == 1 else RMP[4:7]), line=False, emissive=True, round=3,
               bias=0.0 + 0.1 * k, noise=0.18, nscale=2.2, dither=0.14, cast=False)

def celestial_beast(cv, spec, Pz, ph=0.0):
    b = type('B', (), {})(); Fr = CFUR; FD = dark(CFUR, 8, 0.74); lit = Pz.get('lit', 1.0); heat = Pz.get('heat', 1.0)
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); mouth = Pz.get('mouth', 0.0); claws = Pz.get('claws', 0.0)
    HS = 1.15
    def hp(x, y): return rot((x * HS, y * HS), ha, G)
    ba = _ang(H, C); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    FUR = dict(noise=0.08, nscale=2.4, dither=0.05)
    mh = heat * lit; dead = Pz.get('dead', 0) > 0.5
    CLAWP = ramp('#5a4a30', '#8a7444', '#c0a464', '#ecd59a')

    def paw(pw, la, rmp, far, front):
        _paw(cv, pw, (la - math.pi / 2) * 0.7, rmp, size=0.66, claws=3 if (claws > 0.5 and front) else 0, clawL=6.0, far=far)

    def foreleg(pw, far):
        sh = bp(BL - (0 if far else 2.5), 4.5); rmp = FD if far else Fr
        el, pw = leg2(cv, sh, pw, 21, 20, 1, 8.6 if not far else 7.6, 4.2, 3.2, rmp, dict(noise=0.06), blend=not far)
        paw(pw, _ang(el, pw), rmp, far, True)
        return pw

    def hindleg(pw, far):
        hj = bp(2.0 if far else 0.0, 4.0); rmp = FD if far else Fr
        u, d = _unit(pw, hj); t = _clamp((d - 34) / 12)
        dx, dy = (1 - t) * -0.34 + t * u[0], (1 - t) * -0.94 + t * u[1]; nn = math.hypot(dx, dy) or 1
        hk = (pw[0] + dx / nn * 14.5, pw[1] + dy / nn * 14.5); hk = reach(hj, hk, 33.0); pw = reach(hk, pw, 14.6)
        kn = ik(hj, hk, 18.0, 16.0, -1)
        cv.add(cv.ulimb(hj, kn, 10.0 if not far else 8.6, 4.4), rmp, round=6, bias=-0.04, frame=cv.fr(hj, _ang(hj, kn)), line=far, **FUR)
        cv.add(cv.ulimb(kn, hk, 3.8, 2.3), rmp, round=3, bias=-0.06, noise=0.05)
        cv.add(cv.ulimb(hk, pw, 2.3, 2.3), rmp, round=2, bias=-0.06, noise=0.04)
        paw(pw, _ang(hk, pw), rmp, far, False)

    sm = Pz.get('smear')
    if Pz.get('leap'):
        streaks(cv, [(bp(-6, o), bp(-6 - ln, o + 7), wd) for (o, ln, wd) in [(-6, 40, 1.5), (3, 52, 2.0), (10, 34, 1.3)]], SEALIGHT)

    # the far side of the mane, streaming back
    light_mass(cv, hp(-5, -1), [(-160, 30, 5.0), (-140, 32, 5.4), (-118, 24, 4.8), (-178, 26, 5.0), (165, 20, 4.4)], ph + 1.3, 70, heat=mh * 0.9, layers=2)

    foreleg(Pz['fF2'], True); hindleg(Pz['fB2'], True)

    # the tail: long and fine, a tuft of light at its tip
    tb = bp(-6.0, -3.0); tv = Pz.get('tail', (-22, 18)); tc = Pz.get('tcurl', 5.0)
    tip = (tb[0] + tv[0] * 1.15 + w * 4 + 1.2 * sn(1.1), min(tb[1] + tv[1] + 1.5 * sn(2.0), -4))
    u, d = _unit(tb, tip); n = (-u[1], u[0])
    c1 = (tb[0] + (tip[0] - tb[0]) * 0.35 - n[0] * tc, tb[1] + (tip[1] - tb[1]) * 0.35 - n[1] * tc)
    c2 = (tb[0] + (tip[0] - tb[0]) * 0.7 + n[0] * tc * 0.6 + sn(0.4), tb[1] + (tip[1] - tb[1]) * 0.7 + n[1] * tc * 0.6)
    tend = (tip[0] + u[0] * 4 - n[0] * 3, tip[1] + u[1] * 4 - n[1] * 3)
    cv.add(cv.um([ribbon([tb, c1, c2, tip, tend], [2.5, 1.9, 1.5, 1.3, 1.1])]), Fr, round=3, bias=-0.04, noise=0.05)
    light_mass(cv, tend, [(-150 + 20 * sn(0.3), 11, 3.0), (-175, 9, 2.6), (-125, 8, 2.4)], ph * 1.4, 90, heat=mh * 0.9)

    # the body: deep chest, narrow waist
    waist = bp(BL * 0.5, -1.0)
    body = (cv.um(circles=[(*bp(0, 0.5), 11.4)]) | cv.ulimb(bp(0, 0), waist, 11.0, 8.8) | cv.ulimb(waist, C, 8.8, 12.8) |
            cv.um(circles=[(*bp(BL - 2, -2.5), 12.2)]) | cv.ulimb(bp(BL + 2, -3), hp(-5, 2), 10.0, 7.6))
    cv.add(body, Fr, round=9, contrast=1.05, bias=-0.04, frame=cv.fr(H, ba), **FUR)
    cv.add(band(body, 0, 1, _it(cv, 3)) & cv.ulimb(bp(2, 8), bp(BL + 4, 10), 7, 9), CBELLY[1:5], line=False, round=2, bias=0.0, noise=0.08, cast=False)
    cv.add(cv.um([spline([bp(BL - 10, -10), bp(BL - 4, -12.5), bp(BL + 2, -10), bp(BL - 2, -6), bp(BL - 9, -6)], 4)]) & body, [Fr[6]], line=False)
    # the star marks: a scatter over the back and flank, a few bright
    inner = ndi.binary_erosion(body, iterations=_it(cv, 2))
    SM = STARL if not dead else [(120, 124, 140)]
    for i, (x, y, r) in enumerate([(-4, -6, 2.6), (6, -9, 1.6), (BL * 0.4, -7, 2.2), (BL * 0.62, -10, 1.4), (BL - 8, -6, 2.0), (BL * 0.3, -1, 1.2), (2, 0, 1.4), (BL * 0.75, 0, 1.2)]):
        o = bp(x, y)
        cv.add(cv.um(circles=[(*o, r * 0.42)]) & inner, SM, line=False, emissive=not dead, cast=False)
        if r > 1.9: star(cv, o, r * 1.1, SM if dead else [STARL[0], STARL[1]], emissive=not dead)

    hindleg(Pz['fB'], False)
    pF = foreleg(Pz['fF'], False)

    # the near mane: light wrapping the neck, streaming back
    light_mass(cv, hp(-6, 4), [(-110, 22, 5.4), (-135, 28, 6.0), (-158, 30, 6.0), (178, 26, 5.6), (155, 20, 5.2), (128, 18, 5.0), (100, 16, 5.0), (75, 12, 4.4), (-85, 14, 4.4)], ph, 30, heat=mh)

    # the head: a fine muzzle, a dark nose, eyes of light, two short gold horns swept back
    for (bx, far) in [(1.0, True), (-1.6, False)]:
        cs = [hp(bx, -7.0), hp(bx - 3.4, -11.6), hp(bx - 8.4, -13.6), hp(bx - 12.6, -12.4)]
        cv.add(cv.um([ribbon(cs, [1.9, 1.6, 1.0, 0.2])]), dark(PGOLD, 6, 0.72) if far else PGOLD, round=2, bias=0.04, noise=0.04)
    jo = (3.0, 4.6); ja = mouth * 0.6
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(3, 3.6), hp(14, 3.4), jw(13, 5.0), jw(3, 5.6)]]), [(30, 26, 52), (60, 52, 90)], line=False, cast=False)
    cv.add(cv.um([spline([jw(1, 4.0), jw(8, 4.6), jw(13, 4.6), jw(13, 6.6), jw(6, 8.2), jw(0, 7.8)], 4)]), CBELLY, round=3, bias=-0.1, noise=0.04)
    if mouth > 0.3:
        cv.add(cv.um([[hp(11.6, 3.4), hp(13.0, 3.4), hp(12.2, 6.6)], [jw(10.8, 4.8), jw(12.0, 4.8), jw(11.4, 1.8)]]), [(240, 240, 250)], line=False, cast=False)
    head = cv.um(circles=[(*hp(0, -0.5), 8.4)]) | cv.um([spline([hp(2, -7), hp(9, -5.2), hp(14.6, -2.0), hp(15.4, 1.6), hp(13.6, 4.2), hp(4, 5.6), hp(-2, 7.4)], 5)])
    cv.add(head, Fr, round=6, contrast=1.05, bias=0.02, frame=cv.fr(G, ha), noise=0.05, nscale=2.2)
    muz = cv.um([spline([hp(7, -1.6), hp(13, -1.8), hp(15.4, 1.0), hp(14, 4.4), hp(8, 5.0), hp(5.6, 2.6)], 4)]) & head
    cv.add(muz, CBELLY, line=False, round=3, bias=0.02, noise=0.04)
    cv.add(cv.um([[hp(12.6, -1.8), hp(15.6, -0.8), hp(15.2, 1.2), hp(12.8, 0.4)]]), [(40, 40, 64), (70, 70, 100)], line=False, round=2)
    cv.add(cv.um([spline([hp(3.6, -6.4), hp(9.6, -4.8), hp(12.6, -2.6), hp(8, -2.8), hp(3.6, -3.6)], 4)]) & head, [Fr[3]], line=False)
    if mouth <= 0.12: cv.add(cv.um([[hp(6, 4.0), hp(14, 3.6), hp(14, 4.3), hp(6, 4.8)]]) & head, [Fr[1]], line=False)
    star(cv, hp(1.6, -5.2), 1.8, [STARL[0], STARL[1]] if not dead else [(120, 124, 140)], emissive=not dead)     # a star on the brow
    ear = cv.um([spline([hp(-5.6, -6.0), hp(-4.6, -10.4), hp(-1.4, -9.6), hp(-0.8, -6.4)], 4)])
    cv.add(ear, Fr, round=2, bias=-0.02, noise=0.04)
    cv.add(cv.um(circles=[(*hp(-2.8, -7.8), 1.2)]) & ear, [Fr[2]], line=False)
    if lit > 0.3:
        cv.add(cv.um([[hp(3.8, -3.6), hp(8.0, -3.8), hp(8.2, -1.6), hp(4.4, -1.6)]]) & head, [(20, 30, 50)], line=False)
        cv.add(cv.um([[hp(4.6, -3.4), hp(7.6, -3.6), hp(7.6, -1.9), hp(4.8, -1.8)]]) & head, SEALIGHT, line=False, emissive=True)
    else: cv.add(cv.um([[hp(3.8, -2.8), hp(8.0, -3.0), hp(8.0, -2.2), hp(3.8, -2.0)]]) & head, [Fr[1]], line=False)
    # the ruff of light framing the face
    light_mass(cv, hp(-6.5, 0.5), [(-130, 13, 3.4), (-155, 14, 3.4), (178, 12, 3.2), (150, 10, 3.0), (-105, 10, 2.8)], ph + 2.1, 50, heat=mh, layers=3)

    # the breath of starlight
    amt = Pz.get('blast', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        o = jw(14, 4.0); a0 = ha + math.radians(6); L = 24 + 46 * amt
        u = (math.cos(a0), math.sin(a0)); n = (-u[1], u[0])
        def q(x, y): return (o[0] + u[0] * x + n[0] * y, o[1] + u[1] * x + n[1] * y)
        cv.add(cv.um([[q(0, -2), q(L * 0.5, -5 - 4 * amt), q(L, -7 - 5 * amt), q(L + 4, 0), q(L, 7 + 5 * amt), q(L * 0.5, 5 + 4 * amt), q(0, 2)]]),
               _hot(STARL)[:-1], line=False, emissive=True, round=4, bias=0.1, noise=0.2, nscale=3, dither=0.18, cast=False)
        cv.add(cv.um([[q(0, -1), q(L, -2.2), q(L + 2, 0), q(L, 2.2), q(0, 1)]]), STARL[1:] + [(255, 255, 255)], line=False, emissive=True, cast=False)
        for i in range(6):
            t = ((ph / (2 * math.pi)) + i / 6) % 1.0
            star(cv, q(L * (0.35 + 0.7 * t), ((i * 7) % 11 - 5) * (1 + amt)), 1.2 + 1.4 * (1 - t), [STARL[1], STARL[2]])
        crescent(cv, q(L + 2, 0), 10, math.degrees(a0), 90, 2.4, STARL)
    if sm: claw_marks(cv, sm[0], math.radians(sm[1]), sm[2], SEALIGHT, gap=4.6)
    cv.glowc = SEALC; cv.glowa = Pz.get('glow', 115) * (0.25 + 0.75 * lit)
    if dead: lights_out(cv); cv.glowa = 0
    b.points = dict(tip=pF, hand=pF, head=G, chest=C, eye=hp(6.2, -2.6))
    return b

CELESTIAL_BEAST = dict(stance='custom', glowc=SEALC, glowhex='#64ecd8', pal=P(glow=SEALIGHT), builder=celestial_beast, poses=LION_POSES, bob=0.8,
                       clips=_beast_clips(LION_POSES), canvas=dict(W=560, H=400, ox=270, gy=350, k=1.38),
                       portrait=portrait_at(celestial_beast, dict(LION_POSES['guard'], head=2), (34, -56), 0.7, at=(0.42, 0.5)),
                       body_box=dict(top=112, w=124, cx=10, cy=58),
                       bg=((44, 60, 92), (14, 20, 36)), edge=(150, 226, 214))

# =====================================================================================
# Ivory Dragon (a boss): the last dragon of the ancient world. On all fours, ivory scales, a long neck, gold horns
# and gold back spines, wings folded (0) to spread (1); it rears and rakes, bites, and breathes a beam of gold light
# =====================================================================================
DSCALE = ramp('#3e3428', '#64563f', '#8e7e60', '#b6a682', '#d8cca6', '#eee6c8', '#faf6e4', '#fffef6')   # ivory scale
DBELLY = ramp('#4a3a2a', '#705a40', '#9a805c', '#c2a87c', '#e2cc9e', '#f6e8c4')                         # the belly's pale plates
DWING = ramp('#3a2a26', '#5e463c', '#866a56', '#ac8e74', '#ccb08e', '#e4ccaa', '#f4e4c8')               # the wing's skin
DGOLD = ramp('#3e2610', '#6a4418', '#9a6a22', '#c89434', '#e8be5a', '#fae29a', '#fff6d8')
DCLAW = ramp('#2a2420', '#4e443c', '#7a6c5c', '#a89a84', '#d6ccb4')
DBREATH = ramp('#ffbe4a', '#ffe8a0', '#fffbe8'); DBREATHC = (255, 214, 120)
DEYE = ramp('#4ab8ff', '#b8e6ff', '#f4fcff')

def dragon_wing(cv, root, t, flap, far, dead, ph, w):
    """a bat-like wing from root: t 0 folded along the back, 1 spread high; flap tips it up or down (radians)"""
    def lerp(a, b): return a + (b - a) * t
    k = 0.86 if far else 1.0
    a1 = math.radians(lerp(-78, -72)) + flap; l1 = lerp(20, 28) * k
    el = (root[0] + math.cos(a1) * l1, root[1] + math.sin(a1) * l1)
    a2 = math.radians(lerp(-202, -128)) + flap * 1.4; l2 = lerp(28, 38) * k
    wr = (el[0] + math.cos(a2) * l2, el[1] + math.sin(a2) * l2)
    fings = [(lerp(-196, -150), lerp(46, 62)), (lerp(-206, -178), lerp(40, 54)), (lerp(-218, -206), lerp(32, 44)), (lerp(-232, -232), lerp(24, 30))]
    tips = []
    for i, (fa, fl) in enumerate(fings):
        a = math.radians(fa) + flap * 1.6 + 0.04 * math.sin(ph + i)
        tips.append((wr[0] + math.cos(a) * fl * k, wr[1] + math.sin(a) * fl * k))
    attach = (root[0] - lerp(30, 40) * k, root[1] + lerp(14, 6))
    # the membrane: between the bones, each edge sagging in towards the wrist
    pts = [root, el, wr]
    edge = [wr] + tips + [attach]
    for a, b in zip(edge[1:], edge[2:]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = (wr[0] - mid[0], wr[1] - mid[1]); dl = math.hypot(*d) or 1
        sag = 0.3 * math.hypot(b[0] - a[0], b[1] - a[1])
        pts += [a, (mid[0] + d[0] / dl * sag, mid[1] + d[1] / dl * sag + 0.6 * math.sin(ph + a[0]))]
    pts += [attach]
    WR = dark(DWING, 7, 0.72) if far else DWING
    mem = cv.um([pts])
    cv.add(mem, WR, round=8, contrast=0.9, bias=-0.06, frame=cv.fr(wr, 0), noise=0.08, nscale=5, folds=[(math.atan2(tips[1][1] - wr[1], tips[1][0] - wr[0]) + math.pi / 2, 0.5, 0.08, 0)])
    BN = dark(DSCALE, 8, 0.72) if far else DSCALE
    for p0, p1, r0, r1 in [(root, el, 3.4, 2.6), (el, wr, 2.5, 2.0)] + [(wr, tp, 1.8, 0.5) for tp in tips]:
        cv.add(cv.ulimb(p0, p1, r0 * k, r1 * k), BN, round=3, bias=0.02, noise=0.05)
    # a gold claw at the wrist
    cv.add(cv.um([[(wr[0] - 1.6, wr[1]), (wr[0] + 2.4, wr[1] - 6.4), (wr[0] + 1.6, wr[1] + 0.6)]]), dark(DGOLD, 7, 0.72) if far else DGOLD, round=1, bias=0.1, noise=0)
    return mem

def ivory_dragon(cv, spec, Pz, ph=0.0):
    """pose keys: hip, off (shoulders), grip (head centre), head (deg), neck (bow of the neck), fF, fF2, fB, fB2 (paws), wing (0..1),
    flap (deg), tail (tip from root), mouth, breath, lit, dead, smear, charge"""
    b = type('B', (), {})(); lit = Pz.get('lit', 1.0); dead = Pz.get('dead', 0) > 0.5
    w = Pz.get('sway', 0.0); sn = lambda o=0.0: math.sin(ph + o)
    H, C, G = Pz['hip'], Pz['off'], Pz['grip']
    ha = math.radians(Pz.get('head', 0)); mouth = Pz.get('mouth', 0.0)
    HS = 1.3
    def hp(x, y): return rot((x * HS, y * HS), ha, G)
    ba = _ang(H, C); BL = math.hypot(C[0] - H[0], C[1] - H[1])
    def bp(x, y): return rot((x, y), ba, H)
    Sc = DSCALE; SD = dark(DSCALE, 8, 0.72)
    SK = dict(noise=0.06, nscale=3.0, dither=0.05)
    sm = Pz.get('smear'); wing = Pz.get('wing', 0.3); flap = math.radians(Pz.get('flap', 0))

    def foreleg(pw, far):
        sh = bp(BL - (2 if far else 6), 8); rmp = SD if far else Sc
        el, pw = leg2(cv, sh, pw, 26, 24, 1, 10.5 if not far else 9.4, 6.6, 5.4, rmp, dict(noise=0.06, tex=scales(3.2, 0.14)), blend=not far)
        _paw(cv, pw, (_ang(el, pw) - math.pi / 2) * 0.7, rmp, size=1.0, claws=3, clawL=6.5, far=far)
        return pw

    def hindleg(pw, far):
        hj = bp(4.0 if far else 0.0, 6.0); rmp = SD if far else Sc
        u, d = _unit(pw, hj); t = _clamp((d - 40) / 14)
        dx, dy = (1 - t) * -0.34 + t * u[0], (1 - t) * -0.94 + t * u[1]; nn = math.hypot(dx, dy) or 1
        hk = (pw[0] + dx / nn * 16, pw[1] + dy / nn * 16); hk = reach(hj, hk, 40.0); pw = reach(hk, pw, 16.2)
        kn = ik(hj, hk, 22.0, 19.0, -1)
        cv.add(cv.ulimb(hj, kn, 15.0 if not far else 13, 7.0), rmp, round=8, bias=-0.04, frame=cv.fr(hj, _ang(hj, kn)), line=far, tex=scales(3.2, 0.14), **SK)
        cv.add(cv.ulimb(kn, hk, 6.4, 4.4), rmp, round=4, bias=-0.06, noise=0.05, tex=scales(3.0, 0.12), frame=cv.fr(kn, _ang(kn, hk)))
        cv.add(cv.ulimb(hk, pw, 4.4, 4.0), rmp, round=3, bias=-0.06, noise=0.04)
        _paw(cv, pw, (_ang(hk, pw) - math.pi / 2) * 0.7, rmp, size=1.0, claws=3, clawL=5.6, far=far)

    if Pz.get('charge'):
        streaks(cv, [(bp(-10, o), bp(-10 - ln, o + 5), wd) for (o, ln, wd) in [(-16, 50, 1.8), (-2, 66, 2.4), (12, 44, 1.6)]], DBREATH)

    # the far wing, the far legs
    rootF = bp(BL - 4, -20)
    dragon_wing(cv, rootF, wing, flap, True, dead, ph, w)
    foreleg(Pz['fF2'], True); hindleg(Pz['fB2'], True)

    # the tail: long, tapering, a gold spade at its end, spines along its top
    tb = bp(-14, -2); tv = Pz.get('tail', (-70, 30))
    tip = (tb[0] + tv[0] + w * 6 + 2 * sn(1.1), min(tb[1] + tv[1] + 2 * sn(2.0), -3))
    u, d = _unit(tb, tip); n = (-u[1], u[0])
    cs = [tb, (tb[0] + (tip[0] - tb[0]) * 0.3 - n[0] * 8, tb[1] + (tip[1] - tb[1]) * 0.3 - n[1] * 8),
          (tb[0] + (tip[0] - tb[0]) * 0.65 + n[0] * 5 + sn(0.4), tb[1] + (tip[1] - tb[1]) * 0.65 + n[1] * 5), tip]
    C2 = spline(cs, 8, closed=False)
    tail = cv.um([ribbon(cs, [11, 8, 4.6, 1.6])])
    for i in range(3, len(C2) - 2, 3):                                       # spines along the top
        p0, p1 = C2[i - 1], C2[i + 1]; a = _ang(p0, p1); tt = i / len(C2); s = 4.4 * (1 - tt) + 1.6
        base = rot((0, -(10 * (1 - tt) + 1.5)), a, C2[i])
        cv.add(cv.um([[rot((-s * 0.7, 0.8), a, base), rot((-s * 0.9, -s * 1.2), a, base), rot((s * 0.5, 0.8), a, base)]]), DGOLD, round=1, bias=0.05, noise=0)
    cv.add(tail, Sc, round=6, contrast=1.05, bias=-0.04, frame=cv.fr(tb, _ang(tb, tip)), tex=scales(3.0, 0.14), **SK)
    cv.add(band(tail, 0, 1, _it(cv, 3)) & tail, DBELLY[1:5], line=False, round=2, bias=0.0, noise=0.05, cast=False)
    ta = _ang(C2[-3], tip)
    cv.add(cv.um([[rot((-2, 0), ta, tip), rot((4, -6), ta, tip), rot((13, 0), ta, tip), rot((4, 6), ta, tip)]]), DGOLD, round=2, bias=0.04, noise=0.03)

    # the body: a broad haunch, a deep chest, the belly slung between
    body = (cv.um(circles=[(*bp(-2, 0), 20)]) | cv.ulimb(bp(0, 2), C, 19, 21) | cv.um(circles=[(*bp(BL, -2), 22)]) |
            cv.um([spline([bp(4, 8), bp(BL * 0.5, 24 + 0.5 * sn()), bp(BL, 20), bp(BL, 4), bp(6, 2)], 5)]))
    cv.add(body, Sc, round=13, contrast=1.05, bias=0.0, frame=cv.fr(H, ba), tex=scales(3.6, 0.15), **SK)
    bel = band(body, 0, 1, _it(cv, 5)) & cv.ulimb(bp(-2, 16), bp(BL + 8, 18), 14, 14)
    cv.add(bel, DBELLY, line=False, round=3, bias=0.0, noise=0.05, cast=False)
    for i in range(7):                                                         # the belly plates' seams
        x = -2 + i * (BL + 10) / 7
        cv.add(path(cv, [bp(x, 8), bp(x - 1.5, 30)], 0.4) & bel, [DBELLY[1]], line=False)
    for i in range(6):                                                         # gold spines along the back
        x = -10 + i * (BL + 8) / 6; s = 5.2 + 1.6 * math.sin(i * 1.3)
        base = bp(x, -19 - 2.4 * math.sin(math.pi * i / 5))
        cv.add(cv.um([[rot((-s * 0.8, 1.6), ba, base), rot((-s * 0.9, -s * 1.3), ba, base), rot((s * 0.5, 1.6), ba, base)]]), DGOLD, round=2, bias=0.05, noise=0.03)

    # the neck: a bowed column of scale from the chest to the head, spines down its top, plates under it
    nb = bp(BL + 8, -6); bow = Pz.get('neck', (6, -6))
    mid = ((nb[0] + G[0]) / 2 + bow[0], (nb[1] + G[1]) / 2 + bow[1])
    NC = spline([nb, mid, hp(-6, 2)], 10, closed=False); m = len(NC)
    neck = np.zeros((cv.H, cv.W), bool)
    for i in range(m - 1):
        r0 = 15 - 8.5 * i / (m - 1); r1 = 15 - 8.5 * (i + 1) / (m - 1)
        neck |= cv.ulimb(NC[i], NC[i + 1], r0, r1)
    for i in range(2, m - 2, 3):
        a = _ang(NC[i - 1], NC[i + 1]); r = 15 - 8.5 * i / (m - 1); s = 3.0 + 2.4 * (1 - i / m)
        base = rot((0, -r + 1.0), a, NC[i])
        cv.add(cv.um([[rot((-s, 0.8), a, base), rot((-s * 1.4, -s * 1.3), a, base), rot((s * 0.5, 0.8), a, base)]]), DGOLD, round=1, bias=0.05, noise=0)
    cv.add(neck, Sc, round=8, contrast=1.05, bias=-0.03, frame=cv.fr(nb, _ang(nb, G)), tex=scales(3.0, 0.15), **SK)
    nbel = np.zeros_like(neck)
    for i in range(m - 1):
        a = _ang(NC[i], NC[i + 1]); r = 15 - 8.5 * i / (m - 1)
        nbel |= cv.ulimb(rot((0, r * 0.55), a, NC[i]), rot((0, r * 0.55), a, NC[i + 1]), r * 0.5, r * 0.45)
    nbel &= neck
    cv.add(nbel, DBELLY, line=False, round=3, bias=0.0, noise=0.05, cast=False)
    for i in range(1, m - 1, 2):
        a = _ang(NC[i - 1], NC[i + 1]); r = 15 - 8.5 * i / (m - 1)
        cv.add(path(cv, [rot((-1, 0), a, NC[i]), rot((-2.4, r), a, NC[i])], 0.4) & nbel, [DBELLY[1]], line=False)

    hindleg(Pz['fB'], False)

    # the near wing over the back
    rootN = bp(BL - 9, -17)
    dragon_wing(cv, rootN, wing, flap, False, dead, ph, w)

    raised = Pz.get('paw_front', 0) > 0.5
    if not raised: pF = foreleg(Pz['fF'], False)

    # the head: a long wedge, heavy brow, a jaw that opens, two long swept gold horns and a frill of small ones
    for (bx, by, far) in [(1.5, -7.6, True), (-1.5, -6.8, False)]:
        cs = [hp(bx, by), hp(bx - 6, by - 5.4), hp(bx - 14, by - 7.6), hp(bx - 22, by - 5.0), hp(bx - 26, by - 0.6)]
        cv.add(cv.um([ribbon(cs, [2.6, 2.3, 1.7, 1.0, 0.2])]), dark(DGOLD, 7, 0.72) if far else DGOLD, round=2, bias=0.04, noise=0.04, frame=cv.fr(G, ha))
    jo = (2.0, 3.6); ja = mouth * 0.62
    def jw(x, y): return hp(*rot((x - jo[0], y - jo[1]), ja, jo))
    if mouth > 0.12:
        cv.add(cv.um([[hp(2, 2.6), hp(21, 2.4), jw(20, 4.4), jw(2, 5.0)]]), [(54, 20, 18), (100, 40, 30)], line=False, cast=False)
        if mouth > 0.4: cv.add(cv.um([[hp(4, 3.4), hp(12, 3.0), jw(11, 4.0), jw(4, 4.6)]]), [(255, 220, 140), (255, 246, 210)], line=False, emissive=not dead, cast=False)
    jaw = cv.um([spline([jw(-2, 3.0), jw(8, 3.8), jw(19, 3.8), jw(20, 5.6), jw(9, 7.8), jw(-2, 7.4)], 4)])
    cv.add(jaw, DBELLY, round=3, bias=-0.08, noise=0.04)
    if mouth > 0.3:
        teeth = [[hp(x, 2.4), hp(x + 1.1, 2.4), hp(x + 0.5, 4.8)] for x in (8, 12, 16, 19)] + [[jw(x, 3.8), jw(x + 1.1, 3.8), jw(x + 0.5, 1.6)] for x in (10, 15)]
        cv.add(cv.um(teeth), [(240, 234, 214)], line=False, cast=False)
    skull = cv.um(circles=[(*hp(-1, -0.6), 8.4)]) | cv.um([spline([hp(0, -7.6), hp(10, -6.0), hp(19, -3.6), hp(23.4, -1.0), hp(23, 2.6), hp(12, 3.0), hp(0, 5.6)], 5)])
    cv.add(skull, Sc, round=6, contrast=1.1, bias=-0.02, frame=cv.fr(G, ha), noise=0.05, tex=scales(2.6, 0.1))
    cv.add(cv.um([spline([hp(-1, -8.4), hp(8.4, -7.4), hp(10.6, -5.0), hp(6, -4.0), hp(0, -5.4)], 4)]), Sc, round=3, bias=0.08, noise=0.04)     # the brow ridge
    cv.add(cv.um([[hp(20.6, -2.2), hp(22.4, -1.6), hp(21.8, -0.4), hp(20.2, -0.8)]]) & skull, [Sc[1]], line=False)                       # the nostril
    if mouth <= 0.12: cv.add(cv.um([[hp(2, 2.6), hp(21, 2.0), hp(21, 2.8), hp(2, 3.6)]]) & (skull | jaw), [Sc[1]], line=False)
    for (x, y, s) in [(-6, -2, 3.4), (-7, 2.6, 3.0), (-5, 6, 2.4)]:                                                                          # the frill
        o = hp(x, y); cv.add(cv.um([[rot((0, -1.2), ha, o), rot((-s * 1.6, -0.4), ha, o), rot((0, 1.2), ha, o)]]), DGOLD, round=1, bias=0.05, noise=0)
    if lit > 0.3:
        cv.add(cv.um([[hp(5.0, -4.6), hp(9.0, -4.4), hp(9.2, -2.4), hp(5.2, -2.6)]]) & skull, [(20, 14, 12)], line=False)
        cv.add(cv.um([[hp(6.0, -4.4), hp(8.8, -4.2), hp(8.8, -2.7), hp(6.2, -2.8)]]) & skull, DEYE, line=False, emissive=True)
    else: cv.add(cv.um([[hp(5.0, -3.6), hp(9.0, -3.4), hp(9.0, -2.6), hp(5.0, -2.8)]]) & skull, [Sc[1]], line=False)

    if raised: pF = foreleg(Pz['fF'], False)

    # the breath: a beam of gold-white light from the open jaws
    amt = Pz.get('breath', 0.0) * _clamp((Pz.get('glow', 115) - 120) / 115.0)
    if amt > 0.05:
        o = hp(22, 3.4); a0 = ha + math.radians(10); L = 30 + 80 * amt
        u = (math.cos(a0), math.sin(a0)); n = (-u[1], u[0])
        def q(x, y): return (o[0] + u[0] * x + n[0] * y, o[1] + u[1] * x + n[1] * y)
        cv.add(cv.um([[q(0, -3), q(L * 0.4, -7 - 5 * amt), q(L, -9 - 6 * amt), q(L + 6, 0), q(L, 9 + 6 * amt), q(L * 0.4, 7 + 5 * amt), q(0, 3)]]),
               _hot(DBREATH)[:-1], line=False, emissive=True, round=5, bias=0.1, noise=0.22, nscale=4, dither=0.2, cast=False)
        cv.add(cv.um([[q(0, -1.6), q(L, -3.4), q(L + 4, 0), q(L, 3.4), q(0, 1.6)]]), DBREATH[1:] + [(255, 255, 255)], line=False, emissive=True, cast=False)
        for i in range(1 + int(2 * amt)): crescent(cv, q(L + 4 - 10 * i, 0), 14 - 2 * i, math.degrees(a0), 100, 3.0, DBREATH)
    if sm: claw_marks(cv, sm[0], math.radians(sm[1]), sm[2], DBREATH, gap=6.5)
    cv.glowc = DBREATHC; cv.glowa = Pz.get('glow', 115) * (0.25 + 0.75 * lit)
    if dead: lights_out(cv); cv.glowa = 0
    b.points = dict(tip=hp(22, 3), hand=pF, head=G, chest=C, eye=hp(7.4, -3.4))
    return b

def DZ(**kw):
    d = dict(head=0, mouth=0.1, sway=0.0, lit=1.0, wing=0.3, flap=0, breath=0.0, neck=(6, -6), tail=(-72, 28)); d.update(kw); return d

DRAGON_POSES = dict(
    guard=DZ(hip=(-40, -58), off=(18, -62), grip=(74, -122), head=14, fF=(38, -3), fF2=(26, -3), fB=(-36, -3), fB2=(-48, -3), wing=0.35, mouth=0.15),
    wind=DZ(hip=(-46, -56), off=(-6, -98), grip=(36, -150), head=-8, neck=(-6, -4), paw_front=1, fF=(26, -96), fF2=(14, -80), fB=(-34, -3), fB2=(-48, -3),
            wing=0.95, flap=-10, mouth=0.8, sway=0.6, tail=(-76, 30)),
    swing=DZ(hip=(-36, -58), off=(12, -86), grip=(66, -126), head=6, paw_front=1, fF=(66, -64), fF2=(48, -56), fB=(-30, -3), fB2=(-44, -3),
             wing=0.9, flap=6, mouth=0.9, sway=-0.5, smear=((70, -62), 60, 40)),
    hit=DZ(hip=(-28, -56), off=(28, -56), grip=(96, -74), head=26, neck=(4, -16), fF=(64, -3), fF2=(50, -3), fB=(-24, -3), fB2=(-38, -3),
           wing=0.55, flap=8, mouth=1.0, sway=-1.1, smear=((96, -40), 80, 46)),
    back=DZ(hip=(-36, -58), off=(22, -62), grip=(80, -116), head=16, fF=(44, -3), fF2=(32, -3), fB=(-30, -3), fB2=(-44, -3), wing=0.45, mouth=0.4, sway=-0.4),
    cast=DZ(hip=(-42, -58), off=(14, -68), grip=(70, -116), head=-6, neck=(0, -10), fF=(36, -3), fF2=(24, -3), fB=(-36, -3), fB2=(-50, -3),
            wing=1.0, flap=-6, mouth=1.0, breath=1.0, sway=0.4),
    hurt=DZ(hip=(-46, -58), off=(6, -72), grip=(40, -124), head=-34, neck=(-8, -4), fF=(30, -12), fF2=(26, -3), fB=(-42, -3), fB2=(-54, -3),
            wing=0.7, flap=12, mouth=0.7, sway=1.2),
    dash=DZ(hip=(-34, -52), off=(24, -54), grip=(86, -92), head=12, neck=(6, -10), fF=(66, -14), fF2=(50, -4), fB=(-72, -12), fB2=(-58, -4),
            wing=0.6, flap=10, mouth=0.4, sway=-1.4, charge=1, tail=(-74, 14)),
    block=DZ(hip=(-44, -54), off=(10, -56), grip=(46, -100), head=30, neck=(-4, -6), fF=(34, -3), fF2=(22, -3), fB=(-38, -3), fB2=(-50, -3),
             wing=0.8, flap=24, mouth=0.5),
    kneel=DZ(hip=(-40, -36), off=(16, -34), grip=(70, -64), head=30, neck=(6, -10), fF=(46, -3), fF2=(34, -3), fB=(-24, -3), fB2=(-36, -3),
             wing=0.2, flap=14, mouth=0.2, lit=0.6, tail=(-72, 32)),
    down=DZ(hip=(-44, -18), off=(14, -18), grip=(86, -14), head=14, neck=(4, -6), fF=(70, -4), fF2=(60, -8), fB=(6, -4), fB2=(-2, -8),
            wing=0.05, flap=8, mouth=0.1, lit=0.0, dead=1, tail=(-74, 14)),
)

IVORY_DRAGON = dict(stance='custom', glowc=DBREATHC, glowhex='#ffd678', pal=P(glow=DBREATH), builder=ivory_dragon, poses=DRAGON_POSES, bob=1.0,
                    clips=_beast_clips(DRAGON_POSES), canvas=dict(W=900, H=600, ox=440, gy=540, k=1.56),
                    portrait=portrait_at(ivory_dragon, dict(DRAGON_POSES['guard'], head=6), (80, -122), 0.8, at=(0.40, 0.52)),
                    body_box=dict(top=200, w=220, cx=14, cy=100),
                    bg=((86, 74, 56), (28, 24, 20)), edge=(250, 214, 130))

CAST = dict(exiled_guardian=EXILED_GUARDIAN, celestial_beast=CELESTIAL_BEAST, wingless_seraph=WINGLESS_SERAPH, ivory_dragon=IVORY_DRAGON,
            seraphine=SERAPHINE, aerion=AERION, iona=IONA)
