global.window = global;
const fs = require('fs');
const G = require('path').join(__dirname, '..', 'zaidimas'), PAK = require('./pak').read();
eval(fs.readFileSync(G + '/game.js', 'utf8'));
for (const c of ['c0', 'c1', 'c2', 'c3', 'c4']) eval(fs.existsSync(`${G}/cases/${c}.js`) ? fs.readFileSync(`${G}/cases/${c}.js`, 'utf8') : PAK[`zaidimas/cases/${c}.js`]);
eval(fs.readFileSync(G + '/assets.js', 'utf8'));
let problems = 0;
const warn = (c, m) => { problems++; console.log(`[${c}] ${m}`); };
for (const C of GAME.cases) {
  const F = {}; const items = new Set();
  const cond = (c) => { if (!c) return true; const a = Array.isArray(c) ? c : [c]; return a.every((t) => t.split('|').some((x) => (x[0] === '!' ? !F[x.slice(1)] : !!F[x]))); };
  const apply = (fx) => { if (!fx) return; (fx.set || []).forEach((f) => (F[f] = 1)); (fx.give || []).forEach((g) => { if (!C.items[g]) warn(C.id, `give unknown item ${g}`); items.add(g); F['i:' + g] = 1; }); };
  const P = {}; C.people.forEach((p) => (P[p.id] = p));
  // static reference checks
  const knownFlags = new Set();
  for (const l of C.locations) { knownFlags.add('v:' + l.id); for (const s of l.spots) knownFlags.add(`s:${l.id}.${s.id}`); }
  for (const p of C.people) { knownFlags.add('m:' + p.id); for (const t of p.topics || []) knownFlags.add(`t:${p.id}.${t.id}`); for (const k in p.show || {}) { if (!C.items[k]) warn(C.id, `show key ${p.id}.${k} not an item`); knownFlags.add(`x:${p.id}.${k}`); } }
  for (const e of C.envelopes) knownFlags.add('e:' + e.id);
  for (const k in C.codes) knownFlags.add('c:' + k);
  for (const k in C.items) knownFlags.add('i:' + k);
  const allSets = new Set();
  const collect = (fx) => fx && (fx.set || []).forEach((f) => allSets.add(f));
  C.locations.forEach((l) => { collect(l.arrive); l.spots.forEach(collect); });
  C.people.forEach((p) => { (p.topics || []).forEach(collect); Object.values(p.show || {}).forEach(collect); collect(p.introFx); });
  C.envelopes.forEach(collect); Object.values(C.codes).forEach(collect); C.messages.forEach((m) => collect(m.fx));
  const checkCond = (where, c) => { if (!c) return; (Array.isArray(c) ? c : [c]).forEach((t) => t.split('|').forEach((x) => { x = x.replace(/^!/, ''); if (x === '__never') return; if (!knownFlags.has(x) && !allSets.has(x)) warn(C.id, `${where}: unknown flag '${x}'`); })); };
  C.locations.forEach((l) => { checkCond('loc ' + l.id, l.when); l.spots.forEach((s) => { checkCond(`spot ${l.id}.${s.id}`, s.req); checkCond(`spot ${l.id}.${s.id} when`, s.when); }); });
  C.people.forEach((p) => { checkCond('person ' + p.id, p.when); (p.topics || []).forEach((t) => { checkCond(`topic ${p.id}.${t.id}`, t.req); checkCond(`topic ${p.id}.${t.id} unless`, t.unless); }); });
  C.envelopes.forEach((e) => checkCond('env ' + e.id, e.when)); C.messages.forEach((m) => checkCond('msg ' + m.id, m.when)); Object.entries(C.codes).forEach(([k, r]) => checkCond('code ' + k, r.req));
  C.accuse.forEach((q, i) => { if (q.type === 'person') q.o.forEach((o) => { if (!P[o]) warn(C.id, `accuse q${i} unknown person ${o}`); }); if (q.c == null || q.c >= q.o.length) warn(C.id, `accuse q${i} bad answer`); });
  // fixpoint simulation (players do everything possible)
  let changed = true, rounds = 0; const known = new Set(), locs = new Set(), envs = new Set();
  while (changed && rounds++ < 60) {
    changed = false; const before = JSON.stringify(F) + items.size;
    C.messages.forEach((m) => { if (cond(m.when)) apply(m.fx); });
    C.people.forEach((p) => { if (cond(p.when)) { known.add(p.id); F['m:' + p.id] = 1; apply(p.introFx); } });
    C.locations.forEach((l) => { if (cond(l.when)) { locs.add(l.id); F['v:' + l.id] = 1; apply(l.arrive); l.spots.forEach((s) => { if (cond(s.when) && cond(s.req)) { F[`s:${l.id}.${s.id}`] = 1; apply(s); } }); } });
    C.people.forEach((p) => { if (!known.has(p.id)) return; (p.topics || []).forEach((t) => { if (cond(t.req) && !(t.unless && cond(t.unless))) { F[`t:${p.id}.${t.id}`] = 1; apply(t); } }); for (const [k, r] of Object.entries(p.show || {})) if (items.has(k)) { F[`x:${p.id}.${k}`] = 1; apply(r); } });
    C.envelopes.forEach((e) => { if (cond(e.when)) { envs.add(e.id); F['e:' + e.id] = 1; apply(e); } });
    Object.entries(C.codes).forEach(([k, r]) => { if (cond(r.req)) { F['c:' + k] = 1; apply(r); } });
    changed = before !== JSON.stringify(F) + items.size;
  }
  const miss = (label, all, got) => { const m = all.filter((x) => !got.has(x)); if (m.length) warn(C.id, `unreachable ${label}: ${m.join(', ')}`); };
  miss('items', Object.keys(C.items), items);
  miss('people', C.people.filter((p) => !(p.when || []).includes('__never')).map((p) => p.id), known);
  miss('locations', C.locations.map((l) => l.id), locs);
  miss('envelopes', C.envelopes.map((e) => e.id), envs);
  const spots = []; C.locations.forEach((l) => l.spots.forEach((s) => spots.push(`s:${l.id}.${s.id}`)));
  miss('spots', spots, new Set(Object.keys(F)));
  const topics = []; C.people.forEach((p) => (p.topics || []).forEach((t) => topics.push(`t:${p.id}.${t.id}`)));
  miss('topics', topics, new Set(Object.keys(F)));
  const msgs = C.messages.filter((m) => !cond(m.when)).map((m) => m.id); if (msgs.length) warn(C.id, 'unreachable messages: ' + msgs);
  // senders exist
  C.messages.forEach((m) => { if (!P[m.from] && !GAME.cast[m.from]) warn(C.id, `message sender unknown ${m.from}`); });
  C.intro.concat(C.epilogue).forEach((s, i) => { if (s.who && !P[s.who] && !GAME.cast[s.who]) warn(C.id, `slide who unknown ${s.who}`); });
  // doc profile ids
  C.envelopes.forEach((e) => e.docs.forEach((d) => { if (d.t === 'profiles') d.ids.forEach((id) => { if (!P[id] && !GAME.cast[id]) warn(C.id, `profile unknown ${id}`); }); if (d.t === 'poster' && !P[d.who]) warn(C.id, 'poster who'); }));
  // images exist
  C.locations.forEach((l) => { if (!l.img) warn(C.id, `no image for location ${l.id}`); else if (!fs.existsSync(`${G}/img/s/${l.img}.png`)) warn(C.id, `missing file ${l.img}`); });
  console.log(`${C.id}: items ${items.size}/${Object.keys(C.items).length}, envs ${envs.size}/${C.envelopes.length}, people ${known.size}, locs ${locs.size}/${C.locations.length}, rounds ${rounds}`);
}
// portrait files
for (const [id, es] of Object.entries(GAME.assets.p)) es.forEach((e) => { if (!fs.existsSync(`${G}/img/p/${id}_${e}.png`)) { problems++; console.log('missing portrait', id, e); } });
console.log(problems ? `PROBLEMS: ${problems}` : 'ALL OK');
