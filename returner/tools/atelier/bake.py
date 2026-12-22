# bake.py: python bake.py name ... : poses a hero through every clip, renders, inks, and writes the
# game's sheet, manifest and portrait strip (assets/units). Needs Blender's python module (pip install bpy openexr).
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, '..', '..', 'assets', 'units')
import ink, moves
from geo import *
from body import Fig
import cast, beast
def frames_of(spec): return beast.qclips(spec['st']) if spec['st'].get('beast') else moves.clips(spec['st'])

def build(spec, P, trail=None, **kw):
    f = spec['fn'](P, **{**spec.get('kw', {}), **kw})
    if trail:
        st = spec['st']; a, b = trail; tips = []; bases = []; R0 = rz(f.P['yaw'])
        for i in range(44):
            q = Fig(moves.path(st, a + (b - a) * i / 43), f.B); R = R0 @ rz(-q.P['yaw']); tips.append(R @ (q.grip + q.wd * st['reach'] * f.s)); bases.append(R @ (q.grip + q.wd * st['near'] * f.s))
        f.sweep(tips, bases, st['glow'], inner=.05 if not st.get('thrust') else .3)
    f.pts.update(hand=f.grip, head=f.head, chest=f.chest, eye=f.hpt((8, 0, 0)), crown=f.hpt((0, 0, 11)), grip=f.grip)
    return f.done()

def shoot(f, k, rim=None, box=None, **kw):
    """renders just the rectangle the figure fills; returns the picture and where its corner sits from the ground point"""
    if box: x0, y0, x1, y1 = box
    else:
        v = np.concatenate([p['v'] for p in f.parts]); x, y = v[:, 0] * k, -(v[:, 2] * math.cos(math.radians(ink.ELEV)) + v[:, 1] * math.sin(math.radians(ink.ELEV))) * k
        x0, x1, y0, y1 = math.floor(x.min()) - 3, math.ceil(x.max()) + 3, math.floor(y.min()) - 3, min(math.ceil(y.max()) + 3, 18)
    W, H = x1 - x0, y1 - y0; im = ink.ink(ink.light(f, W, H, -x0, -y0, k), W, H, 3, **{**(rim or {}), **kw}); return im, (x0, y0), {n: ink.project(p, k, 0, 0) for n, p in f.pts.items()}

def portrait(spec):
    p = spec.get('por', {}); g = dict(beast.QREST, **p.get('pose', {})) if spec['st'].get('beast') else dict(spec['st']['guard'], yaw=p.get('yaw', 34), sp=p.get('sp', (4, 0, -6)), pr=(0, 0, 0), pel=(0, 0, 62), hd=p.get('hd', (0, -4, 0)), wind=.55, ph=1.0, hN=(8, -30, 34), hF=(4, 30, 34), w=(-60, 0, 0), lead=0); g.update(p.get('pose', {})); f = build(spec, g, detail=True); k = p.get('k', 3.05) / (f.s * f.B['head']) ** .8
    hx, hy = ink.project(f.R @ f.head, k, 0, 0); W = H = 170; bx, by = round(hx - W * .5), round(hy - H * p.get('cy', .44)); im, _, pts = shoot(f, k, spec.get('rim'), (bx, by, bx + W, by + H)); ex, ey = pts['eye'][0] + W * .5 - hx, pts['eye'][1] + H * p.get('cy', .44) - hy
    c0, c1 = spec.get('bg', ((58, 38, 92), (22, 15, 44))); strip = Image.new('RGBA', (283, 110))
    def back(w, h):
        y, x = np.mgrid[0:h, 0:w]; t = np.clip(np.hypot((x - w * .62) / w, (y - h * .30) / h) * 1.25, 0, 1); t = np.floor(t * 6 + (((x + y) % 2) - .5) * .5) / 6; t = np.clip(t, 0, 1)[..., None]; a = np.zeros((h, w, 4), np.uint8); a[..., :3] = np.array(c0) * (1 - t) + np.array(c1) * t; a[..., 3] = 255; return Image.fromarray(a, 'RGBA')
    def cut(w, h, cy): x0, y0 = (W - w) // 2, int(H * cy - h / 2); b = back(w, h); b.alpha_composite(im.crop((x0, y0, x0 + w, y0 + h))); return b
    card = cut(110, 110, .47); d = ImageDraw.Draw(card); e = spec.get('edge', (232, 160, 130))
    d.rectangle([0, 0, 109, 109], outline=(20, 14, 34)); d.rectangle([1, 1, 108, 108], outline=e); d.rectangle([2, 2, 107, 107], outline=(20, 14, 34))
    strip.paste(card, (0, 0)); strip.paste(cut(92, 75, .43), (110, 0)); strip.paste(cut(81, 72, .43), (202, 0))
    return strip, [int(np.clip(ex - (W - 110) / 2 - 46, 0, 30)), int(np.clip(ey - (H * .47 - 55) - 15, 0, 80)), 80, 30]

def bake(name, out=OUT):
    spec = cast.CAST[name]; k = spec.get('k', 1.25); ims = []; meta = []
    for clip, P, trail in frames_of(spec):
        P = {**P, **spec.get('tune', {}).get(clip, {})}; im, (x0, y0), pts = shoot(build(spec, P, trail), k, spec.get('rim')); bb = im.getbbox()
        ims.append(im.crop(bb)); meta.append((clip, bb[0] + x0, bb[1] + y0, pts))
    order = sorted(range(len(ims)), key=lambda i: -ims[i].height); x = y = rh = 0; pos = {}; SW = spec.get('sheet', 1280)
    for i in order:
        w, h = ims[i].size
        if x + w + 1 > SW: x = 0; y += rh + 1; rh = 0
        pos[i] = (x, y); x += w + 1; rh = max(rh, h)
    sheet = Image.new('RGBA', (max(pos[i][0] + ims[i].width for i in pos), y + rh)); frames = []; clips = {}
    for i, im in enumerate(ims): c, dx, dy, pts = meta[i]; sheet.paste(im, pos[i]); frames.append([*pos[i], *im.size, dx, dy, round(pts['tip'][0]), round(pts['tip'][1])]); clips.setdefault(c, []).append(i)
    clips['ko'] = [clips['hurt'][0], clips['fall'][0], clips['kneel'][0], clips['fall'][1], clips['down'][0]]; g = meta[0][3]; f = os.path.join(out, name + '.json')
    man = json.load(open(f)) if os.path.exists(f) else dict(name=name)
    man.update(name=name, scale=2, frames=frames, clips=clips, holdRot=moves.HOLD, swingRot=moves.SWING, fps=8, body=dict(top=round(-g['crown'][1]), w=spec.get('w', round(50 * k)), cx=round(g['chest'][0]), cy=round(-g['chest'][1])))
    man['points'] = {n: [round(v) for v in g[n]] for n in ('tip', 'hand', 'head', 'chest', 'eye')}
    if man.get('rigPoints') : man['rigPoints'] = {**man['rigPoints'], **{a: man['points'][b] for a, b in dict(face='eye', chest='chest', grip='hand', crown='head', tip='tip').items() if a in man['rigPoints'] and not isinstance(man['rigPoints'][a][0], list)}}
    if spec.get('glow'): man['glow'] = spec['glow']
    por, man['eyes'] = portrait(spec); por.save(os.path.join(out, name + '_por.png'), optimize=True); os.makedirs(out, exist_ok=True)
    sheet.save(os.path.join(out, name + '.png'), optimize=True); json.dump(man, open(f, 'w'), separators=(',', ':'))
    print('%-14s %d frames %s %d KB' % (name, len(frames), sheet.size, os.path.getsize(os.path.join(out, name + '.png')) // 1024), flush=True)

KEYS = (0, 8, 9, 14, 15, 16, 17, 18, 21, 23, 24, 25, 26, 27, 28, 30, 32, 38, 41)      # a look at the poses without baking them all
def peek(name, path, part=(0, 1), keys=KEYS):
    """python bake.py peek name out.png : the key frames on one picture"""
    spec = cast.CAST[name]; k = spec.get('k', 1.25); C = frames_of(spec); cells = []
    for i in keys[part[0]::part[1]]:
        c, P, t = C[i]; im, (x0, y0), _ = shoot(build(spec, {**P, **spec.get('tune', {}).get(c, {})}, t), k, spec.get('rim')); im.save('%s.%02d_%d_%d.png' % (path, i, x0 + 1000, y0 + 1000))

if __name__ == '__main__' and sys.argv[1:2] == ['peek']: peek(sys.argv[2], sys.argv[3], tuple(map(int, sys.argv[4].split('/'))) if len(sys.argv) > 4 else (0, 1), KEYS if len(sys.argv) < 6 else tuple(map(int, sys.argv[5].split(','))))
elif __name__ == '__main__':
    out = os.environ.get('ATELIER_OUT', OUT)
    for n in sys.argv[1:] or cast.CAST: bake(n, out)
