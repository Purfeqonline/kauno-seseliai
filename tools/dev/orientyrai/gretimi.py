# Gretimi lapai, kuriuose buvo senų pastatų kraštai, bet patys pastatai ten nestatomi – paliekamas švarus žemėlapis
from statyti import *
if __name__=='__main__':
    ts={v[1] for v in V}
    for t,(sx,sy) in fin_s2.S.items():
        if t in ts or t in fin_s2.FALLBACK: continue
        if not any(not(X+S<sx or X>sx+2400 or Y+S<sy or Y>sy+1350) for _,X,Y,S,_ in fin_s2.LM): continue
        b=open(IM+f'atlas_{t}.jpg','rb').read(); fin_s2.finish(t); f=cv2.imread(IM+f'atlas_{t}.jpg').astype(int); open(IM+f'atlas_{t}.jpg','wb').write(b); c=svarus(t); d=int((np.abs(f-c).sum(2)>25).sum()); print(t,'senų pastatų likučių px:',d)
        if d>60:
            if not os.path.exists(BK+f'atlas_{t}.jpg'): shutil.copy(IM+f'atlas_{t}.jpg',BK+f'atlas_{t}.jpg')
            cv2.imwrite(IM+f'atlas_{t}.jpg',c.astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
