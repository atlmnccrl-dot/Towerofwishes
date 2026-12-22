# shots.py: cutscene pictures. The same 3D figures the fights use, posed and filmed close up from any side,
# lit and inked at the size they are shown. python shots.py out [names]: name.png is a strip of frames (the
# wind moves hair and cloth between them), shots.json holds where each frame sits.
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bake, cast, ink, moves
from geo import *

def film(name, d):
    spec = cast.CAST[d['who']]; st = spec['st']; k = d['k']; w, h = d['size']; ims = []; o = None
    keys = d.get('frames') or [{}] * 3
    for i, fr in enumerate(map(dict, keys)):
        ink.ELEV = d.get('elev', 9.0); P = {**(moves.run(st, i * 2) if d.get('march') else st[fr.pop('pose', None) or d.get('pose', 'guard')]), 'ph': i * 2.1, **d.get('set', {}), **fr}
        f = bake.build(spec, P, detail=True)
        f.pts['ground'] = np.zeros(3); hx, hy = ink.project(f.pts[d.get('at', 'head')], k, 0, 0)
        if o is None or not d.get('still', True): o = (hx, hy)
        bx, by = round(o[0] - w * d.get('fx', .5)), round(o[1] - h * d.get('fy', .4))
        im, _, _ = bake.shoot(f, k, {**(spec.get('rim') or {}), **d.get('rim', {})}, (bx, by, bx + w, by + h)); ims.append(im)
    s = Image.new('RGBA', (w * len(ims), h)); [s.paste(im, (i * w, 0)) for i, im in enumerate(ims)]
    return s, [w, h, len(ims)]
from storyboard import SHOTS
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or SHOTS:
        s, m = film(n, SHOTS[n]); s.save(os.path.join(out, n + '.png'), optimize=True); json.dump(m, open(os.path.join(out, n + '.json'), 'w')); print(n, s.size, os.path.getsize(os.path.join(out, n + '.png')) // 1024, 'KB', flush=True)
