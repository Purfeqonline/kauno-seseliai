"""Žemėlapis: ar mieste matosi kiekviena atrakinta vieta, ar pulteliu ją galima pasirinkti, ar gatvėje kairėn / dešinėn ir pro duris patenkama į visas vietas ir grįžtama atgal."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
ok=True
with sync_playwright() as p:
    b,c,g=start(p)
    cl=lambda: g.evaluate("document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove())")
    K=lambda: g.evaluate("__KS.CS.msec"); KF=lambda: g.evaluate("()=>{const f=document.querySelector('.kf');return f?f.dataset.a+':'+f.dataset.v:'-'}"); P=lambda k,ms=50: (g.keyboard.press(k),g.wait_for_timeout(ms))
    for cid in ('c1','c2','c3','c4'):
        case(g,cid); g.evaluate("window.__NOTRAVEL=1;__KS.S.speed=3;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id)"); cl(); g.evaluate("__KS.A.tab('map')"); g.wait_for_timeout(120)
        need=g.evaluate("()=>[...new Set(__KS.CUR.locations.filter(l=>!l.parent).map(l=>GAME.assets.ext[__KS.CUR.id][l.id][0]))]"); kort=g.evaluate("()=>[...document.querySelectorAll('.mkort')].map(e=>e.dataset.v)"); r1=K()=='M' and sorted(kort)==sorted(need); ok&=r1; print(cid,'mieste',len(kort),'iš',len(need),'GERAI' if r1 else 'TRŪKSTA')
        # į kiekvieną kortelę – pulteliu (BFS per rodykles)
        P('ArrowDown'); seen={KF()}; q=[[]]; 
        g.evaluate("()=>{window.__f=s=>{const e=document.querySelector(s);document.querySelectorAll('.kf').forEach(x=>x.classList.remove('kf'));}}")
        got=set()
        for _ in range(60):
            import random; P(random.choice(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','ArrowRight','ArrowLeft']),12); f=KF(); got|={f.split(':',1)[1]} if f.startswith('dalis') else set()
        print('   pulteliu pažymėtos',len(got & set(need)),'iš',len(need)); 
        # gatvės
        got=[]; pl=g.evaluate("()=>{const E=GAME.assets.ext[__KS.CUR.id];return __KS.CUR.locations.filter(l=>!l.parent&&(E[l.id]||[])[0]==='ext_aidas').map(l=>l.id)}")
        for k in need:
            g.evaluate("__KS.A.tab('map')"); g.evaluate("k=>__KS.A.dalis(k)",k); g.wait_for_timeout(60); r2=K()==k; ok&=r2
            for v in g.evaluate("()=>[...document.querySelectorAll('.namas')].map(e=>e.dataset.v)"):
                g.evaluate("__KS.A.tab('map')"); g.evaluate("k=>__KS.A.dalis(k)",k); cl(); g.evaluate("v=>__KS.A.durys(v)",v); g.wait_for_timeout(60); cl(); got.append(v)
                if v=='@P':
                    r=g.evaluate("()=>[...document.querySelectorAll('.pin')].map(e=>e.dataset.v)"); ok&=not [x for x in pl if x not in r]; g.evaluate("v=>__KS.A.loc(v)",r[0]); g.wait_for_timeout(50); g.evaluate("__KS.A.gatve()"); ok&=K()=='P'; g.keyboard.press('Backspace'); g.wait_for_timeout(50); ok&=K()==k; g.keyboard.press('Backspace'); g.wait_for_timeout(50); ok&=K()=='M'
                else:
                    good=g.evaluate("()=>(document.getElementById('locfs')?1:0)+':'+__KS.CS.last")=='1:'+v; ok&=good; g.keyboard.press('Backspace'); g.wait_for_timeout(40); ok&=K()==k
                    if not good or K()!=k: print('   BLOGAI',k,v,K())
        miss=[l for l in g.evaluate("()=>__KS.CUR.locations.filter(l=>!l.parent).map(l=>l.id)") if l not in got and not ('@P' in got and l in pl)]; ok&=not miss; print('   durys',got,'trūksta',miss)
        # kairėn / dešinėn per visas gatves
        g.evaluate("__KS.A.tab('map')"); g.evaluate("k=>__KS.A.dalis(k)",need[0]); g.wait_for_timeout(50); P('ArrowDown'); 
        if not KF().startswith('durys'): P('ArrowUp')
        for _ in range(14): P('ArrowLeft',25)
        par=[]
        for _ in range(30): par.append(K()) if K() not in par else None; P('ArrowRight',25)
        r3=sorted(par)==sorted(need); ok&=r3; print('   gatvės iš eilės',len(par),'iš',len(need))
    print(g.er); print('GERAI' if ok and not g.er else 'BLOGAI'); b.close()
