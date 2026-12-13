# quick looks while drawing: python3 look.py out.png name:pose [name:pose ...]
import sys
from PIL import Image
from forge import *
import kit, cast, stances

def shot(name, pose='guard', ph=0.6, W=300, H=190, ox=150, gy=176, k=1.38, scale=2):
    sp = cast.CAST[name]; S = stances.STANCES[sp['stance']]
    P = S[pose] if isinstance(pose, str) else pose
    if pose == 'swing' and S.get('smear_swing'): P = dict(P, smear=S['smear_swing'])
    if pose == 'hit' and S.get('smear_hit'): P = dict(P, smear=S['smear_hit'], glow=170)
    cv = Cv(W, H); cv.frame(ox, gy, k); kit.figure(cv, sp, P, ph)
    return render(cv, scale=scale)

if __name__ == '__main__':
    out = sys.argv[1]; ims = []
    for a in sys.argv[2:]:
        n, _, p = a.partition(':'); ims.append(shot(n, p or 'guard'))
    w = sum(i.width for i in ims); h = max(i.height for i in ims)
    s = Image.new('RGBA', (w, h), (58, 52, 84, 255)); x = 0
    for i in ims: s.alpha_composite(i, (x, 0)); x += i.width
    s.save(out); print('saved', out, s.size)
