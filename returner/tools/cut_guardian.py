"""Cut the Act II cast out of the second reference (art_source/ref_guardian.png): the Ancient
Guardian and the party seen from behind (Ronan, Lys, Baird, Selene). Same method as
cut_characters.py (rembg isnet-general-use, keep the large connected parts).
Writes art_source/cut2/<name>.png.   Run: python3 tools/cut_guardian.py [names]
"""
import os, sys
import numpy as np
from PIL import Image
from rembg import remove, new_session
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_characters import clean

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'art_source', 'ref_guardian.png')
OUT = os.path.join(ROOT, 'art_source', 'cut2')

BOXES = {
    'guardian': (100, 90, 940, 572),
    'ronan_b':  (880, 505, 1172, 718),
    'lys_b':    (1196, 500, 1302, 662),
    'baird_b':  (1318, 492, 1408, 604),
    'selene':   (1436, 522, 1562, 698),
}

def main(names):
    im = Image.open(SRC).convert('RGB')
    os.makedirs(OUT, exist_ok=True)
    sess = new_session('isnet-general-use')
    for name in names:
        box = BOXES[name]
        rgba = remove(im.crop(box), session=sess, post_process_mask=True)
        arr = np.array(rgba)
        arr[..., 3] = clean(arr[..., 3], 0.01 if name == 'guardian' else 0.02)
        Image.fromarray(arr).save(os.path.join(OUT, name + '.png'))
        print(name, box, arr.shape, int((arr[..., 3] > 128).sum()))

if __name__ == '__main__':
    main(sys.argv[1:] or list(BOXES))
