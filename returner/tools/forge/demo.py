# Builds the sample unit's sheets and the demo GIF in the courtyard (docs/proposal/).
#   cd tools/forge && python3 demo.py
import json, os
from PIL import Image
import lancer
from forge import sheet
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..') + '/'
OUT = R + 'docs/proposal/'
BIG = dict(W=460, H=300, ox=180, gy=262)
idle = lancer.idle_frames(**BIG); atk = lancer.attack_frames(**BIG)
sheet(idle).save(OUT + 'sample_unit_idle.png'); sheet(atk).save(OUT + 'sample_unit_attack.png')
bg0 = Image.open(R + 'assets/bg/courtyard.png').convert('RGBA')
rigs = json.load(open(R + 'assets/chars/rigs.json'))
for k in ('lys', 'baird', 'ronan', 'varric'):
    im = Image.open(R + 'assets/chars/%s_body.png' % k).convert('RGBA'); h = rigs[k]['home']; f = rigs[k]['foot']
    bg0.alpha_composite(im, (h[0] - f[0], h[1] - f[1]))
fxm = json.load(open(R + 'assets/fx/fx.json'))
def fxframe(name, i):
    m = fxm[name]
    if i < 0 or i >= m['frames']: return None
    out = Image.new('RGBA', (m['w'], m['h']))
    for suffix in ('_glow', ''):
        p = R + 'assets/fx/%s%s.png' % (name, suffix)
        if os.path.exists(p): out.alpha_composite(Image.open(p).convert('RGBA').crop((i * m['w'], 0, (i + 1) * m['w'], m['h'])))
    return out.resize((m['w'] * m['scale'], m['h'] * m['scale']), Image.NEAREST)
at = (430, 800); org = (BIG['ox'] * 2, BIG['gy'] * 2); crop = (40, 330, 1040, 892)
def shot(spr, fx=()):
    bg = bg0.copy()
    refl = spr.transpose(Image.FLIP_TOP_BOTTOM); refl.putalpha(refl.getchannel('A').point(lambda v: int(v * 0.2)))
    bg.alpha_composite(refl, (at[0] - org[0], at[1] - (spr.height - org[1]) + 2))
    bg.alpha_composite(spr, (at[0] - org[0], at[1] - org[1]))
    for (name, i, x, y) in fx:
        f = fxframe(name, i)
        if f: bg.alpha_composite(f, (x - f.width // 2, y - f.height // 2))
    return bg.crop(crop).convert('RGB')
frames, dur = [], []
for rep in range(2):
    for f in idle: frames.append(shot(f)); dur.append(110)
hitx, hity = at[0] + int(121 * 1.38 * 2 * 0.95) + 30, at[1] - 30
for i, f in enumerate(atk):
    fx = [('shockwave_cyan', (i - 5) * 2, hitx, hity + 10), ('spark_cyan', (i - 5) * 2, hitx, hity - 10)] if i >= 5 else []
    frames.append(shot(f, fx)); dur.append(180 if i == 2 else 130 if i == 5 else 80)
for f in idle: frames.append(shot(f)); dur.append(110)
frames = [f.crop((110, 20, 910, 540)) for f in frames]
strip = Image.new('RGB', (800 * 6, 520))
for i, k in enumerate((0, 4, 18, 20, 21, 23)): strip.paste(frames[k], (i * 800, 0))
pal = strip.quantize(160, method=Image.MEDIANCUT, dither=Image.NONE)
q = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
q[0].save(OUT + 'sample_unit.gif', save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True, disposal=1)
print('saved', OUT)
