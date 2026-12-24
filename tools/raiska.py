#!/usr/bin/env python3
"""Aukštesnės raiškos vaizdai televizoriui iš pikselinių originalų (tools/pikseliai → zaidimas/img).
  scenos 688×384 → 960×540 (televizoriuje kiekvienas taškas lygiai 2×2 – nebėra nelygių eilučių), pokalbių portretai 442×592 → 700×938 (1:1).
  Žmonės (z) ir daiktų pakeitimai (o) didinami kartu su scena, todėl siūlių nesimato; jų vietos perskaičiuojamos zmones.js ir detales.js.
Modelis (nemokamas, CPU): realesr-animevideov3-x4 iš github.com/xinntao/Real-ESRGAN releases v0.2.5.0 (…ncnn-vulkan…zip) → /root/.modeliai/ ; pip install ncnn
Naudojimas: python3 tools/raiska.py s|z|o|pc [vardo pradžia …]   (be vardų – tik tai, kas pasikeitė)"""
import ncnn, numpy as np, os, sys, glob, json, cv2, time
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; P = R + 'tools/pikseliai/'; Z = R + 'zaidimas/'; M = os.environ.get('MODELIAI', '/root/.modeliai') + '/realesr-animevideov3-x4'
W, H, BW, BH = 688, 384, 960, 540
net = ncnn.Net(); net.opt.use_vulkan_compute = False; net.opt.num_threads = 2; net.load_param(M + '.param'); net.load_model(M + '.bin')
def up(a, w, h):
    q = 10; z = np.ascontiguousarray(np.pad(a, ((q, q), (q, q), (0, 0)), 'reflect').transpose(2, 0, 1).astype(np.float32) / 255); ex = net.create_extractor(); ex.input(INP, ncnn.Mat(z).clone())
    o = np.array(ex.extract('output')[1]).transpose(1, 2, 0)[q * 4:-q * 4, q * 4:-q * 4]; return cv2.resize(np.clip(o, 0, 1), (w, h), interpolation=cv2.INTER_AREA) * 255
INP = [l for l in open(M + '.param') if l.startswith('Input')][0].split()[4]
rd = lambda f, m='RGB': np.asarray(Image.open(f).convert(m)).astype(np.float32)
def put(a, f, q=91):
    im = Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)); im.save(f, 'WEBP', quality=q, method=5, use_sharp_yuv=True, **(dict(alpha_quality=100, exact=False) if im.mode == 'RGBA' else {}))
def alfa(al, w, h, k=1.5): u = cv2.resize(cv2.resize(al, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), (w, h), interpolation=cv2.INTER_AREA) / 255; return np.clip((u - .5) * k + .5, 0, 1) * 255 if k else np.clip(u, 0, 1) * 255
def js(f): s = open(f).read(); i = s.index('= {') + 2; return s[:i], json.loads(s[i:].rstrip().rstrip(';'))
def bb(al):
    ys, xs = np.where(al > 5); return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
def vieta(b): return [round(b[0] * 344 / BW, 4), round(b[1] * 192 / BH, 4), round((b[2] - b[0]) * 344 / BW, 4), round((b[3] - b[1]) * 192 / BH, 4)]
def pilnas(f, fr):  # iškarpa su savo vieta -> visas 688×384 sluoksnis
    a = rd(f, 'RGBA'); L = np.zeros((H, W, 4), np.float32); x, y = round(fr[0] * 2), round(fr[1] * 2); w, h = round(fr[2] * 2), round(fr[3] * 2)
    if a.shape[:2] != (h, w): a = cv2.resize(a, (w, h), interpolation=cv2.INTER_NEAREST)
    ys, xs = slice(max(0, y), min(H, y + h)), slice(max(0, x), min(W, x + w)); L[ys, xs] = a[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]; return L
over = lambda S, L: S * (1 - L[..., 3:] / 255) + L[..., :3] * L[..., 3:] / 255
def reikia(src, dst, names): k = os.path.basename(src); return any(k.startswith(n) for n in names) if names else (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src) or Image.open(dst).size == Image.open(src).size)
if __name__ == '__main__':
    what, names = sys.argv[1], sys.argv[2:]; t0 = time.time(); n = 0
    if what == 's':
        for f in sorted(glob.glob(P + 's/*.webp')):
            d = Z + 'img/s/' + os.path.basename(f)
            if reikia(f, d, names): put(up(rd(f), BW, BH), d); n += 1
    if what == 'pc':
        for f in sorted(glob.glob(P + 'pc/*.webp')):
            if f.endswith('_b.webp'): continue
            d = Z + 'img/pc/' + os.path.basename(f)
            if not reikia(f, d, names): continue
            a = rd(f, 'RGBA'); fr = (a[..., 3:] / 255); bg = np.array([22, 26, 30], np.float32); base = a[..., :3] * fr + bg * (1 - fr); al = alfa(a[..., 3], 700, 938); u = up(base, 700, 938)
            k = np.clip(al[..., None] / 255, .02, 1); u = np.clip((u - bg * (1 - k)) / k, 0, 255); put(np.dstack([u, al]), d, 90); n += 1; b = f[:-5] + '_b.webp'
            if os.path.exists(b):
                q = rd(b, 'RGBA'); m = q[..., 3:] / 255; put(np.dstack([up(base * (1 - m) + q[..., :3] * m, 700, 938), alfa(q[..., 3], 700, 938, 0)]), d[:-5] + '_b.webp', 90)
    if what in ('z', 'o'):
        fj, var = ('zmones.js', 'zm') if what == 'z' else ('detales.js', 'ov'); hd, src = js(P + fj); _, cur = js(Z + fj); out = {}
        for k, v in src.items():
            fr = v[0] if what == 'z' else v; f = f'{P}{what}/{k}.webp'; d = f'{Z}img/{what}/{k}.webp'
            if not reikia(f, d, names) and k in cur: out[k] = cur[k]; continue
            S = rd(P + f's/{k.split("~")[0]}.webp'); L = pilnas(f, fr); sh = None
            if L[..., 3].max() < 6: open(d, 'wb').write(open(f, 'rb').read()); out[k] = v; continue  # tyčia tuščias
            if what == 'z' and v[1]: sh = pilnas(f'{P}z/{k}~s.webp', v[1]); S = over(S, sh)
            u = up(over(S, L), BW, BH); al = alfa(L[..., 3], BW, BH, 1.5 if what == 'z' else 0); b = bb(al); put(np.dstack([u, al])[b[1]:b[3], b[0]:b[2]], d, 92); n += 1; o = vieta(b)
            if what == 'z':
                o2 = None
                if sh is not None:
                    w = np.dstack([cv2.resize(sh[..., :3], (BW, BH), interpolation=cv2.INTER_LINEAR), cv2.resize(sh[..., 3], (BW, BH), interpolation=cv2.INTER_LINEAR)]); b = bb(w[..., 3]); put(w[b[1]:b[3], b[0]:b[2]], f'{Z}img/z/{k}~s.webp', 90); o2 = vieta(b)
                o = [o, o2]
            out[k] = o
        open(Z + fj, 'w').write(hd + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n')
    print(what, n, 'vaizdų', round(time.time() - t0), 's')
