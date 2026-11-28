# Raw footage tools

Records the real game, frame by frame, into MP4 files with the game's own sound. Nothing is edited: no cuts
inside a take, no added text, no trailer music.

How it works: the page runs on a virtual clock. Each recorded frame advances the game by exactly 1/60 s, is
grabbed from the canvas and piped into ffmpeg; the sound is rendered offline on the same clock and muxed in.
So the footage is 60 fps with correct animation speed however slow the machine is.

## Needs

Node 18+, `npm i -g playwright` (and `npx playwright install chromium`), ffmpeg on the PATH, and the game served
locally:

```sh
cd <repo root> && python3 -m http.server 8790 --bind 127.0.0.1
```

## Record

```sh
cd bellmourn/tools/footage
./run.sh ~/bellmourn-footage 2                 # every take, 2 at a time; run again to resume
./run.sh ~/bellmourn-footage 2 boss- warden-   # only takes whose names start with these
GPU=1 ./run.sh ~/bellmourn-footage 2           # on a computer with a graphics card (much faster; untested here)
node audio.js ~/bellmourn-footage/audio        # the sound effects, music and ambience as WAV
```

One take by hand: `NODE_PATH=$(npm root -g) node rec.js takes.js#boss-gaoler out/`.
`SMALL=1 EVERY=6` gives a quick low-resolution look at a take before recording it properly; `CRF=17` raises the
quality (and the file size; the default is 20).

On the software renderer (no graphics card) a 1080p frame takes about a third of a second, so a minute of
footage takes about twenty minutes to record.

## The takes (`takes.js`)

| Names | What |
|---|---|
| `scene-*` | every cutscene, one clip each, lines held long enough to read |
| `boss-*` | every boss entrance, from its first frame to the fight's first seconds |
| `warden-*` | each warden on the choosing screen |
| `title-screen`, `route-map` | the title and the route map |
| `g01-*` … `g17-*` | stretches of real play (the autoplayer, HUD on) for the gameplay reel, in order |

Add a take by adding an entry: `query` is the game's debug URL (`level=`, `hero=`, `boss=1&bossType=`), `max` the
longest it may run, `until` ends it early, `setup`/`pre` run in the page.
