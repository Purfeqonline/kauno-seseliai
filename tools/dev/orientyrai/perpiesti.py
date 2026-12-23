# Žemėlapio pastatai perpiešiami „Runware“ pagal tikslius 3D ruošinius; rezultatas įklijuojamas tik pastatų siluetuose (lapai C4 ir C5)
# python3 perpiesti.py gen  – generuoja (mokama) | be argumentų – įklijuoja (leisti po statyti.py)
import sys; A0=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/home/claude/kauno-seseliai/tools/dev/orientyrai')
from statyti import *
KR={'aikste':('C5',480,55,394,220),'pilis':('C4',440,768,215,120)}   # lapas, x, y, plotis, aukštis
KAS={'aikste':('rotuse','katedra','jezuitai')}
P=("IMAGE 1 is a close-up of a pixel art illustrated city map (Kaunas old town on a snowy winter night, 1994, seen from above at an angle). {what} "
"Repaint ONLY {n} by hand in exactly the same pixel art technique as the ordinary houses around: same pixel size, same dark one-pixel outlines, uneven white-blue snow on the roofs with ragged edges hanging over the walls, dark muted night colours, small separate windows, a few lit warm yellow, soft shading. They must look as if the same artist painted them together with the neighbouring houses, not like smooth 3D models. "
"Keep each building at exactly the same position, size, outline and direction. Keep EVERYTHING else unchanged: ground, streets, lamps, all other houses, framing and brightness. No text, no letters.")
WH={'aikste':("Three landmarks in it still look like smooth computer models: the white TOWN HALL standing alone on the lamp-lit square (long body with a steep snowy roof, tall white tiered tower with a dark spire at its right end), the white baroque JESUIT CHURCH below the square with two white towers with small green copper caps, a rounded apse and a long lower school wing going down to the left, and the big red-brick gothic CATHEDRAL at the right (high long nave, lower side aisle with buttresses, one square tower with a pyramid roof at its left end).","these three landmarks"),
'pilis':("The KAUNAS CASTLE RUIN in the middle still looks like a smooth computer model: a low round tower (brick above, fieldstone below) with a cone roof of rusty sheet metal partly covered with snow, a round red-brick bastion around it, a long low fieldstone wall under a narrow snowy shed roof going left, ending with a small square stone corner building under a hipped roof.","this castle ruin")}
def gen():
    sys.path[:0]=['/home/claude/kauno-seseliai/tools']; import genr
    for k,(t,x,y,w,h) in KR.items(): c=cv2.imread(IM+f'atlas_{t}.jpg')[y:y+h,x:x+w]; cv2.imwrite(D+f'rw_{k}_in.png',cv2.resize(c,(1376,768),interpolation=cv2.INTER_CUBIC)); genr.genr(D+f'rw_{k}.png','google:4@3','1K',P.format(what=WH[k][0],n=WH[k][1]),[D+f'rw_{k}_in.png'])
def pilies_iskarpa():   # iš perpieštos pilies iškerpama pati pilis; langai užgesinami (1994 m. negyvenama), bokštas pažeminamas iki tikro
    g=cv2.imread(D+'rw_pilis.png'); P=np.array([(152,343),(233,251),(318,296),(360,243),(389,272),(388,354),(500,366),(640,380),(780,394),(781,335),(771,300),(771,282),(795,255),(861,139),(866,139),(935,258),(954,282),(954,300),(945,322),(946,372),(990,394),(1015,418),(1028,450),(1027,580),(1002,621),(940,651),(863,665),(790,653),(735,621),(710,590),(706,540),(600,530),(500,517),(400,505),(330,496),(280,497),(275,516),(158,506),(163,475),(169,465),(167,350)])
    f=g.astype(int); lit=cv2.dilate(((f[...,2]>175)&(f[...,2]-f[...,0]>70)).astype(np.uint8),np.ones((3,3),np.uint8))>0; g[lit]=(52,42,40); m=np.zeros(g.shape[:2],np.uint8); cv2.fillPoly(m,[P],255); x,y,w,h=cv2.boundingRect(m); r=np.dstack([g,m])[y:y+h,x:x+w]
    t=np.arange(h,dtype=np.float32); k=np.interp(np.arange(int(h-58)),[0,340-y,480-y-58,h-59],[0,340-y,480-y,h-1]).astype(np.float32); X=np.tile(np.arange(w,dtype=np.float32),(len(k),1)); q=cv2.remap(r,X,np.tile(k[:,None],(1,w)),cv2.INTER_LINEAR); cv2.imwrite(D+'sp_pilis_rw.png',q); return q
def klijuok():
    vt={(v[0],v[1]):v[4:7] for v in V}
    for k,(t0,x,y,w,h) in list(KR.items())[:1]:
        r=cv2.imread(D+f'rw_{k}.png').astype(np.float32); fx,fy=1376/w,768/h
        for t in ('C4','C5'):
            b=cv2.imread(IM+f'atlas_{t}.jpg').astype(np.float32); Mk=np.zeros(b.shape[:2],np.float32); dy=0
            for n in KAS[k]:
                if (n,t) not in vt: continue
                cx,by,W=vt[(n,t)]; dy=by-vt[(n,t0)][1]; s=sprite(n)[...,3]; ww,hh=int(round(W)),int(round(s.shape[0]*W/s.shape[1])); a=(cv2.resize(s,(ww,hh),interpolation=cv2.INTER_AREA)>90).astype(np.uint8); X,Y=int(round(cx-ww/2)),int(round(by-hh)); y0,y1=max(0,Y),min(1080,Y+hh)
                if y1<=y0: continue
                Mk[y0:y1,X:X+ww]=np.maximum(Mk[y0:y1,X:X+ww],a[y0-Y:y1-Y])
            if Mk.sum()==0: continue
            Mk=cv2.dilate(Mk,cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))); dy=int(round(dy)); Mt=np.float32([[1/fx,0,x+.5/fx-.5],[0,1/fy,y+dy+.5/fy-.5]]); g=cv2.warpAffine(cv2.GaussianBlur(r,(0,0),fx*.28),Mt,(1920,1080),flags=cv2.INTER_LINEAR); m=cv2.GaussianBlur(Mk,(0,0),.5)[...,None]; o=b*(1-m)+g*m; cv2.imwrite(IM+f'atlas_{t}.jpg',o.clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,92]); print(k,t,'px',int(Mk.sum()))
if __name__=='__main__': gen() if A0==['gen'] else pilies_iskarpa() if A0==['pilis'] else klijuok()
