// Anachronizmų ir oro nuoseklumo patikra (1994 m.).  node tools/anachron.js [c1 c2 …]
// Tikrina visus bylų tekstus: draudžiami žodžiai, vėlesni metai, euro sumos, oro žodžiai, kurių nėra bylos oro plane.
global.window = global;
const fs = require('fs'), path = require('path');
const SRC = path.join(__dirname, '..', 'zaidimas');
eval(fs.readFileSync(SRC + '/game.js', 'utf8'));
const pak = require('./pak').read();
const want = process.argv.slice(2);
for (const c of ['c0', 'c1', 'c2', 'c3', 'c4']) { const f = `${SRC}/cases/${c}.js`; eval(fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : pak[`zaidimas/cases/${c}.js`]); }
{ const f = `${SRC}/cases/plus.js`; eval(fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : pak['zaidimas/cases/plus.js']); GAME.applyPlus(); }
const BAN = [
  [/\bSMS\b/i, 'SMS'], [/\bGPS\b/i, 'GPS'], [/internet/i, 'internetas'], [/el\.\s?pa[šs]t/i, 'el. paštas'], [/i[šs]man(us|i|ioj)/i, 'išmanusis'],
  [/\beur(as|ai|ų|o|ais|ui)?\b/i, 'euras'], [/€/, '€'], [/akropol/i, 'Akropolis'], [/[žz]algirio\s+aren/i, 'Žalgirio arena'], [/\bMega\b/, 'Mega'],
  [/\bQR\b/, 'QR'], [/skaitmenin/i, 'skaitmeninis'], [/vaizdo\s+skambut/i, 'vaizdo skambutis'], [/sekikl/i, 'sekiklis'], [/prieigos\s+kortel/i, 'prieigos kortelė'],
  [/wi-?fi/i, 'Wi-Fi'], [/\bUSB\b/i, 'USB'], [/\bDVD\b/i, 'DVD'], [/facebook|feisbuk|viber|google|whatsapp|messenger/i, 'socialiniai tinklai'],
  [/plan[šs]et/i, 'planšetė'], [/i?smartfon/i, 'išmanusis telefonas'], [/\b(199[5-9]|20\d\d)\b/, 'vėlesni metai'], [/\bLED\b/, 'LED'], [/\bselfi/i, 'asmenukė'],
  [/mobil(us|iojo|iuoju|ųjį|ieji)\s+telefon/i, 'mobilusis (1994 – tik NMT „mobilka“)'], [/vaizdo\s+kamer[ao]s?\s+(įra[šs]as|failas)/i, 'vaizdo failas'], [/\bfail(as|ą|e|o)\b/i, 'failas (kompiuterinis?)'],
];
const B = '(?:^|[^\\p{L}])';
const WXW = [[new RegExp(B + '(sning|snigo|sniegas krint|snaigės krin|pustė|pusto)', 'u'), 'sninga'], [new RegExp(B + '(lyja|lijo|lietus|lietaus|lyti)', 'iu'), 'lietus'], [new RegExp(B + 'šlapdrib', 'iu'), 'šlapdriba'], [new RegExp(B + '(rūkas|rūke|rūkui|rūkuose)(?![\\p{L}])', 'iu'), 'rūkas'], [new RegExp(B + 'pūg', 'iu'), 'pūga'], [new RegExp(B + '(atodrėk|tirpst)', 'iu'), 'atodrėkis'], [new RegExp(B + 'plikled', 'iu'), 'plikledis'], [new RegExp(B + '(saulė (šviečia|spigina|kaitina)|giedr)', 'iu'), 'saulėta']];
const SKIP = new Set(['id', 'img', 'imgs', 'm', 'sfx', 'loc', 'when', 'req', 'unless', 'set', 'unset', 'give', 'take', 'f', 'lost', 'i', 'k', 'vid', 'look', 'scene', 'room', 'parent', 'from', 'to', 'pid', 'base', 'type']);
let issues = 0;
for (const C of GAME.cases) {
  if (want.length && !want.includes(C.id)) continue;
  const wxs = new Set(((C.clock && C.clock.wx) || []).map((r) => r[1]));
  if (!C.clock) console.log(`${C.id}: (nėra laikrodžio/oro plano – oro tikrinimas praleistas)`);
  const walk = (o, at) => {
    if (typeof o === 'string') {
      for (const [re, n] of BAN) if (re.test(o) && !(n === 'vėlesni metai' && /^(epilogue|threads)/.test(at) && !/\b(199[5-9]|20(?!26)\d\d)\b/.test(o))) { issues++; console.log(`${C.id} ${at}: ${n} → „${o.slice(0, 110)}“`); }
      if (C.clock) for (const [re, st] of WXW) if (re.test(o) && !wxs.has(st) && !(st === 'sninga' && (wxs.has('pūga')))) { issues++; console.log(`${C.id} ${at}: oras „${st}“, bet bylos oro plane jo nėra → „${o.slice(0, 110)}“`); }
      return;
    }
    if (Array.isArray(o)) return o.forEach((x, i) => walk(x, `${at}[${i}]`));
    if (o && typeof o === 'object') { if (o.t === 'qr') return; for (const [k, v] of Object.entries(o)) if (!SKIP.has(k)) walk(v, at ? `${at}.${k}` : k); }
  };
  walk(C, '');
}
console.log(issues ? `\nRasta: ${issues}` : 'Anachronizmų nerasta ✓');
process.exitCode = issues ? 1 : 0;
