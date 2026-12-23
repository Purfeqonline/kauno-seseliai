# Kauno Senamiestis 3D pagal OpenStreetMap pamatus ir senas nuotraukas. Metrai: x – rytai, y – šiaurė nuo (23.8873, 54.8912), z – aukštis.
import json, numpy as np, cv2, ctypes, os
from shapely.geometry import Polygon, Point, LineString
from scipy.spatial import Delaunay
D='/home/claude/kauno-seseliai/tools/dev/senamiestis3d/'; M='/home/claude/kauno-seseliai/tools/dev/assets/map4/'
xy=lambda lo,la:((lo-23.8873)*64020,(la-54.8912)*111250)
SNOW=(.74,.80,.90)
RUDYS=None   # žemėlapiui: surūdijusios skardos stogai su sniego lopais (9 tipas)
class G:
    def __init__(s): s.p=[];s.uv=[];s.c=[];s.t=[];s.s=[]
    def tri(s,a,b,c,col,t=0,uv=((0,0),(0,0),(0,0)),seed=0,ex=(0,)*5):
        if RUDYS and t==0 and col==RUDYS[0]: col,t,ex=RUDYS[1],9,(RUDYS[2],0,0,0,0)
        s.p.append((*a,*b,*c)); s.uv.append((*uv[0],*uv[1],*uv[2])); s.c.append((*col,*ex)); s.t.append(t); s.s.append(seed)
    def quad(s,a,b,c,d,col,t=0,uv=None,seed=0,ex=(0,)*5):
        uv=uv or ((0,0),)*4; s.tri(a,b,c,col,t,(uv[0],uv[1],uv[2]),seed,ex); s.tri(a,c,d,col,t,(uv[0],uv[2],uv[3]),seed,ex)
    def poly(s,P,z,col,t=0):
        P=[tuple(p) for p in P]; pg=Polygon(P); 
        try: d=Delaunay(np.array(P))
        except Exception: return
        for i in d.simplices:
            c=np.mean([P[j] for j in i],0)
            if pg.contains(Point(c)): s.tri(*[(*P[j],z) for j in i],col,t)
    def walls(s,P,z0,z1,col,t=1,seed=0,ex=(0,)*5):
        u=0
        for a,b in zip(P,list(P[1:])+[P[0]]):
            L=float(np.hypot(b[0]-a[0],b[1]-a[1])); s.quad((*a,z0),(*b,z0),(*b,z1),(*a,z1),col,t,((u,0),(u+L,0),(u+L,z1-z0),(u,z1-z0)),seed,ex); u+=L
    def box(s,c,ax,hw,hd,z0,z1,col,t=3,top=SNOW,seed=0,ex=(0,)*5):  # stačiakampis: centras, ašies kryptis, pusės ilgis/plotis
        ax=np.array(ax,float)/np.hypot(*ax); n=np.array([-ax[1],ax[0]]); c=np.array(c,float); P=[tuple(c+ax*i*hw+n*j*hd) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; s.walls(P,z0,z1,col,t,seed,ex); s.quad(*[(*p,z1) for p in P],top); return P
    def pyr(s,P,z0,z1,col,c=None):
        c=c if c is not None else np.mean(np.array(P),0)
        for a,b in zip(P,list(P[1:])+[P[0]]): s.tri((*a,z0),(*b,z0),(*c,z1),col)
    def ngon(s,c,r,n=8,a0=0): return [(c[0]+r*np.cos(a0+2*np.pi*i/n),c[1]+r*np.sin(a0+2*np.pi*i/n)) for i in range(n)]
    def kug(s,c,prof,col,n=12,a0=0):  # sukinys: [(r,z),...]
        for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
            A,B=s.ngon(c,max(r0,.01),n,a0),s.ngon(c,max(r1,.01),n,a0)
            for i in range(n): j=(i+1)%n; s.quad((*A[i],z0),(*A[j],z0),(*B[j],z1),(*B[i],z1),col if not callable(col) else col(z0))
    def dvis(s,c,ax,L,Wd,z0,z1,zr,wc,rc,t=1,seed=0,ex=(0,)*5,ov=.4,gab=True):  # namas dvišlaičiu stogu, ašis ax
        ax=np.array(ax,float)/np.hypot(*ax); n=np.array([-ax[1],ax[0]]); c=np.array(c,float); q=lambda i,j,o=0:tuple(c+ax*i*(L/2+o)+n*j*(Wd/2+o))
        P=[q(-1,-1),q(1,-1),q(1,1),q(-1,1)]; s.walls(P,z0,z1,wc,t,seed,ex); r0,r1=q(-1,0,ov),q(1,0,ov); ze=z1-ov*(zr-z1)/(Wd/2)
        s.quad((*q(-1,-1,ov),ze),(*q(1,-1,ov),ze),(*r1,zr),(*r0,zr),rc); s.quad((*q(1,1,ov),ze),(*q(-1,1,ov),ze),(*r0,zr),(*r1,zr),rc)
        if gab:
            for i in(-1,1): s.tri((*q(i,-1),z1),(*q(i,1),z1),(*q(i,0),zr-.1),wc,3,((0,0),(Wd,0),(Wd/2,zr-z1)),seed)
def mix(a,b,k): return tuple(np.array(a)*(1-k)+np.array(b)*k)
TILE=(.44,.20,.15); BRICK=(.50,.24,.18); WH=(.86,.85,.82); COP=(.36,.55,.52); STONE=(.45,.43,.42); TIN=(.38,.17,.15); DGREY=(.22,.22,.25)
def bk(k): return mix(SNOW,TILE,k)
# ------------------------------------------------ žinomi pastatai
def jezuitai(g,sn=.12):
    ax=np.array([-.39,-.92]); ax/=np.hypot(*ax); n=np.array([-ax[1],ax[0]]); f=np.array([-69.3,560.0])  # fasado vidurys, ašis į pietus (apsidė prie upės)
    q=lambda a,b:tuple(f+ax*a+n*b)
    ex=(5.2,9.5,14.5,1.0,.25)
    N=[q(4,-8.4),q(31,-8.4)]+[tuple(np.array(q(31,0))+ (ax*np.sin(t)+n*-np.cos(t))*8.4) for t in np.linspace(0,np.pi,9)[1:-1]]+[q(31,8.4),q(4,8.4)]
    g.walls(N,0,17,WH,2,3,ex); 
    r0,r1=q(4,0),q(31,0); rc=mix(SNOW,TIN,.35); zr=22.5
    g.quad((*q(4,-9),16.8),(*q(31,-9),16.8),(*r1,zr),(*r0,zr),rc); g.quad((*q(31,9),16.8),(*q(4,9),16.8),(*r0,zr),(*r1,zr),rc)
    A=[q(31,-9)]+[tuple(np.array(q(31,0))+(ax*np.sin(t)+n*-np.cos(t))*9) for t in np.linspace(0,np.pi,9)[1:-1]]+[q(31,9)]
    for a,b in zip(A[:-1],A[1:]): g.tri((*a,16.8),(*b,16.8),(*r1,zr),rc)
    for sd in(-1,1):   # žemesnės šoninės koplyčios
        P=[q(9,sd*8.4),q(37,sd*8.4),q(37,sd*13.2),q(9,sd*13.2)]; g.walls(P,0,7.5,WH,1,5); g.quad((*P[3],7.3),(*P[2],7.3),(*P[1],11),(*P[0],11),bk(.35))
    g.walls([q(0,-6),q(0,6),q(4,6),q(4,-6)],0,24,WH,2,8,(12,8,15,1.4,1)); g.tri((*q(.2,-6),24),(*q(.2,6),24),(*q(.2,0),29.5),WH); g.quad((*q(0,-6),24),(*q(0,0),29.5),(*q(4,0),29.5),(*q(4,-6),24),SNOW); g.quad((*q(0,6),24),(*q(0,0),29.5),(*q(4,0),29.5),(*q(4,6),24),SNOW)
    for sd in(-1,1):
        c=np.array(q(3.6,sd*9.0)); g.box(c,ax,4.2,4.2,0,17.5,WH,3); g.box(c,ax,4.6,4.6,17.5,18.5,(.70,.72,.74),0); g.box(c,ax,3.5,3.5,18.5,32,WH,2,seed=2,ex=(7.0,1.8,9.6,1.0,.0)); g.box(c,ax,3.9,3.9,32,32.9,(.78,.78,.78),0); g.box(c,ax,2.5,2.5,32.9,38.5,WH,3); g.box(c,ax,2.9,2.9,38.5,39.1,(.6,.66,.68),0)
        g.kug(c,[(2.7,39.1),(2.2,40.6),(1.3,41.6),(1.0,42.6),(1.5,43.4),(1.2,44.4),(.35,45.3),(.18,47.5)],mix(COP,SNOW,.25),10); g.box(c,ax,.1,.9,46.6,46.9,DGREY,0,DGREY); g.box(c,ax,.12,.12,45,48.6,DGREY,0,DGREY)
def rotuse(g):
    e=np.array([.925,-.38]); e/=np.hypot(*e); n=np.array([-e[1],e[0]]); W0=np.array([-109.5,632.5]); q=lambda a,b:tuple(W0+e*a+n*b); L=38.5; w=10.0
    P=[q(0,-w),q(L,-w),q(L,w),q(0,w)]; g.walls(P,0,10.5,WH,1,21); g.walls([q(-.3,-w-.3),q(L+.3,-w-.3),q(L+.3,w+.3),q(-.3,w+.3)],10.2,10.9,(.95,.95,.94),0)
    I=[q(3,-w+3.4),q(L-2,-w+3.4),q(L-2,w-3.4),q(3,w-3.4)]; rc=bk(.16)
    for i in range(4): g.quad((*P[i],10.9),(*P[(i+1)%4],10.9),(*I[(i+1)%4],16.5),(*I[i],16.5),mix(SNOW,TILE,.30))
    a,b=q(10,0),q(L-4,0); g.quad((*I[0],16.5),(*I[1],16.5),(*b,20),(*a,20),rc); g.quad((*I[2],16.5),(*I[3],16.5),(*a,20),(*b,20),rc); g.tri((*I[3],16.5),(*I[0],16.5),(*a,20),rc); g.tri((*I[1],16.5),(*I[2],16.5),(*b,20),rc)
    c=np.array(q(L+1.2,0)); T=(.93,.92,.89)
    for hw,z0,z1,ex in((4.6,0,17,(4.6,8,13,.9,.5)),(3.9,17,24.5,(7.8,1.5,5.4,.9,.5)),(3.3,24.5,31,(6.6,1.6,4.8,.8,.5)),(2.7,31,36.5,(5.4,1.4,4.2,.7,.5)),(2.1,36.5,41,(4.2,1.2,3.3,.6,.5))): g.box(c,e,hw,hw,z0,z1,T,2,seed=4,ex=ex); g.box(c,e,hw+.45,hw+.45,z1-.6,z1,(.99,.98,.96),0)
    g.kug(c,[(2.4,41),(2.1,42.6),(1.2,43.8),(.9,45),(.7,47),(.25,50),(.08,54)],mix((.30,.24,.20),SNOW,.18),10)
def katedra(g):
    a=np.array([.928,-.372]); a/=np.hypot(*a); n=np.array([-a[1],a[0]]); S=np.array([65.8,667.9]); q=lambda u,v:tuple(S+a*u+n*v); W=34.2; m=W/2
    ex=(6.6,4.5,10.5,.9,.2)
    g.walls([q(8,0),q(63,0),q(63,W),q(0,W),q(0,10.6)],0,11.5,BRICK,2,1,ex)
    for s0,s1 in((0,1),(W,-1)): g.quad((*q(1,s0-s1*.5),11.3),(*q(64,s0-s1*.5),11.3),(*q(64,s0+s1*10.6),16.5),(*q(1,s0+s1*10.6),16.5),bk(.18))
    hw=6.8; N=[q(1,m-hw),q(76,m-hw),q(82,m-hw*.45),q(82,m+hw*.45),q(76,m+hw),q(1,m+hw)]; g.walls(N,0,25.5,BRICK,2,2,(5.2,18.2,23.2,.85,.0)); rc=mix(SNOW,TIN,.16); r0,r1=q(1,m),q(74,m); z=33.5; O=[q(.6,m-hw-.6),q(76,m-hw-.6),q(82.6,m-hw*.45),q(82.6,m+hw*.45),q(76,m+hw+.6),q(.6,m+hw+.6)]
    g.quad((*O[0],25),(*O[1],25),(*r1,z),(*r0,z),rc); g.quad((*O[4],25),(*O[5],25),(*r0,z),(*r1,z),rc)
    for i in(1,2,3): g.tri((*O[i],25),(*O[i+1],25),(*r1,z),rc)
    g.tri((*q(1,m-hw),25.5),(*q(1,m+hw),25.5),(*q(1,m),z+1),BRICK,3)     # vakarinis frontonas
    for i,(w,h) in enumerate(((6.9,27),(5.4,29),(3.9,31.3),(2.4,33.6),(1,35.4))): g.box(q(.6,m),n,w,.5,25,h,BRICK,3)
    for i in range(10): g.box(q(10+i*6,-.5),n,.9,.55,0,10,mix(BRICK,(0,0,0),.12),3)
    c=np.array(q(5.3,5.3)); T=g.box(c,a,5.4,5.4,0,36,mix(BRICK,(0,0,0),.05),2,seed=9,ex=(5.4,29,34,1.0,0)); g.box(c,a,5.6,5.6,24.5,25.1,mix(BRICK,WH,.3),0); g.box(c,a,5.6,5.6,13,13.6,mix(BRICK,WH,.3),0); o=6.3; g.pyr([tuple(c+a*i*o+n*j*o) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],35.7,44.0,mix(SNOW,TIN,.22),c); g.box(c,a,.12,.12,43.5,48,DGREY,0,DGREY); g.box(c,n,.9,.1,46.4,46.7,DGREY,0,DGREY)
def vytauto(g):
    a=np.array([.955,-.295]); a/=np.hypot(*a); n=np.array([-a[1],a[0]]); c0=np.array([-42.5,425.0]); BR=(.52,.27,.19); ex=(5.2,2.5,7,.8,.35)
    g.dvis(c0,a,24,13.5,0,9,18.5,BR,bk(.42),2,3,ex); g.dvis(tuple(c0+a*17),a,11,8.5,0,8,14,BR,bk(.42),2,4,ex); g.dvis(tuple(c0+a*3.5),n,27,8.0,0,8.5,15.5,BR,bk(.42),2,5,(8,2.2,7,1,.5))
    for sd in(-1,1):
        for w,h in((4.2,10.5),(3.2,12.4),(2.2,14.3),(1.2,16.4)): g.box(tuple(c0+a*3.5+n*sd*13.5),a,w,.4,0,h,BR,3)
    c=(-57.8,430.0); g.walls(g.ngon(c,4.5,8,np.pi/8),0,13,mix(BR,WH,.12),3); g.walls(g.ngon(c,4.1,8,np.pi/8),13,27,mix(BR,WH,.22),2,6,(3.14,1.5,11.5,.55,0)); g.pyr(g.ngon(c,4.9,8,np.pi/8),26.8,32.6,bk(.45),np.array(c)); g.box(c,a,.1,.1,32,35,DGREY,0,DGREY)
def pilis(g,z=6.0):   # pagal 1996 m. nuotrauką: žemas bokštas plačiu kūginiu skardiniu stogu, siena su stogeliais, pietvakarių kampo liekanos po stogu, bastėja
    R=mix(SNOW,(.46,.17,.13),.62); c=np.array([-122.8,853.0]); A=lambda t:np.array([np.cos(t),np.sin(t)])
    g.walls(g.ngon(c,8.1,24),z-2,z+6,STONE,3,1); g.walls(g.ngon(c,8.0,24),z+6,z+13.2,(.60,.30,.21),2,2,(8.4,2.6,5.0,.55,0)); g.kug(c,[(9.7,z+12.7),(6.0,z+16.4),(2.2,z+20.2),(.15,z+22.4)],R,24); g.box(c,(1,0),.08,.08,z+22,z+27,DGREY,0,DGREY)
    th=np.radians(np.linspace(-190,58,46)); ro,ri=17.6,13.4                                          # bastėja (žiedas aplink bokštą iš pietų ir rytų)
    for t0,t1 in zip(th[:-1],th[1:]):
        p=lambda t,r:tuple(c+A(t)*r); g.quad((*p(t0,ro),-3),(*p(t1,ro),-3),(*p(t1,ro),z+1.5),(*p(t0,ro),z+1.5),(.62,.31,.22),3,((t0*ro,0),(t1*ro,0),(t1*ro,9),(t0*ro,9)),7); g.quad((*p(t0,ro+.9),z+1.8),(*p(t1,ro+.9),z+1.8),(*p(t1,ri+.6),z+4.2),(*p(t0,ri+.6),z+4.2),R); g.quad((*p(t1,ri-.6),z+2.4),(*p(t0,ri-.6),z+2.4),(*p(t0,ri+.6),z+4.2),(*p(t1,ri+.6),z+4.2),R); g.quad((*p(t0,ri),z-2),(*p(t1,ri),z-2),(*p(t1,ri),z+2),(*p(t0,ri),z+2),(.40,.22,.17),3)
    a0,a1=np.array([-131.5,854.5]),np.array([-208.0,864.2]); d=(a1-a0)/np.hypot(*(a1-a0)); LL=np.hypot(*(a1-a0)); hs=[5.6,5.9,5.3,4.6,5.0,4.7,5.1,5.4]; 
    for i in range(8):
        m=a0+d*LL*(i+.5)/8; hh=hs[i]; g.dvis(tuple(m),d,LL/8,5.4,z-2,z+hh-.6,z+hh+1.7,STONE,R if RUDYS or i%3!=1 else mix(R,SNOW,.12*(i%3)),3,20+i,ov=.7)
    g.dvis((-123.2,871.5),(-.06,1),20,4.2,z-2,z+6.4,z+8.4,(.55,.29,.21),R,3,31,ov=.7)            # rytinės sienos gabalas į šiaurę
    k=[(-222,859.5),(-208.5,859),(-206.5,874),(-220.5,874.5)]; g.walls(k,z-2,z+4.6,STONE,3,33); o=[(-223.6,857.8),(-206.8,857.2),(-204.8,875.6),(-222.2,876.2)]; r0,r1=(-215.6,863.5),(-213.4,870.5)
    for i in range(4): g.box(tuple(np.array(k[i])*.98+np.array([-214.5,867])*.02),(1,0),.25,.25,z+4,z+6.6,DGREY,0)
    g.quad((*o[0],z+6.3),(*o[1],z+6.3),(*r0,z+9.4),(*r0,z+9.4),R); g.quad((*o[1],z+6.3),(*o[2],z+6.3),(*r1,z+9.4),(*r0,z+9.4),R); g.tri((*o[2],z+6.3),(*o[3],z+6.3),(*r1,z+9.4),R); g.quad((*o[3],z+6.3),(*o[0],z+6.3),(*r0,z+9.4),(*r1,z+9.4),R)
    g.dvis((-209.5,881.5),(.55,.83),16,3.2,z-2,z+1.4,z+2.4,STONE,SNOW,3,35)
def tiltas(g,z=6.2):
    a,b=np.array([6.5,150.]),np.array([12.8,424.]); d=(b-a)/np.hypot(*(b-a)); n=np.array([d[1],-d[0]]); L=np.hypot(*(b-a)); w=8.5; q=lambda u,v:tuple(a+d*u+n*v); ST=(.30,.33,.36)
    g.quad((*q(0,-w),z),(*q(L,-w),z),(*q(L,w),z),(*q(0,w),z),(.50,.53,.60),5)
    for sd in(-1,1):
        g.quad((*q(0,sd*w),z-3.4),(*q(L,sd*w),z-3.4),(*q(L,sd*w),z+.2),(*q(0,sd*w),z+.2),ST); g.quad((*q(0,sd*w),z),(*q(L,sd*w),z),(*q(L,sd*w),z+1.2),(*q(0,sd*w),z+1.2),(.16,.17,.2),0)
        for u in np.arange(6,L-4,7.0): g.quad((*q(u,sd*(w+.1)),z-3.2),(*q(u+.7,sd*(w+.1)),z-3.2),(*q(u+4.2,sd*(w+.1)),z-.1),(*q(u+3.5,sd*(w+.1)),z-.1),(.14,.16,.19))
        for u in np.arange(12,L-5,24): c=q(u,sd*(w-.8)); g.box(c,d,.12,.12,z,z+7.5,DGREY,0,DGREY); g.kug(c,[(.1,z+7),(.75,z+7.7),(.1,z+8.4)],(1.6,1.2,.6),6)
    for u in(58,112,151,205): g.box(q(u,0),n,w+.6,2.2,-9,z-3.2,(.56,.54,.52),3)
    for u in(112,151):
        for sd in(-1,1): g.box(q(u,sd*(w+1.9)),d,1.9,1.9,-9,z+7.2,(.60,.56,.50),3); g.box(q(u,sd*(w+1.9)),d,2.3,2.3,z+7.2,z+8.0,(.7,.7,.72),0)
def jurgis(g):
    a=np.array([-.927,.375]); g.dvis((-240.5,789.0),a,34,21,0,13,28,BRICK,bk(.38),2,3,(5.4,3.5,10.5,.9,.1)); g.dvis((-213.5,778),a,20,11,0,12,19,BRICK,bk(.35),2,4,(4.4,3.5,10,.8,.1)); g.kug((-223,782),[(1.1,26),(1.2,29),(.3,31),(.1,35)],COP,8)
def trejybe(g):
    a=np.array([.96,-.29]); g.dvis((-137,721.5),a,36,17.5,0,12,22,WH,bk(.42),2,5,(5,4,9.5,.9,.2)); g.box((-153,714),a,3.6,3.6,0,24,WH,2,ex=(7.2,17,22,.9,0)); g.pyr(g.box((-153,714),a,3.9,3.9,23.5,24,WH,0),24,27,bk(.4))
def liuteronai(g):
    a=np.array([.30,.955]); g.dvis((88,444.5),a,20,14,0,8.5,13.5,WH,bk(.35),2,6,(5,3,7,.8,.2)); g.box((81.5,433.5),a,3.0,3.0,0,19,WH,2,ex=(6,13,17,.8,0)); g.pyr(g.box((81.5,433.5),a,3.2,3.2,18.6,19,WH,0),19,24.5,mix(SNOW,DGREY,.3))
def perkunas(g):
    a=np.array([.905,-.42]); g.dvis((-56.8,491),a,22,10,0,8.5,16.5,(.55,.27,.19),bk(.4),1,7); 
    for w,h in((5,10.5),(3.8,13),(2.5,15.6),(1.2,18)): g.box(tuple(np.array([-56.8,491])+a*11),(-a[1],a[0]),w,.4,0,h,(.55,.27,.19),3)
ZIN=dict(pilis=pilis,rotuse=rotuse,katedra=katedra,jezuitai=jezuitai,vytauto=vytauto,jurgis=jurgis,trejybe=trejybe,liuteronai=liuteronai,perkunas=perkunas)
RAKT=('Kauno pilis','Kauno Rotuš','arkikatedra','Pranciškaus Ksavero','Marijos Ėmimo','Jurgio Kankinio','šv. Trejybės baž','liuteronų švč','Perkūno namas')
_l=ctypes.CDLL(D+'ras.so')
def render(g,cam,W,H,day=False,fog=0,lm=None):
    P=np.float32(g.p); U=np.float32(g.uv); C=np.float32(g.c); T=np.int32(g.t); S=np.int32(g.s); im=np.zeros((H,W,3),np.float32); z=np.zeros((H,W),np.float32); f=lambda a:a.ctypes.data_as(ctypes.c_void_p); cam=np.float32(cam); l,lx,ly,ls=lm if lm else (np.zeros((2,2),np.float32),0,0,1); l=np.ascontiguousarray(l.astype(np.float32))
    _l.piesti(len(T),f(P),f(U),f(C),f(T),f(S),f(cam),f(im),f(z),int(day),ctypes.c_float(fog),f(l) if lm else None,l.shape[1],l.shape[0],ctypes.c_float(lx),ctypes.c_float(ly),ctypes.c_float(ls)); return im,z
def kamera(pos,yaw,pit,fov,W,H):
    y,p=np.radians(yaw),np.radians(pit); fw=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]); rt=np.array([np.cos(y),-np.sin(y),0]); up=np.cross(rt,fw); return [*pos,*rt,*up,*fw,W/2/np.tan(np.radians(fov/2)),0,W,H,W/2,H/2]
