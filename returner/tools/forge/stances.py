# Pose sets: how each fighting style stands, winds up, swings, casts, is hurt and falls.
# A pose places the skeleton (unit space: ground at y=0, facing right). The swing strip
# (wind → swing → hit → back) is what the game's choreography drives through the weapon angle.
import math

def mix(A, B, t, ease=True):
    if ease: t = t * t * (3 - 2 * t)
    out = {}
    for k in set(A) | set(B):
        a, b = A.get(k), B.get(k)
        if k in ('smear', 'glow', 'bendN', 'bendF', 'arrow', 'bust', 'flash'): out[k] = a if t < 0.5 else b; continue
        if a is None or b is None: out[k] = a if t < 0.5 else b
        elif isinstance(a, tuple): out[k] = tuple(x + (y - x) * t for x, y in zip(a, b))
        else: out[k] = a + (b - a) * t
    return {k: v for k, v in out.items() if v is not None or k == 'lead'}

F = -4          # the ankle's height when a foot is planted

# ---- polearm: two hands on a long shaft, the blade forward and low -------------------------------
POLE = dict(
    guard=dict(hip=(0, -41), lean=12, footF=(24, F), footB=(-27, F), head=0, grip=(-9, -42), wang=-11, lead=34, sway=0.0),
    wind=dict(hip=(-5, -41), lean=-6, footF=(22, F), footB=(-27, F), head=4, grip=(-14, -57), wang=-118, lead=16, sway=0.9),
    swing=dict(hip=(6, -38), lean=20, footF=(32, F), footB=(-27, F), head=-2, grip=(2, -56), wang=-50, lead=22, sway=-0.6),
    hit=dict(hip=(11, -34), lean=34, footF=(34, F), footB=(-27, F), head=-8, grip=(14, -40), wang=18, lead=26, sway=-1.3),
    back=dict(hip=(5, -38), lean=20, footF=(30, F), footB=(-27, F), head=-3, grip=(3, -42), wang=3, lead=31, sway=-0.4),
    cast=dict(hip=(-2, -42), lean=2, footF=(20, F), footB=(-22, F), head=-10, grip=(4, -66), wang=-78, lead=20, sway=0.5),
    hurt=dict(hip=(-9, -38), lean=-16, footF=(16, F), footB=(-30, F), head=14, grip=(-16, -46), wang=-38, lead=30, sway=1.4),
    dash=dict(hip=(8, -33), lean=38, footF=(30, F), footB=(-36, -8), head=-14, grip=(-6, -34), wang=-4, lead=34, sway=-1.6),
    block=dict(hip=(-3, -37), lean=4, footF=(22, F), footB=(-28, F), head=4, grip=(4, -34), wang=-84, lead=26, sway=0.2),
    kneel=dict(hip=(-6, -24), lean=22, footF=(16, F), footB=(-24, -3), head=24, grip=(10, -30), wang=-84, lead=14, sway=0.3),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=4, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=(-150, -50, 0.7), smear_hit=(-95, 18, 1.0),
)

# ---- sword: one hand, a low wide stance, the off hand free ----------------------------------------
SWORD = dict(
    guard=dict(hip=(0, -38), lean=16, footF=(26, F), footB=(-28, F), head=-2, grip=(17, -37), wang=14, lead=None, off=(-8, -30), sway=0.0),
    wind=dict(hip=(-6, -40), lean=-4, footF=(22, F), footB=(-28, F), head=4, grip=(-18, -58), wang=-150, lead=None, off=(14, -42), sway=0.9),
    swing=dict(hip=(5, -37), lean=20, footF=(31, F), footB=(-28, F), head=-2, grip=(8, -62), wang=-70, lead=None, off=(-2, -32), sway=-0.6),
    hit=dict(hip=(11, -33), lean=32, footF=(34, F), footB=(-28, F), head=-8, grip=(30, -36), wang=24, lead=None, off=(-10, -30), sway=-1.3),
    back=dict(hip=(5, -36), lean=22, footF=(30, F), footB=(-28, F), head=-4, grip=(22, -34), wang=30, lead=None, off=(-9, -30), sway=-0.4),
    cast=dict(hip=(-2, -41), lean=2, footF=(20, F), footB=(-22, F), head=-10, grip=(8, -66), wang=-84, lead=None, off=(-6, -32), sway=0.5),
    hurt=dict(hip=(-9, -37), lean=-16, footF=(16, F), footB=(-30, F), head=14, grip=(-2, -30), wang=50, lead=None, off=(-20, -44), sway=1.4),
    dash=dict(hip=(8, -32), lean=40, footF=(30, F), footB=(-36, -8), head=-16, grip=(-12, -30), wang=168, lead=None, off=(18, -30), sway=-1.6),
    block=dict(hip=(-3, -36), lean=6, footF=(22, F), footB=(-28, F), head=4, grip=(14, -44), wang=-70, lead=None, off=(8, -36), sway=0.2),
    kneel=dict(hip=(-6, -24), lean=22, footF=(16, F), footB=(-24, -3), head=24, grip=(14, -22), wang=62, lead=None, off=(-14, -12), sway=0.3),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-4, -5), wang=8, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=(-190, -70, 0.7), smear_hit=(-110, 24, 1.0),
)

# ---- shield: the shield forward on the far arm, a short weapon low and back ----------------------
SHIELD = dict(
    guard=dict(hip=(0, -39), lean=8, footF=(22, F), footB=(-26, F), head=0, grip=(-13, -36), wang=-112, lead=None, off=(17, -37), sway=0.0),
    wind=dict(hip=(-5, -40), lean=-4, footF=(20, F), footB=(-26, F), head=4, grip=(-18, -56), wang=-130, lead=None, off=(13, -38), sway=0.7),
    swing=dict(hip=(5, -38), lean=16, footF=(28, F), footB=(-26, F), head=-2, grip=(6, -60), wang=-60, lead=None, off=(8, -36), sway=-0.5),
    hit=dict(hip=(10, -34), lean=28, footF=(31, F), footB=(-26, F), head=-8, grip=(26, -36), wang=28, lead=None, off=(4, -34), sway=-1.1),
    back=dict(hip=(5, -37), lean=16, footF=(27, F), footB=(-26, F), head=-3, grip=(14, -32), wang=36, lead=None, off=(10, -36), sway=-0.3),
    cast=dict(hip=(-2, -41), lean=0, footF=(19, F), footB=(-22, F), head=-10, grip=(2, -64), wang=-88, lead=None, off=(12, -40), sway=0.4),
    hurt=dict(hip=(-8, -38), lean=-14, footF=(15, F), footB=(-29, F), head=12, grip=(-16, -32), wang=60, lead=None, off=(8, -44), sway=1.2),
    dash=dict(hip=(8, -33), lean=30, footF=(28, F), footB=(-34, -8), head=-12, grip=(-14, -30), wang=150, lead=None, off=(24, -36), sway=-1.4),
    block=dict(hip=(-2, -35), lean=10, footF=(22, F), footB=(-28, F), head=2, grip=(-12, -30), wang=50, lead=None, off=(22, -38), sway=0.1),
    kneel=dict(hip=(-6, -24), lean=20, footF=(16, F), footB=(-24, -3), head=22, grip=(-10, -16), wang=70, lead=None, off=(16, -26), sway=0.3),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-4, -5), wang=8, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=(-170, -60, 0.6), smear_hit=(-100, 28, 0.9),
)

# ---- staff: upright, the head of the staff raised; "swing" is a forward thrust of its light ------
STAFF = dict(
    guard=dict(hip=(0, -42), lean=5, footF=(15, F), footB=(-16, F), head=0, grip=(21, -40), wang=-79, lead=None, off=(4, -38), sway=0.0),
    wind=dict(hip=(-3, -42), lean=-5, footF=(13, F), footB=(-16, F), head=3, grip=(2, -50), wang=-112, lead=None, off=(-4, -40), sway=0.6),
    swing=dict(hip=(2, -41), lean=8, footF=(16, F), footB=(-15, F), head=-2, grip=(14, -52), wang=-70, lead=None, off=(10, -36), sway=-0.4),
    hit=dict(hip=(5, -40), lean=14, footF=(19, F), footB=(-15, F), head=-6, grip=(24, -48), wang=-34, lead=None, off=(16, -42), sway=-0.9),
    back=dict(hip=(2, -41), lean=8, footF=(16, F), footB=(-15, F), head=-2, grip=(18, -44), wang=-62, lead=None, off=(8, -38), sway=-0.3),
    cast=dict(hip=(-1, -43), lean=-2, footF=(13, F), footB=(-15, F), head=-12, grip=(10, -62), wang=-90, lead=None, off=(20, -54), sway=0.6),
    hurt=dict(hip=(-7, -40), lean=-14, footF=(10, F), footB=(-20, F), head=12, grip=(2, -44), wang=-100, lead=None, off=(-10, -46), sway=1.2),
    dash=dict(hip=(6, -37), lean=24, footF=(22, F), footB=(-26, -7), head=-10, grip=(12, -40), wang=-40, lead=None, off=(-8, -34), sway=-1.3),
    block=dict(hip=(-2, -40), lean=0, footF=(14, F), footB=(-17, F), head=3, grip=(16, -40), wang=-96, lead=22, sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=22, grip=(16, -34), wang=-86, lead=None, off=(-8, -12), sway=0.2),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=6, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=None, smear_hit=None,
)

# ---- twin blades: low, coiled, one blade forward and one held back -------------------------------
TWIN = dict(
    guard=dict(hip=(0, -36), lean=20, footF=(24, F), footB=(-26, F), head=-4, grip=(18, -34), wang=-18, lead=None, off=(-10, -30), sway=0.0),
    wind=dict(hip=(-6, -37), lean=2, footF=(20, F), footB=(-27, F), head=2, grip=(-16, -50), wang=-160, lead=None, off=(12, -40), sway=0.8),
    swing=dict(hip=(6, -35), lean=24, footF=(30, F), footB=(-26, F), head=-4, grip=(10, -56), wang=-76, lead=None, off=(-4, -30), sway=-0.6),
    hit=dict(hip=(12, -31), lean=36, footF=(34, F), footB=(-26, F), head=-10, grip=(30, -32), wang=20, lead=None, off=(-14, -34), sway=-1.3),
    back=dict(hip=(6, -34), lean=26, footF=(29, F), footB=(-26, F), head=-5, grip=(22, -32), wang=4, lead=None, off=(-10, -30), sway=-0.4),
    cast=dict(hip=(-2, -39), lean=4, footF=(19, F), footB=(-22, F), head=-10, grip=(10, -62), wang=-80, lead=None, off=(-10, -40), sway=0.5),
    hurt=dict(hip=(-9, -36), lean=-14, footF=(15, F), footB=(-30, F), head=14, grip=(0, -30), wang=40, lead=None, off=(-20, -42), sway=1.4),
    dash=dict(hip=(9, -30), lean=44, footF=(30, F), footB=(-38, -9), head=-18, grip=(-14, -28), wang=170, lead=None, off=(-20, -34), sway=-1.7),
    block=dict(hip=(-3, -35), lean=8, footF=(22, F), footB=(-27, F), head=4, grip=(14, -42), wang=-64, lead=None, off=(6, -36), sway=0.2),
    kneel=dict(hip=(-6, -23), lean=24, footF=(16, F), footB=(-24, -3), head=24, grip=(14, -18), wang=50, lead=None, off=(-14, -10), sway=0.3),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-4, -5), wang=8, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=(-190, -76, 0.6), smear_hit=(-110, 20, 0.9),
)

# ---- bow: side on, the bow arm out; "swing" is the draw and the loose ------------------------------
BOW = dict(
    guard=dict(hip=(0, -41), lean=4, footF=(16, F), footB=(-18, F), head=0, grip=(-6, -40), wang=10, lead=None, off=(20, -46), sway=0.0),
    wind=dict(hip=(-2, -41), lean=-2, footF=(16, F), footB=(-19, F), head=2, grip=(8, -56), wang=0, lead=None, off=(26, -56), sway=0.3, arrow=1),
    swing=dict(hip=(-3, -41), lean=-5, footF=(16, F), footB=(-20, F), head=3, grip=(-8, -57), wang=0, lead=None, off=(27, -57), sway=0.5, arrow=1),
    hit=dict(hip=(-1, -41), lean=0, footF=(16, F), footB=(-19, F), head=0, grip=(8, -55), wang=6, lead=None, off=(27, -56), sway=-0.6),
    back=dict(hip=(0, -41), lean=2, footF=(16, F), footB=(-18, F), head=0, grip=(2, -46), wang=10, lead=None, off=(24, -50), sway=-0.2),
    cast=dict(hip=(-1, -42), lean=-2, footF=(15, F), footB=(-18, F), head=-12, grip=(6, -62), wang=-80, lead=None, off=(22, -62), sway=0.5),
    hurt=dict(hip=(-8, -39), lean=-14, footF=(12, F), footB=(-24, F), head=12, grip=(-12, -40), wang=40, lead=None, off=(10, -50), sway=1.2),
    dash=dict(hip=(6, -36), lean=26, footF=(24, F), footB=(-28, -7), head=-10, grip=(-12, -34), wang=150, lead=None, off=(20, -40), sway=-1.3),
    block=dict(hip=(-2, -39), lean=2, footF=(16, F), footB=(-20, F), head=3, grip=(2, -40), wang=-20, lead=None, off=(18, -44), sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=22, grip=(-8, -14), wang=60, lead=None, off=(16, -30), sway=0.2),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=6, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=None, smear_hit=None,
)

# ---- heavy: a great weapon in two hands, carried high; slow, wide swings ---------------------------
HEAVY = dict(
    guard=dict(hip=(0, -40), lean=10, footF=(24, F), footB=(-27, F), head=0, grip=(2, -36), wang=-52, lead=14, sway=0.0),
    wind=dict(hip=(-6, -41), lean=-8, footF=(22, F), footB=(-27, F), head=5, grip=(-12, -58), wang=-140, lead=13, sway=0.9),
    swing=dict(hip=(5, -38), lean=18, footF=(30, F), footB=(-27, F), head=-2, grip=(4, -60), wang=-64, lead=14, sway=-0.6),
    hit=dict(hip=(11, -33), lean=36, footF=(34, F), footB=(-27, F), head=-10, grip=(18, -34), wang=30, lead=14, sway=-1.3),
    back=dict(hip=(6, -36), lean=24, footF=(30, F), footB=(-27, F), head=-4, grip=(12, -34), wang=14, lead=14, sway=-0.4),
    cast=dict(hip=(-2, -42), lean=0, footF=(20, F), footB=(-22, F), head=-10, grip=(4, -62), wang=-88, lead=13, sway=0.5),
    hurt=dict(hip=(-9, -38), lean=-16, footF=(16, F), footB=(-30, F), head=14, grip=(-10, -40), wang=-70, lead=14, sway=1.4),
    dash=dict(hip=(8, -33), lean=36, footF=(30, F), footB=(-36, -8), head=-14, grip=(-10, -36), wang=-150, lead=13, sway=-1.6),
    block=dict(hip=(-3, -37), lean=4, footF=(22, F), footB=(-28, F), head=4, grip=(6, -34), wang=-86, lead=18, sway=0.2),
    kneel=dict(hip=(-6, -24), lean=22, footF=(16, F), footB=(-24, -3), head=24, grip=(12, -26), wang=-84, lead=12, sway=0.3),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=4, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=(-170, -64, 0.8), smear_hit=(-105, 30, 1.1),
)

# ---- aim: a crossbow or a long gun in two hands; "wind" raises it, "swing" is the aim, "hit" the shot's kick ----
AIM = dict(
    guard=dict(hip=(0, -41), lean=6, footF=(18, F), footB=(-20, F), head=0, grip=(0, -38), wang=26, lead=15, sway=0.0),
    wind=dict(hip=(-2, -41), lean=2, footF=(18, F), footB=(-21, F), head=2, grip=(0, -50), wang=-10, lead=16, sway=0.3),
    swing=dict(hip=(-2, -41), lean=4, footF=(19, F), footB=(-21, F), head=5, grip=(2, -58), wang=0, lead=17, sway=0.2),
    hit=dict(hip=(-5, -41), lean=-4, footF=(18, F), footB=(-22, F), head=1, grip=(-3, -59), wang=-13, lead=16, sway=0.9, flash=1),
    back=dict(hip=(-2, -41), lean=2, footF=(18, F), footB=(-21, F), head=2, grip=(0, -52), wang=8, lead=16, sway=0.4),
    cast=dict(hip=(-1, -42), lean=-2, footF=(16, F), footB=(-19, F), head=-10, grip=(4, -62), wang=-78, lead=14, sway=0.5),
    hurt=dict(hip=(-8, -39), lean=-14, footF=(12, F), footB=(-25, F), head=12, grip=(-10, -42), wang=44, lead=14, sway=1.2),
    dash=dict(hip=(6, -36), lean=26, footF=(24, F), footB=(-28, -7), head=-10, grip=(-4, -36), wang=14, lead=15, sway=-1.3),
    block=dict(hip=(-2, -39), lean=2, footF=(17, F), footB=(-21, F), head=3, grip=(4, -42), wang=-62, lead=15, sway=0.1),
    kneel=dict(hip=(-5, -25), lean=18, footF=(14, F), footB=(-20, -3), head=22, grip=(10, -28), wang=-80, lead=12, sway=0.2),
    down=dict(hip=(-8, -8), lean=-82, footF=(30, -3), footB=(22, -3.5), head=-6, grip=(-2, -4), wang=6, lead=None, off=(-30, -4), sway=0.0),
    smear_swing=None, smear_hit=None,
)

STANCES = dict(pole=POLE, sword=SWORD, shield=SHIELD, staff=STAFF, twin=TWIN, bow=BOW, heavy=HEAVY, aim=AIM)

def scaled(S, k, kx=None):
    """a stance for a smaller or larger body (a child, a giant): positions scaled about the ground point.
    Pair it with a build of the same proportion (thigh, shin, torso, arms times k)"""
    kx = k if kx is None else kx; out = {}
    for name, P in S.items():
        if not isinstance(P, dict): out[name] = P; continue
        Q = dict(P)
        for key in ('hip', 'grip', 'off'):
            if Q.get(key) is not None: Q[key] = (Q[key][0] * kx, Q[key][1] * k)
        for key in ('footF', 'footB'): Q[key] = (Q[key][0] * kx, Q[key][1])
        if Q.get('lead') is not None: Q['lead'] = Q['lead'] * k
        out[name] = Q
    return out

# The swing strip: named steps with the weapon turn (the game's wRot, radians) each stands for.
# The game picks the frame nearest its current wRot; a rising wRot past 'swing' shows the smears.
def swing_strip(S):
    g, w, s, h, b = S['guard'], S['wind'], S['swing'], S['hit'], S['back']
    out = [
        ('w2', -1.25, w, 1.0), ('w1', -0.6, mix(g, w, 0.55), 0.5), ('g', 0.0, g, 0.0),
        ('s1', 0.3, dict(s, smear=S['smear_swing']) if S.get('smear_swing') else s, 2.2),
        ('s2', 0.62, dict(h, smear=S['smear_hit'], glow=170) if S.get('smear_hit') else dict(h, glow=170), 3.0),
        ('s3', 0.95, dict(h, sway=-0.3), 4.1), ('s4', 1.3, b, 5.1),
    ]
    return out

def idle_cycle(S, n=8, k=1.38, bob=0.75):
    g = S['guard']; out = []
    for i in range(n):
        a = 2 * math.pi * i / n; P = dict(g)
        dy = round(bob * math.sin(a) * k) / k
        P['hip'] = (g['hip'][0], g['hip'][1] + dy); P['grip'] = (g['grip'][0], g['grip'][1] + dy * 0.8)
        if P.get('off'): P['off'] = (g['off'][0], g['off'][1] + dy * 0.8)
        P['sway'] = 0.12 * math.sin(a + 1); P['glow'] = 105 + 25 * math.sin(a)
        out.append((P, a))
    return out

# ---- motion clips (the animation pass): a run cycle, a two-step fall, a victory pose, a recovery ---
# Built from a stance's own poses, so every character (humanoid or beast) gets them without new art.
def _shift(P, key, dx=0, dy=0):
    if P.get(key) is not None: P[key] = (P[key][0] + dx, P[key][1] + dy)

def run_cycle(S, n=6):
    g, d = S['guard'], S['dash']; out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        P = mix(g, d, 0.55, ease=False)
        lift = 4.5 * abs(math.sin(a))                           # the body rises between steps
        _shift(P, 'hip', 0, -lift + 2); _shift(P, 'grip', 0, -lift * 0.8 + 2); _shift(P, 'off', 0, -lift * 0.8 + 2)
        st = 15 * math.cos(a)                                   # the stride: the feet pass each other
        if P.get('footF') is not None:
            fF, fB = P['footF'], P['footB']; mid = (fF[0] + fB[0]) / 2
            P['footF'] = (mid + st, F - max(0.0, 9 * math.sin(a)))
            P['footB'] = (mid - st, F - max(0.0, -9 * math.sin(a)))
        for kf, sgn in (('fF', 1), ('fF2', -1), ('fB', -1), ('fB2', 1), ('fN', 1)):    # beasts: paws in a gallop
            if P.get(kf) is not None and P[kf][1] > -12: P[kf] = (P[kf][0] + sgn * st * 0.8, P[kf][1] - max(0.0, sgn * 7 * math.sin(a)))
        P['sway'] = -0.9 + 0.5 * math.sin(a * 2)
        out.append(('run', P, 3.0 + i * 0.5))
    return out

def motion_clips(S):
    g = S['guard']; out = run_cycle(S)
    out += [('fall', mix(S['hurt'], S['kneel'], 0.5), 2.4), ('fall', mix(S['kneel'], S['down'], 0.5), 1.0)]
    cast = S['cast']
    out += [('win', dict(mix(g, cast, 0.5), glow=140), 1.2), ('win', dict(cast, glow=200, sway=0.5), 2.0), ('win', dict(cast, glow=235, sway=1.0), 2.8)]
    out += [('recover', mix(S['hurt'], g, 0.5), 1.4)]
    return out
