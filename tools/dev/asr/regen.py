# Perįgarsina eilutes su žemu atpažinimo balu: kelios versijos, paliekama geriausia (pagal Whisper)
import sys, os, json, shutil
sys.path[:0]=['/home/claude/kauno-seseliai/tools','/home/claude/asrtool']
import genvoice, wh, batch_align
from prompts.voice2 import V
from concurrent.futures import ThreadPoolExecutor
os.chdir('/home/claude/audio/takes')
R=json.load(open('/home/claude/asrtool/res.json'))
L=json.load(open('/tmp/lines.json'))
keys=sys.argv[1].split(',')
tries=int(sys.argv[2]) if len(sys.argv)>2 else 2
EXTRA=' Speak slowly and clearly, pronounce every single word fully and correctly in standard Lithuanian; do not skip or merge words.'
FIX={'vokų':'vokų', }
names=[]
for k in keys:
    for t in range(1,tries+1):
        n=f'v_{k}_t{t}'
        if os.path.exists(f'raw/{n}.mp3'): continue
        v=dict(V['v_'+k]); v['style']=v['style']+EXTRA; genvoice.V[n]=v; names.append(n)
with ThreadPoolExecutor(5) as ex: list(ex.map(genvoice.tts, names))
best={}
for k in keys:
    cands=[(R.get(k,{}).get('score',0), f'/home/claude/audio/raw/v_{k}.mp3', 'orig')]
    for t in range(1,tries+1):
        f=f'raw/v_{k}_t{t}.mp3'
        if not os.path.exists(f): continue
        got=batch_align.norm(wh.transcribe(wh.load(f)))
        exp=[(w,0) for w in batch_align.norm(L[k]['text'])]
        sc,mt=batch_align.align(exp,got); s=sum(sc)/max(1,len(sc))
        cands.append((round(s,3), f, f't{t}'))
    cands.sort(reverse=True); best[k]=cands[0]
    print(k, [(c[0],c[2]) for c in cands], flush=True)
json.dump(best, open('/home/claude/asrtool/best.json','w'))
