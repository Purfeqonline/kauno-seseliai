# Eskizas generatoriui: tikras miestas ir upės (3D, be kontūrų) + užbaigtas jaukiojo paveikslo priekis
import pagrindinis as PG
from pagrindinis import *
import scena as SC
from jaukus_gidas import K
_rot=ZIN['rotuse']
def _r2(g):   # iš šio taško Rotušės bokštas slepiasi už jėzuitų bokšto – patraukiama ~28 m į vakarus, kad matytųsi
    n=len(g.p); _rot(g); g.p[n:]=[tuple(v-28 if i%3==0 else v for i,v in enumerate(t)) for t in g.p[n:]]
SC.ZIN['rotuse']=_r2
def eskizas():
    W,H,S=1376,768,3; cam=kamera(*K,W*S,H*S); g,lm,zz=statyk(cam,funik=False)
    for i,c in enumerate(g.c):   # šiltesni senamiesčio namai
        if g.t[i]==1 and c[0]>c[2]*1.02: g.c[i]=(c[0]*.98,c[1]*.80,c[2]*.66,*c[3:])
    im,z=render(g,cam,W*S,H*S,fog=2600,lm=lm); zb=np.where(z>1e8,9000,z); im=np.where((z>1e8)[...,None],0,im); o=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); zs=zb.reshape(H,S,W,S).min((1,3))
    lum=o.mean(2,keepdims=True); warm=np.clip((o[...,:1]-o[...,2:])*3.2,0,1); c=o*.66+lum*np.float32([.30,.33,.37]); c=c**1.35*.80; o=c*(1-warm)+np.clip(o*np.float32([1.0,.80,.52]),0,1)*warm*.95
    P=np.array(cam[:3]); R_,U_,F_=np.array(cam[3:6]),np.array(cam[6:9]),np.array(cam[9:12]); f=cam[12]/S; L=[]
    for i,(x,y,z0,h) in enumerate(g.medziai):
        d=np.array([x,y,z0])-P; dz=d@F_
        if dz>450: L.append((dz,W/2+f*(d@R_)/dz,H/2-f*(d@U_)/dz,f*h/dz,i))
    for dz,sx,sy,h,i in sorted(L,reverse=True):
        a,fr=med(h*1.1,i%60); hh,ww=a.shape; X,Y=int(round(sx-ww/2)),int(round(sy-hh))+1; x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+ww),min(H,Y+hh)
        if x1<=x0 or y1<=y0: continue
        A_=(a[y0-Y:y1-Y,x0-X:x1-X]*(zs[y0:y1,x0:x1]>dz*.985))[...,None]*.9; B_=fr[y0-Y:y1-Y,x0-X:x1-X][...,None]*.7; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-A_)+(np.float32([.07,.085,.11])*(1-B_)+np.float32([.36,.42,.50])*B_)*A_
    u=(np.clip(o,0,1)**.90*255)[...,::-1].astype(np.float32); J=cv2.imread(T+'jaukus.png').astype(np.float32); O=cv2.imread(T+'final.png').astype(np.float32)
    # sniego tonas toks pat kaip jaukiajame paveiksle
    q=u[300:372,330:1000].reshape(-1,3); q=q[(q[:,0]>q[:,2]+8)]; sn=np.percentile(q,72,axis=0); print('sniegas',sn); tk=np.median(O[366:376,420:580].reshape(-1,3),0); u=np.clip(u*(tk/sn),0,255); hi=np.maximum(u.max(2,keepdims=True)-tk.max()*1.25,0); w_=np.clip((u[...,2:]-u[...,:1])/40,0,1); u=np.where(w_>.3,np.clip(u*np.float32([.9,1.0,1.12]),0,255),u-hi*.7)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rg=np.random.default_rng(1)
    # santaka kairėje: Neris ir Nemunas susieina (parkas suspaustas, kad tilptų į kadrą)
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([(0,258),(250,263),(420,262),(420,272),(300,280),(200,290),(120,304),(78,322),(96,342),(170,362),(300,378),(420,392),(420,440),(0,440)])],1); wt=np.median(O[415:440,300:420].reshape(-1,3),0); wm=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; wa=np.tile(wt,(H,W,1)).astype(np.float32)
    for _ in range(90): x,y,w=int(rg.integers(0,420)),int(rg.integers(262,400)),int(rg.integers(10,46)); wa[y:y+int(rg.integers(2,5)),x:x+w]=tk*.80
    u=u*(1-wm)+wa*wm
    # dangus ir tolumos iš jaukiojo paveikslo (be upės viduryje)
    F=O.copy(); hz=O[118:168].copy(); 
    for x in range(640,900): hz[:,x]=O[118:168,(x*7)%300+330]
    u[:150]=np.where((yy[:150]<150)[...,None],cv2.vconcat([O[:118],hz[:32]]),u[:150]); a=np.clip((yy-132)/36,0,1)[...,None]; base=np.vstack([O[:118],hz,O[168:]]); u=base*(1-a)+u*a
    # priekis: nuo Nemuno vidurio žemyn – užbaigtas paveikslas; tiltas – iš modelio su betoniniais bokštais
    r=np.interp(xx[0],[0,300,700,960,1376],[372,398,408,404,406])[None]; k=np.clip((yy-r)/10,0,1)
    bm=np.zeros((H,W),np.uint8); cv2.fillPoly(bm,[np.array([(948,352),(1000,352),(1070,398),(1095,420),(1140,468),(1130,488),(1090,488),(1040,462),(980,410),(962,380)])],1); bm=cv2.GaussianBlur(bm.astype(np.float32),(0,0),1.5); k=k*(1-bm); u=u*(1-k[...,None])+O*k[...,None]
    u=cv2.GaussianBlur(u,(0,0),.7)*(1-k[...,None])+u*k[...,None]; cv2.imwrite(T+'r_eskizas.png',np.clip(u,0,255).astype(np.uint8)); cv2.imwrite(T+'k_priekis.png',(k*255).astype(np.uint8))
if __name__=='__main__': eskizas()
