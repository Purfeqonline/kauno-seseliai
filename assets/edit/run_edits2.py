import sys
sys.path[:0] = ['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
KEEP = ' Keep exactly the same camera angle, framing, architecture, lighting style, color palette and detailed dark pixel-art style. No text, no watermark.'
JOBS = [
 ('c1_room3_b.png', ['ref_c1_room3.png'], 'Edit this image: the room has been hastily ransacked. The leather bag is gone from the chair, the desk drawer is pulled open, sheet music and papers are scattered across the floor, the chair is pushed askew.' + KEEP),
 ('c1_stage_b.png', ['ref_c1_stage.png'], 'Edit this image: the large wooden crate on the right now stands open, its lid removed and leaning against the crate, a black cloth hanging over the edge, and a strip of yellow and black police tape stretched across the right side of the stage.' + KEEP),
 ('c1_yard_b.png', ['ref_c1_yard.png'], 'Edit this image: add a fresh trail of large men\'s shoe footprints in the snow leading from the back door on the right toward the trash bins. Everything else unchanged.' + KEEP),
 ('c2_basement_b.png', ['ref_c2_basement.png'], 'Edit this image: the cellar after a rescue. The mattress is empty with a crumpled old blanket on it, cut plastic zip ties lie on the floor, the door at the top of the stairs is wide open with cold bluish light falling in, and a small yellow evidence marker stands next to the mattress.' + KEEP),
 ('c4_notary_b.png', ['ref_c4_notary.png'], 'Edit this image: the same office late at night with the ceiling lights off. Only one small green desk lamp glows, the room is much darker with deep blue shadows and moonlight from the windows, and the bottom desk drawer is pulled fully open.' + KEEP),
 ('c4_golf.png', ['ref_c2_skydas.png', 'refp_norkus.png', 'refp_kairys.png', 'refp_mantas.png'], 'Create a new wide landscape image in the exact detailed pixel-art style of the first reference image (same pixel size, muted palette, soft light), but a different scene: an amateur souvenir photo at a charity golf tournament on a grey autumn day. Three men stand side by side on a green golf course in front of a white event tent, smiling at the camera: on the left the man from the second reference (tall, grey temples, small chin scar, navy coat), in the middle the man from the third reference (slick grey hair, navy suit, golden tie, holding a golf club), on the right the man from the fourth reference (black buzz cut, blue shield tattoo on his neck, black jacket). Realistic adult proportions. No readable text anywhere.'),
]
def j(a): return genr.genr(a[0], 'google:4@3', '0.5K', a[2], a[1])
with ThreadPoolExecutor(6) as ex: print(list(ex.map(j, JOBS)))
