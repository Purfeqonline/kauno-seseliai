# „Romuva“ iš zem_1.png iškerpama ir pastatoma ant tikro pamato: lapai D4, D5 ir bendras žemėlapis. Leisti po prisik/zemelapis.py
import cv2, numpy as np, sys, os, shutil
os.chdir('/home/claude/kauno-seseliai/tools/dev/assets/map4'); sys.path.insert(0,'.'); sys.argv=['x']
import lmedit, fin_s2
P='/home/claude/kauno-seseliai/tools/dev/romuva/'; IM='/home/claude/kauno-seseliai/zaidimas/img/s/'
z=cv2.imread(P+'zem_1.png'); g=np.full(z.shape[:2],cv2.GC_BGD,np.uint8); K=1024/900
poly=(np.array([[278,190],[470,170],[645,190],[660,425],[655,600],[675,620],[675,725],[620,738],[545,738],[500,708],[258,702],[262,390]]) if 0 else np.array([[262,385],[272,185],[455,165],[628,185],[652,425],[652,610],[680,622],[676,715],[640,745],[540,745],[500,715],[255,708]]))*K
cv2.fillPoly(g,[poly.astype(np.int32)],cv2.GC_PR_BGD); inn=np.array([[272,398],[284,205],[453,183],[612,205],[632,430],[640,600],[660,628],[655,700],[600,722],[540,715],[505,695],[270,692]])*K; cv2.fillPoly(g,[inn.astype(np.int32)],cv2.GC_FGD)
cv2.grabCut(z,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=((g==1)|(g==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); x,y,w,h=cv2.boundingRect(a); f=z.astype(np.float32); lit=np.clip((f[...,2]-f[...,0]-38)/40,0,1)[...,None]; roof=((f[...,0]>f[...,2])&(f.mean(2)>120)).astype(np.float32)[...,None]; f=f*lit*1.08+(1-lit)*(roof*f*np.float32([.86,.83,.80])+(1-roof)*f*np.float32([.80,.70,.68])); f=np.clip(f,0,255).astype(np.uint8); spr=np.dstack([f,a*255])[y:y+h,x:x+w]; cv2.imwrite(P+'zem_iskirpta.png',spr); print('sprite',w,h)
def deti(b,cx,by,W):
    q=W/spr.shape[1]; r=cv2.resize(spr,(int(round(W)),int(round(spr.shape[0]*q))),interpolation=cv2.INTER_AREA).astype(np.float32); c=r[...,:3]; r[...,:3]=np.clip(c+.7*(c-cv2.GaussianBlur(c,(0,0),1)),0,255); X,Y=int(round(cx-r.shape[1]/2)),int(round(by-r.shape[0])); al=r[...,3:]/255; sh=cv2.dilate(np.pad(al[...,0],2),np.ones((3,3),np.uint8)); Q=b[Y-2:Y-2+sh.shape[0],X-2:X-2+sh.shape[1]]; Q*=1-.62*sh[...,None]  # tamsus kontūras kaip kitų namų
    gl=np.zeros(b.shape[:2],np.float32); cv2.circle(gl,(int(X+W*.8),int(by)),int(W*.32),1,-1); gl=cv2.GaussianBlur(gl,(0,0),W*.16)[...,None]; b+=gl*np.float32([18,62,84])*.75
    R=b[Y:Y+r.shape[0],X:X+r.shape[1]]; R[:]=R*(1-al)+r[...,:3]*al
def finish(t): fin_s2.finish(t); return cv2.imread(IM+f'atlas_{t}.jpg').astype(np.float32)
pm=np.array([lmedit.pix(lo,la) for ff in lmedit.L['romuva'][0] for lo,la in lmedit.ring(ff)]); cx=(pm[:,0].min()+pm[:,0].max())/2; by=pm[:,1].max(); W=float(os.environ.get('PLOTIS','36'))/1.6
LM=list(fin_s2.LM); vis=[]
for t in ('D4','D5'):
    bk=P+f'atlas_{t}_pries.jpg'
    if not os.path.exists(bk): shutil.copy(IM+f'atlas_{t}.jpg',bk)
    old=cv2.imread(bk).astype(np.float32); fin_s2.LM[:]=LM; full=finish(t); fin_s2.LM[:]=[q for q in LM if q[0]!='romuva']; cl=finish(t); d=np.abs(full-cl).sum(2); sx,sy=fin_s2.S[t]; T=lambda X,Y:((X*2-sx)*.8,(Y*2-sy)*.8); X,Y=T(cx,by)
    m=(cv2.GaussianBlur(d,(0,0),2)>5).astype(np.uint8); far=np.ones_like(m); far[int(max(0,Y-190)):int(Y+120),int(X-150):int(X+150)]=0; m[far>0]=0; m=cv2.dilate(m,np.ones((9,9),np.uint8)); yy,xx=np.nonzero(m); print(t,'keičiama',xx.min(),xx.max(),yy.min(),yy.max(),'pamatas',X,Y)
    nb=(cv2.dilate(m,np.ones((61,61),np.uint8))>0)&(m==0)
    for ch in range(3): p=np.polyfit(cl[nb][:,ch],old[nb][:,ch],1); cl[...,ch]=cl[...,ch]*p[0]+p[1]
    mk=cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None]; r=old*(1-mk)+cl*mk; sv=r.copy(); deti(r,X,Y+2,W*1.6); r=r.clip(0,255).astype(np.uint8); cv2.imwrite(IM+f'atlas_{t}.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,90])
    y0=int(np.clip(Y-150,0,780)); vis.append(np.hstack([q[y0:y0+260,int(X)-160:int(X)+160].clip(0,255).astype(np.uint8) for q in (old,sv,r)]))
# bendras žemėlapis
S4=360; c0=pm.mean(0); x0,y0=int(c0[0]-S4/2),int(c0[1]-S4*.58); A=cv2.imread('master_lm.png').astype(np.float32) if not os.path.exists(P+'master_lm_pries.png') else cv2.imread(P+'master_lm_pries.png').astype(np.float32)
if not os.path.exists(P+'master_lm_pries.png'): shutil.copy('master_lm.png',P+'master_lm_pries.png')
B=cv2.imread('master.png').astype(np.float32); bx=slice(int(by-115),int(by+45)),slice(int(cx-75),int(cx+75)); d=(np.abs(A[bx]-B[bx]).sum(2)>1).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(d); 
al=np.zeros(d.shape,np.float32)
for k in range(1,n):
    X0,Y0,w_,h_=s[k][:4]
    if l.shape[1]*.25<X0+w_/2<l.shape[1]*.75: al[l==k]=1
al=cv2.GaussianBlur(cv2.dilate(al,np.ones((5,5),np.uint8)),(0,0),1.5)[...,None]; A[bx]=A[bx]*(1-al)+B[bx]*al; deti(A,cx,by+1.2,W); cv2.imwrite('master_lm.png',A.clip(0,255).astype(np.uint8))
bk=P+'map_O_pries.jpg'
if not os.path.exists(bk): shutil.copy(IM+'map_O.jpg',bk)
o=cv2.imread(bk); q=1600/A.shape[1]; nv=cv2.resize(A.clip(0,255).astype(np.uint8),(1600,o.shape[0]),interpolation=cv2.INTER_AREA); n0=cv2.resize(cv2.imread(P+'master_lm_pries.png'),(1600,o.shape[0]),interpolation=cv2.INTER_AREA); r=np.clip(o.astype(np.float32)+nv.astype(np.float32)-n0,0,255).astype(np.uint8); cv2.imwrite(IM+'map_O.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,90])  # keičiasi tik pastato vieta
yy,xx=int(by*q),int(cx*q); mo=np.hstack([t[yy-60:yy+60,xx-74:xx+74] for t in(o,r)]); cv2.imwrite('/tmp/rz.png',np.vstack([cv2.resize(v,None,fx=1.9,fy=1.9,interpolation=cv2.INTER_CUBIC) for v in vis]+[cv2.resize(mo,(1824,740),interpolation=cv2.INTER_CUBIC)]))
