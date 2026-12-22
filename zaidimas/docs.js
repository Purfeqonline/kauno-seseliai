/* KAUNO ŠEŠĖLIAI — dokumentų šablonai (A4, 794x1123 px). Naudojami ir spausdinimui, ir peržiūrai ekrane. */
(function (G) {
  'use strict';
  const ART = G.ART;
  const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const fmt = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>').replace(/__(.+?)__/g, '<u>$1</u>').replace(/\n/g, '<br>');
  const D = {};

  // Išgalvotas bylų skyriaus ženklas (antspaudo stiliaus, viena spalva)
  function emblem(top, bottom) {
    const pts = []; for (let i = 0; i < 16; i++) { const r = i % 2 ? 9 : 21, a = (i * Math.PI) / 8 - Math.PI / 2; pts.push(`${(50 + r * Math.cos(a)).toFixed(1)},${(50 + r * Math.sin(a)).toFixed(1)}`); }
    const id = 'e' + Math.random().toString(36).slice(2, 7);
    return `<svg viewBox="0 0 100 100" aria-hidden="true"><defs><path id="${id}t" d="M14,50 a36,36 0 1,1 72,0"/><path id="${id}b" d="M9.5,50 a40.5,40.5 0 0,0 81,0"/></defs>
      <circle cx="50" cy="50" r="47.5" fill="none" stroke="currentColor" stroke-width="2.2"/><circle cx="50" cy="50" r="44.2" fill="none" stroke="currentColor" stroke-width=".7"/><circle cx="50" cy="50" r="30" fill="none" stroke="currentColor" stroke-width="1.3"/>
      <text font-family="Courier Prime,monospace" font-weight="700" font-size="7.6" letter-spacing=".9" fill="currentColor"><textPath href="#${id}t" startOffset="50%" text-anchor="middle">${esc(top || 'KAUNO KRIMINALINĖ POLICIJA')}</textPath></text>
      <text font-family="Courier Prime,monospace" font-weight="700" font-size="6.6" letter-spacing="1" fill="currentColor"><textPath href="#${id}b" startOffset="50%" text-anchor="middle">${esc(bottom || '· TYRIMŲ SKYRIUS · 1934 ·')}</textPath></text>
      <polygon points="${pts.join(' ')}" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="50" cy="50" r="7.5" fill="currentColor"/><text x="50" y="52.6" text-anchor="middle" font-family="Courier Prime,monospace" font-weight="700" font-size="7" fill="#f3ead6">K</text></svg>`;
  }
  D.emblem = emblem;
  function head(c, d) {
    const org = d.org || 'KAUNO KRIMINALINĖ POLICIJA';
    const police = !d.org || /POLICIJ/.test(d.org);
    return `<div class="dh"><div class="emb">${police ? emblem() : emblem(d.org.slice(0, 34), '· ' + (d.dep || '').slice(0, 30).toUpperCase() + ' ·')}</div><div class="org"><b>${esc(org)}</b><span>${esc(d.dep || 'Sunkiųjų nusikaltimų skyrius')}</span>${police ? '<i>Kaunas · Tyrimų archyvas</i>' : ''}</div><div class="no"><b>${esc(d.no || (c ? c.caseNo : ''))}</b>${c ? 'BYLA Nr. ' + c.num : ''}</div></div>`;
  }
  function foot(c, d) { return `<div class="df"><span>${esc(c ? 'Byla Nr. ' + c.num + ' · ' + c.caseNo + ' · ' + c.title : '')}</span><span>${esc(d.env || '')}</span></div>`; }
  // nuotraukų „prisegimas“: sąvaržėlė arba lipni juosta, nedidelis pasukimas, įkalčio kortelė
  const CLIP = '<svg viewBox="0 0 26 64"><path d="M8 58V12a5 5 0 0 1 10 0v40a8.5 8.5 0 0 1-17 0V8a7.5 7.5 0 0 1 15 0" fill="none" stroke="#8d939a" stroke-width="2.6" stroke-linecap="round"/><path d="M8 58V12a5 5 0 0 1 10 0v40a8.5 8.5 0 0 1-17 0V8a7.5 7.5 0 0 1 15 0" fill="none" stroke="#e4e8ec" stroke-width="1" stroke-linecap="round" transform="translate(-.6 -.6)"/></svg>';
  function pin(i, seed) {
    const k = (i * 7 + (seed || 0)) % 4;
    if (k === 0) return `<span class="clip" style="left:${18 + (i * 13) % 30}%">${CLIP}</span>`;
    if (k === 1) return '<span class="tape tl"></span><span class="tape tr"></span>';
    if (k === 2) return `<span class="clip" style="left:${60 + (i * 11) % 22}%">${CLIP}</span>`;
    return '<span class="tape tl"></span><span class="tape br"></span>';
  }
  const tilt = (i, seed) => [-1.6, 1.1, -0.7, 1.7, -1.2, 0.6][(i + (seed || 0)) % 6];

  const T = {};
  T.form = (d, c) => `${head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}
    <table class="fields">${(d.fields || []).map(([k, v]) => `<tr><th>${esc(k)}</th><td>${fmt(v)}</td></tr>`).join('')}</table>
    <div class="body">${(d.body || []).map((p) => `<p>${fmt(p)}</p>`).join('')}</div>${d.sign ? `<div class="sign"><span>${esc(d.sign)}</span><i class="hand">${esc(d.sig || '')}</i>${!d.org || /POLICIJ/.test(d.org) ? `<span class="seal">${emblem()}</span>` : ''}</div>` : ''}${d.stamp ? `<div class="stampx">${esc(d.stamp)}</div>` : ''}`;
  T.report = (d, c) => `${head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}
    <div class="body">${(d.sections || []).map(([h, t]) => `<h3>${esc(h)}</h3><p>${fmt(t)}</p>`).join('')}</div>
    ${d.concl ? `<div class="concl"><b>IŠVADA.</b> ${fmt(d.concl)}</div>` : ''}${d.sign ? `<div class="sign"><span>${esc(d.sign)}</span><i class="hand">${esc(d.sig || '')}</i>${!d.org || /POLICIJ|LABORATORIJ|TEISMO/.test(d.org) ? `<span class="seal">${emblem(d.org ? d.org.slice(0, 34) : null, d.org ? '· EKSPERTIZĖ ·' : null)}</span>` : ''}</div>` : ''}${d.stamp ? `<div class="stampx">${esc(d.stamp)}</div>` : ''}`;
  T.photos = (d, c) => {
    const n = d.items.length; const cls = n === 1 ? 'one' : n === 2 ? 'two' : 'four';
    const sd = (d.title || '').length;
    return `${d.plain ? '' : head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="ph ${cls} ${d.cctv ? 'cctv' : ''}">${d.items.map((it, i) => `<figure class="pf" style="transform:rotate(${tilt(i, sd)}deg)">${pin(i, sd)}<div class="img">${ART.view(Object.assign({}, it.sc, it.img ? { img: it.img } : {}), { photo: !d.cctv, print: G.PRINT })}</div>${it.n ? `<span class="evn"><small>ĮKALTIS</small>Nr. ${esc(it.n)}</span>` : ''}<div class="cap">${it.n && d.cctv ? `<b>Nr. ${esc(it.n)}</b>` : ''}${fmt(it.cap)}</div></figure>`).join('')}</div>${d.note ? `<div class="pnote">${fmt(d.note)}</div>` : ''}`;
  };
  // Lavono schema: priekis / nugara su pažymėtais sužalojimais + iki 2 nuotraukų
  const BODY = (ox, lbl) => `<g transform="translate(${ox},0)" fill="none" stroke="#2a2622" stroke-width="2.2" stroke-linejoin="round">
    <circle cx="100" cy="44" r="27"/><path d="M90 70 L90 82 M110 70 L110 82"/>
    <path d="M62 86 Q100 76 138 86 L146 200 Q100 212 54 200 Z"/>
    <path d="M62 88 Q40 96 36 150 L30 236 M138 88 Q160 96 164 150 L170 236"/>
    <path d="M56 200 L58 236 Q100 250 142 236 L144 200"/>
    <path d="M62 236 L70 392 L92 394 L98 246 M138 236 L130 392 L108 394 L102 246"/>
    <text x="100" y="420" text-anchor="middle" stroke="none" fill="#4a443c" font-family="'Courier Prime',monospace" font-size="13" letter-spacing="2">${lbl}</text></g>`;
  T.bodymap = (d, c) => {
    const mk = (d.marks || []).map(([v, x, y, n]) => { const ox = v === 'b' ? 230 : 0; const R = v === 'b' || x > 100; return `<g><circle cx="${ox + x}" cy="${y}" r="11" fill="rgba(170,30,30,.16)" stroke="#a51e1e" stroke-width="2"/><circle cx="${ox + x}" cy="${y}" r="2.5" fill="#a51e1e"/><text x="${ox + x + (R ? 16 : -16)}" y="${y + 5}" text-anchor="${R ? 'start' : 'end'}" font-family="'Caveat',cursive" font-size="22" fill="#a51e1e">${n}</text></g>`; }).join('');
    const sd = (d.title || '').length;
    const ph = (d.photos || []).map((it, i) => `<figure class="pf" style="transform:rotate(${tilt(i + 1, sd)}deg)">${pin(i, sd)}<div class="img">${ART.view({ img: it.img }, { photo: true, print: G.PRINT })}</div>${it.cap ? `<div class="cap">${it.n ? `<b>${esc(String(it.n))}</b>` : ''}${fmt(it.cap)}</div>` : ''}</figure>`).join('');
    return `${head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}
    <div class="bm${ph ? '' : ' solo'}"><div class="bmf"><svg viewBox="0 0 430 430">${BODY(0, 'PRIEKIS')}${BODY(230, 'NUGARA')}${mk}</svg></div>${ph ? `<div class="bmp">${ph}</div>` : ''}</div>
    <ol class="bml">${(d.legend || []).map((t) => `<li>${fmt(t)}</li>`).join('')}</ol>${d.note ? `<p class="tnote">${fmt(d.note)}</p>` : ''}${d.sign ? `<div class="sign"><span>${esc(d.sign)}</span><i class="hand">${esc(d.sig || '')}</i></div>` : ''}`;
  };
  T.profiles = (d, c) => `${head(c, d)}<h1>${esc(d.title || 'Asmenų kortelės')}</h1><div class="profs">${d.ids.map((id) => {
    const p = (c._p && c._p[id]) || c.people.find((x) => x.id === id) || G.GAME.cast[id];
    return `<div class="prof"><div class="top"><div class="pp">${ART.face(p, 'calm', { bg: '#c9ccd0' })}</div><div class="pi"><div class="pn">${esc(p.name)}</div>
      <table>${[['Amžius', p.age ? p.age + ' m.' : '—'], ['Ūgis', p.height || '—'], ['Kas', p.role]].concat(p.fileFields || []).map(([k, v]) => `<tr><th>${esc(k)}</th><td>${fmt(v)}</td></tr>`).join('')}</table></div></div>
      <p>${fmt(p.file || '')}</p></div>`;
  }).join('')}</div>`;
  T.table = (d, c) => `${d.plain ? '' : head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}${d.intro ? `<p class="intro">${fmt(d.intro)}</p>` : ''}
    <table class="grid ${d.small ? 'small' : ''}"><thead><tr>${d.head.map((h) => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${d.rows.map((r) => `<tr>${r.map((x) => `<td>${fmt(x)}</td>`).join('')}</tr>`).join('')}</tbody></table>
    ${d.note ? `<p class="tnote">${fmt(d.note)}</p>` : ''}${d.sign ? `<div class="sign"><span>${esc(d.sign)}</span><i class="hand">${esc(d.sig || '')}</i></div>` : ''}${d.stamp ? `<div class="stampx">${esc(d.stamp)}</div>` : ''}`;
  T.sms = (d, c) => `${d.plain ? '' : head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="phone"><div class="ptop">${esc(d.owner || '')}</div>${d.msgs.map((m) => m[0] === 'day' ? `<div class="day">${esc(m[1])}</div>` : `<div class="bub ${m[0]}"><div class="bw">${esc(m[3] || '')}</div>${fmt(m[2])}<span>${esc(m[1])}</span></div>`).join('')}</div>${d.note ? `<p class="tnote">${fmt(d.note)}</p>` : ''}`;
  T.letter = (d) => `<div class="letter ${d.paper || 'lined'} ${d.hand ? 'hand' : 'typed'}">${d.head ? `<div class="lh">${fmt(d.head)}</div>` : ''}${d.date ? `<div class="ld">${esc(d.date)}</div>` : ''}${d.title ? `<div class="lt">${fmt(d.title)}</div>` : ''}<div class="lb">${fmt(d.text)}</div>${d.sign ? `<div class="ls">${fmt(d.sign)}</div>` : ''}${d.ps ? `<div class="lp">${fmt(d.ps)}</div>` : ''}</div>${d.label ? `<div class="evtag">${esc(d.label)}</div>` : ''}`;
  T.news = (d) => `<div class="news"><div class="mast">${esc(d.paper)}</div><div class="nd">${esc(d.date)}</div><h1>${esc(d.head)}</h1>${d.sub ? `<h2>${esc(d.sub)}</h2>` : ''}${d.sc || d.img ? `<figure><div class="img">${ART.view(Object.assign({}, d.sc, d.img ? { img: d.img } : {}), { print: G.PRINT })}</div><figcaption>${fmt(d.cap || '')}</figcaption></figure>` : ''}<div class="cols">${d.body.map((p) => `<p>${fmt(p)}</p>`).join('')}</div></div>`;
  T.ledger = (d) => `<div class="ledger"><div class="lgh hand">${fmt(d.title || '')}</div><table>${d.rows.map((r) => `<tr>${r.map((x) => `<td class="hand">${fmt(x)}</td>`).join('')}</tr>`).join('')}</table>${d.foot ? `<div class="lgf hand">${fmt(d.foot)}</div>` : ''}</div>${d.label ? `<div class="evtag">${esc(d.label)}</div>` : ''}`;
  T.plan = (d, c) => `${head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="planbox">${ART.planMap(d.plan || c.map)}</div>${d.note ? `<p class="tnote">${fmt(d.note)}</p>` : ''}`;
  T.map = (d, c) => {
    let pins = (d.pts || []).map((p) => `<g transform="translate(${p[0]},${p[1]})"><circle r="26" fill="#c0392b" stroke="#fff" stroke-width="5"/><text y="9" text-anchor="middle" font-size="26" font-weight="700" fill="#fff" font-family="IBM Plex Sans">${esc(p[2])}</text></g>`).join('');
    const path = d.route ? `<polyline points="${d.route.map((p) => p.join(',')).join(' ')}" fill="none" stroke="#c0392b" stroke-width="7" stroke-dasharray="16 12" opacity=".8"/>` : '';
    // box: [x, y, plotis, aukštis] senojoje A 1600×900 erdvėje; img – tos srities iškarpa iš 1994 m. žemėlapio
    const B = d.box || [0, 0, 1600, 900], k = B[2] / 1600, tp = (p) => [((p[0] - B[0]) / B[2]) * 1600, ((p[1] - B[1]) / B[3]) * 900];
    pins = (d.pts || []).map((p) => { const [x, y] = tp(p); return `<g transform="translate(${x},${y})"><circle r="26" fill="#c0392b" stroke="#fff" stroke-width="5"/><text y="9" text-anchor="middle" font-size="26" font-weight="700" fill="#fff" font-family="IBM Plex Sans">${esc(p[2])}</text></g>`; }).join('');
    const path2 = d.route ? `<polyline points="${d.route.map((p) => tp(p).join(',')).join(' ')}" fill="none" stroke="#c0392b" stroke-width="7" stroke-dasharray="16 12" opacity=".85"/>` : '';
    const mapSvg = d.img ? `<div style="position:relative"><svg class="map" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg"><image href="${ART.base}img/s/${d.img}.jpg" x="0" y="0" width="1600" height="900" preserveAspectRatio="none"/></svg><svg class="mapov" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg" style="position:absolute;left:0;top:0;width:100%;height:100%">${path2}${pins}<text x="1590" y="893" text-anchor="end" font-size="13" fill="#cdd" font-family="'Courier Prime',monospace">Kaunas, 1994 · pagrindas © OpenStreetMap</text></svg></div>` : ART.cityMap().replace('</svg>', path + pins + '</svg>');
    void k;
    return `${head(c, d)}<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="planbox">${mapSvg}</div>${d.legend ? `<table class="grid small">${d.legend.map((r) => `<tr>${r.map((x) => `<td>${fmt(x)}</td>`).join('')}</tr>`).join('')}</table>` : ''}${d.note ? `<p class="tnote">${fmt(d.note)}</p>` : ''}`;
  };
  T.receipts = (d) => `<div class="rcpts">${d.items.map((r) => `<div class="rcpt"><div class="rh">${fmt(r.head)}</div>${r.lines.map((l) => Array.isArray(l) ? `<div class="rl"><span>${esc(l[0])}</span><span>${esc(l[1])}</span></div>` : `<div class="rc">${fmt(l)}</div>`).join('')}<div class="rf">${fmt(r.foot || '')}</div></div>`).join('')}</div>${d.label ? `<div class="evtag">${esc(d.label)}</div>` : ''}`;
  T.poster = (d, c) => { const p = (c._p && c._p[d.who]) || c.people.find((x) => x.id === d.who); return `<div class="poster"><div class="pst">${esc(d.head || 'DINGO ŽMOGUS')}</div><div class="psp">${ART.face(p, 'happy', { bg: '#9fb3c2' })}</div><div class="psn">${esc(p.name)}</div><div class="psl">${(d.lines || []).map((l) => `<div>${fmt(l)}</div>`).join('')}</div><div class="psf">${fmt(d.foot || '')}</div></div>`; };
  T.cards = (d) => `<div class="cardsx">${d.items.map((it) => it.kind === 'biz' ? `<div class="biz"><div class="bzn">${fmt(it.name)}</div><div class="bzr">${fmt(it.role || '')}</div><div class="bzc">${fmt(it.contact || '')}</div>${it.back ? `<div class="bzb hand">${fmt(it.back)}</div>` : ''}</div>` : it.kind === 'sticky' ? `<div class="sticky hand">${fmt(it.text)}</div>` : `<div class="card2"><div class="lbl">${fmt(it.title || '')}</div>${fmt(it.text || '')}</div>`).join('')}</div>${d.label ? `<div class="evtag">${esc(d.label)}</div>` : ''}`;

  // --- fiziniai galvosūkiai: trafaretas + raidžių lentelė (ta pati geometrija milimetrais) ir sukarpyta nuotrauka ---
  function rng(seed) { let s = (seed || 7) % 2147483647; if (s <= 0) s += 2147483646; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
  function gridFor(d) {
    const cols = d.cols || 12, rows = d.rows || 12, n = cols * rows, R = rng(d.seed);
    const msg = String(d.msg).replace(/\s+/g, '').toUpperCase(), step = n / msg.length;
    const holes = []; for (let i = 0; i < msg.length; i++) holes.push(Math.min(n - 1, Math.floor(i * step + R() * step * 0.8)));
    const L = 'AĄBCČDEĘĖFGHIĮYJKLMNOPRSŠTUŲŪVZŽ', N = '0123456789', cells = [];
    for (let i = 0; i < n; i++) cells.push(d.mix && R() < 0.35 ? N[Math.floor(R() * 10)] : L[Math.floor(R() * L.length)]);
    holes.forEach((h, i) => { cells[h] = msg[i]; });
    return { cols, rows, cells, holes, mm: d.mm || 11 };
  }
  G.gridFor = gridFor;
  const marks4 = '<i class="cm tl"></i><i class="cm tr"></i><i class="cm bl"></i><i class="cm br"></i>';
  T.wordgrid = (d, c) => { const g = gridFor(d); return `${d.plain ? '' : ''}<div class="mag">${esc(d.mag || 'KRYŽIAŽODŽIŲ PASAULIS')}</div><h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}
    <div class="wg" style="--mm:${g.mm}mm;--cols:${g.cols}">${marks4}<div class="wgg">${g.cells.map((x, i) => `<span${g.holes.includes(i) ? ' class="h"' : ''}>${esc(x)}</span>`).join('')}</div></div>${d.note ? `<p class="tnote">${fmt(d.note)}</p>` : ''}`; };
  // ---- Rankų galvosūkiai lapuose ----
  // Juostelės: iškirpti ir sudėlioti pagal laiką; paraštės ženklai sudaro kodą.
  T.strips = (d, c) => {
    const R = rng(d.seed || 11), it = d.items.map((x, i) => Object.assign({ _i: i }, x));
    const order = d._alt ? it.slice().sort((a, b) => a._i - b._i) : it.slice().sort(() => R() - 0.5);
    return `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="strips">${order.map((x) => `<div class="strip"><b>${esc(x.time)}</b><span>${fmt(x.text)}</span><i>${esc(x.k)}</i></div>`).join('')}</div>
      <p class="tnote">${fmt(d.note || '✂ Iškirpkite juosteles išilgai punktyro ir sudėliokite pagal laiką. Paraštėje susidarys kodas – įveskite jį žaidimo terminale.')}</p>`;
  };
  // Sulenkimas: lapą sulenkus taip, kad linija A susitiktų su linija B, vidurinė dalis pasislepia ir eilutės susijungia.
  T.foldin = (d, c) => {
    const rows = d.rows.map((r, i) => [r[0], (d.mid[i % d.mid.length] || ''), r[1]]);
    return `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="fold${d._alt ? ' folded' : ''}"><div class="fl a">A</div><div class="fl b">B</div>${rows.map((r) => `<div class="fr"><span class="l">${esc(r[0])}</span><span class="m">${esc(r[1])}</span><span class="r">${esc(r[2])}</span></div>`).join('')}</div>
      <p class="tnote">${fmt(d.note || 'Lapas buvo sulankstytas. Sulenkite jį taip, kad punktyrinė linija **A** susitiktų su linija **B** (vidurys – į vidų), ir perskaitykite eilutes.')}</p>`;
  };
  // Kopijavimo popierius: tekstas atsispaudęs veidrodiškai – skaityti peršvietus iš kitos pusės arba veidrodyje.
  T.carbon = (d, c) => `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="carbon${d._alt ? ' flip' : ''}"><div class="ct">${d.lines.map((l) => `<div>${esc(l) || '&nbsp;'}</div>`).join('')}</div></div>
      <p class="tnote">${fmt(d.note || 'Tai kopijavimo popierius – paskutinis spausdintas tekstas jame atsispaudė veidrodiškai. Prispauskite lapą prie lango ar televizoriaus ekrano ir skaitykite iš kitos pusės (arba – veidrodyje).')}</p>`;
  // Šifro ratas: du iškerpami diskai (raidės ir skaičiai), sujungiami per vidurį smeigtuku.
  T.wheel = (d, c) => {
    const A = (d.alpha || 'ABCDEFGHIJKLMNOPQRSTUVWXYZ').split(''), n = A.length, R1 = 74, R2 = 52;
    const lab = (r, i, t, sz) => { const a = (i / n) * 2 * Math.PI - Math.PI / 2; return `<text x="${(90 + r * Math.cos(a)).toFixed(1)}" y="${(90 + r * Math.sin(a)).toFixed(1)}" font-size="${sz}" text-anchor="middle" dominant-baseline="central" transform="rotate(${(i / n) * 360} ${(90 + r * Math.cos(a)).toFixed(1)} ${(90 + r * Math.sin(a)).toFixed(1)})">${t}</text>`; };
    const disc = (outer) => `<svg viewBox="0 0 180 180" class="wd"><circle cx="90" cy="90" r="${outer ? 88 : 64}" fill="#fbf8f0" stroke="#777" stroke-dasharray="3 2" stroke-width=".6"/>${outer ? `<circle cx="90" cy="90" r="64" fill="none" stroke="#bbb" stroke-width=".4"/>` : ''}${A.map((x, i) => outer ? lab(R1, i, i + 1, 8) : lab(R2, i, x, 10)).join('')}${outer ? '' : '<path d="M90 26 l-4 -8 h8z" fill="#a33"/>'}<circle cx="90" cy="90" r="2" fill="#555"/></svg>`;
    return `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<div class="wheel">${disc(true)}${disc(false)}</div>
      <p class="tnote">${fmt(d.note || '✂ Iškirpkite abu diskus, mažąjį uždėkite ant didžiojo ir perdurkite centrus smeigtuku. Pasukite taip, kad raudona rodyklė rodytų į 1.')}</p>`;
  };
  // Peršviečiami lapai: du taškų tinkleliai; sudėjus vieną ant kito ir peršvietus taškai sudaro skaičius.
  const F57 = { 0: ['01110', '10001', '10011', '10101', '11001', '10001', '01110'], 1: ['00100', '01100', '00100', '00100', '00100', '00100', '01110'], 2: ['01110', '10001', '00001', '00010', '00100', '01000', '11111'], 3: ['11110', '00001', '00001', '01110', '00001', '00001', '11110'], 4: ['00010', '00110', '01010', '10010', '11111', '00010', '00010'], 5: ['11111', '10000', '11110', '00001', '00001', '10001', '01110'], 6: ['00110', '01000', '10000', '11110', '10001', '10001', '01110'], 7: ['11111', '00001', '00010', '00100', '01000', '01000', '01000'], 8: ['01110', '10001', '10001', '01110', '10001', '10001', '01110'], 9: ['01110', '10001', '10001', '01111', '00001', '00010', '01100'] };
  T.overlay = (d, c) => {
    const code = String(d.code), H = 9, W = code.length * 7 + 1, cells = new Set(), R = rng(d.seed || 5);
    code.split('').forEach((ch, n) => (F57[ch] || []).forEach((row, y) => row.split('').forEach((v, x) => { if (v === '1') cells.add(`${1 + n * 7 + x},${y + 1}`); })));
    const all = []; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) all.push(`${x},${y}`);
    const A1 = new Set(), B1 = new Set();
    cells.forEach((k) => (R() < 0.5 ? A1 : B1).add(k));
    const near = (k) => { const [x, y] = k.split(',').map(Number); return [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => cells.has(`${x + a},${y + b}`)); };
    all.forEach((k) => { if (!cells.has(k) && !near(k) && R() < 0.16) (R() < 0.5 ? A1 : B1).add(k); }); // nedidelis triukšmas – kad atskirai skaičių nesimatytų
    const grid = (S, side) => `<div class="ov"><div class="ovh">${esc(d.labels ? d.labels[side] : (side ? 'B' : 'A'))}</div><div class="ovg" style="grid-template-columns:repeat(${W},1fr)">${all.map((k) => `<i${S.has(k) ? ' class="on"' : ''}></i>`).join('')}</div><div class="ovm"><b>+</b><b>+</b></div></div>`;
    if (d._alt) { const U = new Set([...A1, ...B1]); return `<h1>${esc(d.title)}</h1><div class="sub">Abu lapai sudėti vienas ant kito</div>${grid(U, 0)}`; }
    return `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}${grid(A1, 0)}${grid(B1, 1)}
      <p class="tnote">${fmt(d.note || '✂ Iškirpkite abu langelius, sudėkite vieną ant kito (pliusų žymės sutampa) ir peršvieskite prieš langą ar ekraną. Kur taškai susijungia – skaitykite.')}</p>`;
  };
  T.grille = (d, c) => { const g = gridFor(d); return `<h1>${esc(d.title || 'Trafaretas')}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}
    <div class="gr" style="--mm:${g.mm}mm;--cols:${g.cols}">${marks4}<div class="wgg">${g.cells.map((x, i) => `<span${g.holes.includes(i) ? ' class="h"' : ''}></span>`).join('')}</div></div>
    <p class="tnote">${fmt(d.note || '✂ Kirpkite tik išilgai punktyro. Juodus langelius išpjaukite (pvz., nagų žirklutėmis arba peiliuku). Kampų žymes sulygiuokite su lentelės kampų žymėmis.')}</p>`; };
  // Dėlionė: tikros dėlionės formos gabalėliai (iškyšos ir įdubos), sumaišyti ir išbarstyti lape.
  // Kiekvienas gabalėlis – SVG iškarpa su punktyru kirpimui.
  const JT = [[0.30, 0, 0.42, 0.02, 0.40, 0.10], [0.38, 0.18, 0.45, 0.25, 0.50, 0.25], [0.55, 0.25, 0.62, 0.18, 0.60, 0.10], [0.58, 0.02, 0.70, 0, 1, 0]];
  function jEdge(ax, ay, bx, by, sg, wob) {
    const dx = bx - ax, dy = by - ay, nx = -dy, ny = dx;
    return JT.map((seg, si) => { const o = []; for (let q = 0; q < 6; q += 2) { const u = seg[q] + (si === 3 && q === 4 ? 0 : wob), v = seg[q + 1] * sg; o.push([ax + dx * u + nx * v, ay + dy * u + ny * v]); } return o; });
  }
  const rev = (E, ax, ay) => { const pts = [[ax, ay]]; E.forEach((c) => c.forEach((p) => pts.push(p))); const r = pts.reverse(); const o = []; for (let i = 1; i + 2 < r.length + 1; i += 3) o.push([r[i], r[i + 1], r[i + 2]]); return o; };
  T.jigsaw = (d) => {
    const cols = d.cols || 3, rows = d.rows || 2, W = d.wmm || 180, H = W * (d.ratio || 9 / 16), cw = W / cols, ch = H / rows, R = rng(d.seed);
    const src = `${ART.base}img/${G.PRINT ? 'print/' : ''}s/${d.img}.${G.PRINT ? 'png' : 'webp'}`;
    const sg = () => (R() < 0.5 ? 1 : -1), wb = () => (R() - 0.5) * 0.08;
    const hE = [], vE = []; // hE[r][k] – kraštas tarp eilučių r-1 ir r; vE[r][k] – tarp stulpelių k-1 ir k
    for (let r = 1; r < rows; r++) { hE[r] = []; for (let k = 0; k < cols; k++) hE[r][k] = jEdge(k * cw, r * ch, (k + 1) * cw, r * ch, sg(), wb()); }
    for (let r = 0; r < rows; r++) { vE[r] = []; for (let k = 1; k < cols; k++) vE[r][k] = jEdge(k * cw, r * ch, k * cw, (r + 1) * ch, sg(), wb()); }
    const C = (segs) => segs.map((c) => `C${c.map((p) => p[0].toFixed(2) + ' ' + p[1].toFixed(2)).join(' ')}`).join('');
    const piece = (r, k) => {
      const x0 = k * cw, y0 = r * ch, x1 = x0 + cw, y1 = y0 + ch;
      let p = `M${x0} ${y0}`;
      p += r ? C(hE[r][k]) : `L${x1} ${y0}`;
      p += k < cols - 1 ? C(vE[r][k + 1]) : `L${x1} ${y1}`;
      p += r < rows - 1 ? C(rev(hE[r + 1][k], x0, y1)) : `L${x0} ${y1}`;
      p += k ? C(rev(vE[r][k], x0, y0)) : `L${x0} ${y0}`;
      return p + 'Z';
    };
    const mk = (d.marks || []).map((m) => `<text x="${(m.x / 100 * W).toFixed(1)}" y="${(m.y / 100 * H + (m.size || 6) * 0.85).toFixed(1)}" font-size="${m.size || 6}" fill="${m.color || '#111'}" class="jtx"${m.r ? ` transform="rotate(${m.r} ${(m.x / 100 * W).toFixed(1)} ${(m.y / 100 * H).toFixed(1)})"` : ''}>${esc(m.text)}</text>`).join('');
    const pad = Math.max(cw, ch) * 0.27, gx = cw + pad * 2 + 3, gy = ch + pad * 2 + 3;
    const ord = [...Array(cols * rows).keys()].sort(() => R() - 0.5);
    let lc = d.layCols || cols, bestK = 0;
    if (!d.layCols) for (let c2 = 1; c2 <= ord.length; c2++) { const kk = Math.min(1, (d.areaW || 186) / (c2 * gx), (d.areaH || 225) / (Math.ceil(ord.length / c2) * gy)); if (kk > bestK + 1e-6) { bestK = kk; lc = c2; } }
    const lr = Math.ceil(ord.length / lc);
    const id = 'j' + (d.seed || 7) + '_' + (d.img || '').replace(/\W/g, '');
    const defs = []; const body = ord.map((n, slot) => {
      const r = Math.floor(n / cols), k = n % cols, path = piece(r, k);
      const ox = (slot % lc) * gx + pad + 2 - k * cw, oy = Math.floor(slot / lc) * gy + pad + 2 - r * ch;
      const rot = d.rot && R() < 0.4 ? 180 : 0; const cx = k * cw + cw / 2, cy = r * ch + ch / 2;
      defs.push(`<clipPath id="${id}_${n}"><path d="${path}"/></clipPath>`);
      return `<g transform="translate(${ox.toFixed(2)} ${oy.toFixed(2)})${rot ? ` rotate(180 ${cx.toFixed(2)} ${cy.toFixed(2)})` : ''}"><g clip-path="url(#${id}_${n})"><image href="${src}" x="0" y="0" width="${W}" height="${H}" preserveAspectRatio="none" style="image-rendering:pixelated"/>${mk}</g><path d="${path}" fill="none" stroke="#555" stroke-width="0.35" stroke-dasharray="1.6 1.1"/></g>`;
    }).join('');
    const SW = lc * gx, SH = lr * gy, k = Math.min(1, (d.areaW || 186) / SW, (d.areaH || 215) / SH);
    return `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}<svg class="jsv" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${SW.toFixed(1)} ${SH.toFixed(1)}" style="width:${(SW * k).toFixed(1)}mm;height:${(SH * k).toFixed(1)}mm"><defs>${defs.join('')}</defs>${body}</svg><p class="tnote">${fmt(d.note || '✂ Iškirpkite gabalėlius išilgai punktyro ir sudėliokite nuotrauką.')}</p>`;
  };

  // Suplėšyta nuotrauka: netaisyklingos skiautės (sugeneruotos tools/torn.py), išbarstytos ir pasuktos.
  T.tornphoto = (d, c) => {
    const key = d.key || `${c ? c.id : 'x'}_${d.img}`; const M = (window.TORN || {})[key];
    const head = `<h1>${esc(d.title)}</h1>${d.sub ? `<div class="sub">${esc(d.sub)}</div>` : ''}`;
    if (!M) return head + `<p class="tnote">(Skiautės dar nesugeneruotos: python3 tools/torn.py)</p>`;
    const R = rng(d.seed || 7), mm = d.mm || (M.pieces.length > 6 ? 128 : 150), k = mm / M.w, AW = d.areaW || 186, gap = 5;
    const ps = M.pieces.map((p) => ({ p, w: p.w * k, h: p.h * k, r: (R() - 0.5) * 36 })).sort(() => R() - 0.5);
    let x = 0, y = 0, rowH = 0; const placed = [];
    for (const q of ps) {
      const a = Math.abs(q.r) * Math.PI / 180, bw = q.w * Math.cos(a) + q.h * Math.sin(a), bh = q.w * Math.sin(a) + q.h * Math.cos(a);
      if (x + bw > AW && x > 0) { x = 0; y += rowH + gap; rowH = 0; }
      placed.push({ q, x: x + (bw - q.w) / 2 + R() * 3, y: y + (bh - q.h) / 2 + R() * 3 }); x += bw + gap; rowH = Math.max(rowH, bh);
    }
    const H = y + rowH;
    return head + `<div class="tornw" style="width:${AW}mm;height:${H.toFixed(1)}mm">${placed.map((o) => `<img src="${ART.base}img/torn/${o.q.p.f}" alt="" style="left:${o.x.toFixed(1)}mm;top:${o.y.toFixed(1)}mm;width:${o.q.w.toFixed(1)}mm;height:${o.q.h.toFixed(1)}mm;transform:rotate(${o.q.r.toFixed(1)}deg)">`).join('')}</div><p class="tnote">${fmt(d.note || '✂ Iškirpkite skiautes išilgai pilkos linijos ir sudėkite į vientisą nuotrauką.')}</p>`;
  };
  T.qr = (d, c) => {
    const url = `${(G.GAME.config && G.GAME.config.url) || 'https://d.pivor.lt'}/m?k=${encodeURIComponent(d.key)}`;
    return `<div class="qrdoc"><div class="qrc">${G.QR ? G.QR.svg(url, 132, '#1f1b16') : ''}</div><div class="qri"><div class="qrl">Skaitmeninis įkaltis${d.n ? ' Nr. ' + esc(d.n) : ''}</div><b>${esc(d.title)}</b><p>${fmt(d.cap || '')}</p><p class="qrh">Nuskenuokite telefono kamera. Pirmą kartą įveskite tą patį PIN.</p></div></div>`;
  };
  D.block = function (d, c) {
    const f = T[d.t]; if (!f) return `Nežinomas dokumentas: ${esc(d.t)}`;
    const marg = (d.marg || []).map((m) => `<div class="marg hand" style="left:${m[0]}px;top:${m[1]}px;transform:rotate(${m[3] || -4}deg)">${fmt(m[2])}</div>`).join('');
    // sezono ženklas „trys rievės“: trys lankai su įpjova, lyg tušinuku ar antspaudu (d.symAt = [x %, y %, dydis mm, posūkis])
    const sa = d.symAt || [88, 86, 11, -12];
    const sym = d.sym ? `<svg class="sym3" viewBox="-12 -12 24 24" style="left:${sa[0]}%;top:${sa[1]}%;width:${sa[2]}mm;height:${sa[2]}mm;transform:rotate(${sa[3]}deg)"><g fill="none" stroke="${d.symC || 'rgba(40,30,60,.62)'}" stroke-width="1.15" stroke-linecap="round"><path d="M 2.2 -3.1 A 3.8 3.8 0 1 1 -1.3 -3.6"/><path d="M 3.6 -6.1 A 7 7 0 1 1 -2.4 -6.6"/><path d="M 5 -9.1 A 10.3 10.3 0 1 1 -3.4 -9.7"/><path d="M 0.4 -1.2 L 1.6 -10.8"/></g></svg>` : '';
    return f(d, c) + marg + sym;
  };
  // ar dokumentą galima dėti viename lape su kitu (absoliučiai išdėstyti ir su paraštės pastabomis – ne)
  D.packable = (d) => !d.marg && !['letter', 'news', 'ledger', 'poster', 'wordgrid', 'grille', 'jigsaw', 'tornphoto', 'strips', 'foldin', 'carbon', 'wheel', 'overlay'].includes(d.t);
  D.envBand = (e, c, sheets) => `<div class="envband"><b>${esc(e.id)}</b><span>${esc(e.title)} · ${sheets} lap.</span>Neatplėšti, kol žaidimas nenurodys</div>`;
  D.sheet = function (blocks, c, foot2, cls) {
    return `<div class="page${G.PRINT ? ' pr' : ''}${blocks.length > 1 ? ' multi' : ''} ${cls || ''}">${blocks.join('')}${foot(c, { env: foot2 || '' })}</div>`;
  };
  D.page = function (d, c, extra) {
    if (!T[d.t]) return `<div class="page">Nežinomas dokumentas: ${esc(d.t)}</div>`;
    return `<div class="page${G.PRINT ? ' pr' : ''} dt-${d.t}${d.bg ? ' bg-' + d.bg : ''}">${D.block(d, c)}${foot(c, { env: extra || d.envLabel || '' })}</div>`;
  };
  // voko viršelis: pirmas voko lapas, kad spausdinant ir atidarius PDF nesimatytų medžiagos (be voko pavadinimo – jis gali išduoti siužetą)
  D.cover = function (e, c, sheets) {
    const byla = c.test ? 'Bandomoji byla' : 'Byla Nr. ' + c.num;
    return `<div class="page${G.PRINT ? ' pr' : ''} dt-cover"><div class="cvbox">
      <div class="cvhead"><div class="emb">${emblem()}</div><div><b>Kauno kriminalinė policija</b><span>Tyrimų archyvas · ${esc(byla)} · ${esc(c.caseNo)}</span></div></div>
      <div class="cvc">${e.in ? 'Vokelis' : 'Vokas'}</div><div class="cvn">${esc(e.id)}</div>
      <div class="cvst rstamp"><b>Neatplėšti</b>kol žaidimas nenurodys</div>
      <div class="cvs">${e.in
        ? `Po šiuo viršeliu – <b>${sheets} lap.</b> Nežiūrėdami sulenkite viršelį kartu su jais per pusę taip, kad šis užrašas liktų išorėje, užklijuokite kraštus lipnia juostele ir įdėkite <b>į voką „${esc(e.in)}“</b>.`
        : `Po šiuo viršeliu – <b>${sheets} lap.</b> medžiagos.<br>Viršelį su po juo einančiais lapais dėkite į voką „${esc(e.id)}“ – viršelis turi būti pirmas.`}</div>
    </div>${foot(c, { env: (e.in ? 'Vokelis ' : 'Vokas ') + e.id + ' · viršelis' })}</div>`;
  };
  G.DOCS = D;
})(window);
