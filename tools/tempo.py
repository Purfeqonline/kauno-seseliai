#!/usr/bin/env python3
"""Balsų tempas: šiek tiek sutrumpina ilgas pauzes ir nežymiai pagreitina kalbą, intonacija nekinta (atempo – be tono keitimo).

Naudojimas:  python3 tools/tempo.py            – apdoroja visus naujus zaidimas/snd/v_*.mp3
             python3 tools/tempo.py --check    – tik parodo, kiek sutrumpėtų
             python3 tools/tempo.py --greiti   – detektyvo eilutės vietose (tools/tempo-greiti.json) iš originalų perdaromos gyviau
Originalai saugomi tools/dev/voice_orig/ (git'e ignoruojami). Jau apdoroti failai pažymimi tools/tempo-done.json,
todėl paleidus dar kartą tie patys failai antrą kartą nebegreitinami.
"""
import hashlib, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SND = os.path.join(ROOT, 'zaidimas', 'snd')
ORIG = os.path.join(ROOT, 'tools', 'dev', 'voice_orig')
DONE = os.path.join(ROOT, 'tools', 'tempo-done.json')
TEMPO = 1.05          # +5 % – vos juntamai greičiau
LONG_PAUSE = 0.40     # pauzės, ilgesnės nei 0,40 s, …
KEEP_PAUSE = 0.30     # … sutrumpinamos iki 0,30 s
EDGE = 0.05           # tyla pradžioje – iki 0,05 s
AF = (f'silenceremove=start_periods=1:start_threshold=-45dB:start_silence={EDGE}:'
      f'stop_periods=-1:stop_duration={LONG_PAUSE}:stop_threshold=-45dB:stop_silence={KEEP_PAUSE},atempo={TEMPO}')

GREITI = os.path.join(ROOT, 'tools', 'tempo-greiti.json')  # detektyvo eilutės tiriant vietas; įvadai ir pabaigos lieka ramūs
GT, GL, GK = 1.145, 0.27, 0.24                             # tempas nuo originalo, ilga pauzė, kiek jos lieka

def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 0)

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def one(name, done, check):
    src = os.path.join(SND, name)
    h = md5(src)
    if done.get(name) == h: return None
    os.makedirs(ORIG, exist_ok=True)
    orig = os.path.join(ORIG, name)
    if not os.path.exists(orig) or md5(orig) != h: shutil.copy2(src, orig)  # naujas ar pergeneruotas įrašas
    tmp = os.path.join('/tmp', 'tempo_' + name)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', orig, '-af', AF, '-c:a', 'libmp3lame', '-q:a', '4', tmp], check=True)
    a, b = dur(orig), dur(tmp)
    if not check:
        shutil.move(tmp, src)
        return name, md5(src), a, b
    os.remove(tmp)
    return name, None, a, b

def greitas(name, done):
    src, orig = os.path.join(SND, name), os.path.join(ORIG, name)
    t = GT if os.path.exists(orig) else GT / TEMPO  # be originalo – nuo jau pagreitinto įrašo
    if not os.path.exists(orig): os.makedirs(ORIG, exist_ok=True); orig = src
    tmp = os.path.join('/tmp', 'greit_' + name); a = dur(src)
    af = (f'silenceremove=start_periods=1:start_threshold=-45dB:start_silence={EDGE}:'
          f'stop_periods=-1:stop_duration={GL}:stop_threshold=-45dB:stop_silence={GK},atempo={t:.4f}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', orig, '-af', af, '-c:a', 'libmp3lame', '-q:a', '4', tmp], check=True)
    b = dur(tmp); shutil.move(tmp, src); done[name] = md5(src)
    return name, a, b

if __name__ == '__main__':
    if '--greiti' in sys.argv:
        done = json.load(open(DONE)); L = json.load(open(GREITI)); zym = done.setdefault('_greiti', {})
        L = [n for n in L if zym.get(n) != md5(os.path.join(SND, n))]
        with ThreadPoolExecutor(2) as ex: res = list(ex.map(lambda n: greitas(n, done), L))
        for n, _, _ in res: zym[n] = done[n]
        json.dump(done, open(DONE, 'w'), indent=0, sort_keys=True)
        ta, tb = sum(r[1] for r in res), sum(r[2] for r in res)
        print(f'Gyviau: {len(res)} įrašų · {ta:.0f} s → {tb:.0f} s ({(1 - tb / ta) * 100 if ta else 0:.1f} % trumpiau)')
        for r in sorted(res, key=lambda r: r[2] / r[1])[:3] + sorted(res, key=lambda r: -r[2] / r[1])[:3]: print(r)
        sys.exit()
    check = '--check' in sys.argv
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    names = sorted(n for n in os.listdir(SND) if n.startswith('v_') and n.endswith('.mp3'))
    with ThreadPoolExecutor(2) as ex:
        res = [r for r in ex.map(lambda n: one(n, done, check), names) if r]
    ta = sum(r[2] for r in res); tb = sum(r[3] for r in res)
    if not check:
        for n, h, _, _ in res: done[n] = h
        json.dump(done, open(DONE, 'w'), indent=0, sort_keys=True)
    print(f'{"Patikrinta" if check else "Apdorota"}: {len(res)} įrašų · {ta:.0f} s → {tb:.0f} s ({(1 - tb / ta) * 100 if ta else 0:.1f} % trumpiau)')
