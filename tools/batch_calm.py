import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts')]; import chars, genr
from concurrent.futures import ThreadPoolExecutor
todo=[c for c in chars.C if not os.path.exists(f'p/{c}_calm.png')]
def job(c):
    return genr.genr(f'p/{c}_calm.png','google:4@3','0.5K', chars.STYLE_NEW + chars.C[c] + ' Expression: ' + chars.EMO['calm'] + '.', ['p/elena_calm.png'])
with ThreadPoolExecutor(6) as ex: print(list(zip(todo, ex.map(job, todo))))
