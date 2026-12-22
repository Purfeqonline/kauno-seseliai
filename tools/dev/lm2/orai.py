import sys; sys.path[:0]=['/home/claude/kauno-seseliai/tools/dev/wxvar','/home/claude/kauno-seseliai/tools']
import run,genr
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/kauno-seseliai/tools/dev/lm2/'
SRC={'karo':'karo_1','britanika':'britanika_2','respublika':'respublika_3'}; NM=sys.argv[1:]
V={'diena':run.GREY,'diena_sauleta':run.SUN,'diena_slapia':run.WETD,'naktis_slapia':run.WETN}
def go(j):
    k,v=j; return genr.genr(f'{O}{k}__{v}.png','google:4@3','0.5K',V[v]+(' The building is an empty ruin: every window opening stays black, no light inside.' if k=='respublika' else '')+run.KEEP,[f'{O}{SRC[k]}.png'])
with ThreadPoolExecutor(4) as ex: print(list(ex.map(go,[(k,v) for k in NM for v in V])))
