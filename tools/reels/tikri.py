"""Beno filmuoti klipai → 1080×1920 kadrai (30 k/s).
python3 tools/reels/tikri.py  – viską paruošia į /home/claude/reels/tikri/<vardas>/%04d.jpg. Originalai – /home/claude/filmuota (į git nekeliami)."""
import os, subprocess, sys
F = '/home/claude/filmuota/IMG_%s.mov'; O = '/home/claude/reels/tikri/'
def kadrai(v, f, a, b, vf='', w=1080):  # visi laikotarpio a..b kadrai, 30 k/s
    d = O + v; subprocess.run(['rm', '-rf', d]); os.makedirs(d)
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', F % f, '-t', str(b - a), '-vf', f'fps=30,scale={w}:-2:flags=lanczos' + (',' + vf if vf else ''), '-q:v', '2', d + '/%04d.jpg'], check=True); return d
if __name__ == '__main__':
    want = lambda n: len(sys.argv) < 2 or n in sys.argv[1:]
    if want('vienas'): kadrai('vienas', '1289', 1.7, 7.7)
    if want('daug'): kadrai('daug1', '1291', 3.5, 9.6); kadrai('daug2', '1292', 1.6, 5.95)
    if want('ekranas'): kadrai('ekranas', '1297', 1.7, 18.1)
    if want('vokai'): kadrai('vokai', '1302', 0, 25.0, "hqdn3d=4:3:9:9,tmix=frames=9,gblur=sigma=1.1,format=gbrp16le,curves=all='0/0 0.055/0.01 0.11/0.25 0.17/0.5 0.3/0.75 1/1',hue=s=0.72,format=yuv420p,hqdn3d=6:6:4:4", 1440)
    if want('kruva'): kadrai('kruva', '1303', .7, 5.6, "curves=all='0/0 0.07/0.03 0.2/0.32 0.35/0.6 0.5/0.78 1/1'")
    if want('pultelis'): kadrai('pultelis', '1307', 0, 11.1)
    if want('spaudzia'): kadrai('spaudzia', '1309', 0, 9.6)
    if want('rodo'): kadrai('rodo', '1310', 4.4, 9.4, 'eq=gamma=1.22:contrast=1.12:saturation=1.1', 1620); kadrai('rodo2', '1310', 31.5, 37.4, 'eq=gamma=1.22:contrast=1.12:saturation=1.1', 1620)
    if want('sofa'):
        for v, a, b in [('s_meniu', 0, 6), ('s_baras', 17, 21.5), ('s_zem', 22.5, 35), ('s_gatve', 35, 41), ('s_foje', 42.8, 48.5), ('s_vpk', 50, 62), ('s_auto', 79, 85), ('s_erna', 110, 113.5), ('s_petras', 134, 142)]: kadrai(v, '1304', a, b)
