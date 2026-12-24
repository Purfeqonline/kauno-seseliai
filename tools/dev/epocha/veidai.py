"""Nauji 1994 m. portretai (Karina, Vilma), Danguolės senovinė ausinė, figūros. --save įrašo į žaidimą."""
import sys,cv2,numpy as np,glob,os
from PIL import Image
G='/home/claude/kauno-seseliai/tools/dev/epocha/gen/'; O='/home/claude/kauno-seseliai/tools/dev/epocha/orig/'; Z='/home/claude/kauno-seseliai/zaidimas/img/'; SAVE='--save' in sys.argv
def put(a,f):
    im=Image.fromarray(np.clip(a,0,255).round().astype(np.uint8)); (os.makedirs(os.path.dirname(f),exist_ok=True)); im.save(f,'WEBP',quality=95,method=6,use_sharp_yuv=True,**(dict(alpha_quality=100,exact=False) if im.mode=='RGBA' else {}))
def rd(f,s=(442,592)): im=Image.open(f); return np.asarray((im.convert('RGBA') if im.mode=='RGBA' else im.convert('RGB')).resize(s,Image.LANCZOS)).astype(np.float32)
OUT=Z if SAVE else '/tmp/ep/'   # DĖMESIO: pc/ originalai saugomi tools/pikseliai/pc, po to – tools/raiska.py pc
yy,xx=np.mgrid[0:592,0:442]
def mirks(uzm,eyes,rx=33,ry=21):
    m=np.zeros((592,442),np.float32)
    for x,y in eyes: m=np.maximum(m,(((xx-x)/rx)**2+((yy-y)/ry)**2<=1).astype(np.float32))
    return m
S=[]
for n,M,calm,eyes in (('karina',('calm','happy','scared','nervous','angry'),'karina_calm',[(212,205),(295,204)]),('vilma',('calm','happy','smug','nervous','angry'),'vilma_calm_g',[(213,203),(300,203)])):
    U=rd(G+n+'_b.png'); C=rd(G+calm+'.png')
    for e in M:
        f=calm if e=='calm' else f'{n}_{e}'; a=rd(G+f+'.png')[...,:3]; al=rd(G+'cut/'+f+'.png')[...,3]
        al=np.where(al>150,255,np.where(al<60,0,al)); al[585:]=np.where(al[585:]>100,255,al[585:])
        put(a,OUT+f'p/{n}_{e}.webp'); put(np.dstack([a,al]),OUT+f'pc/{n}_{e}.webp')
        sh=cv2.phaseCorrelate(cv2.cvtColor(C.astype(np.uint8),cv2.COLOR_RGB2GRAY)[230:592].astype(np.float32),cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY)[230:592].astype(np.float32))[0]
        T=np.float32([[1,0,round(sh[0])],[0,1,round(sh[1])]]); u=cv2.warpAffine(U,T,(442,592),borderMode=cv2.BORDER_REPLICATE)
        big=1.22 if e=='scared' else 1.; m=mirks(u,[(x+round(sh[0]),y+round(sh[1])) for x,y in eyes],33*big,21*big)
        ring=(cv2.dilate(m,np.ones((9,9)))>0)&(m==0); k=np.median(a[ring],0)/np.maximum(np.median(u[ring],0),1); u=u*np.clip(k,.85,1.15)
        ms=cv2.GaussianBlur(m,(0,0),1.4)[...,None]; b=a*(1-ms)+u*ms; mb=(ms[...,0]>.03)
        put(np.dstack([b,mb*255.]),OUT+f'pc/{n}_{e}_b.webp'); S.append(np.hstack([a[80:330,110:400],b[80:330,110:400]])); print(n,e,np.round(sh,1))
# Danguolė: nauja ausinė perkeliama į visas nuotaikas
N=rd(G+'danguole_calm.png')[...,:3]; A0=rd(O+'danguole_calm.webp')[...,:3]; d=np.abs(N-A0).max(2); d[:300]=0
m=(cv2.GaussianBlur(d,(0,0),2)>12).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); n_,l,st,_=cv2.connectedComponentsWithStats(m); keep=np.zeros_like(m)
for i in range(1,n_):
    if st[i,4]>250: keep[l==i]=1
keep=cv2.dilate(keep,np.ones((5,5),np.uint8)); keep[:, 400:]=0; ms=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.2)[...,None]; print('ausinės plotas',keep.mean(),[int(v) for v in (np.where(keep)[1].min(),np.where(keep)[0].min(),np.where(keep)[1].max(),np.where(keep)[0].max())])
for f in sorted(glob.glob(O+'danguole_*.webp')):
    k=os.path.basename(f); a=rd(f)[...,:3]; o=a*(1-ms)+N*ms; put(o,OUT+'p/'+k); c=rd(O+'pc/'+k); put(np.dstack([c[...,:3]*(1-ms)+N*ms,c[...,3]]),OUT+'pc/'+k); S.append(np.hstack([o[250:500,100:390],o[250:500,100:390]]))
W=np.vstack([np.hstack(S[i:i+5]) for i in range(0,15,5)]); Image.fromarray(W.clip(0,255).astype(np.uint8)).save('/tmp/v.png'); print(W.shape)
