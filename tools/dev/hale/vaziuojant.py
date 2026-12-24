"""lm_hale (vaizdas pro automobilio langą; galutinis – su salonu: python3 salonas.py rasyk, po to raiska.py s lm_hale) – 5 apšvietimai. Aplinka lieka iš ankstesnio paveikslo, pastatas – naujas."""
import sys, os; from sviesa import *
P0 = '/home/claude/kauno-seseliai/tools/dev/hale/senas/'; OUT = '/home/claude/kauno-seseliai/tools/pikseliai/s/'
KS = ['', '@diena', '@diena_sauleta', '@diena_slapia', '@naktis_slapia']; rd = lambda k: cv2.imread(P0 + 'lm_hale' + k + '.webp')[..., ::-1].astype(np.float32) / 255
def kam(D, px, yaw, f=520, eye=2.8, hz=243): a = np.radians(yaw) + np.arctan((px - 344) / f); return Cam((61 - D * np.sin(a), -D * np.cos(a), eye), yaw, 0, f, 344, hz)
cam = kam(56, 384, -28.5)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
SEN = np.zeros((H, W), np.uint8)   # senasis pastatas (su lempomis priešais)
cv2.fillPoly(SEN, [np.array([(101, 206), (116, 203), (124, 196), (124, 180), (160, 154), (232, 128), (340, 113), (372, 106), (400, 106), (418, 118), (428, 140), (428, 176), (436, 188), (437, 270), (355, 275), (200, 271), (101, 265)])], 1)
LEMP = np.zeros((H, W), np.uint8); LEMP[104:170, 243:312] = 1; LEMP[165:314, 266:287] = 1
def zibintas(cx, top, base, pl, st=1):   # žibinto kaukė: finialas, dvi arkos, du gaubtai, stulpas, cokolis (pagal paveiksle esančius žibintus)
    m = np.zeros((H, W), np.uint8); h = base - top; I = lambda *q: tuple(int(round(v)) for v in q)
    cv2.line(m, I(cx, top), I(cx, base), 1, 1)
    for d in (-1, 1):
        cv2.ellipse(m, I(cx + d * pl * .56, top + h * .075), I(pl * .46, h * .055), 0, 180, 360, 1, 1); x = cx + d * pl
        cv2.fillPoly(m, [np.array([I(x, top + h * .08), I(x + pl * .36, top + h * .165), I(x + pl * .24, top + h * .235), I(x, top + h * .25), I(x - pl * .24, top + h * .235), I(x - pl * .36, top + h * .165)])], 1)
    w = max(0, round(h * .014)); m[int(top + h * .05):int(base), int(cx - w):int(cx + w) + 1] = 1; w = max(1, round(h * .032)); m[int(base - h * .23):int(base), int(cx - w):int(cx + w) + 1] = 1; w = max(1, round(h * .045)); m[int(base - h * .06):int(base) + 1, int(cx - w):int(cx + w) + 1] = 1; return m
D0 = rd('@diena'); L0 = D0.mean(2); _bg = cv2.GaussianBlur(cv2.dilate(L0, np.ones((9, 9), np.uint8)), (0, 0), 3)
FG = np.zeros((H, W), np.uint8)
def _didysis():   # didysis žibintas: ornamentas išskiriamas iš dieninio vaizdo, gaubtai ir stulpas – pagal matmenis
    m = np.zeros((H, W), np.uint8); r = (slice(104, 157), slice(244, 311)); m[r] = (L0[r] < _bg[r] * .69); n, l, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    for i in range(1, n):
        if st[i][4] < 8 or (st[i][0] > 300 and st[i][1] > 144): m[l == i] = 0
    m[147:157, 306:] = 0; m[147:157, :247] = 0
    for x in (255.5, 298.5): cv2.fillPoly(m, [np.array([(x - 1, 134), (x + 1, 134), (x + 8, 144), (x + 6, 148), (x + 5, 161), (x + 1, 165), (x - 1, 165), (x - 5, 161), (x - 6, 148), (x - 8, 144)]).round().astype(np.int32)], 1)
    for y0, y1, a, b in ((108, 157, 275, 278), (157, 182, 275, 278), (182, 255, 274, 278), (255, 262, 273, 280), (262, 274, 271, 281), (274, 276, 269, 284), (276, 304, 271, 283), (304, 311, 268, 286)): m[y0:y1, a:b + 1] = 1
    return m
ZIB = [(392.4, 178, 287, 12.1), (437, 204, 278, 7.6), (463.4, 216, 274, 5.7), (483.4, 227, 269, 4.4), (499.3, 234, 267, 3.5)]
DID = _didysis(); FG |= DID | zibintas(*ZIB[0]); FT = np.zeros((H, W), np.uint8)
for z_ in ZIB[1:]: FT |= zibintas(*z_)     # tolimi žibintai: perkeliamas tik jų tamsumas / švytėjimas
FG[221:248, 84:110] = 1; FG[247:292, 96:98] = 1                      # lentelė
for y in range(150, 300): w_ = np.where(L0[y, :63] < .33)[0]; FG[y, :(w_.max() + 1 if len(w_) else 0)] = 1   # kamienas
def istempti(p, ok, it=9):   # pull–push: glotnus nežinomos srities užpildymas iš kraštų
    if min(p.shape[:2]) < 4 or it == 0: w = ok[..., None]; return np.where(w > 0, p, (p * w).sum((0, 1)) / max(w.sum(), 1e-6))
    h, w = p.shape[:2]; a = cv2.resize(ok, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA); q = cv2.resize(p * ok[..., None], (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-6)[..., None]
    d = istempti(q, (a > .05).astype(np.float32), it - 1); u = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC); return np.where(ok[..., None] > 0, p, u)
def dangus(p, tamsu):   # švarus dangus vietoj senojo pastato
    bl = SEN | cv2.dilate(FG | FT, np.ones((5, 5), np.uint8)); ok = (bl == 0) & (yy < 250); l = p.mean(2); md = cv2.medianBlur((l * 255).astype(np.uint8), 5).astype(np.float32) / 255; b = cv2.GaussianBlur(cv2.dilate(md, np.ones((15, 15), np.uint8)), (0, 0), 6)
    ok &= (l > b - .045) & (l < b + .05); ok = cv2.erode(ok.astype(np.uint8), np.ones((2, 2), np.uint8)); f = istempti(p, ok.astype(np.float32)); f = cv2.GaussianBlur(f, (0, 0), 5); return f
SV = {  # dangaus šviesa, atšvaitas, saulė, langų švytėjimas, rūkas
 '': dict(amb=((.27, .295, .36), (.20, .19, .19)), em=1., ruk=((.31, .30, .30), .22, .42), naktis=True, tir=0.),
 '@diena': dict(amb=((.72, .76, .84), (.62, .66, .74)), em=0., ruk=((.66, .70, .755), .30, .12), naktis=False, tir=.1),
 '@diena_sauleta': dict(amb=((.45, .56, .74), (.42, .47, .58)), sun=((-.25, .93, .30), (1.5, 1.2, .8)), em=0., ruk=((.62, .70, .80), .24, .12), naktis=False, tir=0.),
 '@diena_slapia': dict(amb=((.46, .52, .57), (.30, .33, .36)), em=0., ruk=((.47, .525, .565), .30, .14), naktis=False, tir=.8),
 '@naktis_slapia': dict(amb=((.24, .29, .335), (.13, .145, .16)), em=1., ruk=((.34, .39, .42), .32, .34), naktis=True, tir=.8)}
LAMPOS = [((58.8, -35.5, 6.6), 6.5), ((0, 0, 0), 0)]
def lempu_vietos():   # trijų žibintų vieta erdvėje pagal jų pagrindą paveiksle
    G, _ = zeme(cam); return [G[y, x] + np.array([0, 0, 6.3]) for x, y in ((277, 310), (392, 286), (437, 276))]
def azuolas(x, y, h, seed, sh=(H, W)):   # tolimas ąžuolas: kaukė 0..1 (storesnės šakos tamsesnės)
    r = np.random.default_rng(seed); m = np.zeros(sh, np.float32); ss = 2
    def sk(x, y, a, l, w, g):
        if g > 8 or l < 2.2: return
        n = 3; 
        for i in range(n):
            a += r.normal(0, .13); x2, y2 = x + np.sin(a) * l / n, y - np.cos(a) * l / n * .96; t = np.zeros(sh, np.uint8); cv2.line(t, (int(round(x)), int(round(y))), (int(round(x2)), int(round(y2))), 1, max(1, int(round(w))), cv2.LINE_8); m[t > 0] = np.maximum(m[t > 0], 1. if w > 1.6 else .82 if w > .9 else .62); x, y = x2, y2
            if i < n - 1 and g > 0 and r.random() < .55: sk(x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.05), l * r.uniform(.45, .7), w * .55, g + 2)
        k = 2 if r.random() < .72 or g > 2 else 3; sp = r.uniform(.32, .58)
        for i in range(k): sk(x, y, a * .93 + (i - (k - 1) / 2) * 2 * sp + r.normal(0, .1), l * r.uniform(.70, .86), w * .68, g + 1)
    sk(x, y, r.normal(0, .05), h * .27, h * .062, 0); return m
MEDZ = [(312, 262, 150, 4, .50), (404, 262, 142, 11, .55), (236, 262, 136, 23, .34), (462, 262, 118, 8, .42), (356, 262, 128, 31, .30), (110, 258, 100, 17, .30)]
MED = [(azuolas(*q[:4]), q[4]) for q in MEDZ]
def viena(k):
    v = SV[k]; p = rd(k); nk = v['naktis']; sk = dangus(p, nk); s = statyk(cam, nk, v['tir']); lp = lempu_vietos() if nk else []; w = np.float32([1.0, .74, .42]); rg = np.random.default_rng(9)
    o, m = apsviesti(s, v['amb'], v.get('sun'), [(q, w * a, r) for q, a, r in zip(lp, (3.0, 2.0, 1.8), (11, 9, 9))] + ([((30.5, -5., 3.3), w * .8, 3.2), ((66, 31.4, 3.3), w * .8, 3.)] if nk else []), v['em'], v['ruk'])
    c, al, idm, z, ps = mazinti(s, o, m); linijos(c, idm, cam, briaunos(cam), .62 if nk else .6); linijos(c, idm, cam, langu_linijos(), .92 if nk else .7); kontūrai(c, al, idm, z, .6 if nk else .66)
    sn = np.float32(v['amb'][0]) * (1.25 if nk else 1.08); varvekliai(c, idm, 4, sn.clip(0, 1), kiek=.30 if v['tir'] < .5 else .16)
    # fonas: dangus ir Ąžuolyno medžiai už stogo
    f = np.where(SEN[..., None] > 0, sk + rg.normal(0, .004, (H, W, 1)), p); M = np.ones((H, W), np.float32); stp = {'': 1.15, '@naktis_slapia': .95, '@diena_sauleta': .85}.get(k, .9)
    for m_, st in sorted(MED, key=lambda q: q[1]): M = np.minimum(M, 1 - m_ * st * stp * np.clip((272 - yy) / 90, .35, 1))
    f = f * M[..., None] + (1 - M[..., None]) * np.float32(v['ruk'][0]) * .22
    # žemė: tarp naujų pamatų ir senosios apačios – to paties sniego tąsa; sniego pusnelės prie sienų
    yb = np.array([H - 1 - np.argmax(al[::-1, x]) if al[:, x].any() else -1 for x in range(W)]); se = np.array([H - 1 - np.argmax(SEN[::-1, x]) if SEN[:, x].any() else -1 for x in range(W)]); G = p.copy()
    G[262:278, 342:350] = p[262:278, 352:360]
    ap = np.where(se > 0, se + 3, 263)
    for x in range(W):
        for y in range(244, ap[x]): G[y, x] = G[min(H - 1, 2 * ap[x] - y), x]
    pn = (nz(1, W, 9, 21)[0] * 2.6 + nz(1, W, 31, 22)[0] * 2.4 - .6) * (.6 if v['tir'] > .5 else 1.); br = 1.10 if nk else 1.04
    for x in range(W):
        if yb[x] > 0:
            y1 = yb[x] - int(round(max(0, pn[x]))); al[y1 + 1:, x] = False; f[y1 + 1:max(ap[x], yb[x] + 1), x] = G[y1 + 1:max(ap[x], yb[x] + 1), x]; f[y1 + 1, x] = np.clip(G[y1 + 1, x] * br, 0, 1)
    c = paletė(c, al, 56); a = al[..., None]; r = np.where(a, c, f)
    if nk:   # langų ir portalo šviesa ant sniego
        Z, vz = zeme(cam); E = np.zeros((H, W), np.float32)
        for x in np.linspace(21.5, 39.5, 6):
            d = np.array([x, 0, 7.9]) - Z; q = np.linalg.norm(d, axis=-1); E += (np.clip(d[..., 2] / q, 0, 1) * np.clip(d[..., 1] / q, 0, 1) / (1 + (q / 8) ** 2)).astype(np.float32) / 6 * 5.5
        d = np.array([30.5, -2.5, 2.8]) - Z; q = np.linalg.norm(d, axis=-1); E += (np.clip(d[..., 2] / q, 0, 1) / (1 + (q / 4.) ** 2)).astype(np.float32) * 1.7
        E = np.round(E * 14) / 14; g = vz & ~al & (yy > 250) & (FG == 0); L = p.mean(2, keepdims=True); r[g] = (r + (E[..., None] * w) * (.18 + L) * (.95 if k == '' else .8))[g]
        if v['tir'] > .5:   # šlapias asfaltas atspindi
            for x in range(W):
                if yb[x] > 0 and yb[x] < 290:
                    for i in range(2, 44):
                        y = yb[x] + i; ys = yb[x] - int(i * 1.7)
                        if y < 316 and ys > 0 and not FG[y, x] and al[ys, x] and p[y, x].mean() < .36: r[y, x] += c[ys, x] * .34 * (1 - i / 46) * (.55 + .45 * ((y * 7 + x // 3) % 3 > 0))
    # atmosfera: žibintų švytėjimas (arba saulės) virš pastato, tolumos rūkas prie gatvės
    B = np.zeros((H, W, 3), np.float32)
    if nk:
        for (x, y, rr, a_) in [(255.5, 153, 15, .40), (298.5, 153, 15, .40)] + [(cx + d * pl, tp + (bs - tp) * .19, 1.15 * pl, .36) for cx, tp, bs, pl in ZIB for d in (-1, 1)]:
            q = np.hypot(xx - x, yy - y); B += (np.exp(-q / rr) * a_)[..., None] * np.float32([1., .74, .42])
    if 'sauleta' in k: q = np.hypot(xx - 487, yy - 187); B += (np.exp(-q / 34) * .75)[..., None] * np.float32([1., .90, .66])
    zn = (al | (SEN > 0)) & (yy < 268); B = np.round(B * 60) / 60; r = np.where(zn[..., None], r + B * (1 - r * .75), r)
    if k == '': r = np.where((rg.random((H, W)) < .0009)[..., None] & zn[..., None], np.float32([.62, .63, .66]), r)
    elif '@diena' == k: r = np.where((rg.random((H, W)) < .0006)[..., None] & zn[..., None], np.float32([.84, .87, .92]), r)
    q = p.mean(2, keepdims=True) / np.maximum(sk.mean(2, keepdims=True), .03); t = np.where(q > 1.12, p, r * np.clip(q, .45, 1) if not nk else np.minimum(r, p) * .5 + r * np.clip(q, .4, 1) * .5); t = np.where((al & (q[..., 0] <= 1.12))[..., None], r * (.52 if nk else .58), t); r = np.where((FT > 0)[..., None], t, r)
    return np.where(FG[..., None] > 0, p, r).clip(0, 1), al
if __name__ == '__main__':
    R = [viena(k)[0] for k in KS]
    if 'rasyk' in sys.argv:
        from PIL import Image
        for k, r in zip(KS, R): Image.fromarray((r * 255).round().astype(np.uint8)).save(OUT + 'lm_hale' + k + '.webp', 'WEBP', lossless=True)
    for i, r in enumerate(R): cv2.imwrite(f'/tmp/hale/v{i}.png', cv2.resize((r * 255).astype(np.uint8)[..., ::-1], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
