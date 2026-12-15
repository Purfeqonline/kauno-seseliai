from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1920,'height':1080})
    bad=[]; pg.on('response', lambda r: bad.append(r.url) if r.status>=400 else None)
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(600); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(600)
    pg.evaluate("window.__NOTRAVEL=1; window.__FIGALL=1; __KS.S.unlocked.push('c1'); __KS.openCase('c1')"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.skipIntro && __KS.A.skipIntro(); document.querySelectorAll('.modal').forEach(m=>m.remove())")
    pg.evaluate("__KS.A.loc('admin')"); pg.wait_for_timeout(900)
    print(pg.evaluate("[...document.querySelectorAll('.fgl')].map(e=>e.outerHTML.slice(0,200)+' | '+getComputedStyle(e).zIndex)"))
    print(pg.evaluate("[...document.querySelectorAll('.fig, .person, [class*=fig]')].slice(0,4).map(e=>e.className+' z'+getComputedStyle(e).zIndex+' '+e.parentElement.className)"))
    print(pg.evaluate("__KS.CUR.locations.find(l=>l.id==='admin').fg"), bad)
    b.close()
