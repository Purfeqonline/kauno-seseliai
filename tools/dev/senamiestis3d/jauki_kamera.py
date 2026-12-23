# Kamera, atitinkanti jaukiojo paveikslo kompoziciją (tilto galai, Katedra, Rotušė, horizontas)
import numpy as np, json
from scipy.optimize import least_squares
W,H=1376,768
T=[((12.8,424,6),(962,366),2.2),((6.5,150,6),(1115,505),2.0),((107,668,0),(1062,312),1.2),((-88,628,0),(790,287),1.2),((-75,530,0),(842,340),1.),((-42,425,0),(925,372),1.2),((-123,853,6),(600,274),1.0)]
def pr(c,Q):
    x,y,z,yaw,pit,f=c; d=np.array(Q)-[x,y,z]; s,co=np.sin(yaw),np.cos(yaw); r=d[0]*co-d[1]*s; fw=d[0]*s+d[1]*co; cp,sp=np.cos(pit),np.sin(pit); zf=fw*cp+d[2]*sp; up=d[2]*cp-fw*sp; return np.array([W/2+f*r/zf,H/2-f*up/zf])
def res(v):
    c=np.r_[v[:2]*100,v[2]*10,v[3],v[4],v[5]*1000]; o=[]
    for Q,p,w in T: o+=list((pr(c,Q)-p)*w/20)
    hz=H/2+c[5]*np.tan(c[4]); return np.array(o+[(hz-140)/14,(v[2]-14)/14])
b=None
for x0 in(-4,-2.5,-1):
    s=least_squares(res,[x0,-2,14,.2,-.25,1.2],max_nfev=3000)
    if b is None or s.cost<b.cost: b=s
v=b.x; c=np.r_[v[:2]*100,v[2]*10,v[3],v[4],v[5]*1000]; print('kamera',np.round(c[:3]),'kryptis %.1f posvyris %.1f laukas %.1f horizontas %.0f'%(np.degrees(c[3]),np.degrees(c[4]),2*np.degrees(np.arctan(W/2/c[5])),H/2+c[5]*np.tan(c[4])))
for Q,p,w in T: print(Q,p,np.round(pr(c,Q)))
json.dump([float(t) for t in c],open('jauki_kamera.json','w'))
