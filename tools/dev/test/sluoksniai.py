"""Telefono vaizdo sluoksnių atmintis (blogiausias atvejis: kiekvienas sluoksnis piešiamas ekrano tankiu)."""
import sys
from playwright.sync_api import sync_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
def main(port):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required'])
        for nm,w,h in (('stačias',390,664),('gulsčias',844,340)):
            c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=3,is_mobile=True,has_touch=True,user_agent=UA); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:150])); nav=[0]; g.on('framenavigated',lambda f:nav.__setitem__(0,nav[0]+1))
            s=c.new_cdp_session(g); L=[]; s.on('LayerTree.layerTreeDidChange',lambda e: L.append(e.get('layers')) if e.get('layers') else None);
            g.goto(f'http://localhost:{port}/index.html'); s.send('DOM.enable'); s.send('DOM.getDocument'); s.send('LayerTree.enable'); g.wait_for_timeout(2500)
            def m(t,ms=1200):
                g.wait_for_timeout(ms); ls=L[-1] if L else []; ps=g.evaluate("[visualViewport.scale,innerWidth,innerHeight,document.getElementById('stage').getBoundingClientRect().width]"); k=3*ps[0]
                big=[x for x in ls if x['drawsContent'] and x['width']*x['height']>4e5]; tot=sum(x['width']*x['height'] for x in ls if x['drawsContent'])*k*k*4/1e6
                det=sorted([(round(x['width']),round(x['height'])) for x in big],reverse=True)[:7]
                print(f"{nm} {t:14} sluoksnių {len(ls):3} didelių {len(big):2} ≈ {tot:6.0f} MB  | mastelis {ps[0]:.2f} langas {ps[1]}×{ps[2]} scena {ps[3]:.0f} {det}")
            m('pradžia',8000)
            g.evaluate("__KS.S.film=1;__KS.S.travel=false;window.__NOTRAVEL=1;__KS.openCase('c1')"); g.wait_for_timeout(200)
            for _ in range(4): g.evaluate("document.querySelector('.cine,.film')&&__KS.A.skipIntro()"); g.wait_for_timeout(120)
            cl=lambda: g.evaluate("document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove())"); cl(); m('byla'); g.evaluate("__KS.CS.locs=__KS.CUR.locations.map(l=>l.id);__KS.A.tab('map')"); m('žemėlapis'); g.evaluate("__KS.A.loc('yard')"); m('kiemas',2500); cl(); g.evaluate("__KS.A.loc('sanciai')"); m('baras',2500); cl(); g.evaluate("__KS.A.talk('erna')"); m('pokalbis',1500); g.screenshot(path=f'tel_{nm}_{port}.png'); print('   perkrovimai',nav[0]-1,'klaidos',er); c.close()
        b.close()
main(sys.argv[1])
