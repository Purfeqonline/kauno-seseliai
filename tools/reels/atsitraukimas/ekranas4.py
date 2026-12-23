import cv2,numpy as np
from playwright.sync_api import sync_playwright
import os,sys
D=float(sys.argv[1]) if len(sys.argv)>1 else 10; os.makedirs('tv4',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':1920,'height':1080},device_scale_factor=2); g=c.new_page()
    g.add_init_script("try{localStorage.setItem('ks_sk','1')}catch(e){};window.__NODL=1;Math.random=(()=>{let s=7;return ()=>{s=(s*16807)%2147483647;return s/2147483647}})()")
    g.clock.install(time=0); g.clock.pause_at(1000); g.goto('http://localhost:8766/index.html'); g.clock.run_for(100); g.wait_for_timeout(1200); g.add_style_tag(content='.fsb,.twx,.foot{display:none!important}')
    g.evaluate("()=>{const T=GAME.assets.titles[2];T[4]=['sninga'];localStorage.setItem('ks_sk','1')}"); g.evaluate("__KS.A.title()")
    g.wait_for_timeout(500); g.clock.pause_at(__import__('datetime').datetime.now()+__import__('datetime').timedelta(seconds=30)) if False else None; print(g.evaluate("document.querySelector('.tsk').src")); g.clock.run_for(2500)  # sniegas jau krenta
    g.evaluate("window.__A=document.getAnimations();__A.forEach(a=>a.pause())"); n=int(D*30); t=0
    for i in range(n):
        g.clock.run_for(33 if i%3 else 34); t+=1000/30
        g.evaluate("t=>{document.getAnimations().forEach(a=>{if(a.playState!=='paused')a.pause();a.currentTime=Math.min(t*1.0,26900)})}",t); cv2.imwrite(f'tv4/{i:04d}.jpg',(lambda q:q if i<165 else cv2.resize(q,(1920,1080),interpolation=cv2.INTER_AREA))(cv2.imdecode(np.frombuffer(g.screenshot(type='jpeg',quality=95),np.uint8),1)),[1,93])
    b.close()
