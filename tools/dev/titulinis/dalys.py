# Miestas perpiešiamas dalimis (2x stambiau), kiekviena dalis įklijuojama į bendrą vaizdą
import sys,cv2,numpy as np
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
def pagrindas():
    m=cv2.imread(D+'m1.png'); O=cv2.imread(D+'final.png'); wt=np.median(O[415:440,300:420].reshape(-1,3),0); rg=np.random.default_rng(2); w=np.zeros(m.shape[:2],np.uint8)
    cv2.fillPoly(w,[np.array([(380,262),(470,264),(560,267),(620,266),(620,271),(540,273),(470,275),(380,276)])],1); cv2.fillPoly(w,[np.array([(380,384),(440,393),(520,401),(600,406),(600,412),(380,412)])],1)
    w=cv2.resize(cv2.resize(w,(688,384),interpolation=cv2.INTER_AREA),(1376,768),interpolation=cv2.INTER_NEAREST); f=np.tile(wt,(768,1376,1)); 
    for _ in range(70): x,y,l=int(rg.integers(370,620))//2*2,int(rg.integers(260,412))//2*2,int(rg.integers(8,30))//2*2; f[y:y+2,x:x+l]=wt*1.45
    m[w>0]=f[w>0]; cv2.imwrite(D+'b0.png',m)
def stilius():
    j=cv2.imread(D+'jaukus.png'); a=cv2.imread(D+'final.png'); c=np.full((768,1376,3),30,np.uint8)
    for (i,x,y) in ((j[290:385,480:650],6,6),(a[462:557,500:670],692,6),(j[290:385,1090:1260],6,390),(j[225:320,700:870],692,390)): c[y:y+376,x:x+678]=cv2.resize(i,(680,380),interpolation=cv2.INTER_NEAREST)[2:378,1:679]
    cv2.imwrite(D+'r_stilius4.png',c)
P=("IMAGE 1 is a close-up part of a pixel art painting for a cosy, mysterious detective game: Kaunas in the snowy winter of 1994 at night, seen from a hill. {what} "
"But the ORDINARY HOUSES, the snow around them, the small trees and the distant district are still a blurry computer-made sketch. Repaint all of them by hand, crisply, in exactly the same technique as IMAGE 2 (close-ups of finished houses from this game): clear square pixels of the same size as in IMAGE 2, dark one-pixel contours under the eaves, snow-covered roofs with uneven snow edges, chimneys, dormers, walls in warm brown, ochre and brick-red tones with small separate windows, about half of them softly lit warm yellow, the others dark. "
"Between the houses soft warm glow of street lamps on the snow, narrow lanes, bare frosted trees, a few thin wisps of chimney smoke. The far district: simpler, darker, smaller houses with only a few tiny lights, slightly veiled by night mist. "
"Keep every house, roof line, tower, river bank, bridge and tree at the same position and the same size as in IMAGE 1. Do not enlarge anything, do not add big buildings, towers or churches, do not zoom, do not change the framing. Keep the dark muted blue-grey night palette and the brightness of IMAGE 1. No text, no letters, no people, no cars, no frame.")
WH={'k':"Already finished and to be kept exactly: the round castle tower with its long wall, the white town hall with the slender tower, the white church with two towers and green caps, the red-brick church, the river with ice floes.",
'd':"Already finished and to be kept exactly: the whole left third, the red-brick church with the octagonal tower, the long red-brick cathedral with one square tower, the concrete and steel bridge with four square pylons and lamps, the river with ice floes.",
's':"Already finished and to be kept exactly: the whole right half with the houses, the castle and the river with ice floes. The land at the left is a snowy park with bare trees that ends in a point where the two rivers meet."}
def dalis(k,src,out,X,Y=146):
    import genr
    b=cv2.imread(D+src); c=cv2.resize(b[Y:Y+384,X:X+688],(1376,768),interpolation=cv2.INTER_CUBIC); cv2.imwrite(D+f'd_{out}_in.png',c); genr.genr(D+f'd_{out}.png','google:4@3','1K',P.format(what=WH[k]),[D+f'd_{out}_in.png',D+'r_stilius4.png'])
if __name__=='__main__':
    a=sys.argv
    if a[1]=='pagrindas': pagrindas(); stilius()
    else: dalis(a[1],a[2],a[3],int(a[4]))
