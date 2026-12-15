import json, sys, numpy as np, wh, re, difflib, os
L=json.load(open('/tmp/lines.json'))
keys=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else list(L)
out=sys.argv[2] if len(sys.argv)>2 else 'res.json'
R=json.load(open(out)) if os.path.exists(out) else {}
SR=16000; GAP=np.zeros(int(0.9*SR),np.float32)
norm=lambda s: re.sub(r"[^\wąčęėįšųūž]+"," ",s.lower().replace('–',' ')).split()
def align(exp, got):
    n,m=len(exp),len(got); S=np.zeros((n+1,m+1)); B=np.zeros((n+1,m+1),int)
    for i in range(1,n+1): S[i,0]=S[i-1,0]-0.5; B[i,0]=1
    for j in range(1,m+1): S[0,j]=S[0,j-1]-0.3; B[0,j]=2
    sim=lambda a,b: difflib.SequenceMatcher(None,a,b).ratio()
    for i in range(1,n+1):
        for j in range(1,m+1):
            c=[S[i-1,j-1]+sim(exp[i-1][0],got[j-1])-0.5, S[i-1,j]-0.5, S[i,j-1]-0.3]
            B[i,j]=int(np.argmax(c)); S[i,j]=max(c)
    i,j=n,m; res=[0.0]*n; mt=[None]*n
    while i>0 or j>0:
        b=B[i,j]
        if i>0 and j>0 and b==0: res[i-1]=sim(exp[i-1][0],got[j-1]); mt[i-1]=got[j-1]; i-=1; j-=1
        elif i>0 and (j==0 or b==1): i-=1
        else: j-=1
    return res, mt
todo=[k for k in keys if k not in R]
groups=[]; cur=[]; dur=0
for k in todo:
    a=wh.load(f'/home/claude/audio/raw/v_{k}.mp3'); d=len(a)/SR
    if cur and dur+d+0.9>27: groups.append(cur); cur=[]; dur=0
    cur.append((k,a)); dur+=d+0.9
if cur: groups.append(cur)
for g in groups:
    audio=np.concatenate(sum([[a,GAP] for k,a in g],[]))
    got=norm(wh.transcribe(audio, maxtok=300))
    exp=[(w,ci) for ci,(k,a) in enumerate(g) for w in norm(L[k]['text'])]
    sc,mt=align(exp,got)
    for ci,(k,a) in enumerate(g):
        idx=[i for i,(w,c) in enumerate(exp) if c==ci]
        s=float(np.mean([sc[i] for i in idx])) if idx else 1.0
        R[k]={'score':round(s,3),'heard':' '.join(mt[i] or '∅' for i in idx)}
    json.dump(R,open(out,'w'),ensure_ascii=False)
    print(len(R), flush=True)
