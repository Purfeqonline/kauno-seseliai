import sys, json
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genvoice
from prompts.voice2 import VO
from concurrent.futures import ThreadPoolExecutor
k=open('/tmp/k0.txt').read().strip()
txt=json.load(open('/tmp/lines.json'))[k]['text']
voice,who=VO['zita']
names=[]
for t in (1,2,3):
    n=f'v_{k}_t{t}'
    genvoice.V[n]=dict(voice=voice, style=f"Lithuanian language, natural native Lithuanian pronunciation. Voice of {who}. Emotion: calm. Speak only the given line, no extra words. Speak at a natural but unhurried pace; pronounce every word fully and correctly.", text=txt)
    names.append(n)
with ThreadPoolExecutor(3) as ex: print(list(ex.map(genvoice.tts, names)))
