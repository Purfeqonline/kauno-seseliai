import cv2,numpy as np,glob,os,sys
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/epocha/orig/'; Z='/home/claude/kauno-seseliai/zaidimas/img/'
lum=lambda a:a[...,:3]@np.array([.3,.59,.11])
def f(n): return np.array(Image.open(D+f'f/{n}.webp').convert('RGBA')).astype(np.float32)
def save(a,p): Image.fromarray(np.clip(a,0,255).round().astype(np.uint8),'RGBA').save(p,'WEBP',quality=95,method=6,use_sharp_yuv=True,alpha_quality=100,exact=False) if a.shape[2]==4 else Image.fromarray(np.clip(a,0,255).round().astype(np.uint8)).save(p,'WEBP',quality=95,method=6,use_sharp_yuv=True)
def minde():
    a=f('minde'); o=a.copy()
    K=dict(l=[(47,18,21),(52,14,20),(56,13,20),(62,12.6,20),(70,12,19.4),(80,11,18.6),(93,9.5,18.5)],r=[(33,41,44),(38,41,48),(42,40.5,48.5),(46,39,48.5),(50,37.5,47),(54,35.5,46),(60,33,45),(64,32,45),(70,31,44),(80,29.6,43),(94,28,43)])
    wr=[(0,150),(.2,196),(.5,190),(.75,200),(1,168)]; gr=[(0,.62),(.15,1),(.35,.72),(.5,1.02),(.7,.95),(.9,.8),(1,.6)]
    for s,P in K.items():
        ys,xl,xr=np.array(P,float).T
        for y in range(int(ys[0]),int(ys[-1])+1):
            l,r=np.interp(y,ys,xl),np.interp(y,ys,xr)
            for x in range(int(round(l)),int(round(r))+1):
                if a[y,x,3]<10: continue
                u=np.clip((x-l)/(r-l),0,1); t=y+(.16*(x-l) if s=='r' else .1*(x-l))+(0 if s=='r' else 4); w=(t-35)%11<4
                n=1+.06*(((x*7+y*13)%5)-2)/2
                o[y,x,:3]=(np.array([.95,1.,.90])*np.interp(u,*zip(*wr))*n if w else np.array([30,66,54])*np.interp(u,*zip(*gr))*n)
        # tamsus kraštelis apačioje – kutai
    for (x0,x1,y0,y1) in ((48,74,39,101),(46,62,118,214)):   # iš trijų juostelių – dvi
        m=np.zeros(a.shape[:2],np.uint8); m[y0:y1,x0:x1]=(lum(a)[y0:y1,x0:x1]>72)&(a[y0:y1,x0:x1,3]>10); m[:64,:53]=0; c=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); dt=cv2.distanceTransform(c,cv2.DIST_L2,3); q=(dt>=1.9)&(m>0); o[q,:3]=np.array([26,29,33])
        q=(dt>0)&(dt<1.3)&(c>0); o[q,:3]=np.array([150,152,142])*.96
        if y0>100:   # kelnėse – vienas lampasas
            for y in range(y0,y1):
                X=np.where(c[y]>0)[0]
                if len(X): o[y,X[0]:X[-1]+1,:3]=np.array([26,29,33]); X=X[-3:-1] if len(X)>3 else X[:1]; o[y,X,:3]=np.array([150,152,142])*(.9 if y%4 else .78)
    return o
def lukas():
    a=f('lukas'); o=a.copy(); o[65:70,45:49,:3]=a[65:70,40:44,:3]; return o
def vilma():
    a=f('vilma'); o=a.copy(); o[64:73,53:60,3]=0
    for y in range(65,71): o[y,49:53,:3]=a[y,45:49,:3]
    return o
def karina():
    a=f('karina'); o=a.copy(); L=lum(a); m=np.zeros(L.shape,bool); m[205:236]=True; m&=(L>52)&(a[...,3]>10); k=np.clip((L-60)/170,0,1)[...,None]; o[...,:3]=np.where(m[...,None],np.array([24,19,18])+k**1.6*np.array([74,56,48]),o[...,:3]); return o
def mantas():
    a=f('mantas'); o=a.copy()
    for (y0,y1,x0,x1) in ((160,180,20,36),(157,180,58,70)): b=cv2.GaussianBlur(a[...,:3],(0,0),4); s=o[y0:y1,x0:x1]; k=np.minimum(1,(b[y0:y1,x0:x1].mean(2,keepdims=True)*.9)/np.maximum(s[...,:3].mean(2,keepdims=True),1)); s[...,:3]*=k
    return o
def lukas_p(A):
    a=A.astype(np.float32); o=a.copy(); yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
    # atmintukas (tokių 1994 m. nebuvo) -> džemperio audinys, o ant grandinėlės – mažas metalinis žetonas
    x0=282+(yy-524)*.16; r=((yy>=524)&(yy<586)&(xx>=x0+np.where(yy>563,3,0))&(xx<=316)); src=316+(xx*5+yy*3)%9; o[r]=a[np.clip(yy,524,586)[r],src[r]]; br=(yy>=523)&(yy<588)&(xx>=276)&(xx<=300)&(a[...,0]>a[...,2]+3)&(a.max(2)>24); o[br]=np.array([13,21,29]); o[522:530,293:296]=np.array([96,92,72])
    cx=295+(yy-540)*.05; cy=540.; w,h=7.6,11.5; q=np.maximum(np.abs(xx-cx)-w+6,0)**2+np.maximum(np.abs(yy-cy)-h+6,0)**2; ins=(q<=36)&(np.abs(xx-cx)<=w)&(np.abs(yy-cy)<=h)
    out=cv2.dilate(ins.astype(np.uint8),np.ones((3,3)))>0; o[out]=np.array([9,14,20]); u=(xx-cx)/w; c=np.array([84,88,82])*(1.0-.28*u[...,None]); c=np.where(((u<-.72)|(yy<cy-h+1.5))[...,None],c*1.32,c); c=np.where(((u>.75)|(yy>cy+h-1.5))[...,None],c*.62,c)
    for k,n in ((0,5),(4,4)): l=(yy==int(cy+k))&(np.abs(xx-cx)<n); c=np.where(l[...,None],c*.74,c)   # iškalti ženklai
    o[ins]=np.round(c/7)[ins]*7; hole=(np.abs(xx-cx)<=1)&(np.abs(yy-(cy-h+4))<=1); o[hole]=np.array([12,16,22])
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    R=dict(minde=minde(),lukas=lukas(),vilma=vilma(),karina=karina(),mantas=mantas())
    W=Image.new('RGB',(2100,1200),(120,120,130)); x=0
    for n,o in R.items():
        for q in (f(n),o): im=Image.fromarray(np.clip(o if q is o else q,0,255).round().astype(np.uint8),'RGBA'); im=im.resize((im.width*2,im.height*2) if q is not o else (im.width*4,im.height*4),0); W.paste(im,(x,10),im); x+=im.width-10
        if '--save' in sys.argv: save(o,Z+f'f/{n}.webp')
    W.save('/tmp/fig.png')
    for g in sorted(glob.glob(D+'lukas_*.webp')):
        n=os.path.basename(g); A=np.array(Image.open(g).convert('RGB')); o=lukas_p(A)
        if n=='lukas_calm.webp': Image.fromarray(np.hstack([A,o])[360:]).crop((642,100,842,232)).resize((1400,924),0).save('/tmp/g3.png')
        if '--save' in sys.argv:
            d=(np.abs(o.astype(int)-A).max(2)>0); C=np.array(Image.open(D+'pc/'+n).convert('RGBA')); C[...,:3]=np.where(d[...,None],o,C[...,:3]); save(o,Z+'p/'+n); save(C,Z+'pc/'+n)
