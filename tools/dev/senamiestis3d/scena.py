# Visas Senamiestis: reljefas, upės, namai pagal OSM pamatus, žinomi pastatai, tiltas, medžiai, žibintai
import sys, pickle
from modelis import *
B=json.load(open(M+'buildings.geojson'))['features']; A=json.load(open(M+'base.geojson'))['features']
X0,Y0,ST=-2400,-700,4.0; NX,NY=1500,1500
def ringai(f):
    g=f['geometry']; return [[np.array([xy(*p[:2]) for p in r]) for r in poly] for poly in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates'])]
def reljefas():
    w=np.zeros((NY,NX),np.uint8); s=np.zeros((NY,NX),np.uint8); gp=lambda r:np.round((r-[X0,Y0])/ST).astype(np.int32)
    for f in A:
        if f['properties'].get('natural')=='water' and f['geometry']['type']!='LineString':
            for poly in ringai(f):
                t=np.zeros_like(w); cv2.fillPoly(t,[gp(poly[0])],1)
                for h in poly[1:]:
                    if Polygon(h).area>3000: cv2.fillPoly(t,[gp(h)],0)
                w|=t
    yy,xx=np.mgrid[0:NY,0:NX]; x=X0+xx*ST; y=Y0+yy*ST
    n,l=cv2.connectedComponents((w==0).astype(np.uint8)); pietus=l==l[int((0-Y0)/ST),int((0-X0)/ST)]
    d=cv2.distanceTransform((w==0).astype(np.uint8),cv2.DIST_L2,5)*ST; ss=lambda a,b,t:np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1))
    z=np.where(w>0,-7.,-6.5+6.5*ss(0,24,d)); sl=70+np.interp(x,[-400,-150,0,120],[-10,5,38,45]); z=np.where(pietus,-6.5+8*ss(0,40,d)+40*ss(sl,sl+105,d)+4*ss(sl+105,sl+300,d),z)
    e=np.array([(600,1420),(760,1180),(1000,1090),(1400,1085),(1955,1190),(2600,1010),(3700,600)],float); L=LineString([(300,6000),(640,2300)]+[tuple(p) for p in e]); pg=Polygon(list(L.coords)+[(9000,600),(9000,6000)]); m=np.zeros_like(w); cv2.fillPoly(m,[gp(np.array(pg.exterior.coords))],1); dz=cv2.distanceTransform(m,cv2.DIST_L2,5)*ST; z=z+38*ss(0,150,dz)*ss(20,170,d)*(w==0)
    dc=np.full((NY,NX),1e3); pc=np.zeros_like(w); cv2.fillPoly(pc,[gp(np.array([(-228,853),(-140,838),(-122,828),(-100,850),(-110,880),(-160,895),(-215,898)]))],1); dc=cv2.distanceTransform((pc==0).astype(np.uint8),cv2.DIST_L2,5)*ST; z=np.where((dc<40)&(w==0),np.maximum(z,6*(1-ss(4,34,dc))),z)
    return z.astype(np.float32),w,pietus
def statyk(cam,seed=5,funik=True):
    rg=np.random.default_rng(seed); g=G(); Z,w,pietus=reljefas(); cx,cy=cam[0],cam[1]
    zz=lambda x,y: float(Z[int(np.clip((y-Y0)/ST,0,NY-1)),int(np.clip((x-X0)/ST,0,NX-1))])
    fw=np.array(cam[9:11]); fw/=np.hypot(*fw); rt=np.array([fw[1],-fw[0]]); mat=lambda x,y,pl=.95:(lambda a,b:a>-60 and abs(b)<a*pl+90)((x-cx)*fw[0]+(y-cy)*fw[1],(x-cx)*rt[0]+(y-cy)*rt[1])
    # žemė ir vanduo
    def tink(st,x0,x1,y0,y1,sal=lambda x,y:True):
        xs=np.arange(x0,x1,st); ys=np.arange(y0,y1,st)
        for i in range(len(xs)-1):
            for j in range(len(ys)-1):
                x,y=xs[i],ys[j]
                if not mat(x,y) or not sal(x,y): continue
                k=lambda a,b:(a,b,zz(a,b)); q=[k(x,y),k(x+st,y),k(x+st,y+st),k(x,y+st)]; vand=sum(1 for p in q if p[2]<=-6.95)
                if vand==4: continue
                g.quad(*q,SNOW,5)
    near=lambda x,y:np.hypot(x-cx,y-cy)<1300; tink(8,-1500,1700,-400,1700,near); tink(24,-2380,3560,-600,5260,lambda x,y:not near(x+12,y+12) or np.hypot(x+12-cx,y+12-cy)>1270)
    g.quad((-9000,-3000,-6.9),(9000,-3000,-6.9),(9000,5300,-6.9),(-9000,5300,-6.9),(.10,.15,.23),4)
    for r,(d,h) in enumerate(((5200,20),(6500,38),(8500,46))):   # tolimos kalvos horizonte
        for a in np.arange(-70,70,1.0):
            p=lambda t:(cx+d*np.sin(np.radians(t)),cy+d*np.cos(np.radians(t))); hh=lambda t:h+10*np.sin(t*.35+r*2)+4*np.sin(t*1.7+r); g.quad((*p(a),-30),(*p(a+1),-30),(*p(a+1),hh(a+1)),(*p(a),hh(a)),mix((.28,.32,.36),(.12,.16,.2),r*.3))
    # namai
    nm=0; ZP=[]
    for f in B:
        if f['geometry']['type']=='LineString': continue
        n=f['properties'].get('name') or ''
        for poly in ringai(f):
            r=poly[0][:-1]; c=r.mean(0)
            if not mat(*c) or np.hypot(c[0]-cx,c[1]-cy)>3200 or len(r)<3: continue
            if any(k in n for k in RAKT): ZP.append(Polygon(r)); continue
            if 'tiltas' in n: continue
            if c[1]<215 and np.hypot(c[0]-cx,c[1]-cy)<150: continue
            pg=Polygon(r).buffer(0)
            if pg.is_empty or pg.area<18 or pg.geom_type!='Polygon': continue
            D_=np.hypot(c[0]-cx,c[1]-cy); sd=int(rg.integers(1e6)); lv=f['properties'].get('building:levels'); 
            try: lv=float(str(lv).split(';')[0])
            except: lv=None
            ar=pg.area; sen=-260<c[0]<900 and 380<c[1]<1050; lv=lv or (rg.choice([2,2,3,3,2]) if sen else (1.6 if ar<220 else 2.4)); lv=min(lv,9); z0=zz(*c)-1; h=z0+1+lv*3.2+.6
            wc=[(.80,.76,.66),(.74,.66,.52),(.70,.68,.66),(.78,.70,.62),(.60,.40,.32) if not sen else (.80,.74,.64),(.66,.60,.54),(.84,.82,.76)][int(rg.integers(7))]
            if -62<c[0]<10 and 520<c[1]<575 or(-140<c[0]<-85 and 500<c[1]<560): wc=WH; h=z0+1+13.5
            rc=bk(float(rg.choice([.10,.16,.25,.36]))); mr=pg.minimum_rotated_rectangle; q=np.array(mr.exterior.coords)[:4]; e1,e2=q[1]-q[0],q[2]-q[1]; l1,l2=np.hypot(*e1),np.hypot(*e2); 
            if l1<l2: e1,e2,l1,l2=e2,e1,l2,l1
            plok=lv>=4 or (ar>1100 and not sen); ex=(0,)*5
            if D_>1500 or plok or l2<1.5:
                rr=[tuple(p) for p in np.array(pg.simplify(1.).exterior.coords)[:-1]]
                g.walls(rr,z0,h,wc,1,sd); g.poly(rr,h,SNOW) if (plok or l2<1.5) else None
                if not plok and l2>=1.5: g.dvis(tuple(q.mean(0)),e1,l1,l2,h-.1,h,h+min(l2*.42,6),wc,rc,1,sd)
            elif ar/mr.area>.90: g.dvis(tuple(q.mean(0)),e1,l1,l2,z0,h,h+min(l2*.46,7.5),wc,rc,1,sd)
            else:   # sudėtingos formos namas: stogo aukštis = atstumas iki krašto
                pp=pg.simplify(.6); rr=[tuple(p) for p in np.array(pp.exterior.coords)[:-1]]; g.walls(rr,z0,h,wc,1,sd); per=pp.exterior.length; bp=[pp.exterior.interpolate(t) for t in np.arange(0,per,1.6)]; bp=[(p.x,p.y) for p in bp]+rr; x0,y0,x1,y1=pp.bounds; st=max(1.2,np.sqrt(ar)/22); ip=[(x,y) for x in np.arange(x0+.6,x1,st) for y in np.arange(y0+.6,y1,st) if pp.contains(Point(x,y)) and pp.exterior.distance(Point(x,y))>.5]; pts=np.array(bp+ip); hz=np.array([h]*len(bp)+[h+min(pp.exterior.distance(Point(*p))*.9,7) for p in ip]) if ip else np.full(len(bp),h)
                try: dl=Delaunay(pts)
                except Exception: continue
                for s in dl.simplices:
                    if pp.contains(Point(*pts[s].mean(0))): g.tri(*[(*pts[i],hz[i]) for i in s],rc)
            nm+=1
    for k,fn in ZIN.items():
        n0=len(g.c); fn(g); q=dict(pilis=1.75,rotuse=1.42,jezuitai=1.30,vytauto=1.40,katedra=1.35,jurgis=1.2).get(k,1.1)
        for i in range(n0,len(g.c)): c=g.c[i]; g.c[i]=(c[0]*q,c[1]*q*.985,c[2]*q*.95,*c[3:])
    if funik:   # Aleksoto funikulierius (tikrasis yra ~190 m dešiniau, paslinktas, kad tilptų į kadrą)
        a,b=np.array([-211.,66.]),np.array([-153.,184.]); d=(b-a)/np.hypot(*(b-a)); n_=np.array([d[1],-d[0]]); LL=np.hypot(*(b-a)); za,zb=zz(*a)+1.0,zz(*b)+1.0; pt=lambda u,v,h=0:(*(a+d*u+n_*v),za+(zb-za)*max(u,0)/LL+h)
        for v in(-.9,.9,2.6,4.4): g.quad(pt(-70,v-.16,.25),pt(0,v-.16,.25),pt(0,v+.16,.25),pt(-70,v+.16,.25),(.10,.11,.13),0); g.quad(pt(0,v-.16,.25),pt(LL,v-.16,.25),pt(LL,v+.16,.25),pt(0,v+.16,.25),(.10,.11,.13),0)
        g.quad(pt(-70,-2.2),pt(0,-2.2),pt(0,5.6),pt(-70,5.6),(.42,.44,.50),0)
        for u in np.arange(-70,LL,2.2): g.quad(pt(u,-1.6,.1),pt(u+.5,-1.6,.1),pt(u+.5,5,.1),pt(u,5,.1),(.20,.17,.15),0)
        c0=a+d*-17; zc=za+.4; P=g.box(tuple(c0),d,5.6,1.75,zc,zc+1.5,(.34,.40,.30),0); g.box(tuple(c0),d,5.5,1.7,zc+1.5,zc+3.0,(2.2,1.5,.72),6); 
        for q_ in np.linspace(-5.4,5.4,6): g.box(tuple(c0+d*q_+n_*1.62),d,.16,.16,zc+1.5,zc+3.0,(.30,.34,.26),0); g.box(tuple(c0+d*q_-n_*1.62),d,.16,.16,zc+1.5,zc+3.0,(.30,.34,.26),0)
        for q_ in(-.62,.62): g.box(tuple(c0-d*5.45+n_*q_),d,.14,.12,zc+1.5,zc+3.0,(.30,.34,.26),0)
        g.box(tuple(c0),d,5.8,1.95,zc+3.0,zc+3.5,SNOW,0)
        g.dvis(tuple(b+d*6+n_*1.5),d,13,11,zz(*b)-1,zz(*b)+4.2,zz(*b)+7.6,(.42,.33,.25),SNOW,1,77)
    tiltas(g); print('namų',nm,'trikampių',len(g.t))
    # žibintai palei gatves (šviesos žemėlapis)
    LS=3.; lm=np.zeros((700,1000),np.float32); lx,ly=-900.,200.
    for f in A:
        hw=f['properties'].get('highway')
        if f['geometry']['type']!='LineString' or hw not in('residential','living_street','pedestrian','secondary','primary','tertiary','unclassified'): continue
        r=np.array([xy(*p[:2]) for p in f['geometry']['coordinates']]); l=LineString(r)
        for t in np.arange(8,l.length,38):
            p=l.interpolate(t); i,j=int((p.x-lx)/LS),int((p.y-ly)/LS)
            if 0<=i<1000 and 0<=j<700 and zz(p.x,p.y)>-6: lm[j,i]+=1
    lm=np.minimum(cv2.GaussianBlur(lm,(0,0),2.4)*17,.62)
    # medžiai: skverai, krantinė, kalno šlaitas
    vp=[p.buffer(4) for p in ZP]; vis=np.zeros((NY,NX),np.uint8)
    for f in B:
        if f['geometry']['type']!='LineString':
            for poly in ringai(f): cv2.fillPoly(vis,[np.round((poly[0]-[X0,Y0])/ST).astype(np.int32)],1)
    vis=cv2.dilate(vis,np.ones((3,3),np.uint8)); keliai=np.zeros((NY,NX),np.uint8)
    for f in A:
        if f['geometry']['type']=='LineString' and f['properties'].get('highway') in('residential','living_street','pedestrian','secondary','primary','tertiary','unclassified','service'): cv2.polylines(keliai,[np.round((np.array([xy(*p[:2]) for p in f['geometry']['coordinates']])-[X0,Y0])/ST).astype(np.int32)],False,1,3)
    def medis(x,y,h,c=(.60,.64,.70)):
        g.medziai=getattr(g,'medziai',[]); g.medziai.append((x,y,zz(x,y),h)); return
        z=zz(x,y); r=h*.36; R=rt; p=lambda u,v:(x+R[0]*u*r,y+R[1]*u*r,z+h*.5*(1+v)); g.quad(p(-1,-1),p(1,-1),p(1,1),p(-1,1),c,7,((-1,-1),(1,-1),(1,1),(-1,1)),int(rg.integers(1e5)))
    fu=[(-245,-3),(-211,66),(-153,184)]
    for _ in range(26000):
        x,y=rg.uniform(-1100,1300),rg.uniform(-260,1250); 
        if not mat(x,y): continue
        i,j=int((x-X0)/ST),int((y-Y0)/ST)
        if Z[j,i]<-3 or vis[j,i] or keliai[j,i]: continue
        dc=np.hypot(x-cx,y-cy)
        if pietus[j,i]:
            slope=Z[j,i]; ok=rg.random()<(.55 if 4<slope<41 else .10); fl=LineString(fu).distance(Point(x,y))
            if not ok or (funik and fl<11) or dc<70: continue
            h=rg.uniform(7,13); 
            if Z[j,i]+h>cam[2]-(.155+.0)*dc and dc<230: continue      # neužstoja vaizdo į miestą
            medis(x,y,h)
        elif False: pass
        else:
            sant=x<-330 and y<900; kr=y<460 or (x<-150 and 480<y<700); pil=np.hypot(x+165,y-860)<95
            if pil and rg.random()>.06: continue
            kr2=392<y<440 and -900<x<-70
            if kr2 and rg.random()<.75: medis(x,y,rg.uniform(8,13)); continue
            if rg.random()<(.30 if sant else .16 if kr else .035): medis(x,y,rg.uniform(7,13))
    for _ in range(420):   # krūmokšniai kalno pakraštyje
        x,y=rg.uniform(-420,-140),rg.uniform(-30,120)
        if pietus[int((y-Y0)/ST),int((x-X0)/ST)] and (not funik or LineString(fu).distance(Point(x,y))>7) and np.hypot(x-cx,y-cy)>45: medis(x,y,rg.uniform(1.2,3.2))
    return g,(lm,lx,ly,LS),zz
def pikselis(im,z,gam=.80):
    H,W=im.shape[:2]; yy=np.linspace(0,1,H)[:,None,None]; sky=np.float32([.075,.10,.145])*(1-yy)+np.float32([.27,.35,.46])*yy*1.25; o=np.where((z>1e8)[...,None],np.broadcast_to(sky,im.shape),im); return o
def saugok(o,W,H,fn,gam=.80): o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA); cv2.imwrite(fn,(np.clip(o,0,1)**gam*255).astype(np.uint8)[...,::-1])
def vaizdas(pos,yaw,pit,fov,W,H,fn,S=2,fog=5200,day=False,funik=True):
    cam=kamera(pos,yaw,pit,fov,W*S,H*S); g,lm,zz=statyk(cam,funik=funik); im,z=render(g,cam,W*S,H*S,day=day,fog=fog,lm=lm); saugok(pikselis(im,z),W,H,fn); return cam
