#!/usr/bin/env python3
"""Įkomponuoja žmones į scenas: mastelis pagal gylį, priekiniai baldai uždengia žmogų, šviesa imama iš pačios scenos, šešėlis ant grindų.
Naudojimas:  python3 tools/zmones.py            – perpiešia viską (zaidimas/img/z/*.png ir zaidimas/zmones.js)
             python3 tools/zmones.py /tmp/x     – dar ir peržiūros vaizdai į nurodytą aplanką (su taškais, kuriuos galima spausti)
Koordinatės – scenos pikseliai (344×192): x – vidurys, y – pėdos, h – ūgis."""
import json, os, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Z = ROOT + '/zaidimas/'
PX = os.path.dirname(os.path.abspath(__file__)) + '/pikseliai/'  # pikseliniai originalai; po šio įrankio: python3 tools/raiska.py z
W, H = 688, 384; Q = 2  # scenos 688×384; koordinatės lentelėse – senais 344×192 taškais, padauginamos iš Q
# kas stovi priekyje žmogaus (daugiakampiai)
OCC = {
 'c0_breakroom': [[(147,123),(163,120),(163,114),(173,114),(174,118),(180,118),(180,112),(196,112),(197,116),(204,116),(204,110),(213,110),(214,117),(222,117),(222,119),(240,119),(240,173),(235,173),(235,150),(228,150),(226,173),(223,173),(222,151),(207,151),(207,168),(204,168),(203,145),(191,145),(191,175),(187,175),(187,136),(155,130),(155,166),(152,166),(152,129),(147,127)]],
 'c0_desk': [[(130,123),(222,125),(222,76),(290,76),(292,130),(320,134),(320,192),(60,192),(66,130)]],
 'c1_stage': [[(80,126),(88,117),(103,115),(103,109),(125,109),(126,114),(147,113),(133,96),(137,78),(153,78),(152,92),(172,95),(174,101),(166,112),(176,115),(177,127),(168,131),(168,153),(162,153),(160,133),(140,139),(137,168),(130,168),(128,141),(119,141),(118,160),(110,160),(109,140),(82,133)]],
 'c1_room2': [[(150,129),(190,129),(190,133),(184,137),(183,192),(90,192),(90,130)]],
 'c1_room3': [[(80,124),(116,122),(121,160),(140,166),(140,192),(60,192),(62,108),(107,102),(107,122)]],
 'c1_sanciai': [[(84,158),(128,118),(130,97),(149,97),(149,115),(178,110),(178,120),(160,162),(156,192),(82,192)], [(181,130),(198,130),(197,136),(199,170),(194,170),(192,140),(187,140),(185,168),(181,168)]],
 'c1_admin': 'c1_admin_fg', 'c1_lobby': 'c1_lobby_fg',
 'c2_skydas': [[(195,138),(258,140),(258,143),(195,141)], [(67,148),(68,112),(74,105),(150,107),(166,123),(178,136),(178,152),(150,163),(70,152)]],
 'c2_lake': [[(199,192),(197,130),(204,101),(226,100),(236,115),(258,99),(344,97),(344,192)]],
 'c2_flat': [[(192,132),(230,132),(330,150),(330,192),(197,192),(196,142)]],
 'c2_office': [[(20,117),(52,116),(54,107),(62,103),(82,103),(83,122),(88,121),(88,106),(94,101),(102,106),(101,120),(103,121),(108,106),(103,101),(105,99),(111,106),(106,123),(118,125),(118,172),(20,172)]],
 'c2_archive': [[(153,121),(172,117),(183,109),(200,107),(222,104),(226,113),(236,100),(228,88),(238,84),(253,96),(249,113),(262,119),(262,170),(153,170)], [(190,146),(344,146),(344,192),(190,192)]],
 'c2_ratas': [[(0,98),(20,92),(24,86),(42,86),(44,91),(58,93),(66,107),(92,111),(100,119),(100,140),(55,150),(0,140)], [(149,122),(163,117),(164,104),(178,102),(181,95),(184,103),(192,104),(193,113),(199,112),(199,95),(207,95),(207,113),(225,114),(248,115),(248,175),(149,175)]],
 'c2_hq': [[(177,131),(192,127),(192,111),(206,111),(207,107),(232,106),(251,105),(252,121),(278,124),(280,172),(177,168)]],
 'c4_hq': [[(177,131),(192,127),(192,111),(206,111),(207,107),(232,106),(249,106),(250,121),(278,124),(280,172),(177,168)], [(309,122),(313,103),(344,103),(344,192),(300,192),(309,150)]],
 'c3_dealer': [[(50,142),(60,118),(138,114),(152,130),(187,139),(192,153),(170,166),(140,172),(52,152)]],
 'c3_garden': [[(181,95),(216,95),(216,142),(181,142)]],
 'c3_kitchen': [[(140,140),(168,131),(184,127),(190,123),(206,123),(212,126),(226,124),(226,117),(229,110),(228,98),(232,83),(236,83),(240,98),(239,110),(242,118),(242,123),(249,125),(249,119),(259,119),(260,125),(285,126),(308,127),(314,160),(314,192),(140,192)]],
 'c3_devoffice': [[(8,144),(40,128),(56,126),(78,124),(100,120),(125,118),(140,124),(158,133),(180,136),(194,151),(220,158),(220,192),(8,192)], [(211,130),(238,122),(256,116),(260,105),(272,106),(288,118),(300,120),(302,108),(290,102),(286,93),(296,92),(309,100),(306,120),(318,118),(336,116),(336,192),(211,192)]],
 'c3_plovykla': [[(148,101),(171,101),(171,141),(148,141)]],
 'c4_home': [[(114,121),(122,115),(200,117),(206,122),(222,124),(222,136),(270,136),(270,190),(184,190),(184,158),(150,156),(120,146)]],
 'c4_lobby': [[(0,155),(183,155),(190,192),(0,192)], [(148,128),(172,128),(172,163),(148,163)]],
 'c4_notary': [[(98,132),(112,123),(114,115),(118,123),(131,123),(132,114),(137,114),(139,122),(147,117),(146,97),(166,97),(166,117),(182,119),(181,130),(173,137),(172,186),(100,186)]],
 'c4_flat': [[(145,155),(152,142),(161,133),(163,127),(174,124),(192,126),(201,134),(201,142),(214,138),(226,143),(238,143),(248,157),(240,163),(240,181),(145,181)]],
 'c4_restoranas': [[(266,126),(282,122),(284,111),(297,109),(316,111),(317,121),(325,121),(326,108),(331,107),(336,118),(344,110),(344,192),(275,192),(280,140)], [(98,112),(126,115),(125,139),(98,139)]],
}
OCC['c3_hq'] = OCC['c2_hq']
# (byla_vieta, žmogus, taisyklės nr.) -> (x, y, h)  · apversti: 5-as narys
P = {
 ('c0_poilsis','petras',0): (207,150,87), ('c0_poilsis','zita',0): (280,146,80,1), ('c0_postas','petras',1): (200,166,114),
 ('c1_stage','elena',0): (185,149,62), ('c1_stage','paulius',3): (92,151,65), ('c1_room2','elena',1): (203,164,102),
 ('c1_yard','paulius',1): (172,146,80,1), ('c1_yard','rasa',0): (256,156,80), ('c1_room3','paulius',2): (131,150,88),
 ('c1_admin','rasa',1): (213,181,100), ('c1_lobby','minde',0): (269,161,54), ('c1_lobby','tomas',0): (211,164,54), ('c1_lobby','tomas',2): (74,157,51),
 ('c1_sanciai','sharas',0): (240,161,95), ('c1_sanciai','erna',0): (107,164,95), ('c1_sanciai','benas',0): (184,170,88),
 ('c1_hq','norkus',0): (243,145,68), ('c1_hq','stase',0): (166,149,60),
 ('c2_linkuvos','lukas',0): (162,172,95), ('c2_linkuvos','ieva',0): (236,169,89), ('c2_linkuvos','agne',0): (188,163,87),
 ('c2_skydas','lukas',1): (62,157,44), ('c2_skydas','mantas',0): (222,151,41),
 ('c2_marios','lukas',2): (163,140,55), ('c2_marios','jankauskas',0): (56,163,78), ('c2_marios','karina',0): (191,161,78),
 ('c2_butas','ieva',2): (181,177,110), ('c2_savivaldybe','jankauskas',2): (150,154,78), ('c2_archyvas','danute',0): (184,142,74),
 ('c2_ratas','adriana',0): (133,150,72), ('c4_pastatas','adriana',0): (294,146,68), ('c4_pastatas','benas',0): (312,148,77),
 ('c2_ratas','algis',0): (88,139,64), ('c2_ratas','danguole',0): (221,158,92),
 ('c2_hq','stase',0): (182,143,65), ('c3_hq','stase',0): (182,143,65),
 ('c3_darius','darius',0): (171,143,46), ('c3_sodas','darius',1): (236,141,64), ('c3_sodas','ona',0): (75,151,65),
 ('c3_ona','ona',1): (203,168,106), ('c3_ona','kestas',0): (263,170,113,1),
 ('c3_kairys','kairys',0): (270,146,78), ('c3_kairys','kairys',2): (270,146,78), ('c3_kairys','gintaras',2): (181,143,71),
 ('c3_degaline','gintaras',0): (150,157,36), ('c3_plovykla','ramas',0): (201,149,87), ('c3_plovykla','vilma',0): (262,144,80),
 ('c4_namai','ramune',0): (178,142,76), ('c4_pastatas','justina',0): (204,151,71), ('c4_biuras','justina',1): (294,153,85), ('c4_biuras','norkus',1): (178,153,91),
 ('c4_hq','agne',0): (166,149,68), ('c4_hq','kairys',0): (300,161,77), ('c4_hq','jankauskas',0): (74,154,71), ('c4_hq','norkus',2): (243,145,68),
 ('c4_agnesbutas','agne',1): (182,167,99), ('c4_restoranas','algirdas',0): (300,162,94), ('c4_restoranas','jurga',0): (139,141,62),
}
FIG = {('c4_pastatas','benas'): 'benas_stovi'}  # kita to paties žmogaus poza
LANGAS = {'c4_pastatas': (('adriana', 'benas'), [[(284,60),(325,60),(325,127),(284,125)]])}  # praeiviai gatvėje: matosi tik pro stiklą
KITAIP = {('c1_sanciai','benas'): [[(84,121),(174,121),(160,162),(156,192),(82,192)]]}  # sėdi ant baro kėdės: bokalas virš stalviršio, keliai už baro
def mask(polys):
    if isinstance(polys, str): return np.asarray(Image.open(f'{Z}img/fg/{polys}.webp').convert('RGBA').resize((W, H), Image.BICUBIC).getchannel('A'), float) / 255
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for p in polys or []: d.polygon([(x * Q + (x > 0), y * Q + (y > 0)) for x, y in p], fill=255)
    return np.asarray(m, float) / 255
def blur(a, r):  # a: HxWxC float 0..1
    o = np.stack([np.asarray(Image.fromarray((np.clip(a[..., i], 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), float) / 255 for i in range(a.shape[2])], -1)
    return o
lum = lambda c: c @ np.array([.30, .59, .11])
def bake(scene, base, pid, x, y, h, flip=0, vieta=''):
    S = np.asarray(Image.open(f'{PX}s/{scene}.webp').convert('RGB').resize((W, H), 0), float) / 255
    x, y, h = x * Q, y * Q, h * Q
    f = Image.open(f'{Z}img/f/{FIG.get((vieta, pid), pid)}.webp').convert('RGBA'); f = f.crop(f.getbbox())
    if flip: f = f.transpose(Image.FLIP_LEFT_RIGHT)
    w = max(1, round(f.width * h / f.height)); pa = np.asarray(f, float) / 255; pm = pa.copy(); pm[..., :3] *= pm[..., 3:]
    im = [Image.fromarray(pm[..., i].astype('float32'), 'F').resize((w, h), Image.BOX if h < f.height else Image.BICUBIC) for i in range(4)]
    s = np.stack([np.asarray(i, float) for i in im], -1); al = np.clip(s[..., 3], 0, 1); rgb = np.clip(s[..., :3] / np.maximum(al, .02)[..., None], 0, 1)
    al = np.where(al < .3, 0, np.where(al > .8, 1, al))
    x0, y0 = x - w // 2, y - h
    # netikros normalės iš silueto
    pad = 16; A = np.pad(al, pad); D = blur(A[..., None], max(4, w / 7))[..., 0]
    gy, gx = np.gradient(D); gx, gy = gx[pad:-pad, pad:-pad], gy[pad:-pad, pad:-pad]; n = np.hypot(gx, gy); nm = np.percentile(n[al > 0], 92) + 1e-6
    nx, ny = -gx / nm, -gy / nm; k = np.maximum(1, np.hypot(nx, ny)); nx, ny = np.clip(nx / k, -1, 1), np.clip(ny / k, -1, 1)
    # šviesa – pačios scenos spalvos aplink žmogų (toliau į tą pusę, į kurią atsuktas paviršius)
    B = blur(S, max(10, h * .13)); BB = blur(S, max(24, h * .4))
    Y, X = np.mgrid[0:h, 0:w]; R = max(16, h * .3)
    sx = np.clip((X + x0 + nx * R).round().astype(int), 0, W - 1); sy = np.clip((Y + y0 + ny * R * .6 - h * .1).round().astype(int), 0, H - 1)
    L = .7 * B[sy, sx] + .3 * BB[np.clip(Y + y0, 0, H - 1), np.clip(X + x0, 0, W - 1)]
    Lm = lum(L)[al > 0].mean(); loc = lum(BB)[max(0, y0):min(H, y), max(0, x0 - 12):min(W, x0 + w + 12)].mean()
    rel = L / (lum(L)[..., None] + 1e-4); shade = np.clip(lum(L) / (Lm + 1e-4), .45, 1.9)
    tint = 1 + (rel - 1) * .62
    al0 = lum(rgb)[al > .5].mean(); goal = np.clip(loc * .92 + .035, .142, .36)     # žmogus tokio pat šviesumo kaip aplinka
    cap = float(np.clip(loc * 1.7 + .16, .27, .60))
    hi = np.percentile((lum(rgb) * shade ** .85)[al > .5], 96); gain = np.clip(min(goal / al0, cap / hi), .25, 1.05)
    c = rgb * gain * (shade[..., None] ** .85) * tint
    # tolimesni – blankesni (oro perspektyva), apačia truputį tamsesnė
    hz = np.clip((70 - h / Q) / 200, 0, .13) if base in ('c2_lake', 'c2_skydas', 'c3_garden', 'c3_dealer', 'c3_gas', 'c1_yard', 'c1_lobby') else 0
    c = c * (1 - hz) + BB[np.clip(Y + y0, 0, H - 1), np.clip(X + x0, 0, W - 1)] * hz
    c *= (1.05 - .22 * (Y / h) ** 2)[..., None]
    # šviesos kraštelis iš tos pusės, kur šviesiau
    e = (n / nm > .75) & (al > 0); br = np.clip(shade - 1.12, 0, .8) * e
    c += (tint * br[..., None]) * goal * .75
    # veidai ir balti drabužiai neperšviesti: ryškiausios vietos švelniai suspaudžiamos
    cap *= 1.15; l_ = lum(c); kn = cap * .8; nl = np.where(l_ > kn, kn + (cap - kn) * np.tanh((l_ - kn) / (cap - kn)), l_); c = c * (nl / np.maximum(l_, 1e-4))[..., None]
    # sumažintas spalvų skaičius – kaip pačioje scenoje
    q = Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).quantize(120, dither=0).convert('RGB'); c = np.asarray(q, float) / 255
    ed = (al > 0) & ((np.pad(al, 1)[:-2, 1:-1] == 0) | (np.pad(al, 1)[2:, 1:-1] == 0) | (np.pad(al, 1)[1:-1, :-2] == 0) | (np.pad(al, 1)[1:-1, 2:] == 0))
    al = np.where(ed, np.minimum(al, .82), al)
    occ = mask(OCC.get(base))
    if pid in LANGAS.get(vieta, ((),))[0]: occ = 1 - mask(LANGAS[vieta][1])
    if (vieta, pid) in KITAIP: occ = mask(KITAIP[vieta, pid])
    F = np.zeros((H, W, 4)); 
    ys = slice(max(0, y0), min(H, y)); xs = slice(max(0, x0), min(W, x0 + w)); F[ys, xs, :3] = c[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]; F[ys, xs, 3] = al[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    F[..., 3] *= 1 - occ
    # šešėlis: tamsi dėmė po kojomis + siluetas, nukritęs į priešingą pusę nei šviesa
    lx = lum(BB)[max(0, y - h // 2), min(W - 1, x + 52)] - lum(BB)[max(0, y - h // 2), max(0, x - 52)]; sh = float(np.clip(-lx * 9, -1.1, 1.1))
    G = np.zeros((H, W)); foot = np.where(al[int(h * .93):].max(0) > 0)[0]; fx = x0 + (foot.min() + foot.max()) / 2 if len(foot) else x; fw = (foot.max() - foot.min() + 1) / 2 + 4 if len(foot) else w / 3
    YY, XX = np.mgrid[0:H, 0:W]; G = np.maximum(G, .62 * np.clip(1.25 - np.hypot((XX - fx) / (fw * 1.15), (YY - y + 1) / max(3.2, h * .032)), 0, 1))
    K = .2
    for j in range(h):
        yy = y - 1 + int((h - j) * K); 
        if yy >= H: continue
        off = int((h - j) * sh * .5); v = .34 * (1 - (h - j) / h * .85)
        for i in np.where(al[j] > 0)[0]:
            q_ = x0 + i + off
            if 0 <= q_ < W: G[yy, q_] = max(G[yy, q_], v)
    G = blur(G[..., None], 2.2)[..., 0]; G[G < .035] = 0
    SH = np.zeros((H, W, 4)); SH[..., :3] = BB * .12; SH[..., 3] = G * (1 - occ) * (1 - (F[..., 3] >= .99))
    return F, SH, S
def save(a, name):
    ys, xs = np.where(a[..., 3] > .02)
    if not len(ys): return None
    b = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    Image.fromarray((np.clip(a, 0, 1) * 255).round().astype('uint8'), 'RGBA').crop(b).save(f'{PX}z/{name}.webp', 'WEBP', quality=94, method=6, alpha_quality=100, use_sharp_yuv=True); return [b[0] / Q, b[1] / Q, (b[2] - b[0]) / Q, (b[3] - b[1]) / Q]
if __name__ == '__main__':
    pv = sys.argv[1] if len(sys.argv) > 1 else None
    INFO = json.loads(subprocess.run(['node', ROOT + '/tools/zmones-vietos.js'], capture_output=True, text=True, check=True).stdout)
    need = {(k, p, i) for k, v in INFO.items() for p, i in v['people']}; miss = need - set(P); extra = set(P) - need
    if miss or extra: sys.exit(f'trūksta: {miss}  nereikalingi: {extra}')
    os.makedirs(PX + 'z', exist_ok=True); [os.remove(f) for f in glob.glob(PX + 'z/*')]
    out = {}; shots = {}
    for (loc, pid, i), v in P.items():
        inf = INFO[loc]; base = inf['img']; vs = [base] + [q['img'] for q in inf.get('imgs') or []]
        if inf['room'] == 'out':
            for b in list(vs): vs += [os.path.basename(f)[:-5] for f in glob.glob(f'{PX}s/{b}@*.webp')]
        for sc in vs:
            F, SH, S = bake(sc, base, pid, *v, vieta=loc); nm = f'{sc}~{pid}{i}'
            out[nm] = [save(F, nm), save(SH, nm + '~s')]
            if pv:
                a = shots.setdefault((loc, sc), S.copy()); a[:] = a * (1 - SH[..., 3:]) + SH[..., :3] * SH[..., 3:]; a[:] = a * (1 - F[..., 3:]) + F[..., :3] * F[..., 3:]
    open(PX + 'zmones.js', 'w').write('/* Sugeneruota: tools/zmones.py – žmonės, įkomponuoti į scenas: [žmogaus rėmas, šešėlio rėmas] scenos pikseliais (344×192) */\nGAME.zm = ' + json.dumps(out, separators=(',', ':')) + ';\n')
    print(len(P), 'vietų,', len(out), 'variantų')
    if pv:
        os.makedirs(pv, exist_ok=True)
        for (loc, sc), a in shots.items(): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).resize((1376, 768), 0).save(f'{pv}/{loc}__{sc}.png')
