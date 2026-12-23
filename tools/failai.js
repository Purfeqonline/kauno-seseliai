// Failų sąrašas parsiuntimui iš anksto (public/failai.json): bendri failai ir kiekvienos bylos failai su trumpa turinio maiša.
// Naudoja sw.js ir engine.js („Paruošti vakarui“). Kviečia tools/build.js; patikra – node tools/failai.js --rodyti
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const vkey = (s) => { let x = 0x811c9dc5; for (let i = 0; i < s.length; i++) { x ^= s.charCodeAt(i); x = Math.imul(x, 0x01000193) >>> 0; } return x.toString(36); };
module.exports = function (OUT, GAME) {
  const all = []; const walk = (d) => { for (const f of fs.readdirSync(path.join(OUT, d))) { const p = d ? d + '/' + f : f; if (fs.statSync(path.join(OUT, p)).isDirectory()) walk(p); else all.push(p); } }; walk('');
  const skip = (p) => /^(telefonas|m)\//.test(p) || ['robots.txt', 'sw.js', 'manifest.webmanifest', 'failai.json'].includes(p) || p.startsWith('img/app/');
  const size = {}, hash = {}; for (const p of all) { const b = fs.readFileSync(path.join(OUT, p)); size[p] = b.length; hash[p] = crypto.createHash('md5').update(b).digest('hex').slice(0, 6); }
  const strs = (o, S) => { if (typeof o === 'string') S.add(o); else if (o && typeof o === 'object') Object.values(o).forEach((x) => strs(x, S)); return S; };
  const own = {}; // failas → bylų aibė
  const add = (p, id) => { (own[p] = own[p] || new Set()).add(id); };
  const vset = new Set(all.filter((p) => /^snd\/v_/.test(p)));
  const pidsAll = new Set(['linas', ...Object.keys(GAME.cast || {})]); for (const c of GAME.cases) (c.people || []).forEach((p) => pidsAll.add(p.id));
  for (const c of GAME.cases) {
    const plus = (GAME.plus || {})[c.id]; const S = strs(plus, strs(c, new Set())); const As = GAME.assets || {}; const J = JSON.stringify(c) + JSON.stringify(plus || '') + JSON.stringify((As.ext || {})[c.id] || {}) + JSON.stringify(As.travel || {});
    const T = new Set(S); for (const s of S) { const q = [...s.matchAll(/„([^“]*)“/g)].map((m) => m[1]).join(' '); if (q) T.add(q); }
    for (const s of T) for (const p of pidsAll) { const f = `snd/v_${vkey(p + '|' + s)}.mp3`; if (vset.has(f)) add(f, c.id); }
    for (const p of all) {
      const b = path.basename(p).replace(/\.[a-z0-9]+$/, '');
      if (/^img\/i\//.test(p) || /_hq(?![a-z])/.test(b)) continue; // daiktų ikonos ir komisariatas – bendri
      if (new RegExp(`(^|_)${c.id}(?![0-9])`).test(b)) { add(p, c.id); continue; }
      if (/^img\/(p|pc)\//.test(p)) { const id = b.replace(/_(b|[a-z]+(_b)?)$/, ''); if ((GAME.cast || {})[id]) continue; if ((c.people || []).some((x) => x.id === id) || J.includes(`"${id}"`)) add(p, c.id); continue; }
      if (/^(img\/(s|f|z|fg|torn|i)|media)\//.test(p)) { const stem = b.split('~')[0]; if (stem.length > 3 && (J.includes(`"${stem}"`) || J.includes(`/${stem}.`) || J.includes(`"${stem}.`))) add(p, c.id); }
    }
  }
  const N = GAME.cases.map((c) => c.id), G = { bendra: [], zem: [], rad: [] }; N.forEach((id) => (G[id] = []));
  for (const p of all.sort()) {
    if (skip(p)) continue;
    if (p === 'media/prolog.mp4' || p === 'snd/prolog.mp3') { G.c1.push(p); continue; }
    if (/^img\/s\/(atlas_|map_O)/.test(p)) { G.zem.push(p); continue; } if (/^snd\/r[a-z]+_/.test(p)) { G.rad.push(p); continue; }
    const o = own[p]; if (!o) { G.bendra.push(p); continue; }
    if (o.size >= 4) { G.bendra.push(p); continue; } // beveik visose bylose
    o.forEach((id) => G[id].push(p));
  }
  const out = { g: {}, mb: {} }; for (const k of Object.keys(G)) { out.g[k] = G[k].map((p) => [p, hash[p]]); out.mb[k] = Math.round(G[k].reduce((a, p) => a + size[p], 0) / 1e5) / 10; }
  fs.writeFileSync(path.join(OUT, 'failai.json'), JSON.stringify(out));
  return { out, size, G };
};
