import sys,cv2,numpy as np
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'
def lip(b,out,X,Y=146,kr=(1,1),v=40):   # dalis sumažinama ir įklijuojama minkštu kraštu, tonas suvienodinamas
    t=cv2.resize(cv2.imread(D+f'd_{out}.png'),(688,384),interpolation=cv2.INTER_AREA).astype(np.float32); s=cv2.resize(cv2.imread(D+f'd_{out}_in.png'),(688,384),interpolation=cv2.INTER_AREA).astype(np.float32)
    for c in range(3): t[...,c]=(t[...,c]-t[...,c].mean())*np.clip(s[...,c].std()/t[...,c].std(),.92,1.15)+t[...,c].mean()*np.clip(s[...,c].mean()/t[...,c].mean(),.95,1.12)
    m=np.ones((384,688),np.float32); r=np.arange(688)[None]; q=np.arange(384)[:,None]
    if kr[0]: m*=np.clip(r/v,0,1)
    if kr[1]: m*=np.clip((687-r)/v,0,1)
    m*=np.clip(q/24,0,1)*np.clip((338-q)/14,0,1); m=m[...,None]; b[Y:Y+384,X:X+688]=np.clip(b[Y:Y+384,X:X+688]*(1-m)+t*m,0,255); return b
if __name__=='__main__':
    b=cv2.imread(D+'b0.png').astype(np.float32); b=lip(b,'k1',300); cv2.imwrite(D+'b1.png',b.astype(np.uint8))
    if len(sys.argv)>1: b=lip(b,'d1',688,kr=(1,0)); b=lip(b,'s1',0,kr=(0,1)); cv2.imwrite(D+'b2.png',b.astype(np.uint8))
