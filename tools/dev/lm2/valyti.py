# „Respublika“: nuima generatoriaus pripieštą stogelį virš 8 aukšto plyšio – perpiešia betoną iš gretimų vietų
import cv2, numpy as np, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
SL7=np.array([[437,190],[494,178],[495,187],[439,199]]); SL8=np.array([[453,209],[501,202],[502,213],[455,220]])
for n in ['respublika_3','respublika__diena','respublika__diena_sauleta','respublika__diena_slapia','respublika__naktis_slapia']:
    a=cv2.imread(D+n+'.png'); H,W=a.shape[:2]; s=cv2.resize(a,(688,384),interpolation=cv2.INTER_AREA)
    m=np.zeros((384,688),np.uint8); cv2.fillPoly(m,[np.array([[421,198],[440,197],[497,186],[540,182],[541,192],[530,206],[512,220],[452,222],[421,218]])],255)
    # švarus betonas: apačia tarp 8 ir 9 plyšio dešinėje, su švelniu šviesumo derinimu
    src=s[222:262,512:546].copy(); t=np.tile(np.vstack([src,src[::-1]]),(6,22,1))[:384,:688]; low=cv2.blur(t,(25,25)).astype(float); tex=t.astype(float)-low
    base=cv2.inpaint(s,cv2.dilate(m,np.ones((3,3),np.uint8)),3,cv2.INPAINT_NS); L=np.array([s[224:236,470:500].reshape(-1,3).mean(0),s[165:176,502:530].reshape(-1,3).mean(0)])
    y=np.clip((np.arange(384)-170)/60,0,1)[:,None,None]; fill=np.clip(L[1]*(1-y)+L[0]*y+tex*.8,0,255); r=np.where(m[...,None]>0,fill,s).astype(np.uint8)
    dark=np.percentile(s[205:240,455:505].reshape(-1,3),6,axis=0); 
    for q in (SL7,SL8): cv2.fillPoly(r,[q],tuple(float(v) for v in dark))
    cv2.polylines(r,[np.array([[452,221],[503,214]])],False,tuple(float(v)*.75 for v in L[0]),1)
    cv2.imwrite(D+n+'_g.png',r)
