import sys, json, os
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genvoice
from prompts.voice2 import V
from concurrent.futures import ThreadPoolExecutor
cand=json.load(open('/home/claude/asrtool/cand.json'))
EXTRA=' Speak at a natural but unhurried pace; pronounce every single word fully and correctly in standard Lithuanian, do not skip, swallow or merge words.'
names=[]
for k in cand:
    for t in (1,2):
        n=f'v_{k}_t{t}'
        if os.path.exists(f'raw/{n}.mp3'): continue
        v=dict(V['v_'+k]); v['style']=v['style']+EXTRA; genvoice.V[n]=v; names.append(n)
with ThreadPoolExecutor(6) as ex: r=list(ex.map(genvoice.tts, names))
print('failed', [n for n,x in zip(names,r) if not x])
