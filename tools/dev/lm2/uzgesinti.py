# atlydžio naktis: užgesina generatoriaus „uždegtus“ langus tuščiame „Respublikos“ pastate
import cv2, numpy as np, os
D=os.path.dirname(os.path.abspath(__file__))+'/'; f=D+'respublika__naktis_slapia.png'
w=cv2.imread(f); h,W=w.shape[:2]; g=cv2.cvtColor(w,cv2.COLOR_BGR2GRAY).astype(int); y,x=np.mgrid[0:h,0:W]; X=x*1376/W; Y=y*768/h
sat=w.max(2).astype(int)-w.min(2)
bl=cv2.medianBlur(w,31); gb=cv2.cvtColor(bl,cv2.COLOR_BGR2GRAY).astype(int)
reg=(X>395)&(X<985)&(Y>120)&(Y<620)&(np.hypot(X-843,Y-495)>62)
m=(reg&(g>gb+38)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8); out=w.copy(); c=0
for i in range(1,n):
    a,b,ww,hh,ar=s[i]
    if ar>=6 and ww>=3 and hh>=3 and hh<ww*4: cv2.rectangle(out,(a-1,b-1),(a+ww,b+hh),(38,30,24),-1); c+=1
print(c); cv2.imwrite(f,out)
k=W/1376
for cx,cy,a,b in [(670,306,20,17),(667,461,18,17),(827,461,22,17),(440,157,9,20),(457,188,8,20),(438,376,9,24),(468,406,9,20),(919,188,9,20),(919,406,9,20)]:
    cv2.rectangle(out,(round((cx-a/2)*k),round((cy-b/2)*k)),(round((cx+a/2)*k),round((cy+b/2)*k)),(38,30,24),-1)
cv2.imwrite(f,out)
