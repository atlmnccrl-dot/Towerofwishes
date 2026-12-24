# the cut. beats at 150 BPM (0.4 s = 24 frames). clip: (start beat, length in beats, take, in-point s, options)
B = 0.4
CLIPS = [
 (0, 8, 'vista', 0.3, dict(fi=0.9, sg=0.9)), (8, 4, 'a1', 0.6, dict(sg=1.0)), (12, 4, 'a2', 0.35, dict(sg=1.0)),
 (16, 6, 't1', 0.3, dict(hit=1)), (22, 6, 't2', 0.35, dict(hit=1)), (28, 6, 't3', 0.35, dict(hit=1)), (34, 4, 'd', 0.3, dict(sg=0.6, zoom=0.05)), (38, 2, None, 0, {}),
 (40, 2, None, 0, dict(slam=1)),
 (42, 4, 'w_carmine', 1.35, dict(hit=1)), (46, 2, 'w_kestrel', 1.4, {}), (48, 2, 'w_vesper', 0.05, {}), (50, 2, 'w_bram', 1.0, {}), (52, 2, 'w_ash', 1.55, {}), (54, 2, 'w_hollis', 0.3, {}), (56, 2, 'w_wren', 0.8, {}), (58, 2, 'w_odran', 0.95, {}), (60, 2, 'w_isolde', 1.0, {}),
 (62, 4, 'g_fire', 0.9, dict(hud=1, hit=1)), (66, 3, 'g_frost', 1.6, dict(hud=1, calm=20, ev=0.86)), (69, 3, 'g_storm', 0.2, dict(hud=1)),
 (72, 2, None, 0, dict(slam=1)),
 (74, 3, 'f_king', 6.6, dict(hit=1)), (77, 3, 'f_ronin', 5.2, {}), (80, 2, 'f_pyre', 3.4, {}), (82, 3, 'f_founder', 1.6, {}), (85, 3, 'f_mother', 1.95, {}), (88, 2, 'f_silence', 2.0, {}), (90, 2, 'f_harbor', 9.8, {}), (92, 3, 'f_frost', 8.1, {}), (95, 2, 'f_clock', 9.9, {}), (97, 3, 'f_archon', 5.8, {}), (100, 4, 'f_athoth', 7.4, dict(zoom=0.05)),
 (104, 3, 'bell', 0.5, dict(hit=1, sg=0.5)), (107, 5, 'god1', 0.9, dict(sg=0.4, con=0.75, sat=1.3, ev=0.9)), (112, 4, 'god2', 0.5, dict(sg=0.4, con=0.8, sat=1.25, ev=0.86)), (116, 6, 'nine', 0.5, dict(sg=0.6, ev=1.9)), (122, 2, None, 0, {}),
 (124, 2, 'f_founder', 4.9, dict(hit=1)), (126, 1, 'f_king', 8.0, {}), (127, 1, 'w_kestrel', 2.1, {}), (128, 2, 'p_king', 9.95, dict(hud=1)), (130, 1, 'f_silence', 6.3, {}), (131, 1, 'w_ash', 0.6, {}), (132, 2, 'f_mother', 6.2, dict(calm=9)), (134, 1, 'f_ronin', 6.0, {}), (135, 1, 'w_odran', 0.05, {}), (136, 2, 'g_dawn', 0.4, dict(hud=1)), (138, 1, 'f_harbor', 8.3, {}), (139, 1, 'f_clock', 7.6, {}),
 (140, 1, 'f_found2', 6.3, dict(hit=1)), (141, 1, 'f_pyre', 9.4, {}), (142, 1, 'f_archon', 7.0, {}), (143, 1, 'w_hollis', 0.9, {}), (144, 1, 'f_frost', 9.2, {}), (145, 1, 'f_seraph', 8.3, {}), (146, 1, 'w_wren', 1.0, {}), (147, 1, 'f_athoth', 8.3, {}),
 (148, .5, 'f_founder', 2.3, {}), (148.5, .5, 'f_silence', 7.2, {}), (149, .5, 'w_carmine', 0.55, {}), (149.5, .5, 'f_mother', 2.6, {}), (150, .5, 'f_ronin', 9.0, {}), (150.5, .5, 'f_king', 10.1, {}), (151, .5, 'w_bram', 1.5, {}), (151.5, .5, 'f_clock', 10.3, {}),
 (152, .5, 'f_pyre', 4.4, {}), (152.5, .5, 'w_kestrel', 1.75, {}), (153, .5, 'f_found2', 7.2, {}), (153.5, .5, 'f_harbor', 6.3, {}), (154, .5, 'w_odran', 1.1, {}), (154.5, .5, 'f_founder', 3.3, {}), (155, .5, 'f_silence', 4.1, {}), (155.5, .5, 'f_archon', 3.3, {}),
 (156, 2.5, 'end1', 0.35, dict(hit=1, sg=0.5, con=0.75, sat=1.3, ev=0.9)), (158.5, 1.5, 'god2', 1.5, dict(sg=0.5, con=0.8, sat=1.25, ev=0.86)), (160, 4, 'end2', 0.27, dict(sg=0.5, white=0.55, con=0.75, sat=1.3, ev=0.9)),
 (164, 3, None, 0, {}), (167, 16, 'dawn', 0.1, dict(fi=1.6, sg=0.35, sun=1)), (183, 1.4, None, 0, {}),
 (184.4, 5.6, 'guest', 0.35, dict(sg=0.3, bars=1)), (190, 4, None, 0, {}),
]
if __name__ == '__main__':
    import collections, json, sys
    use = collections.defaultdict(lambda: [1e9, 0])
    end = 0
    for s, n, t, i, o in CLIPS:
        assert abs(s - end) < 1e-6, (s, end); end = s + n
        if t: use[t][0] = min(use[t][0], i); use[t][1] = max(use[t][1], i + n * B)
    print(end * B, 'seconds,', len([c for c in CLIPS if c[2]]), 'shots,', len(use), 'takes,', round(sum(b - a for a, b in use.values())), 's to film'); json.dump(use, open('use.json', 'w'))
