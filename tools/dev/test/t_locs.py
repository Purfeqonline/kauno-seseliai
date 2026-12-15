from playwright.sync_api import sync_playwright
from PIL import Image
import io, json
shots=[]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800); pg.evaluate("window.__NOTRAVEL=1")
    for cid in ['c1','c2','c3','c4']:
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        # visi asmenys žinomi, visos vietos atrakintos
        pg.evaluate("(()=>{const K=__KS; K.CUR.people.forEach(p=>{if(!K.CS.known.includes(p.id))K.CS.known.push(p.id)}); K.CUR.locations.forEach(l=>{if(!K.CS.locs.includes(l.id))K.CS.locs.push(l.id)});})()")
        locs = pg.evaluate("__KS.CUR.locations.map(l=>l.id)")
        for l in locs:
            pg.evaluate(f"__KS.A.loc('{l}')"); pg.wait_for_timeout(350)
            pg.evaluate("document.querySelectorAll('.toast,.modal').forEach(m=>m.remove())")
            shots.append((cid+' '+l, pg.screenshot()))
    print('errors', errs[:5])
    b.close()
W,H=480,270
sheet=Image.new('RGB',(4*W,((len(shots)+3)//4)*H))
for i,(n,png) in enumerate(shots):
    im=Image.open(io.BytesIO(png)).convert('RGB').resize((W,H))
    sheet.paste(im,((i%4)*W,(i//4)*H))
sheet.save('/home/claude/test/locs_sheet.jpg',quality=80)
print(len(shots))
