#!/usr/bin/env python3
"""Anonsas (45–60 s, be spoilerių, pasakoja Linas). Etapai paleidžiami atskirai, kad išlaidos būtų matomos:
  RUNWARE_API_KEY=… CAP=… python3 tools/trailer.py frames [k1 …]   – pradiniai kadrai (google:4@3, 1K)
  … trailer.py clips [k1 …]                                         – judesys (Kling, 5 s, 1280×720)
  … trailer.py voice | music                                        – Lino balsas, muzika
  python3 tools/trailer.py cut                                      – sumontuoti (nemokama) → zaidimas/media/anonsas.mp4
Darbo failai – tools/dev/trailer/ (git'e ignoruojami). Raktas – tik aplinkos kintamajame."""
import sys, os, json, uuid, base64, subprocess, time
from concurrent.futures import ThreadPoolExecutor
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T)
sys.path[:0] = [T, os.path.join(T, 'prompts')]
import gen, genr, genaudio as GA
W = os.path.join(T, 'dev', 'trailer'); os.makedirs(W, exist_ok=True)
REF = os.path.join(ROOT, 'zaidimas', 'img', 's', 'c1_street.png')
KLING = 'klingai:kling-video@3-standard'
STYLE = ('Detailed high-resolution pixel art in the style of a modern noir indie detective game, Kaunas, Lithuania, winter 1994. '
         'Crisp visible square pixels, limited muted palette, painterly pixel shading, dramatic volumetric lighting, deep shadows, '
         'fog, mysterious mood, cinematic wide 16:9 composition. Absolutely no text, no letters, no numbers, no readable signs, no logos, no watermark, no border. ')
REFP = 'Match the art style of the reference image exactly (same pixel art technique, muted palette, lighting and mood), but draw a completely new scene: '
SHOTS = [  # (vardas, kadras, judesys)
    ('k1', 'night panorama of Kaunas old town from a hill, heavy snow falling, dark river, distant church towers, a lonely unfinished concrete high-rise skeleton with cranes on the horizon, few warm windows',
     'slow cinematic push in over the snowy city at night, snowflakes falling steadily, distant window lights flicker, keep pixel art style'),
    ('k2', 'a pedestrian boulevard with linden trees at night in 1994, an old Soviet trolleybus with glowing windows passes, on the side a 1940 Lithuanian modernist cinema building with a smooth light plastered facade, a tall narrow vertical glowing sign panel without letters and a flat canopy over the lit entrance, snow on the ground, a few people in dark winter coats',
     'the trolleybus slowly drives through the frame from left to right, snow falls, sparks flicker on the overhead wires, people walk slowly, keep pixel art style'),
    ('k3', 'a dim police station corridor in 1994, worn linoleum, painted green walls, one open office door with the bluish glow of an old CRT monitor spilling into the corridor, a wall clock, cigarette smoke in the air',
     'very slow dolly forward along the corridor, the CRT glow flickers, cigarette smoke drifts, keep pixel art style'),
    ('k4', 'extreme close-up of a man\'s hand in a dark coat sleeve holding a plain worn brass petrol lighter, dark background, warm rim light',
     'the thumb flicks the lighter open and a small flame lights up, warm light flickers on the fingers, shallow depth of field, keep pixel art style'),
    ('k5', 'top-down view of an old wooden office desk at night under a green banker\'s lamp: a stack of brown paper envelopes sealed with red wax, a rubber stamp, a typewritten report, a black dial telephone, an ashtray',
     'slow overhead camera drift across the desk, lamp light flickers slightly, smoke from the ashtray rises, keep pixel art style'),
    ('k6', 'a river embankment at night in thick fog, old street lamps in a row fading into the mist, black water, a single figure in a long coat standing far away by the railing',
     'fog slowly rolls along the river, lamps glow and dim, the distant figure turns away and walks into the mist, keep pixel art style'),
    ('k7', 'a dark courtyard between old wooden houses in an industrial district at night, snow and slush, a black 1990s BMW sedan with its headlights on, exhaust vapour in the cold air',
     'the car headlights flash on and slowly sweep across the snowy courtyard as the car starts to roll forward, exhaust vapour swirls, keep pixel art style'),
    ('k8', "Christ's Resurrection Church in Kaunas seen from below at night: a long white flat-roofed 1930s functionalist concrete church with a very tall slender rectangular white tower with plain vertical window slits, dark and unfinished, no spire, no gothic details, standing on a hill above old wooden houses, snow falling, a few crows, dramatic low clouds",
     'slow tilt up the dark tower, snow falls, clouds drift, crows fly past, keep pixel art style'),
    ('k9', 'a cork evidence board in a dark office: black and white photographs of people with faces turned away or in shadow, index cards, pins connected by red string, a hand-drawn city map, lamp light',
     'slow push in towards the centre of the board, red strings tremble slightly, the lamp light flickers, keep pixel art style'),
]
VOICE = ('Enceladus', 'Lithuanian language. A tired 39-year-old detective narrating a film noir trailer. Low, calm, close to the microphone, unhurried but natural pace, quiet tension.',
         'Devyniasdešimt ketvirtieji. Kaunas dar mokosi būti laisvas. <short pause> Naktimis čia sninga tyliau, nei kalba žmonės. <short pause> '
         'Kiekvienas kažką slepia. Kaimynas. Kolega. Visas miestas. <short pause> Mano vardas – Linas Vaičiulis. Kriminalinė policija. <short pause> '
         'Penkios bylos. Viena žiema. Ir vienas ženklas, kurį kažkas jau matė. <short pause> O kai kurios paslaptys laukia ilgiau nei žmonės.')
MUSIC = ('Dark 1990s film noir trailer score: slow pulsing analog synthesizer pad, plucked upright double bass, distant muted trumpet, '
         'cold winter atmosphere, tension slowly building, ending on a deep low hit, instrumental, no vocals, about 60 seconds.')

def frames(names):
    todo = [s for s in SHOTS if not names or s[0] in names]
    with ThreadPoolExecutor(3) as ex:
        print(list(ex.map(lambda s: genr.genr(os.path.join(W, s[0] + '.png'), 'google:4@3', '1K', REFP + STYLE + s[1], [REF]), todo)))

def clip(s):
    name, _, motion = s
    if gen.spent() > gen.CAP: print('CAP reached'); return False
    img = os.path.join(W, name + '.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', img, '-vf', 'scale=1280:720:flags=neighbor', '-q:v', '2', os.path.join(W, name + '_in.jpg')], check=True)
    u = str(uuid.uuid4())
    t = {'taskType': 'videoInference', 'taskUUID': u, 'model': KLING, 'positivePrompt': motion,
         'inputs': {'frameImages': [{'image': 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(W, name + '_in.jpg'), 'rb').read()).decode(), 'frame': 'first'}]},
         'duration': 5, 'outputFormat': 'MP4', 'deliveryMethod': 'async', 'includeCost': True}
    open(os.path.join(W, 'pending.txt'), 'a').write(f'{name} {u}\n')
    d = GA.post([t])
    if d.get('errors'): print(name, 'ERR', json.dumps(d['errors'])[:500]); return False
    for i in range(80):
        time.sleep(10)
        try: d = GA.post([{'taskType': 'getResponse', 'taskUUID': u}])
        except Exception as e: print(name, 'poll', str(e)[:80]); continue
        if d.get('errors'): print(name, 'ERR', json.dumps(d['errors'])[:300]); return False
        for x in d.get('data', []):
            b = x.get('videoBase64Data') or next((x[k] for k in x if 'ase64' in k), None)
            if b or x.get('status') == 'success':
                out = os.path.join(W, name + '.mp4')
                if b: open(out, 'wb').write(base64.b64decode(b))
                elif x.get('videoURL'):  # vaizdo įrašai grąžinami tik nuoroda (vm.runware.ai) – ji turi būti leista tinklo nustatymuose
                    U = os.path.join(W, 'urls.json'); d2 = json.load(open(U)) if os.path.exists(U) else {}; d2[name] = x['videoURL']; json.dump(d2, open(U, 'w'), indent=1)
                    b = subprocess.run(['curl', '-s', '-f', '-m', '120', '-o', out, x['videoURL']]).returncode == 0
                gen.log({'file': f'trailer/{name}.mp4', 'model': KLING, 'cost': float(x.get('cost') or 0), 'uuid': u, 't': time.time()})
                ok = bool(b) and os.path.getsize(out) > 10000
                print(name, 'OK' if ok else 'NEGAUTA', x.get('cost'), f'iš viso {gen.spent():.3f}'); return ok
    print(name, 'timeout'); return False

def clips(names):
    todo = [s for s in SHOTS if not names or s[0] in names]
    with ThreadPoolExecutor(3) as ex: print(list(ex.map(clip, todo)))

def voice():
    v, style, text = VOICE; u = str(uuid.uuid4())
    t = {'taskType': 'audioInference', 'taskUUID': u, 'model': 'google:gemini@3.8-flash-tts', 'speech': {'text': text, 'voice': v}, 'settings': {'style': style},
         'outputFormat': 'MP3', 'outputType': 'base64Data', 'deliveryMethod': 'async', 'includeCost': True}
    os.makedirs('raw', exist_ok=True); d = GA.post([t])
    if d.get('errors'): print('ERR', d['errors']); return
    GA.poll('anonsas_balsas', u, 'google:gemini@3.8-flash-tts')
    os.replace('raw/anonsas_balsas.mp3', os.path.join(W, 'voice.mp3'))

def music():
    GA.MUSIC['anonsas_muzika'] = MUSIC; os.makedirs('raw', exist_ok=True)
    if GA.music('anonsas_muzika'): os.replace('raw/anonsas_muzika.mp3', os.path.join(W, 'music.mp3'))

if __name__ == '__main__':
    cmd, names = sys.argv[1], sys.argv[2:]
    {'frames': lambda: frames(names), 'clips': lambda: clips(names), 'voice': voice, 'music': music}[cmd]()
