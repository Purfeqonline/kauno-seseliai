import json, sys, numpy as np, os, re
sys.path.insert(0,'/home/claude/asrtool')
import wh, batch_align, metric
L=json.load(open('/tmp/lines.json'))
items=json.load(open(sys.argv[1]))   # [[id, path, key], ...]
out=sys.argv[2]
R=json.load(open(out)) if os.path.exists(out) else {}
SR=16000; GAP=np.zeros(int(0.9*SR),np.float32)
todo=[it for it in items if it[0] not in R and os.path.exists(it[1])]
groups=[]; cur=[]; dur=0
for it in todo:
    a=wh.load(it[1]); d=len(a)/SR
    if cur and dur+d+0.9>27: groups.append(cur); cur=[]; dur=0
    cur.append((it,a)); dur+=d+0.9
if cur: groups.append(cur)
for g in groups:
    audio=np.concatenate(sum([[a,GAP] for it,a in g],[]))
    got=batch_align.norm(wh.transcribe(audio, maxtok=300))
    exp=[(w,ci) for ci,(it,a) in enumerate(g) for w in batch_align.norm(L[it[2]]['text'])]
    sc,mt=batch_align.align(exp,got)
    for ci,(it,a) in enumerate(g):
        idx=[i for i,(w,c) in enumerate(exp) if c==ci]
        e=[exp[i][0] for i in idx]; h=[(mt[i] or '∅') for i in idx]
        R[it[0]]={'score':round(metric.score(e,h),3),'heard':' '.join(h)}
    json.dump(R,open(out,'w'),ensure_ascii=False); print(len(R),flush=True)
