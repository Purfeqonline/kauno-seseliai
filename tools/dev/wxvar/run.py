# Oro variantai lauko vaizdams ir 1994 m. raktinių pastatų kadrai kelionėms.
import sys, os, shutil
sys.path[:0] = ['/home/claude/kauno-seseliai/tools']
import genr, trailer
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
S = '/home/claude/kauno-seseliai/zaidimas/img/s/'
W = os.path.dirname(os.path.abspath(__file__))
KEEP = (" Keep EVERYTHING else exactly the same: same place, same buildings, same composition and camera angle, same objects, cars and people, "
        "the same detailed pixel art style, pixel size and muted palette. Lithuania, 1994. No text, no letters.")
GREY = "Edit this image: show the very same scene in the DAYTIME on a grey overcast winter day: flat cold daylight from a pale grey sky, street lamps and windows unlit, old snow on the ground."
SUN = "Edit this image: show the very same scene in the DAYTIME on a clear, very frosty sunny winter day: pale blue sky, low bright winter sun, long blue shadows on crisp snow, street lamps and windows unlit."
WETN = ("Edit this image: show the very same scene at NIGHT during a winter thaw with cold drizzle: wet shining asphalt and cobbles reflecting the street lamps, "
        "grey slush and puddles, only dirty melting snow left in the corners and on roofs, dripping gutters, damp misty air.")
WETD = ("Edit this image: show the very same scene in the DAYTIME on a grey thawing winter day: wet dark asphalt, slush and puddles reflecting the grey sky, "
        "dirty melting snow piles, light drizzle, street lamps and windows unlit.")
LMDESC = {
 'hale': 'the Kaunas Sports Hall: a 1939 oval modernist hall with a curved roof and long ribbon windows, in an oak park',
 'britanika': '"Britanika": an unfinished 14-storey bare concrete hotel skeleton without windows or facade, a rusty construction crane next to it, a wooden site fence',
 'prisikelimo': 'the Resurrection Church on a hill: a huge white modernist church with a very tall slender rectangular white tower, unfinished and empty, dark windows, no spire',
 'soboras': 'the St. Michael the Archangel church ("Soboras") at the end of a long boulevard: a big white neo-byzantine church with a large blue-green central dome and four smaller domes',
 'respublika': '"Respublika": a tall unfinished bare concrete hotel skeleton, grey concrete frame floors and columns, no windows, an abandoned building site with a fence',
 'romuva': 'the "Romuva" cinema: a small 1930s modernist cinema building with a smooth light plastered facade, a tall narrow vertical glowing sign panel without letters and a flat canopy over the lit entrance, a few people queueing',
 'karo': 'the Vytautas the Great War Museum: a monumental 1930s stone building with a tall square carillon tower, a small square with a monument in front',
 'stotis': 'the Kaunas railway station: a long classical Stalinist-era station building with columns, facing a snowy station square with a few old taxis waiting',
 'pazaislis': 'Pažaislis monastery: a baroque church with a large central dome and two towers, surrounded by low white monastery buildings and a courtyard wall, at the edge of a frozen reservoir and pine forest',
}
def save(src, key):
    Image.open(src).convert('RGB').resize((344, 192), Image.BOX).save(S + key + '.png')
def lm(k):
    raw = f'{W}/lm_{k}_1k.png'
    if not os.path.exists(raw):
        genr.genr(raw, 'google:4@3', '1K', trailer.REFP + trailer.STYLE + 'a view from a car driving past at night in winter 1994: ' + LMDESC[k] +
                  ', street lamps, snow on the ground, nobody in the foreground, cinematic wide 16:9 composition', [trailer.REF])
    save(raw, 'lm_' + k); return k
def var(job):
    key, prompt = job; base = key.split('@')[0]
    raw = f'{W}/{key.replace("@", "__")}.png'
    if not os.path.exists(raw): genr.genr(raw, 'google:4@3', '0.5K', prompt + KEEP, [S + base + '.png'])
    save(raw, key); return key
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'lm':
        names = sys.argv[2:] or list(LMDESC)
        with ThreadPoolExecutor(4) as ex: print(list(ex.map(lm, names)))
    else:
        import json; jobs = json.load(open(sys.argv[2]))
        with ThreadPoolExecutor(5) as ex: print(len(list(ex.map(var, jobs.items()))))
