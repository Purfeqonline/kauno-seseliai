import sys
from PIL import Image, ImageDraw
n=sys.argv[1]; K=int(sys.argv[2]) if len(sys.argv)>2 else 4
box=tuple(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else None
im=Image.open(f'/home/claude/kauno-seseliai/zaidimas/img/s/{n}.png').convert('RGB')
if box: im=im.crop(box)
ox,oy=(box[0],box[1]) if box else (0,0)
W,H=im.size; im=im.resize((W*K,H*K),Image.NEAREST); d=ImageDraw.Draw(im)
step=10 if K>=4 else 20
for x in range(0,W+1):
    X=ox+x
    if X%step==0: d.line([(x*K,0),(x*K,H*K)],fill=(255,255,0) if X%50==0 else (110,110,0)); d.text((x*K+2,2),str(X),fill=(255,255,0))
for y in range(0,H+1):
    Y=oy+y
    if Y%step==0: d.line([(0,y*K),(W*K,y*K)],fill=(255,255,0) if Y%50==0 else (110,110,0)); d.text((2,y*K+2),str(Y),fill=(255,255,0))
im.save(f'/tmp/grid_{n}.png')
