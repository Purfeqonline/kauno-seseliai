#!/usr/bin/env python3
"""Kauno žemėlapis žaidime: iš atlaso lapų (tools/dev/atlasas/img) sudeda kiekvienos bylos miesto vaizdą 1920×1080 (be lapų ir kvadratų) → zaidimas/img/s/miestas_<byla>.webp
ir spausdina, kur jame atsiduria vietos ir rajonų pavadinimai (įrašoma į assets.js: miestai). python3 tools/miestas.py vaizdai – perpiešia ir vaizdus; be žodžio – tik kortelių vietas. Koordinatės – senieji 1600×900 „A“ vienetai (1 vnt. = 8 didelio žemėlapio taškai)."""
import json, os, sys, cv2, numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; D = R + 'tools/dev/atlasas/'
s = open(D + 'atlasas.js').read(); i = s.index('ART.ATLAS = ') + 12; A = json.loads(s[i:s.index('};', i) + 1]); U = A['U']
# [kairė, viršus, plotis] „A“ vienetais; aukštis = plotis·9/16
REG = {'c1': (505, 470, 860), 'c2': (150, 100, 1760), 'c3': (300, 130, 1550), 'c4': (190, 4, 1925)}
def lapas(k): return Image.open(f'{D}img/atlas_{k}.jpg').convert('RGB')
def iskirpti(x0, y0, w):
    px = 1920 / (w * U); c = {}
    for key, (sx, sy) in A['sheets'].items():
        a, b = (sx / U - x0) * U * px, (sy / U - y0) * U * px; ww, hh = A['SW'] * px, A['SH'] * px
        if a > 1920 or b > 1080 or a + ww < 0 or b + hh < 0: continue
        im = lapas(key).resize((max(1, round(ww)), max(1, round(hh))), Image.LANCZOS); m = Image.new('L', im.size, 255)
        # lapų kraštai susiliejami, kad nesimatytų siūlių
        f = np.asarray(m).astype(np.float32).copy(); n = max(2, round(im.width * .03)); r = np.linspace(0, 1, n)
        f[:, :n] *= r; f[:, -n:] *= r[::-1]; f[:n] *= r[:, None]; f[-n:] *= r[::-1][:, None]
        c[key] = (im, f, round(a), round(b))
    acc = np.zeros((1080, 1920, 3), np.float32); wt = np.zeros((1080, 1920), np.float32)
    for im, f, a, b in c.values():
        I = np.asarray(im).astype(np.float32); ya, yb, xa, xb = max(0, b), min(1080, b + im.height), max(0, a), min(1920, a + im.width)
        g = f[ya - b:yb - b, xa - a:xb - a] / 255 + 1e-3; acc[ya:yb, xa:xb] += I[ya - b:yb - b, xa - a:xb - a] * g[..., None]; wt[ya:yb, xa:xb] += g
    o = np.where(wt[..., None] > 0, acc / np.maximum(wt, 1e-6)[..., None], np.array([70, 86, 120], np.float32)); return o, wt
if __name__ == '__main__':
    for c, (x, y, w) in REG.items():
        if 'vaizdai' not in sys.argv: continue
        o, yra = iskirpti(x, y, w); L = (o @ np.array([.3, .59, .11], np.float32))[..., None]
        # nakties miestas: pastatai pritemdyti, kad matytųsi vaizdų kortelės, o gatvių žibintai ir upės lieka aiškūs
        silt = np.clip((o[..., :1] - o[..., 2:] + 8) / 60, 0, 1); upe = ((o[..., 2] - o[..., 0] > 38) & (np.abs(L[..., 0] - 84) < 26)).astype(np.uint8)
        upe = cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(upe, cv2.MORPH_OPEN, np.ones((7, 7))), cv2.MORPH_CLOSE, np.ones((9, 9))).astype(np.float32), (0, 0), 1.6)[..., None]
        v = cv2.GaussianBlur(o, (0, 0), .7); lv = v @ np.array([.3, .59, .11], np.float32); n = (lv[..., None] * .8 + v * .2) * np.array([.44, .52, .66], np.float32) * .86 + np.array([6, 10, 18], np.float32)
        n = n * (1 - upe * .55) + np.array([22, 52, 84], np.float32) * upe * .62
        zib = silt * np.clip((L - 60) / 90, 0, 1); hal = cv2.GaussianBlur(zib[..., 0], (0, 0), 7)[..., None]; hal2 = cv2.GaussianBlur(zib[..., 0], (0, 0), 2)[..., None]
        n = n + np.array([255, 186, 92], np.float32) * (zib * .55 + hal2 * .55 + hal * .75)
        f = cv2.GaussianBlur(cv2.erode((yra > 0).astype(np.uint8), np.ones((91, 91))).astype(np.float32), (0, 0), 46)[..., None]; n = n * f + np.array([15, 22, 36], np.float32) * (1 - f)  # kur atlaso nebėra – tamsi migla
        o = np.clip(n, 0, 255)
        Image.fromarray(o.round().astype(np.uint8)).save(f'{R}zaidimas/img/s/miestas_{c}.webp', 'WEBP', quality=82, method=6, use_sharp_yuv=True); print(c, os.path.getsize(f'{R}zaidimas/img/s/miestas_{c}.webp') // 1024, 'KB')
    # vaizdų kortelių vietos: kuo arčiau savo taško, nesidengia, palieka laisvus taškus, viršutinę juostą ir antraštę
    import subprocess, random
    js = "global.window=global;const fs=require('fs');const Z='" + R + "zaidimas/';const ev=f=>eval.call(null,fs.readFileSync(Z+f,'utf8'));ev('game.js');for(const c of ['c0','c1','c2','c3','c4','plus'])ev('cases/'+c+'.js');ev('assets.js');GAME.applyPlus();const o={};for(const c of GAME.cases){const m=o[c.id]={};for(const l of c.locations){if(l.parent)continue;const e=(GAME.assets.ext[c.id]||{})[l.id];if(e&&GAME.assets.dalys[e[0]]&&!m[e[0]])m[e[0]]=(GAME.assets.geo[c.id]||{})[l.id]||null}}console.log(JSON.stringify(o))"
    V = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout); FIX = {'ext_aidas': (869, 567), 'ext_hq': (881.5, 659.5), 'ext_notaras': (836, 572)}
    KW, KH = 252, 206; OUT = {}
    LAB = [(k, n, a / U, b / U) for k, n, a, b in A['lab'] if k in 'dxw'] + [('g', 'Laisvės alėja', 842, 551)]
    ANT = {'c1': None, 'c2': (1560, 160, 340, 160), 'c3': None, 'c4': (1560, 160, 340, 160)}
    for c, (x, y, w) in REG.items():
        P = {}; f = 1920 / w
        for k, g in V[c].items():
            q = FIX.get(k) or g[1:]; P[k] = [(q[0] - x) * f, (q[1] - y) * f]
            if k == 'ext_darius': P[k] = [1896, 330]   # į Vilnių – už žemėlapio krašto
        ks = list(P); best = None; rnd = random.Random(7)
        def kaina(K):
            e = 0
            for i, k in enumerate(ks):
                a, b = K[k]; px, py = P[k]; dx = max(a - px, 0, px - a - KW); dy = max(b - py, 0, py - b - KH); d = (dx * dx + dy * dy) ** .5
                e += abs(d - 46) * 1.0 + (900 if d < 14 else 0)
                for j, m in enumerate(ks):
                    if j != i:
                        qx, qy = P[m]
                        if a - 26 < qx < a + KW + 26 and b - 26 < qy < b + KH + 26: e += 700
                    if j > i:
                        ox = min(a, K[m][0]) + KW + 26 - max(a, K[m][0]); oy = min(b, K[m][1]) + KH + 22 - max(b, K[m][1])
                        if ox > 0 and oy > 0: e += 900 + ox * oy * .05
                z = ANT[c]
                if z and a < z[0] + z[2] and a + KW > z[0] and b < z[1] + z[3] and b + KH > z[1]: e += 900
            return e
        for t in range(6):
            K = {k: [min(max(P[k][0] - KW / 2 + rnd.uniform(-200, 200), 40), 1880 - KW), min(max(P[k][1] - KH - 50 + rnd.uniform(-100, 300), 168), 1050 - KH)] for k in ks}; e = kaina(K); T = 400.
            for it in range(26000):
                k = rnd.choice(ks); o0 = K[k]; r = 30 + T * .6; K[k] = [min(max(o0[0] + rnd.gauss(0, r), 40), 1880 - KW), min(max(o0[1] + rnd.gauss(0, r), 168), 1050 - KH)]; e2 = kaina(K)
                if e2 < e or rnd.random() < 2.718 ** ((e - e2) / max(T, .5)): e = e2
                else: K[k] = o0
                T *= .9997
            if best is None or e < best[0]: best = (e, {k: [round(v[0]), round(v[1])] for k, v in K.items()})
        K = best[1]; lab = []
        for kind, n, a, b in LAB:
            X, Y = (a - x) * f, (b - y) * f; ww = len(n) * (15 if kind in 'dx' else 12) / 2 + 12
            if not (30 + ww < X < 1890 - ww and 175 < Y < 1050): continue
            bl = [(q[0] - 8, q[1] - 8, KW + 16, KH + 16) for q in K.values()] + [(q[0] - 20, q[1] - 20, 40, 40) for q in P.values()] + ([ANT[c]] if ANT[c] else []) + [(q[2] - 90, q[3] - 24, 180, 48) for q in lab]
            for dy in (0, 40, -40, 80, -80):
                if 178 < Y + dy < 1045 and not any(X - ww < r[0] + r[2] and X + ww > r[0] and Y + dy - 18 < r[1] + r[3] and Y + dy + 18 > r[1] for r in bl): lab.append([kind, n, round(X), round(Y + dy)]); break
        OUT[c] = {'t': {k: [round(P[k][0]), round(P[k][1])] + K[k] for k in ks}, 'l': lab, 'a': bool(ANT[c])}; print(c, 'kaina', round(best[0]), OUT[c]['t'])
    a = R + 'zaidimas/assets.js'; t = open(a).read(); i = t.index('    miestai: '); j = t.index('\n', i); t = t[:i] + '    miestai: ' + json.dumps(OUT, ensure_ascii=False, separators=(',', ':')) + ',' + t[j:]; open(a, 'w').write(t)
