"""Apšvietimas ir pikselių stilius: Sc (piesti.py) → 688×384 pikselinis pastatas (rgb 0..1, dengimas, atstumas)."""
from piesti import *
def apsviesti(s, amb, sun=None, lempos=(), em=1., rukas=None, pilk=1.):
    """amb: (dangaus spalva, žemės atšvaitas); sun: (kryptis, spalva); lempos: [(xyz, spalva, spindulys)]; rukas: (spalva, tankis/100 m, prie žemės)"""
    m = s.id > 0; n, P, a = s.nr[m], s.ps[m], s.al[m]; g = a.mean(1, keepdims=True); a = g + (a - g) * pilk; up = n[:, 2:3] * .5 + .5; E = np.float32(amb[0]) * (.35 + .65 * up) + np.float32(amb[1]) * (1 - up) * .55; E = E * (1 + .10 * np.clip(-n[:, 1:2], 0, 1))
    if sun is not None: d = np.float64(sun[0]); d /= np.linalg.norm(d); E = E + np.clip(n @ d, 0, 1)[:, None] * np.float32(sun[1])
    for p, c, r in lempos: v = np.float32(p) - P; q = np.linalg.norm(v, axis=1); E = E + (np.clip((v * n).sum(1) / q, 0, 1) / (1 + (q / r) ** 2))[:, None] * np.float32(c)
    c = a * E + s.em[m] * em
    if rukas is not None:
        q = np.linalg.norm(P - s.cam.pos, axis=1); f = 1 - np.exp(-rukas[1] * q / 100); f = f + (1 - f) * rukas[2] * np.exp(-np.clip(P[:, 2], 0, 99) / 2.2); f = f * (1 - .55 * np.clip(s.em[m].max(1), 0, 1)); c = c * (1 - f[:, None]) + np.float32(rukas[0]) * f[:, None]
    o = np.zeros_like(s.al); o[m] = c; return o, m.astype(np.float32)
def mazinti(s, o, m):   # į 688×384
    w = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA); c = cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA) / np.maximum(w, 1e-3)[..., None]; q = s.ss // 2; return np.clip(c, 0, 1), w > .5, s.id[q::s.ss, q::s.ss].copy(), s.zb[q::s.ss, q::s.ss].copy(), s.ps[q::s.ss, q::s.ss].copy()
def linijos(c, idm, cam, L, k=1.):
    for P, i, col in L:
        q = cam.pr(P); t = np.zeros((H, W), np.uint8); cv2.line(t, tuple(int(v) for v in np.floor(q[0])), tuple(int(v) for v in np.floor(q[1])), 1, 1, cv2.LINE_8); w = (t > 0) & (idm == i); c[w] *= 1 - (1 - np.float32(col)) * k
def kontūrai(c, al, idm, z, k=.55):   # tamsus vieno pikselio kontūras tarp dalių
    e = np.zeros((H, W), bool)
    for ax in (0, 1):
        j = np.roll(idm, -1, ax); zj = np.roll(z, -1, ax); d = (idm != j) & (idm > 0) & (j > 0) & ~(((idm == 4) & (j == 6)) | ((idm == 6) & (j == 4)) | ((idm == 5) & (j == 4)) | ((idm == 4) & (j == 5)) | ((idm == 6) & (j == 5)) | ((idm == 5) & (j == 6)))
        a = np.isin(idm, (4, 5, 6)); b = np.isin(j, (4, 5, 6)); near = z <= zj   # linija – ne ant sniego, o ant sienos po juo
        w1 = d & (~a) & (b | near); w2 = d & ~w1 & ~b; e |= w1; r = np.roll(w2, 1, ax); e |= r
    c[e & al] *= k; return e
def varvekliai(c, idm, seed, spalva, kur=(1, 2, 9), kiek=.32, ilg=3):   # varvekliai po snieguotais kraštais
    r = np.random.default_rng(seed)
    for x in range(W):
        for y in np.where((np.isin(idm[:-1, x], (3, 4))) & np.isin(idm[1:, x], kur))[0]:
            if r.random() < kiek:
                for q in range(r.integers(1, ilg + 1)): 
                    if y + 1 + q < H and idm[y + 1 + q, x] in kur: c[y + 1 + q, x] = c[y + 1 + q, x] * (.45 + .15 * q) + np.float32(spalva) * (.55 - .15 * q)
def paletė(c, m, n=44, seed=1, triuk=.007):   # spalvos sutraukiamos į nedidelę paletę – aiškios pikselių dėmės kaip kituose vaizduose
    r = np.random.default_rng(seed); v = (c[m] + r.normal(0, triuk, (m.sum(), 1))).clip(0, 1).astype(np.float32); lab = cv2.cvtColor(v[None], cv2.COLOR_RGB2Lab)[0]; cv2.setRNGSeed(3)
    _, l, k = cv2.kmeans(lab, n, None, (3, 25, .3), 2, cv2.KMEANS_PP_CENTERS); q = cv2.cvtColor(k[None], cv2.COLOR_Lab2RGB)[0]; o = c.copy(); o[m] = q[l[:, 0]] * .85 + v * .15; return o
def zeme(cam):   # kiekvieno pikselio žemės taškas (Z=0)
    xx, yy = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); D = cam.fw + ((xx - cam.cx) / cam.f)[..., None] * cam.rt - ((yy - cam.cy) / cam.f)[..., None] * cam.up; t = -cam.pos[2] / np.where(D[..., 2] < -1e-6, D[..., 2], -1e-6); return cam.pos + D * t[..., None], D[..., 2] < -1e-4
