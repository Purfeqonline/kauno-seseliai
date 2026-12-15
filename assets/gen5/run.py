import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools', '/home/claude/kauno-seseliai/tools/prompts']
import genr, chars
from concurrent.futures import ThreadPoolExecutor
os.makedirs('p', exist_ok=True); os.makedirs('f', exist_ok=True); os.makedirs('s', exist_ok=True)
C = {
 'minde': "a 26-year-old man from Kaunas Šilainiai district, stage technician. Very short buzz-cut hair, light stubble, slightly crooked nose, a thin silver chain, a black-and-white three-stripe polyester tracksuit jacket zipped up (no logos), a green-and-white basketball fan scarf around the neck. Cheeky, streetwise look.",
 'karina': "a 24-year-old woman from Kaunas, nail technician. Long straight platinum-blonde hair, long false eyelashes, glossy nude lips, perfectly drawn eyebrows, small gold hoop earrings, a beige faux-fur coat over a black top, long pink almond-shaped nails visible near the face. Confident but wary look.",
}
SPR = {
 'minde': 'a 26-year-old man, buzz cut, black-and-white three-stripe tracksuit (jacket and trousers, no logos), white sneakers, green-and-white fan scarf, thin silver chain, hands in pockets',
 'karina': 'a 24-year-old woman, long platinum-blonde hair, beige faux-fur coat, black skinny jeans, white chunky sneakers, small handbag, holding a phone with long pink nails',
}
SP = ("Full-body pixel art character sprite of the SAME person as in the reference portrait: same face, hair, age, build and clothing ({d}). "
     "Standing in a natural relaxed pose, body turned slightly to the left (three-quarter view), the ENTIRE body visible from the top of the head to the shoes, "
     "small in the frame with empty margin around. Background: perfectly flat solid pure bright green (#00FF00), no gradient, no floor, no shadow, no other objects, no text. "
     "Same detailed pixel-art technique, muted desaturated palette and soft warm key light from the upper left as the reference. Realistic adult proportions.")
ST = ' Detailed dark moody pixel art, same style as the reference: muted desaturated palette, soft cinematic light, realistic proportions. No text, no letters, no watermark.'
SC = [
 ('s/k_c1_intro.png', ['ref_style.png'], 'Wide establishing shot of Laisvės alėja pedestrian boulevard in Kaunas, Lithuania, on a snowy December evening: a long straight avenue with bare linden trees, old 1930s modernist buildings with lit shop windows, warm street lamps, a few people in winter coats, and at the far end of the avenue the large white neo-Byzantine church with green-grey domes (St. Michael the Archangel church) glowing. A concert hall entrance with warm light on the right.'),
 ('s/k_c2_intro.png', ['ref_style.png'], 'Wide night shot of the frozen Kaunas Reservoir (Kauno marios) in Lithuania in January: snow-covered ice, a small wooden pier, a lone blue hatchback car parked by the shore with its door open, pine forest, and across the bay the pale baroque Pažaislis monastery church with its dome and two towers faintly lit. Mist, cold moonlight.'),
 ('s/k_c3_intro.png', ['ref_style.png'], 'Night view of Žaliakalnis hill in Kaunas, Lithuania, in winter: a large old wooden 1930s villa burning, orange flames and smoke against the dark sky, fire trucks with blue lights, and on the hilltop above the tall white modernist tower of the Christ\'s Resurrection Church. Snow, bare trees, neighbours watching from the street.'),
 ('s/k_c4_intro.png', ['ref_style.png'], 'Night view of Kaunas Old Town Town Hall Square (Rotušės aikštė), Lithuania, in February: the tall white baroque-gothic town hall with its slim white tower (\"the White Swan\"), surrounding old houses with a few lit windows, wet snow, an unmarked dark car parked, a single lit window in a corner building above a notary office sign light.'),
 ('s/c3_body1.png', ['ref_style.png'], 'Forensic crime scene photograph inside a burnt-out wooden villa living room: charred walls and floor, soot, a white marble fireplace, and on the floor in front of it a human body completely covered by a grey forensic sheet (nothing of the body visible except the shape), yellow numbered evidence markers 1, 2 and 3 around it, harsh camera flash lighting. Not gory.'),
 ('s/c3_body2.png', ['ref_style.png'], 'Forensic close-up photograph of the sharp corner of a white marble fireplace in a burnt room: a small dark dried stain on the corner edge, a yellow evidence marker and a black-and-white forensic scale ruler placed next to it, camera flash, soot around. Not gory.'),
 ('s/c4_body1.png', ['ref_style.png'], 'Forensic crime scene photograph of a dark wood-panelled notary office at night: an elderly man in a grey suit slumped forward at his desk with his head resting on his crossed arms as if asleep, a desk lamp on, a glass with a little whisky, an empty pill blister pack, a computer monitor showing a document, yellow numbered evidence markers 1 to 3, camera flash. Peaceful, not gory.'),
 ('s/c4_body2.png', ['ref_style.png'], 'Forensic close-up photograph of the inner side of an elderly man\'s left upper arm with the shirt sleeve rolled up, showing a fresh purple-blue oval bruise like finger marks from a strong grip, a black-and-white forensic scale ruler placed next to it, flat camera flash, neutral background. Clinical, not gory.'),
 ('s/c4_body3.png', ['ref_style.png'], 'Forensic close-up photograph of the top of a notary desk: a crystal glass with a little whisky, an empty pill blister pack of ten, a fountain pen, and a printed one-page typed document lying next to a keyboard, yellow evidence markers, camera flash, dark wood.'),
]
def portrait(c):
    return genr.genr(f'p/{c}_calm.png','google:4@3','0.5K', chars.STYLE_NEW + C[c] + ' Expression: ' + chars.EMO['calm'] + '.', ['ref_style.png'])
with ThreadPoolExecutor(8) as ex:
    fs=[ex.submit(portrait,c) for c in C] + [ex.submit(genr.genr, o, 'google:4@3', '0.5K', p + ST, r) for o,r,p in SC]
    print([f.result() for f in fs])
jobs=[(c,e) for c in C for e in ['nervous','angry','scared','happy']]
with ThreadPoolExecutor(8) as ex:
    fs=[ex.submit(genr.genr, f'p/{c}_{e}.png','google:4@3','0.5K', chars.EDIT + chars.EMO[e] + '.', [f'p/{c}_calm.png']) for c,e in jobs]
    fs+= [ex.submit(genr.genr, f'f/{c}.png','google:4@3','0.5K', SP.format(d=SPR[c]), [f'p/{c}_calm.png']) for c in C]
    print([f.result() for f in fs])
print('done')
