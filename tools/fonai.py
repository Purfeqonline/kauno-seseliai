"""Aplinkos fonai be pasikartojančių stuksenimų. Iš senų 8 s įrašų (tools/dev/garsai/senas arba pilnos kokybės /home/claude/audio/raw)
padaromi ilgesni, tolygūs fonai: staigūs garsai (barkštelėjimai, žingsniai, lašai) prislopinami iki fono lygio, o medžiaga sudėliojama iš
atsitiktinių 2–4 s atkarpų su švelniais perėjimais. Atskiri garsai skamba tik kaip atsitiktiniai įvykiai (audio.js events).
Failas = 0,25 s uodega + P s kilpa + 0,25 s pradžia, todėl kilpa susijungia be jokio trakštelėjimo (audio.js: loopStart 0,2, ilgis P).
  python3 tools/fonai.py            – visi; python3 tools/fonai.py hq office – tik nurodyti; darbas – klaviatūros ir pelės epizodai"""
import subprocess, sys, os
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d, minimum_filter1d
from scipy.signal import stft, istft, butter, sosfiltfilt
SR = 44100; R0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = R0 + '/zaidimas/snd/'; SEN = R0 + '/tools/dev/garsai/senas/'; RAW = '/home/claude/audio/raw/'
# vardas: (trukmė s, kanalai, slopinimas dB virš fono, atkarpos s, bangavimas dB)
F = {k: (16, 2, 2.0, (1.8, 3.2), 1.2) for k in ('hq', 'office', 'notary', 'archive', 'hall', 'backstage', 'flat', 'lobby', 'gas', 'dealer', 'basement', 'lake')}
F.update(cafe=(20, 2, 4.0, (2.2, 3.8), 1.0), yard=(20, 2, 2.5, (2, 3.6), 2.2), garden=(20, 2, 2.0, (2, 3.6), 3.0), ruins=(20, 2, 2.0, (2, 3.6), 2.5),
         wind=(26, 1, 99, (3, 5), 1.5), blizzard=(26, 1, 99, (3, 5), 1.5), rain=(20, 2, 4.0, (2.4, 4), 1.0), thaw=(26, 1, 4.0, (2.4, 4.2), 1.0))
def rd(n, ch=2, pcm=None):
    f = pcm or (RAW + n + '.wav' if os.path.exists(RAW + n + '.wav') else SEN + n + '.mp3'); a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); return a.reshape(-1, ch).T.astype(np.float64)
def wr(n, x, br):
    x = np.atleast_2d(x); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(len(x)), '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, '-map_metadata', '-1', OUT + n + '.mp3'], input=x.T.astype(np.float32).tobytes(), check=True)
def lyginti(x, db):   # staigūs garsai prispaudžiami prie fono: ir atskiruose dažniuose, ir visoje juostoje
    if db > 50: return x, np.zeros(x.shape[1] // 512 + 1)
    N, H = 2048, 512; o = []; blog = None
    Z = [stft(c, SR, nperseg=N, noverlap=N - H)[2] for c in x]; M = np.sqrt(sum(np.abs(z) ** 2 for z in Z) / len(Z)); ref = np.median(M, 1, keepdims=True); ref = np.maximum(ref, uniform_filter1d(ref, 9, axis=0) * .5) + 1e-9
    g = np.minimum(1, ref * 2.7 / (M + 1e-9)); ed = np.unique(np.round(np.geomspace(2, N // 2, 26)).astype(int)); fr = np.arange(N // 2 + 1); k = 10 ** (db / 20)
    for a, b in zip(ed[:-1], ed[1:]):
        E = np.sqrt((M[a:b] ** 2 * g[a:b] ** 2).mean(0)); m = np.median(E); lim = np.minimum(1, k * m / (E + 1e-12)); lim = uniform_filter1d(minimum_filter1d(lim, 5), 3); g[a:b] *= lim
    E = np.sqrt((M[14:560] ** 2).mean(0)); d = 20 * np.log10(E / np.median(E) + 1e-9); blog = np.clip(d - 3, 0, 30)
    for z, c in zip(Z, x): y = istft(z * g, SR, nperseg=N, noverlap=N - H)[1]; o.append(np.pad(y, (0, max(0, len(c) - len(y))))[:len(c)])
    return np.array(o), blog
def sudelioti(x, blog, T, gr, banga, seed):   # žiedas iš atsitiktinių atkarpų; vienodo galingumo perėjimai
    r = np.random.default_rng(seed); n = int(T * SR); out = np.zeros((len(x), n)); L = x.shape[1]; pos = 0; pask = []; cum = np.concatenate([[0], np.cumsum(blog)]); W = np.zeros(n)
    pts = [0.]
    while pts[-1] < T: pts.append(pts[-1] + r.uniform(*gr) * .6)
    pts = np.array(pts[:-1]) * T / pts[-1]; m = len(pts)
    for i in range(m):
        a = pts[i]; b = pts[(i + 1) % m] + (T if i == m - 1 else 0); c = (pts[(i + 2) % m] + T * ((i + 2) // m)); la, lb = int((b - a) * SR), int((c - b) * SR); ln = la + lb   # kyla iki kitos pradžios, tada leidžiasi
        if ln >= L - 2000: ln = L - 2000; la = min(la, ln // 2); lb = ln - la
        kand = r.integers(600, L - ln - 600 if L - ln > 1300 else 601, 40); ko = [(cum[min(len(cum) - 1, (s + ln) // 512)] - cum[s // 512]) / (ln / 512) + sum(3 * np.exp(-abs(s - q) / (.5 * SR)) for q in pask[-3:]) for s in kand]; s = int(kand[int(np.argmin(ko))]); pask.append(s)
        w = np.concatenate([np.sin(np.linspace(0, np.pi / 2, la)), np.cos(np.linspace(0, np.pi / 2, lb))]); sg = x[:, s:s + ln] * w; sg = sg[::-1] if len(x) == 2 and r.random() < .5 else sg
        ix = (int(a * SR) + np.arange(sg.shape[1])) % n; out[:, ix] += sg; W[ix] += w[:sg.shape[1]] ** 2
    out /= np.sqrt(np.maximum(W, .25)); t = np.arange(n) / n; v = sum(r.normal(0, 1) / np.sqrt(j) * np.sin(2 * np.pi * (j * t + r.random())) for j in range(1, 6)); v = v / (np.abs(v).max() + 1e-9); return out * 10 ** (banga * v / 20)
def vejas(n, seed):   # sodas: senajame įraše girdėjosi 4,5 karto per sekundę virpantis fonas – paliekama tik jo spalva, o gūsiai nauji
    T = F[n][0]; x = rd('amb_' + n, 2); N = 4096; M = np.median(np.abs(stft(x.mean(0), SR, nperseg=N)[2]), 1); M = uniform_filter1d(M, 7); m = int(T * SR); r = np.random.default_rng(seed); fr = np.fft.rfftfreq(m, 1 / SR); E = np.interp(fr, np.fft.rfftfreq(N, 1 / SR), M); t = np.arange(m) / m; o = []
    ban = lambda q, k: (lambda v: v / (np.abs(v).max() + 1e-9))(sum(q.normal() / j ** .6 * np.sin(2 * np.pi * (j * t + q.random())) for j in range(1, k)))
    g1, g2 = ban(r, 7), ban(r, 11); A, B = (np.fft.rfft(r.normal(0, 1, m)) for _ in range(2)); zem = 1 / (1 + (fr / 420) ** 4)
    for c in range(2):
        W = A * .75 + (B if c else -B) * .66; lo = np.fft.irfft(W * E * zem, m); hi = np.fft.irfft(W * E * (1 - zem), m); o.append(lo * 10 ** (g1 * 2.5 / 20) + hi * 10 ** ((g1 * 3 + g2 * 3) / 20))
    return np.array(o)
def fonas(n):
    T, ch, db, gr, bg = F[n]; x = rd('amb_' + n, ch); s = rd('amb_' + n, ch, SEN + 'amb_' + n + '.mp3'); lyg = lambda q: np.median(np.sqrt(np.convolve((q ** 2).mean(0), np.ones(4410) / 4410, 'same')[::2205]) + 1e-12)
    y, blog = lyginti(x, db); y = vejas(n, 5) if n == 'garden' else sudelioti(y, blog, T, gr, bg, sum(map(ord, n))); y *= lyg(s) / lyg(y); pk = np.abs(y).max(); y *= min(1, .89 / pk); p = int(.25 * SR); wr('amb_' + n, np.concatenate([y[:, -p:], y, y[:, :p]], 1), '96k' if ch == 2 else '64k'); return y
# ---- „kažkas dirba prie kompiuterio“: pluoštas klavišų, pauzė, kelis kartus spragteli pelė, ir tyla ----
def klavisas(r, tarpas=False):   # vienas klavišas: trumpas duslus stuktelėjimas ir tylesnis atšokimas (kiekvienas kiek kitoks)
    n = int(.17 * SR); t = np.arange(n) / SR; k = .74 if tarpas else 1.; sos = butter(2, [1100, 5600], 'band', fs=SR, output='sos')
    def smug(m, g):
        y = np.zeros(n)
        for f, a, tau in ((195, .5, .017), (430, .62, .013), (910, .42, .008), (1720, .26, .0055), (3050, .13, .0038)): y += a * r.uniform(.75, 1.2) * np.sin(2 * np.pi * f * m * r.uniform(.95, 1.06) * t + r.uniform(0, 6.28)) * np.exp(-t / (tau * (1.35 if tarpas else 1)))
        c = sosfiltfilt(sos, r.normal(0, 1, n) * np.exp(-t / .0032)); y += c / np.abs(c).max() * .5; y[:44] *= np.linspace(0, 1, 44); return y * g
    y = smug(k * r.uniform(.94, 1.08), 1.); d = int(r.uniform(.055, .095) * SR); u = smug(k * 1.18, r.uniform(.22, .36)); y[d:] += u[:n - d]; return y / np.abs(y).max()
def spragt():   # vienas švarus spragtelėjimas
    x = rd('tick', 1)[0]; i = int(np.argmax(np.abs(x[:int(.6 * SR)]))); q = x[i - int(.004 * SR):i + int(.07 * SR)].copy(); f = int(.05 * SR); q[-f:] *= np.linspace(1, 0, f) ** 2; q[:60] *= np.linspace(0, 1, 60); return q / np.abs(q).max()
def dideja(x, tempas):   # aukščio pakeitimas persampliuojant
    n = int(len(x) / tempas); return np.interp(np.arange(n) * tempas, np.arange(len(x)), x)
def darbas(seed, n, n_pele):
    r = np.random.default_rng(seed); C = spragt(); T = 7.2; o = np.zeros(int(T * SR)); t = .12
    def dek(q, t, g): i = int(t * SR); m = min(len(q), len(o) - i); o[i:i + m] += q[:m] * g if m > 0 else 0
    for z in range(r.integers(2, 4)):   # žodžiai: 4–9 klavišai nelygiu tempu, tarp jų – atokvėpis
        for i in range(r.integers(4, 10)):
            dek(klavisas(r), t, r.uniform(.4, .8)); t += float(np.clip(r.lognormal(np.log(.135), .38), .075, .42))
            if t > 4.2: break
        dek(klavisas(r, True), t, r.uniform(.6, .9)); t += r.uniform(.35, .95)
        if t > 4.2: break
    t += r.uniform(.35, .7); sos = butter(2, [900, 6500], 'band', fs=SR, output='sos')
    for dt in ([0], [0, r.uniform(.15, .19)], [0, r.uniform(1.0, 1.5)])[n_pele]:   # pelė: paspausta – atleista; niekada nevienodais tarpais iš eilės
        c = sosfiltfilt(sos, dideja(C, r.uniform(.78, .95))); c /= np.abs(c).max(); t += dt; dek(c, t, .5); dek(c, t + r.uniform(.075, .11), .28)
    o = o[:int(min(T, t + .5) * SR)]; o = sosfiltfilt(butter(1, 5200, 'low', fs=SR, output='sos'), o); o *= .42 / np.abs(o).max(); f = int(.2 * SR); o[-f:] *= np.linspace(1, 0, f); wr(n, o, '64k'); return o
if __name__ == '__main__':
    A = sys.argv[1:]
    for n in F:
        if not A or n in A: fonas(n)
    if not A or 'darbas' in A: [darbas(s, f'ev_darbas{i + 1}', (0, 1, 2, 1)[i]) for i, s in enumerate((3, 14, 27, 41))]
    if not A or 'mygtukai' in A:
        x = rd('tick', 1, SEN + 'tick.mp3')[0]; c = spragt(); wr('tick', np.concatenate([c, np.zeros(int(.05 * SR))]) * np.abs(x).max(), '96k')
