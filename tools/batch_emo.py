import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts')]; import chars, genr
from concurrent.futures import ThreadPoolExecutor
NEED = json.load(open(os.environ.get('NEED', 'need.json')))
todo=[(c,e) for c,es in NEED.items() for e in es if e!='calm' and not os.path.exists(f'p/{c}_{e}.png')]
print(len(todo),'to do')
def job(ce):
    c,e=ce
    return genr.genr(f'p/{c}_{e}.png','google:4@3','0.5K', chars.EDIT + chars.EMO[e] + '.', [f'p/{c}_calm.png'])
with ThreadPoolExecutor(6) as ex: res=list(ex.map(job, todo))
print('failed', [t for t,r in zip(todo,res) if not r])
