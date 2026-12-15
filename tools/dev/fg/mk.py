# kaukė iš daugiakampių (vaizdo pikseliais 344×192): priekinio plano sluoksnis
import sys, json
from PIL import Image, ImageDraw
Z='/home/claude/kauno-seseliai/zaidimas/img/'
def make(scene, name, polys, sub=()):
    im=Image.open(Z+'s/'+scene+'.png').convert('RGBA'); W,H=im.size
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for p in polys: d.polygon([tuple(v) for v in p], fill=255)
    for p in sub: d.polygon([tuple(v) for v in p], fill=0)
    im.putalpha(m); im.save(Z+'fg/'+name+'.png')
    return m
def preview(scene, name, out, crop=None, K=6):
    im=Image.open(Z+'s/'+scene+'.png').convert('RGB'); m=Image.open(Z+'fg/'+name+'.png').getchannel('A')
    red=Image.new('RGB',im.size,(255,0,60)); pv=Image.composite(Image.blend(im,red,0.45),im,m)
    if crop: pv=pv.crop(crop)
    pv.resize((pv.size[0]*K,pv.size[1]*K),Image.NEAREST).save(out)
