# Naujas pastatas + senasis automobilio lango rėmas → 344×192
from PIL import Image, ImageDraw
import os
D=os.path.dirname(os.path.abspath(__file__))+'/'; S=D+'../../../zaidimas/img/s/'
FR={'karo':([[(237,0),(258,7),(275,14),(296,24),(308,38),(318,65),(328,95),(344,135),(344,0)],[(0,184),(26,184),(34,178),(45,175),(62,175),(76,183),(115,183),(140,177),(160,175),(185,180),(230,186),(265,180),(290,181),(344,190),(344,192),(0,192)]],[]),
 'britanika':([[(0,0),(115,0),(60,20),(26,33),(20,45),(28,100),(40,165),(45,173),(180,187),(230,192),(0,192)]],[[(0,55),(8,85),(17,165),(17,167),(0,165)]])}
FR['respublika']=([[(0,0),(95,0),(50,8),(25,17),(10,22),(8,33),(33,97),(62,155),(67,167),(83,173),(95,167),(115,162),(130,161),(150,163),(165,168),(175,171),(205,163),(222,160),(245,165),(290,169),(300,168),(344,166),(344,192),(0,192)],[(344,30),(325,33),(313,39),(310,50),(312,65),(320,71),(344,72)]],[])
SRC={'karo':'karo_1','britanika':'britanika_2','respublika':'respublika_1'}
for k,(add,cut) in FR.items():
    m=Image.new('L',(344,192),0); d=ImageDraw.Draw(m)
    for p in add: d.polygon(p,fill=255)
    for p in cut: d.polygon(p,fill=0)
    for v in ['','diena','diena_sauleta','diena_slapia','naktis_slapia']:
        n=f'lm_{k}'+('@'+v if v else ''); im=Image.open(D+(f'{k}__{v}' if v else SRC[k])+'.png').convert('RGB').resize((344,192),Image.BOX)
        im.paste(Image.open(D+'sena/'+n+'.png').convert('RGB'),(0,0),m); im.save(S+n+'.png')
