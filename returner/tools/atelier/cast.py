# cast.py: who the atelier draws, and in which fighting style.
import heroes, folk, beast, moves
CAST = dict(
    ronan=dict(fn=heroes.ronan, st=moves.SWORD, bg=((150, 44, 70), (34, 14, 44))),
    ronan_sky=dict(fn=heroes.ronan, st={**moves.SWORD, 'glow': 'ggold'}, kw=dict(sky=True), bg=((150, 44, 70), (34, 14, 44))),
    lys=dict(fn=heroes.lys, st=moves.STAFF, bg=((66, 74, 150), (22, 18, 56)), por=dict(k=2.8)),
    baird=dict(fn=heroes.baird, st=moves.SHIELD, bg=((104, 66, 84), (30, 18, 44)), w=78, por=dict(k=2.7)),
    varric=dict(fn=heroes.varric, st=moves.GREAT, canvas=(640, 390, 300, 350), sheet=2000, bg=((140, 26, 50), (22, 8, 30)), por=dict(k=2.5, yaw=48)),
    varric_iron=dict(fn=heroes.varric, st={**moves.GREAT, 'glow': 'gred'}, kw=dict(sword='iron'), sheet=2000, bg=((140, 26, 50), (22, 8, 30)), por=dict(k=2.5, yaw=48)),
    varric_p2=dict(fn=heroes.varric, st={**moves.GREAT, 'glow': 'gviolet'}, kw=dict(sword='broken'), sheet=2000, bg=((140, 26, 50), (22, 8, 30)), por=dict(k=2.5, yaw=48)),
    selene=dict(fn=folk.selene, st=moves.TWIN, bg=((96, 58, 160), (24, 14, 52))),
    highway_bandit=dict(fn=folk.bandit, st=moves.CHOP, bg=((84, 78, 56), (24, 20, 30))),
    fallen_adventurer=dict(fn=folk.fallen, st=moves.BROKEN, bg=((40, 92, 84), (14, 22, 36))),
    ashen_squire=dict(fn=folk.squire, st={**moves.SHIELD, 'glow': 'gred', 'reach': 50, 'near': 14}, bg=((110, 40, 52), (24, 16, 30))),
    banner_shade=dict(fn=folk.shade, st=moves.FLOAT, sheet=1600, bg=((110, 26, 50), (18, 10, 26))),
    royal_soldier=dict(fn=folk.soldier, st=moves.SPEARMAN, sheet=1500, bg=((60, 86, 160), (18, 20, 52))),
    royal_inquisitor=dict(fn=folk.inquisitor, st={**moves.POLE, 'glow': 'ggold'}, sheet=1700, bg=((60, 86, 160), (18, 20, 52))),
    gatekeeper=dict(fn=folk.gatekeeper, st=moves.GATE, sheet=2000, w=130, bg=((130, 76, 40), (26, 16, 34)), por=dict(k=1.9)),
    wounded_knight=dict(fn=folk.knight, st=moves.KNIGHT, bg=((120, 84, 50), (28, 18, 34))),
    veteran=dict(fn=folk.veteran, st={**moves.CLAYMORE, 'glow': 'gwhite'}, sheet=1600, bg=((70, 96, 74), (20, 22, 34)), por=dict(k=2.8)),
    feral_wolf=dict(fn=beast.wolf, st=beast.WOLF, w=96, bg=((92, 74, 54), (24, 18, 30)), por=dict(k=2.5, pose=dict(yaw=40, neck=(12, 14), head=-4, jaw=.55))),
)
