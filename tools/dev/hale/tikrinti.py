# Modelio patikra: kamera parenkama pagal nuotrauką, vielinis modelis uždedamas ant jos
import numpy as np, cv2, sys
from scipy.optimize import least_squares
from modelis import *
def fit(P, q, x0, cx, cy):
    P, q = np.float64(P), np.float64(q)
    mk = lambda v: Cam(v[:3], v[3], v[4], v[5] * 1000, cx, cy, v[6]); fn = lambda v: (mk(v).pr(P) - q).ravel()
    r = least_squares(fn, x0, loss='soft_l1', f_scale=6, x_scale=[10, 10, 1, 5, 5, .5, 2], max_nfev=4000); e = fn(r.x).reshape(-1, 2); print('cam', np.round(r.x, 2), 'paklaida px', np.round(np.hypot(*e.T), 1)); return mk(r.x)
def viela(im, c, S=1):
    def ln(P, col, w=1): cv2.polylines(im, [np.round(c.pr(P)).astype(np.int32)], False, col, w, cv2.LINE_AA)
    rc = lambda r, y=0: [(r[0], y, r[2]), (r[1], y, r[2]), (r[1], y, r[3]), (r[0], y, r[3]), (r[0], y, r[2])]
    ln([(0, 0, 0), (A, 0, 0), (A, 0, PZ), (0, 0, PZ), (0, 0, 0)], (0, 0, 255), 2); ln([(x, 0, z) for x, z in ark], (0, 0, 255), 2)
    for z in LV: ln([(0, 0, z), (A, 0, z)], (0, 160, 255))
    for x in VX: ln([(x, 0, 0), (x, 0, ARK(x - C) if abs(x - C) < 18 else PZ)], (0, 160, 255))
    for r in G_DID + G_SIAUR + G_AUKST + G_DURYS + G_VENT + [LANG]: ln(rc(r), (0, 200, 0), 2)
    x0, x1, z, g = G_STOG; ln([(x0, 0, z), (x0, -g, z), (x1, -g, z), (x1, 0, z)], (255, 0, 0), 2)
    sr = lambda r: [(0, r[0], r[2]), (0, r[1], r[2]), (0, r[1], r[3]), (0, r[0], r[3]), (0, r[0], r[2])]
    ln([(0, 0, 0), (0, L, 0), (0, L, EZ), (0, 0, EZ)], (255, 0, 255), 2)
    for r in S_AUKST + S_KRYZ + S_HOR + S_DID: ln(sr(r), (255, 120, 0), 1)
    y0, y1, z, g = S_STOG; ln([(0, y0, z), (-g, y0, z), (-g, y1, z), (0, y1, z)], (255, 0, 0), 2)
    x0, x1, y0, y1, a, b, k = LANT; xm = (x0 + x1) / 2
    ln([(x0, y0, a), (x1, y0, a), (x1, y0, b), (xm, y0, k), (x0, y0, b), (x0, y0, a)], (0, 120, 0), 2); ln([(x0, y0, b), (x0, y1, b), (xm, y1, k), (xm, y0, k)], (0, 120, 0), 2)
if __name__ == '__main__':
    a = cv2.imread('/tmp/hale/f1a.png'); W, H = 1800, 1000
    # nuotraukos f1a taškai (iškarpa 380..1100, 1040..1440, ×2.5); vaizdo centras – visos nuotraukos centras
    cx, cy = (585 - 380) * 2.5, (1266 - 1040) * 2.5
    T = [((0, 0, PZ), (62, 62)), ((20.5, 0, 5.2), (1155, 628)), ((20.5, 0, 8.1), (1146, 463)), ((20.5, 0, 10.7), (1138, 306)), ((40.5, 0, 5.2), (1540, 688)), ((40.5, 0, 8.1), (1530, 575)), ((40.5, 0, 10.7), (1520, 462)),
         ((15.5, 0, 2.6), (1000, 795)), ((15.5, 0, 5.2), (995, 604)), ((15.5, 0, 8.1), (988, 412)), ((10.5, 0, 8.1), (790, 355)), ((25.5, 0, 5.2), (1276, 645)), ((30.5, 0, 5.2), (1384, 662)), ((35.5, 0, 5.2), (1472, 677)), ((0, 0, 8.1), (65, 172)), ((A, 0, PZ), (1750, 606)), ((A, 0, 1.0), (1785, 850))]
    c = fit([t[0] for t in T], [t[1] for t in T], [-8, -25, 2, 40, 5, 2.2, 0], cx, cy); b = a.copy(); viela(b, c); cv2.imwrite('/tmp/hale/pat1.png', b)
    # stoglangis: artimasis kampas ties 775,180, tolimasis kampas 925,218, kairė pusė iki 710,205; portalo stogelis
    f = lambda v: np.r_[(c.pr([(C - v[0], v[1], v[2])])[0] - (775, 181)), (c.pr([(C + v[0], v[1], v[2])])[0] - (926, 220)) * .7, (c.pr([(C - v[0], v[1] + v[3], v[2])])[0] - (712, 206))]
    r = least_squares(f, [5, 20, 17, 20], bounds=([1, 3, 14, 2], [15, 55, 25, 50])); print('stoglangis', np.round(r.x, 2), np.round(r.fun, 1))
    for g in (1.8, 2.4, 3): print('portalas', g, np.round(c.pr([(24.7, 0, 3.75), (24.7, -g, 3.75), (36.3, -g, 3.75), (38.5, -g, 3.75)])).tolist())
