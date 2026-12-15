from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800); pg.evaluate("window.__NOTRAVEL=1")
    for cid,secs in [('c0',[None]),('c2',[None,'B']),('c3',[None])]:
        pg.evaluate(f"__KS.S.unlocked.push('{cid}'); __KS.openCase('{cid}')"); pg.wait_for_timeout(300)
        pg.evaluate("__KS.A.skipIntro && __KS.A.skipIntro(); document.querySelectorAll('.modal').forEach(m=>m.remove())")
        for s in secs:
            pg.evaluate("__KS.A.tab('map')") if s is None else pg.evaluate(f"__KS.A.msec('{s}')")
            pg.wait_for_timeout(900); pg.evaluate("document.querySelectorAll('.toast').forEach(m=>m.remove())")
            pg.screenshot(path=f'/home/claude/test/send/Zemelapis_{cid}_{s or "A"}.jpg', type='jpeg', quality=88)
    print(errs); b.close()
