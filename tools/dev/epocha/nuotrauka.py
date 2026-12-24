"""Karinos nuotrauka: vietoj jos pačios portreto – tai, ką ji nufotografavo."""
import cv2,numpy as np
from PIL import Image,ImageDraw
R='/home/claude/kauno-seseliai/'; a=Image.open(R+'tools/dev/epocha/gen/nuotrauka.png').convert('RGB'); d=ImageDraw.Draw(a)
bg=a.crop((338,196,392,226)); a.paste(bg,(286,196)); d.ellipse((300,200,327,232),fill=(24,21,22)); d.rectangle((318,214,324,228),fill=(92,72,60)); d.rectangle((319,222,324,229),fill=(30,26,34))
a=np.asarray(a.crop((98,150,372,470))).astype(np.float32); h,w=a.shape[:2]
a=cv2.GaussianBlur(a,(0,0),1.6); y,x=np.mgrid[0:h,0:w]; v=np.clip(1.5-1.05*np.hypot((x-w*.6)/w,(y-h*.5)/h)*1.5,.35,1.5)[...,None]; a=np.clip(a*v*1.28+5,0,255)
ic=np.asarray(Image.open(R+'tools/dev/epocha/orig/i_karina.webp').convert('RGBA')).astype(np.float32); S=4
q=np.float32([(118,45),(483,72),(452,494),(91,468)])/3*S; M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q)
W=cv2.warpPerspective(a,M,(190*S,190*S),borderMode=cv2.BORDER_REPLICATE); m=np.zeros((190*S,190*S),np.float32); cv2.fillConvexPoly(m,q.astype(np.int32),1.)
W=cv2.resize(W,(190,190),interpolation=cv2.INTER_AREA); m=cv2.resize(m,(190,190),interpolation=cv2.INTER_AREA)[...,None]
ic[...,:3]=ic[...,:3]*(1-m)+W*m; o=Image.fromarray(np.clip(ic,0,255).round().astype(np.uint8),'RGBA'); o.save(R+'zaidimas/img/i/karina.webp','WEBP',quality=95,method=6,use_sharp_yuv=True,alpha_quality=100,exact=False)
b=Image.new('RGB',(190,190),(60,55,50)); b.paste(o,(0,0),o); b.resize((760,760),0).save('/tmp/ik.png')
