"""Pack the author's voice and music uploads, and the game's own sound effects, into the files the game loads.

  python3 -I tools/pack_audio.py <packs dir> <music dir> <returner dir>

<packs dir> holds the extracted voice and sfx packs (never committed); <music dir> the four .m4a tracks.
Writes:
  assets/sfx/pack.mp3 + pack.json    every sound effect in one file (the game slices it on load)
  assets/voice/voice.mp3 + voice.json the battle voices, one actor per character (cue -> takes)
  assets/music/<name>.mp3             the music, loaded when first played

Casting: one recorded voice plays one character, never two. Packs from the same performer
(found by pitch) are not split across characters; only effort sounds and battle words are used.
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np

PACKS, MUSIC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
RATE = 44100

MP = 'Male_protagonist/Male protagonist/'
WA = 'Warrior_Voice_Pack/'
RP = 'RPG_Voice_Starter_Pack/RPG Voice Starter Pack/Type 1/'
HF = 'Rando_F_Voices_1/Rando F Voices 1/Healer Fairy Voice/'
GM = 'GenericMale_VoicePack/'
MA = 'Mage_Voice_Pack/'
OR = 'Orc_Voice_Pack/'
NS = 'Free_Natural_SFX_Pack/'

def find(rel):
    p = os.path.join(PACKS, rel)
    if os.path.exists(p): return p
    # the packs nest their folders differently: look for the file name under the pack
    top = rel.split('/')[0]; name = rel.split('/')[-1]
    for root, _, files in os.walk(os.path.join(PACKS, top)):
        if name in files: return os.path.join(root, name)
    raise SystemExit('missing ' + rel)

def many(base, names, ext='.wav'): return [base + n + ext for n in names]

VOICES = {
    # Ronan, the Basic Hero: the male protagonist pack
    'ronan': {
        'attack': many(MP, ['Hiyah 1', 'Hiyah 2', 'Hiyah 3', 'Hiyah 4', 'Punch 1', 'Kick 1']),
        'skill': many(MP, ['Grunt Ra 1', 'Grunt Ra 2', 'Grunt Ra 3', 'Grunt Ra 4']),
        'ult': many(MP, ['Grunt Ra 5', 'Kick 2']),
        'hurt': many(MP, ['Ouch 1', 'Ow 1', 'Grunt Oof 1', 'Grunt Oof 2', 'Grunt Oof 3']),
        'dodge': many(MP, ['Jump 1', 'Jump 2', 'Jump 3']),
        'ko': many(MP, ['Pained Death 1', 'Pained Death 2']),
        # cutscenes
        'gasp': many(MP, ['Grunt Oh 1', 'Grunt Oh 2', 'Grunt Oh 3']),
        'no': many(MP, ['No 1', 'No 2']),
        'hey': many(MP, ['Hey 1', 'Hey 2']),
    },
    # Baird, the Weak Knight: the warrior pack
    'baird': {
        'attack': many(WA, ['lightattack1', 'lightattack2', 'lightattack3', 'hut1', 'hut2']),
        'skill': many(WA, ['attack3', 'hup1', 'hup3']),
        'ult': many(WA, ['heavyattack1', 'crit1', 'crit3']),
        'guard': many(WA, ['defend1', 'defend2']),
        'hurt': many(WA, ['hit1', 'hit3', 'hit4', 'bleeding2']),
        'ko': many(WA, ['death1', 'death2', 'death3']),
        'win': many(WA, ['laugh1', 'laugh2']),
        # cutscenes
        'whoa': many(WA, ['whoa1', 'whoa2', 'surprised1']),
        'angry': many(WA, ['angry1', 'angry2']),
        'cheer': many(WA, ['excited1', 'excited2']),
    },
    # Lys, the Powerless Mage: RPG voice type 1 only
    'lys': {
        'attack': many(RP, ['attack1', 'attack2', 'attack3']),
        'skill': many(RP, ['hex', 'curse']),
        'heal': many(RP, ['heal', 'cure']),
        'hurt': many(RP, ['damaged1', 'damaged2', 'damaged3']),
        'dodge': many(RP, ['jump1', 'jump2', 'jump3']),
        'healed': many(RP, ['healed1', 'healed2', 'healed3']),
        'gasp': many(RP, ['damaged2']),
    },
    # Selene, the Eclipse Blade: the healer-fairy voice only
    'selene': {
        'join': many(HF, ['Lets Do This'], '.ogg'),
        'ult': many(HF, ['Ultimate Power 1', 'Ultimate Power 2'], '.ogg'),
        'hurt': many(HF, ['Damaged'], '.ogg'),
        'guard': many(HF, ['Not Afraid', 'Im Here'], '.ogg'),
        'cover': many(HF, ['Right Behind You'], '.ogg'),
        'win': many(HF, ['We Won'], '.ogg'),
    },
    # Varric, as the boss and as the guest: the generic male pack (Dan Bosley)
    'varric': {
        'attack': many(GM, ['Hiyah!_1', 'Hiyah!_2', 'Hiyah!_3', 'Yah!_1', 'Yah!_2']),
        'skill': many(GM, ['Hwah!_1', 'Hwah!_2', 'Hwah!_3', 'Hwah!_4']),
        'ult': many(GM, ['Heavy Swing_1', 'Heavy Swing_2', 'Heavy Swing_3']),
        'hurt': many(GM, ['Take Impact_1', 'Take Impact_2', 'Take Impact_3']),
        'ko': many(GM, ['Groaning_1', 'Groaning_2']),
        'taunt': many(GM, ['Ha haa!', 'Ha ha ha']),
        'hmm': many(GM, ['Hmm_1', 'Hmm_2']),
        'tense': many(GM, ['Tense_1', 'Tense_2']),
    },
    # the seven rulers of the old war, in the prologue: the mage pack (John Carroll, a voice of its own)
    'rulers': {
        'cast': many(MA, ['casting1', 'casting2', 'isummon1']),
        'laugh': many(MA, ['amused1', 'satisfied1']),
    },
    # the Cave Brute of the jungle: the orc pack
    'cave_brute': {
        'attack': many(OR, ['attack2', 'attack3', 'attack4', 'heavyattack1']),
        'hurt': many(OR, ['hit1', 'hit2', 'hit3', 'hit5']),
        'ko': many(OR, ['death1', 'death2', 'death3']),
    },
}

EXTRA_SFX = {   # natural sounds for the menus
    'found': many(NS, ['06-amethyst1', '07-amethyst2', '08-amethyst3']),
    'equip': many(NS, ['11-metallic1', '12-metallic2', '17-metallic3']),
    'buy': many(NS, ['18-keys1', '19-keys2']),
}
SFX = ['slash', 'slash_heavy', 'clang', 'parry', 'impact', 'impact_big', 'whoosh', 'dash', 'magic', 'charge', 'shatter', 'crack',
       'heal', 'ward', 'ui_move', 'ui_ok', 'ui_back', 'thud', 'boom', 'rumble', 'ting', 'drone_hit', 'bell', 'wind', 'riser', 'blade_hum']

MUSIC_OUT = {'awakening': 'The_Awakening_of_the', 'warfare': 'Divine_Warfare', 'commander': 'Commander_of_the_Dead', 'deep': 'Shadows_of_the_Deep'}

def load(path):
    with tempfile.NamedTemporaryFile(suffix='.wav') as t:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', str(RATE), '-sample_fmt', 's16', t.name], check=True)
        with wave.open(t.name) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

def trim(x, floor=0.025):
    pk = np.abs(x).max() or 1
    on = np.nonzero(np.abs(x) > pk * floor)[0]
    if not len(on): return x
    a, b = max(0, on[0] - int(0.01 * RATE)), min(len(x), on[-1] + int(0.04 * RATE))
    x = x[a:b].copy()
    f = int(0.006 * RATE); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return x

def level(x, target):
    pk = np.abs(x).max() or 1
    return x * (target / pk)

GAP = int(0.3 * RATE)

def pack(clips, mp3, js, kbps, key=lambda k: k):
    """clips: list of (name, samples). Writes one mp3 and a json of [start, dur] seconds per name."""
    parts, index, pos = [np.zeros(GAP, np.float32)], {}, GAP
    for name, x in clips:
        index.setdefault(name, []).append([round(pos / RATE, 4), round(len(x) / RATE, 4)])
        parts += [x, np.zeros(GAP, np.float32)]; pos += len(x) + GAP
    allx = np.clip(np.concatenate(parts), -1, 1)
    with tempfile.NamedTemporaryFile(suffix='.wav') as t:
        with wave.open(t.name, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((allx * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t.name, '-c:a', 'libmp3lame', '-b:a', kbps, mp3], check=True)
    with open(js, 'w') as f: json.dump(index, f, separators=(',', ':'))
    return pos / RATE

os.makedirs(os.path.join(OUT, 'assets/voice'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'assets/music'), exist_ok=True)

def pitch(x, r):
    # r < 1: slower and deeper (a different, larger throat)
    n = int(len(x) / r)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)

def crowd(files, voices, seed, spread):
    # many throats at once: the same takes at different pitches and moments, summed (no single voice stands out)
    rng = np.random.default_rng(seed)
    srcs = [trim(load(find(f))) for f in files]
    parts = []
    for i in range(voices):
        x = pitch(srcs[i % len(srcs)], rng.uniform(0.72, 1.12))
        parts.append((int(rng.uniform(0, spread) * RATE), x * rng.uniform(0.4, 1.0)))
    n = max(o + len(x) for o, x in parts)
    out = np.zeros(n, np.float32)
    for o, x in parts: out[o:o + len(x)] += x
    return out

# the Unreturned's things and the old war's monsters: the orc pack taken far down (a beast, not the Brute)
VOICES['beast'] = {'roar': many(OR, ['angry1', 'heavyattack2', 'angry3'])}
DEEP = {'beast'}

# voices: each character evened out to one loudness
vc = []
for who, cues in VOICES.items():
    for cue, files in cues.items():
        for rel in files:
            x = trim(load(find(rel)))
            if who in DEEP: x = pitch(x, 0.62)
            vc.append((who + '.' + cue, level(x, 0.8)))
d = pack(vc, os.path.join(OUT, 'assets/voice/voice.mp3'), os.path.join(OUT, 'assets/voice/voice.json'), '64k')
print('voices', len(vc), 'clips', round(d, 1), 's')

# sound effects: the game's own, untouched, plus the menu sounds
sc = [(n, load(os.path.join(OUT, 'assets/sfx', n + '.ogg'))) for n in SFX]
for n, files in EXTRA_SFX.items():
    for rel in files: sc.append((n, level(trim(load(find(rel))), 0.6)))
# armies: a charge's war cry and a line of soldiers falling (the orc pack, many pitches layered)
sc.append(('crowd_roar', level(crowd(many(OR, ['attack1', 'attack2', 'angry1', 'angry2', 'heavyattack1', 'heavyattack3']), 22, 7, 0.9), 0.7)))
sc.append(('crowd_fall', level(crowd(many(OR, ['death1', 'death2', 'death3', 'death5', 'nooo']), 12, 9, 1.4), 0.55)))
d = pack(sc, os.path.join(OUT, 'assets/sfx/pack.mp3'), os.path.join(OUT, 'assets/sfx/pack.json'), '96k')
print('sfx', len(sc), 'clips', round(d, 1), 's')

for out, stem in MUSIC_OUT.items():
    src = [f for f in os.listdir(MUSIC) if stem in f and f.endswith('.m4a')]
    if not src: raise SystemExit('missing music ' + stem)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(MUSIC, src[0]), '-vn', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '112k',
                    os.path.join(OUT, 'assets/music', out + '.mp3')], check=True)
    print('music', out)
