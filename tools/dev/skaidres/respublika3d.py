# „Respublikos“ viešbutis („vaiduoklis“) – tikslus 3D ruošinys pagal Beno nuotraukas. x – dešinėn, y – gilyn, z – aukštis (m)
import sys; sys.path.insert(0,'/home/claude/kauno-seseliai/tools/dev/senamiestis3d')
from modelis import *
D='/home/claude/kauno-seseliai/tools/dev/skaidres/'; CO=(.66,.64,.60); CD=(.50,.49,.47); BL=(.030,.036,.050); SN=SNOW
g=G()
def plok(a,b,z0,z1,c,t=3,sd=1): g.quad((*a,z0),(*b,z0),(*b,z1),(*a,z1),c,t,((0,0),(np.hypot(b[0]-a[0],b[1]-a[1]),0),(np.hypot(b[0]-a[0],b[1]-a[1]),z1-z0),(0,z1-z0)),sd)
def stulp(x0,y0,x1,y1,z0,z1,c=CO,top=SN,sd=1): g.walls([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,c,3,sd); g.quad((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),top)
def sk(x0,x1,y,z0,z1): plok((x0,y-.06),(x1,y-.06),z0,z1,BL,0); g.quad((x0,y-.35,z0),(x1,y-.35,z0),(x1,y,z0),(x0,y,z0),SN); plok((x0,y-.35),(x1,y-.35),z0-.35,z0,CD,0)   # anga priekyje su palange
def ss(x,y0,y1,z0,z1,s): X=x+s*.06; g.quad((X,y0,z0),(X,y1,z0),(X,y1,z1),(X,y0,z1),BL)
H=39.; FL=3.35
def sparnas(x,yf,yb,w,sd):   # x – kairysis kampas; tvarka iš kairės: iškyša, plyšiai, aklina siena (kaip nuotraukoje abiejuose sparnuose)
    stulp(x,yf,x+w,yb,0,H,CO,sd=sd); g.quad((x+5.4,yf,H),(x+w,yf,H),(x+w,yf,H+1.8),(x+5.4,yf,H+1.8),CO,3); stulp(x+5.4,yf,x+w,yf+9,H,H+1.8,CO,sd=sd+1)
    b0,b1,y1=11.8,H-1.6,yf-1.9; g.walls([(x-1.3,y1),(x+4.6,y1),(x+4.6,yf+.1),(x-1.3,yf+12)],b0,b1,CO,3,sd+2); g.quad((x-1.3,y1,b1),(x+4.6,y1,b1),(x+4.6,yf,b1),(x-1.3,yf+12,b1),SN); g.quad((x-1.3,y1,b0),(x+4.6,y1,b0),(x+4.6,yf,b0-2.0),(x-.0,yf,b0-2.0),(.30,.30,.30),3)
    for i in range(11):
        z=1.0+i*FL; wi=6.4 if i<4 else 6.0; sk(x+5.6,x+5.6+wi,yf,z+.55,z+(2.75 if i<3 else 2.15))
WL,WR=(-39.,-24.),(12.,-30.)
sparnas(-41,-20,22,16.5,3); sparnas(13,-30,22,18.5,7)
# vidinės sparnų sienos: dešiniojo – šachmatinis langelių tinklelis, kairiojo – pavienės angos gilumoje
for i in range(10):
    z=2.6+i*FL
    for j in range(9):
        y=-15+j*3.7+(1.0 if i%2 else 0); 
        if y<20: ss(13,y,y+1.9,z,z+1.7,-1)
    for j in range(3): ss(-24.5,8+j*4.4,8+j*4.4+1.6,z,z+1.6,1)
# pagrindinis tūris gilumoje: 4 atviri karkaso tarpsniai per 3 aukštus, aklina juosta, 6x8 langelių, arka
X0,X1,Y=-24.5,13.,10.; T=31.; g.walls([(X0,Y),(X1,Y),(X1,24),(X0,24)],10.4,T,CO,3,11); g.quad((X0,Y,T),(X1,Y,T),(X1,24,T),(X0,24,T),SN); g.quad((X0,Y+7,0),(X1,Y+7,0),(X1,Y+7,10.4),(X0,Y+7,10.4),(.075,.08,.09)); 
for k in range(5): xx=X0+.4+k*(X1-X0-1.6)/4; stulp(xx,Y,xx+.9,Y+1,0,10.4,CD)
for z in (3.3,6.9): g.quad((X0,Y-.05,z),(X1,Y-.05,z),(X1,Y-.05,z+.55),(X0,Y-.05,z+.55),CD,3); g.quad((X0,Y,z+.55),(X1,Y,z+.55),(X1,Y+7,z+.55),(X0,Y+7,z+.55),(.30,.33,.38))
for i in range(6):
    for j in range(8): xx=X0+2.0+j*4.35; sk(xx,xx+2.7,Y,14.0+i*2.62,15.6+i*2.62)
sk(-15,-13.6,Y,11.4,12.2); sk(2,3.4,Y,11.4,12.2)
stulp(X0+4,Y+1,X1-3,Y+5,T,T+1.6); cx=(X0+X1)/2+1.; a=np.linspace(0,np.pi,25); R,r=9.2,7.2
for p,q in zip(a[:-1],a[1:]):
    P=lambda t,k,y:(cx+k*np.cos(t),y,T+.8+k*np.sin(t)*.92); g.quad(P(p,r,Y-.3),P(p,R,Y-.3),P(q,R,Y-.3),P(q,r,Y-.3),CO,3); g.quad(P(p,R,Y-.3),P(q,R,Y-.3),P(q,R,Y+1.6),P(p,R,Y+1.6),SN); g.quad(P(p,r,Y-.3),P(q,r,Y-.3),P(q,r,Y+1.6),P(p,r,Y+1.6),CD,3)
stulp(cx-.45,Y-.3,cx+.45,Y+1.2,T,T+7.6,CO)
# žemė, tvora, žemi namai mastui
g.quad((-900,-300,0),(900,-300,0),(900,1500,0),(-900,1500,0),SN,5)
for p,q in (((-62,-52),(-18,-58)),((-8,-59),(52,-52)),((52,-52),(56,40)),((-62,-52),(-66,40))):
    p,q=np.array(p,float),np.array(q,float); n=int(np.hypot(*(q-p))//4)
    for i in range(n): u,v=p+(q-p)*i/n,p+(q-p)*(i+.94)/n; g.quad((*u,0),(*v,0),(*v,2.6),(*u,2.6),(.55,.55,.55),3); g.quad((*u,2.6),(*v,2.6),(*(v+[0,.3]),2.6),(*(u+[0,.3]),2.6),SN)
rg=np.random.default_rng(3); W=[(.62,.52,.40),(.55,.32,.26),(.70,.66,.58),(.50,.46,.42)]
for x,y,ax,L,w,h in ((-104,-34,(1,.25),22,11,6.5),(-120,2,(1,.1),20,11,7),(-92,34,(1,.05),24,11,7),(-130,40,(1,0),20,10,6),(-84,70,(1,0),30,12,8),(-124,84,(1,0),26,12,8),(-20,80,(1,0),30,12,8.5),(40,84,(1,0),26,12,8),(80,40,(.1,1),24,12,8),(84,2,(.1,1),22,11,7),(82,-34,(.2,1),20,11,7),(-88,-72,(1,-.15),20,11,6.5),(66,-74,(1,.2),18,10,6),(100,90,(1,0),28,12,8),(-160,60,(1,0),24,11,7),(-60,112,(1,0),34,12,8.5),(12,118,(1,0),30,12,8.5)):
    g.dvis((x,y),ax,L,w,0,h,h+w*.42,W[int(rg.integers(4))],SN,1,int(rg.integers(1e5)))
if __name__=='__main__':
    WW,HH,S=1376,768,3; pos=(-13,-148,36); cam=kamera(pos,0.,-8.5,62.5,WW*S,HH*S); cam[16]=WW*S/2+210*S; cam[17]=HH*S/2-14*S   # pastatas dešinėje, kairė laisva pavadinimui
    im,z=render(g,cam,WW*S,HH*S,fog=900); yy=np.linspace(0,1,HH*S)[:,None,None]; sky=np.float32([.085,.11,.155])*(1-yy)+np.float32([.23,.30,.40])*yy; im=np.where((z>1e8)[...,None],np.broadcast_to(sky,im.shape),im); zz=np.where(z>1e8,3000,z); e=np.zeros(z.shape,np.float32)
    for dx,dy in((2,0),(-2,0),(0,2),(0,-2)): n=np.roll(zz,(dy,dx),(0,1)); e=np.maximum(e,((zz-n)/n>.012).astype(np.float32))
    im=im*(1-.55*e)[...,None]; o=cv2.resize(im.astype(np.float32),(WW,HH),interpolation=cv2.INTER_AREA); o=(np.clip(o*.80,0,1)**.95*255)[...,::-1]; cv2.imwrite(D+'resp3d.png',o.astype(np.uint8))
