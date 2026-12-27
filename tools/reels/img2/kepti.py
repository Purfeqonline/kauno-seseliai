"""Antros reelsų partijos paveikslėliai: iš sugeneruotų PNG (dvi/) padaromi sluoksniai ir užuominos. python3 kepti.py"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
D = '/home/claude/reels/dvi/'; O = os.path.dirname(os.path.abspath(__file__)) + '/'
def sav(n, a, q=93):
    a = np.clip(a, 0, 255).astype(np.uint8); a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA if a.shape[2] == 4 else cv2.COLOR_BGR2RGB); Image.fromarray(a).save(O + n + '.webp', quality=q, method=6, exact=True)
rd = lambda n: cv2.imread(D + n + '.png', -1)[..., :4]
def linija(a, p, q, w, c):  # 2 px „pikselio“ tinklelis, kaip visame paveikslėlyje
    m = np.zeros((a.shape[0] // 2, a.shape[1] // 2), np.uint8); cv2.line(m, (round(p[0] / 2), round(p[1] / 2)), (round(q[0] / 2), round(q[1] / 2)), 255, w); a[cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=0) > 0] = c
# alibi nuotrauka: laikrodis 18:00, kalendorius „Sausis 14“
a = rd('m_foto')[..., :3].copy(); c = (669, 313); linija(a, c, (669, 313 + 27), 3, (38, 34, 32)); linija(a, c, (669, 313 - 42), 2, (38, 34, 32)); linija(a, c, (672, 313), 3, (38, 34, 32))
im = Image.fromarray(a[..., ::-1].copy()); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
d.text((646, 496), 'SAUSIS', font=F(16), fill=(150, 44, 36), anchor='mm'); d.text((646, 532), '14', font=F(46), fill=(46, 42, 40), anchor='mm'); sav('foto', np.asarray(im)[..., ::-1])
# televizorius: užgesusiame ekrane atsispindi kambarys, kuriame kažkas stovi
FIG = np.float32([(54, 300), (60, 283), (82, 283), (86, 300), (92, 304), (90, 310), (84, 312), (82, 322), (98, 330), (106, 350), (105, 400), (100, 440), (96, 442), (90, 486), (74, 488), (72, 445), (70, 488), (54, 488), (56, 442), (46, 438), (42, 380), (42, 345), (50, 328), (64, 320), (62, 310), (52, 308)])
def tele(n, sc, cx, by, g=1.):
    a = rd('m_tv')[..., :3].astype(np.float32); W, H = 128, 132; r = np.zeros((H, W, 3), np.float32); cv2.rectangle(r, (44, 22), (92, 120), (9, 15, 19), -1); cv2.rectangle(r, (0, 118), (W, H), (3, 6, 8), -1); cv2.rectangle(r, (40, 18), (96, 21), (5, 8, 9), -1); r = cv2.GaussianBlur(r, (0, 0), 1.0)
    m = np.zeros((H, W), np.uint8); P = (FIG - [74, 488]) * sc + [cx, by]; cv2.fillPoly(m, [np.int32(P * 8)], 255, shift=3); m = m.astype(np.float32)[..., None] / 255; r = r * (1 - m) + np.float32([-19, -20, -19]) * m
    e = np.clip(m - cv2.warpAffine(m, np.float32([[1, 0, 1], [0, 1, 0]]), (W, H))[..., None], 0, 1); r += e * np.float32([16, 26, 34])  # šviesos kraštas nuo toršero
    q = np.float32([(506, 704), (757, 727), (746, 1010), (504, 948)]); M = cv2.getPerspectiveTransform(np.float32([(0, 0), (W, 0), (W, H), (0, H)]), q); h, w = a.shape[:2]; sc_ = cv2.warpPerspective(r, M, (w, h), flags=0); k = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(k, np.int32(q + np.float32([(8, 8), (-8, 8), (-8, -8), (8, -8)])), 255); k = cv2.GaussianBlur(k, (0, 0), 4).astype(np.float32)[..., None] / 255
    sav(n, a + sc_ * k * g)
tele('tv0', .5, 66, 119, 0); tele('tv1', .40, 70, 119, .8); tele('tv2', .74, 62, 168, 1.25)
# funikulierius: vagonas atskirai, po juo – bėgiai
a = rd('i_funi')[..., :3]; h, w = a.shape[:2]; X = lambda x: (x - 1482) * 1.0446 / 2.857 + 260; Y = lambda y: y * 1.0446 / 2.857 + 680
P = np.float32([(1640, 135), (1690, 100), (1740, 92), (1900, 92), (1950, 100), (2008, 135), (2030, 290), (2062, 440), (2064, 500), (2052, 520), (2052, 690), (2070, 700), (2068, 880), (2054, 900), (2050, 985), (2068, 1000), (2066, 1032), (1985, 1032), (1960, 1056), (1688, 1056), (1660, 1032), (1576, 1032), (1580, 990), (1592, 960), (1594, 880), (1576, 865), (1578, 700), (1594, 690), (1594, 510), (1582, 490), (1586, 420), (1610, 300)]); P = np.stack([X(P[:, 0]), Y(P[:, 1])], 1)
m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(P)], 255); y0, y1, x0, x1 = int(P[:, 1].min()) - 2, int(P[:, 1].max()) + 3, int(P[:, 0].min()) - 2, int(P[:, 0].max()) + 3
sav('funi_v', np.dstack([a, m])[y0:y1, x0:x1], 95); print('vagonas', x0, y0, x1 - x0, y1 - y0)
b = a.copy(); cxr = 379; wid = lambda y: 98 + (y - 1066) * .33
for y in range(y0 - 6, y1 + 12):
    sy = 1076 + int((y - y0 + 6) * .74); tw = 86 + (y - y0) * .035; s = wid(sy) / tw; xs = np.arange(x0 - 14, x1 + 14); src = np.clip((cxr + (xs - cxr) * s).round().astype(int), 0, w - 1); b[y, x0 - 14:x1 + 14] = a[min(h - 1, sy), src]
mm = cv2.GaussianBlur(cv2.dilate(m, np.ones((15, 15))), (0, 0), 3).astype(np.float32)[..., None] / 255; sav('funi_f', a * (1 - mm) + b * mm)
# santaka: vandens sluoksnis raibuliavimui
a = rd('i_santaka')[..., :3]; m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.float32([(0, 430), (36, 520), (66, 560), (70, 600), (40, 700), (0, 760), (0, 1376), (640, 1376), (768, 1376), (768, 960), (720, 860), (700, 700), (705, 600), (768, 470), (768, 372), (700, 380), (600, 470), (500, 560), (440, 620), (360, 632), (300, 610), (240, 520), (150, 380), (96, 280), (90, 240), (130, 210), (120, 190), (60, 230), (0, 300)]))], 255)
sav('sant_v', np.dstack([a, cv2.GaussianBlur(cv2.erode(m, np.ones((9, 9))), (0, 0), 4)]), 92)
for n in ('i_santaka', 'i_azuol', 'm_kavine', 'm_langas', 'rek2', 'rek3'): sav(n, rd(n)[..., :3])
for i in (1, 2, 3): sav(f'ping{i}', rd(f'ping{i}'), 95)
# „Rask, kas pasikeitė“: iš antro paveikslėlio paimamos tik pakeistos vietos
for x, y in (('gatve', 'gatve2'), ('stalas_d', 'stalas2'), ('virtuve', 'virtuve2')):
    a, b = rd(x)[..., :3], rd(y)[..., :3].copy()
    if x == 'virtuve': b[241:259, 180:187] = np.median(b[241:259, 168:177].reshape(-1, 3), 0)  # senoji minutinė rodyklė
    d = cv2.absdiff(cv2.GaussianBlur(a, (0, 0), 2), cv2.GaussianBlur(b, (0, 0), 2)).max(2); k = (d > 22).astype(np.uint8); k = cv2.dilate(cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5))), np.ones((25, 25))); n, L, st, _ = cv2.connectedComponentsWithStats(k); print(x, [tuple(int(v) for v in s) for s in st[1:]])
    for i in range(1, n):
        if st[i, 4] < (3500 if x == 'gatve' else 1100): k[L == i] = 0
    mm = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 3)[..., None]; sav(x, a); sav(y, a * (1 - mm) + b * mm); cv2.imwrite(f'/tmp/sk_{x}.png', cv2.resize(np.hstack([a, np.uint8(a * (1 - mm) + b * mm), cv2.cvtColor(k * 255, cv2.COLOR_GRAY2BGR)]), None, fx=.42, fy=.42, interpolation=3))
