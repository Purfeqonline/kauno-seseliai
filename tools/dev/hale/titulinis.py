"""t_hale – titulinio ekrano skaidrė: halė iš viršaus. Aplinka (parkas, namai, žibintai) – iš ankstesnio paveikslo (skaidres/hale2.png).
Didžiajame lange – milžiniškas žmogaus su skrybėle ir kamuoliu šešėlis; lango šviesa ir šešėlis tiksliai suprojektuoti ant sniego."""
import sys, os; from sviesa import *; import piesti; import vaziuojant as V
from scipy.optimize import least_squares
R0 = '/home/claude/kauno-seseliai/'; PL = cv2.imread(R0 + 'tools/dev/skaidres/hale2.png')[..., ::-1].astype(np.float32) / 255; W2, H2 = 1376, 768
for _y0, _y1, _x0, _x1, _d in ((578, 624, 718, 764, 50), (618, 680, 734, 746, 14)):   # tuščia lentelė uždengtų šešėlį ant sniego – jos vietoje gretimas sniegas
    _m = np.zeros((H2, W2), np.float32); _m[_y0:_y1, _x0:_x1] = 1; _m = np.clip(cv2.GaussianBlur(_m, (0, 0), 1.6) * 1.9, 0, 1)[..., None]; PL = PL * (1 - _m) + np.roll(PL, _d, 1) * _m
yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32); up2 = lambda i: cv2.resize(i, (W2, H2), interpolation=cv2.INTER_NEAREST); dn = lambda i: cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA)
def kamera(T=((308, 226), (566, 300), (672, 240)), pit=-19, f=900):
    T = np.float64(T); fn = lambda v: (Cam(v[:3] * 10, v[3] * 10, pit, f, 344, 192).pr([(0, 0, 0), (A, 0, 0), (A, L, 0)]) - T).ravel(); v = least_squares(fn, [20, -20, 12, -3.5]).x; return Cam(v[:3] * 10, v[3] * 10, pit, f, 344, 192)
def pol(*P): m = np.zeros((H2, W2), np.uint8); cv2.fillPoly(m, [np.array(P, np.int32)], 1); return m
SEN = pol((652, 452), (652, 326), (664, 312), (710, 304), (708, 268), (730, 240), (790, 202), (850, 180), (930, 163), (1010, 161), (1192, 177), (1234, 200), (1253, 230), (1253, 275), (1270, 282), (1270, 312), (1290, 322), (1290, 440), (1300, 470), (1250, 480), (1160, 560), (1112, 584), (980, 584), (800, 546), (690, 490))
LANGU = pol((596, 462), (700, 460), (840, 540), (976, 575), (976, 634), (880, 638), (690, 600), (600, 500))    # senoji langų šviesa ant sniego
def zmogus(x, z, h):   # siluetas metrais: skrybėlė, paltas, kamuolys po ranka; x – ašis, z – kojos
    k = h / 10.; q = lambda P: [(x + a * k, z + b * k) for a, b in P]
    kun = q([(-1.05, 0), (-.95, 2.6), (-1.35, 3.2), (-1.5, 6.4), (-1.15, 7.15), (-.42, 7.45), (-.42, 7.7), (-.62, 8.0), (-.62, 8.75), (-1.25, 8.8), (-1.25, 9.02), (-.66, 9.08), (-.56, 9.85), (0, 9.7), (.56, 9.85), (.66, 9.08), (1.25, 9.02), (1.25, 8.8), (.62, 8.75), (.62, 8.0), (.42, 7.7), (.42, 7.45), (1.15, 7.15), (1.75, 6.1), (2.3, 4.5), (1.9, 4.0), (1.35, 3.4), (.95, 2.6), (1.05, 0), (.25, 0), (.1, 2.2), (-.1, 2.2), (-.25, 0)])
    ball = [(x + (2.35 + 1.22 * np.cos(t)) * k, z + (5.75 + 1.22 * np.sin(t)) * k) for t in np.linspace(0, 6.283, 20)]; return kun, ball
ZM = zmogus(33.9, 1.35, 9.3)   # šešėlis per visą langą: žmogus stovi arti lempos
def silueto_kauke(X, Z):   # ar taškas lange patenka į šešėlį
    m = np.zeros((600, 2100), np.uint8); f = lambda P: np.array([((a - 20) * 100, (11 - b) * 100) for a, b in P]).astype(np.int32)
    for P in ZM: cv2.fillPoly(m, [f(P)], 1)
    ix, iz = ((X - 20) * 100).astype(int), ((11 - Z) * 100).astype(int); ok = (ix >= 0) & (ix < 2100) & (iz >= 0) & (iz < 600); o = np.zeros(X.shape, bool); o[ok] = m[iz[ok], ix[ok]] > 0; return o
def lango_sviesa(G):       # šviesos šaltinis salės viduje → pro stiklus ant žemės: (šviesu, šešėlis)
    S = np.array([36., 48., 34.]); D = G - S; t = (0 - S[1]) / np.where(np.abs(D[..., 1]) < 1e-6, 1e-6, D[..., 1]); X, Z = S[0] + D[..., 0] * t, S[2] + D[..., 2] * t; x0, x1, z0, z1 = LANG
    i = (G[..., 1] < -1.2) & (t > 0) & (X > x0) & (X < x1) & (Z > z0) & (Z < z1); u, v = ((X - x0) % 2.5) / 2.5, ((Z - z0) % 1.83) / 1.83; st = i & (u > .10) & (u < .90) & (v > .10) & (v < .90); zm = silueto_kauke(X, Z); return st & ~zm, i & zm, Z
def fonas(p):              # dangus, rūkas ir kamienai virš naujojo stogo
    q = dn(p); s = cv2.resize(SEN, (W, H), interpolation=cv2.INTER_NEAREST) > 0; l = q.mean(2); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ok = ~cv2.dilate(s.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (y < 200) & (x > 300) & (x < 628); b = cv2.GaussianBlur(cv2.dilate(cv2.medianBlur((l * 255).astype(np.uint8), 5), np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 5); ok &= (l > b - .05) & (l < b + .02) & (q[..., 0] < q[..., 2])
    f = cv2.GaussianBlur(V.istempti(q, ok.astype(np.float32)), (0, 0), 7); g = np.clip((y - 95) / 85, 0, 1)[..., None]; f = f * (1 - g * .55) + np.float32([.235, .275, .315]) * g * .55
    g = (np.clip((x - 588) / 34, 0, 1) * np.clip((y - 139 - 2 * nz(1, W, 7, 5)) / 5, 0, 1))[..., None]; f = f * (1 - g) + np.float32([.250, .290, .350]) * g
    r = np.random.default_rng(3); f = f + (nz(H, W, 26, 61)[..., None] - .5) * .018
    def kam(xa, xb, y0, y1, c, kr, sn=0., v=0):      # kamienas: kraštai nelygūs, prie žemės platėja ir tirpsta rūke
        ea, eb = 0., 0.
        for j in range(y0, y1):
            if r.random() < .3: ea = np.clip(ea + r.choice([-1, 1]), -1, 1)
            if r.random() < .3: eb = np.clip(eb + r.choice([-1, 1]), -1, 1)
            t = (j - y0) / (y1 - y0); w = 2.2 * t ** 4; a, e = int(round(xa + ea - w)), int(round(xb + eb + w)); k = kr * (1 - .45 * t) * min(1, (j - y0 + 1) / (v + 1)); n = 1 + .12 * (np.arange(a, e) * 3 % 7 < 2); f[j, a:e] = f[j, a:e] * (1 - k) + np.float32(c) * n[:, None] * k
            if sn and r.random() < .55: f[j, a:a + r.integers(1, 3)] = f[j, a] * .4 + np.float32([.33, .38, .45]) * .6
    kam(398, 406, 84, 178, (.155, .185, .215), .85); kam(424, 435, 80, 172, (.15, .18, .21), .9); kam(545, 557, 84, 170, (.15, .18, .205), .85, 0., 8); kam(376, 381, 120, 184, (.17, .20, .235), .7, 0., 26); kam(520, 525, 92, 165, (.165, .195, .225), .7, 0., 26); kam(486, 500, 76, 172, (.115, .125, .145), 1., 1)
    # ąžuolas prie namo (uždengia buvusio pastato kraštą)
    m = V.azuolas(622, 176, 128, 14, (H, W)); return f.clip(0, 1), s, m
def sniegas(p):            # švarus sniegas vietoj senųjų langų šviesos ir senojo pamato
    q = dn(p); m = cv2.resize(((SEN > 0) | ((LANGU > 0) & (cv2.dilate(((p[..., 0] - p[..., 2]) > -.035).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0))).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0; y, x = np.mgrid[0:H, 0:W]
    bad = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; zona = (y > 225) & (x > 290) & (x < 560) & (y < 345); l = q.mean(2); sv = (q[..., 2] > q[..., 0] + .03) & (l > .24); f = cv2.GaussianBlur(V.istempti(q, (~bad & zona & sv).astype(np.float32)), (0, 0), 4)
    n = nz(H, W, 15, 71, .35) * .6 + nz(H, W, 6, 72, .4) * .4; t = np.where(n > .60, 1.09, np.where(n < .40, .90, 1.)); return f * t[..., None], bad & (y > 200)
def stogo_raštas(c, idm, ps, cam):   # vėjo supustytas sniegas: juostos nuolydžio kryptimi, trijų tonų; ąžuolo šešėlis
    m = np.isin(idm, (5, 6)); X, Y = ps[..., 0], ps[..., 1]; h_, w_ = 520, 900; A_ = nz(h_, w_, 90, 81, .13) * .68 + nz(h_, w_, 34, 82, .2) * .32; B_ = nz(h_, w_, 120, 83) ; S = lambda t: cv2.remap(t, (X * 9 + Y * 1.4).astype(np.float32), (Y * 7.4).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    a, b = S(A_), S(B_); t = np.where(a + (b - .5) * .3 > .62, 1.05, np.where(a + (b - .5) * .3 < .37, .925, 1.)); d = np.abs(X - C); t = t * np.where((idm == 5) & (d > 12.6) & (d < 14.6 + 1.2 * a), .90, 1.)
    z = V.azuolas(150, 298, 270, 27, (300, 300)); sh = cv2.remap(cv2.dilate(z, np.ones((3, 3), np.uint8)), ((Y + 8) * 4.4).astype(np.float32), ((X - 4) * 5.0).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT); t = t * (1 - .17 * (sh > .55)); t = t * (1 - .15 * ((X > LANT[1]) & (X < LANT[1] + 2.0) & (Y > LANT[2]) & (Y < LANT[3] + 1)))
    c[m] *= t[m][:, None]
def zibintas2(cx, top, base, pl): return cv2.resize(V.zibintas(cx / 2, top / 2, base / 2, pl / 2)[:H, :W], (W2, H2), interpolation=cv2.INTER_NEAREST)
def piesk():
    cam = kamera(); piesti.SILUETAS = ZM; w = np.float32([1., .74, .42]); s = statyk(cam, True, 0.); G, vz = zeme(cam); lp = [G[y, x] + np.array([0, 0, 6.]) for x, y in ((589, 312), (502, 361), (260, 221))]
    o, m = apsviesti(s, ((.345, .378, .43), (.18, .19, .21)), ((-.55, -.35, .75), (.15, .165, .185)), [(lp[0], w * 1.7, 9), (lp[1], w * 1.5, 9), ((30.5, -5.5, 3.3), w * 1.0, 4), ((66.5, 31.4, 3.3), w * .9, 4)], 1., ((.15, .175, .21), .05, .06))
    c, al, idm, z, ps = mazinti(s, o, m); sn_ = np.isin(idm, (4, 5, 6)); pl_ = (idm == 3) & np.roll(sn_, 1, 0) & np.roll(sn_, -1, 0); idm[pl_] = 4; c[pl_] = np.roll(c, 1, 0)[pl_] * .8; stogo_raštas(c, idm, ps, cam); linijos(c, idm, cam, briaunos(cam), .55)
    x0, x1, z0, z1 = LANG; LL = [([(x0 + i * 2.5, 0, z0), (x0 + i * 2.5, 0, z1)], 1, (.14, .10, .09) if i % 2 == 0 else (.62, .50, .42)) for i in range(1, 8)] + [([(x0, 0, q), (x1, 0, q)], 1, (.14, .10, .09) if q == 8.1 else (.62, .50, .42)) for q in (6.6, 8.1, 9.5)]
    linijos(c, idm, cam, LL + langu_linijos()[20:], .92); kontūrai(c, al, idm, z, .45); varvekliai(c, idm, 4, (.45, .52, .60), kiek=.28, ilg=2); c = paletė(c, al, 64)
    f, sm, azl = fonas(PL); q = dn(PL); g, gm = sniegas(PL); y, x = np.mgrid[0:H, 0:W]; sm = cv2.dilate(sm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; fe = cv2.GaussianBlur((sm & (y < 215)).astype(np.float32), (0, 0), 5); fe = np.where(sm, 1, np.clip(fe * 2, 0, 1) * ((q.mean(2) > f.mean(2) - .035) & (q.mean(2) < f.mean(2) + .05) & (y > 60)))[..., None] * (y < 215)[..., None]; r = q * (1 - fe) + f * fe; ge = np.maximum(gm, np.clip(cv2.GaussianBlur(gm.astype(np.float32), (0, 0), 3) * 1.6, 0, 1) * (y > 226))[..., None]; ge = np.where(gm[..., None], np.clip(cv2.GaussianBlur(cv2.erode(gm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 2.5) * 1.8, 0, 1)[..., None] * 0 + 1, ge * .6 * (np.abs(q.mean(2) - g.mean(2)) < .06)[..., None]); r = r * (1 - ge) + g * ge
    kei = (fe[..., 0] > .02) | (ge[..., 0] > .02)
    # pusnelės prie sienų
    yb = np.array([H - 1 - np.argmax(al[::-1, i]) if al[:, i].any() else -1 for i in range(W)]); pn = nz(1, W, 9, 21)[0] * 2.2 + nz(1, W, 27, 22)[0] * 2 - .9
    for i in range(W):
        if yb[i] > 0: h = int(round(max(0, pn[i]))); al[yb[i] - h + 1:, i] = False; y1 = yb[i] - h + 1; r[y1:yb[i] + 1, i] = np.clip(g[yb[i], i] * 1.12, 0, 1); kei[y1:yb[i] + 1, i] = True
    # lango šviesa ir milžiniškas šešėlis ant sniego; silpnas švytėjimas aplink
    st, zm, Z = lango_sviesa(G); lg = vz & ~al; dv = np.linalg.norm(G - np.array([30.5, 0, 0]), axis=-1); k = np.clip(1.25 - dv / 34, .30, 1.); L_ = r.mean(2, keepdims=True); pt = (st & lg); r = np.where(pt[..., None], r * (1 - .5 * k[..., None]) + np.float32([.78, .66, .49]) * (.34 + .95 * L_) * k[..., None], r); r = np.where((zm & lg)[..., None], r * .72, r)
    E = np.zeros((H, W), np.float32); d = np.array([30.5, -2.5, 2.8]) - G; qd = np.linalg.norm(d, axis=-1); E += (np.clip(d[..., 2] / qd, 0, 1) / (1 + (qd / 4.5) ** 2)).astype(np.float32) * 1.5
    for a in (22, 27, 32, 38): d = np.array([a, 0, 7.9]) - G; qd = np.linalg.norm(d, axis=-1); E += (np.clip(d[..., 1] / qd, 0, 1) * np.clip(d[..., 2] / qd, 0, 1) / (1 + (qd / 10) ** 2)).astype(np.float32) * .55
    d = np.array([66., 31.4, 2.8]) - G; qd = np.linalg.norm(d, axis=-1); E += (np.clip(d[..., 2] / qd, 0, 1) / (1 + (qd / 4.5) ** 2)).astype(np.float32) * 1.1
    E = np.round(E * 16) / 16; e = lg & (E > .03) & (y > 190); r[e] = np.clip(r + E[..., None] * w * (.12 + L_ * .9), 0, 1)[e]; kei |= pt | (zm & lg) | e
    r = np.where(al[..., None], c, r); kei |= al; R = np.where(up2(kei.astype(np.uint8))[..., None] > 0, up2(r.astype(np.float32)), PL)
    # priekinis planas iš ankstesnio paveikslo: žibintai ir medis dešinėje
    F = zibintas2(1005, 574, 726, 18.5) | zibintas2(1178.5, 491, 628, 16) | zibintas2(1302, 441, 560, 14.5); d = PL.mean(2); M = pol((1196, 520), (1250, 470), (1300, 425), (1376, 425), (1376, 768), (1290, 768), (1210, 700)); t = ((d < .155) & (M > 0)).astype(np.uint8); n, l, s_, _ = cv2.connectedComponentsWithStats(t, connectivity=8)
    for i in range(1, n):
        if s_[i][4] > 60: F[l == i] = 1
    R = np.where(F[..., None] > 0, PL, R); B = np.zeros((H2, W2), np.float32)
    for a, b, rr, am in ((986, 607, 15, .34), (1023, 607, 15, .34), (1162, 520, 12, .30), (1195, 520, 12, .30), (1287, 465, 11, .28), (1317, 465, 11, .28)): B += np.exp(-np.hypot(xx - a, yy - b) / rr) * am
    B += np.exp(-np.hypot(xx - 992, (yy - 622) * 1.2) / 24) * .20 * (up2(al.astype(np.uint8)) == 0)
    B *= np.maximum(up2(al.astype(np.uint8)), cv2.GaussianBlur(up2((ge[..., 0] > .5).astype(np.uint8)).astype(np.float32), (0, 0), 1.5)) * (F == 0); R = R + (np.round(B * 50) / 50)[..., None] * w * (1 - R * .7); r2 = np.random.default_rng(12); R = np.clip(R, 0, 1)
    for _ in range(26):   # snaigės ir virš naujo pastato
        a, b = r2.integers(600, 1340) // 2 * 2, r2.integers(170, 600) // 2 * 2; R[b:b + 2, a:a + 2] = R[b:b + 2, a:a + 2] * .4 + np.float32([.66, .70, .76]) * .6
    return R
if __name__ == '__main__':
    R = piesk(); o = (R * 255).round().astype(np.uint8)[..., ::-1]; cv2.imwrite('/tmp/hale/tt.png', o); cv2.imwrite(R0 + 'tools/dev/skaidres/hale3.png', o)
    if 'rasyk' in sys.argv:
        from PIL import Image
        r = cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_LANCZOS4); Image.fromarray(r[..., ::-1]).save(R0 + 'zaidimas/img/s/t_hale.webp', quality=84, method=6)
