import sys
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
P=("Re-render this exact city map as one crisp, coherent, high-detail pixel art illustration. Keep EVERYTHING exactly where it is: every river, bridge, road, block, park, forest and every building, "
   "and especially keep each of the large landmark buildings exactly in its place, with the same shape, size and type (castle, town hall, cathedral, museum, cinema, unfinished concrete skeletons with a crane, domed church, tall white church tower, oval sports hall, railway station, barracks, power plant with chimneys, monastery, dam). "
   "Make the landmarks blend naturally into the map: same three-quarter view, snow on their roofs, warm lit windows, same muted night palette. Sharpen the blurry parts to crisp pixel art. "
   "Do NOT add any new buildings, churches, domes, towers, cranes or factories that are not already in the image, and do not remove any. Winter night in Kaunas, 1994. Strictly no text, no labels, no letters, no numbers, no markers, no frame.")
def job(s):
    Image.open(f'map_{s}.jpg').resize((2730,1536),Image.LANCZOS).save(f'in_{s}.png')
    return s, genr.genr(f'h_{s}.png','google:4@3','2K',P,[f'in_{s}.png'])
with ThreadPoolExecutor(2) as ex: print(list(ex.map(job, sys.argv[1:] or ['A','B'])))
