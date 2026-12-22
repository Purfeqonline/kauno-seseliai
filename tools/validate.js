global.window = global;
const fs = require('fs');
const G = require('path').join(__dirname, '..', 'zaidimas'), PAK = require('./pak').read();
eval(fs.readFileSync(G + '/game.js', 'utf8'));
for (const c of ['c0', 'c1', 'c2', 'c3', 'c4']) eval(fs.existsSync(`${G}/cases/${c}.js`) ? fs.readFileSync(`${G}/cases/${c}.js`, 'utf8') : PAK[`zaidimas/cases/${c}.js`]);
eval(fs.existsSync(`${G}/cases/plus.js`) ? fs.readFileSync(`${G}/cases/plus.js`, 'utf8') : PAK['zaidimas/cases/plus.js']);
eval(fs.readFileSync(G + '/assets.js', 'utf8'));
GAME.applyPlus();
let problems = 0;
const warn = (c, m) => { problems++; console.log(`[${c}] ${m}`); };
for (const C of GAME.cases) {
  const F = {}; const items = new Set();
  let MODE = 'early'; // early: žaidėjai greiti (t<… tiesa), late: lėti (t>=… tiesa). Oras / paros metas – abu galimi.
  const tok = (x) => { if (/^!?sym>=/.test(x) || /^!?c\d:/.test(x)) return true; const m = /^(t|w|l)(>=|<|=)/.exec(x); if (!m) return null; if (m[1] !== 't') return true; return m[2] === '<' ? MODE === 'early' : MODE === 'late'; };
  const cond = (c) => { if (!c) return true; const a = Array.isArray(c) ? c : [c]; return a.every((t) => t.split('|').some((x) => { const v = tok(x); if (v !== null) return v; return x[0] === '!' ? !F[x.slice(1)] : !!F[x]; })); };
  let ROUND = 0; const DUMP = process.env.DUMP === C.id;
  const apply = (fx) => { if (!fx) return; if (DUMP && fx.fact) [].concat(fx.fact).forEach((t) => console.log(`  r${ROUND}: ${t}`)); (fx.set || []).forEach((f) => (F[f] = 1)); [].concat(fx.claim || []).forEach((c) => (F[`claim:${c.p}.${c.id}`] = 1)); [].concat(fx.catch || []).forEach((k) => (F['caught:' + k] = 1)); (fx.give || []).forEach((g) => { if (!C.items[g]) warn(C.id, `give unknown item ${g}`); items.add(g); F['i:' + g] = 1; }); };
  for (const [k, it] of Object.entries(GAME.kit || {})) { if (it.minCase && C.num < it.minCase) continue; if (!C.items[k]) C.items[k] = it; items.add(k); F['i:' + k] = 1; }
  const P = {}; C.people.forEach((p) => (P[p.id] = p));
  // static reference checks
  const knownFlags = new Set();
  for (const l of C.locations) { knownFlags.add('v:' + l.id); for (const s of l.spots) { knownFlags.add(`s:${l.id}.${s.id}`); knownFlags.add(`u:${l.id}.${s.id}`); if (s.need && !C.items[s.need] && !(GAME.kit || {})[s.need]) warn(C.id, `spot ${l.id}.${s.id}: need unknown item ${s.need}`); for (const k in s.uses || {}) if (!C.items[k] && !(GAME.kit || {})[k]) warn(C.id, `spot ${l.id}.${s.id}: uses unknown item ${k}`); if (s.zoom && !C.locations.some((x) => x.id === s.zoom)) warn(C.id, `spot ${l.id}.${s.id}: zoom to unknown ${s.zoom}`); } if (l.parent && !C.locations.some((x) => x.id === l.parent)) warn(C.id, `loc ${l.id}: unknown parent`); }
  for (const p of C.people) { knownFlags.add('m:' + p.id); for (const t of p.topics || []) knownFlags.add(`t:${p.id}.${t.id}`); for (const k in p.show || {}) { if (!C.items[k]) warn(C.id, `show key ${p.id}.${k} not an item`); knownFlags.add(`x:${p.id}.${k}`); } }
  for (const e of C.envelopes) knownFlags.add('e:' + e.id);
  for (const k in C.codes) knownFlags.add('c:' + k);
  for (const k in C.items) knownFlags.add('i:' + k);
  for (const k in C.puzzles || {}) knownFlags.add('p:' + k);
  for (const k in C.media || {}) { knownFlags.add('q:' + k); const m = C.media[k]; [m.src, m.poster].concat((m.gallery || []).map((g) => g.video || g.img), (m.memos || []).map((x) => x.src)).filter(Boolean).forEach((f) => { if (!fs.existsSync(`${G}/${f}`)) warn(C.id, `media ${k}: missing file ${f}`); }); }
  const mref = (k, where) => { if (k && !(C.media || {})[k]) warn(C.id, `${where}: unknown media ${k}`); };
  C.locations.forEach((l) => l.spots.forEach((sp) => mref(sp.media, `spot ${l.id}.${sp.id}`))); Object.entries(C.items).forEach(([k, it]) => mref(it.media, 'item ' + k)); Object.entries(C.puzzles || {}).forEach(([k, P]) => mref(P.media, 'puzzle ' + k));
  C.envelopes.forEach((e) => e.docs.forEach((d) => { if (d.t === 'qr') mref(d.key, 'env ' + e.id); }));
  for (const r of C.combos || []) { knownFlags.add(`k:${r.a}+${r.b}`); if (!C.items[r.a] || !C.items[r.b]) warn(C.id, `combo unknown item ${r.a}+${r.b}`); }
  const L = {}; C.locations.forEach((l) => (L[l.id] = l));
  const img = (n, where) => { if (n && !fs.existsSync(`${G}/img/s/${n}.webp`)) warn(C.id, `${where}: missing image ${n}`); };
  C.locations.forEach((l) => { (l.imgs || []).forEach((v) => img(v.img, 'loc ' + l.id)); (l.amb || []).forEach((a) => { if (a !== 'clock' && !fs.existsSync(`${G}/snd/amb_${a}.mp3`)) warn(C.id, `loc ${l.id}: missing ambience ${a}`); }); l.spots.forEach((sp) => { if (sp.puzzle && !(C.puzzles || {})[sp.puzzle]) warn(C.id, `spot ${l.id}.${sp.id}: unknown puzzle ${sp.puzzle}`); }); });
  Object.entries(C.items).forEach(([k, it]) => { if (it.puzzle && !(C.puzzles || {})[it.puzzle]) warn(C.id, `item ${k}: unknown puzzle ${it.puzzle}`); });
  Object.entries(C.puzzles || {}).forEach(([k, P]) => { if (P.type === 'cctv') P.frames.forEach((f) => img(f.img, 'puzzle ' + k)); if (P.type === 'torn' && P.paper === 'photo') img(P.img, 'puzzle ' + k); if (P.type === 'cctv' && [].concat(P.target).some((t) => t >= P.frames.length)) warn(C.id, `puzzle ${k}: bad target`); });
  C.people.forEach((p) => { if (!p.at) return; if (!fs.existsSync(`${G}/img/f/${p.id}.webp`)) warn(C.id, `no sprite for ${p.id}`); p.at.forEach((r) => { if (r.loc && !L[r.loc]) warn(C.id, `person ${p.id}: unknown loc ${r.loc}`); }); });
  const allSets = new Set();
  const collect = (fx) => { if (!fx) return; (fx.set || []).forEach((f) => allSets.add(f)); [].concat(fx.claim || []).forEach((c) => allSets.add(`claim:${c.p}.${c.id}`)); [].concat(fx.catch || []).forEach((k) => allSets.add('caught:' + k)); };
  C.locations.forEach((l) => { collect(l.arrive); l.spots.forEach(collect); });
  Object.values(C.puzzles || {}).forEach((P) => collect(P.fx)); (C.combos || []).forEach((r) => collect(r.fx || r));
  C.people.forEach((p) => { (p.topics || []).forEach(collect); Object.values(p.show || {}).forEach(collect); collect(p.introFx); });
  C.envelopes.forEach(collect); Object.values(C.codes).forEach(collect); C.messages.forEach((m) => collect(m.fx));
  const checkCond = (where, c) => { if (!c) return; (Array.isArray(c) ? c : [c]).forEach((t) => t.split('|').forEach((x) => { x = x.replace(/^!/, ''); if (x === '__never' || /^(t|w|l)(>=|<|=)/.test(x) || /^!?sym>=/.test(x)) return; const xc = /^(c\d):(.+)$/.exec(x); if (xc) { const o = GAME.cases.find((q) => q.id === xc[1]); if (!o || !JSON.stringify(o).includes('"' + xc[2] + '"')) warn(C.id, `${where}: unknown cross flag '${x}'`); return; } if (!knownFlags.has(x) && !allSets.has(x)) warn(C.id, `${where}: unknown flag '${x}'`); })); };
  C.locations.forEach((l) => { checkCond('loc ' + l.id, l.when); l.spots.forEach((s) => { checkCond(`spot ${l.id}.${s.id}`, s.req); checkCond(`spot ${l.id}.${s.id} when`, s.when); }); });
  C.people.forEach((p) => { (p.at || []).forEach((r, i) => checkCond(`person ${p.id} at#${i}`, r.when)); (p.leave || []).forEach((r, i) => checkCond(`person ${p.id} leave#${i}`, r.when)); (p.gone || []).forEach((r, i) => checkCond(`person ${p.id} gone#${i}`, r.when)); });
  C.locations.forEach((l) => (l.imgs || []).forEach((v, i) => checkCond(`loc ${l.id} img#${i}`, v.when)));
  C.people.forEach((p) => { checkCond('person ' + p.id, p.when); (p.topics || []).forEach((t) => { checkCond(`topic ${p.id}.${t.id}`, t.req); checkCond(`topic ${p.id}.${t.id} unless`, t.unless); }); });
  C.envelopes.forEach((e) => checkCond('env ' + e.id, e.when)); C.messages.forEach((m) => checkCond('msg ' + m.id, m.when)); Object.entries(C.codes).forEach(([k, r]) => checkCond('code ' + k, r.req));
  C.accuse.forEach((q, i) => { if (q.type === 'person') q.o.forEach((o) => { if (!P[o]) warn(C.id, `accuse q${i} unknown person ${o}`); }); if (q.c == null || q.c >= q.o.length) warn(C.id, `accuse q${i} bad answer`); });
  // fixpoint simulation (players do everything possible)
  const run = (mode) => {
  MODE = mode; for (const k of Object.keys(F)) delete F[k]; items.clear();
  for (const [k, it] of Object.entries(GAME.kit || {})) { if (it.minCase && C.num < it.minCase) continue; items.add(k); F['i:' + k] = 1; }
  let changed = true, rounds = 0; const known = new Set(), locs = new Set(), envs = new Set();
  while (changed && rounds++ < 60) {
    ROUND = rounds;
    changed = false; const before = JSON.stringify(F) + items.size;
    C.messages.forEach((m) => { if (cond(m.when)) apply(m.fx); });
    C.people.forEach((p) => { if (cond(p.when)) { known.add(p.id); F['m:' + p.id] = 1; apply(p.introFx); } });
    // kas kur yra šio raundo pradžioje (žmogus be p.at – pasiekiamas visada)
    const present = {}; C.people.forEach((p) => { if (!p.at) { present[p.id] = true; return; } const r = p.at.find((x) => cond(x.when)); present[p.id] = !!(r && r.loc && cond((L[r.loc] || {}).when)); });
    const light = [...items].some((k) => (C.items[k] || {}).light);
    const reach = (l) => cond(l.when) && (!l.parent || C.locations.some((pl) => pl.id === l.parent && pl.spots.some((s) => (s.zoom === l.id && F[`s:${pl.id}.${s.id}`]) || Object.entries(s.uses || {}).some(([k, u]) => u.zoom === l.id && F[`u:${pl.id}.${s.id}.${k}`]))));
    C.locations.forEach((l) => { if (reach(l)) { locs.add(l.id); F['v:' + l.id] = 1; apply(l.arrive); l.spots.forEach((s) => {
      if (!cond(s.when)) return;
      if (l.dark && !s.lit && !light) return;
      for (const [k, u] of Object.entries(s.uses || {})) if (items.has(k) && !F[`u:${l.id}.${s.id}.${k}`]) { F[`u:${l.id}.${s.id}.${k}`] = 1; apply(u); }
      if (s.need) { if (!items.has(s.need)) return; F[`u:${l.id}.${s.id}`] = 1; }
      if (cond(s.req)) { if (s.puzzle) { F['p:' + s.puzzle] = 1; apply((C.puzzles[s.puzzle] || {}).fx); } F[`s:${l.id}.${s.id}`] = 1; apply(s); }
    }); } });
    Object.entries(C.items).forEach(([k, it]) => { if (it.puzzle && items.has(k)) { F['p:' + it.puzzle] = 1; apply((C.puzzles[it.puzzle] || {}).fx); } });
    (C.combos || []).forEach((r) => { if (items.has(r.a) && items.has(r.b)) { F[`k:${r.a}+${r.b}`] = 1; apply(r.fx || r); } });
    const seeMedia = (k) => { if (k && C.media && C.media[k]) { F['q:' + k] = 1; apply(C.media[k].fx); } };
    Object.values(C.items).forEach((it, i) => { const k = Object.keys(C.items)[i]; if (it.media && items.has(k) && cond(it.mediaWhen)) seeMedia(it.media); });
    C.locations.forEach((l) => l.spots.forEach((sp) => { if (sp.media && F[`s:${l.id}.${sp.id}`]) seeMedia(sp.media); }));
    C.envelopes.forEach((e) => { if (F['e:' + e.id]) e.docs.forEach((d) => { if (d.t === 'qr') seeMedia(d.key); }); });
    C.people.forEach((p) => { if (!known.has(p.id) || !present[p.id]) return; (p.topics || []).forEach((t) => { if (cond(t.req) && !(t.unless && cond(t.unless))) { F[`t:${p.id}.${t.id}`] = 1; apply(t); } }); for (const [k, r] of Object.entries(p.show || {})) if (items.has(k)) { F[`x:${p.id}.${k}`] = 1; apply(r); } });
    C.envelopes.forEach((e) => { if (cond(e.when)) { envs.add(e.id); F['e:' + e.id] = 1; apply(e); } });
    Object.entries(C.codes).forEach(([k, r]) => { if (cond(r.req)) { F['c:' + k] = 1; apply(r); } });
    changed = before !== JSON.stringify(F) + items.size;
  }
  return { F: Object.assign({}, F), items: new Set(items), known, locs, envs, rounds };
  };
  const E = run('early'), Lt = run('late');
  const U = (k) => new Set([...E[k], ...Lt[k]]);
  Object.assign(F, E.F, Lt.F); const known = U('known'), locs = U('locs'), envs = U('envs'), rounds = Math.max(E.rounds, Lt.rounds); U('items').forEach((x) => items.add(x));
  // lėtiems žaidėjams viskas, kas būtina, turi likti pasiekiama (išskyrus pažymėtus praleidžiamus įkalčius)
  const lost = new Set((C.clues || []).filter((c) => c.lost).map((c) => c.f));
  Object.keys(C.items).forEach((k) => { if (!Lt.items.has(k) && !lost.has('i:' + k)) warn(C.id, `lėtiems neliks daikto ${k} (pažymėkite clues.lost arba atverkite kelią)`); });
  C.envelopes.forEach((e) => { if (!Lt.envs.has(e.id) && !e.lost) warn(C.id, `lėtiems neliks voko ${e.id}`); });
  (C.clues || []).forEach((c) => { const f = c.f; if (!E.F[f] && !Lt.F[f] && !(f.startsWith('i:') && items.has(f.slice(2)))) warn(C.id, `įkaltis ${f} nepasiekiamas`); });
  const miss = (label, all, got) => { const m = all.filter((x) => !got.has(x)); if (m.length) warn(C.id, `unreachable ${label}: ${m.join(', ')}`); };
  miss('items', Object.keys(C.items), items);
  miss('people', C.people.filter((p) => !(p.when || []).includes('__never')).map((p) => p.id), known);
  miss('locations', C.locations.map((l) => l.id), locs);
  miss('envelopes', C.envelopes.map((e) => e.id), envs);
  const spots = []; C.locations.forEach((l) => l.spots.forEach((s) => spots.push(`s:${l.id}.${s.id}`)));
  miss('spots', spots, new Set(Object.keys(F)));
  // pasirinkimų (choice) temos – užtenka, kad pasiekiama būtų bent viena iš poros
  const topics = []; C.people.forEach((p) => (p.topics || []).forEach((t) => { if (t.choice && (t.unless || []).some((u) => u.split('|').some((x) => F[x]))) return; topics.push(`t:${p.id}.${t.id}`); }));
  miss('topics', topics, new Set(Object.keys(F)));
  const msgs = C.messages.filter((m) => !cond(m.when)).map((m) => m.id); if (msgs.length) warn(C.id, 'unreachable messages: ' + msgs);
  // senders exist
  C.messages.forEach((m) => { if (!P[m.from] && !GAME.cast[m.from]) warn(C.id, `message sender unknown ${m.from}`); });
  C.intro.concat(C.epilogue).forEach((s, i) => { if (s.who && !P[s.who] && !GAME.cast[s.who]) warn(C.id, `slide who unknown ${s.who}`); });
  // doc profile ids
  C.envelopes.forEach((e) => e.docs.forEach((d) => { if (d.t === 'profiles') d.ids.forEach((id) => { if (!P[id] && !GAME.cast[id]) warn(C.id, `profile unknown ${id}`); }); if (d.t === 'poster' && !P[d.who]) warn(C.id, 'poster who'); }));
  // images exist
  C.locations.forEach((l) => { if (!l.img) warn(C.id, `no image for location ${l.id}`); else if (!fs.existsSync(`${G}/img/s/${l.img}.webp`)) warn(C.id, `missing file ${l.img}`); });
  console.log(`${C.id}: items ${items.size}/${Object.keys(C.items).length}, envs ${envs.size}/${C.envelopes.length}, people ${known.size}, locs ${locs.size}/${C.locations.length}, rounds ${rounds}`);
}
// portrait files
for (const [id, es] of Object.entries(GAME.assets.p)) es.forEach((e) => { if (!fs.existsSync(`${G}/img/p/${id}_${e}.webp`)) { problems++; console.log('missing portrait', id, e); } });
console.log(problems ? `PROBLEMS: ${problems}` : 'ALL OK');
