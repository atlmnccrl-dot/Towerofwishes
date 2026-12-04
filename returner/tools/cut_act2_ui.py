"""Act II portraits, cut from the second reference's turn order (art_source/ref_guardian.png).

The reference draws them as diamonds; the game's interface (from the first reference) uses
parallelogram turn slots and square card portraits, so each diamond is set on the panel's
dark fill inside those shapes:
- selene_turn, guardian_turn   turn order slot (75 px tall parallelogram)
- selene_card                  party card portrait (110 x 110)
- guardian_panel               boss panel portrait (81 x 72)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = Image.open(os.path.join(ROOT, 'art_source', 'ref_guardian.png')).convert('RGB')
POR = os.path.join(ROOT, 'assets', 'portraits')
FILL = (22, 20, 38)
# diamond centre and half-diagonal (inside the frame line) in the reference
DIAMOND = {'selene': (278, 78, 25), 'guardian': (350, 77, 32)}

def diamond(name, size):
    """The portrait inside its diamond, scaled so the diamond is `size` px across."""
    cx, cy, r = DIAMOND[name]
    crop = REF.crop((cx - r, cy - r, cx + r, cy + r)).resize((size, size), Image.LANCZOS)
    crop = crop.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    m = Image.new('L', (size, size), 0)
    h = size / 2
    ImageDraw.Draw(m).polygon([(h, 0), (size, h), (h, size), (0, h)], fill=255)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(crop, (0, 0), m)
    return out

def framed(name, w, h, size, poly, edge=(150, 140, 170)):
    base = Image.new('RGBA', (w, h), FILL + (255,))
    d = diamond(name, size)
    base.alpha_composite(d, ((w - size) // 2, (h - size) // 2))
    # thin diamond frame, as in the reference
    hs = size / 2; x0, y0 = (w - size) / 2, (h - size) / 2
    ImageDraw.Draw(base).polygon([(x0 + hs, y0), (x0 + size, y0 + hs), (x0 + hs, y0 + size), (x0, y0 + hs)], outline=edge + (255,))
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    base.putalpha(m)
    return base

for name in ('selene', 'guardian'):
    w, h = 92, 75
    framed(name, w, h, 74, [(12, 0), (w - 1, 0), (w - 13, h - 1), (0, h - 1)]).save(os.path.join(POR, name + '_turn.png'))
framed('selene', 110, 110, 108, [(0, 0), (109, 0), (109, 109), (0, 109)]).save(os.path.join(POR, 'selene_card.png'))
framed('guardian', 81, 72, 70, [(0, 0), (80, 0), (80, 71), (0, 71)]).save(os.path.join(POR, 'guardian_panel.png'))
print('act II portraits written')
