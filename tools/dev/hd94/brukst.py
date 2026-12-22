# Žiebtuvėlis: dangtelis iš naujo klipo (N), nykštys pervažiuoja ratuką kaip pirmame klipe (O), po to ranka rami ir juda tik liepsna. → k4_ramus.mp4
import cv2, numpy as np, subprocess, os
W=os.path.dirname(os.path.abspath(__file__))+'/'
def rd(f):
    c=cv2.VideoCapture(f); L=[]
    while True:
        ok,x=c.read()
        if not ok: return L
        L.append(x)
N=rd(W+'k4.mp4'); O=rd(W+'../trailer/k4_senas.mp4'); H,B=N[0].shape[:2]
Y,X=np.mgrid[0:H,0:B].astype(np.float32)
bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def be_liepsnos(f,x0,x1,y1,y0=120,thr=105):  # liepsna → fonas
    m=np.zeros((H,B),np.uint8); r=f[y0:y1,x0:x1].max(2); m[y0:y1,x0:x1]=(r>thr)*255; m[y0:y1,x0:x1]=cv2.dilate(m[y0:y1,x0:x1],np.ones((13,13),np.uint8)); m[y1:]=0
    s=cv2.inpaint(cv2.resize(f,(B//2,H//2),interpolation=cv2.INTER_AREA),(cv2.resize(m,(B//2,H//2))>0).astype(np.uint8)*255,7,cv2.INPAINT_TELEA); s=cv2.resize(s,(B,H)); a=bl(m.astype(np.float32)/255,1.5)[...,None]; return f*(1-a)+s*a
# tamsinimas: kiek šviesos prideda liepsna (tas pats kadras su ugnimi ir be jos)
lit=be_liepsnos(N[110],425,490,292); unl=N[24].astype(np.float32); Rr=(bl(unl,22)+4)/(bl(lit.astype(np.float32),22)+4); Rl=Rr.mean(2,keepdims=True); Rr=np.clip(Rl*.75+Rr*.25,.3,1.1)*np.float32([1.0,.985,.97])
Rr=np.maximum(Rr,(.30+.22*np.clip((X-470)/40,0,1))[...,None])
# kietos vietos: rankos kaukė (dešinėje pereina į naujo klipo rankovę), tramvajaus pusė lieka iš naujo klipo
M=np.zeros((H,B),np.uint8); cv2.fillPoly(M,[np.array([(284,246),(378,218),(394,258),(398,150),(560,100),(800,190),(960,300),(960,640),(800,720),(560,720),(400,640),(352,480),(338,428),(292,412)])],255); M0=M; Mt=bl(M.astype(np.float32)/255,5)[...,None]; Mp=bl(M.astype(np.float32)/255,16)[...,None]; lk=np.clip((X-400)/60,0,1)[...,None]; M=Mt*(1-lk)+Mp*lk; Mp=np.zeros((H,B),np.uint8); cv2.fillPoly(Mp,[np.array([(250,130),(560,100),(800,190),(960,300),(960,640),(800,720),(560,720),(330,640),(250,440)])],255); Mp=bl(Mp.astype(np.float32)/255,18)[...,None]
wx=np.clip((960-X)/330,0,1); wx=wx*wx*(3-2*wx)
g=lambda f:cv2.GaussianBlur(cv2.cvtColor(np.clip(f,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),1.5)[330:640,330:760]
def lyg(a,b):  # b → a
    m=np.eye(2,3,dtype=np.float32); c,m=cv2.findTransformECC(g(a),g(b),m,cv2.MOTION_TRANSLATION,(3,120,1e-6),None,5); return m[0,2],m[1,2],c
def warp(f,dx,dy): return cv2.remap(f.astype(np.float32),X+dx*wx,Y+dy*wx,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
top={48:329,49:329,50:328,51:328,52:326,53:324,54:322,55:321,56:319,57:319,58:318}
PL=np.median(np.stack(N[20:32]),0).astype(np.uint8)
def kauke(f,fl,top,dl=0):  # rankos ir žiebtuvėlio kontūras (GrabCut), liepsna – fonas
    x0,y0,x1,y1=270,150,1000,720; c=f[y0:y1,x0:x1]; g=np.full(c.shape[:2],cv2.GC_PR_BGD,np.uint8)
    po=lambda q,v:cv2.fillPoly(g,[np.array(q)-[x0,y0]],v)
    po([(296,262),(372,236),(402,372),(420,380),(415,330),(470,318),(490,330),(488,270),(530,240),(700,330),(800,372),(1000,372),(1000,720),(620,720),(400,560),(350,440),(320,400)],cv2.GC_PR_FGD)
    po([(312,275),(364,256),(388,350),(338,372)],cv2.GC_FGD); po([(436,400),(520,378),(545,470),(470,500)],cv2.GC_FGD); po([(430,340),(478,332),(480,362),(436,372)],cv2.GC_FGD); po([(560,330),(660,360),(760,440),(1000,440),(1000,640),(700,640),(600,560)],cv2.GC_FGD)
    if fl.any(): w=c.astype(int); w=((w[...,2]-w[...,0]>34)&(w[...,2]>128)); w[:,:486-x0]=0; w[:102]=0; w[220:]=0; w[:,640-x0:]=0; w=cv2.morphologyEx(w.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); g[w>0]=cv2.GC_FGD
    g[fl[y0:y1,x0:x1]>0]=cv2.GC_BGD; g[:78]=cv2.GC_BGD; g[:96,410-x0:]=cv2.GC_BGD; yy,xx=np.mgrid[y0:y1,x0:x1]; g[(xx<410)&(yy<np.interp(xx,[290,372,392,410],[256,227,252,300])-3+dl)]=cv2.GC_BGD; g[(xx<296)&(yy>300)&(yy<390)&(xx<285)]=cv2.GC_BGD; g[:,:8]=cv2.GC_BGD; g[:top-y0-3,410-x0:470-x0]=cv2.GC_BGD
    if fl.any(): po([(485,top+6),(504,top+8),(508,top+32),(488,top+36)],cv2.GC_FGD)
    cv2.grabCut(c,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(s[1:,4])).astype(np.uint8) if n>1 else m
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); m[:150]=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((13,13),np.uint8))[:150]
    n,l,s,_=cv2.connectedComponentsWithStats(1-m); [m.__setitem__(l==q,1) for q in range(1,n) if s[q,4]<260]
    o=np.zeros((H,B),np.float32); o[y0:y1,x0:x1]=m; return o
nieko=np.zeros((H,B),np.uint8); kN=cv2.dilate(kauke(PL,nieko,292-3),np.ones((25,25),np.uint8)); kN[:,1000:]=1
q=cv2.resize(PL,(B//4,H//4),interpolation=cv2.INTER_AREA); C=cv2.inpaint(q,(cv2.resize(kN,(B//4,H//4))>.05).astype(np.uint8)*255,9,cv2.INPAINT_TELEA); C=bl(cv2.resize(C,(B,H),interpolation=cv2.INTER_CUBIC).astype(np.float32),5); kk=bl(kN,4)[...,None]; C=PL*(1-kk)+C*kk
def tamsus(j):
    x1=484 if j>51 else 490; fl=np.zeros((H,B),np.uint8); fl[120:top[j],408:x1]=(O[j][120:top[j],408:x1].max(2)>105)*255; fl=cv2.dilate(fl,np.ones((5,5),np.uint8)); fl[top[j]:]=0
    f=be_liepsnos(O[j],408,x1,top[j])*Rr; m=bl(kauke(O[j],fl,top[j],{50:12,51:11,52:6,53:3}.get(j,0)),.8)[...,None]; tamsus.m=m; return f*m+C*(1-m)
dx,dy,c=lyg(N[39].astype(np.float32),tamsus(58)); print('poslinkis jungtyje',round(float(dx),1),round(float(dy),1),round(c,3))
# dangtelis atsidaro, nykštys iškart pakyla ir brūkšteli žemyn; klipai susijungia pačiame kibirkšties blyksnyje
seq=list(range(0,21))+[33,34,35,36,37,38,39]; P=list(range(59,67)); out=[]
for i,s in enumerate(seq): out.append((N[i]*(1-Mp)+N[s]*Mp) if i!=s else N[i].astype(np.float32))
for a,j in enumerate(P):
    i=len(out); k=max(0,1-(a+.5)/len(P)); k=k*k*(3-2*k); o=N[max(i,48)]*(1-M)+warp(O[j].astype(np.float32),dx*k,dy*k)*M
    d=np.clip(O[j].astype(np.float32)-bl(O[57].astype(np.float32),3)-22,0,255); d[330:]=0; out.append(o+d*(1-M))
print('ugnis nuo kadro',len(seq))
# ramu: ranka iš O[66], liepsna iš O[104..119]
h=be_liepsnos(O[66],405,488,331,thr=120)
def baze(f):  # liepsnos mėlyno pagrindo vidurys
    r=f[240:345,410:500].astype(int); m=((r[...,0]>150)&(r[...,0]>r[...,2]+25)); ys,xs=np.nonzero(m); return xs.mean()+410,np.percentile(ys,95)+240
b0=baze(O[66]); FL=[]
for j in range(104,120):
    f=O[j].astype(np.float32); bx,by=baze(O[j]); base=be_liepsnos(O[j],425,505,int(by)+2,y0=100)
    al=np.clip((f-base).max(2,keepdims=True)/70,0,1); al[int(by)+3:]=0; al[:, :int(bx)-42]=0; al[:, int(bx)+42:]=0; d=np.dstack([f*al,al]); FL.append((cv2.warpAffine(d,np.float32([[1,0,b0[0]-bx],[0,1,b0[1]-by]]),(B,H)),float(al.sum())))
av=np.mean([x[1] for x in FL]); ring=list(range(16))+list(range(14,0,-1)); a=0
while len(out)<len(N):
    i=len(out); d,s=FL[ring[(a*1)%30]]; k=1+.035*np.clip((s-av)/av*2,-1,1); out.append(N[max(i,48)]*(1-M)+np.clip(h*k*(1-d[...,3:])+d[...,:3],0,255)*M); a+=1
out=[np.clip(x,0,255).round().astype(np.uint8) for x in out]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{B}x{H}','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',W+'k4_ramus.mp4'],stdin=subprocess.PIPE); [p.stdin.write(x.tobytes()) for x in out]; p.stdin.close(); assert p.wait()==0
r=list(range(10,50)); S=np.vstack([np.hstack([cv2.putText(cv2.resize(out[j][150:560,270:680],(236,236),interpolation=cv2.INTER_AREA),str(j),(4,14),0,.45,(0,255,255),1) for j in r[q*8:q*8+8]]) for q in range(5)]); cv2.imwrite('/tmp/k_n.png',S); cv2.imwrite('/tmp/k_full.png',np.vstack([np.hstack([out[q][170:430,300:660] for q in (26,27,28,29,30)]),np.hstack([out[q][170:430,300:660] for q in (31,32,33,34,36)])]))
