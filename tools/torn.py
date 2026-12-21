#!/usr/bin/env python3
"""Suplėšytų nuotraukų skiautės (netaisyklingos, kaip plėšytas popierius – ne dėlionė).

Naudojimas:  python3 tools/torn.py
Randa visus bylų lapus su t: 'tornphoto' (per node tools/torn-specs.js), kiekvienai nuotraukai
sukuria skiautes zaidimas/img/torn/<key>_<i>.png ir metaduomenis zaidimas/torn.js (window.TORN).

Algoritmas: Voronojaus sritys su triukšmu iškreiptu atstumu → nelygios, „plėštos“ ribos;
plėšimo kraštas – baltas popieriaus pluoštas (netolygus), aplink – plona pilka kirpimo linija.
Rezultatas deterministinis (seed), todėl pakartotinai paleidus failai nesikeičia.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'zaidimas')
OUT = os.path.join(SRC, 'img', 'torn')
SCALE = 4  # 344×192 → 1376×768


def noise(h, w, rng, octaves=((24, 1.0), (9, 0.45), (3.5, 0.22))):
    """Lygus vertės triukšmas (keli dažniai), reikšmės ~[-1, 1]."""
    acc = np.zeros((h, w), np.float32)
    for cell, amp in octaves:
        gh, gw = int(h / cell) + 3, int(w / cell) + 3
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        img = Image.fromarray(((g + 1) * 127.5).astype(np.uint8)).resize((int(gw * cell), int(gh * cell)), Image.BICUBIC)
        a = np.asarray(img, np.float32)[:h, :w] / 127.5 - 1
        acc += a * amp
    return acc


def tear(spec):
    key, n, seed = spec['key'], int(spec.get('n', 7)), int(spec.get('seed', 7))
    rng = np.random.default_rng(seed)
    src = Image.open(os.path.join(SRC, 'img', 's', spec['img'] + '.png')).convert('RGB')
    W, H = src.width * SCALE, src.height * SCALE
    im = src.resize((W, H), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for m in spec.get('marks', []):
        size = int(m.get('size', 7) * SCALE)  # dydis – originalaus 344 px paveikslėlio pikseliais
        try:
            f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', size)
        except Exception:
            f = ImageFont.load_default()
        x, y = int(m['x'] / 100 * W), int(m['y'] / 100 * H)
        col = m.get('color', '#f2a23a')
        if m.get('bg'):
            bb = d.textbbox((x, y), m['text'], font=f)
            d.rectangle([bb[0] - 8, bb[1] - 6, bb[2] + 8, bb[3] + 6], fill=m['bg'])
        d.text((x + 2, y + 2), m['text'], font=f, fill=(40, 20, 0))
        d.text((x, y), m['text'], font=f, fill=col)
    # sėklos: išbarstytas tinklelis, kad skiautės būtų panašaus dydžio, bet netaisyklingos
    cols = max(2, int(round(np.sqrt(n * W / H))))
    rows = max(1, int(np.ceil(n / cols)))
    pts = []
    for r in range(rows):
        for c in range(cols):
            if len(pts) >= n:
                break
            pts.append(((c + 0.5 + rng.uniform(-0.33, 0.33)) * W / cols, (r + 0.5 + rng.uniform(-0.33, 0.33)) * H / rows))
    pts = np.array(pts, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # didelės bangos (plėšimo kryptis) + smulkus šiurkštumas (popieriaus pluoštas)
    amp = min(W, H)
    nz = noise(H, W, rng, ((90, 1.0), (30, 0.35))) * amp * 0.05 + noise(H, W, rng, ((7, 1.0),)) * 3.5
    nz2 = noise(H, W, rng, ((90, 1.0), (30, 0.35))) * amp * 0.05 + noise(H, W, rng, ((7, 1.0),)) * 3.5
    dist = np.stack([np.hypot(xx + nz - px, yy + nz2 - py) for px, py in pts])
    lab = dist.argmin(0)
    # be salelių: kiekvienai skiautei paliekama tik didžiausia vientisa dalis, likučiai – kaimynui
    from scipy import ndimage
    for _ in range(3):
        for i in range(len(pts)):
            cc, k = ndimage.label(lab == i)
            if k <= 1:
                continue
            sizes = ndimage.sum(np.ones_like(cc), cc, range(1, k + 1))
            keep = 1 + int(np.argmax(sizes))
            stray = (cc > 0) & (cc != keep)
            if stray.any():
                d2 = dist.copy(); d2[i] = np.inf
                lab[stray] = d2.argmin(0)[stray]
    fine = noise(H, W, rng, ((3, 1.0), (1.6, 0.6)))
    os.makedirs(OUT, exist_ok=True)
    arr = np.asarray(im).copy()
    meta = {'w': W, 'h': H, 'pieces': []}
    for i in range(len(pts)):
        m = (lab == i)
        mi = Image.fromarray((m * 255).astype(np.uint8))
        inner = np.asarray(mi.filter(ImageFilter.MinFilter(5))) > 0
        rim = m & ~inner
        # balta plėšimo juosta – netolygi
        rim_w = rim | (m & ~np.asarray(mi.filter(ImageFilter.MinFilter(9))).astype(bool) & (fine > 0.15))
        ys, xs = np.where(m)
        x0, x1, y0, y1 = max(0, xs.min() - 6), min(W, xs.max() + 7), max(0, ys.min() - 6), min(H, ys.max() + 7)
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        sub = arr[y0:y1, x0:x1]
        mm = m[y0:y1, x0:x1]
        rgba[..., :3] = sub
        rgba[..., 3] = mm * 255
        rw = rim_w[y0:y1, x0:x1]
        paper = np.array([246, 242, 232], np.uint8)
        rgba[rw, :3] = paper
        # kirpimo linija: plona pilka aplink skiautę
        outer = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
        line = outer & ~mm
        rgba[line] = (150, 150, 150, 255)
        fn = f'{key}_{i}.png'
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, fn))
        meta['pieces'].append({'f': fn, 'x': int(x0), 'y': int(y0), 'w': int(x1 - x0), 'h': int(y1 - y0)})
    return meta


def main():
    specs = json.loads(subprocess.check_output(['node', os.path.join(ROOT, 'tools', 'torn-specs.js')], cwd=ROOT))
    allm = {}
    for sp in specs:
        allm[sp['key']] = tear(sp)
        print(sp['key'], len(allm[sp['key']]['pieces']), 'skiautės')
    with open(os.path.join(SRC, 'torn.js'), 'w') as f:
        f.write('/* sugeneruota: python3 tools/torn.py – nekeisti ranka */\nwindow.TORN = ' + json.dumps(allm, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    main()
