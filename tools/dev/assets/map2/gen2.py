import sys
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
P=("Turn this colour-coded layout sketch into a finished top-down illustrated city map of Kaunas, Lithuania, in the winter of 1994, at night, in detailed pixel art, like a beautiful video game map. "
   "Keep EVERY shape exactly where it is in the sketch: the blue rivers (same course, same bends, same width), the wide blue reservoir, the pale yellow main roads, and every coloured area. "
   "Area legend: red-brown = medieval Old Town with red tile roofs and church spires; brown = dense 1930s city blocks; tan = old wooden houses and villas with gardens; light grey = Soviet-era panel apartment blocks; dark grey = industrial zone with factories and warehouses; dark green = forest or oak park; pale grey-white oval = cemetery; grey-olive = airfield. "
   "Each small bright coloured marker is ONE landmark building, drawn at exactly that spot, bigger and more detailed than the houses around it and lit by warm light: "
   "orange circle = medieval red-brick castle with one round tower by the river confluence; yellow circle = town hall with a tall white baroque tower in a square; red-orange circle = large gothic brick cathedral; "
   "cyan circle = 1930s museum building with a garden; pink circle = 1930s modernist cinema with a vertical lit sign; magenta rectangles = two unfinished concrete high-rise skeletons with empty window holes and a crane; "
   "small lime circle = short steep funicular track up the hill; white circle = white neo-byzantine church with domes and columns at the end of a long boulevard; "
   "cream circle = huge white unfinished modernist church with a very tall slender tower on top of the hill; green rectangle = large rounded 1930s sports hall; purple rectangle = long neoclassical railway station with platforms and tracks; "
   "dark red rectangle = long red-brick army barracks; black circle = power plant with tall smoking chimneys; light pink circle = baroque monastery with a big green dome by the reservoir; cyan rectangle = concrete dam across the river with a hydroelectric power station. "
   "Snow on roofs, warm lit windows, warm street lights along the main roads, frozen rivers with ice texture, small bridges where roads cross rivers. Muted desaturated dark blue-grey palette with warm amber lights. "
   "It is 1994: no modern glass towers, no shopping malls, no modern arenas or stadium roofs, no wind turbines. "
   "Strictly NO text, no labels, no letters, no numbers, no compass, no legend, no frame, no border, no markers or pins.")
def job(a):
    s,v=a; out=f'm2_{s}_{v}.png'
    return out, genr.genr(out, 'google:4@3', '2K', P, [f'sketch2_{s}.png'])
jobs=[(s,v) for s in (sys.argv[1:] or ['A','B']) for v in (1,2)]
with ThreadPoolExecutor(4) as ex: print(list(ex.map(job,jobs)))
