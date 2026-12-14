import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts')]; import scenes, genr
from concurrent.futures import ThreadPoolExecutor
todo=[k for k in scenes.S if not os.path.exists(f's/{k}.png')]
print(len(todo),'to do')
def job(k): return genr.genr(f's/{k}.png','google:4@3','0.5K', scenes.SREF + scenes.SSTYLE + scenes.S[k], ['s/c1_street.png'])
with ThreadPoolExecutor(6) as ex: res=list(ex.map(job, todo))
print('failed', [t for t,r in zip(todo,res) if not r])
