# Treilerio pabaiga: liepsna dega, dangtelis užsitrenkia (atidarymo kadrai atbulai, apšviesti liepsna), šviesa dingsta. → ../trailer/k4u.mp4 (30 k/s). Nemokama – iš jau turimų kadrų.
import cv2, numpy as np, subprocess, os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sniegas.py')).read().split("p=subprocess.Popen")[0]; exec(src)
exec(open(W+'sniegas.py').read().split("stdin=subprocess.PIPE)\n")[1].split("for i,f in enumerate(F)")[0])
f32=lambda x:np.clip(x,0,255).astype(np.uint8)
def lit(i):
    g=valyk(F[i]); return g*(1-Q)+cv2.GaussianBlur(cv2.medianBlur(f32(g),41),(0,0),5)*Q if i>=33 else g
UZ=4.40; N0=int(UZ*30)
R=lit(int(UZ*24)-1); U=lit(24)
# neapšviestas kadras sulygiuojamas su degančiu pagal korpusą ir pirštus (posūkis + poslinkis)
gr=lambda x:cv2.createCLAHE(3,(8,8)).apply(cv2.GaussianBlur(cv2.cvtColor(f32(x),cv2.COLOR_BGR2GRAY),(0,0),2))
km=np.zeros((H,B),np.uint8); cv2.fillPoly(km,[np.array([(350,345),(480,315),(560,400),(640,470),(640,600),(480,590),(330,470)])],255)
best=None
for y0 in (0,10,20,30):
    try: c_,m_=cv2.findTransformECC(gr(R),gr(U),np.float32([[1,0,0],[0,1,-y0]]),cv2.MOTION_EUCLIDEAN,(3,300,1e-6),km,5)
    except cv2.error: continue
    if best is None or c_>best[0]: best=(c_,m_)
print('lygiavimas',round(best[0],3),best[1].round(3).tolist())
sh=lambda x:cv2.warpAffine(x.astype(np.float32),best[1],(B,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
KB=cv2.GaussianBlur(cv2.dilate(K,np.ones((61,61),np.uint8)),(0,0),9)[...,None]
# liepsna atskirai ir jos šviesa kaip stiprinimo žemėlapis
P=np.zeros((H,B),np.uint8); cv2.fillPoly(P,[np.array([(425,325),(420,200),(455,140),(490,200),(488,325)])],255); P=cv2.GaussianBlur(P.astype(np.float32)/255,(0,0),4)[...,None]
bg=cv2.inpaint(f32(R),((P[...,0]>.05)*255).astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32); FL=np.clip(R-bg,0,255)*P; bl=lambda x:cv2.GaussianBlur(x,(0,0),26)
GN=np.clip((bl(bg)+3)/(bl(sh(U))+3),.8,3.2)
def cl(i,g,fl,sq=1.):
    x=sh(lit(i)); x=x*(1+(GN-1)*g); w=(1-KB)*min(1,g*1.2); x=x*(1-w)+bg*w
    if fl:
        M=np.float32([[1,0,0],[0,sq,318*(1-sq)]]); x=np.clip(x+cv2.warpAffine(FL,M,(B,H))*fl,0,255)
    return x
# (kadras, šviesa, liepsna, liepsnos aukštis): nykštys pakyla, dangtelis krenta, užgęsta
SEKA=[(27,1,1,1),(26,1,1,.97),(25,1,1,1),(24,1,1,1.02),(23,1,1,.98),(24,1,1,1),(13,.85,.8,.6),(12,.3,0,1),(11,.12,0,1),(10,.05,0,1),(9,0,0,1),(8,0,0,1),(8,0,0,1),(8,0,0,1),(8,0,0,1)]
o=os.path.join(W,'../trailer/k4u.mp4'); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{B}x{H}','-r','30','-i','-','-c:v','libx264','-crf','13','-preset','medium','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE); V=[]; buf={}
for n in range(N0+len(SEKA)):
    t=n/30
    if n<N0:
        i=int(t*24)
        if i not in buf: buf={i:lit(i)}
        g=buf[i]; s=1. if i>=28 else 0.
    else: k=SEKA[n-N0]; g=cl(*k); s=float(k[1])
    A=snig(t,s>0); a=np.maximum(A[0]*(1-K),A[1])[...,None]; col=np.float32([205,205,200])*(1-.45*LG)+np.float32([110,170,235])*.45*LG; col=col*(1-.6*G*s)+np.float32([120,185,250])*.6*G*s
    x=np.clip(g*(1-a)+col*a,0,255).round().astype(np.uint8); p.stdin.write(x.tobytes())
    if n>=N0-3: V.append(cv2.putText(x[60:620,200:760].copy(),str(n-N0),(10,50),0,1.6,(0,255,255),3))
p.stdin.close(); assert p.wait()==0; V+=[V[-1]*0]*(20-len(V)); cv2.imwrite('/tmp/uz.png',cv2.resize(np.vstack([np.hstack(V[r*5:r*5+5]) for r in range(4)]),None,fx=.68,fy=.68,interpolation=cv2.INTER_AREA)); print('trenksmas',round((N0+9)/30,3),'kadru',N0+len(SEKA))

# dangtelio trenksmas: tas pats įrašas, žemesnis, su tuščio kiemo aidu (smūgis ties 0.08 s)
def garsas():
    SR=48000; r=subprocess.run(['ffmpeg','-v','error','-ss','0.03','-t','0.6','-i',W+'v4.wav','-af','asetrate=48000*0.86,aresample=48000,highpass=f=90,bass=g=6:f=170','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).copy(); x/=np.abs(x).max(); n=int(.75*SR); t=np.arange(n)/SR; rng=np.random.default_rng(4); o=[]
    for _ in range(2):
        ir=rng.normal(size=n)*np.exp(-t*8); F_=np.fft.rfft(ir); f=np.fft.rfftfreq(n,1/SR); ir=np.fft.irfft(F_/np.sqrt(1+(f/1400)**4)*(f>120),n); L_=len(x)+n; w=np.fft.irfft(np.fft.rfft(x,L_)*np.fft.rfft(ir,L_),L_); w/=np.abs(w).max(); y=np.zeros(L_); y[:len(x)]+=x*.8; y+=w*.34; o.append(y)
    y=np.stack(o,1)[:int(.86*SR)]; k=int(.2*SR); y[-k:]*=np.linspace(1,0,k)[:,None]**1.5; y=np.tanh(y*1.25)/1.25
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-',W+'../trailer/ziebt_u.wav'],input=y.astype(np.float32).tobytes(),check=True)
garsas()
