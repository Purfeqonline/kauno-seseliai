# Rotušė (bokštas rytiniame gale, į Vilniaus g.) ir Kauno pilis tokia, kokia buvo 1994 m. – nupiešta ant tikrų OpenStreetMap pamatų.
# Vaizdas iš viršaus, iš pietų: x – į rytus, y – į pietus, aukštis kyla į viršų. Matavimo vienetas – lapo pikselis.
import cv2, numpy as np
D='/home/claude/kauno-seseliai/tools/dev/orientyrai/'; Z=12
class Dr:
    def __init__(s,x0,y0,x1,y1): s.o=np.float32([x0,y0]); s.im=np.zeros((int((y1-y0)*Z),int((x1-x0)*Z),4),np.uint8)
    def P(s,p,z=0): return ((float(p[0])-s.o[0])*Z,(float(p[1])-z-s.o[1])*Z)
    def f(s,pts,c): cv2.fillPoly(s.im,[np.round(np.array(pts)).astype(np.int32)],(*[int(v) for v in c],255),cv2.LINE_8)
    def l(s,a,b,c,t): cv2.line(s.im,tuple(int(round(v)) for v in a),tuple(int(round(v)) for v in b),(*[int(v) for v in c],255),max(1,int(t*Z)))
    def siena(s,a,b,z0,z1,c,z1b=None): s.f([s.P(a,z0),s.P(b,z0),s.P(b,z1b if z1b is not None else z1),s.P(a,z1)],c)
    def langas(s,a,b,u,w,z0,h,c):  # langas sienoje a-b: centras u (0..1), plotis w px
        a,b=np.float32(a),np.float32(b); L=np.hypot(*(b-a)); d=(b-a)/L; m=a+(b-a)*u; s.siena(m-d*w/2,m+d*w/2,z0,z0+h,c)
LIT=(110,196,244); DK=(74,58,54)
def rotuse(M=1.10):
    # pamatas (C5 lapas): ilgoji ašis iš vakarų į rytus
    c=np.float32([603.5,136]); e=np.float32([28.5,11.2]); e/=np.hypot(*e); n=np.float32([-e[1],e[0]]); L,Wd=17.0*M,8.6*M; g=Dr(565,60,660,175); q=lambda u,v: c+e*u+n*v
    NW,SW,SE,NE=q(-L,-Wd),q(-L,Wd),q(L*.86,Wd),q(L*.86,-Wd); H=10.5; WS=(214,208,204); WE=(168,158,152); SN=(196,164,138); SN2=(166,136,112); TR=(238,234,232)
    g.siena(SW,SE,0,H,WS); g.siena(SE,NE,0,H,WE); g.siena(SW,SE,0,1.6,(170,160,154)); g.siena(SE,NE,0,1.6,(132,122,118)); g.siena(SW,SE,5.6,6.1,TR); g.siena(SW,SE,H-.9,H,TR)
    for i in range(9):
        u=(i+.7)/9.4; g.langas(SW,SE,u,1.35,2.2,2.6,LIT if i in(1,2,6) else DK); g.langas(SW,SE,u,1.35,6.7,2.4,LIT if i in(4,7) else DK)
        if i%2==0: g.langas(SW,SE,u+.052,.5,1.6,H-2.5,TR)
    # mansardinis apsnigtas stogas
    r1=[q(-L*.93,-Wd*.74),q(-L*.93,Wd*.74),q(L*.80,Wd*.74),q(L*.80,-Wd*.74)]; z1=H+4.6; r2=[q(-L*.66,0),q(L*.62,0)]; z2=H+7.2
    g.f([g.P(NW,H),g.P(NE,H),g.P(r1[3],z1),g.P(r1[0],z1)],SN2); g.f([g.P(SW,H),g.P(SE,H),g.P(r1[2],z1),g.P(r1[1],z1)],SN); g.f([g.P(NW,H),g.P(SW,H),g.P(r1[1],z1),g.P(r1[0],z1)],(182,152,128)); g.f([g.P(SE,H),g.P(NE,H),g.P(r1[3],z1),g.P(r1[2],z1)],SN2)
    g.f([g.P(r1[1],z1),g.P(r1[2],z1),g.P(r2[1],z2),g.P(r2[0],z2)],(212,182,156)); g.f([g.P(r1[0],z1),g.P(r1[3],z1),g.P(r2[1],z2),g.P(r2[0],z2)],(186,156,132)); g.f([g.P(r1[0],z1),g.P(r1[1],z1),g.P(r2[0],z2)],(196,166,140)); g.l(g.P(r1[1],z1),g.P(r1[2],z1),(150,122,102),.35)
    for u in (.2,.42,.64): # stoglangiai
        m=SW+(SE-SW)*u; g.siena(m-e*1.1,m+e*1.1,H+1.2,H+3.2,(150,136,128)); g.siena(m-e*.6,m+e*.6,H+1.5,H+2.7,LIT if u>.5 else DK)
    # bokštas rytiniame gale: 6 tarpsniai, siaurėjantys
    tc=q(L*.90,0); 
    def tar(hw,z0,z1,cs,ce,win=True,lit=False):
        a,b,d=tc-e*hw+n*hw,tc+e*hw+n*hw,tc+e*hw-n*hw; g.siena(a,b,z0,z1,cs); g.siena(b,d,z0,z1,ce)
        for p1,p2,cc in ((a,b,TR),(b,d,(192,182,176))): g.siena(p1,p2,z1-.8,z1,cc); g.siena(p1,p2,z0,z0+.5,cc)
        if win: g.langas(a,b,.5,hw*.62,z0+(z1-z0)*.22,(z1-z0)*.5,LIT if lit else DK); g.langas(b,d,.5,hw*.62,z0+(z1-z0)*.22,(z1-z0)*.5,LIT if lit else (56,44,42))
        t=[a,b,d,tc-e*hw-n*hw]; g.f([g.P(p,z1) for p in t],(224,196,170))
    tar(5.4,0,14.5,(228,222,218),(180,170,164),False)
    a,b,d=tc-e*5.4+n*5.4,tc+e*5.4+n*5.4,tc+e*5.4-n*5.4   # portalas į rytus (į Vilniaus gatvę)
    g.langas(b,d,.5,2.6,0,4.6,LIT); g.langas(b,d,.5,3.6,4.6,.9,TR); g.langas(b,d,.5,2.2,7.2,3.4,LIT)
    for u in(.28,.72): g.langas(a,b,u,1.5,2.2,3,DK); g.langas(a,b,u,1.5,7.4,3,LIT if u<.5 else DK)
    tar(4.3,14.5,21.5,(222,216,212),(172,162,156),True,False); tar(3.5,21.5,28,(226,220,216),(176,166,160),False)
    for p1,p2 in ((tc-e*3.5+n*3.5,tc+e*3.5+n*3.5),(tc+e*3.5+n*3.5,tc+e*3.5-n*3.5)):  # laikrodis
        m=(p1+p2)/2; X,Y=g.P(m,24.6); kk=abs(float(p2[0]-p1[0]))/7.0; cv2.ellipse(g.im,(int(X),int(Y)),(int(1.55*Z*kk),int(1.55*Z)),0,0,360,(60,50,48,255),-1); cv2.ellipse(g.im,(int(X),int(Y)),(int(1.1*Z*kk),int(1.1*Z)),0,0,360,(150,214,246,255),-1)
    tar(2.8,28,33.5,(222,216,212),(172,162,156),True,True); tar(2.0,33.5,37.8,(226,220,216),(176,166,160),True,False)
    X,Y=g.P(tc,37.8); w=1.9*Z; cv2.ellipse(g.im,(int(X),int(Y)),(int(w),int(2.6*Z)),0,180,360,(176,150,128,255),-1); cv2.ellipse(g.im,(int(X-w*.25),int(Y)),(int(w*.55),int(2.3*Z)),0,180,360,(214,186,160,255),-1); g.siena(tc-e*.8,tc+e*.8,40,42,(196,184,176)); g.f([g.P(tc-e*.8,42),g.P(tc+e*.8,42),g.P(tc,46.5)],(120,100,90)); g.l(g.P(tc,46),g.P(tc,49),(70,58,54),.5)
    return g
def pilis(M=1.18):
    # tikros liekanos C4 lape: bokštas ~(571,826), bastėjos lankas aplink jį iš PR, pietinė siena į vakarus iki keturkampio bokšto liekanų, rytinės sienos gabalas į šiaurę
    c=np.float32([571,826]); g=Dr(470,770,620,870); rg=np.random.default_rng(4); T=lambda p: c+(np.float32(p)-c)*M
    BR=[(64,78,132),(56,70,120),(72,86,142),(50,62,108)]; AK=[(104,108,122),(92,96,110),(112,116,130)]; SN=(200,170,144)
    def murai(a,b,h0,h1,th,cs,gal=.55,stog=0):  # suirusi siena: nelygus viršus, sniegas ant jo; stog – 1989 m. apsauginis stogelis
        a,b=T(a),T(b); L=np.hypot(*(b-a)); d=(b-a)/L; n=np.float32([-d[1],d[0]]); n=n if n[1]>0 else -n; N=max(3,int(L/1.6)); hs=np.interp(np.arange(N),[0,N-1],[h0,h1])+rg.uniform(-gal,gal,N)*np.interp(np.arange(N),[0,N-1],[h0,h1])*.5; hs=np.maximum(hs,.5)
        for i in range(N):
            p,q=a+(b-a)*i/N,a+(b-a)*(i+1)/N; h=hs[i]; col=cs[rg.integers(len(cs))]; g.siena(p+n*th/2,q+n*th/2,0,h,col); g.siena(p+n*th/2,q+n*th/2,0,h*.35,[v*.8 for v in AK[rg.integers(3)]]); g.f([g.P(p+n*th/2,h),g.P(q+n*th/2,h),g.P(q-n*th/2,h),g.P(p-n*th/2,h)],SN)
        if stog: g.f([g.P(a+n*(th/2+.6),h0+1),g.P(b+n*(th/2+.6),h1+1),g.P(b,h1+2.6),g.P(a,h0+2.6)],(176,148,126)); g.l(g.P(a+n*(th/2+.6),h0+1),g.P(b+n*(th/2+.6),h1+1),(60,54,56),.35)
    murai((499,796),(492,808),1.6,2.8,3,AK)
    murai((494,815),(530,819.5),3.4,5.6,3.0,BR+AK); murai((530,819.5),(562,824),7.0,9.4,3.2,BR,.25,1)
    b=[(486,808),(497,808),(498,820),(487,820)]; murai(b[0],b[1],2.2,2.6,2,AK); murai(b[1],b[2],2.6,2,2,AK); murai(b[3],b[2],3.6,2.4,2.4,BR+AK); murai(b[0],b[3],2,3.4,2,AK)
    # bastėja: storas plytinis lankas (užpakalinė dalis pirma, priekis – po bokšto)
    R=19.0*M/1.0; r0=R-3.4; ang=lambda t:np.float32([np.cos(t),np.sin(t)]); th=np.radians(np.linspace(-62,165,64)); hb=lambda t: 6.6+1.0*np.sin(t*5.1)+.6*np.sin(t*13+1)
    def lankas(rng_,out):
        for t0,t1 in zip(rng_[:-1],rng_[1:]):
            h=max(2.5,hb(t0)-(3 if t0>np.radians(140) or t0<np.radians(-45) else 0)); s0,s1=np.sin(t0),np.sin(t1); k=.80+.32*np.cos(t0-np.radians(120)); col=[min(255,v*k) for v in BR[rg.integers(4)]]
            if out: g.f([g.P(c+ang(t0)*R,0),g.P(c+ang(t1)*R,0),g.P(c+ang(t1)*R,h),g.P(c+ang(t0)*R,h)],col); g.f([g.P(c+ang(t0)*R,0),g.P(c+ang(t1)*R,0),g.P(c+ang(t1)*R,1.4),g.P(c+ang(t0)*R,1.4)],[v*.85 for v in AK[rg.integers(3)]])
            else: g.f([g.P(c+ang(t0)*r0,0),g.P(c+ang(t1)*r0,0),g.P(c+ang(t1)*r0,h),g.P(c+ang(t0)*r0,h)],[v*.62 for v in col])
            g.f([g.P(c+ang(t0)*r0,h),g.P(c+ang(t1)*r0,h),g.P(c+ang(t1)*R,h),g.P(c+ang(t0)*R,h)],SN)
    lankas(th[th<.02],False)
    # apvalus bokštas: žemesnis (be 2010 m. pristatytų dviejų aukštų), žemu apsaugos stogu
    r=8.2*M; Ht=16.0; X,Y=g.P(c); a=int(r*Z); bb=int(r*.62*Z)
    for zz in range(int(Ht*Z)):
        z=zz/Z; pl=int(z*1.25)%2; k=1-.10*pl; col=(58*k,72*k,124*k) if z>4.2 else ((100-8*pl),(104-8*pl),(118-8*pl)); 
        if z>Ht-2.2: col=tuple(v*.86 for v in col)
        cv2.ellipse(g.im,(int(X),int(Y-zz)),(a,bb),0,0,180,(*[int(v) for v in col],255),-1)
    m=g.im.copy(); xx=np.arange(m.shape[1])[None,:]; sh=np.clip(1.16-.52*((xx-(X-a*.35))/(a*1.25))**2*np.where(xx>X-a*.35,1,.8),.5,1.16); reg=np.zeros(m.shape[:2],bool); reg[int(Y-Ht*Z):int(Y+bb)+1,int(X-a):int(X+a)+1]=True; tm=np.zeros(m.shape[:2],np.uint8); cv2.rectangle(tm,(int(X-a),int(Y-Ht*Z)),(int(X+a),int(Y)),1,-1); cv2.ellipse(tm,(int(X),int(Y)),(a,bb),0,0,180,1,-1); s3=np.repeat(sh,m.shape[0],0)[...,None]; g.im[...,:3]=np.where(tm[...,None]>0,np.clip(m[...,:3]*s3,0,255),m[...,:3]).astype(np.uint8)
    for u,z,w,h in ((-.45,8.2,.95,2.4),(.1,9.4,.95,2.4),(.55,7.6,.9,2.2),(-.12,4.6,1.0,2.0)): x=X+u*a; y=Y+bb*np.sqrt(1-u*u)-z*Z; cv2.rectangle(g.im,(int(x-w*Z/2),int(y-h*Z)),(int(x+w*Z/2),int(y)),(34,28,34,255),-1)
    yt=Y-Ht*Z; cv2.ellipse(g.im,(int(X),int(yt)),(int(a*1.10),int(bb*1.10)),0,0,180,(52,46,50,255),-1); ap=(int(X),int(yt-9.0*Z)); L_=[(X-a*1.10,yt)]+[(X+a*1.10*np.cos(t),yt+bb*1.05*np.sin(t)-.4*Z) for t in np.linspace(np.pi,0,24)]+[(X+a*1.10,yt)]; g.f(L_+[ap],(186,156,132)); g.f([ap]+[(X+a*1.10*np.cos(t),yt+bb*1.05*np.sin(t)-.4*Z) for t in np.linspace(np.pi*.98,np.pi*.52,14)],(212,182,156))
    for t in np.radians((25,60,100,140)): g.l(ap,(X+a*1.08*np.cos(t),yt+bb*1.03*np.sin(t)-.4*Z),(150,124,106),.18)
    lankas(th[th>=0],True)
    return g
def issaugok(g,k):
    a=g.im[...,3]; x,y,w,h=cv2.boundingRect((a>0).astype(np.uint8)); s=cv2.resize(g.im[y:y+h,x:x+w],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); cv2.imwrite(D+f'sp_{k}.png',s); r=(float(g.o[0]+(x+w/2)/Z),float(g.o[1]+(y+h)/Z),w/Z); print(k,'cx,by,W =',[round(v,1) for v in r]); return r
if __name__=='__main__':
    rs=[issaugok(rotuse(),'rotuse'),issaugok(pilis(),'pilis')]; T=[]
    for k in('rotuse','pilis'):
        s=cv2.imread(D+f'sp_{k}.png',-1); a=s[...,3:]/255.; o=(s[...,:3]*a+np.array([150,120,98])*(1-a)).astype(np.uint8); q=min(1000/o.shape[1],900/o.shape[0]); o=cv2.resize(o,None,fx=q,fy=q); T.append(cv2.copyMakeBorder(o,0,900-o.shape[0] if o.shape[0]<900 else 0,0,20,cv2.BORDER_CONSTANT)[:900])
    cv2.imwrite('/tmp/zm/pp.png',np.hstack(T))
