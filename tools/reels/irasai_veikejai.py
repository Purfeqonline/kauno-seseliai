import sys; sys.argv=['x','none']; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__))]
src=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/irasai.py').read().split("with sync_playwright")[0]; exec(src)
with sync_playwright() as p:
    r=Rec(p,1); g=r.g; reqs=[]; g.on('request',lambda q:reqs.append(q.url.split('/')[-1]) if '/snd/v_' in q.url else None); g.mouse.click(1500,950); g.wait_for_timeout(200)
    h.case(g,'c0'); g.evaluate(cl+"window.__NOTRAVEL=1;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id);__KS.A.loc('postas')"); g.wait_for_timeout(700); reqs.clear(); g.evaluate("__KS.A.talk('petras')"); rec(r,'petras',3.0); print(reqs)
    h.case(g,'c1'); g.evaluate(cl+"window.__NOTRAVEL=1;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id)")
    for l,w in (('admin','rasa'),('sanciai','erna'),('stage','paulius')):
        g.evaluate(cl+f"__KS.A.endTalk&&__KS.A.endTalk();__KS.A.loc('{l}')"); g.wait_for_timeout(800); reqs.clear(); g.evaluate(f"__KS.A.talk('{w}')"); rec(r,w,3.4); print(w,reqs, g.evaluate("(document.querySelector('.talk,.dlg,.dialog')||document.body).innerText.slice(-260)").replace('\n',' | '))
    r.b.close()
