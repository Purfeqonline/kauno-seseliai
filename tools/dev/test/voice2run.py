import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools']
import genvoice
from prompts.voice2 import V
genvoice.V.update(V)
from concurrent.futures import ThreadPoolExecutor
names = sys.argv[1:] or list(V)
with ThreadPoolExecutor(5) as ex: r = list(ex.map(genvoice.tts, names))
print('failed', [n for n, x in zip(names, r) if not x])
