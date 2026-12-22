# moves.py: how each fighting style stands, strikes, casts, runs, is hurt and falls, as 3D poses.
import math
from body import mixpose, REST

def S(**k): return {**REST, **k}
SWORD = dict(
    guard=S(yaw=24, pel=(-1, 0, 49), pr=(12, 0, -14), sp=(22, 0, -30), hd=(-10, -2, 0), fN=(33, -7, 0, -10, 0), fF=(-33, 8, 2, -40, 14), kN=(1, -.35, 0), kF=(.8, .5, .1), hN=(24, -20, 48), hF=(-14, 16, 58), eN=(-.6, -.8, .1), eF=(-.8, .6, .3), w=(-12, -4, 0), wind=.72),
    wind=S(yaw=24, pel=(-8, 0, 50), pr=(2, 0, -26), sp=(-8, 0, -56), hd=(2, 22, 0), fN=(28, -7, 0, -8, 0), fF=(-34, 8, 0, -44, 0), kF=(.8, .5, .1), hN=(-20, -16, 99), hF=(24, 6, 82), eN=(-.5, -.8, .2), eF=(-.1, .7, -.8), w=(148, 10, 0), wind=.5),
    mid=S(yaw=24, pel=(4, 0, 50), pr=(12, 0, -8), sp=(12, 0, -14), hd=(-6, 0, 0), fN=(38, -7, 0, -6, 0), fF=(-34, 8, 2, -34, 18), kF=(.8, .5, .1), hN=(16, -16, 113), hF=(6, 18, 74), eN=(-.3, -.8, .4), eF=(-.7, .7, 0), w=(72, 0, 0), wind=.85),
    hit=S(yaw=24, pel=(13, 0, 40), pr=(20, 0, 2), sp=(42, 0, 12), hd=(-28, -8, 0), fN=(47, -7, 0, -4, 0), fF=(-36, 8, 5, -26, 38), kN=(1, -.3, 0), kF=(.8, .4, 0), hN=(43, -12, 44), hF=(-24, 22, 62), eN=(-.3, -.9, -.2), eF=(-.7, .7, .4), w=(-26, 0, 0), wind=1.0),
    cast=S(yaw=24, pel=(-2, 0, 54), pr=(2, 0, -14), sp=(-6, 0, -26), hd=(-16, 4, 0), fN=(24, -8, 0, -8, 0), fF=(-26, 8, 0, -38, 0), hN=(10, -14, 112), hF=(-12, 22, 52), eN=(-.2, -.9, .3), eF=(-.8, .6, 0), w=(86, 0, 0), wind=.9, hot=1),
    hurt=S(yaw=24, pel=(-10, 0, 52), pr=(-10, 0, -8), sp=(-26, 6, -16), hd=(-24, -6, 0), fN=(20, -8, 0, -6, 0), fF=(-34, 9, 0, -36, 0), hN=(6, -28, 48), hF=(4, 24, 84), eN=(-.6, -.7, -.3), eF=(-.5, .8, 0), w=(-52, -10, 0), wind=.25, closed=.9, mouth=.8),
    dash=S(yaw=18, pel=(8, 0, 42), pr=(32, 0, -4), sp=(60, 0, -12), hd=(-56, 0, 0), fN=(36, -7, 3, -4, -8), fF=(-50, 8, 13, -10, 62), hN=(-24, -20, 52), hF=(20, 16, 58), eN=(-.6, -.6, .6), eF=(-.6, .7, .2), w=(176, 4, 0), wind=1.08),
    block=S(yaw=24, pel=(-6, 0, 48), pr=(8, 0, -16), sp=(10, 0, -32), hd=(-2, 6, 0), fN=(28, -7, 0, -8, 0), fF=(-32, 8, 0, -40, 0), hN=(24, -14, 66), hF=(24, 4, 80), eN=(-.4, -.8, -.3), eF=(-.4, .8, -.4), w=(62, 0, 0), wind=.6),
    kneel=S(yaw=24, pel=(-5, 0, 28), pr=(18, 0, -10), sp=(40, 0, -18), hd=(14, 0, 0), fN=(19, -8, 0, -6, 0), fF=(-32, 9, 7, -16, 62), kN=(1, -.3, .3), kF=(1, .3, -.6), hN=(27, -12, 56), hF=(-2, 14, 30), eN=(-.5, -.8, 0), eF=(-.7, .7, .2), w=(-86, 0, 0), wind=.2),
    down=S(yaw=20, pel=(6, 0, 8), pr=(-84, 0, 0), sp=(-84, 4, 6), hd=(-4, -30, 0), fN=(62, -10, 5, -20, -58), fF=(52, 13, 5, 24, -62), kN=(.2, -.4, 1), kF=(.2, .5, 1), hN=(6, -34, 3), hF=(-46, 34, 4), eN=(-.3, -.8, .3), eF=(-.2, .8, .3), w=(1, -32, 90), wind=1.0, closed=1),
    win=S(yaw=30, pel=(0, 0, 58), pr=(0, 0, -12), sp=(-6, 0, -20), hd=(-12, 0, 0), fN=(15, -9, 0, -10, 0), fF=(-15, 9, 0, -36, 0), hN=(12, -14, 116), hF=(4, 17, 60), eN=(-.2, -.9, .3), eF=(-.8, .8, 0), w=(78, 0, 0), wind=.8),
    runhand=dict(hN=(-20, -20, 54), w=(172, 6, 0), hF=(6, 17, 66)), reach=67, near=16, glow='gred')

STAFF = dict(
    guard=S(yaw=38, pel=(0, 0, 63), pr=(0, 0, 0), sp=(3, 0, 4), hd=(-2, -6, 0), fN=(8, -7, 0, -6, 0), fF=(-9, 7, 0, -22, 0), hN=(25, -14, 70), hF=(9, 15, 74), eN=(-.4, -.8, -.5), eF=(-.5, .8, -.5), w=(78, 0, 0), wind=.6),
    wind=S(yaw=38, pel=(-4, 0, 62), pr=(-3, 0, -6), sp=(-8, 0, -14), hd=(2, 4, 0), fN=(8, -7, 0, -6, 0), fF=(-11, 7, 0, -22, 0), hN=(6, -18, 90), hF=(22, 14, 84), eN=(-.5, -.8, -.2), eF=(-.3, .8, -.5), w=(112, 0, 0), wind=.5),
    mid=S(yaw=36, pel=(2, 0, 62), pr=(4, 0, 0), sp=(6, 0, 0), hd=(-4, 0, 0), fN=(13, -7, 0, -6, 0), fF=(-11, 7, 0, -22, 6), hN=(20, -14, 92), hF=(16, 16, 88), eN=(-.4, -.8, -.3), w=(74, 0, 0), wind=.75),
    hit=S(yaw=32, pel=(7, 0, 58), pr=(8, 0, 6), sp=(16, 0, 14), hd=(-12, -8, 0), fN=(24, -7, 0, -4, 0), fF=(-13, 7, 3, -18, 22), hN=(35, -10, 80), hF=(-8, 22, 88), eN=(-.3, -.9, -.3), eF=(-.5, .8, .1), w=(30, 0, 0), wind=1.0),
    cast=S(yaw=38, pel=(0, 0, 64), pr=(-4, 0, 0), sp=(-10, 0, 0), hd=(-14, -4, 0), fN=(7, -7, 0, -6, 0), fF=(-8, 7, 0, -24, 0), hN=(16, -20, 99), hF=(16, 22, 102), eN=(-.3, -.8, -.4), eF=(-.3, .8, -.4), w=(88, 0, 0), wind=.95),
    hurt=S(yaw=36, pel=(-8, 0, 60), pr=(-8, 0, 0), sp=(-20, 4, -4), hd=(-20, -4, 0), fN=(8, -7, 0, -6, 0), fF=(-20, 8, 0, -24, 0), hN=(14, -22, 72), hF=(-2, 22, 94), eN=(-.5, -.8, -.4), eF=(-.6, .8, 0), w=(106, -10, 0), wind=.2, closed=.9, mouth=.6),
    dash=S(yaw=26, pel=(6, 0, 57), pr=(20, 0, 0), sp=(36, 0, 0), hd=(-34, 0, 0), fN=(24, -7, 3, -4, -6), fF=(-32, 7, 10, -10, 50), hN=(8, -20, 66), hF=(-14, 20, 76), eN=(-.6, -.7, -.2), eF=(-.7, .6, .3), w=(32, 0, 0), wind=1.05),
    block=S(yaw=36, pel=(-4, 0, 60), pr=(2, 0, -4), sp=(4, 0, -8), hd=(4, 0, 0), fN=(10, -7, 0, -6, 0), fF=(-14, 7, 0, -22, 0), hN=(22, -12, 78), hF=(23, 8, 92), eN=(-.4, -.8, -.4), eF=(-.3, .8, -.5), w=(94, 0, 0), wind=.55),
    kneel=S(yaw=36, pel=(-4, 0, 30), pr=(12, 0, 0), sp=(28, 0, 0), hd=(16, 0, 0), fN=(14, -8, 0, -6, 0), fF=(-26, 8, 7, -16, 60), kF=(1, .3, -.6), hN=(25, -14, 62), hF=(8, 12, 40), eN=(-.4, -.8, -.4), eF=(-.6, .8, 0), w=(84, 0, 0), wind=.2),
    down=S(yaw=22, pel=(6, 0, 8), pr=(-84, 0, 0), sp=(-84, 0, 6), hd=(-2, -30, 0), fN=(60, -8, 5, -16, -60), fF=(56, 9, 5, 16, -62), kN=(.2, -.3, 1), kF=(.2, .4, 1), hN=(4, -34, 3), hF=(-46, 30, 4), eN=(-.3, -.8, .3), eF=(-.2, .8, .3), w=(2, -24, 0), wind=1.0, closed=1),
    win=S(yaw=40, pel=(0, 0, 64), pr=(-2, 0, 0), sp=(-4, 0, 0), hd=(-6, -4, 0), fN=(6, -7, 0, -6, 0), fF=(-7, 7, 0, -24, 0), hN=(22, -16, 86), hF=(10, 12, 88), eN=(-.4, -.8, -.4), eF=(-.3, .8, -.6), w=(84, 0, 0), wind=.85),
    runhand=dict(hN=(12, -20, 68), w=(46, 0, 0), hF=(0, 18, 70)), reach=63, near=34, glow='gcyan', thrust=True)

SHIELD = dict(
    guard=S(yaw=30, pel=(0, 0, 54), pr=(6, 0, -6), sp=(14, 0, -14), hd=(-4, -6, 0), fN=(-22, -12, 0, -24, 0), fF=(24, 10, 0, -4, 0), kN=(.9, -.5, .1), hN=(-17, -26, 54), hF=(27, 12, 60), eN=(-.7, -.7, -.1), eF=(-.3, .9, -.4), w=(112, -10, 0), wind=.45, shield=(-26, 2)),
    wind=S(yaw=30, pel=(-6, 0, 53), pr=(0, 0, -16), sp=(-6, 0, -36), hd=(0, 14, 0), fN=(-26, -12, 0, -26, 0), fF=(22, 10, 0, -4, 0), kN=(.9, -.5, .1), hN=(-24, -20, 108), hF=(28, 10, 70), eN=(-.5, -.8, .2), eF=(-.3, .9, -.4), w=(140, 0, 0), wind=.4, shield=(-20, 0)),
    mid=S(yaw=30, pel=(4, 0, 53), pr=(10, 0, -4), sp=(12, 0, -8), hd=(-6, 0, 0), fN=(4, -12, 2, -16, 10), fF=(18, 10, 0, -4, 0), kN=(.9, -.4, .1), hN=(18, -18, 122), hF=(16, 18, 66), eN=(-.3, -.8, .3), eF=(-.6, .8, -.2), w=(76, 0, 0), wind=.65, shield=(-10, 6)),
    hit=S(yaw=30, pel=(12, 0, 45), pr=(20, 0, 4), sp=(36, 0, 16), hd=(-20, -8, 0), fN=(38, -12, 0, -8, 0), fF=(-22, 10, 5, -14, 34), hN=(46, -14, 54), hF=(4, 26, 62), eN=(-.3, -.9, -.2), eF=(-.7, .8, 0), w=(-18, 0, 0), wind=.85, shield=(10, 6)),
    cast=S(yaw=32, pel=(-1, 0, 57), pr=(0, 0, -6), sp=(-6, 0, -12), hd=(-14, 0, 0), fN=(-17, -12, 0, -22, 0), fF=(18, 10, 0, -4, 0), hN=(8, -20, 124), hF=(28, 12, 66), eN=(-.2, -.9, .2), eF=(-.3, .9, -.4), w=(88, 0, 0), wind=.7, shield=(-26, 0)),
    hurt=S(yaw=30, pel=(-8, 0, 52), pr=(-8, 0, -6), sp=(-20, 4, -10), hd=(-18, 0, 0), fN=(-28, -12, 0, -26, 0), fF=(16, 10, 0, -4, 0), hN=(-20, -32, 60), hF=(18, 20, 78), eN=(-.6, -.7, -.3), eF=(-.3, .9, -.3), w=(66, -20, 0), wind=.2, shield=(-34, -16), closed=.9),
    dash=S(yaw=24, pel=(8, 0, 48), pr=(22, 0, -4), sp=(40, 0, -10), hd=(-34, 0, 0), fN=(-44, -10, 11, -12, 58), fF=(36, 9, 2, -2, -6), hN=(-28, -24, 58), hF=(38, 8, 62), eN=(-.6, -.6, .4), eF=(-.3, .9, -.3), w=(164, 0, 0), wind=1.0, shield=(-18, 8)),
    block=S(yaw=30, pel=(-2, 0, 46), pr=(12, 0, -4), sp=(20, 0, -8), hd=(4, 0, 0), fN=(-26, -12, 0, -24, 0), fF=(24, 10, 0, -4, 0), hN=(-16, -26, 50), hF=(33, 6, 64), eN=(-.7, -.7, -.1), eF=(-.3, .9, -.3), w=(118, 0, 0), wind=.4, shield=(-22, 0), sup=4),
    kneel=S(yaw=30, pel=(-4, 0, 29), pr=(16, 0, -4), sp=(30, 0, -10), hd=(16, 0, 0), fN=(-28, -11, 7, -16, 62), fF=(20, 10, 0, -4, 0), kN=(1, -.3, -.6), hN=(-10, -28, 28), hF=(30, 10, 40), eN=(-.7, -.7, .1), eF=(-.3, .9, -.3), w=(20, -20, 0), wind=.15, shield=(-28, 0)),
    down=S(yaw=20, pel=(6, 0, 11), pr=(-84, 0, 0), sp=(-84, 0, 4), hd=(6, -30, 0), fN=(60, -12, 6, -20, -58), fF=(54, 14, 6, 20, -60), kN=(.2, -.4, 1), kF=(.2, .5, 1), hN=(4, -40, 4), hF=(4, 26, 26), eN=(-.3, -.8, .3), eF=(-.2, .9, .1), w=(2, -20, 0), wind=1.0, shield=(-60, -62), closed=1),
    win=S(yaw=34, pel=(0, 0, 59), pr=(0, 0, -4), sp=(-4, 0, -8), hd=(-10, 0, 0), fN=(-13, -12, 0, -22, 0), fF=(13, 10, 0, -6, 0), hN=(6, -24, 122), hF=(20, 18, 54), eN=(-.2, -.9, .2), eF=(-.3, .9, -.4), w=(82, 0, 0), wind=.55, shield=(-30, 0)),
    runhand=dict(hN=(-22, -26, 60), w=(140, 0, 0), hF=(30, 11, 64)), reach=46, near=10, glow='ggold')

GREAT = dict(
    guard=S(yaw=42, pel=(0, 0, 60), pr=(2, 0, -6), sp=(4, 0, -10), hd=(8, -2, 0), fN=(17, -13, 0, -14, 0), fF=(-16, 12, 0, -30, 0), hN=(17, -21, 58), hF=(-7, 22, 58), eN=(-.7, -.7, .1), eF=(-.8, .6, .2), w=(-34, 14, 0), wind=.72),
    wind=S(yaw=30, pel=(-8, 0, 57), pr=(-2, 0, -20), sp=(-12, 0, -48), hd=(10, 24, 0), fN=(22, -11, 0, -12, 0), fF=(-28, 12, 0, -36, 0), hN=(-20, -16, 104), hF=(16, 10, 94), eN=(-.5, -.8, .3), eF=(-.2, .8, -.5), w=(142, 8, 0), wind=.6),
    mid=S(yaw=28, pel=(4, 0, 56), pr=(10, 0, -6), sp=(12, 0, -10), hd=(0, 0, 0), fN=(33, -10, 0, -8, 0), fF=(-30, 12, 3, -28, 18), hN=(14, -14, 118), hF=(8, 4, 108), eN=(-.3, -.8, .4), eF=(-.3, .8, .2), w=(70, 0, 0), wind=.9),
    hit=S(yaw=28, pel=(13, 0, 46), pr=(20, 0, 4), sp=(40, 0, 12), hd=(-20, -8, 0), fN=(45, -9, 0, -6, 0), fF=(-35, 12, 5, -22, 36), hN=(42, -13, 50), hF=(-20, 26, 74), eN=(-.3, -.9, -.2), eF=(-.7, .7, .4), w=(-22, 0, 0), wind=1.05),
    cast=S(yaw=38, pel=(-2, 0, 63), pr=(-2, 0, -8), sp=(-8, 0, -16), hd=(0, 4, 0), fN=(15, -12, 0, -14, 0), fF=(-18, 12, 0, -30, 0), hN=(9, -17, 114), hF=(-12, 30, 72), eN=(-.2, -.9, .2), eF=(-.6, .8, 0), w=(87, 0, 0), wind=1.0),
    hurt=S(yaw=34, pel=(-9, 0, 57), pr=(-8, 0, -6), sp=(-22, 5, -14), hd=(-12, 0, 0), fN=(16, -12, 0, -12, 0), fF=(-30, 12, 0, -32, 0), hN=(8, -30, 58), hF=(2, 30, 86), eN=(-.6, -.7, -.2), eF=(-.5, .8, 0), w=(-48, -8, 0), wind=.25),
    dash=S(yaw=22, pel=(8, 0, 50), pr=(28, 0, -4), sp=(54, 0, -10), hd=(-44, 0, 0), fN=(35, -9, 3, -4, -8), fF=(-46, 11, 13, -10, 60), hN=(-22, -22, 60), hF=(18, 20, 62), eN=(-.6, -.6, .5), eF=(-.6, .7, .2), w=(172, 4, 0), wind=1.1),
    block=S(yaw=34, pel=(-4, 0, 57), pr=(6, 0, -10), sp=(8, 0, -20), hd=(6, 4, 0), fN=(24, -11, 0, -12, 0), fF=(-26, 12, 0, -34, 0), hN=(22, -15, 60), hF=(20, 6, 84), eN=(-.5, -.8, -.2), eF=(-.3, .8, -.5), w=(66, 0, 0), wind=.6),
    kneel=S(yaw=34, pel=(-4, 0, 29), pr=(14, 0, -6), sp=(30, 0, -12), hd=(20, 0, 0), fN=(19, -11, 0, -8, 0), fF=(-28, 12, 7, -16, 60), kF=(1, .3, -.6), hN=(27, -10, 74), hF=(24, 4, 66), eN=(-.4, -.8, -.2), eF=(-.4, .8, -.2), w=(-87, 0, 0), wind=.25),
    down=S(yaw=20, pel=(6, 0, 9), pr=(-84, 0, 0), sp=(-84, 0, 4), hd=(8, -30, 0), fN=(60, -11, 5, -18, -58), fF=(54, 13, 5, 20, -60), kN=(.2, -.4, 1), kF=(.2, .5, 1), hN=(6, -36, 4), hF=(-46, 34, 4), eN=(-.3, -.8, .3), eF=(-.2, .8, .3), w=(1, -24, 90), wind=1.0),
    win=S(yaw=42, pel=(0, 0, 62), pr=(0, 0, -4), sp=(-2, 0, -8), hd=(4, 0, 0), fN=(13, -13, 0, -14, 0), fF=(-13, 12, 0, -30, 0), hN=(22, -8, 74), hF=(22, 3, 66), eN=(-.4, -.8, -.2), eF=(-.4, .8, -.2), w=(-88, 0, 0), wind=.95),
    runhand=dict(hN=(-18, -22, 60), w=(166, 4, 0), hF=(6, 22, 72)), reach=104, near=30, glow='ggold')

def tweak(st, **over):
    """a style made from another: over = clip -> the numbers that differ"""
    out = dict(st)
    for k, v in over.items(): out[k] = {**out[k], **v} if k in out and isinstance(out[k], dict) else v
    return out
# both hands on a long shaft
POLE = tweak(GREAT, guard=dict(yaw=28, pel=(0, 0, 55), pr=(8, 0, -10), sp=(14, 0, -22), hd=(-6, 4, 0), fN=(-26, -9, 0, -26, 0), fF=(27, 10, 0, -6, 0), hN=(-13, -17, 58), w=(6, 4, 0), lead=33),
    wind=dict(hN=(-10, -16, 92), w=(128, 6, 0), lead=24, fN=(-30, -9, 0, -26, 0), fF=(22, 10, 0, -6, 0)), mid=dict(hN=(8, -14, 98), w=(66, 0, 0), lead=26, fN=(-22, -10, 2, -20, 14), fF=(34, 10, 0, -6, 0)), hit=dict(hN=(20, -14, 58), w=(-14, 0, 0), lead=30, fN=(-36, -9, 5, -16, 36), fF=(43, 10, 0, -4, 0)),
    cast=dict(hN=(13, -12, 82), w=(86, 0, 0), lead=20), hurt=dict(hN=(2, -24, 58), w=(24, 0, 0), lead=26), dash=dict(hN=(-14, -18, 56), w=(4, 0, 0), lead=34), block=dict(hN=(14, -14, 62), w=(72, 0, 0), lead=26), kneel=dict(hN=(26, -12, 50), w=(86, 0, 0), lead=18), win=dict(hN=(20, -14, 66), w=(87, 0, 0), lead=0, hF=(-6, 22, 58)), runhand=dict(hN=(-12, -18, 58), w=(14, 0, 0), hF=(14, 14, 62)))
POLE['reach'], POLE['near'] = 76, 40
# a greatsword in two hands
CLAYMORE = tweak(GREAT, guard=dict(yaw=28, pel=(0, 0, 54), pr=(8, 0, -10), sp=(14, 0, -20), hd=(-6, 4, 0), fN=(-24, -9, 0, -26, 0), fF=(26, 10, 0, -6, 0), hN=(14, -13, 56), w=(56, 6, 0), lead=-9), wind=dict(lead=-9), mid=dict(lead=-9), hit=dict(lead=-9), cast=dict(lead=-9), block=dict(lead=-9, w=(80, 0, 0)), dash=dict(lead=0), win=dict(lead=0))
CLAYMORE['reach'], CLAYMORE['near'] = 86, 30
SPEARMAN = tweak(SHIELD, guard=dict(w=(84, -4, 0), hN=(-13, -25, 62)), wind=dict(w=(150, 0, 0), hN=(-18, -20, 96)), hit=dict(w=(-10, 0, 0)), block=dict(w=(86, 0, 0)), runhand=dict(hN=(-18, -24, 62), w=(24, 0, 0), hF=(30, 11, 64))); SPEARMAN['reach'], SPEARMAN['near'] = 72, 40; SPEARMAN['glow'] = 'gwhite'
TWIN = tweak(SWORD, guard=dict(pel=(0, 0, 50), hN=(22, -20, 54), hF=(8, 18, 54), w=(14, -4, 0), ow=34, sp=(18, 0, -26)), wind=dict(ow=60), mid=dict(ow=30), hit=dict(ow=130, hF=(-20, 22, 58)), dash=dict(ow=168, hF=(-26, 18, 66)), cast=dict(ow=70, hF=(6, 24, 96)), block=dict(ow=70), hurt=dict(ow=40), kneel=dict(ow=-40, w=(-62, 0, 0), hN=(24, -16, 40)), down=dict(ow=170), win=dict(ow=-30), runhand=dict(hN=(-20, -20, 58), w=(168, 6, 0), hF=(-6, 20, 60))); TWIN['reach'], TWIN['near'], TWIN['glow'] = 43, 12, 'gviolet'
FLOAT = tweak(STAFF, guard=dict(yaw=34, hN=(22, -14, 76)), wind=dict(yaw=34), kneel=dict(pel=(-4, 0, 40)), hit=dict(w=(36, 0, 0))); FLOAT['glow'] = 'gred'
KNIGHT = tweak(SWORD, guard=SWORD['kneel']); KNIGHT['glow'], KNIGHT['reach'] = 'gcyan', 55
CHOP = tweak(SWORD); CHOP['glow'], CHOP['reach'], CHOP['near'] = 'gwhite', 47, 14
BROKEN = tweak(SWORD, guard=dict(sp=(28, 0, -26), hd=(-4, 0, 8), hF=(8, 20, 50), wind=.6)); BROKEN['glow'], BROKEN['reach'], BROKEN['near'] = 'ggreen', 35, 10
GATE = tweak(GREAT, guard=dict(yaw=34, w=(-28, 10, 0), hN=(20, -26, 60), hF=(-2, 28, 58), fN=(18, -15, 0, -14, 0), fF=(-20, 14, 0, -28, 0), pel=(0, 0, 58), sp=(12, 0, -10))); GATE['reach'], GATE['near'] = 80, 20

def path(st, t):
    """the strike: wind (0) through the top (.5) to the hit (1), as one smooth curve"""
    a, b, c = st['wind'], st['mid'], st['hit']; out = {}
    for k in a:
        x, y, z = a[k], b.get(k), c.get(k)
        q = lambda x, y, z: x + (y - x) * t * 2 + (x - 2 * y + z) * (t * 2) * (t * 2 - 1) / 2
        out[k] = tuple(q(*v) for v in zip(x, y, z)) if isinstance(x, tuple) else q(x, y, z) if isinstance(x, (int, float)) and y is not None and z is not None else x
    return out

def run(st, i, n=8):
    p = 2 * math.pi * i / n; g = st['guard']; r = dict(st['dash']); f = lambda a: (34 * math.cos(a), max(0, -math.sin(a)) * 17)
    xn, zn = f(p); xf, zf = f(p + math.pi); lean = .62; r['pel'] = (3, 0, 55 + 2.6 * math.cos(2 * p + .6)); r['pr'] = tuple(v * .5 for v in r['pr']); r['sp'] = (26, 0, -10 + 7 * math.cos(p)); r['hd'] = (-22, 0, 0)
    pt = lambda a: 55 * max(0, -math.sin(a - .7)) - 16 * max(0, math.cos(a)) ** 3
    yn, yf = g['fN'][1], g['fF'][1]; r['fN'] = (xn, yn, zn, -4, pt(p)); r['fF'] = (xf, yf, zf, -8, pt(p + math.pi)); r['kN'] = (1, -.2, .1); r['kF'] = (1, .2, .1); r['wind'] = .95; r['ph'] = p; r['yaw'] = min(26, g['yaw'])
    h = st['runhand']; sw = math.cos(p); r['hN'] = (h['hN'][0] - 7 * sw, h['hN'][1], h['hN'][2] + 2 * math.sin(2 * p)); r['hF'] = (h['hF'][0] + (13 if 'shield' not in g else 3) * sw, h['hF'][1], h['hF'][2] + 4 * abs(sw)); r['w'] = (h['w'][0] + 4 * math.sin(p), *h['w'][1:])
    return r

HOLD = [-1.25, -.95, -.62, -.3, 0.0, .3, .55, .85]
SWING = [-.95, -.45, .05, .5]
def clips(st):
    """[(clip, pose, trail)]: every frame of a fighter, in order"""
    g = st['guard']; out = []; tau = 2 * math.pi
    for i in range(8):
        a = tau * i / 8; b = math.sin(a); q = dict(g, ph=a, pel=(g['pel'][0], g['pel'][1], g['pel'][2] + 1.0 * b), sp=(g['sp'][0] - 1.6 * math.sin(a - .5), *g['sp'][1:])); q['hN'] = (g['hN'][0], g['hN'][1], g['hN'][2] + 1.5 * math.sin(a - .7)); q['hF'] = (g['hF'][0], g['hF'][1], g['hF'][2] + 1.5 * math.sin(a - .9)); q['w'] = (g['w'][0] + 1.3 * math.sin(a - 1), *g['w'][1:]); out.append(('idle', q, None))
    for r in HOLD:
        if r < 0: q = mixpose(g, st['wind'], (r / -1.25) ** .8); 
        elif r > 0: q = mixpose(g, st['hit'], min(1, r / .85) ** .8)
        else: continue
        out.append(('hold', dict(q, ph=2.2 * r + 1), None))
    for j, t in enumerate((.26, .52, .78, 1.0)): out.append(('swing', dict(path(st, t), ph=1.5 + j * .8, hot=1), (max(0, t - .62), t)))
    for t, p in ((.5, .6), (.85, 1.5), (1, 2.4), (1, 3.6)): out.append(('cast', dict(mixpose(g, st['cast'], t), ph=p, hot=1), None))
    for k, p in (('hurt', 2.0), ('dash', 3.0), ('block', .4), ('kneel', 1.0), ('down', 0.0)): out.append((k, dict(st[k], ph=p), None))
    for i in range(8): out.append(('run', run(st, i), None))
    out.append(('fall', dict(mixpose(st['hurt'], st['kneel'], .55), ph=2.4), None)); f2 = dict(mixpose(st['kneel'], st['down'], .5), ph=.8); out.append(('fall', f2, None))
    for t, p in ((.5, .5), (1, 1.4), (1, 3.0), (1, 4.6)): out.append(('win', dict(mixpose(g, st['win'], t), ph=p), None))
    out.append(('recover', dict(mixpose(st['hurt'], g, .6), ph=2.6), None)); return out
