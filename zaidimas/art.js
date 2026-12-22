/* KAUNO ŠEŠĖLIAI — grafika: portretai, scenos, ikonos, žemėlapiai. 2D su šešėliais, be filtrų (greita TV naršyklėje). */
(function (G) {
  'use strict';
  const ART = {};
  let UID = 0;
  const uid = (p) => p + (++UID);

  /* ---------- spalvos ---------- */
  function hx(c) { c = c.replace('#', ''); if (c.length === 3) c = c.split('').map((x) => x + x).join(''); return [parseInt(c.slice(0, 2), 16), parseInt(c.slice(2, 4), 16), parseInt(c.slice(4, 6), 16)]; }
  function toHex(r, g, b) { return '#' + [r, g, b].map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join(''); }
  function shade(c, a) {
    if (!c || c[0] !== '#') return c;
    const [r, g, b] = hx(c);
    if (a < 0) return toHex(r * (1 + a), g * (1 + a), b * (1 + a));
    return toHex(r + (255 - r) * a, g + (255 - g) * a, b + (255 - b) * a);
  }
  let MONO = false;
  function C(c) {
    if (!MONO || !c || c[0] !== '#') return c;
    const [r, g, b] = hx(c); const l = 0.3 * r + 0.59 * g + 0.11 * b;
    return toHex(l * 0.9, l * 0.98, l * 0.88);
  }
  ART.shade = shade;

  /* ---------- primityvai ---------- */
  // ['r',x,y,w,h,fill,rx,op] ['e',cx,cy,rx,ry,fill,op] ['c',cx,cy,r,fill,op] ['p',d,fill,op,stroke,sw]
  // ['l',x1,y1,x2,y2,stroke,sw,op] ['t',x,y,txt,size,fill,anchor,weight,font]  — "!" gale: be šešėlio
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function draw(list, sh) {
    let s = '';
    for (const p of list) {
      if (!p) continue;
      let t = p[0]; const ns = t.endsWith('!');
      if (ns) { if (sh) continue; t = t.slice(0, -1); }
      const F = (f) => (sh ? '#000' : C(f));
      switch (t) {
        case 'r': s += `<rect x="${p[1]}" y="${p[2]}" width="${p[3]}" height="${p[4]}"${p[6] ? ` rx="${p[6]}"` : ''} fill="${F(p[5])}"${p[7] != null && !sh ? ` opacity="${p[7]}"` : ''}/>`; break;
        case 'e': s += `<ellipse cx="${p[1]}" cy="${p[2]}" rx="${p[3]}" ry="${p[4]}" fill="${F(p[5])}"${p[6] != null && !sh ? ` opacity="${p[6]}"` : ''}/>`; break;
        case 'c': s += `<circle cx="${p[1]}" cy="${p[2]}" r="${p[3]}" fill="${F(p[4])}"${p[5] != null && !sh ? ` opacity="${p[5]}"` : ''}/>`; break;
        case 'p': s += `<path d="${p[1]}" fill="${p[2] === 'none' ? 'none' : F(p[2])}"${p[3] != null && !sh ? ` opacity="${p[3]}"` : ''}${p[4] ? ` stroke="${sh ? '#000' : C(p[4])}" stroke-width="${p[5] || 2}" stroke-linecap="round" stroke-linejoin="round"` : ''}/>`; break;
        case 'l': s += `<line x1="${p[1]}" y1="${p[2]}" x2="${p[3]}" y2="${p[4]}" stroke="${sh ? '#000' : C(p[5])}" stroke-width="${p[6] || 2}" stroke-linecap="round"${p[7] != null && !sh ? ` opacity="${p[7]}"` : ''}/>`; break;
        case 't': if (sh) break; s += `<text x="${p[1]}" y="${p[2]}" font-size="${p[4] || 14}" fill="${C(p[5] || '#222')}" text-anchor="${p[6] || 'middle'}" font-weight="${p[7] || 600}" font-family="${p[8] || "'IBM Plex Sans',sans-serif"}">${esc(p[3])}</text>`; break;
      }
    }
    return s;
  }
  function rng(seed) { let s = seed || 7; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }

  /* =========================================================
     PORTRETAI
     ========================================================= */
  const EMO = {
    calm:      { b: [194, 192, 192, 194], eo: 1, px: 0, py: 0, m: 'calm', anim: 'breathe', ten: 1 },
    happy:     { b: [190, 189, 189, 190], eo: 0.85, px: 0, py: 0, m: 'smile', anim: 'breathe', ten: 0 },
    relieved:  { b: [193, 189, 189, 193], eo: 0.8, px: 0, py: 2, m: 'smileS', anim: 'breathe', ten: 1 },
    nervous:   { b: [196, 187, 191, 195], eo: 1.05, px: -6, py: 1, m: 'wavy', sweat: 1, anim: 'fidget', ten: 3 },
    scared:    { b: [191, 179, 179, 191], eo: 1.4, px: 0, py: 0, small: 1, m: 'open', sweat: 2, pale: 1, anim: 'tremble', ten: 5 },
    angry:     { b: [185, 201, 201, 185], eo: 0.78, px: 0, py: 0, m: 'angry', red: 1, anim: 'shake', ten: 4 },
    sad:       { b: [199, 185, 185, 199], eo: 0.72, px: 0, py: 5, m: 'sad', tear: 1, anim: 'breathe', ten: 2 },
    smug:      { b: [194, 192, 189, 181], eo: 0.6, px: 2, py: 0, m: 'smirk', anim: 'breathe', ten: 0 },
    surprised: { b: [183, 181, 181, 183], eo: 1.3, px: 0, py: 0, m: 'o', anim: 'none', ten: 3 },
    evasive:   { b: [196, 194, 193, 196], eo: 0.85, px: 9, py: -2, m: 'small', anim: 'fidget', ten: 2 },
    cold:      { b: [195, 196, 196, 195], eo: 0.72, px: 0, py: 0, m: 'flat', anim: 'none', ten: 1 },
    ashamed:   { b: [198, 188, 188, 198], eo: 0.7, px: -4, py: 6, m: 'small', blush: 1, anim: 'breathe', ten: 3 },
  };
  ART.EMO = EMO;
  ART.EMO_LT = { calm: 'ramus', happy: 'draugiškas', relieved: 'palengvėjęs', nervous: 'nervingas', scared: 'išsigandęs', angry: 'piktas', sad: 'liūdnas', smug: 'pasitikintis', surprised: 'nustebęs', evasive: 'vengiantis', cold: 'šaltas', ashamed: 'susigėdęs' };

  function headPath(face) {
    const f = { oval: [82, 102, 1], round: [90, 96, 1.08], long: [76, 110, 0.95], square: [86, 100, 1.15], narrow: [74, 104, 0.92] }[face || 'oval'];
    const [rx, ry, jw] = f; const cx = 200, cy = 220, top = cy - ry, bot = cy + ry;
    const jx = rx * 0.62 * jw;
    return `M${cx},${top} C${cx + rx * 0.68},${top} ${cx + rx},${cy - ry * 0.55} ${cx + rx},${cy - 5} C${cx + rx},${cy + ry * 0.45} ${cx + jx + 12},${bot - 12} ${cx},${bot} C${cx - jx - 12},${bot - 12} ${cx - rx},${cy + ry * 0.45} ${cx - rx},${cy - 5} C${cx - rx},${cy - ry * 0.55} ${cx - rx * 0.68},${top} ${cx},${top} Z`;
  }

  function hairBack(L, st, hc) {
    switch (st) {
      case 'long': L.push(['p', 'M112,200 C100,120 150,92 200,92 C252,92 302,120 290,200 C298,280 300,360 320,420 L80,420 C100,360 102,280 112,200 Z', hc]); break;
      case 'bob': L.push(['p', 'M110,205 C102,125 150,96 200,96 C252,96 300,125 292,205 C296,260 300,300 292,318 L108,318 C100,300 104,260 110,205 Z', hc]); break;
      case 'ponytail': L.push(['p', 'M268,150 C330,170 330,280 300,350 C290,360 284,340 290,300 C298,240 290,190 262,170 Z', hc]); break;
      case 'bun': L.push(['c', 200, 100, 38, hc]); L.push(['c', 194, 92, 12, shade(hc, 0.18), 0.5]); break;
      case 'curlylong': for (let i = 0; i < 12; i++) { L.push(['c', 108 + (i % 2) * 6, 170 + i * 18, 26, hc]); L.push(['c', 292 - (i % 2) * 6, 170 + i * 18, 26, hc]); } break;
    }
  }
  function hairFront(L, st, hc) {
    const hl = shade(hc, 0.22);
    switch (st) {
      case 'short':
        L.push(['p', 'M114,212 C106,140 148,108 200,106 C254,106 296,140 286,212 C278,178 262,158 236,150 C206,144 168,146 146,160 C128,172 118,190 114,212 Z', hc]);
        L.push(['p', 'M150,132 C180,118 222,116 252,130', 'none', 0.5, hl, 4]); break;
      case 'side':
        L.push(['p', 'M114,214 C104,138 150,104 202,104 C258,104 298,142 286,214 C282,186 270,160 246,148 C228,140 186,146 168,150 C140,158 122,184 114,214 Z', hc]);
        L.push(['p', 'M168,112 C170,128 172,140 168,150', 'none', 0.6, shade(hc, -0.3), 3]);
        L.push(['p', 'M178,120 C210,112 246,120 268,140', 'none', 0.5, hl, 4]); break;
      case 'slick':
        L.push(['p', 'M116,200 C110,136 150,104 200,102 C252,102 292,136 284,200 C278,170 262,140 236,132 C210,124 170,126 148,138 C128,150 120,172 116,200 Z', hc]);
        for (let i = 0; i < 4; i++) L.push(['p', `M${150 + i * 18},${130 - i} C${175 + i * 18},${112} ${215 + i * 12},${112} ${245 + i * 8},${128 + i * 2}`, 'none', 0.45, hl, 3]); break;
      case 'buzz':
        L.push(['p', 'M118,196 C112,140 150,112 200,112 C250,112 288,140 282,196 C270,160 240,140 200,140 C160,140 130,160 118,196 Z', hc, 0.92]); break;
      case 'bald':
        L.push(['p', 'M116,232 C112,206 116,190 124,178 C130,196 132,214 130,236 Z', hc]);
        L.push(['p', 'M284,232 C288,206 284,190 276,178 C270,196 268,214 270,236 Z', hc]);
        L.push(['e', 176, 140, 28, 10, '#ffffff', 0.18]); break;
      case 'long': case 'bob': case 'curlylong':
        L.push(['p', 'M112,218 C104,136 150,100 200,100 C254,100 300,136 290,218 C284,176 266,150 238,140 C214,170 170,176 140,170 C126,186 118,200 112,218 Z', hc]);
        L.push(['p', 'M210,110 C236,114 262,128 276,150', 'none', 0.45, hl, 4]); break;
      case 'ponytail': case 'bun':
        L.push(['p', 'M114,210 C106,138 150,104 200,104 C252,104 296,138 286,210 C280,176 266,152 240,144 C214,136 184,136 160,146 C134,158 120,184 114,210 Z', hc]);
        L.push(['p', 'M160,122 C186,112 226,112 252,124', 'none', 0.45, hl, 4]); break;
      case 'curly':
        for (let i = 0; i < 9; i++) { const a = Math.PI + (i / 8) * Math.PI; L.push(['c', 200 + Math.cos(a) * 84, 196 + Math.sin(a) * 88, 26, hc]); }
        L.push(['c', 200, 116, 34, hc]); break;
      case 'messy':
        L.push(['p', 'M112,220 L104,170 L124,176 L120,132 L148,146 L156,104 L182,128 L200,96 L216,126 L244,100 L250,140 L280,126 L276,170 L298,168 L288,220 C276,180 250,160 200,156 C150,160 124,180 112,220 Z', hc]); break;
      case 'grey':
        L.push(['p', 'M116,206 C108,146 148,112 200,110 C252,110 292,146 284,206 C276,176 256,156 232,150 C204,144 168,148 146,162 C130,172 120,188 116,206 Z', hc]); break;
    }
  }

  ART.portrait = function (look, emo, opt) {
    opt = opt || {};
    const k = look || {}; const E = EMO[emo] || EMO.calm;
    const skin = k.skin || '#e9b997', sk2 = shade(skin, -0.16), sk3 = shade(skin, -0.3);
    const hc = k.hair || '#3a2a20', cl = k.cl || '#33475b';
    const id = uid('pt'); const hp = headPath(k.face);
    const bgc = opt.bg || k.bg || '#2a3a40';
    const L = [];
    let s = `<svg class="portrait" viewBox="0 0 400 480" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice"><defs><clipPath id="${id}h"><path d="${hp}"/></clipPath>` +
      `<radialGradient id="${id}g" cx="35%" cy="28%" r="80%"><stop offset="0" stop-color="${shade(bgc, 0.22)}"/><stop offset="1" stop-color="${shade(bgc, -0.35)}"/></radialGradient></defs>`;
    if (!opt.nobg) s += `<rect width="400" height="480" fill="url(#${id}g)"/>`;
    // šešėlis ant sienos
    if (!opt.nobg) s += `<g opacity=".28" transform="translate(34,14)"><path d="${hp}" fill="#000"/><path d="M50,480 C60,396 120,366 200,362 C280,366 340,396 350,480 Z" fill="#000"/></g>`;
    s += `<g class="pt-${E.anim || 'none'}">`;
    // plaukai už galvos
    hairBack(L, k.hs, hc);
    // kaklas
    L.push(['r', 168, 290, 64, 90, skin]); L.push(['r', 200, 290, 32, 90, sk2]);
    L.push(['p', 'M168,300 C185,318 215,318 232,300 L232,322 C215,336 185,336 168,322 Z', sk3, 0.5]);
    // kūnas / drabužiai
    const ct = k.ct || 'shirt'; const cd = shade(cl, -0.25);
    if (ct === 'dress') {
      L.push(['p', 'M56,480 C66,404 120,372 200,368 C280,372 334,404 344,480 Z', skin]);
      L.push(['p', 'M230,372 C280,378 334,404 344,480 L250,480 Z', sk2, 0.6]);
      L.push(['p', 'M70,480 C80,440 120,420 160,416 C180,432 220,432 240,416 C280,420 320,440 330,480 Z', cl]);
      L.push(['r', 140, 368, 8, 52, cl]); L.push(['r', 252, 368, 8, 52, cl]);
    } else {
      L.push(['p', 'M50,480 C60,398 118,366 200,362 C282,366 340,398 350,480 Z', cl]);
      L.push(['p', 'M236,366 C290,374 338,402 350,480 L262,480 C262,440 256,400 236,366 Z', cd, 0.7]);
      if (ct === 'suit' || ct === 'cardigan' || ct === 'coatsuit') {
        L.push(['p', 'M168,366 L200,440 L232,366 L222,362 L200,410 L178,362 Z', k.shirt || '#e9e6df']);
        if (ct === 'suit' || ct === 'coatsuit') {
          L.push(['p', 'M156,368 L200,450 L150,480 L128,400 Z', shade(cl, -0.18)]);
          L.push(['p', 'M244,368 L200,450 L250,480 L272,400 Z', shade(cl, -0.32)]);
        } else { for (let i = 0; i < 3; i++) L.push(['c', 200, 452 + i * 14, 3.5, shade(cl, 0.3)]); }
        if (k.tie) { L.push(['p', 'M192,372 L208,372 L204,384 L212,450 L200,466 L188,450 L196,384 Z', k.tie]); L.push(['p', 'M192,372 L208,372 L204,384 L196,384 Z', shade(k.tie, -0.25)]); }
        L.push(['p', 'M174,360 L200,386 L186,398 L166,372 Z', shade(k.shirt || '#e9e6df', -0.08)]);
        L.push(['p', 'M226,360 L200,386 L214,398 L234,372 Z', shade(k.shirt || '#e9e6df', -0.2)]);
      } else if (ct === 'shirt' || ct === 'blouse') {
        const sc = cl;
        L.push(['p', 'M172,360 L200,392 L184,404 L160,372 Z', shade(sc, 0.15)]);
        L.push(['p', 'M228,360 L200,392 L216,404 L240,372 Z', shade(sc, -0.12)]);
        if (ct === 'shirt') for (let i = 0; i < 4; i++) L.push(['c', 200, 410 + i * 18, 3, shade(sc, -0.3)]);
        if (k.tie) L.push(['p', 'M194,390 L206,390 L210,460 L200,472 L190,460 Z', k.tie]);
      } else if (ct === 'sweater' || ct === 'rags') {
        L.push(['p', 'M162,364 C180,384 220,384 238,364 L244,372 C222,398 178,398 156,372 Z', shade(cl, -0.2)]);
        if (ct === 'rags') { L.push(['r', 92, 430, 46, 34, shade(cl, 0.2), 4]); L.push(['l', 96, 434, 134, 460, shade(cl, -0.4), 2]); L.push(['p', 'M150,380 L136,480', 'none', 0.5, shade(cl, -0.45), 3]); }
      } else if (ct === 'turtle') {
        L.push(['r', 164, 330, 72, 48, cl, 14]); L.push(['r', 200, 330, 36, 48, cd, 10]);
        for (let i = 0; i < 4; i++) L.push(['l', 170, 338 + i * 10, 230, 338 + i * 10, shade(cl, -0.2), 2, 0.6]);
      } else if (ct === 'hoodie') {
        L.push(['p', 'M140,380 C150,330 250,330 260,380 C240,400 160,400 140,380 Z', shade(cl, -0.15)]);
        L.push(['l', 186, 392, 182, 440, '#ddd', 3]); L.push(['l', 214, 392, 218, 440, '#ddd', 3]);
      } else if (ct === 'coat' || ct === 'uniform') {
        L.push(['p', 'M150,366 L200,430 L250,366 L262,380 L200,452 L138,380 Z', shade(cl, -0.15)]);
        L.push(['l', 200, 440, 200, 480, shade(cl, -0.45), 3]);
        if (ct === 'uniform') { L.push(['r', 250, 420, 40, 28, '#c9a83a', 4]); L.push(['r', 90, 380, 60, 10, shade(cl, 0.15), 3]); L.push(['r', 250, 380, 60, 10, shade(cl, 0.15), 3]); }
      }
      if (k.scarf) { L.push(['p', 'M160,350 C180,380 220,380 240,350 L250,372 C222,404 178,404 150,372 Z', k.scarf]); L.push(['r', 214, 380, 22, 70, k.scarf, 6]); L.push(['r', 214, 380, 22, 70, '#000', 6, 0.15]); }
      if (k.pin) L.push(['c', 268, 424, 7, k.pin]);
    }
    if (k.tat) L.push(['p', 'M176,338 l8,-10 l8,10 l-8,10 Z', '#33507a', 0.75]);
    s += draw(L, false); L.length = 0;
    // galva
    s += `<path d="${hp}" fill="${C(skin)}"/>`;
    // ausys
    s += `<ellipse cx="117" cy="228" rx="13" ry="22" fill="${skin}"/><ellipse cx="283" cy="228" rx="13" ry="22" fill="${sk2}"/>`;
    // šešėlis veido dešinėje (cel)
    s += `<g clip-path="url(#${id}h)"><path d="M232,100 C262,150 270,250 238,340 L320,340 L320,100 Z" fill="${sk2}" opacity=".75"/>`;
    if (E.pale) s += `<rect x="100" y="100" width="200" height="240" fill="#e8f0f2" opacity=".22"/>`;
    s += `</g>`;
    if (k.ear) s += `<circle cx="118" cy="254" r="5" fill="${k.ear}"/><circle cx="282" cy="254" r="5" fill="${k.ear}"/>`;
    // amžiaus raukšlės
    const age = k.age || 35;
    if (age >= 48) { L.push(['p', 'M172,280 C168,268 172,258 178,252', 'none', 0.35, sk3, 2.5]); L.push(['p', 'M228,280 C232,268 228,258 222,252', 'none', 0.35, sk3, 2.5]); }
    if (age >= 56) { L.push(['p', 'M168,168 C190,162 210,162 232,168', 'none', 0.3, sk3, 2]); L.push(['p', 'M174,178 C192,173 208,173 226,178', 'none', 0.25, sk3, 2]); L.push(['p', 'M140,232 l-6,4 M140,238 l-6,2', 'none', 0.35, sk3, 2]); L.push(['p', 'M260,232 l6,4 M260,238 l6,2', 'none', 0.35, sk3, 2]); }
    if (age >= 68) { L.push(['p', 'M178,300 C186,312 214,312 222,300', 'none', 0.3, sk3, 2]); L.push(['p', 'M150,250 C156,262 160,270 160,284', 'none', 0.25, sk3, 2]); }
    // skruostai
    if (E.red) { L.push(['e', 156, 262, 22, 12, '#d9463a', 0.28]); L.push(['e', 244, 262, 22, 12, '#d9463a', 0.28]); }
    if (E.blush || k.blush) { L.push(['e', 154, 264, 18, 9, '#e0707a', E.blush ? 0.35 : 0.18]); L.push(['e', 246, 264, 18, 9, '#e0707a', E.blush ? 0.35 : 0.18]); }
    // akys
    const eo = E.eo, ey = 224, eyeC = k.eye || '#4b6a86';
    let eyes = '';
    for (const ex of [163, 237]) {
      const ry = Math.max(3, 9.5 * eo), rI = E.small ? 5.5 : 8;
      eyes += `<g class="blink" style="transform-origin:${ex}px ${ey}px">`;
      eyes += `<ellipse cx="${ex}" cy="${ey}" rx="18" ry="${ry}" fill="#f7f3ee"/>`;
      eyes += `<circle cx="${ex + E.px}" cy="${ey + E.py * 0.6}" r="${Math.min(rI, ry + 1)}" fill="${C(eyeC)}"/><circle cx="${ex + E.px}" cy="${ey + E.py * 0.6}" r="${Math.min(rI * 0.5, ry)}" fill="#141414"/>`;
      eyes += `<circle cx="${ex + E.px + 3}" cy="${ey + E.py * 0.6 - 3}" r="2" fill="#fff" opacity=".9"/>`;
      eyes += `<path d="M${ex - 20},${ey} C${ex - 12},${ey - ry - 4} ${ex + 12},${ey - ry - 4} ${ex + 20},${ey}" fill="none" stroke="${C(sk3)}" stroke-width="3.5" stroke-linecap="round"/>`;
      if (eo < 0.8) eyes += `<path d="M${ex - 19},${ey - 1} C${ex - 12},${ey - ry - 5} ${ex + 12},${ey - ry - 5} ${ex + 19},${ey - 1} L${ex + 19},${ey - ry - 8} L${ex - 19},${ey - ry - 8} Z" fill="${C(skin)}"/>`;
      eyes += `</g>`;
    }
    if (E.pale) eyes += `<ellipse cx="163" cy="244" rx="16" ry="5" fill="#7a6a8a" opacity=".22"/><ellipse cx="237" cy="244" rx="16" ry="5" fill="#7a6a8a" opacity=".22"/>`;
    // antakiai
    const b = E.b; const bc = shade(hc === '#d8d8d8' || hc === '#c9c9c9' ? '#8a8a8a' : hc, -0.15);
    L.push(['p', `M142,${b[0]} Q164,${(b[0] + b[1]) / 2 - 6} 186,${b[1]}`, 'none', null, bc, 7]);
    L.push(['p', `M214,${b[2]} Q236,${(b[2] + b[3]) / 2 - 6} 258,${b[3]}`, 'none', null, bc, 7]);
    // nosis
    L.push(['p', 'M200,232 C198,248 190,258 194,265 C199,270 207,268 212,263', 'none', 0.8, sk3, 3.2]);
    L.push(['e', 206, 266, 10, 4, sk3, 0.25]);
    // burna
    const lip = k.lips || shade(skin, -0.38);
    const mouths = {
      calm: ['p', 'M182,296 Q200,300 218,296', 'none', null, lip, 4.5],
      smile: ['p', 'M178,290 Q200,312 222,290 Q200,300 178,290 Z', '#7a2e2e', null, lip, 3],
      smileS: ['p', 'M184,294 Q200,304 216,294', 'none', null, lip, 4.5],
      smirk: ['p', 'M182,298 Q206,302 224,286', 'none', null, lip, 4.5],
      sad: ['p', 'M182,302 Q200,290 218,302', 'none', null, lip, 4.5],
      angry: ['p', 'M178,300 Q200,290 222,300 L218,304 Q200,298 182,304 Z', '#5a2020', null, lip, 3],
      open: ['e', 200, 300, 12, 10, '#3a1616'],
      o: ['e', 200, 302, 9, 12, '#3a1616'],
      wavy: ['p', 'M180,298 q6,-5 12,0 q6,5 12,0 q6,-5 12,0', 'none', null, lip, 4],
      small: ['p', 'M192,298 Q200,296 210,298', 'none', null, lip, 4.5],
      flat: ['l', 180, 297, 220, 297, lip, 4.5],
    };
    L.push(mouths[E.m] || mouths.calm);
    if (E.m === 'open' || E.m === 'o') L.push(['p', E.m === 'open' ? 'M188,300 Q200,286 212,300' : 'M191,300 Q200,288 209,300', 'none', null, lip, 3]);
    let face = draw(L, false); L.length = 0;
    // veido plaukai
    const fh = k.fh;
    if (fh === 'beard') L.push(['p', 'M120,236 C122,300 160,334 200,336 C240,334 278,300 280,236 C270,262 258,282 240,288 C226,276 174,276 160,288 C142,282 130,262 120,236 Z', hc]);
    if (fh === 'beard' || fh === 'mustache') L.push(['p', 'M178,284 C186,274 196,276 200,280 C204,276 214,274 222,284 C214,286 206,286 200,284 C194,286 186,286 178,284 Z', shade(hc, -0.1)]);
    if (fh === 'stubble') L.push(['p', 'M124,246 C130,300 166,330 200,332 C234,330 270,300 276,246 C268,280 250,300 232,304 C220,292 180,292 168,304 C150,300 132,280 124,246 Z', hc, 0.22]);
    if (fh === 'goatee') L.push(['p', 'M182,312 C188,330 212,330 218,312 C210,318 190,318 182,312 Z', hc]);
    if (k.scar) L.push(['l', 214, 318, 228, 302, '#e3a3a0', 3.5]);
    if (k.mole) L.push(['c', 236, 276, 3.5, shade(skin, -0.45)]);
    face += draw(L, false); L.length = 0;
    // plaukai priekyje / kepurė
    if (k.hat === 'beanie') { L.push(['p', 'M110,206 C104,120 150,92 200,92 C252,92 298,120 290,206 Z', k.hatc || '#5a2e2e']); L.push(['r', 106, 186, 188, 30, shade(k.hatc || '#5a2e2e', -0.2), 12]); for (let i = 0; i < 9; i++) L.push(['l', 120 + i * 20, 188, 120 + i * 20, 214, shade(k.hatc || '#5a2e2e', -0.35), 2, 0.5]); }
    else if (k.hat === 'cap') { L.push(['p', 'M116,190 C112,120 156,100 200,100 C248,100 290,124 286,190 Z', k.hatc || '#f2f2f2']); L.push(['p', 'M112,186 C150,176 252,176 296,186 C300,196 250,200 200,200 C150,200 108,196 112,186 Z', shade(k.hatc || '#f2f2f2', -0.15)]); }
    else if (k.hat === 'kerchief') { L.push(['p', 'M106,226 C96,126 150,92 200,92 C252,92 306,126 294,226 C290,190 270,150 200,146 C130,150 110,190 106,226 Z', k.hatc || '#7a3b52']); for (let i = 0; i < 6; i++) L.push(['c', 140 + i * 24, 120 + (i % 2) * 8, 5, '#f0d48a', 0.7]); }
    else hairFront(L, k.hs, hc);
    let front = draw(L, false); L.length = 0;
    // akiniai
    if (k.gl) {
      const gc = k.glc || '#1d1d1d';
      if (k.gl === 'round') front += `<circle cx="163" cy="224" r="24" fill="#cfe3ee" fill-opacity=".14" stroke="${gc}" stroke-width="4"/><circle cx="237" cy="224" r="24" fill="#cfe3ee" fill-opacity=".14" stroke="${gc}" stroke-width="4"/>`;
      else front += `<rect x="137" y="206" width="52" height="36" rx="8" fill="#cfe3ee" fill-opacity=".14" stroke="${gc}" stroke-width="${k.gl === 'thin' ? 2.5 : 4.5}"/><rect x="211" y="206" width="52" height="36" rx="8" fill="#cfe3ee" fill-opacity=".14" stroke="${gc}" stroke-width="${k.gl === 'thin' ? 2.5 : 4.5}"/>`;
      front += `<path d="M187,222 Q200,214 213,222" fill="none" stroke="${gc}" stroke-width="3.5"/><line x1="137" y1="220" x2="118" y2="214" stroke="${gc}" stroke-width="3.5"/><line x1="263" y1="220" x2="282" y2="214" stroke="${gc}" stroke-width="3.5"/>`;
    }
    // prakaitas, ašaros
    if (E.sweat) { front += `<path class="sweat" d="M270,170 C266,180 264,186 270,190 C276,186 274,180 270,170 Z" fill="#bfe3f5" stroke="#7fb6d0" stroke-width="1.5"/>`; if (E.sweat > 1) front += `<path d="M128,182 C124,192 122,198 128,202 C134,198 132,192 128,182 Z" fill="#bfe3f5" stroke="#7fb6d0" stroke-width="1.5"/>`; }
    if (E.tear) front += `<path d="M152,238 C148,250 147,256 152,260 C157,256 156,250 152,238 Z" fill="#bfe3f5" stroke="#7fb6d0" stroke-width="1.5"/>`;
    s += face + eyes + front + `</g></svg>`;
    return s;
  };

  /* =========================================================
     DAIKTAI SCENOMS (vietinės koordinatės: 0,0 = apačios vidurys)
     ========================================================= */
  const PX_M = 200; // pikselių metre žmogaus figūroms
  const P = {};
  P.window = (o) => {
    const w = o.w || 170, h = o.h || 210, fr = o.frame || '#ddd5c4', gl = o.day ? '#a9c9dc' : '#1b2a42';
    const L = [['r', -w / 2 - 10, -h - 10, w + 20, h + 20, fr], ['r!', -w / 2, -h, w, h, gl], ['r!', -w / 2, -h, w, h * 0.5, shade(gl, 0.1)]];
    if (o.city) { const r = rng(o.seed || 3); for (let i = 0; i < 6; i++) { const bw = 20 + r() * 20, bh = 40 + r() * 90, bx = -w / 2 + i * (w / 6); L.push(['r!', bx, -bh, bw, bh, '#0f1826']); if (r() > 0.4) L.push(['r!', bx + 6, -bh + 12, 5, 6, '#f3d48a']); } }
    if (!o.day) L.push(['c!', w / 4, -h * 0.75, 10, '#e8e6d8', 0.8]);
    if (o.snow) L.push(['r!', -w / 2, -12, w, 12, '#eef3f7']);
    L.push(['r', -3, -h, 6, h, fr], ['r', -w / 2, -h / 2 - 3, w, 6, fr]);
    if (o.open) L.push(['p!', `M3,${-h} L${w / 2 + 34},${-h + 22} L${w / 2 + 34},${-24} L3,0 Z`, '#cfe2ee', 0.35], ['p', `M3,${-h} L${w / 2 + 34},${-h + 22} L${w / 2 + 34},${-24} L3,0 Z`, 'none', 0.9, fr, 6]);
    L.push(['r', -w / 2 - 18, 0, w + 36, 12, shade(fr, -0.12)]);
    if (o.curt) { L.push(['p', `M${-w / 2 - 40},${-h - 30} L${-w / 2 + 10},${-h - 30} C${-w / 2},${-h / 2} ${-w / 2 + 10},${-20} ${-w / 2 - 10},20 L${-w / 2 - 40},20 Z`, o.curt]); L.push(['p', `M${w / 2 + 40},${-h - 30} L${w / 2 - 10},${-h - 30} C${w / 2},${-h / 2} ${w / 2 - 10},${-20} ${w / 2 + 10},20 L${w / 2 + 40},20 Z`, shade(o.curt, -0.2)]); }
    return L;
  };
  P.door = (o) => {
    const w = o.w || 120, h = o.h || 250, c = o.c || '#6b4a32', fr = o.frame || shade(c, -0.25);
    const L = [['r', -w / 2 - 10, -h - 10, w + 20, h + 10, fr]];
    if (o.open) { L.push(['r!', -w / 2, -h, w, h, '#14171c'], ['p', `M${-w / 2},${-h} L${-w / 2 + 34},${-h + 16} L${-w / 2 + 34},-6 L${-w / 2},0 Z`, c]); }
    else {
      L.push(['r', -w / 2, -h, w, h, c], ['r', -w / 2 + 14, -h + 16, w - 28, h * 0.4, shade(c, -0.1)], ['r', -w / 2 + 14, -h * 0.5, w - 28, h * 0.42, shade(c, -0.1)], ['c', w / 2 - 18, -h * 0.48, 6, '#c9b26a']);
      if (o.glass) L.push(['r', -w / 2 + 18, -h + 20, w - 36, h * 0.35, '#2a3c52']);
    }
    if (o.label) L.push(['r', -24, -h + 30, 48, 30, '#efe9dc', 3], ['t', 0, -h + 52, o.label, 20, '#222']);
    if (o.ruler) { for (let m = 1.5; m <= 2.01; m += 0.1) { const y = -m * PX_M; L.push(['l', w / 2 + 6, y, w / 2 + 24, y, '#f2c94c', 3], ['t!', w / 2 + 30, y + 5, m.toFixed(1), 13, '#f2c94c', 'start']); } L.push(['r', w / 2 + 6, -2.02 * PX_M, 4, 0.6 * PX_M, '#f2c94c']); }
    return L;
  };
  P.desk = (o) => {
    const w = o.w || 260, h = o.h || 110, c = o.c || '#7a5233';
    return [['e!', 0, 4, w / 2 + 10, 10, '#000', 0.25], ['r', -w / 2, -h, w, 14, shade(c, 0.12)], ['r', -w / 2 + 8, -h + 14, 14, h - 14, shade(c, -0.25)], ['r', w / 2 - 22, -h + 14, 14, h - 14, shade(c, -0.35)],
      ['r', w / 2 - 110, -h + 14, 88, h - 20, c], ['r', w / 2 - 104, -h + 22, 76, 26, shade(c, -0.1)], ['r', w / 2 - 104, -h + 54, 76, 26, shade(c, -0.1)], ['r', w / 2 - 74, -h + 32, 16, 5, '#d9c27a'], ['r', w / 2 - 74, -h + 64, 16, 5, '#d9c27a']];
  };
  P.chair = (o) => {
    const c = o.c || '#5a3b2a';
    return [['e!', 0, 4, 36, 7, '#000', 0.25], ['r', -30, -150, 10, 150, shade(c, -0.2)], ['r', -30, -150, 50, 12, c, 4], ['r', -34, -70, 70, 12, shade(c, 0.1), 3], ['r', 24, -60, 8, 60, shade(c, -0.3)], ['r', -30, -60, 8, 60, shade(c, -0.2)]];
  };
  P.table = (o) => {
    const c = o.c || '#4a3a2c', w = o.w || 120;
    return [['e!', 0, 4, w / 2, 8, '#000', 0.25], ['r', -6, -100, 12, 100, shade(c, -0.3)], ['r', -30, -6, 60, 8, shade(c, -0.2), 3], ['e', 0, -102, w / 2, 12, shade(c, 0.12)], ['r', -w / 2, -102, w, 8, c]];
  };
  P.sofa = (o) => {
    const c = o.c || '#7a2f35', w = o.w || 300;
    return [['e!', 0, 4, w / 2 + 10, 10, '#000', 0.25], ['r', -w / 2 + 20, -150, w - 40, 80, shade(c, -0.1), 18], ['r', -w / 2 + 20, -80, w - 40, 50, c, 10], ['r', -w / 2, -110, 44, 100, shade(c, 0.08), 16], ['r', w / 2 - 44, -110, 44, 100, shade(c, -0.18), 16],
      ['l', 0, -78, 0, -32, shade(c, -0.3), 2], ['r', -w / 2 + 14, -10, 10, 10, '#2a1d16'], ['r', w / 2 - 24, -10, 10, 10, '#2a1d16']];
  };
  P.bookshelf = (o) => {
    const w = o.w || 200, h = o.h || 300, c = o.c || '#5e4030', r = rng(o.seed || 5);
    const L = [['r', -w / 2, -h, w, h, shade(c, -0.3)], ['r', -w / 2, -h, 12, h, c], ['r', w / 2 - 12, -h, 12, h, shade(c, -0.15)]];
    const n = Math.floor(h / 70);
    for (let i = 0; i < n; i++) {
      const y = -h + 10 + i * 70; L.push(['r', -w / 2, y + 58, w, 10, c]);
      let x = -w / 2 + 14; while (x < w / 2 - 28) { const bw = 8 + r() * 14, bh = 34 + r() * 22; const cols = ['#8a2f2f', '#2f4f6a', '#6a5a2f', '#3f6a4a', '#7a6a5a', '#4a3a5a', '#a0703a']; L.push(['r', x, y + 58 - bh, bw, bh, cols[Math.floor(r() * cols.length)]]); x += bw + 2; if (r() > 0.9) x += 14; }
    }
    return L;
  };
  P.archshelf = (o) => {
    const w = o.w || 260, h = o.h || 320, r = rng(o.seed || 9);
    const L = [['r', -w / 2, -h, 10, h, '#6c737a'], ['r', w / 2 - 10, -h, 10, h, '#4c535a']];
    for (let i = 0; i < 4; i++) { const y = -h + 20 + i * 78; L.push(['r', -w / 2, y + 60, w, 8, '#7d858c']); let x = -w / 2 + 12; while (x < w / 2 - 50) { const bw = 40 + r() * 10; L.push(['r', x, y + 18, bw, 42, r() > 0.5 ? '#b89a6a' : '#a38455'], ['r', x + bw / 2 - 8, y + 30, 16, 8, '#efe6d0']); x += bw + 4; } }
    return L;
  };
  P.cabinet = (o) => {
    const c = o.c || '#7d8790', h = o.h || 190;
    const L = [['e!', 0, 4, 52, 7, '#000', 0.25], ['r', -45, -h, 90, h, c], ['r', 30, -h, 15, h, shade(c, -0.25)]];
    for (let i = 0; i < 4; i++) { const y = -h + 8 + i * (h / 4); L.push(['r', -38, y, 66, h / 4 - 10, shade(c, 0.08)], ['r', -16, y + 12, 22, 5, '#d0d4d8']); }
    if (o.open) L.push(['r', -50, -h + 8 + (h / 4), 76, h / 4 - 10, shade(c, 0.2)], ['r', -44, -h + 4 + (h / 4), 64, 12, '#efe6d0']);
    return L;
  };
  P.lamp = (o) => {
    const c = o.c || '#c9a64a';
    const L = [];
    if (o.on !== false) L.push(['p!', 'M-40,-250 L40,-250 L140,0 L-140,0 Z', '#ffe8a0', 0.12]);
    L.push(['e!', 0, 4, 34, 6, '#000', 0.25], ['r', -26, -8, 52, 8, '#333', 3], ['r', -3, -250, 6, 244, '#3a3a3a'], ['p', 'M-40,-250 L40,-250 L26,-300 L-26,-300 Z', c], ['p', 'M10,-250 L40,-250 L26,-300 L6,-300 Z', shade(c, -0.25)]);
    return L;
  };
  P.desklamp = (o) => {
    const c = o.c || '#2f5a3f';
    return [['p!', 'M-10,-60 L40,-60 L80,0 L-40,0 Z', '#ffe8a0', 0.15], ['r', -20, -6, 40, 6, '#333', 2], ['l', 0, -6, -14, -50, '#555', 4], ['l', -14, -50, 14, -70, '#555', 4], ['p', 'M4,-72 L34,-60 L20,-46 Z', c]];
  };
  P.bulb = (o) => {
    const L = [['l', 0, -500, 0, -340, '#222', 2]];
    if (o.on !== false) L.push(['p!', 'M-8,-330 L8,-330 L220,0 L-220,0 Z', '#ffe7a6', 0.1], ['c!', 0, -330, 40, '#ffe7a6', 0.25]);
    L.push(['c', 0, -330, 12, o.on === false ? '#888' : '#fff3c4']);
    return L;
  };
  P.monitor = (o) => {
    const scr = o.scr || '#1f3b57';
    const L = [['r', -8, -26, 16, 26, '#333'], ['r', -30, -4, 60, 6, '#333', 2], ['r', -70, -110, 140, 88, '#222', 4], ['r', -62, -102, 124, 72, scr]];
    if (o.text) L.push(['r!', -54, -94, 108, 56, '#f4f1e8'], ['t!', 0, -70, o.text, 11, '#222'], ['l!', -46, -58, 46, -58, '#999', 2], ['l!', -46, -50, 30, -50, '#999', 2]);
    return L;
  };
  P.mirror = (o) => {
    const w = o.w || 200, h = o.h || 150;
    const L = [['r', -w / 2 - 14, -h - 14, w + 28, h + 28, '#2c2c2c', 4], ['r!', -w / 2, -h, w, h, '#8fa6b3'], ['p!', `M${-w / 2},${-h} L${-w / 2 + 50},${-h} L${-w / 2},${-h + 60} Z`, '#ffffff', 0.25]];
    for (let i = 0; i < 5; i++) { L.push(['c', -w / 2 - 7 + i * ((w + 14) / 4), -h - 7, 8, '#fff1b8']); }
    for (let i = 1; i < 4; i++) { L.push(['c', -w / 2 - 7, -h - 7 + i * ((h + 14) / 4), 8, '#fff1b8'], ['c', w / 2 + 7, -h - 7 + i * ((h + 14) / 4), 8, '#fff1b8']); }
    return L;
  };
  P.coatrack = (o) => {
    const L = [['e!', 0, 4, 30, 6, '#000', 0.25], ['r', -4, -280, 8, 280, '#3a2a20'], ['p', 'M-30,0 L0,-30 L30,0 Z', '#3a2a20'], ['l', 0, -270, -26, -256, '#3a2a20', 5], ['l', 0, -270, 26, -256, '#3a2a20', 5]];
    if (o.coat) L.push(['p', 'M-26,-256 C-44,-240 -50,-150 -46,-110 L10,-110 C8,-170 0,-230 -10,-262 Z', o.coat], ['p', 'M-10,-262 C0,-230 8,-170 10,-110 L-6,-110 C-6,-170 -10,-230 -18,-256 Z', shade(o.coat, -0.25)]);
    if (o.bag) L.push(['r', 6, -262, 46, 170, o.bag, 8], ['r', 6, -262, 46, 170, '#000', 8, 0.15], ['l', 29, -270, 29, -262, '#888', 3], ['l', 29, -250, 29, -100, '#999', 2]);
    return L;
  };
  P.violincase = (o) => {
    const c = o.c || '#1e4a36';
    const L = [['e!', 0, 4, 130, 8, '#000', 0.25], ['p', 'M-130,-8 C-130,-40 -80,-44 -40,-36 C0,-30 40,-46 130,-30 L130,-6 Z', shade(c, -0.2)]];
    if (o.open) {
      L.push(['p', 'M-128,-10 C-128,-34 -80,-38 -40,-32 C0,-26 40,-40 126,-28 L126,-12 Z', '#7a1f2b'], ['p', 'M-120,-14 C-110,-28 -80,-30 -60,-24 C-50,-34 -20,-34 -10,-24 L100,-22 L100,-16 L-10,-16 C-20,-8 -50,-8 -60,-16 C-80,-10 -110,-8 -120,-14 Z', '#5a1520']);
      L.push(['p', 'M-128,-36 C-130,-90 -80,-100 -40,-92 C0,-86 40,-104 126,-84 L126,-34 C40,-50 0,-36 -40,-42 C-80,-48 -128,-44 -128,-36 Z', c]);
      if (o.violin) L.push(['p', 'M-110,-18 C-100,-30 -76,-30 -62,-22 C-52,-32 -26,-32 -16,-20 L96,-20 L96,-17 L-16,-17 C-26,-6 -52,-6 -62,-14 C-76,-6 -100,-6 -110,-18 Z', '#9a4a1a']);
    } else L.push(['p', 'M-130,-8 C-130,-50 -80,-56 -40,-48 C0,-40 40,-58 130,-42 L130,-8 Z', c], ['r', -8, -36, 16, 8, '#c9b26a']);
    return L;
  };
  P.violin = (o) => [['p', 'M-14,-150 C-40,-140 -44,-110 -26,-96 C-46,-84 -46,-40 -20,-26 C-8,-20 8,-20 20,-26 C46,-40 46,-84 26,-96 C44,-110 40,-140 14,-150 Z', '#a0521e'], ['r', -4, -230, 8, 90, '#2a1a12'], ['c', 0, -236, 9, '#2a1a12'], ['p', 'M-8,-100 q-4,10 0,20 M8,-100 q4,10 0,20', 'none', 1, '#2a1a12', 2], ['r', -10, -50, 20, 6, '#2a1a12']];
  P.piano = (o) => {
    const c = o.c || '#151515';
    return [['e!', 0, 4, 220, 12, '#000', 0.3], ['p', 'M-220,-150 L120,-150 C190,-150 230,-120 230,-90 L230,-70 L-220,-70 Z', c], ['p', 'M-210,-150 L140,-148 L-40,-330 Z', shade(c, 0.12)], ['l', -40, -330, -60, -150, '#666', 3],
      ['r', -220, -70, 60, 10, '#f0ece0'], ['r', -210, -64, 8, 64, c], ['r', 200, -64, 8, 64, c], ['r', -20, -64, 8, 64, c], ['r', -240, -110, 26, 40, '#f0ece0']];
  };
  P.pianobench = (o) => [['e!', 0, 4, 60, 6, '#000', 0.25], ['r', -60, -70, 120, 22, o.c || '#151515', 4], ['r', -56, -48, 8, 48, '#151515'], ['r', 48, -48, 8, 48, '#151515']];
  P.crate = (o) => {
    const w = o.w || 200, h = o.h || 110, c = o.c || '#a07a4a';
    const L = [['e!', 0, 4, w / 2, 7, '#000', 0.25], ['r', -w / 2, -h, w, h, c], ['r', w / 2 - 18, -h, 18, h, shade(c, -0.25)]];
    for (let i = 1; i < 3; i++) L.push(['l', -w / 2, -h + i * h / 3, w / 2, -h + i * h / 3, shade(c, -0.3), 2]);
    L.push(['l', -w / 2, -h, w / 2 - 18, 0, shade(c, -0.25), 6]);
    if (o.label) L.push(['r', -50, -h + 12, 100, 24, '#efe6d0', 2], ['t', 0, -h + 29, o.label, 12, '#333']);
    if (o.open) L.push(['p', `M${-w / 2},${-h} L${-w / 2 + 30},${-h - 50} L${w / 2 + 10},${-h - 40} L${w / 2 - 18},${-h} Z`, shade(c, 0.12)]);
    return L;
  };
  P.curtain = (o) => {
    const c = o.c || '#7a1420', w = o.w || 160, h = o.h || 520;
    const L = [['r', -w / 2, -h, w, h, c]];
    for (let i = 0; i < 5; i++) L.push(['r', -w / 2 + i * (w / 5) + 8, -h, w / 10, h, shade(c, -0.25)]);
    return L;
  };
  P.keyboard = (o) => {
    const L = [['r', -90, -120, 180, 120, '#6b4a32', 4], ['r', -84, -114, 168, 108, '#8a6a4a']];
    const n = o.n || 12;
    for (let i = 0; i < n; i++) {
      const x = -70 + (i % 6) * 28, y = -96 + Math.floor(i / 6) * 50; L.push(['c', x, y, 3, '#333'], ['t!', x, y - 8, String(i + 1), 9, '#efe6d0']);
      if (!(o.missing || []).includes(i + 1)) L.push(['l', x, y, x, y + 16, '#999', 2], ['p', `M${x - 4},${y + 16} h8 v10 h-3 v4 h-2 v-4 h-3 Z`, '#c9b26a'], ['r', x - 5, y + 30, 10, 8, i % 2 ? '#c0392b' : '#2e86c1', 2]);
    }
    return L;
  };
  P.plant = (o) => [['e!', 0, 4, 30, 6, '#000', 0.25], ['p', 'M-26,-60 L26,-60 L20,0 L-20,0 Z', o.c || '#a0522d'], ['p', 'M0,-60 C-40,-100 -50,-140 -30,-170 C-10,-130 0,-110 0,-60 Z', '#3f7a4a'], ['p', 'M0,-60 C30,-110 50,-130 46,-160 C20,-140 6,-110 0,-60 Z', '#2f6a3a'], ['p', 'M0,-60 C-6,-120 6,-170 10,-190 C20,-150 14,-110 0,-60 Z', '#4a8a55']];
  P.bin = (o) => [['e!', 0, 4, 30, 6, '#000', 0.25], ['p', 'M-26,-80 L26,-80 L20,0 L-20,0 Z', o.c || '#5a5f66'], ['r', -30, -86, 60, 8, shade(o.c || '#5a5f66', 0.2), 3], o.full ? ['p', 'M-22,-86 C-10,-104 10,-100 20,-88', '#efe6d0'] : null];
  P.counter = (o) => {
    const w = o.w || 400, c = o.c || '#5a3a2a';
    return [['e!', 0, 4, w / 2, 8, '#000', 0.25], ['r', -w / 2, -150, w, 150, c], ['r', -w / 2 - 10, -164, w + 20, 16, shade(c, 0.25)], ['r', -w / 2 + 10, -130, w - 20, 6, shade(c, -0.2)], ['r', -w / 2 + 10, -70, w - 20, 6, shade(c, -0.2)]];
  };
  P.coffee = (o) => [['r', -40, -110, 80, 110, '#2b2b2b', 6], ['r', -30, -96, 60, 30, '#555'], ['r', -6, -60, 12, 14, '#888'], ['r', -14, -24, 28, 24, '#f4f1e8', 3], ['c', 22, -88, 4, '#e74c3c']];
  P.bed = (o) => {
    const c = o.c || '#5b6e8a';
    return [['e!', 0, 4, 170, 10, '#000', 0.25], ['r', -170, -150, 20, 150, '#4a3426'], ['r', -150, -70, 320, 40, '#4a3426'], ['r', -150, -100, 320, 34, '#eee9df', 8], ['r', -140, -126, 80, 30, '#f7f3ec', 12], ['r', -80, -108, 250, 44, c, 10], ['r', 150, -30, 12, 30, '#3a2a1e'], ['r', -150, -30, 12, 30, '#3a2a1e']];
  };
  function vehicle(o, kind) {
    const c = o.c || '#8a1f1f', L = [['e!', 0, 4, kind === 'van' ? 220 : 200, 12, '#000', 0.3]];
    if (kind === 'van') { L.push(['p', 'M-220,-30 L-220,-190 L100,-190 C150,-190 170,-150 190,-110 L220,-100 L220,-30 Z', c], ['p', 'M110,-176 C140,-176 158,-150 172,-118 L110,-118 Z', '#2a3c52'], ['r', -200, -176, 280, 4, shade(c, 0.2)]); }
    else if (kind === 'suv') { L.push(['p', 'M-210,-30 L-210,-110 L-150,-120 L-110,-180 L110,-180 L160,-118 L210,-104 L210,-30 Z', c], ['p', 'M-100,-168 L-10,-168 L-10,-122 L-140,-122 Z', '#2a3c52'], ['p', 'M5,-168 L100,-168 L140,-122 L5,-122 Z', '#2a3c52']); }
    else { L.push(['p', 'M-200,-30 L-200,-90 L-140,-100 L-90,-150 L80,-150 L130,-100 L200,-90 L200,-30 Z', c], ['p', 'M-82,-140 L-10,-140 L-10,-102 L-120,-102 Z', '#2a3c52'], ['p', 'M5,-140 L72,-140 L112,-102 L5,-102 Z', '#2a3c52']); }
    L.push(['p', 'M-200,-60 L200,-60 L200,-30 L-200,-30 Z', shade(c, -0.25)]);
    for (const x of [-130, 130]) L.push(['c', x, -30, 34, '#1a1a1a'], ['c', x, -30, 16, '#8a8f96']);
    if (o.open) L.push(['p', 'M-10,-140 L60,-170 L60,-40 L-10,-40 Z', shade(c, 0.15)], ['p', 'M0,-132 L52,-156 L52,-110 L0,-104 Z', '#2a3c52']);
    if (o.plate) L.push(['r', 160, -62, 46, 16, '#f7f7f2', 2], ['t', 183, -50, o.plate, 10, '#111', 'middle', 700]);
    if (o.logo) L.push(['t', -40, -110, o.logo, 26, '#efe6d0', 'middle', 700]);
    if (o.lights) L.push(['p!', 'M200,-80 L520,-150 L520,40 L200,-40 Z', '#fff3c4', 0.12]);
    return L;
  }
  P.car = (o) => vehicle(o, 'car'); P.van = (o) => vehicle(o, 'van'); P.suv = (o) => vehicle(o, 'suv');
  P.tree = (o) => {
    const L = [['e!', 0, 4, 50, 8, '#000', 0.25]];
    if (o.pine) { L.push(['r', -8, -60, 16, 60, '#4a3426']); for (let i = 0; i < 4; i++) { const y = -60 - i * 70, w = 110 - i * 22; L.push(['p', `M${-w},${y} L0,${y - 110} L${w},${y} Z`, i % 2 ? '#1f4a33' : '#24563b'], ['p', `M${-w + 10},${y} L0,${y - 20} L${w - 10},${y} L${w - 30},${y - 12} L0,${y - 34} L${-w + 30},${y - 12} Z`, '#eef3f7', 0.85]); } }
    else { L.push(['p', 'M-12,0 L-8,-200 L-40,-280 M-8,-200 L0,-300 L10,-200 L50,-270 M10,-200 L12,0 Z', '#3a2c22', null, '#3a2c22', 10]); L.push(['l', -8, -150, -70, -210, '#3a2c22', 7], ['l', 8, -170, 70, -230, '#3a2c22', 7], ['l', -40, -280, -60, -320, '#3a2c22', 4], ['l', 50, -270, 80, -300, '#3a2c22', 4]); }
    return L;
  };
  P.pier = (o) => {
    const w = o.w || 360;
    const L = [['r', -w / 2, -20, w, 20, '#6b5236'], ['r', -w / 2, -24, w, 6, '#eef3f7']];
    for (let i = 0; i < 6; i++) L.push(['r', -w / 2 + 10 + i * (w / 6), 0, 12, 40, '#4a3828']);
    return L;
  };
  P.fireplace = (o) => {
    const c = o.burnt ? '#2a2522' : (o.c || '#8a8580');
    const L = [['r', -110, -200, 220, 200, c], ['r', -130, -214, 260, 20, shade(c, 0.15)], ['r', -60, -120, 120, 120, '#141210']];
    if (!o.burnt && o.fire) L.push(['p!', 'M-30,0 C-40,-40 -10,-50 -6,-90 C10,-60 40,-50 30,0 Z', '#e67e22'], ['p!', 'M-14,0 C-20,-24 0,-30 2,-56 C14,-36 24,-24 16,0 Z', '#f9d36a']);
    if (o.blood) L.push(['p!', 'M96,-196 c6,2 10,8 6,14 c-4,6 -12,2 -10,-6 Z', '#6a1010', 0.9], ['p!', 'M70,-188 c4,0 6,4 3,7 c-3,2 -6,0 -5,-3 Z', '#6a1010', 0.8]);
    if (o.burnt) L.push(['p!', 'M-110,-200 C-60,-260 40,-250 110,-200 Z', '#000', 0.5]);
    return L;
  };
  P.stairs = (o) => {
    const c = o.c || '#6b4a32', L = [];
    for (let i = 0; i < 7; i++) L.push(['r', -100 + i * 30, -30 - i * 40, 200 - i * 30, 30 + i * 40, i % 2 ? c : shade(c, -0.1)]);
    L.push(['l', -100, -60, 110, -320, '#3a2a20', 6]);
    return L;
  };
  P.boxes = (o) => {
    const c = o.c || '#b88a55';
    return [['e!', 0, 4, 110, 8, '#000', 0.25], ['r', -100, -80, 110, 80, c], ['r', 14, -70, 90, 70, shade(c, -0.1)], ['r', -70, -150, 100, 70, shade(c, 0.08)], ['l', -100, -40, 10, -40, '#c9a46a', 6], ['l', -70, -115, 30, -115, '#c9a46a', 6], o.label ? ['t', -45, -100, o.label, 12, '#333'] : null];
  };
  P.copier = (o) => [['e!', 0, 4, 70, 7, '#000', 0.25], ['r', -70, -130, 140, 130, '#d4d6d8', 6], ['r', 40, -130, 30, 130, '#a9adb1', 6], ['r', -60, -146, 120, 18, '#bfc3c7', 4], ['r', -30, -112, 50, 20, '#1f3b57', 3], ['r', -64, -60, 100, 8, '#8a8f96'], ['c', 34, -104, 4, '#2ecc71']];
  P.safe = (o) => {
    const L = [['e!', 0, 4, 60, 7, '#000', 0.25], ['r', -60, -140, 120, 140, '#3d4650', 6], ['r', 36, -140, 24, 140, '#2c333a', 6]];
    if (o.open) L.push(['r!', -50, -130, 86, 120, '#14171c'], ['p', 'M-50,-130 L-96,-118 L-96,-22 L-50,-10 Z', '#4d5862'], ['r!', -44, -70, 74, 4, '#555']);
    else L.push(['c', -6, -76, 22, '#8a939b'], ['c', -6, -76, 12, '#5d666e'], ['r', 20, -84, 8, 22, '#aab2b9', 3]);
    return L;
  };
  P.model = (o) => {
    const L = [['r', -150, -20, 300, 20, '#e9e4d8'], ['r', -150, -20, 300, 6, '#5f8a5a']];
    const r = rng(11); for (let i = 0; i < 7; i++) { const w = 26 + r() * 20, h = 40 + r() * 90, x = -140 + i * 40; L.push(['r', x, -20 - h, w, h, '#f7f4ec'], ['r', x + w - 8, -20 - h, 8, h, '#d8d2c4']); for (let j = 0; j < h / 16 - 1; j++) L.push(['r!', x + 5, -h - 10 + j * 16, w - 16, 5, '#9fb7c8']); }
    for (let i = 0; i < 5; i++) L.push(['c', -130 + i * 62, -26, 8, '#4a7a45']);
    return L;
  };
  P.pump = (o) => [['e!', 0, 4, 50, 7, '#000', 0.25], ['r', -40, -200, 80, 200, o.c || '#c0392b', 6], ['r', -30, -180, 60, 50, '#1f2a36', 3], ['t', 0, -150, o.n || '95', 20, '#f2c94c'], ['r', 40, -150, 16, 70, '#222', 4], ['p', 'M56,-140 C80,-130 80,-80 56,-70', 'none', 1, '#222', 5]];
  P.lockers = (o) => {
    const L = [['e!', 0, 4, 130, 7, '#000', 0.25]];
    for (let i = 0; i < 4; i++) { L.push(['r', -128 + i * 64, -260, 62, 260, i % 2 ? '#5d7a8c' : '#557282'], ['r', -112 + i * 64, -240, 30, 4, '#2c3e4a'], ['r', -112 + i * 64, -230, 30, 4, '#2c3e4a'], ['r', -82 + i * 64, -140, 4, 22, '#c9cfd4']); }
    return L;
  };
  P.boots = (o) => [['p', 'M-40,0 L-40,-50 L-20,-50 L-16,-14 L10,-10 L12,0 Z', o.c || '#1e1e1e'], ['p', 'M10,0 L10,-50 L30,-50 L34,-14 L60,-10 L62,0 Z', shade(o.c || '#1e1e1e', 0.15)], ['l', -40, -2, 12, -2, '#555', 3], ['l', 10, -2, 62, -2, '#555', 3]];
  P.board = (o) => {
    const w = o.w || 320, h = o.h || 200, L = [['r', -w / 2 - 8, -h - 8, w + 16, h + 16, '#5a3e2a'], ['r', -w / 2, -h, w, h, '#b9915e']];
    const r = rng(o.seed || 4), pts = [];
    for (let i = 0; i < (o.n || 6); i++) { const x = -w / 2 + 20 + r() * (w - 80), y = -h + 14 + r() * (h - 70); pts.push([x + 25, y + 6]); L.push(['r', x, y, 50, 56, '#f7f3ea'], ['r', x + 5, y + 5, 40, 32, ['#8aa0b0', '#b0a08a', '#9a8aa0'][i % 3]], ['c', x + 25, y + 4, 4, '#c0392b']); }
    for (let i = 1; i < pts.length; i++) L.push(['l!', pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1], '#c0392b', 2]);
    return L;
  };
  P.canister = (o) => [['e!', 0, 4, 34, 6, '#000', 0.25], ['p', 'M-30,0 L-30,-80 L-10,-100 L24,-100 L30,-90 L30,0 Z', o.c || '#2f7a3a'], ['r', 10, -112, 14, 14, '#222'], ['p', 'M-20,-96 L6,-96 L6,-84 L-20,-84 Z', '#14171c'], ['p', 'M-24,-70 L24,-20 M24,-70 L-24,-20', 'none', 0.4, shade(o.c || '#2f7a3a', -0.3), 4]];
  P.outline = () => [['p!', 'M-130,-6 C-120,-20 -96,-22 -80,-14 L-40,-30 C-30,-40 -10,-36 0,-26 L60,-30 L120,-46 L126,-38 L70,-16 L110,6 L104,14 L40,-4 C10,4 -40,8 -80,4 C-100,12 -126,8 -130,-6 Z', 'none', 1, '#f5f5f0', 4]];
  P.debris = (o) => [['r', -150, -20, 220, 20, '#1d1a18', 3], ['p', 'M-60,-20 L80,-90 L92,-76 L-46,-8 Z', '#2b2522'], ['p', 'M20,0 L160,-40 L166,-26 L30,10 Z', '#3a2f28'], ['e!', -20, -2, 120, 10, '#555', 0.4]];
  P.brick = () => [['r', -24, -16, 48, 16, '#9a4a32', 2], ['l', -24, -8, 24, -8, '#7a3a26', 1]];
  P.stove = (o) => [['e!', 0, 4, 70, 7, '#000', 0.25], ['r', -70, -170, 140, 170, '#efeae0', 4], ['r', 40, -170, 30, 170, '#d4cfc4', 4], ['r', -60, -150, 110, 70, '#2c2c2c', 3], ['r', -72, -184, 144, 16, '#3a3a3a', 3], ['c', -40, -176, 4, '#888'], ['c', -10, -176, 4, '#888'], ['r', -36, -228, 70, 44, '#9a9fa6', 8], ['r', -46, -228, 90, 8, '#7a7f86', 3]];
  P.glass = (o) => [['p', 'M-14,-34 L14,-34 L11,0 L-11,0 Z', '#d6e6ee', 0.7], ['p', 'M-12,-16 L12,-16 L11,0 L-11,0 Z', '#b9772a', 0.8], ['r', 30, -86, 26, 86, '#5a3a1a', 4], ['r', 37, -110, 12, 26, '#3a2a10', 2], ['r', 30, -60, 26, 28, '#efe6d0']];
  P.blister = () => [['r!', -22, -8, 44, 8, '#c9ced4', 2], ['c!', -12, -4, 3, '#eef2f5'], ['c!', 0, -4, 3, '#eef2f5'], ['c!', 12, -4, 3, '#eef2f5']];
  P.person = (o) => {
    const h = (o.m || 1.78) * PX_M, coat = o.c || '#2f3b48', pants = o.pants || '#22262c', skin = o.skin || '#e1b08c', hair = o.hair || '#3a2a20';
    const hr = h * 0.068, top = -h, L = [['e!', 0, 4, 50, 8, '#000', 0.25]];
    const lean = o.limp ? 8 : 0;
    L.push(['r', -22, -h * 0.48, 18, h * 0.46, pants], ['r', 4 + lean, -h * 0.48, 18, h * 0.46, shade(pants, -0.15)], ['r', -26, -14, 26, 14, '#151515', 4], ['r', 2 + lean, -14, 28, 14, '#151515', 4]);
    L.push(['p', `M-40,${-h * 0.82} C-40,${-h * 0.86} 40,${-h * 0.86} 40,${-h * 0.82} L44,${-h * 0.42} L-44,${-h * 0.42} Z`, coat], ['p', `M10,${-h * 0.85} L40,${-h * 0.82} L44,${-h * 0.42} L14,${-h * 0.42} Z`, shade(coat, -0.2)]);
    L.push(['r', -54, -h * 0.8, 16, h * 0.36, shade(coat, -0.1), 8], ['r', 38, -h * 0.8, 16, h * 0.36, shade(coat, -0.3), 8]);
    L.push(['r', -8, -h * 0.9, 16, h * 0.06, skin], ['c', 0, top + hr + 2, hr, skin]);
    if (o.hood) L.push(['p', `M${-hr - 8},${top + hr * 2.4} C${-hr - 10},${top - 6} ${hr + 10},${top - 6} ${hr + 8},${top + hr * 2.4} C${hr},${top + hr * 1.5} ${-hr},${top + hr * 1.5} ${-hr - 8},${top + hr * 2.4} Z`, shade(coat, -0.1)], ['e', 0, top + hr + 6, hr * 0.7, hr * 0.8, '#1a1a1a', 0.85]);
    else if (o.cap) L.push(['p', `M${-hr},${top + hr} C${-hr},${top - 4} ${hr},${top - 4} ${hr},${top + hr} Z`, o.cap], ['r', 0, top + hr - 4, hr + 14, 6, shade(o.cap, -0.15), 2]);
    else L.push(['p', `M${-hr},${top + hr} C${-hr},${top - 6} ${hr},${top - 6} ${hr},${top + hr} C${hr * 0.4},${top + hr * 0.4} ${-hr * 0.4},${top + hr * 0.4} ${-hr},${top + hr} Z`, hair]);
    if (o.scarf) L.push(['r', -22, -h * 0.86, 44, 14, o.scarf, 6]);
    if (o.bag === 'garment') L.push(['r', 44, -h * 0.86, 40, h * 0.56, '#1d1d1f', 8], ['l', 64, -h * 0.9, 64, -h * 0.86, '#999', 3], ['l', 64, -h * 0.82, 64, -h * 0.34, '#555', 2]);
    if (o.bag === 'backpack') L.push(['r', -60, -h * 0.8, 26, h * 0.3, '#151515', 8]);
    if (o.bag === 'trash') L.push(['p', `M48,${-h * 0.46} C38,${-h * 0.36} 46,${-h * 0.26} 64,${-h * 0.26} C82,${-h * 0.26} 88,${-h * 0.36} 76,${-h * 0.46} Z`, '#1a1a1a']);
    if (o.bag === 'canister') L.push(['p', `M48,${-h * 0.44} L48,${-h * 0.26} L90,${-h * 0.26} L90,${-h * 0.4} L80,${-h * 0.46} Z`, '#2f7a3a']);
    if (o.bag === 'folder') L.push(['r', 44, -h * 0.6, 30, 40, '#c9a64a', 2]);
    if (o.cig) L.push(['l', 46, -h * 0.82, 60, -h * 0.84, '#eee', 3], ['c!', 64, -h * 0.86, 6, '#bbb', 0.5]);
    if (o.phone) L.push(['r', 40, -h * 0.82, 10, 18, '#222', 2]);
    return L;
  };
  P.marker = (o) => [['p!', 'M-22,0 L-12,-44 L12,-44 L22,0 Z', '#f2c230'], ['p!', 'M8,-44 L12,-44 L22,0 L14,0 Z', '#c99a10'], ['t!', -2, -12, String(o.n || 1), 22, '#111', 'middle', 700]];
  P.prints = (o) => { const L = []; const n = o.n || 4; for (let i = 0; i < n; i++) { const x = i * 46, y = (i % 2) * 22; L.push(['e!', x, y, 10, 18, o.c || '#6a5a4a', 0.55], ['e!', x, y - 22, 7, 8, o.c || '#6a5a4a', 0.55]); } return L; };
  P.snowpile = (o) => [['e!', 0, 0, o.w || 120, 18, '#eef3f7'], ['e!', -20, -8, (o.w || 120) * 0.6, 14, '#f7fafc']];
  P.tape = (o) => { const w = o.w || 600, L = [['r!', -w / 2, -10, w, 20, '#f2c230']]; for (let i = 0; i < w / 120; i++) L.push(['t!', -w / 2 + 60 + i * 120, 5, 'POLICIJA', 13, '#111', 'middle', 700]); return L; };
  P.scarf = (o) => [['p!', 'M-60,0 C-40,-14 0,-10 20,-4 C40,2 60,-6 70,-2 L66,6 C40,8 10,10 -20,8 C-40,8 -56,6 -60,0 Z', o.c || '#c0392b']];
  P.phone = () => [['r', -12, -6, 24, 6, '#222', 2], ['r!', -10, -5, 20, 3, '#2a4a6a']];
  P.papers = (o) => { const L = []; const r = rng(o.seed || 2); for (let i = 0; i < (o.n || 5); i++) L.push(['p!', `M${-60 + r() * 100},${-4 + r() * 6} l40,-6 l6,10 l-40,6 Z`, '#f4f1e8']); return L; };
  P.building = (o) => {
    const w = o.w || 300, h = o.h || 300, c = o.c || '#8a8278', L = [['r', -w / 2, -h, w, h, c], ['r', w / 2 - 20, -h, 20, h, shade(c, -0.2)]];
    for (let y = -h + 30; y < -60; y += 60) for (let x = -w / 2 + 24; x < w / 2 - 50; x += 56) L.push(['r', x, y, 30, 36, o.lit && ((x + y) % 3 === 0) ? '#f3d48a' : '#2a3442']);
    if (o.sign) L.push(['r', -w / 2 + 20, -64, w - 60, 30, '#1d1d1d'], ['t', -10, -43, o.sign, 16, '#f2c94c', 'middle', 700]);
    return L;
  };
  P.villa = (o) => {
    const c = o.burnt ? '#2b2421' : (o.c || '#c9b48a'), L = [];
    L.push(['r', -220, -220, 440, 220, c], ['p', 'M-250,-220 L0,-360 L250,-220 Z', o.burnt ? '#1a1614' : '#6a3a2a'], ['r', 100, -330, 40, 80, o.burnt ? '#1a1614' : '#7a4a36']);
    for (let i = 0; i < 18; i++) L.push(['l', -220 + i * 26, -220, -220 + i * 26, 0, shade(c, -0.15), 2]);
    for (const x of [-160, -40, 80]) L.push(['r', x, -170, 60, 80, o.burnt ? '#000' : '#2a3442'], ['r', x - 6, -176, 72, 8, o.burnt ? '#111' : '#efe6d0']);
    L.push(['r', -20, -90, 50, 90, o.burnt ? '#000' : '#4a3020'], ['p', 'M-60,-260 L0,-300 L60,-260 L50,-260 L0,-290 L-50,-260 Z', o.burnt ? '#111' : '#efe6d0']);
    if (o.burnt) L.push(['p!', 'M-220,-220 C-150,-300 -40,-260 0,-330 C60,-270 160,-290 220,-220 Z', '#000', 0.45], ['p!', 'M-60,-200 C-40,-140 20,-120 40,-60', 'none', 0.4, '#111', 30]);
    if (o.sign) L.push(['r', -60, -210, 120, 26, '#efe6d0', 3], ['t', 0, -191, o.sign, 15, '#3a2a1e', 'middle', 700, "'Playfair Display',serif"]);
    return L;
  };
  P.streetlamp = (o) => [['p!', 'M-10,-330 L10,-330 L120,0 L-120,0 Z', '#ffe8a0', 0.12], ['r', -5, -330, 10, 330, '#2a2f36'], ['r', -18, -350, 36, 24, '#2a2f36', 4], ['r', -14, -330, 28, 8, '#fff1b8']];
  P.fence = (o) => { const w = o.w || 400, L = [['r', -w / 2, -60, w, 8, '#3a3a3a'], ['r', -w / 2, -20, w, 8, '#3a3a3a']]; for (let x = -w / 2; x <= w / 2; x += 20) L.push(['r', x, -90, 5, 90, '#3a3a3a']); if (o.gate) L.push(['r', -40, -110, 80, 110, '#4a4a4a', 3, 0.0]); return L; };
  P.shed = (o) => [['e!', 0, 4, 120, 8, '#000', 0.25], ['r', -110, -150, 220, 150, '#6b5236'], ['p', 'M-130,-150 L0,-200 L130,-150 Z', '#3a2c22'], ['r', -30, -110, 60, 110, '#3a2c22'], ['p!', 'M-130,-150 L0,-200 L130,-150 L120,-146 L0,-190 L-120,-146 Z', '#eef3f7'], ['r', 50, -120, 40, 30, '#1b2a42']];
  P.cam = (o) => [['r', -6, -10, 12, 30, '#444'], ['p', 'M-30,-30 L30,-24 L30,-4 L-30,-10 Z', '#e9e9e9'], ['c', 30, -14, 5, '#222'], ['c!', -20, -22, 3, '#e74c3c']];
  P.reception = (o) => [['e!', 0, 4, 170, 8, '#000', 0.25], ['r', -160, -120, 320, 120, '#3a4652'], ['r', -170, -132, 340, 14, '#c9b28a'], ['r', -140, -100, 280, 6, '#2c3640'], ['t', 0, -60, o.label || 'REGISTRATŪRA', 16, '#c9b28a', 'middle', 700]];
  P.turnstile = () => [['r', -10, -110, 20, 110, '#8a939b'], ['r', -12, -116, 24, 10, '#5d666e'], ['l', 10, -90, 70, -90, '#c9cfd4', 6], ['c', -4, -100, 4, '#2ecc71']];
  P.painting = (o) => [['r', -(o.w || 120) / 2 - 10, -(o.h || 90) - 10, (o.w || 120) + 20, (o.h || 90) + 20, '#a07a3a'], ['r', -(o.w || 120) / 2, -(o.h || 90), o.w || 120, o.h || 90, o.c || '#5a7a8a'], ['p!', `M${-(o.w || 120) / 2},${-20} C-10,${-60} 10,${-40} ${(o.w || 120) / 2},${-50} L${(o.w || 120) / 2},0 L${-(o.w || 120) / 2},0 Z`, '#3f5a3f']];
  P.clock = (o) => [['c', 0, -40, 40, '#efe6d0'], ['c!', 0, -40, 34, '#fffaf0'], ['l!', 0, -40, 0, -66, '#222', 4], ['l!', 0, -40, 18, -40 + 6, '#222', 3], ['c!', 0, -40, 3, '#222']];
  P.rug = (o) => [['e!', 0, 0, o.w || 200, 30, o.c || '#7a3b3b', 0.9], ['e!', 0, 0, (o.w || 200) - 30, 20, shade(o.c || '#7a3b3b', 0.15), 0.9]];
  P.sign = (o) => [['r', -(o.w || 160) / 2, -40, o.w || 160, 40, o.c || '#1d1d1d', 4], ['t', 0, -14, o.text || '', o.size || 18, o.tc || '#f2c94c', 'middle', 700]];
  P.wallshelf = (o) => [['r', -100, -10, 200, 10, '#5a3e2a'], ['r', -90, -50, 30, 40, '#8a2f2f'], ['r', -56, -60, 24, 50, '#2f4f6a'], ['r', 10, -40, 60, 30, '#c9b28a', 3]];
  P.tv = () => [['r', -90, -110, 180, 104, '#111', 4], ['r', -84, -104, 168, 92, '#1f2f3f'], ['r', -20, -6, 40, 6, '#222']];
  P.kitchen = (o) => [['e!', 0, 4, 160, 8, '#000', 0.25], ['r', -160, -110, 320, 110, '#e9e3d6'], ['r', -164, -118, 328, 10, '#8a7a66'], ['l', -50, -100, -50, -6, '#cfc6b4', 2], ['l', 60, -100, 60, -6, '#cfc6b4', 2], ['r', -160, -320, 320, 100, '#e9e3d6'], ['l', -50, -316, -50, -224, '#cfc6b4', 2], ['l', 60, -316, 60, -224, '#cfc6b4', 2]];
  P.pot = () => [['r', -30, -40, 60, 40, '#8a8f96', 6], ['r', -38, -46, 76, 8, '#6a6f76', 3]];
  P.drawer = (o) => [['r', -60, -50, 120, 50, o.c || '#7a5233'], ['r', -30, -30, 60, 6, '#d9c27a']];
  P.hydrant = () => [['r', -14, -60, 28, 60, '#c0392b', 6], ['r', -20, -64, 40, 10, '#962d22', 4]];
  P.bench = () => [['e!', 0, 4, 90, 6, '#000', 0.25], ['r', -90, -50, 180, 12, '#6b5236'], ['r', -90, -90, 180, 12, '#6b5236'], ['r', -80, -40, 8, 40, '#2a2a2a'], ['r', 72, -40, 8, 40, '#2a2a2a']];
  P.locker1 = (o) => [['r', -40, -200, 80, 200, o.c || '#5d7a8c'], ['r', -28, -184, 40, 4, '#2c3e4a'], ['r', 22, -110, 4, 22, '#c9cfd4']];
  P.icon = (o) => { const s = ART.icon(o.i, true); return [['raw', s]]; };

  ART.PROPS = P;

  /* ---------- fonai ---------- */
  function bgDraw(sc, id) {
    const W = 1000, H = 560; let s = '';
    const fy = sc.fy || 420;
    switch (sc.bg || 'room') {
      case 'room': case 'office': {
        const wall = sc.wall || '#3e4a52', floor = sc.floor || '#5a4634';
        s += `<rect width="${W}" height="${fy}" fill="${C(wall)}"/>`;
        if (sc.paper) for (let x = 0; x < W; x += 40) s += `<rect x="${x}" y="0" width="16" height="${fy}" fill="${C(shade(wall, 0.06))}"/>`;
        if (sc.wains) s += `<rect y="${fy - 140}" width="${W}" height="140" fill="${C(shade(wall, -0.18))}"/><rect y="${fy - 146}" width="${W}" height="8" fill="${C(shade(wall, 0.2))}"/>`;
        s += `<rect y="${fy}" width="${W}" height="${H - fy}" fill="${C(floor)}"/>`;
        for (let i = 1; i < 5; i++) s += `<line x1="0" y1="${fy + i * (H - fy) / 5}" x2="${W}" y2="${fy + i * (H - fy) / 5}" stroke="${C(shade(floor, -0.15))}" stroke-width="2"/>`;
        s += `<rect y="${fy - 12}" width="${W}" height="14" fill="${C(shade(wall, -0.35))}"/>`;
        s += `<rect width="${W}" height="${H}" fill="url(#${id}l)"/>`; break;
      }
      case 'stage': {
        s += `<rect width="${W}" height="${fy}" fill="${C('#1b1418')}"/><rect y="${fy}" width="${W}" height="${H - fy}" fill="${C('#6b4a2e')}"/>`;
        for (let i = 0; i < 12; i++) s += `<line x1="${i * 90}" y1="${fy}" x2="${i * 90 - 60}" y2="${H}" stroke="${C('#5a3c24')}" stroke-width="3"/>`;
        s += `<path d="M300,0 L700,0 L860,${H} L140,${H} Z" fill="#fff4cf" opacity=".08"/>`; break;
      }
      case 'outdoor': case 'street': case 'lake': {
        const night = sc.night !== false;
        s += `<rect width="${W}" height="${H}" fill="url(#${id}s)"/>`;
        if (night) { const r = rng(17); for (let i = 0; i < 40; i++) s += `<circle cx="${r() * W}" cy="${r() * 200}" r="${r() * 1.6 + 0.4}" fill="#fff" opacity=".6"/>`; }
        if (sc.bg !== 'lake') { const r = rng(23); let x = 0; while (x < W) { const bw = 60 + r() * 90, bh = 80 + r() * 140; s += `<rect x="${x}" y="${fy - bh}" width="${bw}" height="${bh}" fill="${C(night ? '#141c28' : '#7c8794')}"/>`; for (let j = 0; j < 4; j++) if (r() > 0.55) s += `<rect x="${x + 10 + r() * (bw - 26)}" y="${fy - bh + 14 + r() * (bh - 40)}" width="8" height="10" fill="#f3d48a" opacity=".8"/>`; x += bw + 4; } }
        else { s += `<path d="M0,${fy - 40} ${Array.from({ length: 26 }, (_, i) => `L${i * 40},${fy - 40 - (i % 3) * 18 - 10}`).join(' ')} L${W},${fy - 30} L${W},${fy} L0,${fy} Z" fill="${C('#13201a')}"/>`; }
        const gr = sc.ground || (sc.bg === 'street' ? '#4a4e54' : '#dfe8ee');
        s += `<rect y="${fy}" width="${W}" height="${H - fy}" fill="${C(gr)}"/>`;
        if (sc.bg === 'lake') s += `<rect y="${fy}" width="${W}" height="70" fill="${C('#b9cbd6')}"/><rect y="${fy + 70}" width="${W}" height="6" fill="${C('#eef3f7')}"/>`;
        if (sc.bg === 'street') s += `<rect y="${fy}" width="${W}" height="24" fill="${C('#8a8f96')}"/><rect y="${fy + 90}" width="${W}" height="6" fill="${C('#d9d9d9')}" opacity=".5"/>`;
        if (sc.snow) { const r = rng(31); for (let i = 0; i < 70; i++) s += `<circle cx="${r() * W}" cy="${r() * H}" r="${r() * 2.4 + 0.8}" fill="#fff" opacity=".75"/>`; }
        break;
      }
      case 'basement': {
        s += `<rect width="${W}" height="${fy}" fill="${C('#3b3a37')}"/>`;
        for (let y = 0; y < fy; y += 40) for (let x = (y / 40) % 2 ? -40 : 0; x < W; x += 80) s += `<rect x="${x + 2}" y="${y + 2}" width="76" height="36" fill="${C('#47453f')}"/>`;
        s += `<rect y="${fy}" width="${W}" height="${H - fy}" fill="${C('#2c2b28')}"/><rect width="${W}" height="${H}" fill="url(#${id}d)"/>`; break;
      }
      case 'burnt': {
        s += `<rect width="${W}" height="${fy}" fill="${C('#3a332e')}"/>`;
        const r = rng(41); for (let i = 0; i < 14; i++) s += `<ellipse cx="${r() * W}" cy="${r() * fy}" rx="${60 + r() * 120}" ry="${40 + r() * 100}" fill="#0d0b0a" opacity="${0.3 + r() * 0.4}"/>`;
        s += `<rect y="${fy}" width="${W}" height="${H - fy}" fill="${C('#24201d')}"/>`;
        for (let i = 0; i < 30; i++) s += `<rect x="${r() * W}" y="${fy + r() * (H - fy)}" width="${10 + r() * 40}" height="${3 + r() * 6}" fill="#111" opacity=".6"/>`;
        s += `<rect width="${W}" height="${H}" fill="url(#${id}d)"/>`; break;
      }
    }
    return s;
  }

  ART.scene = function (sc, o) {
    o = o || {}; sc = sc || {};
    MONO = !!(sc.mono || o.mono || sc.cctv);
    const id = uid('sc'); const W = 1000, H = 560;
    const night = sc.night !== false;
    let s = `<svg class="scene" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice"><defs>` +
      `<linearGradient id="${id}s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${C(night ? '#0b1322' : '#8fb1c9')}"/><stop offset="1" stop-color="${C(night ? '#2a3a55' : '#dbe7ee')}"/></linearGradient>` +
      `<radialGradient id="${id}l" cx="30%" cy="10%" r="90%"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></radialGradient>` +
      `<radialGradient id="${id}d" cx="50%" cy="30%" r="75%"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>` +
      `<radialGradient id="${id}v" cx="50%" cy="50%" r="70%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>` +
      `</defs>`;
    s += bgDraw(sc, id);
    for (const pr of (sc.props || [])) {
      const [type, x, y, op] = pr; const opts = op || {}; const fn = P[type]; if (!fn) continue;
      const k = opts.s || 1, fl = opts.f ? -1 : 1;
      if (type === 'icon') { s += `<g transform="translate(${x - 32 * k},${y - 64 * k}) scale(${k})">${ART.icon(opts.i, true)}</g>`; continue; }
      const L = fn(opts);
      const tr = `translate(${x},${y}) scale(${fl * k},${k})${opts.r ? ` rotate(${opts.r})` : ''}`;
      s += `<g transform="${tr}"${opts.op ? ` opacity="${opts.op}"` : ''}>`;
      if (!opts.ns) s += `<g transform="translate(${10 * fl},6)" opacity=".28">${draw(L, true)}</g>`;
      s += draw(L, false) + `</g>`;
    }
    if (sc.dark) s += `<rect width="${W}" height="${H}" fill="#05070a" opacity="${sc.dark}"/>`;
    if (o.photo || sc.photo) s += `<rect width="${W}" height="${H}" fill="url(#${id}v)"/>`;
    if (sc.marks) for (const m of sc.marks) { const L = P.marker({ n: m[2] }); s += `<g transform="translate(${m[0]},${m[1]})">${draw(L, false)}</g>`; }
    if (sc.cctv) {
      s += `<rect width="${W}" height="${H}" fill="#9fb59a" opacity=".12"/>`;
      for (let y = 0; y < H; y += 6) s += `<rect y="${y}" width="${W}" height="2" fill="#000" opacity=".12"/>`;
      s += `<rect x="16" y="14" width="${Math.max(300, (sc.cctv.cam || '').length * 13 + 30)}" height="34" fill="#000" opacity=".55"/><text x="28" y="38" font-family="'Courier Prime',monospace" font-size="20" fill="#e8f0e0" font-weight="700">${esc(sc.cctv.cam || 'KAM-1')}</text>`;
      s += `<rect x="${W - 336}" y="${H - 50}" width="320" height="34" fill="#000" opacity=".55"/><text x="${W - 26}" y="${H - 26}" text-anchor="end" font-family="'Courier Prime',monospace" font-size="21" fill="#e8f0e0" font-weight="700">${esc(sc.cctv.ts || '')}</text>`;
      s += `<circle cx="${W - 40}" cy="34" r="9" fill="#e74c3c"/><text x="${W - 56}" y="41" text-anchor="end" font-family="'Courier Prime',monospace" font-size="20" fill="#e8f0e0">REC</text>`;
    }
    s += '</svg>';
    MONO = false;
    return s;
  };

  /* =========================================================
     IKONOS (64x64)
     ========================================================= */
  const I = {
    note: '<rect x="14" y="10" width="36" height="44" rx="2" fill="#f4eed8"/><rect x="38" y="10" width="12" height="12" fill="#ddd3b4"/><path d="M20 24h20M20 31h24M20 38h18M20 45h12" stroke="#5a6a8a" stroke-width="2.5"/>',
    key: '<circle cx="22" cy="24" r="11" fill="none" stroke="#c9a64a" stroke-width="6"/><path d="M30 31l20 20M42 43l6-6M47 48l5-5" stroke="#c9a64a" stroke-width="6" stroke-linecap="round"/>',
    photo: '<rect x="10" y="12" width="44" height="40" rx="2" fill="#f7f4ec"/><rect x="15" y="17" width="34" height="24" fill="#5a7a8a"/><path d="M15 41l10-12 8 8 6-6 10 10z" fill="#3f5a3f"/>',
    receipt: '<path d="M16 8h32v48l-4-3-4 3-4-3-4 3-4-3-4 3-4-3-4 3z" fill="#f7f4ec"/><path d="M22 18h20M22 25h16M22 32h20M22 42h12" stroke="#777" stroke-width="2.5"/>',
    phone: '<path d="M8 22c0-10 12-13 24-13s24 3 24 13l-2 6h-9l-2-8H21l-2 8h-9z" fill="#2b2622"/><path d="M20 26h24l9 22v8H11v-8z" fill="#3a332d"/><circle cx="32" cy="40" r="11" fill="#d9ccae"/><circle cx="32" cy="40" r="4.5" fill="#3a332d"/><g fill="#5a4d40"><circle cx="32" cy="32.5" r="1.7"/><circle cx="38" cy="35.5" r="1.7"/><circle cx="39.5" cy="41.5" r="1.7"/><circle cx="25.5" cy="35.5" r="1.7"/><circle cx="24.5" cy="41.5" r="1.7"/><circle cx="28" cy="46.5" r="1.7"/></g>',
    fob: '<rect x="14" y="20" width="36" height="26" rx="10" fill="#2a6fb0"/><circle cx="20" cy="33" r="3.5" fill="#fff"/><path d="M28 30h14M28 36h10" stroke="#cfe3f5" stroke-width="2.5"/><path d="M14 33 C4 33 6 18 18 20" fill="none" stroke="#888" stroke-width="3"/>',
    book: '<rect x="14" y="8" width="34" height="48" rx="2" fill="#7a2f35"/><rect x="18" y="8" width="4" height="48" fill="#5a1f25"/><rect x="26" y="18" width="16" height="6" fill="#e3c77a"/>',
    doc: '<path d="M16 6h24l10 10v42H16z" fill="#f7f4ec"/><path d="M40 6v10h10" fill="#ddd3b4"/><path d="M22 24h22M22 31h22M22 38h22M22 45h14" stroke="#777" stroke-width="2.5"/>',
    usb: '<rect x="22" y="22" width="20" height="34" rx="3" fill="#333"/><rect x="25" y="8" width="14" height="16" fill="#bbb"/><rect x="28" y="12" width="3" height="4" fill="#555"/><rect x="33" y="12" width="3" height="4" fill="#555"/>',
    glove: '<path d="M18 56V28c0-4 6-4 6 0v-14c0-4 6-4 6 0v12-14c0-4 6-4 6 0v14-10c0-4 6-4 6 0v22c4-6 10-4 8 2l-8 16v6z" fill="#3a3a3a"/>',
    bottle: '<rect x="26" y="6" width="12" height="12" fill="#3a2a10"/><path d="M24 18h16l4 8v30H20V26z" fill="#6a4318"/><rect x="22" y="32" width="20" height="14" fill="#efe6d0"/>',
    pills: '<rect x="10" y="18" width="44" height="28" rx="4" fill="#c9ced4"/><circle cx="21" cy="27" r="5" fill="#eef2f5"/><circle cx="32" cy="27" r="5" fill="#eef2f5"/><circle cx="43" cy="27" r="5" fill="#8a9097"/><circle cx="21" cy="38" r="5" fill="#8a9097"/><circle cx="32" cy="38" r="5" fill="#8a9097"/><circle cx="43" cy="38" r="5" fill="#8a9097"/>',
    glass: '<path d="M18 16h28l-3 38H21z" fill="#d6e6ee" opacity=".8"/><path d="M20 36h24l-1 18H21z" fill="#b9772a"/>',
    canister: '<path d="M14 58V22l10-12h20l6 8v40z" fill="#2f7a3a"/><rect x="38" y="4" width="10" height="8" fill="#222"/><path d="M20 30l24 22M44 30L20 52" stroke="#1f5a2a" stroke-width="4"/>',
    violin: '<path d="M28 18c-8 2-10 10-4 14-8 4-8 16 0 20 4 2 12 2 16 0 8-4 8-16 0-20 6-4 4-12-4-14z" fill="#a0521e"/><rect x="30" y="2" width="4" height="18" fill="#2a1a12"/><path d="M26 34q-2 4 0 8M38 34q2 4 0 8" stroke="#2a1a12" stroke-width="2" fill="none"/>',
    hair: '<path d="M8 50 C20 30 36 40 56 12" stroke="#e8dcc0" stroke-width="2" fill="none"/><path d="M10 54 C24 36 40 44 56 18" stroke="#d8ccb0" stroke-width="2" fill="none"/><path d="M12 56 C26 40 44 48 58 24" stroke="#efe4c8" stroke-width="2" fill="none"/>',
    boot: '<path d="M16 8h18v30l18 6c4 2 4 6 4 10v4H16z" fill="#2a2a2a"/><path d="M16 54h40" stroke="#666" stroke-width="4"/>',
    scarf: '<path d="M14 12c10-7 26-7 36 0 5 5 3 12-3 15-9 4-21 4-30 0-6-3-8-10-3-15z" fill="#b5352b"/><path d="M20 15c7-4 17-4 24 0 2 2 1 5-2 6-6 2-14 2-20 0-3-1-4-4-2-6z" fill="#5a1510"/><path d="M26 25l-6 32h11l4-31z" fill="#a02d24"/><path d="M36 26l3 27h11l-6-30z" fill="#8c251e"/><path d="M21 57v4M25 57v4M29 57v4M41 53v4M45 53v4M49 53v4" stroke="#b5352b" stroke-width="2"/>',
    cap: '<path d="M10 40c0-18 12-26 24-26s22 8 22 26z" fill="#f2f2f2"/><path d="M30 38h32c0 6-8 6-32 6z" fill="#cfcfcf"/>',
    gps: '<path d="M32 6c-11 0-18 8-18 18 0 14 18 34 18 34s18-20 18-34c0-10-7-18-18-18z" fill="#c0392b"/><circle cx="32" cy="24" r="7" fill="#fff"/>',
    laptop: '<rect x="9" y="6" width="46" height="36" rx="3" fill="#cfc4a6"/><rect x="14" y="11" width="36" height="25" rx="2" fill="#10261a"/><path d="M18 17h16M18 22h22M18 27h12" stroke="#63d48a" stroke-width="2.5"/><rect x="24" y="42" width="16" height="4" fill="#a99e82"/><path d="M8 48h48l4 9H4z" fill="#bdb294"/><path d="M12 51h40M10 54h44" stroke="#8b8069" stroke-width="1.8"/>',
    ring: '<circle cx="32" cy="38" r="14" fill="none" stroke="#d4af37" stroke-width="6"/><path d="M26 22l6-10 6 10z" fill="#bfe6f5"/>',
    cigarette: '<rect x="8" y="30" width="40" height="8" fill="#f2f2f2"/><rect x="8" y="30" width="12" height="8" fill="#d98c3a"/><path d="M50 26c6-6 0-10 6-16" stroke="#aaa" stroke-width="3" fill="none"/>',
    envelope: '<rect x="8" y="16" width="48" height="34" fill="#e8dcc0"/><path d="M8 16l24 20 24-20" fill="none" stroke="#a08a60" stroke-width="3"/>',
    ledger: '<rect x="12" y="8" width="40" height="48" rx="3" fill="#2c3e50"/><rect x="16" y="8" width="4" height="48" fill="#1a252f"/><path d="M26 20h20M26 28h20M26 36h14" stroke="#c9b28a" stroke-width="2.5"/>',
    card: '<rect x="6" y="18" width="52" height="30" rx="3" fill="#f7f4ec"/><rect x="12" y="24" width="16" height="16" fill="#1d2a36"/><path d="M34 26h18M34 33h14M34 40h10" stroke="#777" stroke-width="2.5"/>',
    camera: '<rect x="8" y="18" width="48" height="32" rx="4" fill="#333"/><circle cx="32" cy="34" r="11" fill="#666"/><circle cx="32" cy="34" r="6" fill="#1d2a36"/><rect x="18" y="12" width="12" height="8" fill="#333"/>',
    fabric: '<path d="M10 14l40-4 6 40-44 6z" fill="#1d1d1f"/><path d="M14 20l34-4M16 30l34-4M18 40l34-4" stroke="#333" stroke-width="2"/>',
    wallet: '<rect x="8" y="16" width="48" height="34" rx="4" fill="#6b4a32"/><rect x="38" y="26" width="18" height="14" rx="3" fill="#5a3c28"/><circle cx="44" cy="33" r="2.5" fill="#c9b26a"/>',
    ticket: '<path d="M6 20h52v8a4 4 0 000 8v8H6v-8a4 4 0 000-8z" fill="#e3c77a"/><path d="M20 20v24" stroke="#a08a40" stroke-dasharray="3 3" stroke-width="2"/>',
    will: '<path d="M14 8h36v48H14z" fill="#f4eed8"/><path d="M20 18c6-2 12 2 18 0s8-2 8 0M20 26c8 2 14-2 22 0M20 34c6-2 14 2 20 0" stroke="#3a4a7a" stroke-width="2" fill="none"/><path d="M28 46c4-6 8 4 14-4" stroke="#3a4a7a" stroke-width="2.5" fill="none"/>',
    map: '<path d="M6 14l16-6 20 6 16-6v42l-16 6-20-6-16 6z" fill="#e8dcc0"/><path d="M22 8v42M42 14v42" stroke="#b8a888" stroke-width="2"/><path d="M12 36c8-8 16 4 24-6s10 4 16-4" stroke="#c0392b" stroke-width="2.5" fill="none"/>',
    badge: '<path d="M32 6l20 8v16c0 14-10 22-20 28-10-6-20-14-20-28V14z" fill="#c9a83a"/><circle cx="32" cy="30" r="9" fill="#1d2a36"/>',
    sim: '<path d="M16 6h22l10 10v42H16z" fill="#d4af37"/><rect x="22" y="26" width="20" height="22" rx="3" fill="#b38f20"/><path d="M22 37h20M32 26v22" stroke="#d4af37" stroke-width="2"/>',
    bag: '<rect x="12" y="20" width="40" height="36" rx="5" fill="#1d1d1f"/><path d="M22 20c0-10 20-10 20 0" stroke="#444" stroke-width="4" fill="none"/>',
    lighter: '<rect x="20" y="20" width="24" height="36" rx="3" fill="#c0392b"/><rect x="22" y="12" width="20" height="10" fill="#bbb"/><path d="M34 12c-4-6 2-8 0-12 6 4 6 8 2 12z" fill="#f39c12"/>',
    coin: '<circle cx="32" cy="32" r="22" fill="#d4af37"/><circle cx="32" cy="32" r="16" fill="none" stroke="#a8862a" stroke-width="3"/><text x="32" y="39" text-anchor="middle" font-size="18" font-weight="700" fill="#7a5f15">Lt</text>',
    lock: '<rect x="14" y="28" width="36" height="28" rx="4" fill="#c9a64a"/><path d="M22 28v-8a10 10 0 0120 0v8" stroke="#888" stroke-width="5" fill="none"/>',
    shoeprint: '<ellipse cx="32" cy="24" rx="12" ry="16" fill="#6a5a4a"/><ellipse cx="32" cy="50" rx="9" ry="9" fill="#6a5a4a"/><path d="M24 20h16M24 26h16M24 32h16" stroke="#4a3a2a" stroke-width="2"/>',
    tape: '<rect x="8" y="16" width="48" height="32" rx="3" fill="#333"/><circle cx="22" cy="32" r="7" fill="#ddd"/><circle cx="42" cy="32" r="7" fill="#ddd"/><rect x="18" y="40" width="28" height="6" fill="#555"/>',
    folder: '<path d="M6 16h18l6 6h28v32H6z" fill="#c9a64a"/><path d="M6 24h52v30H6z" fill="#e3c77a"/>',
    flower: '<path d="M22 58l-4-20h28l-4 20z" fill="#a0522d"/><path d="M32 38c-6-10-14-14-12-24 8 0 12 10 12 24zM32 38c6-12 14-16 14-26-8 0-14 10-14 26z" fill="#3f7a4a"/>',
    tv: '<path d="M22 4l9 10M44 3L33 14" stroke="#9a9a9a" stroke-width="2.5"/><rect x="6" y="14" width="52" height="40" rx="4" fill="#6a4326"/><rect x="11" y="19" width="33" height="29" rx="5" fill="#9fc3cf"/><path d="M15 24h12M15 29h20" stroke="#d9eef2" stroke-width="2.5"/><circle cx="51" cy="24" r="3" fill="#d9ccae"/><circle cx="51" cy="33" r="3" fill="#d9ccae"/><path d="M48 41h6M48 45h6" stroke="#3a2414" stroke-width="2"/><path d="M14 54v5M50 54v5" stroke="#3a2414" stroke-width="4"/>',
    rosin: '<rect x="10" y="20" width="44" height="30" rx="6" fill="#6b4a32"/><ellipse cx="32" cy="34" rx="16" ry="10" fill="#d9952a"/><ellipse cx="28" cy="31" rx="6" ry="3" fill="#f5c76b"/><circle cx="52" cy="54" r="3" fill="#f2efe6"/><circle cx="44" cy="58" r="2" fill="#f2efe6"/><circle cx="56" cy="46" r="2" fill="#f2efe6"/>',
    snow: '<path d="M32 6v52M9 19l46 26M9 45l46-26" stroke="#bfe0f5" stroke-width="5" stroke-linecap="round"/><path d="M26 10l6 6 6-6M26 54l6-6 6 6" stroke="#bfe0f5" stroke-width="4" fill="none"/>',
    burn: '<path d="M32 6c4 12 16 16 16 30a16 16 0 01-32 0c0-8 6-12 8-18 2 6 4 8 6 8-2-8 0-14 2-20z" fill="#e67e22"/><path d="M32 30c2 6 8 8 8 14a8 8 0 01-16 0c0-4 4-6 4-10 2 2 3 3 4 3z" fill="#f9d36a"/>',
    magnifier: '<circle cx="27" cy="27" r="15" fill="#2f5d86" stroke="#c9c2b4" stroke-width="5"/><path d="M38 38l15 15" stroke="#c9c2b4" stroke-width="7" stroke-linecap="round"/>',
    pin: '<path d="M6 46 Q32 34 58 48" fill="none" stroke="#d1493b" stroke-width="3"/><circle cx="22" cy="20" r="10" fill="#d1493b" stroke="#1b1b1b" stroke-width="3"/><path d="M22 30 L22 52" stroke="#1b1b1b" stroke-width="4"/><circle cx="46" cy="26" r="8" fill="#e3c349" stroke="#1b1b1b" stroke-width="3"/><path d="M46 34 L46 54" stroke="#1b1b1b" stroke-width="4"/>',
    torch: '<rect x="6" y="27" width="30" height="12" rx="3" fill="#3a3f44"/><rect x="9" y="30" width="8" height="6" rx="1" fill="#6b7177"/><path d="M36 23h8l6-6v32l-6-6h-8z" fill="#575d63"/><path d="M50 17l12-7v46l-12-7z" fill="#f7d774" opacity=".55"/><rect x="48" y="18" width="3" height="30" fill="#fff4c2"/>',
    uv: '<rect x="8" y="26" width="30" height="12" rx="3" fill="#333"/><path d="M38 22h8l8-8v36l-8-8h-8z" fill="#555"/><path d="M54 18l8-6M56 32h8M54 46l8 6" stroke="#b48cff" stroke-width="4" stroke-linecap="round"/><rect x="14" y="29" width="6" height="6" fill="#b48cff"/>',
    pencil: '<path d="M12 52l6-16 28-28 10 10-28 28z" fill="#e8b84a"/><path d="M12 52l6-16 10 10z" fill="#f2dcb0"/><path d="M12 52l3-8 5 5z" fill="#333"/><path d="M46 8l10 10 4-4-10-10z" fill="#d98a8a"/>',
    torn: '<path d="M10 14h20l-3 8 4 6-3 8 3 6-2 8H10z" fill="#f4eed8"/><path d="M34 10h20v44H36l3-8-4-6 3-8-3-6 3-8z" fill="#e9e1c8"/><path d="M14 22h10M14 30h12M40 20h10M40 28h8M14 40h10" stroke="#5a6a8a" stroke-width="2.5"/>',
    stencil: '<rect x="8" y="10" width="48" height="44" rx="2" fill="#c9b894"/><g fill="#2a2a2a"><rect x="14" y="16" width="7" height="7"/><rect x="35" y="16" width="7" height="7"/><rect x="24" y="28" width="7" height="7"/><rect x="44" y="34" width="7" height="7"/><rect x="16" y="42" width="7" height="7"/></g>',
    scarfb: '<path d="M14 12c10-7 26-7 36 0 5 5 3 12-3 15-9 4-21 4-30 0-6-3-8-10-3-15z" fill="#2c2c33"/><path d="M20 15c7-4 17-4 24 0 2 2 1 5-2 6-6 2-14 2-20 0-3-1-4-4-2-6z" fill="#0c0c10"/><path d="M26 25l-6 32h11l4-31z" fill="#24242a"/><path d="M36 26l3 27h11l-6-30z" fill="#1b1b20"/><path d="M21 57v4M25 57v4M29 57v4M41 53v4M45 53v4M49 53v4" stroke="#4a4a55" stroke-width="2"/><path d="M17 18c9 6 21 6 30 0" stroke="#565663" stroke-width="2" fill="none"/>',
    atsakiklis: '<rect x="6" y="18" width="52" height="34" rx="4" fill="#2d2a28"/><rect x="11" y="23" width="28" height="18" rx="2" fill="#151311"/><rect x="14" y="26" width="22" height="12" rx="1.5" fill="#d9ccae"/><circle cx="20" cy="32" r="3" fill="#2d2a28"/><circle cx="30" cy="32" r="3" fill="#2d2a28"/><circle cx="49" cy="27" r="3" fill="#e74c3c"/><path d="M44 35h10M44 40h10" stroke="#8b8069" stroke-width="3"/><path d="M12 47h40" stroke="#5a5450" stroke-width="2.5"/>',
    kasete: '<rect x="8" y="15" width="48" height="34" rx="3" fill="#3a3633"/><rect x="13" y="20" width="38" height="17" fill="#e6dcc0"/><circle cx="23" cy="30" r="5" fill="#3a3633"/><circle cx="41" cy="30" r="5" fill="#3a3633"/><circle cx="23" cy="30" r="2" fill="#e6dcc0"/><circle cx="41" cy="30" r="2" fill="#e6dcc0"/><path d="M17 23h30" stroke="#b5352b" stroke-width="2"/><path d="M20 49l3-7h18l3 7z" fill="#24211f"/>',
    vhs: '<rect x="5" y="15" width="54" height="35" rx="2" fill="#1f1e22"/><rect x="11" y="20" width="42" height="13" fill="#efe6d0"/><path d="M15 24h26M15 29h18" stroke="#5a6a8a" stroke-width="2"/><rect x="19" y="37" width="26" height="9" rx="2" fill="#0d0d10"/><circle cx="25" cy="41.5" r="3.5" fill="#d8d8d8"/><circle cx="39" cy="41.5" r="3.5" fill="#d8d8d8"/>',
    kvepalai: '<path d="M8 26l24-7 24 7v26l-24 7-24-7z" fill="#241f2b"/><path d="M8 26l24 7 24-7" stroke="#6d5b86" stroke-width="2" fill="none"/><path d="M32 33v26" stroke="#6d5b86" stroke-width="2"/><rect x="27" y="4" width="10" height="7" fill="#c9a64a"/><rect x="22" y="11" width="20" height="17" rx="3" fill="#d79a8a"/><rect x="26" y="16" width="12" height="7" fill="#f4e6d8"/>',
    diplomatas: '<path d="M24 18v-6h16v6" stroke="#3a2414" stroke-width="4" fill="none"/><rect x="6" y="18" width="52" height="36" rx="3" fill="#5a3a22"/><path d="M6 34h52" stroke="#3a2414" stroke-width="3"/><rect x="14" y="30" width="8" height="8" fill="#c9a64a"/><rect x="42" y="30" width="8" height="8" fill="#c9a64a"/>',
    kuprine: '<path d="M22 14c0-10 20-10 20 0" stroke="#2a2f35" stroke-width="4" fill="none"/><rect x="13" y="12" width="38" height="46" rx="9" fill="#23282e"/><path d="M16 26h32" stroke="#4a525b" stroke-width="3"/><rect x="19" y="34" width="26" height="18" rx="3" fill="#30363d"/><path d="M19 40h26" stroke="#59626c" stroke-width="2.5"/><path d="M32 40v4" stroke="#c9ced4" stroke-width="3"/>',
    lekste: '<ellipse cx="32" cy="38" rx="28" ry="14" fill="#c9ced4"/><ellipse cx="32" cy="36" rx="27" ry="13" fill="#f4f1ea"/><ellipse cx="32" cy="36" rx="18" ry="8" fill="#dcd6c8"/><g fill="#6b3a22"><circle cx="26" cy="35" r="2.5"/><circle cx="35" cy="38" r="2"/><circle cx="38" cy="33" r="1.8"/><circle cx="30" cy="39" r="1.6"/></g>',
    tortas: '<path d="M8 36l40-18 8 18v18H8z" fill="#6b3a22"/><path d="M8 36l40-18 8 18z" fill="#f4e6d8"/><path d="M8 44h48" stroke="#f4e6d8" stroke-width="3"/><circle cx="42" cy="21" r="5" fill="#c0392b"/><path d="M6 56h52" stroke="#c9ced4" stroke-width="4"/>',
    puodelis: '<path d="M44 26h6c8 0 8 16 0 16h-6" stroke="#dfe5ea" stroke-width="5" fill="none"/><path d="M12 18h34v32c0 5-4 8-8 8H20c-4 0-8-3-8-8z" fill="#eef2f5"/><path d="M29 27l9 4v7c0 6-5 9-9 11-4-2-9-5-9-11v-7z" fill="#2f5d86"/>',
    dvr: '<rect x="6" y="18" width="52" height="30" rx="3" fill="#2b2f33"/><rect x="12" y="24" width="26" height="18" fill="#3c6e5a"/><circle cx="48" cy="28" r="3" fill="#e74c3c"/><path d="M44 38h8" stroke="#888" stroke-width="3"/><path d="M18 50l-4 6M46 50l4 6" stroke="#2b2f33" stroke-width="4"/>',
  };
  ART.ICONS = Object.keys(I);
  ART.PIX = new Set('atsakiklis badge bag book boot bottle burn camera canister cap card cigarette coin degaline diplomatas doc dvr envelope fabric flower folder foto13 fotografo glass glove gps hair karina kasete key knygele kopijos kraujas kuprine kvepalai lapelis laptop ledger lekste lighter lock magnifier map note pazymejimas pencil phone photo pills pin polaroidas polisas puodelis racija rastelis receipt ring rosin saga sakute saskaita scarf scarfb sedyne segtukas seimosfoto shoeprint snow stencil sutartis taksi ticket torch torn tortas tv uv uzrasai vezes vhs violin wallet will'.split(' '));
  ART.icon = function (name, inner) {
    // ekrane – pikselinės ikonos (img/i, tools/ikonos.py); spaudoje ir scenose lieka vektorinės
    if (!inner && !G.PRINT && ART.PIX.has(name)) return `<svg class="icon pix" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><image href="${ART.base}img/i/${name}.webp" x="0" y="0" width="64" height="64"/></svg>`;
    const b = I[name] || I.doc;
    const g = `<g transform="translate(3,3)" opacity=".3"><g fill="#000" stroke="#000">${b.replace(/fill="[^"]*"/g, 'fill="#000"').replace(/stroke="[^"]*"/g, 'stroke="#000"')}</g></g>${b}`;
    if (inner) return g;
    return `<svg class="icon" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">${g}</svg>`;
  };

  /* =========================================================
     ŽEMĖLAPIAI
     ========================================================= */
  // 1994 m. Kauno atlasas: didelis žemėlapis (W×H taškų, U taškų = 1 senasis 1600×900 vienetas), supjaustytas į lapus A1…I10.
  // Sugeneruotas pagal tikrus OpenStreetMap gatvių, upių ir pastatų kontūrus, be vėliau pastatytų objektų.
  ART.ATLAS = {"sheets": {"A1": [0, 0], "A2": [0, 1107], "A3": [0, 2214], "A4": [0, 3321], "A5": [0, 4428], "A6": [0, 5535], "A7": [0, 6642], "B1": [1967, 0], "B2": [1967, 1107], "B3": [1967, 2214], "B4": [1967, 3321], "B5": [1967, 4428], "B6": [1967, 5535], "B7": [1967, 6642], "C1": [3934, 0], "C2": [3934, 1107], "C3": [3934, 2214], "C4": [3934, 3321], "C5": [3934, 4428], "C6": [3934, 5535], "C7": [3934, 6642], "C8": [3934, 7749], "C9": [3934, 8856], "C10": [3934, 9963], "D1": [5900, 0], "D2": [5900, 1107], "D3": [5900, 2214], "D4": [5900, 3321], "D5": [5900, 4428], "D6": [5900, 5535], "D7": [5900, 6642], "D8": [5900, 7749], "D9": [5900, 8856], "D10": [5900, 9963], "E1": [7867, 0], "E2": [7867, 1107], "E3": [7867, 2214], "E4": [7867, 3321], "E5": [7867, 4428], "E6": [7867, 5535], "E7": [7867, 6642], "E8": [7867, 7749], "E9": [7867, 8856], "E10": [7867, 9963], "F1": [9834, 0], "F2": [9834, 1107], "F3": [9834, 2214], "F4": [9834, 3321], "F5": [9834, 4428], "F6": [9834, 5535], "F7": [9834, 6642], "F8": [9834, 7749], "F9": [9834, 8856], "F10": [9834, 9963], "G1": [11800, 0], "G2": [11800, 1107], "G3": [11800, 2214], "G4": [11800, 3321], "G5": [11800, 4428], "G6": [11800, 5535], "G7": [11800, 6642], "G8": [11800, 7749], "G9": [11800, 8856], "G10": [11800, 9963], "H4": [13767, 3321], "H5": [13767, 4428], "H6": [13767, 5535], "H7": [13767, 6642], "H8": [13767, 7749], "H9": [13767, 8856], "H10": [13767, 9963], "I4": [15734, 3321], "I5": [15734, 4428], "I6": [15734, 5535], "I7": [15734, 6642], "I8": [15734, 7749], "I9": [15734, 8856], "I10": [15734, 9963]}, "SW": 2400, "SH": 1350, "W": 18134, "H": 11313, "BOFF": [666.67, 514.11], "U": 8, "lab": [["d", "Šilainiai", 3440, 992], ["d", "Eiguliai", 9440, 864], ["d", "Vilijampolė", 3984, 3048], ["d", "Žaliakalnis", 6968, 2984], ["d", "Senamiestis", 5120, 5056], ["x", "Naujamiestis", 6048, 4152], ["d", "Dainava", 10664, 2000], ["d", "Gričiupis", 10096, 3664], ["d", "Aleksotas", 3200, 5776], ["d", "Šančiai", 7640, 5936], ["l", "Ąžuolynas", 8426, 3846], ["w", "Nemunas", 1488, 5400], ["w", "Neris", 6340, 2182], ["w", "Nemunas", 5154, 5042], ["d", "Žemieji Šančiai", 7574, 7464], ["d", "Panemunė", 9814, 8880], ["d", "Petrašiūnai", 15334, 5008], ["l", "Petrašiūnų kapinės", 11520, 5502], ["l", "Panemunės šilas", 11378, 7898], ["w", "Nemunas", 7342, 6370], ["w", "Nemunas", 10180, 7656], ["w", "Kauno marios", 15904, 8644]]};
  // apžvalgos vieta 1600×900 erdvėje (tarp meniu juostos ir apatinių mygtukų)
  ART.ovBox = () => { const A = ART.ATLAS, h = 640, s = h / A.H; return { x: (1600 - A.W * s) / 2, y: 105, s, w: A.W * s, h }; };
  // sec: 'O' – visas miestas (apžvalga), 'A1'… – atlaso lapas; busy – žymių dėžutės ekrano taškais (1920×1080)
  ART.cityMap = function (sec, busy) {
    const A = ART.ATLAS; sec = A.sheets[sec] ? sec : 'O';
    const occ = (busy || []).map(([x, y, w, h]) => [x / 1.2, y / 1.2, w / 1.2, h / 1.2]).concat(sec === 'O' ? [[0, 0, 1600, 100], [1030, 748, 570, 152], [0, 762, 700, 138]] : [[0, 0, 1600, 100], [0, 770, 420, 130], [1150, 600, 450, 300], [0, 400, 100, 100], [1500, 400, 100, 100], [740, 96, 120, 50], [740, 700, 120, 50]]);
    const free = (r) => r[0] > 10 && r[0] + r[2] < 1590 && r[1] > 10 && r[1] + r[3] < 890 && !occ.some((b) => r[0] < b[0] + b[2] && r[0] + r[2] > b[0] && r[1] < b[1] + b[3] && r[1] + r[3] > b[1]);
    const T = (t, x, y, o) => { o = o || {}; return `<text x="${x}" y="${y}" text-anchor="middle" font-family="${o.f || "'Playfair Display',serif"}" font-size="${o.s || 22}" font-weight="${o.w || 700}" ${o.i ? 'font-style="italic"' : ''} letter-spacing="${o.ls || 0}" fill="${o.c || '#e8dcc0'}" opacity="${o.o || 1}" stroke="#0b0f13" stroke-width="${o.sw || 5}" stroke-linejoin="round" paint-order="stroke">${t}</text>`; };
    let s = `<svg class="map" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice"><defs><radialGradient id="mapvig" cx="50%" cy="50%" r="75%"><stop offset="62%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity=".45"/></radialGradient></defs>`;
    let tf;
    if (sec === 'O') { const O = ART.ovBox(); tf = (x, y) => [O.x + x * O.s, O.y + y * O.s];
      s += `<rect width="1600" height="900" fill="#0b0f13"/><image href="${ART.base}img/s/map_O.jpg" x="${O.x}" y="${O.y}" width="${O.w}" height="${O.h}" preserveAspectRatio="none"/><rect x="${O.x}" y="${O.y}" width="${O.w}" height="${O.h}" fill="none" stroke="#5a6a76" stroke-width="3"/>`;
    } else { const o = A.sheets[sec]; tf = (x, y) => [(x - o[0]) / A.SW * 1600, (y - o[1]) / A.SH * 900];
      s += `<image href="${ART.base}img/s/atlas_${sec}.jpg" x="0" y="0" width="1600" height="900" preserveAspectRatio="none"/>`; }
    s += `<rect width="1600" height="900" fill="url(#mapvig)"/>`;
    for (const [k, n, mx, my] of A.lab) {
      if (sec === 'O' && (k === 'b' || k === 'l')) continue;
      let [x, y] = tf(mx, my); if (x < 20 || x > 1580 || y < 20 || y > 880) continue;
      if (k === 'b') y += 22;
      const big = sec === 'O' ? 0.62 : 1;
      const bw = (k === 'd' || k === 'x' ? n.length * 17 + 8 : k === 'w' ? n.length * 14 : n.length * 9.4 + 6) * big;
      let r = k === 'd' || k === 'x' || k === 'w' ? [x - bw / 2, y - 24, bw, 30] : k === 'b' ? [x - bw / 2, y - 14, bw, 20] : [x - bw / 2, y - 8, bw, 40];
      if (k === 'b' && !free(r)) { const alt = [[x, y - 56], [x + bw / 2 + 24, y - 18], [x - bw / 2 - 24, y - 18]].map(([ax, ay]) => [ax - bw / 2, ay - 14, bw, 20]).find(free); if (alt) { r = alt; x = alt[0] + bw / 2; y = alt[1] + 14; } }
      if (!free(r)) continue;
      occ.push(r);
      if (k === 'd' || k === 'x') s += T(n.toUpperCase(), x, y, { o: 0.9, s: 21 * big, ls: 4, c: '#dfe4e8' });
      else if (k === 'w') s += T(n, x, y, { i: 1, s: (n.length > 8 ? 30 : 26) * big, w: 400, c: '#a9cbe0' });
      else if (k === 'b') s += T(n, x, y, { f: "'Courier Prime',monospace", s: 16, w: 700, c: '#ffe6b0', sw: 4 });
      else s += T(n, x, y, { f: "'Courier Prime',monospace", s: 16, w: 700, c: '#e6f0dc', sw: 4, i: 1 });
    }
    s += `<g transform="translate(1558,692)"><circle r="34" fill="#0d1216" fill-opacity=".8" stroke="#5a6a76" stroke-width="3"/><path d="M0,-28 L8,0 L0,28 L-8,0 Z" fill="#c0392b"/><text y="-38" text-anchor="middle" font-size="17" font-weight="700" fill="#cfd6dc" font-family="'Courier Prime',monospace">Š</text></g>`;
    s += sec === 'O' ? T('KAUNAS · 1994', 40, 870, { s: 28, w: 900, ls: 4, c: '#e8dcc0' }).replace('text-anchor="middle"', 'text-anchor="start"') : T('KAUNAS · LAPAS ' + sec, 1570, 872, { s: 28, w: 900, ls: 4, c: '#e8dcc0' }).replace('text-anchor="middle"', 'text-anchor="end"');
    s += `<text x="1590" y="895" text-anchor="end" font-size="11" fill="#9aa" font-family="'Courier Prime',monospace">Žemėlapio pagrindas © OpenStreetMap bendruomenė</text></svg>`;
    return s;
  };

  ART.planMap = function (plan) {
    let s = `<svg class="map" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet">`;
    s += `<rect width="1600" height="900" fill="#0e2133"/>`;
    for (let x = 0; x < 1600; x += 40) s += `<line x1="${x}" y1="0" x2="${x}" y2="900" stroke="#173450" stroke-width="1"/>`;
    for (let y = 0; y < 900; y += 40) s += `<line x1="0" y1="${y}" x2="1600" y2="${y}" stroke="#173450" stroke-width="1"/>`;
    for (const r of plan.rooms) {
      s += `<rect x="${r.x + 10}" y="${r.y + 10}" width="${r.w}" height="${r.h}" fill="#000" opacity=".12"/>`;
      s += `<rect x="${r.x}" y="${r.y}" width="${r.w}" height="${r.h}" fill="${r.c ? '#0f2538' : '#14304a'}" stroke="#8fc0e0" stroke-width="6"/>`;
      s += `<text x="${r.x + r.w / 2}" y="${r.y + (r.ly || 34)}" font-family="'IBM Plex Sans',sans-serif" font-size="${r.fs || 22}" font-weight="700" fill="#d6ecfa" text-anchor="middle">${esc(r.label)}</text>`;
    }
    for (const d of (plan.doors || [])) s += `<rect x="${d[0] - (d[2] ? 4 : 30)}" y="${d[1] - (d[2] ? 30 : 4)}" width="${d[2] ? 8 : 60}" height="${d[2] ? 60 : 8}" fill="#0e2133"/>`;
    for (const c of (plan.cams || [])) s += `<g transform="translate(${c[0]},${c[1]}) rotate(${c[2] || 0})"><path d="M0,0 L70,-34 L70,34 Z" fill="#c0392b" opacity=".18"/><rect x="-12" y="-9" width="24" height="18" rx="3" fill="#c0392b"/></g><text x="${c[0]}" y="${c[1] + 34}" font-size="16" font-weight="700" fill="#c0392b" text-anchor="middle" font-family="'IBM Plex Sans',sans-serif">${esc(c[3] || '')}</text>`;
    for (const t of (plan.labels || [])) s += `<text x="${t[0]}" y="${t[1]}" font-family="'IBM Plex Sans',sans-serif" font-size="${t[3] || 18}" fill="#7fa8c8" text-anchor="middle" font-style="italic">${esc(t[2])}</text>`;
    s += `<text x="40" y="870" font-family="'Playfair Display',serif" font-size="28" font-weight="900" fill="#d6ecfa" letter-spacing="2">${esc(plan.title || '')}</text>`;
    s += '</svg>';
    return s;
  };


  /* ---------- pixel-art vaizdai (failai img/) ---------- */
  const EMO_GROUP = { calm: 'calm', cold: 'calm', happy: 'happy', relieved: 'happy', smug: 'smug', nervous: 'nervous', evasive: 'nervous', ashamed: 'nervous', scared: 'scared', surprised: 'scared', angry: 'angry', sad: 'sad' };
  const FALLBACK = { smug: ['smug', 'happy', 'calm'], happy: ['happy', 'calm'], nervous: ['nervous', 'scared', 'calm'], scared: ['scared', 'nervous', 'calm'], angry: ['angry', 'calm'], sad: ['sad', 'nervous', 'calm'], calm: ['calm'] };
  ART.base = '';
  ART.faceSrc = function (p, emo) {
    const A = (G.GAME && G.GAME.assets && G.GAME.assets.p) || {};
    const id = p && (p.pid || p.id); const av = id && A[id];
    if (!av) return null;
    const g = EMO_GROUP[emo] || 'calm';
    const e = (FALLBACK[g] || ['calm']).find((x) => av.includes(x)) || av[0];
    return `${ART.base}img/${G.PRINT ? 'print/' : ''}p/${id}_${e}.${G.PRINT ? 'png' : 'webp'}`;
  };
  ART.face = function (p, emo, opt) {
    const src = ART.faceSrc(p, emo);
    if (src) return `<img class="pimg" src="${src}" alt="" draggable="false">`;
    return ART.portrait(p && p.look, emo, opt);
  };
  ART.view = function (sc, o) {
    sc = sc || {}; o = o || {};
    const key = sc.img;
    if (!key) return ART.scene(sc, o);
    let ov = '';
    const W = 1000, H = 560;
    if (sc.cctv) {
      ov += `<rect x="16" y="14" width="${Math.max(300, (sc.cctv.cam || '').length * 13 + 30)}" height="34" fill="#000" opacity=".6"/><text x="28" y="38" font-family="'Courier Prime',monospace" font-size="20" fill="#e8f0e0" font-weight="700">${esc(sc.cctv.cam || '')}</text>`;
      ov += `<rect x="${W - 336}" y="${H - 50}" width="320" height="34" fill="#000" opacity=".6"/><text x="${W - 26}" y="${H - 26}" text-anchor="end" font-family="'Courier Prime',monospace" font-size="21" fill="#e8f0e0" font-weight="700">${esc(sc.cctv.ts || '')}</text>`;
      ov += `<circle cx="${W - 40}" cy="34" r="9" fill="#e74c3c"/><text x="${W - 56}" y="41" text-anchor="end" font-family="'Courier Prime',monospace" font-size="20" fill="#e8f0e0">REC</text>`;
    }
    return `<div class="sv"><img src="${ART.base}img/${(o.print || G.PRINT) ? 'print/' : ''}s/${key}.${(o.print || G.PRINT) ? 'png' : 'webp'}" alt="" draggable="false">${ov ? `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">${ov}</svg>` : ''}</div>`;
  };

  G.ART = ART;
})(window);
