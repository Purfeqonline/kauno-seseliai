import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
KEEP = ' Keep exactly the same camera angle, framing, architecture, lighting, color palette and detailed dark pixel-art style. No text, no timestamps, no watermark.'
JOBS = [
 ('c1_cctv_t0.png', 'ref_c1_cctv_t1.png', 'Edit this security camera frame: remove the man in the dark coat completely. The door at the end of the corridor is closed. The corridor is empty.' + KEEP),
 ('c3_cctv_pump0.png', 'ref_c3_cctv_pump.png', 'Edit this security camera frame: remove the black SUV and the person completely. The fuel pump island stands empty at night, light snow on the ground.' + KEEP),
 ('c4_cctv_hood0.png', 'ref_c4_cctv_hood.png', 'Edit this security camera frame: remove the hooded person completely. The glass door is closed, the lobby is empty and quiet.' + KEEP),
 ('c0_cctv_fridge.png', 'ref_c0_breakroom.png', 'Edit this image: add a heavyset middle-aged security guard in a dark blue uniform with a mustache, standing at the open fridge, holding a chocolate cake plate and eating a piece with a fork, seen slightly from above like a ceiling camera.' + KEEP),
]
def j(a): return genr.genr(a[0], 'google:4@3', '0.5K', a[2], [a[1]])
with ThreadPoolExecutor(4) as ex: print(list(ex.map(j, JOBS)))
