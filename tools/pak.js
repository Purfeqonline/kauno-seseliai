// Bylų scenarijai ir vaizdų aprašymai saugomi užkoduoti (bylos.pak), kad atsidarius repozitoriją
// netyčia nepamatytum sprendimų.
//   node tools/pak.js unpack  -> zaidimas/cases/*.js, tools/prompts/*.py (git'e ignoruojami)
//   node tools/pak.js pack    -> bylos.pak (po kiekvieno bylų pakeitimo)
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const ROOT = path.join(__dirname, '..'), PAK = path.join(ROOT, 'bylos.pak');
const DIRS = ['zaidimas/cases', 'tools/prompts'];
function read() {
  return JSON.parse(zlib.gunzipSync(Buffer.from(fs.readFileSync(PAK, 'utf8'), 'base64')).toString('utf8'));
}
function pack() {
  const m = {};
  for (const d of DIRS) for (const f of fs.readdirSync(path.join(ROOT, d)).sort()) {
    const p = path.join(ROOT, d, f);
    if (fs.statSync(p).isFile()) m[`${d}/${f}`] = fs.readFileSync(p, 'utf8');
  }
  const b64 = zlib.gzipSync(Buffer.from(JSON.stringify(m), 'utf8'), { level: 9 }).toString('base64');
  fs.writeFileSync(PAK, b64.replace(/.{100}/g, '$&\n') + '\n');
  console.log('supakuota:', Object.keys(m).length, 'failai');
}
function unpack() {
  const m = read();
  for (const [k, v] of Object.entries(m)) {
    const p = path.join(ROOT, k);
    fs.mkdirSync(path.dirname(p), { recursive: true });
    fs.writeFileSync(p, v);
  }
  console.log('išpakuota:', Object.keys(m).length, 'failai');
}
module.exports = { read };
if (require.main === module) {
  const cmd = process.argv[2];
  if (cmd === 'pack') pack(); else if (cmd === 'unpack') unpack(); else console.log('node tools/pak.js pack|unpack');
}
