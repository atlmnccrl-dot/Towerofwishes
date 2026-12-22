"""Put baked sheets into the game and rebuild the shared files.
  python3 tools/atelier/install.py <baked dir> [names...]   -> assets/units, index.json, all.json, portrait atlas"""
import json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'assets', 'units'); SRC = sys.argv[1]
names = sys.argv[2:] or sorted(f[:-5] for f in os.listdir(SRC) if f.endswith('.json') and f not in ('index.json', 'all.json', 'portraits.json'))
for n in names:
    new = json.load(open(os.path.join(SRC, n + '.json'))); p = os.path.join(OUT, n + '.json'); old = json.load(open(p)) if os.path.exists(p) else {}
    lost = [k for k in old if k not in new and k != 'rigPoints']
    for k in lost: new[k] = old[k]                                                         # what the game sets by hand (glow and the like) stays
    if lost: print(n, 'keeps', lost)
    json.dump(new, open(p, 'w'), separators=(',', ':'))
    for e in ('.png', '_por.png'): shutil.copy(os.path.join(SRC, n + e), os.path.join(OUT, n + e))
have = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f not in ('index.json', 'all.json', 'portraits.json'))
json.dump(have, open(os.path.join(OUT, 'index.json'), 'w'))
json.dump({'index': have, 'units': {n: json.load(open(os.path.join(OUT, n + '.json'))) for n in have}}, open(os.path.join(OUT, 'all.json'), 'w'), separators=(',', ':'))
subprocess.check_call([sys.executable, os.path.join(HERE, '..', 'pack_portraits.py')]); print('installed', *names)
