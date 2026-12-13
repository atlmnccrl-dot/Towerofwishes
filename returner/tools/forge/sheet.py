# A contact sheet of characters, for looking over a batch:
#   python3 sheet.py out.png name [name ...]      rows: one character each; columns: guard, wind, swing, hit, cast, hurt, dash, block, kneel, down, portrait
import sys
from PIL import Image
from forge import *
import kit, cast, stances, export

POSES = ['guard', 'wind', 'swing', 'hit', 'cast', 'hurt', 'dash', 'block', 'kneel', 'down']
def row(name, cw=250, ch=170):
    sp = cast.CAST[name]; cvs = sp.get('canvas', export.CANVAS)
    S = sp.get('poses') or stances.STANCES[sp['stance']]
    out = Image.new('RGBA', (cw * len(POSES) + 120, ch), (58, 52, 84, 255))
    for i, p in enumerate(POSES):
        P = S[p]
        if p == 'swing' and S.get('smear_swing'): P = dict(P, smear=S['smear_swing'])
        if p == 'hit' and S.get('smear_hit'): P = dict(P, smear=S['smear_hit'], glow=170)
        im, _ = export.draw(sp, P, 0.6 + i, cvs)
        bb = im.getbbox() or (0, 0, 1, 1); im = im.crop(bb)
        k = min(1.0, cw / im.width, ch / im.height)
        if k < 1: im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)
        out.alpha_composite(im, (i * cw + (cw - im.width) // 2, ch - im.height))
    out.alpha_composite(export.portrait(name, sp).crop((0, 0, 110, 110)), (cw * len(POSES) + 5, (ch - 110) // 2))
    return out

if __name__ == '__main__':
    rows = [row(n) for n in sys.argv[2:]]
    s = Image.new('RGBA', (rows[0].width, sum(r.height for r in rows)), (58, 52, 84, 255)); y = 0
    for r in rows: s.alpha_composite(r, (0, y)); y += r.height
    s.save(sys.argv[1]); print('saved', sys.argv[1], s.size)
