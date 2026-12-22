# k4_ramus.mp4: sustojusios snaigės nuimamos, vietoj jų – krentančios (toli – už rankos, arti – prieš ją). → k4_sninga.mp4
import cv2, numpy as np, subprocess, os
W=os.path.dirname(os.path.abspath(__file__))+'/'; c=cv2.VideoCapture(W+'k4_ramus.mp4'); F=[]
while True:
    ok,x=c.read()
    if not ok: break
    F.append(x)
H,B=F[0].shape[:2]; rng=np.random.default_rng(11); FPS=24.
K=np.zeros((H,B),np.uint8); cv2.fillPoly(K,[np.array([(284,240),(385,205),(405,285),(480,285),(500,205),(560,215),(700,320),(760,365),(1080,300),(1110,60),(1150,0),(1280,0),(1280,720),(1080,720),(700,690),(560,650),(400,560),(340,440),(290,415)])],255); K=cv2.GaussianBlur(K.astype(np.float32)/255,(0,0),2)
def valyk(f):
    mn=f.min(2); o=cv2.morphologyEx(mn,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); sp=f.max(2).astype(int)-f.min(2); m=((mn.astype(int)-o>16)&(sp<62)).astype(np.uint8)
    m[300:560,410:560]=0  # kaminas ir ratukas – ne snaigės
    m[225:560,284:500]=0; m=cv2.dilate(m,np.ones((5,5),np.uint8)); b=cv2.medianBlur(f,17); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None]; return (f*(1-a)+b*a)
# sluoksniai: (kiek, dydis px, greitis px/s, siūbavimas, ryškumas, prieš ranką)
L=[(150,3,(46,70),7,.40,0),(85,4,(78,112),11,.62,0),(26,5,(130,175),16,.75,1),(9,8,(215,265),24,.6,1)]
S=[]
for n,d,(v0,v1),sw,al,fr in L:
    S.append(dict(x=rng.uniform(-60,B+120,n),y=rng.uniform(0,H,n),v=rng.uniform(v0,v1,n),w=rng.uniform(.5,1.1,n),p=rng.uniform(0,6.28,n),a=al*rng.uniform(.6,1,n),d=d,sw=sw,fr=fr))
def snig(t,liep):
    A=np.zeros((2,H,B),np.float32)
    for q in S:
        y=(q['y']+q['v']*t)%(H+20)-10; x=q['x']-q['v']*.22*t+q['sw']*np.sin(q['p']+q['w']*6.28*t*.5); x=(x+80)%(B+160)-80; d=q['d']
        for X,Y,a in zip(x,y,q['a']):
            X=int(round(X/2)*2); Y=int(round(Y/2)*2)
            if X<0 or Y<0 or X>=B-d or Y>=H-d: continue
            A[q['fr'],Y:Y+d,X:X+d]=np.maximum(A[q['fr'],Y:Y+d,X:X+d],a)
    return A
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{B}x{H}','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',W+'k4_sninga.mp4'],stdin=subprocess.PIPE)
Q=np.zeros((H,B),np.uint8); cv2.fillPoly(Q,[np.array([(262,225),(424,225),(424,284),(366,281),(284,310),(262,330)])],255); Q=cv2.GaussianBlur(Q.astype(np.float32)/255,(0,0),3)[...,None]
yy,xx=np.mgrid[0:H,0:B]; G=np.exp(-(((xx-455)/210.)**2+((yy-250)/190.)**2)).astype(np.float32)[...,None]; LG=np.exp(-(((xx-840)/230.)**2+((yy-60)/210.)**2)).astype(np.float32)[...,None]; out=[]
for i,f in enumerate(F):
    g=valyk(f)
    if i>=33: g=g*(1-Q)+cv2.GaussianBlur(cv2.medianBlur(np.clip(g,0,255).astype(np.uint8),41),(0,0),5)*Q
    A=snig(i/FPS,i>=28); a=np.maximum(A[0]*(1-K),A[1])[...,None]; col=np.float32([205,205,200])*(1-.45*LG)+np.float32([110,170,235])*.45*LG
    if i>=28: col=col*(1-.6*G)+np.float32([120,185,250])*.6*G
    o=np.clip(g*(1-a)+col*a,0,255).round().astype(np.uint8); out.append(o); p.stdin.write(o.tobytes())
p.stdin.close(); assert p.wait()==0
cv2.imwrite('/tmp/sn.png',np.vstack([np.hstack([out[5],out[20]]),np.hstack([out[31],out[80]])])[::2,::2]); cv2.imwrite('/tmp/sn2.png',np.hstack([np.clip(valyk(F[80]),0,255).astype(np.uint8),out[81]]))
