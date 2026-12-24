# The launch trailer (41.5 s, 1920x1080, 60 fps, 120 BPM)

Everything on screen is the running game (version 25, commit `86860121`), filmed frame by frame. No game code or art is changed for it.
The score and the blows are made by the scripts here; no outside footage, music or fonts.

- `shots.js`: every take, with the inputs that play it and the cameras that film it. A take repeats exactly, so several cameras of one
  fight cut together. `plates.js`: the bell tower behind the title. `shoot.js`: the frame-exact camera (uses `../cap.js`).
- `edl.py`: the edit list on the beat grid (1 beat = 0.5 s = 30 frames). Each blow, landing or strike is pinned to a beat.
- `comp.py`: cuts, letterbox and a short kick on blows for the free-camera shots; the shots with the HUD are left as the game draws them,
  no grade, no shake. The title and the studio card.
- `synth.py`, `mix.py`: the score. `sound.py`: score + the takes' own game sound + the designed blows -> `trailer.wav`, and the same
  without the score -> `trailer_nomusic.wav`, for a licensed track.
- `check.py`: flash safety, black stretches, cuts on the beat, loudness. `vsheet.py`: a contact sheet from the finished video.

To make it again, copy this folder to an empty work folder and `cap.js` to the folder above it:

```sh
git archive 86860121 bellmourn | tar x -C /path/to/site   # then, inside /path/to/site: python3 -m http.server 8797
export NODE_PATH=$(npm root -g)
(cd <repo>/bellmourn && node tools/trailer/epic/font.js)  # writes font.json; put it in the work folder
mkdir -p snd && python3 synth.py && python3 mix.py snd/score.wav
python3 edl.py && ./film.sh hd 3 0.1                      # films everything but the title plate (about ten minutes, 3 GB)
mkdir -p hd/dawnp && echo 0.1 > hd/dawnp/from.txt && FROM=0.1 TO=3.4 node shoot.js plates.js#dawnp hd/dawnp
python3 sound.py && ./render.sh out.mp4 && python3 check.py out.mp4 full
```

Needs ffmpeg, Playwright's Chromium, and Python with numpy, scipy and opencv.

How the shots were made, plainly: the inputs are scripted and the hero cannot die; the enemies and bosses are placed, and a boss is told
which of its own moves to use and when; its damage, speed and effects are the game's. Shots with the HUD use the game's own camera, 1.2 to 1.55
times closer than on a normal screen. All shots are filmed with the game's Reduce Flashing setting on.
