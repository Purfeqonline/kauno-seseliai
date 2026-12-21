import json
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
LM=json.load(open('../map2/landmarks.json'))
SPR={'castle':'castle','townhall':'townhall','cathedral':'cathedral','museum':'museum','cinema':'cinema','skeleton':None,'sobor':'sobor','resurrection':'resurrection','hall':'hall','station':'station','barracks':'barracks','power':'power','monastery':'monastery','dam':'dam'}
SIZE={'Kauno pilis':50,'Rotušė':44,'Arkikatedra':46,'Karo muziejus':50,'„Romuva“':38,'„Britanika“ (griaučiai)':46,'Soboras':48,'„Respublikos“ griaučiai':38,'Prisikėlimo bažnyčia':66,'Sporto halė':56,'Geležinkelio stotis':74,'Šančių kareivinės':64,'Pažaislis':76,'Kauno HE':78}
K=2  # galutinis žemėlapis 3200x1800 (1600 erdvė ×2)
def sprite(name):
    im=Image.open(f'cut/{name}.png').convert('RGBA'); bb=im.getbbox(); im=im.crop(bb)
    # truputį patamsinti ir pašaltinti, kad derėtų prie naktinio žemėlapio
    rgb=im.convert('RGB'); a=im.getchannel('A')
    rgb=ImageEnhance.Brightness(rgb).enhance(0.82); rgb=ImageEnhance.Color(rgb).enhance(0.85)
    im=Image.merge('RGBA',(*rgb.split(),a)); return im
for sec in 'AB':
    base=Image.open(f'/home/claude/kauno-seseliai/zaidimas/img/s/map_{sec}.jpg').convert('RGB').resize((1600*K,900*K),Image.LANCZOS).convert('RGBA')
    items=[]
    for n,x,y,t in LM[sec]:
        if not t: continue
        key = 'britanika' if n.startswith('„Britanika') else 'respublika' if n.startswith('„Respublikos') else SPR.get(t)
        if not key or n not in SIZE: continue
        items.append((y,n,x,key))
    for y,n,x,key in sorted(items):
        sp=sprite(key); w=SIZE[n]*K; h=int(sp.height*w/sp.width)
        sp=sp.resize((w,h),Image.LANCZOS)
        # šešėlis/kontūras
        sh=Image.new('RGBA',sp.size,(0,0,0,0)); sh.putalpha(sp.getchannel('A').filter(ImageFilter.MaxFilter(5)).point(lambda v: int(v*0.55)))
        px,py=int(x*K-w/2), int(y*K-h*0.62)
        base.alpha_composite(sh,(px+2,py+3)); base.alpha_composite(sp,(px,py))
    base.convert('RGB').save(f'map_{sec}.jpg',quality=88)
    print(sec, len(items))
