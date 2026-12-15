global.window = global;
const fs = require('fs');
const G = '/home/claude/kauno-seseliai/zaidimas';
eval(fs.readFileSync(G + '/game.js', 'utf8'));
for (const c of ['c0', 'c1', 'c2', 'c3', 'c4']) eval(fs.readFileSync(`${G}/cases/${c}.js`, 'utf8'));
const only = process.argv[2];
const strs = (o, out = []) => { if (typeof o === 'string') out.push(o); else if (Array.isArray(o)) o.forEach((x) => strs(x, out)); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (['sc', 'props', 'img', 'marks', 'plan', 'kind', 't', 'cctv'].includes(k)) continue; strs(v, out); } return out; };
for (const C of GAME.cases) {
  if (only && C.id !== only) continue;
  const F = {}, Fr = {}; const items = new Set();
  const cond = (c) => { if (!c) return true; const a = Array.isArray(c) ? c : [c]; return a.every((t) => t.split('|').some((x) => (x[0] === '!' ? !F[x.slice(1)] : !!F[x]))); };
  let R = 0; const set = (f) => { if (!F[f]) { F[f] = 1; Fr[f] = R; } };
  const apply = (fx) => { if (!fx) return; (fx.set || []).forEach(set); (fx.give || []).forEach((g) => { items.add(g); set('i:' + g); }); };
  for (const [k, it] of Object.entries(GAME.kit || {})) { if (it.minCase && C.num < it.minCase) continue; if (!C.items[k]) C.items[k] = it; items.add(k); set('i:' + k); }
  const L = {}; C.locations.forEach((l) => (L[l.id] = l));
  const segs = []; const seg = (id, r, text) => segs.push({ id, r, text: strs(text).join(' ') });
  let changed = true; const seen = new Set();
  const once = (id, r, text) => { if (seen.has(id)) return; seen.add(id); seg(id, r, text); };
  while (changed && R++ < 60) {
    const before = JSON.stringify(F) + items.size;
    C.messages.forEach((m) => { if (cond(m.when)) { once('msg ' + m.id, R, m.text); apply(m.fx); } });
    C.people.forEach((p) => { if (cond(p.when)) { set('m:' + p.id); apply(p.introFx); } });
    const present = {}; C.people.forEach((p) => { if (!p.at) { present[p.id] = true; return; } const r = p.at.find((x) => cond(x.when)); present[p.id] = !!(r && r.loc && cond((L[r.loc] || {}).when)); });
    const light = [...items].some((k) => (C.items[k] || {}).light);
    const reach = (l) => cond(l.when) && (!l.parent || C.locations.some((pl) => pl.id === l.parent && pl.spots.some((s) => (s.zoom === l.id && F[`s:${pl.id}.${s.id}`]) || Object.entries(s.uses || {}).some(([k, u]) => u.zoom === l.id && F[`u:${pl.id}.${s.id}.${k}`]))));
    C.locations.forEach((l) => { if (reach(l)) { set('v:' + l.id); once('loc ' + l.id, R, [l.desc, l.arrive && l.arrive.text]); apply(l.arrive); l.spots.forEach((s) => {
      if (!cond(s.when)) return; if (l.dark && !s.lit && !light) return;
      for (const [k, u] of Object.entries(s.uses || {})) if (items.has(k) && !F[`u:${l.id}.${s.id}.${k}`]) { set(`u:${l.id}.${s.id}.${k}`); once(`use ${l.id}.${s.id}+${k}`, R, [u.text, u.fact]); apply(u); }
      if (s.need) { if (!items.has(s.need)) return; set(`u:${l.id}.${s.id}`); }
      if (cond(s.req)) { if (s.puzzle) { set('p:' + s.puzzle); const P = (C.puzzles || {})[s.puzzle] || {}; once('puz ' + s.puzzle, R, [P.done, P.text, P.win, P.intro, P.fx && P.fx.fact]); apply(P.fx); } set(`s:${l.id}.${s.id}`); once(`spot ${l.id}.${s.id}`, R, [s.text, s.fact]); apply(s); }
    }); } });
    Object.entries(C.items).forEach(([k, it]) => { if (items.has(k)) once('item ' + k, R, [it.n, it.d]); if (it.puzzle && items.has(k)) { set('p:' + it.puzzle); const P = C.puzzles[it.puzzle] || {}; once('puz ' + it.puzzle, R, [P.done, P.text, P.win, P.intro, P.fx && P.fx.fact]); apply(P.fx); } });
    (C.combos || []).forEach((r) => { if (items.has(r.a) && items.has(r.b)) { set(`k:${r.a}+${r.b}`); once(`combo ${r.a}+${r.b}`, R, [r.text, (r.fx || r).fact]); apply(r.fx || r); } });
    C.locations.forEach((l) => l.spots.forEach((sp) => { const m = sp.media && (C.media || {})[sp.media]; if (m && F[`s:${l.id}.${sp.id}`]) once('media ' + sp.media, R, [m.title, m.transcript, m.note, (m.memos || []).map((x) => x.text)]); })); Object.entries(C.items).forEach(([k, it]) => { const m = it.media && (C.media || {})[it.media]; if (m && items.has(k)) once('media ' + it.media, R, [m.title, m.transcript, m.note]); });
    C.people.forEach((p) => { if (!F['m:' + p.id] || !present[p.id]) return; (p.topics || []).forEach((t) => { if (cond(t.req) && !(t.unless && cond(t.unless))) { set(`t:${p.id}.${t.id}`); once(`topic ${p.id}.${t.id}`, R, [t.a, t.fact]); apply(t); } }); for (const [k, r] of Object.entries(p.show || {})) if (items.has(k)) { set(`x:${p.id}.${k}`); once(`show ${p.id}<${k}`, R, [r.a, r.fact]); apply(r); } });
    C.envelopes.forEach((e) => { if (cond(e.when)) { set('e:' + e.id); apply(e); } });
    Object.entries(C.codes).forEach(([k, r]) => { if (cond(r.req)) { set('c:' + k); once('code ' + k, R, [r.t, r.x, r.fact]); apply(r); } });
    changed = before !== JSON.stringify(F) + items.size;
  }
  const norm = (s) => s.toLowerCase().replace(/\*\*/g, '').replace(/[„“"'«»]/g, '').replace(/(\d)\.(\d\d)/g, '$1:$2');
  const W = (s) => norm(s).split(/[^0-9a-ząčęėįšųūž:+]+/).filter(Boolean);
  const STOP = new Set('ir kad su per jo jos jis ji ar bet nuo iki prie kas tai buvo yra apie po be dėl mano jūs jau dar tik kur kai'.split(' '));
  console.log(`\n===== ${C.id} =====`);
  for (const e of C.envelopes) {
    const er = Fr['e:' + e.id];
    console.log(`\n--- VOKAS ${e.id} „${e.title}“ atsidaro r${er} (when ${JSON.stringify(e.when)}), give ${JSON.stringify(e.give || [])}`);
    e.docs.forEach((d, di) => {
      const txt = strs(d).join(' | ');
      // distinctive tokens: times, numbers >=3 digits, 4-gram shingles
      const toks = W(txt); const sh = new Set(); for (let i = 0; i + 3 < toks.length; i++) { const g = toks.slice(i, i + 4); if (g.filter((w) => !STOP.has(w)).length >= 3) sh.add(g.join(' ')); }
      const nums = new Set(toks.filter((w) => /^\d{1,2}:\d\d$/.test(w) || /^\+?\d{3,}$/.test(w)));
      const hitsBefore = {}, hitsAfter = {}; let shBefore = 0;
      const prior = segs.filter((s) => s.r <= er);
      const shPrior = new Set(); prior.forEach((s) => { const t = W(s.text); for (let i = 0; i + 3 < t.length; i++) { const g = t.slice(i, i + 4).join(' '); if (sh.has(g)) { shPrior.add(g); hitsBefore[s.id] = (hitsBefore[s.id] || 0) + 1; } } });
      const numPrior = [...nums].filter((n) => prior.some((s) => W(s.text).includes(n)));
      const numAny = [...nums].filter((n) => segs.some((s) => W(s.text).includes(n)));
      console.log(`  [${di}] ${d.t} ${d.title || d.head || d.label || ''}: ${toks.length} žodž., 4-gr ${sh.size}, iš jų matyta žaidime iki voko ${shPrior.size}; skaičiai/laikai ${nums.size}, iki voko žaidime ${numPrior.length} [${numPrior.join(' ')}], tik popieriuje ${nums.size - numAny.length}`);
      const top = Object.entries(hitsBefore).sort((a, b) => b[1] - a[1]).slice(0, 4); if (top.length) console.log('      sutampa su: ' + top.map(([k, v]) => `${k}(${v})`).join(', '));
    });
  }
  // what game content requires envelope
  console.log('\n  Vokų reikalaujančios žaidimo vietos:');
  const reqs = {}; const scan = (where, c) => [].concat(c || []).forEach((t) => t.split('|').forEach((x) => { const m = x.replace(/^!/, '').match(/^e:(.+)$/); if (m) (reqs[m[1]] = reqs[m[1]] || []).push(where); }));
  C.locations.forEach((l) => { scan('loc ' + l.id, l.when); l.spots.forEach((s) => { scan(`spot ${l.id}.${s.id}`, s.req); scan(`spot ${l.id}.${s.id}`, s.when); }); });
  C.people.forEach((p) => { scan('person ' + p.id, p.when); (p.at || []).forEach((r) => scan('at ' + p.id, r.when)); (p.topics || []).forEach((t) => scan(`topic ${p.id}.${t.id}`, t.req)); });
  C.messages.forEach((m) => scan('msg ' + m.id, m.when)); Object.entries(C.codes).forEach(([k, r]) => scan('code ' + k, r.req)); C.envelopes.forEach((e) => scan('env ' + e.id, e.when));
  for (const e of C.envelopes) console.log(`   ${e.id}: ${(reqs[e.id] || []).join(', ') || '—'}`);
  // codes: where do codes appear (paper only?)
  console.log('  Terminalo kodai: ' + Object.keys(C.codes).map((k) => { const inDocs = C.envelopes.filter((e) => strs(e.docs).join(' ').replace(/\s/g, '').includes(k)).map((e) => e.id); const inGame = segs.filter((s) => s.text.replace(/\s/g, '').includes(k) && !s.id.startsWith('code ')).map((s) => s.id + '@r' + s.r); return `${k}[voke:${inDocs.join('/') || '-'}; žaidime:${inGame.slice(0, 3).join('/') || '-'}]`; }).join('  '));
}
