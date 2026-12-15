"""Pack the author's interface kit (art_source/ui_kit/, the author's own images, 2026-12-15) into one
atlas: assets/ui/kit.png + assets/ui/kit.json.

The sources are pixel art blown up by a non-integer factor with soft edges. Each is box-reduced back
to about one source pixel per art pixel (PITCH, measured by eye on the sheets: the grid is not exactly
regular, so a fixed pitch per image is used), the alpha is made hard (the halo frame and the divider
keep their soft glow), and the pieces are cut out by the rectangles below (native coordinates).

kit.json: { name: { x, y, w, h, l, t, r, b, sx, sy } }. l/t/r/b are 9-slice borders (0 = not sliced
that way), sx/sy the half-size of an ornament in the middle of the top/bottom and left/right edges
that is drawn once at its own size instead of being stretched.

    python3 -I tools/pack_ui.py
"""
import json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'art_source', 'ui_kit')
OUT = os.path.join(ROOT, 'assets', 'ui')

PITCH = {'kit_sheet_a': 4.6, 'kit_sheet_b': 4.5, 'torch_corner': 9.5, 'divider_star': 10,
         'frame_glow_halo': 12.5, 'frame_gold_glow': 12.5, 'frame_gold_purple': 12.5, 'frame_stone_blue': 12.5}
SOFT = {'frame_glow_halo', 'divider_star'}   # the glow is the point: keep soft alpha

# name: (source, (x0, y0, x1, y1) native, slice {l,t,r,b,sx,sy})
PIECES = {
    # the four long frames: normal, selected, bright, locked
    'frame':      ('frame_gold_purple', (8, 8, 166, 50),  dict(l=20, t=10, r=20, b=10, sx=7, sy=8)),
    'frame_sel':  ('frame_glow_halo',   (5, 4, 169, 54),  dict(l=26, t=14, r=26, b=14, sx=7, sy=9)),
    'frame_hi':   ('frame_gold_glow',   (6, 9, 168, 50),  dict(l=22, t=10, r=22, b=10, sx=7, sy=0)),
    'frame_lock': ('frame_stone_blue',  (4, 9, 170, 49),  dict(l=20, t=9, r=20, b=9, sx=6, sy=7)),
    'divider':    ('divider_star',      (8, 12, 209, 60), dict(l=0, t=0, r=0, b=0, sx=36, sy=0)),
    'torch':      ('torch_corner',      (3, 1, 159, 106), {}),
    # sheet A
    'pill':       ('kit_sheet_a', (10, 11, 76, 27),   dict(l=8, t=6, r=8, b=6)),
    'pill_hi':    ('kit_sheet_a', (80, 66, 143, 81),  dict(l=8, t=6, r=8, b=6)),
    'bar':        ('kit_sheet_a', (10, 138, 114, 151), dict(l=16, t=0, r=10, b=0)),
    'bar_gold':   ('kit_sheet_a', (9, 86, 116, 100),  dict(l=16, t=0, r=10, b=0)),
    'panel_big':  ('kit_sheet_a', (140, 85, 242, 141), dict(l=12, t=12, r=12, b=12)),
    'slot':       ('kit_sheet_a', (84, 154, 104, 174), dict(l=5, t=5, r=5, b=5)),
    'slot_rune':  ('kit_sheet_a', (248, 84, 279, 111), dict(l=5, t=5, r=5, b=5)),
    'seg5':       ('kit_sheet_a', (12, 155, 79, 172), dict(l=4, t=4, r=4, b=4)),
    'crest':      ('kit_sheet_a', (195, 10, 248, 78), {}),
    'pennant':    ('kit_sheet_a', (152, 32, 191, 84), {}),
    'cap':        ('kit_sheet_a', (152, 11, 192, 29), {}),
    'gem_gold':   ('kit_sheet_a', (279, 10, 290, 27), {}),
    'gem_violet': ('kit_sheet_a', (280, 30, 290, 45), {}),
    'star_gold':  ('kit_sheet_a', (300, 49, 309, 61), {}),
    # sheet B
    'btn_round':     ('kit_sheet_b', (67, 129, 89, 150), {}),
    'btn_round_sel': ('kit_sheet_b', (193, 128, 213, 149), {}),
    'btn_round_gold':('kit_sheet_b', (170, 128, 190, 150), {}),
    'panel_orn':     ('kit_sheet_b', (67, 15, 144, 49),  dict(l=10, t=9, r=10, b=9)),
    'panel_orn2':    ('kit_sheet_b', (66, 91, 144, 124), dict(l=10, t=9, r=10, b=9)),
    'bar_caps':      ('kit_sheet_b', (245, 31, 336, 43), dict(l=12, t=0, r=10, b=0)),
    'bar_knobs':     ('kit_sheet_b', (245, 90, 337, 102), dict(l=14, t=0, r=12, b=0)),
    'btn_dark':      ('kit_sheet_b', (7, 78, 57, 93),   dict(l=9, t=5, r=9, b=5)),
    'btn_blue':      ('kit_sheet_b', (7, 60, 57, 75),   dict(l=9, t=5, r=9, b=5)),
    'btn_gold':      ('kit_sheet_b', (8, 6, 56, 22),    dict(l=12, t=5, r=12, b=5)),
    'btn_gilt':      ('kit_sheet_b', (5, 113, 58, 129), dict(l=10, t=5, r=10, b=5)),
    'orn':           ('kit_sheet_b', (5, 134, 59, 160), {}),
    'title_bar':     ('kit_sheet_b', (62, 200, 166, 221), dict(l=14, t=8, r=14, b=8, sx=10)),
    'gem_cyan':      ('kit_sheet_b', (240, 157, 252, 168), {}),
    'gem_blue':      ('kit_sheet_b', (223, 157, 234, 168), {}),
    'gem_amber':     ('kit_sheet_b', (206, 157, 216, 168), {}),
    'rune_violet':   ('kit_sheet_b', (5, 193, 29, 222), {}),
    'rune_star':     ('kit_sheet_b', (33, 193, 56, 222), {}),
}


def native(name):
    im = Image.open(os.path.join(SRC, name + '.png')).convert('RGBA')
    p = PITCH[name]
    w, h = round(im.width / p), round(im.height / p)
    a = np.asarray(im, dtype=float)
    al = a[..., 3:4] / 255
    pm = np.concatenate([a[..., :3] * al, a[..., 3:4]], -1)   # premultiplied, so edges don't go dark
    small = np.asarray(Image.fromarray(pm.round().astype(np.uint8), 'RGBA').resize((w, h), Image.BOX), dtype=float)
    A = small[..., 3]
    rgb = small[..., :3] / np.maximum(A[..., None] / 255, 1e-3)
    if name in SOFT:
        A = np.where(A > 150, 255, A)          # the body solid, the glow soft
    else:
        A = np.where(A > 110, 255, 0)
    out = np.concatenate([np.clip(rgb, 0, 255), A[..., None]], -1).round().astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def main():
    cache = {}
    cut = {}
    for k, (src, box, sl) in PIECES.items():
        if src not in cache: cache[src] = native(src)
        cut[k] = (cache[src].crop(box), sl)
    # shelf-pack, tallest first, 2 px apart
    order = sorted(cut, key=lambda k: -cut[k][0].height)
    W = 512; x = y = row = 0; place = {}
    for k in order:
        im = cut[k][0]
        if x + im.width > W: x = 0; y += row + 2; row = 0
        place[k] = (x, y); x += im.width + 2; row = max(row, im.height)
    H = y + row
    atlas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    meta = {}
    for k in PIECES:
        im, sl = cut[k]; px, py = place[k]
        atlas.paste(im, (px, py))
        m = dict(x=px, y=py, w=im.width, h=im.height)
        for f in ('l', 't', 'r', 'b', 'sx', 'sy'):
            if sl.get(f): m[f] = sl[f]
        meta[k] = m
    atlas.save(os.path.join(OUT, 'kit.png'), optimize=True)
    with open(os.path.join(OUT, 'kit.json'), 'w') as f: json.dump(meta, f, separators=(',', ':'))
    print('kit.png', atlas.size, len(meta), 'pieces')


if __name__ == '__main__':
    main()
