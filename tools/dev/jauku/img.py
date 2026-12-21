# Stasė, VPK kabinetas 2–3 bylose, skaitymo ir vakaro pabaigos vaizdai
import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools', '/home/claude/kauno-seseliai/tools/prompts']
import genr, trailer, chars
from concurrent.futures import ThreadPoolExecutor
Z = '/home/claude/kauno-seseliai/zaidimas/img/'
SAME = (' Keep EVERYTHING else exactly the same: same office, same walls, board, desks, computers, composition and camera angle, same detailed pixel art style and muted palette. Lithuania, 1994. No text, no letters.')
S = trailer.REFP + trailer.STYLE
J = {
 'stase_calm': ('1K', "Edit this portrait: replace the woman with a DIFFERENT woman, a 66-year-old police archivist: silver-grey hair in a neat bun, no headscarf, small round glasses on a thin chain, a plum-coloured knitted cardigan over a white blouse with a small amber brooch, warm intelligent wrinkled face, calm expression, looking at the viewer. Keep exactly the same pixel art style, framing, size, dark background, warm light from the left and teal rim light.", [Z+'p/ona_calm.png']),
 'stase_fig': ('1K', "Full-body standing figure of the woman from the first image (silver bun, round glasses, plum cardigan, white blouse), wearing a long dark grey wool skirt and simple black shoes, holding a cardboard file folder against her chest, standing straight, three-quarter view, whole body from head to feet visible, on a plain flat light grey background, same pixel art style and proportions as the second image.", None),
 'c2_hq': ('1K', "Edit this image: the same police office on a quiet foggy winter MORNING: soft grey daylight and thick fog in the window instead of night, nobody in the room, on the front left desk two steaming coffee mugs and an open paper bag with pastries, a small potted plant on the window sill, two dark coats hanging by the door." + SAME, [Z+'s/c4_hq.png']),
 'c3_hq': ('1K', "Edit this image: the same police office on a very frosty early winter MORNING: window panes covered with frost ferns, pale pink-blue dawn light, nobody in the room, a small electric heater with glowing orange coils on the floor next to the main desk, a thick grey knitted scarf over the office chair, a thermos and two glasses of tea on the front left desk." + SAME, [Z+'s/c4_hq.png']),
 'skaitymas': ('1K', S + "a very cozy quiet scene, close view of a detective's wooden desk at night by a window: a green banker's lamp casting a warm pool of light on a blank open notebook and closed brown envelopes, two steaming cups of tea, a magnifying glass, a small radio, a knitted blanket over the chair, big soft snowflakes falling outside the dark window, the lower half of the picture calm and dark, nobody in the frame, no text, cinematic wide 16:9", [trailer.REF]),
 'vakaras': ('1K', S + "a peaceful late winter night: two people in long coats seen from far behind, a man and a woman walking away side by side down a snowy old town street under warm street lamps, two pairs of footprints behind them, fresh snow falling, one window lit above, blue night, calm and tender mood, no text, cinematic wide 16:9", [trailer.REF]),
}
def job(k):
    o = f'{k}.png'
    if os.path.exists(o): return k
    res, p, refs = J[k]
    if k == 'stase_fig': refs = ['stase_calm.png', 'fref.png']
    return genr.genr(o, 'google:4@3', res, p, refs)
if __name__ == '__main__':
    from PIL import Image
    f = Image.open(Z+'f/danute.png').convert('RGBA'); bg = Image.new('RGBA', (f.width+40, f.height+20), (190,190,190,255)); bg.paste(f, (20,10), f); bg.convert('RGB').resize((bg.width*6, bg.height*6), Image.NEAREST).save('fref.png')
    with ThreadPoolExecutor(5) as ex: print(list(ex.map(job, [k for k in J if k != 'stase_fig'])))
    print(job('stase_fig'))
    def emo(e): 
        o=f'stase_{e}.png'
        return os.path.exists(o) or genr.genr(o,'google:4@3','0.5K', chars.EDIT + chars.EMO[e] + '.', ['stase_calm.png'])
    with ThreadPoolExecutor(3) as ex: print(list(ex.map(emo, ['happy','sad','nervous'])))
