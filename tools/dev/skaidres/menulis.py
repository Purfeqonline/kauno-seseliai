# Karo muziejaus mėnulis perkeliamas į dešinę (kairėje jį dengia pavadinimas); bokštas neliečiamas
import cv2,numpy as np
D='/home/claude/kauno-seseliai/tools/dev/skaidres/'; a=cv2.imread(D+'karo2.png').astype(np.float32); o=a.copy(); x0,y0,x1,y1=464,54,508,118; P=a[y0:y1,x0:x1]; rng=np.random.default_rng(2)
ms=cv2.morphologyEx(((P.max(2)>112)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(ms); ms=(l==1+int(np.argmax(s[1:,4]))); print('mėnulio px',int(ms.sum()))
dl=cv2.dilate(ms.astype(np.uint8),np.ones((9,9),np.uint8))>0; bg=np.median(a[y0:y1,440:456],1)[:,None]; bg=np.repeat(bg,x1-x0,1)+rng.normal(0,1.,P.shape); m=cv2.GaussianBlur(dl.astype(np.float32),(0,0),2)[...,None]; lim=np.zeros((y1-y0,x1-x0,1),np.float32); lim[:,:510-x0]=1; o[y0:y1,x0:x1]=P*(1-m*lim)+bg*m*lim
# švytėjimas ir pats mėnulis naujoje vietoje
X,Y=1118,64; yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32); g=np.exp(-(((xx-X-18)/95)**2+((yy-Y-32)/80)**2))[...,None]; sky=(yy<200)[...,None]; o+=g*sky*np.float32([20,17,13]); t=o[Y:Y+P.shape[0],X:X+P.shape[1]]; t[ms]=P[ms]; cv2.imwrite(D+'karo3.png',o.clip(0,255).astype(np.uint8))
