# Žinomi pastatai žemėlapyje: 1) švarus lapas be jų, 2) po jais esantys namai ištrinami, 3) pastatas pastatomas ant tuščio sklypo tikroje vietoje.
# python3 kirpti.py && python3 statyti.py
import cv2, numpy as np, sys, os, shutil
D='/home/claude/kauno-seseliai/tools/dev/orientyrai/'; IM='/home/claude/kauno-seseliai/zaidimas/img/s/'; M4='/home/claude/kauno-seseliai/tools/dev/assets/map4/'
os.chdir(M4); sys.path.insert(0,'.'); sys.argv=['x']
import fin_s2, lmedit
BK=D+'pries/'; os.makedirs(BK,exist_ok=True)
# (pastatas, lapas, [ištrinami plotai], žemės pavyzdys, x centras, y pagrindas, plotis)
V=[
('pilis','C4',[[(478,788),(500,788),(606,797),(604,828),(594,852),(550,854),(478,830)]],(530,800),531.8,848.5,123.5),
('rotuse','C4',[[(590,975),(597,966),(608,964),(624,972),(641,979),(655,984),(676,990),(692,990),(702,998),(706,1010),(694,1036),(676,1080),(636,1080),(603,1064),(562,1049),(567,1030)]],.80,604.5,1036.4,43.6),
('rotuse','C5',[[(597,97),(607,90),(660,107),(697,121),(701,131),(668,207),(661,214),(640,206),(632,190),(622,170),(616,152),(609,152),(606,170),(597,184),(585,180),(562,170),(561,162)],[(585,182),(600,164),(622,152),(622,197),(612,196),(600,190)],[(604,148),(620,148),(620,162),(604,162)],[(616,170),(640,178),(640,204),(616,200)]],.80,604.5,150.8,43.6),
('katedra','C4',[[(738,1004),(740,988),(747,966),(741,958),(741,936),(752,933),(778,933),(800,943),(797,964),(806,966),(808,980),(818,990),(818,1006),(808,1026),(797,1028)]],(836,1006),768,1008,61),
('katedra','C5',[[(738,112),(739,99),(752,72),(774,79),(773,58),(799,64),(799,78),(817,94),(822,110),(820,122),(806,139),(795,136)]],(740,85),773,132,62),
('karo','D4',[[(483,682),(497,676),(546,682),(547,739),(483,739)],[(549,698),(558,698),(558,734),(549,734)]],(565,715),514,747,56),
('romuva','D4',[[(708,905),(736,905),(734,958),(708,958)]],(690,930),722.4,955,36),
('romuva','D5',[[(711,21),(737,21),(736,73),(711,73)]],(695,45),722.4,69.5,36),
('britanika','D5',[[(832,166),(851,166),(858,171),(899,172),(899,268),(826,268),(829,205)]],(865,185),870,264,70),
('soboras','D4',[['ratas',1046,1005,28]],.96,1046,1032,42),
('soboras','D5',[['ratas',1045,121.5,28.5]],(1050,140),1045,148,42),
('respublika','D5',[[(733,407),(758,407),(772,436),(782,475),(782,506),(750,506),(742,470),(733,442)],[(723,424),(735,430),(765,462),(803,496),(800,520),(775,505),(723,452)]],(770,512),758,505,57),
('prisikelimo','D4',[[(763,458),(817,427),(831,447),(831,457),(782,489),(764,474)]],.93,795.5,485.5,62),
('hale','E5',[[(273,170),(337,164),(343,177),(368,179),(370,223),(341,227),(279,232)]],.97,311,227.5,64),
('hale','D5',[[(1848,173),(1909,167),(1919,172),(1919,227),(1849,233),(1843,228)]],(1835,195),1881,227.5,64),
('stotis','D6',[[(1577,287),(1640,229),(1652,222),(1670,242),(1671,252),(1658,270),(1600,323),(1577,311)]],(1570,290),1618,320,80),
('stotis','E6',[[(2,291),(60,236),(78,224),(94,228),(100,252),(83,272),(52,300),(38,309),(22,321),(2,311)]],(110,235),45,320,80),
('pazaislis','H7',[[(474,334),(499,322),(516,331),(517,362),(524,366),(524,392),(528,398),(531,423),(474,423)]],(460,380),500,421,42),
]
SN={}   # sniego spalva lape
import json as _js
_vt=_js.load(open('/home/claude/kauno-seseliai/tools/dev/senamiestis3d/vietos.json'))   # tikslios vietos iš 3D modelių
V=[(k,t,P,pv,*(_vt[k][t] if k in _vt else (cx,by,W))) for k,t,P,pv,cx,by,W in V]
V+=[('jezuitai','C5',[[(590,190),(597,178),(611,172),(620,172),(622,198),(634,204),(638,215),(623,251),(614,253),(580,242),(575,267),(557,261),(571,231)]],.62,*_vt['jezuitai']['C5']),
('jezuitai','C4',[[(586,1080),(592,1072),(612,1067),(644,1080)]],.62,*_vt['jezuitai']['C4'])]
def sniegas(a): f=a.reshape(-1,3).astype(np.float32); s=(f.mean(1)>120)&(f[:,0]>f[:,2]+25); return np.median(f[s],0)
def salinti(b,P,pv,rg):
    H,W=b.shape[:2]; m=np.zeros((H,W),np.uint8)
    for p in P:
        if p[0]=='ratas': cv2.circle(m,(int(p[1]*16),int(p[2]*16)),int(p[3]*16),1,-1,cv2.LINE_8,4)
        else: cv2.fillPoly(m,[np.array(p,np.int32)],1)
    x,y,w,h=cv2.boundingRect(m); X0,Y0,X1,Y1=max(0,x-45),max(0,y-45),min(W,x+w+45),min(H,y+h+45); c=b[Y0:Y1,X0:X1]; mm=m[Y0:Y1,X0:X1]
    ref=SN['x']*pv if isinstance(pv,float) else np.median(b[int(pv[1])-3:int(pv[1])+4,int(pv[0])-3:int(pv[0])+4].reshape(-1,3),0); ok=((np.abs(c-ref).max(2)<(18 if isinstance(pv,float) else 30))&(mm==0)).astype(np.float32); ok=cv2.erode(ok,np.ones((3,3),np.uint8))
    n=cv2.GaussianBlur(ok,(0,0),14)+1e-4; f=np.dstack([cv2.GaussianBlur(c[...,i]*ok,(0,0),14)+ref[i]*.02 for i in range(3)])/(n+.02)[...,None]
    g=cv2.GaussianBlur(rg.normal(0,1,mm.shape).astype(np.float32),(0,0),.9)*2.2+cv2.resize(rg.normal(0,1,(mm.shape[0]//5+1,mm.shape[1]//9+1)).astype(np.float32),(mm.shape[1],mm.shape[0]),interpolation=cv2.INTER_CUBIC)*1.6; f+=g[...,None]
    a=cv2.GaussianBlur(mm.astype(np.float32),(0,0),.7)[...,None]; b[Y0:Y1,X0:X1]=c*(1-a)+f*a
def ziedas(b,cx,cy,r0,r1):  # medžių uždengtas žiedinės gatvės lankas atkuriamas iš likusio žiedo
    yy,xx=np.mgrid[0:b.shape[0],0:b.shape[1]].astype(np.float32); R=np.hypot(xx-cx,yy-cy); A=np.degrees(np.arctan2(xx-cx,cy-yy)); z=(R>=r0)&(R<r1); cl=z&((np.abs(np.abs(A)-125)<22)|(np.abs(np.abs(A)-62)<10))
    ri=np.round(R*2).astype(int); pr={k:np.median(b[cl&(ri==k)],0) for k in np.unique(ri[cl])}
    for y,x in zip(*np.nonzero(z&(np.abs(A)<47))):
        if ri[y,x] in pr and not (abs(A[y,x])<9 and R[y,x]>r1-5): b[y,x]=pr[ri[y,x]]
GT={'C4':[[(741.5,812),(739,890)],[[(703,1006),(607,973),(592,977),(559,1053)],[(559,1053),(592,1068),(640,1088)],[(703,1006),(703,1018),(667,1099)]],5.0],
    'C5':[[(621,50),(610,80)],[[(703,121),(607,88),(592,92),(559,168)],[(559,168),(592,183),(667,214)]],4.5]}   # aikštės gatvės: iš kur imamas gatvės pjūvis, kur piešiama, pusė pločio
LE={'C4':[(600,990),(655,1003),(648,1062),(585,1052)],'C5':[(600,107),(655,121),(648,186),(583,166)]}   # aikštės žibintai
def gatves(b,t):
    (a,c),kl,hw=GT[t]; a,c=np.float32(a),np.float32(c); d=(c-a)/np.hypot(*(c-a)); n=np.float32([-d[1],d[0]]); ts=np.arange(-hw,hw+.01,.25); L=int(np.hypot(*(c-a))*2)
    P=np.array([[a+d*(i/2)+n*q for i in range(L)] for q in ts],np.float32); pr=np.median(cv2.remap(b,P[...,0],P[...,1],cv2.INTER_LINEAR),1); pr=(pr+pr[::-1])/2
    H,W=b.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); D=np.full((H,W),99,np.float32)
    for l in kl:
        for p,q in zip(l[:-1],l[1:]):
            p,q=np.float32(p),np.float32(q); e=q-p; u=np.clip(((xx-p[0])*e[0]+(yy-p[1])*e[1])/(e@e),0,1); D=np.minimum(D,np.hypot(xx-p[0]-u*e[0],yy-p[1]-u*e[1]))
    m=np.clip((hw-D)/.8,0,1)[...,None]; I=np.clip((D+hw)/.25,0,len(ts)-1).astype(int); b[:]=b*(1-m)+pr[I]*m
def zibintai(b,t):
    yy,xx=np.mgrid[0:b.shape[0],0:b.shape[1]].astype(np.float32)
    for x,y in LE[t]:
        g=np.exp(-(((xx-x)/11)**2+((yy-y)/7.5)**2))[...,None]; b+=g*np.float32([10,62,92])*.95; g=np.exp(-(((xx-x)/2.6)**2+((yy-y+8)/2.6)**2))[...,None]; b+=g*np.float32([60,120,140]); b[y-6:y+1,x]=b[y-6:y+1,x]*.45+np.float32([44,34,32])*.55; b[y-9:y-7,x:x+1]=(190,235,252)
SP={}
def sprite(k):
    if k not in SP:
        s=cv2.imread(D+(f'sp_{k}_rw.png' if os.path.exists(D+f'sp_{k}_rw.png') else f'sp_{k}.png'),cv2.IMREAD_UNCHANGED); x,y,w,h=cv2.boundingRect((s[...,3]>0).astype(np.uint8)); SP[k]=s[y:y+h,x:x+w]
    return SP[k]
GR=np.array([154,130,112],np.float32)       # sniegas pastatų piešiniuose
SV={'rotuse':(1.04,1.04,1.04),'pilis':(1.0,1.0,1.0),'katedra':(1.04,1.02,1.02),'jezuitai':(1.02,1.02,1.02),'prisikelimo':(.80,.84,.86),'romuva':(1.0,1.0,1.0),'hale':(.84,.84,.84),'britanika':(.88,.87,.88),'respublika':(.94,.93,.93),'soboras':(.98,.98,.98),'karo':(1.06,1.05,1.04)}
def deti(b,k,cx,by,W,sn,kn=.80):
    s=sprite(k); q=W/s.shape[1]; w,h=int(round(W)),int(round(s.shape[0]*q)); f=s.astype(np.float32); al=f[...,3:]/255; pm=cv2.resize(f[...,:3]*al,(w,h),interpolation=cv2.INTER_AREA); al=cv2.resize(al,(w,h),interpolation=cv2.INTER_AREA)[...,None]; c=pm/np.maximum(al,.02)
    c=np.clip(c+(.3 if k in('britanika','respublika') else .75)*(c-cv2.GaussianBlur(c,(0,0),1.0)),0,255); lit=np.clip((c[...,2]-c[...,0]-45)/40,0,1)*np.clip((c[...,2]-150)/50,0,1); lit=lit[...,None]
    g=np.clip(sn/GR,.8,1.45)*np.float32(SV.get(k,(1,1,1)))
    if k in('prisikelimo','romuva','hale'): g=np.clip(sn/np.float32([188,152,125]),.75,1.2)*np.float32(SV[k])
    d=c*g; ov=np.maximum(d-sn*1.12,0); d=d-ov*.7; c=np.clip(d*(1-lit)+np.minimum(c*1.05,[150,215,250])*lit*(.68 if k=='hale' else 1),0,255); al=np.clip((al-.25)/.5,0,1)
    X,Y=int(round(cx-w/2)),int(round(by-h)); P=3; H0,W0=b.shape[:2]; A=np.zeros((h+2*P,w+2*P),np.float32); A[P:-P,P:-P]=al[...,0]; C=np.zeros((h+2*P,w+2*P,3),np.float32); C[P:-P,P:-P]=c
    x0,y0,x1,y1=max(0,X-P),max(0,Y-P),min(W0,X+w+P),min(H0,Y+h+P); cut=lambda t:t[y0-Y+P:y1-Y+P,x0-X+P:x1-X+P]
    ol=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))); lo=np.zeros_like(A); lo[int(h*.62):]=1; sh=cv2.GaussianBlur(np.roll(cv2.dilate(A,np.ones((3,3),np.uint8))*lo,1,0),(0,0),1.3)
    r=b[y0:y1,x0:x1]; r*=1-.38*cut(sh)[...,None]; o=cut(ol)[...,None]; r[:]=r*(1-kn*o)+np.float32([44,32,30])*kn*o; a=cut(A)[...,None]; r[:]=r*(1-a)+cut(C)*a
    return (X,Y,w,h)
def svarus(t):
    b=open(IM+f'atlas_{t}.jpg','rb').read(); L=list(fin_s2.LM); fin_s2.LM[:]=[]; fin_s2.finish(t); fin_s2.LM[:]=L; c=cv2.imread(IM+f'atlas_{t}.jpg').astype(np.float32); open(IM+f'atlas_{t}.jpg','wb').write(b); return c
def lapas(t):
    if not os.path.exists(BK+f'atlas_{t}.jpg'): shutil.copy(IM+f'atlas_{t}.jpg',BK+f'atlas_{t}.jpg')
    b=svarus(t); e0=b.copy(); sn=sniegas(b[::3,::3]); SN['x']=sn; rg=np.random.default_rng(7)
    for k,s,P,pv,cx,by,W in V:
        if s!=t: continue
        if t=='H7':  # vienuolyno pietinio korpuso stogas ištisinis
            l,q=np.median(b[424:447,468:478],1),np.median(b[424:447,531:537],1); u=np.linspace(0,1,54)[None,:,None]; b[424:447,477:531]=l[:,None]*(1-u)+q[:,None]*u+rg.normal(0,2,(23,54,1))
            for x in (483,501,519): b[433:443,x-5:x+6]=b[433:443,535:546]
        salinti(b,P,pv,rg)
        if k=='soboras': ziedas(b,*( (1046,1005,27,40) if t=='D4' else (1045,121.5,28,40)))
        if k=='hale' and t=='E5': b[196:210,338:372]=b[196:210,372:373]
    if t in GT: gatves(b,t); zibintai(b,t)
    e=b.copy()
    for k,s,P,pv,cx,by,W in sorted(V,key=lambda v:v[5]):
        if s==t: deti(b,k,cx,by,W,sn)
    return e0,e,b.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    ts=sorted({v[1] for v in V}); R={t:lapas(t) for t in ts}; T=[]
    for t in ts: cv2.imwrite(IM+f'atlas_{t}.jpg',R[t][2],[cv2.IMWRITE_JPEG_QUALITY,90])
    for k,t,P,pv,cx,by,W in V:
        for i in (1,2): 
            a=cv2.copyMakeBorder(R[t][i].clip(0,255).astype(np.uint8),120,120,120,120,cv2.BORDER_CONSTANT); X,Y=int(cx)+120,int(by)+120; z=cv2.resize(a[Y-110:Y+30,X-75:X+75],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); cv2.putText(z,k+' '+t,(5,18),0,.6,(0,255,255),2); T.append(z)
    while len(T)%6: T.append(T[0]*0)
    v=np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]); cv2.imwrite('/tmp/zm/st1.jpg',v[:1260],[1,92]); cv2.imwrite('/tmp/zm/st2.jpg',v[1260:],[1,92])
