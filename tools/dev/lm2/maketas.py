# Tikslūs tūrių maketai iš OSM kontūrų – atrama generatoriui, kad pastatai būtų tikrų proporcijų.
import cv2, numpy as np
W,H=1376,768
def cam(eye,tgt,fov):
    e=np.array(eye,float); f=np.array(tgt,float)-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=W/2/np.tan(np.radians(fov)/2)
    def P(p):
        d=np.array(p,float)-e; z=max(d@f,.1); return [W/2+k*(d@r)/z, H/2-k*(d@u)/z], z
    return P,e
class S:
    def __init__(s,eye,tgt,fov): s.P,s.e=cam(eye,tgt,fov); s.q=[]
    def quad(s,pts,c,edge=(70,70,70),bias=0):
        pr=[s.P(p) for p in pts]; s.q.append((np.mean([np.linalg.norm(np.array(p)-s.e) for p in pts])-bias,[a for a,_ in pr],c,edge))
    def box(s,ring,z0,z1,c,bias=0):
        n=len(ring); area=sum(ring[i][0]*ring[(i+1)%n][1]-ring[(i+1)%n][0]*ring[i][1] for i in range(n))
        for i in range(n):
            a,b=ring[i],ring[(i+1)%n]; nx,ny=(b[1]-a[1],-(b[0]-a[0])); 
            if area<0: nx,ny=-nx,-ny
            if nx*(s.e[0]-a[0])+ny*(s.e[1]-a[1])<=0: continue
            sh=.72+.28*(-ny/np.hypot(nx,ny)+1)/2; L=np.hypot(b[0]-a[0],b[1]-a[1]); k=max(1,int(L/6))
            for j in range(k):
                p=[a[t]+(b[t]-a[t])*j/k for t in(0,1)]; q=[a[t]+(b[t]-a[t])*(j+1)/k for t in(0,1)]
                col=tuple(int(v*sh) for v in c); s.quad([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],col,col,bias)
        if s.e[2]>z1: s.quad([(*p,z1) for p in ring],c)
    def out(s,fn):
        im=np.zeros((H,W,3),np.uint8); im[:]=(222,214,206); hy=int(s.P((s.e[0]*1.0,s.e[1]+9999,s.e[2]))[0][1]); im[max(hy,0):]=(238,238,238)
        for _,p,c,e in sorted(s.q,key=lambda t:-t[0]):
            a=np.array(p).round().astype(np.int32); cv2.fillPoly(im,[a],c,cv2.LINE_AA); cv2.polylines(im,[a],True,e,1,cv2.LINE_AA)
        cv2.imwrite(fn,im)
def r(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
D=(70,75,80); C=(178,190,200)
def karo(fn):
    s=S((6,-16,2.0),(-13,40,11),74)
    s.box(r(-36,44,30,95),0,15,C); s.box(r(-36,40,-21,44),0,16,C,3); s.box(r(20,40,30,44),0,16,C,3)      # rūmai ir du šoniniai rizalitai
    for i in range(9):                                                                                       # aukšti langai tarp piliastrų
        x=-18.5+i*4.3; s.quad([(x,43.9,4),(x+2.4,43.9,4),(x+2.4,43.9,13),(x,43.9,13)],D,D,6)
    for i in range(4): s.box(r(-11-i,36-i*1.2,8+i,44),0,2.4-i*.6,(200,206,212),i*1.5)                       # laiptai
    for x in(-14,9.5): s.box(r(x,24,x+2.8,29),0,2.4,(150,160,170),12); s.box(r(x+.5,23.8,x+2.3,29),2.4,4.9,(60,70,60),13)  # liūtai
    for y in range(24,46,5): s.box(r(-48,y,-44,y+1.4),0,8,C)                                                  # arkada
    s.box(r(-48,22,-44,48),8,10,C); s.box(r(-49,16,-42,24),0,32,C,2); s.box(r(-47.5,17.5,-43.5,22.5),32,35,C,2)
    s.out(fn)
def brit(fn):
    s=S((-46,-44,2.0),(4,45,19.5),52); F=3.15
    for k in range(14):
        z=3.6+k*F if k else 0; h=3.6 if k==0 else F
        s.box(r(7,28,22,90),z,z+.55,(188,194,198),.2)
        s.box(r(7.6,28.6,21.4,89.4),z+.55,z+h,(74,78,82))
        for y in np.arange(28,90,6.1): s.box(r(6.95,y,7.5,y+.8),z,z+h,(176,184,190),.8)
        for x in np.arange(7,22,4.7): s.box(r(x,27.95,x+.8,28.5),z,z+h,(182,190,196),.8)
    s.box(r(7,28,22,90),3.6+13*F,3.6+13*F+1.2,(188,194,198)); s.box(r(12,50,18,62),46,50,(170,178,184))
    s.box(r(-20,20,-16,30),0,9,C,2); s.box(r(-16,21,12,27),5.2,9,C)
    for x in range(-14,12,5): s.box(r(x,21,x+.9,27),0,5.2,C)
    s.box(r(10,17,18,28),0,9,C,2); s.out(fn)
def resp(fn):  # „Respublika“ (H. Balčiūnas, nugriauta 2017): horizontalus tūris, du siauri rizalitai, langų juostos, pusapskritė įgilinta arka, ~42 m
    s=S((-40,-86,2.0),(-1,20,19),50); F=3.15; N=13; B=(150,165,205)
    def bands(x0,x1,y,n=N,skip=lambda k,x:False,b=0):
        for k in range(n):
            z=.6+k*F
            for x in np.arange(x0+1,x1-2,4.0):
                if not skip(k,x): s.quad([(x,y-.06,z+1),(x+3.1,y-.06,z+1),(x+3.1,y-.06,z+2.6),(x,y-.06,z+2.6)],D,D,4+b)
    s.box(r(-34,16,34,34),0,N*F+1,C); R=10.5; cz=N*F-13
    arch=lambda k,x: abs(x+1.5)<R+2 and .6+k*F>cz-3
    bands(-34,-19,16); bands(-11,11,16,skip=arch); bands(19,34,16)
    A=[(R*np.cos(t),15.8,cz+R*np.sin(t)) for t in np.linspace(0,np.pi,30)]; s.quad([(R+1.2,15.85,cz-1.2)]+[((R+1.2)*np.cos(t),15.85,cz+(R+1.2)*np.sin(t)) for t in np.linspace(0,np.pi,30)]+[(-R-1.2,15.85,cz-1.2)],(196,206,214),D,6); s.quad(A,D,D,9)
    for x in np.arange(-R+3,R,3.0): h=(R*R-x*x)**.5; s.quad([(x,15.7,cz),(x+.5,15.7,cz),(x+.5,15.7,cz+h),(x,15.7,cz+h)],(180,190,198),D,12)
    for a in(-19,11):
        s.box(r(a,8,a+8,16),0,N*F+3.5,C,3); bands(a,a+8,8,14,b=5)
    for k in range(N):
        z=.6+k*F
        for y in np.arange(18,32,4.0): s.quad([(-34.06,y,z+1),(-34.06,y+3,z+1),(-34.06,y+3,z+2.6),(-34.06,y,z+2.6)],D,D,4)
        s.quad([(-19.06,9.5,z+1),(-19.06,14.5,z+1),(-19.06,14.5,z+2.6),(-19.06,9.5,z+2.6)],D,D,7); s.quad([(10.94,9.5,z+1),(10.94,14.5,z+1),(10.94,14.5,z+2.6),(10.94,9.5,z+2.6)],D,D,7)
    s.out(fn)
resp('/tmp/mr.png'); karo('/tmp/mk.png'); brit('/tmp/mb.png')
