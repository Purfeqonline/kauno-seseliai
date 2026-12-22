// Scenos, kuriose stovi žmonės: vaizdas, jo variantai, žmonės (su p.at taisyklės numeriu) ir spaudžiami taškai – naudoja tools/zmones.py
global.window = global; const fs = require('fs'), path = require('path'); const Z = path.join(__dirname, '../zaidimas/');
const ev = (f) => eval.call(null, fs.readFileSync(Z + f, 'utf8'));
ev('game.js'); for (const c of ['c0', 'c1', 'c2', 'c3', 'c4', 'plus']) ev(`cases/${c}.js`); ev('assets.js'); GAME.applyPlus();
const o = {};
for (const c of GAME.cases) for (const p of c.people) [].concat(p.at || []).forEach((a, i) => {
  if (!a.loc) return; const l = c.locations.find((x) => x.id === a.loc), k = c.id + '_' + a.loc;
  (o[k] = o[k] || { img: l.img, imgs: l.imgs, room: l.room, spots: l.spots.map((s) => [s.id, s.x, s.y, s.r || 50]), people: [] }).people.push([p.id, i]);
});
console.log(JSON.stringify(o));
