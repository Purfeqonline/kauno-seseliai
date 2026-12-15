import sys
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
P=("Turn this rough layout sketch into a finished top-down illustrated city map of Kaunas, Lithuania, on a winter night, in detailed pixel art. "
   "Follow the sketch EXACTLY: keep every river (blue), the large reservoir lake on the right, every road (brown lines), every forest (green) and every built-up district (grey) in the same position, shape and width. "
   "Render: dense city blocks seen from above with tiny snowy roofs and warm lit windows, the medieval Old Town with red roofs and church spires on the peninsula where the two rivers meet, a long straight lit boulevard going east from it, tall Soviet apartment blocks in the north-west and east, private houses with gardens, dark snowy pine forests, frozen rivers with ice and snow texture, small bridges where roads cross rivers, warm street lights along the main avenues. "
   "Muted desaturated dark blue-grey palette with warm amber lights, calm and readable like a beautiful game map. Strictly NO text, no labels, no letters, no numbers, no compass, no legend, no frame.")
def job(a):
    model,res,out=a
    return out, genr.genr(out, model, res, P, ['sketch.png'])
jobs=[('google:4@3','1K','m_google.png'),('google:nano-banana@2-lite','1k','m_nano.png')]
with ThreadPoolExecutor(2) as ex: print(list(ex.map(job,jobs)))
