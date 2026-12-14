/* Mažas QR kodo generatorius (baitų režimas, M klaidų taisymas, 2–5 versijos, viena blokų grupė).
   Parašytas šiam žaidimui, be išorinių bibliotekų. QR.svg(tekstas, px) -> <svg>. */
(function (G) {
  'use strict';
  // GF(256), primityvusis polinomas 0x11D
  const EXP = new Array(512), LOG = new Array(256);
  for (let i = 0, x = 1; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 256) x ^= 0x11d; }
  for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
  const mul = (a, b) => (a && b ? EXP[LOG[a] + LOG[b]] : 0);
  function rsGen(n) { let g = [1]; for (let i = 0; i < n; i++) { const r = new Array(g.length + 1).fill(0); for (let j = 0; j < g.length; j++) { r[j] ^= g[j]; r[j + 1] ^= mul(g[j], EXP[i]); } g = r; } return g; }
  function rsEc(data, n) { const g = rsGen(n), res = data.concat(new Array(n).fill(0)); for (let i = 0; i < data.length; i++) { const f = res[i]; if (f) for (let j = 0; j < g.length; j++) res[i + j] ^= mul(g[j], f); } return res.slice(data.length); }
  // [versija, duomenų baitai, EC baitai] – M lygis, kai viena blokų grupė su 1 bloku (v2–v3) arba 2 blokais (v4–v5 – nenaudojame)
  const V = [[2, 28, 16], [3, 44, 26]];
  const ALIGN = { 2: 18, 3: 22 };
  function utf8(s) { const b = []; for (const ch of unescape(encodeURIComponent(s))) b.push(ch.charCodeAt(0)); return b; }
  function make(text) {
    const bytes = utf8(text);
    const v = V.find(([, d]) => 4 + 8 + bytes.length * 8 <= d * 8); if (!v) throw new Error('QR: per ilgas tekstas');
    const [ver, nd, ne] = v, size = 17 + ver * 4;
    // duomenų bitai
    const bits = []; const put = (val, n) => { for (let i = n - 1; i >= 0; i--) bits.push((val >> i) & 1); };
    put(4, 4); put(bytes.length, 8); bytes.forEach((b) => put(b, 8));
    for (let i = 0; i < 4 && bits.length < nd * 8; i++) bits.push(0);
    while (bits.length % 8) bits.push(0);
    const data = []; for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2));
    for (let p = 0; data.length < nd; p++) data.push(p % 2 ? 0x11 : 0xec);
    const all = data.concat(rsEc(data, ne));
    // matrica: null – laisva, 0/1 – užimta
    const M = Array.from({ length: size }, () => new Array(size).fill(null));
    const F = Array.from({ length: size }, () => new Array(size).fill(false));
    const set = (r, c, v2) => { M[r][c] = v2 ? 1 : 0; F[r][c] = true; };
    function finder(r, c) { for (let i = -1; i <= 7; i++) for (let j = -1; j <= 7; j++) { const rr = r + i, cc = c + j; if (rr < 0 || cc < 0 || rr >= size || cc >= size) continue; const on = i >= 0 && i <= 6 && j >= 0 && j <= 6 && (i === 0 || i === 6 || j === 0 || j === 6 || (i >= 2 && i <= 4 && j >= 2 && j <= 4)); set(rr, cc, on); } }
    finder(0, 0); finder(0, size - 7); finder(size - 7, 0);
    for (let i = 8; i < size - 8; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
    const a = ALIGN[ver]; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) set(a + i, a + j, Math.max(Math.abs(i), Math.abs(j)) !== 1);
    set(size - 8, 8, 1); // tamsus modulis
    // formato vietos rezervuojamos
    for (let i = 0; i < 9; i++) { if (!F[8][i]) set(8, i, 0); if (!F[i][8]) set(i, 8, 0); }
    for (let i = 0; i < 8; i++) { set(8, size - 1 - i, 0); if (i < 7) set(size - 1 - i, 8, 0); }
    // duomenų išdėstymas zigzagu
    const dbits = []; all.forEach((b) => { for (let i = 7; i >= 0; i--) dbits.push((b >> i) & 1); });
    let k = 0, up = true;
    for (let c = size - 1; c > 0; c -= 2) {
      if (c === 6) c = 5;
      for (let t = 0; t < size; t++) {
        const r = up ? size - 1 - t : t;
        for (const cc of [c, c - 1]) if (!F[r][cc]) { const bit = k < dbits.length ? dbits[k++] : 0; M[r][cc] = bit ^ ((r + cc) % 2 === 0 ? 1 : 0); }
      }
      up = !up;
    }
    // formato informacija: M lygis (00), kaukė 0
    let fmt = (0 << 3) | 0; let rem = fmt << 10;
    for (let i = 14; i >= 10; i--) if ((rem >> i) & 1) rem ^= 0x537 << (i - 10);
    const fbits = ((fmt << 10) | rem) ^ 0x5412;
    const fb = (i) => (fbits >> i) & 1;
    for (let i = 0; i <= 5; i++) M[i][8] = fb(i);
    M[7][8] = fb(6); M[8][8] = fb(7); M[8][7] = fb(8);
    for (let i = 9; i < 15; i++) M[8][14 - i] = fb(i);
    for (let i = 0; i < 8; i++) M[8][size - 1 - i] = fb(i);
    for (let i = 8; i < 15; i++) M[size - 15 + i][8] = fb(i);
    M[size - 8][8] = 1;
    return M;
  }
  function svg(text, px, fg) {
    const M = make(text), n = M.length, q = 4, s = n + q * 2;
    let d = '';
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (M[r][c]) d += `M${c + q} ${r + q}h1v1h-1z`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${s} ${s}" width="${px || 200}" height="${px || 200}" shape-rendering="crispEdges"><rect width="${s}" height="${s}" fill="#fff"/><path d="${d}" fill="${fg || '#111'}"/></svg>`;
  }
  G.QR = { make, svg };
  if (typeof module !== 'undefined') module.exports = G.QR;
})(typeof window !== 'undefined' ? window : globalThis);
