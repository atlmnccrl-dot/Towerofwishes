"""Pack the bought pixel-art effect and icon packs into the game's own formats.

Reads the extracted packs (a folder of the seller's pack folders; give it on the command line) and
writes only what the game uses, recoloured into the game's palette:

  assets/fx/<key>.png, <key>_glow.png   effect strips (one row, frames left to right) + additive glow,
                                         entries merged into assets/fx/fx.json  {w, h, frames, fps, loop,
                                         scale, el}  (el: the element the effect belongs to)
  assets/icons/skills.png + skills.json  the skill icons, 32x32, one row per icon, one column per colour
  assets/ui/hints.png                    the mission hint symbols, one 32x32 square per tag in Hints.TAGS order

Every frame is pixelized to the game's grid (art pixels drawn at 3 screen pixels): resampled to the
size its effect needs, its alpha made hard (ordered dither where it fades) and its colours remapped
onto one of the game's ramps (tools/bake_fx.py), by brightness and by distance from the edge, so the
core is hot and the rim dark. Nothing in the packs is copied as it is; the raw packs stay out of the
repository (their licence allows them in the game, not redistributed on their own).

Run:  python3 -I tools/pack_vfx.py [path/to/packs]
"""
import json, os, re, sys, glob
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FX = os.path.join(ROOT, 'assets', 'fx')
ICONS = os.path.join(ROOT, 'assets', 'icons')
HINTS = os.path.join(ROOT, 'assets', 'ui', 'hints.png')
DEFAULT_PACKS = '/tmp/claude-0/-home-user/b864627f-e1c7-567b-a690-27bb820137e6/scratchpad/packs'
PACKS = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PACKS


def hexs(*cs):
    return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], np.float32)


# the game's ramps, hottest first (the same as tools/bake_fx.py)
RAMP = {
    'gold':    hexs('#ffffff', '#fff6d0', '#ffe08a', '#ffc04a', '#f08a2a', '#c34a2a', '#6e1f3a'),
    'crimson': hexs('#ffffff', '#ffd0e4', '#ff7fb8', '#e8357a', '#c32f63', '#96154b', '#4a0f33'),
    'cyan':    hexs('#ffffff', '#d8fbff', '#8ff0ff', '#3fd2f2', '#359ae2', '#3e4c89', '#1e1930'),
    'violet':  hexs('#ffffff', '#efe0ff', '#c9a6ff', '#9a6cf0', '#6a46c8', '#453d6e', '#1e1930'),
    'silver':  hexs('#ffffff', '#f4f0ff', '#d6cff0', '#b3a6dc', '#c32f63', '#96154b', '#3a1030'),
    'smoke':   hexs('#a89cc0', '#867aa6', '#675c88', '#4c4370', '#372f58', '#251f40', '#16142a'),
    'ember':   hexs('#ffffff', '#ffe9a8', '#ffb347', '#ff6a3a', '#c32f63', '#7a1c4a', '#3a1030'),
}
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16.0


def num(p):
    m = re.findall(r'(\d+)\.png$', p)
    return int(m[0]) if m else 0


def frames_of(rel):
    d = os.path.join(PACKS, rel)
    fs = sorted(glob.glob(os.path.join(d, '*.png')), key=num)
    if not fs:
        raise SystemExit('no frames in ' + d)
    return [np.array(Image.open(f).convert('RGBA')).astype(np.float32) / 255.0 for f in fs]


def resize(fr, k):
    """Premultiplied resample of one RGBA float frame by k (area down, cubic up)."""
    if k == 1:
        return fr
    h, w = fr.shape[:2]
    nw, nh = max(1, round(w * k)), max(1, round(h * k))
    pm = fr.copy(); pm[..., :3] *= pm[..., 3:4]
    out = cv2.resize(pm, (nw, nh), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    out = np.clip(out, 0, 1)
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 1e-4, out[..., :3] / np.maximum(a, 1e-4), 0)
    return np.clip(out, 0, 1)


def lum(fr):
    return fr[..., 0] * 0.3 + fr[..., 1] * 0.59 + fr[..., 2] * 0.11


def recolour(frames, ramp, base=0, span=None, w_lum=0.65, edge=3.0, cut=0.5, dither=True):
    """Pixelize + remap every frame onto a ramp. base: the hottest ramp step used; span: how many."""
    R = RAMP[ramp]
    span = span if span is not None else len(R) - 1 - base
    ls = np.concatenate([lum(f)[f[..., 3] > cut].ravel() for f in frames] + [np.zeros(1)])
    lo, hi = np.percentile(ls, 3), np.percentile(ls, 99.5)
    out = []
    for f in frames:
        h, w = f.shape[:2]
        a = f[..., 3]
        if dither:
            th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
            solid = a > np.clip(cut + (th - 0.5) * 0.7, 0.08, 0.95)
        else:
            solid = a > cut
        l = np.clip((lum(f) - lo) / max(1e-3, hi - lo), 0, 1)
        dist = cv2.distanceTransform(solid.astype(np.uint8), cv2.DIST_L2, 3)
        e = np.clip(dist / edge, 0, 1)
        heat = w_lum * l + (1 - w_lum) * e
        idx = np.clip(np.round(base + (1 - heat) * span), 0, len(R) - 1).astype(int)
        rgb = R[idx]
        o = np.zeros((h, w, 4), np.uint8)
        o[..., :3] = rgb.astype(np.uint8)
        o[..., 3] = np.where(solid, 255, 0)
        o[~solid] = 0
        out.append(o)
    return out


def glow_of(rgba, strength=1.0, radius=3.0):
    rgb = rgba[..., :3].astype(np.float32) * (rgba[..., 3:4] / 255.0)
    big = cv2.resize(rgb, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
    g = cv2.GaussianBlur(big, (0, 0), radius * 2)
    g = cv2.resize(g, (rgba.shape[1], rgba.shape[0]), interpolation=cv2.INTER_AREA)
    g = np.clip(g * strength * 1.6, 0, 255)
    return np.dstack([g, np.full(g.shape[:2], 255, np.float32)]).astype(np.uint8)


def trim(frames, ground=None, pad=2):
    """Crop to the frames' union box, symmetric about the centre (the game anchors effects there).
    ground: put the lowest solid row at this fraction of the height instead (effects that stand on the floor)."""
    h, w = frames[0].shape[:2]
    m = np.zeros((h, w), bool)
    for f in frames:
        m |= f[..., 3] > 0
    ys, xs = np.nonzero(m)
    if not len(xs):
        return frames
    cx, cy = w / 2, h / 2
    hx = int(np.ceil(max(cx - xs.min(), xs.max() + 1 - cx))) + pad
    if ground is None:
        hy = int(np.ceil(max(cy - ys.min(), ys.max() + 1 - cy))) + pad
        x0, y0, W, H = int(cx - hx), int(cy - hy), 2 * hx, 2 * hy
    else:
        top, bot = ys.min() - pad, ys.max() + 1 + pad
        H = int(np.ceil((bot - top) / ground)); H += H % 2
        y0 = bot - int(round(H * ground)); x0, W = int(cx - hx), 2 * hx
    out = []
    for f in frames:
        c = np.zeros((H, W, 4), np.uint8)
        sx0, sy0 = max(0, x0), max(0, y0)
        sx1, sy1 = min(w, x0 + W), min(h, y0 + H)
        c[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = f[sy0:sy1, sx0:sx1]
        out.append(c)
    return out


MANIFEST = {}


def bake(key, rel, ramp, k=1.0, fps=20, loop=False, el='impact', flip=False, vflip=False, pick=None,
         glow=1.0, glow_r=3.0, ground=None, **rc):
    frs = frames_of(rel)
    if pick:
        frs = [frs[i] for i in pick]
    if flip:
        frs = [f[:, ::-1] for f in frs]
    if vflip:
        frs = [f[::-1] for f in frs]
    frs = [resize(f, k) for f in frs]
    out = trim(recolour(frs, ramp, **rc), ground=ground)
    h, w = out[0].shape[:2]
    sheet = np.concatenate(out, 1)
    Image.fromarray(sheet).save(os.path.join(FX, key + '.png'), optimize=True)
    if glow > 0:
        # the packs' art is denser than the baked effects: a softer glow keeps its pixels readable
        g = np.concatenate([glow_of(o, glow * 0.5, glow_r) for o in out], 1)
        g[..., 3] = g[..., :3].max(2)
        Image.fromarray(g).save(os.path.join(FX, key + '_glow.png'), optimize=True)
    MANIFEST[key] = {'w': w, 'h': h, 'frames': len(out), 'fps': fps, 'loop': loop, 'scale': 3, 'el': el}
    if glow <= 0:
        MANIFEST[key]['glow'] = False
    print('packed', key, w, h, len(out))


IMP = 'Pixel_Art_VFX_Impacts_-_FREE_Version/'
SL = 'Pixel_Art_Animations_-_Slashes/64x64/'
FIRE = 'Pixel_Art_VFX_-_Fire_Explosions_-_FREE_Version/'
LTN = 'Pixel_Art_Skill_Animations_-_Lightning/'
SMK = 'Pixel_Art_VFX_-_SmokeDust_-_Free_Version/'
BLD = 'Pixel_Art_VFX_-_Blood_Mage_-_FREE_Version/'
FRO = 'Pixel_Art_VFX_-_Frost_Knight_-_FREE_Version/'
ROG = 'Pixel_Art_VFX_-_Rogue_-_FREE_Version/'


def effects():
    # plain impacts (the white/grey sheets), one per colour family: alternates of the spark_* hits
    for fam, ramp in (('gold', 'gold'), ('crimson', 'crimson'), ('cyan', 'cyan'), ('white', 'silver')):
        bake('imp_star_' + fam, IMP + 'VFX3/B&W/Frames', ramp, fps=18, el='impact', base=0, span=5, w_lum=0.4, edge=3.5)
        bake('imp_burst_' + fam, IMP + 'VFX4/B&W/Frames', ramp, fps=18, el='impact', base=0, span=4, w_lum=0.6, edge=2.0, glow=1.3)
    # sword arcs: Slash 3 mirrored runs over the top the way slash_silver/gold run; turned over for
    # slash_crimson's low cut. Slash 2 (a rising cut) the second alternate. Grown to the old arcs' size.
    for fam, ramp in (('silver', 'silver'), ('gold', 'gold'), ('crimson', 'crimson')):
        low = fam == 'crimson'
        bake('arc_' + fam, SL + 'Slash 3/color1/frames', ramp, k=1.6, fps=24, el='slash', flip=True, vflip=low, base=0, span=5, w_lum=0.55, edge=2.5)
        bake('rise_' + fam, SL + 'Slash 2/color1/Frames', ramp, k=1.6, fps=22, el='slash', flip=True, vflip=low, pick=[2, 3, 4, 5, 6], base=0, span=5, w_lum=0.55, edge=2.5)
    # crossing cuts (the rogue's X), alternates of cross_slash / cross_crimson
    bake('xcut_silver', ROG + 'VFX3/frames', 'silver', k=0.7, fps=24, el='slash', pick=[0, 1, 2, 3, 4, 5, 6], base=0, span=5, w_lum=0.7, edge=1.5)
    bake('xcut_crimson', ROG + 'VFX3/frames', 'crimson', k=0.7, fps=24, el='slash', pick=[0, 1, 2, 3, 4, 5, 6], base=0, span=5, w_lum=0.7, edge=1.5)
    # fire: explosion_gold's alternates in its own gold ramp; the fire hits in the ember ramp
    bake('blast_gold', FIRE + 'VFX1/Frames', 'gold', fps=18, el='fire', base=0, span=6, w_lum=0.8, edge=4, glow=1.5, glow_r=5)
    bake('blast_gold_b', FIRE + 'VFX3/Frames', 'gold', fps=18, el='fire', base=0, span=6, w_lum=0.8, edge=4, glow=1.5, glow_r=5)
    bake('fire_burst', FIRE + 'VFX3/Frames', 'ember', k=0.6, fps=20, el='fire', base=0, span=6, w_lum=0.8, edge=3, glow=1.4)
    bake('fire_burst_b', FIRE + 'VFX2/Frames', 'ember', k=0.55, fps=20, el='fire', base=0, span=6, w_lum=0.8, edge=3, glow=1.4)
    # lightning: the falling bolts, as alternates of lightning_cyan / lightning_violet
    for fam in ('cyan', 'violet'):
        bake('bolt_' + fam, LTN + 'VFX4/Frames', fam, k=0.7, fps=16, el='lightning', base=0, span=5, w_lum=0.85, edge=1.5, glow=1.6)
        bake('bolt_' + fam + '_b', LTN + 'VFX3/Frames', fam, k=0.7, fps=16, el='lightning', base=0, span=5, w_lum=0.85, edge=1.5, glow=1.6)
    # dust: an alternate of smoke, and the ground puff for dashes and landings
    bake('dust_burst', SMK + 'VFX4/frames', 'smoke', k=0.6, fps=18, el='smoke', base=0, span=5, w_lum=0.7, edge=2, glow=0)
    bake('dust_ring', SMK + 'VFX2/frames', 'smoke', k=0.6, fps=16, el='smoke', base=0, span=5, w_lum=0.7, edge=2, glow=0)
    # blood: the rune burst (a bleeding wound), the blood well's swirl (loop)
    bake('blood_burst', BLD + 'VFX2/frames', 'crimson', k=0.55, fps=20, el='blood', base=1, span=5, w_lum=0.8, edge=2, glow=0.6)
    bake('blood_swirl', BLD + 'VFX1/part2(loop)/frames', 'crimson', k=0.75, fps=10, loop=True, el='blood', base=1, span=5, w_lum=0.85, edge=2, glow=0.6)
    # frost: ice breaking out of the floor (stands on the ground)
    bake('ice_spikes', FRO + 'VFX3/Frames', 'cyan', k=0.5, fps=18, el='frost', base=0, span=5, w_lum=0.7, edge=2, glow=1.0, ground=0.55)


# ---------------------------------------------------------------------------------------------
# icons
# ---------------------------------------------------------------------------------------------
ICON_SRC = {
    'warrior': ('Pixel_Art_Skill_Icons_-_Warrior_-_Free_Version/PNG Files/warrior_skill_icon_%d.png', 10),
    'rogue': ('Pixel_Art_Skill_Icons_-_Rogue_-_Free_Version/PNG Files/rogue_skill_icon_%d.png', 10),
    'psi': ('Pixel_Art_Skill_Icons_-_Psionicist_-_Free_Version/PNG Files/psionicist_skill_icon_%d.png', 10),
    'warlock': ('Skill_Icons_-_Warlock_-_FREE_Version/PNG Files/warlock_skill_icon_%d.png', 6),
}
FAMS = ['gold', 'crimson', 'cyan', 'violet', 'silver']
BG = hexs('#0c0a14', '#1a1026', '#2a1a40')


def load_icon(name):
    kind, i = name.rsplit('_', 1)
    p = os.path.join(PACKS, ICON_SRC[kind][0] % int(i))
    im = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
    if im.shape[0] != 32:
        im = cv2.resize(im, (32, 32), interpolation=cv2.INTER_AREA)
    return im


def recolour_icon(im, ramp):
    """Saturated pixels (the art's own hue) go onto the ramp by brightness; greys and blacks stay,
    pulled toward the game's night purple. Hard pixels, the ramp's few colours."""
    rgb = im[..., :3]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    l = (rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11) / 255
    R = RAMP[ramp]
    out = np.zeros((32, 32, 4), np.uint8)
    col = sat > 0.35
    if col.any():
        lo, hi = np.percentile(l[col], 2), np.percentile(l[col], 98)
        t = np.clip((l - lo) / max(1e-3, hi - lo), 0, 1)
        idx = np.clip(np.round((1 - t) * 5), 0, 6).astype(int)
        out[..., :3] = np.where(col[..., None], R[idx], 0).astype(np.uint8)
    grey = ~col
    # greys: dark -> the night purple, light -> the ramp's pale end (steel tinted by the owner)
    dark = grey & (l < 0.22)
    mid = grey & (l >= 0.22) & (l < 0.62)
    light = grey & (l >= 0.62)
    out[dark, :3] = BG[np.clip((l[dark] / 0.08).astype(int), 0, 2)].astype(np.uint8)
    out[mid, :3] = np.array([[96, 84, 124]], np.uint8) + (l[mid, None] * 60).astype(np.uint8)
    out[light, :3] = R[np.where(l[light] > 0.85, 0, 1)].astype(np.uint8)
    out[..., 3] = np.where(im[..., 3] > 127, 255, 0)
    return out


ICON_NAMES = ['%s_%d' % (k, i + 1) for k in ICON_SRC for i in range(ICON_SRC[k][1])]


def icons():
    os.makedirs(ICONS, exist_ok=True)
    rows = []
    for n in ICON_NAMES:
        im = load_icon(n)
        rows.append(np.concatenate([recolour_icon(im, f) for f in FAMS], 1))
    sheet = np.concatenate(rows, 0)
    Image.fromarray(sheet).save(os.path.join(ICONS, 'skills.png'), optimize=True)
    json.dump({'size': 32, 'icons': ICON_NAMES, 'fams': FAMS}, open(os.path.join(ICONS, 'skills.json'), 'w'), indent=1)
    print('icons', sheet.shape)


# the mission hints: (tag, source, ramp). 'icon:<name>' takes a skill icon; 'fx:<rel>:<frame>' frames
# an effect on a dark tile
HINT = [
    ('boss', 'icon:warrior_7', 'gold'), ('undodgeable', 'icon:warrior_3', 'cyan'), ('unblockable', 'icon:warrior_6', 'crimson'),
    ('sure', 'icon:psi_6', 'gold'), ('tight', 'icon:warrior_9', 'silver'), ('heals', 'icon:warlock_4', 'cyan'),
    ('seal', 'icon:psi_8', 'violet'), ('ink', 'icon:warrior_1', 'crimson'), ('slow', 'icon:warlock_5', 'violet'),
    ('charge', 'icon:psi_4', 'gold'), ('many', 'icon:rogue_2', 'silver'),
    ('fire', 'fx:' + FIRE + 'VFX1/Frames:3', 'ember'), ('frost', 'fx:' + FRO + 'VFX3/Frames:3', 'cyan'),
    ('lightning', 'icon:psi_1', 'cyan'), ('crimson', 'fx:' + BLD + 'VFX2/frames:4', 'crimson'),
    ('cyan', 'fx:' + IMP + 'VFX2/B&W/Frames:3', 'cyan'), ('violet', 'icon:warlock_3', 'violet'),
    ('white', 'fx:' + IMP + 'VFX3/B&W/Frames:2', 'silver'), ('gold', 'fx:' + IMP + 'VFX4/B&W/Frames:2', 'gold'),
]


def tile(ramp):
    t = np.zeros((32, 32, 4), np.uint8)
    t[..., :3] = BG[1].astype(np.uint8); t[..., 3] = 255
    t[0, :, :3] = t[-1, :, :3] = t[:, 0, :3] = t[:, -1, :3] = RAMP[ramp][4].astype(np.uint8)
    t[1, 1:-1, :3] = t[1:-1, 1, :3] = BG[2].astype(np.uint8)
    return t


def hints():
    import json, subprocess
    order = json.loads(subprocess.check_output(['node', '-e', "console.log(JSON.stringify(require('./js/hints.js').TAGS))"], cwd=ROOT))
    made = {}
    for tag, src, ramp in HINT:
        if src.startswith('icon:'):
            out = recolour_icon(load_icon(src[5:]), ramp)
        else:
            _, rel, i = src.split(':')
            fr = frames_of(rel)[int(i)]
            h, w = fr.shape[:2]
            m = fr[..., 3] > 0.3
            ys, xs = np.nonzero(m)
            side = max(ys.max() - ys.min(), xs.max() - xs.min()) + 1
            cyx = ((ys.max() + ys.min()) // 2, (xs.max() + xs.min()) // 2)
            half = side // 2 + 1
            crop = np.zeros((2 * half, 2 * half, 4), np.float32)
            y0, x0 = cyx[0] - half, cyx[1] - half
            sy0, sx0 = max(0, y0), max(0, x0)
            sy1, sx1 = min(h, y0 + 2 * half), min(w, x0 + 2 * half)
            crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = fr[sy0:sy1, sx0:sx1]
            small = resize(crop, 26 / (2 * half))
            mark = recolour([small], ramp, base=0, span=5, w_lum=0.6, edge=1.5, dither=False)[0]
            out = tile(ramp)
            mh, mw = mark.shape[:2]
            oy, ox = (32 - mh) // 2, (32 - mw) // 2
            on = mark[..., 3] > 0
            out[oy:oy + mh, ox:ox + mw][on] = mark[on]
        made[tag] = Image.fromarray(out)
    atlas = Image.new('RGBA', (32 * len(order), 32))
    for i, t in enumerate(order): atlas.paste(made[t], (32 * i, 0))
    atlas.save(HINTS, optimize=True)
    print('hints', len(HINT))


if __name__ == '__main__':
    if not os.path.isdir(PACKS):
        raise SystemExit('packs folder not found: ' + PACKS)
    effects()
    man = json.load(open(os.path.join(FX, 'fx.json')))
    man.update(MANIFEST)
    for k in ('spark_fire', 'spark_blood', 'well_blood', 'ring_frost'):   # older aliases, now made in js/scene.js
        man.pop(k, None)
    json.dump(man, open(os.path.join(FX, 'fx.json'), 'w'), indent=1)
    icons()
    hints()
