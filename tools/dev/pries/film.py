# „Prieš…“ įžangos: film.py c1|c2|c3|c4 [--foto] → zaidimas/media/pries_cN.mp4 + zaidimas/snd/pries_cN.mp3 (1280×720, 24 k/s)
import cv2, numpy as np, subprocess, sys, os
W=os.path.dirname(os.path.abspath(__file__))+'/'; R=os.path.abspath(W+'../../..')+'/'; FPS=24; OW,OH=1280,720; SR=48000
s01=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def im(f):
    a=cv2.imread(f,cv2.IMREAD_COLOR); a=a.astype(np.float32); h,w=a.shape[:2]
    if w<1000: a=cv2.resize(a,(w*2,h*2),interpolation=cv2.INTER_NEAREST)
    return a
def kam(a,cx,cy,z):  # kamera: centras (0..1) ir priartinimas
    h,w=a.shape[:2]; k=OW/w*z; k=max(k,OH/h*z); tx=OW/2-cx*w*k; ty=OH/2-cy*h*k; tx=min(0,max(OW-w*k,tx)); ty=min(0,max(OH-h*k,ty))
    return cv2.warpAffine(a,np.float32([[k,0,tx],[0,k,ty]]),(OW,OH),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def yx(a): h,w=a.shape[:2]; return np.mgrid[0:h,0:w].astype(np.float32)
webp=lambda k:(subprocess.run(['ffmpeg','-v','error','-y','-i',R+f'zaidimas/img/s/{k}.webp','/tmp/pr_'+k+'.png'],check=True),im('/tmp/pr_'+k+'.png'))[1]
rng=np.random.default_rng(7)
# ——— vaizdas: kiekviena funkcija grąžina (trukmė, kadras(t)) ———
def c1():
    A=webp('ext_aidas'); B=im(W+'c1a.png'); Y,X=yx(B); n=cv2.GaussianBlur(rng.standard_normal(B.shape[:2]).astype(np.float32),(0,0),60); n/=np.abs(n).max(); Dk=B*np.float32([.30,.22,.18]); lp=cv2.GaussianBlur(((B.max(2)>205)&((Y<152)|((X<655)&(Y<205))|((X<430)&(Y<335)))).astype(np.float32),(0,0),3)[...,None]; Dk=Dk*(1-lp)+B*.62*lp
    def f(t):
        if t<1.0: return None
        if t<4.2: u=(t-1)/3.2; return kam(A,.62,.55,1.0+.10*u)*min(1,(t-1)/.5)
        u=t-4.2; q=s01(u,1.9,5.6)  # šešėlis slenka iš dešinės
        e=X*.93+Y*.38+n*150; edge=1950-q*1900; m=np.clip((e-edge)/230,0,1); m=(m*m*(3-2*m))[...,None]; fl=1-.03*np.sin(u*9)-.02*np.sin(u*23); return kam(B*fl*(1-m)+Dk*fl*m,.52,.55,1.0+.075*u/6.4)
    return 10.6,12.0,f
def c2():
    A=im(W+'c2a.png'); B=im(W+'c2b.png'); Y,X=yx(A)
    m=np.zeros(A.shape[:2],np.uint8); m[688:752,750:782]=(A[688:752,750:782].max(2)>34)*255; _,lb,sz,_=cv2.connectedComponentsWithStats(m,connectivity=8); m=((lb==1+np.argmax(sz[1:,4]))*255).astype(np.uint8); bg=cv2.inpaint(A.astype(np.uint8),cv2.dilate(m,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA).astype(np.float32); bgB=cv2.inpaint(B.astype(np.uint8),cv2.dilate(m,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA).astype(np.float32); mf=m.astype(np.float32)/255
    def rakt(base,bgp,ang,piv=(764.5,690.5)):
        M=cv2.getRotationMatrix2D(piv,ang,1); k=cv2.warpAffine(base,M,(base.shape[1],base.shape[0]),flags=cv2.INTER_NEAREST); a=cv2.warpAffine(mf,M,(base.shape[1],base.shape[0]),flags=cv2.INTER_LINEAR)[...,None]; return bgp*(1-a)+k*a
    x0,x1,y0,y1=640,880,628,763; up=lambda a:cv2.resize(a[y0:y1,x0:x1],None,fx=6,fy=6,interpolation=cv2.INTER_NEAREST); Uk,Ub,Um=up(A),up(bg),up(mf); px,py=(764.5-x0)*6,(690.5-y0)*6
    ns=[cv2.resize(cv2.GaussianBlur(rng.standard_normal((96,400)).astype(np.float32),(0,0),9),(3200,768),interpolation=cv2.INTER_CUBIC) for _ in range(2)]; ns=[x/np.abs(x).max() for x in ns]
    beam=np.clip((A-B).max(2)/150,0,1); beam=cv2.GaussianBlur(beam,(0,0),6)*(Y<640)
    def ang(t): return 17*np.exp(-t/3.3)*np.cos(2*np.pi*t/1.05)
    fk=[(0,1),(3.0,1),(3.08,.55),(3.2,.95),(3.5,.9),(3.56,.4),(3.7,.8),(4.1,.72),(4.9,.5),(4.97,.2),(5.1,.42),(6.2,.12),(6.7,0),(20,0)]
    def f(t):
        if t<1.0: return None
        if t<4.0:
            u=t-1; a=ang(u); M=cv2.getRotationMatrix2D((px,py),a,1); s=(Uk.shape[1],Uk.shape[0]); k=cv2.warpAffine(Uk,M,s); al=cv2.warpAffine(Um,M,s)[...,None]; o=(Ub*(1-al)+k*al)*1.9+3; return kam(np.clip(o,0,255),.52,.56,1.0+.05*u/3)*min(1,u/.5)
        u=t-4.0; L=float(np.interp(u,[a for a,_ in fk],[b for _,b in fk])); w=1-L; col=np.float32([L**1.7,L**1.12,L**.92])  # blėsdama šviesa šiltėja
        o=B+(A-B)*col; o=rakt(o,bgB+(bg-bgB)*col,ang(t-1)); fog=ns[0][:,int(u*26)+100:int(u*26)+1476]*.6+ns[1][:,int(900-u*17):int(900-u*17)+1376]*.6; o=o*(1+(fog*beam*.34)[...,None]); return kam(np.clip(o,0,255),.5,.5,1.0+.05*u/7.4)
    return 11.4,12.8,f
def c3():
    c=cv2.VideoCapture(W+'c3.mp4'); F=[]
    while True:
        ok,x=c.read()
        if not ok: break
        F.append(x.astype(np.float32))
    A=im(W+'c3a.png'); F0=cv2.resize(A,(1280,714),interpolation=cv2.INTER_AREA)
    def f(t):
        if t<1.0: return None
        u=t-1; i=int(max(0,(u-3.2))*24); a=F[min(i+4,len(F)-1)]; return kam(a,.35,.5,1.0+.16*u/8.0)*min(1,u/1.2)
    return 9.0,10.4,f
def c4():
    A=webp('ext_notaras'); B=im(W+'c4a.png'); Y,X=yx(B); C=684.
    amb=np.minimum(B,cv2.GaussianBlur(B,(0,0),3)*0+np.float32([15,17,18]))
    st=[(1.7,2.15),(2.35,2.8),(3.0,3.45),(3.65,4.1),(4.5,5.0)]
    def koja(u,k):  # pėdos vieta: iš dešinės į vidurį
        P=[910,780,C+30] if k else [910,830,735,C-34]; S=st[1::2] if k else st[0::2]; x=P[0]
        for (a,b),p in zip(S,P[1:]): x=x+(p-x)*s01(u,a,b)
        return x
    def f(t):
        if t<1.0: return None
        if t<4.2: u=(t-1)/3.2; return kam(A,.64,.22,1.0+.45*s01(u,-.3,1.25))*min(1,(t-1)/.5)
        u=t-4.2; d=np.maximum(0,Y-503); k=1+d/150; sh=np.zeros_like(X)
        for q in (0,1):
            fx=koja(u,q); c=C+(fx-C)*k; w=(15+d*.10); e=np.clip((w-np.abs(X-c))/(3+d*.07)+.5,0,1)*(Y>=488); sh=np.maximum(sh,e*np.exp(-d/210))
        mid=(koja(u,0)+koja(u,1))/2; vs=np.clip((58-abs(mid-C))/26,0,1); v=(Y<494)*(np.abs(X-C)<6)*vs; sh=np.maximum(sh,v*.93); g=(np.exp(-((X-mid)/120)**2)*np.exp(-d/260)*(Y>500))*.35*(1 if u>1.7 else 0); sh=np.clip(np.maximum(sh*.95,g),0,1)[...,None]
        o=amb*sh+B*(1-sh); o=255*(np.clip(o,0,255)/255)**.86*1.12; return kam(np.clip(o,0,255),.4985,.66,1.28+.24*u/6.8)
    return 11.2,12.6,f
# ——— garsas ———
def snd(f,ss=0,t=None,af=None):
    c=['ffmpeg','-v','error']+(['-stream_loop','3'] if t and t>7 else [])+['-ss',str(ss),'-i',R+f'zaidimas/snd/{f}.mp3']+(['-t',str(t)] if t else [])+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']; return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
class Mix:
    def __init__(s,d): s.a=np.zeros((int(d*SR),2),np.float32)
    def add(s,x,t,g=1.,fi=.01,fo=.05):
        x=np.atleast_2d(x.T).T if x.ndim==1 else x; x=np.repeat(x,2,1) if x.shape[1]==1 else x; x=x.copy(); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; i=int(t*SR); n=min(len(x),len(s.a)-i)
        if n>0: s.a[i:i+n]+=x[:n]*g
T=lambda d:np.arange(int(d*SR))/SR
boom=lambda d=1.4:(np.sin(2*np.pi*(46*T(d)+9*(1-np.exp(-T(d)*9))))*np.exp(-T(d)*2.6)).astype(np.float32)
def noise(d,lo,hi):
    from scipy.signal import butter,sosfilt
    return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.standard_normal(int(d*SR))).astype(np.float32)
def styga(fr,d=2.4):  # nutrūkęs stygos skambesys (Karplus–Strong)
    n=int(SR/fr); b=rng.uniform(-1,1,n); o=np.zeros(int(d*SR),np.float32); p=0.
    for i in range(len(o)): v=b[i%n]; o[i]=v; b[i%n]=.4985*(v+p); p=v
    return o
def dron(d,f0=55,g0=.1): t=T(d); return ((np.sin(2*np.pi*f0*t)+.6*np.sin(2*np.pi*f0*1.498*t+1)+.4*np.sin(2*np.pi*f0*2.01*t))*np.linspace(.05,1,len(t))**1.6*g0).astype(np.float32)
def garsas(k,cut,end):
    m=Mix(end); H=lambda t,g=.5:m.add(snd('heart',0,cut-t),t,g,.6,.03)
    if k=='c1':
        m.add(snd('amb_lobby',0,4.0,'lowpass=f=1800'),0,.55,.8,.4); m.add(snd('amb_lobby',0,cut-4.1,'lowpass=f=420'),4.1,.5,.2,.03); m.add(snd('amb_backstage',0,cut-4.1),4.1,.5,.3,.03); m.add(snd('ev_creak'),5.6,.55); m.add(dron(cut-5.2,55),5.2,1); H(6.4); m.add(boom(),cut,.55); m.add(styga(196),cut+.12,.34,.001,.6)
    if k=='c2':
        m.add(snd('amb_lake',0,cut),0,.7,.8,.03); m.add(snd('ev_wind',0,None),1.5,.35,.5,.8)
        for q in range(5):
            t0=1.05+q*.525; x=sum(np.sin(2*np.pi*fr*T(.16)+i)*np.exp(-T(.16)*(55+i*12)) for i,fr in enumerate((3900,5200,7100))).astype(np.float32); m.add(x,t0,.075*np.exp(-q*.45))
        for t0 in (7.06,7.56,8.95): m.add(noise(.05,900,5000),t0,.25,.001,.03)  # relės spragtelėjimas
        m.add(snd('ev_ice'),6.4,.6,.1,.5); m.add(dron(cut-5,49),5,1); H(7.2); m.add(boom(),cut,.55); m.add(snd('ev_ice',0,1.4),cut+.05,.5,.01,.8)
    if k=='c3':
        m.add(snd('amb_wind',0,cut),0,.6,1,.03); [m.add(snd('tick',0,.4),1.4+q*.9,.35*(1 if q<4 else .5)) for q in range(6)]; f=noise(cut-4.4,40,340)*np.linspace(0,1,int((cut-4.4)*SR))**1.4; m.add(f,4.4,1.1)
        for q in range(60): t0=5+4*rng.random()**.6; m.add(noise(.02,1200,6000)*np.exp(-T(.02)*300),t0,.5*rng.random()*(t0-4.6)/4,.0005,.004)
        m.add(dron(cut-4,46),4,1.1); H(5.4); m.add(snd('ev_glass'),cut-.10,.8); m.add(boom(),cut,.6)
    if k=='c4':
        m.add(snd('amb_wind',0,4.4),0,.6,.8,.3); m.add(snd('amb_notary',0,cut-4.1),4.1,.55,.2,.03); [m.add(snd('tick',0,.4),4.6+q*.95,.3) for q in range(7)]
        for i,t0 in enumerate((2.15,2.8,3.45,4.1,5.0)): x=noise(.16,60,300)*np.exp(-T(.16)*26); m.add(x,4.2+t0-.04,1.5-.0*i,.002,.03); m.add(snd('ev_creak',.3+.2*i,.35,'lowpass=f=900'),4.2+t0,.16,.05,.1)
        m.add(dron(cut-5,52),5,1.1); H(7.4); m.add(boom(),cut,.6); x=noise(.03,1500,7000); m.add(x,cut+.35,.6,.0005,.015); m.add(noise(.05,300,2500),cut+.47,.9,.0005,.03)  # spyna
    a=np.tanh(m.a*1.15); o=R+f'zaidimas/snd/pries_{k}.mp3'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-19:TP=-2:LRA=14','-ar',str(SR),'-b:a','128k',o],input=a.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        cut,end,f=dict(c1=c1,c2=c2,c3=c3,c4=c4)[k](); g=lambda t:np.zeros((OH,OW,3),np.uint8) if (t>=cut or (x:=f(t)) is None) else np.clip(x*VG,0,255).round().astype(np.uint8)
        yy,xx=np.mgrid[0:OH,0:OW]; VG=(1-.42*np.clip((((xx-OW/2)/(OW*.62))**2+((yy-OH/2)/(OH*.62))**2)-.35,0,1))[...,None].astype(np.float32)
        ts=np.linspace(1.3,cut-.05,20); S=np.vstack([np.hstack([cv2.putText(cv2.resize(g(t),(480,270),interpolation=cv2.INTER_AREA),f'{t:.1f}',(6,18),0,.5,(0,255,255),1) for t in ts[r*4:r*4+4]]) for r in range(5)]); cv2.imwrite(f'/tmp/pr_{k}.png',S)
        if '--foto' in sys.argv: continue
        o=R+f'zaidimas/media/pries_{k}.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-profile:v','high','-level','4.0','-preset','slow','-crf','21','-maxrate','3500k','-bufsize','5000k','-g','48','-pix_fmt','yuv420p','-movflags','+faststart',o],stdin=subprocess.PIPE)
        for i in range(int(end*FPS)): p.stdin.write(g(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; garsas(k,cut,end); print(k,end,'s',os.path.getsize(o)//1024,'KB',os.path.getsize(R+f'zaidimas/snd/pries_{k}.mp3')//1024,'KB')
