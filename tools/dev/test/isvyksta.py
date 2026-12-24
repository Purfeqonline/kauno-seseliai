from h import *
with sync_playwright() as p:
    b,c,g=start(p)
    F=lambda: g.evaluate("()=>[...document.querySelectorAll('#slayer .fig')].map(e=>(e.dataset.v||'')+':'+e.className)")
    T=lambda: g.evaluate("()=>[...document.querySelectorAll('.toast')].map(e=>e.innerText.replace(/\\n/g,' '))")
    H=lambda: g.evaluate("()=>[...document.querySelectorAll('#slayer .hot2')].map(e=>e.dataset.v)")
    P=lambda: g.evaluate("()=>{__KS.A.tab('people');return [...document.querySelectorAll('[data-a=person]')].map(e=>e.innerText.replace(/\\n/g,' ').slice(0,90))}")
    M=lambda: g.evaluate("()=>{const h=__KS.CS.min;return (h/60|0)+':'+String(h%60).padStart(2,'0')}")
    def new(m):
        g.evaluate("()=>{__KS.S.cases={}}"); case(g,'c1'); g.evaluate("window.__NOTRAVEL=1;__KS.S.speed=3"); g.evaluate("m=>{__KS.CS.locs=__KS.CUR.locations.map(l=>l.id);__KS.CS.min=m}",m)
    def go(l): g.evaluate("l=>__KS.A.loc(l)",l); g.wait_for_timeout(700); g.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
    new(21*60); go('sanciai'); print('A 21h',M(),F(),H()); g.evaluate("()=>{__KS.CS.min=23*60+29}"); go('hq'); go('sanciai'); print('A grįžus 23:29+',M(),F(),H(),T())
    g.evaluate("()=>{__KS.CS.min=23*60+45}"); go('hq'); go('sanciai'); print('A grįžus po 23:30',M(),F(),H(),T()); print('  ',P())
    new(23*60+40); go('sanciai'); print('B pirmą kartą po 23:30',M(),F(),H(),T()); g.evaluate("()=>__KS.A.spot('notebook2')"); g.wait_for_timeout(700); print('  ',g.evaluate("()=>document.getElementById('monotx').innerText")); print('  ',P())
    new(21*60); go('sanciai'); g.evaluate("()=>{__KS.CS.min=23*60+29;__KS.A.talk('erna')}"); g.wait_for_timeout(300)
    for t in g.evaluate("__KS.CUR._p.erna.topics.map(t=>t.id)"):
        g.evaluate("t=>{for(let i=0;i<8;i++)try{__KS.A.next()}catch(e){};try{__KS.A.ask(t)}catch(e){}}",t); g.wait_for_timeout(100)
    g.evaluate("()=>{for(let i=0;i<8;i++)try{__KS.A.next()}catch(e){};__KS.CS.min=Math.max(__KS.CS.min,23*60+31);__KS.A.endTalk()}"); g.wait_for_timeout(700); print('C baigus kalbą su Erna',M(),F(),T()); g.screenshot(path='ryga.jpg',type='jpeg',quality=85)
    new(23*60+25); go('sanciai'); g.evaluate("()=>{__KS.CS.min=23*60+29;__KS.A.talk('sharas')}"); g.wait_for_timeout(300); g.evaluate("()=>{for(let i=0;i<6;i++)__KS.A.next();__KS.CS.min=23*60+31;__KS.A.ask('who')}"); g.wait_for_timeout(200)
    L=[]
    for _ in range(12):
        L.append(g.evaluate("()=>(document.getElementById('stx')||{}).innerText")); g.evaluate("()=>{try{__KS.A.next()}catch(e){}}"); g.wait_for_timeout(120)
    print('D kalbant su Šaru',M(),[x for i,x in enumerate(L) if x and x not in L[:i]][-2:],F(),T())
    print(g.er); b.close()
