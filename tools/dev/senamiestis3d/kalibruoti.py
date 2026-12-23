# Fotoaparatų vietos ir bokštų aukščiai atkuriami iš senų nuotraukų (bendras mažiausių kvadratų sprendimas).
# Koordinatės metrais: x – į rytus, y – į šiaurę nuo (23.8873, 54.8912), z – aukštis virš Senamiesčio.
import numpy as np, json
from scipy.optimize import least_squares
P={'rot':(-70.5,623.5,'h'),'jw':(-77.9,559.8,'h'),'je':(-63.1,553.0,'h'),'kat':(73.1,670.9,'h'),'vyt':(-57.5,430,'h'),'pil':(-121,849,'h'),'tilt':(10,423,6.)}
H0={'rot':53.,'jw':42.,'je':42.,'kat':50.,'vyt':32.,'pil':22.}
F={ # nuotrauka: (plotis, aukštis, {taškas: pikselis})
'tarp':(1465,922,{'jw':(143,279),'je':(228,275),'kat':(311,304),'vyt':(743,389),'tilt':(1022,540)}),
'1915':(1335,960,{'rot':(518,152),'jw':(617,160),'kat':(804,180),'vyt':(1014,236)}),
'sov':(1283,782,{'rot':(895,298),'jw':(913,300),'je':(967,298),'kat':(1253,313)}),
'spalv':(905,677,{'jw':(304,42),'rot':(368,34),'je':(430,37),'vyt':(462,250)}),
'oras':(745,547,{'pil':(134,205),'rot':(262,231),'jw':(285,248),'je':(306,248),'kat':(394,195),'vyt':(384,294),'tilt':(486,322)})}
fk=list(F); hk=['j','kat','vyt','pil']
def proj(c,Q):
    x,y,z,yaw,pit,f=c[:6]; d=Q-np.array([x,y,z]); s,co=np.sin(yaw),np.cos(yaw); r=d[0]*co-d[1]*s; fw=d[0]*s+d[1]*co; u=d[2]; cp,sp=np.cos(pit),np.sin(pit); zf=fw*cp+u*sp; up=u*cp-fw*sp; return np.array([f*r/zf,-f*up/zf]),zf
def Hh(p,hs): return 53. if p=='rot' else hs[{'jw':0,'je':0,'kat':1,'vyt':2,'pil':3}[p]]
def res(v):
    hs=v[:4]; out=list((hs-np.array([42,50,32,20]))/8)
    for i,k in enumerate(fk):
        c=v[4+6*i:10+6*i]; W,Hg,pt=F[k]
        for n,(px,py) in pt.items():
            a=P[n]; q,z=proj(np.r_[c[:2]*100,c[2]*10,c[3],c[4],c[5]*1000],np.array([a[0],a[1],Hh(n,hs) if a[2]=='h' else a[2]])); out+=list((q+[W/2,Hg/2]-[px,py])/(W/200))
        out+=[(c[5]*1000/W-1.3)/.6,(c[2]*10-55)/40 if k!='oras' else 0]
    return np.array(out)
start={'tarp':(-3.5,.5,5,.6,-.05,1.4),'1915':(-4.5,0,5,.6,-.05,1.4),'sov':(-1.8,0,5,.0,-.05,1.4),'spalv':(-.4,1.5,6,.0,-.1,1.8),'oras':(-1.0,-3,30,.1,-.3,.9)}
v0=np.r_[42,50,32,20,np.concatenate([start[k] for k in fk])]; s=least_squares(res,v0,loss='soft_l1',max_nfev=4000); v=s.x
print('aukščiai: jėzuitai %.1f  katedra %.1f  Vytauto %.1f  pilis %.1f'%tuple(v[:4])); C={}
for i,k in enumerate(fk):
    c=v[4+6*i:10+6*i]; W,Hg,pt=F[k]; c=np.r_[c[:2]*100,c[2]*10,c[3],c[4],c[5]*1000]; e=[]
    for n,(px,py) in pt.items():
        a=P[n]; q,_=proj(c,np.array([a[0],a[1],Hh(n,v[:4]) if a[2]=='h' else a[2]])); e.append((n,*np.round(q+[W/2,Hg/2]-[px,py],1)))
    C[k]=[float(t) for t in c]; print(k,'kamera x=%.0f y=%.0f z=%.0f kryptis=%.1f° posvyris=%.1f° regos laukas=%.0f°'%(c[0],c[1],c[2],np.degrees(c[3]),np.degrees(c[4]),2*np.degrees(np.arctan(W/2/c[5]))),e)
json.dump({'h':[float(t) for t in v[:4]],'C':C},open('kameros.json','w'))
