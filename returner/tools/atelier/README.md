# The atelier: characters modelled in 3D, inked as pixel art
Each character is a posed 3D figure (`geo.py` shapes, `body.py` skeleton, `beast.py` for four legs), rendered in
light passes by Blender (`bpy`) and turned into pixel art by `ink.py` (hand-picked colour ramps, ink lines, rim light).

    python3 -m venv bl && bl/bin/pip install bpy pillow numpy scipy openexr
    ATELIER_THREADS=1 ATELIER_OUT=/some/dir bl/bin/python bake.py selene      # one 43-frame sheet + portraits, about a minute
    python3 install.py /some/dir selene                                       # into assets/units, and the shared files

`heroes.py` and `folk.py` hold the figures, `moves.py` the fighting styles, `cast.py` who uses which.
Units not listed in `cast.py` still come from `tools/forge`.

## Cutscene shots

`storyboard.py` lists every close shot (who, pose, camera); `python shots.py <out> [names]` films them from the same
figures into strips that go in `assets/shots/`. `js/shots.js` cuts them together over the painted lands.
