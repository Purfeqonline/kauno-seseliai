"""Begalinis priartėjimas per žaidimo pasaulį: kiekviena vieta slypi ankstesnės vietos lange, kameroje ar ekrane.
Kadrai → /home/claude/reels/tikri/zumas/. python3 tools/reels/zumas.py [--foto]"""
import cv2, numpy as np, os, subprocess, sys
from multiprocessing import Pool
cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = ROOT + '/zaidimas/img/s/'; P = '/home/claude/reels/'; OUT = P + 'tikri/zumas/'; W, H = 1080, 1920
# (paveikslėlis, matomo vaizdo centras x, objektas, į kurį neriama: x0,y0,x1,y1 paveikslėlio dalimis, šviesumas)
V = [(S + 't_karo.webp', .60, (.6906, .4824, .7021, .551), 1.25), (S + 'c1_lobby.webp', .74, (.8387, .374, .850, .396), 1.35), (S + 'c1_admin.webp', .22, (.066, .36, .186, .56), 1.4), (S + 'c1_corridor.webp', .60, (.615, .435, .662, .60), 1.35), (S + 'c1_room2.webp', .60, (.664, .17, .766, .53), 1.4), (S + 'tr_taxi.webp', .56, (.494, .253, .603, .304), 1.6), (S + 'c1_sanciai.webp', .42, (.281, .133, .354, .252), 1.4), (P + 'lupos/tomas.png', .5, (.4735, .3415, .4935, .3565), 1.15), (P + 'tikri/ekranas/0100.jpg', .5, None, 1.0)]
D = 1.3415; N = len(V) - 1; OV = .93
I = []
for f, cx, o, br in V:
    a = cv2.imread(f); k = max(1, round(1500 / a.shape[0])); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST) if k > 1 else a; I.append(np.clip(a.astype(np.float32) * br, 0, 255).astype(np.uint8))
def vaizdas(i):  # pradinis matomas 9:16 stačiakampis: centras ir plotis
    h, w = I[i].shape[:2]; ww = min(w, h * OV * 9 / 16); return np.clip(V[i][1] * w, ww / 2, w - ww / 2), h / 2, ww
def objektas(i):
    h, w = I[i].shape[:2]; x0, y0, x1, y1 = V[i][2]; x0 *= w; x1 *= w; y0 *= h; y1 *= h; ww = min(x1 - x0, (y1 - y0) * 9 / 16); return (x0 + x1) / 2, (y0 + y1) / 2, ww, np.float32([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
s_ = lambda u: u - .86 * np.sin(2 * np.pi * u) / (2 * np.pi)
def kam(i, u):  # kameros stačiakampis vietoje i
    cx, cy, w = vaizdas(i)
    if i >= N: return cx, cy, w
    tx, ty, tw, _ = objektas(i); q = w * (tw / w) ** s_(u); k = (q - tw) / (w - tw); return tx + (cx - tx) * k, ty + (cy - ty) * k, q
def M_(c, th):  # vaizdo → ekrano matrica
    s = W / c[2]; a = np.float64([[s * np.cos(th), -s * np.sin(th), 0], [s * np.sin(th), s * np.cos(th), 0], [0, 0, 1]]); a[:2, 2] = [W / 2, H / 2] - a[:2, :2] @ [c[0], c[1]]; return a
def piesk(t):
    i = min(N, int(t / D)); u = min(1, t / D - i) if i < N else 0; th = np.radians(2.6) * np.sin(2 * np.pi * t / (2.6 * D)) * (1 if i < N else max(0, 1 - (t - N * D) * 3)); m = M_(kam(i, u), th); fl = cv2.INTER_NEAREST if W / kam(i, u)[2] > 1.4 else cv2.INTER_AREA
    o = cv2.warpAffine(I[i], m[:2], (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE)
    for j in range(i, min(i + 3, N)):  # vieta vietoje
        tx, ty, tw, q = objektas(j); nx, ny, nw = vaizdas(j + 1); k = tw / nw; r = np.float64([[k, 0, tx - nx * k], [0, k, ty - ny * k], [0, 0, 1]]); q2 = cv2.perspectiveTransform(q[None].astype(np.float64), m)[0]; m = m @ r
        if np.ptp(q2[:, 0]) < 4: break
        mk = np.zeros((H, W), np.uint8); al = 1.
        if j in (1, 3, 7):
            al = float(np.clip((s_(u) - .22) / .3, 0, 1)) if j == i else 0.
            if al <= 0: break
            e = q2 if j != 3 else q2 + (q2 - q2.mean(0)) * np.float64([.12, .22]); r_ = np.hypot(*(e[1] - e[0])) * (.5 if j == 3 else .60); g_ = np.hypot(*(e[3] - e[0])) * (.5 if j == 3 else .60); f_ = min(1, 700 / max(r_, 1)); cv2.ellipse(mk, (int(np.clip(e[:, 0].mean(), -9000, 9000)), int(np.clip(e[:, 1].mean(), -9000, 9000))), (int(min(r_ * (1 + .5 * s_(u) ** 6), 9000)), int(min(g_ * (1 + .5 * s_(u) ** 6), 9000))), float(np.degrees(th)), 0, 360, 255, -1, cv2.LINE_AA); b_ = int(np.clip(r_ * .16, 1, 60)) | 1; mk = cv2.blur(mk, (b_, b_)); mk = (mk * al).astype(np.uint8)
        else: cv2.fillConvexPoly(mk, np.int32(np.round(q2 * 16)), 255, cv2.LINE_AA, 4)
        sc = np.hypot(m[0, 0], m[1, 0]); src = I[j + 1]; mm = m.copy()
        if sc < .5: z = max(.02, sc * 1.6); src = cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); mm = m @ np.diag([1 / z, 1 / z, 1])
        n = cv2.warpAffine(src, mm[:2], (W, H), flags=cv2.INTER_NEAREST if sc > 1.4 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = mk[..., None].astype(np.uint16); o = ((o * (255 - a) + n * a + 127) // 255).astype(np.uint8)
    return o
def zoomas(t): i = min(N, int(t / D)); return i + (s_(min(1, t / D - i)) if i < N else 0)
R = np.random.default_rng(5); SN = np.stack([R.uniform(-1, 1, 150), R.uniform(-1, 1, 150), R.uniform(0, 1, 150), R.uniform(.6, 1.5, 150)], 1)
def kadras(n):
    t = n / 30; v = (zoomas(t + .01) - zoomas(t - .01)) / .02 * D; L = [piesk(max(0, t + d)) for d in ((-.009, 0, .009) if v > .9 else (0,))]; o = np.mean(L, 0).astype(np.uint8) if len(L) > 1 else L[0]; z = zoomas(t) * 1.7
    if t < N * D:
        for x, y, p, g in SN:  # snaigės lekia pro kamerą
            d = 1.05 - (p + z) % 1; X = W / 2 + x * W * .5 / d; Y = H / 2 + y * H * .5 / d
            if 14 < X < W - 14 and 14 < Y < H - 14 and abs(x) + abs(y) > .25: q = int(np.clip(3.2 * g / d, 2, 26)); a = min(1, (1 - d) * 2.2) * .8; X, Y = int(X), int(Y); s = o[max(0, Y - q // 2):Y + q // 2 + 1, max(0, X - q // 2):X + q // 2 + 1]; s[:] = (s * (1 - a) + np.float32([250, 240, 232]) * a).astype(np.uint8)
    return o
def rasyk(n): cv2.imwrite(f'{OUT}{n + 1:04d}.jpg', kadras(n), [1, 94])
if __name__ == '__main__':
    if '--foto' in sys.argv:
        L = [cv2.resize(kadras(int((i + f) * D * 30)), (216, 384), interpolation=cv2.INTER_AREA) for i in range(N) for f in (.02, .42, .62)]; L += [L[0] * 0] * (-len(L) % 8); cv2.imwrite('/tmp/zu.jpg', np.vstack([np.hstack(L[i:i + 8]) for i in range(0, len(L), 8)]), [1, 88]); sys.exit()
    subprocess.run(['rm', '-rf', OUT]); os.makedirs(OUT)
    with Pool(2) as p: p.map(rasyk, range(int(N * D * 30) + 2), chunksize=4)
    print('zumas', len(os.listdir(OUT)))
