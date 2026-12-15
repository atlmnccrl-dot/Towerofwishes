"""Every unit's portrait strip (assets/units/<id>_por.png, 283x110: card, turn face, panel face) packed
into one atlas, so the published game carries one file instead of one per unit.
  python3 tools/pack_portraits.py      -> assets/units/portraits.png + portraits.json {id: [x, y]}"""
import json, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'units')
names = sorted(f[:-8] for f in os.listdir(D) if f.endswith('_por.png'))
SW, SH, PER = 283, 110, 8
rows = (len(names) + PER - 1) // PER
atlas = Image.new('RGBA', (SW * PER, SH * rows), (0, 0, 0, 0)); idx = {}
for i, n in enumerate(names):
    x, y = (i % PER) * SW, (i // PER) * SH
    atlas.paste(Image.open(os.path.join(D, n + '_por.png')).convert('RGBA'), (x, y)); idx[n] = [x, y]
atlas.save(os.path.join(D, 'portraits.png'), optimize=True)
json.dump(idx, open(os.path.join(D, 'portraits.json'), 'w'), separators=(',', ':'))
print(len(names), 'portraits ->', atlas.size)
