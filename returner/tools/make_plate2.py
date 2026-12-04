"""Build the Act II plate (the drowned ruins) from the second reference: no cast, no
reflections of the cast, no interface; then widen it like the courtyard. Also lifts the
Guardian's halo (the cyan arc behind its head) out as its own sprite, so it moves with him.
Writes assets/bg/ruins.png, assets/bg/ruins_wide.png, assets/chars/guardian_halo.png.
Run after cut_guardian.py:  python3 tools/make_plate2.py
"""
import os
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ref = np.array(Image.open(os.path.join(ROOT, 'art_source', 'ref_guardian.png')).convert('RGB'))
H, W = ref.shape[:2]
hole = np.zeros((H, W), np.uint8)

from cut_guardian import BOXES
FOOT = {'guardian': 562, 'ronan_b': 708, 'lys_b': 656, 'baird_b': 600, 'selene': 692}
for name, (bx, by, _, _) in BOXES.items():
    a = np.array(Image.open(os.path.join(ROOT, 'art_source', 'cut2', name + '.png')))[..., 3]
    h, w = a.shape
    m = (a > 10).astype(np.uint8) * 255
    hole[by:by + h, bx:bx + w] |= m
    f = FOOT[name]; refl = cv2.dilate(m[::-1], np.ones((9, 9), np.uint8))[:int(h * (0.25 if name == 'guardian' else 1.0))]
    y1 = min(H, f + refl.shape[0])
    hole[f:y1, bx:bx + w] |= refl[:y1 - f]

# the halo: bright cyan arc segments above the head
hx0, hy0, hx1, hy1 = 360, 100, 660, 230
sub = ref[hy0:hy1, hx0:hx1].astype(np.int32)
halo_m = ((sub[..., 1] > 150) & (sub[..., 2] > 140) & (sub[..., 1] - sub[..., 0] > 40)).astype(np.uint8)
halo_m = cv2.dilate(halo_m, np.ones((3, 3), np.uint8))
halo = np.zeros((hy1 - hy0, hx1 - hx0, 4), np.uint8)
halo[..., :3] = ref[hy0:hy1, hx0:hx1]; halo[..., 3] = halo_m * 255
Image.fromarray(halo).save(os.path.join(ROOT, 'assets', 'chars', 'guardian_halo.png'))
hole[hy0:hy1, hx0:hx1] |= cv2.dilate(halo_m, np.ones((7, 7), np.uint8)) * 255

hole = cv2.dilate(hole, np.ones((9, 9), np.uint8))
# Ronan's sword glow and the guardian's red eye glow reach past the mattes
cv2.ellipse(hole, (960, 655), (90, 30), -25, 0, 360, 255, -1)
hole[636:668, 1208:1296] = 255          # Lys's boots (the matte stops short)
UI = [(10, 10, 530, 122), (1372, 12, 1672, 440), (250, 556, 600, 672), (0, 700, 430, 885),
      (435, 684, 758, 888), (760, 722, 1142, 802)]
for x0, y0, x1, y1 in UI:
    hole[y0:y1, x0:x1] = 255
hole[hole > 0] = 255
Image.fromarray(hole).save(os.path.join(ROOT, 'art_source', 'plate2_hole.png'))

# Where the Guardian stood there is nothing to copy: fill it as soft fog first (a heavily
# smoothed inpaint at quarter size), so shift-map does not invent pillars there. The
# Guardian covers it in play; it shows only when he moves.
gm = np.zeros((H, W), np.uint8)
ga = np.array(Image.open(os.path.join(ROOT, 'art_source', 'cut2', 'guardian.png')))[..., 3]
bx, by = BOXES['guardian'][:2]
gm[by:by + ga.shape[0], bx:bx + ga.shape[1]] = (ga > 10) * 255
gm = cv2.dilate(gm, np.ones((15, 15), np.uint8)) & hole
small = cv2.resize(ref, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
sm = cv2.resize(cv2.dilate(hole, np.ones((9, 9), np.uint8)), (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
fog = cv2.inpaint(small, sm, 12, cv2.INPAINT_TELEA)
fog = cv2.GaussianBlur(fog, (0, 0), 3)
fog = cv2.resize(fog, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
rng = np.random.default_rng(3)
fog += rng.normal(0, 2.5, fog.shape)                   # a little grain so it sits in the picture
ref = np.where((gm > 0)[..., None], np.clip(fog, 0, 255).astype(np.uint8), ref)
hole[gm > 0] = 0
def shift_fill(img, hole, cands, need=0.97):
    """Fill each hole region with the same-sized region shifted sideways to where the picture
    is clean (rows keep their height, so the floor keeps its perspective). Repeats until no
    region can move; what is left gets a small inpaint."""
    img = img.copy(); hole = hole.copy()
    for _ in range(6):
        n, lab, st, _c = cv2.connectedComponentsWithStats((hole > 0).astype(np.uint8), 8)
        moved = 0
        for i in range(1, n):
            x, y, w, h = st[i, :4]
            reg = lab[y:y + h, x:x + w] == i
            for d in cands:
                if x + d < 0 or x + w + d > W: continue
                src_h = hole[y:y + h, x + d:x + w + d] > 0
                ok = 1 - (src_h & reg).sum() / max(1, reg.sum())
                if ok >= need:
                    src = img[y:y + h, x + d:x + w + d]
                    use = reg & ~src_h
                    img[y:y + h, x:x + w][use] = src[use]
                    hole[y:y + h, x:x + w][use] = 0
                    moved += 1
                    break
        if not moved: break
    if hole.any():
        img = cv2.inpaint(img, hole, 5, cv2.INPAINT_TELEA)
    return img

FLOOR = 548   # the water line; below it the wet tiles

def floor_fill(img, hole):
    """Below the water line: each row's gaps are filled from the same row, shifted to clean
    tiles. The shift changes slowly from row to row (no tearing)."""
    img = img.copy(); hole = hole.copy(); prev = None
    cands = sorted([d for d in range(-1200, 1201, 8) if d], key=abs)
    for y in range(FLOOR, H):
        xs = np.where(hole[y] > 0)[0]
        if not len(xs): prev = None; continue
        x0, x1 = xs.min(), xs.max() + 1
        order = ([prev] if prev is not None else []) + cands
        for d in order:
            if x0 + d < 0 or x1 + d > W: continue
            if (hole[y, x0 + d:x1 + d] > 0).any(): continue
            seg = hole[y, x0:x1] > 0
            img[y, x0:x1][seg] = img[y, x0 + d:x1 + d][seg]
            prev = d; break
        else:
            # no single shift: fill in pieces of up to 64 px; filled pieces become sources
            for run in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1):
                for a in range(run[0], run[-1] + 1, 64):
                    b = min(run[-1] + 1, a + 64)
                    for d in ([prev] if prev else []) + cands:
                        if a + d >= 0 and b + d <= W and not (hole[y, a + d:b + d] > 0).any():
                            img[y, a:b] = img[y, a + d:b + d]; hole[y, a:b] = 0; prev = d; break
    return img

def blend_fill(img, hole, cands):
    """Above the water line: whole regions shifted sideways, cross-faded into the picture
    over 14 px at their edges so no copied rectangle shows."""
    filled = shift_fill(img, hole, cands, need=1.0)
    base = cv2.inpaint(cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA),
                       cv2.resize(hole, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST), 6, cv2.INPAINT_TELEA)
    base = cv2.resize(cv2.GaussianBlur(base, (0, 0), 2), (W, H), interpolation=cv2.INTER_CUBIC)
    dist = cv2.distanceTransform((hole > 0).astype(np.uint8), cv2.DIST_L2, 5)
    a = np.clip(dist / 14.0, 0, 1)[..., None]
    out = filled.astype(np.float32) * a + base.astype(np.float32) * (1 - a) * 0.5 + filled.astype(np.float32) * (1 - a) * 0.5
    return np.where((hole > 0)[..., None], out.astype(np.uint8), img)

final = ref.copy()
# 1. the two interface boxes above the water line: an explicit copy of the wall beside each,
#    cross-faded over 24 px at the box edges
def copy_box(img, box, dx, feather=48):
    x0, y0, x1, y1 = box
    src = img[y0:y1, x0 + dx:x1 + dx].astype(np.float32)
    dst = img[y0:y1, x0:x1].astype(np.float32)
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); m[1:-1, 1:-1] = 1
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    a = np.clip(d / feather, 0, 1)[..., None]
    # keep the frame edges at the image border solid
    if x1 >= W: a[:, -feather:] = np.maximum(a[:, -feather:], 1)
    if y0 <= 12: a[:feather] = np.maximum(a[:feather], 1)
    if x0 <= 12: a[:, :feather] = np.maximum(a[:, :feather], 1)
    img[y0:y1, x0:x1] = (src * a + dst * (1 - a)).astype(np.uint8)
copy_box(final, (1310, 0, 1672, 470), -320)     # the party list: the banner wall to its left
copy_box(final, (0, 0, 660, 180), 560)          # the turn order: the wall and banners to its right
hole[0:470, 1310:1672] = 0; hole[0:180, 0:660] = 0
# 2. the bottom band under the interface: clean floor from the right, tiled back and forth
#    (mirrored at every seam, so the tiles stay continuous)
BAND = (684, 890); SRC = (1150, 1470)
band = final[BAND[0]:BAND[1], SRC[0]:SRC[1]]
tiles = [band, band[:, ::-1]]
row = np.concatenate([tiles[i % 2] for i in range(int(np.ceil(1150 / band.shape[1])) + 1)], axis=1)[:, :1150]
bm = hole[BAND[0]:BAND[1], :1150] > 0
# darkened a little; step 4 blurs it into the out-of-focus foreground
final[BAND[0]:BAND[1], :1150][bm] = (row.astype(np.float32) * 0.82)[bm].astype(np.uint8)
hole[BAND[0]:BAND[1], :1150] = 0
# 3. what is left on the floor (the cast and their reflections): a soft fill with grain
if hole.any():
    small = cv2.resize(final, (W // 3, H // 3), interpolation=cv2.INTER_AREA)
    hm = cv2.resize(cv2.dilate(hole, np.ones((5, 5), np.uint8)), (W // 3, H // 3), interpolation=cv2.INTER_NEAREST)
    soft = cv2.resize(cv2.inpaint(small, hm, 8, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    soft += np.random.default_rng(5).normal(0, 3, soft.shape)
    final = np.where((hole > 0)[..., None], np.clip(soft, 0, 255).astype(np.uint8), final)
# 4. the lower left is the out-of-focus foreground (as in the reference's lower right): blur it,
#    faded in from row 640 and out toward x 1200, so tile seams and repeats melt away
blur = cv2.GaussianBlur(final, (0, 0), 11).astype(np.float32) * 0.86
ay = np.clip((np.arange(H, dtype=np.float32) - 640) / 80, 0, 1)[:, None]
ax = np.clip((1200 - np.arange(W, dtype=np.float32)) / 120, 0, 1)[None, :]
al = (ay * ax)[..., None]
final = np.clip(blur * al + final.astype(np.float32) * (1 - al), 0, 255).astype(np.uint8)
Image.fromarray(final).save(os.path.join(ROOT, 'assets', 'bg', 'ruins.png'))

# widen: mirror the outer 300 px on each side, darkened toward the edge (a side vignette);
# the original 1672 px stay pixel-exact
PAD = 300
res = np.zeros((H, W + 2 * PAD, 3), np.float32)
res[:, PAD:PAD + W] = final
res[:, :PAD] = final[:, PAD - 1::-1][:, :PAD] if False else final[:, :PAD][:, ::-1]
res[:, PAD + W:] = final[:, W - PAD:][:, ::-1]
x = np.arange(PAD, dtype=np.float32) / (PAD - 1)
k = (0.45 + 0.55 * x ** 1.3)[None, :, None]
res[:, :PAD] *= k; res[:, PAD + W:] *= k[:, ::-1]
res = np.clip(res, 0, 255).astype(np.uint8)
Image.fromarray(res).save(os.path.join(ROOT, 'assets', 'bg', 'ruins_wide.png'))
print('ruins plate', final.shape, 'wide', res.shape)
