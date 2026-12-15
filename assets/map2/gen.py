import sys
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
P=("Turn this colour-coded layout sketch into a finished top-down illustrated city map of Kaunas, Lithuania, on a winter night, in detailed pixel art, like a beautiful video game map. "
   "Keep EVERY shape exactly where it is in the sketch: the blue rivers (same course, same bends, same width), the wide blue reservoir, the pale yellow main roads, and every coloured area. "
   "Colour legend: bright red-brown = medieval Old Town with red tile roofs and church spires; brown = dense 1930s city blocks; tan = old wooden houses and villas with gardens; grey = Soviet-era apartment blocks; dark grey = industrial zone with factories and warehouses; black dot = power plant with striped chimneys; white dot = snowy cemetery with crosses; olive = low houses and fields; green and dark green = snowy pine forests and parks; dark background = countryside fields and forest. "
   "Snow on roofs, warm lit windows, warm street lights along the main roads, frozen rivers with ice texture, small bridges where roads cross rivers. Muted desaturated dark blue-grey palette with warm amber lights. "
   "Strictly NO text, no labels, no letters, no numbers, no compass, no legend, no frame, no border.")
jobs=[(m,r,s) for s in ['A','B'] for m,r in [('google:4@3','1K')]]
def job(a):
    m,r,s=a; out=f'm_{s}_{m.split(":")[1].split("@")[0]}.png'
    return out, genr.genr(out, m, r, P, [f'sketch_{s}.png'])
with ThreadPoolExecutor(4) as ex: print(list(ex.map(job,jobs)))
