"""Begalinis priartėjimas per žaidimo pasaulį: kiekviena vieta slypi ankstesnės vietos lange, kameroje ar ekrane.
Kadrai → /home/claude/reels/tikri/zumas/. python3 tools/reels/zumas.py [--foto]"""
import cv2, numpy as np, os, subprocess, sys, ctypes
from multiprocessing import Pool
cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = ROOT + '/zaidimas/img/s/'; P = '/home/claude/reels/'; OUT = P + 'tikri/zumas/'; W, H = 1080, 1920
# (paveikslėlis, matomo vaizdo centras x, objektas, į kurį neriama: x0,y0,x1,y1 paveikslėlio dalimis, šviesumas)
# (paveikslėlis, matomo vaizdo centras x, objekto keturkampis paveikslėlio pikseliais, šviesumas, efektas, papildomai)
r4 = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
STIKLAS, LESIS, EKRANAS, VEIDRODIS, AKIS, FIGURA = 0, 1, 2, 3, 4, 6
SIL = [(322, 163), (358, 163), (366, 192), (384, 192), (372, 205), (358, 212), (356, 222), (384, 240), (376, 250), (405, 262), (420, 310), (431, 340), (430, 375), (410, 425), (412, 470), (420, 550), (400, 560), (408, 660), (410, 682), (368, 685), (372, 640), (358, 560), (345, 543), (332, 545), (328, 640), (330, 672), (270, 675), (298, 648), (290, 550), (268, 562), (262, 545), (255, 565), (250, 540), (262, 490), (268, 460), (258, 455), (262, 370), (270, 290), (280, 262), (302, 250), (294, 243), (316, 225), (318, 212), (305, 204), (296, 196), (312, 190)]
V = [(S + 't_karo.webp', .60, r4(1325, 520, 1349, 597), 1.25, STIKLAS, dict(cs=1.8)), (S + 'c1_lobby.webp', .74, r4(805, 201.5, 816, 212.5), 1.35, LESIS, dict(kb=1.1)), (S + 'c1_admin.webp', .22, [(71, 192.5), (184, 199), (184, 297.7), (71, 300.5)], 1.4, EKRANAS, dict(kb=.34, rot=.05, zalia=1, roll=-5)), (S + 'c1_corridor.webp', .60, r4(590, 235, 636, 324), 1.35, FIGURA, {}),
     (S + 'c1_room2.webp', .60, r4(650, 88, 732, 289), 1.4, STIKLAS, dict(cs=1.4)), (S + 'tr_taxi.webp', .56, r4(476, 135.4, 580, 168), 1.6, VEIDRODIS, dict(kb=.25)), (S + 'c1_sanciai.webp', .42, [(275.2, 77.8), (338.6, 86.3), (336.2, 135.4), (273.5, 127.6)], 1.4, EKRANAS, dict(kb=.34, cs=1.62, dy=-.10, rot=.04, roll=-9)), (P + 'lupos/tomas.png', .5, r4(209.3, 202.2, 218.1, 211.1), 1.15, AKIS, {}), (P + 'tikri/ekranas/0100.jpg', .5, None, 1.0, 0, {})]
D = 1.3415; OV = .93; ANTRAS = '2' in sys.argv; FIG = (3, [(x / 3 + int(.52 * 960), y / 3 + int(.28 * 540)) for x, y in SIL])
if ANTRAS:  # antras zoomas – ratas: paskutinė vieta yra ta pati kaip pirmoji
    OUT = P + 'tikri/zumas2/'; D = float(os.environ.get('ZD', 361 / 30 / 8))
    V = [(S + 't_panorama.webp', .60, [(1195, 884), (1267, 884), (1267, 920), (1195, 922)], 1.25, STIKLAS, dict(cs=1.05)), (S + 'tr_trolley.webp', .66, r4(727, 269, 769, 314), 1.3, STIKLAS, dict(cs=1.0)), (S + 't_romuva.webp', .64, r4(1183, 188, 1322, 665), 1.2, STIKLAS, dict(cs=1.9)), (S + 'c4_restoranas.webp', .52, r4(376, 184, 628, 284), 1.35, STIKLAS, dict(cs=1.25)),
         (S + 't_pilis.webp', .74, r4(1463, 77, 1545, 162), 1.25, AKIS, {}), (S + 'skaitymas.webp', .52, r4(488, 309, 550, 345), 1.3, AKIS, {}), (S + 'c0_desk.webp', .70, [(642, 231), (753, 229), (749, 322), (642, 321)], 1.3, EKRANAS, dict(kb=.34, rot=.04, zalia=1, roll=4)), (S + 'title_bg.webp', .52, r4(477, 390, 512, 454), 1.25, FIGURA, {}), (S + 't_panorama.webp', .60, None, 1.25, 0, {})]
    FIG = (7, [(432 + (1.0093 * x + 18.1) / 1.463, 162 + (1.0093 * y + 4.9) / 1.476) for x, y in [(54, 300), (60, 283), (82, 283), (86, 300), (92, 304), (90, 310), (84, 312), (82, 322), (98, 330), (106, 350), (105, 400), (100, 440), (96, 442), (90, 486), (74, 488), (72, 445), (70, 488), (54, 488), (56, 442), (46, 438), (42, 380), (42, 345), (50, 328), (64, 320), (62, 310), (52, 308)]])
N = len(V) - 1
subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', '/tmp/portalas.so', ROOT + '/tools/reels/portalas.c', '-lm'], check=True) if not os.path.exists('/tmp/portalas.so') or os.path.getmtime('/tmp/portalas.so') < os.path.getmtime(ROOT + '/tools/reels/portalas.c') else None
LIB = ctypes.CDLL('/tmp/portalas.so'); u8 = np.ctypeslib.ndpointer(np.uint8, flags='C'); f8 = np.ctypeslib.ndpointer(np.float64, flags='C'); LIB.portalas.argtypes = [u8, ctypes.c_int, ctypes.c_int, u8, ctypes.c_int, ctypes.c_int, f8, f8, f8, f8, f8, ctypes.c_void_p]; LIB.portalas.restype = None
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(float(np.clip((x - a) / (b - a), 0, 1)))
I = []; Q = []
for f, cx, q, br, tp, o in V:
    a = cv2.imread(f); k = max(1, round(1500 / a.shape[0])); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST) if k > 1 else a; a = np.clip(a.astype(np.float32) * br, 0, 255).astype(np.uint8); q = None if q is None else np.float64(q) * k
    if tp == EKRANAS and q is not None: m = np.zeros(a.shape[:2], np.uint8); c = q.mean(0); cv2.fillConvexPoly(m, np.int32(c + (q - c) * 1.03), 255); m = cv2.blur(m, (9, 9))[..., None] / 255.; a = np.uint8(a * (1 - m) + np.float64([20, 17, 14]) * m)  # senas ekrano vaizdas išjungiamas
    I.append(a); Q.append(q)
_f = I[FIG[0]]; K3 = _f.shape[1] / 960; SILM = np.zeros(_f.shape[:2], np.uint8); cv2.fillPoly(SILM, [np.int32(np.float64(FIG[1]) * K3)], 255)
def vaizdas(i):  # pradinis matomas 9:16 stačiakampis: centras ir plotis
    h, w = I[i].shape[:2]; ww = min(w, h * OV * 9 / 16); return np.clip(V[i][1] * w, ww / 2, w - ww / 2), h / 2, ww
def objektas(i): q = Q[i]; a, b = q.min(0), q.max(0); w = (q[1, 0] - q[0, 0] + q[2, 0] - q[3, 0]) / 2; h = (q[3, 1] - q[0, 1] + q[2, 1] - q[1, 1]) / 2; c = q.mean(0); return c[0], c[1], min(w, h * 9 / 16) * .94, (c[0] - w / 2, c[1] - h / 2, w, h)
s_ = lambda u: u - .86 * np.sin(2 * np.pi * u) / (2 * np.pi)
def kam(i, u):  # kameros stačiakampis vietoje i
    cx, cy, w = vaizdas(i)
    if i >= N: return cx, cy, w
    tx, ty, tw, _ = objektas(i); q = w * (tw / w) ** s_(u); k = (q - tw) / (w - tw); return tx + (cx - tx) * k, ty + (cy - ty) * k, q
def M_(c, th):  # vaizdo → ekrano matrica
    s = W / c[2]; a = np.float64([[s * np.cos(th), -s * np.sin(th), 0], [s * np.sin(th), s * np.cos(th), 0], [0, 0, 1]]); a[:2, 2] = [W / 2, H / 2] - a[:2, :2] @ [c[0], c[1]]; return a
def portalas(o, j, m, src, t, al=1., r=0.):  # j vietos objekte nupiešia vietą j + 1; r – kokią ekrano dalį jau užima
    h, w = o.shape[:2]; tx, ty, tw, R = objektas(j); nx, ny, nw = vaizdas(j + 1); tp, ex = V[j][4], V[j][5]; e = 1 - ss(.36, .94, r); kk = nw / tw; A = np.float64([[kk, 0, nx - tx * kk], [0, kk, ny - ty * kk]]); sc = np.hypot(m[0, 0], m[1, 0]) / kk; c = Q[j].mean(0); q = c + (Q[j] - c) * (1 + .55 * ss(.62, 1, r)) * (1.22 if tp == AKIS else 1); q2 = cv2.perspectiveTransform(q[None], m)[0]; qw = (np.hypot(*(q2[1] - q2[0])) + np.hypot(*(q2[2] - q2[3]))) / 2; qh = (np.hypot(*(q2[3] - q2[0])) + np.hypot(*(q2[2] - q2[1]))) / 2; mn = min(qw, qh)
    if mn < 3: return o
    F = float(np.clip(mn * {STIKLAS: .10, VEIDRODIS: .10, LESIS: .11, AKIS: .17}.get(tp, .08), 1.5, 150)); mk = None
    if tp == FIGURA: b = int(np.clip(mn * .10, 2, 90)) | 1; mk = cv2.warpAffine(SILM, m[:2], (w, h), flags=cv2.INTER_LINEAR); mk = cv2.blur(cv2.blur(cv2.erode(mk, np.ones((3, 3), np.uint8)), (b, b)), (b, b)); mk = np.ascontiguousarray(np.uint8(255 * np.clip(mk / 255. + ss(.62, .97, r), 0, 1)))
    if sc < .55: z = max(.02, sc * 1.5); src = cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); A = A * z; sc /= z
    src = np.ascontiguousarray(src); iM = np.linalg.inv(m)[:2]; iQ = cv2.getPerspectiveTransform(np.float32(q2), np.float32([(0, 0), (1, 0), (1, 1), (0, 1)])); iQ = np.linalg.inv(cv2.getPerspectiveTransform(np.float32([(0, 0), (1, 0), (1, 1), (0, 1)]), np.float32(q2))) if not np.isfinite(iQ).all() else iQ
    par = np.float64([e, qw, qh, F, tp, t, max(1, sc), ex.get('kb', 0), ex.get('cs', 1), ex.get('dy', 0), ex.get('rot', 0), {STIKLAS: .02, LESIS: .5, EKRANAS: .13, VEIDRODIS: .30}.get(tp, 0), al, ex.get('zalia', 0)])
    LIB.portalas(o, w, h, src, src.shape[1], src.shape[0], np.ascontiguousarray(iM, np.float64), np.ascontiguousarray(iQ, np.float64), np.float64(R), np.ascontiguousarray(A), par, mk.ctypes.data if mk is not None else None); return o
def al_(j, u): return ss(.10, .42, s_(u)) if V[j][4] == FIGURA else ss(.16, .46, s_(u)) if V[j][4] == AKIS else 1.
B = [None] * (N + 1); B[N] = I[N]
for j in range(N - 1, -1, -1): B[j] = np.ascontiguousarray(I[j].copy()); al_(j, 0) > 0 and portalas(B[j], j, np.eye(3), B[j + 1], j * D)  # vieta su jau matomu kitos vietos vaizdu
def piesk(t):
    i = min(N, int(t / D)); u = min(1, t / D - i) if i < N else 0; ro = V[i][5].get('roll', 0) * np.sin(np.pi * min(1, u * 1.08)) ** 2 if i < N else 0; th = np.radians(ro + 2.6 * np.sin(2 * np.pi * t / ((N / 3 if ANTRAS else 2.6) * D)) * (1 if i < N or ANTRAS else max(0, 1 - (t - N * D) * 3))); c = kam(i, u); m = M_(c, th); fl = cv2.INTER_LINEAR if W / c[2] > 1 else cv2.INTER_AREA
    o = cv2.warpAffine(I[i], m[:2], (W, H), flags=cv2.INTER_NEAREST if 1.4 < W / c[2] < 6 else fl, borderMode=cv2.BORDER_REPLICATE)
    if i >= N: return o
    r = objektas(i)[2] / c[2]; g = ss(.16, .80, r) * 13
    if g > .4: q = cv2.resize(o, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(q, (0, 0), max(.5, g)); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR); k = min(1, g / 2.5); o = cv2.addWeighted(o, 1 - k, q, k, 0)  # rėmas prieš akis išsilieja
    o = np.ascontiguousarray(o); a = al_(i, u); return portalas(o, i, m, B[i + 1], t, a, r) if a > 0 else o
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
        L = [cv2.resize(kadras(int((i + f) * D * 30)), (270, 480), interpolation=cv2.INTER_AREA) for i in range(N) for f in (.02, .36, .50, .62, .74, .90)]; L += [L[0] * 0] * (-len(L) % 8); cv2.imwrite('/tmp/zu.jpg', np.vstack([np.hstack(L[i:i + 8]) for i in range(0, len(L), 8)]), [1, 88]); sys.exit()
    subprocess.run(['rm', '-rf', OUT]); os.makedirs(OUT)
    with Pool(2) as p: p.map(rasyk, range(int(N * D * 30) + 2), chunksize=4)
    print('zumas', len(os.listdir(OUT)))
