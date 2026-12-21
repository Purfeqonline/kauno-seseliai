import json
from PIL import Image, ImageDraw
import sketch
LM=json.load(open('landmarks.json'))
COL={'castle':'#ff8c00','townhall':'#ffd700','cathedral':'#ff4500','museum':'#00ced1','cinema':'#ff69b4','skeleton':'#ff00ff','funicular':'#7fff00','sobor':'#ffffff','resurrection':'#f5f5dc','hall':'#00ff7f','station':'#9370db','barracks':'#8b0000','power':'#000000','monastery':'#ffb6c1','dam':'#00ffff'}
SZ={'castle':16,'townhall':10,'cathedral':12,'museum':10,'cinema':9,'skeleton':10,'funicular':8,'sobor':12,'resurrection':16,'hall':14,'station':16,'barracks':18,'power':16,'monastery':16,'dam':16}
for sec in 'AB':
    sketch.draw(sec)
    im=Image.open(f'sketch_{sec}.png').convert('RGB'); d=ImageDraw.Draw(im)
    for n,x,y,t in LM[sec]:
        if not t: continue
        r=SZ[t]; c=COL[t]
        if t in ('skeleton','station','barracks','hall','dam'): d.rectangle([x-r,y-r*0.6,x+r,y+r*0.6],fill=c,outline='#111')
        else: d.ellipse([x-r,y-r,x+r,y+r],fill=c,outline='#111')
    im.save(f'sketch2_{sec}.png')
print('ok')
