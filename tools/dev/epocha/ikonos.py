import numpy as np,cv2,sys
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/epocha/orig/i/'; Z='/home/claude/kauno-seseliai/zaidimas/img/i/'
F=dict(P='111 101 111 100 100',O='111 101 101 101 111',L='100 100 100 100 111',I='1 1 1 1 1',C='111 100 100 100 111',J='001 001 001 101 111',A='010 101 111 101 101',K='101 101 110 101 101',U='101 101 101 101 111',N='1001 1101 1011 1001 1001',S='111 100 111 001 111',T='111 010 010 010 010',M='10001 11011 10101 10001 10001',R='110 101 110 101 101',Ą='010 101 111 101 101 001',Ž='010 111 001 010 100 111')
def rasyk(a,t,pos,u,col,ang=0,gap=1):   # pos(s) -> (x,y) eilutės vidurio taškas pagal nueitą ilgį
    H,W=a.shape[:2]; S=4; m=np.zeros((H*S,W*S),np.uint8); w=sum(len(F[c].split()[0])+gap for c in t)-gap; s=-w/2
    for c in t:
        g=F[c].split(); y0=-1 if c=='Ž' else 0
        for j,r in enumerate(g):
            for i,b in enumerate(r):
                if b=='1':
                    q=[]
                    for dx,dy in ((0,0),(1,0),(1,1),(0,1)): x,y,an=pos((s+i+dx)*u); v=(j+dy+y0-2.5)*u; q.append(((x-np.sin(an)*v)*S,(y+np.cos(an)*v)*S))
                    cv2.fillConvexPoly(m,np.round(q).astype(int),255)
        s+=len(g[0])+gap
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)[...,None]/255.; a[...,:3]=a[...,:3]*(1-m)+np.array(col)*m
def valyk(a,poly,thr,r=9):
    m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(poly,int)],1); L=a[...,:3]@np.array([.3,.59,.11]); d=(m>0)&(L<thr); d=cv2.dilate(d.astype(np.uint8),np.ones((3,3)))&m; a[...,:3]=cv2.inpaint(np.clip(a[...,:3],0,255).astype(np.uint8),d,r,cv2.INPAINT_TELEA)
def L(n): return np.array(Image.open(D+n+'.webp').convert('RGBA')).astype(np.float32)
b=L('badge'); valyk(b,[(60,42),(78,36),(120,36),(138,42),(138,56),(120,52),(78,52),(60,56)],118); valyk(b,[(50,119),(60,126),(99,133),(138,126),(148,119),(147,133),(120,144),(78,144),(51,133)],118)
rasyk(b,'POLICIJA',lambda s:(99+s,44+(s/36)**2*5,s*.0077),2.45,(70,42,18)); rasyk(b,'KAUNAS',lambda s:(99+s,136-(s/43)**2*8,-s*.0087),3.,(70,42,18))
s=L('saskaita'); t=np.radians(28); valyk(s,[(116,36),(178,68),(174,75),(150,68),(148,74),(127,63),(130,56),(114,46)],150,5); valyk(s,[(66,106),(95,119),(92,127),(64,114)],150,5)
rasyk(s,'SĄSKAITA',lambda q:(145+q*np.cos(t),58+q*np.sin(t),t),2.05,(40,42,44)); rasyk(s,'SUMA',lambda q:(80+q*np.cos(t),116+q*np.sin(t),t),1.75,(40,42,44))
r=L('racija'); valyk(r,[(85,44),(143,44),(143,60),(85,60)],150,5); rasyk(r,'ŽURNAL',lambda q:(114+q,53,0),2.45,(96,88,76))
W=Image.new('RGB',(2000,700),(70,70,80))
for i,(n,o) in enumerate((('badge',b),('saskaita',s),('racija',r))):
    im=Image.fromarray(np.clip(o,0,255).round().astype(np.uint8),'RGBA'); q=im.resize((im.width*3,im.height*3),0); W.paste(q,(i*660,0),q)
    if '--save' in sys.argv: im.save(Z+n+'.webp','WEBP',quality=95,method=6,use_sharp_yuv=True,alpha_quality=100)
W.save('/tmp/ic.png')
