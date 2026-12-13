# The cast: every character as a kit spec (palettes and parts) and a stance.
from kit import *

def P(**kw): return kw

ISOLDE = dict(stance='pole', glow='cyan',
    pal=P(armor='slate', cloth='teal', trim='trim', skin='skin', hair='hwhite', steel='steel', leather='leather', suit='suit', glow='cyan'),
    cape=('cloak', P(pal='cloth')), hair='mane', body=('plate', P(emblem='moon')), tail=(True, P(pal='cloth')), tabard=(True, P(pal='cloth')),
    weapon=('glaive', {}), collar=('scarf', P(pal='cloth')), arms='plate', pauldron='lames', legs='greaves', face=P(eye='cyan', glow=True))

RONAN = dict(stance='sword', glow='glowred',
    pal=P(armor='night', cloth='crimson', trim='trim', skin='skintan', hair='hblack', steel='steel', leather='leather', suit='suit', legs='night', boot='leather', sleeve='night', glove='leather', glow='glowred', eye='hbrown'),
    cape=('cloak', P(pal='cloth', L=0.82, teeth=11, seed=31)), hair='spiky', body=('leather', {}), flaps=P(pal='armor'),
    weapon=('sword', P(L=60, wide=2.7)), collar=('scarf', P(pal='cloth', big=1.45, tail=True)), arms='sleeve', pauldron='pad', legs='boots', kneepad=False,
    face=P(eye='eye', skin='skin'), belt=P(pouch=True))

# Ronan with Skybreaker (if he bought it from the merchant): the gold blade
RONAN_SKY = dict(RONAN, glow='glowgold', pal=dict(RONAN['pal'], glow='glowgold', blade='gold'), weapon=('sword', P(L=66, wide=3.2, glow=True, blade='blade', guard=8)))

LYS = dict(stance='staff', glow='cyan',
    pal=P(armor='navy', robe='navy', coat='bone', cloth='bone', trim='trim', skin='skinlilac', hair='hwhite', steel='steel', leather='leather', suit='suit', sleeve='bone', boot='leather', wood='wood', glow='cyan', fur='fur'),
    hair='long', body=('robe', {}), skirt=P(pal='robe', open_coat='coat'), weapon=('staff', P(head='ring')), collar=('fur', P(pal='fur', size=0.8)),
    arms='wide', pauldron=None, legs='feet', hand='bare', face=P(eye='glowwhite', glow=True), belt=P(pouch=False),
    build=P(bulk=0.9, shoulders=0.9))

BAIRD = dict(stance='shield', glow='glowgold',
    pal=P(armor='iron', cloth='wine', trim='trim', skin='skintan', hair='hbrown', steel='steel', leather='leather', suit='suit', shield='violet', fur='furtan', wood='wood', glow='glowgold', eye='hbrown'),
    cape=('cloak', P(pal='cloth', L=0.62, flow=0.35, shreds=False, teeth=5)), hair='short', body=('heavy', {}), tail=(True, P(pal='cloth', L=0.8)), tabard=(True, P(pal='cloth', L=0.72, point=False)),
    weapon=('mace', P(head='flange')), collar=('fur', P(pal='fur', size=1.15)), arms='plate', pauldron='round', legs='greaves',
    face=P(eye='eye', beard='hair'), mid=[lambda f: shield_kite(f, size=1.12)],
    build=P(bulk=1.22, shoulders=1.25, head=1.3, torso=29))

SELENE = dict(stance='twin', glow='glowviolet',
    pal=P(armor='night', cloth='violet', trim='trim', skin='skin', hair='hviolet', steel='steel', leather='leather', suit='suit', legs='night', boot='leather', sleeve='night', glove='leather', glow='glowviolet'),
    cape=('cloak', P(pal='cloth', L=0.74, teeth=6, seed=47, shreds=False)), hair='long', body=('leather', {}), flaps=P(pal='cloth'),
    weapon=('dagger', P(L=30, curve=0.5)), collar=('hood', P(pal='cloth')), arms='sleeve', pauldron='pad', legs='boots',
    face=P(eye='glowviolet'), belt=P(pouch=True), build=P(bulk=0.92, shoulders=0.92),
    behind=[])

CAST = dict(isolde=ISOLDE, ronan=RONAN, ronan_sky=RONAN_SKY, lys=LYS, baird=BAIRD, selene=SELENE)

# every other file named cast_<something>.py beside this one adds its own CAST (one file per region,
# so regions can be drawn side by side without touching each other's files)
import glob, importlib, os, sys
_here = os.path.dirname(os.path.abspath(__file__))
if _here not in sys.path: sys.path.insert(0, _here)
for _f in sorted(glob.glob(os.path.join(_here, 'cast_*.py'))):
    try: _m = importlib.import_module(os.path.basename(_f)[:-3])
    except Exception as _e:                                    # a region file that is being written must not stop the others
        print('  (skipped %s: %s)' % (os.path.basename(_f), _e), file=sys.stderr); continue
    for _k, _v in getattr(_m, 'CAST', {}).items():
        if _k in CAST: print('  (two characters are both named %s; kept the first, skipped %s)' % (_k, os.path.basename(_f)), file=sys.stderr); continue
        CAST[_k] = _v
