"""Cut the interface out of the reference (art_source/ref_varric.png) into assets/ui/.

Frames keep their borders and ornaments; baked text, icons, bars and portraits are
removed from inside them (inpainted from the panel's own dark fill) so the game can
draw live values. Portraits and icons are cut separately.
"""
import os
import numpy as np
from PIL import Image, ImageDraw
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = np.array(Image.open(os.path.join(ROOT, 'art_source', 'ref_varric.png')).convert('RGB'))
UI = os.path.join(ROOT, 'assets', 'ui'); os.makedirs(UI, exist_ok=True)
POR = os.path.join(ROOT, 'assets', 'portraits'); os.makedirs(POR, exist_ok=True)
LUMA = REF.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)

def save(arr, path):
    Image.fromarray(arr).save(path)

def panel(box, clear_rects=(), text_rects=(), thresh=95, alpha_poly=None):
    """box in ref coords; rects in ref coords. clear_rects are inpainted whole,
    text_rects only where bright (text strokes)."""
    x0, y0, x1, y1 = box
    img = REF[y0:y1, x0:x1].copy()
    m = np.zeros(img.shape[:2], np.uint8)
    for (a, b, c, d) in clear_rects:
        # flat fill from the rect's own darker pixels (text and art excluded), per row
        a0, b0, c0, d0 = a - x0, b - y0, c - x0, d - y0
        reg = img[b0:d0, a0:c0].astype(np.float32)
        Lr = reg @ np.array([0.299, 0.587, 0.114], np.float32)
        rows = []
        for r in range(reg.shape[0]):
            k = Lr[r] <= np.percentile(Lr[r], 25)
            rows.append(np.median(reg[r][k], axis=0))
        rows = cv2.GaussianBlur(np.array(rows, np.float32)[:, None, :], (1, 0), sigmaX=0.1, sigmaY=6)[:, 0]
        img[b0:d0, a0:c0] = rows[:, None, :].astype(np.uint8)
    for (a, b, c, d) in text_rects:
        sub = LUMA[b:d, a:c]
        sat = REF[b:d, a:c].max(2).astype(int) - REF[b:d, a:c].min(2).astype(int)
        t = ((sub > thresh) | (sat > 70)).astype(np.uint8) * 255
        t = cv2.dilate(t, np.ones((5, 5), np.uint8))
        m[b - y0:d - y0, a - x0:c - x0] |= t
    if m.any():
        img = cv2.inpaint(img, m, 4, cv2.INPAINT_TELEA)
    rgba = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
    if alpha_poly is not None:
        a = Image.new('L', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(a).polygon([(px - x0, py - y0) for px, py in alpha_poly], fill=255)
        rgba[..., 3] = np.array(a)
    return rgba

def frame_alpha(rgba, box, frame, extra_poly=None):
    x0, y0 = box[:2]
    a = Image.new('L', (rgba.shape[1], rgba.shape[0]), 0)
    d = ImageDraw.Draw(a)
    fx0, fy0, fx1, fy1 = frame
    d.rectangle([fx0 - x0, fy0 - y0, fx1 - x0, fy1 - y0], fill=255)
    if extra_poly:
        d.polygon([(px - x0, py - y0) for px, py in extra_poly], fill=255)
    rgba[..., 3] = np.array(a)
    return rgba

def keyed(box, bg=None, color=None, gain=1.6):
    """Light glyph on a dark field -> alpha from brightness above the field."""
    x0, y0, x1, y1 = box
    img = REF[y0:y1, x0:x1].astype(np.float32)
    L = img @ np.array([0.299, 0.587, 0.114], np.float32)
    if bg is None:
        bg = np.percentile(L, 20)
    a = np.clip((L - bg) / max(1, (L.max() - bg)) * gain, 0, 1)
    out = img if color is None else np.broadcast_to(np.array(color, np.float32), img.shape)
    # un-mix the background colour from the edge pixels
    return np.dstack([np.clip(out, 0, 255), a * 255]).astype(np.uint8)

# ---- boss identification panel (top left) --------------------------------
save(frame_alpha(panel((18, 12, 432, 100), clear_rects=[(28, 19, 113, 94)], text_rects=[(118, 24, 424, 92)]),
     (18, 12), (20, 15, 430, 97)), os.path.join(UI, 'boss_panel.png'))
save(REF[20:92, 30:111], os.path.join(POR, 'varric_panel.png'))

# ---- action menu ---------------------------------------------------------
menu = panel((40, 528, 305, 760), clear_rects=[(53, 544, 292, 748)])
menu[544 - 528:600 - 528, 53 - 40:292 - 40, :3] = menu[606 - 528, 53 - 40:292 - 40, :3][None]
save(frame_alpha(menu, (40, 528), (44, 531, 297, 756)), os.path.join(UI, 'menu_panel.png'))
bar = panel((56, 548, 286, 588), text_rects=[(64, 552, 280, 585)], thresh=150)
save(bar, os.path.join(UI, 'menu_highlight.png'))
save(keyed((24, 553, 62, 583), gain=1.4), os.path.join(UI, 'menu_arrow.png'))
ICON_ROWS = {'attack': 568, 'skills': 609, 'techniques': 648, 'items': 689, 'defend': 727}
for name, cy in ICON_ROWS.items():
    bgL = 70 if name == 'attack' else None
    save(keyed((68, cy - 16, 102, cy + 16), bg=bgL, color=(238, 228, 236), gain=1.5),
         os.path.join(UI, 'icon_' + name + '.png'))

# ---- ability info panel with its diamond --------------------------------
info = panel((868, 584, 1336, 758), text_rects=[(895, 600, 1170, 735)])
dm = Image.new('L', (info.shape[1], info.shape[0]), 0)
cx, cy, r = 1245 - 868, 671 - 584, 66
ImageDraw.Draw(dm).polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=255)
dm = np.array(dm) > 0
fillc = np.median(info[60:150, 40:250, :3].reshape(-1, 3), axis=0).astype(np.float32)
yy = np.arange(info.shape[0])[:, None]
shade = (1.0 - 0.12 * (yy - cy) / r)[..., None]
info[..., :3] = np.where(dm[..., None], np.clip(fillc * shade, 0, 255), info[..., :3]).astype(np.uint8)
info = frame_alpha(info, (868, 584), (872, 590, 1200, 741),
                   [(1245, 586), (1331, 671), (1245, 756), (1159, 671)])
save(info, os.path.join(UI, 'info_panel.png'))
save(REF[612:732, 1190:1306], os.path.join(UI, 'lunge_art.png'))

# ---- party status cards --------------------------------------------------
save(panel((150, 778, 412, 897), text_rects=[(160, 782, 405, 893)], thresh=80),
     os.path.join(UI, 'card_panel.png'))
save(REF[838:850, 175:365], os.path.join(UI, 'bar_hp_full.png'))
save(REF[877:889, 175:290], os.path.join(UI, 'bar_sp_full.png'))
save(REF[877:889, 320:362], os.path.join(UI, 'bar_track.png'))
save(keyed((52, 890, 72, 908), gain=1.3), os.path.join(UI, 'pip_dim.png'))
save(keyed((74, 890, 96, 908), gain=1.3), os.path.join(UI, 'pip_full.png'))
save(keyed((97, 890, 118, 908), gain=1.3), os.path.join(UI, 'pip_empty.png'))
for name, x in (('ronan', 40), ('lys', 430), ('baird', 800)):
    save(REF[775:885, x:x + 110], os.path.join(POR, name + '_card.png'))

# ---- turn order ----------------------------------------------------------
def turn_frame(x0, x1, name):
    y0, y1 = 14, 88
    poly = [(x0 + 12, y0), (x1, y0), (x1 - 12, y1), (x0, y1)]
    save(panel((x0, y0, x1 + 1, y1 + 1), alpha_poly=poly), os.path.join(POR, name + '_turn.png'))
turn_frame(1306, 1388, 'ronan'); turn_frame(1381, 1472, 'lys')
turn_frame(1464, 1556, 'baird'); turn_frame(1551, 1646, 'varric')
save(panel((1288, 92, 1650, 112), clear_rects=[]), os.path.join(UI, 'timeline.png'))

# ---- contextual panel (lower right) ---------------------------------------
save(panel((1296, 766, 1662, 914), clear_rects=[(1312, 778, 1405, 880)],
           text_rects=[(1405, 776, 1650, 905)], thresh=80), os.path.join(UI, 'context_panel.png'))
save(keyed((1314, 778, 1404, 878), gain=1.2), os.path.join(UI, 'icon_skybreaker.png'))
print('ui written')
