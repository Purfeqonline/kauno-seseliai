import sys
sys.path[:0] = ['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
ST = ' Same detailed dark pixel-art style as the reference (same pixel size, muted palette, soft moody light). Realistic adult proportions. No text, no watermark.'
JOBS = [
 ('c0_cctv_empty.png', ['ref_c0_cctv_fridge.png'], 'Edit this security-camera image: remove the man completely, nobody is in the room. The refrigerator door is closed. Everything else exactly the same: same camera angle, framing, furniture, lamp, balloon and lighting.' + ST),
 ('c0_cam_post0.png', ['ref_c0_desk.png'], 'Show this same small police guard-post room as seen by a security camera mounted high in the opposite ceiling corner, looking down diagonally at the desk with the beige computer monitor, keyboard, rotary phone, desk lamp, the cork board and the desk drawer with a small combination padlock. Wide-angle security camera view, slightly grey-green tint. Nobody in the room.' + ST),
 ('c0_under.png', ['ref_c0_breakroom.png'], 'Create a close-up view at floor level under the small table of this break room, lit only by a flashlight beam coming from the viewer, dark surroundings: on the linoleum floor chocolate cake crumbs, a dark smear of chocolate cream, and a single navy-blue uniform button with a small embossed star lying among the crumbs. Table legs and chair legs frame the view.' + ST),
 ('c1_yard_phone.png', ['ref_c1_yard.png'], 'Show this same snowy backyard at night from a different angle: standing near the trash bins and looking back at the heavy metal back door, which is propped slightly open with a brick, warm light spilling out onto the snow, one wall lamp above, gently falling snow, a few women\'s shoe footprints and cigarette butts near the door. Calm, quiet composition centred on the door.' + ST),
 ('c1_crate_close.png', ['ref_c1_stage.png'], 'Create a close-up of the open heavy wooden crate standing backstage, in darkness, lit only by a flashlight beam from the viewer: inside, under a folded black glossy piano lid, lies a violin and a bow wrapped in a black silk scarf. Dusty wooden planks, deep shadows.' + ST),
 ('c2_van_uv.png', ['ref_c2_skydas.png'], 'Show the inside of the cargo area of this dark grey van, seen through its open rear doors at night, lit only by a handheld ultraviolet lamp: the ribbed metal floor shows glowing blue-violet wiped streaks where stains were cleaned with bleach, and a single long red hair glows near a seat anchor. Very dark everywhere else.' + ST),
 ('c3_shed_in.png', ['ref_c3_garden.png'], 'Show the interior of the small wooden garden shed from this image, at night, lit only by a flashlight beam from the doorway: a stained mattress with old blankets, a thermos, a stack of worn books, a candle stub in a jar, and a pair of burnt woollen gloves on the plank floor. Cold, poor, lived-in.' + ST),
]
def j(a): return genr.genr(a[0], 'google:4@3', '0.5K', a[2], a[1])
with ThreadPoolExecutor(7) as ex: print(list(ex.map(j, JOBS)))
genr.genr('c0_cam_post1.png', 'google:4@3', '0.5K', 'Edit the first image: the uniformed guard with a moustache from the second reference image now stands at the desk, bending down and putting a white cardboard cake box into the open desk drawer, looking over his shoulder. Keep exactly the same camera angle, room, furniture and grey-green security-camera tint.' + ST, ['c0_cam_post0.png', 'refp_petras.png'])
print('done')
