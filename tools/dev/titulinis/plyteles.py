# Kitas krantas perpiešiamas stambiomis plytelėmis: generatorius gauna tik neryškų planą ir nupiešia viską iš naujo
import sys,cv2,numpy as np,os
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
TW,TH=450,251; Z=3   # darbinė drobė 4128x2304
P=("IMAGE 1 is a very blurry layout sketch, a part of a big pixel art painting: Kaunas on a snowy winter night in 1994 seen from a hill across the river. Draw this part completely anew as a finished, crisp, richly detailed pixel art picture in exactly the art style of IMAGE 2 (four samples from the same game; use only its style, not its layout): hand-placed square pixels, thin dark outlines, visible brick, plaster and stone texture, thick uneven snow with ragged edges on the roofs, dormers, chimneys, individual windows, some of them lit warm yellow. "
"Everything ordinary in the sketch is only a blob: invent the real houses there. Every house is different: two or three storeys, plaster in ochre, cream, grey-green and brown, some brick, steep snowy roofs, gates, small yards, sheds, wooden fences. Between them real STREETS and lanes that the eye can follow, trodden snow with wheel tracks, street lamps with warm pools of light, bare trees with real trunks and branches covered with frost. "
"{what} "
"Keep the positions and the sizes of the big shapes as in IMAGE 1: river banks, streets, towers, long roofs. The view is from high above and far away, so houses stay small as in the sketch; do not zoom in, do not change the camera. {edge}Night palette of IMAGE 1: deep muted blue-grey, silver moonlight, warm windows, a little thin mist far away. No people, no cars, no text, no letters, no frame.")
VIL="Top strip: the far district VILIJAMPOLE beyond the narrow river Neris: many small wooden and brick houses with snowy roofs standing along real streets with rows of tiny lamps, a few longer factory buildings, one or two chimneys with smoke, small trees, everything smaller, darker and softened by thin mist, at the very top dark forest. Then the narrow dark river Neris with ice floes and snowy banks. "
KR="At the bottom the stone-paved sloping embankment; on it along the water a cleared walking and cycling path with small lamps and benches, stairways, the dark river edge with ice floes. "
T={
'c':(395,165,VIL+"IMAGE 3 shows photographs of the real landmarks. In this part, exactly at the places and in the sizes of the sketch and each only ONCE: the KAUNAS CASTLE ruin directly behind the town (one low round brick tower with a cone roof and a round bastion at 69% of the width and 40% of the height, its long low wall going from it to the LEFT to 42% of the width); the white TOWN HALL just right of and below the castle: one slender white tiered tower with a dark spire at 77% of the width, its long white house with a snowy roof to the left of the tower, in front of it an open snowy square; the white baroque JESUIT CHURCH at the right, 83 to 95% of the width: two equal white towers with green copper caps, a dark snowy roof and a high rounded apse. At the upper left, at 33% of the width, a big gothic brick church with a very steep roof, without a tower. No other churches or towers. "+KR),
'a':(0,150,VIL+"The snowy PARK fills the middle of the picture, from 17% to 62% of the width, without any houses in it, on the tip of land where the Neris (behind) and the wide Nemunas (in front) meet: many old trees with real trunks and round frosted crowns, winding paths, a few lamps and benches, the land ends in a point at 17% of the width, 63% of the height; to the left of it only wide dark water with ice floes and mist. The right part of the picture is already finished. In the far district only small houses, no churches. ",510,284),
'd':(760,165,VIL+"IMAGE 3 shows photographs of the real landmarks. In this part, exactly at the places and in the sizes of the sketch and each only ONCE: at the left edge the white baroque JESUIT CHURCH with two equal white towers with green caps and a rounded apse; the red-brick gothic VYTAUTAS CHURCH near the river at 16 to 34% of the width and 60 to 86% of the height: one octagonal tower with a pointed roof at its left end, steep snowy roof, stepped gable; the big red-brick CATHEDRAL at 49 to 77% of the width, 33 to 56% of the height: long high nave with a snowy roof, lower side aisle, only one square tower with a pyramid roof at its left end. No other churches or towers. At the bottom at 46% of the width the bridge begins: roadway with lamps going down to the right. "+KR),
'e':(926,165,VIL+"Old town and the beginning of the new town on the right: streets running from the river to the hill, rows of varied houses, a small plain white church with one low tower at 40% of the width near the river, trees along the riverside street. The bridge at the lower left with its roadway and lamps. "+KR),
}
def zinomi():   # žinomi pastatai paliekami ryškesni, kad nepasislinktų
    m=np.zeros((768*Z,1376*Z),np.float32); [cv2.fillPoly(m,[np.array(p,np.int32)*Z],1) for p in ([(580,268),(690,258),(702,244),(726,260),(728,296),(690,298),(580,290)],[(680,290),(736,240),(748,240),(754,318),(690,320)],[(766,256),(784,246),(820,256),(822,310),(800,350),(766,350)],[(830,316),(840,296),(850,316),(880,336),(918,346),(918,382),(830,382)],[(978,256),(992,242),(1002,258),(1110,266),(1110,318),(978,310)],[(962,362),(1000,362),(1130,470),(1100,500),(985,440)])]; return cv2.GaussianBlur(m,(0,0),3*Z)
def ivestis(k,b):
    x,y=T[k][:2]; TW,TH=(T[k][3:] or (450,251)); c=b[y*Z:(y+TH)*Z,x*Z:(x+TW)*Z]; done=cv2.imread(D+'pl_done.png',0) if os.path.exists(D+'pl_done.png') else np.zeros(b.shape[:2],np.uint8); d=done[y*Z:(y+TH)*Z,x*Z:(x+TW)*Z]>0
    g=cv2.resize(cv2.imread(D+'p_gidas.png'),(1376*Z,768*Z))[y*Z:(y+TH)*Z,x*Z:(x+TW)*Z]; c=np.where(d[...,None],c,g); f=cv2.GaussianBlur(c,(0,0),3.4*Z); f=cv2.addWeighted(f,.96,c,.04,0); s=cv2.GaussianBlur(c,(0,0),1.3*Z); m=zinomi()[y*Z:(y+TH)*Z,x*Z:(x+TW)*Z][...,None]; f=(f*(1-m)+s*m).astype(np.uint8); return cv2.resize(f,(1376,768),interpolation=cv2.INTER_CUBIC),d
def drobe():
    if not os.path.exists(D+'pl.png'): cv2.imwrite(D+'pl.png',cv2.resize(cv2.imread(D+'p_gidas.png'),(1376*Z,768*Z),interpolation=cv2.INTER_NEAREST))
    return cv2.imread(D+'pl.png')
def siule(a,t,m,dn):   # siūlė mažiausio skirtumo keliu persidengimo juostoje
    if dn.max()<.5: return m[...,None]
    q=6; S=(m.shape[1]//q,m.shape[0]//q); rs=lambda i:cv2.resize(i,S,interpolation=cv2.INTER_AREA); d=rs(dn)>.5; ov=d&(rs(m)>.5); e=np.abs(rs(a)-rs(t)).sum(2); left=d[:,:S[0]//3].mean()>d[:,-S[0]//3:].mean(); xs=np.nonzero(ov.sum(0)>S[1]*.3)[0]; x0,x1=xs.min(),xs.max()+1; C=e[:,x0:x1].copy(); C[~ov[:,x0:x1]]*=.3; E=C.copy(); o=np.zeros((S[1],S[0]),np.float32)
    for i in range(1,S[1]): p=np.pad(C[i-1],1,constant_values=1e9); C[i]=E[i]+np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
    j=int(np.argmin(C[-1]))
    for i in range(S[1]-1,-1,-1):
        if left: o[i,x0+j:]=1
        else: o[i,:x0+j]=1
        if i: lo=max(0,j-1); j=lo+int(np.argmin(C[i-1,lo:j+2]))
    o[(~d)&(rs(m)>.5)]=1; o=cv2.GaussianBlur(cv2.resize(o,(m.shape[1],m.shape[0]),interpolation=cv2.INTER_LINEAR),(0,0),1.6*Z); mm=np.where(cv2.GaussianBlur(dn,(0,0),2*Z)>.5,1,m); return (o*np.minimum(1,np.maximum(m,mm*(m>0))))[...,None]
def lipdyk(k,f):   # tonas prie plano, minkšti kraštai, jau baigtos vietos lieka
    x,y=T[k][:2]; TW,TH=(T[k][3:] or (450,251)); b=drobe().astype(np.float32); t=cv2.resize(cv2.imread(D+f),(TW*Z,TH*Z),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); done=cv2.imread(D+'pl_done.png',0).astype(np.float32)/255 if os.path.exists(D+'pl_done.png') else np.zeros(b.shape[:2],np.float32); g=cv2.resize(cv2.imread(D+'p_gidas.png'),(1376*Z,768*Z)).astype(np.float32)
    R=(slice(y*Z,(y+TH)*Z),slice(x*Z,(x+TW)*Z)); gl=cv2.GaussianBlur(g[R],(0,0),34*Z); tl=cv2.GaussianBlur(t,(0,0),34*Z); q=np.clip((gl.mean(2,keepdims=True)+4)/(tl.mean(2,keepdims=True)+4),.55,1.15)**.80; t=np.clip(t*q,0,255)
    m=np.ones((TH*Z,TW*Z),np.float32); X=np.arange(TW*Z)[None]/Z; Y=np.arange(TH*Z)[:,None]/Z; v=26
    if x>0: m=m*np.clip(X/v,0,1)
    if x+TW<1376: m=m*np.clip((TW-1-X)/v,0,1)
    m=m*np.clip(Y/10,0,1)*np.clip((TH-1-Y)/12,0,1); 
    if k=='c': m[(196-y)*Z:(268-y)*Z,(395-x)*Z:(502-x)*Z]=0   # čia modelis prigalvojo bažnyčią
    m[(np.arange(y*Z,(y+TH)*Z)[:,None]>372*Z)&(np.arange(x*Z,(x+TW)*Z)[None]<150*Z)]=0; m=cv2.GaussianBlur(m,(0,0),2*Z); m[:,:(1122-x)*Z if k=='e' else 0]=0; m2=siule(b[R],t,m,done[R]); b[R]=b[R]*(1-m2)+t*m2; done[R]=np.maximum(done[R],(m>.98).astype(np.float32)); cv2.imwrite(D+'pl.png',b.clip(0,255).astype(np.uint8)); cv2.imwrite(D+'pl_done.png',(done*255).astype(np.uint8))
if __name__=='__main__':
    if sys.argv[1]=='lipdyk': lipdyk(*sys.argv[2:4]); sys.exit()
    import genr
    k,out=sys.argv[1:3]; i,d=ivestis(k,drobe()); cv2.imwrite(D+f'pl_{k}_in.png',i)
    e=''
    if out=='-': sys.exit(); e=""
    genr.genr(D+out,'google:4@3','1K',P.format(what=T[k][2],edge=e),[D+f'pl_{k}_in.png',D+'r_stilius5.png',D+'r_miestas.png'])
