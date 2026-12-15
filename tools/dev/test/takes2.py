import sys, os
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genvoice
from prompts.voice2 import V
from concurrent.futures import ThreadPoolExecutor
EX=' Speak at a natural but unhurried pace; pronounce every single word fully and correctly in standard Lithuanian.'
spec={
 'j8gxv9':[('Nuo septynių – trečiame aukšte. Galit paskambinti mano brigadininkei, numeris – vokų sąraše.', " The word 'brigadininkei' is said as bri-ga-di-nin-KEI, with a clear 'ei' ending."),
           ('Nuo septynių – trečiame aukšte. Galit paskambinti mano brigadininkei. Numeris – vokų sąraše.', " Say 'brigadininkei' slowly and clearly: bri-ga-di-nin-kei.")],
 'zaolsg':[('Vilniuje, namie. Miegojau.', " 'namie' is pronounced na-MIE, short and clear.")]*2,
 '107o7er':[('Namie. Skaičiau.', " 'Namie' is pronounced na-MIE, short and clear.")]*2,
 '6l5urp':[('Skydo tatuiruotė… Tai jis. Tikrai jis.', " Say 'tatuiruotė' clearly: ta-tu-i-ruo-tė.")]*2,
 '1pvtyn8':[('…Židinys.', " Say 'Židinys' clearly: ži-di-NYS.")]*2,
}
names=[]
for k,vs in spec.items():
    for i,(txt,hint) in enumerate(vs):
        n=f'v_{k}_x{i+1}'
        v=dict(V['v_'+k]); v['text']=txt; v['style']=v['style']+EX+hint; genvoice.V[n]=v; names.append(n)
with ThreadPoolExecutor(5) as ex: print(list(ex.map(genvoice.tts, names)))
