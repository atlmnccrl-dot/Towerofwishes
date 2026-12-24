# the cut, 120 BPM (a beat = 0.5 s = 30 frames). (start beat, beats, take, sync, options); sync = the take's second that lands on
# a beat: (take second, beat), or a plain in-point. hud = the game's own camera and HUD, left ungraded and unshaken
B = 0.5
RAW = [
 # 0-4 s: the hook
 (0, 2.5, 'hook_front', (1.517, 2), dict(hits=[(2, 1.0)])), (2.5, 1.5, 'hook_close', 1.767, {}), (4, 2, 'hook_crack', (2.633, 4.5), dict(hits=[(4.5, .8)])),
 (6, 1.5, 'hook_last', (3.933, 7), dict(hits=[(7, 1.0)])), (7.5, .5, None, 0, {}),
 # 4-10 s: Bellmourn
 (8, 4, 'city', 1.5, dict(fi=.7)), (12, 3, 'street', 0.5, {}), (15, 3, 'bellup', 2.7, {}), (18, 2, 'eyes', 0.25, {}),
 # 10-20.8 s: play
 (20, 1.5, 'gate_low', (0.25, 20.5), dict(hits=[(20.5, .5)])), (21.5, 3, 'gate_hud', (1.3, 23), dict(hud=1)), (24.5, 2.5, 'run_hud', 0.12, dict(hud=1)), (27, 4, 'brute_hud', (1.0, 28.5), dict(hud=1)),
 (31, 1.5, 'cross2_hud', 0.3, dict(hud=1)), (32.5, 2, 'bram_hud', (0.817, 33.5), dict(hud=1)), (34.5, 2, 'vesper_hud', 0.15, dict(hud=1)), (36.5, 1.75, 'horde_low', (0.9, 37.5), {}), (38.25, 3.25, 'horde_hud', 1.2, dict(hud=1)),
 # 20.8-31 s: three bosses
 (41.5, 2, 'worm_run', 0.12, {}), (43.5, 2.5, 'worm_up', (2.467, 45), dict(hits=[(45, 1.0)])), (46, 2, 'worm_counter', (4.517, 46.5), dict(hits=[(46.5, .6), (47.5, .5)])),
 (48, 2, 'pyre_low', 0.35, {}), (50, 3.5, 'pyre_high', (1.35, 51.5), dict(hits=[(51.5, .9)])),
 (53.5, 2, 'clock_low', 0.4, dict(ev=1.5)), (55.5, 2.5, 'clock_top', (1.35, 56), dict(hits=[(56, .5)])), (58, 1, 'clock_hit', (2.75, 58.75), dict(hits=[(58.75, .5)])),
 (59, 1, 'pyre_top', (1.35, 59.25), dict(hits=[(59.25, .7)])), (60, .5, 'worm_up', 4.32, {}), (60.5, 1.5, 'clock_hit', (3.6, 61), dict(hits=[(61, .9)])), (62, .5, None, 0, {}),
 # 31-35 s: the duel
 (62.5, 2.5, 'ronin_south', 0.15, dict(fi=.25)), (65, 1.5, 'ronin_hat', 0.38, dict(ev=1.0)), (66.5, 2, 'ronin_west', (1.483, 67.5), dict(hits=[(67.5, .5)])), (68.5, 2.5, 'ronin_after', 1.78, {}),
 (71, 2.5, None, 0, {}), (73.5, 6, 'dawnp', 0.15, dict(logo=1)), (79.5, 3.5, None, 0, dict(studio=1)),
]
CLIPS = [(s, n, t, (i[0] - (i[1] - s) * B) if isinstance(i, tuple) else i, o) for s, n, t, i, o in RAW]
if __name__ == '__main__':
    import json
    use = {}; end = 0
    for s, n, t, i, o in CLIPS:
        assert abs(s - end) < 1e-6, (s, end); end = s + n
        assert i >= -1e-6, (t, i)
        if t: u = use.setdefault(t, [1e9, 0]); u[0] = min(u[0], i); u[1] = max(u[1], i + n * B)
    print(end * B, 'seconds,', len([c for c in CLIPS if c[2]]), 'shots,', len(use), 'takes,', round(sum(b - a for a, b in use.values()), 1), 's to film'); json.dump(use, open('use.json', 'w'))
