# storyboard.py: every close shot of the cutscenes. who, how they stand (pose, set), how close (k art pixels
# to a unit), the picture's size, what it is centred on (at, fx, fy) and how high the camera is (elev: below
# zero looks up at them). frames: poses played in order; without it the wind loops.
CU = dict(k=5, size=(660, 314), fx=.55); LOW = dict(k=2.6, size=(520, 314), at='chest', elev=-10, fy=.47)
HERO = dict(ronan=(38, 'wind'), lys=(38, 'guard'), baird=(38, 'wind'))
SHOTS = dict(
    knight_bow=dict(who='wounded_knight', k=3.4, size=(440, 314), pose='kneel', set=dict(yaw=52, hd=(34, 0, 0)), at='chest', fy=.45),
    knight_rise=dict(who='wounded_knight', k=6, size=(420, 314), pose='kneel', still=False, frames=[dict(hd=(h, 0, 0), yaw=44, ph=i) for i, h in enumerate((40, 34, 22, 8, -4))]),
    knight_ask=dict(who='wounded_knight', k=9, size=(460, 314), pose='kneel', set=dict(yaw=62, hd=(-6, 0, 0)), at='eye', fy=.48),
    knight_reach=dict(who='wounded_knight', k=3.4, size=(520, 314), pose='cast', set=dict(yaw=40, hd=(-18, 0, 0)), fy=.5),
    march=dict(who='royal_soldier', k=2.5, size=(400, 314), at='ground', fx=.5, fy=.97, march=1, set=dict(yaw=40), frames=[{}] * 4),
    march_feet=dict(who='royal_soldier', k=6, size=(420, 314), at='ground', fy=.94, march=1, set=dict(yaw=34), frames=[{}] * 4, elev=2),
    inq_point=dict(who='royal_inquisitor', k=3.6, size=(660, 314), at='chest', still=True, fx=.55, fy=.52, frames=[dict(pose='guard', yaw=50), dict(pose='mid', yaw=50), dict(pose='hit', yaw=50, ph=1), dict(pose='hit', yaw=50, ph=3)]),
    inq_eyes=dict(who='royal_inquisitor', k=11, size=(560, 170), set=dict(yaw=56, hd=(4, 0, 0)), at='eye', fy=.5),
    vet_face=dict(who='veteran', **CU, set=dict(yaw=36, hd=(-6, 0, 0))),
    vet_stand=dict(who='veteran', **LOW, pose='wind', set=dict(yaw=36)),
    varric_fall=dict(who='varric', k=2.2, size=(760, 314), at='chest', fy=.55, pose='mid', set=dict(yaw=36, wind=1.2)),
    varric_land=dict(who='varric', k=2.5, size=(640, 314), at='chest', fy=.5, pose='hit', set=dict(yaw=40)),
    varric_rise=dict(who='varric', k=4.6, size=(1000, 314), fx=.66, still=False, frames=[dict(hd=(h, 0, 0), yaw=y, ph=i) for i, (h, y) in enumerate(((30, 30), (20, 36), (6, 44), (-4, 50)))]),
    varric_eyes=dict(who='varric', k=11, size=(560, 170), set=dict(yaw=60, hd=(0, 0, 0)), at='eye', fy=.5),
    bandit=dict(who='highway_bandit', **CU, set=dict(yaw=40, hd=(6, 0, 0))),
    fallen=dict(who='fallen_adventurer', k=3, size=(480, 200), at='chest', pose='down', fy=.5, frames=[{}]),
    squire=dict(who='ashen_squire', k=3, size=(480, 200), at='chest', pose='down', fy=.5, frames=[{}]),
)
for h, (yaw, up) in HERO.items():
    SHOTS[h + '_face'] = dict(who=h, **CU, set=dict(yaw=yaw, hd=(0, 0, 0)))
    SHOTS[h + '_shock'] = dict(who=h, **{**CU, 'k': 6.4}, set=dict(yaw=yaw + 6, hd=(4, 0, 0), mouth=.8, wind=.4))
    SHOTS[h + '_stand'] = dict(who=h, **LOW, pose=up, set=dict(yaw=yaw))
