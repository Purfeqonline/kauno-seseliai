from playwright.sync_api import sync_playwright
import json,sys
URL='http://localhost:8766/index.html'
def start(p, vw=1920, vh=1080, dpr=1, ua=None, args=()):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required',*args])
    kw=dict(viewport={'width':vw,'height':vh},device_scale_factor=dpr)
    if ua: kw['user_agent']=ua
    c=b.new_context(**kw); g=c.new_page(); g.er=[]
    g.on('pageerror',lambda e:g.er.append('JS '+str(e)[:300])); g.on('response',lambda r:g.er.append(f'{r.status} {r.url}') if r.status>=400 and 'api/' not in r.url else None)
    g.on('requestfailed',lambda r: None)
    g.goto(URL); g.wait_for_timeout(500); g.evaluate("window.__NODL=1")
    return b,c,g
def case(g,cid,travel=False,unlock=True):
    g.evaluate(f"__KS.S.film=1;__KS.S.travel={'true' if travel else 'false'};if(!__KS.S.unlocked.includes('{cid}'))__KS.S.unlocked.push('{cid}');__KS.openCase('{cid}')"); g.wait_for_timeout(150)
    for _ in range(4):
        if g.evaluate("!!document.querySelector('.cine,.film')"): g.evaluate("__KS.A.skipIntro()"); g.wait_for_timeout(120)
