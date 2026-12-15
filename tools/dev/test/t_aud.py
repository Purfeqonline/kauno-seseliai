import sys, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
import io
outdir = sys.argv[1]; only = sys.argv[2:] 
import os; os.makedirs(outdir, exist_ok=True)
res=[]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800); pg.evaluate("window.__NOTRAVEL=1; window.__FIGALL=1")
    for cid in ['c0','c1','c2','c3','c4']:
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro && __KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        locs = pg.evaluate("__KS.CUR.locations.map(l=>l.id)")
        for l in locs:
            key=f'{cid}_{l}'
            if only and key not in only: continue
            n = pg.evaluate(f"__KS.CUR.people.filter(p=>(p.at||[]).some(r=>r.loc==='{l}')).length")
            if not n: continue
            pg.evaluate(f"__KS.A.loc('{l}')"); pg.wait_for_timeout(900)
            pg.evaluate("document.querySelectorAll('.toast,.mono').forEach(m=>m.remove())")
            pg.screenshot(path=f'{outdir}/{key}.jpg', type='jpeg', quality=85); res.append(key)
    print('errors', errs[:5]); b.close()
print(res)
