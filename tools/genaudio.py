#!/usr/bin/env python3
"""Garsų generavimas per Runware (audioInference) su išlaidų riba.
Naudojimas: RUNWARE_API_KEY=... CAP=11.3 python3 genaudio.py sfx|music [vardas ...]
Rezultatai: ./raw/<vardas>.wav (efektai) arba .mp3 (muzika)."""
import sys, os, json, uuid, base64, subprocess, time
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import gen

SFX = {  # vardas: (trukmė s, aprašymas)
    # atsitiktiniai aplinkos garsai (vietose groja retkarčiais)
    'ev_trolley': (5, 'a Kaunas trolleybus passing on a snowy street outside, electric motor whine and overhead wire hum, tyres on slush, heard from inside a building through a window, distant'),
    'ev_bells': (6, 'distant church bells ringing over a city in winter evening, heard from far away, soft and reverberant'),
    'ev_phone': (4, 'an old office desk telephone ringing twice in a distant room down a corridor, muffled'),
    'ev_typing': (4, 'someone typing on a keyboard in the next room, short burst, muffled through a wall'),
    'ev_radiator': (3, 'an old cast-iron radiator clanking and ticking as hot water flows, single clank, indoor'),
    'ev_cough': (2, 'a man coughing in a distant room, muffled, single short cough'),
    'ev_siren': (6, 'a distant police siren passing far away across a city at night, fading'),
    'ev_dog': (3, 'a dog barking twice far away in a snowy suburban night'),
    'ev_crow': (3, 'two crows cawing in bare winter trees, outdoors, slightly distant'),
    'ev_ice': (4, 'frozen lake ice cracking and booming deeply far away, winter night, eerie'),
    'ev_car': (5, 'a car passing slowly on a wet snowy street outside at night, tyre hiss, from inside a building'),
    'ev_creak': (3, 'old wooden floorboard creaking under a slow step in the next room, quiet'),
    'ev_door2': (3, 'a heavy door closing far away down a corridor, muffled thud and latch'),
    'ev_wind': (5, 'a gust of cold winter wind whistling around a building corner and rattling a window'),
    'ev_drip': (4, 'slow water drips falling into a puddle in a cold cellar, echoing'),
    'ev_glass': (3, 'a cup being placed on a saucer and a spoon clinking in a distant kitchen, quiet'),
    # Kauno garsai
    'ev_trolley2': (6, 'a city trolleybus pulling up at a stop on a snowy street: electric motor whine winding down, pneumatic doors hissing open and closing, then driving off with a rising electric hum, outdoors, slightly distant, no voices'),
    'ev_soboras': (7, 'large church bells ringing over a European city boulevard in winter, several big bells, rich and reverberant, outdoors, medium distance'),
    'ev_arena': (6, 'distant roar of a basketball arena crowd cheering, heard from several streets away at night, rising and falling, muffled by buildings, no clear words'),
    'ev_funikulierius': (5, 'an old funicular railway car creaking up a hill, steel cable humming and a small bell ringing once, outdoors, distant'),
    'ev_pigeons': (3, 'a flock of pigeons suddenly taking off with fluttering wings in an old town square, outdoors'),
    'ev_gulls': (4, 'a few seagulls crying over a wide river in winter, outdoors, distant'),
    'ev_busker': (6, 'a lone street accordion player far away down a pedestrian boulevard playing a slow melancholic waltz, heard faintly through traffic, outdoors'),
    'ev_neighbors': (4, 'muffled neighbours arguing through the wall of an old apartment block, indistinct voices, no clear words, indoors'),
    'ev_tv': (5, 'a television in the next apartment playing a muffled excited sports commentary, indistinct, heard through the wall'),
    'ev_lift': (4, 'an old elevator in a soviet apartment block clanking, metal doors banging shut and the motor humming, heard from the stairwell'),
    'tr_trolley': (8, 'inside a moving city trolleybus at night: steady electric motor whine, rattling windows, wheels on a slushy road, an occasional bump, no voices'),
    'tr_taxi': (8, 'inside a car driving slowly through a city at night: soft engine hum, windscreen wipers, turn signal ticking, tyres on wet snow, no music, no voices'),
    'tr_highway': (8, 'inside a car on a highway at night: steady engine drone, road noise, one truck passing in the opposite direction, no music, no voices'),
    'click': (1, 'single soft tactile UI click, muted wooden button press, very short, close-miked, no reverb'),
    'tick': (1, 'tiny subtle mechanical tick, like a pocket watch click, very short and quiet'),
    'paper': (2, 'handling a sheet of paper, gentle paper rustle, picking up a document from a desk, close and crisp'),
    'paper2': (1, 'small torn paper scrap sliding across a wooden table, short soft paper swish'),
    'page': (1, 'single page flip of a thin paper document, crisp and quick'),
    'envelope': (2, 'tearing open a paper envelope slowly, crisp paper rip, close-miked'),
    'item': (2, 'picking up a small object and dropping it into a plastic evidence bag, soft rustle and zip'),
    'type': (2, 'short burst of old mechanical typewriter keystrokes, five keys, office room'),
    'beep': (1, 'single short electronic keypad beep, soft, old security keypad'),
    'unlock': (2, 'mechanical lock clicks open and a metal drawer slides out'),
    'wrong': (1, 'soft low error buzz, short, muffled, not harsh'),
    'phone': (2, 'smartphone vibrating twice on a wooden desk'),
    'shutter': (1, 'analog camera shutter click and short film wind'),
    'blip': (1, 'VHS tape deck button press with short tape whir, CCTV recorder'),
    'steps': (3, 'footsteps walking on wet cobblestone street at night, a few slow steps, light rain'),
    'door': (3, 'old heavy wooden door creaking open slowly in an empty building'),
    'stamp': (1, 'heavy rubber stamp pressed firmly onto paper on a desk, single thud'),
    'solve': (3, 'mysterious soft chime resolve, low bell with warm reverb tail, satisfying discovery'),
    'reveal': (4, 'dark cinematic reveal hit, deep low boom with reverse cymbal swell before it, ominous'),
    'heart': (4, 'slow tense human heartbeat, deep and muffled, thriller'),
    'sting': (5, 'short dark suspense sting, low strings stab and a single detuned piano note, noir mystery'),
    'thunder': (6, 'distant rolling thunder over a city at night with light rain'),
}
AMB = {
    'wind': 'cold winter wind blowing through an empty city street at night, soft gusts rising and falling, faint whistle around building corners, dry powdery snow hissing on the ground, continuous seamless ambience, no rain, no music, no voices',
    'blizzard': 'strong snowstorm blizzard in a city at night, howling wind gusts, snow lashing against walls and windows, loose metal rattling in the wind, continuous seamless ambience, no rain, no music, no voices',
    'thaw': 'winter thaw in a city street, melting snow dripping from roofs and gutters, water trickling in drainpipes, tyres splashing through slush, continuous seamless ambience, no music, no voices',
    'rain': 'steady light rain on a city street at night, rain hitting pavement and windowsills, distant tyre hiss on wet road, continuous seamless ambience, no music, no voices',
    'hq': 'police station office at night ambience: low fluorescent light hum, air conditioning, faint distant keyboard typing, one distant muffled phone ring, no clear speech, no music',
    'office': 'quiet office room tone at night: fluorescent light hum, soft air conditioning, very faint distant traffic, no voices, no music',
    'hall': 'large empty concert hall room tone, very faint distant murmur of people far away, airy reverberant space, quiet and continuous, no music',
    'backstage': 'theatre backstage ambience: ventilation hum, distant muffled footsteps on wooden floor, far-away door, quiet, no music, no voices',
    'cafe': 'quiet theatre foyer cafe ambience: soft clinking of cups and spoons, distant indistinct murmur, espresso machine hiss far away, no music',
    'yard': 'cold winter night in a city courtyard: light wind between buildings, distant traffic hum, a dripping gutter, quiet, no voices',
    'flat': 'quiet apartment at night: refrigerator hum, faint radiator ticking, muffled distant city outside the window, no voices, no music',
    'archive': 'silent old archive room: very quiet room tone, old building creaks, faint ventilation, occasional settling sound, no voices',
    'lake': 'frozen lake at night in winter: cold wind over open ice, distant deep creaking of ice, lonely and empty, no voices',
    'basement': 'damp cellar ambience: slow water drips echoing, low boiler hum, distant pipes knocking softly, no voices',
    'ruins': 'burnt house ruins in winter: faint smoldering embers crackling, cold wind through broken windows, slow dripping water, no voices',
    'garden': 'winter garden at night by a wooden shed: wind in bare trees, branches creaking, distant dog barks once, no voices',
    'gas': 'gas station at night: buzzing fluorescent canopy lights, distant highway traffic, low fuel pump hum, light wind, no voices',
    'dealer': 'used car showroom: quiet showroom ventilation hum, muffled street traffic outside the glass, far-away car door closing, no voices',
    'notary': 'quiet old law office at night: heavy silence, old building room tone, faint radiator hiss, very distant city traffic, no voices',
    'lobby': 'modern office building lobby at night: ventilation hum, quiet reverberant hall, distant elevator hum, no voices',
}
MUSIC = {
    'radio1': 'Early 1990s Eastern European pop-rock radio hit, instrumental only: bright analog synth lead, chorus electric guitar, drum machine with gated snare, bass guitar, upbeat 118 BPM, catchy and slightly naive, sounds like a 1994 FM radio song, no vocals.',
    'radio2': 'Slow early 1990s synth pop ballad, instrumental only: soft DX7 electric piano, warm synth pads, saxophone melody, drum machine, romantic and a bit melancholic, sounds like late-night 1994 FM radio, no vocals.',
    'title': 'Dark noir mystery main theme for a detective game title screen. Slow, about 70 BPM. Solo melancholic piano melody over deep cinematic drones, distant solo cello, soft vinyl crackle and gentle rain ambience. Minimal, haunting, elegant, premium. Instrumental only, no vocals.',
    'hub': 'Nocturnal city noir ambient for a detective office at night. Soft Rhodes electric piano chords, lonely muted trumpet phrases far away, brushed drums very quiet, warm upright bass, rain on the window. Slow, melancholic, smoky, calm background for reading case files. Instrumental only, no vocals.',
    'investigate': 'Subtle investigation underscore for exploring a crime scene. Around 80 BPM, muted pulsing synth bass, sparse plucked strings, low airy pads, soft ticking clock texture. Mysterious and focused, unobtrusive background for thinking, no dominant melody. Instrumental only, no vocals.',
    'interrogate': 'Tense interrogation room underscore. Slow building tension, low drones, quiet heartbeat-like pulse, dissonant string swells, occasional dark piano notes. Restrained, cinematic psychological thriller. Instrumental only, no vocals.',
    'accuse': 'Climactic dark orchestral cue for the final accusation in a detective story. Deep taiko percussion, urgent low strings ostinato, rising brass, building tension toward revelation. Cinematic and dramatic. Instrumental only, no vocals.',
    'ten1': 'Minimal tension underscore: a very low soft heartbeat-like pulse at 60 BPM with a quiet deep sub drone underneath, nothing else, no melody, sparse and dark, constant level so it can loop. Instrumental only, no vocals.',
    'ten2': 'Tense psychological thriller underscore at 60 BPM: low sustained dissonant string cluster slowly swelling, a quiet ticking clock, sparse low piano notes, no melody, dark, constant intensity so it can loop. Instrumental only, no vocals.',
    'ten3': 'High tension interrogation climax underscore at 60 BPM: urgent low string ostinato, pounding deep drum pulse, dissonant brass swells, dark and claustrophobic, no melody, constant intensity so it can loop. Instrumental only, no vocals.',
    'ending': 'Bittersweet resolution theme after a crime is solved. Soft solo piano and warm strings, calm and reflective, dark but hopeful, slow tempo, cinematic ending credits feel. Instrumental only, no vocals.',
}

def run(task, out):
    if gen.spent() > gen.CAP: print('CAP reached'); return False
    body = json.dumps([task])
    for a in range(3):
        try:
            r = subprocess.run(['curl', '-s', '--max-time', '420', 'https://api.runware.ai/v1', '-H', 'Content-Type: application/json', '-H', f'Authorization: Bearer {gen.KEY}', '-d', '@-'], input=body, capture_output=True, text=True, timeout=440)
            d = json.loads(r.stdout)
            if d.get('errors'): print(out, 'ERR', d['errors'][0].get('message', '')[:200]); time.sleep(3); continue
            x = d['data'][0]
            b = x.get('audioBase64Data') or x.get('base64Data')
            if not b:
                k = [k for k in x if 'ase64' in k]; b = x[k[0]] if k else None
            if not b: print(out, 'no data keys', list(x.keys())); return False
            open(out, 'wb').write(base64.b64decode(b))
            gen.log({'file': out, 'model': task['model'], 'cost': x.get('cost', 0), 'uuid': task['taskUUID']})
            print(out, 'OK', x.get('cost')); return True
        except Exception as e:
            print(out, 'EXC', str(e)[:200]); time.sleep(3)
    return False

def amb(name):
    t = {'taskType': 'audioInference', 'taskUUID': str(uuid.uuid4()), 'model': 'mirelo:1@1', 'positivePrompt': AMB[name], 'duration': 10,
         'outputType': 'base64Data', 'outputFormat': 'WAV', 'numberResults': 1, 'includeCost': True}
    return run(t, f'raw/amb_{name}.wav')

def sfx(name):
    dur, p = SFX[name]
    t = {'taskType': 'audioInference', 'taskUUID': str(uuid.uuid4()), 'model': 'mirelo:1@1', 'positivePrompt': p, 'duration': dur,
         'outputType': 'base64Data', 'outputFormat': 'WAV', 'numberResults': 1, 'includeCost': True}
    return run(t, f'raw/{name}.wav')

def post(tasks):
    r = subprocess.run(['curl', '-s', '--max-time', '120', 'https://api.runware.ai/v1', '-H', 'Content-Type: application/json', '-H', f'Authorization: Bearer {gen.KEY}', '-d', '@-'], input=json.dumps(tasks), capture_output=True, text=True, timeout=140)
    return json.loads(r.stdout)

def music(name):
    # Muzika generuojama ilgai: siunčiama asinchroniškai, UUID įrašomas iš karto, rezultatas laukiamas per getResponse.
    if gen.spent() > gen.CAP: print('CAP reached'); return False
    u = str(uuid.uuid4())
    open('pending.txt', 'a').write(f'{name} {u}\n')
    t = {'taskType': 'audioInference', 'taskUUID': u, 'model': 'minimax:music@2.6', 'positivePrompt': MUSIC[name], 'deliveryMethod': 'async',
         'settings': {'instrumental': True}, 'outputType': 'base64Data', 'outputFormat': 'MP3', 'numberResults': 1, 'includeCost': True}
    d = post([t])
    if d.get('errors'): print(name, 'ERR', d['errors'][0].get('message', '')[:200]); return False
    return poll(name, u)

def poll(name, u, model='minimax:music@2.6'):
    for i in range(90):
        time.sleep(10)
        try: d = post([{'taskType': 'getResponse', 'taskUUID': u}])
        except Exception as e: print(name, 'poll exc', str(e)[:100]); continue
        if d.get('errors'): print(name, 'ERR', d['errors'][0].get('message', '')[:200]); return False
        for x in d.get('data', []):
            b = x.get('audioBase64Data') or next((x[k] for k in x if 'ase64' in k), None)
            if b:
                open(f'raw/{name}.mp3', 'wb').write(base64.b64decode(b))
                gen.log({'file': f'raw/{name}.mp3', 'model': model, 'cost': x.get('cost', 0), 'uuid': u})
                print(name, 'OK', x.get('cost')); return True
            if x.get('status') not in (None, 'processing', 'pending', 'queued'): print(name, 'status', x.get('status')); 
    print(name, 'timeout'); return False

if __name__ == '__main__':
    kind = sys.argv[1]
    os.makedirs('raw', exist_ok=True)
    if kind == 'poll':
        poll(sys.argv[2], sys.argv[3]); sys.exit()
    names = sys.argv[2:] or list({'sfx': SFX, 'amb': AMB, 'music': MUSIC}[kind])
    f = {'sfx': sfx, 'amb': amb, 'music': music}[kind]
    with ThreadPoolExecutor(3 if kind == 'music' else 4) as ex: res = list(ex.map(f, names))
    print('failed', [n for n, r in zip(names, res) if not r], 'spent total', round(gen.spent(), 3))
