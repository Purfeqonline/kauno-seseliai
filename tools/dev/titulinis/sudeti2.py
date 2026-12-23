# Galutinis pagrindinio puslapio paveikslas iš n2.png: paryškinta pilis, variniai jėzuitų stogeliai, šiltesnė žibintų šviesa
import cv2,numpy as np
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; o=cv2.imread(D+'n2.png').astype(np.float32); Y=lambda a:a@np.float32([.114,.587,.299])
def dazyk(P,sp,k,lo=60,hi=999):  # daugiakampyje šviesūs taškai nudažomi spalva sp (BGR), išlaikant šviesumą
    m=np.zeros(o.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],1); L=Y(o); m=((m>0)&(L>lo)&(L<hi))[...,None]; s=np.float32(sp); t=s/Y(s)*L[...,None]; o[:]=np.where(m,o*(1-k)+t*k,o)
# žibintų dėmės ant sniego – šiltos, ne baltos
L=Y(o); mx,mn=o.max(2),o.min(2); a=np.clip((L-140)/60,0,1); a[:372]=0; a[480:]=0; a=(a*((mx-mn)<75))[...,None]; o=o*(1-a)+o*np.float32([.80,.93,1.0])*.88*a
# jėzuitų bokštų ir Rotušės smailės
for cx in(769,803): dazyk([(cx-1,280),(cx+1,280),(cx+3,296),(cx+5,308),(cx-5,308),(cx-3,296)],(118,132,92),.6,55)
dazyk([(742,276),(745,276),(748,300),(739,300)],(74,80,90),.6,55)
# pilis: rūdžių spalvos skardinis stogas su sniegu kairėje, plytų bokštas, švieselė
r=o.copy(); c=(572,299); 
for y in range(299,317,2):
    w=2+(y-299)*.86; 
    for x in range(int(572-w)//2*2,int(572+w)//2*2+2,2):
        u=(x-572)/max(w,1); sn=u<-.25 and (x//2+y//2)%3!=0; col=(150,122,104) if sn else ((42,44,72) if u>.35 else (54,58,94)); r[y:y+2,x:x+2]=col
r[317:319,556:590]=(26,24,32); 
for y in range(319,325,2):
    for x in range(562,586,2): r[y:y+2,x:x+2]=((48,62,104) if (x//2+y//2)%4 else (58,76,122)) if x<578 else (38,46,80)
r[319:323,570:572]=(90,190,240); r[293:299,572:574]=(40,36,38); m=(np.abs(r-o).sum(2)>0)[...,None]; keep=np.ones(o.shape[:2],bool); keep[321:,556:571]=False; o=np.where(m&keep[...,None],r,o)
o=255*(np.clip(o,0,255)/255)**.90; c=o[6:6+748,6:6+1340]; s=cv2.resize(c,(688,384),interpolation=cv2.INTER_AREA); s=np.clip(s+.45*(s-cv2.GaussianBlur(s,(0,0),.9)),0,255).astype(np.uint8); cv2.imwrite(D+'final2.png',cv2.resize(s,(1376,768),interpolation=cv2.INTER_NEAREST))
Image.fromarray(s[...,::-1]).save('/home/claude/kauno-seseliai/zaidimas/img/s/title_kaunas.webp',quality=95,method=6,use_sharp_yuv=True)
