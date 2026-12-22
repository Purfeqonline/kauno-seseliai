#!/usr/bin/env python3
"""Aukštos raiškos vaizdai iš išsaugotų originalų: scenos 688×384, veidai 442×592, figūros 236 px – viskas .webp (beveik be nuostolių).
Spausdinimo vaizdai (img/print) neliečiami. Žmones į scenas po to įkomponuoja tools/zmones.py."""
import json, os, glob, sys, cv2, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Z = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/zaidimas/img/'; D = os.path.dirname(os.path.abspath(__file__)) + '/dev/'
W, H = 688, 384
def put(im, f): im.save(f, 'WEBP', quality=95, method=6, use_sharp_yuv=True, **(dict(alpha_quality=100, exact=False) if im.mode == 'RGBA' else {}))
def near(a, b): return float(np.abs(a.astype(int) - b.astype(int)).mean())
def ecc(raw, cur):  # iškarpa / poslinkis: suderina originalą su dabartiniu kadru
    c = cv2.resize(cur, (W, H), interpolation=cv2.INTER_CUBIC); g1, g2 = [cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 2) for x in (c, raw)]
    s = cv2.SIFT_create(4000); k1, d1 = s.detectAndCompute(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), None); k2, d2 = s.detectAndCompute(cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY), None)
    m = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, 2) if a.distance < .7 * b.distance]; M, inl = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in m]), np.float32([k2[a.trainIdx].pt for a in m]), ransacReprojThreshold=1.5)
    o = cv2.warpAffine(raw, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); print('  suderinta', len(m), int(inl.sum()), M.round(3).tolist(), 'skirtumas', round(near(cv2.resize(o, (344, 192), interpolation=cv2.INTER_AREA), cur), 2)); return o
def scenes():
    src = json.load(open('/tmp/loc.json')); src = {k: v[4] for k, v in src.items()}
    for k in ['epi_c3_barrel', 'epi_c4_bridge', 'epi_c4_stone', 'epi_final']: src[k] = D + f'cine2/{k}_1k.png'
    src.update(c1_street='/home/claude/assets/s/c1_street.png', c1_photo13='/tmp/ph_c1_photo13.png', c2_polaroid='/tmp/ph_c2_polaroid.png', c3_shed_in='/home/claude/assets/edit3/c3_shed_in.png'); al = dict(c3_family='/tmp/ph_c3_family.png', c4_golf='/tmp/ph_c4_golf2.png')
    out = {}
    for f in sorted(glob.glob(Z + 's/*.png')):
        k = os.path.basename(f)[:-4]; cur = cv2.imread(f)
        if cur.shape[1] not in (344, 688): print('praleista', k, cur.shape); continue
        c3 = cv2.resize(cur, (344, 192), interpolation=cv2.INTER_AREA)
        if k in al: r = cv2.imread(al[k]); r = ecc(cv2.resize(r, (W, H), interpolation=cv2.INTER_AREA) if r.shape[1] != W else r, c3)
        elif k in src: r = cv2.resize(cv2.imread(src[k]), (W, H), interpolation=cv2.INTER_AREA)
        elif k.startswith('lm_'): continue
        else: print('!! be originalo', k); r = cv2.resize(cur, (W, H), interpolation=cv2.INTER_NEAREST)
        out[k] = (r, near(cv2.resize(r, (344, 192), interpolation=cv2.INTER_AREA), c3))
    return out
def pc_hi(raw, a_lo):  # iškarpos kraštas: mažoji kaukė padidinama ir patikslinama pagal originalo spalvas
    h, w = raw.shape[:2]; up = cv2.GaussianBlur(cv2.resize(a_lo, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), .9).astype(float) / 255
    core = (up > .5).astype(np.uint8); far = cv2.dilate(core, np.ones((9, 9), np.uint8)); bg = cv2.inpaint(cv2.resize(raw, (w // 4, h // 4), interpolation=cv2.INTER_AREA), cv2.resize(far, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA)
    bg = cv2.resize(bg, (w, h), interpolation=cv2.INTER_CUBIC); d = np.abs(raw.astype(int) - bg).max(2); band = (cv2.dilate(core, np.ones((5, 5), np.uint8)) > 0) & (cv2.erode(core, np.ones((5, 5), np.uint8)) == 0)
    al = (up > .5).astype(float); al[band & (d > 34) & (up > .12)] = 1; al[band & (d < 7) & (up < .72)] = 0
    m = cv2.medianBlur((al * 255).astype(np.uint8), 3); e = cv2.GaussianBlur(m, (0, 0), .55); return np.where(m > 0, np.maximum(e, 0), 0).astype(np.uint8)
if __name__ == '__main__':
    what = sys.argv[1:]
    if 'scenos' in what:
        o = scenes(); print(len(o), 'scenų; didžiausi skirtumai', sorted([(round(v[1], 2), k) for k, v in o.items()])[-8:])
        def w1(t): put(Image.fromarray(cv2.cvtColor(t[1][0], cv2.COLOR_BGR2RGB)), Z + f's/{t[0]}.webp')
        with ThreadPoolExecutor(2) as ex: list(ex.map(w1, o.items()))
    if 'pastatai' in what:  # miesto pastatai pro automobilio langą: naujas vaizdas + senojo kadro rėmas
        import re; ns = {}; t = open(D + 'lm2/det.py').read(); exec(t[t.index('FR='):t.index('\nfor k,(add,cut)')], ns); from PIL import ImageDraw
        for k, (add, cut) in ns['FR'].items():
            m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
            for p in add: d.polygon([(x * 2, y * 2) for x, y in p], fill=255)
            for p in cut: d.polygon([(x * 2, y * 2) for x, y in p], fill=0)
            for v in ['', 'diena', 'diena_sauleta', 'diena_slapia', 'naktis_slapia']:
                im = Image.open(D + 'lm2/' + (f'{k}__{v}' if v else ns['SRC'][k]) + '.png').convert('RGB').resize((W, H), Image.BOX); fr = Image.open(D + 'wxvar/lm_' + (f'{k}__{v}' if v else k + '_1k') + '.png').convert('RGB').resize((W, H), Image.BOX)
                im.paste(fr, (0, 0), m); put(im, Z + f's/lm_{k}' + ('@' + v if v else '') + '.webp')
    if 'veidai' in what:
        P = json.load(open('/tmp/selp.json')); B = '/home/claude/assets/blink/raw/'; n = 0
        for f in sorted(glob.glob(Z + 'p/*.png')):
            k = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGB')
            if im.width == 221 and not k.endswith('_b'): im = Image.open(P[k][2]).convert('RGB').resize((442, 592), Image.LANCZOS); n += 1
            put(im, f[:-4] + '.webp')
        print('veidai', n)
        for f in sorted(glob.glob(Z + 'pc/*.png')):
            k = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGBA')
            if im.width == 221 and not k.endswith('_b') and k in P and P[k][2]:
                raw = cv2.imread(P[k][2]); a = pc_hi(raw, np.asarray(im.getchannel('A')).copy()); rgb = cv2.cvtColor(raw, cv2.COLOR_BGR2RGB); hi = Image.fromarray(np.dstack([rgb, a])); put(hi, f[:-4] + '.webp')
                # užmerktos akys iš 896×1200 originalo
                e_ = B + k + '.png'
                if os.path.exists(e_):
                    e = np.asarray(Image.open(e_).convert('RGB').resize((442, 592), Image.LANCZOS)); d = np.abs(rgb.astype(int) - e).sum(2); m = np.zeros((592, 442), np.uint8); y0, y1, x0, x1 = 107, 343, 80, 362; m[y0:y1, x0:x1] = (d[y0:y1, x0:x1] > 70) * 255
                    m = cv2.erode(cv2.dilate(m, np.ones((7, 7), np.uint8)), np.ones((3, 3), np.uint8)); ys, xs = np.nonzero(m)
                    if len(ys):
                        b = np.zeros_like(m); b[int(np.percentile(ys, 2)) - 4:int(np.percentile(ys, 98)) + 5, int(np.percentile(xs, 2)) - 4:int(np.percentile(xs, 98)) + 5] = 1
                        m = cv2.GaussianBlur(cv2.dilate(m * b, np.ones((5, 5), np.uint8)), (0, 0), 1.2)[..., None] / 255.; put(Image.fromarray(np.dstack([(rgb * (1 - m) + e * m).round().astype(np.uint8), a])), f[:-4] + '_b.webp')
            elif not (k.endswith('_b') and os.path.exists(f[:-4] + '.webp')): put(im, f[:-4] + '.webp')
    if 'kunai' in what:
        for k in ['c3_body1', 'c3_body2', 'c4_body1', 'c4_body2', 'c4_body3']: put(Image.open(f'/home/claude/assets/gen5/s/{k}.png').convert('RGB').resize((442, 592), Image.LANCZOS), Z + f's/{k}.webp')
        g = cv2.cvtColor(np.asarray(Image.open(Z + 's/c4_golf.webp').convert('RGB')), cv2.COLOR_RGB2BGR); c = cv2.resize(cv2.imread('/tmp/img_senas/s/c4_golf.png'), (W, H), interpolation=cv2.INTER_CUBIC); m = np.zeros((H, W), np.uint8); m[146:206, 352:424] = 255
        m = cv2.GaussianBlur(m, (0, 0), 2.5)[..., None] / 255.; put(Image.fromarray(cv2.cvtColor((g * (1 - m) + c * m).round().astype(np.uint8), cv2.COLOR_BGR2RGB)), Z + 's/c4_golf.webp')
    if 'figuros' in what:
        sys.path[:0] = ['/home/claude/assets/sprites']; HF = 236
        for f in sorted(glob.glob(Z + 'f/*.png')):
            n = os.path.basename(f); r = next((p for p in (f'/home/claude/assets/{d}/{n}' for d in ('gen7/f', 'gen5/f', 'sprites')) if os.path.exists(p)), None)
            if r:
                a = np.asarray(Image.open(r).convert('RGB')).astype(np.float32); R, G, B = a[..., 0], a[..., 1], a[..., 2]; gx = G - np.maximum(R, B); al = np.clip(1 - (gx - 25) / 60, 0, 1); al[(G > 150) & (gx > 70)] = 0
                a[..., 1] = np.where(gx > 0, np.maximum(R, B) + gx * .15, G); al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).MinFilter(3)))
            else: q = np.asarray(Image.open(D + 'jauku/cut/fig.png').convert('RGBA')).astype(np.float32); a, al = q[..., :3], q[..., 3].astype(np.uint8)
            ys, xs = np.where(al > 40); b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); A = al[b[1]:b[3], b[0]:b[2]].astype(np.float32) / 255; C = a[b[1]:b[3], b[0]:b[2]] * A[..., None]
            h0, w0 = A.shape; w = max(1, round(w0 * HF / h0)); C = cv2.resize(C, (w, HF), interpolation=cv2.INTER_AREA); A = cv2.resize(A, (w, HF), interpolation=cv2.INTER_AREA); rgb = np.where(A[..., None] > .02, C / np.maximum(A[..., None], 1e-3), 0)
            put(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), (A > .5) * 255]).astype(np.uint8)), f[:-4] + '.webp')
    if 'stase' in what:
        J = D + 'jauku/'
        for e in ('calm', 'happy', 'nervous', 'sad'):
            r = np.asarray(Image.open(J + f's2_{e}.png').convert('RGB').resize((442, 592), Image.LANCZOS)); a0 = np.asarray(Image.open(f'/tmp/img_senas/pc/stase_{e}.png').convert('RGBA').getchannel('A')); a = pc_hi(cv2.cvtColor(r, cv2.COLOR_RGB2BGR), a0.copy())
            put(Image.fromarray(np.dstack([r, a])), Z + f'pc/stase_{e}.webp'); put(Image.fromarray(r), Z + f'p/stase_{e}.webp')
            c = np.asarray(Image.open(J + f'raw/stase_{e}.png').convert('RGB').resize((442, 592), Image.LANCZOS)); old, ob = [np.asarray(Image.open(f'/tmp/img_senas/pc/stase_{e}{s}.png').convert('RGB')).astype(int) for s in ('', '_b')]
            m = (np.abs(old - ob).sum(2) > 24).astype(np.uint8) * 255; m = cv2.GaussianBlur(cv2.dilate(cv2.resize(m, (442, 592), interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8)), (0, 0), 1.2)[..., None] / 255.
            b = (r * (1 - m) + c * m).round().astype(np.uint8); put(Image.fromarray(np.dstack([b, a])), Z + f'pc/stase_{e}_b.webp'); put(Image.fromarray(b), Z + f'p/stase_{e}_b.webp')
    if 'uzrasai' in what:  # generatoriaus beprasmiai užrašai
        for k, boxes in {'c1_lobby': [(585, 203, 612, 226)], 'c1_rosin': [], 'c1_stage_b': []}.items():
            im = cv2.cvtColor(np.asarray(Image.open(Z + f's/{k}.webp').convert('RGB')), cv2.COLOR_RGB2BGR); m = np.zeros((H, W), np.uint8)
            for x0, y0, x1, y1 in boxes:
                g = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(int); hsv = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
                q = {'c1_lobby': g > np.median(g) + 7, 'c1_rosin': (g < 105), 'c1_stage_b': (g < 70)}[k]
                if k == 'c1_stage_b':
                    P = np.array([[575, 300], [637, 265], [637, 277], [579, 309]], np.int32); cv2.fillPoly(im, [P], (52, 150, 172)); 
                    for t in np.linspace(.06, .9, 6):
                        a0, b0 = P[0] + (P[1] - P[0]) * (t + .07), P[3] + (P[2] - P[3]) * (t - .02); cv2.fillPoly(im, [np.array([a0, a0 + (P[1] - P[0]) * .075, b0 + (P[2] - P[3]) * .075, b0]).round().astype(np.int32)], (18, 22, 26))
                    continue
                m[y0:y1, x0:x1] = q * 255
            m = cv2.dilate(m, np.ones((3, 3), np.uint8)); o = cv2.inpaint(im, m, 3, cv2.INPAINT_TELEA)
            if k == 'c1_lobby':  # lentelė „Tik personalui“ (apie ją kalba pasakotojas)
                F = dict(T='111010010010010', I='111010010010111', K='101101110101101', P='111101111100100', E='111100110100111', R='110101110101101', S='111100111001111', O='111101101101111', N='101111111111101', A='010101111101101', L='100100100100111', U='101101101101111')
                x0, y0 = 580, 206; cv2.rectangle(o, (x0, y0), (x0 + 44, y0 + 18), (30, 34, 38), -1); cv2.rectangle(o, (x0 + 1, y0 + 1), (x0 + 43, y0 + 17), (92, 112, 124), -1); cv2.rectangle(o, (x0 + 1, y0 + 17), (x0 + 43, y0 + 17), (62, 76, 86), -1)
                for r, w in enumerate(('TIK', 'PERSONALUI')):
                    xx = x0 + 22 - (len(w) * 4 - 1) // 2
                    for ch in w:
                        for q, b in enumerate(F[ch]):
                            if b == '1': o[y0 + 3 + r * 7 + q // 3, xx + q % 3] = (24, 26, 30)
                        xx += 4
            put(Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB)), Z + f's/{k}.webp')
