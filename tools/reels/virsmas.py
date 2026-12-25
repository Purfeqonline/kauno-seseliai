"""Tikras kadras virsta žaidimo pikseliais (arba atvirkščiai) – kvadratėlių banga. python3 tools/reels/virsmas.py [kruva pultelis stalas]
Pikseliniai paveikslėliai (Runware, 3 × 0,07 $) – /home/claude/reels/virsmai/*_st.png. Rezultatas – /home/claude/reels/tikri/v_<vardas>/."""
import cv2, numpy as np, os, subprocess, sys
V = '/home/claude/reels/virsmai/'; T = '/home/claude/reels/tikri/'; W, H, C = 1080, 1920, 40; GW, GH = W // C, H // C
def kam(im, cx, cy, w, W0=1080): k = im.shape[1] / W0; s = 1080 / (w * k); return cv2.warpAffine(im, np.float32([[s, 0, 540 - cx * k * s], [0, s, 960 - cy * k * s]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
def px(n, sot=1., sv=1.): a = cv2.resize(cv2.imread(V + n), (540, 960), interpolation=cv2.INTER_AREA).astype(np.float32); g = a.mean(2, keepdims=True); return cv2.resize(np.clip((g + (a - g) * sot) * sv, 0, 255), (W, H), interpolation=cv2.INTER_NEAREST)
def lyg(x, n): return cv2.resize(cv2.resize(x, (W // n, H // n), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
up = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
def banga(foto, P, ilgis, T1, TR, org, vardas, atgal=False, po=None):  # foto(t), P – pikselinis vaizdas arba funkcija; org – bangos pradžia
    R = np.random.default_rng(7); cy, cx = np.mgrid[0:GH, 0:GW]; D = np.hypot((cx + .5) * C - org[0], (cy + .5) * C - org[1]); TF = T1 + TR * (D / D.max()) ** .85 + R.uniform(-.09, .09, D.shape)
    K = [dict(x=org[0] + R.normal(0, 60), y=org[1] + R.normal(0, 40), vx=R.normal(0, 230), vy=R.uniform(-420, -80), t=T1 + R.uniform(0, .8), s=int(R.choice([8, 8, 16])), l=R.uniform(.5, 1.1)) for _ in range(54)]
    d = T + 'v_' + vardas; subprocess.run(['rm', '-rf', d]); os.makedirs(d)
    for i in range(int(ilgis * 30)):
        t = i / 30; f = foto(t).astype(np.float32); p = P(t) if callable(P) else P; a, b = (p, f) if atgal else (f, p); u = t - TF; x = a.copy()
        if t > T1 - .4:
            for l, r, s, n in [(-.26, -.17, a, 10), (-.17, -.09, a, 20), (-.09, -.03, a, 40), (-.03, .05, (a + b) / 2, 40), (.05, .12, b, 20), (.12, .19, b, 10)]:
                m = (u >= l) & (u < r)
                if m.any(): m = up(m); x = x * (1 - m) + lyg(s, n) * m
            m = up(u >= .19); x = x * (1 - m) + b * m; h = np.clip(1 - np.abs(u - .01) / .085, 0, 1) ** 1.5
            if h.any(): x = x + up(h) * np.float32([26, 92, 150]) * .62 + np.clip(cv2.resize(cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.3), (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)[..., None] * np.float32([14, 52, 92]) * .75
            for k in K:
                q = t - k['t']
                if 0 < q < k['l']:
                    X = int((k['x'] + k['vx'] * q) // 8 * 8); Y = int((k['y'] + k['vy'] * q + 160 * q * q) // 8 * 8); s = k['s']; z = 1 - q / k['l']
                    if 0 <= X < W - s and 0 <= Y < H - s: x[Y:Y + s, X:X + s] = x[Y:Y + s, X:X + s] * (1 - z) + np.float32([70, 170, 255]) * z
        if po: x = po(x, t)
        cv2.imwrite(f'{d}/{i + 1:04d}.jpg', np.clip(x, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print('v_' + vardas, int(ilgis * 30))
kd = lambda n, i: cv2.imread(f'{T}{n}/{int(np.clip(i, 1, len(os.listdir(T + n)))):04d}.jpg')
if __name__ == '__main__':
    w = sys.argv[1:] or ['kruva', 'pultelis', 'stalas']
    for k in ('miestas', 'audra', 'puga', 'vokas1'):  # judantys kadrai („Kling“) → 30 k/s
        if k in w: d = T + 'k_' + k; subprocess.run(['rm', '-rf', d]); os.makedirs(d); subprocess.run(['ffmpeg', '-v', 'error', '-i', f'/home/claude/reels/kling/{k}.mp4', '-vf', 'fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:.5', '-q:v', '2', d + '/%04d.jpg'], check=True); print(k, len(os.listdir(d)))
    if 'kruva' in w: banga(lambda t: np.clip(kam(kd('vokai', 690 + t * 60), 540, 850, 800).astype(np.float32) * 1.35, 0, 255), px('kr_st.png'), 3.6, .95, 1.1, (540, 300), 'kruva')
    if 'pultelis' in w:  # ekrane – „Ar pasiruošę kaltinti?“ (tikri.py kaltinimas); mygtuką spaudžia jau pikselinė ranka
        P = px('pu_st.png', .72, .95); q = np.int32([(3, 336), (1071, 337), (1057, 929), (17, 925)]); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, q, 255); m = (m > 0)[..., None]; k_ = lambda t: kd('kaltinimas', 125 + t * 28)
        def po(x, t):
            if 3.90 <= t < 4.02: x = cv2.warpAffine(x.astype(np.float32), np.float32([[1.02, 0, -10], [0, 1.02, -26]]), (W, H), flags=cv2.INTER_NEAREST); x = np.where(m, np.clip(x * 1.7 + 30, 0, 255), x)
            return x
        banga(k_, lambda t: np.where(m, k_(t).astype(np.float32), P), 4.1, .85, 1.15, (900, 1240), 'pultelis', po=po)
    if 'stalas' in w: banga(lambda t: cv2.resize(kd('daug2', 62 + max(0, t - 1.9) * 24), (W, H)), px('st_st.png'), 3.4, .85, 1.0, (560, 1080), 'stalas', atgal=True)
