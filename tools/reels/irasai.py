import sys; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__))]
from irasymas import *
def rec(r,name,sec,at=None,x=0,w=1920,y=0,hh=1080,fps=30,sc=1920/1080):
    d=f'/home/claude/reels/zaidimo_irasai/{name}'; os.system(f'rm -rf {d}'); os.makedirs(d); g=r.g; g.evaluate('__freeze()'); at=sorted(at or [],key=lambda a:a[0]); n=int(sec*fps)
    for i in range(n):
        while at and at[0][0]<=i/fps+1e-6:
            a=at.pop(0)[1]
            a(g) if callable(a) else g.evaluate(a)
        g.evaluate(f'__step({1000/fps})'); q=r.cdp.send('Page.captureScreenshot',{'format':'jpeg','quality':93,'clip':{'x':x,'y':y,'width':w,'height':hh,'scale':sc}}); open(f'{d}/{i+1:04d}.jpg','wb').write(base64.b64decode(q['data']))
    g.evaluate('__thaw()'); print(name,n,g.er[:2],flush=True)
b=60/130; W=set(sys.argv[1:]); want=lambda n:not W or n in W
cl="document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove());"
key=lambda k:(lambda g:g.keyboard.press(k))
with sync_playwright() as p:
    r=Rec(p,1); g=r.g; reqs=[]; g.on('request',lambda q:reqs.append(q.url.split('/')[-1]) if '/snd/v_' in q.url else None); g.mouse.click(1500,950); g.wait_for_timeout(200)
    if want('arch'):
        g.evaluate("__KS.A.archive()"); g.wait_for_timeout(500); g.keyboard.press('ArrowLeft'); g.wait_for_timeout(300); rec(r,'arch',9.5*b,[(b*i-.03,key('ArrowRight')) for i in range(1,5)])
    h.case(g,'c1'); g.evaluate(cl+"window.__NOTRAVEL=1;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id)")
    if want('map'): g.evaluate(cl+"__KS.A.tab('map')"); g.wait_for_timeout(700); rec(r,'map',2.4,[(.5,key('ArrowDown')),(1.2,key('ArrowDown'))])
    if want('room2'): g.evaluate(cl+"__KS.A.loc('room2')"); g.wait_for_timeout(5200); rec(r,'room2',2.2)
    if want('lobby'): g.evaluate(cl+"__KS.A.loc('lobby')"); g.wait_for_timeout(5200); rec(r,'lobby',2.2)
    if want('envs'): g.evaluate(cl+"__KS.A.tab('envs')"); g.wait_for_timeout(700); rec(r,'envs',2.6,[(.9,"__KS.A.envOpen('1-A')")])
    if want('cam'): g.evaluate(cl+"__KS.openPuzzle('c1_cam')"); g.wait_for_timeout(700); rec(r,'cam',2.0)
    if want('tomas'):
        g.evaluate(cl+"__KS.A.loc('lobby')"); g.wait_for_timeout(600); reqs.clear(); g.evaluate("__KS.A.talk('tomas')"); rec(r,'tomas',5.0); print(reqs)
    if want('people'): g.evaluate(cl+"__KS.A.endTalk&&__KS.A.endTalk()"); g.wait_for_timeout(300); g.evaluate(cl+"__KS.CS.met=__KS.CUR.people;__KS.A.tab('people')"); g.wait_for_timeout(600); rec(r,'people',2.4,[(.35*i,key('ArrowRight')) for i in range(1,6)])
    if want('term'): g.evaluate(cl+"__KS.A.loc('hq')"); g.wait_for_timeout(900); g.evaluate(cl+"__KS.A.tab('term')"); rec(r,'term',3.0)
    if want('auto'):
        g.evaluate(cl+"__KS.A.loc('hq')"); g.wait_for_timeout(700); g.evaluate("window.__NOTRAVEL=0;__KS.S.travel=true;__KS.S.film=0;"+cl+"__KS.A.loc('sanciai')"); rec(r,'auto',5.0)
    r.b.close()
