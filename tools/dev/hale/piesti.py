"""Halės piešėjas: modelis (modelis.py) → pikselinis pastatas 688×384 tinklelyje su apšvietimu, tinku, sniegu ir langais.
pastatas(cam, sviesa) grąžina (rgb, alpha, id, pasaulio taškai). Šonas – X=61 (dešinėje)."""
import numpy as np, cv2, cairocffi as cairo
from modelis import *
W, H, SS, PM = 688, 384, 4, 30
SILUETAS = None    # žmogaus šešėlis didžiajame lange (nustato titulinis.py)
rng0 = np.random.default_rng(7)
def nz(h, w, cell, seed, asp=1.):   # minkštas triukšmas 0..1, cell – dėmės dydis px
    r = np.random.default_rng(seed); g = r.random((int(h / cell / asp) + 3, int(w / cell) + 3)).astype(np.float32); n = cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); return np.clip(n, 0, 1)
class Dr:   # cairo drobė metrais, z aukštyn
    def __init__(s, w, h, bg):
        s.w, s.h = w, h; s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w * PM), int(h * PM)); s.c = cairo.Context(s.sf); s.c.scale(PM, -PM); s.c.translate(0, -h)
        if bg: s.r(0, w, 0, h, bg)
    def r(s, x0, x1, z0, z1, c, a=1.): s.c.set_source_rgba(*c, a); s.c.rectangle(x0, z0, x1 - x0, z1 - z0); s.c.fill()
    def poly(s, P, c, a=1.):
        s.c.set_source_rgba(*c, a); s.c.move_to(*P[0]); [s.c.line_to(*p) for p in P[1:]]; s.c.close_path(); s.c.fill()
    def arr(s): a = np.ndarray((s.sf.get_height(), s.sf.get_width(), 4), np.uint8, s.sf.get_data()).astype(np.float32) / 255; return a[..., 2::-1].copy(), a[..., 3].copy()
def tinkas(w, h, seed, base=(.83, .80, .73)):
    hh, ww = int(h * PM), int(w * PM); b = np.float32(base)[None, None]; n = nz(hh, ww, 45, seed) * .5 + nz(hh, ww, 16, seed + 1) * .3 + nz(hh, ww, 130, seed + 2) * .5
    a = b * (1 + (n[..., None] - .65) * .22); st = np.clip(nz(hh, ww, 22, seed + 3, 14) * 1.3 - .72, 0, 1)[..., None]; a *= 1 - st * np.float32([.30, .34, .42])          # nubėgimai
    p = np.clip((nz(hh, ww, 85, seed + 4) - .66) * 4, 0, 1)[..., None]; a = a * (1 - p * .5) + np.float32([.78, .71, .52]) * p * .5; return a                                   # gelsvos dėmės
class Lang:  # langas: rėmas, stiklai; naktį – kiek šviečia
    def __init__(s, r, cols, rows, lit=0., tone=1.): s.r, s.cols, s.rows, s.lit, s.tone = r, cols, rows, lit, tone
def ilanguoti(d, e, w, naktis, rg):   # d – spalvos drobė, e – švytėjimo drobė
    x0, x1, z0, z1 = w.r; d.r(x0 - .09, x1 + .09, z0 - .09, z1 + .09, (.33, .20, .16)); d.r(x0 - .15, x1 + .15, z0 - .2, z0 - .06, (.55, .52, .48))
    cw, rh = (x1 - x0) / w.cols, (z1 - z0) / w.rows
    for i in range(w.cols):
        for j in range(w.rows):
            a, b, c, f = x0 + i * cw + .04, x0 + (i + 1) * cw - .04, z0 + j * rh + .04, z0 + (j + 1) * rh - .04; q = rg.random(); d.r(a, b, c, f, (.17 + .06 * q, .20 + .07 * q, .24 + .09 * q))
            if naktis and w.lit > 0: v = w.lit * rg.choice([.70, .86, .93, 1, 1]); e.r(a, b, c, f, (min(1, .98 * v), .80 * v, .50 * v))
def galas(naktis, rg):
    w, h = A, 15.2; d = Dr(w, h, None); T = tinkas(w, h, 11); e = Dr(w, h, (0, 0, 0)); m = Dr(w, h, None)
    prof = [(0, 0), (A, 0), (A, 9.05), (A - 5.7, 9.05), (A - 5.7, PZ2)] + [p for p in ark[::-1]] + [(5.7, PZ2), (5.7, 9.05), (0, 9.05)]; m.poly(prof, (1, 1, 1)); al = m.arr()[1]
    # gelsva dėmė virš didžiojo lango (kaip nuotraukoje), nubėgimai po langais
    d.r(0, w, 0, .45, (.20, .19, .20)); ls = [Lang(LANG, 16, 6, .98)] + [Lang(r, 2, 2, .0) for r in G_DID] + [Lang(r, 1, 2, 0) for r in G_SIAUR] + [Lang(r, 2, 1, .0) for r in G_AUKST]
    ls[2].lit = .62; ls[4].lit = .55; ls[8].lit = .6; ls[9].lit = .5
    for l in ls: ilanguoti(d, e, l, naktis, rg)
    for x0, x1, z0, z1 in G_VENT:
        n = 4; g = (x1 - x0) / n
        for i in range(n): d.r(x0 + i * g + .08, x0 + (i + 1) * g - .08, z0, z1, (.30, .17, .14))
    for x0, x1, z0, z1 in G_DURYS:
        d.r(x0, x1, 0, z1, (.12, .11, .12)); [d.r(x0 + .15 + i * 1.25, x0 + 1.25 + i * 1.25, 2.6, 3.25, (.24, .27, .30)) for i in range(2)]; [d.r(x0 + .22 + i * 1.25, x0 + 1.16 + i * 1.25, .9, 2.35, (.17, .18, .20)) for i in range(2)]
        if naktis: [e.r(x0 + .15 + i * 1.25, x0 + 1.25 + i * 1.25, 2.6, 3.25, (.75, .56, .32)) for i in range(2)]
    if naktis:
        x0, x1, z0, z1 = LANG; e.poly([(x0, z0), (x0, 7.3), (x0 + 3.2, 6.6), (x0 + 6.4, z0)], (.34, .23, .13), .55); e.poly([(x1, z0), (x1, 7.3), (x1 - 3.2, 6.6), (x1 - 6.4, z0)], (.34, .23, .13), .55)
        for q in (0, .55): e.poly([(x0 + i * (x1 - x0) / 20, 10.35 - q - .0163 * (x0 + i * (x1 - x0) / 20 - C) ** 2 * 1.3) for i in range(21)] + [(x0 + i * (x1 - x0) / 20, 10.2 - q - .0163 * (x0 + i * (x1 - x0) / 20 - C) ** 2 * 1.3) for i in range(20, -1, -1)], (.40, .28, .16), .7)
        for D_ in (e, d):
            D_.c.save(); D_.c.rectangle(x0, z0, x1 - x0, z1 - z0); D_.c.clip(); [D_.poly(P, (.055, .04, .035)) for P in SILUETAS or ()]; D_.c.restore()
    c, a = d.arr(); a = a[..., None]; c = T * (1 - a) + c; hh, ww = c.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); X, Z = xx / PM, h - yy / PM
    g = np.exp(-((X - 27) / 7) ** 2 - ((Z - 11.6) / .9) ** 2) * (nz(hh, ww, 30, 5) > .45) * (1 - a[..., 0]); c = c * (1 - .45 * g[..., None]) + np.float32([.72, .64, .42]) * .45 * g[..., None]
    c *= (1 - .30 * np.exp(-np.clip(Z - .45, 0, 9) / .7)[..., None] * (1 - a))                                                                    # purvas prie žemės
    sh = np.clip(1 - np.abs(Z - 8.35) / .45, 0, 1) * ((X < 20.3) | (X > A - 20.3)); c *= 1 - .32 * sh[..., None]                                   # šešėlis po parapetu
    return c, al, e.arr()[0]
def sonas(naktis, rg):
    w, h = L, EZ; d = Dr(w, h, None); T = tinkas(w, h, 31); e = Dr(w, h, (0, 0, 0)); d.r(0, w, 0, .45, (.20, .19, .20))
    ls = [Lang(r, 2, 1, 0) for r in S_AUKST] + [Lang(r, 1, 2, 0) for r in S_KRYZ] + [Lang(r, 2, 1, 0) for r in S_HOR]
    for i, v in ((0, .85), (2, .8), (3, .5), (9, .75), (5, .6)): ls[i].lit = v
    for l in ls: ilanguoti(d, e, l, naktis, rg)
    for y0, y1, z0, z1 in S_DID: d.r(y0, y1, z0, z1, (.30, .17, .14)); [d.r(y0 + .1 + i * .55, y0 + .18 + i * .55, z0, z1, (.20, .11, .09)) for i in range(5)]
    for y0, y1, z0, z1 in S_VENT[:1]: d.r(y0, y0 + 1.7, z0, z1, (.30, .17, .14)); d.r(y0 + 2, y0 + 2.5, z0, z1, (.30, .17, .14))
    c, a = d.arr(); a = a[..., None]; c = T * (1 - a) + c; hh, ww = c.shape[:2]; Z = (h - np.arange(hh, dtype=np.float32) / PM)[:, None, None]
    c *= 1 - .30 * np.exp(-np.clip(Z - .45, 0, 9) / .7) * (1 - a); c *= 1 - .42 * np.clip((Z - 7.4) / 1.0, 0, 1); return c, np.ones(c.shape[:2], np.float32), e.arr()[0]
def portalas(naktis, w, rg):          # priekis: 5 tamsūs apvalūs stulpai, 4 dvivėrės durys su viršlangiais
    h = 3.75; d = Dr(w, h, (.13, .12, .125)); e = Dr(w, h, (0, 0, 0)); n = 4; pw = .95; g = (w - pw) / n
    for i in range(n):
        x = i * g + pw
        for k in range(2):
            q = (g - pw) / 2; a = x + k * q + .10; b = a + q - .2; d.r(a, b, 2.75, 3.45, (.25, .27, .30)); d.r(a, b, .15, 2.6, (.15, .14, .15)); [d.r(a + .14, b - .14, .75 + j * .6, 1.2 + j * .6, (.21, .23, .25)) for j in range(3)]
            if naktis: e.r(a, b, 2.75, 3.45, (.95, .74, .44)); [e.r(a + .14, b - .14, .75 + j * .6, 1.2 + j * .6, (.62, .46, .26)) for j in range(3)]
    for i in range(n + 1):
        x = i * g
        for j in range(12): t = (j + .5) / 12; v = .19 + .13 * np.sin(np.pi * t) ** 1.5 - .04 * t; d.r(x + pw * j / 12, x + pw * (j + 1) / 12 + .01, 0, h, (v * 1.03, v, v * .99)); e.r(x + pw * j / 12, x + pw * (j + 1) / 12 + .01, 0, h, (0, 0, 0))
    c, a = d.arr(); return c, a, e.arr()[0]
def vienspalve(w, h, c, seed=3, k=.12): hh, ww = max(4, int(w * PM / 2)), max(4, int(h * PM / 2)); n = nz(hh, ww, 14, seed); return (np.float32(c)[None, None] * (1 + (n[..., None] - .5) * k)).transpose(1, 0, 2)
class Sc:
    def __init__(s, cam, ss=SS):
        s.ss = ss; s.cam = Cam.__new__(Cam); s.cam.__dict__.update(cam.__dict__); s.cam.f *= ss; s.cam.cx *= ss; s.cam.cy *= ss; s.w, s.h = W * ss, H * ss
        s.zb = np.full((s.h, s.w), 1e9, np.float32); s.al = np.zeros((s.h, s.w, 3), np.float32); s.em = np.zeros_like(s.al); s.nr = np.zeros_like(s.al); s.ps = np.zeros_like(s.al); s.id = np.zeros((s.h, s.w), np.uint8); s.sn = np.zeros((s.h, s.w), np.float32)
    def face(s, P, U, V, tex, al=None, em=None, id=1, n=None, snow=0.):   # P – taškas, U,V – kraštinių vektoriai (pilnas ilgis); tex – (h,w,3), v auga žemyn
        P, U, V = map(np.float64, (P, U, V)); c = s.cam; n_ = np.cross(U, V); n_ /= np.linalg.norm(n_); 
        if (c.pos - P) @ n_ < 0: n_ = -n_
        q = np.array([P, P + U, P + U + V, P + V]); 
        if ((q - c.pos) @ c.fw).min() < .5: return
        p = c.pr(q); x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 2; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(s.w, x1), min(s.h, y1)
        if x1 <= x0 or y1 <= y0: return
        xx, yy = np.meshgrid(np.arange(x0, x1, dtype=np.float32) + .5, np.arange(y0, y1, dtype=np.float32) + .5)
        D = c.fw[None, None] + ((xx - c.cx) / c.f)[..., None] * c.rt + (-(yy - c.cy) / c.f)[..., None] * c.up; dn = D @ n_; t = ((P - c.pos) @ n_) / np.where(np.abs(dn) < 1e-9, 1e-9, dn); Q = c.pos + D * t[..., None]; R = Q - P
        G = np.linalg.inv(np.array([[U @ U, U @ V], [U @ V, V @ V]])); a, b = R @ U, R @ V; u = (G[0, 0] * a + G[0, 1] * b).astype(np.float32); v = (G[1, 0] * a + G[1, 1] * b).astype(np.float32)
        ok = (t > .1) & (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1) & (t < s.zb[y0:y1, x0:x1] - 1e-4); th, tw = tex.shape[:2]; mx, my = u * tw - .5, (1 - v) * th - .5
        sc = max(1, int(np.linalg.norm(U) * 0 + tw / max(1., np.hypot(*(p[1] - p[0])))))
        S = lambda i, f=cv2.INTER_LINEAR: cv2.remap(cv2.blur(i, (sc, sc)) if sc > 1 else i, mx, my, f, borderMode=cv2.BORDER_REPLICATE)
        if al is not None: ok &= S(al) > .5
        R_ = (slice(y0, y1), slice(x0, x1)); T = S(tex); s.al[R_][ok] = T[ok]; s.em[R_][ok] = S(em)[ok] if em is not None else 0; s.nr[R_][ok] = n if n is not None else n_; s.ps[R_][ok] = Q[ok]; s.zb[R_][ok] = t[ok]; s.id[R_][ok] = id; s.sn[R_][ok] = snow
    def box(s, a, b, c, id=1, top=None, k=.10, seed=3):    # stačiakampis gretasienis a..b; top – viršaus spalva (sniegas)
        a, b = np.float64(a), np.float64(b); d = b - a; E = np.eye(3) * d; vp = s.cam.pos
        for ax in range(3):
            i, j = [q for q in range(3) if q != ax]
            for sd in (0, 1):
                if (vp[ax] > b[ax]) if sd else (vp[ax] < a[ax]):
                    P = a + E[ax] * sd; col = top if (ax == 2 and sd and top is not None) else c; s.face(P, E[i], E[j], vienspalve(max(.3, d[i]), max(.3, d[j]), col, seed, k), id=id, snow=1. if (ax == 2 and sd and top is not None) else 0.)
SNG = (.90, .93, .98)
def snieg_tex(w, h, seed, dirt=0.):
    pm = 12; hh, ww = max(8, int(h * pm)), max(8, int(w * pm)); n = nz(hh, ww, 60, seed) * .5 + nz(hh, ww, 22, seed + 1) * .35 + nz(hh, ww, 9, seed + 2) * .15; b = np.float32(SNG)[None, None] * (.90 + .16 * n[..., None])
    if dirt: m = (nz(hh, ww, 26, seed + 5) * .6 + nz(hh, ww, 9, seed + 6) * .4 < dirt)[..., None]; b = np.where(m, np.float32([.20, .20, .21]), b)
    return b
def statyk(cam, naktis=True, tirpsta=0., ss=SS):
    s = Sc(cam, ss); rg = np.random.default_rng(5); G, Ga, Ge = galas(naktis, rg); S, Sa, Se = sonas(naktis, rg); o = (0, 0, 0)
    s.face((0, 0, 0), (A, 0, 0), (0, 0, 15.2), G, Ga, Ge, 1); s.face((A, 0, 0), (0, L, 0), (0, 0, EZ), S, Sa, Se, 2)
    par = (.80, .77, .70)
    for x0, x1 in ((-.15, 20.3), (A - 20.3, A + .15)): s.box((x0, -.38, 8.72), (x1, .25, 9.05), par, 3); s.box((x0, -.40, 9.05), (x1, .30, 9.05 + .24 * (1 - tirpsta * .5)), SNG, 4, SNG)
    for x0, x1 in ((5.7, 13.2), (A - 13.2, A - 5.7)): s.box((x0, .02, 9.0), (x1, .32, 9.7), par, 3); s.box((x0 - .05, -.02, 9.7), (x1 - .4 if x0 < C else x1, .4, 9.7 + .2 * (1 - tirpsta * .5)), SNG, 4, SNG)
    # plokšti šoniniai stogai, skliautas
    ds = .33 * tirpsta
    s.face((A + .55, .3, EZ + .12), (0, L - .3, 0), (-(14.6 + .55), 0, 1.15), snieg_tex(L, 15, 41, ds), id=5, snow=1); s.face((-.55, .3, EZ + .12), (0, L - .3, 0), (14.6 + .55, 0, 1.15), snieg_tex(L, 15, 43, ds), id=5, snow=1)
    ST = snieg_tex(L, 40, 47, ds * 1.35); per = [0]
    for i in range(len(ark) - 1): per.append(per[-1] + np.hypot(ark[i + 1][0] - ark[i][0], ark[i + 1][1] - ark[i][1]))
    for i in range(len(ark) - 1):
        (xa, za), (xb, zb_) = ark[i], ark[i + 1]; a, b = int(per[i] / per[-1] * ST.shape[0]), int(per[i + 1] / per[-1] * ST.shape[0])
        for k in range(4):   # švelnus skliautas: 4 siauros juostos kiekvienoje dalyje, normalės glotnios
            t0, t1 = k / 4, (k + 1) / 4; f = lambda t: (xa + (xb - xa) * t, za + (zb_ - za) * t + .12); (x0, z0), (x1, z1) = f(t0), f(t1); xm = (x0 + x1) / 2 - C; n = np.array([.0326 * xm * 1., 0, 1.]); n /= np.linalg.norm(n)
            s.face((x0, .25, z0), (0, L - .25, 0), (x1 - x0, 0, z1 - z0), ST[a + (b - a) * k // 4:a + (b - a) * (k + 1) // 4][::-1], id=6, n=n, snow=1)
        # arkos krašto skarda ir sniegas ant jos
        s.face((xa, -.12, za - .05), (xb - xa, 0, zb_ - za), (0, 0, .26), vienspalve(5, .3, (.42, .43, .45)), id=3); s.face((xa, -.16, za + .16), (xb - xa, 0, zb_ - za), (0, 0, .30 * (1 - .5 * tirpsta)), vienspalve(5, .3, SNG), id=4, n=(0, -.5, .85), snow=1)
    # žalias skardinis stoglangis
    x0, x1, y0, y1, a, b, k = LANT; zl = lambda w, h: (np.float32([.23, .40, .33])[None, None] * (1 - .28 * ((np.arange(int(w * PM)) % 12) < 4)[None, :, None])).repeat(int(h * PM), 0).astype(np.float32)
    s.face((x0, y0, a - 2), (x1 - x0, 0, 0), (0, 0, b - a + 2), zl(x1 - x0, b - a + 2), id=7); s.face((x1, y0, a - 2), (0, y1 - y0, 0), (0, 0, b - a + 2), zl(y1 - y0, b - a + 2), id=7)
    xm = (x0 + x1) / 2; tri = Dr(x1 - x0, k - b, None); tri.poly([(0, 0), (x1 - x0, 0), ((x1 - x0) / 2, k - b)], (.21, .37, .30)); tc, ta = tri.arr(); s.face((x0, y0, b), (x1 - x0, 0, 0), (0, 0, k - b), tc, ta, id=7)
    s.face((x1 + .35, y0 - .35, b), (0, y1 - y0 + .7, 0), (xm - x1 - .35, 0, k - b + .1), snieg_tex(37, 5, 51, ds), id=5, snow=1); s.face((x0 - .35, y0 - .35, b), (0, y1 - y0 + .7, 0), (xm - x0 + .35, 0, k - b + .1), snieg_tex(37, 5, 53, ds), id=5, snow=1)
    s.box((x1 - .1, y0 - .35, b - .05), (x1 + .4, y1 + .35, b + .32 * (1 - .5 * tirpsta)), SNG, 4, SNG)
    # šono karnizas, latakas, lietvamzdžiai
    s.box((A, 0, EZ - .28), (A + .55, L, EZ - .02), (.40, .40, .41), 3); s.box((A + .30, 0, EZ - .06), (A + .62, L, EZ + .16 + .10 * (1 - tirpsta)), SNG, 4, SNG)
    for y in S_LIET: s.box((A + .02, y - .11, .3), (A + .26, y + .11, EZ - .2), (.50, .52, .54), 8)
    # portalai su stogeliais: galinis ir šoninis
    gx0, gx1, gz, gg = G_STOG; pc, pa, pe = portalas(naktis, gx1 - gx0, rg); s.face((gx0, -gg, 0), (gx1 - gx0, 0, 0), (0, 0, gz), pc, pa, pe, 9); sd = (.27, .26, .25)
    s.face((gx1, -gg, 0), (0, gg, 0), (0, 0, gz), vienspalve(gg, gz, sd), id=9); s.face((gx0, -gg, 0), (0, gg, 0), (0, 0, gz), vienspalve(gg, gz, sd), id=9)
    s.box((gx0 - .55, -gg - .75, gz), (gx1 + .55, 0, gz + .22), (.55, .54, .52), 3); s.box((gx0 - .58, -gg - .78, gz + .22), (gx1 + .58, 0, gz + .22 + .26 * (1 - .5 * tirpsta)), SNG, 4, SNG)
    y0, y1, gz, gg = S_STOG; pc, pa, pe = portalas(naktis, y1 - y0, rg); s.face((A + gg, y0, 0), (0, y1 - y0, 0), (0, 0, gz), pc, pa, pe, 9); s.face((A, y0, 0), (gg, 0, 0), (0, 0, gz), vienspalve(gg, gz, sd), id=9)
    s.box((A, y0 - .5, gz), (A + gg + .7, y1 + .5, gz + .22), (.55, .54, .52), 3); s.box((A, y0 - .52, gz + .22), (A + gg + .74, y1 + .52, gz + .22 + .26 * (1 - .5 * tirpsta)), SNG, 4, SNG); return s
def briaunos(cam):      # plonos linijos, piešiamos jau pikselių tinklelyje: (taškai, id, daugiklis)
    o = []; ju = (.60, .45, .40); re = (.42, .30, .26); sr = lambda f, r: None
    for z in LV[:3]: o += [([(10.5 if z < 8 else 0, 0, z), (LANG[0], 0, z)], 1, ju), ([(LANG[1], 0, z), (A - 10.5 if z < 8 else A, 0, z)], 1, ju)]
    o += [([(LANG[0], 0, 2.6), (LANG[1], 0, 2.6)], 1, ju), ([(C - 15, 0, 10.7), (C + 15, 0, 10.7)], 1, ju)]
    for i, x in enumerate(VX):
        t = ARK(x - C) - .1 if abs(x - C) < 17.9 else 8.7
        if LANG[0] < x < LANG[1]: o += [([(x, 0, .4), (x, 0, LANG[2])], 1, ju), ([(x, 0, LANG[3]), (x, 0, t)], 1, ju)]
        else: o.append(([(x, 0, .4 if abs(x - C) < 16 else 8.1), (x, 0, t)], 1, ju))
    for x in (5.7, A - 5.7): o.append(([(x, 0, 8.1), (x, 0, 8.7)], 1, ju))
    for z in LV[:2]: o.append(([(A, 0, z), (A, L, z)], 2, ju))
    for y in S_VERT: o.append(([(A, y, .4), (A, y, EZ - .3)], 2, ju))
    return o
def langu_linijos():
    o = []; x0, x1, z0, z1 = LANG; st, pl = (.16, .11, .10), (.66, .55, .47)
    for i in range(1, 16): o.append(([(x0 + i * 1.25, 0, z0), (x0 + i * 1.25, 0, z1)], 1, st if i % 4 == 0 else pl))
    for j in range(1, 6): z = z0 + (z1 - z0) * j / 6; z = 8.1 if j == 3 else z; o.append(([(x0, 0, z), (x1, 0, z)], 1, st if j == 3 else pl))
    for r in G_DID: xm = (r[0] + r[1]) / 2; o += [([(xm, 0, r[2]), (xm, 0, r[3])], 1, st), ([(r[0], 0, 2.6), (r[1], 0, 2.6)], 1, st)]
    for r in G_AUKST: xm = (r[0] + r[1]) / 2; o.append(([(xm, 0, r[2]), (xm, 0, r[3])], 1, st))
    return o
