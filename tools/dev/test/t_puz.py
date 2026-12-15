from playwright.sync_api import sync_playwright
from PIL import Image
import io
shots=[]
P={'c1':['c1_debt','c1_cam'],'c2':['c2_phone'],'c3':['c3_cam','c3_note'],'c4':['c4_cam','c4_phone']}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800)
    for cid,ps in P.items():
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        for pid in ps:
            pg.evaluate(f"__KS.openPuzzle('{pid}')"); pg.wait_for_timeout(1500)
            shots.append(pg.screenshot())
            pg.evaluate("__KS.A.closeModal()"); pg.wait_for_timeout(200)
    # talk screen in moved state: c1 Paulius yard
    pg.evaluate("__KS.openCase('c1')"); pg.wait_for_timeout(200)
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
    pg.evaluate("__KS.CS.flags['s:stage.crate']=1; __KS.A.loc('yard')"); pg.wait_for_timeout(500)
    shots.append(pg.screenshot())
    pg.evaluate("__KS.A.talk('paulius')"); pg.wait_for_timeout(1200)
    shots.append(pg.screenshot())
    # docs: 2-E, 4-E
    pg.evaluate("__KS.openCase('c2')"); pg.wait_for_timeout(200); pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
    pg.evaluate("__KS.A.envScreen('2-E')"); pg.wait_for_timeout(500); shots.append(pg.screenshot())
    pg.click('[data-a="dvMask"]'); pg.wait_for_timeout(300); shots.append(pg.screenshot())
    pg.evaluate("document.querySelectorAll('.docv').forEach(m=>m.remove())")
    pg.evaluate("__KS.S.unlocked.push('c4'); __KS.openCase('c4')"); pg.wait_for_timeout(200); pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
    pg.evaluate("__KS.A.envScreen('4-E')"); pg.wait_for_timeout(300)
    for _ in range(2): pg.click('[data-a="dvNext"]'); pg.wait_for_timeout(300)
    shots.append(pg.screenshot())
    print('errors', errs[:5])
    b.close()
W,H=640,360
sheet=Image.new('RGB',(3*W,((len(shots)+2)//3)*H))
for i,png in enumerate(shots):
    sheet.paste(Image.open(io.BytesIO(png)).convert('RGB').resize((W,H)),((i%3)*W,(i//3)*H))
sheet.save('/home/claude/test/puz_sheet.jpg',quality=82)
