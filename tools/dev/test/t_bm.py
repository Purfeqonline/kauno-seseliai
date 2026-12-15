from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("__KS.S.unlocked.push('c2'); __KS.openCase('c2')"); pg.wait_for_timeout(900)
    print(pg.evaluate("[...document.querySelectorAll('.cine img')].map(i=>i.getAttribute('src'))"))
    for cid,env in [('c3','3-B'),('c4','4-A')]:
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(200)
        pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
        pg.evaluate(f"__KS.CS.envAvail.push('{env}'); __KS.A.envScreen('{env}')"); pg.wait_for_timeout(600)
        for i in range(5):
            if pg.evaluate("!!document.querySelector('.docv .bm')"): break
            pg.evaluate("__KS.A.dvNext()"); pg.wait_for_timeout(300)
        pg.evaluate("__KS.A.dvZoom && __KS.A.dvZoom()"); pg.wait_for_timeout(500)
        el = pg.query_selector('.docv .page')
        el.screenshot(path=f'/home/claude/test/bm_{cid}.png', scale='device')
    b.close()
