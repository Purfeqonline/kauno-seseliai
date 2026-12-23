# Žinomi pastatai iškerpami iš savo piešinių (map4/lm/g_*.png) – lieka tik pats pastatas su permatomu fonu
import cv2, numpy as np, os
D='/home/claude/kauno-seseliai/tools/dev/orientyrai/'; G='/home/claude/kauno-seseliai/tools/dev/assets/map4/lm/'
# apytikslė sritis g_*.png (1024 px), kurioje yra pastatas
K=1024/553
R={'pilis':(136,186,302,366),'rotuse':(255,118,368,352),'katedra':(230,186,398,372),'karo':(208,112,350,342),'britanika':(228,158,420,370),'soboras':(230,232,328,366),'respublika':(182,158,320,372),'stotis':(196,190,396,392),'pazaislis':(262,190,342,380)}
OFF={'pilis':(0,0),'rotuse':(0,0),'katedra':(0,0),'karo':(0,0)}
PO={ # ranka patikslintos ribos
'pilis':[[(348,345),(322,398),(296,455),(301,470),(301,510),(270,525),(258,560),(258,578),(262,605),(285,632),(320,643),(355,645),(395,636),(420,615),(432,622),(432,632),(446,634),(450,622),(480,640),(486,662),(500,660),(520,660),(536,669),(556,652),(556,642),(552,600),(480,570),(425,543),(400,530),(402,512),(485,452),(490,448),(580,448),(580,392),(480,392),(455,412),(410,446),(401,455),(376,410),(351,360)]],
'katedra':[[(645,344),(634,353),(580,395),(512,463),(506,465),(497,474),(480,490),(470,497),(455,505),(443,515),(441,545),(437,580),(429,592),(429,617),(450,622),(468,640),(475,647),(490,640),(512,655),(518,668),(532,663),(560,680),(562,686),(571,686),(572,668),(600,645),(612,648),(616,625),(632,630),(684,657),(722,630),(724,550),(720,512),(716,482),(728,492),(734,490),(732,445),(726,410),(724,396),(692,362),(676,378),(650,344)]],
'britanika':[[(434,427),(443,370),(449,331),(452,313),(458,313),(458,332),(490,334),(493,312),(497,312),(498,336),(533,340),(534,357),(646,361),(648,380),(648,560),(645,612),(560,612),(556,602),(556,642),(550,672),(520,672),(435,668)],[(669,378),(691,378),(691,568),(702,606),(655,606),(669,568)],[(530,331),(545,319),(640,330),(668,340),(677,298),(683,298),(690,342),(755,343),(772,345),(772,358),(765,373),(742,373),(740,361),(692,358),(693,383),(664,383),(664,352),(540,340)]],
'pazaislis':[[(558,347),(548,372),(546,392),(525,405),(514,425),(513,455),(500,455),(486,463),(486,505),(488,565),(508,565),(505,620),(508,690),(535,692),(540,700),(583,700),(588,692),(611,690),(613,620),(611,545),(632,543),(632,505),(634,463),(620,455),(604,455),(602,425),(590,405),(570,392),(568,372)]]}
def kirpk(k):
    if k in PO:
        g=cv2.imread(G+f'g_{k}.png'); a=np.zeros(g.shape[:2],np.uint8); [cv2.fillPoly(a,[np.array(p)],1) for p in PO[k]]; x,y,w,h=cv2.boundingRect(a); r=np.dstack([g,a*255])[y:y+h,x:x+w]; cv2.imwrite(D+f'sp_{k}.png',r); return r
    g=cv2.imread(G+f'g_{k}.png'); c=cv2.resize(cv2.imread(G+f'crop_{k}.png'),(1024,1024),interpolation=cv2.INTER_CUBIC); x0,y0,x1,y1=[int(v*K) for v in R[k]]
    b=lambda i:cv2.GaussianBlur(i,(0,0),1.6).astype(int); d=np.abs(b(g)-b(c)).sum(2); m=np.zeros(d.shape,np.uint8); m[y0:y1,x0:x1]=(d[y0:y1,x0:x1]>42); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+int(np.argmax(s[1:,4]))).astype(np.uint8)
    q=np.full(m.shape,cv2.GC_BGD,np.uint8); q[cv2.dilate(m,np.ones((9,9),np.uint8))>0]=cv2.GC_PR_BGD; q[m>0]=cv2.GC_PR_FGD; q[cv2.erode(m,np.ones((19,19),np.uint8))>0]=cv2.GC_FGD
    cv2.grabCut(g,q,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=((q==1)|(q==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(a); a=(l==1+int(np.argmax(s[1:,4]))).astype(np.uint8)
    f,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    a[:]=0; cv2.drawContours(a,f,-1,1,-1)  # skylės užpildomos
    x,y,w,h=cv2.boundingRect(a)
    if k=='soboras': cut=np.zeros_like(a); cv2.fillPoly(cut,[np.array([(0,0),(w,0),(w,184),(146,190),(146,209),(106,213),(104,234),(71,234),(69,213),(28,210),(28,186),(0,181)])+[x,y]],1); a&=cut
    r=np.dstack([g,a*255])[y:y+h,x:x+w]; cv2.imwrite(D+f'sp_{k}.png',r); return r
def hale():  # 1939 m. Sporto halė: ištisinė apsnigta arka, aukšti šviečiantys langai, žemesnis vestibiulis
    W,H=300,250; r=np.zeros((H,W,4),np.uint8); pol=lambda p,c: cv2.fillPoly(r,[np.array(p,np.int32)],(*c,255)); L=lambda p,q,c,t=2: cv2.line(r,p,q,(*c,255),t)
    arc=lambda y,rise,x0=22,x1=278: [(x0+(x1-x0)*i/40, y-rise*np.sin(np.pi*i/40)**.8) for i in range(41)]
    pol(arc(78,56)+[(278,150),(22,150)],(196,166,140))                                   # sniego skliautas
    for i in range(9):
        y=78+i*8; a=np.array(arc(y,56),np.int32); cv2.polylines(r,[a],False,((184,153,128,255) if i%2 else (208,180,154,255)),2)
    for i in (6,13,20,27,34): x=int(22+256*i/40); y=int(78-56*np.sin(np.pi*i/40)**.8); L((x,y),(x,y+72),(168,138,115))
    pol(arc(150,56)+[(278,214),(22,214)],(66,80,102)); cv2.polylines(r,[np.array(arc(150,56),np.int32)],False,(216,190,165,255),5); cv2.polylines(r,[np.array(arc(158,54),np.int32)],False,(62,56,60,255),3)
    for i in range(9):
        x=43+i*24; t=int(168-48*np.sin(np.pi*(x+7-22)/256)**.8); cv2.rectangle(r,(x-2,t-2),(x+16,196),(52,46,48,255),-1); cv2.rectangle(r,(x,t),(x+14,194),(104,186,236,255),-1)
        for y in range(t+14,194,14): L((x,y),(x+14,y),(58,92,122),2)
        L((x+7,t),(x+7,194),(58,92,122),2)
    pol([(4,206),(296,206),(296,214),(4,214)],(206,178,152)); pol([(6,214),(294,214),(294,244),(6,244)],(60,72,92))
    for x in range(16,290,20): cv2.rectangle(r,(x,221),(x+11,236),(96,170,220,255) if x%60!=16 else (58,52,58,255),-1)
    cv2.rectangle(r,(128,218),(172,244),(120,204,250,255),-1); L((150,218),(150,244),(50,60,80)); cv2.rectangle(r,(120,212),(180,218),(212,186,160,255),-1)
    a=(r[...,3]>0).astype(np.uint8); e=a-cv2.erode(a,np.ones((5,5),np.uint8)); r[e>0]=(34,26,26,255); cv2.imwrite(D+'sp_hale.png',r); return r
if __name__=='__main__':
    T=[]
    for k in list(R)+['hale']:
        r=kirpk(k) if k!='hale' else hale(); a=r[...,3:]/255.; o=(r[...,:3]*a+np.array([200,60,200])*(1-a)).astype(np.uint8); s=min(480/o.shape[1],480/o.shape[0]); o=cv2.resize(o,None,fx=s,fy=s); z=np.full((500,500,3),(200,60,200),np.uint8); z[:o.shape[0],:o.shape[1]]=o; cv2.putText(z,f'{k} {r.shape[1]}x{r.shape[0]}',(5,495),0,.6,(255,255,255),2); T.append(z)
    while len(T)%5: T.append(T[0]*0)
    cv2.imwrite('/tmp/zm/sp.png',np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]))
