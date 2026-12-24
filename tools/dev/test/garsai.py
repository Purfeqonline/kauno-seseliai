"""Garsų surašymas: kas iš tikrųjų skamba kiekviename ekrane (ir ar kas nors nelieka skambėti pasislėpęs)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
INI=r"""(()=>{const F=window.fetch,nm=new WeakMap();window.__gyvi=new Map();window.__log=[];let id=0,t0=Date.now();
window.fetch=function(u,...a){const p=F.call(this,u,...a);return p.then(r=>{const o=r.arrayBuffer.bind(r);r.arrayBuffer=()=>o().then(b=>{nm.set(b,String(u).split('/').pop());return b});return r})};
const C=window.AudioContext,D=C.prototype.decodeAudioData;const bn=new WeakMap();C.prototype.decodeAudioData=function(ab,ok,no){const n=nm.get(ab);const w=b=>{bn.set(b,n);ok&&ok(b)};return D.call(this,ab,w,no)};
const S=AudioBufferSourceNode.prototype,st=S.start,sp=S.stop;S.start=function(...a){const k=++id;this.__k=k;const n=bn.get(this.buffer)||'?';window.__gyvi.set(k,[n,this.loop?'kilpa':'',Date.now()]);window.__log.push([(Date.now()-t0)/1000|0,n]);this.addEventListener('ended',()=>window.__gyvi.delete(k));return st.apply(this,a)};
const M=HTMLMediaElement.prototype,pl=M.play;window.__med=new Set();M.play=function(){window.__med.add(this);return pl.call(this)};
window.__kas=()=>({wa:[...window.__gyvi.values()].map(x=>x[0].replace('.mp3','')+(x[1]?'(kilpa)':'')),html:[...window.__med].filter(e=>!e.paused&&!e.ended).map(e=>(e.currentSrc||e.src).split('/').pop()+' g='+e.volume.toFixed(2)+(e.muted?' (be garso)':''))});})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':1920,'height':1080}); g=c.new_page(); g.er=[]; g.on('pageerror',lambda e:g.er.append(str(e)[:200])); g.add_init_script(INI)
    g.goto(URL); g.wait_for_timeout(600); g.evaluate("window.__NODL=1"); g.mouse.click(1500,950); g.wait_for_timeout(2500)
    mx=0
    def kas(t,w=1500):
        global mx
        g.wait_for_timeout(w); k=g.evaluate("window.__kas()"); mx=max(mx,len(k['wa'])); print(t.ljust(26),'| WebAudio',k['wa'],'| muzika',k['html'])
    kas('pradžios langas'); case(g,'c1'); g.evaluate("window.__NOTRAVEL=1;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id)"); cl=lambda: g.evaluate("document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove())"); cl(); kas('bylos aprašas')
    g.evaluate("__KS.A.tab('map')"); kas('gatvė: Aidas',2500); g.evaluate("__KS.A.dalis('ext_hq')"); kas('gatvė: VPK',3000); g.evaluate("__KS.A.dalis('ext_sanciai')"); kas('gatvė: Šančiai',3000)
    g.evaluate("__KS.A.durys('sanciai')"); kas('bare (kalba detektyvas)',2500); cl(); g.evaluate("__KS.A.talk('sharas')"); kas('pokalbis: Šaras',2500); g.evaluate("__KS.A.skipTalk();__KS.A.ask('who')"); kas('atsakymas',2500); g.evaluate("__KS.A.next()"); kas('kita eilutė',1500); g.evaluate("__KS.A.skipTalk();__KS.A.endTalk()"); kas('po pokalbio',3500)
    g.evaluate("__KS.A.loc('hq')"); kas('kabinetas su radiju',4000); cl(); g.evaluate("__KS.A.spot('board')"); kas('kabinetas, kalba',2000); g.evaluate("__KS.A.tab('term')"); kas('terminalas',3500); g.evaluate("__KS.A.tab('map')"); kas('vėl gatvė',4000); g.evaluate("__KS.A.loc('yard')"); kas('kiemas',4000); cl(); g.evaluate("__KS.A.tab('people')"); kas('asmenys',4000)
    g.evaluate("window.__NOTRAVEL=0;__KS.S.travel=true;__KS.A.loc('sanciai')"); kas('kelionė',1500); g.keyboard.press('Enter'); kas('atvažiavus',2500); cl(); g.evaluate("__KS.A.archive()"); kas('bylų archyvas',4500); kas('archyvas dar po 6 s',6000)
    print('daugiausia vienu metu',mx,'| klaidos',g.er); b.close()
