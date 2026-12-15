from playwright.sync_api import sync_playwright
from PIL import Image
import io
shots=[]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('response', lambda r: errs.append('404 '+r.url) if r.status==404 else None)
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800); pg.evaluate("window.__NOTRAVEL=1")
    def setup(cid):
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        pg.evaluate("(()=>{const K=__KS; K.CUR.people.forEach(p=>{if(!K.CS.known.includes(p.id))K.CS.known.push(p.id)}); K.CUR.locations.forEach(l=>{if(!K.CS.locs.includes(l.id))K.CS.locs.push(l.id)});})()")
    for cid,loc in [('c1','sanciai'),('c2','ratas'),('c3','plovykla'),('c4','restoranas')]:
        setup(cid)
        pg.evaluate("__KS.A.tab('map')"); pg.wait_for_timeout(700); shots.append((cid+' map', pg.screenshot()))
        pg.evaluate("__KS.A.msec('B')"); pg.wait_for_timeout(700); shots.append((cid+' map B', pg.screenshot()))
        pg.evaluate(f"__KS.A.loc('{loc}')"); pg.wait_for_timeout(700); pg.evaluate("document.querySelectorAll('.toast').forEach(m=>m.remove())"); shots.append((cid+' '+loc, pg.screenshot()))
    print('errors', errs[:8])
    b.close()
W,H=640,360
sheet=Image.new('RGB',(3*W,((len(shots)+2)//3)*H))
for i,(n,png) in enumerate(shots):
    im=Image.open(io.BytesIO(png)).convert('RGB'); im.save(f'/home/claude/test/s_{i}.jpg',quality=85); sheet.paste(im.resize((W,H)),((i%3)*W,(i//3)*H))
sheet.save('/home/claude/test/sec_sheet.jpg',quality=82)
