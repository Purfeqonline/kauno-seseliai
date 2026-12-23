# k8.mp4: lėtas kilimas į bokštą – snygis trimis gyliais, slenkantys debesys, varnos, mirgantis žibintas. Be generavimo.
import cv2, numpy as np, subprocess
P='/home/claude/kauno-seseliai/tools/dev/prisik/'; T='/home/claude/kauno-seseliai/tools/dev/trailer/k8.mp4'
im=cv2.imread(P+'k8_1.png').astype(np.uint8); H,W=im.shape[:2]; N,FPS=121,24; CW,CH=1152,648; OX=112; rng=np.random.default_rng(8)
f=im.astype(np.float32); lum=f.mean(2)
# dangus: tamsiai melsvi taškai virš stogų (be medžių šakų ir pastato)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); sky=((f[...,0]>=f[...,2]-1)&(lum>24)&(lum<74)).astype(np.uint8); sky[540:]=0; q=np.zeros_like(sky); cv2.fillPoly(q,[np.array([[0,0],[1376,0],[1376,480],[960,520],[960,60],[820,60],[832,330],[560,350],[380,400],[330,470],[0,480]])],1); sky=cv2.GaussianBlur(cv2.morphologyEx(sky&q,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.0)
# debesys: minkštas triukšmas pikselių tinklelyje (4 px)
def tr(w,h,s,seed): r=np.random.default_rng(seed); a=sum(cv2.resize(r.random((max(2,h//k),max(2,w//k))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*k for k in s); return (a-a.min())/(a.max()-a.min())
cl=tr(700,192,(64,32,16,8),5); cl=np.clip((cl-.52)/.3,0,1); cl=np.round(cl*5)/5
sn=[(rng.random((n,2))*[W+200,H+60],v,s,a) for n,v,s,a in ((150,26,2,.42),(80,52,3,.62),(26,105,5,.8))]
KR=[["..#....#..",".###..###.","....##....","....##...."],["..........","..........","####..####","...####...","....##...."],["....##....","...####...",".##.##.##.","##......##"]]
kr=[(560,395,1.0,150,-46,0),(735,335,1.7,120,-62,2),(790,322,2.3,-135,-40,1)]
pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-crf','13','-preset','medium','-pix_fmt','yuv420p',T],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W]; lamp=np.exp(-(((xx-1100)/90.)**2+((yy-530)/110.)**2))[...,None].astype(np.float32); lamp2=np.exp(-(((xx-1020)/45.)**2+((yy-520)/50.)**2))[...,None].astype(np.float32)
for i in range(N):
    t=i/FPS; a=f.copy(); sh=int(t*5); c=np.repeat(np.repeat(cl[:,20+sh:20+sh+W//4],4,0),4,1)[:H,:W]; a+=(c*sky)[...,None]*np.float32([25,21,19])
    k=1+.05*np.sin(t*9)+.04*np.sin(t*23+1); k*=.55 if 1.62<t<1.70 or 1.79<t<1.83 else 1; a*=1+lamp*(k-1)*.8; a*=1+lamp2*.05*np.sin(t*7+2)
    for x,y,t0,vx,vy,ph in kr:
        if t<t0: continue
        d=t-t0; X,Y=x+vx*d,y+vy*d-18*np.sin(d*2.2); s=KR[(int(t*9)+ph)%3]
        for r,row in enumerate(s):
            for j,ch in enumerate(row):
                if ch=='#': X0,Y0=int(X/3)*3+j*3,int(Y/3)*3+r*3; a[max(0,Y0):Y0+3,max(0,X0):X0+3]=(14,11,11)
    for p,v,s,al in sn:
        for n,(x,y) in enumerate(p):
            Y=int((y+v*t)%(H+60))-30; X=int((x+7*np.sin(t*1.3+n)-v*.22*t)%(W+200))-100
            if 0<=Y<H-s and 0<=X<W-s: a[Y:Y+s,X:X+s]=a[Y:Y+s,X:X+s]*(1-al)+np.float32([214,206,200])*al
    u=t/((N-1)/FPS); e=u*u*(3-2*u); e=.35*u+.65*e; oy=(H-CH)*(1-e); z=1-.035*e; w,h=CW*z,CH*z; ox=OX+(CW-w)*.62; oy=max(0,min(H-h,oy)); M=np.float32([[1280/w,0,-ox*1280/w],[0,720/h,-oy*720/h]])
    pr.stdin.write(cv2.warpAffine(np.clip(a,0,255).astype(np.uint8),M,(1280,720),flags=cv2.INTER_LINEAR).tobytes())
pr.stdin.close(); pr.wait()
