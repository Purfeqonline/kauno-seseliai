"""Beno filmuoti klipai → 1080×1920 kadrai (30 k/s).
python3 tools/reels/tikri.py  – viską paruošia į /home/claude/reels/tikri/<vardas>/%04d.jpg. Originalai – /home/claude/filmuota (į git nekeliami)."""
import os, subprocess, sys
F = '/home/claude/filmuota/IMG_%s.mov'; O = '/home/claude/reels/tikri/'
def kadrai(v, f, a, b, vf='', w=1080, ilg=None):  # visi laikotarpio a..b kadrai, 30 k/s
    d = O + v; subprocess.run(['rm', '-rf', d]); os.makedirs(d)
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', F % f, '-vf', f'fps=30,scale={w}:-2:flags=lanczos' + (',' + vf if vf else ''), '-q:v', '2', d + '/%04d.jpg'], check=True); return d
if __name__ == '__main__':
    want = lambda n: len(sys.argv) < 2 or n in sys.argv[1:]
    if want('vienas'): kadrai('vienas', '1289', 1.7, 7.7)
    if want('daug'): kadrai('daug1', '1291', 3.5, 9.6); kadrai('daug2', '1292', 1.6, 5.95)
    if want('ekranas'): kadrai('ekranas', '1297', 1.7, 18.1)
    if want('vokai'): kadrai('vokai', '1302', 0, 25.0, "hqdn3d=4:3:9:9,tmix=frames=9,gblur=sigma=1.1,format=gbrp16le,curves=all='0/0 0.055/0.01 0.11/0.25 0.17/0.5 0.3/0.75 1/1',hue=s=0.72,format=yuv420p,hqdn3d=6:6:4:4", 1440)
    if want('kruva'): kadrai('kruva', '1303', .7, 5.6, "curves=all='0/0 0.07/0.03 0.2/0.32 0.35/0.6 0.5/0.78 1/1'")
    if want('pultelis'): kadrai('pultelis', '1307', 0, 11.1)
    if want('spaudzia'): kadrai('spaudzia', '1309', 0, 9.6)
    if want('rodo'):  # vienas švarus dublis: kadre rankos nėra → ištiesiama → lieka rodyti (laikymas sulėtintas)
        vf = 'eq=gamma=1.22:contrast=1.12:saturation=1.1'; kadrai('rodo', '1310', 32.95, 34.25, vf, 1620); kadrai('rodo_l', '1310', 34.25, 35.15, 'setpts=PTS*4.2,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' + vf, 1620)
        n = len(os.listdir(O + 'rodo'))
        for i, f in enumerate(sorted(os.listdir(O + 'rodo_l'))): os.rename(O + 'rodo_l/' + f, O + f'rodo/{n + i + 1:04d}.jpg')
        os.rmdir(O + 'rodo_l')
    if want('sofa'):
        for v, a, b in [('s_meniu', 0, 6), ('s_baras', 17, 21.5), ('s_zem', 22.5, 35), ('s_gatve', 35, 41), ('s_foje', 42.8, 48.5), ('s_vpk', 50, 62), ('s_auto', 79, 85), ('s_erna', 110, 113.5), ('s_petras', 134, 142)]: kadrai(v, '1304', a, b)
    if want('kaltinimas'):  # televizoriuje – „Ar pasiruošę kaltinti?“ (ranka ekrano neliečia nuo 84 kadro)
        import cv2, numpy as np
        e = cv2.imread('/home/claude/reels/zaidimo_irasai/kaltinimas.png').astype(np.float32); h, w = e.shape[:2]; q = np.float32([(3, 336), (1071, 337), (1057, 929), (17, 925)]); M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q); x = cv2.warpPerspective(np.clip(e * 1.55 + 6, 0, 255), M, (1080, 1920), flags=cv2.INTER_AREA); x = cv2.GaussianBlur(x, (0, 0), .8); x += cv2.GaussianBlur(x, (0, 0), 14) * .30; m = np.zeros((1920, 1080), np.uint8); cv2.fillConvexPoly(m, np.int32(q), 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None].astype(np.float32) / 255
        gl = cv2.GaussianBlur(x * m, (0, 0), 60) * .10; d = O + 'kaltinimas'; subprocess.run(['rm', '-rf', d]); os.makedirs(d); r = np.random.default_rng(2)
        for i in range(86, len(os.listdir(O + 'pultelis')) + 1):
            f = cv2.resize(cv2.imread(f'{O}pultelis/{i:04d}.jpg'), (1080, 1920)).astype(np.float32); cv2.imwrite(f'{d}/{i - 85:04d}.jpg', np.clip(f * (1 - m) * .86 + (x + r.normal(0, 2.2, (1920, 1080, 1))) * m + gl * (1 - m), 0, 255).astype(np.uint8), [1, 95])
