# Difumina la franja de cabecera del ecógrafo (nombre, documento, fecha) en un video, siguiendo la pantalla
# con SIFT + homografía respecto a un fotograma de referencia. Uso: anon_video.py in.MOV ref.png out.mp4
import sys, subprocess, numpy as np, cv2
src, refp, out = sys.argv[1:4]
W, H = 720, 1280
ref = cv2.imread(refp); g0 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
sift = cv2.SIFT_create(nfeatures=2500)
k0, d0 = sift.detectAndCompute(g0, None)
# polígono de cabecera en coordenadas del fotograma de referencia (según el video: y0..y1)
Y0, Y1 = [int(v) for v in sys.argv[4:6]]
poly = np.float32([[-400, Y0], [1600, Y0], [1600, Y1], [-400, Y1]]).reshape(-1, 1, 2)
bf = cv2.BFMatcher()
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-map', '0:v:0', '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
frames = []; Hs = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); frames.append(f)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); k, d = sift.detectAndCompute(g, None); Hm = None
    if d is not None and len(k) > 20:
        m = [a for a, c in (x for x in bf.knnMatch(d0, d, k=2) if len(x) == 2) if a.distance < 0.72 * c.distance]
        if len(m) >= 15:
            A = np.float32([k0[x.queryIdx].pt for x in m]); B = np.float32([k[x.trainIdx].pt for x in m])
            Hh, mask = cv2.findHomography(A, B, cv2.RANSAC, 4.0)
            if Hh is not None and mask.sum() >= 15 and 0.3 < abs(np.linalg.det(Hh[:2, :2])) < 4: Hm = Hh
    Hs.append(Hm)
n = len(frames); ok = [i for i, h in enumerate(Hs) if h is not None]
print('frames', n, 'con homografía', len(ok), flush=True)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '27', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
nfail = 0; sin = []
for i, f in enumerate(frames):
    Hm = Hs[i]
    if Hm is None:  # vecino más cercano a ≤ 6 fotogramas
        c = [j for j in ok if abs(j - i) <= 30]
        if c: Hm = Hs[min(c, key=lambda j: abs(j - i))]
    if Hm is None:  # sin pantalla localizable (p. ej. solo la mano y el paciente): se deja igual; se revisa aparte
        nfail += 1; sin.append(i)
    else:
        p = cv2.perspectiveTransform(poly, Hm).astype(np.int32)
        mask = np.zeros((H, W), np.uint8); cv2.fillPoly(mask, [p], 255); mask = cv2.dilate(mask, np.ones((31, 31), np.uint8))
        s = cv2.resize(f, (24, 43), interpolation=cv2.INTER_AREA); pix = cv2.resize(s, (W, H), interpolation=cv2.INTER_NEAREST)
        f = np.where(mask[:, :, None] > 0, pix, f)
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); print('sin pantalla (sin tocar)', nfail, 'rangos', sin[:1], sin[-1:], 'primeros ok', ok[:1], 'ultimo ok', ok[-1:], flush=True)
