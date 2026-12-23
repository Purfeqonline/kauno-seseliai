# 3D modelis -> 688x384 pikselių paveikslas: kontūrai, pliki apšerkšniję medžiai, žaidimo spalvų paletė
from scena import *
KAM=((-290,-62,84),15.3,-7.0,54.5); W,H,S=688,384,5; T='/home/claude/kauno-seseliai/tools/dev/titulinis/'
def med(h,seed):   # plikas medis h pikselių aukščio (BGRA float)
    rg=np.random.default_rng(seed); q=4; Hh=int(h*q); Ww=int(h*q*1.0); im=np.zeros((Hh,Ww),np.float32); fr=np.zeros((Hh,Ww),np.float32)
    def sak(x,y,a,L,t,d):
        x1,y1=x+np.sin(a)*L,y-np.cos(a)*L; cv2.line(im,(int(x),int(y)),(int(x1),int(y1)),1,max(1,int(round(t)))); 
        if d<5: cv2.line(fr,(int(x-1),int(y-max(1,t*.4))),(int(x1-1),int(y1-max(1,t*.4))),1,max(1,int(t*.45)))
        if d==0 or L<q*.7: return
        for k in range(2 if d>1 else 3): sak(x1,y1,a+rg.uniform(.18,.62)*(1 if k%2 else -1)*rg.uniform(.7,1.2),L*rg.uniform(.66,.84),t*.68,d-1)
        if rg.random()<.5: sak(x+(x1-x)*.6,y+(y1-y)*.6,a+rg.choice([-1,1])*rg.uniform(.6,1.),L*.6,t*.5,d-1)
    sak(Ww/2,Hh-1,rg.uniform(-.06,.06),Hh*.235,max(1.5,Hh*.030),6); a=cv2.resize(im,(max(2,int(round(h))),max(2,int(round(h)))),interpolation=cv2.INTER_AREA); f=cv2.resize(fr,a.shape[::-1],interpolation=cv2.INTER_AREA); return np.clip(a*1.5,0,1),np.clip(f*1.6,0,1)
def pikseliuok(fn=T+'r_gidas.png',cam=None,funik=True,sav='savas.png'):
    cam=cam or kamera(*KAM,W*S,H*S); g,lm,zz=statyk(cam,funik=funik); im,z=render(g,cam,W*S,H*S,fog=3000,lm=lm); o=pikselis(im,z); 
    zb=np.where(z>1e8,9000,z); o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA); zs=zb.reshape(H,S,W,S).min((1,3)); 
    # kontūrai ten, kur daiktas stovi prieš gerokai tolesnį
    e=np.zeros((H,W),np.float32)
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): n=np.roll(zs,(dy,dx),(0,1)); e=np.maximum(e,((zs-n)/n>.022).astype(np.float32)*(n<2600))
    o*=(1-.50*e)[...,None]
    # naktis: tamsiau, mažiau mėlynos, šilti langai lieka
    lum=o.mean(2,keepdims=True); warm=np.clip((o[...,:1]-o[...,2:])*3.2,0,1); c=o*.62+lum*np.float32([.33,.36,.41]); c=c**1.32*.92; o=c*(1-warm)+np.clip(o*np.float32([1.02,.86,.62]),0,1)*warm*.96+0*c
    # debesys ir sniego pusnys priekyje
    def tr(ww,hh,ks,sd): rr=np.random.default_rng(sd); a=sum(cv2.resize(rr.random((max(2,int(hh/k*2.2)),max(2,ww//k))).astype(np.float32),(ww,hh),interpolation=cv2.INTER_CUBIC)*k for k in ks); return (a-a.min())/(a.max()-a.min())
    sky=(zs>8000)[...,None]; cl=np.clip((tr(W,H,(180,90,45,22),4)-.50)/.32,0,1); cl=np.round(cl*4)/4; o=np.where(sky,np.float32([.040,.055,.080])*(1-np.linspace(0,1,H)[:,None,None]*2.2)+np.float32([.105,.140,.190])*np.linspace(0,1,H)[:,None,None]*2.2+cl[...,None]*np.float32([.034,.043,.055]),o)
    fr_=np.clip((230-zs)/170,0,1); pu=tr(W,H,(60,30,14),9); o=np.where((zs<250)[...,None]&(o.max(2,keepdims=True)-o.min(2,keepdims=True)<.2)&(o.mean(2,keepdims=True)>.12),o*(1-.26*fr_[...,None]*np.round(np.clip((pu-.42)/.25,0,1)*3)[...,None]/3-.16*fr_[...,None]),o)
    # medžiai
    P=np.array(cam[:3]); R_,U_,F_=np.array(cam[3:6]),np.array(cam[6:9]),np.array(cam[9:12]); f=cam[12]/S; L=[]
    for i,(x,y,zz0,h) in enumerate(g.medziai):
        d=np.array([x,y,zz0])-P; dz=d@F_
        if dz<20: continue
        L.append((dz,W/2+f*(d@R_)/dz,H/2-f*(d@U_)/dz,f*h/dz,i))
    for dz,sx,sy,h,i in sorted(L,reverse=True):
        if h<2.5 or h>150: continue
        a,fr=med(h*1.08,i%60 if h<26 else i); hh,ww=a.shape; X,Y=int(round(sx-ww/2)),int(round(sy-hh))+1; x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+ww),min(H,Y+hh)
        if x1<=x0 or y1<=y0: continue
        A=a[y0-Y:y1-Y,x0-X:x1-X]*(zs[y0:y1,x0:x1]>dz*.985); B_=fr[y0-Y:y1-Y,x0-X:x1-X]; k=min(.55,dz/2600); dark=np.float32([.055,.065,.085])*(1-k)+np.float32([.16,.20,.27])*k; ice=np.float32([.40,.46,.55])*(1-k*.5)
        col=dark*(1-B_[...,None]*.80)+ice*B_[...,None]*.80; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-A[...,None])+col*A[...,None]
    o=np.clip(o,0,1)**.86; b=(o*255).astype(np.uint8)[...,::-1]
    # paletė iš dabartinio žaidimo paveikslo + mūsų pastatų spalvos
    st=cv2.imread(T+'final.png').reshape(-1,3)[::23]; pts=np.float32(np.vstack([st,b.reshape(-1,3)[::4]])); lab=cv2.cvtColor(pts.reshape(-1,1,3).astype(np.uint8),cv2.COLOR_BGR2LAB).reshape(-1,3).astype(np.float32); cv2.setRNGSeed(3); _,_,C_=cv2.kmeans(lab,72,None,(3,30,.5),2,cv2.KMEANS_PP_CENTERS)
    L_=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(np.float32); by=np.float32([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; L_[...,0]+=np.tile(by,(H//4,W//4))*3.2; q=((L_[:,:,None]-C_[None,None])**2).sum(-1).argmin(-1); px=cv2.cvtColor(C_[q].clip(0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
    cv2.imwrite(T+sav,px); cv2.imwrite(fn,cv2.resize(px,(1376,768),interpolation=cv2.INTER_NEAREST)); return px
if __name__=='__main__': pikseliuok()
