"""Paimtų daiktų vietos: kiekviena atkurta dalimis (lentos su siūlėmis, stalo briauna, šaldytuvo lentyna, sniego įduba). Kviečia tools/detales.py."""
from uzpildas import *
S=(384,688)
def sakute(b):
    M=daugk(S,[(505,299),(506,293),(514,290),(524,287),(536,282),(547,282),(555,279),(562,275),(568,273),(577,276),(577,283),(579,289),(568,295),(566,299),(553,301),(530,302),(508,302)]); z=M==0; G=grudas(*S,6,2,4,1.8)
    o,z=isilgai(b,z,[[(495,250),(590,250),(590,320),(495,320)]],(1,-.1),G,n=3); return o,M
def lekste(b):
    M=dezes(S,(94,202,106,218),(94,209,142,221)); f=b.astype(np.float32); o=f.copy(); T=f[197:202].mean(0); G=grudas(*S,4,2,5,.7)
    l,r=f[202:217,91:94].mean(1)-T[91:94].mean(0),f[202:217,142:146].mean(1)-T[142:146].mean(0)
    for y in range(202,217):
        for x in range(94,142):
            if M[y,x]: t=(x-94)/48; k=min(1,(y-199)/9); o[y,x]=T[x]+(l[y-202]*(1-t)+r[y-202]*t)*k+G[y,x]
    L,R=b[217:221,91:94].mean(1),b[217:221,142:146].mean(1)
    for x in range(94,142): t=(x-94)/48; o[217:221,x]=L*(1-t)+R*t
    return np.clip(o,0,255).round().astype(np.uint8),M
def saga(b):
    M=np.zeros(S,np.uint8); cv2.ellipse(M,(406,274),(24,22),0,0,360,255,-1); cv2.ellipse(M,(415,281),(17,14),0,0,360,255,-1); z=M==0
    br=(b[...,2]>b[...,0]*1.36); br=cv2.dilate(br.astype(np.uint8),np.ones((3,3),np.uint8))>0; zz=z&~br; cz=br&(M>0)
    G=grudas(*S,2,2,7,4.5); o,_=isilgai(b,zz,[[(380,250),(440,250),(440,300),(380,300)]],(1,0),None,n=7); o[M==0]=b[M==0]; o=o.astype(np.float32); y0=o.mean(2); bl=(M>0)&(o[...,2]>o[...,0]*1.34); o[bl]=np.float32([138,164,174])
    sv=np.float32([148,176,186]); 
    # stati plytelių siūlė: nuo (396,250) iki (411,296)
    for y in range(250,300):
        c=397+(y-250)*.30; 
        for x in range(int(c-5),int(c+6)):
            if M[y,x]: t=min(1,(5.5-abs(x-c))/2); o[y,x]=o[y,x]*(1-.8*t)+np.float32([118,142,150])*.8*t
    n=G+grudas(*S,5,3,9,2.5); o[M>0]=(o+n)[M>0]; o[cz&(b[...,2].astype(int)-b[...,0]>50)&(np.hypot(np.mgrid[:384,:688][1]-406,np.mgrid[:384,:688][0]-274)>19)]=b[cz&(b[...,2].astype(int)-b[...,0]>50)&(np.hypot(np.mgrid[:384,:688][1]-406,np.mgrid[:384,:688][0]-274)>19)]; return np.clip(o,0,255).round().astype(np.uint8),M
def pirstines(b):
    M=daugk(S,[(449,333),(449,327),(455,321),(472,319),(490,317),(500,313),(508,316),(515,322),(518,328),(526,326),(533,323),(545,330),(551,337),(546,345),(534,351),(520,361),(510,364),(500,363),(488,361),(482,352),(480,348),(470,346),(460,348),(450,342)]); z=M==0
    L=[[(438,384),(441,350),(444,313)],[(466,300),(467,330),(469,350),(471,384)],[(491,300),(493,325),(499,358),(506,384)],[(516,300),(523,326),(531,352),(540,384)],[(535,296),(552,335),(566,365)]]
    o=b.copy(); zo=z.copy(); xx=np.mgrid[:384,:688][1]; yy=np.mgrid[:384,:688][0]
    X=lambda l,y:np.interp(y,[p[1] for p in sorted(l,key=lambda p:p[1])],[p[0] for p in sorted(l,key=lambda p:p[1])])
    ln=np.zeros(S,np.uint8)
    for l in L: cv2.polylines(ln,[np.array(l,np.int32)],False,255,3)
    for i,c0 in enumerate((426,424,423,424)):
        xa,xb=X(L[i],yy[:,0])[:,None],X(L[i+1],yy[:,0])[:,None]
        for h in range(2):
            md=(xa+xb)/2; q=((xx>=xa)&(xx<md)) if h==0 else ((xx>=md)&(xx<=xb)); c=(xa if h==0 else md)[338,0]; q=q&(yy>300); o,zo=lygink(o,zo,q.astype(np.uint8),(int(c0-c-(0 if h==0 else 1)),0),(q&(ln==0)).astype(np.uint8))
    o,zo=lygink(o,zo,(M>0).astype(np.uint8))
    dk=np.float32([22,20,15])
    for l in L[1:4]: o=linija(o,M,l,dk,1,.95); o=linija(o,M,[(x+1,y) for x,y in l],dk,1,.55)
    return o,M
def tabl(b,x=0):
    M=daugk(S,[(282,266),(285,262),(292,259),(300,256),(310,257),(314,261),(312,265),(304,268),(297,271),(289,270),(283,268)]); z=M==0; o,z=isilgai(b,z,[[(278,252),(318,252),(318,274),(278,274)]],(1,-.12),grudas(*S,4,1,5,1.6),n=3); return o,M
def laiskai(b):
    M=daugk(S,[(392,250),(402,249),(410,246),(421,247),(442,250),(444,258),(444,271),(430,274),(420,276),(408,274),(392,270)]); z=M==0; o=b.copy(); f=b.astype(np.float32); H=lambda x:268.5-(x-368)*.115
    for y in range(244,278):
        for x in range(390,446):
            if not M[y,x] or y>=H(x): continue
            if x>=427: c=f[y,446+(x%3)] if y>=250 else f[y-8,x]; c=c*(.9 if x>429 else .55)
            elif x>=410: c=f[238+(y%6),x]*(.96 if y<256 else .85)
            else: c=f[y,x-19]*np.clip((411-x)/9,.45,1)
            o[y,x]=np.clip(c,0,255)
    st=daugk(S,[(386,H(386)),(450,H(450)),(450,280),(386,280)]); o,z2=isilgai(o,z|((M>0)&(st==0)),[[(386,int(H(386))),(450,int(H(450))),(450,280),(386,280)]],(1,-.06),grudas(*S,7,1,13,3.5),n=4)
    for x in range(392,445): y=int(round(H(x))); 
    e=[(x,int(round(H(x)))) for x in range(388,448)]; o=linija(o,M,e,o[262,447].astype(np.float32)*.8,1,.5); o=linija(o,M,[(x,y-1) for x,y in e],np.float32([14,13,16]),1,.7)
    return o,M
def salikas(b,v,diena=None):
    pls={'':[(231,266),(237,262),(247,260),(259,259),(260,254),(264,251),(272,249),(278,252),(283,258),(283,264),(278,268),(262,268),(250,273),(241,273)],'s':[(237,262),(246,263),(257,257),(262,252),(270,251),(282,255),(283,263),(277,267),(270,265),(262,266),(252,270),(249,273),(243,272),(241,268)]}
    M=daugk(S,pls['s' if 'sauleta' in v else '']); src=daugk(S,[(222,244),(250,245),(262,249),(290,256),(304,259),(316,262),(330,290),(300,292),(281,290),(278,271),(266,270),(264,279),(230,263)])
    if v=='@naktis':  # naktinė scena – ta pati prieplauka kitoje šviesoje: raštas iš dienos, šviesa iš nakties
        d=diena; dm=salikas(d,'')[0].astype(np.float32); K=(src>0)&(cv2.dilate(M,np.ones((41,41),np.uint8))>0)&(cv2.dilate(M,np.ones((3,3),np.uint8))==0); w=K.astype(np.float32); bl=lambda q:cv2.GaussianBlur(q,(0,0),7)
        sh=((b.astype(np.float32)-bl(b*w[...,None])/np.maximum(bl(w),1e-3)[...,None])); g=bl(b*w[...,None])/np.maximum(bl(dm*w[...,None]),1e-3); o=b.copy(); q=np.clip(dm*g*(1+0*sh)+grudas(*S,2,1,8,7),0,255); o[M>0]=q[M>0].round(); return o,M
    return uzpildyk(b,M,src,r=3,levels=3,it=(14,10,8),lam=.6),M
def nuorukos(b,v):
    if 'naktis_slapia' in v: return b.copy(),np.zeros(S,np.uint8)
    M=dezes(S,(610,343,624,352),(619,340,628,352),(638,340,646,350),(607,350,623,360),(625,343,635,352),(633,343,645,354),(632,352,648,361),(620,354,634,363)); 
    if 'diena_slapia' in v: return uzpildyk(b,cv2.dilate(M,np.ones((3,3),np.uint8)),dezes(S,(560,342,688,384)),levels=3),cv2.dilate(M,np.ones((3,3),np.uint8))
    o,_=lygink(b,M==0,[[(600,335),(655,335),(655,370),(600,370)]],None,None,grudas(*S,4,2,6,1.8)); return o,M
def kanistras(b,v,b0,g0):
    """sniego įduba perkeliama iš dieninio varianto į kitą apšvietimą"""
    E=np.zeros(S,np.uint8); cv2.ellipse(E,(237,345),(56,26),0,0,360,255,-1); K2=daugk(S,[(170,302),(170,282),(186,266),(198,256),(222,246),(254,245),(264,254),(270,294),(275,306),(285,324),(291,344),(266,352),(254,365),(214,369),(188,363),(178,332)])|E; K=daugk(S,[(168,292),(170,250),(194,234),(250,234),(278,254),(284,300),(306,346),(296,372),(230,378),(186,372),(170,336)]); fb,f0,fg=[x.astype(np.float32) for x in(b,b0,g0)]
    if v=='@naktis':
        zin=cv2.dilate(K,np.ones((5,5),np.uint8))==0; r=np.zeros_like(b); R=np.clip(cv2.GaussianBlur(fb,(0,0),3)/np.maximum(cv2.GaussianBlur(f0,(0,0),3),1)*255,0,255).astype(np.uint8); r,_=lygink(R,zin,(cv2.dilate(K,np.ones((5,5),np.uint8))>0)); r=cv2.GaussianBlur(r.astype(np.float32),(0,0),2)/255
        o=np.clip(fg*r+grudas(*S,3,1,3,.6),0,255); return np.where(K[...,None]>0,o,fb).round().astype(np.uint8),K
    K=K2
    if v=='@diena_sauleta':
        rng=np.random.default_rng(4); wt=np.float32(np.median(b[290:312,290:340][b[290:312,290:340].min(2)>225],0)); bl=np.float32(np.median(b[262:272,300:320].reshape(-1,3),0)); o=fb.copy(); m=K>0
        sv=(b.min(2)>205)&(cv2.dilate(K,np.ones((3,3),np.uint8))==0); w,_=lygink(b,cv2.dilate(K,np.ones((3,3),np.uint8))==0,(cv2.dilate(K,np.ones((3,3),np.uint8))>0),None,sv.astype(np.uint8)); wt=w.astype(np.float32); o[m]=(wt+grudas(*S,3,1,5,1.4))[m]
        # mėlynas šešėlis viršuje: riba nuo (226,247) iki (272,264)
        q=daugk(S,[(220,240),(221,247),(236,250),(250,257),(262,261),(274,266),(290,266),(290,230)])>0; o[q&m]=(bl+grudas(*S,2,1,6,3))[q&m]
        U=K.copy()
        for l in ([(196,248),(214,256),(236,268),(262,278),(290,288)],[(190,254),(214,265),(244,280),(270,292),(296,312)],[(186,262),(206,276),(226,286),(248,300),(284,316)],[(214,265),(222,280),(236,294)],[(236,268),(254,284),(262,298)],[(174,268),(182,284),(190,300)]):
            t=linija(np.clip(o,0,255).astype(np.uint8),U,l,bl*1.03,2,.92); o=t.astype(np.float32)
        # apačia: ankstesnis šešėlis (tvora) tęsiasi, ant jo – įduba
        q=daugk(S,[(190,362),(214,352),(240,345),(286,344),(312,372),(312,384),(214,384),(206,372)])>0; o[q&m]=(bl+grudas(*S,2,1,6,3))[q&m]
        g=fg.mean(2); e=(E>0)&m; t=np.clip((g-150)/(214-150),0,1)[...,None]; dn=bl*.80; c=np.where(t>.5,bl*(1-(t-.5)*2)+wt*(t-.5)*2,dn*(1-t*2)+bl*t*2); o[e]=(c+grudas(*S,2,1,7,2))[e]
        return np.clip(o,0,255).round().astype(np.uint8),K
    src=daugk(S,[(130,232),(320,232),(420,262),(520,300),(520,376),(120,376),(120,300)]); 
    return uzpildyk(b,K,src,levels=4,it=(14,10,8,6),lam=.35,seed=3),K
