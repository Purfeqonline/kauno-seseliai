/* 1994 m. Kauno atlasas (I sezono žemėlapis iki 1994-12): art.js dalis ir engine.js dalis. Lapai – img/. Padėta kitam sezonui. */
/* ---- art.js ---- */
  // 1994 m. Kauno atlasas: didelis žemėlapis (W×H taškų, U taškų = 1 senasis 1600×900 vienetas), supjaustytas į lapus A1…I10.
  // Sugeneruotas pagal tikrus OpenStreetMap gatvių, upių ir pastatų kontūrus, be vėliau pastatytų objektų.
  ART.ATLAS = {"sheets": {"A1": [0, 0], "A2": [0, 1107], "A3": [0, 2214], "A4": [0, 3321], "A5": [0, 4428], "A6": [0, 5535], "A7": [0, 6642], "B1": [1967, 0], "B2": [1967, 1107], "B3": [1967, 2214], "B4": [1967, 3321], "B5": [1967, 4428], "B6": [1967, 5535], "B7": [1967, 6642], "C1": [3934, 0], "C2": [3934, 1107], "C3": [3934, 2214], "C4": [3934, 3321], "C5": [3934, 4428], "C6": [3934, 5535], "C7": [3934, 6642], "C8": [3934, 7749], "C9": [3934, 8856], "C10": [3934, 9963], "D1": [5900, 0], "D2": [5900, 1107], "D3": [5900, 2214], "D4": [5900, 3321], "D5": [5900, 4428], "D6": [5900, 5535], "D7": [5900, 6642], "D8": [5900, 7749], "D9": [5900, 8856], "D10": [5900, 9963], "E1": [7867, 0], "E2": [7867, 1107], "E3": [7867, 2214], "E4": [7867, 3321], "E5": [7867, 4428], "E6": [7867, 5535], "E7": [7867, 6642], "E8": [7867, 7749], "E9": [7867, 8856], "E10": [7867, 9963], "F1": [9834, 0], "F2": [9834, 1107], "F3": [9834, 2214], "F4": [9834, 3321], "F5": [9834, 4428], "F6": [9834, 5535], "F7": [9834, 6642], "F8": [9834, 7749], "F9": [9834, 8856], "F10": [9834, 9963], "G1": [11800, 0], "G2": [11800, 1107], "G3": [11800, 2214], "G4": [11800, 3321], "G5": [11800, 4428], "G6": [11800, 5535], "G7": [11800, 6642], "G8": [11800, 7749], "G9": [11800, 8856], "G10": [11800, 9963], "H4": [13767, 3321], "H5": [13767, 4428], "H6": [13767, 5535], "H7": [13767, 6642], "H8": [13767, 7749], "H9": [13767, 8856], "H10": [13767, 9963], "I4": [15734, 3321], "I5": [15734, 4428], "I6": [15734, 5535], "I7": [15734, 6642], "I8": [15734, 7749], "I9": [15734, 8856], "I10": [15734, 9963]}, "SW": 2400, "SH": 1350, "W": 18134, "H": 11313, "BOFF": [666.67, 514.11], "U": 8, "lab": [["d", "Šilainiai", 3440, 992], ["d", "Eiguliai", 9440, 864], ["d", "Vilijampolė", 3984, 3048], ["d", "Žaliakalnis", 6968, 2984], ["d", "Senamiestis", 5120, 5056], ["x", "Naujamiestis", 6048, 4152], ["d", "Dainava", 10664, 2000], ["d", "Gričiupis", 10096, 3664], ["d", "Aleksotas", 3200, 5776], ["d", "Centras", 7640, 5936], ["l", "Ąžuolynas", 8426, 3846], ["w", "Nemunas", 1488, 5400], ["w", "Neris", 6340, 2182], ["w", "Nemunas", 5154, 5042], ["d", "Žemieji Šančiai", 7574, 7464], ["d", "Panemunė", 9814, 8880], ["d", "Petrašiūnai", 15334, 5008], ["l", "Petrašiūnų kapinės", 11520, 5502], ["l", "Panemunės šilas", 11378, 7898], ["w", "Nemunas", 7342, 6370], ["w", "Nemunas", 10180, 7656], ["w", "Kauno marios", 15904, 8644]]};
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


/* ---- engine.js ---- */
  // žemėlapis – 1994 m. Kauno atlasas: P – pastato planas, O – viso miesto apžvalga su lapų tinkleliu, A1…D5 – atlaso lapai
  const ATL = () => ART.ATLAS;
  // vietos koordinatės dideliame žemėlapyje (geo: ['A'|'B', x, y] 1600×900 erdvėje)
  const mpos = (g) => { const A = ATL(); return g[0] === 'B' ? [(g[1] + A.BOFF[0]) * A.U, (g[2] + A.BOFF[1]) * A.U] : [g[1] * A.U, g[2] * A.U]; };
  const geoRaw = (l) => (((GAME.assets || {}).geo || {})[CUR.id] || {})[l.id];
  // paraštės (didelio žemėlapio taškais): viršuje – meniu juosta, šonuose – rodyklės
  const sheetRoom = (k, p) => { const A = ATL(), s = A.sheets[k]; return Math.min(p[0] - s[0] - 60, s[0] + A.SW - p[0] - 60, p[1] - s[1] - 250, s[1] + A.SH - p[1] - 120); };
  const inSheet = (k, p) => sheetRoom(k, p) > 0;
  function sheetOf(p) { let best = null, bd = -1e9; for (const k in ATL().sheets) { const d = sheetRoom(k, p); if (d > bd) { bd = d; best = k; } } return best; }
  const secOf = (l) => { const g = geoRaw(l); return g ? sheetOf(mpos(g)) : (CUR.map.kind === 'plan' ? 'P' : 'O'); };
  const naSheet = (k, l) => inSheet(k, mpos(geoRaw(l))) || secOf(l) === k; // vieta prie pat lapo krašto (tarp dviejų lapų paraščių) rodoma artimiausiame lape, kitaip jos nebūtų niekur
  const SECN = (k) => k === 'P' ? (CUR.map.title ? 'Pastatas' : 'Pastato planas') : k === 'O' ? 'Visas Kaunas' : 'Lapas ' + k;
  function mapSecs() { const o = []; for (const l of CUR.locations) if (!l.parent) { const k = secOf(l); if (!o.includes(k)) o.push(k); } const sh = o.filter((k) => k !== 'P' && k !== 'O').sort(sheetCmp); return (o.includes('P') ? ['P'] : []).concat(sh.length || o.includes('O') ? ['O'] : [], sh); }
  const sheetCmp = (a, b) => a[0] === b[0] ? +a.slice(1) - +b.slice(1) : a < b ? -1 : 1;
  function neighbours(k) { const A = ATL(); const L = 'ABCDEFGHIJK', c = L.indexOf(k[0]), r = +k.slice(1); const f = (cc, rr) => { const n = L[cc] + rr; return A.sheets[n] ? n : null; }; return { l: f(c - 1, r), r: f(c + 1, r), u: f(c, r - 1), d: f(c, r + 1) }; }
  function vMap() {
    const m = CUR.map; const yra = (k) => CUR.locations.some((l) => !l.parent && CS.locs.includes(l.id) && secOf(l) === k), secs = mapSecs().filter((k) => k === 'P' || k === 'O' || yra(k)); // lapai, kuriuose dar nėra nė vienos atrakintos vietos, nesiūlomi
    if (!CS.msec || !(secs.includes(CS.msec) || (ART.ATLAS.sheets[CS.msec] && CS.msec !== 'P'))) CS.msec = secs.find((k) => k !== 'O' && CUR.locations.some((l) => l.id !== 'hq' && !l.parent && CS.locs.includes(l.id) && secOf(l) === k)) || secs.find((k) => k !== 'O') || secs[0]; /* pirmas atsiverčia lapas, kuriame yra ką aplankyti */
    const sec = CS.msec; const A = ATL(); const isSheet = !!A.sheets[sec];
    const open = CUR.locations.filter((l) => !l.parent && CS.locs.includes(l.id));
    let list = [];
    if (sec === 'P') list = open.filter((l) => secOf(l) === 'P' && l.pin).map((l) => ({ l, X: l.pin[0] * 1.2, Y: l.pin[1] * 1.2 }));
    else if (isSheet) { const s = A.sheets[sec]; list = open.filter((l) => geoRaw(l) && naSheet(sec, l)).map((l) => { const p = mpos(geoRaw(l)); return { l, X: (p[0] - s[0]) / A.SW * 1920, Y: (p[1] - s[1]) / A.SH * 1080 }; }); }
    // gretimos vietos (pvz., namas ir jo kiemas) praskleidžiamos, kad kiekvieną būtų galima paspausti
    list.forEach((q) => { q.ox = q.X; q.oy = q.Y; });
    for (let it = 0; it < 60; it++) { let mv = false; for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) { const a = list[i], b = list[j]; const dx = b.X - a.X, dy = b.Y - a.Y; if (Math.abs(dx) < 118 && Math.abs(dy) < 104) { const sgn = dx > 0 || (dx === 0 && i < j) ? 1 : -1; const d = (118 - Math.abs(dx)) / 2 + 0.5; a.X -= sgn * d; b.X += sgn * d; mv = true; } } if (!mv) break; }
    list.forEach((q) => { q.X = Math.max(60, Math.min(1860, q.X)); });
    const lead = list.filter((q) => Math.abs(q.X - q.ox) > 14).map((q) => `<path d="M${q.X},${q.Y - 2} L${q.ox},${q.oy}"/><circle cx="${q.ox}" cy="${q.oy}" r="6"/>`).join('');
    list.sort((a, b) => a.Y - b.Y);
    // žymės ir jų pavadinimai be persidengimų: pavadinimas po žyme, dešinėje, kairėje arba virš jos
    const boxes = list.map((q) => [q.X - 42, q.Y - 90, 84, 90]);
    const hit = (r) => r[0] < 8 || r[1] < 150 || r[0] + r[2] > 1912 || r[1] + r[3] > 1070 || boxes.some((b) => r[0] < b[0] + b[2] && r[0] + r[2] > b[0] && r[1] < b[1] + b[3] && r[1] + r[3] > b[1]);
    const pins = list.map((q) => {
      const { l, X, Y } = q; const vis = has('v:' + l.id);
      const w = Math.round(l.name.length * 12.2 + 30), h = 36;
      const opts = [[X - w / 2, Y + 4], [X + 46, Y - 62], [X - 46 - w, Y - 62], [X - w / 2, Y - 132], [X - w / 2, Y + 44], [X + 46, Y - 20], [X - 46 - w, Y - 20]];
      let pos = opts.find(([x, y]) => !hit([x, y, w, h])) || opts[0];
      boxes.push([pos[0], pos[1], w, h]);
      return `<button class="pin ${vis ? 'visited' : ''}" style="left:${X}px;top:${Y}px" data-a="loc" data-v="${l.id}">${vis ? '' : '<span class="ring"></span>'}<span class="hd">${ART.icon(l.icon || 'gps')}</span><span class="nm" style="left:${Math.round(pos[0] - (X - 38))}px;top:${Math.round(pos[1] - (Y - 84))}px;width:${w}px">${esc(l.name)}</span></button>`;
    }).join('');
    const newIn = (k) => open.some((l) => !has('v:' + l.id) && (k === 'P' ? secOf(l) === 'P' : geoRaw(l) && (k === 'O' || naSheet(k, l))));
    let extra = '';
    if (sec === 'O') { // apžvalga: atlaso lapų tinklelis (lapai persidengia, todėl rodomos jų „branduolių“ ribos), kiekvienas lapas – mygtukas
      const O = ART.ovBox(), xs = [...new Set(Object.values(A.sheets).map((s) => s[0]))].sort((a, b) => a - b), ys = [...new Set(Object.values(A.sheets).map((s) => s[1]))].sort((a, b) => a - b);
      const nx = (v) => xs[xs.indexOf(v) + 1] ?? A.W, ny = (v) => ys[ys.indexOf(v) + 1] ?? A.H;
      extra = Object.keys(A.sheets).sort(sheetCmp).map((k) => { const s = A.sheets[k]; const x0 = O.x + s[0] * O.s, y0 = O.y + s[1] * O.s, x1 = O.x + nx(s[0]) * O.s, y1 = O.y + ny(s[1]) * O.s; const cnt = open.filter((l) => geoRaw(l) && secOf(l) === k).length; return `<button class="sheetbtn ${cnt ? 'has' : ''}" style="left:${Math.round(x0 * 1.2)}px;top:${Math.round(y0 * 1.2)}px;width:${Math.round((x1 - x0) * 1.2)}px;height:${Math.round((y1 - y0) * 1.2)}px" data-a="msec" data-v="${k}"><b>${k}</b>${cnt ? `<i>${cnt}</i>` : ''}${newIn(k) ? '<i class="mdot"></i>' : ''}</button>`; }).join('');
    } else if (isSheet) { // rodyklės į kaimyninius lapus
      const nb = neighbours(sec); const P = { l: 'left:14px;top:50%', r: 'right:14px;top:50%', u: 'left:50%;top:128px', d: 'left:50%;bottom:150px' }; const AR = { l: '◂', r: '▸', u: '▴', d: '▾' };
      extra = Object.entries(nb).filter(([, v]) => v).map(([d, v]) => `<button class="anav anav-${d}" style="${P[d]}" data-a="msec" data-v="${v}">${d === 'r' || d === 'd' ? v + ' ' + AR[d] : AR[d] + ' ' + v}${newIn(v) ? '<i class="mdot"></i>' : ''}</button>`).join('');
    }
    const base = sec === 'P' ? ART.planMap(m) : ART.cityMap(sec, boxes);
    const tabs = isSheet ? secs.filter((k) => k === 'P' || k === 'O') : secs;
    const sw = tabs.length > 1 || (isSheet && tabs.length) ? `<div class="msecs">${tabs.map((k) => `<button class="btn sm ${k === sec ? 'pri' : ''}" data-a="msec" data-v="${k}">${esc(SECN(k))}${newIn(k) && k !== sec ? '<i class="mdot"></i>' : ''}</button>`).join('')}</div>` : '';
    const help = sec === 'O' ? 'Visas Kaunas, 1994 m. Pasirinkite atlaso lapą – skaičius rodo, kiek ten atrakintų vietų.' : isSheet ? `Atlaso lapas ${sec}. Gretimi lapai – rodyklėmis ekrano kraštuose, visas miestas – „Visas Kaunas“.` : `${open.length} atrakinta · pilka žymė – jau aplankyta.`;
    return `<div class="mapwrap">${base}${lead ? `<svg class="plead" viewBox="0 0 1920 1080">${lead}</svg>` : ''}${pins}${extra}</div>${sw}${isSheet || sec === 'P' ? '' : `<div class="mapside"><div class="lbl">Vietos</div>${help}</div>`}`;
  }

