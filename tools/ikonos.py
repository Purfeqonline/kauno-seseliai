#!/usr/bin/env python3
"""Iškerpa daiktų ikonas iš tools/dev/ikonos/lapas*.png → zaidimas/img/i/*.webp. Nuotraukų ikonos – iš tikrų žaidimo vaizdų."""
import os, sys, cv2, numpy as np
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = R + '/tools/dev/ikonos/'; O = R + '/zaidimas/img/i/'; Z = R + '/zaidimas/img/'
sys.path[:0] = [D]; from gen import S
os.makedirs(O, exist_ok=True)
def save(a, n):  # į kvadratą
    al = a[..., 3]; ys, xs = np.where(al > 24); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = a.shape[:2]; m = max(h, w) + 10; q = np.zeros((m, m, 4), np.uint8); q[(m - h) // 2:(m - h) // 2 + h, (m - w) // 2:(m - w) // 2 + w] = a
    im = Image.fromarray(q)
    if m > 224: im = im.resize((224, 224), Image.LANCZOS)
    im.save(O + n + '.webp', 'WEBP', quality=94, method=6, alpha_quality=100, use_sharp_yuv=True); return m
def key(im, n):
    a = im.astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.minimum(r, b) - g; lo = 135 if n in ('kvepalai',) else 62
    t = np.clip((m - lo) / (232 - lo), 0, 1); al = 1 - t; al[m > 222] = 0; k = np.where(m > lo, m, 0)[..., None] / 255.; c = np.where(k > 0, (a - k * np.array([255, 0, 255])) / np.maximum(1 - k, .08), a)
    # rausvas kraštelis
    e = cv2.dilate((al < .5).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; mm = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; fix = e & (mm > 18); c[fix, 0] -= mm[fix] * .8; c[fix, 2] -= mm[fix] * .8
    return np.dstack([np.clip(c, 0, 255), al * 255]).astype(np.uint8)
CELL = {}
for k, L in S.items():
    im = np.asarray(Image.open(D + f'lapas{k}.png').convert('RGB')); a = im.astype(int); fg = (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] < 200).astype(np.uint8); nc, lab, st, cen = cv2.connectedComponentsWithStats(cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), connectivity=8)
    for i, (n, _) in enumerate(L):
        ids = [j for j in range(1, nc) if st[j, 4] > 30 and int(cen[j][0] // 256) == i % 4 and int(cen[j][1] // 256) == i // 4]
        m = np.isin(lab, ids); x0 = min(st[j, 0] for j in ids); y0 = min(st[j, 1] for j in ids); x1 = max(st[j, 0] + st[j, 2] for j in ids); y1 = max(st[j, 1] + st[j, 3] for j in ids)
        c = im[y0:y1, x0:x1].copy(); c[~m[y0:y1, x0:x1]] = (255, 0, 255); CELL[n] = key(c, n)
def lines(n, x0, y0, x1, y1, bars=(), ink=(96, 84, 70)):  # užrašą pakeičia brūkšneliais (dalimis nuo ikonos dydžio)
    a = CELL[n]; h, w = a.shape[:2]; X0, Y0, X1, Y1 = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h); r = a[Y0:Y1, X0:X1, :3]; lum = r.sum(2); bg = np.median(r[lum >= np.percentile(lum, 60)] if ink[0] < 150 else r[lum <= np.percentile(lum, 40)], axis=0); a[Y0:Y1, X0:X1, :3] = bg
    for bx0, by, bx1 in bars: a[int(by * h):int(by * h) + 3, int(bx0 * w):int(bx1 * w), :3] = ink
lines('sutartis', .12, .045, .74, .185, [(.2, .1, .66)]); lines('polisas', .2, .13, .8, .3, [(.28, .19, .72), (.36, .25, .64)]); lines('ledger', .2, .16, .78, .42, [(.3, .24, .68), (.36, .32, .62)], (190, 160, 90)); lines('receipt', .3, .08, .72, .17, [(.36, .12, .64)]); lines('rastelis', .2, .05, .56, .15); lines('uzrasai', .12, .06, .4, .13)
for n in ('wallet', 'cigarette', 'glass', 'hair', 'magnifier'):  # stiklas ir plėvelė be rausvo atspalvio
    q = CELL[n]; hv = cv2.cvtColor(q[..., :3], cv2.COLOR_RGB2HSV).astype(int); mk = (hv[..., 0] > 118) & (hv[..., 0] < 172) & (hv[..., 1] > 14); gy = q[..., :3].mean(2); 
    for c_, k_ in ((0, .97), (1, 1.0), (2, 1.05)): q[..., c_] = np.where(mk, np.clip(gy * k_, 0, 255), q[..., c_])
u = CELL['uv']; hs = cv2.cvtColor(u[..., :3], cv2.COLOR_RGB2HSV); w = (hs[..., 2] > 120) & (hs[..., 0] < 40); u[w, :3] = np.clip(np.stack([u[w, 0] * .62, u[w, 0] * .34, 90 + u[w, 0] * .65], 1), 0, 255)
def photo(src, box, n, torn=False, tilt=-4, size=(168, 132)):
    im = Image.open(Z + src).convert('RGB').crop(box); im = im.resize((size[0] // 2, size[1] // 2), Image.LANCZOS).resize(size, 0); W, H = size[0] + 20, size[1] + 30; f = Image.new('RGBA', (W, H), (236, 229, 212, 255)); d = ImageDraw.Draw(f); d.rectangle((0, 0, W - 1, H - 1), outline=(120, 108, 90, 255), width=2); f.paste(im, (10, 10)); d.rectangle((9, 9, 10 + size[0], 10 + size[1]), outline=(90, 80, 68, 255))
    if torn:
        g = np.random.default_rng(len(n)); 
        for (x0, y0, x1, y1) in ((W * .36, 0, W * .5, H), (0, H * .55, W * .44, H * .46), (W * .46, H * .4, W, H * .5)):
            p = [(x0 + (x1 - x0) * t + g.integers(-6, 7), y0 + (y1 - y0) * t + g.integers(-6, 7)) for t in np.linspace(0, 1, 9)]; d.line(p, fill=(246, 241, 230, 255), width=9); d.line(p, fill=(0, 0, 0, 0), width=4)
    q = Image.new('RGBA', (W + 40, H + 40)); q.paste(f, (20, 20)); return np.asarray(q.rotate(tilt, Image.BICUBIC))
CELL['foto13'] = photo('s/c1_photo13.webp', (40, 0, 528, 384), 'foto13', True); CELL['polaroidas'] = photo('s/c2_polaroid.webp', (90, 0, 578, 384), 'polaroidas', True, 5); CELL['seimosfoto'] = photo('s/c3_family.webp', (150, 0, 638, 384), 'seimosfoto', True, -3)
CELL['fotografo'] = photo('s/c1_foyer1.webp', (110, 40, 520, 362), 'fotografo', False, 4); CELL['karina'] = photo('p/karina_calm.webp', (50, 40, 392, 440), 'karina', False, -4, (120, 140))
a = CELL['pazymejimas']; h, w = a.shape[:2]; fa = np.asarray(Image.open(Z + 'p/norkus_calm.webp').convert('RGB').crop((95, 40, 350, 380)).resize((int(w * .28) , int(h * .5)), Image.LANCZOS)); y0, x0 = int(h * .22), int(w * .115); a[y0:y0 + fa.shape[0], x0:x0 + fa.shape[1], :3] = fa
del CELL['foto']
for n, c in CELL.items(): save(c, n)
print(len(CELL), 'ikonų', sum(os.path.getsize(O + f) for f in os.listdir(O)) // 1000, 'KB'); open('/tmp/ik.txt', 'w').write(' '.join(sorted(CELL)))
if len(sys.argv) > 1:
    K = sorted(CELL); s = Image.new('RGB', (16 * 118, 6 * 118), '#1c262e')
    for i, n in enumerate(K): q = Image.open(O + n + '.webp').convert('RGBA').resize((110, 110), Image.LANCZOS); s.paste(q, (i % 16 * 118 + 4, i // 16 * 118 + 4), q)
    s.save(sys.argv[1])
