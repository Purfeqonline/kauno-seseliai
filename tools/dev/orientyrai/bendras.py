# Tie patys pastatai bendrame miesto žemėlapyje (map_O) + patikra pagal tikras OpenStreetMap gatves. Leisti po statyti.py
import sys,json; A0=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/home/claude/kauno-seseliai/tools/dev/orientyrai')
from statyti import *
import master as MS
def patikra():
    PL={'primary':6,'secondary':6,'trunk':7,'tertiary':5,'residential':4,'living_street':3,'unclassified':4,'primary_link':4,'secondary_link':4,'pedestrian':4}; F=json.load(open('base.geojson'))['features']; bl=0
    for k,t,P,pv,cx,by,W in V:
        s=sprite(k); w,h=int(round(W)),int(round(s.shape[0]*W/s.shape[1])); X,Y=int(round(cx-w/2)),int(round(by-h)); a=(cv2.resize(s[...,3],(w,h),interpolation=cv2.INTER_AREA)>128); g=np.zeros((h,w),np.uint8); sx,sy=fin_s2.S[t]
        for f in F:
            hw=f['properties'].get('highway')
            if hw not in PL or f['geometry']['type']!='LineString' or f['properties'].get('tunnel'): continue
            q=np.array([[(MS.mproj(lo,la)[0]*2-sx)*.8-X,(MS.mproj(lo,la)[1]*2-sy)*.8-Y] for lo,la in f['geometry']['coordinates']])
            if q[:,0].max()<-5 or q[:,1].max()<-5 or q[:,0].min()>w+5 or q[:,1].min()>h+5: continue
            cv2.polylines(g,[(q*16).astype(np.int32)],False,1,PL[hw],cv2.LINE_8,4)
        if k=='jezuitai':   # L formos pastatas: tikrinamas tikras OSM pamatas
            fm=np.zeros((h,w),np.uint8)
            for f in lmedit.B:
                if f['geometry']['type']=='LineString': continue
                q=np.array([[(lmedit.pix(lo,la)[0]*2-sx)*.8-X,(lmedit.pix(lo,la)[1]*2-sy)*.8-Y] for lo,la in lmedit.ring(f)]); c=q.mean(0)
                if 'Ksavero' in (f['properties'].get('name') or '') or np.hypot(*(c+[X,Y]-[587.1,225.1+(885.6 if t=='C4' else 0)]))<6: cv2.fillPoly(fm,[q.astype(np.int32)],1)
            g[max(0,1080-Y):]=0; pg=int(((fm>0)&(g>0)).sum()); vs=int((a&(g>0)).sum()); bl+=pg>0; print(f'{k:12}{t}  pagrindas ant gatvės: {pg:3d} px   viršus prieš gatvę: {vs-pg:3d} px'); continue
        z=h-int(h*.4) if k not in('stotis','pilis') else 0; pg=int((a[z:]&(g[z:]>0)).sum()); vs=int((a&(g>0)).sum()); bl+=pg>0; print(f'{k:12}{t}  pagrindas ant gatvės: {pg:3d} px   viršus prieš gatvę: {vs-pg:3d} px')
    print('PAGRINDŲ ANT GATVIŲ:',bl)
if __name__=='__main__':
    if A0==['patikra']: patikra(); sys.exit()
    for f,o in ((M4+'master_lm.png','master_lm.png'),(IM+'map_O.jpg','map_O.jpg')):
        if not os.path.exists(BK+o): shutil.copy(f,BK+o)
    b=cv2.imread('master.png').astype(np.float32); sn0=np.float32([150,122,100]); rg=np.random.default_rng(3); done=set(); vis=[]
    for k,t,P,pv,cx,by,W in sorted(V,key=lambda v:v[5]):
        if k in done or (k,t) in (('soboras','D4'),('romuva','D5'),('hale','D5'),('rotuse','C4'),('katedra','C4')): continue
        done.add(k); sx,sy=fin_s2.S[t]; X,Y=(cx/.8+sx)/2,(by/.8+sy)/2; w=W/1.6; h=w*sprite(k).shape[0]/sprite(k).shape[1]; y0,x0=int(Y-h-20),int(X-w); R=(slice(y0,int(Y+20)),slice(x0,int(X+w))); c=b[R]; s=(c[...,0]>c[...,2]+22)&(c.mean(2)>95); sn=np.median(c[s],0) if s.sum()>60 else sn0
        p=[(X-w/2-2,Y-h*.62),(X+w/2+2,Y-h*.62),(X+w/2+2,Y-2),(X+w/4,Y+3),(X-w/4,Y+3),(X-w/2-2,Y-2)]; m=np.zeros(b.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],1); a=cv2.GaussianBlur(m[y0-20:int(Y+30),x0-20:int(X+w+20)].astype(np.float32),(0,0),1.2)[...,None]; r=b[y0-20:int(Y+30),x0-20:int(X+w+20)]; r[:]=r*(1-a)+(sn*.93+cv2.GaussianBlur(rg.normal(0,4,r.shape).astype(np.float32),(0,0),1))*a
        deti(b,k,X,Y,w,sn); vis.append((k,X,Y))
    new=b.clip(0,255).astype(np.uint8); cv2.imwrite('master_lm.png',new)
    # bendras vaizdas: senų pastatų vietos užpildomos švariu žemėlapiu, nauji piešiami šiek tiek didesni, kad matytųsi
    o=cv2.imread(BK+'map_O.jpg').astype(np.float32); sz=(o.shape[1],o.shape[0]); q=sz[0]/new.shape[1]; S=lambda i:cv2.resize(i,sz,interpolation=cv2.INTER_AREA).astype(np.float32); ms=cv2.imread('master.png'); cl=S(ms); m=np.zeros(sz[::-1],np.uint8)
    for f in (BK+'master_lm.png',M4+'master_lm_senas.png'): m|=(np.abs(S(cv2.imread(f))-cl).max(2)>2).astype(np.uint8)
    m=cv2.dilate(m,np.ones((5,5),np.uint8)); us=cl+.0*cl; out=m==0
    best=None
    for u in (0,.3,.6,1.,1.4):
        c=cl+u*(cl-cv2.GaussianBlur(cl,(0,0),1)); e=0; F=np.zeros_like(c)
        for ch in range(3): p=np.polyfit(c[out][::29,ch],o[out][::29,ch],1); F[...,ch]=c[...,ch]*p[0]+p[1]
        e=np.abs(F-o)[out].mean()
        if best is None or e<best[0]: best=(e,u,F)
    print('švaraus vaizdo atitikimas',best[:2]); k1=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; r=o*(1-k1)+best[2]*k1; T=[]
    for k,X,Y in vis:
        W=[v[6] for v in V if v[0]==k][0]; x,y=X*q,Y*q; c=r[int(y)-25:int(y)+15,int(x)-25:int(x)+25]; g=(c[...,0]>c[...,2]+18)&(c.mean(2)>90); deti(r,k,x,y+1,min(15,max(9,W/1.6*q*1.8)),GR*(1.45 if k in('rotuse','soboras') else 1.15),.4)
    # du tuščius kampus (miestas ten nenupieštas) uždengia žiemos rūkas minkštu kraštu
    H,Wd=r.shape[:2]; z=(cv2.blur(r.max(2),(25,25))<14).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(z); z=np.zeros((H,Wd),np.float32)
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if ar>8000: print('rūkas kampe',x,y,w,h); x0,y0,x1,y1=x-12,y-12,x+w+12,y+h+12; z[max(0,y0 if y0>14 else 0):(H if y1>H-14 else y1),max(0,x0 if x0>14 else 0):(Wd if x1>Wd-14 else x1)]=1
    ns=sum(cv2.resize(rg.random((H//v+2,Wd//v+2)).astype(np.float32),(Wd,H),interpolation=cv2.INTER_CUBIC)*v for v in (160,80,40,20)); ns=(ns-ns.min())/(ns.max()-ns.min())
    pz=cv2.copyMakeBorder(z,80,80,80,80,cv2.BORDER_REPLICATE); f=cv2.GaussianBlur(cv2.dilate(pz,np.ones((41,41),np.uint8)),(0,0),16)[80:-80,80:-80]; f=np.clip(f*1.25+(ns-.5)*.5*(4*f*(1-f)),0,1)[...,None]; f=np.maximum(f,cv2.GaussianBlur(cv2.dilate(z,np.ones((9,9),np.uint8)),(0,0),2)[...,None]); r=r*(1-f)+(np.float32([92,66,52])+ns[...,None]*np.float32([62,54,48]))*f
    r=r.clip(0,255).astype(np.uint8); cv2.imwrite(IM+'map_O.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,92])
    for k,X,Y in vis:
        x,y=int(X*q),int(Y*q); x=min(max(x,50),sz[0]-50); y=min(max(y,40),sz[1]-30); z=np.hstack([i[y-35:y+25,x-45:x+45].clip(0,255).astype(np.uint8) for i in (o,r)]); z=cv2.resize(z,None,fx=4.5,fy=4.5,interpolation=cv2.INTER_CUBIC); cv2.putText(z,k,(4,18),0,.6,(0,255,255),2); T.append(z)
    while len(T)%3: T.append(T[0]*0)
    cv2.imwrite('/tmp/zm/mo.jpg',np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)])); patikra()
