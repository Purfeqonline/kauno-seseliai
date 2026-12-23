# Galutinis pagrindinio puslapio paveikslas: f1.png -> 688x384, be apkarpymo
import cv2,numpy as np
from PIL import Image
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; o=cv2.imread(D+'f1.png'); r=cv2.resize(o,(688,384),interpolation=cv2.INTER_AREA).astype(np.float32); r=r+.38*(r-cv2.GaussianBlur(r,(0,0),.9)); r=255*(np.clip(r,0,255)/255)**.88
Image.fromarray(np.clip(r,0,255).astype(np.uint8)[...,::-1]).save('/home/claude/kauno-seseliai/zaidimas/img/s/title_kaunas.webp',quality=95,method=6,use_sharp_yuv=True)
