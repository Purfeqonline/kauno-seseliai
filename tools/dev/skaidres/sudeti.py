# Skaidrės žaidimui: 1920x1080 webp (televizoriaus ekrano dydis)
import cv2,numpy as np
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/skaidres/'; T='/home/claude/kauno-seseliai/tools/dev/titulinis/'; O='/home/claude/kauno-seseliai/zaidimas/img/s/'
F={'panorama':T+'pl_3.png','pilis':D+'pilis.png','rotuse':D+'rotuse.png','katedra':D+'katedra.png','karo':D+'karo3.png','romuva':D+'romuva.png','britanika':D+'britanika.png','soboras':D+'soboras.png','respublika':D+'respublika2.png','prisikelimo':D+'prisikelimo2.png','hale':D+'hale2.png','stotis':D+'stotis2.png','pazaislis':D+'pazaislis2.png'}
def rukas(o):   # panoramai – plonas rūkas virš upių (minkštas, labai silpnas)
    H,W=o.shape[:2]; rg=np.random.default_rng(6); n=sum(cv2.resize(rg.random((max(3,int(H/k*3)),max(3,W//k))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*k for k in (420,210,105)); n=(n-n.min())/(n.max()-n.min()); y=np.arange(H)[:,None]/H; b=lambda c,s:np.exp(-((y-c)/s)**2)
    x=np.arange(W)[None]/W; a=np.clip((n-.36)*1.9,0,1)*(b(.232,.030)*.50+b(.335,.022)*.34+b(.545,.030)*.40*(1-.55*x)+b(.775,.045)*.34); return o*(1-a[...,None])+np.float32([124,104,88])*a[...,None]
for k,f in F.items():
    o=cv2.imread(f); r=cv2.resize(o,(1920,1080),interpolation=cv2.INTER_AREA if o.shape[1]>1920 else cv2.INTER_LANCZOS4).astype(np.float32)
    if k=='panorama': r=rukas(r); r=r+.30*(r-cv2.GaussianBlur(r,(0,0),1.0)); r=255*(np.clip(r,0,255)/255)**.90
    Image.fromarray(np.clip(r,0,255).astype(np.uint8)[...,::-1]).save(O+f't_{k}.webp',quality=84,method=6)
