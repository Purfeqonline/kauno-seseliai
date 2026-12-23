# k2.mp4: tikroji „Romuva“, praeiviai iš ankstesnio kadro (tik siluetai), sniegas, žibintas, lėtas artėjimas prie stiklo bokšto. Be generavimo.
import cv2, numpy as np, subprocess
P='/home/claude/kauno-seseliai/tools/dev/romuva/'; T='/home/claude/kauno-seseliai/tools/dev/trailer/k2.mp4'
f=cv2.imread(P+'k2_1.png').astype(np.float32); H,W=f.shape[:2]; N,FPS=121,24; rng=np.random.default_rng(2)
cap=cv2.VideoCapture(P+'k2_senas.mp4'); fr=[]
while 1:
    ok,i=cap.read()
    if not ok: break
    fr.append(cv2.resize(i,(W,H),interpolation=cv2.INTER_LINEAR))
S=W/480
def kauke(i,x,y0,y1,hw,thr):  # didžiausias tamsus siluetas lange
    X0,X1=int(max(0,x-hw)),int(min(W,x+hw)); Y0,Y1=int(max(0,y0)),int(min(H,y1)); d=(fr[i][Y0:Y1,X0:X1].max(2)<thr).astype(np.uint8); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,l,s,c=cv2.connectedComponentsWithStats(d); m=np.zeros((H,W),np.uint8)
    if n<2: return m,None
    k=1+int(np.argmax([s[j,4]-6*abs(c[j][0]-(x-X0)) for j in range(1,n)])); q=(l==k).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m[Y0:Y1,X0:X1]=q; return m,s[k]+np.array([X0,Y0,0,0,0])
a=lambda i,p: np.interp(i,[t[0] for t in p],[t[1] for t in p])*S
MX=[(0,283),(12,281),(24,279),(36,274),(48,272),(60,264),(72,263),(84,255),(96,252),(108,241),(120,234)]; MT=[(0,193),(36,191),(60,190),(84,188),(120,185)]; MB=[(0,254),(24,262),(40,268),(60,271),(120,271)]
KA=[(0,324),(24,325),(60,328),(96,331),(120,332)]; KB=[(0,348),(24,350),(60,352),(96,350),(120,350)]
def galva(i,m):  # skrybėlė ir veidas gali būti atskiri dėmenys – sujungiami su liemeniu
    ys,xs=np.nonzero(m); top=ys.min(); L=np.interp(i,[0,120],[52,84]); sel=ys<np.median(ys); c=xs[sel].mean(); hw=np.interp(i,[0,120],[17,34]); d=np.zeros((H,W),np.uint8); Y0=int(max(0,np.interp(i,[0,120],[193,185])*S-14)); Y1=int(top+14); X0,X1=int(c-hw),int(c+hw)
    if Y1<=Y0+4: return m
    d[Y0:Y1,X0:X1]=(fr[i][Y0:Y1,X0:X1].max(2)<50); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); u=((m|d)).astype(np.uint8); q=int(hw*.5); z=u[Y0:Y1+10,int(c)-q:int(c)+q]; u[Y0:Y1+10,int(c)-q:int(c)+q]=cv2.morphologyEx(cv2.copyMakeBorder(z,40,40,0,0,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,np.ones((31,3),np.uint8))[40:-40]
    n,l,s_,_=cv2.connectedComponentsWithStats(u); return (l==1+int(np.argmax(s_[1:,4]))).astype(np.uint8)
def zmones(i):
    r=[]
    m,_=kauke(i,a(i,MX),a(i,MT)-6,a(i,MB)+6,np.interp(i,[0,120],[30,72]),44); m=galva(i,m)
    if i>54: E=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)); o=cv2.morphologyEx(m,cv2.MORPH_OPEN,E); n,l,q,_=cv2.connectedComponentsWithStats(o); o=(l==1+int(np.argmax(q[1:,4]))).astype(np.uint8) if n>1 else o; hat=m.copy(); ys=np.nonzero(o)[0]; hat[(ys.min() if len(ys) else 0)+34:]=0; xs=np.nonzero(o[:(ys.min()+30 if len(ys) else 1)])[1]; c=xs.mean() if len(xs) else 0; hat[:,:int(max(0,c-34))]=0; hat[:,int(c+34):]=0; m=cv2.morphologyEx((m&cv2.dilate(o,np.ones((5,5),np.uint8)))|(hat&cv2.dilate(o,np.ones((9,41),np.uint8))),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    if i>54 and len(xs):  # kairysis kraštas negali būti platesnis už dešinįjį – taip dingsta troleibuso likučiai
        for y in np.unique(np.nonzero(m)[0]): R=np.nonzero(m[y])[0].max(); m[y,:int(max(0,2*c-R-3))]=0
    r.append((m,-70))
    for K in (KA,KB):
        m,_=kauke(i,a(i,K),np.interp(i,[0,120],[193,190])*S,np.interp(i,[0,120],[244,232])*S,24,46); r.append((m,95))
    return r
snow=[(rng.random((n,2))*[W+200,H+60],v,s,al) for n,v,s,al in ((170,24,2,.42),(85,48,3,.62),(26,96,5,.78))]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); g=lambda x,y,sx,sy: np.exp(-(((xx-x)/sx)**2+((yy-y)/sy)**2))[...,None]
lamp=g(415,395,95,110)+.5*g(415,600,260,70); tower=g(865,230,110,210); door=g(860,545,150,70)
def kadras(i):
    t=i/FPS; b=f.copy(); k=.05*np.sin(t*8.5)+.035*np.sin(t*21+1); b*=1+lamp*k; b*=1+tower*.03*np.sin(t*2.1)+door*.04*np.sin(t*3.3+1)
    j=int(i*.71)  # praeiviai eina lėčiau: vėlesniuose kadruose už jų buvo troleibusas
    for m,dx in zmones(j)[::-1]:
        m=np.roll(m,dx,1).astype(np.float32); ys,xs=np.nonzero(m)
        if len(ys)<60: continue
        by,cx,wd=ys.max(),xs.mean(),xs.max()-xs.min(); b*=1-.35*g(cx,min(by,H+10),wd*.75,wd*.16)
        al=cv2.GaussianBlur(m,(0,0),.8)[...,None]; src=np.roll(fr[j],dx,1).astype(np.float32); b=b*(1-al)+np.minimum(src,60)*al
    for p,v,s,al in snow:
        for n,(x,y) in enumerate(p):
            Y=int((y+v*t)%(H+60))-30; X=int((x+7*np.sin(t*1.3+n)-v*.2*t)%(W+200))-100
            if 0<=Y<H-s and 0<=X<W-s: b[Y:Y+s,X:X+s]=b[Y:Y+s,X:X+s]*(1-al)+np.float32([214,206,200])*al
    u=i/(N-1); e=.5*u+.5*u*u*(3-2*u); z=1-.10*e; w,h=W*z,H*z; ox=(W-w)*.66; oy=(H-h)*.42; M=np.float32([[1280/w,0,-ox*1280/w],[0,720/h,-oy*720/h]])
    return cv2.warpAffine(np.clip(b,0,255).astype(np.uint8),M,(1280,720),flags=cv2.INTER_LINEAR)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1: cv2.imwrite('/tmp/k2n.png',np.vstack([np.hstack([cv2.resize(kadras(i)[450:,470:830],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for i in r]) for r in np.arange(120).reshape(-1,12)])); sys.exit()
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-crf','13','-preset','medium','-pix_fmt','yuv420p',T],stdin=subprocess.PIPE)
    for i in range(N): pr.stdin.write(kadras(i).tobytes())
    pr.stdin.close(); pr.wait()
