# Tikri Beno kadrai treileriui (nuotraukos – /home/claude/reels/kadrai/foto, į git nededamos): k_tv.mp4 – veidai televizoriuje, k_vokai.mp4 – vokai prie žvakės. python3 tikri.py [--foto]
import cv2, numpy as np, subprocess, os, sys
W=os.path.dirname(os.path.abspath(__file__))+'/'; D='/home/claude/reels/kadrai/foto/'; P=W+'../../../zaidimas/img/p/'; FOTO='--foto' in sys.argv; FPS=30; OW,OH=1080,1920
rd=lambda n:cv2.imread(f'{D}{n}.jpg'); lin=lambda x:np.power(np.float32(x)/255,2.2); gam=lambda x:np.power(np.clip(x,0,1),1/2.2)*255; ease=lambda q:(lambda z:z*z*z*(z*(6*z-15)+10))(float(np.clip(q,0,1))); rng=np.random.default_rng(3)
GR=[cv2.GaussianBlur(rng.normal(0,1,(OH,OW)).astype(np.float32),(0,0),.8)*4.2 for _ in range(6)]
def rasyk(o,n,f):
    if FOTO: return
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',W+o],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(f(i/FPS,i).tobytes())
    p.stdin.close(); assert p.wait()==0; print(o,n)
fin=lambda x,i:np.clip(x+GR[i%6][...,None],0,255).round().astype(np.uint8)
# ——— televizorius ———
UP=330; T=rd(1231).astype(np.float32); T[770:800,712:738]=T[770:800,745:771]; H,B=T.shape[:2]
def lap(x,cx,cy,r): m=np.zeros(x.shape[:2],np.uint8); cv2.circle(m,(cx,cy),r,255,-1); return cv2.inpaint(np.clip(x,0,255).astype(np.uint8),m,7,cv2.INPAINT_TELEA).astype(np.float32)
T=lap(T,419,913,22); C=np.zeros((H+UP,B,3),np.float32); C[UP:]=T
v=np.linspace(.25,1,UP)[:,None,None]; C[:UP]=cv2.GaussianBlur(np.repeat(T[4:5],UP,0),(1,0) if 0 else (0,0),3)*v; wall=np.float32([20,17,16]); wx=np.clip((np.arange(B)-92)/26.,0,1)*np.clip((1450-np.arange(B))/26.,0,1); C[:UP]=C[:UP]*(1-wx[None,:,None])+wall*wx[None,:,None]*(.55+.45*v)
HT=np.float64([[1,0,0],[0,1,UP],[0,0,1]])@np.load(D+'H_tv.npy'); Q=cv2.perspectiveTransform(np.float32([[[-14,-14],[1934,-14],[1934,1094],[-14,1094]]]),HT)[0]; cv2.fillConvexPoly(C,np.int32(Q.round()),(7,6,6),cv2.LINE_AA)
C=gam(lin(C)*np.float32([.78,.86,.97])*.98)
def turinys(n):
    a=cv2.imread(P+n+'.webp',cv2.IMREAD_UNCHANGED)[...,:3]; h,w=a.shape[:2]; k=2160/(h*.90); im=cv2.resize(cv2.resize(a,None,fx=6,fy=6,interpolation=cv2.INTER_NEAREST),(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA)[int(h*k*.015):][:2160]
    fo=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(192,108)),(0,0),9),(3840,2160)).astype(np.float32)*.42; x=(3840-im.shape[1])//2; m=np.clip(np.minimum(np.arange(im.shape[1]),np.arange(im.shape[1])[::-1])/90.,0,1)[None,:,None]; fo[:,x:x+im.shape[1]]=fo[:,x:x+im.shape[1]]*(1-m)+im*m
    fo=np.clip(fo*1.12+4,0,255); r=[fo]; [r.append(cv2.resize(r[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)) for _ in range(3)]; return r
V=[turinys(n) for n in ('rasa_nervous','minde_nervous','tomas_angry','paulius_calm')]
cen=cv2.perspectiveTransform(np.float32([[[960,540]]]),HT)[0,0]; S0,S1=2.95,.8303; E1=np.array([770.5,(H+UP)-OH/2/S1])
def kam(t):
    q=ease((t-.80)/1.15); s=np.exp(np.log(S0*(1+.03*min(t,1)))*(1-q)+np.log(S1*(1+.012*max(0,t-1.7)))*q); z=(1/s-1/S0)/(1/S1-1/S0); c=cen*(1-z)+E1*z; return np.float64([[s,0,OW/2-s*c[0]],[0,s,OH/2-s*c[1]],[0,0,1]]),s
def tv(t,i):
    K,s=kam(t); j=min(3,int(t/.6)); kk=t-j*.6; bl=.75*np.exp(-kk*14) ; x=cv2.warpPerspective(C,K,(OW,OH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*(1+.18*bl)
    r=3840/(1308*s); l=int(np.clip(np.floor(np.log2(max(1,r))),0,3)); z=1+.05*kk; im=V[j][l]; h,w=im.shape[:2]; A=np.float64([[1920/w*z,0,960*(1-z)],[0,1080/h*z,460*(1-z)],[0,0,1]]); G=K@HT@A
    im=im*(1-bl)+255*bl; c=cv2.warpPerspective(im,G,(OW,OH),flags=cv2.INTER_LINEAR); m=np.zeros((OH,OW),np.uint8); q=cv2.perspectiveTransform(np.float32([[[0,0],[1920,0],[1920,1080],[0,1080]]]),K@HT)[0]; cv2.fillConvexPoly(m,np.int32((q*16).round()),255,cv2.LINE_AA,4); m=(m/255.).astype(np.float32)[...,None]
    x=x*(1-m)+c*m; g=cv2.resize(cv2.GaussianBlur(cv2.resize(c*m,(135,240),interpolation=cv2.INTER_AREA),(0,0),9),(OW,OH)); x=x+g*.16*(1-m)*(1+bl); return fin(x,i)
# ——— vokai ———
g_=lambda x:cv2.createCLAHE(4,(8,8)).apply(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY))
def ant(a,b):
    s=cv2.SIFT_create(6000); ka,da=s.detectAndCompute(g_(a),None); kb,db=s.detectAndCompute(g_(b),None); m=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.72*y.distance]
    M,_=cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in m]),np.float32([kb[x.trainIdx].pt for x in m]),ransacReprojThreshold=3); return cv2.warpAffine(a,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
L0=rd(1228); A,D0,M0=[ant(rd(n),L0) for n in (1225,1226,1227)]
for q in ((768,70,16),(770,117,16),(755,158,16)): A,M0=[lap(z,*q) for z in (A,M0)]; D0=lap(D0,*q)
AL,DL,ML=lin(A),lin(D0),lin(M0); yy,xx=np.mgrid[0:H,0:B].astype(np.float32)
sc=lambda y:np.maximum(.35,(y+900)/1480.); X=(xx-1165)/sc(yy)*.0453; Z=75/sc(yy)-75/sc(np.float32(650)); hh=19.; E=(hh*hh/(X*X+Z*Z+hh*hh))**1.35      # taško šviesa ant stalo
pol=lambda q,b:cv2.GaussianBlur(cv2.fillPoly(np.zeros((H,B),np.uint8),[np.array(q)],255).astype(np.float32)/255,(0,0),b)[...,None]
ZV=pol([(1104,345),(1122,306),(1180,298),(1252,298),(1266,345),(1223,640),(1196,657),(1122,657),(1091,638)],1.8); BGR=np.float32
FO=np.clip((600-yy)/70.,0,1)[...,None]*(1-ZV); gl=np.exp(-(((xx-1182)/230.)**2+((yy-320)/210.)**2))[...,None].astype(np.float32); kr=np.clip((yy-560)/110.,0,1)[...,None]
z_=gam(DL*.9+ML*.33)/255
# žvakė su savo kontūru ir šešėliais – iš tikros nuotraukos (1228), tik šviesa suvienodinta; viršus (vaškas, liepsna) – iš tamsesnių kadrų, kad neperšviestų
LL=lin(L0); SR=pol([(1040,250),(1330,250),(1330,640),(1290,720),(1040,720)],30); SR=SR*np.clip((720-yy)/60.,0,1)[...,None]; ZI=pol([(1112,350),(1126,312),(1180,304),(1246,304),(1258,350),(1236,560),(1098,560)],5)*(1-np.clip((yy-400)/130.,0,1))[...,None]
zi=(slice(600,700),slice(985,1060)); zr=(slice(600,700),slice(1250,1330))
def sviesa(t):
    fl=1+.055*np.sin(2*np.pi*2.1*t+.4)+.045*np.sin(2*np.pi*5.3*t+1.7)+.03*np.sin(2*np.pi*8.9*t); return (.07+.93*ease((t+.05)/.95))*fl,.012+.075*ease(t/1.1)
def kadr(t):
    c,a=sviesa(t); x=AL*(a*BGR([1.05,.96,.90])+c*E[...,None]*BGR([.36,.80,1.50])*1.35); x=x+ML*FO*BGR([.6,.95,1.15])*.55*c+gl*BGR([.018,.06,.12])*c; g=(np.median(x[zi].reshape(-1,3),0)/np.median(LL[zi].reshape(-1,3),0)+np.median(x[zr].reshape(-1,3),0)/np.median(LL[zr].reshape(-1,3),0))/2; x=x*(1-SR)+(LL*g+gl*BGR([.018,.06,.12])*c*(1-ZV))*SR; x=x*(1-ZI)+lin(z_*255)*BGR([.72,.97,1.12])*(.6+.4*c)*ZI; x=1-np.exp(-x*1.65); return gam(x)
def vokai(t,i):
    q=t/2.35; s=OH/H*(1.0+.085*q); c=np.array([945+0*q,1008-70*q]); hw=OW/2/s; c[0]=min(c[0],B-hw); hv=OH/2/s; c[1]=np.clip(c[1],hv,H-hv); K=np.float32([[s,0,OW/2-s*c[0]],[0,s,OH/2-s*c[1]]]); return fin(cv2.warpAffine(kadr(t),K,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),i)
if FOTO:
    cv2.imwrite('/tmp/zv.jpg',np.hstack([vokai(t,0)[200:760,440:1080] for t in (0,.4,2.2)]))
    a=np.hstack([tv(t,0) for t in (.3,1.1,1.35,1.6,2.3)]); b=np.hstack([vokai(t,0) for t in (0,.25,.5,1.2,2.3)]); cv2.imwrite('/tmp/tk.jpg',cv2.resize(np.vstack([a,b]),None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA))
else: rasyk('k_tv.mp4',74,tv); rasyk('k_vokai.mp4',73,vokai)
