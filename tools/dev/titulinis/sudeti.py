import cv2,numpy as np
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; a=cv2.imread(D+'t1.png').astype(np.float32); b=cv2.imread(D+'t2.png').astype(np.float32); m=np.zeros(a.shape[:2],np.float32)
cv2.fillPoly(m,[np.array([(262,185),(400,185),(530,235),(528,300),(440,318),(360,312),(262,318)])],1); m=cv2.GaussianBlur(m,(0,0),4)[...,None]; o=(a*(1-m)+b*m).astype(np.uint8); cv2.imwrite(D+'final.png',o)
z=1.085; w,h=int(1376/z),int(768/z); c=o[34:34+h,0:w]  # pavadinimas ir meniu dengia kairę pusę – vaizdas pastumiamas į dešinę
r=cv2.resize(c,(688,384),interpolation=cv2.INTER_AREA); f=r.astype(np.float32); r=np.clip(f+.35*(f-cv2.GaussianBlur(f,(0,0),.9)),0,255).astype(np.uint8)
Image.fromarray(r[...,::-1]).save('/home/claude/kauno-seseliai/zaidimas/img/s/title_kaunas.webp',quality=95,method=6,use_sharp_yuv=True)
