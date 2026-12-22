# perpieštų vaizdų sulyginimas su senaisiais, dingusių smulkmenų grąžinimas ir įrašymas į zaidimas/img/s
import cv2, numpy as np, glob, os, sys; from PIL import Image
W=os.path.dirname(os.path.abspath(__file__))+'/'; S=W+'../../../zaidimas/img/s/'; w,h=688,384
rd=lambda f:cv2.resize(cv2.imread(f),(w,h),interpolation=cv2.INTER_AREA)
def lyg(n,o,k):
    g=[cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.5) for x in (o,n)]; M=np.eye(2,3,dtype=np.float32)
    try: cc,M=cv2.findTransformECC(g[0],g[1],M,cv2.MOTION_AFFINE,(3,200,1e-6),None,5)
    except cv2.error: print(k,'NESULYGINTA'); return n
    d=max(np.abs((M-np.eye(2,3))@np.array([x,y,1])).max() for x in (0,w) for y in (0,h)); print(f'{k:28s} koreliacija {cc:.3f} poslinkis {d:.2f} px')
    return cv2.warpAffine(n,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) if .6<d<8 else n
def lopas(n,o,b,s=2.5):  # stačiakampis iš o į n
    m=np.zeros((h,w),np.float32); m[b[1]:b[3],b[0]:b[2]]=1; m=cv2.GaussianBlur(m,(0,0),s)[...,None]; return (n*(1-m)+o*m).round().astype(np.uint8)
L={'c3_living_burnt':[(203,278,221,299),(152,296,172,320),(371,322,393,347)],'c4_monitor':[(172,105,306,212)],'hq_board':[(330,212,408,292)]}
out={}
for f in sorted(glob.glob(W+'*.png')):
    k=os.path.basename(f)[:-4]
    if k in('za','zb') or k.endswith('2') : continue
    src=W+'in/'+k+'.png'
    if not os.path.exists(src): continue
    o=cv2.imread(src); n=lyg(rd(W+'ext_degaline__diena_slapia2.png' if k=='ext_degaline__diena_slapia' else f),o,k)
    if k=='ext_slezai__diena_slapia': n=lopas(o,n,(482,236,628,312),3)
    for b in L.get(k,[]): n=lopas(n,o,b,1.5)
    out[k]=n
b=out['c1_room3_b']; out['c1_room3']=lopas(lopas(out['c1_room3'],cv2.imread(W+'in/c1_room3.png'),(209,215,313,262),1.5),b,(209,60,313,222),1.5)
os.makedirs(W+'out',exist_ok=True)
for k,n in out.items(): cv2.imwrite(W+'out/'+k+'.png',n)
if 'irasyk' in sys.argv:
    for k,n in out.items(): Image.fromarray(cv2.cvtColor(n,cv2.COLOR_BGR2RGB)).save(S+k.replace('__','@')+'.webp','WEBP',quality=95,method=6,use_sharp_yuv=True)
