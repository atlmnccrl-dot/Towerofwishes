# The 2026 trailer (77.6 s, 1920x1080, 60 fps, 150 BPM)

Everything on screen is the running game, filmed frame by frame. The score, the type and the edit are made by the scripts here; no outside footage, music or fonts.

- `shots.js`: every take. Three kinds: staged scenes built with the game's cutscene tools; live fights played by the game's own test player and filmed with a free camera (`fight`, `war`); and real play with the game's own camera and HUD (`play`, `bossplay`).
- `edl.py`: the edit list on the beat grid (1 beat = 0.4 s = 24 frames).
- `synth.py`, `mix.py`: the score, synthesised part by part, then mixed. `sound.py`: score + the takes' own game sound, to -13 LUFS.
- `comp.py`: cuts, letterbox, type, shakes, grade, a flash limiter. `check.py`: flash safety, cuts on the beat, black stretches, loudness.

To make it again, in an empty work folder holding a copy of these files (`cap.js` one folder up):

```sh
python3 -m http.server 8795          # from the repo root, in another shell (or set BASE)
export NODE_PATH=$(npm root -g)
node font.js                         # run inside the repo copy; writes font.json
mkdir -p snd && python3 synth.py && python3 mix.py snd/score.wav
python3 edl.py && ./film.sh hd 3 0.1 # about ten minutes, 3-4 GB of frames
python3 sound.py && ./render.sh bellmourn_trailer.mp4 && python3 check.py bellmourn_trailer.mp4 full
```

Needs ffmpeg, Playwright's Chromium, and Python with numpy, scipy and opencv.

Honest limits: the picture uses the finer pixel size that is not yet in the published build; The First Shepherd (Athoth) is only in the separate test build; "TWENTY-SIX BOSSES" counts him.
