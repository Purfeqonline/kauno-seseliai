# Žemėlapio pastatai iš tikslių 3D modelių: ta pati projekcija kaip žemėlapio (planas iš viršaus, aukštis kyla į viršų), tikras mastelis ir vieta.
# Rezultatas: orientyrai/sp_<vardas>.png ir vietos (cx, by, W) lapams C4 / C5
import sys; sys.argv=['x']; sys.path.insert(0,'/home/claude/kauno-seseliai/tools/dev/assets/map4')
from modelis import *
OR='/home/claude/kauno-seseliai/tools/dev/orientyrai/'; PX,PY=.8886,.8829; KZ=.92; S=10
_xy=lambda x,y,t:(681.3+x*PX,(693.0 if t=='C5' else 1578.6)-y*PY)
def sparnai(g):   # jėzuitų gimnazijos sparnas šalia bažnyčios (OSM pamatas)
    B=json.load(open(M+'buildings.geojson'))['features']; n=0
    for f in B:
        if f['geometry']['type']!='Polygon' or 'Ksavero' in (f['properties'].get('name') or ''): continue
        r=np.array([xy(*p[:2]) for p in f['geometry']['coordinates'][0]])[:-1]; c=r.mean(0)
        if -115<c[0]<-86 and 512<c[1]<560:
            p=Polygon(r).buffer(0); q=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; e1,e2=q[1]-q[0],q[2]-q[1]; l1,l2=np.hypot(*e1),np.hypot(*e2)
            if l1<l2: e1,l1,l2=e2,l2,l1
            g.dvis(tuple(q.mean(0)+[1.6,-.7]),e1,l1*.93,l2*.78,0,7.2,10.8,WH,mix(SNOW,TILE,.2),1,40+n); n+=1; print('  sparnas',np.round(c),round(l1),round(l2))
import modelis as MO
MO.bk=lambda k: mix(SNOW,(.60,.62,.70),min(1,k*1.2)); R0=mix(SNOW,(.46,.17,.13),.62); MO.TILE=(.52,.50,.56)
def didink(g,k):   # Rotušė ir bokštai truputį stambesni, kad žemėlapyje būtų įskaitomi
    q={'rotuse':1.09,'jezuitai':1.06}.get(k,1.)
    if q!=1: P=np.array(g.p).reshape(-1,3); c=np.array([(P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,1].max())/2,0]); g.p=[tuple(v) for v in ((P-c)*q+c).reshape(-1,9)]
def sprite(k):
    MO.RUDYS=(R0,(.45,.29,.27),.40) if k=='pilis' else None
    g=G(); ZIN[k](g)
    if k!='jezuitai': didink(g,k)
    if k=='jezuitai': sparnai(g)
    P=np.array(g.p).reshape(-1,3); X=P[:,0]*PX; Yv=P[:,1]*PY+P[:,2]*KZ*PX; x0,x1,y0,y1=X.min()-3,X.max()+3,Yv.min()-3,Yv.max()+3; Wd,Hd=int(np.ceil((x1-x0)*S)),int(np.ceil((y1-y0)*S)); 
    # rt, up, fw įstrižai projekcijai; f=S
    fw=np.array([0,KZ*PX/PY*1.0,-1.]); up=np.array([0,PY,KZ*PX]); fw=np.cross(up,[PX,0,0]); fw/=np.hypot(*fw[1:]); fw=-fw if fw[2]>0 else fw
    c=np.array([(x0+x1)/2/PX,0,0]); cy0=(y0+y1)/2; cam=[c[0],cy0/PY,0,PX,0,0,*up,*fw,S,1,Wd,Hd,Wd/2,Hd/2]; im,z=render(g,cam,Wd,Hd); a=(z<1e8)
    # tiksli stogų kaukė: į viršų žiūrintys paviršiai
    g2=G(); g2.p=g.p; g2.uv=g.uv; g2.s=g.s; g2.t=[6]*len(g.t); Q=np.array(g.p).reshape(-1,3,3); nn=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); nz=np.abs(nn[:,2])/np.maximum(np.linalg.norm(nn,axis=1),1e-9); g2.c=[((1.,)*3 if v>.28 and c[2]>c[0]*.98 else (0.,)*3)+(0,)*5 for v,c in zip(nz,g.c)]; stg=render(g2,cam,Wd,Hd)[0][...,0]>.5
    im=im+np.float32([.030,.036,.045])*a[...,None]; im=np.where((im.max(2,keepdims=True)<.24)&a[...,None],im*1.45,im)
    # kontūrai tarp skirtingo gylio paviršių
    zz=np.where(a,z,1e4); e=np.zeros(a.shape,np.float32)
    for dx,dy in((S,0),(-S,0),(0,S),(0,-S)): n=np.roll(zz,(dy,dx),(0,1)); e=np.maximum(e,((n-zz)>4.5)&(n<1e4))
    rr=np.random.default_rng(len(k)); gd=cv2.resize(rr.normal(0,1,(Hd//5+1,Wd//5+1)).astype(np.float32),(Wd,Hd),interpolation=cv2.INTER_NEAREST); sn_=stg&a; vm=np.median(im[sn_],0); tk=np.float32([112,130,154])/255; tk=tk**(1/.92)
    im=np.where(sn_[...,None],im*(tk/vm)*.62+im*.38*(tk.mean()/vm.mean()),im); yy=np.arange(Hd)[:,None]; im=im*(1+gd*np.where(sn_,.030,.075))[...,None]
    dn=np.roll(sn_,int(S*.8),0)&~sn_&a&(gd>-.2); im=np.where(dn[...,None],im*.4+tk*.6,im)   # nelygus sniego kraštas ant sienų
    im*=(1-.45*e)[...,None]; ys,xs=np.nonzero(a); X0,X1,Y0,Y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; o=np.dstack([np.clip(im,0,1)**.92*255*np.float32([1,1,1]),a*255.]); o=o[Y0:Y1,X0:X1]
    o[...,:3]*=np.float32([.80,.815,.80])   # apšviestas sniegas = kitų žemėlapio pastatų sniegas
    w_=a&~stg&(im.max(2)>.30)&(im[...,2]>im[...,0]); o[...,:3]=np.where(w_[Y0:Y1,X0:X1,None],o[...,:3]*np.float32([1.07,1.02,.93]),o[...,:3])   # tinkas šiltesnis už sniegą
    lit=(im[Y0:Y1,X0:X1,0]-im[Y0:Y1,X0:X1,2])>.45; o[...,:3]=np.where(lit[...,None],np.float32([228,178,100]),o[...,:3])
    out=np.clip(o,0,255).astype(np.uint8)[...,[2,1,0,3]]; q=.5; out=cv2.resize(out,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); cv2.imwrite(OR+f'sp_{k}.png',out)
    left=x0+X0/S; W_=(X1-X0)/S; cx=left+W_/2; bot=y1-Y1/S; r={t:(round(681.3+cx,1),round((693.0 if t=='C5' else 1578.6)-bot,1),round(W_,1)) for t in('C4','C5')}; print(k,out.shape,r); return r
if __name__=='__main__': json.dump({k:sprite(k) for k in('pilis','rotuse','katedra','jezuitai')},open(D+'vietos.json','w'))
