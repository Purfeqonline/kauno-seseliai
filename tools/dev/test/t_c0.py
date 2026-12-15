from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800)
    pg.evaluate("__KS.openCase('c0')"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.skipIntro()"); pg.wait_for_timeout(300)
    # uždaryti voko modalą jei yra
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
    pg.evaluate("__KS.A.loc('poilsis')"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.spot('bin')"); pg.wait_for_timeout(1500)
    pg.screenshot(path='/home/claude/test/pz_torn1.png')
    # išspręsti
    for _ in range(10):
        st = pg.evaluate("(()=>{const z=__KS.puz;return z&&z.perm?{perm:z.perm,rot:z.rot}:null})()")
        if not st: break
        perm=st['perm']; done=True
        for i,x in enumerate(perm):
            if x!=i:
                j=perm.index(i); pg.click(f'.pc[data-v="{i}"]'); pg.click(f'.pc[data-v="{j}"]'); done=False; break
        if done: break
    pg.wait_for_timeout(700); pg.screenshot(path='/home/claude/test/pz_torn2.png')
    pg.click('[data-a="pzDone"]'); pg.wait_for_timeout(400)
    print('bin solved', pg.evaluate("__KS.CS.flags['p:c0_torn']"), pg.evaluate("__KS.CS.flags['s:poilsis.bin']"))
    pg.evaluate("__KS.A.loc('postas')"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.spot('monitor')"); pg.wait_for_timeout(500)
    pg.click('[data-a="pzF"][data-v="1"]'); pg.click('[data-a="pzMark"]'); pg.wait_for_timeout(300)
    pg.click('[data-a="pzF"][data-v="1"]'); pg.click('[data-a="pzF"][data-v="1"]'); pg.wait_for_timeout(300)
    pg.screenshot(path='/home/claude/test/pz_cam1.png')
    pg.click('[data-a="pzMark"]'); pg.wait_for_timeout(400); pg.screenshot(path='/home/claude/test/pz_cam2.png')
    pg.click('[data-a="pzDone"]'); pg.wait_for_timeout(300)
    print('cam', pg.evaluate("__KS.CS.flags['s:postas.monitor']"))
    pg.evaluate("__KS.A.spot('phone')"); pg.wait_for_timeout(400)
    for n in [1,2,3]: pg.click(f'.dot[data-v="{n}"]')
    pg.click('[data-a="pzUnlock"]'); pg.wait_for_timeout(300)
    for n in [1,4,7,8]: pg.click(f'.dot[data-v="{n}"]')
    pg.wait_for_timeout(200); pg.screenshot(path='/home/claude/test/pz_pat1.png')
    pg.click('.dot[data-v="9"]'); pg.click('[data-a="pzUnlock"]'); pg.wait_for_timeout(300)
    pg.click('[data-a="pzDone"]'); pg.wait_for_timeout(300)
    print('phone', pg.evaluate("__KS.CS.flags['s:postas.phone']"))
    # combo
    pg.evaluate("__KS.A.spot('desk')"); pg.evaluate("__KS.A.loc('poilsis')"); pg.evaluate("__KS.A.spot('fridge')"); pg.wait_for_timeout(200)
    pg.evaluate("__KS.A.tab('items')"); pg.wait_for_timeout(300)
    pg.evaluate("__KS.A.item('lekste')"); pg.wait_for_timeout(200)
    pg.screenshot(path='/home/claude/test/pz_items.png')
    pg.click('[data-a="comboPick"]'); pg.wait_for_timeout(200); pg.click('[data-a="combo"][data-v="sakute"]'); pg.wait_for_timeout(300)
    pg.screenshot(path='/home/claude/test/pz_combo.png')
    pg.click('[data-a="comboOk"]')
    print('combo', pg.evaluate("__KS.CS.flags['k:lekste+sakute']"))
    # vokas ekrane – trafaretas
    pg.evaluate("__KS.A.envScreen('0-A')"); pg.wait_for_timeout(400)
    pg.click('[data-a="dvNext"]'); pg.wait_for_timeout(300); pg.screenshot(path='/home/claude/test/pz_wg1.png')
    pg.click('[data-a="dvMask"]'); pg.wait_for_timeout(300); pg.screenshot(path='/home/claude/test/pz_wg2.png')
    pg.click('[data-a="dvNext"]'); pg.click('[data-a="dvNext"]'); pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/test/pz_jig.png')
    print('errors', errs[:5])
    b.close()
