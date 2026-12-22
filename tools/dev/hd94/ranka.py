# Gyva ranka: kvėpavimas, smulkus virpesys, riešo atatranka; uždarymas – dangtelis sukamas ties lanksteliu. Viskas iš turimų kadrų (nemokama).
# k4_sninga.mp4 (24 k/s, prologui), ../trailer/k4r.mp4 ir k4u.mp4 (30 k/s, treileriui). python3 ranka.py [--foto]
import cv2, numpy as np, subprocess, os, sys
__file__=os.path.abspath(__file__); T_='../trailer/'
exec(open(os.path.join(os.path.dirname(__file__),'uzdarymas.py')).read().split("# (kadras, šviesa")[0])
FOTO='--foto' in sys.argv; UZ=4.02; TR=4.70; PI2=2*np.pi
# ——— judesys ———
PV=(1190.,470.)                                       # alkūnė
WP=np.clip(cv2.GaussianBlur(cv2.dilate(K,np.ones((45,45),np.uint8)),(0,0),20),0,1)
WC=WP*(1-.55*np.clip((xx-1000)/160.,0,1))             # krūtinė juda mažiau nei ranka
gx=xx.astype(np.float32); gy=yy.astype(np.float32); ease=lambda q:(lambda z:z*z*(3-2*z))(np.clip(q,0,1))
def spyr(t,t0,a,f=3.6,d=8.): u=t-t0; return a*np.exp(-d*u)*np.sin(PI2*f*u) if u>0 else 0.
def jud(t,uz):
    b=np.sin(PI2*t/3.7-.6)+.22*np.sin(PI2*t/1.85+.4)                 # įkvėpimas greitesnis už iškvėpimą
    ty=-5.2*b+.55*np.sin(PI2*1.15*t+1)+.35*np.sin(PI2*2.6*t); tx=2.2*np.sin(PI2*t/3.7-1.5)+.7*np.sin(PI2*.83*t+2)+.3*np.sin(PI2*3.1*t)
    th=.42*np.sin(PI2*t/3.7-1.2)+.10*np.sin(PI2*1.4*t+.5)+.05*np.sin(PI2*3.7*t)
    th+=spyr(t,.42,-.5,2.6,7)+spyr(t,1.10,.45,2.8,7)
    if uz: th+=1.5*ease((t-4.18)/.26)*(1-ease((t-4.46)/.20))-1.0*ease((t-4.46)/.22)*(1-ease((t-4.72)/.5))+spyr(t,TR-.01,-.7,2.8,8); ty+=spyr(t,TR-.01,2.4,2.8,8)
    return tx,ty,np.deg2rad(th)
def judink(im,t,uz,w=WC):
    tx,ty,th=jud(t,uz); X=gx-np.float32(PV[0]); Y=gy-np.float32(PV[1]); c,s=np.cos(th),np.sin(th)
    return cv2.remap(im.astype(np.float32),(gx-w*(X-(c*(X-tx)+s*(Y-ty)))).astype(np.float32),(gy-w*(Y-(-s*(X-tx)+c*(Y-ty)))).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
# ——— originalo trūkčiojimas: korpuso vieta kiekviename kadre išmatuojama ir pakeičiama tolygiu keliu ———
CB=np.float32([480,440,1]); KU=np.zeros((H,B),np.uint8); cv2.fillPoly(KU,[np.array([(425,400),(530,372),(590,480),(600,560),(470,560),(360,500),(355,450)])],255)
def ecc(a,b,m0=None):                                  # b → a koordinatės: (dx,dy,kampas) ties korpuso centru
    b_=None
    for y0 in (0,-8,8,-18,18):
        m=np.float32([[1,0,0],[0,1,y0]]) if m0 is None else m0.copy()
        try: c_,m=cv2.findTransformECC(gr(a),gr(b),m,cv2.MOTION_EUCLIDEAN,(3,200,1e-5),KU,5)
        except cv2.error: continue
        if b_ is None or c_>b_[0]: b_=(c_,m)
        if b_[0]>.96: break
    m=b_[1]; q=m@CB-CB[:2]; return np.array([q[0],q[1],np.arctan2(m[1,0],m[0,0])]),b_[0]
NF=len(F); KEL=np.zeros((NF,3)); KO=[]
for i in range(NF):                                    # visi – R koordinatėse
    if i<28: d,c_=ecc(lit(9),lit(i)); b0=best[1]@CB-CB[:2]; KEL[i]=d+[b0[0],b0[1],np.arctan2(best[1][1,0],best[1][0,0])]
    else: KEL[i],c_=ecc(R,lit(i)) if i<60 else (np.zeros(3),1.)
    KO.append(c_)
print('korpuso kelias', [(i,*KEL[i,:2].round(0).astype(int).tolist(),round(KO[i],2)) for i in list(range(8,20))+list(range(25,40))])
import scipy.ndimage as nd
TKS=nd.gaussian_filter1d(KEL,4.5,axis=0,mode='nearest')
def lyg(im,i,t):                                       # kadras i pastatomas į tolygaus kelio tašką
    f=min(NF-1,t*24); a=int(f); b=min(NF-1,a+1); g_=TKS[a]*(1-f+a)+TKS[b]*(f-a); d=KEL[i]-g_
    if abs(d).max()<.05: return im
    c,s=np.cos(d[2]),np.sin(d[2]); X=gx-CB[0]+np.float32(d[0]*0); Y=gy-CB[1]
    # išvesties taškas → šaltinio taškas: poslinkis d ir pasukimas apie korpuso centrą
    mx=(gx+WC*((c*X-s*Y)-X+d[0])).astype(np.float32); my=(gy+WC*((s*X+c*Y)-Y+d[1])).astype(np.float32); return cv2.remap(im.astype(np.float32),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
# ——— uždarymo dalys (R koordinatėse) ———
def bgl(i):
    r=lit(i); b_=cv2.inpaint(f32(r),((P[...,0]>.05)*255).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32); return b_,np.clip(r-b_,0,255)*P
def sv(x,g): x=x*(1+(GN-1)*g); w=(1-KB)*min(1,g*1.2); return x*(1-w)+bg*w
pl=lambda q,bl_=1.2:cv2.GaussianBlur(cv2.fillPoly(np.zeros((H,B),np.uint8),[np.array(q)],255).astype(np.float32)/255,(0,0),bl_)[...,None]
AT=sh(lit(22)); UZD=sh(lit(9))
MO=pl([(289,303),(296,297),(350,285),(358,288),(401,400),(399,409),(346,436),(334,435),(318,412)])            # atviras dangtelis
MU=pl([(388,352),(400,342),(440,328),(490,317),(506,322),(515,340),(529,379),(414,415),(404,410),(396,385)])     # uždarytas
big=cv2.dilate(MO,np.ones((15,15),np.uint8)); big=big if big.ndim==3 else big[...,None]; big=big*np.clip((402-xx)/5.,0,1)[...,None]; big*=1-pl([(352,440),(362,424),(385,421),(405,420),(420,470),(400,500),(350,490)],1.5)
fon=cv2.inpaint(f32(UZD),((cv2.dilate(MU[...,0],np.ones((25,25),np.uint8))>.02)*255).astype(np.uint8),7,cv2.INPAINT_TELEA).astype(np.float32); fon=np.where((xx<384)[...,None],UZD,fon)
PLK=AT*(1-big)+fon*big
PU=cv2.warpAffine(UZD,np.float32([[1,0,-1],[0,1,7]]),(B,H)); mp=pl([(344,402),(394,402),(399,412),(402,424),(396,436),(376,440),(350,440)],2.); PLK=PLK*(1-mp)+PU*mp   # piršto galas, kurį dengė dangtelis
NY=pl([(484,250),(560,240),(720,330),(700,420),(610,440),(560,400),(520,368),(512,340),(484,330)],7.)
PLK=PLK                                 # korpusas be dangtelio
HA,HU=(402.,408.),(411.,414.); PAS=94.
def suk(im,h,a,h2): M=cv2.getRotationMatrix2D(h,-a,1.); M[:,2]+=np.array(h2)-np.array(h); return cv2.warpAffine(im,M,(B,H),flags=cv2.INTER_LINEAR)
def dang(x,p,g,pp):                                    # p: 0 atviras … 1 uždarytas; pp – ankstesnis (judesio suliejimui)
    n=max(1,int(abs(p-pp)*PAS/3)); A=np.zeros((H,B,1),np.float32); C=np.zeros((H,B,3),np.float32); q=np.clip((p-.15)/.6,0,1); sp=1+.55*g*np.sin(np.pi*min(1,p*1.25))
    for j in range(n):
        z=pp+(p-pp)*(j+1)/n*.75+(p-pp)*.25; h=(HA[0]+(HU[0]-HA[0])*z,HA[1]+(HU[1]-HA[1])*z)
        a1=suk(MO,HA,PAS*z,h)[...,None] if q<1 else 0; a2=suk(MU,HU,-PAS*(1-z),h)[...,None] if q>0 else 0
        c1=suk(sv(AT,g)*MO,HA,PAS*z,h) if q<1 else 0; c2=suk(sv(UZD,g)*MU,HU,-PAS*(1-z),h) if q>0 else 0
        A+=(a1*(1-q)+a2*q)/n; C+=(c1*(1-q)+c2*q)/n
    return x*(1-A)+C*sp
def liep(x,F_,a,auk,sv_):                              # liepsna gyva, pasvyra judant
    M=np.float32([[1,-sv_,sv_*330],[0,auk,330*(1-auk)]]); return np.clip(x+cv2.warpAffine(F_,M,(B,H))*a,0,255)
_b={}
def uzd(t):                                            # kadras uždarymo metu
    i=min(len(F)-1,int(t*24)); b_,Fl=bgl(i); th=[jud(t+o,1)[2] for o in (-.05,.05)]; lean=float(np.clip((th[1]-th[0])*5,-.35,.35)); k=(t-UZ)/.30   # nykštys pakyla per 0.3 s
    if k<1:                                            # nykštys – tikri kadrai (27…22), likusi ranka tolygiai pereina
        j=(t-UZ)*30; n=[27,27,26,25,24,23,22]; c=sv(sh(lit(n[min(6,int(j+1e-3))])),1.); q=ease(k); m=q+(1-q)*NY*min(1,(j+1)/2); return liep(b_*(1-m)+c*m,Fl,1,1,lean),1.
    P_=lambda t_: float(np.clip((t_-4.43)/(TR-4.43),0,1))**2.1; p,pp=P_(t),P_(t-1/30)
    g=1-ease((p-.45)/.4); fl=1-ease((p-.38)/.11)
    if p>=1: q=ease((t-TR)/.07); x=UZD*q+(PLK*(1-MU)+UZD*MU)*(1-q); return x,0.
    x=sv(PLK,g); 
    if fl>0: x=liep(x,Fl,fl,1-.4*ease((p-.15)/.25),lean+.5*p)
    return dang(x,p,g,pp),float(g)
# ——— kadrų laikas ———
def idx(t,fps):
    if fps==24: return int(t*24+1e-4)
    if t<.40: return min(8,int(t*24))
    if t<.655: return 9+int((t-.40)*30+1e-4)            # judesys 1:1, be pasikartojančių kadrų
    if t<1.033: return 16+int((t-.655)/.378*8)
    if t<1.30: return 24+int((t-1.033)*30+1e-4)
    return max(32,int(t*24))
buf={}
def kadras(t,fps,uz):
    if uz and t>=UZ: g,s=uzd(t)
    else:
        i=min(len(F)-1,idx(t,fps))
        if i not in buf: buf.clear(); buf[i]=lit(i)
        g,s=lyg(buf[i],i,t),1. if i>=28 else 0.
    g=judink(g,t,uz); k_=judink(K if uz and t>=UZ else lyg(K,i,t),t,uz); A=snig(t,s>0); a=np.maximum(A[0]*(1-np.clip(k_,0,1)),A[1])[...,None]
    col=np.float32([205,205,200])*(1-.45*LG)+np.float32([110,170,235])*.45*LG; col=col*(1-.6*G*s)+np.float32([120,185,250])*.6*G*s
    return np.clip(g*(1-a)+col*a,0,255).round().astype(np.uint8)
def rasyk(o,fps,t0,t1,uz):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{B}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','13','-preset','medium','-pix_fmt','yuv420p',W+o],stdin=subprocess.PIPE); n=int(round((t1-t0)*fps))
    for j in range(n): p.stdin.write(kadras(t0+j/fps,fps,uz).tobytes())
    p.stdin.close(); assert p.wait()==0; print(o,n,'kadrų')
if __name__=='__main__':
    if FOTO:
        V=[cv2.putText(kadras(t,30,1)[130:610,200:680].copy(),f'{t:.2f}',(8,44),0,1.4,(0,255,255),3) for t in [4.0+j/30 for j in range(30)]]
        cv2.imwrite('/tmp/uz.png',cv2.resize(np.vstack([np.hstack(V[r*6:r*6+6]) for r in range(5)]),None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA))
    else:
        rasyk('k4_sninga.mp4',24,0,121/24,0); rasyk(T_+'k4r.mp4',30,.22,3.02,0); rasyk(T_+'k4u.mp4',30,0,4.9334,1)
