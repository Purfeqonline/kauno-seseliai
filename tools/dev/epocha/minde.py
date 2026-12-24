import cv2,numpy as np,glob,os,sys
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/epocha/orig/'; Z='/home/claude/kauno-seseliai/zaidimas/img/'
def tri(v,a,b): n=b-a; v=np.mod(v-a,2*n); return a+np.where(v<n,v,2*n-1-v)
KA=np.array([(152,322),(137,345),(116,368),(100,392),(100,430),(108,470),(120,540),(124,591),(226,591),(214,530),(200,480),(180,425),(163,395),(152,370),(150,340)])
DE=np.array([(312,455),(326,440),(348,428),(356,442),(366,465),(378,498),(390,560),(394,591),(328,591),(320,540),(314,490)])
def redag(A,alpha=None):
    a=A.astype(np.float32); H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; o=a.copy()
    for P,sl,c0,ty in ((KA,.19,170,(506,566)),(DE,.14,350,(505,560))):
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[P],1); g=a[...,1]-np.maximum(a[...,0],a[...,2]); lt=a.min(2)
        let=((lt>62)&(g<34)&(m>0)); let[:330]=0; rim=(a[...,0]>a[...,2]+38)&(m>0); teal=(a[...,2]>a[...,0]+28)&(a[...,1]>95)&(m>0)      # raidės; šviesos kraštelių neliesti
        let&=~rim&~teal; let[565:]=0; let=cv2.dilate(let.astype(np.uint8),np.ones((5,5)),iterations=1)>0; let&=(m>0)&~rim&~teal; let[566:]=0
        sy=tri(yy,*ty).astype(np.float32); sx=(xx+sl*(sy-yy)).astype(np.float32); src=cv2.remap(a,sx,sy,cv2.INTER_NEAREST)
        bad=(src[...,1]-np.maximum(src[...,0],src[...,2])<8); base=cv2.inpaint(np.clip(o,0,255).astype(np.uint8),let.astype(np.uint8),4,cv2.INPAINT_TELEA).astype(np.float32)
        s=np.where(bad[...,None],base,src); w=cv2.GaussianBlur(base,(0,0),5)/np.maximum(cv2.GaussianBlur(s,(0,0),5),8); s=s*np.clip(w,.75,1.2); o[let]=s[let]
        z=cv2.dilate(let.astype(np.uint8),np.ones((7,7)))>0; u=np.clip(o,0,255).astype(np.uint8); L0=o@np.array([.3,.59,.11],np.float32); bh=cv2.medianBlur(L0.astype(np.uint8),9).astype(np.float32)-L0
        cr=cv2.dilate((z&(np.abs(bh)>13)&(m>0)&~rim&~teal).astype(np.uint8),np.ones((3,3)))>0; cr&=(m>0)&~rim&~teal; md=np.dstack([cv2.medianBlur(u[...,c],9) for c in range(3)]).astype(np.float32); o[cr]=md[cr]*(1+.10*np.sin(yy[cr]*1.57+xx[cr]))[:,None]   # siūlės, likusios nuo raidžių
        # mezgėjos juostos: ta pati mezginio struktūra, tik baltais siūlais
        t=yy-.13*(xx-c0); st=np.zeros((H,W),bool)
        for b in (398,452,506): st|=(t>=b)&(t<b+21)
        L=o@np.array([.3,.59,.11],np.float32); st&=(m>0)&~rim&~teal&(g+0>-999); gr=(o[...,1]-np.maximum(o[...,0],o[...,2]))>1.5; st&=gr
        L=np.where(L>105,cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),7),L); k=np.clip((L-12)/62,0,1.0)[...,None]**.75; wh=np.array([166,178,158],np.float32)*k+np.array([10,16,16]); wh=np.round(wh/7)*7; o[st]=wh[st]
    # iš trijų juostelių – dvi
    lt=((a.min(2)>70)).astype(np.uint8); lt[:, 98:]=0; lt[:392]=0; n,l=cv2.connectedComponents(lt,connectivity=4); q=l[420:436,50]; q=q[q>0]
    if len(q):
        c=(l==np.bincount(q).argmax()); 
        if c.sum()<3500: o=np.where(cv2.dilate(c.astype(np.uint8),np.ones((3,3)))[...,None]>0,cv2.inpaint(np.clip(o,0,255).astype(np.uint8),cv2.dilate(c.astype(np.uint8),np.ones((5,5))),3,cv2.INPAINT_TELEA),o)
        else: print('juostelė susiliejus',c.sum())
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    W=[]
    for f in sorted(glob.glob(D+'minde_*.webp')):
        n=os.path.basename(f); A=np.array(Image.open(f).convert('RGB')); o=redag(A); d=(np.abs(o.astype(int)-A).max(2)>0); W.append(o[300:])
        if '--save' in sys.argv:
            C=np.array(Image.open(D+'pc/'+n).convert('RGBA')); C[...,:3]=np.where(d[...,None],o,C[...,:3]); kw=dict(quality=94,method=6,use_sharp_yuv=True)
            Image.fromarray(o).save(Z+'p/'+n,'WEBP',**kw); Image.fromarray(C,'RGBA').save(Z+'pc/'+n,'WEBP',alpha_quality=100,**kw)
    Image.fromarray(np.hstack(W[:3])).resize((442*3*2-600,int(292*(442*6-600)/1326)),0).save('/tmp/m5.png'); Image.fromarray(W[1]).resize((1768,1168),0).save('/tmp/mz.png')
