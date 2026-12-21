#!/usr/bin/env python3
"""Skaitmeninių įkalčių vaizdo įrašai telefonui: vaizdo kameros (CCTV) ir telefonu filmuoti klipai.
Kadrai piešiami su PIL/numpy, koduojama ffmpeg (H.264 + AAC). Naudojimas: python3 tools/mkvideo.py [vardas ...]"""
import os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, 'zaidimas', 'img', 's'); SND = os.path.join(ROOT, 'zaidimas', 'snd'); OUT = os.path.join(ROOT, 'zaidimas', 'media')
RAW = os.environ.get('RAWAUDIO', '/home/claude/audio/raw')
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 26)
FONTS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 18)
FONTB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 30) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf') else FONT
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def load(name, W, H, gray=True):
    im = Image.open(os.path.join(S, name + '.png')).convert('RGB').resize((W, H), Image.NEAREST)
    a = np.asarray(im).astype(np.float32)
    if gray:
        g = a.mean(axis=2, keepdims=True); a = g * np.array([0.92, 1.0, 0.9]) * 1.05
    return a

def hms(t):
    t = int(t) % 86400; return f'{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}'

def encode(frames_fn, n, W, H, fps, audio, out, extra_af=''):
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-']
    if audio: cmd += ['-i', audio]
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    if audio: cmd += ['-c:a', 'aac', '-b:a', '96k', '-shortest']
    cmd += [out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frames_fn(i).tobytes())
    p.stdin.close(); p.wait()
    print(out, os.path.getsize(out) // 1024, 'KB')

def cctv(out, segs, cam, date, t0, fps=10, amb=None, dur=None):
    """segs: [(vaizdas, trukmė s, kaukė)] – keičiami su trumpu perėjimu."""
    W, H = 688, 384
    imgs = [load(s[0], W, H) for s in segs]
    total = sum(s[1] for s in segs); n = int(total * fps)
    bounds = np.cumsum([0] + [s[1] for s in segs])
    scan = np.ones((H, 1, 1), np.float32); scan[::3] = 0.86
    def frame(i):
        t = i / fps; k = int(np.searchsorted(bounds, t, side='right') - 1); k = min(k, len(segs) - 1)
        tc = (segs[k][2] + (t - bounds[k])) if segs[k][2] else (t0 + t)
        a = imgs[k].copy()
        if k > 0 and t - bounds[k] < 0.4: f = (t - bounds[k]) / 0.4; a = imgs[k - 1] * (1 - f) + a * f
        a = a * scan + rng.normal(0, 5, (H, W, 1)).astype(np.float32)
        if rng.random() < 0.04: a = np.roll(a, int(rng.integers(-8, 8)), axis=1)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        d.text((14, 10), cam, font=FONTS, fill=(235, 240, 230), stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((W - 250, H - 32), f'{date} {hms(tc)}', font=FONTS, fill=(235, 240, 230), stroke_width=2, stroke_fill=(0, 0, 0))
        if int(t * 2) % 2 == 0: d.ellipse((W - 84, 15, W - 72, 27), fill=(230, 60, 50)); d.text((W - 66, 10), 'REC', font=FONTS, fill=(230, 60, 50))
        return np.asarray(im)
    audio = None
    if amb:
        audio = '/tmp/_amb.m4a'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-stream_loop', '-1', '-i', os.path.join(SND, f'amb_{amb}.mp3'), '-t', str(total), '-af', 'volume=0.5,highpass=f=200,lowpass=f=5000', '-c:a', 'aac', audio], check=True)
    encode(frame, n, W, H, fps, audio, out)

def phonecam(out, img, total, t0, date, audio, crop=None, plate=None):
    """Vertikalus „telefonu filmuotas“ vaizdas su drebėjimu ir laiko žyma kampe."""
    W, H = 540, 960
    base = Image.open(os.path.join(S, img + '.png')).convert('RGB')
    bw, bh = base.size
    if crop: base = base.crop(crop)
    big = base.resize((int(H * base.size[0] / base.size[1] * 1.15), int(H * 1.15)), Image.NEAREST)
    BW, BH = big.size
    if plate:  # numeris: dalis matoma, likusią dengia sniegas
        k = BH / base.size[1]; x0, y0, x1, y1, txt, cut = plate
        if crop: x0, x1, y0, y1 = x0 - crop[0], x1 - crop[0], y0 - crop[1], y1 - crop[1]
        X0, Y0, X1, Y1 = int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k)
        lay = Image.new('RGB', (X1 - X0, Y1 - Y0), (196, 198, 194)); d = ImageDraw.Draw(lay)
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', int((Y1 - Y0) * 0.78))
        d.rectangle((0, 0, 9, Y1 - Y0), fill=(40, 70, 150)); d.text((13, 1), txt, font=f, fill=(30, 30, 34))
        w = d.textlength(txt[:cut], font=f) + 13
        for j in range(9): d.ellipse((w + j * 5 + 2, -4 + (j % 3) * 3, w + j * 5 + 10, Y1 - Y0 + 4 - (j % 2) * 4), fill=(222, 226, 232))
        lay = lay.resize((lay.size[0] // 3, lay.size[1] // 3), Image.BOX).resize(lay.size, Image.NEAREST)
        big.paste(lay, (X0, Y0))
    arr = np.asarray(big).astype(np.float32) * 0.82
    fps = 15; n = int(total * fps); x = y = 0.0
    cx0 = (BW - W) // 2 + (crop and 0 or 0); cy0 = (BH - H) // 2
    def frame(i):
        nonlocal x, y
        x = x * 0.92 + rng.normal(0, 2.2); y = y * 0.92 + rng.normal(0, 2.2)
        cx = int(np.clip(cx0 + x * 3, 0, BW - W)); cy = int(np.clip(cy0 + y * 3, 0, BH - H))
        a = arr[cy:cy + H, cx:cx + W] + rng.normal(0, 4, (H, W, 1)).astype(np.float32)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        t = i / fps
        d.text((18, H - 48), f'{date} {hms(t0 + t)}', font=FONT, fill=(255, 200, 90), stroke_width=2, stroke_fill=(0, 0, 0))
        return np.asarray(im)
    encode(frame, n, W, H, fps, audio, out)

def mix_rasa(out_audio, stop_at, total):
    """Fortepijonas už durų (duslus, su aidu) iki stop_at sekundės, po to tik kiemo tyla."""
    piano = os.path.join(RAW, 'piano.mp3')
    af = (f'[0:a]atrim=start=20:duration={stop_at + 0.6},asetpts=PTS-STARTPTS,afade=t=out:st={stop_at - 0.25}:d=0.5,lowpass=f=1400,highpass=f=120,aecho=0.8:0.6:60|140:0.35|0.2,volume=1.5,apad=whole_dur={total}[p];'
          f'[1:a]atrim=duration={total},asetpts=PTS-STARTPTS,volume=0.45[a];[p][a]amix=inputs=2:normalize=0,afade=t=in:d=0.4[o]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', piano, '-stream_loop', '-1', '-i', os.path.join(SND, 'amb_yard.mp3'), '-filter_complex', af, '-map', '[o]', '-t', str(total), '-c:a', 'aac', '-b:a', '96k', out_audio], check=True)

JOBS = {}
def job(f): JOBS[f.__name__] = f; return f

@job
def c0cam():
    cctv(f'{OUT}/c0cam.mp4', [('c0_cctv_empty', 4.5, 0), ('c0_cctv_fridge', 5.0, 0), ('c0_cctv_empty', 3.5, 0)], 'KAM-1 POILSIO K.', '1994-01-10', 8 * 3600 + 6 * 60 + 37, amb='flat')

@job
def c0post():
    cctv(f'{OUT}/c0post.mp4', [('c0_cam_post0', 3.0, 0), ('c0_cam_post1', 6.5, 0), ('c0_cam_post0', 3.0, 0)], 'KAM-4 POSTAS', '1994-01-10', 8 * 3600 + 7 * 60 + 18, amb='hq')

@job
def c1rasa():
    mix_rasa('/tmp/_rasa.m4a', 41.0, 72.0)
    phonecam(f'{OUT}/c1rasa.mp4', 'c1_yard_phone', 72.0, 18 * 3600 + 24 * 60 + 31, '1994-01-14', '/tmp/_rasa.m4a', crop=(70, 0, 284, 192))

@job
def c2van():
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-stream_loop', '-1', '-i', os.path.join(SND, 'amb_archive.mp3'), '-t', '9', '-af', 'volume=0.8,afade=t=in:d=0.3,afade=t=out:st=8.5:d=0.5', '-c:a', 'aac', '/tmp/_van.m4a'], check=True)
    phonecam(f'{OUT}/c2van.mp4', 'c2_van_window', 9.0, 21 * 3600 + 19 * 60 + 2, '2027-01-12', '/tmp/_van.m4a', crop=(40, 0, 304, 192), plate=(150, 151.5, 164, 156.5, 'HKS 826', 5))

if __name__ == '__main__':
    for n in (sys.argv[1:] or list(JOBS)): JOBS[n]()
