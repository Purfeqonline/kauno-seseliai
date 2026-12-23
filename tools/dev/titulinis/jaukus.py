# Jaukusis paveikslas (final.png) su teisingomis proporcijomis: tie patys piešti pastatai sumažinami iki tikro dydžio, pridedama jėzuitų bažnyčia
import cv2,numpy as np
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; O=cv2.imread(D+'final.png'); N=cv2.imread(D+'n2.png'); A=O.copy()
def kauke(P,sh):
    m=np.zeros(sh[:2],np.uint8); [cv2.fillPoly(m,[np.array(p,np.int32)],255) for p in P]; return m
def iskirpk(src,P): m=kauke(P,src.shape); x,y,w,h=cv2.boundingRect(m); return np.dstack([src,m])[y:y+h,x:x+w]
# --- iškarpos
kat=iskirpk(O,[[(1000,190),(1020,170),(1023,163),(1026,170),(1042,187),(1042,226),(1122,231),(1123,224),(1127,217),(1131,224),(1133,244),(1153,246),(1168,272),(1174,280),(1174,312),(1118,316),(1000,312)]])
T=O.copy(); T[226:284,767:795]=O[226:284,740:768]
rot=iskirpk(T,[[(727,242),(741,228),(814,228),(814,216),(817,214),(817,198),(820,196),(820,180),(822,178),(822,164),(826,148),(827,148),(831,164),(831,178),(834,180),(834,196),(836,198),(836,212),(840,214),(840,236),(843,238),(843,282),(723,282),(723,260)]])
vyt=iskirpk(O,[[(777,199),(780,199),(784,234),(789,238),(789,284),(808,281),(811,268),(815,272),(838,306),(838,318),(803,331),(801,341),(772,341),(764,328),(752,300),(760,288),(768,284),(768,240),(772,234)]])
pil=iskirpk(O,[[(460,249),(549,249),(552,238),(574,216),(597,238),(597,258),(612,253),(632,264),(632,284),(600,286),(560,287),(534,283),(534,280),(460,279)]])
jez=iskirpk(N,[[(762,300),(766,282),(768,274),(770,282),(775,300),(775,316),(777,322),(786,316),(796,322),(797,300),(802,282),(804,274),(806,282),(811,300),(812,330),(816,336),(816,366),(806,372),(802,400),(764,400),(758,372),(758,334),(762,330)]])
# --- švarus fonas: keičiamos tik senų pastatų vietos (siluetai), upė ir sniegas perpiešiami, namai klonuojami iš to paties paveikslo
rg=np.random.default_rng(5)
def sil(P,d=3): return cv2.dilate(kauke(P,A.shape),np.ones((2*d+1,2*d+1),np.uint8))>0
PK=[[(1000,190),(1020,170),(1023,160),(1026,170),(1042,187),(1042,226),(1122,231),(1123,222),(1127,214),(1131,222),(1133,244),(1153,246),(1168,272),(1174,280),(1174,312),(1118,316),(1000,312)]]
PR=[[(727,242),(741,228),(814,228),(814,216),(817,196),(822,164),(826,146),(828,146),(832,164),(836,196),(840,214),(843,238),(843,284),(723,284),(723,260)]]
PV=[[(777,196),(780,196),(784,234),(789,238),(789,284),(808,281),(811,266),(815,270),(838,304),(838,320),(803,333),(801,343),(772,343),(764,328),(752,300),(760,288),(768,284),(768,240),(772,234)]]
PP=[[(460,250),(549,250),(552,240),(574,219),(597,236),(597,256),(612,251),(634,262),(634,286),(600,287),(560,288),(534,284),(534,282),(460,282)]]
def klon(m,dx,dy=0): B=np.roll(O,(dy,dx),(0,1)); A[m]=B[m]
def upe(m,sp,ks):   # ks – kranto linija (x,y): virš jos upė, žemiau sniegas
    H,W=A.shape[:2]; xs=np.arange(W)//2*2; ln=np.interp(xs,[k[0] for k in ks],[k[1] for k in ks]); ln=(ln+np.repeat(np.round(np.cumsum(rg.normal(0,.5,W//8+1))%3-1),8)[:W])//2*2; yy=(np.arange(H)//2*2)[:,None]; v=yy<ln[None]
    U=np.zeros_like(A); U[:]=np.median(O[166:194,756:806].reshape(-1,3),0); cL,cR=np.median(O[284:298,440:476].reshape(-1,3),0),np.median(O[236:252,650:712].reshape(-1,3),0); cV=np.median(O[214:226,722:766].reshape(-1,3),0)
    gx=np.clip((np.arange(W)-470)/170,0,1)[None,:,None]; gy=np.clip((np.arange(H)-236)/46,0,1)[:,None,None]; S=(cR*(1-gy)+cL*gy*(1-.45*gx)+cR*.45*gx*gy if sp>290 else np.broadcast_to(cR,A.shape)).astype(np.uint8).copy()
    for _ in range(34):   # lytys ir sniego ruoželiai
        x,y,w=int(rg.integers(420,860))//2*2,int(rg.integers(150,250))//2*2,int(rg.integers(8,34))//2*2; U[y:y+2,x:x+w]=(98,80,64) if rg.random()<.5 else (80,64,50)
    for _ in range(260):
        x,y,w=int(rg.integers(420,860))//2*2,int(rg.integers(205,300))//2*2,int(rg.integers(10,50))//2*2; S[y:y+2,x:x+w]=np.clip(S[y,x].astype(int)+int(rg.choice([-9,-6,7,10])),0,255)
    mk=m&(yy<sp); A[mk]=np.where(v[...,None],U,S)[mk]
mK,mR,mV,mP=sil(PK),sil(PR),sil(PV),sil(PP,3); yy,xx=np.mgrid[0:O.shape[0],0:O.shape[1]]
klon(mK&(yy<258)&(xx<1046),46); klon(mK&((yy>=258)|(xx>=1046)),-176)
ln=np.interp(xx[0],[996,1046],[236,256])[None]; sk=np.median(O[218:230,960:994].reshape(-1,3),0); A[mK&(xx<1046)&(yy>226)&(yy//2*2<ln//2*2)]=sk
for cx,cy,r in((1040,214,11),(1030,219,9),(1036,203,8),(1022,222,7)): e=((xx-cx)**2/r**2+(yy-cy)**2/(r*.8)**2<1)&(((xx//2*7+yy//2*13)%5>0)|((xx-cx)**2+(yy-cy)**2<r*r*.5)); klon(e&mK,-36)
klon(mR&(yy>=258),-130); upe(mR,258,[(700,216),(740,210),(772,209),(800,217),(822,229),(850,241)]); upe(mV,262,[(700,216),(740,210),(772,209),(800,217),(822,229),(850,241)]); klon(mV&(yy>=262)&(yy<290),-130); klon(mV&(yy>=290),-104)
upe(mP,300,[(440,250),(545,242),(600,235),(642,231)])
klon(mR&(yy<160),26)
w_=A[240:290,430:476].astype(int); rd=cv2.dilate(((w_[...,2]>w_[...,0]+4)).astype(np.uint8),np.ones((3,3),np.uint8))>0; A[240:290,430:476][rd]=np.median(O[284:298,440:476].reshape(-1,3),0)   # senos sienos galas prie medžių
# kairysis krašto perėjimas išlyginamas, ant jo – to paties paveikslo apšerkšniję medžiai
sR=np.float32(np.median(A[250:284,500:530].reshape(-1,3),0)); 
for y in range(240,290,2):
    cl_=np.median(O[y:y+2,404:434].reshape(-1,3),0)
    for x in range(432,520,2):
        t=np.clip((x-440)/70,0,1); c=A[y:y+2,x:x+2]
        if x>=452 or c.mean()<92 or True: 
            if y>np.interp(x,[440,545],[252,244]): A[y:y+2,x:x+2]=np.clip(cl_*(1-t)+A[y,min(x,1375)]*t+rg.normal(0,1.5),0,255) if x>=456 else np.clip(cl_+rg.normal(0,1.5),0,255)
for dx,dy in((104,2),(136,10)): 
    p=O[244:286,334:374]; bg=np.median(p.reshape(-1,3),0); gy_,gx_=np.mgrid[244:286,334:374]; el=((gx_-355)/16.)**2+((gy_-264)/14.5)**2; tm=((el<.80)|((el<1.05)&(p.mean(2)>96)))&(gy_<272)|((np.abs(gx_-355)<13)&(gy_>=270)&(gy_<283)&(np.abs(p.astype(int)-bg).sum(2)>60)); q_=A[244+dy:286+dy,334+dx:374+dx]; q_[tm]=p[tm]
cv2.imwrite('/tmp/an/svarus.png',A)
def deti(s,cx,by,q,k=1.,sp=(1,1,1),fr=0):  # fr – kiek apačios dengia priekyje esantys namai
    w,h=int(round(s.shape[1]*q)),int(round(s.shape[0]*q)); f=s.astype(np.float32); al=f[...,3:]/255; pm=cv2.resize(f[...,:3]*al,(w,h),interpolation=cv2.INTER_AREA); al=cv2.resize(al,(w,h),interpolation=cv2.INTER_AREA)[...,None]; c=pm/np.maximum(al,.02); c=c+.55*(c-cv2.GaussianBlur(c,(0,0),1.1)); c=np.clip(c*k*np.float32(sp),0,255); al=(al>.5).astype(np.float32)
    x,y=int(round(cx-w/2)),int(round(by-h)); r=A[y:y+h,x:x+w]; ol=cv2.dilate(al[...,0],np.ones((3,3),np.uint8))[...,None]; r[:]=np.clip(r*(1-.35*(ol-al))*(1-al)+c*al,0,255).astype(np.uint8)
if __name__=='__main__':
    # jėzuitų bokštų stogeliai – apsnigtas varis, ne juodi
    J=jez.astype(np.float32); y1=36; L=J[:y1,:,:3]@np.float32([.114,.587,.299]); g=np.clip(L*1.0+46,60,150)[...,None]; t=g*np.float32([.98,1.06,.86]); al=J[:y1,:,3]>0; J[:y1,:,:3]=np.where((L<125)[...,None],t,J[:y1,:,:3]); core=np.zeros_like(al)
    for cx in(769-758,804-758):
        for y in range(0,y1): core[y,max(0,int(cx-1-y*.17)):int(cx+2+y*.17)]=True
    J[:y1,:,3]=np.where(core,J[:y1,:,3],0); jz=J.astype(np.uint8)
    deti(pil,592,283,.60); deti(rot,768,285,.70); deti(kat,1046,314,.63); deti(jz,843,338,.86,.96,(.93,.98,1.0)); deti(vyt,931,369,.58,1.12,(.92,1.0,1.06))
    # šilta žibintų šviesa gatvėse
    f=A.astype(np.float32)
    for x,y,rx,ry,q in((806,300,26,9,.50),(885,372,26,7,.50),(960,372,18,6,.5),(700,371,40,6,.34),(560,364,30,6,.34),(1100,379,40,6,.32),(1230,380,44,6,.30),(1000,318,22,6,.35),(662,292,20,6,.30)): m=np.exp(-(((xx-x)/rx)**2+((yy-y)/ry)**2))[...,None]*q; f=f*(1+m*np.float32([-.18,.32,.70]))+m*np.float32([0,8,16])
    A=np.clip(f,0,255).astype(np.uint8)
    cv2.imwrite(D+'jaukus.png',A); cv2.imwrite('/tmp/an/j.png',np.vstack([A,cv2.resize(A[130:400,430:1190],(1376,489),interpolation=cv2.INTER_NEAREST),cv2.resize(cv2.imread('/tmp/an/svarus.png')[130:400,430:1190],(1376,489),interpolation=cv2.INTER_NEAREST)]))
