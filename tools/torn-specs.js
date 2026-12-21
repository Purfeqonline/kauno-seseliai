// Išrenka visus suplėšytų nuotraukų lapus (t: 'tornphoto') tools/torn.py generatoriui.
global.window = global;
const fs = require('fs'), path = require('path');
const SRC = path.join(__dirname, '..', 'zaidimas');
eval(fs.readFileSync(SRC + '/game.js', 'utf8'));
let pak = {}; try { pak = require('./pak').read(); } catch (e) { /* */ }
for (const c of ['c0', 'c1', 'c2', 'c3', 'c4']) { const f = `${SRC}/cases/${c}.js`; const t = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : pak[`zaidimas/cases/${c}.js`]; if (t) eval(t); }
const out = [];
const walk = (o, cid) => { if (!o || typeof o !== 'object') return; if (Array.isArray(o)) return o.forEach((x) => walk(x, cid)); if (o.t === 'tornphoto') out.push({ key: o.key || `${cid}_${o.img}`, img: o.img, n: o.n || 7, seed: o.seed || 7, marks: o.marks || [] }); for (const v of Object.values(o)) walk(v, cid); };
for (const C of GAME.cases) walk(C, C.id);
process.stdout.write(JSON.stringify(out));
