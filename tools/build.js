// Sukuria public/ – žaidimą su užkoduotomis bylomis (be spausdinimo failų).
// Paleidžiama automatiškai per `npm run build` (ir Vercel'yje).
global.window = global;
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..'), SRC = path.join(ROOT, 'zaidimas'), OUT = process.argv[2] || path.join(ROOT, 'public');
const CASES = ['c0', 'c1', 'c2', 'c3', 'c4'];
eval(fs.readFileSync(SRC + '/game.js', 'utf8'));
const pak = require('./pak').read();
const local = fs.existsSync(`${SRC}/cases/c0.js`);
for (const c of CASES) {
  const key = `zaidimas/cases/${c}.js`;
  const code = local ? fs.readFileSync(`${SRC}/cases/${c}.js`, 'utf8') : pak[key];
  if (local && code !== pak[key]) console.warn(`! ${c}.js skiriasi nuo bylos.pak – nepamiršk: node tools/pak.js pack`);
  eval(code);
}
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
let data = '/* Kauno šešėliai – bylų duomenys (užkoduoti, kad netyčia nepamatytumėte sprendimų) */\n';
for (const c of GAME.cases) data += `GAME.addEnc('${Buffer.from(JSON.stringify(c), 'utf8').toString('base64')}');\n`;
{ // nuotaikos papildymai (be įkalčių); spausdinimas jų nenaudoja
  const key = 'zaidimas/cases/plus.js', code = local ? fs.readFileSync(`${SRC}/cases/plus.js`, 'utf8') : pak[key];
  if (local && code !== pak[key]) console.warn('! plus.js skiriasi nuo bylos.pak – nepamiršk: node tools/pak.js pack');
  eval(code); data += `GAME.addPlusEnc('${Buffer.from(JSON.stringify(GAME.plus), 'utf8').toString('base64')}');\n`;
}
fs.writeFileSync(OUT + '/data.js', data);
for (const f of ['game.js', 'qr.js', 'art.js', 'docs.js', 'audio.js', 'engine.js', 'assets.js', 'zmones.js', 'detales.js', 'radijas.js', 'torn.js', 'style.css', 'docs.css', 'fonts.css']) fs.copyFileSync(`${SRC}/${f}`, `${OUT}/${f}`);
const html = fs.readFileSync(SRC + '/index.html', 'utf8')
  .replace(/<script src="cases\/(c\d|plus)\.js"><\/script>\n/g, '')
  .replace('<script src="assets.js"></script>', '<script src="data.js"></script>\n<script src="assets.js"></script>');
fs.writeFileSync(OUT + '/index.html', html);
const cp = (a, b) => { fs.mkdirSync(b, { recursive: true }); for (const f of fs.readdirSync(a)) { const s = path.join(a, f); if (fs.statSync(s).isDirectory()) continue; fs.copyFileSync(s, path.join(b, f)); } };
cp(SRC + '/fonts', OUT + '/fonts'); cp(SRC + '/img/p', OUT + '/img/p'); cp(SRC + '/img/pc', OUT + '/img/pc'); cp(SRC + '/img/s', OUT + '/img/s'); cp(SRC + '/img/f', OUT + '/img/f'); cp(SRC + '/img/i', OUT + '/img/i'); cp(SRC + '/img/z', OUT + '/img/z'); cp(SRC + '/img/o', OUT + '/img/o'); cp(SRC + '/img/ui', OUT + '/img/ui'); if (fs.existsSync(SRC + '/img/fg')) cp(SRC + '/img/fg', OUT + '/img/fg'); cp(SRC + '/snd', OUT + '/snd'); cp(SRC + '/m', OUT + '/m'); if (fs.existsSync(SRC + '/media')) cp(SRC + '/media', OUT + '/media');
for (const f of ['sw.js', 'manifest.webmanifest']) fs.copyFileSync(`${SRC}/${f}`, `${OUT}/${f}`);
cp(SRC + '/img/app', OUT + '/img/app'); cp(SRC + '/img/torn', OUT + '/img/torn'); cp(SRC + '/telefonas', OUT + '/telefonas');
cp(SRC + '/nm', OUT + '/nm'); cp(SRC + '/t', OUT + '/t'); // „Mandarinų mafija“ – atskiras naujametinis žaidimas, su bylomis nesusijęs
fs.writeFileSync(OUT + '/robots.txt', 'User-agent: *\nDisallow: /\n');
eval(fs.readFileSync(SRC + '/assets.js', 'utf8')); GAME.applyPlus(); // įvadų, pabaigų ir kelionių vaizdai priskiriami čia – kad jie patektų į parsiunčiamos bylos sąrašą
{ const { out } = require('./failai')(OUT, GAME); console.log('parsiuntimui:', Object.entries(out.mb).map(([k, v]) => `${k} ${v} MB (${out.g[k].length})`).join(', ')); }
console.log('žaidimas sudėtas į', path.relative(ROOT, OUT) || '.');
