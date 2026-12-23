import numpy as np,cv2
q=np.load('tv.npy'); H=np.load('H.npy')
# bendra drobė: 0,5x kadro koordinatės (720x1280), praplėsta iki 864x1536; mastelis 1,5 -> 1296x2304; ribos
K=1.5; OX,OY=72,150          # drobės pradžia: M(-72,-150)
T=np.array([[K,0,OX*K],[0,K,OY*K],[0,0,1.]]); CW,CH=1296,2304
def gr(A,inn,tb):            # tb – stalo pradžia (y) kadre
    x=(A/255.).astype(np.float32); h=x.shape[0]; lum=x.max(2)
    sm=cv2.bilateralFilter(x,9,.03,6); d=cv2.GaussianBlur(np.clip(1-lum/.25,0,1),(0,0),6)[...,None]; x=x*(1-d*.75)+sm*d*.75
    l=cv2.GaussianBlur(np.minimum(lum,.32)*(1-inn),(0,0),30); st=np.clip((np.arange(h)-tb)/70,0,1)[:,None].astype(np.float32); si=1-st
    g=1+(2.6*st+1.2*si)*np.clip(1-l/.34,0,1); g=1+(g-1)*np.clip(1-(lum-.45)/.35,0,1); g=cv2.GaussianBlur(g,(0,0),3)
    y=x*g[...,None]; y=y/(1+.25*y)*1.14
    y*=st[...,None]*np.array([.90,1.0,1.06],np.float32)+si[...,None]*np.array([1.10,1.0,.90],np.float32)
    L=y.mean(2,keepdims=True); y=L+(y-L)*.86                                        # ramesnės spalvos
    return np.clip(y-.012,0,1)
def tvm(q,h,w):
    m=np.zeros((h,w),np.float32); cv2.fillConvexPoly(m,np.round(q).astype(int),1.); return cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1.5)
A=np.load('vid.npy'); B=np.load('vid05.npy'); q5=cv2.perspectiveTransform(q[None],H)[0]
a=gr(A,tvm(q,1280,720),880); b=gr(B*1.25,tvm(q5,1280,720),800)
Wb=cv2.warpPerspective(b,T,(CW,CH),flags=cv2.INTER_CUBIC); Wa=cv2.warpPerspective(a,T@H,(CW,CH),flags=cv2.INTER_CUBIC)
e=np.zeros((1280,720),np.float32); e[40:-40,40:-40]=1; e=cv2.GaussianBlur(e,(0,0),16); e=np.clip((e-.5)*2,0,1); e[0]=0
m=cv2.warpPerspective(e,T@H,(CW,CH))[...,None]
mm=m[...,0]; rib=((mm>.2)&(mm<.98)&(Wb.max(2)>.02)).astype(np.float32)
f=lambda z,k=.125:cv2.GaussianBlur(cv2.resize(z,None,fx=k,fy=k),(0,0),14)
rr=(f(Wa*rib[...,None])+.0008)/(f(Wb*rib[...,None])+.0008); rr=cv2.resize(np.clip(rr,.6,4.5),(CW,CH)); Wb=Wb*rr
Lb=Wb.mean(2,keepdims=True); Wb=np.clip(Lb+(Wb-Lb)*.8,0,1); W=np.clip(Wb*(1-m)+Wa*m,0,1)
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32); rad=np.hypot((xx-640)/430,(yy-1330)/560); W*=np.clip(1.35-rad*.62,0,1)[...,None]**1.2; np.save('plateM.npy',(W*65535).astype(np.uint16)); Q=cv2.perspectiveTransform(q[None],(T@H))[0].astype(np.float32); np.save('Q.npy',Q); print(Q)
np.save('plate1.npy',(np.clip(a,0,1)*65535).astype(np.uint16))
def ekr(o,tv,QQ,gl=.30):
    h,w=o.shape[:2]; G=cv2.getPerspectiveTransform(np.float32([[0,0],[1920,0],[1920,1080],[0,1080]]),QQ); sc=np.linalg.norm(QQ[1]-QQ[0])/1920
    if sc<.7: tv=cv2.GaussianBlur(tv,(0,0),.42/sc)
    t=cv2.warpPerspective(tv,G,(w,h),flags=cv2.INTER_CUBIC); mk=cv2.warpPerspective(np.ones((1080,1920),np.float32),G,(w,h))[...,None]
    t=np.clip(t*1.1+.015,0,1); o=o*(1-mk)+t*mk; g=cv2.GaussianBlur(cv2.resize(t*mk,None,fx=.25,fy=.25),(0,0),sc*36); g=cv2.resize(g,(w,h))*gl
    return 1-(1-np.clip(o,0,1))*(1-g*(1-mk*.75))
if __name__=='__main__':
    tv=cv2.imread('tv/0150.jpg').astype(np.float32)/255; o=ekr(W.astype(np.float32),tv,Q); cv2.imwrite('M.png',(o*255).astype(np.uint8))
