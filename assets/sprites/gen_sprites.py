import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools', '/home/claude/kauno-seseliai/tools/prompts']
import genr, chars
from concurrent.futures import ThreadPoolExecutor
EXTRA = {
 'elena': 'a 40-year-old woman, concert violinist. Light brown hair in a low bun, black sleeveless concert dress, elegant.',
 'petras': 'a 46-year-old heavyset man, building security guard. Short brown hair, thick mustache, dark navy security uniform shirt and trousers.',
 'zita': 'a 58-year-old woman, cleaner. Grey-blond hair with a blue headband, dark blue work overalls, rubber gloves.',
}
D = dict(chars.C); D.update(EXTRA)
P = ("Full-body pixel art character sprite of the SAME person as in the reference portrait: same face, hair, age, build and clothing ({d}). "
     "Standing in a natural relaxed pose, body turned slightly to the left (three-quarter view), arms down, the ENTIRE body visible from the top of the head to the shoes, "
     "small in the frame with empty margin around. Background: perfectly flat solid pure bright green (#00FF00), no gradient, no floor, no shadow, no other objects, no text. "
     "Same detailed pixel-art technique, muted desaturated palette and soft warm key light from the upper left as the reference. Realistic adult proportions.")
def job(pid):
    out = f'{pid}.png'
    if os.path.exists(out): return True
    return genr.genr(out, 'google:4@3', '0.5K', P.format(d=D[pid]), [f'/home/claude/kauno-seseliai/zaidimas/img/p/{pid}_calm.png'])
if __name__ == '__main__':
    ids = sys.argv[1:] or list(D)
    with ThreadPoolExecutor(4) as ex: print(list(ex.map(job, ids)))
