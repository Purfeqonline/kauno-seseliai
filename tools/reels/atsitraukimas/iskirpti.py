import cv2,numpy as np
P=cv2.imread('pora.png'); R=cv2.resize(cv2.imread('kambarys.png'),(P.shape[1],P.shape[0])); h,w=P.shape[:2]
s=2; p=cv2.resize(P,(w//s,h//s),interpolation=cv2.INTER_AREA); H,Wd=p.shape[:2]; f=1376/H   # poligonai 768x1376 koordinatėmis
def pol(L): return (np.array(L)/f).astype(np.int32)
# vidus (tikrai žmonės) ir išorė (tikrai fonas)
inn=[(200,560),(215,440),(260,390),(320,375),(375,395),(400,420),(415,330),(490,320),(555,350),(568,430),(560,540),(630,560),(700,620),(735,760),(745,890),(30,890),(25,800),(60,680),(110,610),(160,560)]
out=[(0,890),(0,800),(40,650),(105,590),(120,540),(165,500),(172,440),(225,385),(300,352),(370,360),(395,370),(393,350),(430,310),(490,300),(555,322),(585,390),(592,470),(575,540),(640,550),(705,600),(745,700),(767,850),(767,890)]
mk=np.full((H,Wd),cv2.GC_BGD,np.uint8); cv2.fillPoly(mk,[pol(out)],cv2.GC_PR_FGD); cv2.fillPoly(mk,[pol(inn)],cv2.GC_FGD)
hsv=cv2.cvtColor(p,cv2.COLOR_BGR2HSV); mag=(p[...,0]>150)&(p[...,2]>150)&(p[...,1]<90); mk[mag]=cv2.GC_BGD
bg=np.zeros((1,65));fg=np.zeros((1,65)); cv2.grabCut(p,mk,None,bg,fg,6,cv2.GC_INIT_WITH_MASK); m=((mk==1)|(mk==3)).astype(np.uint8)
m[int(890/f):]=0; n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
inv=1-m; n,l,st,_=cv2.connectedComponentsWithStats(inv)   # skylės: paliekam tik rausvas
for i in range(1,n):
    a=l==i
    if st[i,4]<Wd*H*.2 and st[i,4]>0 and not mag[a].mean()>.3 and st[i,1]>0 and st[i,1]+st[i,3]<int(885/f): m[a]=1
cv2.imwrite('mask.png',m*255); v=p.copy(); v[m==0]=(0,200,0); cv2.imwrite('kirp.jpg',cv2.resize(v[int(280/f):int(1000/f)],None,fx=1.3,fy=1.3))
