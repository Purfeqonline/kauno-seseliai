import cv2,numpy as np
P=cv2.imread('pora.png'); m=cv2.imread('mask.png',0); m=cv2.resize(m,(1536,2752),interpolation=cv2.INTER_NEAREST); m=(cv2.GaussianBlur(m,(0,0),2)>127).astype(np.uint8)
X=560; W=1536+2*X; H=2752
bod=np.zeros((H,W,4),np.uint8); bod[:,X:X+1536,:3]=P; bod[:,X:X+1536,3]=m*255
# žmonių apačia pratęsiama žemyn, kad po sofa neliktų tarpo
k=np.ones((5,5),np.uint8); ol=cv2.dilate(m,k)-m; ob=np.zeros((H,W),np.uint8); ob[:,X:X+1536]=ol; ob[1770:]=0; bod[ob>0]=(22,16,18,255)
# sofa: viršaus linija + tolygus pratęsimas į šonus
sof=np.zeros((H,W,4),np.uint8); g=P[:,:]; top=np.full(1536,1812)
lum=P.max(2).astype(int)
for x in range(1536):
    c=P[1780:1960,x].astype(int); d=(c.max(1)<48); i=np.where(d)[0]; top[x]=1780+(i[0] if len(i) else 32)
top=np.array([np.median(top[max(0,x-12):x+13]) for x in range(1536)]).astype(int); print(top[::96])
for x in range(1536): sof[top[x]-(0):,X+x,:3]=P[top[x]:,x]; sof[top[x]:,X+x,3]=255
sof[:,:X+2]=sof[:,X+40:X+41]; b=X+1532; sof[:,b:]=sof[:,X+1100:X+1101]; tb=np.where(sof[:,X+1500,3]>0)[0][0]; sof[tb:2545,b:b+5,:3]=(24,18,16)
np.save('fg_bod.npy',bod); np.save('fg_sof.npy',sof)
v=np.full((H,W,3),(120,60,60),np.uint8)
for L in (bod,sof): a=L[...,3:]/255.; v=(v*(1-a)+L[...,:3]*a).astype(np.uint8)
cv2.imwrite('fg.jpg',cv2.resize(v[560:],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
