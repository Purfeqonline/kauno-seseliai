"""Mūsų automobilio salonas halės vaizde: vietoj šalia stovėjusios svetimos mašinos – gatvės tąsa ir ąžuolas, apačioje –
tas pats prietaisų skydelis per visą plotį (vairuotojo ir keleivio pusė), kaip „Romuvos“ vaizde (senas/lm_romuva*)."""
from sviesa import *
import vaziuojant as V
RM = '/home/claude/kauno-seseliai/tools/pikseliai/s/lm_romuva'
rm = lambda k: cv2.imread(RM + k + '.webp')[..., ::-1].astype(np.float32) / 255
def _pol(*P): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(P, np.int32)], 1); return m
AUTO = _pol((430, 348), (436, 333), (455, 328), (456, 312), (503, 312), (516, 296), (534, 270), (560, 236), (574, 224), (592, 214), (618, 204), (650, 196), (688, 191), (688, 384), (430, 384))   # svetima mašina
KAP = _pol((0, 384), (0, 338), (80, 338), (150, 341), (236, 344), (282, 334), (360, 333), (450, 332), (530, 340), (600, 347), (688, 361), (688, 384))                       # mūsų kapotas ir skydelis
def _salonas():
    s = rm('@diena_sauleta').mean(2); d = ((s < .30) & (V.yy > 196)).astype(np.uint8); d[:318, 80:] = 0; d[300:324, 194:216] = 0; d[:330, 232:] = 0; n, l = cv2.connectedComponents(d, connectivity=4); m = (l == l[380, 400]) | (l == l[320, 40]); m = m.astype(np.uint8)
    m |= ((KAP > 0) & (V.xx > 232)).astype(np.uint8); m[362:, :] = 1; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); return m > 0
SAL = _salonas()
TK = (629, 665)     # dešiniojo ąžuolo kamieno kraštai prie buvusio stogo
VPX, VPY = 534., 243.
def gatve(r, k):          # vėžės sueina į vieną tašką (534, 243), todėl tąsa imama palei spindulius iš švarios kelio dalies
    nk = V.SV[k]['naktis']; g = r.copy()
    for a, b, y1 in ((384, 401, 292), (428, 447, 284), (454, 473, 280), (474, 492, 276), (493, 508, 273)): g[262:y1, a:b] = r[y1:2 * y1 - 262, a:b][::-1]      # žibintų cokoliai iš pavyzdžio išimami
    dx, dy = VPX - V.xx, np.maximum(V.yy - VPY, .5); th = np.degrees(np.arctan2(dx, dy)); R_ = np.hypot(dx, dy); T0 = 27.; t2 = np.where(th < T0, T0 + (T0 - th) * .46, th); rmx = np.interp(t2, [20, 27, 34, 41, 50, 62, 75, 90], [58, 72, 80, 88, 104, 140, 230, 300])
    q = np.abs(((R_ / rmx) + 1) % 2 - 1) * rmx; q = np.where(R_ <= rmx, R_, np.maximum(q, rmx * .45)); q = np.maximum(q, 33 / np.maximum(np.cos(np.radians(t2)), .12)); a = np.radians(t2)
    sx = np.clip(VPX - q * np.sin(a), 150, VPX).astype(np.float32); sy = np.clip(VPY + q * np.cos(a), 266, 344).astype(np.float32); z = cv2.remap(g, sx, sy, cv2.INTER_NEAREST)
    if V.SV[k]['tir'] > .5:   # atlydis: vėžių spindulių nėra – balos ir sniego krūvelės perkeliamos iš kairės gatvės pusės
        z2 = np.roll(g, 360, 1); z2[336:352] = z2[320:336][::-1]; zb = .5; wz = np.clip((V.xx - 492 + 14 * nz(H, W, 10, 66)) / 26, 0, 1); z = np.where((wz > zb)[..., None], z2, z)
    zv = np.median(g[276:300, 440:500].reshape(-1, 3), 0); lz = np.clip((V.yy - 262) / 26, 0, 1)[..., None]; z = z * lz + (zv * (.97 + .06 * nz(H, W, 14, 95, .25)[..., None])) * (1 - lz)
    ok = (cv2.dilate(AUTO, np.ones((3, 3), np.uint8)) == 0) & (V.yy < 262) & (V.yy > 150) & (V.xx > 514) & ~((V.xx > 616) & (V.xx < 676)) & ~((V.xx > 583) & (V.xx < 603))
    m = cv2.GaussianBlur(V.istempti(r, ok.astype(np.float32)), (0, 0), 5); zr = np.where(V.xx > VPX, 1, 0) * np.clip((V.yy - 250) / 9, 0, 1); zona = (AUTO > 0) | ((th < T0) & (V.yy > 262) & (V.yy < 352)); zem = V.yy > 262 + 0 * V.xx
    t = np.clip((V.yy - 247 - 2.0 * np.sin(V.xx * .13) - 1.3 * np.sin(V.xx * .31)) / 8, 0, 1)[..., None]; f = m * (1 - t) + z * t
    # tolimų medžių juosta rūke
    rg = np.random.default_rng(6); hh = 6 + 7 * nz(1, W, 26, 91)[0] + 4 * nz(1, W, 7, 92)[0]; j = np.clip((V.yy - (250 - hh[None])) / 3, 0, 1) * (V.yy < 251) * np.clip((V.xx - 545) / 40, 0, 1); f = f * (1 - .07 * j[..., None])
    mt = np.zeros((H, W), np.float32)      # tolimi medžiai už kelio, kaip ir šalia esantys
    for x, hh_, sd, st in ((571, 74, 41, .22), (612, 92, 42, .26), (683, 104, 43, .30), (640, 80, 44, .2), (596, 60, 45, .16)): mt = np.maximum(mt, V.azuolas(x, 256, hh_, sd) * st)
    mt = (1 - mt * (1.25 if nk else 1) * (V.yy < 257) * np.clip((V.yy - 168) / 40, 0, 1))[..., None]; f = f * mt; r = np.where((V.xx > 510)[..., None] & (V.yy < 257)[..., None], r * mt, r)
    if nk: f = f * (1 - .24 * np.clip((V.xx - 545) / 120, 0, 1) * (V.yy > 246))[..., None]
    w = np.maximum(np.maximum(AUTO.astype(np.float32), cv2.GaussianBlur(AUTO.astype(np.float32), (0, 0), 3) * (V.yy < 262) * (V.L0 > .36)), cv2.GaussianBlur(((th < T0) & (V.yy > 268) & (V.yy < 352)).astype(np.float32), (0, 0), 2))[..., None]; return r * (1 - w) + f * w
def kamienas(o, r, p, k):  # ąžuolas dešinėje iki žemės: jo žievė – kairiojo ąžuolo kamienas veidrodžiu
    rg = np.random.default_rng(3); ea = eb = 0; y0, y1, xa, xb = 192, 309, TK[0], TK[1]; sn = np.median(o[312:322, 600:625].reshape(-1, 3), 0)
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0)
        if rg.random() < .35: ea = np.clip(ea + rg.choice([-1, 1]), -1, 1)
        if rg.random() < .35: eb = np.clip(eb + rg.choice([-1, 1]), -1, 1)
        A_, B_ = xa + 1.5 * t - 5 * max(0, t - .72) ** 2 * 13 + ea, xb + 1.5 * t + 6 * max(0, t - .72) ** 2 * 13 + eb; ys = 182 + int((y - y0) * .72); w = np.where(V.L0[ys, 22:62] < .33)[0] + 22; w0, w1 = w.min() + 1, w.max() - 1
        for x in range(int(A_), min(W, int(B_) + 1)):
            u = (x - A_) / max(1, B_ - A_); o[y, x] = p[ys, int(round(w1 - u * (w1 - w0)))] * (1 if k != '' else .9)
    for x in range(int(xa) - 12, min(W, int(xb) + 14)):
        h = int(round(1 + 4 * np.sin((x - xa + 12) / (xb - xa + 26) * np.pi) * nz(1, W, 9, 77)[0, x])); o[y1 - h:y1 + 1, x] = np.median(o[y1 + 3, max(0, x - 3):x + 4], 0) * (1.05 if h > 2 else 1)
    pr = np.median(r[196:206, 588:605], 0); sk = np.median(pr, 0); ka = pr.mean(1) < pr.mean() * 1.02       # tolimesnis medis: kamienas nuo buvusio stogo iki žemės
    for y in range(206, 274):
        t = np.clip((y - 214) / 60, 0, 1)
        for i, x in enumerate(range(588, 605)):
            if AUTO[y, x] and 3 <= i <= 12 + (y > 268): o[y, x] = pr[ka].mean(0) * (1 + .10 * (((x * 5 + y // 5) % 4) == 0) - .06 * (i < 6)) if ka.any() else o[y, x]
    for x in range(586, 606):
        h = int(round(3.5 * np.sin((x - 585) / 21 * np.pi))); o[274 - h:275, x] = o[277, x]
    return o
def salonas(r, k):
    p = V.rd(k); R = rm(k); o = gatve(r, k); o = kamienas(o, r, p, k)
    # senasis statramstis kairėje: po juo – sniegas ir tolimi medžiai
    sn = cv2.GaussianBlur(np.median(p[262:320, 62:90], 1)[:, None], (1, 9), 0)[:, 0]; n = nz(H, W, 12, 33, .3)
    for y in range(226, 384):
        for x in range(0, 92):
            if V.D0[y, x].mean() < .36 and x < (y - 222) * .74 + 4 and not (24 < x < 60 and y < 296): t = np.clip((y - 250) / 8, 0, 1); o[y, x] = (p[222 + (y * 3 + x) % 4, x % 18] * .5 + np.median(p[214:230, 2:16].reshape(-1, 3), 0) * .5) * (1 - t) + sn[int(np.clip(y - 262, 0, 57))] * (.90 + .14 * n[y, x]) * t
    return np.where(SAL[..., None], R, o)
if __name__ == '__main__':
    import sys
    from PIL import Image
    O = []
    for k in V.KS:
        r = salonas(V.viena(k)[0], k).clip(0, 1); i = (r * 255).round().astype(np.uint8); O.append(i)
        if 'rasyk' in sys.argv: Image.fromarray(i).save(V.OUT + 'lm_hale' + k + '.webp', 'WEBP', lossless=True)
    z = [cv2.resize(i, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST) for i in O]; cv2.imwrite('/tmp/hale/n1.png', np.vstack(z[:2])[..., ::-1]); cv2.imwrite('/tmp/hale/n2.png', np.vstack(z[2:])[..., ::-1])
