import cv2,numpy as np,os,sys
os.chdir('/home/claude/kauno-seseliai/tools/dev/assets/map4'); sys.path.insert(0,'.'); sys.argv=['x']
import lmedit,fin_s2
P=np.array([lmedit.pix(lo,la) for f in lmedit.L['romuva'][0] for lo,la in lmedit.ring(f)]); print('pamatas',P.min(0),P.max(0))
c=P.mean(0); IM='/home/claude/kauno-seseliai/zaidimas/img/s/'
for t,(sx,sy) in fin_s2.S.items():
    a=cv2.imread(IM+f'atlas_{t}.jpg')
    if a is None: continue
    x,y=(c[0]*2-sx)*.8,(c[1]*2-sy)*.8
    if 0<x<a.shape[1] and 0<y<a.shape[0]: print(t,a.shape,x,y,min(x,y,a.shape[1]-x,a.shape[0]-y))
m=cv2.imread('master.png'); S=100; x0,y0=int(c[0]-S/2),int(c[1]-S*.55); q=1024/S
i=cv2.resize(m[y0:y0+S,x0:x0+S],(1024,1024),interpolation=cv2.INTER_CUBIC); cv2.imwrite('/tmp/zin0.png',i)
for f in lmedit.L['romuva'][0]: cv2.polylines(i,[((np.array([lmedit.pix(lo,la) for lo,la in lmedit.ring(f)])-[x0,y0])*q).astype(np.int32)],True,(0,0,255),6)
cv2.imwrite('/home/claude/kauno-seseliai/tools/dev/romuva/zem_in.png',i)
