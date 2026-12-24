"""Miesto dalys: ar pulteliu (kairėn / dešinėn, OK) pasiekiama kiekviena atrakinta vieta ir ar į ją įeinama; ar iš pastato grįžtama į gatvę."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
ok=True
with sync_playwright() as p:
    b,c,g=start(p)
    cl=lambda: g.evaluate("document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove())")
    N=lambda: g.evaluate("()=>[...document.querySelectorAll('.namas')].map(e=>e.dataset.v)"); K=lambda: g.evaluate("__KS.CS.msec"); KF=lambda: g.evaluate("()=>{const f=document.querySelector('.kf');return f?f.dataset.a+':'+f.dataset.v:'-'}")
    for cid in ('c1','c2','c3','c4'):
        case(g,cid); g.evaluate("window.__NOTRAVEL=1;__KS.S.speed=3;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id)"); cl(); g.evaluate("__KS.A.tab('map')"); g.wait_for_timeout(120)
        g.keyboard.press('ArrowDown'); g.wait_for_timeout(60)
        if not KF().startswith('durys'): g.keyboard.press('ArrowUp'); g.wait_for_timeout(60)
        for _ in range(12): g.keyboard.press('ArrowLeft'); g.wait_for_timeout(30)
        seen=[]; par=[]
        for _ in range(30):
            k=K(); par.append(k) if k not in par else None
            f=KF(); seen.append(f) if f not in seen else None
            g.keyboard.press('ArrowRight'); g.wait_for_timeout(40)
        got=[x.split(':',1)[1] for x in seen if x.startswith('durys')]
        need=g.evaluate("()=>__KS.CUR.locations.filter(l=>!l.parent).map(l=>l.id)"); pl=g.evaluate("()=>{const E=GAME.assets.ext[__KS.CUR.id];return __KS.CUR.locations.filter(l=>!l.parent&&(E[l.id]||[])[0]==='ext_aidas').map(l=>l.id)}")
        miss=[x for x in need if x not in got and not ('@P' in got and x in pl)]; print(cid,'dalys',par,'| durys',got,'| trūksta',miss); ok&=not miss
        # įeiti į kiekvienas duris su OK ir grįžti
        for k in par:
            g.evaluate("k=>{__KS.A.tab('map');__KS.A.dalis(k)}",k); g.wait_for_timeout(40)
            for v in N():
                g.evaluate("()=>{__KS.A.tab('map')}"); g.evaluate("k=>{if(__KS.CS.msec!==k)__KS.A.dalis(k)}",k); cl(); g.evaluate("v=>__KS.A.durys(v)",v); g.wait_for_timeout(60); cl()
                if v=='@P':
                    r=g.evaluate("()=>[...document.querySelectorAll('.pin')].map(e=>e.dataset.v)"); bad=[x for x in pl if x not in r]; print('   planas',r,'išėjimas',g.evaluate("()=>!!document.querySelector('.msecs [data-a=dalis]')")); ok&=not bad
                    g.evaluate("v=>__KS.A.loc(v)",r[0]); g.wait_for_timeout(50); g.evaluate("__KS.A.tab('map')"); ok&=K()=='P'; g.evaluate("()=>document.querySelector('.msecs [data-a=dalis]').click()"); g.wait_for_timeout(50); ok&=K()==k
                else:
                    inn=g.evaluate("()=>(document.getElementById('locfs')?1:0)+':'+__KS.CS.last"); good=inn=='1:'+v; ok&=good
                    if not good: print('   NEĮĖJO',k,v,inn)
                    g.evaluate("__KS.A.tab('map')"); g.wait_for_timeout(30); ok&=K()==k
                    if K()!=k: print('   grįžus kita dalis',k,K())
    print(g.er); print('GERAI' if ok and not g.er else 'BLOGAI'); b.close()
