#!/usr/bin/env python3
"""Reelsai „Instagram“ / „TikTok“ iš žaidimo medžiagos (1080×1920, 30 k/s). python3 tools/reels/reels.py [metai kaunas radijas liudytojai] [--foto]
Rezultatai – /home/claude/reels. Vaizdas – scena.html (kadras po kadro), garsas maišomas čia. Jokių bylų atsakymų."""
import sys, os, re, json, base64, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [ROOT + '/tools']
SND = ROOT + '/zaidimas/snd/'; RAW = '/home/claude/audio/raw/'; OUT = '/home/claude/reels/'; SR = 48000; S = '../../zaidimas/img/s/'
def snd(f, ss=0, t=None, af=None):
    f = f if '/' in f else SND + f + '.mp3'; c = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', f] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
class Mix:
    def __init__(s, d): s.a = np.zeros((int(d * SR), 2), np.float32); s.v = np.zeros(len(s.a), np.float32)
    def add(s, x, t, g=1., voice=False):
        i = int(t * SR); n = min(len(x), len(s.a) - i)
        if n <= 0: return
        s.a[i:i + n] += x[:n] * g
        if voice: s.v[i:i + n] = np.maximum(s.v[i:i + n], 1)
    def music(s, x, t, g, duck=.3, fin=.05, fout=.4):
        i = int(t * SR); n = min(len(x), len(s.a) - i); x = x[:n].copy(); k = int(.12 * SR); e = np.convolve(s.v[i:i + n], np.ones(k) / k, 'same'); a = int(fin * SR); b = int(fout * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]
        s.a[i:i + n] += x * (g * (1 - (1 - duck) * e))[:, None]
def beat(x, lo, hi):  # tempas ir pirmo dūžio vieta
    m = np.abs(x.mean(1)); h = 480; e = m[:len(m) // h * h].reshape(-1, h).mean(1); f = np.maximum(0, np.diff(np.log(e + 1e-3))); f = f - f.mean(); best = (-1, 0, 0)
    for bpm in np.arange(lo, hi, .25):
        p = 60 / bpm * SR / h
        for ph in np.arange(0, p, 1):
            q = (ph + np.arange(int((len(f) - ph) / p)) * p).astype(int); v = f[q].mean()
            if v > best[0]: best = (v, bpm, ph * h / SR)
    return 60 / best[1], best[2]
dur = lambda x: len(x) / SR
def parts(ps, t0, d):  # titrai ranka suskirstytomis frazėmis
    n = [len(x) + (5 if x[-1] in '.!?…' else 0) for x in ps]; t = t0; r = []
    for x, k in zip(ps, n): r.append([round(t, 3), x]); t += d * k / sum(n)
    return r
def chunks(text, t0, d, n=4):  # titrai po kelis žodžius, laikas – pagal ilgį
    w = text.split(); o = []; cur = []
    for x in w:
        cur.append(x)
        if len(cur) >= n or x[-1] in '.!?…–' or (x[-1] == ',' and len(cur) > 2): o.append(' '.join(cur)); cur = []
    if cur: o.append(' '.join(cur))
    tot = sum(len(x) + (4 if x[-1] in '.!?…' else 0) for x in o); t = t0; r = []
    for x in o: r.append([round(t, 3), x]); t += d * (len(x) + (4 if x[-1] in '.!?…' else 0)) / tot
    return r
VOICE = 'loudnorm=I=-15:TP=-1.5'
def metai():
    m = snd(RAW + 'radio7.mp3', 0, 40); b, p = beat(m, 118, 132)
    it = [dict(img='desk', cam=dict(cx=158, cy=122, z=2.3), tx=['Telefonas, kurio', 'nepasiimsi į vonią'], size=68), dict(img='desk', cam=dict(cx=262, cy=108, z=1.75), tx=['Monitorius,', 'sunkesnis už tave'], size=72), dict(img='admin', cam=dict(cx=158, cy=138, z=1.55), tx=['Rašomoji mašinėlė.', 'Be „Delete“'], size=78),
          dict(img='trol', cam=dict(cx=290, cy=96, z=1.15, dx=-6), tx=['Troleibusas. Kada nors', 'jis atvažiuos'], size=60, snow=1), dict(img='stalas', cam=dict(cx=196, cy=88, z=2.0), tx=['Radijas, kuriam reikia', 'duoti per šoną'], size=60)]
    t = [0, 4 * b]; [t.append(t[-1] + 4 * b) for _ in it]; end = t[-1] + 5 * b; M = Mix(end)
    for x in t[1:]: M.add(snd('stamp'), x - .02, .8)
    M.add(snd('stamp'), 0, .8); M.music(m[int(p * SR):], 0, .62)
    return dict(id='metai', img=dict(desk=S + 'c0_desk.png', admin=S + 'c1_admin.png', trol=S + 'tr_day.png', stalas='stalas.png'), items=it, t=t, beat=b), end, M
def kaunas():
    m = snd(RAW + 'radio1.mp3', 8, 50); b, p = beat(m, 110, 126)
    it = [dict(img='lm_soboras', cam=dict(cx=175), tx=['Soboras'], size=104), dict(img='lm_prisikelimo', cam=dict(cx=196), tx=['Prisikėlimo bažnyčia'], size=72), dict(img='lm_karo', cam=dict(cx=158, dx=10), tx=['Karo muziejus'], size=92), dict(img='lm_romuva', cam=dict(cx=142), tx=['„Romuva“'], size=104), dict(img='lm_hale', cam=dict(cx=150, dx=10), tx=['Sporto halė'], size=96), dict(img='lm_britanika', cam=dict(cx=150, dx=18), tx=['„Britanika“'], size=100)]
    t = [0, 4 * b]; [t.append(t[-1] + 5 * b) for _ in it]; end = t[-1] + 5 * b; M = Mix(end); G = 3 * b
    for i, x in enumerate(t[1:-1]):
        M.add(snd('stamp'), x + G - .02, .9)
        for q in range(3): M.add(snd('tick'), x + q * b, .9)
    M.add(snd('stamp'), .1, .8); M.add(snd('stamp'), t[-1], .8); M.music(m[int(p * SR):], 0, .55)
    return dict(id='kaunas', img={**{o['img']: S + o['img'] + '.png' for o in it}, 'panorama': S + 'k_c1_intro.png'}, items=it, t=t, beat=b, guess=G), end, M
def radijas():
    from prompts.radijas import R
    AF = 'highpass=f=220,lowpass=f=5200,equalizer=f=1500:t=q:w=0.9:g=4,' + VOICE; ks = ['r01', 'r02', 'r07']; seg = [dict(hook=1, dial=.12)]; t = [0]; T = 1.9; pos = []; dials = [.12, .38, .66, .9]
    rng = np.random.default_rng(3); M = Mix(60)
    noise = lambda s: (np.convolve(rng.normal(0, 1, int(s * SR)), np.ones(5) / 5, 'same')[:, None] * np.array([1, 1]) * .16 * (.6 + .4 * np.sin(np.linspace(0, 60 * s, int(s * SR))))[:, None]).astype(np.float32)
    songs = [snd(RAW + 'radio6.mp3', 12, 8), snd(RAW + 'radio3.mp3', 20, 8), snd(RAW + 'radio7.mp3', 20, 8)]
    M.music(songs[0], 0, .45, fout=.05) if False else M.add(songs[0][:int(.95 * SR)], 0, .55); M.add(noise(.95), .95, .55); M.add(snd('stamp'), .93, .8); M.add(snd('click'), 0, .8)
    for i, k in enumerate(ks):
        seg.append(dict(tune=1, dial0=dials[i], dial=dials[i + 1])); t.append(T); M.add(noise(.42), T, 1); T += .42
        v = snd('rx_' + k, af=AF); L = chunks(R[k][1], .05, dur(v)); 
        for q in L[-(2 if k != 'r07' else 2):]: q.append(1)
        seg.append(dict(n=i + 1, dial=dials[i + 1], sub=L)); t.append(T); M.add(v, T + .05, 1, True); T += dur(v) + .12
    seg.append(dict(end=1, dial=.9)); t.append(T); M.add(snd('stamp'), T + .3, .9); M.add(songs[1][:int(2.7 * SR)], T, .42); end = T + 2.7
    M.a = M.a[:int(end * SR)]; a = np.abs(M.a.mean(1)); h = SR // 30; amp = a[:len(a) // h * h].reshape(-1, h).mean(1); amp = np.clip(amp / (np.percentile(amp, 92) + 1e-6), 0, 1)
    return dict(id='radijas', img=dict(stalas='stalas.png'), seg=seg, t=t, amp=[round(float(x), 2) for x in amp]), end, M
def liudytojai():
    P = '../../zaidimas/img/p/'; W = [('rasa', '14nx99w', ['Sveiki…', 'Per dvidešimt metų', 'čia nieko panašaus nebuvo.', 'Niekada!'], 'Salės administratorė', 'nervous'), ('minde', '1c2fv4q', ['Nu, labas.', 'Aš čia tik prie šviesų dirbu,', 'nieko nežinau, rimtai.'], 'Scenos technikas', 'nervous'), ('tomas', 'szqgn3', ['Pagaliau.', 'Gal kas nors paaiškins,', 'kodėl mane čia laiko', 'kaip nusikaltėlį?'], 'Smuikininkės buvęs vyras', 'angry'), ('paulius', 'dttjel', ['Klauskite, ką tik norite.', 'Labiausiai noriu,', 'kad tas smuikas grįžtų.'], 'Pianistas', 'calm')]
    it = []; t = [0, 2.1]; img = {}; M = Mix(60); M.add(snd('reveal'), 0, .5); M.add(snd('stamp'), .28, .9)
    for pid, k, tx, nm, emo in W:
        v = snd('v_' + k, af='atempo=1.08,' + VOICE); M.add(v, t[-1] + .15, 1, True); M.add(snd('shutter'), t[-1], .5)
        it.append(dict(id=pid, nm=[nm], sub=parts(tx, .15, dur(v)), top=.02)); t.append(t[-1] + dur(v) + .18)
        img[pid] = P + f'{pid}_{emo}.png'; img.update({pid + '_b': P + f'{pid}_{emo}_b.png'} if os.path.exists(f'{ROOT}/zaidimas/img/p/{pid}_{emo}_b.png') else {})
    end = t[-1] + 2.9; M.a = M.a[:int(end * SR)]; M.v = M.v[:len(M.a)]; M.add(snd('stamp'), t[-1], .9); M.music(snd('m_ten2', 4, end + 1), 0, 1.5, .45)
    return dict(id='liudytojai', img=img, items=it, t=t), end, M
def render(name, foto):
    from playwright.sync_api import sync_playwright
    d, end, M = globals()[name](); n = int(end * 30); os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files']); pg = b.new_page(); pg.on('pageerror', lambda e: print('KLAIDA', e)); pg.goto('file://' + ROOT + '/tools/reels/scena.html')
        pg.evaluate('d=>start(d)', d)
        if foto:
            ts = sorted({round(x + o, 2) for x in d['t'] for o in (.5, 1.5)} | {0.0}); ts = [x for x in ts if x < end][:16]
            from PIL import Image; import io
            W = Image.new('RGB', (8 * 270, ((len(ts) + 7) // 8) * 480))
            for i, x in enumerate(ts): W.paste(Image.open(io.BytesIO(base64.b64decode(pg.evaluate('t=>frame(t)', x)))).resize((270, 480)), ((i % 8) * 270, (i // 8) * 480))
            W.save(f'/tmp/rl_{name}.jpg', quality=88); print(name, round(end, 1), 's', [round(x, 2) for x in d['t']]); b.close(); return
        M.a = M.a[:int(end * SR)]; raw = f'/tmp/{name}.f32'; (np.tanh(M.a * .9) / .9).astype(np.float32).tofile(raw); tmp = f'/tmp/{name}_v.mp4'
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', tmp], stdin=subprocess.PIPE)
        for i in range(n): ff.stdin.write(base64.b64decode(pg.evaluate('t=>frame(t)', i / 30)))
        ff.stdin.close(); assert ff.wait() == 0; b.close()
    o = OUT + 'Reels_' + dict(liudytojai='1_Kuriuo_netiki', metai='2_Ar_atsimeni_1994', radijas='3_1994_radijas', kaunas='4_Kiek_Kauno_vietu')[name] + '.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-2,alimiter=limit=0.78:level=false', '-ar', str(SR), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', o], check=True); print(o, round(end, 1), 's', round(os.path.getsize(o) / 1e6, 1), 'MB')
if __name__ == '__main__':
    foto = '--foto' in sys.argv; [render(x, foto) for x in ([a for a in sys.argv[1:] if a[0] != '-'] or ['metai', 'kaunas', 'radijas', 'liudytojai'])]
