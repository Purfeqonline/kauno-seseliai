# Senamiestis nuo Aleksoto kalno (prie funikulieriaus viršutinės stoties) pagal tikras koordinates – schema pagrindinio puslapio paveikslui
import json, numpy as np, cv2
M='/home/claude/kauno-seseliai/tools/dev/assets/map4/'; B=json.load(open(M+'buildings.geojson'))['features']; A=json.load(open(M+'base.geojson'))['features']
LA0,LO0=54.8912,23.8873
xy=lambda lo,la: ((lo-LO0)*64020,(la-LA0)*111250)
fu=[f for f in A if f['properties'].get('name')=='Aleksoto funikulierius' and f['geometry']['type']=='LineString'][0]['geometry']['coordinates']; print('funikulierius',[tuple(round(v) for v in xy(*p)) for p in (fu[0],fu[-1])])
def ringf(f):
    g=f['geometry']; r=g['coordinates']; r=r[0] if g['type']=='Polygon' else r[0][0]; return np.array([xy(*p[:2]) for p in r])
from collections import Counter
print(Counter((f['properties'].get('natural'),f['properties'].get('water'),f['properties'].get('waterway')) for f in A if f['properties'].get('natural')=='water' or f['properties'].get('waterway')).most_common(8))
W,H=1376,768
def scena(cam=(-10,-95,46),yaw=2.,pitch=-7.5,fov=62,out='/tmp/zm/schema.png',nm=True):
    C=np.float64(cam); y,p=np.radians(yaw),np.radians(pitch); fw=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]); rt=np.array([np.cos(y),-np.sin(y),0]); up=np.cross(rt,fw); fl=W/2/np.tan(np.radians(fov/2))
    def pr(P):
        P=np.atleast_2d(np.float64(P)); d=P-C; z=d@fw; return np.stack([W/2+fl*(d@rt)/np.maximum(z,1),H/2-fl*(d@up)/np.maximum(z,1)],1),z
    im=np.zeros((H,W,3),np.uint8); hz=int(H/2+fl*np.tan(p)); im[:max(0,hz)]=(58,44,36); im[max(0,hz):]=(150,132,118)
    def g3(pts,z,c):   # žemės daugiakampis su nukirpimu priešais kamerą
        P=np.c_[pts,np.full(len(pts),z)]; d=(P-C)@fw; o=[]
        for i in range(len(P)):
            a,b=P[i-1],P[i]; da,db=d[i-1],d[i]
            if (da>8)!=(db>8): t=(8-da)/(db-da); o.append(a+(b-a)*t)
            if db>8: o.append(b)
        if len(o)>2: q,_=pr(o); cv2.fillPoly(im,[np.clip(q,-20000,20000).astype(np.int32)],c)
    for f in A:
        if f['properties'].get('natural')=='water' and f['geometry']['type']!='LineString':
            for poly in ([f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates']):
                g3(np.array([xy(*q[:2]) for q in poly[0]]),-6,(84,58,40))
                for h_ in poly[1:]: g3(np.array([xy(*q[:2]) for q in h_]),-5.5,(150,132,118))
    L=[]
    for f in B:
        if f['geometry']['type']=='LineString': continue
        r=ringf(f); c=r.mean(0); n=f['properties'].get('name') or ''
        if not(-900<c[0]<1100 and 60<c[1]<1500) : continue
        if 'tiltas' in n: continue
        L.append((r,c,n))
    sp={'Rotuš':(12,'ROTUSE'),'arkikatedra':(24,'KATEDRA'),'Ksavero':(20,'JEZUITU'),'Perkūno':(14,'PERKUNO NAMAS'),'Jurgio':(18,'SV. JURGIO'),'Vytauto Didžiojo (':(16,'VYTAUTO BAZN.'),'Ėmimo':(16,'VYTAUTO BAZN.'),'Trejyb':(18,'TREJYBES'),'Kauno pilis':(5,'PILIS')}
    ob=[]
    for r,c,n in L:
        h,t=9,''
        for k,(hh,tt) in sp.items():
            if k in n and 'vienuol' not in n.lower(): h,t=hh,tt
        ob.append((np.hypot(*(c-C[:2])),r,h,t))
    lab=[]; 
    tow=[(xy(23.88637,54.89672),53,6,'ROTUSE'),(xy(23.88855,54.89735),50,8,'KATEDRA'),(xy(23.88590,54.89622),46,5,''),(xy(23.88625,54.89618),46,5,''),(xy(23.88560,54.89875),17,8,'PILIS')]
    for (x,yv),h,w,t in tow: ob.append((np.hypot(x-C[0],yv-C[1])-1,np.array([(x-w,yv-w),(x+w,yv-w),(x+w,yv+w),(x-w,yv+w)]),h,t))
    for d,r,h,t in sorted(ob,key=lambda o:-o[0]):
        P0=np.c_[r,np.zeros(len(r))]; q0,z=pr(P0); q1,_=pr(P0+[0,0,h])
        if z.min()<5: continue
        col=(70,120,235) if t else (92,92,100); fg=1-min(.55,d/2600)
        ed=sorted(range(len(r)),key=lambda i:-(z[i]+z[i-1]))
        for i in ed: cv2.fillPoly(im,[np.array([q0[i-1],q0[i],q1[i],q1[i-1]]).astype(np.int32)],tuple(int(v*fg*(.8+.2*(i%2))) for v in col))
        cv2.fillPoly(im,[q1.astype(np.int32)],tuple(int(v*fg) for v in ((120,170,255) if t else (205,190,176)))); cv2.polylines(im,[q1.astype(np.int32)],True,(50,42,40),1)
        if t and t not in [l[0] for l in lab]: lab.append((t,q1[:,0].mean(),q1[:,1].min()))
        elif t: lab=[(a,x,min(yy,q1[:,1].min())) if a==t else (a,x,yy) for a,x,yy in lab]
    br=np.array([(-7,0),(7,0),(7,1),(-7,1)],float); a,b=np.float64(xy(23.8874,54.8926)),np.float64(xy(23.8875,54.8950)); d=(b-a)/np.hypot(*(b-a)); n=np.array([d[1],-d[0]]); q,_=pr([(*(a+n*9),5),(*(b+n*9),5),(*(b-n*9),5),(*(a-n*9),5)]); cv2.fillPoly(im,[q.astype(np.int32)],(140,140,150)); lab.append(('TILTAS',q[:,0].mean(),q[:,1].mean()))
    q,_=pr(np.c_[np.array([xy(*p[:2]) for p in fu]),np.linspace(34 if xy(*fu[0])[1]<xy(*fu[-1])[1] else 0,0 if xy(*fu[0])[1]<xy(*fu[-1])[1] else 34,len(fu))]); cv2.polylines(im,[q.astype(np.int32)],False,(60,220,250),5)
    cv2.imwrite(out.replace('.png','_be.png'),im)
    if nm:
        for t,x,yy in lab: cv2.putText(im,t,(int(x)-30,int(yy)-8),0,.55,(0,0,0),4); cv2.putText(im,t,(int(x)-30,int(yy)-8),0,.55,(90,255,255),1); print(t,int(x),int(yy))
    cv2.imwrite(out,im)
if __name__=='__main__':
    scena((-70,-190,100),-6.,-10.,60,'/tmp/zm/s1.png')
