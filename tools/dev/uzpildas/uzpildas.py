"""uzpildyk(im, kauke, saltinis=None): dingusio daikto vieta sudedama iš tos pačios scenos gabalėlių.
im – BGR uint8, kauke – uint8 (>0 pildoma), saltinis – uint8 (>0 iš kur galima imti)."""
import ctypes, numpy as np, cv2, os, subprocess
_d=os.path.dirname(os.path.abspath(__file__)); _so='/tmp/pm.so'
if not os.path.exists(_so) or os.path.getmtime(_so)<os.path.getmtime(_d+'/pm.c'): subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',_so,_d+'/pm.c','-lm'],check=True)
L=ctypes.CDLL(_so); P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def uzpildyk(im,m,src=None,r=3,levels=5,it=(12,10,8,6,5),lam=.0,seed=1):
    H,W=im.shape[:2]; m=(m>0).astype(np.uint8); src=np.ones((H,W),np.uint8) if src is None else (src>0).astype(np.uint8); L.seed(ctypes.c_ulonglong(88172645463325252+seed*7919))
    pyr=[(im,m,src)]
    while len(pyr)<levels and min(pyr[-1][0].shape[:2])>48:
        a,b,c=pyr[-1]; h,w=a.shape[0]//2,a.shape[1]//2; bb=cv2.resize(b.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA); aa=cv2.resize(a.astype(np.float32)*(1-b)[...,None],(w,h),interpolation=cv2.INTER_AREA)/np.maximum(1-bb,.01)[...,None]
        pyr.append((aa,(bb>.02).astype(np.uint8),(cv2.resize(c.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)>.5).astype(np.uint8)))
    cur=None; nx=ny=None
    for k in range(len(pyr)-1,-1,-1):
        a,b,c=pyr[k]; h,w=a.shape[:2]; f=a.astype(np.float32).copy()
        if cur is None: f=cv2.inpaint(np.clip(f,0,255).astype(np.uint8),b,3,cv2.INPAINT_TELEA).astype(np.float32); nx=np.zeros((h,w),np.int32); ny=nx.copy(); ini=0
        else:
            up=cv2.resize(cur,(w,h),interpolation=cv2.INTER_LINEAR); f[b>0]=up[b>0]; yy,xx=np.mgrid[0:h,0:w]; j,i=np.minimum(yy//2,nx.shape[0]-1),np.minimum(xx//2,nx.shape[1]-1)
            nx,ny=(nx[j,i]*2+xx%2).astype(np.int32),(ny[j,i]*2+yy%2).astype(np.int32); ini=1
        f,nx,ny,b,c=[np.ascontiguousarray(z) for z in (f,nx,ny,b,c)]
        L.fill(P(f),P(b),P(c),w,h,r,it[min(len(it)-1,len(pyr)-1-k)],1 if k==0 else 0,P(nx),P(ny),ini,ctypes.c_float(lam)); cur=f
    return np.clip(cur,0,255).round().astype(np.uint8)
def daugk(sh,*pls):
    m=np.zeros(sh[:2],np.uint8)
    for p in pls: cv2.fillPoly(m,[np.array(p,np.int32)],255)
    return m
def dezes(sh,*bx):
    m=np.zeros(sh[:2],np.uint8)
    for x0,y0,x1,y1 in bx: m[y0:y1,x0:x1]=255
    return m

# ——— rankinis atkūrimas: vieta padalijama į medžiagas (lenta, stalviršis, siena), kiekviena tęsiama iš savo kraštų ———
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def grudas(H,W,sx=3,sy=1,seed=3,sig=2.5):  # pikselinis grūdas: sx × sy taškų brūkšneliai
    r=np.random.default_rng(seed); n=r.normal(0,1,(H//sy+2,W//sx+2)).astype(np.float32); n=np.repeat(np.repeat(n,sy,0),sx,1)
    if sx>1:
        s=r.integers(0,sx,H+sy*3)
        n=np.stack([np.roll(n[y],s[y//sy]) for y in range(H)])
    return n[:H,:W,None]*sig
def lygink(o,zin,pl,sal=None,riba=None,gr=None):
    """pl vieta (kur dar nežinoma) užpildoma iš žinomų kraštų; sal=(dx,dy) – raštas imamas iš poslinkio; riba – kaukė, kurių žinomų taškų klausyti"""
    H,W=o.shape[:2]; U=(daugk(o.shape,*pl)>0)&~zin if isinstance(pl,list) else (pl>0)&~zin; id=-np.ones((H,W),int); ys,xs=np.nonzero(U); id[ys,xs]=np.arange(len(ys)); R,C,V=[],[],[]; B=np.zeros((len(ys),3)); f=o.astype(np.float32); D=np.zeros(len(ys)); lb=zin if riba is None else zin&(riba>0)
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        y2,x2=ys+dy,xs+dx; ok=(y2>=0)&(y2<H)&(x2>=0)&(x2<W); y2=np.clip(y2,0,H-1); x2=np.clip(x2,0,W-1); un=ok&(id[y2,x2]>=0); kn=ok&~un&lb[y2,x2]; i=np.arange(len(ys))
        D[un|kn]+=1; R+=list(i[un]); C+=list(id[y2,x2][un]); V+=[-1.]*int(un.sum()); B[kn]+=f[y2,x2][kn]
        if sal is not None:
            g=f[np.clip(ys+sal[1],0,H-1),np.clip(xs+sal[0],0,W-1)]-f[np.clip(y2+sal[1],0,H-1),np.clip(x2+sal[0],0,W-1)]; e=un|kn; B[e]+=np.clip(g[e],-40,40)
    D[D==0]=1; i=np.arange(len(ys)); A=coo_matrix((V+list(D+1e-6),(R+list(i),C+list(i))),shape=(len(ys),)*2).tocsc(); q=np.stack([spsolve(A,B[:,c]) for c in range(3)],1)
    if gr is not None: q=q+gr[ys,xs]
    o=o.copy(); o[ys,xs]=np.clip(q,0,255).round().astype(np.uint8); z=zin.copy(); z[ys,xs]=True; return o,z
def isilgai(o,zin,pl,d,gr=None,ymax=9999,ymin=0,n=2):
    """tęsia raštą kryptimi d=(dx,dy): kiekvienas taškas – mišinys iš dviejų priešingų kraštų"""
    H,W=o.shape[:2]; U=(daugk(o.shape,*pl)>0)&~zin; ys,xs=np.nonzero(U); z=zin.copy(); L=np.hypot(*d); ux,uy=d[0]/L,d[1]/L; out=o.copy(); f=o.astype(np.float32)
    for y,x in zip(ys,xs):
        E=[]
        for s in(1,-1):
            for t in range(1,140):
                a,b=int(round(x+s*ux*t)),int(round(y+s*uy*t))
                if not(0<=a<W and 0<=b<H): break
                if zin[b,a]:
                    if ymin<=b<=ymax:
                        c=[]
                        for k in range(n):  # tik tikri (žinomi) taškai, ne tolesnis daiktas
                            a2,b2=int(round(x+s*ux*(t+k))),int(round(y+s*uy*(t+k)))
                            if not(0<=a2<W and 0<=b2<H) or not zin[b2,a2] or not ymin<=b2<=ymax: break
                            c.append(f[b2,a2])
                        E.append((t,np.mean(c,0)))
                    break
        if not E: continue
        w=[1/e[0] for e in E]; v=sum(k*e[1] for k,e in zip(w,E))/sum(w); out[y,x]=np.clip(v+(gr[y,x] if gr is not None else 0),0,255).round(); z[y,x]=True
    return out,z
def linija(o,U,pts,col,w=1,a=1.):  # siūlė tik užpildytoje vietoje
    m=np.zeros(o.shape[:2],np.uint8); cv2.polylines(m,[np.array(pts,np.int32)],False,255,w); k=(m>0)&(U>0); o=o.copy(); o[k]=(o[k]*(1-a)+np.float32(col)*a).round().astype(np.uint8); return o
