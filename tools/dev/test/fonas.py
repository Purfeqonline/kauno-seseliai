"""Fono garsai: kiekvienoje visų bylų vietoje „pabūnama“ 10 min. (laikas pagreitintas 40 kartų), vis ką nors spaudžiant. Tikrinama, ar niekas
nekartojama kas kelias sekundes: tarp atsitiktinių garsų – bent 15 s, tas pats garsas negrįžta iš karto, o kilpos – bent 16 s ilgio."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
INI=r"""(()=>{const F=window.fetch,nm=new WeakMap();window.__log=[];const G=40,T0=performance.now();window.__t=()=>(performance.now()-T0)/1000*G;
window.fetch=function(u,...a){const p=F.call(this,u,...a);return p.then(r=>{const o=r.arrayBuffer.bind(r);r.arrayBuffer=()=>o().then(b=>{nm.set(b,String(u).split('/').pop().replace('.mp3',''));return b});return r})};
const D=AudioContext.prototype.decodeAudioData,bn=new WeakMap();AudioContext.prototype.decodeAudioData=function(ab,ok,no){const n=nm.get(ab);return D.call(this,ab,b=>{bn.set(b,n);ok&&ok(b)},no)};
const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){window.__log.push([window.__t(),bn.get(this.buffer)||'?',this.loop?+(this.loopEnd-this.loopStart).toFixed(2):0]);return st.apply(this,a)};
const S=window.setTimeout,I=window.setInterval;window.setTimeout=(f,t,...a)=>S(f,t>4500?t/G:t,...a);window.__I=[];window.setInterval=(f,t,...a)=>{window.__I.push([t,String(f).slice(0,60)]);return I(f,t,...a)};})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':1920,'height':1080}); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.add_init_script(INI); g.goto(URL); g.wait_for_timeout(500); g.evaluate("window.__NODL=1"); g.mouse.click(1500,950); g.wait_for_timeout(800)
    blog=[]; viso=0; mz=99
    for cid in ('c0','c1','c2','c3','c4'):
        case(g,cid); g.evaluate("window.__NOTRAVEL=1;__KS.S.radio=false;__KS.S.film=1;__KS.CS.locs=__KS.CUR.locations.map(l=>l.id);document.querySelectorAll('.modal,.toastw').forEach(m=>m.remove())")
        for l in g.evaluate("__KS.CUR.locations.map(l=>l.id)"):
            g.evaluate("window.__log=[]"); t0=g.evaluate("window.__t()"); g.evaluate("l=>{__KS.A.loc(l);document.querySelectorAll('.modal').forEach(m=>m.remove())}",l)
            for k in range(15): g.wait_for_timeout(1000); g.evaluate("([l,k])=>{document.querySelectorAll('.modal').forEach(m=>m.remove());if(k%4==1)__KS.A.loc(l)}",[l,k])
            L=g.evaluate("window.__log"); ev=[(round(t-t0),n) for t,n,k in L if n.startswith('ev_')]; ki=[(n,k) for t,n,k in L if k]; tar=[b_[0]-a_[0] for a_,b_ in zip(ev,ev[1:])]; viso+=len(ev); mz=min([mz]+tar)
            kart=[n for (_,m),(_,n) in zip(ev,ev[1:]) if m.rstrip('1234')==n.rstrip('1234')]; kiti=[n for t,n,k in L if not k and not n.startswith(('ev_','v_','?')) ]; from collections import Counter; dz=[(n,q) for n,q in Counter(kiti).items() if q>8]
            eil=[n.rstrip('1234') for _,n in ev]; cik=max((sum(eil[i]==eil[i+q] for i in range(len(eil)-q))/(len(eil)-q) for q in (2,3,4,5) if len(eil)>q+5),default=0)
            bl=[x for x in tar if x<14] or (kart if len(set(n for _,n in ev))>2 else []) or [x for x in ki if x[1]<16] or dz or (['ratu eina '+str(round(cik,2))] if cik>.8 else [])
            if bl: blog.append((cid,l,bl))
            print(cid,l.ljust(12),'fonas',' '.join(f'{n[4:]}:{k:g}s' for n,k in ki).ljust(30),'|',len(ev),'garsai, tarpai',f"{min(tar) if tar else 0:.0f}–{max(tar) if tar else 0:.0f} s |",' '.join(n[3:] for _,n in ev))
    print('dažni laikmačiai',[x for x in g.evaluate("window.__I") if x[0]>=200 and x[0]<=3000]); print('viso garsų',viso,'mažiausias tarpas',round(mz),'s | blogai',blog,'| klaidos',er); b.close()
