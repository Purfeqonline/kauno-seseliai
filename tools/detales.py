#!/usr/bin/env python3
"""PASTABA: dirba su pikseliniais originalais (tools/pikseliai); po jo paleisti  python3 tools/raiska.py o
Scenų būsenos: ką paėmėte – dingsta, ką atrakinote – lieka atidaryta, ką užfiksavote – pažymėta numeriu.
Iš tools/dev/detales/*.png (perpieštos scenos) ir paprastų užtaisymų išpjauna tik pakitusias vietas → zaidimas/img/o/<scena>~<vardas>.webp
ir surašo jas į zaidimas/detales.js (GAME.ov: vieta ekrane 344×192 taškais). Taisyklės, kada ką rodyti, – assets.js (OV).
Pirmą kartą išsaugo pradines scenas į tools/dev/detales/in/ (jos keičiamos: uždarytas stalčius ir kt.)."""
import cv2, numpy as np, os, glob, json, subprocess, sys
from PIL import Image
T=os.path.dirname(os.path.abspath(__file__)); D=T+'/dev/detales/'; Z=os.path.dirname(T)+'/zaidimas/'; S=T+'/pikseliai/s/'; O=T+'/pikseliai/o/'; IN=D+'in/'
os.makedirs(IN,exist_ok=True); os.makedirs(O,exist_ok=True); W,H=688,384; OUT={}
def scena(k):  # pradinė scena (prieš šio įrankio pakeitimus)
    f=IN+k+'.png'
    if not os.path.exists(f): Image.open(S+k+'.webp').convert('RGB').save(f)
    return cv2.imread(f)
for _f in glob.glob(O+'*.webp'): os.remove(_f)
def dabar(k): return cv2.cvtColor(np.asarray(Image.open(S+k+'.webp').convert('RGB')),cv2.COLOR_RGB2BGR)
def irasyk(k,im): Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).save(S+k+'.webp','WEBP',quality=95,method=6,use_sharp_yuv=True)
def gen(k,base):  # perpiešta scena, sulyginta su pradine
    n=cv2.resize(cv2.imread(D+k+'.png'),(W,H),interpolation=cv2.INTER_AREA); g=[cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.5) for x in (base,n)]; M=np.eye(2,3,dtype=np.float32)
    try: _,M=cv2.findTransformECC(g[0],g[1],M,cv2.MOTION_AFFINE,(3,150,1e-6),None,5); d=max(np.abs((M-np.eye(2,3))@np.array([x,y,1])).max() for x in (0,W) for y in (0,H))
    except cv2.error: d=99
    return cv2.warpAffine(n,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) if .4<d<9 else n
def lopas(name,im,box,base,thr=14,pl=None,visa=False):  # im pakitusi vieta (box) → permatomas lopas
    x0,y0,x1,y1=box; m=np.zeros((H,W),np.uint8)
    if pl: cv2.fillPoly(m,[np.array(pl)],255)
    elif visa: m[y0:y1,x0:x1]=255
    else:
        df=np.abs(im.astype(int)-base).max(2); q=(cv2.GaussianBlur(df.astype(np.float32),(0,0),1.2)>thr).astype(np.uint8)*255; m[y0:y1,x0:x1]=q[y0:y1,x0:x1]; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(m); m=np.isin(l,[i for i in range(1,n) if s[i,4]>40]).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((5,5),np.uint8)); b=np.zeros_like(m); b[y0:y1,x0:x1]=255; m&=b
    a=cv2.GaussianBlur(m,(0,0),1.1); ys,xs=np.nonzero(a>3)
    if not len(ys): print('!! tuščia',name); return
    X0,Y0,X1,Y1=xs.min()//2*2,ys.min()//2*2,min(W,xs.max()//2*2+2),min(H,ys.max()//2*2+2)
    Image.fromarray(np.dstack([cv2.cvtColor(im,cv2.COLOR_BGR2RGB),a])[Y0:Y1,X0:X1]).save(O+name+'.webp','WEBP',quality=94,method=6,alpha_quality=100); OUT[name]=[int(X0)/2,int(Y0)/2,int(X1-X0)/2,int(Y1-Y0)/2]
def trink(im,pl,r=4,grud=True):  # daugiakampis užtaisomas aplinkos spalvomis
    m=np.zeros((H,W),np.uint8)
    for p in (pl if isinstance(pl[0][0],(list,tuple)) else [pl]): cv2.fillPoly(m,[np.array(p)],255)
    o=cv2.inpaint(im,m,r,cv2.INPAINT_TELEA)
    if grud: rng=np.random.default_rng(3); n=cv2.resize(rng.normal(0,1,(H//2,W//2,1)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)[...,None]*3.2; a=(m>0)[...,None]; o=np.where(a,np.clip(o+n,0,255),o).astype(np.uint8)
    return o
def rastas(im,pl,kampas=0,grud=2.5):  # užtaiso palei medžiagos raštą (lentos, stalviršis, sniegas): interpoliuoja išilgai duoto kampo
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pl)],255); c=tuple(float(v) for v in np.mean(pl,0)); R=cv2.getRotationMatrix2D(c,kampas,1); f=cv2.warpAffine(im,R,(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); q=cv2.dilate(cv2.warpAffine(m,R,(W,H),flags=cv2.INTER_NEAREST),np.ones((3,3),np.uint8))
    for y in np.unique(np.nonzero(q)[0]):
        xs=np.nonzero(q[y])[0]; a,b=xs[0],xs[-1]; l=f[y,max(0,a-5):a].mean(0) if a>5 else f[y,b+1]; r=f[y,b+1:b+6].mean(0); w=np.linspace(0,1,b-a+1)[:,None]; f[y,a:b+1]=l*(1-w)+r*w
    rng=np.random.default_rng(3); n=cv2.resize(rng.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)[...,None]*grud; f=np.clip(f+n*(q>0)[...,None],0,255); b=cv2.warpAffine(f,cv2.invertAffineTransform(R),(W,H),flags=cv2.INTER_NEAREST); a=(cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)),(0,0),.7)/255.)[...,None]; return (im*(1-a)+b*a).round().astype(np.uint8)
def perkelk(im,box,dx,dy,s=1.2):  # tiksli gretimo gabalo kopija minkštu kraštu
    x0,y0,x1,y1=box; o=im.copy().astype(np.float32); m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),s)[...,None]; sh=cv2.warpAffine(im,np.float32([[1,0,-dx],[0,1,-dy]]),(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return (o*(1-m)+sh*m).round().astype(np.uint8)
def gabalas(im,pl,dx,dy,s=1.0,flip=False,tonas=True):  # daugiakampis uždengiamas gabalu iš tos pačios scenos (dx, dy – iš kur)
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pl)],255); src=im
    if flip: xs=[p[0] for p in pl]; c=min(xs)+max(xs); X,Y=np.meshgrid(np.arange(W),np.arange(H)); src=cv2.remap(im,(c-X+dx).astype(np.float32),(Y+dy).astype(np.float32),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    else: src=cv2.warpAffine(im,np.float32([[1,0,-dx],[0,1,-dy]]),(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    src=src.astype(np.float32)
    if tonas: k=(cv2.dilate(m,np.ones((9,9),np.uint8))>0)&(m==0); src=src+np.clip(np.median(im[k].astype(np.float32),0)-np.median(src[k],0),-25,25)
    a=(cv2.GaussianBlur(m,(0,0),s)/255.)[...,None]; return np.clip(im*(1-a)+src*a,0,255).round().astype(np.uint8)
def salia(im,box,x):  # kiekviena eilutė užpildoma spalva iš stulpelio x (lygios sienos, šaldytuvo lentyna)
    o=im.copy(); x0,y0,x1,y1=box; o[y0:y1,x0:x1]=im[y0:y1,x:x+3].mean(1).round().astype(np.uint8)[:,None]; return o
def kopija(im,box,dx,dy):  # vieta uždengiama gretimu tos pačios medžiagos gabalu
    x0,y0,x1,y1=box; src=im[y0+dy:y1+dy,x0+dx:x1+dx].copy(); m=np.full(src.shape[:2],255,np.uint8); return cv2.seamlessClone(src,im,m,((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLONE)
FONT={'1':['010','110','010','010','111'],'2':['110','001','010','100','111'],'3':['110','001','010','001','110'],'4':['101','101','111','001','001']}
def zyme(name,im,x,y,d):  # geltonas įkalčio numeris (x, y – apačios vidurys), pritemdytas pagal scenos šviesą
    o=im.copy(); L=np.clip(im[max(0,y-26):y+8,max(0,x-24):x+24].mean()/110,.42,1.0); Y=np.float32([40,190,232])*L; K=np.float32([22,34,40])*L; w,h=16,20
    cv2.fillPoly(o,[np.array([(x-w//2-2,y),(x-w//2,y-h),(x+w//2,y-h),(x+w//2+2,y)])],tuple(float(v)*.45 for v in Y)); cv2.fillPoly(o,[np.array([(x-w//2,y-2),(x-w//2+2,y-h+2),(x+w//2-2,y-h+2),(x+w//2,y-2)])],tuple(map(float,Y)))
    for r,row in enumerate(FONT[d]):
        for c,v in enumerate(row):
            if v=='1': o[y-h+5+r*2:y-h+7+r*2,x-3+c*2:x-1+c*2]=K
    o[y:y+2,x-w//2-2:x+w//2+4]=(o[y:y+2,x-w//2-2:x+w//2+4]*.55).astype(np.uint8); lopas(name,o,(x-14,y-24,x+14,y+4),im,thr=3)
def pastel(im,pts,col): o=im.copy(); cv2.fillPoly(o,[np.array(pts)],tuple(map(float,col))); return o
def variantai(k): return [k]+[os.path.basename(f)[:-5] for f in sorted(glob.glob(S+k+'@*.webp'))]

sys.path.insert(0,T+'/dev/uzpildas'); import vietos as VT
def vieta(name,r,base): im,M=r; lopas(name,im,(0,0,W,H),base,pl=None) if not M.any() else lopas_m(name,im,M)
def lopas_m(name,im,M):  # lopas tiksliai pagal kaukę
    a=cv2.GaussianBlur(cv2.dilate(M,np.ones((3,3),np.uint8)),(0,0),.6); ys,xs=np.nonzero(a>3); X0,Y0,X1,Y1=xs.min()//2*2,ys.min()//2*2,min(W,xs.max()//2*2+2),min(H,ys.max()//2*2+2)
    Image.fromarray(np.dstack([cv2.cvtColor(im,cv2.COLOR_BGR2RGB),a])[Y0:Y1,X0:X1]).save(O+name+'.webp','WEBP',quality=94,method=6,alpha_quality=100); OUT[name]=[int(X0)/2,int(Y0)/2,int(X1-X0)/2,int(Y1-Y0)/2]
def tuscia(name): Image.new('RGBA',(2,2),(0,0,0,0)).save(O+name+'.webp','WEBP'); OUT[name]=[0,0,1,1]

# ——— bandomoji ———
b=scena('c0_desk'); g=gen('stalcius',b); uz=b.copy(); x0,y0,x1,y1=372,288,640,384; m=np.zeros((H,W),np.float32); m[300:384,376:640]=1; m=cv2.GaussianBlur(m,(0,0),2)[...,None]; uz=(b*(1-m)+g*m).round().astype(np.uint8); irasyk('c0_desk',uz)
atv=perkelk(b,(430,322,476,372),45,5); atv=rastas(atv,[(434,312),(470,316),(470,325),(434,321)],-6,1.5); lopas('c0_desk~stalcius',atv,(376,300,640,384),uz,thr=5)
vieta('c0_desk~sakute',VT.sakute(uz),uz)
b=scena('c0_breakroom'); f=trink(b,[(101,205),(130,205),(130,217),(101,218)],3,False); f[204:213,96:103]=(222,232,236); f[206:207,97:102]=(120,130,140); f[208:209,97:101]=(120,130,140); f[210:211,97:102]=(120,130,140); f[217:219,112:121]=(50,74,104); irasyk('c0_breakroom',f)
vieta('c0_breakroom~lekste',VT.lekste(f),f); zyme('c0_breakroom~zyme1',f,300,352,'1')
b=scena('c0_under'); vieta('c0_under~saga',VT.saga(b),b); zyme('c0_under~zyme2',b,176,326,'2')
# ——— 1 byla ———
b=scena('c1_room2'); r=pastel(b,[(398,352),(424,345),(432,355),(405,363)],(150,170,182)); r=pastel(r,[(398,352),(412,348),(419,359),(405,363)],(118,136,148)); cv2.line(r,(410,349),(417,360),(84,98,108),1); lopas('c1_room2~rastelis',r,(392,340,438,368),b,thr=5); zyme('c1_room2~zyme1',b,212,342,'1')
b=scena('c1_room3'); q=scena('c1_room3_b'); lopas('c1_room3~diplomatas',q,(384,196,590,366),b,pl=[(384,300),(392,284),(452,262),(480,196),(584,222),(552,356),(400,364)])
b=scena('c1_room3_b'); v=pastel(b,[(196,352),(214,346),(219,354),(201,360)],(104,120,128)); lopas('c1_room3_b~kortele',v,(190,342,224,364),b,thr=5); s=b.copy()
for x,y,c in [(286,366,1),(294,361,0),(301,369,1),(309,363,2),(316,371,0),(322,364,1),(297,375,2)]: cv2.fillPoly(s,[np.array([(x,y),(x+5,y-2),(x+7,y+2),(x+2,y+4)])],[(120,132,138),(84,98,110),(70,74,92)][c])
lopas('c1_room3_b~skiautes',s,(280,354,334,382),b,thr=5)
b=scena('c1_stage_b'); g=gen('scena',b); m=np.zeros((H,W),np.float32); m[205:330,505:660]=1; m=cv2.GaussianBlur(m,(0,0),3)[...,None]; irasyk('c1_stage_b',(b*(1-m)+g*m).round().astype(np.uint8))
b=scena('c1_crate_close'); irasyk('c1_crate_tuscia',gen('deze',b))
b=scena('c1_lobby'); g=gen('krepsys',b); m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array([(322,338),(338,322),(374,322),(388,344),(388,383),(324,383)])],1.); m=cv2.GaussianBlur(m,(0,0),1.6)[...,None]; irasyk('c1_lobby',(b*(1-m)+g*m).round().astype(np.uint8))
for k in variantai('c1_yard')+['c1_yard_b']: b=scena(k); tuscia(k+'~nuorukos') if 'naktis_slapia' in k else vieta(k+'~nuorukos',VT.nuorukos(b,k),b)
# ——— 2 byla ———
b=scena('c2_flat'); g=gen('uzrasai',b); lopas('c2_flat~uzrasai',g,(416,274,506,320),b); t=b.copy(); t[172:201,331:338]=(t[172:201,331:338]*.16).astype(np.uint8); lopas('c2_flat~knyga',t,(326,168,344,206),b,thr=5)
b=scena('c2_office'); g=gen('masinele',b); m=np.zeros((H,W),np.float32); m[196:276,88:196]=1; m=cv2.GaussianBlur(m,(0,0),2.2)[...,None]; n=(b*(1-m)+g*m).round().astype(np.uint8); irasyk('c2_office',n); q=gabalas(n,[(112,216),(158,216),(156,229),(120,229)],0,-28,.7,False,False); q=gabalas(q,[(112,203),(150,203),(156,217),(116,217)],0,-16,.7,False,False); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([(113,204),(148,204),(156,226),(124,227)])],255); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)),(0,0),.7)[...,None]/255.; q=(n*(1-m)+q*m).round().astype(np.uint8); lopas('c2_office~lapas',q,(108,200,162,231),n,thr=5)
b=scena('c2_archive'); lopas('c2_archive~zurnalas',gen('zurnalas',b),(424,284,590,352),b)
for k in variantai('c2_lake'):
    b=scena(k); vieta(k+'~salikas',VT.salikas(b,k[7:],scena('c2_lake')),b); L=np.clip(b[300:340,300:350].mean()/150,.35,1.1); s=b.copy(); rng=np.random.default_rng(5)
    for i in range(13): x,y=int(rng.integers(306,342)),int(rng.integers(312,330)); s[y:y+3,x:x+5]=np.clip(np.float32([[210,214,206],[168,150,128],[226,226,222]][i%3])*L*1.05,0,255); s[y+3:y+4,x+1:x+6]=(s[y+3:y+4,x+1:x+6]*.6).astype(np.uint8)
    lopas(k+'~skiautes',s,(300,308,352,336),b,thr=5)
    p=b.copy(); path=[(392,322),(378,316),(362,312),(346,307),(330,303),(314,300),(300,296)]
    for i,(x,y) in enumerate(path): yy=y+(4 if i%2 else -2); cv2.ellipse(p,(x,yy),(5,2),-14,0,360,tuple(float(c) for c in b[yy,x]*.55),-1)
    lopas(k+'~pedos',p,(286,286,404,332),b,thr=4); zyme(k+'~zyme1',b,352,302,'1')
for k in ('c2_basement','c2_basement_b'): b=scena(k); g=gen('puodelis',scena('c2_basement')); lopas(k+'~puodelis',g,(376,246,442,282),scena('c2_basement'),thr=16)
# ——— 3 byla ———
b0=scena('c3_garden'); g0=gen('kanistras',b0)
for k in variantai('c3_garden'):
    b=scena(k); PK=[(164,290),(170,250),(198,234),(248,234),(276,254),(282,300),(302,348),(252,366),(196,374),(170,332)]
    if k=='c3_garden': n=g0
    if k=='c3_garden': lopas(k+'~kanistras',n,(160,230,304,378),b,pl=PK); q=np.zeros((H,W),np.uint8); cv2.fillPoly(q,[np.array(PK)],255); a_=(cv2.GaussianBlur(q,(0,0),1.1)/255.)[...,None]; tuscias=(b0*(1-a_)+g0*a_).round().astype(np.uint8)
    else: vieta(k+'~kanistras',VT.kanistras(b,k[9:],b0,tuscias),b)
    s=b.copy(); L=np.clip(b[340:360,470:500].mean()/200,.62,1); s=pastel(s,[(468,346),(480,341),(484,348),(472,352)],np.float32([150,166,176])*L); lopas(k+'~skiautes',s,(462,336,490,356),b,thr=4); zyme(k+'~zyme1',b,556,300,'1')
b=scena('c3_shed_in'); vieta('c3_shed_in~pirstines',VT.pirstines(b),b)
b=scena('c3_living_burnt'); zyme('c3_living_burnt~zyme4',b,92,184,'4')
b=scena('c3_devoffice'); s=pastel(b,[(440,262),(468,256),(480,268),(450,275)],(30,50,70)); s=pastel(s,[(442,261),(467,256),(477,266),(451,272)],(42,66,90)); s=pastel(s,[(447,262),(466,258),(472,264),(452,269)],(92,112,122)); lopas('c3_devoffice~sutartis',s,(436,252,484,278),b,thr=5)
# ——— 4 byla ———
b=scena('c4_notary'); vieta('c4_notary~tabletes',VT.tabl(b),b); lopas('c4_notary~stalcius',gen('notaras_atv',b),(320,250,420,340),b)
b=scena('c4_notary_b'); vieta('c4_notary_b~tabletes',VT.tabl(b),b); lopas('c4_notary_b~stalcius',gen('notaras_uzd',b),(320,286,420,366),b,thr=9)
b=scena('c4_home'); vieta('c4_home~laiskai',VT.laiskai(b),b)
open(T+'/pikseliai/detales.js','w').write('/* sugeneruota tools/detales.py */\nGAME.ov = '+json.dumps(OUT,ensure_ascii=False)+';\n'); print(len(OUT),'lopų',sum(os.path.getsize(f) for f in glob.glob(O+'*'))//1024,'KB')
