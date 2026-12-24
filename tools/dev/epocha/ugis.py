"""Naujos visu ūgiu figūros (žalias fonas -> f/*.webp, 236 px aukščio). --save"""
import sys,cv2,numpy as np,os
from PIL import Image,ImageFilter
G='/home/claude/kauno-seseliai/tools/dev/epocha/gen/'; Z='/home/claude/kauno-seseliai/zaidimas/img/f/'; HF=236; W=Image.new('RGB',(1500,960),(120,120,130)); x0=0
for src,n in (('f_karina','karina'),('f_vilma','vilma'),('f_benas','benas'),('f_benas_stovi','benas_stovi'),('f_adriana','adriana')):
    a=np.asarray(Image.open(G+src+'.png').convert('RGB')).astype(np.float32); bgc=np.median(a[:30].reshape(-1,3),0); d=np.abs(a-bgc).max(2); R,Gc,B=a[...,0],a[...,1],a[...,2]; gx=Gc-np.maximum(R,B); g0=bgc[1]-max(bgc[0],bgc[2])
    al=np.clip(1-(gx-g0*.18)/(g0*.35),0,1); al[d<26]=0
    if src=='f_benas':   # putos bokale nuo žalio fono – vėl baltos
        by,bx=np.mgrid[0:a.shape[0],0:a.shape[1]]; H_,W_=a.shape[:2]; m=(bx>112)&(bx<150)&(by>200)&(by<262)&(gx>8); L=a.mean(2); a[m]=np.stack([L[m]*1.05+30,L[m]*1.02+24,L[m]*.9+14],1); al[(bx>114)&(bx<147)&(by>203)&(by<260)]=1; gx=np.where(m,0,gx)
    if src=='f_benas_stovi': al[:, :63]=0; yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; al[(yy>225)&(yy<300)&(xx<66)]=0
    if src=='f_karina':   # popierinis puodelis -> termoso dangtelis
        yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; m=(xx>252)&(xx<286)&(yy>150)&(yy<186)&(np.abs(R-B)<26)&(np.abs(R-Gc)<20)&(al>.5); L=a.mean(2,keepdims=True); a=np.where(m[...,None],L*np.array([.62,.78,.70]),a); al[(yy<163)&(yy>140)&(xx>252)&(xx<286)&(np.abs(R-B)<30)]*=1
    a[...,1]=np.where(gx>0,np.maximum(R,B)+gx*.12,a[...,1]); al=np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)))
    k,l,st,_=cv2.connectedComponentsWithStats((al>40).astype(np.uint8)); big=1+np.argmax(st[1:,4]); al=np.where((l==big)|((l>0)&(st[l,4]>150)),al,0)
    ys,xs=np.where(al>40); b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); A=al[b[1]:b[3],b[0]:b[2]].astype(np.float32)/255; C=a[b[1]:b[3],b[0]:b[2]]*A[...,None]; h0,w0=A.shape; w=max(1,round(w0*HF/h0))
    C=cv2.resize(C.astype(np.float32),(w,HF),interpolation=cv2.INTER_AREA); A=cv2.resize(A,(w,HF),interpolation=cv2.INTER_AREA); rgb=np.where(A[...,None]>.02,C/np.maximum(A[...,None],1e-3),0)
    if n=='adriana': rgb[196:]*=np.array([.62,.66,.74])   # tamsesni žieminiai batai
    if n=='vilma': Lm=rgb.mean(2,keepdims=True); rgb=(Lm+(rgb-Lm)*.85)*.93
    im=Image.fromarray(np.dstack([np.clip(rgb,0,255),(A>.5)*255]).astype(np.uint8),'RGBA'); print(n,im.size)
    if '--save' in sys.argv: im.save(Z+n+'.webp','WEBP',quality=95,method=6,use_sharp_yuv=True,alpha_quality=100,exact=False)
    q=im.resize((im.width*4,im.height*4),0); q=q.resize((im.width*3,im.height*3)) if x0>1100 else q; W.paste(q,(x0,5),q); x0+=q.width-30
W.save('/tmp/fg.png')
