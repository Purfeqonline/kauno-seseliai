from playwright.sync_api import sync_playwright
from PIL import Image
import io
shots=[]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('response', lambda r: errs.append('404 '+r.url) if r.status==404 else None)
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(900)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(900)
    def snap(n, wait=500):
        pg.wait_for_timeout(wait); shots.append((n, pg.screenshot()))
    snap('title', 800)
    pg.evaluate("__KS.A.settings()"); snap('settings')
    def setup(cid, flags=()):
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        pg.evaluate("(()=>{const K=__KS; K.CUR.people.forEach(p=>{if(!K.CS.known.includes(p.id))K.CS.known.push(p.id)}); K.CUR.locations.forEach(l=>{if(!K.CS.locs.includes(l.id))K.CS.locs.push(l.id)});})()")
        for f in flags: pg.evaluate(f"__KS.CS.flags['{f}']=1")
    setup('c3')
    pg.evaluate("__KS.A.tab('map')"); snap('map c3')
    pg.click('.pin[data-v="sodas"]'); pg.wait_for_timeout(700); snap('travel 1', 0)
    pg.wait_for_timeout(1500); snap('arrival ext', 0)
    pg.wait_for_timeout(3000); snap('sodas loc + snow', 300)
    setup('c2', ['s:marios.prints'])
    pg.evaluate("window.__NOTRAVEL=1; __KS.A.loc('marios')"); pg.wait_for_timeout(500)
    pg.evaluate("__KS.A.talk('karina')"); pg.wait_for_timeout(2500); snap('karina talk', 0)
    print('blink imgs', pg.evaluate("document.querySelectorAll('#pt .bl').length"))
    # tension
    pg.evaluate("__KS.A.endTalk()")
    # board
    pg.evaluate("__KS.CS.items.push('salikas2','pedsakai','sedyne'); __KS.CS.facts.push({t:'Karina: prieš atvažiuojant „Golf“ (~03:20) šaliko ant prieplaukos nebuvo.',n:0})")
    pg.evaluate("__KS.A.tab('board')"); snap('board')
    pg.evaluate("__KS.A.bPick('p:karina')"); pg.evaluate("__KS.A.bPick('i:salikas2')"); pg.evaluate("__KS.A.bPick('p:lukas')"); pg.evaluate("__KS.A.bPick('i:pedsakai')"); snap('board links')
    # two players vote
    pg.evaluate("__KS.S.players=2")
    pg.evaluate("__KS.A.tab('accuse')"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.accStart && __KS.A.accStart()"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.accPick('1')"); snap('vote 1')
    pg.evaluate("__KS.A.votePick('1')"); pg.wait_for_timeout(500); pg.evaluate("__KS.A.votePick('4')"); snap('vote disagree')
    print('errors', errs[:8])
    b.close()
W,H=640,360
sheet=Image.new('RGB',(3*W,((len(shots)+2)//3)*H))
for i,(n,png) in enumerate(shots):
    im=Image.open(io.BytesIO(png)).convert('RGB'); im.save(f'/home/claude/test/f_{i}.jpg',quality=85); sheet.paste(im.resize((W,H)),((i%3)*W,(i//3)*H))
sheet.save('/home/claude/test/feat_sheet.jpg',quality=82)
print([n for n,_ in shots])
