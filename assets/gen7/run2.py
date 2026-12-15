import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools', '/home/claude/kauno-seseliai/tools/prompts']
import genr, chars
from concurrent.futures import ThreadPoolExecutor
E_ = {'sharas':['smug','angry','nervous','scared'],'erna':['happy','angry','smug','nervous'],'algis':['happy','nervous','sad','angry'],'danguole':['happy','nervous','sad','scared'],
      'ramas':['smug','nervous','angry','scared'],'vilma':['smug','angry','nervous','happy'],'algirdas':['smug','sad','nervous','angry'],'jurga':['nervous','scared','sad','happy']}
SPR = {
 'sharas':'a 38-year-old bald heavy-set man, black velour tracksuit trousers, black leather jacket, gold chain, white sneakers, hands in jacket pockets',
 'erna':'a 41-year-old woman with teased bleached hair, leopard-print top, black leather mini skirt, black tights, high-heeled boots, short fake-fur jacket, holding a cigarette',
 'algis':'a 59-year-old man with grey moustache and flat cap, brown leather jacket, grey trousers, holding car keys',
 'danguole':'a 54-year-old woman with permed curly reddish hair, grey cardigan over floral blouse, long dark skirt, warm slippers, holding a mug, headset around her neck',
 'ramas':'a 45-year-old bald man with a big belly, white tank top, open quilted vest, black tracksuit trousers, rubber boots, gold chain',
 'vilma':'a 42-year-old woman with long very blonde hair, pink velour tracksuit, white platform sneakers, gold jewellery, holding a phone',
 'algirdas':'a 60-year-old man with silver hair and short grey beard, navy cashmere sweater, silk scarf, grey trousers, brown leather shoes',
 'jurga':'a 27-year-old waitress with dark ponytail, black shirt, white apron, black trousers, holding an empty round tray',
}
SP = ("Full-body pixel art character sprite of the SAME person as in the reference portrait: same face, hair, age, build and clothing ({d}). "
     "Standing in a natural relaxed pose, body turned slightly to the left (three-quarter view), the ENTIRE body visible from the top of the head to the shoes, "
     "small in the frame with empty margin around. Background: perfectly flat solid pure bright green (#00FF00), no gradient, no floor, no shadow, no other objects, no text. "
     "Same detailed pixel-art technique, muted desaturated palette and soft warm key light from the upper left as the reference. Realistic adult proportions.")
jobs=[(c,e) for c in E_ for e in E_[c]]
with ThreadPoolExecutor(8) as ex:
    fs=[ex.submit(genr.genr, f'p/{c}_{e}.png','google:4@3','0.5K', chars.EDIT + chars.EMO[e] + '.', [f'p/{c}_calm.png']) for c,e in jobs]
    fs+=[ex.submit(genr.genr, f'f/{c}.png','google:4@3','0.5K', SP.format(d=SPR[c]), [f'p/{c}_calm.png']) for c in SPR]
    print([f.result() for f in fs])
