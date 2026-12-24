from playwright.sync_api import sync_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':844,'height':340},device_scale_factor=2,is_mobile=True,has_touch=True,user_agent=UA); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:150])); lo=[0]; g.on('load',lambda *_:lo.__setitem__(0,lo[0]+1))
    g.goto('http://localhost:8766/index.html'); g.wait_for_timeout(2500); g.screenshot(path='/tmp/tk/t1.png')
    I=lambda t:print(t,g.evaluate("[visualViewport.scale.toFixed(3),innerWidth,innerHeight,JSON.stringify(document.getElementById('stage').getBoundingClientRect())]"))
    I('gulsčias'); g.evaluate("__KS.S.film=1;__KS.S.travel=false;__KS.openCase('c1')"); g.wait_for_timeout(300)
    for _ in range(4): g.evaluate("document.querySelector('.cine,.film')&&__KS.A.skipIntro()"); g.wait_for_timeout(150)
    g.evaluate("document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove());__KS.CS.locs=__KS.CUR.locations.map(l=>l.id);__KS.A.tab('map')"); g.wait_for_timeout(700)
    def tap(sel): g.locator(sel).first.tap(force=True,timeout=5000); g.wait_for_timeout(900)
    g.screenshot(path='/tmp/tk/t1.png'); tap('.mkort[data-v=ext_aidas]'); g.wait_for_timeout(700); print('gatvė',g.evaluate('__KS.CS.msec')); tap('.mrod.r'); print('po rodyklės',g.evaluate("__KS.CS.msec")); g.screenshot(path='/tmp/tk/t2.png'); tap('.namas'); g.evaluate("document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove())"); print('įeita',g.evaluate("__KS.CS.last")); tap('.fig'); print('kalba',g.evaluate("!!document.getElementById('pt')")); g.wait_for_timeout(800); g.screenshot(path='/tmp/tk/t3.png')
    g.set_viewport_size({'width':390,'height':664}); g.wait_for_timeout(1200); I('stačias'); g.screenshot(path='/tmp/tk/t4.png'); g.set_viewport_size({'width':844,'height':340}); g.wait_for_timeout(1200); I('vėl gulsčias'); print('įkelta kartų',lo[0],'klaidos',er); b.close()
from PIL import Image
W=Image.new('RGB',(1688+400,1370),(40,40,40)); y=0
for n in ('t1','t2'): im=Image.open('/tmp/tk/'+n+'.png').convert('RGB'); W.paste(im,(0,y)); y+=im.height+4
im=Image.open('/tmp/tk/t3.png').convert('RGB').resize((844,340)); W.paste(im.crop((0,0,844,340)).resize((400,161)),(1692,0)); im=Image.open('/tmp/tk/t4.png').convert('RGB').resize((390,664)); W.paste(im,(1692,180)); W.crop((0,0,2088,1370)).save('/tmp/tk/tel.png')
