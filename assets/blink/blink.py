import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
P = '/home/claude/kauno-seseliai/zaidimas/img/p/'
PROMPT = ("Edit this exact pixel art portrait: the person's eyes are now fully CLOSED in a natural mid-blink (upper eyelids down, eyelashes visible). "
          "Change NOTHING else at all: identical face, expression of the mouth, hair, clothes, background, lighting, framing, colours and pixel art style. Same image size.")
names = sys.argv[1:]
def job(n):
    return n, genr.genr(f'raw/{n}.png', 'google:nano-banana@2-lite', '1k', PROMPT, [P + n + '.png'])
os.makedirs('raw', exist_ok=True)
with ThreadPoolExecutor(6) as ex: print(list(ex.map(job, names)))
