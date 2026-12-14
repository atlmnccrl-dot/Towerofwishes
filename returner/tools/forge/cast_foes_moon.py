# Inside the Moon: a white void, where everyone who bought their way back from death ends up.
#   pale_echo (a faceless afterimage of a swordsman, fraying into motes)
#   first_returner (the first who ever came back: gaunt, in bleached wrappings, a cracked plain crown, an old sword)
#   echo_king (the king before his returns: the same crown, armour and great sword, clean and golden)
from kit import *
import stances
from stances import F

def P(**kw): return kw

def with_keys(S, **per_pose):
    """a stance with more values in some poses: with_keys(S, hurt=dict(fade=0.3), ...)"""
    out = dict(S)
    for name, kv in per_pose.items(): out[name] = dict(S[name], **kv)
    return out

def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def _union(cv, emissive=False):
    A = np.zeros((cv.H, cv.W), bool)
    for p in cv.parts:
        if bool(p.get('emissive')) == emissive: A |= p['mask']
    return A

def _mote(cv, c, r, ramp_):
    """a square mote of light, r units across (drawn on the pixel grid, so it stays a clean square)"""
    x, y = cv.T(c); x, y = int(round(x)), int(round(y)); n = max(1, int(round(r * cv.k)))
    m = np.zeros((cv.H, cv.W), bool)
    if 1 <= x < cv.W - n - 1 and 1 <= y < cv.H - n - 1: m[y:y + n, x:x + n] = True
    cv.add(m, ramp_, line=False, emissive=True, cast=False, noise=0)

WHITE = ramp('#d8e4ff', '#f2f6ff', '#ffffff')

# =====================================================================================
# Pale Echo: the afterimage of a swordsman. No face, no colour; its trailing edge comes apart
# =====================================================================================
E_COAT = ramp('#4a4880', '#6e6ca2', '#9896c2', '#bcbbdc', '#dad9ee', '#f0effa', '#ffffff')       # the jerkin, the legs
E_CLOTH = ramp('#5c5a92', '#8280b2', '#acaad0', '#cecde6', '#e8e7f5', '#f8f8fe', '#ffffff')      # scarf, cloak, sleeves, hair
E_SKIN = ramp('#7674a6', '#a2a0c8', '#c8c7e2', '#e4e3f3', '#f6f5fd', '#ffffff')                  # the blank face, the hands
E_DARK = ramp('#34325e', '#4c4a7e', '#6a689c', '#8e8cba', '#b2b0d4', '#d2d1e8')                  # straps, boots
E_SUIT = ramp('#302e58', '#444272', '#5e5c90', '#7e7cac', '#a09ec6')
E_TRIM = ramp('#5a5888', '#8684b0', '#b0aed2', '#d6d5ec', '#f2f1fb', '#ffffff')
E_STEEL = ramp('#4a4878', '#6e6c9c', '#9a98c0', '#c6c5e0', '#eae9f6', '#ffffff')

def blank_head(f):
    """no face: a smooth blank where it was, under the hair it still remembers"""
    cv, hd = f.cv, f.hd; S = f.pal('skin')
    m = cv.um([spline([hd(2, -8.4), hd(5.6, -6.6), hd(7.8, -3.4), hd(8.3, -0.8), hd(9.2, 1.5), hd(8.4, 3.0), hd(8.4, 4.8), hd(6.8, 8.1), hd(2, 8.5), hd(-2.6, 5.6), hd(-4.2, 0), hd(-2.2, -6)], 6)])
    cv.add(m, S, round=7, contrast=0.85, bias=-0.02, noise=0.02, frame=f.HF)
    cv.add(cv.um([spline([hd(3.6, -3.0), hd(8.4, -3.4), hd(8.6, -0.8), hd(6, 0.2), hd(3.4, -0.6)], 4)]) & m, [S[2]], line=False)          # the hollow where the eyes were
    cv.add(cv.um([spline([hd(-1, 3.6), hd(4, 6.6), hd(6.6, 8.4), hd(2, 8.8), hd(-2.8, 5.8)], 4)]) & m, [S[1]], line=False)                # under the jaw
    hair_top(f, 'short', 'hair')

def nape_wisp(f):
    """a strand off the nape that streams back and comes apart"""
    hair_back(f, 'wisp', 'hair')

def w_palesword(f, L=58, wide=2.7, lit=True):
    """a plain sword; while the echo lasts, its edges are light"""
    cv, wp = f.cv, f.wp
    cv.add(cv.ulimb(wp(-7), wp(2), 1.3, 1.3), f.pal('leather'), round=2, bias=0.1, noise=0)
    cv.add(cv.um(circles=[(*wp(-8.4, 0), 2.1)]), f.pal('trim'), round=2, noise=0)
    cv.add(cv.um([[wp(2, -6.5), wp(4.4, -6.5), wp(5.2, 6.5), wp(2.8, 6.5)]]), f.pal('trim'), round=2, bias=-0.04, noise=0)
    pts = [wp(4.6, -wide), wp(L * 0.5, -wide * 0.95), wp(L * 0.86, -wide * 0.8), wp(L + 6, 0), wp(L * 0.9, wide * 0.7), wp(L * 0.5, wide), wp(4.6, wide)]
    m = cv.um([spline(pts, 5)]) | cv.um([[wp(4.6, -wide), wp(4.6, wide), wp(9, wide), wp(9, -wide)]])
    cv.add(m, f.pal('steel'), round=4, contrast=1.2, bias=0.0 if lit else -0.2, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.05 * vv)
    if lit:
        core = ndi.binary_erosion(m, iterations=1) & cv.um([[wp(6, -wide), wp(L - 2, -wide), wp(L - 2, wide), wp(6, wide)]])
        cv.add(m & ~core, f.pal('glow'), line=False, emissive=True, round=2, bias=0.15, noise=0)
    f.points['tip'] = wp(L + 5, 0); f.reach = L + 6

def echo(cv, spec, Pz, ph):
    """the kit's figure, then: its trailing edge frays into blocks, motes drift off it, streaks of light hang behind it.
    pose keys: fade (0..1: how far it has come apart), dim (1: its light is out), gather (1: light gathers at the sword's tip)"""
    fade = Pz.get('fade', 0.0); dim = Pz.get('dim', 0.0) > 0.5; bust = Pz.get('bust'); k = cv.k
    sp = spec
    if dim and spec.get('weapon'): sp = dict(spec, weapon=(w_palesword, P(lit=False)))
    f = figure(cv, sp, Pz, ph)
    GL = f.pal('glow'); H, W = cv.H, cv.W
    A = _union(cv)
    if not A.any(): return f
    yy, xx = np.mgrid[0:H, 0:W]
    d = ndi.distance_transform_edt(A)
    cx = cv.T((f.hip[0], 0))[0]
    lying = abs(f.la) > 1.0
    tr = np.clip((cx - 3 * k - xx) / (30 * k), 0, 1)                         # how far behind the body
    if lying or bust: tr = tr * 0 + (0.25 if lying else 0.0)
    low = np.clip((yy - (cv.gy - 13 * k)) / (13 * k), 0, 1) * (0.0 if bust else 0.3)
    s = np.clip(tr + low + fade, 0, 1.2)
    bw = 1.2 + 6.5 * s * k / 1.38                                              # the fraying band's width
    e = np.clip(1 - (d - 0.5) / bw, 0, 1)
    strength = e * (0.12 + 0.88 * np.clip(s, 0, 1)) + fade * 0.3
    bx, by = xx // 2, yy // 2                                                  # it comes apart in 2-pixel blocks
    c = math.cos(ph / 2) ** 2
    n = (vnoise(bx / 1.6, by / 1.6, 21) + 0.5) * c + (vnoise(bx / 1.6, by / 1.6, 22) + 0.5) * (1 - c)
    keep = n > strength * 0.92
    gone = A & ~keep
    for p in cv.parts:
        if not p.get('emissive'): p['mask'] = p['mask'] & keep
    if dim:
        for p in cv.parts:
            if not p.get('emissive'): p['ramp'] = dark(p['ramp'], len(p['ramp']), 0.66)
    else:
        # some of what came away is still light
        sel = gone & (vnoise(bx / 0.9, by / 0.9, 5) > 0.16) & (d > 1.5)
        cv.add(sel, GL, line=False, emissive=True, cast=False, noise=0)
        # streaks hang where it was a moment ago
        if not bust:
            near = ndi.binary_dilation(A, iterations=2)
            for (dx, thr, sd) in [(7, 0.2, 31), (13, 0.3, 32)]:
                g = shift(A, -int(round(dx * k)), 0) & ~near & (yy % 5 == 0) & (vnoise(xx / 7.0, yy / 1.5, sd) > thr)
                cv.parts.insert(0, dict(mask=g, ramp=[GL[0]], line=False, emissive=True, cast=False, noise=0, ps=1.0))
        # motes drift back and up from its edge, and are gone
        rs = np.random.RandomState(7)
        anchors = [f.neck, f.tor(-6, -14), f.hip, f.knB, f.ftB, (f.neck[0] - 22, f.neck[1] + 10), (f.neck[0] - 40, f.neck[1] + 14), f.hd(-8, -6)]
        for i in range(0 if bust else 22):
            a = anchors[i % len(anchors)]; t = (ph / (2 * math.pi) + rs.rand()) % 1.0
            ox, oy, rise = rs.uniform(-4, 2), rs.uniform(-5, 5), rs.uniform(6, 16)
            q = (a[0] + ox - (5 + 30 * t) + 2.0 * math.sin(6.28 * t + i), min(-1.5, a[1] + oy - rise * t))
            if t < 0.92: _mote(cv, q, 1.5 if t < 0.5 else 0.8, GL)
        if Pz.get('gather'):
            g = (Pz.get('glow', 150) - 140) / 95.0; tip = f.points['tip']
            cv.add(cv.um(circles=[(*tip, 1.6 + 4.2 * g)]), GL, line=False, emissive=True, round=3, cast=False, noise=0)
            for i in range(7):
                a = i * 0.9 + ph; r = (15 - 8 * g) * (0.7 + 0.3 * math.sin(i * 2.1))
                _mote(cv, (tip[0] + math.cos(a) * r, tip[1] + math.sin(a) * r), 1.4 if i % 2 else 0.8, GL)
    return f

ECHO_POSES = with_keys(stances.SWORD, cast=P(gather=1, fade=0.16), hurt=P(fade=0.3), dash=P(fade=0.12), kneel=P(fade=0.34), down=P(fade=0.4, dim=1))

PALE_ECHO = dict(stance='sword', poses=ECHO_POSES, builder=echo, glow='glowwhite',
    pal=P(armor=E_COAT, cloth=E_CLOTH, trim=E_TRIM, skin=E_SKIN, hair=E_CLOTH, steel=E_STEEL, leather=E_DARK, suit=E_SUIT, legs=E_COAT, boot=E_DARK,
          sleeve=E_CLOTH, glove=E_SKIN, glow='glowwhite'),
    cape=('cloak', P(pal='cloth', L=0.7, teeth=10, seed=57)), hair='bald', body=('leather', {}), flaps=P(pal='armor', L=1.1),
    weapon=(w_palesword, {}), collar=('scarf', P(pal='cloth', big=1.25)), arms='sleeve', pauldron='pad', legs='boots', kneepad=False,
    face=P(), belt=P(pouch=False), behind=[nape_wisp], headgear=[blank_head],
    render=dict(rimc=(255, 255, 255), outc=(44, 40, 84)), bg=((70, 66, 112), (26, 24, 52)), edge=(214, 224, 255))


# =====================================================================================
# shared by the two bosses
# =====================================================================================
def _stripes(period, slant, depth=-0.2, width=1.15, along='u'):
    """wrappings: thin dark lines across a part, in its own frame"""
    if along == 'u': return lambda u, v: depth * (((u + slant * v) % period) < width)
    return lambda u, v: depth * (((v + slant * u) % period) < width)

def crowned_portrait(spec, k, W, H):
    """the bust drawn a little smaller and lower, so the crown is in the picture"""
    sp = dict(spec); sp['weapon'] = None; sp.pop('mid', None)
    b = spec.get('build', {}); hy = spec.get('bust_hip', -41); kk = k * spec.get('bust_k', 0.84)
    Pz = dict(hip=(0, hy), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, hy + 22), wang=90, lead=None, off=(4, hy + 24), sway=0.25, bust=1)
    cv = Cv(W, H); cv.ps = kk / 1.38
    cv.frame(W * 0.46, H * 0.74 - (hy - b.get('torso', 28)) * kk, kk)
    f = spec['builder'](cv, sp, Pz, 0.9)
    return render(cv, scale=1, **spec.get('render', {})), cv.T(f.points.get('eye', f.points['head']))

def _gather(Pz):
    """0..1 through the cast frames (0 when not casting)"""
    return max(0.05, min(1.0, (Pz.get('glow', 150) - 140) / 95.0)) if Pz.get('gather') else 0.0

def _crack(cv, pts, r):
    out = np.zeros((cv.H, cv.W), bool)
    for a, b in zip(pts, pts[1:]): out |= cv.ulimb(a, b, r, r)
    return out

# =====================================================================================
# The First Returner: gaunt and very old, in bleached wrappings and a shroud; a plain cracked crown, a plain old sword
# =====================================================================================
WRAP = ramp('#4a4262', '#6e6486', '#9a90aa', '#c2b9c8', '#e2dadf', '#f5efec', '#fffcf6')
WRAPD = ramp('#2a2540', '#40395a', '#5e5674', '#807890', '#a49cac', '#c4bcc4')
SHROUD = ramp('#262238', '#3a3552', '#565070', '#787290', '#9e98ae', '#c2bdc8', '#e0dcde')
BLEACH = ramp('#3a3661', '#5a578a', '#8684b4', '#bdbbe0', '#e4e3f4', '#ffffff')
OLDMETAL = ramp('#221c30', '#3a3248', '#5a5064', '#807684', '#aaa0a4', '#d2cac4', '#f0eae0')
OLDIRON = ramp('#1a1828', '#2c2a40', '#45435c', '#64627c', '#8a889e', '#b6b4c4', '#e0dfe8')

def plain_crown(f, q, lit=True):
    """a plain band with four low points, one snapped off; a crack through it, light in the crack"""
    cv = f.cv; M = f.pal('crown')
    pts = [[q(5.9, -8.3), q(7.5, -11.6), q(9.0, -8.7)], [q(0.8, -7.6), q(2.4, -10.6), q(4.0, -8.0)],
           [q(-4.8, -6.9), q(-4.0, -9.0), q(-3.2, -8.0), q(-2.4, -9.4), q(-1.6, -7.3)], [q(-9.8, -6.3), q(-8.3, -9.4), q(-6.6, -6.7)]]
    band_ = [q(9.2, -8.8), q(-10.6, -6.3), q(-10.4, -3.3), q(9.4, -5.8)]
    m = cv.um(pts + [band_])
    cv.add(m, M, round=3, contrast=1.15, bias=-0.06, noise=0.12, nscale=2.2, frame=f.HF)
    cv.add(cv.um([[q(9.3, -6.9), q(-10.5, -4.4), q(-10.4, -3.3), q(9.4, -5.8)]]) & m, [M[1]], line=False)
    ck = [q(5.2, -9.0), q(4.3, -7.6), q(5.2, -6.6), q(4.4, -5.2)]
    cv.add(_crack(cv, ck, 0.75) & m, [M[0]], line=False)
    if lit: cv.add(_crack(cv, ck, 0.3) & m, f.pal('glow'), line=False, emissive=True)

def wrapped_head(f):
    cv, hd, w = f.cv, f.hd, f.w; Wr = f.pal('skin'); dim = f.P.get('dim', 0) > 0.5
    # a loose end off the back of the head
    b0 = hd(-8.6, 2)
    cs = [b0, (b0[0] - 8 + w * 3, b0[1] + 3 + 1.2 * f.sn(.5)), (b0[0] - 15 + w * 5, b0[1] + 9 + 2.0 * f.sn(1.4)), (b0[0] - 20 + w * 6, b0[1] + 17 + 2.4 * f.sn(2.3))]
    cs = [(x, min(y, -1.6)) for x, y in cs]
    cv.add(cv.um([ribbon(cs, [1.6, 1.7, 1.4, 0.3])]), Wr, round=2, bias=-0.12, noise=0.05)
    m = cv.um([spline([hd(5.4, -8.0), hd(7.6, -4.0), hd(8.0, -1.0), hd(8.9, 1.4), hd(7.8, 2.9), hd(7.4, 5.2), hd(5.6, 8.8), hd(1.6, 9.2), hd(-2.6, 6.0), hd(-6.6, 5.4),
                       hd(-9.4, 1.0), hd(-9.6, -5), hd(-6, -10.6), hd(0, -11.8), hd(3.6, -10.4)], 6)])
    cv.add(m, Wr, round=7, contrast=0.95, bias=-0.08, noise=0.05, frame=f.HF, tex=_stripes(3.1, 0.34, along='v'))
    cv.add(cv.um([spline([hd(1.5, 1.6), hd(6.8, 2.4), hd(6.0, 6.6), hd(2.5, 7.4), hd(0.5, 4)], 4)]) & m, Wr, line=False, cast=False, round=7, bias=-0.3, noise=0.04,
           frame=f.HF, tex=_stripes(3.1, 0.34, along='v'))                                                             # the sunken cheek
    cv.add(cv.um([[hd(2.0, -3.7), hd(9.2, -4.4), hd(9.2, -0.9), hd(2.6, -0.2)]]) & m, [(22, 16, 40)], line=False)       # the gap it looks out of
    if not dim: cv.add(cv.um([[hd(5.6, -3.1), hd(7.6, -3.2), hd(7.6, -1.7), hd(5.6, -1.6)]]) & m, f.pal('glow'), line=False, emissive=True)
    if dim:                                                                                                             # fallen: the crown lies beyond the head
        o = (f.hc[0] - 19, -1.0); a = -1.9
        plain_crown(f, lambda x, y: rot((x * f.hs, (y + 3.3) * f.hs), a, o), lit=False)
    else: plain_crown(f, hd)

def old_hair(f): hair_back(f, 'long', 'hair')

def w_oldsword(f, L=60):
    """a plain arming sword, nicked and pitted, its grip bound in the same wrappings"""
    cv, wp = f.cv, f.wp; g = _gather(f.P); M = f.pal('crown')
    cv.add(cv.ulimb(wp(-8), wp(2.4), 1.5, 1.5), f.pal('skin'), round=2, bias=-0.1, noise=0, frame=f.WF, tex=_stripes(2.6, 0.5))
    cv.add(cv.um(circles=[(*wp(-10, 0), 2.6)]), M, round=2, bias=-0.05, noise=0.08)
    cv.add(cv.um([[wp(2.2, -7.6), wp(4.8, -7.6), wp(5.2, 7.6), wp(2.6, 7.6)]]), M, round=2, bias=-0.06, noise=0.1, nscale=2)
    m = cv.um([[wp(4.8, -3.1), wp(L * 0.82, -2.6), wp(L + 6, 0), wp(L * 0.82, 2.6), wp(4.8, 3.1)]])
    m &= ~cv.um([[wp(20, 3.6), wp(22, 1.7), wp(24.4, 3.6)], [wp(35, -3.6), wp(36.6, -1.6), wp(38.6, -3.6)], [wp(45, 3.4), wp(46.4, 1.5), wp(48.4, 3.4)], [wp(13, -3.8), wp(14, -2.4), wp(15.4, -3.8)]])
    cv.add(m, f.pal('steel'), round=3, contrast=1.2, bias=-0.04, frame=f.WF, noise=0.16, nscale=2.6, seed=3, tex=lambda uu, vv: -0.05 * vv)
    full = cv.um([[wp(8, -0.55), wp(L * 0.72, -0.4), wp(L * 0.72, 0.4), wp(8, 0.55)]]) & m
    if g > 0:
        cv.add(full, f.pal('glow'), line=False, emissive=True)
        if g > 0.4: cv.add(m & ~ndi.binary_erosion(m, iterations=1), f.pal('glow'), line=False, emissive=True)
        if g > 0.8:
            t = wp(L + 4, 0)
            cv.add(cv.um([[(t[0] - 7, t[1]), (t[0], t[1] - 1.5), (t[0] + 7, t[1]), (t[0], t[1] + 1.5)], [(t[0], t[1] - 9), (t[0] + 1.5, t[1]), (t[0], t[1] + 9), (t[0] - 1.5, t[1])]]),
                   f.pal('glow'), line=False, emissive=True, cast=False)
    else: cv.add(full, [f.pal('steel')[1]], line=False)
    f.points['tip'] = wp(L + 5, 0); f.reach = L + 6

def echo_blades(f):
    """when it calls on them: blades of light hang in the air behind it, more with every frame"""
    g = _gather(f.P)
    if g <= 0: return
    cv, N, GL = f.cv, f.neck, f.pal('glow')
    for i, (dx, dy, a) in enumerate([(-34, -20, -16), (-22, -42, -26), (-48, 0, -8), (-10, -62, -36)][:1 + int(g * 3.01)]):
        o = (N[0] + dx, N[1] + dy + 1.5 * f.sn(i * 1.3)); a = math.radians(a)
        q = lambda x, y=0, o=o, a=a: rot((x, y), a, o)
        cv.add(cv.um([[q(0, -2.0), q(30, -1.7), q(38, 0), q(30, 1.7), q(0, 2.0)], [q(-1.8, -5.4), q(0.4, -5.4), q(0.4, 5.4), q(-1.8, 5.4)], [q(-9, -1), q(-1.8, -1), q(-1.8, 1), q(-9, 1)]]),
               GL, line=False, emissive=True, cast=False, round=2, bias=0.1, noise=0)

def chest_light(f):
    if f.P.get('dim', 0) > 0.5: return
    tor = f.tor; TL = f.TL
    f.cv.add(_crack(f.cv, [tor(4.6 * f.bk, -TL + 9), tor(5.6 * f.bk, -TL + 11.5), tor(4.8 * f.bk, -TL + 14)], 0.45), f.pal('glow'), line=False, emissive=True)

def wrap_ends(f):
    """loose ends of the wrappings hang from the forearm and the waist"""
    cv, w = f.cv, f.w; Wr = f.pal('skin')
    def strip(p, L, wd, o):
        cs = [p]; x, y = p
        for i in range(1, 4):
            if y + L / 3 <= -1.6: y += L / 3; x += (-0.7 - w * 1.4) * i * 0.6 + 0.5 * f.sn(o + i * 0.9) * i
            else: y = -1.6; x -= L / 3
            cs.append((x, y))
        cv.add(cv.um([ribbon(cs, [wd, wd, wd * 0.9, 0.3])]), Wr, round=2, bias=-0.1, noise=0.05)
    strip(_lerp(f.elN, f.g1, 0.6), 16, 1.3, 0.5); strip(_lerp(f.elN, f.g1, 0.15), 10, 1.2, 1.7); strip(f.tor(7 * f.bk, -4), 14, 1.4, 2.6)

def returner(cv, spec, Pz, ph):
    cv.ps = cv.k / 1.38
    mark = {}
    sp = dict(spec, behind=list(spec.get('behind', [])) + [lambda f: mark.setdefault('far', len(f.cv.parts))],
              headgear=list(spec.get('headgear', [])) + [lambda f: mark.setdefault('near', len(f.cv.parts))])
    f = figure(cv, sp, Pz, ph)
    def aim(i, a, b):
        if i < len(cv.parts): cv.parts[i]['frame'] = cv.fr(a, math.atan2(b[1] - a[1], b[0] - a[0]))
    aim(mark['far'], f.shF, f.elF); aim(mark['far'] + 1, f.elF, f.g2)
    if not spec.get('weapon_front'): aim(mark['near'], f.shN, f.elN); aim(mark['near'] + 1, f.elN, f.g1)
    WF_ = dark(WRAP)
    for p in cv.parts:
        if p.get('emissive') or 'tex' in p or not (p['ramp'] is WRAP or p['ramp'] == WF_) or p['mask'].sum() < 40 or not p.get('frame'): continue
        p['tex'] = _stripes(4.3, 0.45, along='v') if p['frame'] == f.TF else _stripes(4.0, 0.5)
    if Pz.get('dim', 0) > 0.5:
        for p in cv.parts:
            if not p.get('emissive'): p['ramp'] = dark(p['ramp'], len(p['ramp']), 0.74)
    return f

_FS = stances.scaled(stances.SWORD, 1.14)
FR_POSES = dict(_FS,
    guard=dict(hip=(0, -52), lean=8, footF=(13, F), footB=(-14, F), head=8, grip=(13, -52), wang=44, lead=None, off=(-5, -44), sway=0.0),
    cast=dict(hip=(-2, -52), lean=-3, footF=(12, F), footB=(-14, F), head=-12, grip=(8, -86), wang=-84, lead=None, off=(20, -62), sway=0.5, gather=1),
    block=dict(hip=(-1, -52), lean=4, footF=(11, F), footB=(-13, F), head=16, grip=(17, -66), wang=90, lead=-4.6, sway=0.1),    # waiting: both hands on the hilt, the point on the floor
    down=dict(_FS['down'], dim=1))

FIRST_RETURNER = dict(stance='sword', poses=FR_POSES, builder=returner, glow='glowwhite', bob=0.6, portrait=crowned_portrait, bust_hip=-47, bust_k=0.86,
    canvas=dict(W=660, H=480, ox=300, gy=425, k=1.88),
    pal=P(armor=WRAP, cloth=SHROUD, trim=OLDMETAL, skin=WRAP, hair=BLEACH, steel=OLDIRON, leather=WRAPD, suit=WRAPD, legs=WRAP, boot=WRAP, crown=OLDMETAL, glow='glowwhite'),
    cape=('cloak', P(pal='cloth', L=1.2, flow=0.3, teeth=9, shreds=False, seed=23)),
    hair='bald', body=('leather', {}), flaps=P(pal='cloth', L=1.7), tail=(True, P(pal='cloth', L=1.5)),
    weapon=(w_oldsword, {}), collar=('scarf', P(pal='cloth', big=1.3)), arms='bare', pauldron=None, hand='bare', legs='boots', kneepad=False,
    face=P(), belt=P(pouch=False, buckle=False), behind=[old_hair, echo_blades], mid=[chest_light], headgear=[wrapped_head], front=[wrap_ends],
    build=P(torso=32, thigh=26.2, shin=26.2, uarm=16.5, farm=15.4, bulk=0.8, shoulders=0.96, head=1.12),
    render=dict(rimc=(255, 255, 255)), bg=((66, 60, 100), (24, 20, 44)), edge=(214, 224, 255))

# =====================================================================================
# Echo of the King: the king before his returns. The crown, the armour's shape, the great sword: whole, clean, gold
# =====================================================================================
GILT = ramp('#2e1608', '#50290c', '#7a4412', '#a8661a', '#cf8e26', '#ecb640', '#fad873', '#fff3bc')
GILTTRIM = ramp('#6e4a1c', '#a67a30', '#d6ac50', '#f4d884', '#fff2c0', '#ffffff')
KFUR = ramp('#5d5884', '#8a86b0', '#b9b6d6', '#dcdaee', '#f4f3fb', '#ffffff')
KSUIT = ramp('#1a0e10', '#2a171a', '#3e2222', '#56302c', '#704238')
KLEATHER = ramp('#1e1012', '#34201c', '#503226', '#6e4832', '#8e6444', '#b08658')
KHAIR = ramp('#1c1210', '#30201a', '#4a3226', '#684a36', '#8a684c', '#b08c68')
BLADE = ramp('#7a4a12', '#b47c20', '#e0ae3a', '#f8d870', '#fff0b0', '#fffdf0')
STONE = ramp('#5a0c1e', '#a0182e', '#e03a4c', '#ff8a8c')

def royal_cape(f, L=1.22, flow=0.42):
    """a whole cape, its hem edged in gold"""
    m = cloak(f, pal='cloth', L=L, flow=flow, teeth=0, shreds=False, seed=11)
    w = max(2, int(round(2 * f.cv.ps)))
    f.cv.add((band(m, -1, 1, w) | band(m, 0, 1, w)) & m, f.pal('trim'), line=False, round=2, bias=-0.12, noise=0.05)

def royal_mantle(f):
    """the hood lying back, and a white fur mantle with ermine tips"""
    hood_down(f, 'cloth'); fur_mantle(f, 'fur', size=1.42, seed=5)
    N = f.neck
    for (x, y) in [(-17, 3), (-10, 9), (-3, -4), (4, 9), (11, 3), (-11, -3)]:
        f.cv.add(f.cv.um([[(N[0] + x - 0.7, N[1] + y - 1.3), (N[0] + x + 0.7, N[1] + y - 1.3), (N[0] + x, N[1] + y + 1.6)]]), [(40, 30, 62)], line=False, cast=False)

def kings_crown(f):
    """a gold band, five points (the one over the brow the tallest), a crimson stone"""
    cv = f.cv; G = f.pal('gold'); dim = f.P.get('dim', 0) > 0.5
    if dim: o = (f.hc[0] - 21, -1.0); q = lambda x, y: rot((x * f.hs, (y + 4.0) * f.hs), -1.95, o)
    else: q = f.hd
    def top(x): return -9.6 + (8.4 - x) * 0.13
    pts = []
    for (x, h, hw) in [(6.6, 9.0, 1.7), (2.2, 6.2, 1.5), (-2.2, 5.4, 1.5), (-6.4, 5.8, 1.5), (-9.6, 4.6, 1.2)]:
        pts.append([q(x - hw, top(x) + 0.6), q(x, top(x) - h), q(x + hw, top(x) + 0.6)])
    m = cv.um(pts + [[q(8.9, -9.7), q(-10.9, -7.1), q(-10.7, -4.1), q(9.1, -6.5)]])
    cv.add(m, G, round=3, contrast=1.2, bias=0.02, noise=0.04, frame=f.HF)
    cv.add(cv.um([[q(9.0, -7.6), q(-10.8, -5.1), q(-10.7, -4.1), q(9.1, -6.5)]]) & m, [G[1]], line=False)
    cv.add(cv.um(circles=[(*q(x, top(x) - h), 0.9) for (x, h) in [(6.6, 9.0), (2.2, 6.2), (-2.2, 5.4), (-6.4, 5.8)]]), [G[4]], line=False)
    cv.add(cv.um([[q(6.6, -9.3), q(8.0, -8.1), q(6.7, -6.8), q(5.3, -7.9)]]) & m, STONE, line=False, round=2, bias=0.1, noise=0)

def w_skybreaker(f, L=88):
    """the great sword: a sun ring for a guard, clean barbs at the root of a broad gold blade. Its edges are light;
    in the cast frames the light spreads along the whole blade"""
    cv, wp = f.cv, f.wp; g = _gather(f.P); dim = f.P.get('dim', 0) > 0.5; T = f.pal('gold'); GL = f.pal('glow')
    cv.add(cv.ulimb(wp(-9), wp(4), 1.6, 1.6), f.pal('leather'), round=2, bias=0.1, noise=0)
    for x0 in (-6, -1.5): cv.add(cv.ulimb(wp(x0), wp(x0 + 1.2), 1.9, 1.9), T, round=1, bias=0.0, noise=0)
    cv.add(cv.um([[wp(-14.5, 0), wp(-11.5, -2.8), wp(-8.6, 0), wp(-11.5, 2.8)]]), T, round=2, bias=0.0, noise=0)
    c = wp(11.5, 0); wa = f.wa
    rays = []
    for (a, r1) in [(90, 17), (-90, 17), (45, 12.6), (-45, 12.6), (135, 12.6), (-135, 12.6)]:
        a = wa + math.radians(a); rays.append([rot((6.6, -1.9), a, c), rot((r1, 0), a, c), rot((6.6, 1.9), a, c)])
    blade = cv.um([spline([wp(17, -5.0), wp(30, -5.6), wp(L * 0.72, -4.5), wp(L * 0.93, -2.9), wp(L + 7, 0), wp(L * 0.93, 2.9), wp(L * 0.72, 4.5), wp(30, 5.6), wp(17, 5.0)], 5)])
    blade |= cv.um([[wp(15, -3.6), wp(22, -5.2), wp(22, 5.2), wp(15, 3.6)]])
    for s in (-1, 1):
        for x0 in (24, 36): blade |= cv.um([[wp(x0 - 3.4, 5.0 * s), wp(x0 + 2.2, 9.8 * s), wp(x0 + 3.6, 5.2 * s)]])
    BF = f.pal('steel')
    cv.add(blade, BF, round=5, contrast=1.25, bias=-0.06 if not dim else -0.3, frame=f.WF, noise=0.04, tex=lambda uu, vv: -0.05 * vv)
    cv.add(cv.um([[wp(22, -0.7), wp(L * 0.8, -0.5), wp(L * 0.8, 0.5), wp(22, 0.7)]]) & blade, [BF[1]], line=False)              # the fuller
    if not dim:
        core = ndi.binary_erosion(blade, iterations=max(1, int(round(cv.ps))) if g < 0.3 else 1)
        if g > 0:
            core = core & cv.um([[wp(17 + (L - 10) * min(1.0, g * 1.25), -12), wp(L + 9, -12), wp(L + 9, 12), wp(17 + (L - 10) * min(1.0, g * 1.25), 12)]])     # the light climbs from the guard to the point
        cv.add(blade & ~core, GL, line=False, emissive=True, round=3, bias=0.12, noise=0)
        if g > 0:
            cv.add(cv.um([[wp(20, -0.8), wp(L + 2, -0.5), wp(L + 2, 0.5), wp(20, 0.8)]]) & blade, [(255, 255, 255)], line=False, emissive=True)
            for i in range(int(3 + 9 * g)):
                x0 = 20 + ((i * 37) % (L - 18)); sd = 1 if i % 2 else -1
                _mote(cv, wp(x0, sd * (7 + (i * 5) % 9) + 2 * f.sn(i)), 1.3 if i % 3 else 0.8, GL)
            if g > 0.8:
                t = wp(L + 6, 0)
                cv.add(cv.um([[(t[0] - 12, t[1]), (t[0], t[1] - 1.8), (t[0] + 12, t[1]), (t[0], t[1] + 1.8)], [(t[0], t[1] - 15), (t[0] + 1.8, t[1]), (t[0], t[1] + 15), (t[0] - 1.8, t[1])]]),
                       GL, line=False, emissive=True, cast=False)
    ring = (cv.um(circles=[(*c, 7.6)]) & ~cv.um(circles=[(*c, 5.0)])) | cv.um(rays)
    spokes = cv.um([[rot((-5.4, -0.6), wa + a, c), rot((5.4, -0.6), wa + a, c), rot((5.4, 0.6), wa + a, c), rot((-5.4, 0.6), wa + a, c)] for a in (math.pi / 4, -math.pi / 4)])
    cv.add(ring | spokes, T, round=3, contrast=1.2, bias=0.0, noise=0.04)
    gem = cv.um(circles=[(*c, 2.3)])
    if dim: cv.add(gem, [T[1]], line=False)
    else: cv.add(gem, GL, line=False, emissive=True)
    f.points['tip'] = wp(L + 6, 0); f.reach = L + 7

def king(cv, spec, Pz, ph):
    cv.ps = cv.k / 1.38
    sp = spec
    if Pz.get('dim', 0) > 0.5: sp = dict(spec, face=dict(spec['face'], glow=False, eye=[(60, 40, 40)]), body=('plate', {}))
    f = figure(cv, sp, Pz, ph)
    if Pz.get('dim', 0) > 0.5:
        for p in cv.parts:
            if not p.get('emissive'): p['ramp'] = dark(p['ramp'], len(p['ramp']), 0.72)
    return f

KS_ = 1.16
_KH = stances.scaled(stances.HEAVY, KS_)
KING_POSES = dict(_KH,
    guard=dict(hip=(0, -50), lean=3, footF=(19, F), footB=(-20, F), head=0, grip=(13, -51), wang=31, lead=None, off=(-7, -42), sway=0.0),
    cast=dict(_KH['cast'], gather=1),
    kneel=dict(hip=(-7, -28), lean=24, footF=(18, F), footB=(-28, -3), head=24, grip=(10, -32), wang=19, lead=None, off=(-14, -14), sway=0.3),
    down=dict(_KH['down'], dim=1),
    smear_swing=(-170, -64, 0.8), smear_hit=(-105, 30, 1.1))

ECHO_KING = dict(stance='heavy', poses=KING_POSES, builder=king, glow='glowgold', bob=0.6, portrait=crowned_portrait, bust_hip=-48, bust_k=0.8,
    canvas=dict(W=800, H=540, ox=340, gy=470, k=2.04),
    pal=P(armor=GILT, cloth='crimson', trim=GILTTRIM, skin='skintan', hair=KHAIR, steel=BLADE, leather=KLEATHER, suit=KSUIT, fur=KFUR, gold='gold', glow='glowgold'),
    cape=(royal_cape, {}), hair='long', body=('plate', P(emblem='gem')), tail=(True, P(pal='cloth', L=1.15)), tabard=(True, P(pal='cloth', L=1.2)),
    weapon=(w_skybreaker, {}), collar=(royal_mantle, {}), arms='plate', pauldron='lames', legs='greaves',
    face=P(eye='glow', glow=True, beard='hair'), headgear=[kings_crown],
    build=P(torso=32.5, thigh=26.7, shin=26.7, uarm=16.8, farm=15.7, bulk=1.24, shoulders=1.3, head=1.2),
    render=dict(rimc=(255, 226, 150)), bg=((84, 52, 40), (30, 18, 26)), edge=(255, 206, 110))

CAST = dict(pale_echo=PALE_ECHO, first_returner=FIRST_RETURNER, echo_king=ECHO_KING)
