from h import *
with sync_playwright() as p:
    b,c,g=start(p)
    print(g.evaluate("""()=>{const V=GAME.assets.vset,k=(s2)=>{let x=0x811c9dc5;for(let i=0;i<s2.length;i++){x^=s2.charCodeAt(i);x=Math.imul(x,0x01000193)>>>0}return x.toString(36)};const out=[];
     for(const C of GAME.cases)for(const p of C.people){const L=[...(p.intro||[]),...(p.showDefault||[])];(p.topics||[]).forEach(t=>L.push(...t.a));Object.values(p.show||{}).forEach(t=>L.push(...(t.a||[])));let m=[];let n=0;for(const x of L){if(['you','narr'].includes(x[0]))continue;n++;if(!V.has(k(p.id+'|'+x[1])))m.push(x[1].slice(0,60))}if(m.length||['norkus','stase','benas','adriana'].includes(p.id))out.push(C.id+' '+p.id+' '+(n-m.length)+'/'+n+' '+m.slice(0,3).join(' / '))}return out.join('\\n')}"""))
    b.close()
