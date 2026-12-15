# Bakes a character into the game's files: one trimmed sprite atlas (art pixels; the game draws it
# 2x), a manifest (frames, clips, body points), and a portrait strip (card, turn, panel).
#   python3 export.py [name ...]        (no names: everyone in cast.CAST)
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from forge import *
import kit, stances

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'units')
CANVAS = dict(W=520, H=370, ox=240, gy=318, k=1.38)

def draw(spec, P, ph, cvs):
    cv = Cv(cvs['W'], cvs['H']); cv.frame(cvs['ox'], cvs['gy'], cvs['k'])
    builder = spec.get('builder') or kit.figure
    f = builder(cv, spec, P, ph)
    im = render(cv, scale=1, **spec.get('render', {}))
    pts = {k: (v[0] * cvs['k'], v[1] * cvs['k']) for k, v in f.points.items()}
    return im, pts

def clips_for(spec):
    """the frames of a humanoid: [(clip, pose, cloth phase)] in atlas order"""
    S = spec.get('poses') or stances.STANCES[spec['stance']]
    k = spec.get('canvas', CANVAS)['k']
    g = S['guard']; out = []
    for P, a in stances.idle_cycle(S, 8, k, spec.get('bob', 0.75)): out.append(('idle', P, a))
    out += [('hold', S['wind'], 1.0), ('hold', stances.mix(g, S['wind'], 0.55), 0.5), ('hold', S['back'], 5.1), ('hold', dict(S['hit'], sway=-0.3), 4.1)]
    out += [('swing', dict(S['swing'], smear=S['smear_swing']) if S.get('smear_swing') else S['swing'], 2.2),
            ('swing', dict(S['hit'], smear=S['smear_hit'], glow=170) if S.get('smear_hit') else dict(S['hit'], glow=170), 3.0)]
    out += [('cast', dict(stances.mix(g, S['cast'], 0.6), glow=150), 0.8), ('cast', dict(S['cast'], glow=200), 1.6), ('cast', dict(S['cast'], glow=235, sway=0.8), 2.6)]
    out += [('hurt', S['hurt'], 2.0), ('dash', S['dash'], 3.0), ('block', S['block'], 0.4), ('kneel', S['kneel'], 1.0), ('down', S['down'], 0.0)]
    return out + stances.motion_clips(S)

def glowhex(spec):
    if spec.get('glowhex'): return spec['glowhex']
    g = spec.get('pal', {}).get('glow', 'cyan'); c = kit.GLOWC.get(g) if isinstance(g, str) else None
    return '#%02x%02x%02x' % c if c else None

HOLD_ROT = [-1.25, -0.6, 0.0, 0.35, 0.8]         # the weapon turn each hold frame stands for (wind, half, guard, back, hit)

def bake(name, spec, out=OUT, verbose=True):
    cvs = spec.get('canvas', CANVAS)
    seq = spec['clips'](spec) if spec.get('clips') else clips_for(spec)
    ims, metas = [], []
    for clip, P, ph in seq:
        im, pts = draw(spec, P, ph, cvs)
        sink = cvs['gy'] + spec.get('sink', 14)                # nothing reaches far under the floor: a planted blade stops in it
        if sink < cvs['H']:
            a = np.array(im); a[sink:] = 0; im = Image.fromarray(a, 'RGBA')
        bb = im.getbbox()
        if bb is None: bb = (0, 0, 1, 1)
        if bb[0] <= 0 or bb[1] <= 0 or bb[2] >= cvs['W'] or bb[3] >= cvs['H']:
            print('  WARNING %s: a %s frame touches the canvas edge (%s): give the spec a larger canvas' % (name, clip, bb))
        ims.append(im.crop(bb)); metas.append(dict(clip=clip, dx=bb[0] - cvs['ox'], dy=bb[1] - cvs['gy'], pts=pts))
    # pack in rows (shelf packing), widest sheet 1024
    order = sorted(range(len(ims)), key=lambda i: -ims[i].height)
    x = y = rowh = 0; pos = {}; SW = 1024
    for i in order:
        w, h = ims[i].size
        if x + w + 1 > SW: x = 0; y += rowh + 1; rowh = 0
        pos[i] = (x, y); x += w + 1; rowh = max(rowh, h)
    SH = y + rowh; SWu = max(pos[i][0] + ims[i].width for i in pos)
    sheet = Image.new('RGBA', (SWu, SH), (0, 0, 0, 0))
    frames = []; clips = {}
    for i, im in enumerate(ims):
        sheet.paste(im, pos[i]); m = metas[i]; tip = m['pts'].get('tip', (0, 0))
        frames.append([pos[i][0], pos[i][1], im.width, im.height, m['dx'], m['dy'], round(tip[0]), round(tip[1])])
        clips.setdefault(m['clip'], []).append(i)
    # the fall as one clip: hurt, half-kneel, kneel, half-down, down
    if 'fall' in clips and 'kneel' in clips and 'down' in clips and 'hurt' in clips:
        clips['ko'] = [clips['hurt'][0], clips['fall'][0], clips['kneel'][0], clips['fall'][1], clips['down'][0]]
    g = metas[0]['pts']                                    # body points from the first idle frame
    # the body's box: the idle frame without its cape and weapon is not known, so measure from points
    head = g.get('head', (0, -100)); chest = g.get('chest', (0, -60))
    body = spec.get('body_box') or dict(top=round(-head[1] + 15 * cvs['k']), w=round(46 * cvs['k'] * spec.get('build', {}).get('bulk', 1.0)), cx=round(chest[0]), cy=round(-chest[1]))
    man = dict(name=name, scale=2, frames=frames, clips=clips, holdRot=HOLD_ROT if 'hold' in clips else None, body=body,
               points={k: [round(v[0]), round(v[1])] for k, v in g.items()}, glow=glowhex(spec), fps=spec.get('fps', 7))
    man.update(spec.get('extra', {}))
    os.makedirs(out, exist_ok=True)
    sheet.save(os.path.join(out, name + '.png'), optimize=True)
    json.dump(man, open(os.path.join(out, name + '.json'), 'w'), separators=(',', ':'))
    por = portrait(name, spec); man['eyes'] = portrait.eyes
    por.save(os.path.join(out, name + '_por.png'), optimize=True)
    json.dump(man, open(os.path.join(out, name + '.json'), 'w'), separators=(',', ':'))
    if verbose: print('%-18s %3d frames  sheet %dx%d  %d KB' % (name, len(frames), SWu, SH, os.path.getsize(os.path.join(out, name + '.png')) // 1024))
    return man

# ---- portraits ------------------------------------------------------------------------------------
def bust(spec, k=2.9, W=160, H=160):
    """the character's head and shoulders, drawn larger (the same parts, more pixels, thicker lines)"""
    if spec.get('portrait'): return spec['portrait'](spec, k, W, H)
    sp = dict(spec); sp['weapon'] = None; sp.pop('mid', None)
    P = dict(hip=(0, -41), lean=5, footF=(14, -4), footB=(-14, -4), head=0, grip=(2, -20), wang=90, lead=None, off=(4, -18), sway=0.25, bust=1)
    cv = Cv(W, H); cv.ps = k / 1.38
    b = spec.get('build', {}); neck_y = -41 - b.get('torso', 28)
    cv.frame(W * 0.46, H * 0.66 - neck_y * k, k)
    f = (spec.get('builder') or kit.figure)(cv, sp, P, 0.9)
    eye = cv.T(f.points.get('eye', f.points.get('head', (0, -80))))
    return render(cv, scale=1, **spec.get('render', {})), eye

def backdrop(w, h, c0, c1, seed=3):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.clip((yy / h) * 0.8 + (xx / w) * 0.25 + 0.06 * vnoise(xx / 9, yy / 9, seed), 0, 1)
    t = np.floor(t * 5) / 5
    a = np.array(c0, np.float32); b = np.array(c1, np.float32)
    img = a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None]
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = img.astype(np.uint8); out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')

def portrait(name, spec):
    b, eye = bust(spec)
    bg0, bg1 = spec.get('bg', ((44, 34, 74), (22, 16, 40)))
    edge = spec.get('edge', (232, 160, 130))
    strip = Image.new('RGBA', (110 + 92 + 81, 110), (0, 0, 0, 0))
    def cut(w, h, zoom, cx=0.5, cy=0.47):
        cw, ch = int(w / zoom), int(h / zoom); x0 = int(b.width * cx - cw / 2); y0 = int(b.height * cy - ch / 2)
        c = b.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.NEAREST)
        p = backdrop(w, h, bg0, bg1); p.alpha_composite(c); return p
    card = cut(110, 110, 1.0); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, 109, 109], outline=(20, 14, 34)); d.rectangle([1, 1, 108, 108], outline=edge); d.rectangle([2, 2, 107, 107], outline=(20, 14, 34))
    for (x, y) in [(1, 1), (108, 1), (1, 108), (108, 108)]: d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=edge)
    strip.paste(card, (0, 0))
    strip.paste(cut(92, 75, 1.0, cy=0.40), (110, 0))
    strip.paste(cut(81, 72, 1.0, cy=0.40), (202, 0))
    # where the eyes are on the card (the technique cut-in shows them, enormous)
    ex, ey = eye[0] - (int(b.width * 0.5 - 55)), eye[1] - (int(b.height * 0.47 - 55))
    portrait.eyes = [int(max(0, min(30, ex - 52))), int(max(0, min(80, ey - 15))), 80, 30]
    return strip

if __name__ == '__main__':
    import cast
    names = sys.argv[1:] or list(cast.CAST)
    for n in names: bake(n, cast.CAST[n])
    # the index: everyone who has a sheet
    have = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f not in ('index.json', 'all.json', 'portraits.json'))
    json.dump(have, open(os.path.join(OUT, 'index.json'), 'w'))
    # every manifest in one file, so a page loads (and a host stores) one file instead of a hundred
    allm = {n: json.load(open(os.path.join(OUT, n + '.json'))) for n in have}
    json.dump({'index': have, 'units': allm}, open(os.path.join(OUT, 'all.json'), 'w'), separators=(',', ':'))
