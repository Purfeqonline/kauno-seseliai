# 1994 m. klaidų taisymas lauko vaizduose ir blankesnių scenų perpiešimas. gen.py bazes|ziebt|scenos|orai [vardas…]
import sys, os; W = os.path.dirname(os.path.abspath(__file__)) + '/'; R = os.path.abspath(W + '../../..') + '/'; sys.path[:0] = [R + 'tools']
import genr, gen; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
S = R + 'zaidimas/img/s/'; M = 'google:4@3'
KEEP = ' Change nothing else at all: keep exactly the same composition, framing, camera angle, position and size of every building, tree, pole, wire and object, the same light, weather, colours and the same crisp detailed pixel art technique. No text, no letters, no numbers, no logos, no watermark.'
FIX = {
 'ext_hq': 'the police cars: every car must be a boxy angular Soviet Lada sedan from the 1980s (VAZ-2107 / VAZ-2106 shape: square headlights, flat hood, upright square cabin, thin black bumpers), white with one plain green stripe along the side and a small single blue roof beacon. Same number of cars, each at exactly the same spot and size',
 'ext_slezai': 'the modern car parked on the right: replace it with an early 1990s big boxy German luxury sedan of about 1991 (angular body, square rectangular headlights, upright cabin, thin chrome trim), dark grey, exactly the same spot, size and direction',
 'ext_degaline': 'three things. 1) The green tram on the right becomes a 1980s Soviet trolleybus: boxy white and red city bus body on rubber tyres with two trolley poles on the roof reaching up to the overhead wires, same spot and size. 2) Remove the tram rails completely: the road on the right becomes an ordinary wide snowy asphalt avenue with tyre tracks only. 3) The petrol station canopy edge is completely plain blue and white stripes with no sign, no lettering, no logo',
 'ext_darius': 'the cars: every car must be a used car from the 1980s with a boxy angular body and square headlights (like a 1983 Audi 80 / 100, a 1984 VW Golf II / Passat B2, a 1986 Opel Kadett or Ascona, a Ford Sierra, a Lada). No rounded modern cars. Same number of cars, each at exactly the same spot, colour, direction and size, with the paper price sheets behind the windscreens'}
SHARP = 'Redraw this image as a razor-sharp high-resolution version of itself: identical content, but every edge, outline and small object cleanly and crisply drawn pixel by pixel with clear fine detail and texture instead of the soft blurry upscaled look.'
SH = {'c2_hq': '', 'c2_hq_n': '', 'c3_hq': '', 'c3_hq_n': '', 'hq_board': ' Outside the window there are only ordinary five-storey apartment blocks, no skyscrapers.', 'c0_desk': '', 'c1_room3': '', 'c1_room3_b': '', 'c3_living_burnt': '', 'c4_monitor': ''}
WX = {'ext_hq': 'diena diena_puga diena_sauleta diena_slapia naktis_slapia', 'ext_slezai': 'diena diena_puga diena_sauleta diena_slapia naktis_slapia', 'ext_degaline': 'diena diena_sauleta diena_slapia naktis_slapia', 'ext_darius': 'diena_sauleta diena_slapia naktis naktis_slapia'}
def ref(k):
    o = W + 'in/' + k.replace('@', '__') + '.png'
    if not os.path.exists(o): Image.open(S + k + '.webp').convert('RGB').save(o)
    return o
def run(j):
    n, res, p, refs = j; o = W + n + '.png'
    return n, os.path.exists(o) or genr.genr(o, M, res, p, refs)
what, only = sys.argv[1], sys.argv[2:]; J = []
if what == 'bazes': J = [(k, '1K', 'Edit this image. Change only ' + t + '.' + KEEP, [ref(k)]) for k, t in FIX.items()]
if what == 'scenos': J = [(k, '1K', SHARP + t + KEEP, [ref(k)]) for k, t in SH.items()]
if what == 'orai': J = [(f'{k}__{v}', '0.5K', 'Edit the FIRST image. Change only ' + FIX[k] + '. The SECOND image shows the same place with the correct replacement already drawn: copy those vehicles in shape and position, but light them for the weather and time of day of the first image.' + KEEP, [ref(f'{k}@{v}'), W + k + '.png']) for k in WX for v in WX[k].split()]
if what == 'ziebt_b': J = [('zb', '1K', 'Edit this image. Remove the tram, its overhead wires and pantograph from the blurred background completely: only a dark foggy snowy empty street with soft house silhouettes remains there.' + KEEP, [R + 'tools/dev/trailer/k4.png'])]
if what == 'ziebt_a': J = [('za', '1K', 'Edit this image: the same moment one second earlier. The brass petrol lighter is CLOSED: its lid is shut down on top of the body, so it is one plain closed rectangular brass block with a thin seam and hinge on the left side; no chimney, no wick, no wheel visible. There is NO flame and no fire glow; the leather gloved thumb rests against the edge of the lid, ready to flick it open. The fingers are lit only by the dim street lamp. The hand, sleeve, coat, body of the lighter and background stay in exactly the same place.' + KEEP, [W + 'zb.png'])]
J = [j for j in J if not only or j[0] in only]
with ThreadPoolExecutor(4) as ex: print(list(ex.map(run, J)))
