"""Mažoji halė atlaso lapuose D5 ir E5 (šalia stadiono, kaip situacijos plane) → po to: python3 tools/miestas.py vaizdai"""
import sys; from sviesa import *; import vaziuojant as V
R0 = '/home/claude/kauno-seseliai/'; I = R0 + 'tools/dev/atlasas/img/'
def sprite(px=68):
    d = 900.; p = np.radians(-23); f = px / A * d; cam = Cam((C, L / 2 + -d * np.cos(p), d * np.sin(-p)), 0, -23, f, 344, 192); s = statyk(cam, True, 0.)
    o, m = apsviesti(s, ((.52, .60, .72), (.30, .32, .38)), ((-.6, -.45, .65), (.13, .14, .16)), [((30.5, -6, 3.5), np.float32([1., .74, .42]) * .8, 5)], 1.); c, al, idm, z, _ = mazinti(s, o, m); linijos(c, idm, cam, briaunos(cam)[6:], .35); x0, x1, z0, z1 = LANG
    linijos(c, idm, cam, [([(x0 + i * 5, 0, z0), (x0 + i * 5, 0, z1)], 1, (.35, .27, .22)) for i in range(1, 4)] + [([(x0, 0, 8.1), (x1, 0, 8.1)], 1, (.35, .27, .22))], 1.); kontūrai(c, al, idm, z, .45)
    k = cv2.dilate(al.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0; c[k & ~al] = (.10, .12, .17); ys, xs = np.where(k); r = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); return c[r], k[r]
if __name__ == '__main__':
    c, k = sprite(); h, w = k.shape; print('sprite', w, h); T = []
    for q, cx in (('E5', 311), ('D5', 1881)):
        a = cv2.imread(I + f'atlas_{q}.jpg')[..., ::-1].astype(np.float32) / 255; m = np.zeros(a.shape[:2], np.uint8); X1 = min(cx + 37, 1920); m[172:232, cx - 37:X1] = 1; r = (slice(120, 290), slice(cx - 110, min(cx + 110, 1920))); p = a[r].copy(); mm = m[r]; l = p.mean(2)
        ok = (mm == 0) & (l > .50) & (np.abs(p[..., 0] - p[..., 2]) > .05) if q == 'E5' else (mm == 0) & (l < .24) & (np.indices(l.shape)[0] < 60); f = cv2.GaussianBlur(V.istempti(p, ok.astype(np.float32)), (0, 0), 3); f += (nz(*l.shape, 9, 4) - .5)[..., None] * .02; e = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), .8)[..., None]; e = np.where(mm[..., None] > 0, 1, e * ok[..., None]); p = p * (1 - e) + f * e
        y0, x0 = 229 - h - 120, 110 - w // 2; sh = np.zeros(l.shape, np.float32); sh[y0 + h - 9:y0 + h + 2, x0 - 5:x0 + w - 2] = 1; p *= 1 - cv2.GaussianBlur(sh, (0, 0), 2)[..., None] * .22; ww = min(w, p.shape[1] - x0); g = k[:, :ww]; p[y0:y0 + h, x0:x0 + ww][g] = c[:, :ww][g]; a[r] = p.clip(0, 1)
        o = (a * 255).round().astype(np.uint8); T.append(cv2.resize(o[110:290, cx - 125:cx - 125 + 160 + 60], (880, 720), interpolation=cv2.INTER_NEAREST) if cx < 1000 else cv2.resize(o[110:290, 1740:1920], (720, 720), interpolation=cv2.INTER_NEAREST))
        if 'rasyk' in sys.argv: cv2.imwrite(I + f'atlas_{q}.jpg', o[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite('/tmp/hale/atl2.png', np.hstack(T)[..., ::-1])
