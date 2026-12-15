from playwright.sync_api import sync_playwright
from PIL import Image
import io
shots=[]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)+' '+(e.stack or '')[:400])); pg.on('response', lambda r: errs.append('404 '+r.url) if r.status==404 else None)
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800)
    def setup(cid, flags):
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        pg.evaluate("(()=>{const K=__KS; K.CUR.people.forEach(p=>{if(!K.CS.known.includes(p.id))K.CS.known.push(p.id)}); K.CUR.locations.forEach(l=>{if(!K.CS.locs.includes(l.id))K.CS.locs.push(l.id)});})()")
        for f in flags: pg.evaluate(f"__KS.CS.flags['{f}']=1")
    def snap(n, wait=500):
        pg.wait_for_timeout(wait); pg.evaluate("document.querySelectorAll('.toast').forEach(m=>m.remove())"); shots.append((n, pg.screenshot()))
    # intro image
    pg.evaluate("__KS.S.unlocked.push('c2'); __KS.openCase('c2')"); snap('c2 intro', 1500)
    setup('c1', ['i:kvepalai'])
    pg.evaluate("__KS.A.loc('lobby')"); snap('c1 lobby')
    pg.evaluate("__KS.A.talk('minde')"); snap('minde talk', 1500); pg.evaluate("for(let i=0;i<20;i++)__KS.A.next()")
    pg.evaluate("__KS.A.ask('bag')"); pg.wait_for_timeout(300)
    pg.evaluate("for(let i=0;i<20;i++)__KS.A.next()")
    snap('minde after bag', 1200)
    setup('c2', ['s:marios.prints'])
    pg.evaluate("__KS.A.loc('marios')"); snap('c2 marios')
    pg.evaluate("__KS.A.talk('karina')"); pg.wait_for_timeout(600); pg.evaluate("for(let i=0;i<20;i++)__KS.A.next()")
    pg.evaluate("__KS.A.ask('saw')"); pg.wait_for_timeout(300)
    pg.evaluate("for(let i=0;i<20;i++)__KS.A.next()")
    snap('karina choices', 1200)
    print("dlg", pg.evaluate("(()=>{try{return document.querySelector('.nm2').textContent}catch(e){return String(e)}})()")); pg.evaluate("__KS.A.ask('soft')"); pg.wait_for_timeout(300)
    pg.evaluate("for(let i=0;i<20;i++)__KS.A.next()")
    snap('karina after soft', 1000)
    print('flags', pg.evaluate("Object.keys(__KS.CS.flags).filter(k=>/k_|karin/.test(k))"), pg.evaluate("Object.keys(__KS.CS.items||{}).length"))
    pg.evaluate("__KS.A.epi()"); pg.wait_for_timeout(800)
    for i in range(12):
        t = pg.evaluate("(document.querySelector('.stamp')||{}).textContent||''")
        if 'teismas' in t.lower(): snap('c2 epi variant', 300); break
        pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    setup('c3', ['e:3-B'])
    pg.evaluate("__KS.CS.envAvail.push('3-B')"); pg.evaluate("__KS.A.envScreen('3-B')"); pg.wait_for_timeout(800)
    for i in range(4):
        h = pg.evaluate("!!document.querySelector('.docv .bm')")
        if h: break
        pg.evaluate("__KS.A.dvNext()"); pg.wait_for_timeout(400)
    snap('3-B bodymap', 800)
    setup('c4', [])
    pg.evaluate("__KS.A.envScreen('4-A')"); pg.wait_for_timeout(800)
    for i in range(5):
        h = pg.evaluate("!!document.querySelector('.docv .bm')")
        if h: break
        pg.evaluate("__KS.A.dvNext()"); pg.wait_for_timeout(400)
    snap('4-A bodymap', 800)
    print('errors', errs[:6])
    b.close()
W,H=640,360
sheet=Image.new('RGB',(3*W,((len(shots)+2)//3)*H))
for i,(n,png) in enumerate(shots):
    im=Image.open(io.BytesIO(png)).convert('RGB').resize((W,H)); sheet.paste(im,((i%3)*W,(i//3)*H))
    Image.open(io.BytesIO(png)).convert('RGB').save(f'/home/claude/test/new_{i}.jpg',quality=82)
sheet.save('/home/claude/test/new_sheet.jpg',quality=80)
print([n for n,_ in shots])
