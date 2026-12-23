# Viso paveikslo surinkimas iš dalių. python3 surinkti.py pries – iki priekio; python3 surinkti.py – viskas
import sys,cv2,numpy as np,shutil,os
from plyteles import *
import plyteles as PL, plyteles2 as P2
def pilonas():
    a=cv2.imread(D+'qt.png'); b=cv2.imread(D+'qt2.png'); s=a.copy(); s[312:352,742:772]=a[268:308,742:772]; m=np.zeros(a.shape[:2],np.uint8)
    cv2.fillPoly(m,[np.array([(714,188),(730,186),(744,185),(771,196),(771,203),(779,211),(779,217),(771,221),(771,246),(773,247),(773,252),(770,255),(770,347),(742,335),(742,354),(733,354),(712,340),(712,250),(710,243),(710,238),(713,237),(713,214),(706,207),(706,202),(714,199)])],1)
    for x0,x1,y0 in((722,724,160),(732,734,158),(741,743,158),(750,752,161),(760,762,165)): m[y0:200,x0:x1+1]=1
    b[m>0]=s[m>0]; cv2.imwrite(D+'qt3.png',b)
def dek(b,f,x,y,w,h,m,ton=.8):   # įdeda dalį su kauke (0..1 pilno paveikslo koordinatėmis ×Z)
    R=(slice(y*Z,(y+h)*Z),slice(x*Z,(x+w)*Z)); t=cv2.resize(cv2.imread(D+f),(w*Z,h*Z),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); g=cv2.resize(cv2.imread(D+'p_gidas.png'),(1376*Z,768*Z)).astype(np.float32)[R]
    G=lambda i:cv2.resize(cv2.GaussianBlur(cv2.resize(i,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),13),(i.shape[1],i.shape[0]),interpolation=cv2.INTER_CUBIC).mean(2,keepdims=True)
    q=np.clip((G(g)+4)/(G(t)+4),.6,1.15)**ton; t=np.clip(t*q,0,255); mm=m[R][...,None]; b[R]=b[R]*(1-mm)+t*mm; return b
def kau(P,bl=2.): m=np.zeros((768*Z,1376*Z),np.float32); [cv2.fillPoly(m,[(np.array(p)*Z).astype(np.int32)],1) for p in P]; return cv2.GaussianBlur(m,(0,0),bl*Z)
def pries():
    shutil.copy(D+'pl_1.png',D+'pl.png'); shutil.copy(D+'pl_done_1.png',D+'pl_done.png'); lipdyk('e','qe.png'); b=drobe().astype(np.float32)
    b=dek(b,'qs.png',365,165,270,151,kau([[(378,190),(520,190),(520,250),(508,262),(508,283),(436,283),(420,262),(378,262)]],3))
    pilonas(); T=kau([[(884,392),(958,388),(958,374),(996,360),(996,356),(1016,356),(1016,374),(1046,382),(1046,350),(1070,350),(1072,384),(1112,384),(1112,374),(1136,374),(1140,388),(1326,392),(1326,572),(884,572)]],2.2); b=dek(b,'qt3.png',880,325,450,251,T)
    cv2.imwrite(D+'pl_2.png',b.clip(0,255).astype(np.uint8)); return b
if __name__=='__main__':
    b=pries()
    if len(sys.argv)<2:
        g=kau([[(612,420),(1376,420),(1376,768),(612,768)]],9); br=kau([[(884,300),(1326,300),(1326,520),(1210,548),(1120,548),(1040,540),(960,530),(884,520)]],5); b=dek(b,sys.argv[2] if 0 else 'qg2.png',580,324,796,444,g*(1-br)); b=dek(b,'qf2.png',0,411,640,357,kau([[(0,455),(500,440),(612,440),(612,768),(0,768)],[(0,380),(100,380),(130,420),(130,470),(0,470)]],6)*(np.arange(768*Z)[:,None]>415*Z)); cv2.imwrite(D+'pl_3.png',b.clip(0,255).astype(np.uint8))
