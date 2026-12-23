import subprocess,numpy as np,cv2
U='/mnt/user-data/uploads/3b521304-IMG_1259.mp4'
def rd(ss,n,fps=6):
    r=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(ss),'-i',U,'-vf',f'fps={fps}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1280,720,3)
F=rd(4,360); print(len(F)); A=np.zeros((1280,720,3),np.float64)
for f in F: A+=f
A/=len(F); np.save('vid.npy',A.astype(np.float32)); mx=np.max(F[::6],axis=0)
cv2.imwrite('vid.png',np.clip(A,0,255).astype(np.uint8)); cv2.imwrite('mx.png',mx)
g=mx.max(2).astype(np.float32)
# televizoriaus kraštai: aukščiausio gradiento vieta
def ln(vals): return np.polyfit(*zip(*vals),1)
top=[(x,390+int(np.argmax(np.diff(cv2.GaussianBlur(g[390:520,x-2:x+3].mean(1).reshape(-1,1),(1,3),0)[:,0])))) for x in range(60,680,10)]
bot=[(x,770+int(np.argmin(np.diff(g[770:850,x-2:x+3].mean(1))))) for x in range(60,560,10)]
lef=[(y,5+int(np.argmax(np.diff(g[y-2:y+3,5:60].mean(0))))) for y in range(470,800,10)]
rig=[(y,660+int(np.argmin(np.diff(g[y-2:y+3,660:718].mean(0))))) for y in range(470,790,10)]
def fit(v):
    v=np.array(v,float)
    for _ in range(4): p=np.polyfit(v[:,0],v[:,1],1); e=np.abs(np.polyval(p,v[:,0])-v[:,1]); v=v[e<=max(1.0,np.median(e)*2)]
    return p,len(v)
T,B,L,R=[fit(v) for v in (top,bot,lef,rig)]; print(T,B,L,R)
def X(h,v): # y=ah*x+bh ; x=av*y+bv
    (a,b),(c,d)=h[0],v[0]; y=(a*d+b)/(1-a*c); return [c*y+d,y]
q=np.array([X(T,L),X(T,R),X(B,R),X(B,L)],np.float32); print(q); np.save('tv.npy',q)
v=mx.copy(); cv2.polylines(v,[np.round(q).astype(int)],True,(0,255,0),1); cv2.imwrite('kampai.png',cv2.resize(v[420:840],None,fx=2,fy=2))
