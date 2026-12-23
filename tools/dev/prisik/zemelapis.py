# Bažnyčia iš zem_1.png iškerpama, sumažinama iki pastato pamato ir įstatoma į žemėlapio lapą D4 bei bendrą žemėlapį
import cv2, numpy as np, json, sys, os, shutil
os.chdir('/home/claude/kauno-seseliai/tools/dev/assets/map4'); sys.path.insert(0,'.'); sys.argv=['x']
import lmedit, fin_s2, master as MS
P='/home/claude/kauno-seseliai/tools/dev/prisik/'; IM='/home/claude/kauno-seseliai/zaidimas/img/s/'
z=cv2.imread(P+'zem_1.png'); c=cv2.resize(cv2.imread('lm/crop_prisikelimo.png'),(1024,1024),interpolation=cv2.INTER_CUBIC)
d=np.abs(cv2.GaussianBlur(z,(0,0),2).astype(int)-cv2.GaussianBlur(c,(0,0),2)).sum(2); m=(d>34).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
n,l,s,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(s[1:,4]); print(s[k])
g=np.full(z.shape[:2],cv2.GC_BGD,np.uint8); x,y,w,h=s[k][:4]; blob=(l==k).astype(np.uint8); g[cv2.dilate(blob,np.ones((9,9),np.uint8))>0]=cv2.GC_PR_BGD; g[blob>0]=cv2.GC_PR_FGD; g[cv2.erode(blob,np.ones((17,17),np.uint8))>0]=cv2.GC_FGD
cv2.grabCut(z,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=((g==1)|(g==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(a); k=1+np.argmax(s[1:,4]); a=(l==k).astype(np.uint8)*255; x,y,w,h=s[k][:4]; print(x,y,w,h)
spr=np.dstack([z,a])[y:y+h,x:x+w]; f=spr[...,:3].astype(np.float32); f=np.clip(f*1.32+6,0,255); spr=np.dstack([f,spr[...,3]]).astype(np.uint8); cv2.imwrite(P+'zem_iskirpta.png',spr)
sys.path.insert(0,'/home/claude/kauno-seseliai/tools/dev/uzpildas')
import uzpildas as UZ
def deti(b,cx,by,W):  # cx, by – pamato centras x ir apačia; W – plotis
    q=W/spr.shape[1]; r=cv2.resize(spr,(int(round(W)),int(round(spr.shape[0]*q))),interpolation=cv2.INTER_AREA).astype(np.float32); c_=r[...,:3]; r[...,:3]=np.clip(c_+.55*(c_-cv2.GaussianBlur(c_,(0,0),1)),0,255); X,Y=int(round(cx-r.shape[1]*.5)),int(round(by-r.shape[0])); al=r[...,3:]/255
    sh=cv2.GaussianBlur(np.pad(al[...,0]*(np.arange(r.shape[0])[:,None]>r.shape[0]*.55),6),(0,0),max(1.,W/40)); R=b[Y-6:Y-6+sh.shape[0],X-6:X-6+sh.shape[1]]; R*=1-.4*sh[...,None]
    R=b[Y:Y+r.shape[0],X:X+r.shape[1]]; R[:]=R*(1-al)+r[...,:3]*al; return b
def valyk(b,P,h):  # senas namelis ant to paties pamato nuimamas – lieka sniegas
    m=np.zeros(b.shape[:2],np.uint8); hull=cv2.convexHull(np.vstack([P,P+[0,h]]).astype(np.int32)); cv2.fillPoly(m,[hull],255); m=cv2.dilate(m,np.ones((3,3),np.uint8)); x,y,w,hh=cv2.boundingRect(hull); X,Y,X1,Y1=x-40,y-30,x+w+50,y+hh+40; c=b[Y:Y1,X:X1].clip(0,255).astype(np.uint8)
    sn=((c.max(2)>125)&(c[...,0]>c[...,2])).astype(np.uint8); sn[:, :30]=0; o,_=UZ.lygink(c,m[Y:Y1,X:X1]==0,(m[Y:Y1,X:X1]>0).astype(np.uint8),None,sn,UZ.grudas(*c.shape[:2],2,1,3,1.5)); b[Y:Y1,X:X1]=o; return b
if __name__=='__main__':
    S4=cv2.imread('lm/crop_prisikelimo.png').shape[0]; feats=lmedit.L['prisikelimo'][0]; pts=[lmedit.pix(lo,la) for ff in feats for lo,la in lmedit.ring(ff)]; xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2; x0,y0=int(cx-S4/2),int(cy-S4/2-S4*.08); W=float(os.environ.get('PLOTIS','68'))/1.6; PM=np.array([[p[0],p[1]] for p in pts]); print('S4',S4,cx,cy)
    base=max(ys)+4; cx0=cx; cx=cx0+.5
    # bendras žemėlapis (map_O) – iš master
    if not os.path.exists('master_lm_senas.png'): shutil.copy('master_lm.png','master_lm_senas.png')
    A=cv2.imread('master_lm_senas.png').astype(np.float32); B=cv2.imread('master.png').astype(np.float32); y1,x1=y0+S4,x0+S4
    al=np.zeros((S4,S4),np.float32); dif=np.abs(A[y0:y1,x0:x1]-B[y0:y1,x0:x1]).sum(2)>1; al[dif]=1; al=cv2.GaussianBlur(cv2.dilate(al,np.ones((5,5),np.uint8)),(0,0),2)[...,None]
    A[y0:y1,x0:x1]=A[y0:y1,x0:x1]*(1-al)+B[y0:y1,x0:x1]*al; valyk(A,PM,5); deti(A,cx,base,W); cv2.imwrite('master_lm.png',A.clip(0,255).astype(np.uint8))
    o=cv2.imread(P+'map_O_sena.jpg'); 
    if o is None: shutil.copy(IM+'map_O.jpg',P+'map_O_sena.jpg'); o=cv2.imread(P+'map_O_sena.jpg')
    nv=cv2.resize(A.clip(0,255).astype(np.uint8),(1600,o.shape[0]),interpolation=cv2.INTER_AREA); q=1600/A.shape[1]; X0,Y0,X1,Y1=[int(v*q) for v in (x0,y0,x1,y1)]
    mk=np.zeros(o.shape[:2],np.float32); mk[Y0+3:Y1-3,X0+3:X1-3]=1; mk=cv2.GaussianBlur(mk,(0,0),2)[...,None]; r=(o*(1-mk)+nv*mk).astype(np.uint8); print('map_O skirtumas šalia',np.abs(o[Y0:Y1,X0:X1].astype(int)-nv[Y0:Y1,X0:X1]).mean()); cv2.imwrite(IM+'map_O.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,90])
    # priartintas lapas D4
    if not os.path.exists(P+'atlas_D4_senas.jpg'): shutil.copy(IM+'atlas_D4.jpg',P+'atlas_D4_senas.jpg')
    old=cv2.imread(P+'atlas_D4_senas.jpg').astype(np.float32); fin_s2.LM[:]=[t for t in fin_s2.LM if t[0]!='prisikelimo']; fin_s2.finish('D4'); cl=cv2.imread(IM+'atlas_D4.jpg').astype(np.float32); sx,sy=fin_s2.S['D4']; T=lambda X,Y:((X*2-sx)*.8,(Y*2-sy)*.8)
    bx,by=T(cx,base); rx0,ry0=[int(v) for v in T(x0,y0)]; rx1,ry1=[int(v) for v in T(x1,y1)]; out=np.ones(old.shape[:2],bool); out[max(0,ry0):ry1,max(0,rx0):rx1]=False
    for ch in range(3): p=np.polyfit(cl[out][::37,ch],old[out][::37,ch],1); cl[...,ch]=cl[...,ch]*p[0]+p[1]
    valyk(cl,np.array([T(*p) for p in PM]),9); deti(cl,bx,by,W*1.6); mk=np.zeros(old.shape[:2],np.float32); mk[max(0,ry0)+10:ry1-10,max(0,rx0)+10:rx1-10]=1; mk=cv2.GaussianBlur(mk,(0,0),6)[...,None]; r=(old*(1-mk)+cl*mk).clip(0,255).astype(np.uint8); cv2.imwrite(IM+'atlas_D4.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,88])
    cv2.imwrite('/tmp/d4.png',np.hstack([cv2.resize(old[300:560,640:1000].astype(np.uint8),None,fx=2.6,fy=2.6),cv2.resize(r[300:560,640:1000],None,fx=2.6,fy=2.6)])); oo=cv2.imread(P+'map_O_sena.jpg'); rr=cv2.imread(IM+'map_O.jpg'); yy,xx=int(cy*q),int(cx*q); cv2.imwrite('/tmp/mo.png',cv2.resize(np.hstack([t[yy-90:yy+60,xx-110:xx+110] for t in(oo,rr)]),None,fx=3.6,fy=3.6,interpolation=cv2.INTER_NEAREST))
