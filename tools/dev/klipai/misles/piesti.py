"""Sunkesnės reelsų mįslės: perpiešia batai.png ir masina.png (384×688) → batai2.png, masina2.png. Nemokamai, be generatoriaus.
„Jis meluoja“: batai sausi ir švarūs (klaidina), o ant radiatoriaus džiūsta šlapios pirštinės – po jomis balutė.
„Kuris kaimynas“: 1 – tik nuvalytas stiklas, 2 – seni užsnigti pėdsakai, 4 – kažkas priėjo ir nuėjo, 3 – ant stogo storas sniegas, o kapotas ištirpęs: variklis dar šiltas."""
import cv2, numpy as np, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; K = os.path.dirname(D[:-1]) + '/'
R = np.random.default_rng(11)
def poly(sh, pts, off=(0, 0), sc=4): m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round((np.float32(pts) / sc + np.float32(off))))], 255); return m > 0
def masina():
    a = cv2.imread(K + 'masina.png').astype(np.float32); o = a.copy(); O = (0, 395); P = lambda *p: np.float32([(x / 4 + O[0], y / 4 + O[1]) for x, y in p])
    # 2 (raudona): sniego kepurė perkelta nuo 3 mašinos
    s = P((858, 480), (1088, 528), (1262, 232), (1085, 190)); d = P((458, 392), (694, 464), (908, 186), (712, 140)); H = cv2.getPerspectiveTransform(s, d); w = cv2.warpPerspective(a, H, (384, 688), flags=cv2.INTER_NEAREST)
    m = poly(a.shape, [(456, 396), (470, 372), (560, 300), (600, 228), (706, 138), (800, 146), (884, 172), (893, 184), (852, 196), (786, 262), (778, 356), (700, 462), (690, 470), (640, 462)], O)
    m2 = cv2.dilate(m.astype(np.uint8), np.ones((3, 3))) > 0; o[m2] = w[m2]
    tk = poly(a.shape, [(884, 172), (905, 172), (968, 186), (972, 208), (930, 218), (902, 204)], O); o[tk] = np.float32([158, 188, 214]) + R.normal(0, 5, (int(tk.sum()), 1)); o[poly(a.shape, [(904, 206), (930, 218), (972, 208), (972, 214), (930, 226), (904, 214)], O)] = [112, 132, 156]
    # vėžės: nuo antros nuimamos, o prie trečios lieka senos, pusiau užsnigtos
    tr = poly(a.shape, [(400, 540), (470, 520), (520, 560), (700, 572), (690, 610), (600, 800), (640, 1180), (40, 1180), (150, 860), (280, 660)], O); kitkas = cv2.dilate((poly(a.shape, [(60, 300), (640, 100), (980, 180), (1330, 190), (1536, 240), (1536, 780), (1190, 760), (840, 640), (440, 540), (60, 440)], O) | tr).astype(np.uint8), np.ones((5, 5))) > 0
    ok = ((~kitkas) & (np.mgrid[0:688, 0:384][0] > 505)).astype(np.float32); bl = lambda x, q: cv2.GaussianBlur(x, (0, 0), q); fon = bl(a * ok[..., None], 20) / np.maximum(bl(ok, 20), 1e-4)[..., None]; tri = lambda v, n: (n - 1) - np.abs((v % (2 * n - 2)) - (n - 1)); yy, xx = np.mgrid[0:688, 0:384]
    det = a - bl(a, 9); tx = det[590 + tri(yy - 520, 60), 154 + tri(xx + (yy * .9).astype(int) + 6 * ((yy // 23) % 3), 62)]; g = bl(tr.astype(np.float32), 2.5)[..., None] * (~(cv2.dilate(m2.astype(np.uint8), np.ones((3, 3))) > 0) & ~poly(a.shape, [(440, 395), (700, 460), (780, 350), (980, 200), (980, 300), (770, 560), (560, 556), (440, 508)], O))[..., None]; o = o * (1 - g) + np.clip(fon + tx, 0, 255) * g
    tr2 = poly(a.shape, [(395, 575), (470, 556), (700, 580), (690, 610), (600, 800), (640, 1180), (40, 1180), (150, 860), (280, 660)], O); vz = (a - fon) * bl(tr2.astype(np.float32), 2)[..., None]; vz = cv2.warpAffine(vz, np.float32([[1, 0, 96], [0, 1, 15]]), (384, 688)); o = np.clip(o + vz * .55, 0, 255)
    # 1: tik nuvalytas priekinis stiklas (nuo raudonosios)
    s = P((566, 292), (774, 352), (780, 268), (606, 236)); d = P((196, 238), (392, 292), (412, 196), (246, 158)); w = cv2.warpPerspective(a, cv2.getPerspectiveTransform(s, d), (384, 688), flags=cv2.INTER_NEAREST); m = poly(a.shape, [(204, 236), (388, 288), (406, 204), (252, 164)], O); o[m] = w[m] * .92
    # 3: kapotas ištirpęs, stogas – storas sniegas, stiklą dengia tik plona šviežio sniego plėvelė
    kap = poly(a.shape, [(862, 478), (1086, 526), (1160, 424), (1080, 408), (948, 372)], O); yy, xx = np.mgrid[0:688, 0:384]; n = cv2.resize(R.normal(0, 1, (172, 96)).astype(np.float32), (384, 688), interpolation=cv2.INTER_CUBIC) * 1.25 + .22 * R.normal(0, 1, (688, 384)); dist = cv2.distanceTransform(kap.astype(np.uint8), cv2.DIST_L2, 3); t = kap & (dist + n * 1.7 > 3.6)
    L = np.clip(1.15 - (yy - 395 - 92) / 60, .62, 1.15)[..., None]; dz = np.float32([74, 65, 52]) * L; bl = np.exp(-(((xx - 256) + (yy - 500) * .5) / 9.) ** 2)[..., None]; dz = dz * (1 + .42 * bl); dz = np.round(dz / 5) * 5; o[t] = dz[t]
    isl = t & (n > 1.55); o[isl] = o[isl] * .4 + np.float32([172, 176, 182]) * .6; ed = t & ~(cv2.erode(t.astype(np.uint8), np.ones((3, 3))) > 0); o[ed] = o[ed] * .55 + np.float32([60, 52, 44]) * .45
    gl = poly(a.shape, [(980, 316), (1160, 352), (1160, 418), (1085, 402), (955, 366)], O); o[gl] = o[gl] * .72 + np.float32([70, 66, 62]) * .28
    for x, l in [(219, 2), (231, 3), (245, 2), (257, 3)]: y = 395 + 122 + (x - 214) // 5; o[y:y + l, x] = [176, 170, 158]  # tirpstančio vandens varvekliai ant grotelių
    for cx, cy, r in [(226, 548, 3), (241, 552, 2), (251, 554, 3)]: b = ((xx - cx) / (r * 1.8)) ** 2 + ((yy - cy) / (r * .8)) ** 2 < 1; o[b] = o[b] * .62
    # 4: pėdos iki mašinos ir atgal
    x, y = 306., 595.; pts = [(258 + i * 6.6, 596 - i * 2.2 + 3 * np.sin(i * .7)) for i in range(0, 1)]
    path = [(368, 676), (364, 664), (361, 652), (357, 640), (353, 629), (349, 618), (345, 608), (342, 598), (339, 590)]
    for i, (px, py) in enumerate(path):
        for sx in ((-2, 0), (6, 9))[i % 2:i % 2 + 1] + (((9, 4),) if i % 3 == 0 else ()):
            X, Y = int(px + sx[0] * .6), int(py + sx[1] * .6); b = ((xx - X) / 2.3) ** 2 + ((yy - Y) / 1.4) ** 2 <= 1; o[b] = o[b] * .52; o[Y - 2, X - 1:X + 2] = np.minimum(255, o[Y - 2, X - 1:X + 2] * 1.12)
    o = np.clip(o, 0, 255).astype(np.uint8); cv2.imwrite(D + 'masina2.png', o); return o
PIR = ["....ccccccccc....", "....cecececec....", "....ccccccccc....", "....cecececec....", "....aaaaaaaaa....", "...bbbbbbbbbbb...", "...bhbbbbbbbbb...", "..bbhbabbabbbbb..", ".bbbhbbaabbbbbb..", "bbbbhbbaabbbbbb..", "bbbdhbabbabbbbb..", "bbbdhbbbbbbbbbb..", ".bbdbbbbbbbbbbb..", ".bb.bbbbbbbbbbb..", "....bbbbbbbbbbb..", "....bbbbbbbbbb...", "....dbbbbbbbbb...", ".....dbbbbbbb....", "......ddddd......"]
def batai():
    a = cv2.imread(K + 'batai.png'); h_ = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); sn = ((h_[..., 2] > 150) & (h_[..., 1] < 70)).astype(np.uint8); n_, lb, stt, _ = cv2.connectedComponentsWithStats(sn, connectivity=8); mk = np.isin(lb, [i for i in range(1, n_) if stt[i, 4] <= 26]) & ~poly(a.shape, [(130, 800), (1000, 780), (1000, 1340), (130, 1340)], (100, 320)); mk[180:310, 170:245] = 0; mk[280:350, 110:170] = 0
    a = cv2.inpaint(a, cv2.dilate(mk.astype(np.uint8), np.ones((3, 3))), 3, cv2.INPAINT_TELEA).astype(np.float32)  # koridoriuje sniego nebūna
    for X, Y in ((146, 524), (248, 524), (227, 524)): a[Y - 3:Y + 4, X - 3:X + 4] = a[Y - 3:Y + 4, X - 11:X - 4]
    o = a.copy(); O = (100, 320); C = 197
    # batai: iškerpami, sniegas nuvalytas, sumažinti ir pastatyti prie sienos
    mb = poly(a.shape, [(512, 800), (530, 786), (700, 786), (712, 1040), (690, 1108), (560, 1160), (430, 1180), (366, 1150), (366, 1110), (400, 1060), (500, 1000), (522, 930)], O) | poly(a.shape, [(734, 830), (780, 810), (905, 822), (908, 960), (900, 1130), (872, 1200), (800, 1250), (680, 1240), (656, 1200), (670, 1120), (720, 1060), (738, 960)], O)
    b = a.copy(); hsv = cv2.cvtColor(np.uint8(np.clip(b, 0, 255)), cv2.COLOR_BGR2HSV); v = b.mean(2); sn = v > 74; oda = np.float32([34, 44, 58]); b[sn] = oda * (0.75 + .5 * ((v[sn, None] - 74) / 180)); b = b * .95; gr = b.mean(2, keepdims=True); b = gr * np.float32([.86, .97, 1.12]) * .8 + b * .2
    # patiesalas ir kilimėlis už batų – iš švarios pusės
    y0, y1 = 512, 569
    for y in range(y0, y1):
        for x in range(222, 345): o[y, x] = a[y, 2 * C - x]
    mat = a[569:662, 50:128]; 
    for y in range(569, 662):
        for x in range(128, 362):
            q = (x - 50) % 156; q = q if q < 78 else 155 - q; edge = 352 + (y - 580) * .33
            if x < edge - 2: o[y, x] = mat[y - 569, q] * (1 - .10 * max(0, (x - 250) / 110))
            elif y < 575 or x >= edge: o[y, x] = a[y, x] if x > 352 and y < 640 else o[y, x]
    ys, xs = np.where(mb); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; sp = b[Y0:Y1, X0:X1]; mm = mb[Y0:Y1, X0:X1].astype(np.float32); z = .56; W, H = int((X1 - X0) * z), int((Y1 - Y0) * z); sp = cv2.resize(sp, (W, H), interpolation=cv2.INTER_AREA); mm = cv2.resize(mm, (W, H), interpolation=cv2.INTER_AREA) > .5
    sx, sy = 300, 505
    sh = cv2.GaussianBlur(cv2.warpAffine(mm.astype(np.float32), np.float32([[1, 0, sx + 2], [0, .35, sy + H * .68]]), (384, 688)), (0, 0), 1.6)[..., None]; o = o * (1 - .55 * sh); r = o[sy:sy + H, sx:sx + W]; r[mm] = sp[mm] * 1.12
    # pirštinės ant radiatoriaus: tamsiai vyšninė vilna, šlapi galai, lašai ir balutė po jomis
    pal = dict(a=(150, 160, 168), b=(72, 56, 46), c=(60, 46, 38), d=(30, 24, 20), e=(84, 68, 56), h=(104, 86, 72))
    for gx, gy, fl in ((283, 334, 0), (299, 337, 1)):
        for j, row in enumerate(PIR):
            row = row[::-1] if fl else row
            for i, c in enumerate(row):
                if c != '.': k = 1 if j < 13 else .8; o[gy + j, gx + i] = np.float32(pal[c]) * k * (1.14 if i < 6 else .92)
    for x, y, l in ((291, 359, 2), (307, 368, 2), (293, 392, 2)): o[y:y + l, x] = (206, 200, 184)
    yy, xx = np.mgrid[0:688, 0:384]; rib = 1 + .13 * np.sin(xx * .9) + .08 * np.sin(xx * 2.3 + 1); bal = ((xx - 298) / 14.) ** 2 + ((yy - 451) / 3.8) ** 2 < rib; bal &= yy > 446; o[bal] = o[bal] * .62 + np.float32([60, 54, 42]) * .38
    for x0, x1, y in ((289, 296, 449), (300, 304, 448), (293, 295, 452)): o[y, x0:x1] = o[y, x0:x1] * .35 + np.float32([176, 170, 152]) * .65
    o = np.clip(o, 0, 255).astype(np.uint8); cv2.imwrite(D + 'batai2.png', o); return o
if __name__ == '__main__':
    m = masina(); b = batai(); cv2.imwrite('/tmp/ma2.png', cv2.resize(m[395:600], (1536, 820), interpolation=cv2.INTER_NEAREST)); cv2.imwrite('/tmp/ba2.png', cv2.resize(b[320:688, 60:384], (1296, 1472), interpolation=cv2.INTER_NEAREST))
