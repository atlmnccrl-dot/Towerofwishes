# contact sheet: sheet.py out.png cols width dir... (every frame in each dir, labelled by its time)
import sys, os, glob
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ims = []
for d in sys.argv[4:]:
    for f in sorted(glob.glob(d + '/*.jpg')):
        im = Image.open(f).convert('RGB'); h = round(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
        dr = ImageDraw.Draw(im); lab = f"{os.path.basename(d)} {int(os.path.basename(f)[:5])/60:.2f}"; dr.rectangle((0, 0, 7 * len(lab), 11), fill=(0, 0, 0)); dr.text((2, 0), lab, fill=(255, 230, 120)); ims.append(im)
h = max(i.height for i in ims); rows = -(-len(ims) // cols); S = Image.new('RGB', (cols * w, rows * h))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out); print(out, S.size, len(ims))
