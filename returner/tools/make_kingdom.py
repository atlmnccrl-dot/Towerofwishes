"""The kingdom: one hand-built pixel-art world map of the Last Horizon, for the journey screen.

Built offline in code, in the house style of make_plate7.py (whose colour helpers this imports): an
art canvas of 1100 x 620 pixels, each drawn as 3 x 3 screen pixels, hard edges, short colour ramps
that meet in an ordered (Bayer) dither; only mist, smoke, fog and light are soft. No picture is read
and no image generator is used. Fixed seeds: the same map every run.

The view is a classic painted overworld seen from high in the south (3/4 bird's-eye): the ground is
flat, everything that stands (trees, peaks, walls, towers, ships) is drawn upright and in depth order.
Dusk turning to night: the last warm light lies on the western sea, the east sinks into night, and at
the far east the land simply ends in a cliff over a starry void.

Geography, west to east (the road the party walks, in story order):
  1 the Frontier (festive palisade town)        8 Port Vesper (harbour, ships, lighthouse)
  2 the Forgotten Courtyard (dead fortress)     9 the Starless Steppe (war camps, standards)
  3 the Drowned Ruins (spires in a great lake)  10 the Black Crown (a crown-shaped chasm, hidden)
  4 the Hollow Archive (library-fortress)       11 the Exiled Isles (islands in fog)
  5 Emberfall (forge city, smoke, volcano)      12 the Moon-Throne (the capital, the moon above)
  6 the Mirror Marsh (still pools, wisps)       13 Where the World Ends (a gate on the last cliff)
  7 the Winter Abbey (snow peaks)
Optional side region: the Jungle, west of the Courtyard on a branch road from the Courtyard's stop:
a lush rainforest of great canopy trees and vines, a cliff with firelit cave mouths, the western river
falling into a gorge, tree huts on stilts joined by rope bridges, mist.
Secret lands are only fog with a hint inside: dragon bones in a desert (north-west), a garden
kingdom in flower, an endless spire on the north coast, a field of eternal war (south-east).

No text, letters, numbers or emblems are drawn: the game draws the labels. Each landmark keeps
clear ground around it for the UI's marker.

Writes assets/bg/kingdom.png (3300 x 1860) and assets/bg/kingdom.json (region centres, the road
stop of each region, the road as points and per leg, the jungle's branch road, all in kingdom.png pixels).
Run: python3 tools/make_kingdom.py
"""
import os, sys, math, json
import numpy as np
from PIL import Image
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_plate7 import hexs, hx, hash2, BAYER          # colour helpers shared with the plates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PNG = os.path.join(ROOT, 'assets', 'bg', 'kingdom.png')
OUT_JSON = os.path.join(ROOT, 'assets', 'bg', 'kingdom.json')
PX, AW, AH = 3, 1100, 620
F32 = np.float32
YY, XX = np.mgrid[0:AH, 0:AW]
DITH = BAYER[YY % 4, XX % 4]
HZN = 34                                   # the northern horizon (sea meets sky)
EDGE = 1066                                # where the world ends (east), before noise

# ------------------------------------------------------------------------------------------------
# palettes (night; light from the north-west; warm only where something burns)
# ------------------------------------------------------------------------------------------------
SEA = hexs('#04050d', '#060816', '#090d1f', '#0c1228', '#101932', '#14203c', '#1a2947', '#213352',
           '#293f5e', '#334c69', '#3e5a74')
FOAM = hexs('#5a7a90', '#8aa8ba', '#c4d8e2')
SKY = hexs('#05040e', '#080716', '#0c0a1e', '#120e28', '#1a1232', '#24173c', '#321d46', '#46264e')
GRASS = hexs('#0c1016', '#10151b', '#141b1f', '#182023', '#1d2626', '#222c29', '#28332d', '#2f3a31',
             '#374236', '#414b3b')
MEAD = hexs('#131619', '#191d1d', '#1f241f', '#262b22', '#2d3225', '#353a28', '#3e422c')
FARM = hexs('#1c1a14', '#262116', '#302919', '#3a301c', '#463920', '#524224', '#5e4c2a')
STEP = hexs('#110c10', '#171013', '#1e1417', '#25181a', '#2d1c1d', '#352120', '#3f2723', '#4a2e27',
            '#56352c')
ASH = hexs('#0c090d', '#120d11', '#181115', '#1f1518', '#28191b', '#311e1d', '#3c231f', '#482822')
SNOW = hexs('#262c44', '#313954', '#3e4864', '#4d5874', '#5f6b86', '#737f98', '#8a96ac', '#a4aec2',
            '#bec8d8', '#dae2ee')
ROCK = hexs('#0a0911', '#100e19', '#171522', '#1f1b2c', '#282236', '#312a41', '#3b334c', '#463d57',
            '#524863', '#5f546f')
MARSH = hexs('#091012', '#0c1517', '#101b1b', '#14211f', '#192823', '#1e2f28', '#24362d')
SAND = hexs('#2c2830', '#3a3438', '#4a4240', '#5a5048', '#6a5e52')
DUNE = hexs('#2e2626', '#3c302c', '#4c3c34', '#5c4a3c', '#6c5846')
BLIGHT = hexs('#08060d', '#0c0913', '#110c19', '#16101f', '#1c1326', '#23172d', '#2b1c35')
LAKE = hexs('#040b0e', '#061115', '#08171c', '#0b1e24', '#0f262c', '#143036', '#1a3b40', '#22484c',
            '#2c5858', '#3a6a68', '#4e8078')
ICE = hexs('#3a4a66', '#4a5c78', '#5e708a', '#74869e', '#90a2b6', '#b0c0d0')
TREE = hexs('#160c12', '#081013', '#0c171a', '#11201f', '#172a25', '#1e352b', '#284331', '#335038')
TREE_DK = hexs('#120a10', '#070c12', '#0b1418', '#101c1e', '#162624', '#1e322c', '#283f34', '#344c3c')
TREE_RED = hexs('#160c12', '#1c0810', '#2e0c14', '#46121a', '#621a20', '#842628', '#a83a34', '#c85a48')
TREE_SNOW = hexs('#160c12', '#091116', '#0e1a20', '#152429', '#1d3031', '#4a5a72', '#6e7e98', '#9aa8be')
DEADT = hexs('#0c1012', '#141c1e', '#1e2a2a', '#2a3a38')
ST = hexs('#0c0b18', '#141322', '#1d1b2e', '#272439', '#332e46', '#423a54', '#544a64', '#6a5e76',
          '#82758c')
PL = hexs('#231c2c', '#2e2434', '#3a2d3c', '#483744', '#58434c', '#6a5052', '#7e5e58', '#946e60')
WD = hexs('#0a070e', '#120c14', '#1c1218', '#28191c', '#372220', '#4a2e26', '#603c2e', '#7a4e38')
RF = hexs('#08071a', '#0e0c22', '#15122c', '#1d1836', '#272042', '#322a4e', '#40365c', '#52466c')
RT = hexs('#140a14', '#200e18', '#2e141c', '#3e1a20', '#522226', '#682c2c', '#803832', '#984638')
FI = hexs('#4a1410', '#7e2a12', '#b44a16', '#e0721c', '#f69a30', '#ffc45a', '#ffe8a0', '#fff8dc')
TEAL = hexs('#0c2a2c', '#124040', '#1a5a56', '#26786e', '#3a9a88', '#5cc0a8', '#9ae8d0', '#d8fff0')
VIO = hexs('#140a20', '#24103a', '#3a1858', '#562478', '#7a3a9c', '#a45ec0', '#d09ae0', '#f4dcff')
ROSE = hexs('#3a1020', '#5a1a2c', '#7e2638', '#a43846', '#c85058', '#e07a78', '#f4aca0', '#ffe0d0')
GOLD = hexs('#3a2410', '#5c3a14', '#86561a', '#b07a24', '#d4a030', '#f0c850', '#fff0a0')
WARM = FI[4]

# ------------------------------------------------------------------------------------------------
# basics (the same ideas as make_plate7, on this canvas)
# ------------------------------------------------------------------------------------------------
def pick(R, t, dith=1.0, d=None):
    """A ramp in hard steps; neighbouring steps meet in an ordered dither."""
    d = DITH if d is None else d
    n = len(R)
    i = np.floor(np.clip(t, 0, 1) * (n - 1) + d * dith + (1 - dith) / 2)
    return R[np.clip(i, 0, n - 1).astype(int)]

def noise(seed, sx, sy=None, w=AW, h=AH):
    sy = sy or sx
    r = np.random.default_rng(seed).random((h // sy + 3, w // sx + 3)).astype(F32)
    n = cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
    return np.clip((n - n.min()) / (n.max() - n.min() + 1e-6), 0, 1)

def fbm(seed, s, octaves=4):
    out = np.zeros((AH, AW), F32); tot = 0
    for i in range(octaves):
        a = 0.5 ** i
        out += noise(seed + i * 17, max(2, int(s / 2 ** i))) * a; tot += a
    return out / tot

def M(): return np.zeros((AH, AW), np.uint8)
def poly(m, pts, v=1): cv2.fillPoly(m, [np.array(pts, np.int32)], int(v), lineType=cv2.LINE_8)
def line(m, x0, y0, x1, y1, th=1, v=1):
    cv2.line(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), int(v), int(max(1, th)), lineType=cv2.LINE_8)
def disc(m, x, y, r, v=1): cv2.circle(m, (int(round(x)), int(round(y))), int(r), int(v), -1, lineType=cv2.LINE_8)
def ell(m, x, y, rx, ry, v=1):
    cv2.ellipse(m, (int(round(x)), int(round(y))), (int(rx), int(ry)), 0, 0, 360, int(v), -1, lineType=cv2.LINE_8)

def edge(m, dy=0, dx=0):
    """Pixels of m whose neighbour at (-dy, -dx) is outside m."""
    return m & ~np.roll(np.roll(m, dy, 0), dx, 1)

def glow(G, x, y, rx, ry, col, k):
    """A soft light, added after the picture is scaled up."""
    x0, x1 = int(max(0, x - 3 * rx)), int(min(AW, x + 3 * rx + 1))
    y0, y1 = int(max(0, y - 3 * ry)), int(min(AH, y + 3 * ry + 1))
    if x1 <= x0 or y1 <= y0: return
    g = np.exp(-((XX[y0:y1, x0:x1] - x) / rx) ** 2 - ((YY[y0:y1, x0:x1] - y) / ry) ** 2)
    G[y0:y1, x0:x1] += g[..., None] * np.asarray(col, F32) * k

def blend(art, m, col, k):
    m = m.astype(bool)
    if np.ndim(k): art[m] = art[m] * (1 - k[m][:, None]) + np.asarray(col, F32) * k[m][:, None]
    else: art[m] = art[m] * (1 - k) + np.asarray(col, F32) * k

def mistpatch(art, x, y, rx, ry, col, k, seed, s=18, hard=False):
    """Soft fog: a noise-broken ellipse of haze."""
    n = fbm(seed, s, 3)
    e = np.exp(-((XX - x) / rx) ** 2 - ((YY - y) / ry) ** 2)
    b = np.clip(e * (0.35 + 0.9 * n) * k, 0, 0.94)
    if hard: b = np.floor(b * 6 + DITH) / 6
    art[:] = art * (1 - b[..., None]) + np.asarray(col, F32) * b[..., None]

def fogbank(art, x, y, rx, ry, seed, col, k=0.85, lit=None, s=12):
    """A bank of fog in pixel-art layers: stepped, dithered opacity, a pale lit crest on each layer."""
    n = fbm(seed, s, 4)
    v = ellipse_field(x, y, rx, ry) * 1.25 + (n - 0.5) * 1.1
    a = np.clip((v - 0.05) * 2.0, 0, 1)
    a = np.floor(a * 3 + DITH * 0.95) / 3.0 * k
    m = a > 0
    art[m] = art[m] * (1 - a[m][:, None]) + np.asarray(col, F32) * a[m][:, None]
    if lit is not None:
        crest = m & ~np.roll(m, 1, 0) & (DITH < 0.75)
        art[crest] = art[crest] * 0.5 + np.asarray(lit, F32) * 0.5
        lay = (a > np.roll(a, 1, 0) + 0.2) & m & (DITH < 0.5)
        art[lay] = art[lay] * 0.7 + np.asarray(lit, F32) * 0.3

# pixel drawing with clipping ------------------------------------------------------------------------
class Canvas:
    def __init__(self):
        self.a = np.zeros((AH, AW, 3), F32)
        self.G = np.zeros((AH, AW, 3), F32)
        self.solid = np.zeros((AH, AW), bool)      # pixels covered by standing things
    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < AW and 0 <= y < AH: self.a[y, x] = c
    def mul(self, x, y, k):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < AW and 0 <= y < AH: self.a[y, x] *= k
    def rect(self, x0, y0, x1, y1, c):
        """Inclusive rectangle."""
        x0, x1 = int(max(0, x0)), int(min(AW - 1, x1)); y0, y1 = int(max(0, y0)), int(min(AH - 1, y1))
        if x1 >= x0 and y1 >= y0: self.a[y0:y1 + 1, x0:x1 + 1] = c
    def hl(self, x0, x1, y, c): self.rect(x0, y, x1, y, c)
    def vl(self, x, y0, y1, c): self.rect(x, y0, x, y1, c)
    def mask(self, m, c):
        m = m.astype(bool); self.a[m] = c if np.ndim(c) == 1 else c[m]
    def glow(self, *a): glow(self.G, *a)

def catmull(pts, step=0.5):
    """A smooth curve through the points, sampled about every `step` pixels."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2))
        L = np.hypot(*(p2 - p1)); n = max(2, int(L / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(np.array(pts[-1], float))
    return np.array(out)

def curve_mask(pts, width=1, step=0.5):
    m = M(); c = catmull(pts, step)
    for i in range(len(c) - 1):
        line(m, c[i][0], c[i][1], c[i + 1][0], c[i + 1][1], width)
    return m.astype(bool), c

# ------------------------------------------------------------------------------------------------
# the plan of the world
# ------------------------------------------------------------------------------------------------
# region id -> (landmark centre, the road's stop for it, clear radius x/y around it)
REG = {
    'frontier':   ((108, 466), (156, 446), (56, 36)),
    'courtyard':  ((214, 380), (222, 402), (40, 32)),
    'ruins':      ((318, 488), (308, 450), (66, 38)),
    'archive':    ((380, 290), (382, 314), (48, 36)),
    'emberfall':  ((484, 392), (466, 414), (56, 40)),
    'marsh':      ((560, 506), (546, 488), (50, 32)),
    'abbey':      ((600, 188), (602, 210), (40, 36)),
    'vesper':     ((708, 470), (694, 456), (56, 32)),
    'steppe':     ((804, 384), (800, 396), (52, 32)),
    'blackcrown': ((846, 200), (838, 222), (34, 26)),
    'isles':      ((914, 568), (902, 550), (70, 32)),
    'throne':     ((958, 296), (958, 346), (64, 52)),
    'worldsend':  ((1046, 228), (1030, 246), (32, 46)),
    'jungle':     ((118, 320), (168, 364), (64, 46)),     # optional side region
}
ORDER = ['frontier', 'courtyard', 'ruins', 'archive', 'emberfall', 'marsh', 'abbey', 'vesper',
         'steppe', 'blackcrown', 'isles', 'throne', 'worldsend']
# the road between consecutive stops (inner bends only); ('sea', x, y) bends are sailed
LEGS = [
    [(182, 430), (204, 414)],
    [(250, 420), (282, 440)],
    [(336, 426), (352, 380), (368, 340)],
    [(410, 340), (440, 386)],
    [(492, 440), (522, 474)],
    [(578, 452), (596, 396), (614, 336), (620, 276), (612, 236)],
    [(634, 246), (658, 300), (676, 360), (690, 420)],
    [(730, 434), (768, 410)],
    [(818, 350), (822, 290), (830, 250)],
    [(858, 272), (870, 340), (876, 420), (884, 488), ('sea', 892, 512)],
    [('sea', 926, 524), (940, 490), (950, 430), (956, 380)],
    [(992, 312), (1014, 270)],
]
# the jungle's branch road, from the courtyard's stop on the main road
BRANCHES = {'jungle': ('courtyard', [(222, 402), (200, 410), (180, 396), (168, 364)])}
SIDEROADS = [  # tracks between hamlets, towers and the main road
    [(66, 392), (84, 420), (110, 448)], [(120, 520), (112, 490)], [(176, 436), (160, 414), (148, 398)],
    [(220, 520), (246, 484), (282, 452)], [(432, 352), (444, 320), (446, 300)], [(520, 456), (548, 430), (560, 420)],
    [(670, 330), (646, 310), (630, 300)], [(752, 420), (734, 398), (720, 382)], [(880, 452), (910, 428), (934, 410), (950, 380)],
    [(1004, 270), (992, 300)], [(444, 556), (468, 530), (490, 500), (500, 470)], [(860, 416), (856, 380), (852, 342)],
    [(236, 276), (262, 320), (290, 360), (300, 388)], [(176, 436), (214, 440), (250, 474)],
    [(560, 420), (604, 392)], [(776, 470), (752, 452)], [(990, 414), (968, 400), (952, 380)],
]
SECRET = {'bones': (126, 150), 'garden': (290, 168), 'spire': (722, 66), 'war': (1006, 444)}

CONT = [(52, 128), (96, 92), (160, 80), (226, 84), (262, 92), (288, 112), (306, 140), (326, 150),
        (346, 132), (366, 104), (412, 84), (478, 78), (540, 72), (598, 76), (652, 68), (690, 58),
        (708, 44), (734, 46), (750, 64), (800, 72), (860, 66), (920, 72), (980, 66), (1040, 76),
        (1100, 74), (1100, 430), (1062, 440), (1030, 462), (992, 456), (950, 480), (906, 490),
        (870, 506), (832, 512), (800, 526), (778, 518), (770, 500), (752, 490), (730, 488),
        (708, 494), (686, 496), (668, 506), (656, 530), (640, 556), (610, 572), (580, 566),
        (560, 582), (520, 588), (490, 594), (472, 614), (448, 616), (432, 598), (400, 594),
        (360, 600), (320, 592), (288, 596), (254, 582), (232, 566), (214, 550), (198, 562),
        (172, 574), (138, 564), (100, 548), (70, 522), (52, 490), (44, 452), (34, 418),
        (36, 384), (18, 356), (14, 322), (30, 300), (48, 286), (40, 250), (26, 212), (34, 168)]
ISLES = [((910, 566), 38, 15), ((858, 588), 15, 7), ((960, 548), 16, 8), ((986, 590), 12, 6),
         ((830, 562), 8, 4), ((934, 604), 10, 4), ((1012, 556), 7, 4), ((880, 548), 6, 3)]
CAPES = [(76, 574, 26, 22), (40, 108, 26, 18), (900, 60, 22, 16), (560, 66, 26, 12), (996, 470, 18, 12),
         (180, 74, 30, 10), (156, 590, 40, 16), (1000, 62, 26, 14), (444, 608, 18, 12)]
BITES = [(30, 262, 30, 16), (608, 88, 26, 10), (236, 584, 20, 14), (840, 70, 20, 10), (122, 584, 12, 8),
         (690, 520, 22, 18), (362, 104, 26, 34), (8, 338, 40, 24), (522, 604, 28, 18), (780, 560, 30, 30)]
ISLES += [((22, 476), 7, 4), ((164, 604), 9, 4), ((566, 606), 10, 4), ((644, 58), 7, 3), ((470, 54), 8, 3),
          ((14, 200), 6, 4), ((340, 612), 7, 3)]
RIDGES = [  # polyline, width, height, snow
    ([(432, 170), (470, 136), (520, 120), (562, 140)], 20, 1.0, 0.7),
    ([(636, 138), (680, 112), (726, 132), (764, 170), (776, 212)], 20, 1.0, 0.7),
    ([(548, 232), (570, 250)], 9, 0.55, 0.4),
    ([(788, 140), (838, 120), (890, 132), (930, 162), (980, 140), (1030, 150)], 22, 1.0, 0.55),
    ([(808, 256), (870, 248)], 10, 0.6, 0.0),
    ([(86, 238), (150, 214), (214, 226)], 15, 0.7, 0.0),
    ([(300, 240), (340, 226), (424, 234)], 13, 0.6, 0.0),
    ([(500, 334), (530, 318), (566, 324)], 11, 0.6, 0.0),
    ([(1044, 104), (1052, 200), (1046, 300), (1052, 400)], 12, 0.8, 0.0),
    ([(470, 140), (456, 104)], 9, 0.8, 0.6), ([(520, 124), (546, 98)], 9, 0.8, 0.6), ([(500, 132), (490, 180)], 8, 0.6, 0.4),
    ([(680, 114), (700, 86)], 9, 0.8, 0.6), ([(726, 132), (744, 98)], 9, 0.8, 0.6), ([(650, 140), (626, 112)], 8, 0.7, 0.5),
    ([(838, 122), (830, 92)], 9, 0.8, 0.5), ([(980, 142), (992, 104)], 9, 0.8, 0.5), ([(890, 134), (876, 172)], 8, 0.6, 0.3),
    ([(150, 216), (162, 180)], 8, 0.6, 0.0), ([(340, 228), (330, 200)], 8, 0.5, 0.0), ([(930, 160), (944, 196)], 8, 0.6, 0.2),
]
PLATEAUS = [  # x, y, rx, ry, height: raised ground (the uplands carry cliff edges)
    (214, 372, 34, 22, 0.55), (380, 282, 46, 26, 0.55), (958, 300, 74, 46, 0.5), (600, 186, 46, 30, 0.6),
    (846, 196, 40, 26, 0.5), (1040, 230, 30, 60, 0.45), (150, 230, 90, 34, 0.42), (360, 236, 90, 26, 0.4),
    (530, 326, 50, 22, 0.42), (700, 160, 110, 50, 0.5), (900, 150, 140, 40, 0.5), (500, 150, 90, 40, 0.5),
]
RIVERS = [  # polylines from source to mouth
    [(468, 168), (452, 214), (424, 262), (406, 330), (394, 368), (366, 408), (344, 446), (330, 464)],
    [(290, 514), (282, 546), (290, 574), (282, 600)],
    [(664, 152), (652, 210), (640, 262), (634, 320), (610, 384), (588, 440), (580, 476), (594, 540), (606, 576)],
    [(892, 162), (902, 222), (920, 262), (912, 340), (900, 400), (890, 450), (884, 500)],
    [(176, 236), (158, 270), (146, 290), (142, 304), (140, 320), (132, 342), (118, 374), (100, 408), (76, 434), (46, 444)],
    [(764, 226), (750, 292), (746, 360), (730, 430), (718, 488)],
]
FORESTS = [  # centre, radii, kind, density
    ((176, 470), (30, 18), 'pine', 0.6), ((272, 330), (44, 26), 'pine', 0.6),
    ((40, 400), (16, 20), 'round', 0.5),
    ((424, 452), (30, 30), 'round', 0.5), ((300, 380), (26, 18), 'round', 0.5),
    ((390, 548), (52, 24), 'round', 0.5), ((476, 256), (40, 28), 'snowpine', 0.45),
    ((680, 232), (44, 22), 'snowpine', 0.5), ((648, 420), (22, 32), 'round', 0.5),
    ((624, 534), (20, 18), 'dead', 0.3), ((770, 290), (26, 30), 'pine', 0.55),
    ((902, 214), (30, 26), 'dark', 0.55), ((1006, 336), (18, 50), 'dark', 0.5),
    ((870, 306), (26, 24), 'pine', 0.5), ((210, 530), (26, 14), 'round', 0.5),
    ((104, 200), (22, 16), 'pine', 0.5), ((410, 168), (30, 20), 'pine', 0.55),
    ((226, 120), (30, 16), 'pine', 0.5), ((520, 538), (28, 18), 'dead', 0.25),
    ((470, 528), (30, 20), 'round', 0.45), ((836, 452), (16, 12), 'pine', 0.4),
    ((520, 200), (26, 18), 'snowpine', 0.45), ((744, 352), (18, 24), 'round', 0.45),
    ((60, 410), (14, 16), 'pine', 0.5), ((990, 400), (24, 20), 'dark', 0.45),
    ((560, 300), (30, 20), 'pine', 0.5), ((700, 300), (24, 22), 'round', 0.5),
    ((280, 250), (24, 12), 'pine', 0.5), ((640, 360), (16, 14), 'pine', 0.45), ((920, 440), (18, 12), 'round', 0.45),
    ((70, 160), (24, 18), 'pine', 0.5), ((440, 196), (22, 16), 'snowpine', 0.45), ((780, 220), (16, 12), 'snowpine', 0.4),
]

# ------------------------------------------------------------------------------------------------
# terrain
# ------------------------------------------------------------------------------------------------
def ellipse_field(x, y, rx, ry):
    return 1 - np.sqrt(((XX - x) / rx) ** 2 + ((YY - y) / ry) ** 2)

def build_land():
    m = M(); poly(m, CONT)
    din = cv2.distanceTransform(m, cv2.DIST_L2, 5); dout = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    sd = din - dout
    for (x, y, rx, ry) in CAPES:
        sd = np.maximum(sd, ellipse_field(x, y, rx, ry) * min(rx, ry))
    for (x, y, rx, ry) in BITES:
        sd = np.minimum(sd, -ellipse_field(x, y, rx, ry) * min(rx, ry))
    land = sd + (fbm(11, 46, 5) - 0.5) * 28 + (fbm(9, 12, 3) - 0.5) * 14 + (noise(12, 5) - 0.5) * 3 > 0
    for (c, rx, ry) in ISLES:
        land |= ellipse_field(c[0], c[1], rx, ry) + (fbm(13 + c[0], 10, 3) - 0.5) * 0.6 > 0
    lakes = ellipse_field(318, 488, 64, 32) + (fbm(14, 16, 3) - 0.5) * 0.4 > 0
    for (x, y, rx, ry, s_) in ((652, 156, 14, 6, 15), (822, 334, 10, 5, 16), (186, 304, 9, 4, 17), (432, 414, 8, 4, 18), (300, 186, 9, 4, 19)):
        lakes |= ellipse_field(x, y, rx, ry) + (fbm(s_, 8, 3) - 0.5) * 0.5 > 0
    land &= ~lakes
    col = (noise(20, 4, 70, 1, AH)[:, 0] - 0.5) * 26 + (noise(21, 4, 16, 1, AH)[:, 0] - 0.5) * 5
    vx = EDGE + col
    void = XX > vx[:, None]
    land &= ~void
    land[:HZN + 8] = False
    k, lab, stats, _ = cv2.connectedComponentsWithStats(land.astype(np.uint8), connectivity=4)
    keep = np.zeros(k, bool); keep[1:] = stats[1:, cv2.CC_STAT_AREA] > 24
    land = keep[lab]
    lk, lab2, st2, _ = cv2.connectedComponentsWithStats(lakes.astype(np.uint8), connectivity=4)
    keep2 = np.zeros(lk, bool); keep2[1:] = st2[1:, cv2.CC_STAT_AREA] > 12
    lakes = keep2[lab2] & ~void
    return land, lakes, void

def ridge_fields():
    out = []
    for pts, w, h, snow in RIDGES:
        m, c = curve_mask(pts, 1)
        d = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
        wv = w * (0.55 + 0.9 * fbm(70 + len(out), 34, 3))
        out.append(h * np.exp(-(d / wv) ** 2) * (0.8 + 0.4 * fbm(80 + len(out), 26, 2)))
    return out

def dither_choose(W, k=5.0, seed=0):
    """The biome of each pixel: a weighted choice made with the ordered dither, so borders are
    dithered seams, wider where two weights are close."""
    names = list(W.keys())
    P = np.stack([np.maximum(W[n], 0) ** k + 1e-9 for n in names])
    P /= P.sum(0, keepdims=True)
    u = (DITH * 0.82 + hash2(XX // 2, YY // 2, seed) * 0.18)
    c = np.cumsum(P, 0)
    idx = (c < u[None]).sum(0)
    return names, np.clip(idx, 0, len(names) - 1)

def biome_weights(E_snow, E_all):
    n = fbm(31, 26, 4)
    def blob(x, y, rx, ry, k=1.0):
        return k * np.clip(1.25 - np.sqrt(((XX - x) / rx) ** 2 + ((YY - y) / ry) ** 2) + (n - 0.5) * 0.6, 0, None)
    W = {}
    W['grass'] = np.full((AH, AW), 0.62, F32) + (n - 0.5) * 0.2
    W['meadow'] = blob(140, 440, 110, 80, 0.72) + blob(300, 420, 60, 46, 0.62) + blob(650, 440, 50, 40, 0.6)
    W['steppe'] = blob(808, 384, 96, 70) + blob(868, 450, 50, 40, 0.8)
    W['snow'] = np.clip(E_snow * 1.9 - 0.35, 0, None) + blob(600, 190, 44, 30, 1.0)
    W['tundra'] = np.clip((170 - YY) / 60.0, 0, 1) * np.clip((XX - 400) / 60.0, 0, 1) * 0.95 + np.clip(E_snow * 1.2, 0, 0.8)
    W['ash'] = blob(494, 384, 70, 50, 1.15)
    W['marsh'] = blob(560, 506, 66, 40, 1.12) + blob(616, 548, 30, 24, 0.7)
    W['blight'] = blob(1046, 250, 56, 200, 1.0) + np.clip((XX - 1010) / 30.0, 0, 1) * 1.2
    W['dune'] = blob(126, 150, 54, 34, 1.15)
    W['garden'] = blob(290, 168, 40, 26, 1.05)
    W['war'] = blob(1006, 444, 34, 22, 1.05)
    W['moon'] = blob(958, 300, 74, 54, 0.95)
    W['jungle'] = blob(118, 320, 66, 48, 1.3)
    W['rock'] = np.clip(E_all * 1.4 - 0.25, 0, None) * (1 - np.clip(E_snow * 3, 0, 1))
    return W

GROUND = {
    'grass': GRASS, 'meadow': MEAD, 'steppe': STEP, 'snow': SNOW, 'ash': ASH, 'marsh': MARSH,
    'jungle': hexs('#050e08', '#08150b', '#0b1c0e', '#102512', '#152e15', '#1b3818', '#22441c'),
    'blight': BLIGHT, 'dune': DUNE, 'tundra': hexs('#0d1218', '#11171e', '#161d24', '#1b232b', '#212a32', '#283239', '#303a42', '#38434b'), 'garden': MEAD, 'rock': ROCK,
    'war': hexs('#16131a', '#1d1920', '#252028', '#2e2830', '#383038', '#423840'),
    'moon': hexs('#100e18', '#15121e', '#1b1724', '#211c2a', '#282131', '#302738', '#382d40', '#42344a'),
}
GOFF = {'snow': 0.08, 'ash': -0.02, 'marsh': -0.04, 'blight': -0.04, 'dune': 0.06, 'rock': 0.0, 'steppe': 0.02}
FACE = {  # the colour of a cliff face cut into each ground
    'snow': hexs('#1a1e30', '#262c42', '#363e56', '#4a5470'), 'ash': hexs('#0c090c', '#160f12', '#21161a', '#2e1c1e'),
    'steppe': hexs('#0e080a', '#180e10', '#241418', '#321c1e'), 'blight': hexs('#06040a', '#0c0812', '#140c1a', '#1c1224'),
}
FACE_DEF = hexs('#0a0a10', '#14121a', '#1e1a24', '#2a2430', '#36303c')

# ------------------------------------------------------------------------------------------------
# standing things: stamps for trees, procedural peaks, houses
# ------------------------------------------------------------------------------------------------
def stamp(rows):
    h, w = len(rows), max(len(r) for r in rows)
    a = np.full((h, w), -1, int)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': a[j, i] = int(ch)
    return a

STAMPS = {
    'pine': [stamp(['..7..', '.665.', '.653.', '76542', '.653.', '66543', '55432', '..0..']),
             stamp(['.7.', '764', '653', '765', '654', '.0.']),
             stamp(['..7..', '..6..', '.665.', '.654.', '76543', '.654.', '76543', '65432', '..0..'])],
    'round': [stamp(['.7765.', '776654', '766543', '665432', '.5432.', '..00..']),
              stamp(['.765.', '77654', '66543', '.543.', '..0..']),
              stamp(['..776..', '.776654', '7766543', '6665432', '.65432.', '...0...'])],
    'snowpine': [stamp(['..7..', '.776.', '.653.', '77762', '.653.', '77643', '55432', '..0..']),
                 stamp(['.7.', '776', '653', '774', '654', '.0.']),
                 stamp(['..7..', '..7..', '.776.', '.654.', '77763', '.654.', '77643', '65432', '..0..'])],
    'dark': [stamp(['..6..', '.654.', '.543.', '66542', '.543.', '65432', '..0..']),
             stamp(['.6.', '654', '543', '654', '.0.']),
             stamp(['..6..', '..5..', '.654.', '.543.', '66542', '.543.', '65432', '..0..'])],
    'dead': [stamp(['3...3..', '.3.3..3', '..3.33.', '3.33...', '.33....', '..3....', '..3....', '..3....']),
             stamp(['..3..3', '3..33.', '.3.3..', '..33..', '..3...', '..3...', '..3...'])],
}
TREEPAL = {'pine': TREE, 'round': TREE, 'snowpine': TREE_SNOW, 'dark': TREE_DK, 'dead': DEADT, 'red': TREE_RED}

def draw_stamp(cv, s, x, by, pal, tone=0, dim=1.0, shadow=True):
    h, w = s.shape
    x0, y0 = int(x - w // 2), int(by - h + 1)
    if shadow:
        for i in range(w // 2, w + 2): cv.mul(x0 + i, by + 1, 0.6)
        cv.mul(x0 + w, by, 0.7)
    for j in range(h):
        yy = y0 + j
        if not (0 <= yy < AH): continue
        for i in range(w):
            v = s[j, i]
            if v < 0: continue
            xx = x0 + i
            if not (0 <= xx < AW): continue
            k = v if v == 0 else int(np.clip(v + tone, 1, len(pal) - 1))
            cv.a[yy, xx] = pal[k] * dim
            cv.solid[yy, xx] = True

def mountain(cv, cx, by, h, w, snow=0.0, seed=0, R=ROCK, S=SNOW[:9], dim=1.0):
    """One peak: a ragged silhouette, the lit west face, the shadowed east face, gullies, a snow cap."""
    rng = np.random.default_rng(seed)
    h = int(h); w = int(w); by = int(by); cx = int(cx)
    x0, x1 = cx - w - 4, cx + w + 5; y0 = by - h
    if x1 < 0 or x0 >= AW or y0 >= AH: return
    ly, lx = np.mgrid[y0:by + 1, x0:x1].astype(F32)
    rows = by + 1 - y0
    r = (ly - y0) / max(1, h)
    jl = np.clip(np.cumsum(rng.integers(-1, 2, rows)) * 0.4, -2, 2)[:, None]
    jr = np.clip(np.cumsum(rng.integers(-1, 2, rows)) * 0.4, -2, 2)[:, None]
    shoulder = rng.uniform(0.3, 0.6); sw = rng.uniform(-0.1, 0.35)
    prof = r ** 0.85 + np.where(r > shoulder, sw * np.sin((r - shoulder) / (1 - shoulder) * np.pi) * 0.35, 0)
    kl, kr = rng.uniform(0.8, 1.1), rng.uniform(0.85, 1.15)
    hwl = w * prof * kl + jl * (r > 0.12); hwr = w * prof * kr + jr * (r > 0.12)
    inside = (lx >= cx - hwl - 0.5) & (lx <= cx + hwr + 0.5)
    lean = rng.uniform(0.1, 0.4)
    ridge = cx + w * lean * r + np.round(np.sin(r * 8 + seed) * 0.7)
    lit = lx < ridge
    dist_l = np.clip((ridge - lx) / (hwl + 1), 0, 1)
    t = np.where(lit, 0.78 - 0.30 * r - 0.16 * dist_l * r, 0.32 - 0.14 * r)
    off = rng.uniform(0, 6)
    gl = ((ridge - lx) + (ly - y0) * 0.7 + off) % 6 < 1.0
    gr = ((lx - ridge) + (ly - y0) * 0.7 + off) % 7 < 1.0
    t = t - 0.18 * (lit & gl & (r > 0.12)) + 0.08 * (~lit & gr & (r > 0.2))
    dm = BAYER[ly.astype(int) % 4, lx.astype(int) % 4]
    col = pick(R, t, d=dm)
    if snow > 0:
        cn = np.cos(lx * 1.3 + seed) * 0.14 + np.sin(lx * 0.45 + seed * 2) * 0.1
        sl = r < snow * (1 + cn)
        ts = np.where(lit, 0.92 - 0.35 * r - 0.14 * (gl & (r > 0.1)), 0.42 - 0.2 * r)
        col = np.where(sl[..., None], pick(S, ts, d=dm), col)
    left_e = inside & ~np.roll(inside, 1, 1); top_e = inside & ~np.roll(inside, 1, 0)
    right_e = inside & ~np.roll(inside, -1, 1)
    col = np.where(((left_e | top_e) & lit)[..., None], np.minimum(col * 1.22 + 10, 255), col)
    col = np.where((right_e | (top_e & ~lit))[..., None], R[0], col)
    base = np.clip((r - 0.8) / 0.2, 0, 1)[..., None]
    col = col * (1 - 0.3 * base) * dim
    yy0 = max(0, y0); yo = yy0 - y0
    xx0, xx1 = max(0, x0), min(AW, x1); xo = xx0 - x0
    yy1 = min(AH, by + 1)
    ins = inside[yo:yo + (yy1 - yy0), xo:xo + (xx1 - xx0)]
    sub = cv.a[yy0:yy1, xx0:xx1]
    sub[ins] = col[yo:yo + (yy1 - yy0), xo:xo + (xx1 - xx0)][ins]
    cv.solid[yy0:yy1, xx0:xx1] |= ins

def hillock(cv, cx, by, w, h, R, seed, outline=True):
    """A small rounded hill: lit to the west, a dark east flank, a dark foot."""
    cx, by = int(cx), int(by)
    for j in range(h):
        rr = (j + 1) / h
        hw = int(round(w * math.sqrt(max(0, 1 - (1 - rr) ** 2))))
        y = by - h + j + 1
        for i in range(-hw, hw + 1):
            t = 0.6 - 0.22 * rr - (0.28 if i > hw * 0.25 else 0) + (0.12 if i < -hw * 0.35 and j < h * 0.6 else 0)
            k = int(np.clip(math.floor(t * (len(R) - 1) + BAYER[y % 4, (cx + i) % 4]), 0, len(R) - 1))
            if outline and (i == hw or j == 0 and i > 0): k = 0
            cv.px(cx + i, y, R[k])

def cottage(cv, x, by, w=5, roof=RT, lit=True, h=3, seed=0, snow=False, dim=1.0, wall=PL):
    """A small house seen from the south: the roof's ridge, its slope (darker to the east), the eave's
    shadow, a plaster front with a lit window and a dark door."""
    x, by = int(x), int(by)
    rng = np.random.default_rng(seed)
    rh = 2 if w < 6 else 3
    top = by - h - rh + 1
    for j in range(rh):
        xa = x - 1 + (1 if j == 0 else 0); xb = x + w - (1 if j == 0 else 0)
        for i in range(xa, xb + 1):
            k = 6 - j - (2 if i >= x + w - 1 else 0)
            c = roof[int(np.clip(k, 1, len(roof) - 1))]
            if snow: c = SNOW[int(np.clip(9 - j - (3 if i >= x + w - 1 else 0), 0, 9))]
            cv.px(i, top + j, c * dim)
    cv.hl(x - 1, x + w, by - h + 1, roof[1] * dim)
    for j in range(1, h):
        y = by - h + 1 + j
        cv.hl(x, x + w - 2, y, wall[5 - (j > 1)] * dim); cv.px(x + w - 1, y, wall[2] * dim)
    if lit:
        wx = x + 1
        cv.px(wx, by - 1, FI[5]); cv.glow(wx, by - 1, 2.0, 1.6, FI[4], 0.08)
    if w >= 4: cv.px(x + w - 2, by, WD[1] * dim)
    if w >= 6 and lit and rng.random() < 0.7: cv.px(x + 3, by - 1, FI[4])
    if rng.random() < 0.4: cv.px(x + w - 2, top - 1, WD[2] * dim)              # a chimney
    for i in range(x, x + w + 1): cv.mul(i, by + 1, 0.65)
    cv.mul(x + w, by, 0.6); cv.mul(x + w, by - 1, 0.7)
    y0 = max(0, top - 1)
    cv.solid[y0:min(AH, by + 1), max(0, x - 1):min(AW, x + w + 1)] = True

def village(cv, x, y, n, seed, roof=RT, snow=False, spread=9, lit=0.75):
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        for _ in range(30):
            px_ = x + rng.uniform(-spread, spread); py_ = y + rng.uniform(-spread * 0.5, spread * 0.5)
            if all(abs(px_ - a) > 7 or abs(py_ - b) > 5 for a, b in pts): break
        pts.append((px_, py_))
    for px_, py_ in sorted(pts, key=lambda p: p[1]):
        cottage(cv, int(px_), int(py_), int(rng.choice([4, 5, 5, 6])), roof if rng.random() < 0.7 else (RF if roof is RT else RT),
                rng.random() < lit, seed=int(rng.integers(1e6)), snow=snow)

# ------------------------------------------------------------------------------------------------
# building pieces for the landmarks
# ------------------------------------------------------------------------------------------------
def shade_px(R, t, x, y):
    return R[int(np.clip(math.floor(t * (len(R) - 1) + BAYER[int(y) % 4, int(x) % 4] * 0.85), 0, len(R) - 1))]

def tower(cv, x, by, w, h, R=ST, cap='cone', capR=RF, lit=0, seed=0, snow=False, broken=0, dim=1.0, glowk=0.12, round_=False):
    """A tower seen from the south: lit west face, dark east edge, mortar courses, a cap."""
    x, by = int(x), int(by)
    for j in range(h):
        y = by - j
        for i in range(w):
            if round_: t = 0.72 - 0.5 * (i / max(1, w - 1)) ** 1.2
            else: t = 0.66 if i < w * 0.45 else (0.44 if i < w - 1 else 0.18)
            t += (hash2(i // 2, (y + i % 2) // 2, seed) - 0.5) * 0.12
            if j % 4 == 0 and j: t -= 0.08
            if broken and j > h - broken - hash2(i, 0, seed) * 3: continue
            cv.px(x + i, y, shade_px(R, t, x + i, y) * dim)
            if 0 <= y < AH and 0 <= x + i < AW: cv.solid[y, x + i] = True
    top = by - h + 1
    if broken:
        return top
    if cap == 'cone':
        ch = int(w * 1.5) + 1
        for j in range(ch):
            hw = (w + 1.2) * (j + 1) / ch / 2
            y = top - ch + j
            xa, xb = x + w / 2 - hw, x + w / 2 + hw
            for i in range(int(math.floor(xa)), int(math.ceil(xb))):
                rel = (i + 0.5 - xa) / max(0.5, xb - xa)
                c = capR[min(len(capR) - 1, 6)] if rel < 0.4 else (capR[4] if rel < 0.72 else capR[2])
                if snow and j < ch * 0.6 and rel < 0.72: c = SNOW[9] if rel < 0.4 else SNOW[6]
                cv.px(i, y, c * dim)
        cv.hl(x - 1, x + w, top, capR[1] * dim)
        cv.px(x + w // 2, top - ch - 1, capR[min(len(capR) - 1, 6)] * dim)
    elif cap == 'crenel':
        cv.hl(x - 1, x + w, top - 1, R[min(len(R) - 1, 7)] * dim); cv.hl(x - 1, x + w, top, R[3] * dim)
        for i in range(x - 1, x + w + 1, 2): cv.px(i, top - 2, R[min(len(R) - 1, 6)] * dim)
        cv.px(x + w, top - 2, R[2] * dim)
    elif cap == 'flat':
        cv.hl(x, x + w - 1, top - 1, R[min(len(R) - 1, 7)] * dim)
    for k in range(lit):
        wy = top + 3 + k * 5
        if wy < by - 2:
            wx = x + max(1, w // 2 - 1)
            cv.px(wx, wy, FI[5]); cv.px(wx, wy + 1, FI[3])
            cv.glow(wx, wy, 2.5, 2.5, FI[4], glowk)
    return top

def wall_ring(cv, cx, cy, rx, ry, h, R=ST, gaps=(), towers=8, tower_w=4, tower_h=None, part='back', dim=1.0,
              lit=0.0, seed=0, crenel=True, broken=None, tcap='crenel', capR=RF):
    """An oval curtain wall seen from the south: a lit walkway on top, the outer face below.
    part 'back' draws the far half (behind the town), 'front' the near half."""
    tower_h = tower_h or h + 5
    rng = np.random.default_rng(seed)
    pts = []
    n = int(2 * math.pi * max(rx, ry) * 1.8)
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        x = cx + rx * math.cos(a); y = cy + ry * math.sin(a)
        if (part == 'back') != (math.sin(a) < 0): continue
        if any(abs((a - g + math.pi) % (2 * math.pi) - math.pi) < gw for g, gw in gaps): continue
        if broken is not None and broken(a): continue
        pts.append((a, x, y))
    pts.sort(key=lambda p: p[2])
    for a, x, y in pts:
        xi, yi = int(round(x)), int(round(y))
        face = math.sin(a) > 0
        for j in range(h):
            t = 0.56 - 0.28 * j / h + (0.12 if math.cos(a) < -0.3 else (-0.14 if math.cos(a) > 0.3 else 0))
            if not face: t -= 0.1
            if j == h - 1: t += 0.05
            cv.px(xi, yi - j, shade_px(R, t, xi, yi - j) * dim)
            if 0 <= yi - j < AH and 0 <= xi < AW: cv.solid[yi - j, xi] = True
        cv.px(xi, yi - h, R[min(len(R) - 1, 7)] * dim)
        cv.px(xi, yi - h + 1, R[3] * dim) if face else None
        if crenel and (xi % 2 == 0): cv.px(xi, yi - h - 1, R[min(len(R) - 1, 6)] * dim)
        if face: cv.mul(xi, yi + 1, 0.6)
    if towers:
        for a in np.linspace(0, 2 * math.pi, towers, endpoint=False) + 0.3:
            if (part == 'back') != (math.sin(a) < 0): continue
            if any(abs((a - g + math.pi) % (2 * math.pi) - math.pi) < gw + 0.1 for g, gw in gaps): continue
            if broken is not None and broken(a): continue
            x = cx + rx * math.cos(a); y = cy + ry * math.sin(a)
            tower(cv, int(x - tower_w / 2), int(y) + 1, tower_w, tower_h, R, tcap, capR=capR, lit=1 if rng.random() < lit else 0,
                  seed=int(a * 100), dim=dim, round_=True)
    for g, gw in gaps:                       # gate towers either side of each gap
        if (part == 'back') != (math.sin(g) < 0): continue
        for s_ in (-1, 1):
            a = g + s_ * (gw + 0.05)
            x = cx + rx * math.cos(a); y = cy + ry * math.sin(a)
            tower(cv, int(x - (tower_w + 1) / 2), int(y) + 1, tower_w + 1, tower_h + 2, R, tcap, capR=capR, lit=1, seed=int(a * 77), dim=dim, round_=True)

def banner(cv, x, by, h, col, length=3, wave=0, wide=3):
    x, by = int(x), int(by)
    cv.vl(x, by - h, by, WD[1]); cv.px(x, by - h - 1, GOLD[4])
    for j in range(length):
        for i in range(1, wide + 1 - (j == length - 1)):
            cv.px(x + i, by - h + j + (1 if (i + wave) % 3 == 2 else 0), col * (0.8 if i == wide else 1))

def fire(cv, x, y, k=0.3, big=False):
    cv.px(x, y, FI[6]); cv.px(x, y - 1, FI[4]); cv.px(x - 1, y, FI[3]); cv.px(x + 1, y, FI[3])
    if big: cv.px(x, y - 2, FI[3]); cv.px(x, y + 1, FI[2]); cv.px(x - 1, y - 1, FI[2])
    cv.glow(x, y - 0.5, 3, 3, FI[4], k); cv.glow(x, y, 9, 7, FI[3], k * 0.35)

def smoke(art, x, y, seed, n=10, r0=1.6, col=(60, 46, 60), k=0.55, drift=(2.6, -3.2), under=None):
    """A plume of smoke drifting north-east, broken by noise, lit from below near its source."""
    rng = np.random.default_rng(seed)
    sm = M(); px_, py_, r = x, y, r0
    for _ in range(n):
        disc(sm, px_, py_, r); px_ += drift[0] * rng.uniform(0.6, 1.4); py_ += drift[1] * rng.uniform(0.7, 1.2); r += rng.uniform(0.3, 0.8)
    smb = sm.astype(bool)
    nn = noise(seed, 5)
    kk = np.clip(k - np.hypot(XX - x, YY - y) / 140.0, 0.08, k)
    sel = smb & (nn > 0.28)
    art[sel] = art[sel] * (1 - kk[sel][:, None]) + np.asarray(col, F32) * kk[sel][:, None]
    if under is not None:
        u = sel & ~np.roll(sel, -1, 0) & (np.hypot(XX - x, YY - y) < 16) & (DITH < 0.6)
        art[u] = art[u] * 0.5 + np.asarray(under, F32) * 0.5

def hall(cv, x, by, w, h, roofh, R=PL, roof=RT, lit_rows=1, seed=0, snow=False, dim=1.0, timber=True, win_step=3):
    """A bigger building: a long roof seen from the south, a front wall with lit windows."""
    x, by = int(x), int(by)
    top = by - h - roofh
    for j in range(roofh):
        for i in range(-1, w + 1):
            if j == 0 and (i < 0 or i >= w): continue
            t = 0.78 - 0.42 * j / roofh + (hash2((i + (j % 2) * 2) // 4, j, seed) - 0.5) * 0.14
            if i >= w - 2: t -= 0.22
            c = shade_px(roof, t, x + i, top + j)
            if j % 2 == 1 and (i + j) % 4 == 0: c = c * 0.85
            if snow and j < roofh * 0.65: c = SNOW[9] if i < w - 2 else SNOW[6]
            cv.px(x + i, top + j, c * dim)
    cv.hl(x - 1, x + w, by - h, roof[1] * dim)
    for j in range(h):
        y = by - h + 1 + j
        for i in range(w):
            t = 0.58 - 0.2 * j / max(1, h) - (0.25 if i == w - 1 else 0)
            cv.px(x + i, y, shade_px(R, t, x + i, y) * dim)
        if timber and j == 0: cv.hl(x, x + w - 1, y, WD[3] * dim)
    if timber:
        for i in range(0, w, 4): cv.vl(x + i, by - h + 1, by, WD[3] * dim)
    rng = np.random.default_rng(seed)
    for r_ in range(lit_rows):
        y = by - h + 3 + r_ * 3
        if y >= by: break
        for i in range(2, w - 1, win_step):
            if rng.random() < 0.82:
                cv.px(x + i, y, FI[5] if rng.random() < 0.7 else FI[4]); cv.glow(x + i, y, 2.2, 2, FI[4], 0.07)
            else:
                cv.px(x + i, y, R[1])
    for i in range(x, x + w + 1): cv.mul(i, by + 1, 0.6)
    for j in range(roofh + h + 1):
        yy = by - j
        if 0 <= yy < AH: cv.solid[yy, max(0, x - 1):min(AW, x + w + 1)] = True

def lantern_string(cv, x0, y0, x1, y1, sag, seed, step=2):
    rng = np.random.default_rng(seed)
    cols = hexs('#ff5a4a', '#ffc040', '#5ad8c0', '#ffe8a0', '#ff8ac0', '#8ab0ff')
    n = int(abs(x1 - x0)) + 1
    for i in range(0, n):
        t = i / max(1, n - 1)
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        if i % step == 0:
            c = cols[int(rng.integers(len(cols)))]
            cv.px(x, y, c); cv.glow(x, y, 1.6, 1.6, c, 0.09)
        else:
            cv.px(x, y, WD[1])

def spire(cv, x, by, w, h, R, capR, seed, lit=1, gold=True, glowk=0.12):
    top = tower(cv, x, by, w, h, R, 'cone', capR=capR, lit=lit, seed=seed, round_=True, glowk=glowk)
    if gold: cv.px(x + w // 2, top - int(w * 1.5) - 3, GOLD[6]); cv.glow(x + w // 2, top - int(w * 1.5) - 3, 1.5, 1.5, GOLD[5], 0.15)
    return top

# ------------------------------------------------------------------------------------------------
# the landmarks
# ------------------------------------------------------------------------------------------------
# ---- 1 the Frontier -------------------------------------------------------------------------------
def frontier(cv):
    cx, cy = REG['frontier'][0]
    EA = hexs('#1c1820', '#231d24', '#2a2328', '#32292d', '#3a3032', '#433736', '#4c3e3a')
    RX, RY = 42, 23
    m = M(); ell(m, cx, cy + 3, RX - 1, RY - 1)
    em = m.astype(bool)
    cv.a[em] = pick(EA, 0.42 + (fbm(42, 6, 2) - 0.5) * 0.4 + (hash2(XX // 2, YY, 4) - 0.5) * 0.2)[em]
    lanes_ = M()                                                   # worn lanes to the gate and the square
    line(lanes_, cx - 30, cy + 8, cx + 34, cy - 10, 2); line(lanes_, cx - 2, cy + 10, cx - 2, cy + 24, 2)
    lb = lanes_.astype(bool) & em
    cv.a[lb] = pick(EA, 0.62 + (DITH[lb] - 0.5) * 0.3, d=DITH[lb])
    sq = M(); ell(sq, cx - 2, cy + 8, 17, 7); sqb = sq.astype(bool)
    cv.a[sqb] = pick(EA, 0.78 + ((XX[sqb] + YY[sqb] * 2) % 4 == 0) * -0.2 + (hash2(XX // 2, YY, 5)[sqb] - 0.5) * 0.2, d=DITH[sqb])
    GA, GB = 5.75, 2.55                                            # the gate (north-east) and a postern (south-west)
    def stakes(front):
        n = 260
        for idx, a in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False)):
            if (math.sin(a) > 0) != front: continue
            if abs(a - GA) < 0.12 or abs(a - GB) < 0.07: continue
            x = cx + RX * math.cos(a); y = cy + 3 + RY * math.sin(a)
            xi, yi = int(round(x)), int(round(y))
            lit = math.cos(a) < 0.25
            hh = 5 + (xi % 3 == 0)
            c1 = WD[6] if lit else WD[4]
            if xi % 2: c1 = c1 * 0.78
            cv.vl(xi, yi - hh + 1, yi, c1)
            cv.px(xi, yi - hh, WD[7] if (lit and xi % 2 == 0) else WD[5])
            cv.px(xi, yi - 2, WD[2])                                   # the rail
            if front: cv.mul(xi, yi + 1, 0.55)
    stakes(False)
    gx, gy = int(cx + RX * math.cos(GA)), int(cy + 3 + RY * math.sin(GA))
    # the buildings, back to front
    hall(cv, cx - 34, cy - 6, 18, 6, 6, roof=RF, lit_rows=1, seed=3)                     # the tavern
    cv.px(cx - 15, cy - 10, WD[2]); cv.rect(cx - 14, cy - 11, cx - 12, cy - 9, GOLD[4]); cv.px(cx - 12, cy - 10, GOLD[2])
    hall(cv, cx - 8, cy - 9, 28, 9, 9, roof=RT, lit_rows=2, seed=4, win_step=4)          # the guild hall
    for dx in (3, 11, 19):                                                                # dormers
        cv.rect(cx - 8 + dx, cy - 26, cx - 5 + dx, cy - 23, RT[6]); cv.hl(cx - 9 + dx, cx - 4 + dx, cy - 27, RT[7])
        cv.px(cx - 7 + dx, cy - 24, FI[5]); cv.px(cx - 6 + dx, cy - 24, FI[4])
    cv.rect(cx + 4, cy - 5, cx + 7, cy - 1, FI[4]); cv.hl(cx + 4, cx + 7, cy - 5, WD[3]); cv.rect(cx + 5, cy - 4, cx + 6, cy - 1, FI[6])
    cv.glow(cx + 5.5, cy - 2, 4, 3, FI[4], 0.25)
    banner(cv, cx - 9, cy - 20, 5, hexs('#c03a3a')[0], 8, wide=2); banner(cv, cx + 20, cy - 20, 5, hexs('#2e8a80')[0], 8, wide=2)
    cottage(cv, cx + 24, cy - 3, 7, RF, True, h=4, seed=6)
    cottage(cv, cx - 40, cy + 4, 6, RT, True, h=4, seed=5)
    cottage(cv, cx - 30, cy + 15, 7, RF, True, h=4, seed=7)
    cottage(cv, cx + 25, cy + 13, 6, RT, True, h=4, seed=8)
    cottage(cv, cx + 13, cy + 20, 7, RT, True, h=4, seed=9)
    cottage(cv, cx - 19, cy + 22, 6, RT, True, h=4, seed=10)
    # the watchtower by the gate: lattice legs, a roofed cabin, a beacon
    tx, tb = gx - 16, gy + 2
    for j in range(26):
        cv.px(tx, tb - j, WD[6]); cv.px(tx + 6, tb - j, WD[3])
        k = j % 6
        cv.px(tx + 1 + k, tb - j, WD[4]); cv.px(tx + 5 - k, tb - j, WD[3])
    cv.hl(tx - 1, tx + 7, tb - 26, WD[7]); cv.hl(tx - 1, tx + 7, tb - 25, WD[2])
    cv.vl(tx - 1, tb - 31, tb - 27, WD[5]); cv.vl(tx + 7, tb - 31, tb - 27, WD[2])
    for j in range(6): cv.hl(tx - 2 + j, tx + 8 - j, tb - 32 - j, RF[6 - j] if j < 5 else RF[7])
    for (dx, dy, c) in ((3, -28, FI[7]), (2, -28, FI[6]), (4, -28, FI[6]), (1, -28, FI[4]), (5, -28, FI[4]), (2, -29, FI[5]), (3, -29, FI[6]),
                        (4, -29, FI[5]), (3, -30, FI[5]), (2, -30, FI[3]), (3, -31, FI[3]), (2, -27, FI[3]), (3, -27, FI[4]), (4, -27, FI[3])):
        cv.px(tx + dx, tb + dy, c)
    cv.glow(tx + 3, tb - 29, 3.5, 3.5, FI[5], 0.5); cv.glow(tx + 3, tb - 28, 16, 14, FI[3], 0.15)
    # the gate: two posts with torches, a lintel
    for dx in (-5, 5):
        cv.vl(gx + dx, gy - 9, gy, WD[7] if dx < 0 else WD[5]); cv.vl(gx + dx + 1, gy - 9, gy, WD[2])
        fire(cv, gx + dx, gy - 11, 0.4)
    cv.hl(gx - 6, gx + 6, gy - 9, WD[6]); cv.hl(gx - 6, gx + 6, gy - 8, WD[2])
    # the market around the square: striped awnings over trestles of goods
    awn = [hexs('#c43a3a', '#e8dcc0'), hexs('#2e8a80', '#e8dcc0'), hexs('#d8a838', '#c43a3a'), hexs('#3a4a9a', '#e8dcc0'),
           hexs('#c43a3a', '#d8a838'), hexs('#2e8a80', '#d8a838')]
    goods = hexs('#e08a3a', '#8ac04a', '#c84a5a', '#f0c050', '#a070c0')
    for k, (ax, ay) in enumerate(((cx - 24, cy + 6), (cx - 17, cy + 3), (cx + 6, cy + 2), (cx + 13, cy + 5), (cx - 12, cy + 17), (cx + 4, cy + 17))):
        for i in range(6):
            cv.px(ax + i, ay - 4, awn[k][i % 2] * 1.05); cv.px(ax + i, ay - 3, awn[k][i % 2] * 0.85); cv.px(ax + i, ay - 2, awn[k][i % 2] * 0.6)
        cv.hl(ax, ax + 5, ay - 1, WD[1]); cv.hl(ax, ax + 5, ay, WD[5]); cv.px(ax, ay, WD[3]); cv.px(ax + 5, ay, WD[3])
        for i in (1, 2, 4): cv.px(ax + i, ay - 1, goods[(k + i) % 5])
        cv.glow(ax + 3, ay - 1, 3.5, 2, FI[4], 0.09)
    # the festival: a maypole in the square, lantern strings to the roofs, a bonfire, folk dancing
    mx, my = cx - 2, cy + 8
    cv.vl(mx, my - 18, my, WD[7]); cv.vl(mx + 1, my - 18, my, WD[3]); cv.px(mx, my - 19, GOLD[6]); cv.px(mx + 1, my - 19, GOLD[4])
    for (ex, ey) in ((cx - 34, cy - 12), (cx - 8, cy - 27), (cx + 20, cy - 27), (cx + 30, cy - 9), (cx - 40, cy - 2), (cx + 30, cy + 6), (cx - 28, cy + 8)):
        lantern_string(cv, mx, my - 18, ex, ey, 3, int(ex * 7 + ey), step=2)
    fire(cv, mx + 9, my + 2, 0.35, big=True); cv.px(mx + 8, my + 3, WD[3]); cv.px(mx + 10, my + 3, WD[3])
    rng = np.random.default_rng(12)
    for _ in range(26):
        a = rng.uniform(0, 6.28); rr = rng.uniform(5, 15)
        x, y = mx + rr * math.cos(a), my + 1 + rr * 0.42 * math.sin(a)
        if cv.solid[int(y), int(x)]: continue
        cv.px(x, y - 1, hexs('#e0c8b0', '#c05050', '#5a8ac0', '#e0c070', '#70b090')[int(rng.integers(5))]); cv.px(x, y, WD[1])
    cv.glow(cx - 2, cy + 4, 40, 22, FI[4], 0.09)
    stakes(True)

def fields(cv, x, y, nx, ny, cw, ch, seed, skew=0.0, gm=None):
    """Hedged fields: ploughed furrows, green rows and fallow meadow, each a little different."""
    rng = np.random.default_rng(seed)
    for j in range(ny):
        for i in range(nx):
            if rng.random() < 0.15: continue
            w_ = cw + int(rng.integers(-1, 2)); h_ = ch
            x0 = int(x + i * (cw + 1) + j * skew * ch); y0 = int(y + j * (ch + 1))
            kind = int(rng.integers(0, 3)); base = rng.uniform(0.3, 0.6)
            for yy in range(y0, y0 + h_):
                for xx in range(x0, x0 + w_):
                    if not (0 <= xx < AW and 0 <= yy < AH): continue
                    if gm is not None and not gm[yy, xx]: continue
                    if cv.solid[yy, xx]: continue
                    if kind == 0: t = base + (0.2 if (xx + yy) % 3 == 0 else 0); R = FARM
                    elif kind == 1: t = base + (0.18 if yy % 2 == 0 else -0.05); R = hexs('#141c14', '#1a2418', '#212c1c', '#283420', '#303c24', '#384428')
                    else: t = base - 0.05 + BAYER[yy % 4, xx % 4] * 0.1; R = MEAD
                    cv.a[yy, xx] = shade_px(R, t, xx, yy)
            for xx in range(x0 - 1, x0 + w_ + 1):          # hedges on the south and east
                if gm is None or (0 <= y0 + h_ < AH and 0 <= xx < AW and gm[y0 + h_, xx]):
                    cv.px(xx, y0 + h_, TREE[3] if xx % 3 else TREE[5])
            for yy in range(y0, y0 + h_):
                if gm is None or (0 <= yy < AH and 0 <= x0 + w_ < AW and gm[yy, x0 + w_]):
                    cv.px(x0 + w_, yy, TREE[2])

# ---- 2 the Forgotten Courtyard -------------------------------------------------------------------
def courtyard(cv):
    cx, cy = REG['courtyard'][0]
    R = hexs('#0e0c16', '#16131f', '#1e1a29', '#272233', '#302a3e', '#3a3249', '#463c55', '#544862', '#62566e')
    x0, x1, y0, y1 = cx - 22, cx + 22, cy - 10, cy + 10
    # the court floor: cracked flagstones, weeds pushing through
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            t = 0.36 + (hash2(xx // 3, yy // 2, 5) - 0.5) * 0.3
            if (xx + (yy // 2) * 2) % 4 == 0 or yy % 2 == 0 and DITH[yy, xx] > 0.6: t -= 0.14
            c = shade_px(R, t, xx, yy)
            if hash2(xx, yy, 9) > 0.84: c = TREE[3 + int(hash2(xx, yy, 10) * 2)]
            cv.px(xx, yy, c)
    def wallrun(xa, xb, y, h, face_lit, brk=()):
        for xx in range(xa, xb + 1):
            hh = h
            for (b0, b1, d) in brk:
                if b0 <= xx <= b1: hh = max(1, h - d + int(hash2(xx, 1, 3) * 2))
            for j in range(hh):
                t = (0.52 if face_lit else 0.36) - 0.25 * j / h + (hash2(xx // 3, (y - j) // 2, 7) - 0.5) * 0.15
                if (y - j) % 3 == 0: t -= 0.06
                cv.px(xx, y - j, shade_px(R, t, xx, y - j))
                if 0 <= y - j < AH and 0 <= xx < AW: cv.solid[y - j, xx] = True
            cv.px(xx, y - hh, R[7] if hh == h else R[5])
            if hh == h and xx % 2 == 0: cv.px(xx, y - hh - 1, R[6])
            if hash2(xx, 4, 2) > 0.78:                                # ivy hanging down the face
                L = int(hash2(xx, 6, 2) * hh)
                cv.vl(xx, y - hh + 1, y - hh + 1 + L, TREE[4] if hash2(xx, 7, 2) > 0.5 else TREE[3])
            if face_lit: cv.mul(xx, y + 1, 0.6)
    # the keep at the back: a big broken block, empty windows
    kx, kw, kh = cx - 8, 16, 22
    for j in range(kh):
        y = y0 - 2 - j
        for i in range(kw):
            if j > kh - 4 - int(hash2(i, 2, 8) * 7) and i > 6: continue
            t = (0.6 if i < 7 else (0.4 if i < kw - 1 else 0.15)) + (hash2(i // 3, j // 2, 8) - 0.5) * 0.12
            if j % 4 == 0: t -= 0.06
            cv.px(kx + i, y, shade_px(R, t, kx + i, y))
    for (wx, wy) in ((kx + 3, y0 - 14), (kx + 8, y0 - 14), (kx + 3, y0 - 8), (kx + 8, y0 - 8), (kx + 12, y0 - 9)):
        cv.vl(wx, wy - 2, wy, R[0]); cv.vl(wx + 1, wy - 2, wy, R[0])
    cv.px(kx + 8, y0 - 14, ROSE[3])
    wallrun(x0, x1, y0, 8, False, brk=((cx + 2, cx + 7, 5),))
    for xx, lit_ in ((x0 - 1, True), (x1 + 1, False)):      # side walls running south
        for yy in range(y0 - 8, y1 - 7):
            for k in range(2):
                cv.px(xx + (k if lit_ else -k), yy, R[7 - k * 2] if lit_ else R[3 - k])
    # the crimson tree in the court
    tcx, tcy = cx + 7, cy + 3
    for i in range(22):
        a = hash2(i, 1, 3) * 6.28; rr = 3 + hash2(i, 2, 3) * 9
        cv.px(tcx + math.cos(a) * rr, tcy + 3 + math.sin(a) * rr * 0.45, TREE_RED[3 + int(hash2(i, 3, 3) * 3)])
    cv.vl(tcx, tcy - 3, tcy + 2, WD[3]); cv.px(tcx - 1, tcy - 4, WD[3]); cv.px(tcx + 2, tcy - 5, WD[3])
    draw_stamp(cv, stamp(['..5676..', '.567765.', '56777654', '45666543', '34555432', '.344332.', '..3..3..']), tcx + 1, tcy - 3, TREE_RED, shadow=False)
    cv.glow(tcx, tcy - 6, 8, 5, ROSE[3], 0.05)
    for bx in (cx - 14, cx - 4):                                 # two cold red braziers
        cv.px(bx, cy - 1, WD[1]); cv.px(bx - 1, cy - 2, WD[2]); cv.px(bx + 1, cy - 2, WD[2])
        cv.px(bx, cy - 2, ROSE[5]); cv.px(bx, cy - 3, ROSE[4]); cv.px(bx, cy - 4, ROSE[6])
        cv.glow(bx, cy - 3, 2.5, 2.5, ROSE[4], 0.22); cv.glow(bx, cy - 3, 9, 6, ROSE[3], 0.07)
    tower(cv, x0 - 5, y0 + 1, 7, 18, R, 'crenel', seed=1, round_=True)
    tower(cv, x1 - 2, y0 + 1, 7, 22, R, 'cone', capR=hexs('#120c14', '#1c1018', '#26141c', '#321a22', '#3e2028', '#4a262e', '#582e36', '#683640'), seed=2, round_=True)
    wallrun(x0 - 2, x1 + 2, y1 + 3, 8, True, brk=((cx - 3, cx + 3, 8), (x1 - 12, x1 - 6, 4)))
    tower(cv, cx - 7, y1 + 4, 4, 12, R, 'crenel', seed=3); tower(cv, cx + 4, y1 + 4, 4, 11, R, 'flat', seed=4, broken=3)
    tower(cv, x0 - 6, y1 + 4, 7, 14, R, 'crenel', seed=5, broken=5, round_=True)
    tower(cv, x1 - 2, y1 + 4, 7, 7, R, 'flat', seed=6, broken=3, round_=True)
    rng = np.random.default_rng(4)
    for _ in range(40):
        x = cx + rng.uniform(-30, 30); y = cy + rng.uniform(12, 20)
        if cv.solid[int(y), int(x)]: continue
        cv.px(x, y, R[int(rng.integers(4, 8))]); cv.px(x + 1, y, R[2])

# ---- 3 the Drowned Ruins ----------------------------------------------------------------------------
def ruins(cv, lakes):
    cx, cy = REG['ruins'][0]
    S = hexs('#0a1418', '#0f1c20', '#16262a', '#1e3034', '#283c3e', '#34484a', '#425656', '#526662', '#64786e')
    # the drowned palace under the surface: walls, courts and a causeway seen through the water
    under = M()
    cv2.ellipse(under, (cx, cy + 4), (38, 17), 0, 0, 360, 1, 2)
    cv2.rectangle(under, (cx - 16, cy - 4), (cx + 16, cy + 12), 1, 2)
    cv2.rectangle(under, (cx - 8, cy), (cx + 8, cy + 8), 1, 1)
    for a in range(0, 360, 30):
        x = cx + 38 * math.cos(math.radians(a)); y = cy + 4 + 17 * math.sin(math.radians(a))
        cv2.rectangle(under, (int(x) - 2, int(y) - 1), (int(x) + 2, int(y) + 1), 1, -1)
    line(under, cx - 56, cy + 4, cx - 38, cy + 4, 2); line(under, cx, cy + 21, cx, cy + 32, 2)
    ub = under.astype(bool) & lakes & (DITH > 0.12)
    cv.a[ub] = cv.a[ub] * 0.5 + LAKE[7] * 0.5
    cv.a[edge(ub, 1, 0) & (DITH > 0.5)] = LAKE[9]
    cv.glow(cx, cy + 4, 26, 12, TEAL[4], 0.13); cv.glow(cx, cy + 3, 7, 4, TEAL[6], 0.16)
    spires = [(-26, -6, 18, 5), (-13, -10, 28, 6), (2, -13, 40, 7), (16, -9, 26, 6), (29, -5, 16, 5),
              (-36, 1, 10, 4), (38, 2, 12, 4), (-20, 6, 14, 5), (11, 8, 20, 5), (25, 9, 8, 4), (-4, 11, 9, 5)]
    for dx, dy, h, w in sorted(spires, key=lambda s: s[1]):
        x, by = cx + dx - w // 2, cy + dy
        for k, r_ in enumerate((w * 0.8 + 2, w * 0.8 + 5)):              # ripples
            for a in np.linspace(0, 2 * math.pi, 36, endpoint=False):
                if (k + int(a * 4)) % 2: continue
                yy = by + 1 + r_ * 0.32 * math.sin(a)
                if yy < by: continue
                cv.px(x + w / 2 + r_ * math.cos(a), yy, TEAL[4] * 0.75 if k == 0 else TEAL[3] * 0.75)
        for j in range(min(h, 10)):                                       # the reflection
            for i in range(w):
                if (j + i) % 2 == 0 or j < 3: cv.mul(x + i, by + 1 + j, 0.62)
        broken = 0 if h > 12 else 3
        top = tower(cv, x, by, w, h, S, 'cone', capR=hexs('#0a1418', '#0f1c20', '#16262a', '#1e3034', '#283c3e', '#3a5654', '#4e6a66'),
                    seed=dx * 7 + 3, broken=broken, round_=True)
        if h > 14:
            for k in range(h // 9):
                cv.px(x + w // 2, top + 3 + k * 7, TEAL[6]); cv.px(x + w // 2, top + 4 + k * 7, TEAL[4])
                cv.glow(x + w // 2, top + 3 + k * 7, 2, 2, TEAL[5], 0.22)
            for j in range(h - 2):
                if hash2(dx, j, 3) > 0.8: cv.px(x + int(hash2(dx, j, 4) * w), by - j, TREE[4])
            if h > 24:
                cv.vl(x + w - 2, top + 6, top + 13, hexs('#a83038')[0]); cv.vl(x + 1, top + 8, top + 12, hexs('#8a2830')[0])
        cv.hl(x - 1, x + w, by, TEAL[5])
    # a broken arch and a toppled column above the water
    ax = cx - 46
    for i in range(17):
        a = math.pi * i / 16
        x = ax + 8 + 8 * math.cos(a); y = cy - 1 - 8 * math.sin(a)
        if i not in (11, 12, 13): cv.px(x, y, S[6]); cv.px(x, y + 1, S[3])
    cv.vl(ax, cy - 1, cy, S[5]); cv.vl(ax + 16, cy - 1, cy, S[4])
    cv.hl(cx + 40, cx + 48, cy + 14, S[6]); cv.hl(cx + 40, cx + 48, cy + 15, S[2])
    cv.glow(cx, cy - 6, 46, 20, TEAL[3], 0.06)

# ---- 4 the Hollow Archive -------------------------------------------------------------------------------
def archive(cv):
    cx, cy = REG['archive'][0]
    R = hexs('#0f0c18', '#17122a', '#211a34', '#2b2240', '#362b4c', '#433558', '#524166', '#634f74', '#765f84')
    w, h, d = 66, 20, 14
    x0, by = cx - w // 2, cy + 10
    # the roof terrace, seen from above: lead and slate, skylights, the dome
    for yy in range(by - h - d, by - h + 1):
        for xx in range(x0, x0 + w):
            t = 0.42 + (0.12 if (xx - x0) % 8 == 0 else 0) - (yy - (by - h - d)) * 0.01
            cv.px(xx, yy, shade_px(R, t, xx, yy))
    for k in range(6):
        sx = x0 + 6 + k * 10
        if abs(sx - cx) < 14: continue
        cv.hl(sx, sx + 3, by - h - d + 5, FI[3]); cv.hl(sx, sx + 3, by - h - d + 6, FI[2])
    cv.hl(x0, x0 + w - 1, by - h - d, R[8])
    dx, dy, dr = cx, by - h - d + 4, 15
    for j in range(dr + 1):
        hw = int(round(math.sqrt(max(0, dr * dr - (dr - j) ** 2)) * 1.05))
        for i in range(-hw, hw + 1):
            rel = (i + hw) / max(1, 2 * hw)
            t = 0.82 - rel * 0.6 - j / dr * 0.12
            if i % 5 == 0: t -= 0.15
            cv.px(dx + i, dy - dr + j, shade_px(R, t, dx + i, dy - dr + j))
    for i in range(-14, 15, 4): cv.px(dx + i, dy - 1, FI[5]); cv.px(dx + i, dy - 2, FI[4]); cv.glow(dx + i, dy - 2, 2, 2, FI[4], 0.07)
    cv.vl(dx, dy - dr - 4, dy - dr - 1, GOLD[4]); cv.px(dx, dy - dr - 5, GOLD[6]); cv.glow(dx, dy - dr - 5, 2, 2, GOLD[5], 0.2)
    # the front: storeys of lit reading-room windows between buttresses
    for yy in range(by - h, by + 1):
        for xx in range(x0, x0 + w):
            t = 0.5 - (yy - (by - h)) / h * 0.2 + (hash2(xx // 3, yy // 2, 11) - 0.5) * 0.1
            if (xx - x0) % 8 == 0: t += 0.22
            if (xx - x0) % 8 == 1: t -= 0.15
            if xx == x0 + w - 1: t -= 0.2
            cv.px(xx, yy, shade_px(R, t, xx, yy))
    rng = np.random.default_rng(5)
    for fl in range(4):
        yy = by - h + 2 + fl * 4
        for xx in range(x0 + 3, x0 + w - 3, 8):
            if abs(xx + 2 - cx) < 7: continue
            for k in range(4):
                if rng.random() < 0.82:
                    c = FI[5] if rng.random() < 0.6 else FI[4]
                    cv.px(xx + k, yy, c); cv.px(xx + k, yy + 1, c * 0.7)
            cv.glow(xx + 1.5, yy, 3, 2, FI[4], 0.06)
    for j in range(13):                                                 # the cyan gate
        hw = 4 if j > 3 else (3 if j > 1 else (2 if j > 0 else 1))
        for i in range(-hw, hw + 1):
            cv.px(cx + i, by - 12 + j, TEAL[7] if abs(i) < hw - 1 and j > 3 else (TEAL[5] if abs(i) < hw else R[7]))
    cv.glow(cx, by - 6, 5, 7, TEAL[6], 0.4); cv.glow(cx, by - 3, 18, 12, TEAL[4], 0.12)
    for k in range(5): cv.hl(cx - 5 - k, cx + 5 + k, by + 1 + k, R[7 - k])
    for tx in (x0 - 5, x0 + w - 4):
        tower(cv, tx, by + 1, 9, h + 18, R, 'cone', capR=RF, lit=4, seed=tx, round_=True)
    for tx in (x0 + 14, x0 + w - 21):
        tower(cv, tx, by - h - d + 5, 6, 11, R, 'cone', capR=RF, lit=1, seed=tx + 1, round_=True)
    cv.glow(cx, by - 10, 46, 20, FI[3], 0.05)

# ---- 5 Emberfall -----------------------------------------------------------------------------------------
def volcano(cv, x, by):
    R = hexs('#0a080c', '#120d12', '#1a1218', '#24171c', '#2e1c20', '#3a2224', '#482a28', '#563230')
    h, w = 48, 46
    for j in range(h):
        r = (j + 1) / h
        hw = int(7 + (w - 7) * r ** 1.35 + (hash2(j, 1, 9) - 0.5) * 2)
        y = by - h + j
        for i in range(-hw, hw + 1):
            lit = i < hw * 0.1
            t = (0.66 if lit else 0.26) - 0.2 * r + (hash2((i + j) // 2, j // 3, 4) - 0.5) * 0.14
            if ((i * (1 if lit else -1)) + j * 0.8) % 6 < 1: t -= 0.14
            if i == hw: t = 0
            cv.px(x + i, y, shade_px(R, t, x + i, y))
            if 0 <= y < AH and 0 <= x + i < AW: cv.solid[y, x + i] = True
    for i in range(-7, 8): cv.px(x + i, by - h, FI[4] if abs(i) < 5 else FI[2])
    cv.hl(x - 6, x + 6, by - h + 1, FI[2]); cv.hl(x - 4, x + 4, by - h - 1, FI[5])
    for sd, dirn in ((1, -1), (2, 1), (3, -0.35), (4, 0.5)):
        px_, py_ = x + dirn * 3, by - h + 1
        rng = np.random.default_rng(sd)
        while py_ < by - 3:
            cv.px(px_, py_, FI[5] if py_ < by - h + 10 else (FI[4] if py_ < by - h + 30 else FI[3]))
            if py_ < by - h + 20: cv.px(px_ + 1, py_, FI[2])
            py_ += 1; px_ += dirn * rng.uniform(0.2, 0.9) + rng.uniform(-0.4, 0.4)
    cv.glow(x, by - h, 8, 4, FI[5], 0.55); cv.glow(x, by - h - 2, 24, 16, FI[3], 0.22)
    smoke(cv.a, x + 1, by - h - 4, 77, n=16, r0=3, col=(38, 26, 32), k=0.8, drift=(3.6, -2.4), under=FI[3])

def emberfall(cv):
    cx, cy = REG['emberfall'][0]
    R = hexs('#0c0a10', '#141018', '#1c1620', '#251c28', '#2f2232', '#3a293c', '#463046', '#52384e', '#604058')
    volcano(cv, cx + 52, cy - 32)
    lv, c = curve_mask([(cx + 48, cy - 34), (cx + 38, cy - 24), (cx + 22, cy - 12), (cx + 6, cy - 2), (cx - 10, cy + 8), (cx - 30, cy + 22)], 2)
    cv.a[lv] = pick(FI, 0.6 + (noise(51, 3) - 0.5) * 0.6)[lv]
    lb = (edge(lv, 1, 0) | edge(lv, -1, 0) | edge(lv, 0, 1) | edge(lv, 0, -1))
    nb = cv2.dilate(lv.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~lv
    cv.a[nb] = cv.a[nb] * 0.4 + FI[1] * 0.6
    for p in c[::6]: cv.glow(p[0], p[1], 3, 3, FI[4], 0.14)
    gaps = ((math.pi * 0.5, 0.12), (math.pi * 1.0, 0.1))
    wall_ring(cv, cx, cy + 2, 44, 22, 6, R, gaps=gaps, towers=12, tower_w=5, part='back', lit=0.7, seed=3)
    rng = np.random.default_rng(9)
    halls = []
    for row, yb in enumerate((cy - 9, cy - 1, cy + 7, cy + 14)):
        span = 36 - abs(row - 1.5) * 6
        x = int(cx - span + rng.integers(0, 4))
        while x < cx + span:
            w = int(rng.integers(8, 16)); h = int(rng.integers(5, 10))
            if row == 1 and abs(x + w / 2 - cx) < 10: w, h = 16, 12
            halls.append((x, yb + int(rng.integers(-1, 2)), w, h))
            x += w + int(rng.integers(1, 3))
    chim = []
    for (x, yb, w, h) in sorted(halls, key=lambda q: q[1]):
        if lv[min(AH - 1, yb), min(AW - 1, x + w // 2)]: continue
        for j in range(h):
            for i in range(w):
                t = 0.52 - 0.3 * j / h - (0.25 if i >= w - 1 else 0) + (hash2(i // 2, j, x) - 0.5) * 0.14
                if j % 3 == 0: t -= 0.05
                cv.px(x + i, yb - j, shade_px(R, t, x + i, yb - j))
        for i in range(w):                                  # the sawtooth roof
            tt = i % 4
            for k in range(tt + 1): cv.px(x + i, yb - h - k, R[6 - k] if tt < 3 else R[2])
        for i in range(1, w - 2, 5):                         # furnace mouths
            for (ddx, ddy, cc) in ((0, -1, FI[5]), (1, -1, FI[6]), (2, -1, FI[5]), (0, -2, FI[3]), (1, -2, FI[4]), (2, -2, FI[3]), (1, -3, FI[2])):
                cv.px(x + i + ddx, yb + ddy, cc)
            cv.glow(x + i + 1, yb - 1.5, 3, 2.2, FI[4], 0.16)
        for i in range(2, w - 1, 3):
            if rng.random() < 0.5: cv.px(x + i, yb - h + 3, FI[4])
        for k in range(int(rng.integers(0, 3)) + (w > 13)):
            chx = x + int(rng.integers(1, max(2, w - 2))); chh = int(rng.integers(7, 15))
            chim.append((chx, yb - h - 1, chh))
        for i in range(x, x + w + 1): cv.mul(i, yb + 1, 0.6)
        for j in range(h + 4):
            if 0 <= yb - j < AH: cv.solid[yb - j, max(0, x):min(AW, x + w)] = True
    for (chx, top, chh) in chim:
        cv.vl(chx, top - chh, top, R[5]); cv.vl(chx + 1, top - chh, top, R[2])
        cv.hl(chx - 1, chx + 2, top - chh, R[6]); cv.hl(chx, chx + 1, top - chh - 1, FI[5])
        cv.glow(chx + 0.5, top - chh - 1, 2.5, 2, FI[4], 0.3)
    for k, (chx, top, chh) in enumerate(chim):
        smoke(cv.a, chx + 0.5, top - chh - 3, 300 + k, n=9, r0=1.3, col=(42, 30, 38), k=0.65, under=FI[3])
    wall_ring(cv, cx, cy + 2, 44, 22, 6, R, gaps=gaps, towers=12, tower_w=5, part='front', lit=0.7, seed=4)
    cv.glow(cx, cy, 50, 26, FI[2], 0.17); cv.glow(cx, cy - 4, 24, 14, FI[3], 0.12)
    for _ in range(110):
        x = cx + rng.normal(0, 28); y = cy - 12 + rng.normal(0, 18)
        if not cv.solid[int(np.clip(y, 0, AH - 1)), int(np.clip(x, 0, AW - 1))] or rng.random() < 0.25:
            cv.px(x, y, FI[int(rng.integers(3, 7))])

# ---- 6 the Mirror Marsh ---------------------------------------------------------------------------------
def marsh(cv, land):
    cx, cy = REG['marsh'][0]
    rng = np.random.default_rng(66)
    pools = M()
    for _ in range(34):
        x = cx + rng.normal(0, 30); y = cy + rng.normal(0, 15)
        if (x - cx) ** 2 / 22 ** 2 + (y - cy) ** 2 / 12 ** 2 < 1: continue
        ell(pools, x, y, rng.integers(3, 10), rng.integers(1, 4))
    pm = pools.astype(bool) & land & (fbm(61, 6, 2) > 0.3) & ~cv.solid
    mm = M(); ell(mm, cx, cy, 17, 8); mb = mm.astype(bool)
    allp = pm | mb
    PO = hexs('#0a1418', '#0e1c20', '#14262a', '#1c3236', '#28423f', '#3a5852', '#527068')
    cv.a[allp] = pick(PO, 0.34 - (YY[allp] - cy) * 0.006 + (noise(62, 9)[allp] - 0.5) * 0.25, d=DITH[allp])
    cv.a[edge(allp, 1, 0)] = PO[6]
    bnk = np.roll(edge(allp, -1, 0), 1, 0) & ~allp
    cv.a[bnk] = MARSH[0]
    st = allp & (hash2(XX, YY, 63) > 0.975)
    cv.a[st] = hexs('#a8c8d0')[0]
    for j in range(-4, 5):                                   # the moon in the mirror
        hw = int(math.sqrt(max(0, 17 - j * j)) * 1.7)
        cv.hl(cx + 3 - hw, cx + 3 + hw, cy + j * 0.55, hexs('#a8c8c8')[0] if abs(j) < 2 else hexs('#6a9498')[0])
    cv.glow(cx + 3, cy, 7, 3.5, hexs('#bfe8e0')[0], 0.2); cv.glow(cx, cy, 24, 12, TEAL[3], 0.1)
    for a in np.linspace(0, 2 * math.pi, 11, endpoint=False):  # standing stones around it
        x = cx + 21 * math.cos(a); y = cy + 11 * math.sin(a) + 2
        h = 4 + int(hash2(a, 1, 2) * 4)
        cv.vl(x, y - h, y, ST[6]); cv.vl(x + 1, y - h + 1, y, ST[3]); cv.px(x, y - h, ST[8]); cv.mul(x + 2, y, 0.6)
    for _ in range(380):                                     # reeds
        x = cx + rng.normal(0, 34); y = cy + rng.normal(0, 20)
        xi, yi = int(x), int(y)
        if not (0 <= xi < AW and 0 <= yi < AH) or not land[yi, xi] or allp[yi, xi] or cv.solid[yi, xi]: continue
        if np.hypot((x - cx) / 19, (y - cy) / 10) < 1.3: continue
        h = int(rng.integers(1, 3))
        c = hexs('#1e3a34', '#2a4a40', '#38584a', '#4a6650')[int(rng.integers(4))]
        cv.vl(xi, yi - h, yi, c)
        if rng.random() < 0.25: cv.px(xi, yi - h - 1, hexs('#6a5a3a')[0])
    for _ in range(22):
        x = cx + rng.normal(0, 34); y = cy + rng.normal(0, 18)
        if np.hypot((x - cx) / 22, (y - cy) / 12) < 1.3: continue
        if 0 <= int(y) < AH and 0 <= int(x) < AW and land[int(y), int(x)]:
            draw_stamp(cv, STAMPS['dead'][int(rng.integers(2))], x, y, DEADT)
    for _ in range(18):                                      # will-o'-wisps
        x = cx + rng.normal(0, 30); y = cy + rng.normal(0, 15) - 5
        c = TEAL[6] if rng.random() < 0.6 else VIO[6]
        cv.px(x, y, c); cv.glow(x, y, 2, 2, c, 0.4); cv.glow(x, y, 7, 7, c, 0.08)

# ---- 7 the Winter Abbey ----------------------------------------------------------------------------------
def abbey(cv):
    cx, cy = REG['abbey'][0]
    R = hexs('#1a1e30', '#22283c', '#2c3248', '#363e56', '#424a64', '#4e5872', '#5c6680', '#6c7690', '#7e88a0')
    # the cloister wall around the close
    wall_ring(cv, cx, cy + 6, 32, 15, 3, R, towers=0, part='back', seed=1)
    nx0, nby, nw, nh = cx - 16, cy + 3, 30, 8
    for j in range(9):                                   # the nave's roof, deep in snow
        for i in range(-1, nw + 1):
            y = nby - nh - 9 + j
            if j == 0 and (i < 0 or i >= nw): continue
            c = SNOW[9 - (j // 2)] if (i < nw - 3) else SNOW[5 - j // 3]
            if j > 5: c = RF[5] if i < nw - 3 else RF[2]
            cv.px(nx0 + i, y, c)
    for j in range(nh):
        for i in range(nw):
            y = nby - nh + 1 + j
            t = 0.56 - (0.28 if i > nw - 2 else 0) + (hash2(i // 3, y // 2, 2) - 0.5) * 0.14
            cv.px(nx0 + i, y, shade_px(R, t, nx0 + i, y))
    for i in range(2, nw - 1, 4):
        cv.vl(nx0 + i, nby - nh + 3, nby - 1, FI[5]); cv.px(nx0 + i, nby - nh + 2, FI[6]); cv.px(nx0 + i, nby - 1, FI[4])
        cv.vl(nx0 + i + 2, nby - nh + 1, nby, R[8]); cv.px(nx0 + i + 2, nby - nh, SNOW[9])
        cv.glow(nx0 + i, nby - 4, 2, 3, FI[4], 0.09)
    for i in range(nx0, nx0 + nw + 1): cv.mul(i, nby + 1, 0.6)
    fx = nx0 - 10                                        # the west front with the rose window
    for j in range(22):
        hw = 7 if j > 7 else j * 7 // 8
        y = nby - 21 + j
        for i in range(-hw, hw + 1):
            t = 0.64 - (0.22 if i > 3 else 0) + (hash2((i + 9) // 2, y // 2, 3) - 0.5) * 0.14
            c = shade_px(R, t, fx + i, y)
            if j <= 7 and abs(i) >= hw - 1: c = SNOW[9] if i <= 0 else SNOW[6]
            cv.px(fx + i, y, c)
    rose = hexs('#3a2a9a', '#c03a5a', '#3aa0c0', '#e0b040')
    for j in range(-3, 4):
        for i in range(-3, 4):
            r2 = i * i + j * j
            if r2 <= 10: cv.px(fx + i, nby - 11 + j, R[1] if r2 > 8 else (rose[(i * 3 + j * 5) % 4] if r2 > 1 else FI[6]))
    cv.glow(fx, nby - 11, 4, 4, FI[5], 0.25)
    for j in range(6): cv.hl(fx - 2, fx + 2, nby - 5 + j, FI[4] if j < 5 else FI[3]); cv.px(fx - 2, nby - 5, R[4]); cv.px(fx + 2, nby - 5, R[4])
    cv.glow(fx, nby - 2, 5, 4, FI[4], 0.3); cv.glow(fx, nby + 4, 10, 6, FI[3], 0.1)
    bx, bw = cx + 12, 8                                  # the bell tower and its spire
    top = tower(cv, bx, nby + 1, bw, 30, R, 'cone', capR=RF, snow=True, seed=7)
    cv.rect(bx + 2, nby - 22, bx + 5, nby - 19, R[0])
    cv.px(bx + 3, nby - 21, GOLD[5]); cv.px(bx + 4, nby - 21, GOLD[4]); cv.hl(bx + 3, bx + 4, nby - 20, GOLD[3])
    cv.glow(bx + 3.5, nby - 21, 2, 2, GOLD[5], 0.22)
    for k in range(3): cv.px(bx + 3, nby - 13 + k * 4, FI[5]); cv.glow(bx + 3, nby - 13 + k * 4, 2, 2, FI[4], 0.08)
    hall(cv, cx - 6, cy + 16, 14, 4, 5, R=R, roof=RF, lit_rows=1, seed=8, snow=True, timber=False)
    tower(cv, cx - 28, cy + 12, 5, 12, R, 'cone', capR=RF, snow=True, lit=1, seed=9, round_=True)
    wall_ring(cv, cx, cy + 6, 32, 15, 3, R, towers=0, part='front', seed=2, gaps=((math.pi * 0.62, 0.12),))
    for (x, y) in ((cx - 14, cy + 22), (cx - 10, cy + 26), (cx - 4, cy + 29), (cx + 2, cy + 31)):
        cv.px(x, y, WD[2]); cv.px(x, y - 1, WD[2]); cv.px(x, y - 2, FI[5]); cv.glow(x, y - 2, 2, 2, FI[4], 0.3)

# ---- 8 Port Vesper ----------------------------------------------------------------------------------------
def ship(cv, x, y, L, seed, lights=True, sails=2):
    x, y = int(x), int(y)
    for i in range(L + 2):
        for j in range(1, 5):
            if (i + j) % 2 == 0 or j == 1: cv.mul(x + i, y + j, 0.55)
    for i in range(L):
        hh = 3 if 2 <= i < L - 2 else 2
        for j in range(hh): cv.px(x + i, y - j, WD[2] if j == 0 else (WD[5] if j == 1 else WD[6]))
    cv.hl(x + 1, x + L - 2, y - 3, WD[7]); cv.hl(x - 1, x + 2, y - 3, WD[5])
    cv.px(x + L, y - 2, WD[4]); cv.px(x + L + 1, y - 3, WD[4]); cv.px(x + L + 2, y - 4, WD[3])
    masts = [x + L // 4 + 1, x + L // 2 + 1, x + 3 * L // 4] if L >= 14 else ([x + L // 3, x + 2 * L // 3] if L >= 9 else [x + L // 2])
    for k, mx in enumerate(masts):
        mh = 13 + (3 if k == len(masts) // 2 else 0) if L >= 12 else 10
        cv.vl(mx, y - 3 - mh, y - 3, WD[1])
        for s_ in range(sails):
            sy = y - 3 - mh + 2 + s_ * 5
            hw = 3 if L >= 12 else 2
            for j in range(4):
                hh = hw - (1 if j == 3 else 0)
                for i in range(-hh, hh + 1 + (1 if j in (1, 2) else 0)):
                    c = hexs('#9a92a8', '#7a7288', '#565068')[0 if i < 0 else (1 if i < hh else 2)]
                    cv.px(mx + i, sy + j, c)
            cv.hl(mx - hw, mx + hw, sy - 1, WD[2])
        if lights: cv.px(mx, y - 4 - mh, FI[5]); cv.glow(mx, y - 4 - mh, 1.5, 1.5, FI[4], 0.22)
    if lights:
        for k in range(1, L - 1, 3): cv.px(x + k, y - 1, FI[4])
        cv.glow(x + L / 2, y - 1, L / 2, 2, FI[4], 0.06)
        for j in range(2, 10, 2): cv.px(x + L - 2, y + j, FI[3] * 0.55)

def vesper(cv, land, sea):
    cx, cy = REG['vesper'][0]
    R = hexs('#100e1c', '#181526', '#211d30', '#2b263c', '#363048', '#423a54', '#504662', '#5e5470', '#6c6280')
    WALLS = hexs('#2a2434', '#342c3c', '#403646', '#4e4250', '#5e505c', '#6e5e66')
    piers = [(cx - 28, 12), (cx - 12, 18), (cx + 6, 16), (cx + 22, 12)]
    shore = {}
    for px_, L in piers:
        sy = cy - 6
        while sy < AH - 1 and land[sy, px_]: sy += 1
        shore[px_] = sy
        for j in range(L):
            cv.px(px_, sy + j, WD[7]); cv.px(px_ + 1, sy + j, WD[5]); cv.px(px_ + 2, sy + j, WD[1] * 0.8)
            if j % 3 == 0: cv.px(px_ - 1, sy + j, WD[3]); cv.mul(px_ + 3, sy + j, 0.6)
        cv.px(px_, sy + L - 1, FI[5]); cv.glow(px_, sy + L - 1, 2, 2, FI[4], 0.22)
        for j in range(2, 10, 2): cv.px(px_, sy + L + j, FI[3] * 0.55)
    # the harbour wall along the shore: a stone quay
    qm = land & ~np.roll(land, -1, 0) & (np.abs(XX - cx) < 44) & (np.abs(YY - cy - 14) < 18)
    for (yy, xx) in zip(*np.nonzero(qm)):
        cv.px(xx, yy + 1, R[6]); cv.px(xx, yy + 2, R[3]); cv.px(xx, yy + 3, R[1])
    ship(cv, cx - 25, shore[cx - 28] + 8, 12, 1)
    ship(cv, cx + 9, shore[cx + 6] + 11, 16, 2)
    ship(cv, cx - 8, shore[cx - 12] + 22, 13, 3)
    ship(cv, cx + 30, shore[cx + 22] + 20, 10, 4)
    ship(cv, cx - 48, cy + 50, 9, 5, lights=False, sails=1)
    rng = np.random.default_rng(81)
    rows = ((cy - 16, cx - 22, cx + 22), (cy - 10, cx - 32, cx + 32), (cy - 4, cx - 38, cx + 38), (cy + 2, cx - 42, cx + 42), (cy + 8, cx - 44, cx + 44))
    for r_, (yb, x0, x1) in enumerate(rows):
        x = x0
        while x < x1:
            w = int(rng.integers(4, 7))
            yy = yb + int(rng.integers(-1, 2))
            if abs(x + w / 2 - cx) < 6 and r_ < 2: x += w + 1; continue
            ok = 0 <= yy + 2 < AH and land[min(AH - 1, yy + 2), min(AW - 1, x + w // 2)] and land[min(AH - 1, yy + 2), min(AW - 1, x)]
            if ok:
                cottage(cv, x, yy, w, roof=RT if rng.random() < 0.55 else RF, lit=rng.random() < 0.78, h=3, seed=int(rng.integers(1e6)), wall=WALLS)
            x += w + 1 + int(rng.integers(0, 2))
    tower(cv, cx - 4, cy - 17, 10, 8, R, 'flat', lit=1, seed=3)          # the hall with a teal dome
    for j in range(7):
        hw = int(math.sqrt(49 - (7 - j) ** 2) * 0.8)
        cv.hl(cx + 1 - hw, cx + 1 + hw, cy - 25 - 7 + j, TEAL[5] if j < 3 else TEAL[4])
        cv.px(cx + 1 + hw, cy - 32 + j, TEAL[2]); cv.px(cx + hw, cy - 32 + j, TEAL[3])
    cv.px(cx + 1, cy - 33, GOLD[5]); cv.px(cx + 1, cy - 34, GOLD[6])
    lx, ly = cx + 50, cy + 26                                             # the lighthouse on its point
    while ly > 0 and not land[ly, lx]: ly -= 1
    for j in range(22):
        band = (j // 4) % 2
        cv.px(lx, ly - j, hexs('#e0d8e0')[0] if band else hexs('#b82a34')[0])
        cv.px(lx + 1, ly - j, hexs('#b0a8b8')[0] if band else hexs('#882030')[0])
        cv.px(lx + 2, ly - j, hexs('#686078')[0] if band else hexs('#501020')[0])
    cv.hl(lx - 1, lx + 3, ly - 22, ST[2]); cv.hl(lx, lx + 2, ly - 23, FI[7]); cv.hl(lx, lx + 2, ly - 24, FI[6])
    cv.hl(lx - 1, lx + 3, ly - 25, ST[3]); cv.px(lx + 1, ly - 26, ST[5])
    cv.glow(lx + 1, ly - 23.5, 3.5, 3.5, FI[6], 0.6); cv.glow(lx + 1, ly - 23.5, 14, 12, FI[5], 0.15)
    for i in range(6, 90):
        for w_ in range(-int(i * 0.09), int(i * 0.09) + 1):
            x = lx + 1 - i; y = ly - 23 + i * 0.45 + w_
            if 0 <= int(y) < AH and 0 <= x < AW: cv.G[int(y), int(x)] += FI[6] * 0.045 * (1 - i / 90)
    for j in range(2, 24, 2): cv.px(lx + 1, ly + j, FI[5] * 0.5 if j < 12 else FI[3] * 0.4)
    cv.glow(cx, cy - 2, 44, 16, FI[4], 0.05)

# ---- 9 the Starless Steppe ------------------------------------------------------------------------------
def tent(cv, x, by, w, col, dark):
    x, by = int(x), int(by)
    for j in range(w):
        hw = j * 0.7
        for i in range(int(-hw), int(round(hw)) + 1):
            cv.px(x + i, by - w + 1 + j, col if i < 0 else (col * 0.8 if i == 0 else dark))
    cv.px(x, by, WD[0]); cv.px(x, by - w, WD[1])
    for i in range(int(w * 0.7) + 1): cv.mul(x + i + 1, by + 1, 0.6)

def steppe(cv):
    cx, cy = REG['steppe'][0]
    rng = np.random.default_rng(91)
    for _ in range(24):                                     # battle scars
        x = cx + rng.normal(0, 44); y = cy + rng.normal(0, 24)
        m = M(); ell(m, x, y, rng.integers(2, 6), rng.integers(1, 3))
        mb = m.astype(bool) & ~cv.solid
        cv.a[mb] = cv.a[mb] * 0.5
        cv.a[edge(mb, -1, 0) & ~cv.solid] = STEP[7]
    for k in range(3):                                      # trenches
        y = cy - 22 + k * 22 + rng.integers(-3, 3)
        for x in range(cx - 50, cx + 50):
            yy = int(y + math.sin(x * 0.13 + k) * 2)
            if rng.random() < 0.85 and not cv.solid[yy, x]:
                cv.px(x, yy, STEP[0]); cv.px(x, yy - 1, STEP[6])
    for _ in range(200):                                    # spears and broken pikes in the grass
        x = cx + rng.normal(0, 46); y = cy + rng.normal(0, 26)
        if np.hypot((x - cx) / 22, (y - cy) / 14) < 1: continue
        if rng.random() < 0.5: cv.vl(x, y - 2, y, WD[2]); cv.px(x, y - 3, ST[6])
        else: cv.px(x, y, WD[3]); cv.px(x + 1, y - 1, WD[3]); cv.px(x + 2, y - 2, ST[5])
    for (ox, oy, n, tc) in ((-30, -10, 8, 0), (26, -12, 7, 1), (-8, 14, 9, 2), (34, 12, 6, 0)):
        tx, ty = cx + ox, cy + oy
        cv.glow(tx, ty, 12, 7, FI[3], 0.08)
        fire(cv, tx, ty, 0.4, big=True)
        cols = [(hexs('#6a6058')[0], hexs('#2e2826')[0]), (hexs('#8a2830')[0], hexs('#3e141a')[0]), (hexs('#4a4252')[0], hexs('#24202a')[0])][tc]
        for a in sorted(np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(0, 1), key=lambda a: math.sin(a)):
            tent(cv, tx + 10 * math.cos(a), ty + 5.5 * math.sin(a), 5, cols[0], cols[1])
        banner(cv, tx + 1, ty - 5, 9, hexs('#b02430')[0] if tc != 2 else hexs('#20202a')[0], 5, wave=tc)
    banner(cv, cx, cy + 2, 18, hexs('#c82a36')[0], 8, wide=5)
    banner(cv, cx - 6, cy + 3, 12, hexs('#2a2632')[0], 5, wave=1, wide=4)
    banner(cv, cx + 7, cy + 3, 13, hexs('#2a2632')[0], 5, wave=2, wide=4)
    cv.glow(cx, cy, 70, 24, ROSE[2], 0.07)

# ---- 10 the Black Crown ---------------------------------------------------------------------------------
def blackcrown(cv):
    cx, cy = REG['blackcrown'][0]
    m = M(); ell(m, cx, cy, 17, 8)
    mb = m.astype(bool)
    cv.a[mb] = pick(hexs('#010103', '#030208', '#06040e', '#0b0618'), 0.15 - (YY[mb] - cy) * 0.02, d=DITH[mb])
    for k in range(1, 4):                                    # the far inner wall of the pit, lit faintly
        f = mb & ~np.roll(mb, k, 0)
        cv.a[f] = ROCK[4 - k]
    deep = mb & (np.hypot((XX - cx) / 7, (YY - cy - 2) / 3) < 1)
    cv.a[deep] = VIO[1]; cv.a[deep & (DITH > 0.7)] = VIO[2]
    cv.glow(cx, cy + 2, 6, 3, VIO[3], 0.35); cv.glow(cx, cy, 20, 10, VIO[2], 0.1)
    for k, a in enumerate(np.linspace(math.pi * 1.0, math.pi * 2.0, 11)):  # the crown's points
        x = cx + 18 * math.cos(a); y = cy + 8.5 * math.sin(a)
        h = int(6 + 9 * math.sin((a - math.pi)) ** 2 + (4 if k % 2 == 0 else 0))
        for j in range(h):
            hw = 2.0 * (j / h)
            for i in range(int(-hw - 0.5), int(hw + 0.5) + 1):
                cv.px(x + i, y - h + j + 1, ROCK[6] if i < 0 else (ROCK[3] if i == 0 else ROCK[1]))
        cv.px(x, y - h + 1, ROCK[8])
    for a in np.linspace(0.15, math.pi - 0.15, 7):            # the near rim: short broken teeth
        x = cx + 18 * math.cos(a); y = cy + 8.5 * math.sin(a)
        cv.vl(x, y - 2, y, ROCK[5]); cv.vl(x + 1, y - 1, y, ROCK[1])
    for k in range(9): cv.px(cx - 6 + k, cy + 9 + k // 2, ROCK[6] if k % 2 else ROCK[4])

# ---- 11 the Exiled Isles ----------------------------------------------------------------------------------
def isles(cv, land):
    cx, cy = REG['isles'][0]
    rng = np.random.default_rng(111)
    near = land & (YY > 530) & (XX > 810)
    for _ in range(110):
        x = cx + rng.normal(0, 40); y = cy + rng.normal(0, 18)
        xi, yi = int(x), int(y)
        if 0 <= yi < AH - 3 and 0 <= xi < AW and near[yi, xi] and near[yi + 2, xi] and np.hypot(x - cx + 6, (y - cy + 3) * 2) > 12:
            draw_stamp(cv, STAMPS['dark'][int(rng.integers(3))], x, y, TREE_DK)
    tower(cv, cx - 9, cy + 1, 7, 20, ST, 'flat', seed=11, broken=4, round_=True)
    cv.px(cx - 6, cy - 11, hexs('#b0e0ff')[0]); cv.px(cx - 6, cy - 10, hexs('#6aa0d0')[0])
    cv.glow(cx - 6, cy - 11, 2.5, 2.5, hexs('#9ad0ff')[0], 0.4); cv.glow(cx - 6, cy - 11, 14, 10, hexs('#5a8aca')[0], 0.08)
    for a in np.linspace(0, 2 * math.pi, 7, endpoint=False):
        x = cx + 8 + 8 * math.cos(a); y = cy + 2 + 3.5 * math.sin(a)
        cv.vl(x, y - 3, y, ST[6]); cv.px(x, y - 3, ST[8]); cv.px(x + 1, y, ST[3])
    for (x, y) in ((cx + 46, cy - 18), (cx - 52, cy + 20)):       # two lesser shrines
        tower(cv, x, y, 3, 6, ST, 'cone', capR=RF, seed=x)

# ---- 12 the Moon-Throne -----------------------------------------------------------------------------------
def throne(cv):
    cx, cy = REG['throne'][0]
    R = hexs('#120c1a', '#1a1226', '#241930', '#2e203c', '#3a2848', '#463256', '#543c64', '#644874', '#765684')
    gaps = ((math.pi * 0.5, 0.1),)
    HW = hexs('#2a2236', '#342a40', '#40344c', '#4c3e58', '#5a4a66', '#6a5874')
    def houses_ring(rx0, ry0, rx1, ry1, yoff, n, front, seed):
        r2 = np.random.default_rng(seed)
        pts = []
        for _ in range(n):
            a = r2.uniform(0, 2 * math.pi); rr = math.sqrt(r2.uniform(0, 1))
            rx = rx0 + (rx1 - rx0) * rr; ry = ry0 + (ry1 - ry0) * rr
            x = cx + rx * math.cos(a); y = cy + yoff + ry * math.sin(a)
            if (math.sin(a) > 0) != front: continue
            if abs(x - cx) < 5 and y > cy: continue
            if any(abs(x - p) < 5 and abs(y - q) < 4 for p, q in pts): continue
            pts.append((x, y))
        for x, y in sorted(pts, key=lambda p: p[1]):
            cottage(cv, int(x), int(y), int(r2.choice([4, 5, 6])), roof=RF if r2.random() < 0.6 else RT,
                    lit=r2.random() < 0.82, seed=int(r2.integers(1e6)), wall=HW)
    wall_ring(cv, cx, cy + 30, 66, 24, 7, R, gaps=gaps, towers=16, tower_w=5, part='back', lit=0.7, seed=1, tcap='cone')
    houses_ring(46, 15, 62, 21, 30, 140, False, 2)
    wall_ring(cv, cx, cy + 20, 44, 16, 7, R, gaps=gaps, towers=12, tower_w=5, part='back', lit=0.7, seed=3, tcap='cone')
    houses_ring(24, 8, 40, 14, 20, 90, False, 4)
    wall_ring(cv, cx, cy + 10, 22, 8, 6, R, gaps=gaps, towers=6, tower_w=5, part='back', lit=1.0, seed=5)
    CAP = hexs('#1a1430', '#241c3c', '#302648', '#3c3058', '#4a3c68', '#5c4c7c', '#c8b0d8', '#f0e0f0')
    hall(cv, cx - 18, cy + 6, 36, 8, 7, R=R, roof=RF, lit_rows=2, seed=6, timber=False)
    sp = [(-18, 24, 5), (-11, 32, 5), (-4, 44, 7), (6, 32, 5), (13, 24, 5), (-24, 16, 4), (19, 16, 4)]
    for dx, h, w in sorted(sp, key=lambda s: s[1]):
        spire(cv, cx + dx - w // 2 + 1, cy + 2 - (0 if abs(dx) > 16 else 2), w, h, R, CAP, dx + 40, lit=max(1, h // 9), glowk=0.15)
    banner(cv, cx - 12, cy - 30, 4, hexs('#c8b0e0')[0], 4, wide=2); banner(cv, cx + 7, cy - 30, 4, hexs('#c8b0e0')[0], 4, wide=2)
    wall_ring(cv, cx, cy + 10, 22, 8, 6, R, gaps=gaps, towers=6, tower_w=5, part='front', lit=1.0, seed=7)
    houses_ring(24, 8, 40, 14, 20, 110, True, 8)
    wall_ring(cv, cx, cy + 20, 44, 16, 7, R, gaps=gaps, towers=12, tower_w=5, part='front', lit=0.7, seed=9, tcap='cone')
    houses_ring(46, 15, 62, 21, 30, 170, True, 10)
    wall_ring(cv, cx, cy + 30, 66, 24, 7, R, gaps=gaps, towers=16, tower_w=6, part='front', lit=0.7, seed=11, tcap='cone')
    for y in range(cy + 12, cy + 58):                                   # the grand avenue, lamps along it
        if not cv.solid[y, cx] or y > cy + 54:
            cv.px(cx, y, R[7]); cv.px(cx - 1, y, R[5]); cv.px(cx + 1, y, R[4])
    for y in range(cy + 16, cy + 58, 4):
        cv.px(cx - 3, y, FI[5]); cv.px(cx + 3, y, FI[5]); cv.glow(cx, y, 5, 2, FI[4], 0.07)
    cv.glow(cx, cy - 14, 80, 54, hexs('#e0a0c0')[0], 0.07)
    cv.glow(cx - 3, cy - 30, 10, 18, hexs('#ffd8f0')[0], 0.09)

# ---- 13 Where the World Ends ------------------------------------------------------------------------------
def worldsend(cv):
    cx, cy = REG['worldsend'][0]
    R = hexs('#07060c', '#0d0b14', '#14101e', '#1c1628', '#251d33', '#2f253e', '#3a2e4a', '#463858', '#544468')
    for k in range(12):                                     # the black stair up to the gate
        cv.hl(cx - 8 - k // 2, cx + 8 + k // 2, cy + 8 + k, R[6 - min(5, k // 2)] if k % 2 == 0 else R[1])
    for j in range(46):                                     # the rift between the pillars
        y = cy + 7 - j
        hw = 6 * math.sin(math.pi * (j + 1) / 47) ** 0.6
        sway = int(round(math.sin(j * 0.45) * 1.0))
        for i in range(int(-hw), int(hw) + 1):
            c = VIO[7] if abs(i) < hw * 0.3 else (VIO[5] if abs(i) < hw * 0.7 else VIO[3])
            cv.px(cx + i + sway, y, c)
    cv.glow(cx, cy - 16, 5, 22, VIO[6], 0.45); cv.glow(cx, cy - 14, 22, 36, VIO[4], 0.18)
    cv.glow(cx, cy - 14, 70, 70, VIO[3], 0.07)
    for px_, w in ((cx - 20, 10), (cx + 10, 10)):           # the two pillars
        for j in range(58):
            y = cy + 8 - j
            for i in range(w):
                t = 0.64 if i < 4 else (0.4 if i < w - 1 else 0.1)
                if j % 8 == 0: t -= 0.18
                if 3 <= i <= 6 and j % 8 in (2, 3, 4, 5) and 6 < j < 52: t += 0.16
                t += (hash2(i, j // 2, 5) - 0.5) * 0.1
                cv.px(px_ + i, y, shade_px(R, t, px_ + i, y))
        cv.hl(px_ - 1, px_ + w, cy - 50, R[7])
        for j in range(4): cv.px(px_ + 4, cy - 10 - j * 11, VIO[5]); cv.glow(px_ + 4, cy - 10 - j * 11, 1.5, 1.5, VIO[5], 0.25)
        for i in range(px_, px_ + w + 2): cv.mul(i, cy + 9, 0.5)
    for i in range(cx - 22, cx + 23):                       # the lintel, cracked through on the right
        if cx + 5 <= i <= cx + 6: continue
        for j in range(6):
            y = cy - 51 - j + (1 if i > cx + 6 else 0)
            t = 0.62 - j * 0.07 + (0.0 if i < cx + 7 else -0.2)
            cv.px(i, y, shade_px(R, t, i, y))
    for i in range(cx - 21, cx + 22, 3): cv.px(i, cy - 57, R[8])
    rng = np.random.default_rng(131)
    for _ in range(22):                                     # jagged black teeth around it
        x = cx + rng.uniform(-34, 24); y = cy + rng.uniform(-12, 34)
        if abs(x - cx) < 26 and y < cy + 22: continue
        h = int(rng.integers(5, 14))
        for j in range(h):
            hw = 2.0 * j / h
            for i in range(int(-hw - 0.5), int(hw + 0.5) + 1):
                cv.px(x + i, y - h + j + 1, R[6] if i < 0 else (R[3] if i == 0 else R[1]))

# ---- side region: the Jungle -------------------------------------------------------------------------
JG = hexs('#040c07', '#07130a', '#0a1b0d', '#0f2511', '#143015', '#1b3e19', '#234f1d', '#2c6222', '#387829', '#4c9232', '#6cb040')
THATCH = hexs('#2a1c10', '#3e2a16', '#58401e', '#745628', '#907034', '#ac8a44')
ROPE = hx('#8a6a40')

def jtree(cv, x, by, r, seed):
    """A great canopy tree: a short buttressed trunk, a crown of lumps lit from the north-west, vines."""
    rng = np.random.default_rng(seed)
    x, by = int(x), int(by)
    th = int(r * 0.7) + 2
    cv.vl(x, by - th, by, WD[5]); cv.vl(x + 1, by - th, by, WD[2]); cv.px(x - 1, by, WD[4]); cv.px(x + 2, by, WD[2])
    for i in range(-1, int(r) + 2): cv.mul(x + i, by + 1, 0.55)
    cy0 = by - th - r * 0.55
    lobes = [(x + 0.5, cy0, r * 0.8)] + [(x + rng.uniform(-r * 0.7, r * 0.7), cy0 + rng.uniform(-r * 0.45, r * 0.3), r * rng.uniform(0.5, 0.75)) for _ in range(4)]
    x0, x1 = int(x - r * 1.6) - 1, int(x + r * 1.6) + 2
    y0, y1 = int(cy0 - r * 1.3) - 1, int(cy0 + r * 1.1) + 1
    inside = {}
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            best = None
            for (lx, ly, lr) in lobes:
                d = math.hypot(xx - lx, (yy - ly) * 1.15) / lr
                if d <= 1 and (best is None or d < best[0]): best = (d, lx, ly, lr)
            if best: inside[(xx, yy)] = best
    for (xx, yy), (d, lx, ly, lr) in inside.items():
        nx, ny = (xx - lx) / lr, (yy - ly) / lr
        t = 0.55 - (nx * 0.55 + ny * 0.75) * 0.45 - d * 0.12
        if (xx + 1, yy) not in inside or (xx, yy + 1) not in inside: t = 0.08
        elif (xx, yy - 1) not in inside: t += 0.12
        t += (hash2(xx, yy, seed % 97) - 0.5) * 0.14
        cv.px(xx, yy, shade_px(JG, t, xx, yy))
        if 0 <= yy < AH and 0 <= xx < AW: cv.solid[yy, xx] = True
    bottoms = [(xx, yy) for (xx, yy) in inside if (xx, yy + 1) not in inside]
    for (xx, yy) in bottoms:                                             # hanging vines and a few blooms
        if hash2(xx, yy, seed % 89) > 0.55:
            L = 2 + int(hash2(xx, 3, seed % 83) * 5)
            for j in range(1, L + 1): cv.px(xx, yy + j, JG[3] if j % 2 else JG[5])
            if hash2(xx, 5, seed % 79) > 0.8: cv.px(xx, yy + L + 1, hexs('#e05a8a', '#f0a040', '#d0e060')[int(hash2(xx, 6, 1) * 3)])

def palm(cv, x, by, h, seed):
    x, by = int(x), int(by)
    lean = 1 if seed % 2 else -1
    tx = x
    for j in range(h):
        tx = x + lean * int(j * j / (h * 3.0))
        cv.px(tx, by - j, WD[6] if j % 2 else WD[4])
    top = by - h
    for (dx, dy) in ((-1, 0), (1, 0), (-1, -1), (1, -1), (0, -1)):
        for k in range(1, 6):
            xx = tx + dx * k; yy = top + dy * (2 - k * 0.6 if dy else -k * 0.35 + k * k * 0.12) if dy else top + int(k * k * 0.15)
            cv.px(xx, yy, JG[8] if k < 3 else JG[6])
            cv.px(xx, yy + 1, JG[4])
    cv.px(tx, top, JG[9]); cv.px(tx, top + 1, hexs('#6a4a20')[0])

def stilt_hut(cv, x, by, hs, seed, lit=True):
    """A hut of reeds and thatch on a platform up in the trees, on stilts."""
    x, by = int(x), int(by)
    py = by - hs
    for sx in (x - 4, x + 4): cv.vl(sx, py, by, WD[4] if sx < x else WD[2])
    cv.px(x - 3, py + 3, WD[3]); cv.px(x + 3, py + 3, WD[3])
    cv.hl(x - 5, x + 5, py, WD[7]); cv.hl(x - 5, x + 5, py + 1, WD[2])
    for j in range(3):
        cv.hl(x - 3, x + 3, py - 1 - j, hexs('#6a4a2a')[0] if j % 2 else hexs('#7e5a34')[0]); cv.px(x + 3, py - 1 - j, hexs('#4a321c')[0])
    if lit:
        cv.vl(x, py - 2, py - 1, FI[5]); cv.glow(x, py - 2, 2.5, 2.5, FI[4], 0.25)
    for j in range(5):
        hw = 1 + j
        for i in range(-hw, hw + 1):
            cv.px(x + i, py - 8 + j, THATCH[5 - (j > 2) - (i > hw // 2) * 2] if j < 4 else THATCH[1])
    cv.px(x, py - 9, THATCH[3])
    for i in range(-5, 6): cv.mul(x + i, by + 1, 0.6)
    return (x - 5, py), (x + 5, py)

def rope_bridge(cv, p, q, sag=3):
    (x0, y0), (x1, y1) = p, q
    n = int(abs(x1 - x0)) + 1
    for i in range(n):
        t = i / max(1, n - 1)
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        cv.px(x, y, WD[6] if i % 2 else WD[3]); cv.px(x, y - 2, ROPE * 0.8)
        if i % 3 == 0: cv.px(x, y - 1, ROPE * 0.6)

def jungle(cv, land, rivm):
    cx, cy = REG['jungle'][0]
    rng = np.random.default_rng(171)
    inj = lambda x, y: ((x - cx) / 62.0) ** 2 + ((y - cy) / 44.0) ** 2 < 1
    ctop = lambda x: int(round(300 + 3 * math.sin((x - 60) / 14.0) + 2 * math.sin((x - 60) / 5.0)))
    FH = 12
    # the waterfall's column: where the river crosses the cliff
    xs = [xx for xx in range(60, 180) if rivm[ctop(xx) - 1, xx]]
    wx = int(round(np.mean(xs))) if xs else 140
    # the jungle floor: a deep wet green, a clearing for the village with a fire pit
    fl = np.zeros((AH, AW), bool)
    for yy in range(cy - 46, cy + 46):
        for xx in range(cx - 64, cx + 64):
            if inj(xx + (hash2(xx // 3, yy // 3, 3) - 0.5) * 8, yy) and land[yy, xx] and not rivm[yy, xx]: fl[yy, xx] = True
    cv.a[fl] = pick(JG[1:6], 0.4 + (fbm(172, 6, 2)[fl] - 0.5) * 0.6, d=DITH[fl])
    clr = M(); ell(clr, 96, 344, 16, 6); clb = clr.astype(bool) & fl
    cv.a[clb] = pick(hexs('#1a1610', '#241e14', '#2e2618', '#38301c'), 0.5 + (hash2(XX, YY, 7)[clb] - 0.5) * 0.5, d=DITH[clb])
    # the gorge below the falls: dark rock walls either side of the river
    for yy in range(ctop(wx) + FH, min(AH, cy + 40)):
        for xx in range(wx - 14, wx + 15):
            if rivm[yy, xx]:
                for k in (1, 2):
                    if not rivm[yy, xx - k] and fl[yy, xx - k]: cv.px(xx - k, yy, ROCK[5 - k])
                    if not rivm[yy, xx + k] and fl[yy, xx + k]: cv.px(xx + k, yy, ROCK[2 - k + 1])
    # what stands, in depth order: trees, palms, huts, the cliff, the falls
    items = []
    for yy in range(cy - 46, cy + 46, 5):
        for xx in range(cx - 64, cx + 64, 7):
            x = xx + rng.uniform(-2.5, 2.5) + (yy // 5 % 2) * 3; y = yy + rng.uniform(-1.5, 1.5)
            xi, yi = int(x), int(y)
            if not (0 <= yi < AH and 0 <= xi < AW) or not fl[yi, xi] or not inj(x, y): continue
            if abs(x - wx) < 7 and y > ctop(xi) - 6: continue                       # the falls and the gorge stay open
            if abs(y - ctop(xi)) < 3 or (ctop(xi) <= y < ctop(xi) + FH + 11): continue   # the cliff face stays seen
            if not inj(x + (hash2(xi // 4, yi // 4, 5) - 0.5) * 16, y + (hash2(xi // 4, yi // 4, 6) - 0.5) * 10): continue
            if ((x - 96) / 20.0) ** 2 + ((y - 344) / 9.0) ** 2 < 1: continue            # the clearing
            if rng.random() < 0.12: items.append((y, 'palm', (x, y, int(rng.integers(7, 11)), int(rng.integers(1e6)))))
            else: items.append((y, 'tree', (x, y, rng.uniform(4.0, 7.5), int(rng.integers(1e6)))))
    huts = [(78, 340, 9), (92, 332, 11), (112, 338, 10), (86, 356, 8), (106, 356, 9), (160, 336, 10), (168, 350, 8)]
    for (x, y, hs) in huts: items.append((y + 0.5, 'hut', (x, y, hs)))
    items.append((ctop(cx) + FH - 0.5, 'cliff', None))
    plat = {}
    for y, kind, a in sorted(items, key=lambda o: o[0]):
        if kind == 'tree':
            jtree(cv, a[0], a[1], a[2], a[3])
        elif kind == 'palm':
            palm(cv, a[0], a[1], a[2], a[3])
        elif kind == 'hut':
            plat[(a[0], a[1])] = stilt_hut(cv, a[0], a[1], a[2], a[0])
        elif kind == 'cliff':
            for xx in range(62, 178):
                top = ctop(xx)
                if not inj(xx, top + 4): continue
                if abs(xx - wx) <= 2: continue
                for j in range(FH):
                    t = 0.62 - 0.4 * j / FH + (0.15 if hash2(xx, 0, 9) > 0.7 else 0) - (0.2 if hash2(xx // 2, j // 3, 8) > 0.8 else 0)
                    cv.px(xx, top + j, shade_px(ROCK, t, xx, top + j))
                cv.px(xx, top - 1, JG[8]); cv.px(xx, top, JG[6])                           # the lip, grown over
                if hash2(xx, 1, 11) > 0.45:
                    L = 1 + int(hash2(xx, 2, 11) * 7)
                    for j in range(L): cv.px(xx, top + 1 + j, JG[4] if j % 2 else JG[6])
                cv.mul(xx, top + FH, 0.5); cv.mul(xx, top + FH + 1, 0.7)
            for (kx, kw) in ((80, 6), (100, 5), (166, 6)):                                # cave mouths with firelight
                kt = ctop(kx) + 3
                for j in range(FH - 3):
                    hw = kw // 2 if j > 1 else kw // 2 - 1
                    for i in range(-hw, hw + 1): cv.px(kx + i, kt + j, hexs('#050308')[0])
                cv.px(kx, kt + FH - 5, FI[5]); cv.px(kx - 1, kt + FH - 4, FI[3]); cv.px(kx + 1, kt + FH - 4, FI[4])
                cv.px(kx, kt + FH - 4, FI[6])
                cv.glow(kx, kt + FH - 5, 3, 3, FI[4], 0.4); cv.glow(kx, kt + FH - 3, 10, 6, FI[3], 0.12)
            for j in range(FH + 1):                                                        # the falls
                for i in (-2, -1, 0, 1, 2):
                    cv.px(wx + i, ctop(wx) - 1 + j, FOAM[2] if (j + i * 2 + 7) % 4 else FOAM[1])
            ty = ctop(wx) + FH
            for i in range(-4, 5):
                cv.px(wx + i, ty + 1, FOAM[1] if abs(i) > 1 else FOAM[2]); cv.px(wx + i, ty + 2, FOAM[0] if (i % 2) else FOAM[1])
            cv.glow(wx, ty, 6, 4, FOAM[2], 0.3); cv.glow(wx, ty - 4, 4, 9, FOAM[1], 0.12)
    for (a, b) in (((78, 340), (92, 332)), ((92, 332), (112, 338)), ((86, 356), (106, 356)), ((112, 338), (160, 336)), ((160, 336), (168, 350))):
        rope_bridge(cv, plat[a][1], plat[b][0], sag=3 if abs(a[0] - b[0]) < 20 else 6)
    # the fire pit, totems, folk
    fire(cv, 96, 345, 0.45, big=True)
    for tx in (84, 108):
        for j in range(6): cv.px(tx, 346 - j, hexs('#7a4a2a', '#a05a30', '#c08040')[j % 3]); cv.px(tx + 1, 346 - j, WD[2])
        cv.px(tx, 340, hexs('#e0c060')[0])
    for _ in range(9):
        a = rng.uniform(0, 6.28); r_ = rng.uniform(4, 10)
        x, y = 96 + r_ * math.cos(a), 345 + r_ * 0.4 * math.sin(a)
        cv.px(x, y - 1, hexs('#a86a4a', '#c88a5a', '#e0c060')[int(rng.integers(3))]); cv.px(x, y, WD[1])
    cv.glow(96, 344, 20, 9, FI[3], 0.1)
    # mist in the canopy and over the falls
    fogbank(cv.a, wx + 4, ctop(wx) + 4, 22, 10, 173, hx('#3a5a4a'), 0.45, lit=hx('#6a8a78'))
    fogbank(cv.a, 76, 318, 22, 7, 174, hx('#2e4a3c'), 0.35, lit=hx('#5a7a68'))

# ---- the secret lands, barely there ------------------------------------------------------------------
def secrets(cv):
    bx, by = SECRET['bones']                                # dragon bones in the desert
    for k in range(9):
        x = bx - 16 + k * 4
        for j in range(9 - abs(k - 4)):
            cv.px(x + (1 if j < 2 else 0), by - j, hexs('#a89a88')[0] if j < 8 - abs(k - 4) else hexs('#d0c4b0')[0])
    cv.hl(bx - 18, bx + 18, by + 1, hexs('#8a7c6c')[0])
    for i in range(7): cv.hl(bx + 19 + i, bx + 20 + i, by - 1 + (i > 3), hexs('#c0b4a0')[0])
    gx, gy = SECRET['garden']                               # the garden kingdom in flower
    rng = np.random.default_rng(141)
    for _ in range(320):
        x = gx + rng.normal(0, 20); y = gy + rng.normal(0, 11)
        cv.px(x, y, hexs('#e07aa0', '#f0d0e0', '#b07ae0', '#f0c060', '#ff9a80')[int(rng.integers(5))])
    tower(cv, gx - 2, gy, 5, 10, hexs('#5a5060', '#6a6070', '#7a7080', '#8a8090', '#9a90a0', '#b0a8b8', '#c8c0d0', '#e0d8e8', '#f0ecf4'), 'cone', capR=ROSE, seed=1)
    sx, sy = SECRET['spire']                                # the endless spire, a needle into the sky
    for j in range(70):
        w = 3 if j < 44 else (2 if j < 60 else 1)
        for i in range(w):
            cv.px(sx + i - w // 2, sy - j, ST[5 - i * 2] if j < 54 else ST[3])
    wx, wy = SECRET['war']                                  # the field of eternal war
    for _ in range(140):
        x = wx + rng.normal(0, 17); y = wy + rng.normal(0, 9)
        cv.vl(x, y - 2, y, ST[4]); cv.px(x, y - 3, ST[7])
    for _ in range(16):
        x = wx + rng.normal(0, 14); y = wy + rng.normal(0, 8)
        cv.px(x, y, ROSE[5]); cv.glow(x, y, 2, 2, ROSE[4], 0.12)

# ------------------------------------------------------------------------------------------------
# the map
# ------------------------------------------------------------------------------------------------
def opened(m, k=3):
    ker = np.ones((k, k), np.uint8)
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, ker).astype(bool)

def build():
    cv = Canvas(); art = cv.a
    land, lakes, void = build_land()
    sea = ~land & ~lakes & ~void
    water = sea | lakes
    Es = ridge_fields()
    E = np.max(Es, 0)
    Esnow = np.max([e for e, r in zip(Es, RIDGES) if r[3] > 0], 0)

    # --- uplands: the ground rises in terraces around the ranges and under the high places ----------
    T = E * 0.85 + (fbm(41, 70, 4) - 0.5) * 0.3
    for (x, y, rx, ry, hgt) in PLATEAUS:
        T = np.maximum(T, hgt * np.clip(ellipse_field(x, y, rx, ry) * 2.5 + (fbm(43 + x, 20, 3) - 0.5) * 0.8, 0, 1))
    T = cv2.GaussianBlur(T.astype(F32), (0, 0), 1.5) + (noise(44, 5) - 0.5) * 0.05
    l1 = opened(land & (T > 0.3), 3); l2 = opened(l1 & (T > 0.62), 3)
    lvl = l1.astype(np.int32) + l2
    gx_ = cv2.Sobel(cv2.GaussianBlur(T, (0, 0), 3), cv2.CV_32F, 1, 0, ksize=3)
    gy_ = cv2.Sobel(cv2.GaussianBlur(T, (0, 0), 3), cv2.CV_32F, 0, 1, ksize=3)
    shade = np.clip(0.5 - (gx_ * 0.8 + gy_ * 0.6) * 3.0, 0, 1)

    # --- sea ---------------------------------------------------------------------------------------------
    dsea = cv2.distanceTransform(sea.astype(np.uint8), cv2.DIST_L2, 5)
    ts = 0.52 - np.clip(dsea / 30.0, 0, 1) ** 0.6 * 0.42 + (fbm(22, 40, 3) - 0.5) * 0.14
    sc = pick(SEA, ts)
    warmw = np.exp(-((XX + 60) / 300.0) ** 2 - ((YY - 400) / 260) ** 2)
    sc = sc + (hx('#c8604a') - sc) * (warmw * 0.16)[..., None]
    art[:] = sc
    SH = hexs('#132838', '#183242', '#1e3c4c', '#264854')
    for dd, i_, th in ((6, 0, 0.55), (3.5, 1, 0.3), (1.8, 2, 0.0)):
        b = sea & (dsea <= dd) & (DITH >= th)
        art[b] = art[b] * 0.3 + SH[i_] * 0.7
    # waves: little crests on a loose grid
    rng = np.random.default_rng(24)
    for gy in range(HZN + 6, AH, 7):
        for gx in range(0, AW, 13):
            x = gx + int(rng.integers(0, 10)) + (gy // 7 % 2) * 6; y = gy + int(rng.integers(0, 4))
            if not (2 <= x < AW - 3 and y < AH - 1) or not sea[y, x] or dsea[y, x] < 9 or rng.random() < 0.3: continue
            c = SEA[8] if dsea[y, x] < 30 else SEA[7]
            art[y, x] = c; art[y, x + 1] = c; art[y - 1, x + 2] = c * 0.9 + 6; art[y, x + 3] = c * 0.8
    # the northern horizon: sky with stars above a pale seam
    sky = YY < HZN
    art[sky] = pick(SKY, (YY / HZN)[sky] ** 1.6 * 0.95, d=DITH[sky])
    art[HZN] = art[HZN] * 0.4 + hx('#5a4a78') * 0.6
    art[HZN + 1] = art[HZN + 1] * 0.7 + hx('#3a3460') * 0.3
    for _ in range(360):
        x = int(rng.integers(0, AW)); y = int(rng.integers(0, HZN - 2))
        art[y, x] = hexs('#5a5a8a', '#8a86b0', '#d8d0ec')[int(rng.integers(3))] * rng.uniform(0.5, 1)

    # --- lakes -----------------------------------------------------------------------------------------
    dl = cv2.distanceTransform(lakes.astype(np.uint8), cv2.DIST_L2, 5)
    tl = 0.5 - np.clip(dl / 14, 0, 1) * 0.36 + (fbm(26, 12, 3) - 0.5) * 0.1
    art[lakes] = pick(LAKE, tl)[lakes]
    b = lakes & (dl <= 2.0) & (DITH > 0.3); art[b] = art[b] * 0.4 + LAKE[8] * 0.6
    frozen = lakes & (YY < 200)
    art[frozen] = pick(ICE, 0.4 + (noise(27, 5)[frozen] - 0.5) * 0.3 - dl[frozen] * 0.02, d=DITH[frozen])
    cr = frozen & (np.abs(np.sin(XX * 0.7 + YY * 1.3)) < 0.08)
    art[cr] = ICE[5]

    # --- the ground ----------------------------------------------------------------------------------------
    W = biome_weights(Esnow, E)
    names, win = dither_choose(W, k=9.0, seed=29)
    bio = lambda n: win == names.index(n)
    patch = fbm(28, 16, 3)
    bands = np.floor(patch * 4 + DITH * 0.9) / 4.0
    tuft = hash2(XX, YY, 31) > 0.955
    tg = 0.39 + (bands - 0.5) * 0.2 + lvl * 0.07 + (shade - 0.5) * 0.3 + tuft * 0.12 - np.roll(tuft, 1, 0) * 0.08
    # forest floors are darker (the canopy's shade)
    forest_floor = np.zeros((AH, AW), bool)
    fmasks = []
    for fi, ((fx, fy), (frx, fry), kind, dens) in enumerate(FORESTS):
        fm = ellipse_field(fx, fy, frx, fry) + (fbm(500 + fi, 14, 3) - 0.5) * 0.9 > 0
        fmasks.append(fm); forest_floor |= fm
    tg = tg - forest_floor * 0.14
    g = np.zeros_like(art)
    for i, k in enumerate(names):
        sel = land & (win == i)
        if sel.any(): g[sel] = pick(GROUND[k], tg + GOFF.get(k, 0))[sel]
    art[land] = g[land]
    # the steppe's long grass: short vertical strokes
    stg = land & bio('steppe') & (hash2(XX, YY // 2, 37) > 0.9)
    art[stg] = STEP[6]; s2 = np.roll(stg, 1, 0) & land; art[s2] = art[s2] * 0.8
    # ember specks on the ash
    em = land & bio('ash') & (hash2(XX, YY, 38) > 0.985); art[em] = FI[2]
    # snow sparkle
    sp = land & bio('snow') & (hash2(XX, YY, 39) > 0.985); art[sp] = SNOW[9]

    # --- terrace cliffs: the south-facing drops are rock faces, the edges catch the light ---------------
    face = np.zeros((AH, AW), np.int32)
    for k in (1, 2, 3):
        up = np.roll(lvl, k, 0)
        newf = (up > lvl) & land & (face == 0)
        face[newf] = k
    fcol = np.zeros_like(art)
    striation = (hash2(XX // 1, 0, 45) > 0.6)
    for i, k in enumerate(names):
        sel = (face > 0) & (win == i)
        if not sel.any(): continue
        R = FACE.get(k, FACE_DEF)
        t = 0.95 - face * 0.28 - striation * 0.2
        fcol[sel] = pick(R, t)[sel]
    art[face > 0] = fcol[face > 0]
    below = (np.roll(face, 1, 0) == 3) & (face == 0) & land
    art[below] *= 0.65
    rim = land & (np.roll(face, -1, 0) == 1) & (face == 0)
    art[rim] = np.minimum(art[rim] * 1.35 + 12, 255)
    hi = lvl > 0
    for dx, k in ((1, 1.3), (-1, 0.6)):
        e_ = land & (lvl > np.roll(lvl, dx, 1)) & (face == 0)
        art[e_] = np.minimum(art[e_] * k + (8 if k > 1 else 0), 255)

    # --- coasts in 3/4: a bank drops to the water on south shores; foam everywhere -----------------------
    south_edge = land & np.roll(water, -1, 0)
    BANK = hexs('#0c0b12', '#16141c', '#221e26', '#2e2830', '#3c343a')
    for k, c in ((1, BANK[3]), (2, BANK[1])):
        f = np.roll(south_edge, k, 0) & water
        art[f] = c
        if k == 1: art[f & (hash2(XX, 0, 46) > 0.6)] = BANK[4]
    snowbank = np.roll(south_edge & bio('snow'), 1, 0) & water
    art[snowbank] = SNOW[3]
    foam1 = np.roll(south_edge, 3, 0) & water & (noise(47, 6) > 0.3)
    art[foam1] = art[foam1] * 0.3 + FOAM[1] * 0.7
    north_edge = land & np.roll(water, 1, 0)
    ne_ = north_edge & ~bio('snow') & (DITH > 0.25); art[ne_] = np.minimum(art[ne_] * 1.2 + 6, 255)
    adj = sea & (dsea < 1.5) & ~(np.roll(south_edge, 1, 0) | np.roll(south_edge, 2, 0)) & (noise(48, 5) > 0.5)
    adj |= lakes & (dl < 1.5) & ~(np.roll(south_edge, 1, 0) | np.roll(south_edge, 2, 0)) & (noise(48, 5) > 0.35)
    art[adj] = art[adj] * 0.35 + FOAM[1] * 0.65
    surf = sea & (np.abs(dsea - 6) < 0.6) & (noise(23, 6) > 0.6)
    art[surf] = art[surf] * 0.5 + FOAM[0] * 0.5

    # --- the void at the end of the world -----------------------------------------------------------------
    dv = cv2.distanceTransform((~void).astype(np.uint8), cv2.DIST_L2, 5)
    vk = np.clip(dv / 40.0, 0, 1)
    vcol = pick(hexs('#010103', '#030208', '#06040c', '#0a0612', '#100a1a', '#170e24', '#20122e'), 0.62 - vk * 0.62 + (fbm(33, 26, 3) - 0.5) * 0.3)
    art[void] = vcol[void]
    neb = void & (fbm(34, 30, 4) > 0.62) & (DITH < (fbm(34, 30, 4) - 0.62) * 4)
    art[neb] = art[neb] * 0.5 + VIO[2] * 0.5
    for _ in range(700):
        x = int(rng.integers(EDGE - 40, AW)); y = int(rng.integers(0, AH))
        if void[y, x] and dv[y, x] > 2:
            art[y, x] = hexs('#6a5a9a', '#9a8ac8', '#e0d8ff')[int(rng.integers(3))] * rng.uniform(0.4, 1)
    lip = void & np.roll(~void, 1, 1)
    art[lip] = ROCK[3]; l2_ = np.roll(lip, 1, 1) & void; art[l2_] = ROCK[1]
    lrim = land & np.roll(void, -1, 1)
    art[lrim] = VIO[3]
    wrim = water & np.roll(void, -1, 1)
    art[wrim] = FOAM[2]
    for (yy, xx) in zip(*np.nonzero(wrim)):
        if yy % 3 == 0: glow(cv.G, xx + 2, yy, 3, 3, FOAM[1], 0.08)
    for (yy, xx) in zip(*np.nonzero(lrim)):
        if yy % 6 == 0: glow(cv.G, xx + 1, yy, 2, 4, VIO[3], 0.05)

    # --- rivers, with falls where they cross a terrace ------------------------------------------------------
    rivm = np.zeros((AH, AW), bool)
    for ri, pts in enumerate(RIVERS):
        c = catmull(pts, 0.5); n = len(c)
        m = M()
        for i in range(n - 1):
            w = 1 + int(2.6 * i / n)
            line(m, c[i][0], c[i][1], c[i + 1][0], c[i + 1][1], w)
        mb = m.astype(bool) & ~sea & ~void
        mb &= ~lakes
        sb = np.roll(mb, -1, 0) & ~mb & land            # the south bank sits in shadow
        art[sb] = art[sb] * 0.55
        nb = np.roll(mb, 1, 0) & ~mb & land
        art[nb] = np.minimum(art[nb] * 1.25 + 6, 255)
        art[mb] = pick(LAKE, 0.62 + (noise(34 + ri, 5)[mb] - 0.5) * 0.25, d=DITH[mb])
        shm = mb & (hash2(XX // 2, YY, 35 + ri) > 0.93); art[shm] = LAKE[10]
        falls = mb & (face > 0)
        art[falls] = np.where((hash2(XX, YY // 1, 36)[falls] > 0.4)[:, None], FOAM[2], FOAM[1])
        frz = mb & bio('snow')
        art[frz] = pick(ICE, 0.45 + (DITH[frz] - 0.5) * 0.4, d=DITH[frz])
        rivm |= mb
    allwater = water | rivm

    # --- roads ------------------------------------------------------------------------------------------------
    stops = [REG[k][1] for k in ORDER]
    legs_png = []
    roadm = np.zeros((AH, AW), bool); lanes = np.zeros((AH, AW), bool)
    for i in range(len(ORDER) - 1):
        seq = [stops[i]] + [(b[1], b[2]) if isinstance(b[0], str) else b for b in LEGS[i]] + [stops[i + 1]]
        c = catmull(seq, 0.5)
        legs_png.append([[round(float(p[0]) * PX + 1, 1), round(float(p[1]) * PX + 1, 1)] for p in c[::6]]
                        + [[stops[i + 1][0] * PX + 1, stops[i + 1][1] * PX + 1]])
        for j in range(len(c) - 1):
            x, y = int(round(c[j][0])), int(round(c[j][1]))
            if 0 <= x < AW and 0 <= y < AH and water[y, x]:
                if j % 4 < 2: lanes[y, x] = True
            else:
                m = M(); line(m, c[j][0], c[j][1], c[j + 1][0], c[j + 1][1], 1)
                roadm |= m.astype(bool)
    branch_png = {}
    for bid, (frm, pts) in BRANCHES.items():
        c = catmull(pts, 0.5)
        branch_png[bid] = [[round(float(p[0]) * PX + 1, 1), round(float(p[1]) * PX + 1, 1)] for p in c[::6]] + [[pts[-1][0] * PX + 1, pts[-1][1] * PX + 1]]
        for j in range(len(c) - 1):
            m = M(); line(m, c[j][0], c[j][1], c[j + 1][0], c[j + 1][1], 1); roadm |= m.astype(bool)
    road2 = (roadm | np.roll(roadm, 1, 1)) & ~water
    edge_r = cv2.dilate(road2.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~road2 & land & ~allwater
    art[edge_r] = art[edge_r] * 0.7
    onland = road2 & ~rivm
    RD = hexs('#2a2226', '#3a2e2e', '#4a3a36', '#5a4840', '#6a5648', '#7a6450')
    art[onland] = pick(RD, 0.5 + (hash2(XX, YY, 36)[onland] - 0.5) * 0.35 + (face[onland] > 0) * -0.15, d=DITH[onland])
    snowy = onland & bio('snow')
    art[snowy] = pick(hexs('#3a3c58', '#4a4c68', '#5a5c78', '#6a6c88'), 0.55 + (DITH[snowy] - 0.5) * 0.5, d=DITH[snowy])
    br = cv2.dilate((road2 & rivm).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (rivm | road2)
    art[br] = WD[6]; art[br & (XX % 2 == 0)] = WD[5]
    brs = np.roll(br, -1, 0) & ~br; art[brs] = WD[1]
    art[lanes] = art[lanes] * 0.35 + FOAM[1] * 0.65
    for pts in SIDEROADS:
        m, _c = curve_mask(pts, 1)
        m &= land & ~allwater & ~road2 & (DITH > 0.15)
        art[m] = art[m] * 0.45 + RD[3] * 0.55
        roadm |= m

    # --- fields around the frontier and the lowland villages --------------------------------------------
    farm = land & ~allwater & ~road2 & ~edge_r & (lvl == 0) & (face == 0)
    for (x, y, nx, ny, cw, ch, sd) in ((50, 486, 5, 3, 9, 5, 1), (148, 486, 3, 3, 8, 5, 2), (56, 416, 3, 2, 9, 5, 3),
                                       (246, 446, 3, 2, 8, 5, 4), (330, 388, 3, 2, 8, 4, 5), (640, 470, 3, 2, 8, 4, 6),
                                       (876, 362, 3, 3, 8, 4, 7), (180, 410, 2, 2, 8, 4, 8), (420, 486, 3, 2, 8, 4, 9),
                                       (750, 448, 3, 2, 7, 4, 10), (908, 410, 3, 2, 8, 4, 11)):
        fields(cv, x, y, nx, ny, cw, ch, sd, gm=farm)

    # --- standing things, in depth order -------------------------------------------------------------------
    objs = []
    clear = np.zeros((AH, AW), bool)
    for k, ((x, y), _s, (rx, ry)) in REG.items():
        clear |= ((XX - x) / rx) ** 2 + ((YY - y - 4) / ry) ** 2 < 1
    for k, (x, y) in SECRET.items():
        clear |= ((XX - x) / 26) ** 2 + ((YY - y) / 16) ** 2 < 1
    roadclear = cv2.dilate(road2.astype(np.uint8), np.ones((5, 7), np.uint8)).astype(bool)
    rivclear = cv2.dilate(rivm.astype(np.uint8), np.ones((3, 5), np.uint8)).astype(bool)
    blocked = clear | roadclear | rivclear | allwater | void
    clus = fbm(210, 22, 3); clus2 = noise(211, 30)
    for ri, (pts, w, h, snow) in enumerate(RIDGES):
        Er = Es[ri]
        rr = np.random.default_rng(200 + ri)
        for y in range(HZN + 10, AH - 4, 4):
            for x in range(0, AW, 6):
                jx = x + rr.uniform(-2.5, 2.5); jy = y + rr.uniform(-1.5, 1.5)
                xi, yi = int(jx), int(jy)
                if not (0 <= xi < AW and 0 <= yi < AH): continue
                e = Er[yi, xi]
                if e < 0.36 or rr.random() < 0.15: continue
                if not land[yi, xi] or clear[max(0, yi - 3):yi + 3, max(0, xi - 4):xi + 5].any() or roadclear[yi, xi] or rivclear[yi, xi]: continue
                cl = clus[yi, xi]
                if cl < 0.3 and rr.random() < 0.5: continue
                pw = (2.5 + 10.0 * e * h * (0.55 + 0.8 * cl)) * rr.uniform(0.75, 1.15)
                ph = pw * rr.uniform(1.1, 1.7)
                sn = snow * (0.15 + 0.55 * e * cl) if pw > 6 else 0.0
                dm = (0.82 if jx > 1000 else 1.0) * (0.86 + 0.2 * clus2[yi, xi])
                objs.append((jy, 'mtn', (jx, jy, ph, pw, sn, 1000 * ri + xi * 7 + yi, dm)))
    rr = np.random.default_rng(300)
    for _ in range(700):
        x = rr.uniform(40, EDGE - 20); y = rr.uniform(70, 600)
        xi, yi = int(x), int(y)
        if not land[yi, xi] or blocked[yi, xi] or forest_floor[yi, xi] or face[yi, xi]: continue
        if not (0.12 < E[yi, xi] < 0.38 or (lvl[yi, xi] > 0 and rr.random() < 0.25)): continue
        objs.append((y, 'hill', (x, y)))
    taken = np.zeros((AH, AW), bool)
    for fi, ((fx, fy), (frx, fry), kind, dens) in enumerate(FORESTS):
        rr = np.random.default_rng(400 + fi)
        fm = fmasks[fi]
        for y in range(int(fy - fry - 4), int(fy + fry + 5), 3):
            for x in range(int(fx - frx - 4), int(fx + frx + 5), 4):
                jx = x + rr.uniform(-1.5, 1.5) + (y // 3 % 2) * 2; jy = y + rr.uniform(-1, 1)
                xi, yi = int(jx), int(jy)
                if not (2 <= xi < AW - 2 and 8 <= yi < AH - 2) or not fm[yi, xi]: continue
                if rr.random() > dens * 1.5: continue
                if not land[yi, xi] or blocked[yi, xi] or taken[yi, xi] or E[yi, xi] > 0.42 or face[yi, xi]: continue
                taken[yi - 1:yi + 1, xi - 1:xi + 2] = True
                objs.append((jy, 'tree', (jx, jy, kind, int(rr.integers(1 << 20)))))
    rr = np.random.default_rng(450)
    for _ in range(1400):
        x = rr.uniform(40, EDGE); y = rr.uniform(60, 600)
        xi, yi = int(x), int(y)
        if not land[yi, xi] or blocked[yi, xi] or taken[yi, xi] or E[yi, xi] > 0.4 or face[yi, xi]: continue
        b = names[win[yi, xi]]
        if b not in ('grass', 'meadow', 'snow', 'moon') or rr.random() < 0.5: continue
        kind = 'snowpine' if b == 'snow' else ('round' if rr.random() < 0.6 else 'pine')
        taken[max(0, yi - 2):yi + 2, max(0, xi - 2):xi + 3] = True
        objs.append((y, 'tree', (x, y, kind, int(rr.integers(1 << 20)))))
    for (x, y, n, sd, rf, sn) in ((176, 436, 4, 1, RT, False), (270, 414, 3, 2, RF, False), (344, 372, 4, 3, RT, False),
                                  (432, 352, 3, 4, RT, False), (520, 456, 3, 5, RF, False), (630, 300, 3, 6, RF, True),
                                  (670, 330, 4, 7, RT, False), (752, 420, 4, 8, RT, False), (880, 452, 4, 9, RF, False),
                                  (934, 410, 3, 10, RT, False), (1004, 270, 3, 11, RF, False), (66, 392, 3, 12, RT, False),
                                  (220, 520, 4, 13, RT, False), (444, 556, 4, 14, RF, False), (236, 276, 3, 15, RF, False),
                                  (860, 416, 3, 16, RT, False), (120, 520, 3, 17, RT, False), (560, 420, 3, 18, RF, False),
                                  (300, 388, 3, 19, RT, False), (500, 470, 3, 20, RT, False), (604, 392, 3, 21, RF, False),
                                  (950, 380, 4, 22, RF, False), (110, 448, 2, 23, RT, False),
                                  (690, 560, 0, 25, RT, False), (330, 560, 3, 26, RT, False), (812, 470, 3, 27, RT, False)):
        objs.append((y, 'village', (x, y, n, sd, rf, sn)))
    for (x, y, kind, sd) in ((148, 398, 'tower', 1), (290, 414, 'ruin', 2), (446, 300, 'tower', 3), (560, 400, 'ruin', 4),
                             (720, 382, 'tower', 5), (852, 342, 'ruin', 6), (990, 414, 'tower', 7), (250, 474, 'mill', 8),
                             (60, 506, 'mill', 9), (664, 470, 'mill', 10), (902, 264, 'tower', 11), (520, 274, 'ruin', 12),
                             (76, 270, 'ruin', 13), (776, 470, 'tower', 14), (392, 476, 'ruin', 15), (180, 500, 'mill', 16)):
        if not land[y, x]: continue
        objs.append((y, kind, (x, y, sd)))
    for (c, rx, ry) in ISLES[1:]:
        if c[0] > 820 and c[1] > 540: continue
        objs.append((c[1], 'tree' if c[0] % 2 else 'rock', (c[0], c[1], 'dark', c[0] * 31 + c[1])))
    for k in ORDER + ['jungle']:
        objs.append((REG[k][0][1] + 6, 'landmark', k))
    objs.append((SECRET['bones'][1], 'secrets', None))

    landmark_fn = {'frontier': lambda: frontier(cv), 'courtyard': lambda: courtyard(cv), 'ruins': lambda: ruins(cv, lakes),
                   'archive': lambda: archive(cv), 'emberfall': lambda: emberfall(cv), 'marsh': lambda: marsh(cv, land),
                   'abbey': lambda: abbey(cv), 'vesper': lambda: vesper(cv, land, sea), 'steppe': lambda: steppe(cv),
                   'blackcrown': lambda: blackcrown(cv), 'isles': lambda: isles(cv, land), 'throne': lambda: throne(cv),
                   'worldsend': lambda: worldsend(cv), 'jungle': lambda: jungle(cv, land, rivm)}
    HILL = {'snow': SNOW[1:8], 'steppe': STEP[1:8], 'ash': ASH[1:8], 'blight': BLIGHT[1:7], 'rock': ROCK[1:8],
            'meadow': hexs('#141a17', '#1a221b', '#212a1f', '#283223', '#303a27', '#39432b'),
            'moon': hexs('#120f19', '#18141f', '#1e1925', '#251e2c', '#2c2433', '#342a3a')}
    hillR = hexs('#0e1416', '#121a1b', '#172020', '#1c2725', '#222e2a', '#29362f', '#313e35')
    for y, kind, a in sorted(objs, key=lambda o: (o[0], o[1])):
        if kind == 'mtn':
            x, y, ph, pw, snow, sd, dim = a
            mountain(cv, x, int(y), ph, pw, snow, sd, dim=dim)
        elif kind == 'hill':
            x, y = a
            b = names[win[int(y), int(x)]]
            hillock(cv, int(x), int(y), int(4 + hash2(x, y, 1) * 5), int(3 + hash2(x, y, 2) * 3), HILL.get(b, hillR), 0)
        elif kind == 'tree':
            x, y, tk, sd = a
            st = STAMPS[tk][sd % len(STAMPS[tk])]
            draw_stamp(cv, st, x, int(y), TREEPAL[tk], tone=(sd >> 3) % 3 - 1)
        elif kind == 'village':
            x, y, n, sd, rf, sn = a
            village(cv, x, y, n, sd, rf, sn)
        elif kind == 'tower':
            x, y, sd = a
            tower(cv, int(x) - 2, int(y), 5, 12, ST, 'cone', capR=RF, lit=1, seed=sd, round_=True)
            cv.mul(x + 3, y + 1, 0.6)
        elif kind == 'ruin':
            x, y, sd = a
            for i in range(-7, 8):
                hh = int(abs(math.sin(i * 0.9 + sd)) * 5) + (1 if abs(i) > 5 else 0)
                if hash2(i, sd, 3) < 0.25: continue
                cv.vl(x + i, y - hh, y, ST[5] if i < 0 else ST[3]); cv.px(x + i, y - hh, ST[7])
            cv.px(x - 8, y, ST[4]); cv.px(x + 9, y + 1, ST[4])
        elif kind == 'mill':
            x, y, sd = a
            tower(cv, int(x) - 1, int(y), 4, 7, PL, 'cone', capR=RT, lit=1, seed=sd, round_=True)
            for k in range(-4, 5):
                cv.px(x + 1 + k, y - 6 + k, WD[6]); cv.px(x + 1 + k, y - 6 - k, WD[6])
        elif kind == 'rock':
            x, y = a[0], a[1]
            hillock(cv, x, y, 3, 3, ROCK[2:8], 0)
        elif kind == 'landmark':
            landmark_fn[a]()
        elif kind == 'secrets':
            secrets(cv)

    # --- haze, fog, the night grade ---------------------------------------------------------------------
    wcol = np.clip(1 - XX / 700.0, 0, 1) ** 1.5
    ecol = np.clip((XX - 700) / 380.0, 0, 1)
    art[:] = art * (1 - 0.18 * ecol)[..., None] + hx('#1a1030')[None, None, :] * (0.12 * ecol)[..., None]
    art[:] = art + hx('#3a2018')[None, None, :] * (0.22 * wcol * np.clip((YY - 200) / 400, 0, 1))[..., None]
    mistpatch(art, 318, 490, 66, 26, hx('#2a5a5a'), 0.2, 601)
    mistpatch(art, 560, 506, 76, 36, hx('#2c4a4a'), 0.24, 602)
    mistpatch(art, 914, 572, 90, 24, hx('#2a3048'), 0.2, 608)
    mistpatch(art, 846, 204, 44, 20, hx('#120c1e'), 0.3, 604)
    mistpatch(art, 1050, 240, 46, 220, hx('#20143a'), 0.22, 605)
    mistpatch(art, 494, 360, 80, 44, hx('#3a1a1a'), 0.15, 606)
    for k, (x, y) in SECRET.items():
        fc = hx('#2e2e48') if k != 'war' else hx('#33242f')
        if k == 'spire':
            fogbank(art, x, y - 8, 24, 30, 611, fc, 0.86, lit=hx('#5a5a80'), s=10)
        else:
            fogbank(art, x, y - 2, 42, 26, 610 + len(k), fc, 0.82, lit=hx('#56567a') if k != 'war' else hx('#5a3a4a'), s=11)
    fogbank(art, 860, 592, 44, 16, 630, hx('#262a40'), 0.75, lit=hx('#4a5070'))
    fogbank(art, 1000, 584, 40, 18, 631, hx('#262a40'), 0.75, lit=hx('#4a5070'))
    fogbank(art, 962, 538, 22, 8, 632, hx('#262a40'), 0.6, lit=hx('#4a5070'))
    fogbank(art, 690, 92, 40, 12, 633, hx('#2a2c46'), 0.55, lit=hx('#50547a'))
    fogbank(art, 900, 106, 36, 10, 634, hx('#2a2c46'), 0.5, lit=hx('#50547a'))
    mistpatch(art, 550, HZN + 8, 700, 16, hx('#2a2a48'), 0.36, 620)

    # --- the moon above the Moon-Throne, in the northern sky ---------------------------------------------
    mx, my, mr = REG['throne'][0][0], 17, 13
    mm = ((XX - mx) ** 2 + (YY - my) ** 2) <= mr * mr
    sh = np.clip(((XX - mx) * -0.55 + (YY - my) * -0.45) / mr * 0.5 + 0.5, 0, 1)
    art[mm] = pick(ROSE[2:], 0.3 + sh[mm] * 0.6 + (noise(640, 4)[mm] - 0.5) * 0.25, d=DITH[mm])
    art[mm & ~np.roll(mm, 1, 1)] = ROSE[7]
    glow(cv.G, mx, my, 14, 14, ROSE[5], 0.25); glow(cv.G, mx, my, 50, 30, ROSE[3], 0.12)
    for y in range(HZN + 2, HZN + 26, 2):
        L = 3 + (y - HZN) // 4
        x0 = mx - L // 2 + int(hash2(y, 1, 641) * 4) - 2
        if sea[y, x0]: art[y, x0:x0 + L] = art[y, x0:x0 + L] * 0.45 + ROSE[5] * 0.55

    # --- scale up, add the light, frame -------------------------------------------------------------------
    big = np.kron(art, np.ones((PX, PX, 1), F32))
    big += cv2.resize(cv.G, (AW * PX, AH * PX), interpolation=cv2.INTER_LINEAR)
    H, Wd = big.shape[:2]
    yy = np.arange(H, dtype=F32)[:, None] / H; xx = np.arange(Wd, dtype=F32)[None, :] / Wd
    vig = 1 - 0.26 * np.clip((np.hypot((xx - 0.5) * 1.4, (yy - 0.5) * 1.6) - 0.45) / 0.5, 0, 1) ** 1.5
    big *= vig[..., None]
    out = np.clip(big, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(OUT_PNG, optimize=True)

    road_all = []
    for lp in legs_png: road_all.extend(lp if not road_all else lp[1:])
    data = {
        'size': [AW * PX, AH * PX], 'artPixel': PX,
        'note': 'Pixel coordinates in kingdom.png. center = the landmark, stop = where the road reaches it.',
        'regions': [{'id': k, 'center': [REG[k][0][0] * PX + 1, REG[k][0][1] * PX + 1],
                     'stop': [REG[k][1][0] * PX + 1, REG[k][1][1] * PX + 1]} for k in ORDER]
                   + [{'id': 'jungle', 'optional': True, 'center': [REG['jungle'][0][0] * PX + 1, REG['jungle'][0][1] * PX + 1],
                       'stop': [REG['jungle'][1][0] * PX + 1, REG['jungle'][1][1] * PX + 1]}],
        'branches': [{'id': bid, 'from': frm, 'points': branch_png[bid]} for bid, (frm, _p) in BRANCHES.items()],
        'road': road_all,
        'legs': [{'from': ORDER[i], 'to': ORDER[i + 1], 'sea': any(isinstance(b[0], str) for b in LEGS[i]),
                  'points': legs_png[i]} for i in range(len(ORDER) - 1)],
        'secrets': [{'id': k, 'center': [x * PX + 1, y * PX + 1]} for k, (x, y) in SECRET.items()],
    }
    with open(OUT_JSON, 'w') as f: json.dump(data, f, indent=1)
    print('kingdom written', out.shape[1], 'x', out.shape[0], os.path.getsize(OUT_PNG) // 1024, 'KB')

if __name__ == '__main__':
    build()
