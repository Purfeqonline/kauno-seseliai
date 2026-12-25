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
    it = [dict(img='lm_soboras', cam=dict(cx=175), tx=['Soboras'], size=104), dict(img='lm_prisikelimo', cam=dict(cx=205), tx=['Prisikėlimo bažnyčia'], size=72, y=1180, po=['1994 m. – apleista', 'radijo gamykla'], ilgiau=2), dict(img='lm_karo', cam=dict(cx=258, dx=5), y=640, tx=['Karo muziejus'], size=92), dict(img='lm_romuva', cam=dict(cx=188), tx=['„Romuva“'], size=104), dict(img='lm_hale', cam=dict(cx=96, dx=4), y=560, tx=['Sporto halė'], size=96), dict(img='lm_pazaislis', cam=dict(cx=196, dx=3), tx=['Pažaislis'], size=104)]
    t = [0, 4 * b]; [t.append(t[-1] + (5 + o.get('ilgiau', 0)) * b) for o in it]; end = t[-1] + 5 * b; M = Mix(end); G = 3 * b
    for i, x in enumerate(t[1:-1]):
        M.add(snd('stamp'), x + G - .02, .9)
        for q in range(3): M.add(snd('tick'), x + q * b, .9)
    [M.add(snd('tick'), q * b / 2, .75) for q in range(8)]; M.add(snd('stamp'), 0, .8); M.add(snd('stamp'), t[1] - .01, .6); M.add(snd('stamp'), t[-1], .8); M.add(snd('stamp'), t[-1] + .5, .5); M.music(m[int(p * SR):], 0, .55)
    return dict(id='kaunas', img={**{o['img']: S + o['img'] + '.webp' for o in it}, 'panorama': S + 'k_c1_intro.webp'}, items=it, t=t, beat=b, guess=G), end, M
FR = dict(r01=[(0, 'Valome kilimus!'), (1.33, 'Paimame, išvalome, parvežame.'), (3.61, 'Kartais net tą patį.')], r02=[(0, 'Videonuoma „Kasetė“!'), (1.96, 'Šimtas filmų, vienas įgarsintojas.'), (4.53, 'Prašome grąžinti atsuktas!')], r07=[(0, 'Vairavimo kursai „Pirma pavara“.'), (2.18, 'Išmokysime važiuoti.'), (3.38, 'Statyti automobilį –'), (4.88, 'atskira kaina.')])
def radijas():
    from prompts.radijas import R
    AF = 'highpass=f=220,lowpass=f=5200,equalizer=f=1500:t=q:w=0.9:g=4,' + VOICE; ks = ['r01', 'r02', 'r07']; seg = [dict(hook=1, dial=.12)]; t = [0]; T = 1.9; pos = []; dials = [.12, .38, .66, .9]
    rng = np.random.default_rng(3); M = Mix(60)
    noise = lambda s: (np.convolve(rng.normal(0, 1, int(s * SR)), np.ones(5) / 5, 'same')[:, None] * np.array([1, 1]) * .16 * (.6 + .4 * np.sin(np.linspace(0, 60 * s, int(s * SR))))[:, None]).astype(np.float32)
    songs = [snd(RAW + 'radio6.mp3', 12, 8), snd(RAW + 'radio3.mp3', 20, 8), snd(RAW + 'radio7.mp3', 20, 8)]
    M.music(songs[0], 0, .45, fout=.05) if False else M.add(songs[0][:int(.95 * SR)], 0, .55); M.add(noise(.95), .95, .55); M.add(snd('stamp'), .94, .8); M.add(ef('click', .7), 0, .8)
    for i, k in enumerate(ks):
        seg.append(dict(tune=1, dial0=dials[i], dial=dials[i + 1])); t.append(T); M.add(noise(.42), T, 1); T += .42
        v = snd('rx_' + k, af=AF); L = [[round(.05 + x, 2), y] for x, y in FR[k]]  # frazių pradžios išmatuotos („Whisper“)
        for q in L[-(1 if k != 'r07' else 2):]: q.append(1)
        seg.append(dict(n=i + 1, dial=dials[i + 1], sub=L)); t.append(T); M.add(ef('click', .7), T, 1.0); M.add(v, T + .05, 1, True); T += dur(v) + .12
    seg.append(dict(end=1, dial=.9)); t.append(T); M.add(snd('stamp'), T, .7); M.add(snd('stamp'), T + .3, .9); M.add(songs[1][:int(2.7 * SR)], T, .42); end = T + 2.7
    M.a = M.a[:int(end * SR)]; a = np.abs(M.a.mean(1)); h = SR // 30; amp = a[:len(a) // h * h].reshape(-1, h).mean(1); amp = np.clip(amp / (np.percentile(amp, 92) + 1e-6), 0, 1)
    return dict(id='radijas', img=dict(stalas='stalas.png'), seg=seg, t=t, amp=[round(float(x), 2) for x in amp]), end, M
def liudytojai():  # 1 – keturi kalba lūpomis; frazių pradžios išmatuotos („Whisper“), todėl titrai eina kartu su balsu
    P = '../../zaidimas/img/p/'; W = [('rasa', '14nx99w', [(0, 'Sveiki…'), (.95, 'Per dvidešimt metų'), (1.75, 'čia nieko panašaus nebuvo.'), (3.76, 'Niekada!')], 'Salės administratorė', 'nervous'), ('minde', '1c2fv4q', [(0, 'Nu, labas.'), (.74, 'Aš čia tik prie šviesų dirbu,'), (2.17, 'nieko nežinau, rimtai.')], 'Scenos technikas', 'nervous'), ('tomas', 'szqgn3', [(0, 'Pagaliau.'), (1.5, 'Gal kas nors paaiškins,'), (2.55, 'kodėl mane čia laiko'), (3.5, 'kaip nusikaltėlį?')], 'Smuikininkės buvęs vyras', 'angry'), ('paulius', 'dttjel', [(0, 'Klauskite, ką tik norite.'), (1.67, 'Labiausiai noriu,'), (2.6, 'kad tas smuikas grįžtų.')], 'Pianistas', 'calm')]
    it = []; t = [0, 2.1]; img = {}; M = Mix(60); M.add(bum(1.8), 0, .9); M.add(snd('stamp'), .29, .9); sh = [dict(t=0)]
    for pid, k, tx, nm, emo in W:
        v = snd('v_' + k, af='atempo=1.08,' + VOICE); d = dur(v) + .18; M.add(v, t[-1] + .15, 1.1, True); M.add(rl('fotik', .6, .4), t[-1], .9); M.add(snd('stamp'), t[-1] + .10, .4)
        it.append(dict(id=pid, nm=[nm], sub=[[round(.15 + x / 1.08, 3), y] for x, y in tx], top=.02)); sh.append(dict(kalba(pid, np.pad(v, ((int(.15 * SR), 0), (0, 0))), d), t=round(t[-1], 4))); t.append(t[-1] + d)
        img[pid] = P + f'{pid}_{emo}.webp'; img.update({pid + '_b': P + f'{pid}_{emo}_b.webp'} if os.path.exists(f'{ROOT}/zaidimas/img/p/{pid}_{emo}_b.webp') else {})
    end = t[-1] + 2.9; M.a = M.a[:int(end * SR)]; M.v = M.v[:len(M.a)]; M.add(snd('stamp'), t[-1], .9); M.add(snd('stamp'), t[-1] + .39, .6); M.music(snd('m_ten2', 4, end + 1), 0, 1.5, .45); sh.append(dict(t=round(t[-1], 4)))
    return dict(id='liudytojai', img=img, items=it, t=t, shots=sh), end, M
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
    M.add(snd(T + 'ziebt_r.wav'), 0, 1.0); M.add(snd(T + 'ziebt.wav'), a[10], .8); M.add(snd('reveal'), a[4], .7); M.add(snd('envelope'), a[7] + .1, 1.0); M.add(virsmo_garsas(), a[7] + .56, 1.25); M.v[int((a[7] + .6) * SR):int((a[7] + 1.75) * SR)] = .7
    for q in range(4): M.add(rl('fotik', .5, .3), a[6] + q * .6, .9)
    M.add(snd('stamp'), a[6] + .02, .8); M.add(snd('sting'), a[8] - .03, .35); M.add(snd('reveal'), a[10] + 1.5, .55); [M.add(svyst(d, 1, True), a[i] - d + .01, .45) for i, d in ((1, .34), (2, .26), (3, .30), (5, .38), (7, .30), (9, .40))]; [M.add(bum(1.0, 1), a[i] - .005, g) for i, g in ((1, .55), (3, .45), (4, .8), (5, .4), (7, .55), (9, .5))]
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
def batai():  # 12 – batai sausi (klaidina), o ant radiatoriaus džiūsta šlapios pirštinės (tools/dev/klipai/misles/piesti.py)
    v = lino('batai'); G = 8.0; L = [(2.75, dict(cx=60, cy=66, z0=1.32, z=.012, vig=.5)), (3.35, dict(cx=70, cy=84, z0=1.55, z=.03, vig=.45)), (3.75, dict(cx=54, z0=1.0, z=.0, hit=1, vig=.3)), (G, dict(cx=60, cy=104, z0=1.0, z=.05, vig=.2)), (2.9, dict(cx=54, z0=1.05, z=.01, vig=.6))]
    s, a, end, img = mont('batai', [(d, dict(o, img='b', br=1.42)) for d, o in L], dict(b='../dev/klipai/misles/batai2.png'))
    M = Mix(end); [M.add(frag(v, p, q), t, 1.1, True) for p, q, t in [(0, 2.47, .05), (2.86, 5.93, a[1]), (6.69, 7.21, a[2] + .1), (8.07, 10.08, a[2] + 1.2), (10.88, 11.24, a[4] + .1)]]
    [M.add(snd('tick'), a[3] + q, 1.1) for q in range(int(G))]; M.add(snd('stamp'), a[2], .9); M.add(snd('stamp'), a[4] - .01, .9); M.add(snd('stamp'), a[4] + .5, .6); M.music(snd('m_ten2', 4, end + 1), 0, 1.4, .45)
    tx = [dict(a=0, b=a[2], tx=['Jis meluoja.'], y=330, size=112, rot=-1.5, red=1, now=1), dict(a=0, b=a[2], tx=['Rask įrodymą'], y=500, size=84, rot=1, now=1), dict(a=.1, b=a[1], tx=['Kur buvot šį vakarą?'], sub=1, y=1560, size=74), dict(a=a[1], b=a[1] + 1.45, tx=['– Namie.'], sub=1, y=1560, size=84, amber=1), dict(a=a[1] + 1.45, b=a[2], tx=['Nė kojos iš namų', 'nekėliau.'], sub=1, y=1520, size=80, amber=1),
          dict(a=a[2] + .05, b=a[2] + 1.05, tx=['Meluoja.'], y=380, size=130, rot=-2, red=1), dict(a=a[2] + 1.15, b=a[3], tx=['Įrodymas –', 'tiesiai prieš tave.'], sub=1, y=330, size=80), dict(a=a[4], b=end, tx=['Radai?'], y=420, size=140, rot=-2, red=1), dict(a=a[4] + .5, b=end, tx=['Rašyk, kas jį išdavė'], y=640, size=74, rot=1)]
    return pack('batai', s, a, end, img, tx, M, cd=[a[3], a[4]], br=a[4] + .8, bry=1560)
def masina():  # 13 – kiekviena mašina kuo nors įtartina, važiavo tik viena
    v = lino('masina'); G = 8.0; L = [(3.6, dict(cx=54, cy=134, z0=1.35, dx=0, z=.02, vig=.5)), (3.85, dict(cx=54, cy=96, z0=1.0, z=.008, vig=.4)), (2.4, dict(cx=54, cy=96, z0=1.03, hit=1, vig=.4)), (G, dict(cx=31, cy=137, dx=5.75, z0=1.72, z=0, vig=.2)), (2.9, dict(cx=54, cy=130, z0=1.06, z=.01, vig=.55))]
    s, a, end, img = mont('masina', [(d, dict(o, img='m', snow=40, br=1.24)) for d, o in L], dict(m='../dev/klipai/misles/masina2.png')); s[3]['snow'] = 16
    M = Mix(end); [M.add(frag(v, p, q), t, 1.1, True) for p, q, t in [(0, 3.42, .05), (4.43, 8.13, a[1] - .02), (9.13, 10.07, a[2] + .1), (10.82, 11.22, a[2] + 1.4), (12.23, 12.61, a[4] + .1)]]
    [M.add(snd('tick'), a[3] + q, 1.1) for q in range(int(G))]; M.add(snd('stamp'), a[2], .9); M.add(snd('stamp'), a[4] - .01, .9); M.add(snd('stamp'), a[4] + .5, .6); M.music(snd('m_ten2', 4, end + 1), 0, 1.4, .45)
    tx = [dict(a=0, b=a[2], tx=['Kuris kaimynas'], y=330, size=88, rot=-1.5, now=1), dict(a=0, b=a[2], tx=['meluoja?'], y=500, size=124, rot=1, red=1, now=1), dict(a=.1, b=a[1], tx=['Keturios mašinos,', 'keturi kaimynai.'], sub=1, y=1560, size=76), dict(a=a[1], b=a[1] + 1.5, tx=['Visi prisiekia:'], sub=1, y=1640, size=78), dict(a=a[1] + 1.5, b=a[2], tx=['nuo vakar nevažiavau', 'niekur.'], sub=1, y=1600, size=78, amber=1),
          dict(a=a[2] + .05, b=a[3], tx=['Vienas meluoja.'], y=380, size=100, rot=-2, red=1), dict(a=a[2] + 1.35, b=a[3], tx=['Kuris?'], y=560, size=120, rot=1.5), dict(a=a[4], b=end, tx=['Radai?'], y=420, size=140, rot=-2, red=1), dict(a=a[4] + .5, b=end, tx=['1, 2, 3 ar 4? Ir kodėl?'], y=640, size=70, rot=1)]
    return pack('masina', s, a, end, img, tx, M, cd=[a[3], a[4]], br=a[4] + .8, bry=1700)
def langas():  # 14
    v = lino('langas'); s, a, end, img = mont('langas', [(5.0, dict(k='langas', z=.035, oy=0, vig=.5)), (1.5, dict(black=1))]); M = Mix(end)
    [M.add(frag(v, p, q), t, 1.15, True) for p, q, t in [(0, 1.5, .05), (2.76, 3.59, 2.0), (5.24, 6.19, 5.0)]]
    M.music(snd(RAW + 'amb_wind.wav', 0, 5), 0, .9, .8, fout=.1); [M.add(snd(RAW + 'heart.wav', 0, 1.2), x, .8) for x in (1.3, 2.5, 3.5)]; M.add(ef('click', .7), 4.27, 1.8)
    tx = [dict(a=0, b=1.75, tx=['Žiūrėk į tą langą'], y=400, size=92, rot=-1.5, red=1, now=1), dict(a=2.0, b=4.4, tx=['Nemirksėk'], y=400, size=108, rot=1), dict(a=5.0, b=end, tx=['Jis tave pamatė.'], sub=1, y=900, size=96)]
    return pack('langas', s, a, end, img, tx, M)
def dalys(k): return snd(RAW + f'rb_{k}.mp3', af='highpass=f=70,' + VOICE)
def is_laiku(L):  # (trukmė s, kadras) → kadrai, pradžios, pabaiga
    s = []; t = 0
    for d, o in L: s.append(dict(o, t=round(t, 4))); t += d
    return s, [x['t'] for x in s], t
VEID = {k: '../../zaidimas/img/p/' + v + '.webp' for k, v in dict(rasa='rasa_nervous', minde='minde_nervous', tomas='tomas_angry', paulius='paulius_calm').items()}
def J1(a, b, tx, y, size, rot=0, red=0, **k): return dict(a=a, b=b, tx=[tx] if isinstance(tx, str) else tx, y=y, size=size, rot=rot, red=red, **k)
def popierius():  # 6 – vokai krenta, krūva virsta pikseliais ir sprogsta audra; replikas sako patys veikėjai
    B = .6894; v = dalys('popierius'); vk = dict(cam=[[0, 540, 850, 840], [9, 540, 850, 780]], W=1080, br=1.35, vig=.2, pad='#000'); sn = [('erna', 'jp0s1j', 0, 1.12, 'Ojojoj…'), ('tomas', 'szqgn3', 0, .66, 'Pagaliau.'), ('minde', '1c2fv4q', 0, .62, 'Nu, labas.'), ('rasa', '14nx99w', .27, 1.0, 'Sveiki…')]; G = [balsas(k, x, y, 1.0) for _, k, x, y, _ in sn]; H = 4 * B
    L = [(H, tk('vokai', [[0, 40], [H, 400]], **vk)), (H, tk('daug1', [[0, 60], [H, 150]], vig=.2)), (3 * B, tk('v_kruva', [[0, 8], [3 * B, 70]], vig=.2)), (5 * B, tk('k_audra', [[0, 12], [1.0, 46], [5 * B, 151]], vig=.25))]; d = [max(B, dur(g) + .16) for g in G]; L += [(x, dict(kalba(n[0], np.pad(g, ((int(.05 * SR), 0), (0, 0))), x), hit=1, z=.03)) for n, g, x in zip(sn, G, d)] + [(5.0, dict(k_vokas(), z=.012))]
    s, a, end = is_laiku(L); M = Mix(end); mus = snd(RAW + 'rl_noir2.mp3', 10.036 - a[1], end + 1); mus[:int(a[1] * SR)] *= 1.6; [M.add(frag(v, p, q), t, g, True) for p, q, t, g in [(0, 2.2, .10, 1.2), (3.58, 5.18, a[1] + .12, 1.2), (5.96, 7.05, a[2] + .10, 1.45), (7.27, 9.25, a[3] + 1.42, 1.6), (9.82, 12.33, a[8] + .15, 1.2)]]; [M.add(g, x + .05, 1.15, True) for g, x in zip(G, a[4:8])]
    M.music(mus, 0, .55, .36, fin=.05, fout=1.2)
    for n, t in enumerate((.14, .58, .93, 1.46, 1.75, 2.22)): M.add(rl('pliaukst', .35, .2), t, (.9, .6, .75)[n % 3])  # tikri voko nukritimo momentai įraše
    M.add(bum(1.5), a[1], .9); M.add(ef('page'), a[1] + .15, .8); M.add(ef('page'), a[1] + 1.3, .6); M.add(rl('tel_zemyn', .5, .3), a[2] - .01, .8); w = a[2] + .95 - 7 / 30; M.add(virsmo_garsas(), w - .08, .8); e = a[3] + 1.0; M.add(svyst(.9, 1, True), e - .88, .8); M.add(bum(1.6), e, .95); M.add(fonas(RAW + 'rl_audra.wav', a[4] - e + .1, .75, .05, .1), e); M.add(fonas(RAW + 'amb_blizzard.wav', a[4] - e + .1, .3, .05, .1), e)
    [(M.add(svyst(.30, 1, True), x - .285, .7), M.add(bum(.6), x - .005, .45)) for x in a[4:8]]; M.add(bum(1.2), a[8], .7); M.add(fonas(RAW + 'amb_wind.wav', 4.4, .5), a[8]); M.add(ef('click', .7), a[8] + LEMPA, 1.7)
    tx = [J1(0, a[1], 'Kiek popieriaus reikia', 330, 72, -1.5, now=1), J1(0, a[1], 'nusikaltimui?', 480, 108, 1, 1, now=1), dict(a=a[1], b=a[2], count=114, cd=1.6, suf=' lapų', y=400, size=130, rot=-1), J1(a[2] + .08, a[3] + 1.3, '20 vokų', 400, 130, 1, 1), J1(a[3] + 1.42, a[4], 'Tūkstantis replikų', 400, 88, -1)] + [dict(a=x + .05, b=y, tx=['– ' + n[4]], sub=1, y=1480, size=96, amber=1) for n, x, y in zip(sn, a[4:8], a[5:9])] + [J1(a[8] + .15, end, 'Ir du žmonės,', 330, 88, -1), J1(a[8] + 1.15, end, 'kurie nežino, kas kaltas', 480, 68, 1, 1)]
    return dict(id='montazas', img={}, shots=s, txt=tx, t=a, end=end), end, M
LEMPA = 4.38  # klipe „vokas“ lempa užgęsta (išmatuota iš vaizdo)
def k_vokas(ss=0): return klip('vokas', 0, KL + 'vokas.mp4', ss, 5.04 - ss)
def filmas():  # 7 – iš televizoriaus į kambarį įsiveržia pūga, siena pavirsta 1994-ųjų gatve
    B = .6004; v = lino('filmas'); X = 2.1; s, a, end = is_laiku([(8 * B, tk('k_puga', [[0, 1], [X - .02, 12], [X + .9, 62], [8 * B, 150]], vig=.2)), (4 * B, tk('rodo', [[0, 16], [4 * B, 16 + 4 * B * 30]], cam=[[0, 620, 1000, 1100], [4 * B, 600, 900, 960]], W=1620, vig=.35)), (4 * B, tk('daug1', [[0, 96], [4 * B, 163]], vig=.2)), (5 * B, dict(rik=[[0, -1, 0], [.12, 0, 1], [.55, 0, 0], [.55, 1, 1], [.98, 1, 0], [.98, 2, 1], [1.41, 2, 0], [1.41, 3, 1], [1.84, -1, 1]], veidai=['rasa', 'minde', 'tomas', 'paulius'], vig=.2)), (6 * B, tk('v_sofa', [[0, 8], [6 * B, 116]], vig=.15))]); M = Mix(end)
    [M.add(frag(v, p, q), t, 1.15, True) for p, q, t in [(.3, 2.74, .05), (3.78, 5.53, a[1] + .12), (6.04, 8.25, a[2] + .10), (9.53, 10.39, a[3] + .60), (11.28, 12.0, a[3] + 1.90)]]
    mus = snd(RAW + 'rl_noir1.mp3', 48.064 - X, end + 1); M.music(mus, 0, .62, .36, fin=.05, fout=1.2); M.add(rl('tv', 1.6, .6, lim=.2), X - 1.7, .8); M.add(svyst(.8, 1, True), X - .78, .9); M.add(bum(2.6), X, 1.15); M.add(fonas(RAW + 'amb_blizzard.wav', a[1] - X, 1.5, .03, .5), X); M.add(svyst(.35, 1, True), a[1] - .33, .6); M.add(bum(1.6), a[1] + (37 - 16) / 30, .8); M.add(ef('page'), a[2] + .02, 1.0); M.add(rl('tel_zemyn', .5, .3), a[3] + .01, .8)
    [M.add(rl('uzraktas', .5, .3), a[3] + x + .04, .75) for x in (.12, .55, .98, 1.41)]; M.add(bum(1.8), a[3] + 1.84, 1.0); M.add(virsmo_garsas(), a[4] + .30, 1.2); M.add(fonas(RAW + 'amb_wind.wav', end - a[4], .5), a[4])
    tx = [J1(0, X + .02, 'Vietoj filmo', 330, 104, -1.5, now=1), J1(1.55, X + .02, 'šįvakar –', 480, 104, 1), J1(X + .02, a[1], 'BYLA', 400, 220, -2, 1), J1(a[1] + .12, a[2], 'Įtariamieji –', 330, 100, -1), J1(a[1] + 1.0, a[2], 'televizoriuje', 1360, 104, 1, 1), J1(a[2] + .10, a[3], 'Įkalčiai –', 330, 104, -1), J1(a[2] + 1.05, a[3], 'ant stalo', 480, 112, 1, 1), J1(a[3] + .60, a[4], 'O kaltas –', 860, 104, -1.5), J1(a[3] + 1.88, a[4], 'kažkur čia', 1015, 116, 1, 1)]
    return dict(id='montazas', img=VEID, shots=s, txt=tx, t=a, end=end, br=a[4] + 1.7, bry=330), end, M
def kartu():  # 8
    s, a, end, img = mont('kartu', [(2.4, dict(slot=8, what=['dvi rankos rašo ant lapelių'])), (3.0, dict(faces=1, step=.5)), (2.2, dict(slot=8, what=['lapeliai apverčiami'], ss=8)), (2.4, dict(k='langas', ss=2.6, z=.04))]); M = Mix(end)
    [M.add(snd('tick'), a[1] + q, 1.3) for q in range(3)]; M.add(snd('stamp'), a[2], .9); M.add(ef('click', .7), a[3] + 1.95, 1.4); M.music(snd('m_ten2', 4, end + 1), 0, 1.5, .5); M.add(ef('page'), a[2] + .1, 1)
    tx = [dict(a=0, b=a[1], tx=['Kas kaltas?'], y=330, size=120, rot=-1.5, red=1, now=1), dict(a=0, b=a[1], tx=['Rašom nežiūrėdami'], y=490, size=78, rot=1, now=1)] + [dict(a=a[1] + q, b=a[1] + q + 1, tx=[str(3 - q)], y=1330, size=170, rot=(-1) ** q * 2) for q in range(3)] + [dict(a=a[2], b=a[3], tx=['Sutapo?'], y=400, size=130, rot=-1.5, red=1), dict(a=a[3], b=end, tx=['Spėk komentaruose'], y=400, size=84, rot=1)]
    return pack('kartu', s, a, end, img, tx, M)
def klausimas():  # 9 – „Ar pasiruošę kaltinti?“; kol pirštas laukia, kambarys pavirsta pikseliais
    v = dalys('klausimas'); PR = 3.90; s, a, end = is_laiku([(3.0, tk('kaltinimas', [[0, 2], [3.0, 92]], cam=[[0, 210, 545, 470], [.7, 220, 560, 500], [2.1, 540, 960, 1070], [3.0, 540, 960, 1050]], W=1080, vig=.2)), (3.5, dict(rik=[[0, -1, 1], [.95, 1, 0], [1.65, 3, 0], [2.35, 0, 0], [3.05, 2, 0]], veidai=['rasa', 'minde', 'tomas', 'paulius'], vig=.2)), (PR + .12, tk('v_pultelis', vig=.25)), (2.6, dict(black=1))]); M = Mix(end); h = snd(RAW + 'heart.wav', 0, 1.2); t = .15; g = 1.0; pr = a[2] + PR
    while t < pr - .35: M.add(h, t, .9); t += g; g = max(.56, g * .945)
    [M.add(frag(v, p, q), t, 1.2, True) for p, q, t in [(0, 2.0, .10), (2.9, 5.82, a[1] + .12), (7.33, 7.66, a[2] + .30), (8.89, 9.10, a[2] + 2.35), (10.2, 10.78, a[2] + 2.85), (11.99, 12.47, a[3] + 1.15)]]; mus = snd(RAW + 'rl_zoom.mp3', 34.42 - pr, pr + .02); M.music(mus, 0, .42, .4, fin=.4, fout=.02)
    M.add(svyst(1.2, 1), .75, .4); [M.add(rl('uzraktas', .5, .3), a[1] + x, 1.0) for x in (.95, 1.65, 2.35, 3.05)]; M.add(svyst(.3, 1), a[1] - .16, .5); M.add(virsmo_garsas(), a[2] + .75, .95); M.add(rl('pultelis', .3, .1), pr, 1.5); M.add(bum(2.6), pr + .12, 1.2)
    tx = [J1(.10, a[1], 'Liko vienas', 1190, 92, -1.5), J1(.95, a[1], 'mygtukas', 1340, 116, 1, 1), J1(a[1] + .12, a[2], 'Jei suklysim,', 860, 96, -1), J1(a[1] + 1.6, a[2], 'kaltas liks laisvas', 1010, 84, 1, 1), dict(a=a[2] + .30, b=a[2] + 1.6, tx=['– Tikrai?'], sub=1, y=1090, size=100), dict(a=a[2] + 2.35, b=a[2] + 2.85, tx=['– Ne.'], sub=1, y=1090, size=100, amber=1), dict(a=a[2] + 2.85, b=a[3], tx=['Bet spausk.'], sub=1, y=1090, size=100, amber=1), dict(a=a[3] + 1.15, b=end, tx=['Paspaudėm.'], sub=1, y=930, size=110)]
    return dict(id='montazas', img=VEID, shots=s, txt=tx, t=a, end=end), end, M
def suzaistum():  # 10 – popierinis Kaunas susilanksto į dokumentus, o jie pavirsta tikru stalu
    B = .5082; v = dalys('suzaistum'); s, a, end = is_laiku([(6 * B, tk('k_miestas', [[0, 151], [.7, 147], [6 * B - .12, 3], [6 * B, 1]], vig=.25)), (5 * B, tk('v_stalas', [[0, 14], [5 * B, 90]], vig=.25)), (3 * B, zd('arch', [[0, 214, 398, 500], [3 * B, 1700, 398, 500]], [[0, 1], [3 * B, 100]], br=1.28, pad='#0c1013', mask=[0, -200, 1920, 340], hit=1)), (3 * B, dict(k='liutas', ss=.6, z=.03, hit=1)), (LEMPA - .5 + .75, dict(z=.012))]); s[3] = dict(s[3], **klip('suz', 3, KL + 'liutas.mp4', .6, 3 * B)); s[4] = dict(s[4], **k_vokas(.5)); lm = a[4] + LEMPA - .5; M = Mix(end)
    [M.add(frag(v, p, q), t, 1.15, True) for p, q, t in [(0, 2.62, .08), (3.83, 4.70, a[1] + .95), (6.31, 7.13, a[2] + .10), (7.99, 8.69, a[3] + .15), (10.31, 11.53, a[4] + .30)]]; M.music(snd(RAW + 'rl_dziazas.mp3', 8.151 - .0, end + 1), 0, .60, .36, fin=.02, fout=.25)
    M.add(fonas(RAW + 'amb_wind.wav', 1.2, .8), 0); M.add(nuo_atakos(snd(RAW + 'rl_miestas.wav', 1.9, 2.0)), .75, .8); M.add(ef('page'), 1.5, .8); M.add(ef('page'), 2.2, .8); M.add(rl('pliaukst', .4, .25), a[1] - .10, .9); M.add(virsmo_garsas(), a[1] + .30, 1.1); M.add(bum(1.4), a[1] + 1.45, .6); M.add(svyst(.3, 1), a[2] - .16, .5); [M.add(rl('uzraktas', .4, .25), a[2] + x, .55) for x in (.76, 1.05, 1.42)]; M.add(bum(1.3), a[3], .8); M.add(fonas(RAW + 'amb_wind.wav', 3 * B, 1.0), a[3]); M.add(fonas(RAW + 'amb_wind.wav', lm - a[4], .4), a[4]); M.add(ef('click', .7), lm, 1.8)
    tx = [J1(0, a[1], 'Sukūriau žaidimą', 330, 92, -1.5, now=1), J1(0, a[1], 'dviem', 485, 120, 1, 1, now=1), J1(a[1] + .95, a[2], 'Štai kas liko', 360, 112, -1.5), J1(a[2] + .08, a[3], '5 bylos', 330, 150, 1), J1(a[3] + .12, a[4], '1 žiema', 400, 150, -1.5), J1(a[4] + .30, end, 'Ar parodyti ir kitiems?', 330, 72, -1), J1(a[4] + 1.75, end, 'Rašyk BYLA', 490, 112, 1, 1)]
    return dict(id='montazas', img={}, shots=s, txt=tx, t=a, end=end), end, M
def dabar():  # 15 – „Tada ir dabar“
    m = snd(RAW + 'radio1.mp3', 8, 50); b, p = beat(m, 110, 126); H = 4 * b; P3 = [('lm_karo', 283, 12, 'Karo muziejaus liūtas'), ('lm_soboras', 175, 13, 'Soboras'), ('lm_prisikelimo', 205, 14, 'Prisikėlimo bažnyčia')]; L = []
    for i, (n, cx, k, w) in enumerate(P3): L += [(H, dict(img=n if i else 'karo', cx=cx if i else 274, cy=96 if i else 108, z0=1.06 if i else 1.18, z=.03, snow=60, hit=1)), (H, dict(slot=k, what=[w, 'ta pati vieta, tas pats kampas'], hit=1))]
    L += [(5 * b, dict(k='liutas', ss=.2, z=.03, hit=1))]; s, a, end, img = mont('dabar', L, dict(karo='../dev/lm2/karo_1.png', **{x[0]: S + x[0] + '.webp' for x in P3[1:]})); M = Mix(end); [M.add(rl('fotik', .5, .3) if i % 2 else snd('stamp'), x, .9) for i, x in enumerate(a)]; M.music(m[int(p * SR):], 0, .55); tx = [dict(a=0, b=a[1], tx=['Atkūriau 1994-ųjų', 'Kauną'], y=330, size=84, rot=-1.5, now=1), dict(a=0, b=a[1], tx=['Sutampa?'], y=620, size=116, rot=1, red=1, now=1)]
    for i in range(3): tx += ([dict(a=a[2 * i], b=a[2 * i + 1], tx=['1994'], y=1420, size=140, rot=-1.5)] if i else []) + [dict(a=a[2 * i + 1], b=a[2 * i + 2], tx=['Dabar'], y=400, size=130, rot=1.5, red=1)]
    tx += [dict(a=a[4] + .3, b=a[5], tx=['apleista radijo gamykla'], y=1235, size=62, rot=1, red=1)]
    tx += [dict(a=a[6], b=end, tx=['Kurią vietą', 'atkurti kitą?'], y=360, size=92, rot=-1.5, red=1)]; return pack('dabar', s, a, end, img, tx, M, br=a[6] + .8, bry=1540)
# ——— „POV: kiti žaidimai turi tik vieną bylą“: Beno klipai (tikri.py) ir žaidimo įrašai (irasai.py), po dvi versijas ———
TK = '/home/claude/reels/tikri/'; ZD = '/home/claude/reels/zaidimo_irasai/'; TRM = ROOT + '/tools/dev/trailer/music.mp3'; TB = 60 / 130  # treilerio muzikos dūžis
def tk(n, m=None, **o): return dict(dir=TK + n, n=len(os.listdir(TK + n)), **({'map': m} if m else {}), **o)
def zd(n, cam, m=None, **o): return dict(dir=ZD + n, n=len(os.listdir(ZD + n)), cam=cam, **({'map': m} if m else {}), vig=.3, **o)
def seka(L):  # (dūžiai, kadras) → kadrai su laikais
    s = []; t = 0
    for d, o in L: s.append(dict(o, t=round(t * TB, 4))); t += d
    return s, [x['t'] for x in s], t * TB
def balsas(k, a, b, g=1.1): return snd('v_' + k, af=f'atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={g},afade=t=in:d=0.02,' + VOICE)
F5 = [214, 588, 960, 1330, 1700]  # penkių bylų aplankų viduriai archyve
# ——— garsai: kiekvienas įvykis turi savo garsą tiksliai tuo metu, kai jis matomas ———
def nuo_atakos(x, pries=.004, lim=.25):  # nukerpa tylą iki smūgio, kad garsas sutaptų su kadru
    m = np.abs(x).max(1); i = int(np.argmax(m > m.max() * lim)); return x[max(0, i - int(pries * SR)):]
def rl(n, t=None, fo=.15, g=1., lim=.7):  # garsas nuo paties smūgio (lim – kuri garsumo dalis laikoma smūgiu)
    x = nuo_atakos(snd(RAW + f'rl_{n}.wav'), lim=lim); x = x[:int(t * SR)] if t else x; k = min(len(x), int(fo * SR)); x = x.copy(); x[-k:] *= np.linspace(1, 0, k)[:, None]; return x / (np.abs(x).max() + 1e-6) * .7 * g
def ef(n, lim=.3): return nuo_atakos(snd(n), lim=lim)  # žaidimo garsas be tylos pradžioje („page“ prasideda tik po 0,59 s)
def fonas(f, t, g=1., fi=.12, fo=.2): x = snd(f, 0, t); x = np.tile(x, (int(np.ceil(t * SR / max(1, len(x)))), 1))[:int(t * SR)].copy(); x /= np.percentile(np.abs(x), 99.5) + 1e-6; a, b = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x * .5 * g
def bum(d=1.6, g=1.):  # gilus kino smūgis
    n = int(d * SR); t = np.arange(n) / SR; f = 34 + 86 * np.exp(-t * 15); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.1); r = np.random.default_rng(3); k = r.normal(0, 1, n) * np.exp(-t * 95) * .5; tail = np.convolve(r.normal(0, 1, n), np.ones(60) / 60, 'same') * np.exp(-t * 4.2) * 1.1
    y = np.tanh((y * 1.25 + k + tail) * 1.3) * .72 * g; return np.stack([y, y], 1).astype(np.float32)
def svyst(d=.5, g=1., kyla=False):  # oro šuolis; garsiausias ties pabaiga (kyla) arba per vidurį
    from scipy.signal import butter, sosfilt
    n = int(d * SR); t = np.linspace(0, 1, n); r = np.random.default_rng(int(d * 1000)); w = r.normal(0, 1, (n, 2)); o = np.zeros((n, 2)); c = np.array([400, 900, 1800, 3400, 6000]); e = t ** 2.6 * (1 - np.clip((t - .94) / .06, 0, 1)) if kyla else np.sin(np.pi * t ** .8) ** 2
    for q, f in enumerate(c): y = sosfilt(butter(2, [f * .7, f * 1.4], 'band', fs=SR, output='sos'), w, axis=0); pk = (q + .5) / len(c); o += y * np.exp(-((t if kyla else np.sin(np.pi * t)) - pk)[:, None] ** 2 / .09)
    return (o * e[:, None] / np.abs(o * e[:, None]).max() * .5 * g).astype(np.float32)
def prislopinti(m, taskai, gyl=.06):  # muzika nutyla tamsoje ir sugrįžta su šviesa: (nuo, iki)
    g = np.ones(len(m), np.float32); k = int(.05 * SR)
    for a, b in taskai: i, j = max(0, int(a * SR)), max(0, int(b * SR)); g[i:j] = gyl; g[max(0, i - k):i] = np.linspace(1, gyl, i - max(0, i - k))
    return m * g[:, None]
LP = '/home/claude/reels/lupos/'
def kalba(k, garsas, d, z0=1.0):  # portretas kalba: lūpos juda pagal balso garsumą, akys mirkteli
    import cv2
    E = dict(tomas='tomas_angry', erna='erna_happy', rasa='rasa_nervous', minde='minde_nervous', paulius='paulius_calm'); a = cv2.imread(LP + k + '.png').astype(np.float32); o = cv2.resize(cv2.imread(LP + k + '_a.png'), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    df = cv2.GaussianBlur(np.abs(a - o).max(2), (0, 0), 4); h, w = df.shape; df[:int(h * .36)] = 0; df[int(h * .60):] = 0; _, _, _, p = cv2.minMaxLoc(df); yy, xx = np.mgrid[0:h, 0:w]; m = np.clip(1.6 - np.hypot((xx - p[0]) / (w * .15), (yy - p[1]) / (h * .105)), 0, 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None]; o = a * (1 - m) + o * m; v = a * .5 + o * .5
    bl = ROOT + f'/zaidimas/img/p/{E[k]}_b.webp'; mirk = cv2.imread(bl).astype(np.float32) if os.path.exists(bl) else None
    dr = f'/tmp/kalba_{k}'; subprocess.run(['rm', '-rf', dr]); os.makedirs(dr); H = SR // 30; r = np.array([np.sqrt((garsas[i * H:(i + 1) * H] ** 2).mean()) if (i + 1) * H <= len(garsas) else 0 for i in range(int(d * 30) + 2)]); r = r / (np.percentile(r[r > 0], 88) + 1e-6); b = 0; lik = 0
    for i, x in enumerate(r):
        n = 2 if x > .62 else 1 if x > .24 else 0
        if lik <= 0 and n != b: b = n; lik = 2
        lik -= 1; f = (a, v, o)[b]
        if mirk is not None and i % 71 in (40, 41, 42): e = f.copy(); y1 = int(h * .37); e[int(h * .2):y1] = mirk[int(h * .2):y1]; f = e
        W = int(h * 9 / 16); x0 = int(np.clip((p[0] * .6 + w / 2 * .4) - W / 2, 0, w - W)); c = cv2.resize(np.clip(f[:, x0:x0 + W], 0, 255).astype(np.uint8), (W * 4, h * 4), interpolation=cv2.INTER_NEAREST); cv2.imwrite(f'{dr}/{i + 1:04d}.jpg', cv2.resize(c, (1080, 1920), interpolation=cv2.INTER_AREA), [1, 95])
    return dict(dir=dr, n=len(r), br=1.12, vig=.35)
def natur(f0, f1, on, off, L, a=.55, b=.75):  # klipas nuo tamsos iki tamsos: pradžia ir pabaiga natūraliu greičiu, vidurys – kiek reikia
    t1, t2 = on + a, off - b; k1, k2 = f0 + a * 30, f1 - b * 30; return [[0, f0 - 5], [max(.01, on - .07), f0 - 2], [on, f0], [t1, k1], [t2, k2], [off, f1], [L, f1 + 4]]
def pov():  # 16 – vokas atsiveria ir kamera neria per visą žaidimo pasaulį (zumas.py), kol pro įtariamojo akį grįžta į svetainę
    v = dalys('pov'); TT = 2.683; H = 3.1; D = TT / 2; ND = 2.62; s, a, end = is_laiku([(H, tk('vienas', [[0, 66], [.9, 93], [ND - .55, 152], [ND, 169], [H, 173]], vig=.2)), (TT, tk('daug1', [[0, 92], [1.5, 137], [TT - .05, 171], [TT, 172]], vig=.2)), (TT, tk('k_vokas1', [[0, 14], [.55, 34], [1.35, 78], [TT, 151]], vig=.1, hit=1)), (8 * D, tk('zumas', vig=.25)), (4.1, tk('ekranas', [[0, 100], [4.1, 223]], z=.012, vig=.2))]); s[3]['z'] = 0; Z = [a[3] + D * i for i in range(9)]; M = Mix(end)
    [M.add(frag(v, p, q), t, 1.2, True) for p, q, t in [(.33, 2.38, .08), (3.22, 3.90, a[1] + .20), (4.63, 5.72, Z[0] + .15), (6.49, 7.45, Z[2] + .12), (8.0, 8.77, Z[4] + .15), (9.66, 11.17, Z[6] + .75), (12.11, 13.55, Z[8] + .35)]]
    mus = snd(RAW + 'rl_zoom.mp3', 29.05 - H, end + 1); mus[:int(H * SR)] = snd(RAW + 'rl_zoom.mp3', 29.05 - H, H + .1, 'lowpass=f=420')[:int(H * SR)] * .6; M.music(prislopinti(mus, [(ND - .02, H - .01)]), 0, .72, .40, fin=.05, fout=1.2)
    M.add(rl('tel_zemyn', .6, .4), ND - .03, 1.2); M.add(bum(1.8), a[1], .95); M.add(ef('page'), a[1] + .1, .7); M.add(svyst(.9, 1, True), a[2] - .90, .8); M.add(rl('tel_zemyn', .5, .3), a[2] - .06, .8); M.add(rl('uzraktas', .7, .3), a[2] + .42, 1.1); M.add(rl('plesia', .5, .2), a[2] + .85, .9); M.add(virsmo_garsas(), a[2] + .9, .8); M.add(svyst(1.1, 1, True), Z[0] - 1.1, 1.0); M.add(bum(2.2), Z[0], 1.1)
    F = ['amb_wind.wav', 'amb_lobby.wav', 'rl_tv.wav', 'amb_basement.wav', 'amb_wind.wav', 'rl_masina.wav', 'amb_cafe.wav', 'heart.wav']; [M.add(fonas(RAW + f, D, 1.0, .10, .18), z) for f, z in zip(F, Z)]; [(M.add(svyst(.8, 1), z + D * .5 - .42, .75), M.add(bum(1.1), Z[i + 1], .75 if i % 2 else .55)) for i, z in enumerate(Z[:8])]; M.add(rl('tv', 1.2, .8), Z[8], .8)
    uz = [[ND - .06, ND + .04, H - .06, H + .02], [a[2] - .10, a[2] - .01, a[2] + .01, a[2] + .10]]
    tx = [J1(0, ND, 'POV: kiti žaidimai', 330, 80, -1.5, now=1), J1(0, ND, 'turi vieną bylą', 490, 96, 1, 1, now=1), J1(a[1] + .18, a[2] - .1, 'Mūsų…', 360, 140, -1.5), J1(Z[0] + .12, Z[1] + .5, 'Visas miestas', 330, 112, -1.5), J1(Z[2] + .10, Z[3] + .5, '5 bylos', 330, 150, 1, 1), J1(Z[4] + .12, Z[5] + .5, '1 žiema', 330, 150, -1.5), J1(Z[6] + .72, Z[7] + .6, 'Ir kažkas', 330, 104, -1), J1(Z[6] + 1.45, Z[7] + .6, 'jums meluoja', 480, 104, 1, 1), J1(Z[8] + .32, end, 'Kurią atplėštum', 1090, 92, -1.5), J1(Z[8] + 1.15, end, 'pirmą?', 1240, 124, 1, 1)]
    return dict(id='montazas', img={}, shots=s, txt=tx, t=a + Z[1:8], end=end, uzd=uz), end, M
def pov_beno():  # 17 – Beno scenarijus: klipai iki galo, iš tamsos į tamsą; muzika – „rl_noir1“ (100 k./min), jos lūžis – su antru klipu
    B = .6004; S = [0, 9, 18, 24, 30, 34, 38, 43, 46]; NG = 53; T = [x * B for x in S]; end = NG * B; dk = .62  # S – dūžiai, kuriuose įsižiebia šviesa; tamsa – dk prieš juos
    v1 = balsas('jp0s1j', 0, 2.62, 1.12); v2 = balsas('szqgn3', 1.52, 4.4, 1.12); A = [0] + [T[i] - .30 for i in (1, 2, 3)] + T[4:]; L = [A[i + 1] - A[i] for i in range(len(A) - 1)] + [end - A[-1]]; off = [T[1] - dk, T[2] - dk, T[3] - dk]
    P = [tk('vienas', natur(11, 169, .30, off[0], L[0]), vig=.2), tk('daug1', natur(13, 171, .30, off[1] - A[1], L[1]), vig=.2), tk('ekranas', [[0, 4], [.29, 8], [.30, 9], [1.3, 40], [off[2] - A[2] - .9, 452], [off[2] - A[2], 480], [L[2], 484]], vig=.2),
         zd('arch', [[0, F5[0], 398, 500], [.75, F5[0], 398, 500], [L[3] - .45, F5[4], 398, 500], [L[3], F5[4] + 3, 398, 500]], [[0, 1], [L[3], 131]], br=1.28, pad='#0c1013', mask=[0, -200, 1920, 340]), zd('map', [[0, 420, 606, 530], [L[4], 1120, 600, 500]], [[0, 1], [L[4], 72]], br=1.3, hit=1),
         dict(kalba('erna', np.pad(v1, ((int(.05 * SR), 0), (0, 0))), L[5]), hit=1, z=.022), dict(kalba('tomas', np.pad(v2, ((int(.08 * SR), 0), (0, 0))), L[6]), hit=1, z=.022), zd('auto', [[0, 520, 540, 604], [L[7], 760, 520, 560]], [[0, 11], [L[7], 44]], br=1.6, hit=1), zd('auto', [[0, 440, 470, 424], [L[8], 400, 470, 392]], [[0, 52], [L[8], 96]], br=1.2)]
    A.append(T[-1] + 3 * B); L[8] = A[9] - A[8]; L.append(end - A[9]); end += 3 * B; L[9] = end - A[9]; P.append(tk('rodo', [[0, 14], [L[9], 14 + L[9] * 30]], cam=[[0, 620, 1066, 1170], [L[9], 640, 1010, 1060]], W=1620, vig=.45)); s = [dict(o, t=round(x, 4)) for o, x in zip(P, A)]
    mus = snd(RAW + 'rl_noir1.mp3', 48.064 - T[1], end + 1); w = snd(RAW + 'rl_noir1.mp3', 48.064 - T[1], T[1] + .1, 'lowpass=f=520'); mus[:int(T[1] * SR)] = w[:int(T[1] * SR)] * .8; M = Mix(end); M.add(v1, A[5] + .05, 1.2, True); M.add(v2, A[6] + .08, 1.2, True); M.music(prislopinti(mus, [(off[0] - .02, T[1] - .01), (off[1] - .02, T[2] - .01), (off[2] - .02, T[3] - .01)]), 0, .62, .34, fin=.05, fout=1.1)
    M.add(rl('tel_aukstyn', .5, .3), .16, .8); [M.add(rl('tel_zemyn', .6, .4), off[i] - .03, 1.15) for i in (0, 1)]; M.add(rl('tel_aukstyn', .5, .3), T[1] - .16, .8); M.add(bum(1.8), T[1], 1.0); M.add(rl('tv', 1.4, .8, lim=.45), T[2] - .10, .9); M.add(bum(1.2), T[2], .6); M.add(ef('click', .7), off[2] - .02, 1.5); M.add(bum(1.2), T[3], .6)
    for q in range(5):
        x = A[3] + .75 + (L[3] - 1.2) * [0, .29, .5, .71, 1][q]
        if q: M.add(rl('aplankas', .5, .3), x - .10, .55)
        if q > 1: M.add(rl('uzraktas', .5, .3), x, .5 if q < 4 else .95)
    M.add(svyst(.45, 1, True), A[4] - .42, .7); M.add(bum(1.2), A[4], .7); M.add(fonas(RAW + 'amb_wind.wav', L[4], .7), A[4]); [M.add(svyst(.3, 1), A[q] - .17, .55) for q in (5, 6)]; M.add(svyst(.4, 1, True), A[7] - .38, .6); M.add(fonas(RAW + 'rl_masina.wav', L[7] + .1, 1.5), A[7]); M.add(fonas(RAW + 'amb_wind.wav', L[8], .9), A[8])
    f = A[9] + (37 - 14) / 30; M.add(svyst(.35, 1), f - .30, .6); M.add(bum(2.2), f, 1.05); M.add(snd(RAW + 'heart.wav', 0, 1.2), A[9] + .05, .8); q = A[9] + 5 * B; M.add(rl('pliaukst', .4, .2), q + .10, 1.0); M.add(rl('uzraktas', .7, .3), q + .52, 1.1)
    Tx = lambda a, b, *q, now=0: [dict(a=a, b=b, tx=[x], y=y, size=z, rot=(-1.4, 1)[n % 2], red=n % 2, now=now) for n, (x, y, z) in enumerate(q)]; J = lambda i: (A[i + 1] if i + 1 < len(A) else end)
    tx = Tx(0, T[1] - .3, ('POV – kiti žaidimai', 330, 78), ('1 byla', 495, 124), now=1) + Tx(T[1] - .02, A[2], ('Mūsų žaidimas', 330, 100), ('115 dokumentų', 495, 104)) + Tx(T[2] - .02, A[3], ('+ Interaktyvus', 860, 96), ('TV žaidimas', 1020, 112)) + Tx(T[3] - .02, J(3), ('5 bylos', 330, 150)) + Tx(A[4], J(4), ('Kaunas,', 330, 116), ('mistiniai 94-ieji', 490, 92)) + Tx(A[5], J(6), ('Įgarsinti veikėjai', 330, 90)) + Tx(A[7], J(8), ('Keliauk tiesiai', 330, 96), ('pas nusikaltėlius', 485, 92)) + Tx(A[9], end, ('Ar surasi,', 330, 112), ('kas tai padarė?', 490, 104))
    r2 = ribos_tomas / 1.12; tx += [dict(a=A[5] + .05, b=J(5), tx=['– Ojojoj, kokie', 'vyrukai…'], sub=1, y=1480, size=84, amber=1), dict(a=A[6] + .08, b=A[6] + .08 + r2, tx=['– Gal kas nors', 'paaiškins,'], sub=1, y=1480, size=84, amber=1), dict(a=A[6] + .08 + r2, b=J(6), tx=['kodėl mane čia laiko', 'kaip nusikaltėlį?'], sub=1, y=1480, size=80, amber=1)]
    uz = [[off[0] - .06, off[0] + .04, T[1] - .10, T[1] - .02], [off[1] - .06, off[1] + .04, T[2] - .10, T[2] + .22], [off[2] - .12, off[2] + .04, T[3] - .06, T[3] + .24]]
    return dict(id='montazas', img={}, shots=s, txt=tx, t=A, end=end, uzd=uz, qr=q, qry=1420), end, M
ribos_tomas = 1.04  # „kodėl“ prasideda tiek sekundžių po „Gal“ (išmatuota su „Whisper“)
VARDAI = dict(pov='16_POV_viena_byla', pov_beno='17_POV_Beno_versija', treileris='0_Treileris', liudytojai='1_Kuriuo_netiki', metai='2_Ar_atsimeni_1994', radijas='3_1994_radijas', kaunas='4_Kiek_Kauno_vietu', popierius='6_Kiek_popieriaus', filmas='7_Vietoj_filmo', kartu='8_Rasom_vienu_metu', klausimas='9_Paskutinis_klausimas', suzaistum='10_Ar_suzaistum', ziema='11_Kauno_ziema', batai='12_Jis_meluoja', masina='13_Kuris_kaimynas', langas='14_Langas', dabar='15_Tada_ir_dabar')
def render(name, foto):
    from playwright.sync_api import sync_playwright
    d, end, M = globals()[name](); n = int(end * 30); os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files']); pg = b.new_page(); pg.on('pageerror', lambda e: print('KLAIDA', e)); pg.goto('file://' + ROOT + '/tools/reels/scena.html')
        pg.evaluate('d=>start(d)', d)
        if foto:
            N = next((int(a[7:]) for a in sys.argv if a.startswith('--foto=')), 0); ts = [round((i + .5) * end / N, 2) for i in range(N)] if N else [x for x in sorted({round(x + o, 2) for x in d['t'] for o in (.4, 1.9)} | {0.0}) if x < end][:16]
            from PIL import Image; import io
            W = Image.new('RGB', (8 * 270, ((len(ts) + 7) // 8) * 480))
            for i, x in enumerate(ts): W.paste(Image.open(io.BytesIO(base64.b64decode(pg.evaluate('t=>frame(t)', x)))).resize((270, 480)), ((i % 8) * 270, (i // 8) * 480))
            W.save(f'/tmp/rl_{name}.jpg', quality=88); print(name, round(end, 1), 's', [round(x, 2) for x in d['t']]); b.close(); return
        M.a = M.a[:int(end * SR)]; raw = f'/tmp/{name}.f32'; (np.tanh(M.a * .9) / .9).astype(np.float32).tofile(raw); tmp = f'/tmp/{name}_v.mp4'
        if '--garsas' in sys.argv: b.close(); n = 0  # tik garsas, vaizdas iš paskutinio karto
        ff = None if not n else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', tmp], stdin=subprocess.PIPE)
        for i in range(n): ff.stdin.write(base64.b64decode(pg.evaluate('t=>frame(t)', i / 30)))
        if ff: ff.stdin.close(); assert ff.wait() == 0; b.close()
    o = OUT + 'Reels_' + VARDAI[name] + ('_juodrastis' if any('slot' in x and 'dir' not in x for x in d.get('shots', [])) else '') + '.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-2,aresample=48000,alimiter=limit=0.70:attack=1:release=60:level=false', '-ar', str(SR), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', o], check=True); print(o, round(end, 1), 's', round(os.path.getsize(o) / 1e6, 1), 'MB')
if __name__ == '__main__':
    foto = any(a.startswith('--foto') for a in sys.argv); [render(x, foto) for x in ([a for a in sys.argv[1:] if a[0] != '-'] or ['metai', 'kaunas', 'radijas', 'liudytojai'])]
