global.window = global; const fs = require('fs'); const G = '/home/claude/kauno-seseliai/zaidimas';
eval(fs.readFileSync(G + '/game.js', 'utf8')); for (const c of ['c0','c1','c2','c3','c4']) eval(fs.readFileSync(`${G}/cases/${c}.js`, 'utf8'));
const [cid, ...what] = process.argv.slice(2); const C = GAME.cases.find((c) => c.id === cid);
const J = (o) => JSON.stringify(o, (k, v) => (['sc','props','marks','img'].includes(k) ? undefined : v));
for (const w of what) {
  const [kind, a, b] = w.split(':');
  if (kind === 'env') { const e = C.envelopes.find((x) => x.id === a); console.log(`ENV ${a} doc ${b}:`, J(b ? e.docs[+b] : e)); }
  if (kind === 'spot') { const [l, s] = a.split('.'); const L = C.locations.find((x) => x.id === l); console.log(`SPOT ${a}:`, J(L.spots.find((x) => x.id === s))); }
  if (kind === 'topic') { const [p, t] = a.split('.'); const P = C.people.find((x) => x.id === p); console.log(`TOPIC ${a}:`, J(P.topics.find((x) => x.id === t))); }
  if (kind === 'item') console.log(`ITEM ${a}:`, J(C.items[a]));
  if (kind === 'code') console.log(`CODE ${a}:`, J(C.codes[a]));
  if (kind === 'person') { const P = C.people.find((x) => x.id === a); console.log(`PERSON ${a} when`, J(P.when), 'at', J(P.at)); }
  console.log();
}
