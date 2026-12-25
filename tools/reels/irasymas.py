"""Įrašo žaidimą kadras po kadro valdomu laiku: sklandu nepriklausomai nuo kompiuterio greičio."""
import sys,base64,os,time; sys.path[:0]=['/home/claude/kauno-seseliai/tools/dev/test']
from playwright.sync_api import sync_playwright
import h
INI=r"""(()=>{let T=0,base=1753000000000;const RD=Date;const q=[];let id=1;const tm=new Map();
const pn=performance.now.bind(performance);window.__live=true;let off=0;
const now=()=>window.__live?pn()+off:T;performance.now=now;
const D=class extends RD{constructor(...a){if(a.length)super(...a);else super(base+now())}static now(){return Math.floor(base+now())}};window.Date=D;
const raf=window.requestAnimationFrame.bind(window),caf=window.cancelAnimationFrame.bind(window),st=window.setTimeout.bind(window),ct=window.clearTimeout.bind(window),si=window.setInterval.bind(window),ci=window.clearInterval.bind(window);
// visada per savo eilę
let rq=new Map();window.requestAnimationFrame=f=>{const i=id++;rq.set(i,f);return i};window.cancelAnimationFrame=i=>rq.delete(i);
window.setTimeout=(f,d=0,...a)=>{const i=id++;tm.set(i,{t:now()+Math.max(0,+d||0),f:typeof f=='function'?f:()=>eval(f),a});return i};
window.setInterval=(f,d=0,...a)=>{const i=id++;const p=Math.max(4,+d||0);tm.set(i,{t:now()+p,f,a,p});return i};
window.clearTimeout=window.clearInterval=i=>tm.delete(i);
const run=()=>{const n=now();const L=[...tm.entries()].filter(([,x])=>x.t<=n).sort((a,b)=>a[1].t-b[1].t);for(const[i,x]of L){if(!tm.has(i))continue;if(x.p)x.t=Math.max(x.t+x.p,n-x.p);else tm.delete(i);try{x.f(...x.a)}catch(e){console.error(e)}}
const R=rq;rq=new Map();for(const f of R.values())try{f(n)}catch(e){console.error(e)}};
const loop=()=>{if(window.__live)run();raf(loop)};raf(loop);
window.__freeze=()=>{T=now();window.__live=false;window.__an=new Map()};
window.__thaw=()=>{off=T-pn();window.__live=true;document.getAnimations().forEach(a=>{try{a.play()}catch(e){}})};
window.__step=ms=>{T+=ms;run();for(const a of document.getAnimations()){try{if(!window.__an.has(a)){a.pause();window.__an.set(a,1)}const e=a.effect&&a.effect.getComputedTiming();const c=(a.currentTime||0)+ms;if(e&&e.endTime!=Infinity&&c>=e.endTime)a.finish();else a.currentTime=c}catch(e){}}return T};
})()"""
class Rec:
    def __init__(s,p,dpr=1920/1080):
        s.b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required','--mute-audio'])
        c=s.b.new_context(viewport={'width':1920,'height':1080},device_scale_factor=dpr); s.g=c.new_page(); s.g.er=[]; s.g.on('pageerror',lambda e:s.g.er.append(str(e)[:200])); s.g.add_init_script(INI); s.cdp=c.new_cdp_session(s.g)
        s.g.goto(h.URL); s.g.wait_for_timeout(700); s.g.evaluate("window.__NODL=1")
    def rec(s,name,sec,at=None,fps=30,x=0,w=1920):
        d=f'/tmp/rec/{name}'; os.system(f'rm -rf {d}'); os.makedirs(d); s.g.evaluate('__freeze()'); at=sorted(at or [],key=lambda a:a[0]); t0=time.time(); n=int(sec*fps)
        for i in range(n):
            while at and at[0][0]<=i/fps: a=at.pop(0)[1]; a(s.g) if callable(a) else s.g.evaluate(a)
            s.g.evaluate(f'__step({1000/fps})'); r=s.cdp.send('Page.captureScreenshot',{'format':'jpeg','quality':92,'clip':{'x':x,'y':0,'width':w,'height':1080,'scale':1}}); open(f'{d}/{i+1:04d}.jpg','wb').write(base64.b64decode(r['data']))
        s.g.evaluate('__thaw()'); print(name,n,'kadrų',round((time.time()-t0)/n,2),'s/kadrui',s.g.er[:3],flush=True)
