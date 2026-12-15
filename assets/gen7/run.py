import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools', '/home/claude/kauno-seseliai/tools/prompts']
import genr, chars
from concurrent.futures import ThreadPoolExecutor
C = {
 'sharas': "a 38-year-old bald Lithuanian debt collector from the Šančiai district of Kaunas: completely shaved head, thick neck, a small scar through one eyebrow, stubble, heavy gold chain over a black velour tracksuit jacket, black leather jacket on top. Cold smirking look.",
 'erna': "a 41-year-old flashy Kaunas bar owner, a classic loud 'barakuda' type: bleached platinum hair with visible dark roots teased high, heavy black eyeliner, bright fuchsia lipstick, tanned skin, big gold hoop earrings, leopard-print top, long red nails.",
 'algis': "a 59-year-old Kaunas taxi driver: grey walrus moustache, flat cap, tired kind eyes, old brown leather jacket over a green knitted sweater, a small green-and-white basketball pin on the collar.",
 'danguole': "a 54-year-old taxi dispatcher from the Petrašiūnai district: short permed reddish-brown curly hair, reading glasses on a chain, warm round face, thick grey cardigan over a floral blouse, a headset with microphone around her neck.",
 'ramas': "a 45-year-old bald car-wash owner from Žemieji Šančiai in Kaunas: shiny shaved head, big belly, red cheeks, white sleeveless tank top under an open quilted vest, thick gold chain, hairy arms with a faded tattoo. Smug grin.",
 'vilma': "a 42-year-old Kaunas 'barakuda' woman: very blonde long hair extensions, orange fake tan, overdrawn glossy lips, thin drawn eyebrows, pink velour tracksuit jacket, long rhinestone nails, many gold rings. Sassy look.",
 'algirdas': "a 60-year-old elegant restaurant owner from Panemunė: swept-back silver hair, neat short grey beard, navy cashmere sweater with a patterned silk scarf, expensive watch. Calm, smooth charm.",
 'jurga': "a 27-year-old waitress from Panemunė: dark hair in a practical ponytail, freckles, no makeup, black work shirt with a white apron. Honest, slightly nervous look.",
}
ST = ' Detailed dark moody pixel art, same style as the reference: muted desaturated palette, soft cinematic light, realistic proportions, wide landscape composition. No text, no letters, no readable signs, no watermark, no people.'
SC = [
 ('c1_sanciai', 'ref_int.png', 'Interior of a small smoky neighbourhood bar in the Žemieji Šančiai district of Kaunas at night: a worn wooden counter on the right with beer taps and an old espresso machine, shelves of cheap vodka and brandy, a TV high on the wall showing a basketball game, a green-and-white basketball fan scarf pinned above the bar, plastic flowers, a blinking slot machine in the left corner, small tables with plastic tablecloths, a window to a snowy street with old wooden houses, an open school notebook and a calculator lying on the counter. Empty floor space in the middle.'),
 ('c2_ratas', 'ref_int.png', 'Interior of an old taxi company garage and dispatch room in the Petrašiūnai district of Kaunas at night: two old taxis with roof signs parked inside on the left, a glass dispatcher booth on the right with a radio set, a big wall calendar, a thermos and an ashtray, a large logbook open on the desk, oil stains on the concrete, through a high window the tall striped chimneys of the Petrašiūnai power plant in the snow. Empty floor space in the middle.'),
 ('c3_plovykla', 'ref_int.png', 'Interior of a small home-made car wash in an old Soviet garage block in Žemieji Šančiai, Kaunas at night: one washing bay with foam on the wet concrete floor and a drain, a pressure washer hose, buckets and sponges, a radio on a shelf, a plastic chair, a metal trash bin by the door, a calendar on the wall and a fluorescent tube light, steam in the cold air. Empty floor space in the middle.'),
 ('c4_restoranas', 'ref_int.png', 'Interior of a cosy wooden restaurant in Panemunė, Kaunas at night: warm lamps, white tablecloths, a stone fireplace, big windows looking out to the dark Nemunas river and snowy pine trees, a reception lectern with an open reservations book near the entrance on the left, a bar with wine glasses on the right. Empty floor space in the middle.'),
 ('ext_sanciai', 'ref_land.png', 'A street in Žemieji Šančiai, Kaunas at night in winter: old one- and two-storey wooden houses with carved window frames, a small corner bar with a dim neon sign and steamed windows, a parked old BMW, snow, and at the end of the street the frozen Nemunas river with pine-covered hills beyond.'),
 ('ext_ratas', 'ref_land.png', 'The Petrašiūnai district of Kaunas at night: an old taxi company yard with a brick garage and several taxis with roof signs, behind it the tall red-and-white striped chimneys of the power plant with steam, Soviet five-storey apartment blocks, snow, sodium street lamps.'),
 ('ext_plovykla', 'ref_land.png', 'A row of old Soviet metal and brick garages in Žemieji Šančiai, Kaunas at night: one garage converted into a small car wash with a hand-painted sign, warm light and steam coming out of its open door, snow and slush, old cars, bare trees.'),
 ('ext_restoranas', 'ref_land.png', 'A wooden restaurant on the bank of the Nemunas river in Panemunė, Kaunas at night in winter: tall pine trees, warm glowing windows, a terrace covered with snow, the dark river beyond with city lights on the far bank.'),
]
def portrait(c):
    return c, genr.genr(f'p/{c}_calm.png','google:4@3','0.5K', chars.STYLE_NEW + C[c] + ' Expression: ' + chars.EMO['calm'] + '.', ['ref_style.png'])
with ThreadPoolExecutor(8) as ex:
    fs=[ex.submit(portrait,c) for c in C] + [ex.submit(genr.genr, f's/{o}.png', 'google:4@3', '0.5K', p + ST, [r]) for o,r,p in SC]
    print([f.result() for f in fs])
