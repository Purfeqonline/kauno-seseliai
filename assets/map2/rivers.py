import json, math
P=json.load(open('kaunas.json'))
kx=111320*math.cos(math.radians(54.89)); ky=110540
def m(p): return (p[0]*kx, p[1]*ky)
def segd(p,a,b):
    ax,ay=a;bx,by=b;px,py=p; dx,dy=bx-ax,by-ay; L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L)); return math.hypot(ax+t*dx-px, ay+t*dy-py)
def shared(A,B,tol=60):
    ra=[m(p) for p in P[A]]; rb=[m(p) for p in P[B]]
    out=[]; cur=[]
    for i,p in enumerate(P[A]):
        q=ra[i]; dmin=min(segd(q,rb[j],rb[j+1]) for j in range(len(rb)-1))
        if dmin<tol: cur.append(p)
        elif cur: out.append(cur); cur=[]
    if cur: out.append(cur)
    # sujungti, jei žiedas apsisuka
    return [c for c in out if len(c)>=2]
pairs=[('Vilijampolė','Centras'),('Vilijampolė','Žaliakalnis'),('Šilainiai','Eiguliai'),('Vilijampolė','Eiguliai'),('Vilijampolė','Aleksotas'),('Centras','Aleksotas'),('Šančiai','Aleksotas'),('Šančiai','Panemunė'),('Petrašiūnai','Panemunė'),('Gričiupis','Panemunė'),('Šilainiai','Vilijampolė')]
R={}
for a,b in pairs:
    s=shared(a,b); R[a+'|'+b]=s; print(a,b,[len(x) for x in s])
json.dump(R,open('shared.json','w'),ensure_ascii=False)
