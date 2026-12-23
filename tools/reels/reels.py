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
    return dict(id='metai', img=dict(desk=S + 'c0_desk.webp', admin=S + 'c1_admin.webp', trol=S + 'tr_day.webp', stalas='stalas.png'), items=it, t=t, beat=b), end, M
def kaunas():
    m = snd(RAW + 'radio1.mp3', 8, 50); b, p = beat(m, 110, 126)
    it = [dict(img='lm_soboras', cam=dict(cx=175), tx=['Soboras'], size=104), dict(img='lm_prisikelimo', cam=dict(cx=205), tx=['Prisikėlimo bažnyčia'], size=72), dict(img='lm_karo', cam=dict(cx=258, dx=5), y=640, tx=['Karo muziejus'], size=92), dict(img='lm_romuva', cam=dict(cx=188), tx=['„Romuva“'], size=104), dict(img='lm_hale', cam=dict(cx=150, dx=10), tx=['Sporto halė'], size=96), dict(img='lm_pazaislis', cam=dict(cx=196, dx=3), tx=['Pažaislis'], size=104)]
    t = [0, 4 * b]; [t.append(t[-1] + 5 * b) for _ in it]; end = t[-1] + 5 * b; M = Mix(end); G = 3 * b
    for i, x in enumerate(t[1:-1]):
        M.add(snd('stamp'), x + G - .02, .9)
        for q in range(3): M.add(snd('tick'), x + q * b, .9)
    M.add(snd('stamp'), .1, .8); M.add(snd('stamp'), t[-1], .8); M.music(m[int(p * SR):], 0, .55)
    return dict(id='kaunas', img={**{o['img']: S + o['img'] + '.webp' for o in it}, 'panorama': S + 'k_c1_intro.webp'}, items=it, t=t, beat=b, guess=G), end, M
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
        img[pid] = P + f'{pid}_{emo}.webp'; img.update({pid + '_b': P + f'{pid}_{emo}_b.webp'} if os.path.exists(f'{ROOT}/zaidimas/img/p/{pid}_{emo}_b.webp') else {})
    end = t[-1] + 2.9; M.a = M.a[:int(end * SR)]; M.v = M.v[:len(M.a)]; M.add(snd('stamp'), t[-1], .9); M.music(snd('m_ten2', 4, end + 1), 0, 1.5, .45)
    return dict(id='liudytojai', img=img, items=it, t=t), end, M
def virsmo_garsas(d=1.35):  # stalas virsta pikseliais: minkštas ūžtelėjimas ir smulkūs „kvadratėliai“
    r = np.random.default_rng(5); n = int(d * SR); t = np.arange(n) / SR; o = np.zeros((n, 2), np.float32); w = r.normal(0, 1, n); f = 350 + 2600 * np.sin(np.pi * np.clip(t / 1.05, 0, 1)) ** 1.5; lo = bp = 0.; y = np.zeros(n)
    for i in range(n): k = 2 * np.sin(np.pi * f[i] / SR); lo += k * bp; hp = w[i] - lo - .55 * bp; bp += k * hp; y[i] = bp
    y *= np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** 2; o += (y / np.abs(y).max() * .30)[:, None]
    P = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2, 3]
    for _ in range(64):
        x = float(np.clip(r.beta(2.2, 2.6), 0, 1)) * 1.05; h = int(r.uniform(.012, .035) * SR); i = int(x * SR); u = np.arange(h) / SR; fr = 587 * P[r.integers(0, 9)] * (1 + (x > .55)); q = np.sign(np.sin(2 * np.pi * fr * u)) * .55 + np.sin(2 * np.pi * fr * u) * .45; e = np.minimum(1, u / .002) * np.exp(-u * 85); z = (q * e * r.uniform(.05, .13)).astype(np.float32); pn = r.uniform(.25, .75)
        if i + h < n: o[i:i + h, 0] += z * (1 - pn) * 1.4; o[i:i + h, 1] += z * pn * 1.4
    c = [(587, 0), (880, .06), (1174, .12)]
    for fr, dl in c: i = int((.98 + dl) * SR); u = np.arange(n - i) / SR; o[i:] += (np.sin(2 * np.pi * fr * u) * np.exp(-u * 11) * np.minimum(1, u / .004) * .085)[:, None].astype(np.float32)
    o[-2400:] *= np.linspace(1, 0, 2400)[:, None]; return o
def treileris():
    T = ROOT + '/tools/dev/trailer/'; W = '/tmp/tr_kadrai/'; subprocess.run(['rm', '-rf', W])
    # (kadras, nuo kurios sekundės, trukmė, vidurys x iš 1280 pradžioje ir pabaigoje, papildomai)
    L = [('k4r', 0, 2.65, 480, 495, dict(vig=.45)), ('k6', .4, 1.0, 830, 800, dict(z=.02)), ('k3', .8, 1.0, 870, 850, dict(z=.03)), ('k1', .5, 1.45, 330, 420, dict()), ('k2', .2, 2.3, 735, 790, dict(hit=1, snow=30)), ('k7', .3, 2.4, 560, 760, dict(z=.01)), ('k_tv', 0, 2.4, 0, 0, dict(pilnas=1, vig=.3)), ('k_virsmas', 0, 2.35, 0, 0, dict(pilnas=1, vig=.3)), ('k9', .3, 2.5, 560, 500, dict(z=.03)), ('k8', .7, 3.6, 785, 850, dict(snow=30)), ('k4u', 0, 4.834, 480, 500, dict(vig=.45))]
    shots = []; t = 0
    for i, (k, ss, d, x0, x1, o) in enumerate(L):
        if k:
            dr = f'{W}{i:02d}'; os.makedirs(dr); w = 405; subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', T + k + '.mp4', '-t', str(d + .1), '-vf', 'fps=30' if o.get('pilnas') else f"fps=30,crop={w}:720:x='min(max({x0}-{w}/2+({x1}-{x0})*t/{d},0),1280-{w})':y=0,scale=1080:1920:flags=lanczos,unsharp=7:7:0.9,eq=brightness=0.035:contrast=1.08:saturation=1.12:gamma=1.16", '-q:v', '3', dr + '/%04d.jpg'], check=True); o = dict(o, dir=dr, n=len(os.listdir(dr)))
        shots.append(dict(o, t=round(t, 3))); t += d
    a = [x['t'] for x in shots]; juoda = t; tr = a[10] + 4.70; end = t + .75; V = snd(T + 'voice_t.wav', af='highpass=f=70,loudnorm=I=-15:TP=-1.5'); M = Mix(end); cut = lambda s, e: V[max(0, int((s - .06) * SR)):int((e + .1) * SR)]
    vo = [(9.04, 10.6, .98), (11.22, 11.98, a[1] + .06), (12.61, 13.34, a[2] + .06), (13.97, 14.97, a[3] + .1), (0, 1.95, a[4] + .15), (2.58, 4.84, a[5] - .1), (19.84, 20.87, a[8] + .12), (21.33, 22.3, a[8] + 1.3), (22.6, 26.2, a[9] + .02), (26.79, 29.9, a[10] + .1)]
    for s_, e_, x in vo: M.add(cut(s_, e_), x, 1.15, True)
    M.add(snd(T + 'ziebt_r.wav'), 0, 1.0); M.add(snd(T + 'ziebt.wav'), a[10], .8); M.add(snd('reveal'), max(0, a[4] - .9), .7); M.add(snd('envelope'), a[7] + .1, 1.0); M.add(virsmo_garsas(), a[7] + .56, 1.25); M.v[int((a[7] + .6) * SR):int((a[7] + 1.75) * SR)] = .7
    for q in range(4): M.add(snd('shutter'), a[6] + q * .6, .9)
    M.add(snd('stamp'), a[6] + .02, .8); M.add(snd('sting'), a[8] - .1, .35); M.add(snd('reveal'), a[10] + 1.6, .55)
    M.add(snd('amb_wind', 0, 1.1), 0, .35); M.music(snd(T + 'music.mp3', 24 + .12, end), .92, 1.0, .42, fin=.03, fout=.02)
    # pabaiga: dangtelis užsitrenkia – viskas nutyla, lieka tik jo garsas, tada juoda
    j = int((tr - .03) * SR); h = int(.02 * SR); M.a[j - h:j] *= np.linspace(1, 0, h)[:, None]; M.a[j:] = 0; M.add(snd(T + 'ziebt_u.wav'), tr - .085, 1.0)
    tx = [dict(a=1.04, b=a[1], tx=['Kiekvienas'], y=330, size=104, rot=-1.5), dict(a=1.59, b=a[1], tx=['kažką slepia.'], y=482, size=104, rot=-1.5), dict(a=a[1], b=a[2], tx=['Kaimynas.'], y=430, size=120, rot=1), dict(a=a[2], b=a[3], tx=['Kolega.'], y=430, size=120, rot=-1), dict(a=a[3], b=a[4], tx=['Visas miestas.'], y=430, size=108, rot=1, red=1),
          dict(a=a[4], b=a[5], tx=['Kaunas,', '1994-ieji'], y=360, size=128, rot=-1.5), dict(a=a[5], b=a[6], tx=['Miestas dar mokosi', 'būti laisvas'], sub=1) if False else dict(a=a[5], b=a[6], tx=['Kaunas dar mokosi', 'būti laisvas.'], sub=1),
          dict(a=a[6], b=a[7], tx=['Įtariamieji –'], y=1370, y2=930, m=[a[6] + .8, 1.15], size=92, rot=-1.5), dict(a=a[6] + .3, b=a[7], tx=['tavo ekrane'], y=1530, y2=1085, m=[a[6] + .8, 1.15], size=100, rot=1, red=1), dict(a=a[7], b=a[8], tx=['Įkalčiai –'], y=1290, size=100, rot=1), dict(a=a[7] + .3, b=a[8], tx=['ant tavo stalo'], y=1460, size=100, rot=-1, red=1),
          dict(a=a[8] + .12, b=a[8] + 1.25, tx=['Penkios bylos.'], sub=1, size=88), dict(a=a[8] + 1.3, b=a[9], tx=['Viena žiema.'], sub=1, size=88), dict(a=a[9], b=a[9] + 1.95, tx=['Ir vienas ženklas,'], sub=1, size=82), dict(a=a[9] + 1.95, b=a[10], tx=['kurį kažkas jau matė.'], sub=1, size=82), dict(a=a[10] + .1, b=a[10] + 1.7, tx=['O kai kurios paslaptys'], sub=1, size=78), dict(a=a[10] + 1.7, b=a[10] + 3.4, tx=['laukia ilgiau nei žmonės.'], sub=1, size=78)]
    P = '../../zaidimas/img/p/'
    return dict(id='treileris', img=dict(rasa=P + 'rasa_nervous.webp', minde=P + 'minde_nervous.webp', tomas=P + 'tomas_angry.webp', paulius=P + 'paulius_calm.webp'), shots=shots, txt=tx, end0=a[10] + 1.5, juoda=juoda, t=a), end, M
# ——— reelsai su vieta tikriems kadrams. Beno kadrai: /home/claude/reels/kadrai/<nr>.mp4 (kol nėra – kortelė). ———
KL = ROOT + '/tools/dev/klipai/'; KD = '/home/claude/reels/kadrai/'; PP = '../../zaidimas/img/p/'
FACES = dict(rasa='rasa_nervous', minde='minde_nervous', tomas='tomas_angry', paulius='paulius_calm')
def lino(k): return snd(KL + f'raw/rb_{k}.mp3', af='highpass=f=70,' + VOICE)
def frag(v, s, e): x = v[int(max(0, s - .05) * SR):int((e + .12) * SR)].copy(); n = int(.03 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]; return x
def klip(name, i, f, ss, d, vf='', nat=False):  # klipas → 1080×1920 kadrai
    dr = f'/tmp/mt_{name}/{i:02d}'; subprocess.run(['rm', '-rf', dr]); os.makedirs(dr)
    q = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920' + ('' if nat else ',eq=brightness=0.02:contrast=1.05:saturation=1.1:gamma=1.14')
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', f, '-t', str(d + .1), '-vf', (vf + ',' if vf else '') + 'fps=30,' + q, '-q:v', '3', dr + '/%04d.jpg'], check=True); return dict(dir=dr, n=len(os.listdir(dr)))
def mont(name, L, img=None):  # L: (trukmė, kadro aprašas); k – klipas, slot – tikras kadras
    shots = []; t = 0; img = dict(img or {})
    for i, (d, o) in enumerate(L):
        o = dict(o)
        if 'k' in o: k = o.pop('k'); o.update(klip(name, i, KL + k + '.mp4', o.pop('ss', 0), d, 'crop=676:1202:12:20' if k == 'telefonas' else ''))
        if 'slot' in o:
            f = KD + f"{o['slot']}.mp4"
            if os.path.exists(f): o.update(klip(name, i, f, o.pop('ss', 0), d, nat=True))
        if 'faces' in o: img.update({k: PP + v + '.webp' for k, v in FACES.items()}); o['faces'] = list(FACES)
        shots.append(dict(o, t=round(t, 3))); t += d
    return shots, [x['t'] for x in shots], t, img
def pack(name, shots, a, end, img, tx, M, **k): return dict(id='montazas', img=img, shots=shots, txt=tx, t=a, end=end, **k), end, M
def ziema():  # 11
    m = snd(RAW + 'radio7.mp3', 0, 40); b, p = beat(m, 118, 132); D = '../dev/lm2/'; H = 4 * b; w = lambda n, **o: dict(img=n, cx=274, cy=108, z0=1.18, z=.05, hit=1, vig=.5, **o)
    L = [(H, w('n', snow=110)), (H, w('n', snow=110)), (H, w('s')), (H, w('p')), (H, w('l')), (H, w('d', snow=150)), (4.6, dict(k='liutas', snow=30, z=.03))]
    s, a, end, img = mont('ziema', L, dict(n=D + 'karo_1.png', s=D + 'karo__diena_sauleta.png', p=D + 'karo__diena_slapia.png', l=D + 'karo__naktis_slapia.png', d=D + 'karo__diena.png')); s[0]['hit'] = 0; M = Mix(end)
    days = [('Pirmadienis', ['Minus 17']), ('Antradienis', ['Saulė! Pagaliau!']), ('Trečiadienis', ['Plius 3 ir pliurza']), ('Ketvirtadienis', ['Lyja. Sausį.']), ('Penktadienis', ['Vėl iš pradžių'])]
    tx = [dict(a=0, b=a[1], tx=['Kauno žiema'], y=380, size=112, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['per 10 sekundžių'], y=560, size=88, rot=1, red=1, now=1)]
    for i, (n, x) in enumerate(days): tx += [dict(a=a[i + 1], b=a[i + 2], tx=[n], y=380, size=96, rot=(-1) ** i * 1.2), dict(a=a[i + 1] + b, b=a[i + 2], tx=x, y=1380, size=84, rot=-(-1) ** i * 1.2, red=1)]; M.add(snd('stamp'), a[i + 1] - .02, .8); M.add(snd('stamp'), a[i + 1] + b, .5)
    tx += [dict(a=a[6], b=end, tx=['Liūtui vis tiek'], y=380, size=104, rot=-1.5), dict(a=a[6] + 1.2, b=end, tx=['O koks oras pas tave?'], y=545, size=72, rot=1, red=1)]
    M.music(m[int(p * SR):], 0, .6); return pack('ziema', s, a, end, img, tx, M, br=a[6] + 1.8, bry=1580)
def batai():  # 12
    v = lino('batai'); G = 6.0; L = [(2.75, dict(img='b', cx=170, cy=70, z0=1.32, z=.012, vig=.5)), (3.35, dict(img='b', cx=186, cy=62, z0=1.7, z=.03, vig=.5)), (3.75, dict(img='b', cx=108, z0=1.0, z=.0, hit=1, vig=.35)), (G, dict(img='b', cx=108, z0=1.0, z=.012, vig=.3)), (2.9, dict(img='b', cx=108, z0=1.07, z=.01, vig=.7))]
    s, a, end, img = mont('batai', L, dict(b='../dev/klipai/batai.png')); s[0].update(cx=60, cy=66); s[1].update(cx=74, cy=78)
    for x in s[2:]: x.update(cx=54)
    M = Mix(end); [M.add(frag(v, p, q), t, 1.1, True) for p, q, t in [(0, 2.47, .05), (2.86, 5.93, a[1]), (6.69, 7.21, a[2] + .1), (8.07, 10.08, a[2] + 1.2), (10.88, 11.24, a[4] + .1)]]
    [M.add(snd('tick'), a[3] + q, 1.1) for q in range(6)]; M.add(snd('stamp'), a[2], .9); M.add(snd('stamp'), a[4] + .5, .9); M.music(snd('m_ten2', 4, end + 1), 0, 1.4, .45)
    tx = [dict(a=0, b=a[2], tx=['Jis meluoja.'], y=330, size=112, rot=-1.5, red=1, now=1), dict(a=0, b=a[2], tx=['Rask įrodymą'], y=500, size=84, rot=1, now=1), dict(a=.1, b=a[1], tx=['Kur buvot šį vakarą?'], sub=1, y=1360, size=74), dict(a=a[1], b=a[1] + 1.45, tx=['– Namie.'], sub=1, y=1360, size=84, amber=1), dict(a=a[1] + 1.45, b=a[2], tx=['Nė kojos iš namų', 'nekėliau.'], sub=1, y=1320, size=80, amber=1),
          dict(a=a[2] + .05, b=a[2] + 1.05, tx=['Meluoja.'], y=380, size=130, rot=-2, red=1), dict(a=a[2] + 1.15, b=a[3], tx=['Įrodymas –', 'tiesiai prieš tave.'], sub=1, y=380, size=80), dict(a=a[4], b=end, tx=['Radai?'], y=420, size=140, rot=-2, red=1), dict(a=a[4] + .5, b=end, tx=['Rašyk, kas jį išdavė'], y=640, size=74, rot=1)]
    return pack('batai', s, a, end, img, tx, M, cd=[a[3], a[4]], br=a[4] + .8, bry=880)
def masina():  # 13
    v = lino('masina'); G = 6.0; L = [(3.6, dict(cx=54, cy=130, z0=1.45, dx=0, z=.02, vig=.5)), (3.85, dict(cx=54, cy=96, z0=1.0, z=.008, vig=.4)), (2.4, dict(cx=54, cy=96, z0=1.03, hit=1, vig=.4)), (G, dict(cx=54, cy=130, z0=1.0, z=.02, vig=.3)), (2.9, dict(cx=54, cy=130, z0=1.1, z=.01, vig=.7))]
    s, a, end, img = mont('masina', [(d, dict(o, img='m', snow=40, br=1.5)) for d, o in L], dict(m='../dev/klipai/masina.png'))
    M = Mix(end); [M.add(frag(v, p, q), t, 1.1, True) for p, q, t in [(0, 3.42, .05), (4.43, 8.13, a[1] - .02), (9.13, 10.07, a[2] + .1), (10.82, 11.22, a[2] + 1.4), (12.23, 12.61, a[4] + .1)]]
    [M.add(snd('tick'), a[3] + q, 1.1) for q in range(6)]; M.add(snd('stamp'), a[2], .9); M.add(snd('stamp'), a[4] + .5, .9); M.music(snd('m_ten2', 4, end + 1), 0, 1.4, .45)
    tx = [dict(a=0, b=a[2], tx=['Kuris kaimynas'], y=330, size=88, rot=-1.5, now=1), dict(a=0, b=a[2], tx=['meluoja?'], y=500, size=124, rot=1, red=1, now=1), dict(a=.1, b=a[1], tx=['Keturios mašinos,', 'keturi kaimynai.'], sub=1, y=1500, size=76), dict(a=a[1], b=a[1] + 1.5, tx=['Visi prisiekia:'], sub=1, y=1540, size=78), dict(a=a[1] + 1.5, b=a[2], tx=['nuo vakar nevažiavau', 'niekur.'], sub=1, y=1500, size=78, amber=1),
          dict(a=a[2] + .05, b=a[3], tx=['Vienas meluoja.'], y=380, size=100, rot=-2, red=1), dict(a=a[2] + 1.35, b=a[3], tx=['Kuris?'], y=1560, size=120, rot=1.5), dict(a=a[4], b=end, tx=['Radai?'], y=420, size=140, rot=-2, red=1), dict(a=a[4] + .5, b=end, tx=['1, 2, 3 ar 4 iš kairės?'], y=640, size=70, rot=1)]
    return pack('masina', s, a, end, img, tx, M, cd=[a[3], a[4]], br=a[4] + .8, bry=1540)
def langas():  # 14
    v = lino('langas'); s, a, end, img = mont('langas', [(5.0, dict(k='langas', z=.035, oy=0, vig=.5)), (1.5, dict(black=1))]); M = Mix(end)
    [M.add(frag(v, p, q), t, 1.15, True) for p, q, t in [(0, 1.5, .05), (2.76, 3.59, 2.0), (5.24, 6.19, 5.0)]]
    M.music(snd(RAW + 'amb_wind.wav', 0, 5), 0, .9, .8, fout=.1); [M.add(snd(RAW + 'heart.wav', 0, 1.2), x, .8) for x in (1.3, 2.5, 3.5)]; M.add(snd('click'), 4.55, 1.6)
    tx = [dict(a=0, b=1.75, tx=['Žiūrėk į tą langą'], y=400, size=92, rot=-1.5, red=1, now=1), dict(a=2.0, b=4.4, tx=['Nemirksėk'], y=400, size=108, rot=1), dict(a=5.0, b=end, tx=['Jis tave pamatė.'], sub=1, y=900, size=96)]
    return pack('langas', s, a, end, img, tx, M)
def vokas():  # 5 – iš Beno įrašo (tools/dev/trailer/virsmas/vokas/gaminti.py)
    s, a, end, img = mont('vokas', [(2.2, dict(slot='v_a', what=['pirštai ant voko krašto'])), (2.6, dict(k='telefonas', z=.03, hit=1)), (4.05, dict(slot='v_c', what=['plėšiamas vokas, su garsu'])), (3.7, dict(slot='v_d', what=['lapas virsta žaidimu']))]); M = Mix(end); G = KD + 'v_garsas.wav'
    def g(ss, t, fi=.03, fo=.12): x = snd(G, ss, t); n, k = int(fi * SR), int(fo * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; return x
    M.add(g(4.35, 1.95), .1, 1.5); M.add(snd(RAW + 'ev_phone.wav', 0, 2.5), a[1], 1.05); M.music(snd(RAW + 'amb_wind.wav', 0, 5), 0, .42, 1); M.add(g(8.0, 4.35, .02, .3), a[2], 1.7)
    M.add(g(15.62, .95, .05, .3), a[3] - .25, 1.3); M.add(g(24.7, .8, .05, .3), a[3] + .05, 1.6); M.add(virsmo_garsas(), a[3] + .68, 1.0); M.add(snd('stamp'), a[3] + 2.0, .85); M.add(snd('amb_room', 0, 3.7) if os.path.exists(SND + 'amb_room.mp3') else snd('amb_wind', 0, 3.7), a[3], .22)
    tx = [dict(a=0, b=a[1], tx=['Šito plėšti'], y=1330, size=100, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['dar negalima'], y=1490, size=100, rot=1, red=1, now=1), dict(a=a[1] + .9, b=a[2], tx=['Dabar galima'], y=400, size=108, rot=-1.5), dict(a=a[2] + .25, b=a[2] + 1.5, tx=['Klausyk.'], sub=1, y=1500, size=92), dict(a=a[3] + 2.0, b=end, tx=['Byla'], y=1400, size=120, rot=-1.5), dict(a=a[3] + 2.0, b=end, tx=['atversta.'], y=1570, size=120, rot=1, red=1)]
    return pack('vokas', s, a, end, img, tx, M)
def popierius():  # 6
    m = snd(RAW + 'radio1.mp3', 8, 50); b, p = beat(m, 110, 126); s, a, end, img = mont('popierius', [(4 * b, dict(slot=1, what=['vokai krenta ant stalo'])), (6 * b, dict(slot=3, what=['ranka verčia lapų krūvą'])), (4 * b, dict(slot=1, what=['paskutinis vokas'], ss=7)), (4 * b, dict(faces=1, step=b / 2)), (4.9, dict(k='vokas'))]); M = Mix(end); [M.add(snd('stamp'), x, .8) for x in a]
    [M.add(snd('page'), a[1] + q * b / 2, .8) for q in range(10)]; M.music(m[int(p * SR):], 0, .5); M.add(snd('click'), a[4] + 4.2, 1.5)
    tx = [dict(a=0, b=a[1], tx=['Kiek popieriaus reikia'], y=330, size=72, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['nusikaltimui?'], y=480, size=108, rot=1, red=1, now=1), dict(a=a[1], b=a[2], count=114, cd=2.2, suf=' lapų', y=400, size=120), dict(a=a[2], b=a[3], count=20, cd=1.0, suf=' vokų', y=400, size=120, red=1), dict(a=a[3], b=a[4], tx=['Per 1000', 'įgarsintų replikų'], y=1330, size=88, rot=-1.5), dict(a=a[4] + .1, b=end, tx=['Ir du žmonės,'], y=330, size=88, rot=-1), dict(a=a[4] + 1.4, b=end, tx=['kurie nežino, kas kaltas'], y=480, size=68, rot=1, red=1)]
    return pack('popierius', s, a, end, img, tx, M)
def filmas():  # 7
    v = lino('filmas'); s, a, end, img = mont('filmas', [(2.7, dict(slot=4, what=['lempa užsidega virš voko'])), (2.3, dict(k='liutas', z=.05)), (1.5, dict(faces=1, step=.375)), (2.6, dict(slot=6, what=['plėšiamas vokas'], ss=1)), (2.3, dict(slot=10, what=['ranka rodo į ekraną'])), (2.6, dict(slot=5, what=['stalas ir televizorius']))]); M = Mix(end)
    [M.add(frag(v, p, q), t, 1.1, True) for p, q, t in [(.3, 2.74, .1), (3.78, 5.53, a[1] + 1.35), (6.04, 8.25, a[3] + .15), (9.53, 10.39, a[4] + .1), (11.28, 12.0, a[4] + 1.25)]]
    M.add(snd('click'), .05, 1.3); M.add(snd('envelope'), a[3] + .2, 1); M.add(snd('stamp'), a[4] + 1.2, .8); M.add(snd('reveal'), a[5] - .3, .5); M.music(snd(ROOT + '/tools/dev/trailer/music.mp3', 24, end + 1), 0, .9, .45, fout=1)
    tx = [dict(a=0, b=a[1], tx=['Vietoj filmo šįvakar –'], y=330, size=74, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['byla'], y=535, size=150, rot=1.5, red=1, now=1), dict(a=a[1] + .2, b=a[2], tx=['Kaunas, 1994-ieji'], y=400, size=84, rot=-1), dict(a=a[2], b=a[3], tx=['Įtariamieji – televizoriuje'], y=1330, size=66, rot=-1), dict(a=a[3], b=a[4], tx=['Įkalčiai – ant stalo'], y=400, size=78, rot=1), dict(a=a[4], b=a[5], tx=['Kaltas –'], y=330, size=100, rot=-1.5), dict(a=a[4] + 1.2, b=a[5], tx=['kažkur čia'], y=500, size=108, rot=1, red=1)]
    return pack('filmas', s, a, end, img, tx, M, br=a[5] + .3, bry=1400)
def kartu():  # 8
    s, a, end, img = mont('kartu', [(2.4, dict(slot=8, what=['dvi rankos rašo ant lapelių'])), (3.0, dict(faces=1, step=.5)), (2.2, dict(slot=8, what=['lapeliai apverčiami'], ss=8)), (2.4, dict(k='langas', ss=2.6, z=.04))]); M = Mix(end)
    [M.add(snd('tick'), a[1] + q, 1.3) for q in range(3)]; M.add(snd('stamp'), a[2], .9); M.add(snd('click'), a[3] + 1.95, 1.4); M.music(snd('m_ten2', 4, end + 1), 0, 1.5, .5); M.add(snd('page'), a[2] + .1, 1)
    tx = [dict(a=0, b=a[1], tx=['Kas kaltas?'], y=330, size=120, rot=-1.5, red=1, now=1), dict(a=0, b=a[1], tx=['Rašom nežiūrėdami'], y=490, size=78, rot=1, now=1)] + [dict(a=a[1] + q, b=a[1] + q + 1, tx=[str(3 - q)], y=1330, size=170, rot=(-1) ** q * 2) for q in range(3)] + [dict(a=a[2], b=a[3], tx=['Sutapo?'], y=400, size=130, rot=-1.5, red=1), dict(a=a[3], b=end, tx=['Spėk komentaruose'], y=400, size=84, rot=1)]
    return pack('kartu', s, a, end, img, tx, M)
def klausimas():  # 9
    s, a, end, img = mont('klausimas', [(2.4, dict(slot=9, what=['ranka su pulteliu'])), (3.2, dict(faces=1, step0=.55)), (3.0, dict(slot=9, what=['pirštas leidžiasi ant mygtuko'], ss=6)), (1.7, dict(black=1))]); M = Mix(end); h = snd(RAW + 'heart.wav', 0, 1.2); t = .1; g = 1.0
    while t < a[3] - .3: M.add(h, t, 1.0); t += g; g = max(.55, g * .93)
    M.music(snd('m_ten2', 4, a[3]), 0, 1.3, .5, fout=.05); M.add(snd('click'), a[3] - .02, 1.8)
    tx = [dict(a=0, b=a[1], tx=['Liko vienas'], y=330, size=100, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['mygtukas'], y=490, size=124, rot=1, red=1, now=1), dict(a=a[1], b=a[2], tx=['Jei suklysim,', 'kaltas liks laisvas'], y=1320, size=76, rot=-1), dict(a=a[2] + .1, b=a[2] + 1.2, tx=['– Tikrai?'], sub=1, y=400, size=92), dict(a=a[2] + 1.3, b=a[3], tx=['– Ne. Bet spausk.'], sub=1, y=400, size=92, amber=1), dict(a=a[3] + .45, b=end, tx=['Paspaudėm.'], sub=1, y=930, size=104)]
    return pack('klausimas', s, a, end, img, tx, M)
def suzaistum():  # 10
    s, a, end, img = mont('suzaistum', [(2.8, dict(slot=11, what=['stalas po žaidimo'])), (1.4, dict(k='telefonas', ss=1)), (1.4, dict(k='liutas', ss=1)), (1.4, dict(slot=9, what=['ranka su pulteliu'], ss=2)), (4.9, dict(k='vokas', z=.02))]); M = Mix(end); [M.add(snd('stamp'), x, .7) for x in a[1:]]
    M.music(snd(ROOT + '/tools/dev/trailer/music.mp3', 10, end + 1), 0, 1, .5, fout=.8); M.add(snd('click'), a[4] + 4.2, 1.4)
    tx = [dict(a=0, b=a[1], tx=['Sukūriau žaidimą dviem.'], y=330, size=70, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['Štai kas liko'], y=480, size=104, rot=1, red=1, now=1), dict(a=a[1], b=a[2], tx=['5 bylos'], y=400, size=130, rot=-1.5), dict(a=a[2], b=a[3], tx=['1 žiema'], y=400, size=130, rot=1.5), dict(a=a[3], b=a[4], tx=['1994-ieji'], y=400, size=130, rot=-1.5), dict(a=a[4], b=end, tx=['Ar parodyti ir kitiems?'], y=330, size=72, rot=-1), dict(a=a[4] + 1.6, b=end, tx=['Rašyk BYLA'], y=490, size=112, rot=1, red=1)]
    return pack('suzaistum', s, a, end, img, tx, M)
def dabar():  # 15 – „Tada ir dabar“
    m = snd(RAW + 'radio1.mp3', 8, 50); b, p = beat(m, 110, 126); H = 4 * b; P3 = [('lm_karo', 283, 12, 'Karo muziejaus liūtas'), ('lm_soboras', 175, 13, 'Soboras'), ('lm_prisikelimo', 205, 14, 'Prisikėlimo bažnyčia')]; L = []
    for i, (n, cx, k, w) in enumerate(P3): L += [(H, dict(img=n if i else 'karo', cx=cx if i else 274, cy=96 if i else 108, z0=1.06 if i else 1.18, z=.03, snow=60, hit=1)), (H, dict(slot=k, what=[w, 'ta pati vieta, tas pats kampas'], hit=1))]
    L += [(5 * b, dict(k='liutas', ss=.2, z=.03, hit=1))]; s, a, end, img = mont('dabar', L, dict(karo='../dev/lm2/karo_1.png', **{x[0]: S + x[0] + '.webp' for x in P3[1:]})); M = Mix(end); [M.add(snd('shutter' if i % 2 else 'stamp'), x, .9) for i, x in enumerate(a)]; M.music(m[int(p * SR):], 0, .55); tx = [dict(a=0, b=a[1], tx=['Atkūriau 1994-ųjų', 'Kauną'], y=330, size=84, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['Sutampa?'], y=620, size=116, rot=1, red=1, now=1)]
    for i in range(3): tx += ([dict(a=a[2 * i], b=a[2 * i + 1], tx=['1994'], y=1420, size=140, rot=-1.5)] if i else []) + [dict(a=a[2 * i + 1], b=a[2 * i + 2], tx=['Dabar'], y=400, size=130, rot=1.5, red=1)]
    tx += [dict(a=a[6], b=end, tx=['Kurią vietą', 'atkurti kitą?'], y=360, size=92, rot=-1.5, red=1)]; return pack('dabar', s, a, end, img, tx, M, br=a[6] + .8, bry=1540)
VARDAI = dict(treileris='0_Treileris', liudytojai='1_Kuriuo_netiki', metai='2_Ar_atsimeni_1994', radijas='3_1994_radijas', kaunas='4_Kiek_Kauno_vietu', vokas='5_Voko_garsas', popierius='6_Kiek_popieriaus', filmas='7_Vietoj_filmo', kartu='8_Rasom_vienu_metu', klausimas='9_Paskutinis_klausimas', suzaistum='10_Ar_suzaistum', ziema='11_Kauno_ziema', batai='12_Jis_meluoja', masina='13_Kuris_kaimynas', langas='14_Langas', dabar='15_Tada_ir_dabar')
def render(name, foto):
    from playwright.sync_api import sync_playwright
    d, end, M = globals()[name](); n = int(end * 30); os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files']); pg = b.new_page(); pg.on('pageerror', lambda e: print('KLAIDA', e)); pg.goto('file://' + ROOT + '/tools/reels/scena.html')
        pg.evaluate('d=>start(d)', d)
        if foto:
            ts = sorted({round(x + o, 2) for x in d['t'] for o in (.4, 1.9)} | {0.0}); ts = [x for x in ts if x < end][:16]
            from PIL import Image; import io
            W = Image.new('RGB', (8 * 270, ((len(ts) + 7) // 8) * 480))
            for i, x in enumerate(ts): W.paste(Image.open(io.BytesIO(base64.b64decode(pg.evaluate('t=>frame(t)', x)))).resize((270, 480)), ((i % 8) * 270, (i // 8) * 480))
            W.save(f'/tmp/rl_{name}.jpg', quality=88); print(name, round(end, 1), 's', [round(x, 2) for x in d['t']]); b.close(); return
        M.a = M.a[:int(end * SR)]; raw = f'/tmp/{name}.f32'; (np.tanh(M.a * .9) / .9).astype(np.float32).tofile(raw); tmp = f'/tmp/{name}_v.mp4'
        if '--garsas' in sys.argv: b.close(); n = 0  # tik garsas, vaizdas iš paskutinio karto
        ff = None if not n else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', tmp], stdin=subprocess.PIPE)
        for i in range(n): ff.stdin.write(base64.b64decode(pg.evaluate('t=>frame(t)', i / 30)))
        if ff: ff.stdin.close(); assert ff.wait() == 0; b.close()
    o = OUT + 'Reels_' + VARDAI[name] + ('_juodrastis' if any('slot' in x and 'dir' not in x for x in d.get('shots', [])) else '') + '.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-2,aresample=48000,alimiter=limit=0.74:attack=1:release=60:level=false', '-ar', str(SR), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', o], check=True); print(o, round(end, 1), 's', round(os.path.getsize(o) / 1e6, 1), 'MB')
if __name__ == '__main__':
    foto = '--foto' in sys.argv; [render(x, foto) for x in ([a for a in sys.argv[1:] if a[0] != '-'] or ['metai', 'kaunas', 'radijas', 'liudytojai'])]
