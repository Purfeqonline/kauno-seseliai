"""Robotas pereina visas bylas per žaidimo veiksmus (vietos, taškai, pokalbiai, vokai, terminalas TIK komisariate) ir pateikia teisingą kaltinimą."""
from playwright.sync_api import sync_playwright
JS=r"""
async (cid)=>{const K=__KS,A=K.A,W=(m)=>new Promise(r=>setTimeout(r,m));window.__NOTRAVEL=1;K.S.film=1;K.S.travel=false;K.S.mv=false;if(!K.S.unlocked.includes(cid))K.S.unlocked.push(cid);K.openCase(cid);await W(60);A.skipIntro();if(document.querySelector('.cine,.film'))A.skipIntro();await W(40);
const C=K.CUR,clean=()=>document.querySelectorAll('.modal,.toast,.trv').forEach(m=>m.remove());const has=f=>!!K.CS.flags[f];const log=[];let termBad=0,n=0,prev='';
// kodai vedami tik tada, kai jų šaltinis jau gautas (vokas atplėštas arba matytas žaidime)
const src=k=>{const re=k.length===5?new RegExp(k.split('').join('\\D?')):k.length===4?new RegExp(k.slice(0,2)+'\\D{0,2}'+k.slice(2)):new RegExp('(?<!\\d)'+k.split('').join('[·]?')+'(?!\\d)');for(const e of C.envelopes)if(has('e:'+e.id)&&(re.test(JSON.stringify(e.docs))||e.docs.some(d=>d.t==='strips'&&d.items.map(i=>i.k).join('')===k)))return 1;if(re.test(K.CS.facts.map(f=>typeof f==='string'?f:JSON.stringify(f)).join(' ')))return 1;for(const i of K.CS.items)if(C.items[i]&&re.test(JSON.stringify(C.items[i])))return 1;for(const l of C.locations)for(const s of l.spots||[])if(has('s:'+l.id+'.'+s.id)&&re.test(s.text||''))return 1;return 0};
for(let it=0;it<14;it++){
 for(const e of C.envelopes)if(K.CS.envAvail.includes(e.id)&&!has('e:'+e.id)){A.envOpen(e.id);clean();n++}
 for(const p in C.puzzles||{}){}
 for(const l of C.locations){if(!l.parent&&!K.CS.locs.includes(l.id))continue;if(l.parent&&!C.locations.find(x=>x.id===l.parent).spots.some(s=>(s.zoom===l.id||JSON.stringify(s.uses||{}).includes('"'+l.id+'"'))&&(has('s:'+x_(l)+'.'+s.id)||has('u:'+x_(l)+'.'+s.id)||Object.keys(K.CS.flags).some(f=>f.startsWith('u:'+x_(l)+'.'+s.id)))))continue;
  A.loc(l.id);clean();
  for(const b of [...document.querySelectorAll('#slayer .hot2')].map(b=>b.dataset.v)){const s=l.spots.find(x=>x.id===b);if(!s)continue;
   if(s.need&&K.CS.items.includes(s.need)&&!has('u:'+l.id+'.'+s.id)){A.hold(s.need)}
   if(l.dark){const L=K.CS.items.find(i=>C.items[i].light);if(L)A.hold(L)}
   if(s.puzzle&&!has('p:'+s.puzzle)){const rq=!s.req||K.cond&&K.cond(s.req);K.CS.flags['p:'+s.puzzle]=1;const pz=C.puzzles[s.puzzle];if(pz&&pz.fx&&K.apply)K.apply(pz.fx)}
   A.spot(b);if(s.code&&document.querySelector('#kpin')){String(s.code).split('').forEach(x=>A.kp(x));A.kp('ok')}
   clean();if(s.uses)for(const u in s.uses)if(K.CS.items.includes(u)&&!Object.keys(K.CS.flags).some(f=>f==='u:'+l.id+'.'+s.id+'.'+u)){A.loc(l.id);if(C.items[u].tool)A.hold(u);A.spot(b);clean()}
   if(K.CS&&document.getElementById('belt')&&document.querySelector('#belt .on'))A.hold(document.querySelector('#belt .on').dataset.v)}
 }
 for(const i of K.CS.items){const q=C.items[i];if(q&&q.puzzle&&!has('p:'+q.puzzle)){K.CS.flags['p:'+q.puzzle]=1;const pz=C.puzzles[q.puzzle];if(pz&&pz.fx&&K.apply)K.apply(pz.fx)}}
 for(const m in C.media||{}){const M=C.media[m];if(M.fx&&K.apply&&!has('q:'+m)){K.CS.flags['q:'+m]=1;K.apply(M.fx)}}
 for(const p of C.people){if(!K.CS.known.includes(p.id))continue;A.talk(p.id);const T=(f)=>{try{A.talk(p.id);A.skipTalk();f();A.skipTalk();A.skipTalk()}catch(e){}clean()};for(const t of p.topics||[])if(!has('t:'+p.id+'.'+t.id)&&K.cond(t.req)&&K.cond(t.when))T(()=>A.ask(t.id));for(const s in p.show||{})if(K.CS.items.includes(s))T(()=>A.showItem(s))}
 // terminalas ne VPK neturi veikti
 {const o=C.locations.find(l=>l.id!=='hq'&&!l.parent&&K.CS.locs.includes(l.id));if(cid!=='c0'&&o){A.loc(o.id);clean();const b=K.CS.codes.length;A.tab('term');'123'.split('').forEach(x=>A.tk(x));A.tk('ok');if(K.CS.codes.length!==b||document.querySelector('.term2 .key'))termBad++}}
 if(cid!=='c0'){A.loc('hq');clean()}A.tab('term');for(const k in C.codes)if(!has('c:'+k)&&src(k)){if(!/^\d+$/.test(k))continue;k.split('').forEach(x=>A.tk(x));A.tk('ok');if(k.length<4){const T=C.codes[k].t,car=T.match(/^([A-Z]{3}) \d{3} · /),st=/ (g|al|pr|pl)\. \d+$/.test(T)&&T.slice(0,-k.length-1);if(k.length===3)A.termKind(car?'a':st?'g':'k');if(car||st){const bt=[...document.querySelectorAll('.tp')].map(b=>b.dataset.v);if(!bt.includes(car?car[1]:st))throw Error('nera pasirinkimo '+T);A.termPick(car?car[1]:st)}}clean()}
 const st=Object.keys(K.CS.flags).length+'|'+K.CS.items.length+'|'+K.CS.envAvail.length;if(st===prev)break;prev=st;await W(5)}
 const miss=C.clues.filter(c=>!K.cond(c.f)).map(c=>c.n+(c.lost?' (laikinas)':''));const cod=Object.keys(C.codes).filter(k=>/^\d+$/.test(k)&&!has('c:'+k));
 A.tab('accuse');A.accStart();for(const q of C.accuse)A.accPick(String(q.c)),0;await W(30);const ok=/Byla išspręsta/.test(document.querySelector('.modal')?.textContent||'');clean();
 return {cid,laikas:document.querySelector('#wxh')?.textContent,ok,vokai:K.CS.envAvail.length+'/'+C.envelopes.length,neatverti:C.envelopes.filter(e=>!has('e:'+e.id)).map(e=>e.id),truksta:miss,kodai_nerasti:cod,termBad,uzrakinta:C.locations.flatMap(l=>(l.spots||[]).filter(s=>s.lock&&!has('s:'+l.id+'.'+s.id)).map(s=>l.id+'.'+s.id))}
 function x_(l){return l.parent}
}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1920,'height':1080}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]))
    g.goto('http://localhost:8766/index.html'); g.wait_for_timeout(700); g.evaluate("localStorage.clear()"); g.reload(); g.wait_for_timeout(700); print('K:',g.evaluate("Object.keys(__KS).join(' ')"),'\nA:',g.evaluate("Object.keys(__KS.A).join(' ')"))
    for c in ('c0','c1','c2','c3','c4'):
        try: print(g.evaluate(JS,c))
        except Exception as e: print(c,str(e)[:400])
    print('klaidos',er); b.close()
