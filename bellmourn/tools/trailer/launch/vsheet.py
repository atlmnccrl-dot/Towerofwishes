# vsheet.py video out.png t0 t1 step cols width : a contact sheet straight from the rendered video
import sys, subprocess, numpy as np, cv2
v, o, a, b, st, c, w = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]), int(sys.argv[6]), int(sys.argv[7]); h = w * 9 // 16
r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(b - a), '-i', v, '-vf', f'fps={1 / st},scale={w}:{h}:flags=area,format=bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE).stdout
f = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3); n = len(f); im = np.zeros(((n + c - 1) // c * h, c * w, 3), np.uint8)
for i in range(n): q = f[i].copy(); cv2.putText(q, '%.2f' % (a + i * st), (3, 12), 0, .4, (0, 255, 255), 1); im[i // c * h:(i // c + 1) * h, i % c * w:(i % c + 1) * w] = q
cv2.imwrite(o, im)
