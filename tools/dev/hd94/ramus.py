# Nykštys brūkšteli vieną kartą ir lieka vietoje: rankos sritis iš ramių kadrų, snygis – iš tikrosios sekos. k4.mp4 → k4_ramus.mp4
import cv2, numpy as np, subprocess, sys, os
W=os.path.dirname(os.path.abspath(__file__))+'/'; c=cv2.VideoCapture(W+'k4.mp4'); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
N=len(F); H,B=F[0].shape[:2]
def pp(a,b,n,s=0):  # pirmyn–atgal tarp ramių kadrų
    k=list(range(a,b+1))+list(range(b-1,a,-1)); return [k[(i+s)%len(k)] for i in range(n)]
src=list(range(N))
src[24:44]=pp(22,31,20,2)   # laukia atidarytas, nykštys nejuda; tada vienas brūkštelėjimas (44–47)
src[51:]=pp(100,120,N-51)                                          # dega, ranka stovi
m=np.zeros((H,B),np.uint8); cv2.fillPoly(m,[np.array([(270,150),(560,120),(760,230),(800,380),(800,660),(560,680),(330,600),(270,440)])],255); m=cv2.GaussianBlur(m,(0,0),16)[...,None].astype(np.float32)/255
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{B}x{H}','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',W+'k4_ramus.mp4'],stdin=subprocess.PIPE)
out=[]
for i,s in enumerate(src):
    o=F[i] if s==i else (F[i]*(1-m)+F[s]*m).round().astype(np.uint8)
    out.append(o); P.stdin.write(o.tobytes())
P.stdin.close(); assert P.wait()==0
# nykščio galo aukštis kiekviename kadre: šabloninis sekimas
def seka(L):
    t=cv2.cvtColor(L[110][225:300,480:560],cv2.COLOR_BGR2GRAY); r=[]
    for f in L[51:]:
        g=cv2.cvtColor(f[190:335,445:600],cv2.COLOR_BGR2GRAY); _,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(g,t,cv2.TM_CCOEFF_NORMED)); r.append(p[1]+190-225)
    return r
a,b=seka(F),seka(out); print('nykštys po užsidegimo, px: buvo',min(a),'…',max(a),'| dabar',min(b),'…',max(b))
d=[float(np.abs(out[i][150:660,270:800].astype(int)-out[i-1][150:660,270:800]).mean()) for i in range(1,N)]; print('didžiausi šuoliai',sorted([(round(x,1),i+1) for i,x in enumerate(d)])[-8:])
k=[22,24,28,32,36,38,40,41,42,43,44,45,46,47,48,49,50,51,52,54,58,62,66,70,75,80,85,90,100,115]
S=np.vstack([np.hstack([cv2.putText(cv2.resize(out[j][150:560,270:680],(190,190)),str(j),(4,14),0,.45,(0,255,255),1) for j in k[r*10:r*10+10]]) for r in range(3)]); cv2.imwrite('/tmp/k_c.png',S)
