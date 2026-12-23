# Ant dabartinio paveikslo (f1.png) uždedamos tikros gatvės ir pėsčiųjų-dviračių takas palei Nemuną (matomos tik ten, kur neuždengia namai)
from pagrindinis import *
from jaukus_gidas import K
def gidas():
    W,H,S=1376,768,3; cam=kamera(*K,W*S,H*S); g,lm,zz=statyk(cam,funik=False); n0=len(g.t)
    def juosta(r,w,ty,h=.35):
        for a,b in zip(r[:-1],r[1:]):
            L=np.hypot(*(b-a)); 
            if L<.5: continue
            for i in range(int(np.ceil(L/14))):
                p,q=a+(b-a)*i*14/L,a+(b-a)*min(1,(i+1)*14/L); d=(b-a)/L; n=np.array([-d[1],d[0]])*w/2
                if min(zz(*p),zz(*q))<-6.5: continue
                g.quad((*(p-n),zz(*(p-n))+h),(*(q-n),zz(*(q-n))+h),(*(q+n),zz(*(q+n))+h),(*(p+n),zz(*(p+n))+h),ty,6)
    pl={'primary':11,'secondary':11,'trunk':13,'tertiary':9,'residential':8,'living_street':7,'pedestrian':8,'unclassified':8,'service':4}
    for f in A:
        hw=f['properties'].get('highway')
        if hw in pl and f['geometry']['type']=='LineString':
            r=np.array([xy(*p[:2]) for p in f['geometry']['coordinates']]); c=r.mean(0)
            if -1500<c[0]<1700 and 330<c[1]<2600: juosta(r,pl[hw],(1.,0,0))
    # takas palei vandenį: eina po tiltu
    kr=[]
    for x in np.arange(-880,1250,16.):
        ys=[y for y in np.arange(300,470,1.) if zz(x,y)>-6.6]; 
        if ys: kr.append((x,ys[0]+11))
    kr=np.array(kr); kr[:,1]=cv2.GaussianBlur(kr[:,1].astype(np.float32).reshape(-1,1),(1,0),0) if 0 else np.convolve(np.pad(kr[:,1],4,'edge'),np.ones(9)/9,'valid'); juosta(kr,6.5,(0,1.,0),1.0); juosta(kr+[0,-5.5],1.6,(0,0,1.),1.2)
    im,z=render(g,cam,W*S,H*S,fog=0); R=lambda k:cv2.resize(((im[...,k]>.9)&(im[...,(k+1)%3]<.1)&(im[...,(k+2)%3]<.1)).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    o=cv2.imread(T+'f1.png').astype(np.float32); gt,tk,kt=R(0),R(1),R(2); yy=np.arange(H)[:,None]; gt=gt*(yy>168)*(yy<398)
    for m,c,k in ((gt,(112,94,80),.85),(tk,(150,132,118),.95),(kt,(58,46,40),.9)): m=np.clip(m*1.3,0,1)[...,None]*k; o=o*(1-m)+np.float32(c)*m
    cv2.imwrite(T+'p_gidas.png',o.clip(0,255).astype(np.uint8)); cv2.imwrite('/tmp/an/mask.png',np.dstack([gt,tk,kt])*255)
gidas()
