import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H=1600,900; K=2
im=Image.new('RGB',(W*K,H*K),'#1d2328'); d=ImageDraw.Draw(im)
def spline(pts,n=200):
    P=np.array(pts,float); t=np.linspace(0,1,len(P)); tt=np.linspace(0,1,n)
    # Catmull-Rom via simple interpolation
    out=[]
    for i in range(len(P)-1):
        p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,len(P)-1)]
        for s in np.linspace(0,1,30,endpoint=False):
            s2=s*s;s3=s2*s
            out.append(0.5*((2*p1)+(-p0+p2)*s+(2*p0-5*p1+4*p2-p3)*s2+(-p0+3*p1-3*p2+p3)*s3))
    out.append(P[-1]); return [(x*K,y*K) for x,y in out]
def line(pts,w,c):
    q=spline(pts); d.line(q,fill=c,width=w*K,joint='curve')
    for x,y in (q[0],q[-1]): d.ellipse([x-w*K/2,y-w*K/2,x+w*K/2,y+w*K/2],fill=c)
def poly(pts,c): d.polygon([(x*K,y*K) for x,y in pts],fill=c)
# miškai / parkai
G='#22392a'
for pts in [[(880,300),(960,280),(1000,330),(960,380),(890,370)],  # Ąžuolynas
            [(980,640),(1120,620),(1220,700),(1150,780),(1000,760)], # Panemunės šilas
            [(1080,120),(1260,100),(1300,190),(1150,230)], # Kleboniškio miškas
            [(380,560),(470,560),(480,620),(400,640)], # Aleksoto parkas
            [(120,600),(260,580),(300,680),(160,720)],
            [(1300,560),(1380,540),(1400,620),(1320,640)]]:
    poly(pts,G)
# užstatyti kvartalai (šviesesnis fonas)
U='#2a3036'
for pts in [[(540,420),(820,400),(860,480),(600,500)],[(600,250),(980,220),(1000,420),(700,430)],[(250,120),(560,100),(560,380),(300,400)],[(480,560),(900,580),(1000,640),(460,700)],[(1000,300),(1300,280),(1300,460),(1000,470)]]:
    poly(pts,U)
# marios
poly([(1250,520),(1330,470),(1460,450),(1600,430),(1600,760),(1480,740),(1380,690),(1300,640),(1260,590)],'#24455c')
# upės
R='#24455c'
line([(0,520),(200,515),(380,500),(520,470)],46,R)                          # Nemunas žemiau santakos
line([(520,470),(600,520),(700,545),(800,560),(900,585),(1000,600),(1120,600),(1200,575),(1265,550)],48,R) # Nemunas aukščiau
line([(720,0),(690,90),(640,190),(600,280),(560,370),(520,470)],32,R)     # Neris
poly([(640,530),(760,545),(780,566),(650,560)],'#1d2328')                  # Nemuno sala (arena)
# keliai
Rd='#8a7550'
for pts,w in [([(530,455),(640,448),(800,440)],7),                          # Vilniaus g. + Laisvės al.
              ([(800,440),(880,390),(960,320),(1080,230),(1250,160),(1600,90)],8), # Savanorių pr. -> A1
              ([(560,495),(700,510),(860,535),(980,545)],6),                # K. Mindaugo pr.
              ([(980,430),(1120,440),(1260,440),(1600,400)],7),             # Pramonės pr.
              ([(570,420),(620,300),(670,170),(705,0)],6),                  # Jonavos g.
              ([(480,430),(380,410),(200,380),(0,350)],6),                  # Raudondvario pl.
              ([(470,440),(430,330),(360,200),(310,0)],6),                  # Baltų pr. (Šilainiai)
              ([(580,500),(560,600),(540,720),(520,900)],6),                # per Aleksoto tiltą
              ([(760,530),(820,620),(980,700),(1180,780),(1400,880)],6),     # Šančiai - Panemunė
              ([(820,420),(850,300),(860,150),(880,0)],5),                  # Kalniečių g.
              ([(1240,450),(1270,560)],5),                                  # į Pažaislį / užtvanką
              ([(700,440),(720,330),(760,250)],4),([(900,370),(1050,380)],4),([(640,600),(780,640)],4),([(300,250),(520,260)],4)]:
    line(pts,w,Rd)
im=im.resize((W,H),Image.LANCZOS); im.save('sketch.png'); print('ok')
