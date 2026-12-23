import numpy as np,cv2
q=np.load('tv.npy'); A=np.load('vid.npy'); B=np.load('vid05.npy')
def g(x): return (np.clip((x/255),0,1)**.5*255).astype(np.uint8)
def g1(x): return cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(g(x),cv2.COLOR_BGR2GRAY))
s=cv2.SIFT_create(9000,contrastThreshold=.01); a=cv2.resize(g1(A),None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA); k1,d1=s.detectAndCompute(a,None); k2,d2=s.detectAndCompute(g1(B),None)
m=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.75*y.distance]
P=np.float32([k1[x.queryIdx].pt for x in m])/.55; Q=np.float32([k2[x.trainIdx].pt for x in m]); H,i=cv2.findHomography(P,Q,cv2.RANSAC,2.0)
print(len(m),int(i.sum())); print(H); print('TV',cv2.perspectiveTransform(q[None],H)); print('ribos y',P[i[:,0]>0].min(0),P[i[:,0]>0].max(0)); np.save('H.npy',H)
w=cv2.warpPerspective(g(A),H,(720,1280)); cv2.imwrite('reg.png',np.hstack([g(B),w,cv2.absdiff(g(B),w)])[420:1080])
