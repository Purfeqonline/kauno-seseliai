from h import *
with sync_playwright() as p:
    b,c,g=start(p)
    F=lambda: g.evaluate("()=>[...document.querySelectorAll('#slayer .fig')].map(e=>(e.dataset.v||'')+':'+e.className)")
    T=lambda: g.evaluate("()=>[...document.querySelectorAll('.toast')].map(e=>e.innerText.replace(/\\n/g,' '))")
    M=lambda: g.evaluate("()=>{const m=document.getElementById('stx')||document.getElementById('monotx');return m?m.innerText.slice(0,110):''}")
    cl=lambda: g.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())")
    def go(l): g.evaluate("l=>{__KS.A.loc(l)}",l); g.wait_for_timeout(600); print(' ',l,g.evaluate("__KS.CS.min%1440/60|0"),F(),T()); cl()
    def talk(pid,tops):
        g.evaluate("p=>__KS.A.talk(p)",pid); g.wait_for_timeout(300)
        for t in [None]+tops:
            if t: g.evaluate("t=>__KS.A.ask(t)",t)
            for _ in range(12):
                g.wait_for_timeout(60)
                if g.evaluate("()=>!document.querySelector('.talkfs,#say')||!document.querySelector('[data-a=next]')"): break
                last=M(); g.evaluate("()=>__KS.A.next()")
            print('   ',t,'|',last)
        g.wait_for_timeout(300); print('   po pokalbio vaizdas:',g.evaluate("()=>!!document.getElementById('say')"),F())
    for cid,start_,loc,pid,tops,spot,other in (('c1',23*60,'sanciai','sharas',['who','paulius','promise','mama'],'notebook','hq'),('c2',15*60,'marios','karina',['saw','soft'],'prints','hq')):
        case(g,cid); g.evaluate("window.__NOTRAVEL=1;__KS.S.speed=3"); g.evaluate("m=>{__KS.CS.locs=__KS.CUR.locations.map(l=>l.id);__KS.CS.min=m;__KS.CS.flags['q:c1voice']=1}",start_); print('--',cid)
        go(loc)
        if cid=='c1':
            talk(pid,tops); print('   endTalk'); g.evaluate("()=>__KS.A.endTalk&&__KS.A.endTalk()"); g.wait_for_timeout(500); print('  ',F()); g.evaluate("s=>__KS.A.spot(s)",spot); g.wait_for_timeout(900); print('   sąsiuvinis:',M(),F())
        else:
            g.evaluate("s=>__KS.A.spot(s)",spot); g.wait_for_timeout(600); print('   spot',M(),F()); 
            go(other); go(loc); talk(pid,tops); g.evaluate("()=>__KS.A.endTalk&&__KS.A.endTalk()"); g.wait_for_timeout(500); print('  ',F(), g.evaluate("__KS.CS.items.includes('karinosfoto')"))
        go(other); go(loc)
        print('  asmenys:',g.evaluate("()=>{__KS.A.tab('people');return [...document.querySelectorAll('.pcard,.person,[data-a=person]')].map(e=>e.innerText.replace(/\\n/g,' ').slice(0,90))}"))
    print(g.er); b.close()
