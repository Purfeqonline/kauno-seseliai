"""Ar kiekviena vieta matoma bent viename žemėlapio lape. Reikia serverio: python3 -m http.server 8766 -d public"""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1920,'height':1080}); g.goto('http://localhost:8766/index.html'); g.wait_for_timeout(500); blogai=0
    for cid in ('c0','c1','c2','c3','c4'):
        g.evaluate(f"__KS.S.film=1;__KS.S.travel=false;__KS.S.unlocked=['c0','c1','c2','c3','c4'];__KS.openCase('{cid}')"); g.wait_for_timeout(150)
        for _ in range(4): g.evaluate("document.querySelector('.cine,.film')&&__KS.A.skipIntro()"); g.wait_for_timeout(120)
        g.evaluate("document.querySelectorAll('.modal,.docv').forEach(m=>m.remove());__KS.A.tab('map')"); pr=g.evaluate("[__KS.CS.msec,[...document.querySelectorAll('.pin')].map(x=>x.dataset.v).join()]")
        g.evaluate("__KS.CS.locs=__KS.CUR.locations.map(l=>l.id)"); W=set()
        for k in g.evaluate("['P',...Object.keys(ART.ATLAS.sheets)]"):
            if k=='P' and g.evaluate("__KS.CUR.map.kind!=='plan'"): continue
            g.evaluate("k=>__KS.A.msec(k)",k); W|=set(g.evaluate("[...document.querySelectorAll('.pin')].map(x=>x.dataset.v)"))
        nr=[l for l in g.evaluate("__KS.CUR.locations.filter(l=>!l.parent).map(l=>l.id)") if l not in W]; blogai+=len(nr); print(cid,'pirmas lapas',pr,'nematomos vietos:',nr or 'nėra')
    b.close(); print('GERAI' if not blogai else 'BLOGAI')
