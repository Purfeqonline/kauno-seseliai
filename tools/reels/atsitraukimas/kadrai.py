"""Reelsas „atsitraukimas“: žaidimas → tikras kambarys → pikseliai → pora iš nugaros. python3 kadrai.py [t t t …] – pavyzdžiai; be laikų – visas."""
import cv2,numpy as np,sys,os,subprocess
from scipy.interpolate import PchipInterpolator as PC
D=14.4; FPS=30; CW,CH=1296,2304; W,H=1080,1920; T=np.array([[1.5,0,108],[0,1.5,225],[0,0,1.]]); H5=np.load('H.npy'); A1=T@H5; Q=np.load('Q.npy').astype(np.float64)
S=lambda a:np.clip(a,0,1); sm=lambda x,a,b:(lambda k:k*k*(3-2*k))(S((x-a)/(b-a)))
WAVE=(5.6,7.8)
z_=PC([0,1.9,2.6,4.8,5.7,8.0,10.7,D],np.log([8.5,7.9,6.9,2.50,2.28,1.5,1.045,1.0])); zz=lambda t:float(np.exp(z_(t)))
c1=(A1@np.array([360,640,1.])); c1=c1[:2]/c1[2]
def cen(z):  # vidurys pagal priartinimą
    k=S(np.log(z/2.25)/np.log(8.5/2.25)); k=k**1.35; u=.668; v=.52; s=(Q[0]*(1-u)+Q[1]*u)*(1-v)+(Q[3]*(1-u)+Q[2]*u)*v
    if z>=2.25: return c1*(1-k)+s*k
    k=np.log(z)/np.log(2.25); e=np.array([CW/2,CH/2]); hw=CW/2/z; hh=CH/2/z; c=e*(1-k)+c1*k; return np.array([np.clip(c[0],hw,CW-hw),np.clip(c[1],hh,CH-hh)])
plM=(np.load('plateM.npy')); pl1=np.load('plate1.npy')
e1=np.zeros((1280,720),np.float32); e1[12:-12,12:-12]=1; e1=cv2.GaussianBlur(e1,(0,0),5)
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32); rv=np.hypot((xx-652)/330,(yy-1230)/520); RV=(1-sm(rv,.62,1.18))[...,None].astype(np.float32); plM=(cv2.cvtColor(cv2.cvtColor(plM,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)*.35*np.float32([.8,1.,1.25])+plM*.65)*RV; plM=np.clip(plM,0,65535).astype(np.uint16)
# liepsna iš tikro filmuko
if not os.path.exists('fl.npy'):
    r=subprocess.run(['ffmpeg','-v','error','-ss','12','-i','/mnt/user-data/uploads/3b521304-IMG_1259.mp4','-vf','crop=130:150:566:840,fps=30','-frames:v','300','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; F=np.frombuffer(r,np.uint8).reshape(-1,150,130,3); np.save('fl.npy',F)
FL=np.load('fl.npy').astype(np.float32); FA=FL.mean(0); wf=np.zeros((150,130),np.float32); cv2.ellipse(wf,(66,48),(44,34),0,0,360,1,-1); wf=cv2.GaussianBlur(wf,(0,0),8)[...,None]; fs=FL[:,20:70,40:95].mean((1,2,3)); fs=fs/fs.mean()
# pikselinis kambarys (1536x2752 -> drobė)
K0=cv2.imread('kambarys.png'); SK=np.array([[CW/1536,0,0],[0,CH/2752,0],[0,0,1.]]); q0=np.float32([[461.5,1223],[1076,1223],[1076,1572.5],[461.5,1572.5]]); qp=cv2.perspectiveTransform(q0[None].astype(np.float64),SK)[0]
hsv=cv2.cvtColor(K0,cv2.COLOR_BGR2HSV); f=1536/864
pan=np.zeros(K0.shape[:2],np.uint8)
for (a,b,c,d) in ((62,272,143,404),(62,436,143,776)): pan[int(b*f):int(d*f),int(a*f):int(c*f)]=1
K1=cv2.medianBlur(K0,31); fl=((hsv[...,2]>95)&(hsv[...,1]<120)&(pan>0)); fl[int(560*f):int(660*f),int(76*f):int(118*f)]=0; fl[int(735*f):]=0; fl[int(436*f):int(452*f)]=0; fl[int(385*f):int(436*f)]=0; fl[:int(292*f)]=0; fl=cv2.dilate(fl.astype(np.uint8),np.ones((5,5)))>0; K0=K0.copy(); K0[fl]=K1[fl]
g=K0.astype(int); okp=(pan>0)&(g[...,0]>g[...,2])&(g.max(2)<105); okp=cv2.erode(okp.astype(np.uint8),np.ones((5,5)))>0
# girliandos lemputės
b=((hsv[...,2]>200)&(np.arange(2752)[:,None]<int(292*f))&(np.arange(2752)[:,None]>int(150*f))&(hsv[...,0]<32)).astype(np.uint8); b[:,int(760*f):]*=(np.arange(2752)[:,None]<int(240*f)).astype(np.uint8); b=cv2.dilate(b,np.ones((13,13))); nb,lb,_,_=cv2.connectedComponentsWithStats(b); lbs=(slice(int(150*f),int(292*f)),slice(0,1536)); lbb=lb[lbs]
vg=np.hypot((np.arange(W)[None]-540)/900,(np.arange(H)[:,None]-1000)/1250); vg=(1-.42*S(vg-.42)/.58)[...,None].astype(np.float32)
def kambarys(t):
    k=K0.copy(); rg=np.random.default_rng(3)
    for i in range(46):  # sniegas už lango
        x=rg.uniform(62,143); y0=rg.uniform(0,510); sp=rg.uniform(26,52); s=int(rg.choice([4,4,6])); y=272+(y0+t*sp)%506; x=62+(x-62+t*rg.uniform(-3,7)+2*np.sin(t+i))%81; X=int(x*f)//2*2; Y=int(y*f)//2*2
        r=okp[Y:Y+s,X:X+s]
        if r.size and r.all(): k[Y:Y+s,X:X+s]=(226,212,200)
    gl=np.array([1.]+[.78+.34*(.5+.5*np.sin(t*(1.1+(i*7%5)*.35)+i*2.4)) for i in range(1,nb)],np.float32)[lbb]; k[lbs]=np.clip(k[lbs]*gl[...,None],0,255).astype(np.uint8); return k
BOD=np.load('fg_bod.npy'); SOF=np.load('fg_sof.npy'); mg=(SOF[...,0]>150)&(SOF[...,2]>150)&(SOF[...,1]<90); SOF[mg]=0
def pre(L): L=L.astype(np.float32); L[...,:3]*=L[...,3:]/255; return L
BOD,SOF=pre(BOD),pre(SOF); FS=.436; Lv=[(1.,BOD,SOF)]; [Lv.append((s,cv2.resize(BOD,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),cv2.resize(SOF,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))) for s in (.5,)]
TVC={}
def tvk(i):
    d='tv4' if os.path.exists('tv4/0437.jpg') else 'tv'; n=len(os.listdir(d)); return cv2.imread(f'{d}/{min(i,n-1):04d}.jpg')
def tvuzd(o,tv,M,quad,gl):  # ekrano turinys ir jo šviesa kambaryje
    q=cv2.perspectiveTransform(quad[None].astype(np.float64),M)[0].astype(np.float32); th,tw=tv.shape[:2]; sc=np.linalg.norm(q[1]-q[0])/tw
    if sc<.75: k=max(.25,sc*1.15); tv=cv2.resize(tv,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); th,tw=tv.shape[:2]
    G=cv2.getPerspectiveTransform(np.float32([[0,0],[tw,0],[tw,th],[0,th]]),q); t=cv2.warpPerspective(tv,G,(W,H),flags=cv2.INTER_CUBIC if sc>1 else cv2.INTER_LINEAR).astype(np.float32)/255
    mk=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(mk,np.round(q*16).astype(np.int32),255,cv2.LINE_AA,4); mk=(mk.astype(np.float32)/255)[...,None]; t=np.clip(t*1.1+.012,0,1)
    if gl>0: s=cv2.resize(t*mk,(W//8,H//8),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),np.linalg.norm(q[1]-q[0])*.036/2+1.5); s=cv2.resize(s,(W,H)); o=1-(1-S(o))*(1-s*gl)
    return o*(1-mk)+t*mk,mk[...,0],q
gx=np.arange(54)*20+10; gy=np.arange(96)*20+10; GX,GY=np.meshgrid(gx,gy); rg=np.random.default_rng(11); n40=np.kron(rg.random((48,27)),np.ones((2,2))); n20=rg.random((96,54)); NO=n40*.65+n20*.35; SP=rg.random((96,54))
def up(a): return cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)
def mos(o,b): return cv2.resize(cv2.resize(o,(W//b,H//b),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
def glow(M,t,p,r,a,col):  # žvakės šviesos kvėpavimas
    x,y,w=M@np.array([p[0],p[1],1.]); s=r*M[0,0]; yy,xx=np.mgrid[0:H//8,0:W//8].astype(np.float32)*8; g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*s*s))*a; return cv2.resize(g,(W,H))[...,None]*np.array(col,np.float32)
def kadras(t):
    z=zz(t); c=cen(z).copy(); hand=1-sm(t,WAVE[0],WAVE[1]); c+=hand*np.array([.9*np.sin(t*1.3)+.5*np.sin(t*2.9+1),.8*np.sin(t*1.7+2)+.4*np.sin(t*3.3)])*min(1,2.6/z)
    s=W/CW*z; M=np.array([[s,0,540-c[0]*s],[0,s,960-c[1]*s],[0,0,1.]]); i=int(round(t*FPS)); tv=tvk(i); L=None
    fr=np.interp(i%len(fs),np.arange(len(fs)),fs); fr=1+(cv2.GaussianBlur(fs.reshape(-1,1),(1,9),0)[i%len(fs),0]-1)*1.6
    f0,f1=WAVE; real=t<f1; pix=t>f0
    if real:
        o=cv2.warpPerspective(plM,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/65535
        a=pl1.astype(np.float32)/65535; r=(cv2.GaussianBlur(FL[i%len(FL)],(0,0),.8)+4)/(cv2.GaussianBlur(FA,(0,0),.8)+4); y0,x0=840,566; w=min(130,720-x0); a[y0:y0+150,x0:x0+w]*=(1+(np.clip(r,.55,1.7)-1)*wf)[:,:w]
        B=M@A1; ov=cv2.warpPerspective(a,B,(W,H),flags=cv2.INTER_CUBIC); em=cv2.warpPerspective(e1,B,(W,H))[...,None]; vv=cv2.warpPerspective(RV[...,0],M,(W,H))[...,None]; o=o*(1-em)+ov*vv*em; fc=A1@np.array([632.,890,1]); o*=1+glow(M,t,fc[:2]/fc[2],150,1.,(1,1,1))*(fr-1)*.8
        RO,mk,q=tvuzd(S(o),tv,M,Q,.30)
    if pix:
        kq=1-sm(t,f0+.5,f1+2.2); quad=Q*kq+qp*(1-kq); G=cv2.getPerspectiveTransform(qp.astype(np.float32),quad.astype(np.float32)); k=kambarys(t); R=M@G@SK; ss=R[0,0]/R[2,2]
        if ss<.95: k=cv2.GaussianBlur(k,(0,0),.42/ss)
        o=cv2.warpPerspective(k,R,(W,H),flags=cv2.INTER_LINEAR if ss<1.2 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255; fc=SK@np.array([1017.,1612,1]); o*=1+glow(M,t,fc[:2],210,1.,(.5,.8,1))*((fr-1)*1.5+.10)
        o*=vg; PO,mk,q=tvuzd(S(o),tv,M,quad,.13)
    if real and not pix: out=RO
    elif pix and not real: out=PO
    else:
        inv=np.linalg.inv(M); X=(GX*inv[0,0]+inv[0,2]); Y=(GY*inv[1,1]+inv[1,2]); dx=np.maximum(np.maximum(Q[:,0].min()-X,X-Q[:,0].max()),0); dy=np.maximum(np.maximum(Q[:,1].min()-Y,Y-Q[:,1].max()),0); d=np.hypot(dx,dy)
        k=(t-f0)/(f1-f0); fr_=-70+1.0*(k**1.45)*1010; Lx=(fr_-d-NO*120)/165; Lx=np.where(k>.985,9,Lx)
        a1=up((Lx>0)&(Lx<=.42))[...,None]; a2=up((Lx>.42)&(Lx<=1))[...,None]; a3=up(Lx>1)[...,None]; a0=1-a1-a2-a3
        fl_=up(np.clip(1-np.abs(Lx-.12)/.30,0,1)*(.35+.65*n20))[...,None]; m40=mos(RO,40); m20=mos(PO,20); out=RO*a0+m40*a1+m20*a2+PO*a3; col=np.where(up(SP>.45)[...,None]>0,np.array([.38,.72,1.],np.float32),np.array([1.,.78,.5],np.float32)); out=1-(1-S(out))*(1-fl_*col*.55)
        sp=((SP>.955)&(Lx>-.75)&(Lx<=0)).astype(np.uint8)
        for y,x in zip(*np.where(sp)): e=int(3+7*(1+Lx[y,x]/.75)); cy,cx=int(GY[y,x]),int(GX[y,x]); out[cy-e:cy+e,cx-e:cx+e]=(.55,.85,1.) if SP[y,x]>.975 else (1.,.85,.6)
        mm=mk[...,None]; tvo=RO if True else PO; out=out*(1-mm)+tvo*mm
    if t>f1-.3:  # pora ant sofos
        Dd=.60; dd=1/z; fg=(1-Dd)/max(dd-Dd,.02)
        if fg<6:
            sc=FS*fg; l=1 if sc<.5 else 0; ls,Bd,Sf=Lv[l]; vy=925.; yf=lambda y:1722+(y-1812)*FS; lt=1-.42*sm(fg,1.1,3.6)
            br=1+.0045*np.sin(t*2*np.pi/3.6)
            for Lq,sh,b in ((Bd,74,br),(Sf,0,1.)):
                x0=540+(-(560+768)*FS-6)*fg; y0=vy+(yf(sh)-vy)*fg; ax=sc/ls; yb=1886*1.0; m=np.array([[ax,0,x0],[0,ax*b,y0-(b-1)*ax*yb*ls]],np.float64); w=cv2.warpAffine(Lq,m,(W,H),flags=cv2.INTER_LINEAR)
                al=w[...,3:]/255; cc=w[...,:3]/255*lt*(.94 if Lq is Bd else .80); out=out*(1-al)+cc*al
    if real: rn=np.random.default_rng(i); out=out+rn.normal(0,1,(H,W,1)).astype(np.float32)*.0065*hand
    if t<.0: pass
    return (S(out)*255+.5).astype(np.uint8)
if __name__=='__main__' and len(sys.argv)>1:
    ts=[float(x) for x in sys.argv[1:]]; I=[cv2.resize(kadras(x),(432,768),interpolation=cv2.INTER_AREA) for x in ts]; n=5; V=[np.hstack((I[j:j+n]+[np.zeros_like(I[0])]*n)[:n]) for j in range(0,len(I),n)]; cv2.imwrite('v.jpg',np.vstack(V),[1,88])
