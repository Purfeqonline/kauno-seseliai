/* KAUNO ŠEŠĖLIAI — žaidimo variklis. Valdymas: pelytė / Magic Remote pultelis / rodyklės + OK. */
(function () {
  'use strict';
  const GAME = window.GAME;
  const ART = window.ART;
  const DOCS = window.DOCS;
  const stage = document.getElementById('stage');
  const KEY = 'kaunoSeseliai_v1';
  let S, CUR = null, CS = null;
  let view = 'byla', sub = null; // sub: {type:'loc'|'talk', id}
  let dlg = null; // apklausos būsena
  let pendingEnv = [], toastQ = [];
  let typing = null;

  /* ---------- pagalbinės ---------- */
  const SND = { play(n, o) { try { if (window.AUDIO) window.AUDIO.sfx(n, o); } catch (e) { /* be garso */ } } };
  // Muzika ir aplinkos garsai pagal tai, kas rodoma ekrane
  // Garsas: vietose – tik aplinka ir patalpos akustika (be pastovios muzikos), komisariate – labai tyli muzika ir šurmulys.
  // Garsas: vietose – aplinka, patalpos akustika, retkarčiais atsitiktiniai garsai ir tyliai atsirandanti muzika;
  // komisariate – tyli muzika su pertraukomis ir šurmulys. Ilgai skaitant dokumentus garsas nesikartoja monotoniškai.
  const EVS = {
    hq: ['ev_phone', 'ev_darbas', 'ev_radiator', 'ev_cough', 'ev_door2', 'ev_trolley', 'ev_siren', 'ev_car', 'ev_trolley2', 'ev_soboras'],
    office: ['ev_phone', 'ev_darbas', 'ev_radiator', 'ev_door2', 'ev_car', 'ev_trolley'],
    notary: ['ev_radiator', 'ev_creak', 'ev_car', 'ev_soboras', 'ev_trolley2', 'ev_busker', 'ev_pigeons'],
    flat: ['ev_radiator', 'ev_creak', 'ev_glass', 'ev_trolley', 'ev_car', 'ev_dog', 'ev_bells', 'ev_neighbors', 'ev_tv', 'ev_lift'],
    hall: ['ev_door2', 'ev_creak', 'ev_cough', 'ev_radiator'], backstage: ['ev_door2', 'ev_creak', 'ev_cough'], lobby: ['ev_glass', 'ev_door2', 'ev_trolley2', 'ev_car', 'ev_busker'], cafe: ['ev_glass', 'ev_trolley2', 'ev_car', 'ev_busker', 'ev_soboras'],
    archive: ['ev_creak', 'ev_radiator', 'ev_door2', 'ev_darbas'], basement: ['ev_drip', 'ev_creak', 'ev_radiator'],
    yard: ['ev_dog', 'ev_crow', 'ev_wind', 'ev_car', 'ev_siren', 'ev_soboras', 'ev_trolley2', 'ev_pigeons'], garden: ['ev_crow', 'ev_dog', 'ev_wind', 'ev_bells'], ruins: ['ev_crow', 'ev_wind', 'ev_creak', 'ev_siren', 'ev_bells'],
    lake: ['ev_ice', 'ev_crow', 'ev_wind', 'ev_gulls', 'ev_bells'], gas: ['ev_car', 'ev_wind', 'ev_siren'], dealer: ['ev_car', 'ev_wind', 'ev_dog'], rain: ['ev_car', 'ev_siren', 'ev_trolley2'],
  };
  const evFor = (amb) => { const L = [...new Set((amb || []).flatMap((a) => EVS[a] || []))], i = Math.floor(Math.random() * L.length); return L.slice(i).concat(L.slice(0, i)); }; // pirmasis – atsitiktinis: telefonas nebeskamba kaskart įėjus
  let moodT = null;
  // muzika ne visą laiką: groja, nutyla, po kurio laiko grįžta (kitas kūrinys)
  function mood(pool, rel, on0) {
    clearTimeout(moodT);
    let on = on0;
    const step = () => {
      on = !on;
      try { window.AUDIO.music(on ? pick(pool) : null, rel); } catch (e) { /* */ }
      moodT = setTimeout(step, on ? 70000 + Math.random() * 60000 : 45000 + Math.random() * 75000);
    };
    if (on0) { try { window.AUDIO.music(pick(pool), rel); } catch (e) { /* */ } } else { try { window.AUDIO.music(null); } catch (e) { /* */ } }
    moodT = setTimeout(step, on0 ? 80000 + Math.random() * 40000 : 50000 + Math.random() * 60000);
  }
  // oro garsai: lietus, vėjas, pūga, atodrėkis – pagal tą akimirką esantį orą; viduje – tyliau, rūsyje – negirdėti
  const WXAMB = { rain: ['rain'], sleet: ['rain*0.55', 'thaw*0.6'], blizzard: ['blizzard'], drift: ['wind'], snow: ['wind*0.45'], flurry: ['wind*0.3'] };
  function wxAmb(room) {
    try {
      if (!CUR || !CS || !clk() || room === 'basement') return [];
      const w = wxAt(now()); const L = w.s === 'atodrėkis' ? ['thaw'] : (WXAMB[w.k] || []);
      const k = room === 'out' ? 1 : room === 'car' ? 0.5 : room === 'none' ? 0.8 : 0.3;
      return L.map((x) => { const [n, v] = x.split('*'); const g = Math.round((parseFloat(v) || 1) * k * 100) / 100; return g >= 0.15 ? (g === 1 ? n : n + '*' + g) : null; }).filter(Boolean);
    } catch (e) { return []; }
  }
  // ---- komisariato radijas: viskas iš tools/prompts/radijas.py. Kas jau girdėta, kartojama tik tada, kai baigiasi nauji įrašai (S.rdSeen – per visą sezoną) ----
  const rdHere = (l) => !!(l && l.id === 'hq' && S.radio !== false && GAME.radio);
  let rdQ = [], rdNow = null, rdN = 0;
  function rdOk(c) {
    if (!c) return true; const t = CS && clk() ? now() : 720, h = Math.floor((t % 1440) / 60);
    if (c.c && !(CUR && c.c.includes(+CUR.id.slice(1)))) return false;
    if (c.d != null && Math.floor(t / 1440) !== c.d) return false;
    if (c.h && !((h >= c.h[0] && h < c.h[1]) || (h + 24 >= c.h[0] && h + 24 < c.h[1]))) return false;
    if (c.w && !c.w.includes(wxAt(t).s)) return false;
    return true;
  }
  function rdPick(keys) {
    if (!keys.length) return null; S.rdSeen = S.rdSeen || [];
    let un = keys.filter((k) => !S.rdSeen.includes(k));
    if (!un.length) { const old = S.rdSeen.filter((k) => keys.includes(k)); const drop = old.slice(0, Math.ceil(old.length / 2)); S.rdSeen = S.rdSeen.filter((k) => !drop.includes(k)); un = drop; } // išgirsta viskas – grįžta seniausiai girdėti
    const k = un[Math.floor(Math.random() * un.length)]; S.rdSeen = S.rdSeen.filter((x) => x !== k).concat(k); return k;
  }
  function rdNext() {
    const G = GAME.radio, T = G.talk; let k = rdQ.shift(), song = false; const last = rdNow && rdNow.k;
    if (!k) {
      const talk = Object.keys(T).filter((x) => rdOk(T[x][2]) && x[0] !== (last || '-')[0]);
      const sng = (f) => { song = true; return rdPick(Object.keys(G.songs).filter((x) => (!f || G.songs[x] === f) && !(last && G.songs[last] === G.songs[x]))); };
      if (!last) k = Math.random() < 0.6 ? sng() : rdPick(talk); // įėjus radijas jau groja – dažnai nuo dainos vidurio
      else if (last === 'g06') k = sng(2);
      else if (last[0] === 'g' || last === 'd02' || last === 'd04' || last === 'd08' || rdN >= 2 + Math.floor(Math.random() * 2)) k = sng();
      else { const own = talk.filter((x) => 'wk'.includes(x[0]) && !(S.rdSeen || []).includes(x)); k = rdPick(own.length && Math.random() < 0.4 ? own : rdN ? talk.filter((x) => x[0] !== 's') : talk); }
    }
    if (!k) return null;
    const isSong = !!G.songs[k]; rdN = isSong ? 0 : rdN + 1; const first = !last;
    rdNow = { k, t: isSong ? '' : (T[k] || [])[1] || '' }; save();
    const m = document.getElementById('mono'); if (m && m.dataset.rd) rdText();
    return { n: T[k] ? 'rx_' + k : k, at: isSong && first && song ? 6 + Math.random() * 24 : 0 };
  }
  function rdText() { const tx = document.getElementById('monotx'); if (!tx || (rdNow && rdNow.k.startsWith('rd_'))) return; if (typing) finishTyping(); tx.textContent = S.radio === false ? 'Radijas tyli.' : rdNow && rdNow.t ? `„${rdNow.t}“` : '♪ Radijas groja muziką.'; }
  const rdBtns = () => (S.radio === false ? '<div class="row"><button class="btn sm ghost" data-a="rdOn">Įjungti radiją</button></div>' : `<div class="row"><button class="btn sm ghost" data-a="rdSkip">Sukti toliau</button><button class="btn sm ghost" data-a="rdLoud">${S.rdLoud ? 'Tyliau' : 'Garsiau'}</button><button class="btn sm ghost" data-a="rdOff">Išjungti</button></div>`);
  function rdPanel(text) { mono(text || (S.radio === false ? 'Radijas tyli.' : rdNow && rdNow.t ? `„${rdNow.t}“` : '♪ Radijas groja muziką.'), rdBtns(), '', null); const m = document.getElementById('mono'); if (m) m.dataset.rd = '1'; }
  const AUD = {
    last: null,
    set(music, amb, room, o) { o = o || {}; if (CUR && CS && clk()) amb = (amb || []).filter((a) => a !== 'rain').concat(o.ev && !o.ev.length ? [] : wxAmb(room)); if (music !== undefined && !o.mood) { clearTimeout(moodT); AUD.last = null; } try { if (window.AUDIO) { if (music !== undefined) window.AUDIO.music(music, o.rel); window.AUDIO.amb(amb || [], { swell: o.swell }); window.AUDIO.room(room || 'none'); if (window.AUDIO.events) window.AUDIO.events(o.ev || evFor(amb)); if (window.AUDIO.radio) window.AUDIO.radio(o.radio ? rdNext : null, S.rdLoud ? 0.85 : 0.42); } } catch (e) { /* be garso */ } },
    scene() {
      if (!CUR) return;
      const where = (k) => { const sw = AUD.last !== k; AUD.last = k; return sw; };
      if (sub && sub.type === 'talk') { const l = sub.loc && CUR._l[sub.loc]; where(l ? 'l:' + l.id : 'hub'); if (rdHere(l)) return AUD.set(undefined, ['hq*0.35'], 'office', { radio: 1 }); return AUD.set(undefined, l ? (l.amb || []) : ['hq'], l ? l.room : 'office'); }
      if (sub && sub.type === 'loc') { const l = CUR._l[sub.id]; const sw = where('l:' + l.id); if (rdHere(l)) { clearTimeout(moodT); AUD.set(null, ['hq*0.35'], 'office', { radio: 1, mood: 1 }); return; } AUD.set(undefined, l.amb || [], l.room || 'room', { swell: sw, ev: l.id === 'hq' ? undefined : ((GAME.assets || {}).ev || {})[CUR.id + '.' + l.id] }); if (sw) mood([l.music || 'investigate'], 0.32, false); return; }
      if (view === 'accuse') { const r = AUD.set('accuse', [], 'none', { ev: [] }); AUD.last = 'acc'; return r; }
      if (view === 'map' && !sub && (DAL()[CS.msec] || CS.msec === 'M')) { const sw = where('hub'); AUD.set(undefined, [(DAL()[CS.msec] || [0, 0, 'yard'])[2]], 'out', { swell: sw, ev: [] }); if (sw) mood(['hub', 'hub', 'investigate'], 0.3, true); return; }
      const sw = where('hub'); AUD.set(undefined, ['hq'], 'office', { swell: sw }); if (sw) mood(['hub', 'hub', 'investigate'], 0.3, true);
    },
  };
  const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const fmt = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>').replace(/\n/g, '<br>');
  const plain = (s) => String(s || '').replace(/\*\*(.+?)\*\*/g, '$1').replace(/\*(.+?)\*/g, '$1');
  const has = (f) => !!CS.flags[f];
  function cond(c) {
    if (!c) return true;
    const arr = Array.isArray(c) ? c : [c];
    return arr.every((t) => t.split('|').some((x) => {
      const sy = /^(!?)sym>=(\d+)$/.exec(x); // sym>=5 – pažymėta sezono keistenybių
      if (sy) { const ok = Object.keys(S.syms || {}).length >= +sy[2]; return sy[1] ? !ok : ok; }
      const xc = /^(!?)(c\d):(.+)$/.exec(x); // c1:p_coop – pasirinkimas ankstesnėje byloje
      if (xc) { const v = !!(((S.cases[xc[2]] || {}).flags || {})[xc[3]]); return xc[1] ? !v : v; }
      const m = /^(t|w|l)(>=|<|=)(.+)$/.exec(x); // t>=21:30, t<1/07:00, w=sninga, l=naktis
      if (m) { if (m[1] === 't') { const a = now(), b = hm(m[3]); return m[2] === '>=' ? a >= b : m[2] === '<' ? a < b : a === b; } const v = m[1] === 'w' ? wxAt(now()).s : lightAt(now()); return m[2] === '=' ? v === m[3] : v !== m[3]; }
      return x[0] === '!' ? !CS.flags[x.slice(1)] : !!CS.flags[x];
    }));
  }
  if (GAME.applyPlus) GAME.applyPlus();
  for (const c of GAME.cases) for (const l of c.locations) if (l.id === 'hq') l.free = true; // į komisariatą (terminalą) visada galima užsukti neprarandant laiko
  // daiktų ikonos pagal 1994 m. (tik ekrane; bylų duomenys nesikeičia)
  { const IC = { c0: { lekste: 'lekste', sakute: 'sakute', tortas: 'tortas', saga: 'saga' },
      c1: { foto13: 'foto13', kvepalai: 'kvepalai', rastelis: 'rastelis', sms: 'atsakiklis', rasosvideo: 'kasete', salikas: 'scarfb', kadrai: 'vhs', foto: 'fotografo' },
      c2: { polaroidas: 'polaroidas', uzrasai: 'uzrasai', segtukas: 'segtukas', sedyne: 'sedyne', telefonas: 'diplomatas', gpszurnalas: 'racija', taksi: 'taksi', kopijos: 'kopijos', karinosfoto: 'karina', puodelis: 'puodelis' },
      c3: { seimosfoto: 'seimosfoto', zidinys: 'kraujas', vezes: 'vezes', sutartis: 'sutartis', kvitas3: 'degaline', lapelis118: 'lapelis', degalinekadrai: 'vhs' },
      c4: { knygele: 'knygele', draudimas: 'polisas', saskaita: 'saskaita', kadrai4: 'vhs', usb: 'kasete', norkus_id: 'pazymejimas', koloka: 'kopijos', kuprine: 'kuprine' } };
    GAME.cases.forEach((c) => { const m = IC[c.id] || {}; for (const k in m) if (c.items[k]) c.items[k].i = m[k]; }); }
  let fresh = false; // naršyklėje progreso nebuvo – gal yra kopija serveryje
  function load() {
    try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) { S = null; }
    if (!S || !S.cases) fresh = true;
    if (!S || !S.cases) S = { unlocked: ['c0', 'c1'], solved: {}, cases: {}, speed: 1, pin: false };
    if (!Array.isArray(S.unlocked)) S.unlocked = ['c0', 'c1']; if (!S.solved) S.solved = {}; // sugadintas išsaugojimas neturi užrakinti žaidimo
    if (!S.unlocked.includes('c0')) S.unlocked.unshift('c0');
    if (!S.vol) S.vol = { music: 6, sfx: 8, amb: 6 };
    if (S.vol.voice == null) S.vol.voice = 8;
    if (S.travel == null) S.travel = true;
    S.players = 1; // žaidimas dviese pašalintas – tariamės patys
    if (!S.names) S.names = ['Benas', 'Partnerė'];
    try { if (window.AUDIO) window.AUDIO.setVol({ music: S.vol.music / 10, sfx: S.vol.sfx / 10, amb: S.vol.amb / 10 }); } catch (e) { /* be garso */ }
  }
  function save() { if (CS) CS.tp = Date.now(); try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* TV be saugyklos */ } cloudLater(); }

  /* ---------- atsarginė progreso kopija serveryje (api/progresas) ----------
     Televizoriaus naršyklė gali išsivalyti; kopija išsiunčiama ne dažniau kaip kas 25 s ir vakaro pabaigoje. */
  const CLOUD = { t: null, last: 0, state: '', off: false };
  const devId = () => { let d = null; try { d = localStorage.getItem('ks_dev'); if (!d) { d = Math.random().toString(36).slice(2, 10); localStorage.setItem('ks_dev', d); } } catch (e) { /* */ } return d; };
  const progOf = (x) => Object.values((x || {}).cases || {}).reduce((a, c) => a + Object.keys((c || {}).flags || {}).length, 0) + Object.keys((x || {}).solved || {}).length * 1000;
  function cloudLater() { if (CLOUD.off || CLOUD.t || !progOf(S)) return; CLOUD.t = setTimeout(() => { CLOUD.t = null; cloudNow(); }, 25000); }
  function cloudNow() {
    if (CLOUD.off || !progOf(S)) return Promise.resolve(false);
    if (CLOUD.t) { clearTimeout(CLOUD.t); CLOUD.t = null; }
    const dev = devId(); if (!dev) return Promise.resolve(false);
    return fetch('api/progresas', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ dev, prog: progOf(S), label: /Web0S|webOS|Tizen|SMART-TV/i.test(navigator.userAgent) ? 'Televizorius' : /iPhone|Android/i.test(navigator.userAgent) ? 'Telefonas' : 'Kompiuteris', data: S }) })
      .then((r) => { if (r.ok) { CLOUD.last = Date.now(); CLOUD.state = 'ok'; return true; } if (r.status === 503 || r.status === 404) { CLOUD.off = true; CLOUD.state = 'none'; } else CLOUD.state = 'err'; return false; }, () => { CLOUD.state = 'err'; return false; });
  }
  const cloudText = () => (CLOUD.state === 'ok' ? 'išsaugota serveryje ' + new Date(CLOUD.last).toTimeString().slice(0, 5) + ' ✓' : CLOUD.state === 'none' ? 'serverio saugykla neprijungta – progresas tik šioje naršyklėje' : CLOUD.state === 'err' ? 'šį kartą nepavyko, bandysiu vėl' : 'dar nesiųsta');
  function cloudFind(auto) {
    return fetch('api/progresas').then((r) => (r.ok ? r.json() : null)).then((j) => {
      const L = ((j && j.items) || []).filter((x) => x.prog > 0).sort((a, b) => b.ts - a.ts);
      if (!L.length) { if (!auto) toast('note', j ? 'Atsarginių kopijų dar nėra.' : 'Atsarginių kopijų saugykla nepasiekiama.'); return; }
      if (auto && !stage.querySelector('.title-box')) return;
      const when = (t) => { const d = new Date(t); return `${pad2(d.getMonth() + 1)}-${pad2(d.getDate())} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`; };
      modal(`<div class="mbox" style="width:1100px"><h3>${auto ? 'Radau jūsų tyrimą' : 'Atkurti iš kopijos'}</h3><p>${auto ? 'Šioje naršyklėje progreso nėra, bet serveryje yra atsarginė kopija. Tęsti nuo jos?' : 'Dabartinis progresas šioje naršyklėje bus pakeistas pasirinkta kopija.'}</p>
        <div style="display:flex;flex-direction:column;gap:14px">${L.slice(0, 4).map((x, i) => `<button class="btn ${i ? '' : 'pri'}" data-a="cloudUse" data-v="${esc(x.dev)}" ${i ? '' : 'data-first="1"'}>${esc(x.label || 'Įrenginys')}${/:senas$/.test(x.dev) ? ' (ankstesnė)' : ''} · ${when(x.ts)}${x.info ? ' · ' + esc(x.info) : ''}</button>`).join('')}</div>
        <div class="row end"><button class="btn" data-a="closeModal">${auto ? 'Pradėti iš naujo' : 'Atšaukti'}</button></div></div>`);
    }, () => { if (!auto) toast('note', 'Nepavyko susisiekti su serveriu.'); });
  }
  function cloudUse(dev) {
    fetch('api/progresas?dev=' + encodeURIComponent(dev)).then((r) => r.json()).then((j) => {
      if (!j || !j.data || !j.data.cases) throw new Error('tuščia kopija');
      try { localStorage.setItem(KEY, JSON.stringify(j.data)); } catch (e) { /* */ }
      load(); fresh = false; CUR = null; CS = null; closeModal(); archive(); toast('note', '<b>Progresas atkurtas.</b> Galite tęsti.');
    }).catch((e) => { logErr('Kopijos atkūrimas: ' + e.message); toast('note', 'Kopijos atkurti nepavyko.'); });
  }
  function fit() {
    const w = window.innerWidth, h = window.innerHeight, k = Math.min(w / 1920, h / 1080);
    stage.style.transform = `scale(${k})`;
    stage.style.left = ((w - 1920 * k) / 2) + 'px';
    stage.style.top = ((h - 1080 * k) / 2) + 'px';
  }
  window.addEventListener('resize', fit);
  /* ---------- visas ekranas: naršyklės adreso juosta dingsta visai, pelytė viršuje jos nebeištraukia ---------- */
  const TVN = /Web0S|webOS|Tizen|SMART-?TV/i.test(navigator.userAgent), FE = document.documentElement, FSR = FE.requestFullscreen || FE.webkitRequestFullscreen;
  const FS = { ok: null, t: 0 }, fsYra = () => document.fullscreenElement || document.webkitFullscreenElement || null, fsNori = () => (S && S.full != null ? S.full : TVN);
  const FSP = 'Ši naršyklė viso ekrano neįjungė. Naršyklės meniu (trys taškai viršuje dešinėje) → <b>Nustatymai</b> → išjunkite <b>„Visada rodyti adreso juostą“</b>.';
  function fsIn(sakyk) {
    if (fsYra()) return; if (!FSR) { FS.ok = false; if (sakyk) toast('tv', FSP); return; }
    if (FS.p) { FS.say = FS.say || sakyk; return; } if (!sakyk && Date.now() - FS.t < 1500) return; FS.t = Date.now(); FS.p = 1; FS.say = sakyk; // jei naršyklė neleidžia – neprašinėjama be paliovos
    const ne = (e) => { FS.p = 0; if (fsYra()) return; FS.ok = false; FS.n = (FS.n || 0) + 1; logErr('Visas ekranas: ' + ((e && e.message) || e)); if (FS.say) toast('tv', FSP); };
    try { const q = FSR.call(FE, { navigationUI: 'hide' }); if (q && q.then) q.then(() => { FS.p = 0; FS.ok = true; FS.n = 0; try { const kb = navigator.keyboard; if (kb && kb.lock) kb.lock(['Escape', 'BrowserBack']).catch(() => {}); } catch (e) { /* be užrakto */ } }, ne); else setTimeout(() => { FS.p = 0; if (fsYra()) FS.ok = true; else ne('neatsako'); }, 700); } catch (e) { ne(e); }
  }
  function fsOut() { try { const q = (document.exitFullscreen || document.webkitExitFullscreen).call(document); if (q && q.catch) q.catch(() => {}); } catch (e) { /* jau išjungta */ } }
  const fsAuto = () => { if (fsNori() && !fsYra() && (FS.n || 0) < 3) fsIn(false); };
  ['fullscreenchange', 'webkitfullscreenchange'].forEach((ev) => document.addEventListener(ev, () => { stage.classList.toggle('fs', !!fsYra()); if (fsYra()) FS.ok = true; fit(); setTimeout(fit, 250); }));

  /* ---------- bylos įkėlimas ---------- */
  function caseById(id) { return GAME.cases.find((c) => c.id === id); }
  function openCase(id) {
    CUR = caseById(id);
    CUR._p = {}; (CUR.people || []).forEach((p) => (CUR._p[p.id] = p));
    CUR._l = {}; (CUR.locations || []).forEach((l) => (CUR._l[l.id] = l));
    if (!S.cases[id]) S.cases[id] = { flags: {}, items: [], facts: [], envAvail: [], msgs: [], hints: 0, tries: 0, codes: [], known: [], locs: [], dots: {}, intro: false };
    CS = S.cases[id]; CS.tp0 = CS.tp || 0; // kada žaista paskutinį kartą
    SES = null;
    // atnaujinus bylą (nauji / pašalinti daiktai, vokai, vietos) senas išsaugojimas neturi lūžti
    try {
      const envIds = (CUR.envelopes || []).map((e) => e.id), msgIds = (CUR.messages || []).map((m) => m.id);
      CS.items = (CS.items || []).filter((k) => CUR.items[k] || (GAME.kit || {})[k]);
      CS.envAvail = (CS.envAvail || []).filter((k) => envIds.includes(k));
      CS.msgs = (CS.msgs || []).filter((k) => msgIds.includes(k));
      CS.known = (CS.known || []).filter((k) => CUR._p[k]);
      CS.locs = (CS.locs || []).filter((k) => CUR._l[k]);
      ['facts', 'codes'].forEach((k) => { if (!Array.isArray(CS[k])) CS[k] = []; });
      if (!CS.flags) CS.flags = {}; if (!CS.dots) CS.dots = {};
      if (CS.last && !CUR._l[CS.last]) CS.last = null;
      if (!CS.svm) { CS.svm = 1; for (const p of CUR.people || []) { const w = CS.known.includes(p.id) && whereIs(p); if (w && has('v:' + w.loc)) CS.flags['sv:' + p.id] = 1; } } // senesni išsaugojimai
      CS.cv = CUR.version || 1;
    } catch (e) { logErr('Išsaugojimo tvarkymas: ' + e.message); }
    for (const [k, it] of Object.entries(GAME.kit || {})) { if (it.minCase && CUR.num < it.minCase) continue; if (!CUR.items[k]) CUR.items[k] = it; if (!CS.items.includes(k)) { CS.items.unshift(k); CS.flags['i:' + k] = 1; } }
    view = 'byla'; sub = null; dlg = null; hold = null; pendingEnv = []; AUD.last = null;
    acc = null; bSel = null; bMsg = ''; termAsk = null; termIn = ''; comboA = null; prP = null; protoOn = false; // kitos bylos pusiau baigtas kaltinimas, lenta ar užklausa čia netinka
    SES = sesNow();
    if (!CS.intro) { if (CUR.num === 1 && !S.film) { S.film = 1; save(); film(() => intro(0)); } else intro(0); } else { const tp = CS.tp0 || 0; hub(); checkTriggers(true); resumeLoc(); if (tp && Date.now() - tp > 3 * 3600e3 && !(S.solved[id] || {}).ok) recapNow(tp); }
  }
  function person(id) { return CUR._p[id] || GAME.cast[id]; }

  /* ---------- pertraukos pasiūlymas: po ~90 žaidimo minučių, tik ramioje vietoje (ne pokalbyje, ne prie voko, ne kaltinant) ---------- */
  const PZ = { t: 0, at: 90, seen: Date.now() };
  ['pointerdown', 'pointermove', 'keydown'].forEach((ev) => window.addEventListener(ev, () => { PZ.seen = Date.now(); }, { passive: true, capture: true }));
  setInterval(() => { if (CUR && !document.hidden && Date.now() - PZ.seen < 25 * 60e3) PZ.t++; budi(); }, 60e3);
  function pauzCheck() {
    if (S.pauze === false || PZ.t < PZ.at || !CUR || !CS || sub || dlg || acc || view === 'accuse' || pendingEnv.length || !stage.querySelector('.hub') || stage.querySelector('.modal') || stage.querySelector('.docv')) return;
    const h = PZ.t >= 150 ? 'daugiau nei dvi valandas' : 'jau pusantros valandos';
    cozy('skaitymas', { h: `<div class="lbl">Pertraukėlė?</div><h3>Tiriate ${h}</h3><p>Dabar ramus metas sustoti: niekas nelaukia ir niekas nepabėgs.</p><p class="dim">Pramankštinkite kojas, užsikaiskite arbatos. Per pertrauką dažnai susidėlioja tai, kas nesidėliojo prie stalo.</p>
      <div class="row end"><button class="btn" data-a="pauzNo">Dar pažaiskime</button><button class="btn" data-a="evening">Baigiam šiandien</button><button class="btn pri" data-a="pauzYes" data-first="1">Darome pertrauką</button></div>` }, 'read');
  }
  function pauzRest() { save(); cozy('skaitymas', { h: `<div class="lbl">Pertrauka</div><h3>Laikas Kaune sustojo</h3><p>Viskas išsaugota. Kai grįšite, tęsime nuo tos pačios vietos.</p><div class="row end"><button class="btn pri" data-a="closeModal" data-first="1">Grįžome ▸</button></div>` }, 'read'); }

  /* ---------- budintis ekranas: kol byla atidaryta, fone sukasi mažas tylus vaizdo įrašas, todėl televizorius neįjungia užsklandos.
     Kai rodomas kitas vaizdo įrašas, šis sustoja (televizorius leidžia tik vieną); po 2 val. be pultelio – irgi, kad ekranas galėtų užmigti. ---------- */
  const BD = { v: null, st: 'dar neįjungtas', wl: null };
  const BUDI = false; // paslėptas vaizdo įrašas kovoja su muzika dėl to paties televizoriaus grotuvo: stringa visas garsas ir pats žaidimas
  function budi() {
    if (!BUDI) { BD.st = 'išjungtas'; return; }
    const other = [...document.querySelectorAll('video')].some((v) => v !== BD.v && !v.paused);
    const want = !document.hidden && !other && Date.now() - PZ.seen < 120 * 60e3 && !!(CUR || stage.querySelector('.diag'));
    if (!want) { if (BD.v && !BD.v.paused) BD.v.pause(); BD.st = other ? 'laukia, kol baigsis vaizdo įrašas' : 'sustabdytas'; return; }
    if (!BD.v) { const v = document.createElement('video'); v.src = 'media/budi.mp4'; v.loop = true; v.muted = true; v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true'); v.tabIndex = -1; v.style.cssText = 'position:fixed;right:0;bottom:0;width:16px;height:9px;opacity:.02;pointer-events:none;z-index:0'; document.body.appendChild(v); BD.v = v; }
    if (BD.v.paused) { const p = BD.v.play(); if (p && p.then) p.then(() => { BD.st = 'veikia ✓'; budiTx(); }, (e) => { BD.st = 'neveikia ✗ ' + ((e && e.name) || ''); budiTx(); }); } else BD.st = 'veikia ✓';
    if (navigator.wakeLock && !BD.wl) navigator.wakeLock.request('screen').then((w) => { BD.wl = w; w.addEventListener('release', () => { BD.wl = null; }); }, () => {});
  }
  function budiTx() { const d = document.getElementById('dbud'); if (d) d.textContent = BD.st; }
  ['pointerdown', 'keydown'].forEach((ev) => window.addEventListener(ev, () => setTimeout(budi, 600), { passive: true }));
  document.addEventListener('visibilitychange', () => setTimeout(budi, 300));
  document.addEventListener('play', (e) => { if (e.target !== BD.v) { if (BD.v && !BD.v.paused) BD.v.pause(); } }, true);
  ['ended', 'pause', 'emptied'].forEach((ev) => document.addEventListener(ev, (e) => { if (e.target !== BD.v) setTimeout(budi, 1500); }, true));

  /* ---------- byla be interneto: visi bylos failai iš anksto sudedami į naršyklės saugyklą (sąrašas – failai.json, atiduoda sw.js) ---------- */
  const SAUGYKLA = false; // žaidimas be interneto išjungtas: televizoriui per sunku
  const DL = { ok: SAUGYKLA && 'caches' in window && 'serviceWorker' in navigator && window.isSecureContext, man: null, have: {}, run: null, err: '' };
  const DLN = 'ks-failai', DLM = '/__maisos';
  const dlGroups = (id) => ['bendra', id, 'rad'];
  const dlList = (id) => (DL.man ? dlGroups(id).flatMap((g) => DL.man.g[g] || []) : []);
  const dlLeft = (id) => dlList(id).filter(([p, h]) => DL.have[p] !== h);
  const dlMB = (id) => Math.round(dlGroups(id).reduce((a, g) => a + ((DL.man.mb || {})[g] || 0), 0));
  const dlUrl = (p) => (p === 'index.html' ? '/' : '/' + p);
  // ankstesnės versijos palikta saugykla ir tarpininkas pašalinami vieną kartą; telefone tarpininkas lieka (reikalingas pranešimams)
  async function dlSalinti() {
    if (SAUGYKLA || /iPhone|iPad|Android.+Mobile/.test(navigator.userAgent) || !('serviceWorker' in navigator)) return;
    try {
      const L = await navigator.serviceWorker.getRegistrations(); if (!L.length) return;
      await Promise.all(L.map((x) => x.unregister()));
      if (window.caches) await Promise.race([caches.delete(DLN), new Promise((ok) => setTimeout(ok, 12000))]);
      if (!sessionStorage.getItem('ks_be_sw')) { sessionStorage.setItem('ks_be_sw', '1'); if (!CUR) location.reload(); }
    } catch (e) { logErr('Saugyklos šalinimas: ' + e.message); }
  }
  async function dlInit() {
    dlSalinti();
    if (!DL.ok) return;
    try {
      navigator.serviceWorker.register('/sw.js', { updateViaCache: 'none' }).catch((e) => { DL.ok = false; logErr('Parsiuntimas: ' + e.message); });
      const c = await caches.open(DLN); const m = await c.match(DLM); DL.have = m ? await m.json() : {};
      const r = await fetch('failai.json', { cache: 'no-store' }); if (!r.ok) throw new Error('HTTP ' + r.status);
      DL.man = await r.json(); await c.put('/failai.json', new Response(JSON.stringify(DL.man)));
      // pasikeitę ar panaikinti failai išmetami, kad televizorius nerodytų senos versijos
      const now0 = {}; Object.values(DL.man.g).forEach((L) => L.forEach(([p, h]) => { now0[p] = h; })); let ch = 0;
      for (const p of Object.keys(DL.have)) if (DL.have[p] !== now0[p]) { await c.delete(dlUrl(p)); delete DL.have[p]; ch++; }
      if (ch) await dlMeta(c); dlTx();
      if (navigator.storage && navigator.storage.persist && Object.keys(DL.have).length) navigator.storage.persist().catch(() => {});
    } catch (e) { try { const c = await caches.open(DLN); const m = await c.match('/failai.json'); if (m) DL.man = await m.json(); } catch (er) { /* */ } dlTx(); }
  }
  const dlMeta = (c) => c.put(DLM, new Response(JSON.stringify(DL.have), { headers: { 'content-type': 'application/json' } }));
  async function dlStart(id, loud) {
    if (!DL.ok || !DL.man) { if (loud) toast('note', DL.ok ? 'Nepavyko susisiekti su serveriu. Pabandykite dar kartą.' : 'Ši naršyklė neleidžia parsisiųsti bylos iš anksto. Žaisti galima, tik reikės interneto.'); return; }
    if (DL.run) { if (loud && DL.run.id !== id) toast('note', 'Palaukite, kol baigsis kita byla.'); if (loud) DL.run.n = 3; return; }
    const L = dlLeft(id); if (!L.length) { if (loud) toast('note', '<b>Byla jau parsiųsta.</b> Internetas nebūtinas.'); return; }
    const all = dlList(id).length; const run = DL.run = { id, all, left: L.length, n: loud ? 3 : 1, bad: 0 }; DL.err = ''; dlTx();
    const c = await caches.open(DLN); let act = 0, k = 0, stop = false;
    await new Promise((done) => {
      const next = () => {
        if (stop || (k >= L.length && !act)) { if (!act) done(); return; }
        if (CUR) { clearTimeout(run.w); run.w = setTimeout(next, 1500); return; } // žaidžiant nesiunčiama: televizoriui per daug darbo, trūkinėja garsas. Tęsiama grįžus į archyvą
        while (act < run.n && k < L.length && !stop) {
          const [p, h] = L[k++]; act++;
          const ac = window.AbortController ? new AbortController() : null, tt = setTimeout(() => ac && ac.abort(), 90000); // pakibęs ryšys neužlaiko viso parsiuntimo
          fetch(dlUrl(p), Object.assign({ cache: 'reload' }, ac ? { signal: ac.signal } : {})).then((x) => { if (!x.ok || x.redirected) throw new Error('HTTP ' + x.status); return c.put(dlUrl(p), x); })
            .then(() => { DL.have[p] = h; }, (e) => { run.bad++; if (/quota/i.test(e.name + e.message)) { stop = true; DL.err = 'vieta'; } else if (run.bad > 12) { stop = true; DL.err = 'ryšys'; } })
            .then(() => { clearTimeout(tt); act--; run.left--; if (run.left % 40 === 0) dlMeta(c).catch(() => {}); if (run.left % 6 === 0) dlTx(); next(); });
        }
      }; next();
    });
    await dlMeta(c).catch(() => {}); DL.run = null; const rest = dlLeft(id).length; dlTx();
    if (!rest) { toast('note', '<b>Byla parsiųsta.</b> Dingus internetui, žaidimas nesustos.'); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); }
    else if (loud) toast('note', DL.err === 'vieta' ? 'Televizoriuje neužteko vietos visai bylai. Žaisti galima, tik reikės interneto.' : 'Parsisiuntė ne viskas. Pabandykite dar kartą.');
    if (rest) logErr(`Parsiuntimas ${id}: liko ${rest} iš ${all}${DL.err ? ' (' + DL.err + ')' : ''}`);
  }
  function dlHtml() {
    if (!DL.ok || !DL.man) return '';
    const L = GAME.cases.filter((c) => S.unlocked.includes(c.id)); const nm = (c) => (c.test ? 'Bandomoji' : 'Nr. ' + c.num);
    return `<span class="dim">Be interneto:</span>${L.map((c) => { const run = DL.run && DL.run.id === c.id, ok = !dlLeft(c.id).length; return `<button class="btn sm ${ok ? 'okb' : ''}" data-a="dlCase" data-v="${c.id}">${esc(nm(c))} · ${ok ? 'parsiųsta ✓' : run ? Math.floor((1 - DL.run.left / DL.run.all) * 100) + ' %' : 'parsisiųsti'}</button>`; }).join('')}`;
  }
  function dlTx() { const d = document.getElementById('dlrow'); if (!d) return; const had = kf && d.contains(kf) ? kf.dataset.v : null; d.innerHTML = dlHtml(); if (had) { const b = d.querySelector(`[data-v="${had}"]`); if (b) setKF(b); } }

  /* ---------- jaukumas: „praeitą vakarą“, skaitymo režimas, vakaro pabaiga ---------- */
  let SES = null; // kas padaryta šį vakarą
  const sesNow = () => ({ facts: CS.facts.length, clues: clueStat().found, envs: CUR.envelopes.filter((e) => has('e:' + e.id)).length });
  const SAY = {
    grizom: ['Na, kur mes sustojome? Atsiverskim užrašus.', 'Kava karšta, lempa dega. Tęskim nuo ten, kur baigėme.', 'Visą naktį apie šitą bylą galvojau. Pažiūrėkim, ką jau turim.'],
    skaitom: ['Skaitykim ramiai. Lapai niekur neskuba.', 'Paduok man tą lapą. Skaitykim kartu, garsiai.', 'Pirmiausia perskaitom viską. Spėliosim paskui.'],
    baigiam: ['Šiandienai užteks. Bylos niekur nepabėgs, o žmonėms reikia miego.', 'Gesinam lempą. Rytoj į viską pažiūrėsim kitom akim.', 'Gerai padirbėjom. Eikim namo, kol dar važiuoja troleibusai.'],
  };
  const sayNext = (k) => { S.say = S.say || {}; const i = (S.say[k] || 0) % SAY[k].length; S.say[k] = i + 1; return SAY[k][i]; };
  const cozy = (img, html, cls) => { const line = html.line; AUD.set('hub', cls === 'eve' ? [] : ['flat*0.6'], 'room', { ev: [] }); AUD.last = 'cozy';
    modal(`<div class="czbg"><img src="${ART.base || ''}img/s/${img}.webp" alt=""><i class="czlamp"></i>${cls === 'read' ? '<i class="steam s1"></i><i class="steam s2"></i>' : ''}</div><div class="czbox">${html.h}</div>`, 'cozy ' + (cls || ''));
    if (cls === 'eve') { const cv = document.createElement('canvas'); cv.width = 960; cv.height = 540; cv.className = 'wx'; cv.dataset.k = 'snow'; stage.querySelector('.modal.cozy .czbg').appendChild(cv); try { startWx(cv); } catch (e) { /* */ } }
    if (line) voice('linas', line); };
  function cozyEnd() { voiceStop(); AUD.last = null; if (CUR && stage.querySelector('.hub')) { try { AUD.scene(); } catch (e) { /* */ } startWx(); } }
  // grįžus po pertraukos: ką jau radome – tik tai, kas jau užrašuose, be užuominų
  function recapNow(tp) {
    const line = sayNext('grizom'); const h = (Date.now() - tp) / 3600e3; const F = CS.facts.slice(-4).map((f) => `<li>${fmt(f.t)}</li>`).join('');
    const op = CUR.envelopes.filter((e) => has('e:' + e.id)).map((e) => e.id); const l = CS.last && CUR._l[CS.last];
    cozy('skaitymas', { line, h: `<div class="lbl">${h < 20 ? 'Prieš pertrauką…' : h < 44 ? 'Praeitą vakarą…' : 'Paskutinį kartą…'}</div><h3>${esc(CUR.title)}</h3><p class="czsay">„${esc(line)}“</p>
      ${F ? `<ul class="czl">${F}</ul>` : ''}<p class="dim">${l ? `Sustojote čia: <b>${esc(l.name)}</b>. ` : ''}${op.length ? `Ant stalo turėtų gulėti vokai: <b>${op.join(', ')}</b>.` : ''}</p>
      <div class="row end"><button class="btn" data-a="recapNotes">Visi užrašai</button><button class="btn pri" data-a="closeModal" data-first="1">Tęsiame ▸</button></div>` }, 'read');
  }
  // atplėšus voką ekranas pritemsta ir laukia, kol perskaitysite
  function readMode(e) {
    const n = e.docs.filter((d) => d.t !== 'cover').length; const line = sayNext('skaitom');
    cozy('skaitymas', { line, h: `<div class="lbl">Vokas ${esc(e.id)}</div><h3>${esc(e.title)}</h3><p class="czsay">„${esc(line)}“</p><p class="dim">Laikas Kaune sustojo. Skaitykite tiek, kiek reikia.</p>
      <div class="row end"><button class="btn" data-a="readScreen" data-v="${esc(e.id)}">Rodyti lapus ekrane</button><button class="btn pri" data-a="closeModal" data-first="1">Perskaitėme ▸</button></div>` }, 'read');
    void n;
  }
  function evening() {
    const line = sayNext('baigiam'); const a = SES || sesNow(), b = sesNow(); const d = (k) => Math.max(0, b[k] - a[k]);
    const bits = [d('clues') ? `įkalčių: <b>${d('clues')}</b>` : '', d('envs') ? `atplėšta vokų: <b>${d('envs')}</b>` : '', d('facts') ? `naujų užrašų: <b>${d('facts')}</b>` : ''].filter(Boolean);
    cozy('vakaras', { line, h: `<div class="lbl">Vakaro pabaiga</div><p class="czsay">„${esc(line)}“</p><p>${bits.length ? 'Šį vakarą – ' + bits.join(', ') + '.' : 'Šį vakarą daugiausia galvojome. To irgi reikia.'}</p>
      <p class="dim">Prieš miegą pasakykite vienas kitam, ką šiandien įtariate labiausiai. Kitą kartą pasitikrinsite, ar nuomonė nepasikeitė.</p><p class="dim" id="czs">Progresas saugomas…</p>
      <div class="row end"><button class="btn" data-a="closeModal">Dar pažaiskime</button><button class="btn pri" data-a="goodnight" data-first="1">Labanakt</button></div>` }, 'eve');
    save(); cloudNow().then((ok) => { const el = document.getElementById('czs'); if (el) el.textContent = ok ? 'Progresas išsaugotas – ir čia, ir serveryje ✓' : 'Progresas išsaugotas šioje naršyklėje ✓'; });
  }
  // grįžtame ten, kur baigėme (jei vieta vis dar pasiekiama)
  function resumeLoc() {
    const id = CS.last; if (!id || !CUR._l[id]) return;
    const l = CUR._l[id], top = l.parent ? CUR._l[l.parent] : l;
    if (top && CS.locs.includes(top.id) && cond(l.when)) { try { openLoc2(id, true); } catch (e) { logErr('Grįžimas į vietą: ' + e.message); } }
  }

  // Įkalčių skaitiklis: CUR.clues = [{ f: 'i:peilis', n: 'Peilis po laiptais', lost: 't>=23:00' }]
  // lost – sąlyga, kada neberastas įkaltis prarandamas visam laikui (keičia istorijos eigą per epilogo „when“).
  function clueStat() {
    const L = (CUR && CUR.clues) || []; let found = 0, lost = 0;
    for (const c of L) { if (cond(c.f)) found++; else if (c.lost && cond(c.lost)) { lost++; if (!CS.flags['lost:' + c.f]) CS.flags['lost:' + c.f] = 1; } }
    return { total: L.length, found, lost };
  }
  /* ---------- efektai / trigeriai ---------- */
  function addFact(t) {
    if (!t) return;
    for (const f of (Array.isArray(t) ? t : [t])) if (!CS.facts.some((x) => x.t === f)) { CS.facts.push({ t: f, n: 1 }); CS.dots.notes = 1; }
  }
  function give(ids) {
    for (const id of (ids || [])) {
      if (CS.items.includes(id)) continue;
      const it = CUR.items[id]; if (!it) { console.warn('nėra daikto', id); continue; }
      CS.items.push(id); CS.flags['i:' + id] = 1; CS.dots.items = 1; SND.play('item');
      if (!(sub && sub.type === 'loc' && document.getElementById('mono'))) toast(it.i, '<b>Naujas įkaltis:</b> ' + esc(it.n));
    }
  }
  function apply(fx) {
    if (!fx) return;
    (fx.set || []).forEach((f) => (CS.flags[f] = 1));
    (fx.unset || []).forEach((f) => delete CS.flags[f]);
    give(fx.give);
    (fx.take || []).forEach((id) => { CS.items = CS.items.filter((x) => x !== id); });
    addFact(fx.fact);
    // tardytojo užrašinė: teiginiai (melagiai juos prisimena), pagauti melai, sezono keistenybės
    for (const c of [].concat(fx.claim || [])) { if (!CS.claims) CS.claims = []; if (!CS.claims.some((x) => x.p === c.p && x.id === c.id)) { CS.claims.push({ p: c.p, id: c.id, t: c.t, n: 1 }); CS.flags[`claim:${c.p}.${c.id}`] = 1; CS.dots.notes = 1; } }
    for (const k of [].concat(fx.catch || [])) { CS.flags['caught:' + k] = 1; const c = (CS.claims || []).find((x) => x.p + '.' + x.id === k); if (c && !c.lie) { c.lie = 1; c.n = 1; CS.dots.notes = 1; toast('note', '<b>Prieštaravimas užrašinėje:</b> ' + esc((person(c.p) || {}).name || c.p)); } }
    for (const m of [].concat(fx.push || [])) phonePush(m);
    for (const k of [].concat(fx.sym || [])) { if (!S.syms) S.syms = {}; if (!S.syms[k]) { S.syms[k] = { c: CUR.id, n: 1 }; CS.dots.notes = 1; toast('note', '<b>Keistenybė:</b> ' + esc(((GAME.symbols || {})[k] || {}).n || 'pažymėta užrašinėje')); } }
  }
  // Telefono pranešimas (iPhone programėlė /telefonas). m = { id, title, body, k } – k: skaitmeninio įkalčio raktas (/m?k=…)
  function phonePush(m) {
    if (!m || !CS) return; const f = 'push:' + (m.id || m.k || m.body); if (CS.flags[f]) return; CS.flags[f] = 1;
    if (location.protocol !== 'https:') return;
    const url = m.url || (m.k ? '/m?k=' + encodeURIComponent(m.k) : '/telefonas');
    try { fetch('api/push', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ send: { title: m.title || 'Kauno šešėliai', body: m.body || '', url, tag: m.id || 'ks' } }), keepalive: true }).then((r) => { if (!r.ok && r.status !== 503) logErr('Telefono pranešimas: HTTP ' + r.status); }, () => {}); } catch (e) { /* */ }
  }
  // Žmonės, kurie tampa žinomi vos įėjus ar ką nors radus, scenoje turi stovėti iškart – todėl jie įrašomi prieš piešiant, o pranešimas parodomas po to
  let naujiZm = [], ieina = false; // ieinant pranešimo apie čia pat stovintį žmogų nereikia – jis tik uždengtų sceną
  function pazink() { for (const p of (CUR.people || [])) if (p.when && !CS.known.includes(p.id) && cond(p.when)) { CS.known.push(p.id); CS.dots.people = 1; if (!(ieina && sub && (whereIs(p) || {}).loc === sub.id)) naujiZm.push([CUR.id, p]); } }
  function checkTriggers(silent) {
    let loop = 0, changed = true;
    for (const [c, p] of naujiZm.splice(0)) if (c === CUR.id && !silent) toast(null, '<b>Naujas asmuo:</b> ' + esc(p.name), p);
    while (changed && loop++ < 10) {
      changed = false;
      for (const e of (CUR.envelopes || [])) {
        if (!CS.envAvail.includes(e.id) && cond(e.when)) { CS.envAvail.push(e.id); CS.dots.envs = 1; pendingEnv.push(e.id); changed = true; }
      }
      for (const m of (CUR.messages || [])) {
        if (!CS.msgs.includes(m.id) && cond(m.when)) { CS.msgs.push(m.id); if (m.push) phonePush(Object.assign({ id: 'msg_' + m.id }, m.push)); CS.dots.byla = 1; const p = person(m.from); if (!silent) { toast(null, '<b>Žinutė:</b> ' + esc(p ? p.name : m.from), p); SND.play('phone'); } changed = true; if (m.fx) apply(m.fx); }
      }
      for (const p of (CUR.people || [])) {
        if (!CS.known.includes(p.id) && cond(p.when)) { CS.known.push(p.id); CS.dots.people = 1; if (!silent && p.when) toast(null, '<b>Naujas asmuo:</b> ' + esc(p.name), p); changed = true; }
      }
      for (const l of (CUR.locations || [])) {
        if (!l.parent && !CS.locs.includes(l.id) && cond(l.when)) { CS.locs.push(l.id); CS.dots.map = 1; if (!silent && l.when) toast('gps', '<b>Nauja vieta:</b> ' + esc(l.name) + (l.kodel ? `<br><i>${esc(l.kodel)}</i>` : '')); changed = true; }
      }
    }
    markSeen(); save();
    if (!dlg || dlg.done) flushEnv();
    refreshDots();
  }
  function flushEnv() {
    if (!pendingEnv.length || !CUR || stage.querySelector('.modal.envm, .modal.cozy')) return;
    const id = pendingEnv.shift();
    if (!CUR.envelopes.some((x) => x.id === id)) { flushEnv(); return; }
    envModal(id, true);
  }

  /* ---------- pranešimai ---------- */
  function toast(icon, html, p) {
    let w = stage.querySelector('.toastw');
    if (!w) { w = document.createElement('div'); w.className = 'toastw'; stage.appendChild(w); }
    const d = document.createElement('div'); d.className = 'toast';
    const ic = p && p.look ? `<div style="width:54px;height:64px;border-radius:8px;overflow:hidden;flex:none">${ART.face(p, 'calm')}</div>` : (icon ? ART.icon(icon) : '');
    d.innerHTML = ic + '<div>' + html + '</div>';
    w.appendChild(d);
    while (w.children.length > 3) w.removeChild(w.firstChild);
    setTimeout(() => { if (d.parentNode) d.parentNode.removeChild(d); }, 3600);
  }

  /* ---------- ekranai ---------- */
  function setScreen(html) { stage.innerHTML = html; kf = null; autoFocus(); }
  // pažymėjimas pulteliui: jei pažymėtas mygtukas tebėra ekrane, jis ir lieka (nuo skirtuko – į patį turinį)
  function autoFocus() { setTimeout(() => { if (lastInput === 'key') { const f = focusables(); if (!f.length || (kf && f.includes(kf) && !kf.classList.contains('tabbtn'))) return; setKF(f.find((x) => x.dataset.first) || f[0]); } }, 30); }
  // perpiešus ekraną, pažymėtas lieka tas pats mygtukas, o ne pirmasis
  const kfKoks = (box) => (lastInput === 'key' && kf && box.contains(kf) && kf.dataset.a !== 'accPick' ? [kf.dataset.a, kf.dataset.v] : null);
  function kfGrazinti(box, q) { if (!q) return; const b = [...box.querySelectorAll('[data-a]')].find((x) => x.dataset.a === q[0] && x.dataset.v === q[1] && !x.disabled); if (b) setKF(b); }

  // Pagrindinio puslapio skaidrės: įjungus žaidimą – kitas vaizdas nei praeitą kartą, užsibuvus – kas 20 s lėtas perėjimas.
  // Kiekvienas vaizdas pamažu tolsta ir truputį slenka, o oras keičiasi kartu su juo.
  let SKI = null, SKT = 0;
  const ramu = () => !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  function skaidre(d) {
    const L = (GAME.assets && GAME.assets.titles) || []; if (!L.length) return null;
    if (SKI === null) { let n = null; try { n = localStorage.getItem('ks_sk'); } catch (e) { /* */ } SKI = n === null ? 0 : (parseInt(n, 10) + 1 || 0) % L.length; } else SKI = (SKI + d) % L.length;
    try { localStorage.setItem('ks_sk', String(SKI)); } catch (e) { /* */ }
    return { src: `${ART.base || ''}img/s/${L[SKI][0]}.webp`, k: L[SKI] };
  }
  function judesys(im, k) {
    if (!im || ramu()) return;
    const s0 = 1.27, s1 = 1.04, m = (s0 - 1) / 2, lim = (v, a) => Math.max(-a, Math.min(a, v)), kr = SKI % 2 ? 1 : -1;
    const x0 = lim(0.18 - s0 * (k[2] - 0.5) + kr * 0.03, m - 0.004), y0 = lim(-s0 * (k[3] - 0.5), m - 0.004);
    const tr = (x, y, s) => `translate3d(${(x * 100).toFixed(2)}%,${(y * 100).toFixed(2)}%,0) scale(${s})`;
    im.style.transition = 'none'; im.style.transform = tr(x0, y0, s0); void im.offsetWidth;
    im.style.transition = 'opacity 3s ease-in-out, transform 27s cubic-bezier(.3,.22,.5,1)'; im.style.transform = tr(-kr * 0.018, 0, s1);
  }
  function skaidres(k0) {
    clearInterval(SKT); let busy = false;
    const pirma = stage.querySelector('.title-bg .tsk'); if (!pirma) return;
    if (pirma.complete) judesys(pirma, k0); else pirma.onload = () => judesys(pirma, k0);
    SKT = setInterval(() => {
      const box = stage.querySelector('.title-bg'); if (!box) { clearInterval(SKT); return; }
      if (busy || document.hidden) return;
      busy = true; const im = new Image(), sk = skaidre(1); im.className = 'tsk'; im.alt = ''; im.draggable = false;
      im.onerror = () => { busy = false; }; // be interneto ir dar neparsiųsta – lieka esamas vaizdas
      im.onload = () => {
        if (!box.isConnected) { busy = false; return; }
        box.appendChild(im); void im.offsetWidth; judesys(im, sk.k); im.classList.add('on');
        orasNaujas(sk.k); orasTitre(sk.k); try { window.AUDIO.amb(orasGarsas()); } catch (e) { /* be garso */ }
        setTimeout(() => { box.querySelectorAll('.tsk').forEach((x) => { if (x !== im) x.remove(); }); busy = false; }, 3300);
      };
      im.src = sk.src;
    }, 20000);
  }
  /* ---- oras pagrindiniame puslapyje: viena snaigių sistema, kurios parametrai pamažu pereina iš vieno oro į kitą ----
     n – kiek dalelių, vx/vy – kryptis, sw – siūbavimas, st – brūkšnio ilgis, gu – gūsiai, low – pustymas pažeme, tw – šerkšno žybsniai, fog – rūko tankis */
  const T_ORAS = {
    'sninga': { t: [-6, -2], a: ['wind*0.35'], p: { n: 380, vx: 0.15, vy: 1.0, sw: 0.5, st: 0, gu: 0, low: 0, tw: 0, fog: 0.15 } },
    'snaigės': { t: [-9, -5], a: ['wind*0.25'], p: { n: 110, vx: 0.1, vy: 0.6, sw: 0.6, st: 0, gu: 0, low: 0, tw: 0, fog: 0.12 } },
    'pūga': { t: [-14, -8], a: ['blizzard*0.6'], p: { n: 620, vx: 5.0, vy: 1.9, sw: 0.6, st: 4, gu: 0.55, low: 0, tw: 0, fog: 0.55 } },
    'vėjuota': { t: [-12, -7], a: ['wind*0.7'], p: { n: 300, vx: 4.2, vy: 0.35, sw: 0.5, st: 4, gu: 0.6, low: 1, tw: 0, fog: 0.25 } },
    'šlapdriba': { t: [0, 1], a: ['rain*0.4', 'thaw*0.35'], p: { n: 380, vx: -0.8, vy: 4.4, sw: 0.1, st: 7, gu: 0.1, low: 0, tw: 0, fog: 0.35 } },
    'rūkas': { t: [-4, -1], a: ['wind*0.18'], p: { n: 24, vx: 0.05, vy: 0.4, sw: 0.5, st: 0, gu: 0, low: 0, tw: 0, fog: 1 } },
    'šalčiai': { t: [-19, -14], a: ['wind*0.18'], p: { n: 170, vx: 0.04, vy: 0.14, sw: 0.25, st: 0, gu: 0, low: 0, tw: 1, fog: 0.08 } },
  };
  const TO = { k: null, tC: 0, w: null, p: null, sky: -1 };
  const orasGarsas = () => (TO.k ? T_ORAS[TO.k].a : ['wind*0.35']);
  const T_EV = ['ev_crow', 'ev_soboras', 'ev_trolley2', 'ev_car', 'ev_bells'];
  function orasNaujas(k) { // naujam vaizdui parenkamas jam tinkantis oras, ne toks kaip ką tik buvęs
    if (TO.sky === SKI && TO.k) return; TO.sky = SKI;
    const L = (k[4] || ['sninga']).filter((x) => T_ORAS[x] && x !== TO.k); TO.k = L.length ? pick(L) : (TO.k || 'sninga');
    const r = T_ORAS[TO.k].t; TO.tC = r[0] + Math.round(Math.random() * (r[1] - r[0]));
    const f = stage.querySelector('.title-bg .tfog'); if (f) f.style.opacity = T_ORAS[TO.k].p.fog;
  }
  function orasTitre(k) {
    const el = stage.querySelector('.twx'); if (!el) return; const tx = `${k[1]} · ${WX[TO.k].n} · ${TO.tC > 0 ? '+' : TO.tC < 0 ? '−' : ''}${Math.abs(TO.tC)} °C`;
    if (!el.textContent) { el.textContent = tx; el.classList.add('on'); return; }
    el.classList.remove('on'); setTimeout(() => { el.textContent = tx; el.classList.add('on'); }, 1500);
  }
  let rukoP = null;
  function rukoPav() { // rūko raštas: sukuriamas vieną kartą, šonais susijungia be siūlės
    if (rukoP) return rukoP; const w = 256, h = 144, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), d = g.createImageData(w, h), sm = (t) => t * t * (3 - 2 * t);
    const O = [[4, 4, 0.55], [8, 8, 0.3], [16, 16, 0.15]].map(([a, b, q]) => ({ a, b, q, r: Array.from({ length: a * (b + 2) }, () => Math.random()) }));
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let v = 0; for (const o of O) { const X = x / w * o.a, Y = y / h * o.b, i = X | 0, j = Y | 0, u = sm(X - i), t = sm(Y - j), R = (a, b) => o.r[b * o.a + (a % o.a)]; v += o.q * ((R(i, j) * (1 - u) + R(i + 1, j) * u) * (1 - t) + (R(i, j + 1) * (1 - u) + R(i + 1, j + 1) * u) * t); }
      const e = Math.min(1, Math.max(0, (y / h - 0.12) / 0.4)) * (1 - 0.35 * Math.max(0, (y / h - 0.75) / 0.25)); const n = (y * w + x) * 4; d.data[n] = 158; d.data[n + 1] = 178; d.data[n + 2] = 200; d.data[n + 3] = Math.max(0, Math.min(1, (v - 0.33) * 2.7)) * e * 212;
    }
    g.putImageData(d, 0, 0); return (rukoP = c.toDataURL());
  }
  function orasTitle() {
    const box = stage.querySelector('.title-bg'); if (!box || !TO.k || ramu()) return;
    try { const f = document.createElement('div'); f.className = 'tfog'; const u = `url(${rukoPav()})`; f.innerHTML = '<i></i><i></i>'; f.querySelectorAll('i').forEach((x) => { x.style.backgroundImage = u; }); box.appendChild(f); void f.offsetWidth; f.style.opacity = T_ORAS[TO.k].p.fog; } catch (e) { /* be rūko */ }
    const cv = document.createElement('canvas'); cv.width = 960; cv.height = 540; cv.className = 'wx'; box.appendChild(cv);
    const GY = [0, 1, 0, 2, 0, 1], g = cv.getContext('2d'), W = 960, H = 540, MX = 620, R = Math.random; if (!g) return;
    if (!TO.p) { TO.p = []; for (let i = 0; i < MX; i++) TO.p.push({ x: R() * W, y: R() * H, z: GY[i % 6], v: 0.75 + R() * 0.6, f: R() * 6.28 }); }
    const w = TO.w || (TO.w = Object.assign({}, T_ORAS[TO.k].p)); let last = 0, tm = 0, slow = 0, cap = 1;
    const SP = [0.55, 0.85, 1.3], AL = ['rgba(214,224,238,.55)', 'rgba(230,237,246,.78)', 'rgba(248,250,253,.95)'];
    const fr = (t) => {
      if (!cv.isConnected) return; requestAnimationFrame(fr);
      if (t - last < 31) return; const dt = Math.min(3, last ? (t - last) / 33 : 1);
      if (last && t - last < 1000) { slow = slow * 0.97 + (t - last) * 0.03; if (tm > 6 && slow > 62 && cap > 0.4) { cap -= 0.2; slow = 40; } } // silpnesniam televizoriui – mažiau snaigių
      last = t; tm += dt / 30;
      const c = T_ORAS[TO.k].p; for (const q in c) w[q] += (c[q] - w[q]) * 0.022 * dt;
      const gu = 1 + w.gu * (Math.sin(tm * 0.55) * 0.6 + Math.sin(tm * 1.37 + 1) * 0.4), n = Math.min(MX, w.n * cap); g.clearRect(0, 0, W, H);
      for (let z = 0; z < 3; z++) {
        g.fillStyle = AL[z];
        for (let i = 0; i < MX; i++) {
          const p = TO.p[i]; if (p.z !== z) continue; const s = SP[z] * p.v; p.f += 0.03 * dt; p.x += (w.vx * gu * s + Math.sin(p.f) * w.sw * s) * dt; p.y += w.vy * s * (1 + (gu - 1) * 0.3) * dt;
          if (p.y > H + 6) { p.y = -6; p.x = R() * W; } if (p.x > W + 8) { p.x = -8; p.y = w.low > 0.5 && z ? H * (0.42 + 0.58 * R()) : R() * H; } else if (p.x < -8) { p.x = W + 8; p.y = R() * H; }
          if (i >= n) continue;
          if (w.tw > 0.3) { const b = Math.sin(p.f * (0.7 + p.v) + i); if (b < 0.5) continue; const X = p.x | 0, Y = p.y | 0; g.fillRect(X, Y, z ? 2 : 1, z ? 2 : 1); if (z && b > 0.82) { g.fillRect(X - 1, Y, 3, 1); g.fillRect(X, Y - 1, 1, 3); } if (z === 2 && b > 0.96) { g.fillRect(X - 2, Y, 5, 1); g.fillRect(X, Y - 2, 1, 5); } continue; }
          const d = z + 2, hz = Math.abs(w.vx) * gu, sl = w.vy > 2.6; g.fillRect(p.x | 0, p.y | 0, sl ? (z > 1 ? 2 : 1) : d + (hz > 2 ? Math.round(w.st * s) : 0), sl ? d + Math.round(w.st * s) : d);
        }
      }
    };
    requestAnimationFrame(fr);
  }
  function titleScreen() {
    CUR = null; CS = null; const sk = skaidre(0); if (sk) orasNaujas(sk.k); AUD.set('title', orasGarsas(), 'none', { ev: T_EV });
    const bg = sk ? `<img class="tsk on" src="${sk.src}" alt="" draggable="false">` : ART.view({ img: (GAME.assets && GAME.assets.title) || null, bg: 'street', snow: 1, fy: 440 });
    setScreen(`<div class="scr"><div class="title-bg">${bg}</div><div class="title-shade"></div>
      <div class="title-box"><h1>KAUNO<br><span>ŠEŠĖLIAI</span></h1><div class="sub">DETEKTYVŲ BYLOS · 1 SEZONAS</div>
      <div class="menu"><button class="btn pri" data-a="archive" data-first="1">${ART.icon('folder')} Bylų archyvas</button>
      <button class="btn" data-a="film">${ART.icon('tv')} Žiūrėti įžangą</button>
      <button class="btn" data-a="howto">${ART.icon('note')} Kaip žaisti</button>
      <button class="btn" data-a="diag">${ART.icon('tv')} Televizoriaus patikra</button>
      <button class="btn" data-a="settings">${ART.icon('key')} Nustatymai</button></div></div>
      <button class="btn sm fsb" data-a="fsT"><i class="fsi"></i>Visas ekranas</button><div class="twx"></div><div class="foot">Pultelis: rodyklės + OK · Atgal – grįžti</div></div>`);
    if (sk) { orasTitre(sk.k); skaidres(sk.k); try { orasTitle(); } catch (e) { /* be oro */ } }
  }
  function howto() {
    const im = (n) => `<img src="${ART.base || ''}img/${n}.webp" alt="">`;
    const L = [[im('s/ext_aidas'), 'Pasirinkite vietą', 'Kairėn ir dešinėn – po miestą, o paspaudus duris – vidun.'], [im('s/c0_breakroom'), 'Apžiūrėkite', 'Spauskite ant daiktų. Kas svarbu, pats atsiras užrašuose.'], [im('s/c0_desk') + `<span class="hwf">${ART.face({ id: 'petras' }, 'nervous')}</span>`, 'Klausinėkite', 'Kalbinkite žmones ir rodykite jiems įkalčius. Kažkas meluoja.'], [im('ui/stalas') + `<span class="hwv">${im('ui/vokas')}</span>`, 'Atplėškite voką', 'Tik kai žaidimas pasako. Skaitykite ramiai: laikas tada stovi.'], [im('s/hq_board'), 'Kaltinkite', 'Kai būsite tikri. Suklydę galėsite tirti toliau.']];
    setScreen(`<div class="scr howto5"><div class="top"><button class="btn" data-a="title" data-first="1">◂ Atgal</button><h2>Kaip žaisti</h2></div>
      <div class="hw">${L.map(([i, h, t], k) => `<div class="hwc"><div class="hwi">${i}<b>${k + 1}</b></div><h3>${h}</h3><p>${t}</p></div>`).join('')}</div>
      <div class="hwb"><p><b>Pultelis:</b> rodyklė ekrane arba rodyklės + OK. „Atgal“ – grįžti.<br><b>Dviese:</b> vienas valdo pultelį, kitas laiko lapus. Kalbėkitės garsiai.</p><button class="btn" data-a="howtoAll">Visos taisyklės</button><button class="btn pri" data-a="case" data-v="c0">Išbandyti bandomojoje byloje ▸</button></div></div>`);
  }
  function howtoAll() {
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="howto">◂ Atgal</button><h2>Visos taisyklės</h2></div>
    <div class="pad scroll" style="flex:1"><div class="howto">
    <p><b>Pirmiausia – bandymas.</b> Meniu punktas „Televizoriaus patikra“ parodo, ar veikia pultelio mygtukai, išsaugojimas ir vaizdai. <b>Bandomoji byla</b> (su voku 0-A) leidžia išbandyti visas mechanikas – su tikrosiomis bylomis ji nesusijusi.</p>
    <p><b>Jūs – detektyvų pora</b> Kauno kriminalinėje policijoje. Kiekviena byla prasideda trumpu įvadu, po to tyrimą vedate patys, savo tempu. Galite bet kada išeiti – progresas išsaugomas šiame televizoriuje.</p>
    <p><b>Vietos.</b> Žemėlapyje pasirinkite vietą ir spauskite tiesiai ant daiktų vaizde – apačioje pasirodys, ką pastebite. Daiktai nepažymėti: žiūrėkite atidžiai, kartais kas nors sublizga. Mygtukas „Apsidairyti“ trumpam parodo, kas patraukia akį. Rasti daiktai patenka į <b>Daiktus</b>, svarbūs faktai – į <b>Užrašus</b>.</p>
    <p><b>Įrankiai.</b> Apačioje kairėje – jūsų įrankiai (prožektorius, vėliau – UV lempa). Pasirinkite įrankį ir spauskite ten, kur jį norite panaudoti. Tamsiose vietose be prožektoriaus nieko nepamatysite. Su įrankiu ar įkalčiu rankoje paspaudę žmogų – parodysite jį jam.</p>
    <p><b>Telefonas.</b> Kai kurie įkalčiai – vaizdo ir garso įrašai ar užrakinti telefonai – atsidaro jūsų telefone: nuskenuokite QR kodą ekrane arba dokumente. Jei nepavyksta, po 10 sekundžių atsiras galimybė juos peržiūrėti televizoriuje.</p>
    <p><b>Apklausos.</b> Klauskite asmenų ir rodykite jiems įkalčius. Stebėkite veidą, kūno kalbą ir <b>įtampos skalę</b>. Bet atsiminkite: žmogus gali nervintis dėl visai kitos paslapties, o ramiausias – meluoti geriausiai.</p>
    <p><b>Vokai.</b> Kai žaidimas pasako „Atplėškite VOKĄ 2-B“, atplėškite tą fizinį voką su atspausdintais dokumentais. Juose – nuotraukos, išrašai, laiškai. Skaitykite ramiai: tuo metu laikas žaidime stovi. Jei voko neturite po ranka, dokumentus galima peržiūrėti ir ekrane.</p>
    <p><b>Terminalas.</b> Dokumentuose rasite numerių: telefonų, automobilių, adresų, kodų. Įveskite juos policijos duomenų bazėje. Telefonams užtenka <b>paskutinių 5 skaitmenų</b>, automobiliams – <b>skaičių iš numerio</b>, adresams – <b>namo numerio</b>.</p>
    <p><b>Tyrimo lenta.</b> Skiltyje „Lenta“ smeigtukais prisegti visi sutikti žmonės ir rasti daiktai. Pasirinkite dvi korteles – jas sujungs siūlas. Raudonas siūlas reiškia, kad ryšį patvirtina jūsų surinkti faktai, punktyras – kol kas tik nuojauta.</p>
    <p><b>Pasirinkimai.</b> Kai kuriuose pokalbiuose yra klausimų su žyme „Užjausti“ arba „Spausti“. Galima rinktis tik vieną – nuo to priklauso, ką žmogus dar papasakos, ir kaip baigsis jo istorija. Pati byla baigiasi taip pat.</p>
    <p><b>Žemėlapis.</b> Žemėlapyje – visas Kaunas ir vietų vaizdai. Paspaudus vaizdą, atsiduriate toje gatvėje: į gretimą vietą einama kairėn arba dešinėn, o į pastatą – paspaudus jo duris. Naujos vietos atsiranda tik tada, kai apie jas ką nors sužinote; raudonas taškelis rodo, kur dar nebuvote.</p>
    <p><b>Kabinetas.</b> VPK galima užsukti bet kada: laikas ten nebėga. Apsidairykite, išgerkite arbatos, pasikalbėkite su Stase.</p>
    <p><b>Telefonas.</b> Pakanka vieno. Atidarytas ant stalo jis tampa bendra užrašų knygele: užėjus pas žmogų ar į naują vietą parodo, ką pastebėjote. Žaisti galima ir visai be telefono.</p>
    <p><b>Vakaro pabaiga.</b> Skiltyje „Byla“ spauskite „Baigiam šiandien“. Kitą kartą žaidimas primins, kur sustojote.</p>
    <p><b>Protokolai.</b> Skiltyje „Užrašai“ yra apklausų protokolai: visi klausimai ir atsakymai žodis žodin. Paspaudus atsakymą, jį galima išgirsti dar kartą.</p>
    <p><b>Kaunas.</b> Važiuojant į naują vietą trumpai parodoma kelionė troleibusu ar taksi ir pastatas iš lauko – bet kuriuo pulto mygtuku ją galima praleisti, o Nustatymuose – išjungti. Veikėjai kalba balsu; balsų garsumą galima keisti Nustatymuose.</p>
    <p><b>Kaltinimas.</b> Kai būsite tikri, atsakykite į bylos klausimus. Klaidingas kaltinimas nėra pabaiga – galėsite tirti toliau.</p>
    <p><b>Laikas ir įkalčiai.</b> Laikas bėga tik kai ką nors darote: keliaujate, klausinėjate, apžiūrite vietas. Kai kurie žmonės išeina, o kai kurie įkalčiai dingsta – ką praleisite, pakeis istorijos eigą. Užuominų nėra.</p>
    <p><b>Bylos susijusios.</b> Visas sezonas – viena istorija: saugokite visų vokų dokumentus, jų gali prireikti vėliau.</p>
    <p><b>Pultelis:</b> Magic Remote rodykle spauskite tiesiai ant ekrano arba naudokite rodykles + OK. „Atgal“ – grįžti. Spalvoti mygtukai: raudonas – Žemėlapis, žalias – Asmenys, geltonas – Daiktai, mėlynas – Vokai.</p>
    <p><b>Patarimas porai:</b> vienas valdo pultelį, kitas laiko dokumentus. Kalbėkitės garsiai – detektyvai visada dirba poromis.</p>
    </div></div></div>`);
  }

  function diag() {
    let st = 'NEVEIKIA – progresas nebus išsaugotas';
    try { localStorage.setItem('ks_test', '1'); if (localStorage.getItem('ks_test') === '1') st = 'veikia ✓'; localStorage.removeItem('ks_test'); } catch (e) { /* */ }
    const k = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    const L = 'ĄČĘĖĮŠŲŪŽ ąčęėįšųūž – „Kauno šešėliai“';
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="title">◂ Atgal</button><h2>Televizoriaus patikra</h2><button class="btn pri" data-a="case" data-v="c0">Pradėti bandomąją bylą ▸</button></div>
      <div class="pad diag scroll" style="display:grid;grid-template-columns:1fr 1fr;gap:30px;max-height:900px;overflow-y:auto">
        <div class="panel" style="padding:26px 30px;font-size:27px;line-height:1.6">
          <div class="lbl">Ekranas</div>Naršyklės dydis: <b>${window.innerWidth} × ${window.innerHeight}</b><br>Pikselių tankis: <b>${window.devicePixelRatio || 1}</b> · mastelis: <b>${k.toFixed(2)}</b><br>Visas ekranas: <span id="dfs">${fsYra() ? 'įjungtas ✓' : !FSR || FS.ok === false ? 'naršyklė neleidžia ✗' : 'galimas, dabar išjungtas'}</span>
          <div class="lbl" style="margin-top:18px">Išsaugojimas</div>${st}<br>Atsarginė kopija: <span id="dcl">tikrinama…</span><br>Budintis ekranas: <span id="dbud">tikrinama…</span><br>Žaidimas be interneto: <span id="ddl">${DL.ok ? 'galimas ✓' : 'išjungtas'}</span>
          <div class="lbl" style="margin-top:18px">Pultelis</div>Paspauskite bet kurį mygtuką: <b id="dkey" class="amber">—</b>
          <div class="lbl" style="margin-top:18px">Lietuviškos raidės</div>
          <div style="font-family:var(--px)">${L}</div><div>${L}</div><div style="font-family:'Courier Prime',monospace">${L}</div><div class="hand" style="font-size:34px">${L}</div>
          <div class="lbl" style="margin-top:18px">Ženkliukai (turi būti ne kvadratėliai)</div>
          <div style="font-family:var(--px);font-size:30px">◂ ▸ ✓ ▶ ▲ ▼ ★ ☆ ● ◆ › ⌫ ✕</div><div style="font-size:30px">◂ ▸ ✓ ▶ ▲ ▼ ★ ☆ ● ◆ › ⌫ ✕</div>
        </div>
        <div style="display:flex;flex-direction:column;gap:20px">
          <div class="panel" style="padding:20px;display:flex;gap:20px;align-items:center">
            <div style="width:180px;height:220px;border-radius:10px;overflow:hidden" class="a-fidget">${ART.face({ id: 'petras' }, 'nervous')}</div>
            <div style="width:400px;height:224px;border-radius:10px;overflow:hidden">${ART.view({ img: 'c0_desk' })}</div>
            <div style="font-size:24px" id="dimg">Vaizdai kraunami…</div>
          </div>
          <div class="panel" style="padding:20px"><div class="lbl">Navigacija: pajudėkite rodyklėmis ir spauskite OK</div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:10px">${[1, 2, 3, 4, 5, 6].map((n) => `<button class="btn" data-a="dtest" data-v="${n}">Mygtukas ${n}</button>`).join('')}</div>
            <div id="dres" style="margin-top:14px;font-size:26px" class="dim">Dar nieko nepaspausta.</div></div>
          <div class="panel" style="padding:20px 26px;font-size:24px;line-height:1.5"><div class="lbl">Garsas ir balsai</div><button class="btn sm" data-a="vtest">Patikrinti balsą</button> <span id="vres" class="dim">Garso būsena: ${window.AUDIO ? window.AUDIO.state : 'nėra'}</span><div class="dim" style="font-size:24px">Naršyklė: ${esc(((navigator.userAgent.match(/(Chrome|Chromium)\/[\d.]+/) || [])[0]) || navigator.userAgent.slice(0, 60))}${/Web0S|webOS/i.test(navigator.userAgent) ? ' · webOS' : ''}</div>
            <div class="lbl" style="margin-top:14px">Klaidų žurnalas</div><div id="elog" style="font-family:'Courier Prime',monospace;font-size:22px;max-height:170px;overflow:auto">${ERR.length ? ERR.slice(-8).reverse().map((x) => esc(x)).join('<br>') : 'Klaidų nėra ✓'}</div></div>
          <div class="panel" style="padding:20px 26px;font-size:24px;line-height:1.5"><div class="lbl">Telefonas</div><button class="btn sm" data-a="ptest">Siųsti bandomąjį pranešimą į telefoną</button> <span id="pres" class="dim"></span><div class="dim" style="font-size:24px">Programėlė telefone gali būti uždaryta – pranešimas vis tiek turi ateiti.</div></div>
          <div class="panel" style="padding:20px;font-size:24px;line-height:1.5" class="dim">Jei viskas rodo „✓“, vaizdai matosi ir mygtukai reaguoja – žaidimas šiame televizoriuje veiks. Tada išbandykite <b>bandomąją bylą</b> su atspausdintu voku 0-A.</div>
        </div></div></div>`);
    fetch('api/progresas').then((r) => { const d = document.getElementById('dcl'); if (d) d.textContent = r.ok ? 'serverio saugykla veikia ✓' : r.status === 503 ? 'serverio saugykla neprijungta ✗' : 'nepasiekiama ✗ (' + r.status + ')'; }, () => { const d = document.getElementById('dcl'); if (d) d.textContent = 'nėra ryšio ✗'; });
    budi(); setTimeout(budiTx, 900);
    const imgs = [...stage.querySelectorAll('.diag img')]; let ok = 0;
    imgs.forEach((im) => { const f = () => { ok++; const d = document.getElementById('dimg'); if (d) d.textContent = ok >= imgs.length ? 'Vaizdai įkelti ✓' : 'Kraunama…'; }; if (im.complete && im.naturalWidth) f(); else { im.onload = f; im.onerror = () => { const d = document.getElementById('dimg'); if (d) d.textContent = 'Vaizdas neįsikėlė ✗'; }; } });
  }

  function settings() {
    const sp = ['Lėtas', 'Įprastas', 'Greitas', 'Iškart'], kk = kfKoks(stage);
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="title">◂ Atgal</button><h2>Nustatymai</h2></div>
    <div class="pad scroll setp"><div class="lbl">Teksto greitis</div><div class="row" style="margin-bottom:22px">${sp.map((n, i) => `<button class="btn ${S.speed === i ? 'pri' : ''}" data-a="speed" data-v="${i}">${n}</button>`).join('')}</div>
    <div class="lbl">Garsas</div><div class="vgrid">${[['music', 'Muzika'], ['sfx', 'Efektai'], ['amb', 'Aplinka'], ['voice', 'Balsai']].map(([k, n]) => `<div class="row vrow"><span class="vl">${n}</span><button class="btn" data-a="vol" data-v="${k}:-1">−</button><span class="vbar">${[...Array(10)].map((_, i) => `<i class="${i < S.vol[k] ? 'on' : ''}"></i>`).join('')}</span><button class="btn" data-a="vol" data-v="${k}:1">+</button></div>`).join('')}</div>
    <div class="lbl" style="margin-top:22px">Žaidimas</div>
    <div class="row" style="flex-wrap:wrap;gap:14px"><button class="btn ${S.travel ? 'pri' : ''}" data-a="travelT">Kelionės tarp vietų: ${S.travel ? 'rodomos' : 'išjungtos'}</button><button class="btn ${S.mv !== false ? 'pri' : ''}" data-a="mvT">Detektyvo mintys balsu: ${S.mv !== false ? 'taip' : 'ne'}</button><button class="btn ${S.readMode !== false ? 'pri' : ''}" data-a="rdT">Skaitymo režimas: ${S.readMode !== false ? 'taip' : 'ne'}</button><button class="btn ${S.night ? 'pri' : ''}" data-a="nightT">Naktinis garsas: ${S.night ? 'taip' : 'ne'}</button><button class="btn ${fsNori() ? 'pri' : ''}" data-a="fullT">Visas ekranas: ${fsNori() ? 'taip' : 'ne'}</button><button class="btn ${S.pauze !== false ? 'pri' : ''}" data-a="pauzT">Siūlyti pertrauką: ${S.pauze !== false ? 'taip' : 'ne'}</button><button class="btn ${S.duo !== false ? 'pri' : ''}" data-a="duoT">Pastabos telefone: ${S.duo !== false ? 'taip' : 'ne'}</button></div>
    <p class="dim" style="font-size:26px;margin:14px 0 0">Naktinis garsas: tylūs balsai girdisi aiškiau, o muzika, aplinka ir trenksmai – tyliau.</p>
    <div class="lbl" style="margin-top:22px">Progresas</div><p class="dim" style="font-size:27px;margin:6px 0 14px">Atsarginė kopija: ${esc(cloudText())}</p><button class="btn" data-a="cloudFind" style="margin-right:16px">Atkurti iš kopijos</button><button class="btn red" data-a="resetAll">Ištrinti visą progresą</button></div></div>`);
    kfGrazinti(stage, kk);
  }

  function archive() {
    CUR = null; CS = null; dlg = null; AUD.set('title', orasGarsas(), 'none', { ev: T_EV });
    const cards = GAME.cases.map((c) => {
      const un = S.unlocked.includes(c.id), sv = S.solved[c.id];
      const st = sv ? (sv.of ? `Įkalčiai ${sv.clues} / ${sv.of}` : 'Išspręsta') : '';
      return `<button class="casecard ${un ? '' : 'locked'} ${c.test ? 'test' : ''}" data-a="${un ? 'case' : 'lockedCase'}" data-v="${c.id}" ${un && !sv && !c.test ? 'data-first="1"' : ''}>
        <div class="tab">${c.test ? 'BANDOMOJI' : 'BYLA Nr. ' + c.num}</div><div class="body"><div class="kind">${esc(c.kind)}</div><h3>${esc(c.title)}</h3>
        <div class="diff">${'●'.repeat(c.diff)}${'○'.repeat(4 - c.diff)}</div>
        <div class="teaser">${un ? fmt(c.teaser) : ''}</div><div class="stars">${st}</div></div>
        ${sv ? '<div class="stamp">IŠSPRĘSTA</div>' : (un ? '' : '<div class="stamp" style="border-color:#333;color:#333">UŽRAKINTA</div>')}</button>`;
    }).join('');
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="title">◂ Meniu</button><h2>Bylų archyvas<small>KAUNO KRIMINALINĖ POLICIJA · SUNKIŲJŲ NUSIKALTIMŲ SKYRIUS</small></h2></div><div class="cases">${cards}</div><div class="row arow" id="dlrow">${dlHtml()}</div>${restartRow()}</div>`);
  }
  function restartRow() {
    const started = GAME.cases.filter((c) => S.cases[c.id] && S.unlocked.includes(c.id));
    if (!started.length) return '';
    return `<div class="row arow"><span class="dim">Pradėti iš naujo:</span>${started.map((c) => `<button class="btn sm" data-a="caseRestart" data-v="${c.id}">${esc(c.test ? 'Bandomoji' : 'Nr. ' + c.num)}</button>`).join('')}</div>`;
  }

  /* ---------- sezono įžanga: filmas per visą ekraną ----------
     Vaizdas be garso, o garsas – per tą patį pirmu paspaudimu atrakintą kanalą kaip balsai (LG naršyklė kitaip neleidžia). */
  const FILM = { src: 'media/prolog.mp4', snd: 'snd/prolog.mp3', subs: [
    [1.2, 5.3, 'Devyniasdešimt ketvirtieji. Kaunas dar mokosi būti laisvas.'],
    [5.3, 10.2, 'Naktimis čia sninga tyliau, nei kalba žmonės.'],
    [11.1, 17.8, 'Kiekvienas kažką slepia. Kaimynas. Kolega. Visas miestas.'],
    [18.6, 23.2, 'Mano vardas – Linas Vaičiulis. Kriminalinė policija.'],
    [23.2, 31.2, 'Penkios bylos. Viena žiema. Ir vienas ženklas, kurį kažkas jau matė.'],
    [33.8, 38.6, 'O kai kurios paslaptys laukia ilgiau nei žmonės.']] };
  let filmEnd = null;
  // „Prieš…“ – trumpos įžangos be žodžių prieš skyriaus kortelę (be jokių užuominų)
  const PRIES = ['c1', 'c2', 'c3', 'c4'];
  const priesFilm = (id) => ({ src: 'media/pries_' + id + '.mp4', snd: 'snd/pries_' + id + '.mp3', subs: [], dark: 1 });
  function film(onEnd, FL) {
    const F = FL || FILM;
    voiceStop(); AUD.set(null, [], 'none'); filmEnd = onEnd || titleScreen;
    setScreen(`<div class="film${F.dark ? ' dark' : ''}"><video id="filmv" src="${F.src}"${F.dark ? '' : ' poster="img/s/k_c1_intro.webp"'} muted playsinline preload="auto"></video><div class="fsub" id="fsub"></div>
      <div class="nav"><button class="btn pri" data-a="filmSkip" data-first="1">Praleisti ▸</button></div></div>`);
    const v = document.getElementById('filmv'), sb = document.getElementById('fsub');
    const vol = Math.min(1, ((S && S.vol && S.vol.voice != null ? S.vol.voice : 8) || 8) / 10);
    let started = false, last = null;
    const go = () => {
      if (started || !v.isConnected) return; started = true;
      playVoiceUrl(F.snd, vol).catch(() => {});
      try { v.currentTime = 0; const pr = v.play(); if (pr && pr.catch) pr.catch((e) => logErr('Įžanga: ' + (e && e.message || e))); } catch (e) { logErr('Įžanga: ' + e.message); }
    };
    const pre = (window.AUDIO && window.AUDIO.preload) ? window.AUDIO.preload(F.snd).catch(() => null) : Promise.resolve();
    const ready = new Promise((ok) => { if (v.readyState >= 3) ok(); else { v.addEventListener('canplaythrough', ok, { once: true }); setTimeout(ok, 5000); } });
    Promise.all([pre, ready]).then(go);
    const tick = () => { if (!v.isConnected) return; const t = v.currentTime || 0; const c = F.subs.find((x) => t >= x[0] && t < x[1]); const tx = c ? c[2] : ''; if (tx !== last) { sb.textContent = tx; sb.classList.toggle('on', !!tx); last = tx; } requestAnimationFrame(tick); };
    tick();
    v.addEventListener('ended', () => { if (v.isConnected) filmDone(); });
    v.addEventListener('error', () => { if (!v.isConnected) return; logErr('Įžanga: vaizdo įrašas neatsidarė'); filmDone(); });
  }
  function filmDone() { const f = filmEnd; filmEnd = null; voiceStop(); if (f) f(); }

  /* ---------- įvadas / epilogas ---------- */
  // Kas kalba: apie įvykius ir žmones pasakoja Linas; veikėjas ištaria tik savo žodžius („…“), be „sako komisaras Vaitkus“. Komisaro tekstas be kabučių – jo tiesioginė kalba.
  function saying(s) {
    if (/^„[^“]+“,? –/.test(s.text) && s.who) return [s.who, [...s.text.matchAll(/„([^“]*)“/g)].map((m) => m[1]).join(' ')];
    return [s.who === 'vaitkus' ? 'vaitkus' : 'linas', s.text];
  }
  function cine(slides, i, onEnd, label) {
    const s = slides[i];
    if (s.tease) { cineState = { slides, i, onEnd, label }; film(() => { AUD.set('hub', ['rain'], 'none'); cine(slides, i + 1, onEnd, label); }, priesFilm(s.tease)); return; }
    const vid = s.vid && !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) ? `<video class="cvid" src="media/${esc(s.vid)}.mp4" ${s.img ? `poster="img/s/${esc(s.img)}.webp"` : ''} autoplay muted playsinline ${s.loop ? 'loop' : ''} preload="auto"></video>` : '';
    const art = s.card ? `<div class="chcard"><small>${esc(s.card[0])}</small><b>${esc(s.card[1])}</b>${s.card[2] ? `<span>${esc(s.card[2])}</span>` : ''}</div>` : vid || ((s.img || s.scene) ? ART.view(Object.assign({}, s.scene || {}, s.img ? { img: s.img } : {})) : (s.who ? `<div class="cinewho">${ART.face(person(s.who), s.emo || 'calm')}</div>` : ''));
    setScreen(`<div class="cine"><div class="art">${art}</div><div class="grad"></div>${s.stamp ? `<div class="stamp">${esc(s.stamp)}</div>` : ''}
      <div class="txt" id="ctx"></div><div class="prog">${slides.map((x, k) => x.tease ? '' : `<i class="${k <= i ? 'on' : ''}"></i>`).join('')}</div>
      <div class="nav">${label === 'intro' ? '<button class="btn" data-a="skipIntro">Praleisti įvadą</button>' : (slides.length > 1 ? '<button class="btn" data-a="skipIntro">Praleisti</button>' : '')}<button class="btn pri" data-a="cineNext" data-first="1">${i === slides.length - 1 ? (label === 'intro' ? 'Pradėti tyrimą ▸' : 'Toliau ▸') : 'Toliau ▸'}</button></div></div>`);
    typeInto(document.getElementById('ctx'), s.text);
    if (s.text) voice(...saying(s)); else voiceStop();
    cineState = { slides, i, onEnd, label };
  }
  let cineState = null;
  // Įvadas: „Anksčiau…“ (ankstesnių skyrių santrauka, tik jei jie žaisti) → skyriaus kortelė → pats įvadas
  function introSlides() {
    const out = [];
    const rec = (CUR.recap || []).filter((r) => !r.when || cond(r.when));
    if (rec.length && GAME.cases.some((c) => c.num < CUR.num && S.cases[c.id])) rec.forEach((r, k) => out.push(Object.assign({ stamp: k ? '' : 'Anksčiau…' }, r)));
    if (PRIES.includes(CUR.id)) out.push({ tease: CUR.id });
    if (CUR.chapter) out.push({ card: [CUR.chapter.n || (CUR.test ? 'Bandomoji byla' : CUR.num + ' skyrius'), CUR.chapter.t || CUR.title, CUR.chapter.d || ''], text: CUR.chapter.text || '' });
    return out.concat(CUR.intro || []);
  }
  function intro(i) { if (!i) AUD.set('hub', ['rain'], 'none'); cine(introSlides(), i, () => { CS.intro = true; save(); hub(); checkTriggers(true); resumeLoc(); }, 'intro'); }

  function typeInto(el, text, done) {
    if (typing) { clearInterval(typing.t); typing = null; }
    const full = fmt(text), pl = plain(text);
    const spd = [1, 2, 4, 9999][S.speed == null ? 1 : S.speed];
    if (spd > 1000) { el.innerHTML = full; if (done) done(); return; }
    let n = 0; el.textContent = '';
    const t = setInterval(() => {
      n += spd; if (n >= pl.length) { clearInterval(t); typing = null; el.innerHTML = full; if (done) done(); return; }
      el.textContent = pl.slice(0, n);
    }, 28);
    typing = { t, el, full, done };
  }
  function finishTyping() { if (!typing) return false; clearInterval(typing.t); typing.el.innerHTML = typing.full; const d = typing.done; typing = null; if (d) d(); return true; }

  /* ---------- centras ---------- */
  const TABS = [['byla', 'Byla', 'folder'], ['map', 'Žemėlapis', 'map', '#d1493b'], ['people', 'Asmenys', 'badge', '#4caf7a'], ['items', 'Daiktai', 'wallet', '#e3c349'], ['envs', 'Vokai', 'envelope', '#5aa0d0'], ['notes', 'Užrašai', 'note'], ['board', 'Lenta', 'pin'], ['term', 'Terminalas', 'laptop'], ['accuse', 'Kaltinimas', 'lock']];
  function hub() {
    setScreen(`<div class="hub" id="hub"><div class="deskbg"></div><div class="view" id="view"></div><div class="top hud"><button class="btn" data-a="archive" style="padding:0 22px">◂</button><h2>${esc(CUR.title)}<small>${CUR.test ? 'BANDOMOJI BYLA' : 'BYLA Nr. ' + CUR.num}</small></h2><div class="wxh" id="wxh"></div>
      <div class="tabs">${TABS.map(([k, n, ic, col]) => `<button class="tabbtn ${view === k ? 'on' : ''}" data-a="tab" data-v="${k}">${ART.icon(ic)}${n}${col ? `<i class="ckey" style="background:${col}"></i>` : ''}<span class="dot hidden" id="dot-${k}"></span></button>`).join('')}</div></div></div>`);
    renderView();
  }
  function refreshDots() {
    if (!CS) return;
    for (const [k] of TABS) { const d = document.getElementById('dot-' + k); if (d) d.classList.toggle('hidden', !(CS.dots[k] && view !== k)); }
  }
  function tab(k, gatve) {
    if (k === 'map' && !gatve && CUR && yraMiestas()) CS.msec = 'M';
    voiceStop(); if (view !== k) protoOn = false; setTimeout(pauzCheck, 350);
    if (typing) finishTyping();
    termAsk = null; view = k; sub = null; dlg = null; hold = null; clearTimeout(glintT); CS.dots[k] = 0; save(); SND.play('click');
    stage.querySelectorAll('.tabbtn').forEach((b) => b.classList.toggle('on', b.dataset.v === k));
    renderView(); refreshDots();
  }
  function renderView() {
    const v = document.getElementById('view'); if (!v) return;
    CS.dots[view] = 0;
    stage.querySelectorAll('.tabbtn').forEach((b) => b.classList.toggle('on', b.dataset.v === view)); // nuėjus į vietą iš „Asmenų“ ar „Terminalo“, juostoje pažymimas „Žemėlapis“
    const f = { byla: vByla, map: vMap, people: vPeople, items: vItems, envs: vEnvs, notes: vNotes, board: vBoard, term: vTerm, accuse: vAccuse }[view];
    const hb = document.getElementById('hub'), kk = kfKoks(v);
    if (hb) hb.dataset.mode = sub ? 'scene' : view === 'map' ? 'map' : 'desk'; if (hb) hb.dataset.talk = sub && sub.type === 'talk' ? '1' : '';
    if (sub && sub.type === 'loc') v.innerHTML = vLoc(sub.id);
    else if (sub && sub.type === 'talk') { v.innerHTML = vTalk(sub.id); talkRender(); }
    else v.innerHTML = f();
    AUD.scene(); startWx(); wxHud();
    if (view === 'notes') CS.facts.forEach((x) => (x.n = 0));
    const mt = stage.querySelector('.tabbtn[data-v="map"]'); if (mt) { if (view === 'byla') mt.dataset.first = '1'; else delete mt.dataset.first; } // bylos apraše „OK“ veda į žemėlapį, o ne iš naujo paleidžia įvadą
    save(); refreshDots(); kfGrazinti(v, kk); autoFocus();
  }

  function vByla() {
    const b = CUR.brief;
    const msgs = CS.msgs.slice().reverse().map((id) => {
      const m = CUR.messages.find((x) => x.id === id); const p = person(m.from) || { name: m.from };
      return `<div class="msg"><div class="av">${p.look ? ART.face(p, 'calm') : ''}</div><div><div class="who">${esc(p.name)}<span>${esc(p.role || '')}</span></div><div class="tx">${fmt(m.text)}</div></div></div>`;
    }).join('') || '<div class="dim" style="padding:20px">Žinučių dar nėra.</div>';
    const cs = clueStat();
    const clues = cs.total ? `<div class="lbl" style="padding:18px 4px 0">Įkalčiai: ${cs.found} iš ${cs.total}${cs.lost ? ` · praleista ${cs.lost}` : ''}</div><div class="cluebar">${CUR.clues.map((c) => `<i class="${cond(c.f) ? 'on' : (c.lost && cond(c.lost) ? 'lost' : '')}"></i>`).join('')}</div>` : '';
    return `<div class="brief pad"><div class="paperbox scroll" style="max-height:900px"><h4>${esc(b.title)}</h4><div class="meta">${esc(b.meta)}</div>${b.paras.map((p) => `<p>${fmt(p)}</p>`).join('')}<div class="task">${fmt(b.task)}</div></div>
      <div style="display:flex;flex-direction:column;gap:18px;min-height:0"><div class="panel scroll" style="flex:1;padding:10px 20px">${clues}<div class="lbl" style="padding:14px 4px 0">Pranešimai</div>${msgs}</div>
      <div class="row"><button class="btn" data-a="replayIntro">${ART.icon('camera')} Įvadas</button><button class="btn" data-a="evening">Baigiam šiandien</button></div></div></div>`;
  }

  // žemėlapis – miesto dalys iš arti: viena dalis per visą ekraną, į gretimas – kairėn ir dešinėn. 'P' – pastato planas (kai byla vyksta viename name).
  // Didysis 1994 m. atlasas (lapai A1…I10) padėtas į tools/dev/atlasas – gali praversti kitam sezonui.
  const geoRaw = (l) => (((GAME.assets || {}).geo || {})[CUR.id] || {})[l.id];
  const DAL = () => (GAME.assets || {}).dalys || {};
  const atviros = () => CUR.locations.filter((l) => !l.parent && CS.locs.includes(l.id));
  const plane = (l) => !!l && CUR.map && CUR.map.kind === 'plan' && !geoRaw(l); // kambarys pastato plane
  const kurEsu = () => { if (CS.prie) return CS.prie; const e = CS.last && CUR._l[CS.last] ? extOf(CS.last) : null; return e ? e[0] : null; };
  function dalysYra() { const D = DAL(), o = []; for (const l of atviros()) { const e = extOf(l.id); if (e && D[e[0]] && !o.includes(e[0])) o.push(e[0]); } return o.sort((a, b) => D[a][0] - D[b][0]); }
  const dalyje = (k) => atviros().filter((l) => (extOf(l.id) || [])[0] === k);
  const nauja = (k) => dalyje(k).some((l) => !has('v:' + l.id));
  const skyKl = (img) => clk() ? ` li-${lightAt(now())} sky-${wxAt(now()).sky || 'clear'}${img && (img.indexOf('@') > 0 || (((GAME.assets || {}).svar || new Set()).has(img + '@diena') && lightAt(now()) !== 'diena')) ? ' hasvar' : ''}` : '';
  function vMap() {
    const D = dalysYra(); if (!D.includes(CS.msec) && !(CS.msec === 'P' && atviros().some(plane)) && !(CS.msec === 'M' && yraMiestas())) { const k = kurEsu(); CS.msec = !D.length ? 'P' : yraMiestas() ? 'M' : k && D.includes(k) ? k : D.find((x) => x !== 'ext_hq' && nauja(x)) || D[0]; }
    return CS.msec === 'P' ? vPlanas(D) : CS.msec === 'M' ? vMiestas(D) : vDalis(CS.msec, D);
  }
  // Kauno žemėlapis: visas miestas naktį, o vietoj lapų ir kvadratų – tikri vietų vaizdai. Paspaudus vaizdą, priartėjama prie tos miesto dalies.
  const MST = () => ((GAME.assets || {}).miestai || {})[CUR.id];
  const yraMiestas = () => !!MST() && dalysYra().length > 1;
  const kelVardas = (k) => { const L = dalyje(k), pl = (DAL()[k][3] || {})['@P']; const n = pl && L.some(plane) ? pl[3] : (L[0] || { name: '' }).name.replace(/, .*$| \(.*$/, '').replace(/^Vilnius: /, ''); const q = n.length > 26 && /„.+“/.exec(n); return q ? q[0] : n; };
  const laikas = (k) => { const L = dalyje(k), l = L[0], esu = kurEsu(), lz = CS.last && CUR._l[CS.last], T = (CUR.clock && CUR.clock.cost && CUR.clock.cost.travel) || 0; if (esu === k) return 'Jūs čia'; if (l.free) return 'Į kabinetą'; if (lz && lz.free && CS.ff && (extOf(CS.ff) || [])[0] === k) return 'Grįžti'; const min = (CUR.clock && CUR.clock.trip && CUR.clock.trip[l.id]) || T; return min ? (min >= 60 ? Math.round(min / 60) + ' val.' : min + ' min.') : 'Nueiti'; }; // iš kabineto grįžtama nemokamai
  function vMiestas(D) {
    const M = MST(), W0 = wxOf(), esu = kurEsu(); let c = '', g = '';
    const pirma = D.find((k) => k !== 'ext_hq' && nauja(k)) || esu;
    for (const k of D) {
      const p = M.t[k]; if (!p) continue; const [x, y, a, b] = p, nj = nauja(k), px = Math.max(a + 16, Math.min(a + 236, x)), py = y < b + 103 ? b + 8 : b + 198;
      g += `<path d="M${x},${y} L${px},${py}"/><circle cx="${x}" cy="${y}" r="${k === esu ? 13 : 9}" class="${k === esu ? 'esu' : nj ? 'nj' : ''}"/>`;
      c += `<button class="mkort ${nj ? 'nj' : ''} ${k === esu ? 'esu' : ''}" style="left:${a}px;top:${b}px" data-a="dalis" data-v="${k}"${k === pirma ? ' data-first="1"' : ''}><img src="${ART.base}img/s/${lightVar(k)}.webp" alt=""><b${kelVardas(k).length > 26 ? ' class="ilg i2"' : kelVardas(k).length > 19 ? ' class="ilg"' : ''}>${esc(kelVardas(k))}</b><small>${esc(DAL()[k][1])} · ${laikas(k)}</small>${nj ? '<i class="mdot"></i>' : ''}</button>`;
    }
    const r = M.l.map(([t, n, x, y]) => `<span class="raj r-${t}" style="left:${x}px;top:${y}px">${esc(n)}</span>`).join('');
    return `<div class="locfs miestas${skyKl('m@')}" id="miestas"><div class="scn mscn"><img class="mfon" src="${ART.base}img/s/miestas_${CUR.id}.webp" alt="">${r}<svg class="mgij" viewBox="0 0 1920 1080">${g}</svg></div>${W0 && W0.k && W0.k !== 'fog' ? `<canvas class="wx" data-k="${W0.k}" width="960" height="540"></canvas>` : ''}${M.a ? '<div class="mant"><b>KAUNAS</b><span>1994 m. žiema</span></div>' : ''}${c}<div class="mosm">Žemėlapio pagrindas © OpenStreetMap bendruomenė</div></div>`;
  }
  // miesto žemėlapis atveriamas iš gatvės
  function miestan() { if (!yraMiestas()) return; const k = CS.msec; CS.msec = 'M'; SND.play('paper2'); renderView(); if (lastInput === 'key') { const b = stage.querySelector(`.mkort[data-v="${k}"]`) || stage.querySelector('.mkort'); if (b) setKF(b); } }
  function vDalis(k, D) {
    const d = DAL()[k], img = lightVar(k), i = D.indexOf(k), esu = kurEsu(), W0 = wxOf(), T = (CUR.clock && CUR.clock.cost && CUR.clock.cost.travel) || 0;
    const L = dalyje(k), done = {}; let h = '';
    for (const id in d[3]) {
      const [x, y, po, vardas] = d[3][id]; const pl = id === '@P', ls = pl ? L.filter(plane) : L.filter((l) => l.id === id); if (!ls.length) continue;
      const l = ls[0], nj = ls.some((q) => !has('v:' + q.id)), min = l.free ? 0 : (CUR.clock && CUR.clock.trip && CUR.clock.trip[l.id]) || T; done[l.id] = 1;
      const lz = CS.last && CUR._l[CS.last], grz = lz && lz.free && CS.ff && (extOf(CS.ff) || [])[0] === k; /* iš kabineto grįžtama nemokamai */ const kas = esu === k ? 'Įeiti' : l.free ? 'Į kabinetą' : grz ? 'Grįžti' : !min ? 'Įeiti' : `Važiuoti · ${min >= 60 ? Math.round(min / 60) + ' val.' : min + ' min.'}`;
      h += `<button class="namas ${nj ? 'nj' : ''} ${po || ''}" style="left:${x}px;top:${y}px" data-a="durys" data-v="${id}"${nj ? ' data-first="1"' : ''}><i class="zd"></i><span class="lent"><b>${esc(vardas || l.name)}</b><small>${kas}</small>${nj && l.kodel ? `<em>${esc(l.kodel)}</em>` : ''}</span></button>`;
    }
    const rod = (n, kr) => n ? `<button class="mrod ${kr}" data-a="dalis" data-v="${n}" aria-label="${esc(DAL()[n][1])}"><i>${kr === 'l' ? '◂' : '▸'}</i><span>${esc(DAL()[n][1])}</span>${nauja(n) ? '<b class="mdot"></b>' : ''}</button>` : '';
    const lin = D.length > 1 ? `<div class="mlin">${D.map((n) => `<button class="mst ${n === k ? 'on' : ''} ${n === esu ? 'esu' : ''}" data-a="dalis" data-v="${n}"><i></i><span>${esc(DAL()[n][1])}</span>${n !== k && nauja(n) ? '<b class="mdot"></b>' : ''}</button>`).join('')}</div>` : '';
    [D[i - 1], D[i + 1]].forEach((n) => { if (n) { const q = new Image(); q.src = `${ART.base}img/s/${lightVar(n)}.webp`; } }); // gretimi vaizdai – iš anksto, kad perėjimas netrūkčiotų
    const vt = (extOf(L[0].id) || [])[1] || d[1];
    return `<div class="locfs miest${skyKl(img)}" id="miest" data-k="${k}"><div class="scn mscn"><div class="sv"><img src="${ART.base}img/s/${img}.webp" alt=""></div></div><div class="vig"></div>${W0 && W0.k ? `<canvas class="wx" data-k="${W0.k}" width="960" height="540"></canvas>` : ''}
      <div class="lname2">${esc(vt)}</div>${h}${yraMiestas() ? `<button class="btn sm mvis" data-a="miestan">${ART.icon('map')} Visas Kaunas</button>` : ''}${rod(D[i - 1], 'l')}${rod(D[i + 1], 'r')}${lin}</div>`;
  }
  function vPlanas(D) {
    const m = CUR.map, open = atviros();
    const list = open.filter((l) => plane(l) && l.pin).map((l) => ({ l, X: l.pin[0] * 1.2, Y: l.pin[1] * 1.2 })).sort((a, b) => a.Y - b.Y);
    // žymės ir jų pavadinimai be persidengimų: pavadinimas po žyme, dešinėje, kairėje arba virš jos
    const boxes = list.map((q) => [q.X - 42, q.Y - 90, 84, 90]);
    const hit = (r) => r[0] < 8 || r[1] < 150 || r[0] + r[2] > 1912 || r[1] + r[3] > 1070 || boxes.some((b) => r[0] < b[0] + b[2] && r[0] + r[2] > b[0] && r[1] < b[1] + b[3] && r[1] + r[3] > b[1]);
    const pins = list.map((q) => {
      const { l, X, Y } = q; const vis = has('v:' + l.id);
      const w = Math.round(l.name.length * 12.2 + 30), h = 36;
      const opts = [[X - w / 2, Y + 4], [X + 46, Y - 62], [X - 46 - w, Y - 62], [X - w / 2, Y - 132], [X - w / 2, Y + 44], [X + 46, Y - 20], [X - 46 - w, Y - 20]];
      const pos = opts.find(([x, y]) => !hit([x, y, w, h])) || opts[0];
      boxes.push([pos[0], pos[1], w, h]);
      return `<button class="pin ${vis ? 'visited' : ''}" style="left:${X}px;top:${Y}px" data-a="loc" data-v="${l.id}">${vis ? '' : '<span class="ring"></span>'}<span class="hd">${ART.icon(l.icon || 'gps')}</span><span class="nm" style="left:${Math.round(pos[0] - (X - 38))}px;top:${Math.round(pos[1] - (Y - 84))}px;width:${w}px">${esc(l.name)}</span></button>`;
    }).join('');
    const pk = list.length && (extOf(list[0].l.id) || [])[0], kt = D.some((n) => n !== pk && nauja(n));
    const lauk = pk && D.includes(pk) ? `<div class="msecs"><button class="btn sm pri" data-a="dalis" data-v="${pk}">◂ Į gatvę${kt ? '<i class="mdot"></i>' : ''}</button></div>` : '';
    // aplankyti kambariai plane „užsidega“: matosi, kaip jie atrodo
    const nuo = list.filter((q) => has('v:' + q.l.id)).map(({ l }) => { const q = (m.rooms || []).find((z) => l.pin[0] > z.x && l.pin[0] < z.x + z.w && l.pin[1] > z.y && l.pin[1] < z.y + z.h), im = locImg(l); return q && im ? `<div class="pnuo" style="left:${q.x * 1.2 + 4}px;top:${q.y * 1.2 + 4}px;width:${q.w * 1.2 - 8}px;height:${q.h * 1.2 - 8}px"><img src="${ART.base}img/s/${im}.webp" alt=""></div>` : ''; }).join('');
    return `<div class="mapwrap">${ART.planMap(m)}${nuo}${nuo ? `<svg class="plead pzym" viewBox="0 0 1600 900">${ART.planZym(m)}</svg>` : ''}${pins}</div>${lauk}`;
  }
  // perėjimas į gretimą miesto dalį: senas vaizdas išslenka, naujas atslenka iš tos pačios pusės
  function eikDalin(k, zum) {
    const D = dalysYra(); if (!D.includes(k) || CS.msec === k) return;
    const mz = CS.msec === 'M' && document.querySelector('#miestas .mscn'), mt = MST() && MST().t[k];
    if (mz && mt && !zum && !window.__NOTRAVEL && !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) { // žemėlapis priartėja prie vietos, tada atsiveria gatvė
      if (Date.now() - eina < 900) return; eina = Date.now(); const cs0 = CS; mz.style.transformOrigin = `${mt[0]}px ${mt[1]}px`; mz.classList.add('zum'); document.getElementById('miestas').classList.add('eina'); SND.play('steps', { vol: 0.5 });
      setTimeout(() => { if (view === 'map' && !sub && CS === cs0 && CS.msec === 'M' && mz.isConnected) eikDalin(k, true); }, 620); return;
    }
    const el = document.querySelector('#miest .mscn'), ramu = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const senas = el && !ramu ? el.cloneNode(true) : null, kr = CS.msec === 'P' || CS.msec === 'M' ? 0 : D.indexOf(k) > D.indexOf(CS.msec) ? 1 : -1;
    CS.msec = k; if (!zum) SND.play('steps', { vol: 0.5 }); renderView();
    const nw = document.getElementById('miest'); if (nw && zum) nw.classList.add('atsk');
    if (nw && senas && kr) { senas.className = 'scn mscn senas ' + (kr > 0 ? 'isK' : 'isD'); nw.insertBefore(senas, nw.firstChild); nw.classList.add('slenka'); const sv = nw.querySelector('.mscn:not(.senas)'); sv.classList.add(kr > 0 ? 'inD' : 'inK'); setTimeout(() => { senas.remove(); sv.classList.remove('inD', 'inK'); nw.classList.remove('slenka'); }, 760); }
    if (lastInput === 'key' && nw) { const b = nw.querySelector('.namas[data-first]') || nw.querySelector('.namas'); if (b) setKF(b); }
  }
  // durys: jei jau esame šioje gatvėje – priartėjame ir įeiname, jei ne – pirmiausia nuvažiuojame
  let eina = 0;
  function durys(v, btn) {
    if (Date.now() - eina < 900 || trvT) return; const k = CS.msec, d = DAL()[k]; if (!d) return;
    const cs0 = CS, pl = v === '@P', cia = kurEsu() === k, eik = () => { if (CS !== cs0 || !CS) return; if (pl) { CS.prie = k; CS.msec = 'P'; SND.play('door'); renderView(); } else openLoc(v); };
    if (pl && !cia) { const l = dalyje(k).find(plane); const from = CS.last; keliasKainuoja(l.id, from); checkTriggers(); if (S.travel && !window.__NOTRAVEL) travel(from, l.id, eik); else eik(); return; }
    const sc = document.querySelector('#miest .mscn'); if (!cia || !sc || window.__NOTRAVEL || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) { eik(); return; }
    eina = Date.now(); const [x, y] = d[3][v]; sc.style.transformOrigin = `${x}px ${y}px`; sc.classList.add('artyn'); document.getElementById('miest').classList.add('eina'); SND.play('steps', { vol: 0.6 }); setTimeout(() => { if (view === 'map' && !sub && CS === cs0 && CS.msec === k && sc.isConnected) eik(); }, 520); // per tą pusę sekundės galėjo būti paspausta kas nors kita
  }

  function spotsOf(l) { return (l.spots || []).filter((s) => cond(s.when)); }
  // Kur dabar yra žmogus: pirmoji tinkanti p.at taisyklė. Be p.at – žmogus pasiekiamas iš asmenų sąrašo (sena tvarka).
  function whereIs(p) {
    if (!p || !p.at) return null;
    for (const r of p.at) if (cond(r.when)) return r.loc ? r : null;
    return null;
  }
  function figsAt(locId) {
    if (window.__FIGALL) { const o = []; CUR.people.forEach((p) => (p.at || []).forEach((r) => { if (r.loc === locId) o.push([Object.assign({}, p, { id: p.id }), r]); })); return o; } // tik bandymams: visos galimos vietos
    return CUR.people.filter((p) => CS.known.includes(p.id)).map((p) => [p, whereIs(p)]).filter(([, r]) => r && r.loc === locId);
  }
  function locImg(l) { let im = l.img; for (const v of l.imgs || []) if (cond(v.when)) { im = v.img; break; } return sceneVar(im, l); }
  const SX = 1920 / 1000, SY = 1080 / 560;
  const pick = (a) => a[Math.floor(Math.random() * a.length)];
  const LOOK = ['Nieko ypatingo.', 'Čia nieko nematau.', 'Nieko nesimato.', 'Tuščia. Nieko įdomaus.', 'Hmm… ne, nieko.', 'Čia nieko naudingo.', 'Nieko, į ką verta žiūrėti.'];
  const DARKL = ['Per tamsu – nieko neįžiūriu.', 'Tamsu kaip maiše. Reikia šviesos.', 'Nieko nematau – per tamsu.'];
  const WRONG = ['Ne, čia tai nepadės.', 'Nemanau, kad čia to reikia.', 'Čia tai netinka.', 'Hmm… ne, ne čia.'];
  let hold = null;          // daiktas rankoje (pasirinktas iš juostos apačioje)
  let glintT = null;        // atsitiktinis daiktų sublizgėjimas
  let lookCd = 0;
  const isLight = () => hold && (CUR.items[hold] || {}).light;
  // žmogus įtapytas į sceną (tools/zmones.py): savo mastelis, šviesa, šešėlis, o priekyje stovintys baldai jį uždengia
  const ZS = 1920 / 344, zb = ([x, y, w, h]) => `left:${(x * ZS).toFixed(1)}px;top:${(y * 5.625).toFixed(1)}px;width:${(w * ZS).toFixed(1)}px;height:${(h * 5.625).toFixed(1)}px`;
  function figHtml(p, r, cls, delay, img) {
    const i = r.i != null ? r.i : (p.at || []).indexOf(r); const k = `${img}~${p.id}${i}`, z = (GAME.zm || {})[k];
    const src = (n) => `${ART.base}img/z/${encodeURIComponent(n)}.webp`, dl = delay ? `;animation-delay:${delay}ms` : '';
    if (z && z[0]) return `${z[1] ? `<img class="figs ${cls || ''}" style="${zb(z[1])}${dl}" src="${src(k + '~s')}" alt="">` : ''}<button class="fig zm ${cls || ''}" style="${zb(z[0])};z-index:${71 + Math.round((r.y || 500) / 40)}${dl}" data-a="talk" data-v="${p.id}" aria-label="${esc(p.name)}"><img src="${src(k)}" alt=""><span class="nm">${esc(p.name)}</span></button>`;
    const h = Math.round(344 * (r.s || 1) * SY);
    return `<button class="fig ${r.flip ? 'flip' : ''} ${cls || ''}" style="left:${Math.round(r.x * SX)}px;top:${Math.round(r.y * SY)}px;height:${h}px;z-index:${3 + Math.round(r.y / 10)}${dl}" data-a="talk" data-v="${p.id}" aria-label="${esc(p.name)}"><img src="${ART.base}img/f/${p.id}.webp" alt=""><span class="nm">${esc(p.name)}</span></button>`;
  }
  // priekinio plano sluoksniai (pvz. stalas), kad žmogus stovėtų UŽ jo: tas pats vaizdas, apkarpytas daugiakampiu
  function fgHtml(l, img) {
    return (l.fg || []).filter((f) => cond(f.when)).map((f) => f.m ? `<div class="fgl" style="z-index:${3 + Math.round((f.y || 600) / 10)}"><div class="sv"><img src="${ART.base}img/fg/${f.m}.webp" alt=""></div></div>` : `<div class="fgl" style="z-index:${3 + Math.round((f.y || 600) / 10)};clip-path:polygon(${f.p.map(([x, y]) => `${(x / 10).toFixed(2)}% ${(y / 5.6).toFixed(2)}%`).join(',')})"><div class="sv"><img src="${ART.base}img/s/${img}.webp" alt=""></div></div>`).join('');
  }
  // scenos sluoksnis: žmonės (su atsiradimo / dingimo efektu), priekinis planas, nematomi daiktų taškai
  function sceneLayer(l) {
    pazink();
    const sp = spotsOf(l); const img = locImg(l);
    const figs = figsAt(l.id);
    CS.seen = CS.seen || {};
    const prev = CS.seen[l.id]; const now = {};
    let h = '', moved = false, d = 0;
    for (const [p, r] of figs) {
      now[p.id] = [r.x, r.y, r.s || 1, r.flip ? 1 : 0, (p.at || []).indexOf(r)];
      const isNew = prev && !prev[p.id];
      if (isNew) { moved = true; d += 250; }
      h += figHtml(p, r, isNew ? 'fin' : '', isNew ? d : 0, img);
    }
    if (prev) for (const pid in prev) if (!now[pid]) { const p = CUR._p[pid]; if (!p) continue; const [x, y, sc, fl, ix] = prev[pid]; moved = true;
      // išeina jums matant (ne po pokalbio) – trumpai pasakoma, kas nutiko
      { const lv = p.leave && p.leave.find((q) => cond(q.when)); if (lv && !CS.flags['lv:' + pid]) { CS.flags['lv:' + pid] = 1; setTimeout(() => toast(null, esc(lv.text), p), 300); } }
      h += figHtml(p, { x, y, s: sc, flip: fl, i: ix == null ? -1 : ix }, 'fout', 0, img); }
    CS.seen[l.id] = now;
    if (!GAME.zm) h += fgHtml(l, img);
    h += sp.map((s) => { const r = Math.round((s.r || 50) * SX * 2); return `<button class="hot2" style="left:${Math.round(s.x * SX)}px;top:${Math.round(s.y * SY)}px;width:${r}px;height:${r}px" data-a="spot" data-v="${s.id}" aria-label="${esc(s.label)}"><i class="gl"></i><span class="nm">${esc(s.label)}</span></button>`; }).join('');
    return { h, moved };
  }
  function beltHtml() {
    const tools = CS.items.filter((id) => (CUR.items[id] || {}).tool);
    if (hold && !tools.includes(hold)) hold = null;
    if (!tools.length) return '';
    const it = hold && CUR.items[hold];
    return tools.map((id) => `<button class="tool ${hold === id ? 'on' : ''}" data-a="hold" data-v="${id}" aria-label="${esc(CUR.items[id].n)}">${ART.icon(CUR.items[id].i)}</button>`).join('') + `<span class="hl">${it ? 'Rankoje: <b>' + esc(it.n) + '</b>' : 'Daiktai'}</span>`;
  }
  // scenos būsenos: paimti daiktai dingsta, atrakinti stalčiai lieka atidaryti (GAME.assets.ov + GAME.ov)
  function ovHtml(l, img, was) {
    const R = ((GAME.assets || {}).ov || {})[CUR.id + '.' + l.id]; if (!R || !img || !GAME.ov) return ''; const base = img.split('@')[0];
    return R.map(([n, c]) => { const q = c && typeof c === 'object' && !Array.isArray(c) ? c[base] : c; const k = GAME.ov[img + '~' + n] ? img + '~' + n : base + '~' + n, b = GAME.ov[k]; if (!b || !q || !cond(q)) return ''; const f = (v, m) => (v / m * 100).toFixed(3) + '%'; return `<img class="ovi${was && !was.includes(n) ? ' nu' : ''}" data-n="${n}" src="${ART.base}img/o/${encodeURIComponent(k)}.webp" alt="" style="left:${f(b[0], 344)};top:${f(b[1], 192)};width:${f(b[2], 344)};height:${f(b[3], 192)}">`; }).join('');
  }
  function vLoc(id) {
    const l = CUR._l[id];
    const img = locImg(l);
    const L = sceneLayer(l);
    const back = l.parent ? `<button class="btn sm" data-a="loc" data-v="${l.parent}">◂ Atgal</button>` : `<button class="btn sm" data-a="gatve">◂ ${CS.msec === 'P' ? 'Planas' : 'Į gatvę'}</button>`;
    if (L.moved) setTimeout(() => { const sc = document.querySelector('.locfs .scn'); if (sc) { sc.classList.remove('refocus'); void sc.offsetWidth; sc.classList.add('refocus'); } SND.play('steps', { vol: 0.6 }); }, 60);
    const skyC = clk() && l.room === 'out' && !l.parent ? ` li-${lightAt(now())} sky-${wxAt(now()).sky || 'clear'}${img && (img.indexOf('@') > 0 || (((GAME.assets || {}).svar || new Set()).has(img.replace(/_b$/, '') + '@diena') && lightAt(now()) !== 'diena')) ? ' hasvar' : ''}` : '';
    return `<div class="locfs s2${skyC} ${l.dark ? 'dark' : ''} ${isLight() ? 'lit' : ''} ${hold ? 'holding' : ''}" id="locfs"><div class="scn">${ART.view(Object.assign({}, l.scene, img ? { img } : {}))}<div class="ovl" id="ovl">${ovHtml(l, img)}</div></div><div class="vig"></div>${(() => { const w = wxOf(); return w && w.k && l.room === 'out' && !l.parent ? `<canvas class="wx" data-k="${w.k}" width="960" height="540"></canvas>` : ''; })()}
      <button class="look" data-a="look" tabindex="-1" aria-hidden="true"></button><div class="slayer" id="slayer">${L.h}</div><div class="darkov"></div>
      <div class="lctl">${back}<button class="btn sm" data-a="lookAround">Apsidairyti</button>${atHQ(id) ? `<button class="btn sm" data-a="tab" data-v="term">${ART.icon('laptop')} Terminalas</button>` : ''}</div><div class="lname2">${esc(l.name)}</div>
      <div class="belt" id="belt">${beltHtml()}</div>
      <div class="mono" id="mono"><div class="ml"><span class="who" id="monowho"></span><span class="tx" id="monotx"></span></div><div class="acts" id="monoacts"></div></div></div>`;
  }
  function refreshScene() {
    const l = CUR._l[sub.id]; const el = document.getElementById('slayer'); if (!el) return;
    const L = sceneLayer(l); el.innerHTML = L.h;
    const ov = document.getElementById('ovl'); if (ov) { const was = [...ov.querySelectorAll('.ovi')].map((x) => x.dataset.n); const h = ovHtml(l, locImg(l), was); ov.innerHTML = h; }
    const b = document.getElementById('belt'); if (b) b.innerHTML = beltHtml();
    const lf = document.getElementById('locfs'); if (lf) { lf.classList.toggle('lit', !!isLight()); lf.classList.toggle('holding', !!hold); }
    if (L.moved) { const sc = document.querySelector('.locfs .scn'); if (sc) { sc.classList.remove('refocus'); void sc.offsetWidth; sc.classList.add('refocus'); } SND.play('steps', { vol: 0.6 }); }
  }
  // detektyvo mintys apačioje: be fono, balti rašomi žodžiai
  function mono(text, acts, who, vt) {
    const tx = document.getElementById('monotx'); if (!tx) return;
    delete document.getElementById('mono').dataset.rd;
    if (S.mv !== false && vt !== null) voice('linas', vt || text); else voiceStop();
    document.getElementById('monowho').textContent = who === '' ? '' : (who || 'Tu:');
    const ac = document.getElementById('monoacts'); ac.innerHTML = '';
    document.getElementById('mono').classList.add('on');
    typeInto(tx, text, () => { if (acts) { ac.innerHTML = acts; if (lastInput === 'key') { const f = ac.querySelector('button'); if (f) setKF(f); } } });
  }
  function startGlint() {
    clearTimeout(glintT);
    const tick = () => {
      const lf = document.getElementById('locfs'); if (!lf || !sub || sub.type !== 'loc') return;
      const l = CUR._l[sub.id];
      const hs = [...lf.querySelectorAll('.hot2')].filter((b) => !has(`s:${l.id}.${b.dataset.v}`));
      if (hs.length && !(l.dark && !isLight())) { const b = pick(hs); b.classList.remove('glint'); void b.offsetWidth; b.classList.add('glint'); }
      glintT = setTimeout(tick, 14000 + Math.random() * 22000);
    };
    glintT = setTimeout(tick, 6000 + Math.random() * 9000);
  }
  function lookAround() {
    const lf = document.getElementById('locfs'); if (!lf) return;
    const l = CUR._l[sub.id];
    if (Date.now() < lookCd) { mono('Jau apsidairiau. Reikia pažiūrėti atidžiau.'); return; }
    lookCd = Date.now() + 20000;
    if (l.dark && !isLight()) { mono(pick(DARKL)); return; }
    const hs = [...lf.querySelectorAll('.hot2')].filter((b) => !has(`s:${l.id}.${b.dataset.v}`));
    hs.forEach((b, k) => setTimeout(() => { b.classList.remove('glint'); void b.offsetWidth; b.classList.add('glint'); }, 300 + k * 450));
    mono(hs.length ? 'Apsidairau… kai kas patraukia akį.' : 'Atrodo, čia viską jau apžiūrėjau.');
  }
  function setLight(x, y) { const lf = document.getElementById('locfs'); if (lf) { lf.style.setProperty('--lx', x + 'px'); lf.style.setProperty('--ly', y + 'px'); } }
  // kelionė tarp pastatų: vaizdas pro troleibuso / taksi langą, pirmą kartą – ir pastato išorė su rajonu
  const extOf = (id) => { const E = ((GAME.assets || {}).ext || {})[CUR.id] || {}; const l = id && CUR._l[id]; return l ? E[l.parent || id] : null; };
  // pro kurį 1994 m. pastatą važiuojame: arčiausiai maršruto (iki ~300 m), nematytas šioje byloje – visada, matytas – kartais
  function lmOnRoute(from, to) {
    const LM = (GAME.assets || {}).lm; if (!LM || !from || !CUR._l[from]) return null;
    const top = (x) => { const l = CUR._l[x]; return l && l.parent ? CUR._l[l.parent] : l; };
    const ga = geoRaw(top(from)), gb = geoRaw(top(to)); if (!ga || !gb || ga[0] !== 'A' || gb[0] !== 'A') return null;
    const a = [ga[1], ga[2]], b = [gb[1], gb[2]], vx = b[0] - a[0], vy = b[1] - a[1], L2 = vx * vx + vy * vy; if (L2 < 400) return null;
    let best = null, bd = 1e9;
    for (const k in LM) {
      const p = LM[k]; const t = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2; if (t < 0.08 || t > 0.92) continue;
      const d = Math.hypot(a[0] + t * vx - p[0], a[1] + t * vy - p[1]); if (d > 42) continue;
      const sc = d + (has('lm:' + k) ? 60 : 0); if (sc < bd) { bd = sc; best = k; }
    }
    if (best && has('lm:' + best) && Math.random() > 0.4) return null;
    return best;
  }
  const RADIO = ['rd_01', 'rd_02', 'rd_03', 'rd_04', 'rd_05', 'rd_06', 'rd_07', 'rd_08', 'rd_09', 'rd_10', 'rdm_1', 'rdm_2', 'rdm_3', 'rdm_4', 'rdm_5', 'rdm_6'];
  let trvT = null;
  function travel(from, id, done) {
    const e = extOf(id), f = extOf(from);
    if (!S.travel || !e || window.__NOTRAVEL || CUR._l[id].parent) return done();
    const firstExt = !has('ext:' + e[0]);
    let tk = ((GAME.assets || {}).travel || {})[id] || 'tr_trolley';
    if (tk === 'tr_trolley' && !isNight()) tk = 'tr_day';
    tk = lightVar(tk);
    const tb = tk.split('@')[0], snd = tb === 'tr_day' ? 'tr_trolley' : tb;
    const l = CUR._l[id];
    const el = document.createElement('div'); el.className = 'trv'; el.dataset.a = 'trvSkip';
    const W0 = wxOf(), sky = wxAt(now()).sky;
    el.innerHTML = `<div class="trvf"></div>${W0 && W0.k ? `<canvas class="wx trvwx" data-k="${W0.k}" width="960" height="540"></canvas>` : ''}${sky === 'fog' ? '<div class="trvfog"></div>' : ''}`;
    const fbox = el.querySelector('.trvf');
    const frames = [];
    frames.push([tk, '', '', 1500]);
    { const k = lmOnRoute(from, id); if (k) { const m = GAME.assets.lm[k]; CS.flags['lm:' + k] = 1; frames.push([lightVar('lm_' + k), m[2], m[3], 2400]); } }
    if (firstExt && !(DAL()[e[0]] && document.getElementById('miest'))) frames.push([lightVar(e[0]), l.name, e[1], 2600]); // žemėlapyje šis pastatas jau matytas
    CS.flags['ext:' + e[0]] = 1;
    try { SND.play(snd, { vol: 0.8 }); } catch (er) { /* */ }
    // automobilio / troleibuso radijas: 1994 m. žinių nuotrupos ir to meto muzika
    if (Math.random() < 0.75) { const T = (GAME.radio || { talk: {} }).talk, L0 = Array.isArray(S.rdLast) ? S.rdLast : []; const R = RADIO.concat(Object.keys(T).filter((k) => T[k][3] <= 6.6 && rdOk(T[k][2])).map((k) => 'rx_' + k)).filter((r) => !L0.includes(r)); const r = R[Math.floor(Math.random() * R.length)]; S.rdLast = L0.concat(r).slice(-24); setTimeout(() => { if (trvT) SND.play(r, { vol: 0.5, eteris: 1 }); }, 700); }
    stage.appendChild(el);
    let i = 0;
    const cs0 = CS;
    const fin = () => { clearTimeout(trvT); trvT = null; try { window.AUDIO.eterisStop(); } catch (er) { /* */ } /* išlipus automobilio radijas nutyla */ if (CS !== cs0) { el.remove(); return; } el.classList.add('out'); setTimeout(() => el.remove(), 380); A.trvSkip = () => {}; done(); };
    const show = () => {
      if (i >= frames.length) return fin();
      const [img, nm, dist, ms] = frames[i++];
      { const wc = el.querySelector('canvas.trvwx'); if (wc) wc.classList.toggle('inveh', img.startsWith('tr_')); }
      fbox.innerHTML = `<div class="trvi ${img.startsWith('tr_') ? 'pan' : 'zoom'}"><div class="sv"><img src="img/s/${img}.webp" alt=""></div></div>${nm ? `<div class="trvc"><b>${esc(nm)}</b><span>${esc(dist)}</span></div>` : ''}`;
      trvT = setTimeout(show, ms);
    };
    A.trvSkip = () => { if (i < frames.length) { clearTimeout(trvT); show(); } else fin(); };
    show();
    const wcv = el.querySelector('canvas.trvwx'); if (wcv) startWx(wcv);
  }
  function openLoc(id, quiet, tada) {
    // iš žemėlapio einame iš ten, kur buvome paskutinį kartą: kitas to paties pastato kambarys – ne kelionė per miestą
    const from = sub && sub.type === 'loc' ? sub.id : (sub && sub.type === 'talk' && sub.loc) || (CS && CS.last && CUR && CUR._l[CS.last] ? CS.last : null);
    const e = CUR && CUR._l[id] ? extOf(id) : null, toli = !!e && !CUR._l[id].parent && kurEsu() !== e[0];
    if (toli && !quiet) { keliasKainuoja(id, from); checkTriggers(); }
    if (toli && !quiet && !trvT && S.travel && !window.__NOTRAVEL) { travel(from, id, () => { openLoc2(id, quiet); if (tada) tada(); }); return; }
    openLoc2(id, quiet); if (tada) tada();
  }
  // jaukus kabinetas (free) laiko nekainuoja: nei užsukti, nei grįžti ten, iš kur atėjote
  function keliasKainuoja(id, from) {
    const tp = (x) => { const q = x && CUR._l[x]; return q ? q.parent || q.id : null; }, nm = (x) => (extOf(x) || [])[0], ff = tp(from) && CUR._l[tp(from)].free;
    if (CUR._l[id].free) { if (tp(from) !== id) CS.ff = tp(from); } else if (!(ff && CS.ff && nm(CS.ff) === nm(id))) tick('travel', (CUR.clock && CUR.clock.trip && CUR.clock.trip[id]) || null);
  }
  function openLoc2(id, quiet) {
    if (!CUR || !CUR._l[id]) return;
    voiceStop();
    if (!quiet && !(sub && sub.type === 'loc' && sub.id === id)) SND.play(CUR._l[id].sfx || 'steps');
    if (typing) finishTyping();
    const atejo = !(sub && ((sub.type === 'loc' && sub.id === id) || (sub.type === 'talk' && sub.loc === id)));
    sub = { type: 'loc', id }; view = 'map'; CS.last = id; CS.prie = null; { const l0 = CUR._l[CUR._l[id].parent || id]; CS.msec = plane(l0) ? 'P' : (extOf(id) || [])[0] || CS.msec; }
    const first = !has('v:' + id); CS.flags['v:' + id] = 1;
    if (first && !CUR._l[id].free) tick('look', CUR._l[id].min);
    if (wxChanged) { wxChanged = false; checkTriggers(); }
    ieina = atejo;
    // atėjus iš kitur, seniai išėjusio žmogaus tiesiog nebėra – jis neišnyksta prieš akis
    if (atejo && CS.seen && CS.seen[id]) { pazink(); const yra = figsAt(id).map(([p]) => p.id); for (const k in CS.seen[id]) if (!yra.includes(k)) delete CS.seen[id][k]; }
    renderView(); ieina = false;
    const l = CUR._l[id];
    if (first && l.arrive) { apply(l.arrive); }
    duoSend('l', l.parent || l.id);
    if (first && l.desc) mono(l.desc, '', '');
    startGlint();
    checkTriggers();
    if (termGo) { const g = termGo; termGo = false; if (g && id === 'hq' && !first) tab('term'); }
  }
  // pastabos telefone: televizorius išsiunčia šios scenos pastebėjimus, telefonas parodo abu (arba vieną, jei žaidžiama dviem telefonais)
  let duoOff = false, duoLast = '';
  function duoSend(kind, id) {
    if (duoOff || S.duo === false || !CUR || !CUR.duo) return; const D = (CUR.duo[kind] || {})[id]; if (!D) return;
    const o = kind === 'p' ? CUR._p[id] : CUR._l[id]; const key = CUR.id + kind + id; if (key === duoLast || !o) return; duoLast = key;
    try { fetch('api/duo', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ t: o.name, r: kind === 'p' ? 'Pokalbis' : 'Vieta', s: D.s, k: D.k }) }).then((r) => { if (r.status === 503 || r.status === 404) duoOff = true; }, () => {}); } catch (e) { /* */ }
  }
  function gainHtml(ids) {
    return (ids || []).map((g) => { const it = CUR.items[g]; return it ? `<div class="gain">${ART.icon(it.i)}+ ${esc(it.n)}${it.tool ? ' <small>(naudokite iš juostos apačioje)</small>' : ''}</div>` : ''; }).join('');
  }
  let lastRadio = 0; // radijas vietose: paspaudus groja žinios ir muzika, bet ne kelis kartus vienu metu
  function doSpot(sid, codeOk, askCode) {
    if (typing) finishTyping();
    const l = CUR._l[sub.id]; const s = l.spots.find((x) => x.id === sid); if (!s) return;
    const key = `s:${l.id}.${s.id}`, ukey = `u:${l.id}.${s.id}`;
    const btn = document.querySelector(`.hot2[data-v="${sid}"]`);
    if (btn) { const r = btn.getBoundingClientRect(), st = document.getElementById('stage').getBoundingClientRect(), k = st.width / 1920; setLight((r.left + r.width / 2 - st.left) / k, (r.top + r.height / 2 - st.top) / k); }
    const it = hold && CUR.items[hold];
    let used = false;
    if (hold) {
      const alt = s.uses && s.uses[hold];
      if (s.need === hold && !has(ukey)) { CS.flags[ukey] = 1; used = true; SND.play(s.useSfx || (it.light ? 'click' : 'item')); if (!it.light) hold = null; }
      else if (alt) { const k2 = `${ukey}.${hold}`; const f = !has(k2); CS.flags[k2] = 1; if (f) { apply(alt); SND.play(alt.sfx || 'reveal', { vol: 0.6 }); } if (!it.light) hold = null; refreshScene(); mono(alt.text, gainHtml(f ? alt.give : null) + (alt.zoom ? `<div class="row"><button class="btn sm ghost" data-a="loc" data-v="${alt.zoom}">${ART.icon('magnifier')} Apžiūrėti iš arčiau</button></div>` : '')); checkTriggers(); save(); return; }
      else if (!it.light) { SND.play('wrong'); mono(pick(WRONG)); return; }
    }
    if (l.dark && !isLight() && !s.lit) { SND.play('click'); mono(s.darkText || pick(DARKL)); return; }
    if (s.need && !has(ukey) && !used) { SND.play('click'); mono(s.needText || 'Kažko čia trūksta…'); return; }
    if (s.req && !cond(s.req)) { SND.play('click'); mono(s.lock || 'Kol kas čia nieko naujo nepastebiu.'); return; }
    if (s.puzzle && !has('p:' + s.puzzle)) { openPuzzle(s.puzzle, () => doSpot(sid, codeOk)); return; }
    if (s.code && !has(key) && !codeOk) {
      const kp = () => keypad(s.codeQ || 'Įveskite kodą', (v) => { if (v === String(s.code)) { closeModal(); SND.play('unlock'); doSpot(sid, true); } else { SND.play('wrong'); toast('lock', s.codeWrong || 'Neteisingai.'); } });
      if (s.pre && !askCode) { SND.play('click'); mono(s.pre, `<div class="row">${s.media ? mediaBtn(s.media) : ''}<button class="btn sm ghost" data-a="spotCode" data-v="${sid}">⌨ ${esc(s.codeBtn || 'Įvesti')}</button></div>`); return; }
      kp(); return;
    }
    const first = !has(key);
    CS.flags[key] = 1;
    if (first) apply(s);
    refreshScene();
    const acts = gainHtml(first ? s.give : null) + `<div class="row">${s.media ? mediaBtn(s.media) : ''}${s.zoom ? `<button class="btn sm ghost" data-a="loc" data-v="${s.zoom}">${ART.icon('magnifier')} Apžiūrėti iš arčiau</button>` : ''}</div>`;
    if (s.radio && l.id === 'hq' && GAME.radio) { // kabineto radijas groja nuolat; paspaudus – valdymas ir tai, kas dabar sakoma
      if (first && s.radio.startsWith('rd_') && S.radio !== false) { rdQ = [s.radio]; if (window.AUDIO && window.AUDIO.radioNext) window.AUDIO.radioNext(); }
      rdPanel(first ? s.text : ''); save(); checkTriggers(); return;
    }
    if (s.radio && Date.now() - lastRadio > 15000) { lastRadio = Date.now(); SND.play(s.radio, { vol: 0.75 }); }
    mono((used && s.useText ? s.useText + ' ' : '') + s.text, acts, undefined, s.radio ? null : s.text);
    if (first && !s.radio) SND.play(s.give && s.give.length ? 'item' : (s.sfx || 'paper2'));
    if (btn && lastInput === 'key') { const b2 = document.querySelector(`.hot2[data-v="${sid}"]`); if (b2) setKF(b2); }
    save(); checkTriggers();
  }
  function lookEmpty(ev) {
    if (typing) { finishTyping(); return; }
    const l = CUR._l[sub.id];
    if (ev && ev.clientX != null) { const st = document.getElementById('stage').getBoundingClientRect(), k = st.width / 1920; setLight((ev.clientX - st.left) / k, (ev.clientY - st.top) / k); }
    if (hold && !isLight()) { mono(pick(WRONG)); return; }
    mono(l.dark && !isLight() ? pick(DARKL) : pick(LOOK));
  }
  function holdItem(id) {
    hold = hold === id ? null : id; SND.play(hold ? 'item' : 'click', { vol: 0.5 });
    const lf = document.getElementById('locfs');
    if (lf) { lf.classList.toggle('lit', !!isLight()); lf.classList.toggle('holding', !!hold); const b = document.getElementById('belt'); if (b) b.innerHTML = beltHtml(); if (lastInput === 'key') { const t = b && b.querySelector(`.tool[data-v="${id}"]`); if (t) setKF(t); } }
    if (hold) mono(CUR.items[hold].hold || (isLight() ? 'Įjungiu prožektorių. Kur pašviesti?' : `Paimu: ${CUR.items[hold].n.toLowerCase()}. Kur tai panaudoti?`));
  }

  function vPeople() {
    const ps = CUR.people.filter((p) => CS.known.includes(p.id) && shown(p));
    if (!ps.length) return `<div class="people nobody"><p>Dar nieko nesutikote.</p><p class="dim">Čia atsiras žmonės, kuriuos pamatysite arba apie kuriuos sužinosite tyrimo metu.</p><button class="btn pri" data-a="tab" data-v="map" data-first="1">Atverti žemėlapį</button></div>`;
    const where = (p) => { if (!p.at) return ''; const r = whereIs(p); if (r) { const l = CUR._l[r.loc]; return `<div class="wh">${esc(l ? l.name : '')}</div>`; } return `<div class="wh gone">${esc(goneText(p))}</div>`; };
    return `<div class="people scroll">${ps.map((p) => `<button class="pcard" data-a="person" data-v="${p.id}">${has('m:' + p.id) ? '' : '<span class="badge">NAUJAS</span>'}<div class="ph">${ART.face(p, p.base || 'calm')}</div><div class="nm">${esc(p.name)}</div><div class="rl">${esc(p.role)}</div>${where(p)}</button>`).join('')}</div>`;
  }

  // Asmenų sąraše ir lentoje – tik tie, kuriuos jau matėte, kalbinote arba apie kuriuos sužinojote tyrime
  function shown(p) { return !!p && (has('m:' + p.id) || has('sv:' + p.id) || !!(p.when && CS.known.includes(p.id))); }
  function markSeen() { if (!sub || sub.type !== 'loc') return; for (const [p] of figsAt(sub.id)) if (!has('sv:' + p.id)) { const nw = !shown(p); CS.flags['sv:' + p.id] = 1; if (nw) CS.dots.people = 1; } }

  function goneText(p) { for (const g of p.gone || []) if (cond(g.when)) return g.text; return 'Dabar nežinoma, kur yra'; }
  // Paspaudus asmens kortelę: jei žmogus kažkur yra – einame pas jį; jei sena tvarka (be p.at) – kalbamės iš karto.
  function personCard(pid) {
    const p = CUR._p[pid];
    if (!p.at) { openTalk(pid); return; }
    const r = whereIs(p);
    if (!r) { SND.play('wrong'); toast('badge', `${esc(p.name)}: ${esc(goneText(p))}.`); return; }
    if (!CS.locs.includes(r.loc)) { toast('badge', `${esc(p.name)} – vietoje, kurios dar nežinote.`); return; }
    // kalbamės tik nuvykę: kelionės metu pokalbis prasidėtų po važiavimo vaizdu ir pirmieji žodžiai dingtų
    const nauja = !has('v:' + r.loc) && !!CUR._l[r.loc].desc, c0 = CS;
    openLoc(r.loc, false, () => setTimeout(() => {
      if (CS !== c0 || !sub || sub.type !== 'loc' || sub.id !== r.loc || nauja || stage.querySelector('.modal')) return; // pirmą kartą atvykus – pirma vietos aprašymas; žmogus stovi čia pat
      const w = whereIs(p); if (w && w.loc === r.loc) openTalk(pid); else toast('badge', `${esc(p.name)}: ${esc(goneText(p))}.`);
    }, 250));
  }

  /* ---------- apklausa ---------- */
  function openTalk(pid) {
    const p = CUR._p[pid];
    const r = whereIs(p);
    const from = sub && sub.type === 'loc' ? sub.id : (r ? r.loc : null);
    sub = { type: 'talk', id: pid, loc: from, back: from && r && r.loc === from ? from : null }; view = from ? 'map' : 'people';
    duoSend('p', pid);
    dlg = { pid, q: [], i: 0, emo: p.base || 'calm', ten: null, done: true, line: null };
    renderView();
    if (!has('m:' + pid)) { CS.flags['m:' + pid] = 1; play(p.intro || [[p.base || 'calm', 'Klausau.']], p.introFx); }
    checkTriggers();
  }
  function vTalk(pid) {
    const p = CUR._p[pid];
    const l = sub.loc && CUR._l[sub.loc];
    const img = l ? locImg(l) : (CUR.talkBg || 'hq_board');
    const others = l ? figsAt(l.id).filter(([q]) => q.id !== pid).map(([q, r]) => figHtml(q, r, 'still', 0, img)).join('') : '';
    return `<div class="locfs s2 talk" id="talkfs"><div class="scn">${ART.view({ img })}</div><div class="vig"></div>${others}${l && !GAME.zm ? fgHtml(l, img) : ''}<div class="tdim" data-a="next"></div>
      <div class="pt2" id="pt"></div><div class="nm2"><b>${esc(p.name)}</b><span>${esc(p.role)}${p.age ? ' · ' + p.age + ' m.' : ''}</span></div><div class="tension" id="ten"></div>
      <div class="say2" id="say" data-a="next"><div class="ml"><span class="who" id="who"></span><span class="tx" id="stx"></span></div><div class="cue hidden" id="cue"></div><div class="sayctl" id="sayctl"></div></div>
      <div class="opts2 scroll" id="opts"></div></div>`;
  }
  function endTalk() {
    const back = sub && sub.type === 'talk' && sub.loc;
    dlg = null; voiceStop(); clearTimeout(blinkT);
    if (tenLvl) { tenLvl = 0; AUD.last = null; try { window.AUDIO.music(null); } catch (e) { /* */ } }
    if (back) openLoc(back, true); else tab('people');
  }
  function setPortrait(emo) {
    const p = CUR._p[dlg.pid]; const el = document.getElementById('pt'); if (!el) return;
    if (el.dataset.e === emo) return;
    const firstShow = !el.dataset.e;
    el.dataset.e = emo;
    el.className = 'pt2 a-' + ((ART.EMO[emo] || ART.EMO.calm).anim || 'none') + (firstShow ? ' enter' : '');
    const src = ART.faceSrc(p, emo);
    const pc = src && src.replace('/p/', '/pc/');
    el.innerHTML = src ? `<img class="pc" src="${pc}" alt="" draggable="false">${(GAME.assets || {}).blink ? `<img class="pc bl" src="${pc.replace('.webp', '_b.webp')}" alt="" draggable="false">` : ''}` : ART.face(p, emo);
    startBlink();
  }
  // gyvas portretas: retkarčiais sumirksi (atskiras kadras), kvėpavimas – CSS
  let blinkT = null;
  function startBlink() {
    clearTimeout(blinkT);
    const tick = () => {
      const b = document.querySelector('#pt .bl'); if (!b) { blinkT = null; return; }
      b.classList.add('on'); setTimeout(() => b.classList.remove('on'), 140);
      if (Math.random() < 0.18) setTimeout(() => { b.classList.add('on'); setTimeout(() => b.classList.remove('on'), 120); }, 320);
      blinkT = setTimeout(tick, 2200 + Math.random() * 4200);
    };
    blinkT = setTimeout(tick, 1200 + Math.random() * 2500);
  }
  // įgarsinimas: snd/v_<raktas>.mp3, raktas – FNV-1a nuo „asmuo|tekstas“
  const vkey = (s2) => { let x = 0x811c9dc5; for (let i = 0; i < s2.length; i++) { x ^= s2.charCodeAt(i); x = Math.imul(x, 0x01000193) >>> 0; } return x.toString(36); };
  let vEl = null;
  function voiceStop() { if (window.AUDIO && window.AUDIO.voiceStop) window.AUDIO.voiceStop(); if (vEl) { try { vEl.pause(); } catch (e) { /* */ } vEl = null; } }
  function playVoiceUrl(url, vol) {
    if (window.AUDIO && window.AUDIO.voice) return window.AUDIO.voice(url, vol).catch((e) => { logErr('Balsas: ' + (e && e.message || e)); return playVoiceEl(url, vol); });
    return playVoiceEl(url, vol);
  }
  function playVoiceEl(url, vol) {
    try { vEl = new Audio(url); vEl.volume = vol; const pr = vEl.play(); return (pr && pr.then) ? pr.then(() => 'html', (e) => { logErr('Balsas (HTML): ' + (e && e.message || e)); throw e; }) : Promise.resolve('html'); } catch (e) { logErr('Balsas (HTML): ' + e.message); return Promise.reject(e); }
  }
  function voice(pid, text) {
    voiceStop();
    const V = (GAME.assets || {}).vset; const vv = S && S.vol && S.vol.voice != null ? S.vol.voice : 8; if (!V || !vv) return;
    const k = vkey(pid + '|' + text); if (!V.has(k)) return;
    playVoiceUrl(`snd/v_${k}.mp3`, Math.min(1, vv / 10)).catch(() => {});
  }
  // klaidų žurnalas: rodomas „Televizoriaus patikroje“
  const ERR = []; try { (JSON.parse(localStorage.getItem('ks_err') || '[]') || []).forEach((x) => ERR.push(x)); } catch (e) { /* */ }
  function logErr(m) { const d = new Date(); ERR.push(`${d.toLocaleDateString('lt-LT')} ${d.toTimeString().slice(0, 8)} · ${String(m).slice(0, 220)}`); while (ERR.length > 30) ERR.shift(); try { localStorage.setItem('ks_err', JSON.stringify(ERR)); } catch (e) { /* */ } sendErr(m); }
  let errSent = 0;
  function sendErr(m) { if (location.protocol !== 'https:' || errSent >= 20) return; errSent++; try { fetch('api/zurnalas', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ m: String(m), s: (stage.querySelector('h2') || stage.querySelector('h1') || {}).textContent || '', c: CUR ? CUR.id : '', v: GAME.version || '', ua: '' }), keepalive: true }).catch(() => {}); } catch (e) { /* */ } }
  window.addEventListener('error', (e) => logErr((e.message || 'klaida') + (e.filename ? ' @' + e.filename.split('/').pop() + ':' + e.lineno : '')));
  window.addEventListener('unhandledrejection', (e) => logErr('Pažadas: ' + ((e.reason && e.reason.message) || e.reason)));
  // muzika pagal įtampą: 4 – pulsas, 5 – styginiai, pažymėta kulminacija – būgnai
  let tenLvl = 0;
  function tensionMusic(n, explicit) {
    const lv = n >= 5 ? (explicit ? 3 : 2) : n >= 4 ? 1 : 0; // 3 – tik scenarijuje pažymėtoms kulminacijoms
    if (lv === tenLvl) return;
    if (lv < tenLvl && lv > 0) return; // nenuleidžiame iki pokalbio pabaigos (kitaip blaškosi)
    tenLvl = lv; clearTimeout(moodT);
    try { if (window.AUDIO) window.AUDIO.music(lv ? 'ten' + lv : null, 0.42); } catch (e) { /* */ }
  }
  function setTension(n) {
    const el = document.getElementById('ten'); if (!el) return;
    let h = 'ĮTAMPA '; for (let i = 1; i <= 5; i++) h += `<i class="${i <= n ? 'on' + n : ''}"></i>`;
    el.innerHTML = h;
    if (dlg && !dlg.done) tensionMusic(n, !!(dlg.line && dlg.line[3] != null && dlg.line[3] >= 5));
  }
  function play(lines, fx) {
    dlg.q = lines.slice(); dlg.i = 0; dlg.done = false; dlg.fx = fx;
    if (fx) apply(fx);
    step();
  }
  function step() {
    if (!dlg) return;
    if (dlg.i >= dlg.q.length) {
      if (dlg.leaving) { endTalk(); return; }
      dlg.done = true; checkTriggers();
      // ar žmogus po pokalbio išeina?
      const p = CUR._p[dlg.pid];
      if (p.at && sub && sub.loc) { const r = whereIs(p); if (!r || r.loc !== sub.loc) { const lv = p.leave && p.leave.find((x) => cond(x.when)); dlg.q.push(['narr', (lv && lv.text) || `${p.name} atsistoja ir išeina.`]); dlg.leaving = true; CS.flags['lv:' + dlg.pid] = 1; dlg.done = false; dlg.line = dlg.q[dlg.i++]; SND.play('door'); talkRender(); return; } }
      talkRender(); return;
    }
    const L = dlg.q[dlg.i++]; dlg.line = L; talkRender();
  }
  function talkRender() {
    if (!dlg) return;
    const p = CUR._p[dlg.pid];
    const L = dlg.line;
    const say = document.getElementById('say'); if (!say) return;
    const who = document.getElementById('who'), stx = document.getElementById('stx'), cue = document.getElementById('cue');
    const first = p.name.split(' ')[0];
    if (L) {
      const k = L[0];
      say.className = 'say2' + (k === 'you' ? ' you' : k === 'narr' ? ' narr' : '');
      who.textContent = k === 'you' ? 'Tu:' : k === 'narr' ? '' : first + ':';
      if (k !== 'you' && k !== 'narr') { dlg.emo = k; dlg.ten = L[3] != null ? L[3] : (ART.EMO[k] || ART.EMO.calm).ten; }
      if (L[2] && k !== 'you') { cue.classList.remove('hidden'); cue.innerHTML = fmt(L[2]); } else cue.classList.add('hidden');
      if (!dlg.done) typeInto(stx, L[1]); else stx.innerHTML = fmt(L[1]);
      if (!dlg.done && dlg.vl !== L) { dlg.vl = L; if (k !== 'you' && k !== 'narr') voice(p.id, L[1]); else voiceStop(); }
    } else { who.textContent = ''; stx.innerHTML = ''; cue.classList.add('hidden'); }
    setPortrait(dlg.emo); setTension(dlg.ten == null ? (ART.EMO[dlg.emo] || ART.EMO.calm).ten : dlg.ten);
    const o = document.getElementById('opts');
    const ctl = document.getElementById('sayctl');
    const fs = document.getElementById('talkfs'); if (fs) fs.classList.toggle('choosing', !!dlg.done);
    if (!dlg.done) { o.innerHTML = ''; o.classList.add('empty'); if (ctl) ctl.innerHTML = `<button class="nx sk" data-a="skipTalk">Praleisti</button><button class="nx" data-a="next" data-first="1">Toliau ▸</button>`; autoFocus(); return; }
    o.classList.remove('empty'); if (ctl) ctl.innerHTML = '';
    const tops = (p.topics || []).filter((t) => cond(t.req) && !(t.unless && cond(t.unless)));
    let h = tops.map((t) => { const asked = has(`t:${p.id}.${t.id}`); return t.choice && !asked ? `<button class="opt2 choice" data-a="ask" data-v="${t.id}"><span class="q">◆</span><span><small>${esc(t.choice)}</small>${esc(t.q)}</span></button>` : `<button class="opt2 ${asked ? 'asked' : 'new'}" data-a="ask" data-v="${t.id}"><span class="q">${asked ? '✓' : '›'}</span>${esc(t.q)}</button>`; }).join('');
    h += `<button class="opt2 special" data-a="showPick"><span class="q">◆</span>Parodyti įkaltį…</button>`;
    h += `<button class="opt2 end" data-a="endTalk"><span class="q">◂</span>Baigti pokalbį</button>`;
    o.innerHTML = h; o.scrollTop = 0; autoFocus();
  }
  function ask(tid, agreed) {
    const p = CUR._p[dlg.pid]; const t = p.topics.find((x) => x.id === tid);
    if (!CS.flags[`t:${p.id}.${tid}`] && !(sub && sub.loc && (CUR._l[sub.loc] || {}).free)) tick('talk', t.min);
    if (t.choice && !agreed && S.players === 2) {
      const pair = p.topics.filter((x) => x.choice && cond(x.req) && !(x.unless && cond(x.unless)));
      return vote('Kokiu tonu kalbėsime?', pair.map((x) => [x.id, x.choice, x.q]), (id) => ask(id, true));
    }
    const asked = !!CS.flags[`t:${p.id}.${t.id}`];
    CS.flags[`t:${p.id}.${t.id}`] = 1;
    // pakartotinis klausimas: melagis prisimena, ką sakė; pagautas – reaguoja kitaip (t.again = [{ when, a, fx }])
    const ag = asked && (t.again || []).find((x) => cond(x.when));
    if (ag) { CS.flags[`ta:${p.id}.${tid}.${t.again.indexOf(ag)}`] = 1; play([['you', ag.q || t.q]].concat(ag.a), ag); return; }
    const re = asked && !t.choice && (p.re || []).length ? [p.re[Math.floor(Math.random() * p.re.length)]] : [];
    play([['you', t.q]].concat(re, t.a), t);
  }
  function showItem(iid) {
    closeModal(); if (!dlg) return; // pokalbis jau baigtas
    const p = CUR._p[dlg.pid]; const it = CUR.items[iid];
    const r = (p.show || {})[iid];
    CS.flags[`x:${p.id}.${iid}`] = 1;
    const q = ['you', `*Parodau: ${it.n}.*`];
    if (r) play([q].concat(r.a), r);
    else { // nepažįstamas įkaltis: atsakymai keičiasi iš eilės, kad nesikartotų ta pati frazė
      const pool = [p.showDefault].concat((p.defs || []).map((x) => [x])).filter((x) => x && x.length);
      if (!pool.length) pool.push([[p.base || 'calm', 'Nežinau, ką jums apie tai pasakyti.']]);
      CS.defn = CS.defn || {}; const i = CS.defn[p.id] || 0; CS.defn[p.id] = i + 1; play([q].concat(pool[i % pool.length]));
    }
  }

  /* ---------- daiktai ---------- */
  let selItem = null;
  function vItems() {
    if (!CS.items.length) return `<div class="pad dim">Įkalčių dar neturite. Apžiūrėkite vietas ir apklauskite žmones.</div>`;
    if (!selItem || !CS.items.includes(selItem)) selItem = CS.items[CS.items.length - 1];
    const it = CUR.items[selItem];
    return `<div class="inv"><div class="scroll"><div class="grid">${CS.items.map((id) => { const x = CUR.items[id]; return `<button class="itm ${id === selItem ? 'sel' : ''}" data-a="item" data-v="${id}">${ART.icon(x.i)}<span>${esc(x.n)}</span></button>`; }).join('')}</div></div>
      <div class="panel idet scroll"><div class="big">${ART.icon(it.i)}</div><h4>${esc(it.n)}</h4><p>${fmt(it.d)}</p><div class="row" style="flex-wrap:wrap">${it.doc ? `<button class="btn pri" data-a="readItem" data-v="${selItem}">${ART.icon('doc')} Skaityti</button>` : ''}${it.puzzle && !has('p:' + it.puzzle) ? `<button class="btn pri" data-a="itemPuz" data-v="${selItem}">${esc((CUR.puzzles[it.puzzle] || {}).btn || 'Tirti')}</button>` : ''}${it.media && cond(it.mediaWhen) ? mediaBtn(it.media) : ''}${(CUR.combos || []).length && CS.items.length > 1 ? `<button class="btn" data-a="comboPick" data-v="${selItem}">Derinti su…</button>` : ''}</div></div></div>`;
  }

  /* ---------- vokai ---------- */
  function vEnvs() {
    const L = CUR.envelopes.filter((e) => !e.in || CS.envAvail.includes(e.id));
    return `<div class="envs2 scroll"><div class="envg n${Math.min(L.length, 8)}">${L.map((e, k) => {
      const av = CS.envAvail.includes(e.id), op = has('e:' + e.id);
      return `<button class="env2 ${av ? (op ? 'op' : 'avail') : 'locked'}" style="--r:${[-2.2, 1.4, -0.8, 2.1, -1.5, 0.9][k % 6]}deg" data-a="env" data-v="${e.id}"><span class="ei"><img src="${ART.base}img/ui/${av ? (op ? 'vokas_atv' : 'vokas') : 'vokas_uz'}.webp" alt=""><span class="code">${e.id}</span></span><span class="tag"><b>${av ? esc(e.title) : 'Dar neatplėškite'}</b><i>${op ? 'Atplėšta' : av ? 'Atplėškite dabar' : 'Laukia savo eilės'}</i></span></button>`;
    }).join('')}</div></div>`;
  }
  // kiek popierinių lapų turi būti voke (GAME.assets.lapai – pagal atspausdintus viršelius)
  const lapu = (n) => (n % 10 === 1 && n % 100 !== 11 ? `${n} lapas` : n % 10 === 0 || (n % 100 > 10 && n % 100 < 20) ? `${n} lapų` : `${n} lapai`);
  function envSheets(id) { const L = ((GAME.assets || {}).lapai || {})[id]; if (!L) return ''; const a = [L[0] ? `<b>${lapu(L[0])}</b>` : '', L[1] ? esc(L[1]) : ''].filter(Boolean).join(' ir '); return `<p class="envn">${ART.icon('doc')}<span>${/^\d-R$/.test(id) ? 'Vokelyje' : 'Voke'} turi būti ${a}${L[0] ? ' (neskaitant viršelio)' : ''}.</span></p>`; }
  function envModal(id, fresh) {
    const e = CUR.envelopes.find((x) => x.id === id);
    const op = has('e:' + id);
    if (fresh) SND.play('reveal');
    modal(`<div class="mbox envm env3" style="width:1180px"><div class="lbl">${fresh ? 'Nauja medžiaga' : 'Vokas'}</div><div class="envb2 ${op ? 'op' : ''}"><img src="${ART.base}img/ui/${op ? 'vokas_atv' : 'vokas'}.webp" alt=""><div class="code">${e.id}</div></div>
      <h3>${esc(e.title)}</h3><p>${fmt(e.msg || '')}</p><p class="amber">${op ? 'Šis vokas jau atplėštas. Dokumentus galite peržiūrėti ir ekrane.' : (e.in ? `Fiziniame voke <b>${e.in}</b> yra užklijuotas vokelis <b>${e.id}</b>. Atplėškite jį.` : `Paimkite fizinį voką <b>${e.id}</b> ir atplėškite jį. Peržiūrėkite visus dokumentus kartu.`)}</p>${envSheets(id)}
      <div class="row end">${op ? '' : `<button class="btn" data-a="envScreen" data-v="${id}">Neturime popierinio – rodyti ekrane</button>`}<button class="btn pri" data-a="envOpen" data-v="${id}" data-first="1">${op ? 'Peržiūrėti ekrane' : 'Atplėšėme ✓'}</button>${op ? '<button class="btn" data-a="closeModal">Uždaryti</button>' : ''}</div></div>`, 'envm');
  }
  function openEnv(id, view) {
    const e = CUR.envelopes.find((x) => x.id === id);
    const firstT = !has('e:' + id);
    if (firstT) { CS.flags['e:' + id] = 1; apply(e); }
    closeModal(); if (firstT && !view && e.docs.length && S.readMode !== false) readMode(e);
    if (view) docViewer(e.docs.filter((d) => d.t !== 'cover'), e.id + ' · ' + e.title);
    if (!sub) renderView();
    checkTriggers();
  }

  /* ---------- dokumentų peržiūra ---------- */
  let dv = null;
  function docViewer(docs, title) {
    dv = { docs, i: 0, title }; SND.play('paper');
    let el = stage.querySelector('.docv'); if (!el) { el = document.createElement('div'); el.className = 'docv'; stage.appendChild(el); }
    dvRender();
  }
  // vaizdo kasetė: kamerų kadrai su judesiu (VHS), laiko žyma bėga nuo kadro laiko
  const camItems = (D) => (D && D.cctv && D.items ? D.items.filter((it) => ((GAME.assets || {}).cams || new Set()).has(it.img)) : []);
  let vhsK = 0;
  function vhsPlay() {
    const D = dv && dv.docs[dv.i]; const L = camItems(D); const it = L[vhsK]; const host = stage.querySelector('.docv'); if (!it || !host) return;
    let box = host.querySelector('.vhs'); if (!box) { box = document.createElement('div'); box.className = 'vhs'; host.appendChild(box); }
    const cc = (it.sc && it.sc.cctv) || {}; const m = /(\d{4}-\d\d-\d\d)\s+(\d\d):(\d\d)(?::(\d\d))?/.exec(cc.ts || '') || /(\d\d):(\d\d)(?::(\d\d))?/.exec(it.cap || '');
    const day = m && m.length > 4 ? m[1] : ((clk() && clk().date) || '');
    const base = m ? (m.length > 4 ? (+m[2]) * 3600 + (+m[3]) * 60 + (+(m[4] || 0)) : (+m[1]) * 3600 + (+m[2]) * 60 + (+(m[3] || 0))) : 0;
    box.innerHTML = `<div class="vhsv"><video src="media/cam_${esc(it.img)}.mp4" autoplay muted playsinline preload="auto"></video><div class="vhsn"></div><div class="osd1">${esc(cc.cam || '')}</div><div class="osd2" id="vhsT"></div><div class="osd3">▶ PLAY</div></div>
      <div class="vhsc">${fmt(it.cap || '')}</div><div class="vhsb"><span class="dim">Įrašas ${vhsK + 1} iš ${L.length}</span><button class="btn" data-a="vhsAgain">⟲ Dar kartą</button><button class="btn pri" data-a="vhsNext" data-first="1">${vhsK < L.length - 1 ? 'Kitas įrašas ▸' : 'Baigti peržiūrą'}</button></div>`;
    const v = box.querySelector('video'), T = box.querySelector('#vhsT');
    const tick = () => { if (!box.isConnected || !T.isConnected) return; const s = base + Math.floor(v.currentTime || 0); T.textContent = `${day} ${pad2(Math.floor(s / 3600) % 24)}:${pad2(Math.floor(s / 60) % 60)}:${pad2(s % 60)}`; requestAnimationFrame(tick); };
    tick(); try { SND.play('click'); } catch (er) { /* */ }
    kf = null; autoFocus();
  }
  function dvRender() {
    const el = stage.querySelector('.docv'); if (!el || !dv) return;
    el.classList.toggle('zoom', !!dv.z);
    const D0 = dv.docs[dv.i];
    el.innerHTML = `<div class="pgw" id="pgw"><div class="pg${dv.mask ? ' msk' : ''}">${DOCS.page(D0, CUR)}</div></div><div class="side"><div class="h">${esc(dv.title)}</div><div class="dim">Lapas ${dv.i + 1} iš ${dv.docs.length}</div>
      <button class="btn" data-a="dvPrev" ${dv.i ? '' : 'disabled'}>◂ Ankstesnis</button><button class="btn pri" data-a="dvNext" data-first="1" ${dv.i < dv.docs.length - 1 ? '' : 'disabled'}>Kitas ▸</button>
      ${camItems(D0).length ? '<button class="btn" data-a="dvCam">▶ Peržiūrėti kasetę</button>' : ''}${D0.t === 'tornphoto' ? '<button class="btn" data-a="dvTorn">Sudėti skiautes ekrane</button>' : ''}${({ strips: 'Sudėlioti ekrane', foldin: 'Sulenkti ekrane', carbon: 'Apversti ekrane', overlay: 'Sudėti lapus ekrane' })[D0.t] ? `<button class="btn" data-a="dvAlt">${D0._alt ? 'Kaip lape' : ({ strips: 'Sudėlioti ekrane', foldin: 'Sulenkti ekrane', carbon: 'Apversti ekrane', overlay: 'Sudėti lapus ekrane' })[D0.t]}</button>` : ''}${D0.t === 'wordgrid' && D0.grille ? `<button class="btn" data-a="dvMask">${dv.mask ? 'Nuimti trafaretą' : 'Uždėti trafaretą'}</button>` : ''}<button class="btn" data-a="dvZoom">${dv.z ? 'Sumažinti' : 'Padidinti'}</button><button class="btn" data-a="dvSym">◇ Kažkas keisto…</button>${dv.z ? '<div class="row"><button class="btn" data-a="dvScroll" data-v="-1">▲</button><button class="btn" data-a="dvScroll" data-v="1">▼</button><button class="btn" data-a="dvScroll" data-v="h">◂▸</button></div>' : ''}<button class="btn" data-a="dvClose">Uždaryti</button></div>`;
    if (dv.mask) { const pg = el.querySelector('.page'); if (pg) pg.classList.add('masked'); }
    kf = null; autoFocus();
  }

  /* ---------- užrašai ---------- */
  /* Apklausų protokolai: atkuriami iš to, kas jau paklausta (CS.flags eilės tvarka), todėl veikia ir su senais išsaugojimais */
  let prP = null, protoOn = false;
  function protoOf(p) {
    const out = [], me = p.id;
    for (const f of Object.keys(CS.flags)) {
      if (f === 'm:' + me) { if ((p.intro || []).length) out.push(['Pirmas susitikimas', p.intro]); continue; }
      if (f.startsWith('t:' + me + '.')) { const t = (p.topics || []).find((x) => x.id === f.slice(me.length + 3)); if (t) out.push([t.q, t.a]); continue; }
      if (f.startsWith('ta:' + me + '.')) { const m = f.slice(me.length + 4), i = m.lastIndexOf('.'); const t = (p.topics || []).find((x) => x.id === m.slice(0, i)), ag = t && (t.again || [])[+m.slice(i + 1)]; if (ag) out.push([(ag.q || t.q) + ' (paklausta dar kartą)', ag.a]); continue; }
      if (f.startsWith('x:' + me + '.')) { const k = f.slice(me.length + 3), it = CUR.items[k], sh = (p.show || {})[k]; if (it && sh) out.push(['Parodyta: ' + it.n, sh.a]); }
    }
    return out;
  }
  function vProto() {
    const ps = CUR.people.filter((p) => has('m:' + p.id)); const p = ps.find((x) => x.id === prP) || ps[ps.length - 1]; prP = p ? p.id : null;
    const bar = '<div class="ntabs"><button class="btn sm" data-a="notesP">Užrašai</button><button class="btn sm pri" data-a="protoP">Apklausų protokolai</button></div>';
    if (!p) return `${bar}<div class="pad dim">Dar nieko neapklausėte. Čia bus kiekvieno pokalbio įrašas, žodis žodin.</div>`;
    const first = p.name.split(' ')[0];
    const ln = (L) => (L[0] === 'you' ? '' : `<span class="${L[0] === 'narr' ? 'pn' : 'pl'}">${L[0] === 'narr' ? '' : `<i>${esc(first)}:</i> `}${fmt(L[1])}${L[2] ? ` <em>(${fmt(L[2])})</em>` : ''}</span>`);
    return `${bar}<div class="proto"><div class="prs scroll">${ps.map((x) => `<button class="prn ${x.id === p.id ? 'on' : ''}" data-a="protoP" data-v="${x.id}"><span class="mini">${ART.face(x, 'calm')}</span><span>${esc(x.name)}<small>${esc(x.role)}</small></span></button>`).join('')}</div>
      <div class="prt scroll" id="prt">${protoOf(p).map(([q, a], i) => `<button class="prq" data-a="protoSay" data-v="${i}"><b>${fmt(q)}</b>${a.map(ln).join('')}</button>`).join('') || '<div class="dim">Pokalbis dar neprasidėjo.</div>'}</div></div>`;
  }
  // protokolo atsakymo pakartojimas balsu – eilutė po eilutės
  let prT = null;
  function protoSay(i) {
    clearTimeout(prT); voiceStop(); const p = CUR._p[prP]; const b = p && protoOf(p)[i]; if (!b) return; const V = (GAME.assets || {}).vset; const vv = S.vol && S.vol.voice != null ? S.vol.voice : 8; if (!V || !vv || !window.AUDIO) return;
    const L = b[1].filter((x) => x[0] !== 'you' && x[0] !== 'narr').map((x) => vkey(p.id + '|' + x[1])).filter((k) => V.has(k)); let n = 0;
    const go = () => { if (n >= L.length || !stage.querySelector('.proto')) return; const u = `snd/v_${L[n++]}.mp3`; window.AUDIO.preload(u).then((bf) => { if (!stage.querySelector('.proto')) return; playVoiceUrl(u, Math.min(1, vv / 10)).catch(() => {}); prT = setTimeout(go, bf.duration * 1000 + 350); }, () => {}); };
    go();
  }
  function vNotes() {
    if (protoOn) return vProto();
    const tl = CS.facts.filter((f) => /^\d{1,2}:\d{2}/.test(f.t)).sort((a, b) => {
      const pa = a.t.match(/^(\d{1,2}):(\d{2})/), pb = b.t.match(/^(\d{1,2}):(\d{2})/);
      const ta = (+pa[1] < (CUR.dayStart || 6) ? 24 + +pa[1] : +pa[1]) * 60 + +pa[2], tb = (+pb[1] < (CUR.dayStart || 6) ? 24 + +pb[1] : +pb[1]) * 60 + +pb[2];
      return ta - tb;
    });
    const other = CS.facts.filter((f) => !/^\d{1,2}:\d{2}/.test(f.t));
    const row = (f) => { const m = f.t.match(/^(\d{1,2}:\d{2})\s*[–-]?\s*(.*)$/); return `<div class="note ${f.n ? 'new' : ''} ${m ? '' : 'nt'}"><span class="tm">${m ? m[1] : '•'}</span><span>${fmt(m ? m[2] : f.t)}</span></div>`; };
    const cl = (CS.claims || []).map((c) => `<div class="note ${c.n ? 'new' : ''} ${c.lie ? 'lie' : ''}"><span class="tm">${esc(((person(c.p) || {}).name || c.p).split(' ')[0])}</span><span>${fmt(c.t)}${c.lie ? ' <b class="liemark">Prieštarauja įkalčiams</b>' : ''}</span></div>`).join('');
    const SY = GAME.symbols || {}; const syk = Object.keys(S.syms || {});
    const sy = syk.map((k) => { const d = SY[k] || {}; const cs = caseById(S.syms[k].c); return `<div class="note"><span class="tm sym">${d.g ? esc(d.g) : '◇'}</span><span>${fmt(d.n || k)}<small class="dim"> · ${esc(cs ? (cs.test ? 'bandomoji' : 'byla Nr. ' + cs.num) : '')}</small></span></div>`; }).join('');
    const total = Object.keys(SY).length;
    const out = `<div class="ntabs"><button class="btn sm pri" data-a="notesP">Užrašai</button><button class="btn sm" data-a="protoP">Apklausų protokolai</button></div><div class="notes notes4"><div class="panel scroll" style="padding:20px 28px"><div class="lbl">Laiko juosta</div>${tl.map(row).join('') || '<div class="dim">Kol kas tuščia.</div>'}</div>
      <div class="panel scroll" style="padding:20px 28px"><div class="lbl">Faktai ir pastebėjimai</div>${other.map(row).join('') || '<div class="dim">Kol kas tuščia.</div>'}</div>
      <div class="panel scroll" style="padding:20px 28px"><div class="lbl">Ką jie teigia</div>${cl || '<div class="dim">Apklausų teiginiai bus surašyti čia. Jei kas nors meluoja – įkalčiai tai parodys.</div>'}</div>
      <div class="panel scroll" style="padding:20px 28px"><div class="lbl">Keistenybės${total ? ` · ${syk.length} iš ${total}` : ''}</div>${sy || '<div class="dim">Ženklai, kurie kartojasi skirtingose bylose. Pastebėjus ką nors keisto lapuose ar vietose – pažymėkite.</div>'}</div></div>`;
    (CS.claims || []).forEach((c) => { c.n = 0; }); Object.keys(S.syms || {}).forEach((k) => { S.syms[k].n = 0; });
    return out;
  }

  /* ---------- terminalas ---------- */
  let termIn = '';
  // Terminalas – didelis stalinis kompiuteris komisariate: iš kitur prie jo reikia nuvažiuoti (kelias į VPK laiko nekainuoja)
  let termGo = false;
  const atHQ = (id) => { if (CUR.id === 'c0') return true; const x = id || (CS && CS.last); if (!x) return CUR.id !== 'c1'; const l = CUR._l[x]; return !!l && (l.id === 'hq' || l.parent === 'hq'); };
const termFind = (c) => { const R = CUR.codes; if (R[c]) return c; if (c.length === 6 && R[c.slice(-5)]) return c.slice(-5); return c; }; // tinka ir visas telefono numeris
  // Vien namo ar automobilio skaičių tikram registrui per mažai: 1–3 skaitmenų numeriui terminalas paprašo patikslinti gatvę arba raidžių seriją.
  const STREETS = ['Aušros g.', 'Donelaičio g.', 'Kalniečių g.', 'Laisvės al.', 'Linkuvos g.', 'Maironio g.', 'Perkūno al.', 'Raudondvario pl.', 'Savanorių pr.', 'Vaižganto g.', 'Vilniaus g.', 'Vytauto pr.', 'Žemaičių g.', 'Žemaitės g.'];
  const SERIES = ['KAB', 'KDL', 'KGT', 'KHB', 'KLA', 'KMZ', 'KSV', 'KTE', 'KVA', 'LBD', 'LGA', 'LTR', 'VAE', 'VDN', 'ZKA'];
  let termAsk = null; // { n: '14', k: '' | 'g' (gatvė) | 'a' (automobilis) }
  const codeKind = (c) => { const r = CUR.codes[c]; if (!r || !/^\d{1,3}$/.test(c)) return ''; return STREETS.some((s) => r.t === s + ' ' + c) ? 'g' : /^[A-Z]{3} \d{3} · /.test(r.t) ? 'a' : 'k'; };
  function plates(n) { // raidžių serijos su tais pačiais skaičiais: tikroji (jei yra) ir kelios kitos, visada ta pačia tvarka
    const real = codeKind(n) === 'a' ? CUR.codes[n].t.slice(0, 3) : null; const o = real ? [real] : []; let h = +n * 7 + 3; while (o.length < 6) { const s = SERIES[h % SERIES.length]; if (!o.includes(s)) o.push(s); h += 4; }
    return o.sort();
  }
  function termSide() {
    const { n, k } = termAsk; const B = (a, v, x) => `<button class="btn tp" data-a="${a}" data-v="${esc(v)}">${esc(x)}</button>`;
    const h = k === 'g' ? `Kurioje gatvėje yra ${n} namas?` : k === 'a' ? `Kurios serijos numeris … ${n}?` : `Ką reiškia ${n}?`;
    const L = k === 'g' ? STREETS.map((s) => B('termPick', s, s)) : k === 'a' ? plates(n).map((s) => B('termPick', s, s + ' ' + n)) : [B('termKind', 'g', 'Namo numeris'), B('termKind', 'a', 'Automobilio numeris'), B('termKind', 'k', 'Kitas įrašas')];
    return `<div class="tside"><div class="tnote ask"><b>${h}</b></div><div class="tpick k${k || 0}">${L.join('')}</div><button class="btn" data-a="termBack">◂ Kitas numeris</button></div>`;
  }
  function termRun(c, r) {
    if (r && r.req && !cond(r.req)) { toast('laptop', esc(r.lock || 'Užklausai trūksta teisinio pagrindo. Surinkite daugiau duomenų.')); termAsk = null; renderView(); return; }
    termAsk = null; CS.codes = CS.codes.filter((x) => x !== c); CS.codes.push(c);
    if (r) { const first = !has('c:' + c); CS.flags['c:' + c] = 1; if (first) apply(r); SND.play('type'); } else SND.play('wrong');
    renderView(); checkTriggers();
  }
  function termPick(s) {
    if (!termAsk || !atHQ()) return; const { n, k } = termAsk; const r = CUR.codes[n];
    if (k === 'g') { const c = codeKind(n) === 'g' && r.t === s + ' ' + n ? n : s + ' ' + n; return termRun(c, CUR.codes[c]); }
    const c = codeKind(n) === 'a' && r.t.slice(0, 3) === s ? n : s + ' ' + n; termRun(c, CUR.codes[c]);
  }
  function termKind(k) { if (!termAsk) return; const n = termAsk.n; if (k === 'k') { const z = codeKind(n) !== 'k' && CUR.codes['0' + n] ? '0' + n : n; return termRun(z, z !== n || codeKind(n) === 'k' ? CUR.codes[z] : null); } /* „Nr. 447“ registre įrašytas kaip 0447 */ termAsk.k = k; SND.play('click'); renderView(); }
  function vTerm() {
    if (!atHQ()) return `<div class="term2 off"><div class="crt"><div class="tl">RYŠIO NĖRA</div><p>Užklausų terminalas stovi komisariate.</p></div><div class="tside"><div class="tnote"><b>Terminalas – VPK</b><p>1994-aisiais registrų į kišenę neįsidėsi. Numerius užsirašykite, o patikrinsite kabinete.</p><p>Kelias į komisariatą ir atgal laiko nekainuoja.</p></div>${CUR._l.hq ? '<button class="btn pri" data-a="termHq" data-first="1">Važiuoti į VPK ▸</button>' : ''}</div></div>`;
    const hist = CS.codes.slice().reverse().map((c) => { const r = CUR.codes[c]; return r ? `<div class="res"><b>&gt; ${c === r.t || codeKind(c) === 'g' || codeKind(c) === 'a' ? '' : esc(c) + ' · '}${esc(r.t)}</b><br>${fmt(r.x)}</div>` : `<div class="res miss">&gt; ${esc(c)} · ĮRAŠŲ NERASTA</div>`; }).join('');
    const tip = CUR.id === 'c0' ? '<p class="try"><b>Išbandykite:</b> voke 0-A yra telefonas 22 51 23. Surinkite paskutinius penkis skaitmenis – 25123 – ir spauskite OK.</p>' : '';
    return `<div class="term2"><div class="crt scroll"><div class="tl">VPK REGISTRAI · UŽKLAUSA</div><div class="inp" id="tin">${esc(termAsk ? termAsk.n : termIn) || '<span class="cur">_</span>'}</div>${termAsk ? '<div class="res miss">Rasta daug įrašų. Patikslinkite užklausą.</div>' : ''}${hist || '<div class="res miss">Laukiama numerio…</div>'}</div>
      ${termAsk ? termSide() : `<div class="tside"><div class="keys">${[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `<button class="key" data-a="tk" data-v="${n}">${n}</button>`).join('')}<button class="key" data-a="tk" data-v="del">⌫</button><button class="key" data-a="tk" data-v="0">0</button><button class="key ok" data-a="tk" data-v="ok">OK</button></div>
      <div class="tnote"><b>Ką galima patikrinti</b><p>Telefoną – paskutiniai 5 skaitmenys.<br>Automobilį – trys numerio skaičiai ir serija.<br>Adresą – namo numeris ir gatvė.<br>Dokumentą, pažymėjimą, laiką – visi skaičiai iš eilės.</p>${tip}</div></div>`}</div>`;
  }
  function termKey(k) {
    if (!atHQ() || termAsk) return;
    if (k === 'del') termIn = termIn.slice(0, -1);
    else if (k === 'ok') {
      if (!termIn) return;
      const c = termFind(termIn); termIn = '';
      if (c.length < 4) { termAsk = { n: String(+c) === c || c.length === 3 ? c : String(+c), k: c.length < 3 ? 'g' : '' }; SND.play('type'); renderView(); autoFocus(); return; }
      termRun(c, CUR.codes[c]); return;
    } else if (termIn.length < 12) { termIn += k; SND.play('tick'); }
    const el = document.getElementById('tin'); if (el) el.innerHTML = esc(termIn) || '<span class="cur">_</span>';
  }

  /* ---------- kaltinimas ---------- */
  let acc = null;
  function vAccuse() {
    if (!acc) return `<div class="acc"><div class="q">Ar pasiruošę kaltinti?</div><p style="font-size:30px;max-width:1300px;line-height:1.5">Atsakysite į ${CUR.accuse.length} bylos klausimus. Klaidingi atsakymai nepabaigia žaidimo – galėsite tirti toliau. Pasitarkite: ar tikrai turite įrodymų, o ne tik nuojautą?</p>${CUR.accuse.some((q) => q.type === 'person' && q.o.some((o) => CUR._p[o] && !shown(CUR._p[o]))) ? '<p class="accwarn">Dar ne visus su byla susijusius žmones sutikote. Klausimuose pamatysite jų vardus.</p>' : ''}
      <div class="row"><button class="btn pri" data-a="accStart" data-first="1">Pradėti kaltinimą</button><button class="btn" data-a="tab" data-v="notes">Peržiūrėti užrašus</button></div>${CS.tries ? `<p class="dim" style="font-size:26px">Nesėkmingų bandymų: ${CS.tries}</p>` : ''}</div>`;
    const Q = CUR.accuse[acc.i];
    const ops = Q.o.map((o, k) => {
      const p = Q.type === 'person' ? person(o) : null;
      return `<button class="op ${acc.a[acc.i] === k ? 'sel' : ''}" data-a="accPick" data-v="${k}">${p ? `<span class="mini">${ART.face(p, 'calm')}</span>${esc(p.name)}` : esc(o)}</button>`;
    }).join('');
    return `<div class="acc"><div class="stepper">${CUR.accuse.map((_, k) => `<i class="${k <= acc.i ? 'on' : ''}"></i>`).join('')}</div><div class="lbl">Klausimas ${acc.i + 1} iš ${CUR.accuse.length}</div><div class="q">${esc(Q.q)}</div>
      <div class="ops scroll" style="flex:1">${ops}</div><div class="row"><button class="btn" data-a="accBack">◂ ${acc.i ? 'Ankstesnis' : 'Atšaukti'}</button></div></div>`;
  }
  function accPick(k, agreed) {
    if (S.players === 2 && !agreed) {
      const Q = CUR.accuse[acc.i];
      return vote(Q.q, Q.o.map((o, j) => [String(j), Q.type === 'person' ? person(o).name : o, '']), (v) => accPick(+v, true));
    }
    acc.a[acc.i] = k;
    if (acc.i < CUR.accuse.length - 1) { acc.i++; renderView(); return; }
    const ok = CUR.accuse.map((q, i) => acc.a[i] === q.c);
    const all = ok.every(Boolean);
    const okN = ok.filter(Boolean).length;
    let res = `<div class="mbox" style="width:1300px"><h3>${all ? 'Byla išspręsta!' : 'Prokuroras abejoja…'}</h3>${all ? `<div class="reslist">${CUR.accuse.map((q) => `<div class="r"><b class="ok">✓</b>${esc(q.q)}</div>`).join('')}</div>` : ''}`;
    // komisaro reakcija; klaidingų klausimų neišduodame – reikia tirti, ne spėlioti
    const vk = all ? 'Va dabar – byla. Gerai padirbėta. Abu.' : CS.tries >= 2 ? 'Vėl ne. Išgerkit arbatos, išsidėliokit lapus ant stalo ir tik tada eikit pas mane.' : okN === ok.length - 1 ? 'Trūksta vieno siūlo. Vieno! Nedarykit man gėdos prieš prokurorą.' : okN * 2 >= ok.length ? 'Pusę istorijos jau turit. Prokurorui reikia visos.' : 'Čia ne byla, čia spėliojimas. Grįžkit prie įkalčių.';
    res += `<div class="vkr"><div class="av">${ART.face(GAME.cast.vaitkus, all ? 'smug' : 'sad')}</div><div><b>Komisaras Vaitkus</b><p>„${esc(vk)}“</p></div></div>`; setTimeout(() => voice('vaitkus', vk), all ? 700 : 350);
    SND.play(all ? 'stamp' : 'sting');
    if (all) {
      const cs = clueStat(); acc.clues = cs;
      res += `${cs.total ? `<p class="clueres">Surinkta įkalčių: <b>${cs.found} iš ${cs.total}</b>${cs.lost ? ` · praleista ${cs.lost} – istorija pasisuko kiek kitaip` : ''}</p>` : ''}<div class="row end"><button class="btn pri" data-a="epi" data-first="1">Atskleisti visą tiesą ▸</button></div></div>`;
    } else {
      res += `<p>Teisme atlaikytų <b>${okN} iš ${ok.length}</b> atsakymų. Kurie – turite nuspręsti patys. Galite tirti toliau arba sužinoti tiesą.</p><div class="row end"><button class="btn" data-a="giveUp">Atskleisti tiesą</button><button class="btn pri" data-a="accRetry" data-first="1">Tirti toliau</button></div></div>`;
    }
    modal(res);
  }
  function epilogue() {
    closeModal();
    const cs = clueStat(); const right = !!(acc && acc.clues); acc = null;
    const prev = S.solved[CUR.id] || {};
    S.solved[CUR.id] = { ok: right || !!prev.ok, clues: Math.max(cs.found, prev.clues || 0), of: cs.total };
    if (CUR.next && !S.unlocked.includes(CUR.next)) S.unlocked.push(CUR.next);
    save(); AUD.set('ending', [], 'none'); SND.play('reveal');
    cine(CUR.epilogue.filter((f) => cond(f.when)), 0, () => threads(), 'epi');
  }
  // Sezono kodas: kas bendradarbiavo, kokius įkalčius išgelbėjote, kiek keistenybių pastebėjote, kiek bylų išspręsta teisingai.
  // Reikšmės aprašytos tools/prompts/sezonas2.md (2 sezonui).
  function seasonCode() {
    const F = (cid, k) => !!(((S.cases[cid] || {}).flags || {})[k]);
    const bits = [F('c1', 'p_coop'), F('c1', 's:sanciai.notebook'), F('c2', 'k_coop'), F('c3', 'd_coop'), F('c3', 's:plovykla.barrel'), F('c4', 'r_coop'), F('c4', 'i:kuprine')];
    const n = bits.reduce((a, b, i) => a + (b ? 1 << i : 0), 0);
    const ok = ['c1', 'c2', 'c3', 'c4'].filter((c) => (S.solved[c] || {}).ok).length;
    const sy = Math.min(9, Object.keys(S.syms || {}).length);
    const code = `KS94-${n.toString(16).toUpperCase().padStart(2, '0')}-${sy}/${ok}`;
    S.season = code; save(); return code;
  }
  function threads() {
    const t = CUR.threads || [];
    const nx = CUR.next ? caseById(CUR.next) : null;
    setScreen(`<div class="scr"><div class="top"><h2>${esc(CUR.title)}<small>BYLA UŽDARYTA</small></h2></div><div class="pad" style="display:flex;gap:50px">
      <div style="flex:1"><div class="h3">${t.length ? 'Neatsakyti klausimai' : 'Byla baigta'}</div>${t.map((x) => `<div class="msg"><div class="tx">${ART.icon('note')}</div><div class="tx">${fmt(x)}</div></div>`).join('')}
      ${t.length ? '<p class="dim" style="font-size:26px;margin-top:20px">Užsirašykite šiuos klausimus. Atsakymai – ateinančiose bylose.</p>' : ''}</div>
      <div style="width:560px;display:flex;flex-direction:column;gap:20px">${CUR.test ? '<div class="panel" style="padding:30px"><div class="h3">Bandymas baigtas</div><p style="font-size:26px">Jei viskas veikė – pradėkite bylą Nr. 1. Bandomąją bylą galite žaisti iš naujo bet kada.</p></div>' : nx ? `<div class="panel" style="padding:30px"><div class="lbl">Atrakinta</div><div class="h3">Byla Nr. ${nx.num}: ${esc(nx.title)}</div><p style="font-size:26px">${fmt(nx.teaser)}</p></div>` : `<div class="panel" style="padding:30px"><div class="h3">Sezono pabaiga</div><div class="lbl" style="margin-top:12px">Sezono kodas</div><div class="scodeg">${esc(seasonCode())}</div><p style="font-size:24px">Įrašykite jį lape „Bylos uždarytos“ – jo prireiks 2 sezone. Ačiū, detektyvai.</p></div>`}
      <button class="btn pri" data-a="archive" data-first="1">Į bylų archyvą ▸</button></div></div></div>`);
  }

  /* ---------- modalai ---------- */
  function stopMedia() { const f = document.getElementById('mtvf'); if (f) { try { f.contentDocument.querySelectorAll('video,audio').forEach((x) => x.pause()); } catch (e) { /* */ } f.src = 'about:blank'; } }
  function removeModals() { stage.querySelectorAll('.modal').forEach((m) => m.remove()); kf = null; }
  // ---- žaidimas dviese: abu renkasi atskirai, tęsiame tik sutarus ----
  let vt = null;
  function vote(title, opts, cb) { vt = { title, opts, cb, who: 0, a: null }; voteRender(); }
  function voteRender() {
    const nm = ['Pirmas detektyvas', 'Antras detektyvas'];
    if (vt.who < 2) {
      modal(`<div class="mbox vote"><div class="lbl">${esc(vt.title)}</div><h3>${nm[vt.who]}, rinkis${vt.who ? '' : ' (kitas – nežiūri)'}</h3>
        <div class="vops">${vt.opts.map(([id, label, sub2]) => `<button class="opt2 choice" data-a="votePick" data-v="${esc(id)}"><span class="q">◆</span><span>${sub2 ? `<small>${esc(label)}</small>${esc(sub2)}` : esc(label)}</span></button>`).join('')}</div></div>`, 'votem');
      return;
    }
    const [a, b] = vt.a; const L = (id) => vt.opts.find((o) => o[0] === id)[1];
    if (a === b) { const cb = vt.cb, v = a; vt = null; closeModal(); SND.play('solve'); cb(v); return; }
    modal(`<div class="mbox vote"><h3>Nesutariate</h3><p>${nm[0]}: <b>${esc(L(a))}</b><br>${nm[1]}: <b>${esc(L(b))}</b></p><p class="dim">Aptarkite ir susitarkite.</p>
      <div class="vops">${[a, b].map((id) => `<button class="opt2" data-a="voteAgree" data-v="${esc(id)}"><span class="q">✓</span>Susitarėme: ${esc(L(id))}</button>`).join('')}<button class="opt2" data-a="voteAgain"><span class="q">↺</span>Rinktis iš naujo</button></div></div>`, 'votem');
  }
  function votePick(id) { vt.a = vt.a || []; vt.a.push(id); vt.who++; SND.play('stamp'); if (vt.who === 1) { closeModal(); setTimeout(voteRender, 250); } else voteRender(); }

  // ---- tyrimo lenta: kortelės ir raudoni siūlai ----
  let bSel = null, bMsg = '';
  const stems = (txt) => (txt || '').toLowerCase().replace(/[„“"().,:;!?«»]/g, ' ').split(/\s+/).filter((w) => w.length >= 4 && !/^(mėlyn|raudon|juod|balt|pilk|didel|mažas|senas|nauj)/.test(w)).map((w) => w.slice(0, Math.max(4, w.length - 2)));
  function bCards() {
    const c = [];
    for (const id of CS.known) { const p = CUR._p[id]; if (shown(p)) c.push({ k: 'p:' + id, n: p.name, st: stems(p.name), p }); }
    for (const id of CS.items) { const it = CUR.items[id]; if (it && !it.tool) c.push({ k: 'i:' + id, n: it.n, st: stems(it.n.replace(/\(.*?\)/g, '')), it }); }
    return c;
  }
  function bRel(A1, B1) {
    const [pa, ia] = A1.k[0] === 'p' ? [A1, B1] : [B1, A1];
    if (pa.k[0] === 'p' && ia.k[0] === 'i') { const r = ((pa.p.show || {})[ia.k.slice(2)]); if (r && r.fact && has('x:' + pa.k.slice(2) + '.' + ia.k.slice(2))) return Array.isArray(r.fact) ? r.fact[0] : r.fact; }
    for (const f of CS.facts) { const t = f.t.toLowerCase(); if (A1.st.some((x) => t.includes(x)) && B1.st.some((x) => t.includes(x))) return f.t; }
    return null;
  }
  function vBoard() {
    CS.board = CS.board || [];
    const cards = bCards(); const pos = {};
    const ppl = cards.filter((c) => c.k[0] === 'p'), its = cards.filter((c) => c.k[0] === 'i');
    const place = (arr, y0, cols, w, h) => arr.forEach((c, i) => { pos[c.k] = [70 + (i % cols) * w + (Math.floor(i / cols) % 2) * 14, y0 + Math.floor(i / cols) * h]; });
    place(ppl, 40, 7, 196, 226); place(its, 40 + Math.ceil(ppl.length / 7) * 226 + 20, 9, 152, 128);
    const lines = CS.board.filter(([a, b]) => pos[a] && pos[b]).map(([a, b]) => {
      const A1 = cards.find((c) => c.k === a), B1 = cards.find((c) => c.k === b); const ok = bRel(A1, B1);
      const [x1, y1] = pos[a], [x2, y2] = pos[b];
      return `<path d="M${x1 + 60},${y1 + 18} Q${(x1 + x2) / 2 + 60},${Math.max(y1, y2) + 70} ${x2 + 60},${y2 + 18}" fill="none" stroke="${ok ? '#c62828' : '#c9a070'}" stroke-width="${ok ? 5 : 3}" ${ok ? '' : 'stroke-dasharray="10 8"'} opacity=".9"/>`;
    }).join('');
    const card = (c) => { const [x, y] = pos[c.k]; const lk = CS.board.some((l) => l.includes(c.k));
      return `<button class="bcard ${c.k[0] === 'p' ? 'bp' : 'bi'} ${bSel === c.k ? 'sel' : ''} ${lk ? 'lk' : ''}" style="left:${x}px;top:${y}px" data-a="bPick" data-v="${c.k}"><i class="tack"></i>${c.p ? `<span class="bph">${ART.face(c.p, 'calm')}</span>` : `<span class="bic">${ART.icon(c.it.i)}</span>`}<span class="bn"${c.it && c.n.split(/\s/).some((w) => w.length > 13) ? ' style="font-size:18px"' : ''}>${esc(c.n)}</span></button>`; };
    return `<div class="board"><svg class="bthreads" viewBox="0 0 1500 960" width="1500" height="960">${lines}</svg>${cards.map(card).join('')}</div>
      <div class="bside"><div class="lbl">Tyrimo lenta</div><p>Pasirinkite dvi korteles – jas sujungs siūlas. Raudonas siūlas – ryšį patvirtina jūsų surinkti faktai. Punktyras – kol kas tik nuojauta. Paspaudus tą pačią porą dar kartą, siūlas nuimamas.</p>${bMsg ? `<div class="bmsg">${bMsg}</div>` : ''}${CS.board.length ? `<button class="btn sm" data-a="bClear">Nuimti visus siūlus</button>` : ''}</div>`;
  }
  function bPick(k) {
    if (!bSel) { bSel = k; bMsg = ''; SND.play('tick'); return renderView(); }
    if (bSel === k) { bSel = null; return renderView(); }
    const a = bSel, b = k; bSel = null;
    const i = CS.board.findIndex(([x, y]) => (x === a && y === b) || (x === b && y === a));
    if (i >= 0) { CS.board.splice(i, 1); bMsg = 'Siūlas nuimtas.'; SND.play('paper2'); return renderView(); }
    CS.board.push([a, b]);
    const cards = bCards(); const r = bRel(cards.find((c) => c.k === a), cards.find((c) => c.k === b));
    bMsg = r ? `<b>Ryšys patvirtintas.</b> ${fmt(r)}` : 'Kol kas jų niekas nesieja – tik nuojauta. Gal ryšys paaiškės vėliau.';
    SND.play(r ? 'solve' : 'paper2'); renderView();
  }

  /* ---------- žaidimo laikrodis ir oras (vienas visai bylai, visur vienodas) ----------
     CUR.clock = { date: '1994-01-14', start: '18:40', wx: [['18:40', 'sninga', -3], ['1/06:00', 'prisnigta', -8]],
                   cost: { travel: 15, talk: 4, look: 3 } }
     Laikas – minutės nuo bylos pirmos dienos vidurnakčio; '1/06:00' = kita diena 06:00. */
  const pad2 = (n) => String(n).padStart(2, '0');
  function hm(t) { const m = /^(?:(\d+)\/)?(\d{1,2}):(\d\d)$/.exec(String(t || '').trim()); return m ? (+(m[1] || 0)) * 1440 + (+m[2]) * 60 + (+m[3]) : 0; }
  const WX = {
    'saulėta': { n: 'Giedra', k: null, sky: 'clear' }, 'apsiniaukę': { n: 'Apsiniaukę', k: null, sky: 'grey' },
    'sninga': { n: 'Sninga', k: 'snow', sky: 'grey' }, 'pūga': { n: 'Pūga', k: 'blizzard', sky: 'grey' },
    'prisnigta': { n: 'Prisnigta', k: null, sky: 'grey' }, 'šlapdriba': { n: 'Šlapdriba', k: 'sleet', sky: 'grey' },
    'lietus': { n: 'Lyja', k: 'rain', sky: 'grey' }, 'atodrėkis': { n: 'Atodrėkis, balos', k: null, sky: 'grey' },
    'rūkas': { n: 'Rūkas', k: 'fog', sky: 'fog' }, 'šalčiai': { n: 'Spaudžia šaltis', k: null, sky: 'clear' },
    'plikledis': { n: 'Plikledis', k: null, sky: 'grey' },
    'snaigės': { n: 'Pavienės snaigės', k: 'flurry', sky: 'grey' }, 'vėjuota': { n: 'Žvarbus vėjas', k: 'drift', sky: 'grey' },
  };
  // Oras nėra iš anksto surašytas: bylos aprašas duoda tik dienos „klimatą“, o kiekvieno žaidimo metu
  // jis atsitiktinai svyruoja (kas 35–110 žaidimo minučių gali prasidėti ar liautis snigti, pakilti vėjas, nusileisti rūkas…).
  const WXJ = {
    'apsiniaukę': [['snaigės', 0.22], ['sninga', 0.12], ['vėjuota', 0.1], ['rūkas', 0.05]],
    'sninga': [['snaigės', 0.22], ['pūga', 0.12], ['apsiniaukę', 0.14]],
    'pūga': [['sninga', 0.3], ['vėjuota', 0.12]],
    'prisnigta': [['snaigės', 0.2], ['sninga', 0.1], ['vėjuota', 0.1], ['apsiniaukę', 0.1]],
    'saulėta': [['apsiniaukę', 0.2], ['snaigės', 0.08], ['šalčiai', 0.12]],
    'šalčiai': [['saulėta', 0.15], ['apsiniaukę', 0.15], ['snaigės', 0.1]],
    'šlapdriba': [['lietus', 0.18], ['apsiniaukę', 0.15], ['sninga', 0.1]],
    'lietus': [['šlapdriba', 0.25], ['apsiniaukę', 0.15]],
    'atodrėkis': [['šlapdriba', 0.18], ['rūkas', 0.1], ['apsiniaukę', 0.1]],
    'rūkas': [['apsiniaukę', 0.28], ['snaigės', 0.08]],
    'plikledis': [['apsiniaukę', 0.18], ['snaigės', 0.1]],
  };
  const WXMSG = { 'sninga': 'Pradėjo snigti.', 'pūga': 'Pakilo pūga – nieko nesimato per tris žingsnius.', 'snaigės': 'Ore sukasi pavienės snaigės.', 'apsiniaukę': 'Dangus apsiniaukė, bet nebesninga.', 'rūkas': 'Nusileido rūkas.', 'saulėta': 'Prasiblaivė.', 'šlapdriba': 'Pradėjo lyti šlapdriba.', 'lietus': 'Pradėjo lyti.', 'šalčiai': 'Spustelėjo šaltis.', 'plikledis': 'Gatvės apledėjo.', 'atodrėkis': 'Atlyžo – visur balos.', 'prisnigta': 'Sniegas liovėsi – viskas prisnigta.', 'vėjuota': 'Pakilo žvarbus vėjas, neša sniegą nuo stogų.' };
  function wxRand(seed, i, k) { let h = (seed ^ (i * 2654435761) ^ (k * 40503)) >>> 0; h = Math.imul(h ^ (h >>> 16), 2246822507) >>> 0; h = Math.imul(h ^ (h >>> 13), 3266489909) >>> 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  let wxSeg = null;
  function wxSegOf(t) {
    if (!CS) return null;
    if (!CS.wxs) CS.wxs = 1 + Math.floor(Math.random() * 1e9);
    if (!wxSeg || wxSeg.seed !== CS.wxs) { const a = []; let x = -1440; for (let i = 0; x < 6 * 1440; i++) { a.push(x); x += 35 + Math.floor(wxRand(CS.wxs, i, 1) * 75); } wxSeg = { seed: CS.wxs, a }; }
    const a = wxSeg.a; let lo = 0, hi = a.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= t) lo = m; else hi = m - 1; } return lo;
  }
  const clk = () => (CUR && CUR.clock) || null;
  function now() { if (!CS || !clk()) return 0; if (CS.min == null) CS.min = hm(clk().start || '09:00'); return CS.min; }
  function wxAt(t) {
    const c = clk(); const tl = (c && c.wx) || []; let cur = tl[0] || null;
    for (const r of tl) if (hm(r[0]) <= t) cur = r;
    if (!cur) return { s: '', n: '', k: null, tC: null };
    let s = cur[1], tC = cur[2] == null ? null : cur[2];
    const i = wxSegOf(t);
    if (i != null && !window.__WXFIX) {
      const r = wxRand(CS.wxs, i, 2); let acc = 0;
      for (const [to, p] of WXJ[s] || []) { acc += p; if (r < acc) { s = to; break; } }
      if (tC != null) tC += Math.round((wxRand(CS.wxs, i, 3) - 0.5) * 3) + (s === 'šalčiai' ? -2 : s === 'pūga' || s === 'vėjuota' ? -1 : 0);
      if (s === 'lietus' && tC != null && tC < 1) s = 'šlapdriba';
    }
    const d = WX[s] || { n: s, k: null };
    return { s, n: d.n, k: d.k, sky: d.sky, tC };
  }
  // saulėtekis / saulėlydis Kaune sausio–vasario mėn. (apytiksliai, vietos laiku)
  const SUN = [[1, 523, 970], [15, 510, 993], [32, 487, 1025], [46, 458, 1054], [60, 427, 1083]];
  function dayOfYear(t) { const c = clk(); if (!c || !c.date) return 15; const d = new Date(c.date + 'T12:00:00'); return Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5) + Math.floor(t / 1440); }
  function sunOf(doy) { let a = SUN[0], b = SUN[SUN.length - 1]; for (let i = 0; i < SUN.length - 1; i++) if (doy >= SUN[i][0] && doy <= SUN[i + 1][0]) { a = SUN[i]; b = SUN[i + 1]; } const k = b[0] === a[0] ? 0 : Math.max(0, Math.min(1, (doy - a[0]) / (b[0] - a[0]))); return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
  function lightAt(t) {
    if (!clk()) { const h = new Date().getHours(); return h < 8 || h >= 16 ? 'naktis' : 'diena'; }
    const m = t % 1440; const [up, down] = sunOf(dayOfYear(t));
    if (m >= up + 25 && m < down - 15) return 'diena';
    if ((m >= up - 35 && m < up + 25) || (m >= down - 15 && m < down + 45)) return 'prieblanda';
    return 'naktis';
  }
  const DOW = ['sekmadienis', 'pirmadienis', 'antradienis', 'trečiadienis', 'ketvirtadienis', 'penktadienis', 'šeštadienis'];
  const MON = ['sausio', 'vasario', 'kovo', 'balandžio', 'gegužės', 'birželio', 'liepos', 'rugpjūčio', 'rugsėjo', 'spalio', 'lapkričio', 'gruodžio'];
  function clockText(t) {
    const c = clk(); if (!c || !c.date) return '';
    const d = new Date(c.date + 'T12:00:00'); d.setDate(d.getDate() + Math.floor(t / 1440));
    const m = t % 1440;
    return `${d.getFullYear()} m. ${MON[d.getMonth()]} ${d.getDate()} d., ${DOW[d.getDay()]} · ${pad2(Math.floor(m / 60))}:${pad2(m % 60)}`;
  }
  // laikas bėga tik nuo veiksmų: kelionė, pokalbio tema, vietos apžiūra
  function tick(kind, min) {
    const c = clk(); if (!c || !CS) return;
    const cost = Object.assign({ travel: 15, talk: 4, look: 3 }, c.cost || {});
    const add = min != null ? min : (cost[kind] || 0); if (!add) return;
    const t0 = now(); CS.min = t0 + add;
    const w0 = wxAt(t0).s, w1 = wxAt(CS.min).s, l0 = lightAt(t0), l1 = lightAt(CS.min);
    if (w0 !== w1 || l0 !== l1) { CS.dots.byla = CS.dots.byla || 0; wxChanged = true; }
    if (w0 !== w1 && WXMSG[w1]) { const n = WXMSG[w1]; setTimeout(() => { try { toast('snow', esc(n)); if (!trvT) AUD.scene(); } catch (er) { /* */ } }, trvT ? 1900 : 600); }
    wxHud();
  }
  let wxChanged = false;
  const isNight = () => lightAt(now()) !== 'diena';
  // vietos vaizdas pagal paros metą ir orą: c1_bar@naktis_sninga → c1_bar@naktis → c1_bar@sninga → c1_bar
  // paros meto / oro variantas (img@diena, img@naktis_sninga…), jei toks sugeneruotas; kitaip – pagrindinis vaizdas
  // oro klasė vaizdui: saulėta / šlapia / pūga; kitaip – žiemos (sniego) vaizdas
  const WXC = { 'saulėta': 'sauleta', 'šalčiai': 'sauleta', 'šlapdriba': 'slapia', 'lietus': 'slapia', 'atodrėkis': 'slapia', 'pūga': 'puga' };
  function varOf(img) {
    const V = (GAME.assets || {}).svar; if (!img || !V || !CUR || !CUR.clock) return img;
    try {
      const C = WXC[wxAt(now()).s] || '', L = lightAt(now()), Lb = L === 'diena' ? 'diena' : 'naktis';
      const ks = (C ? [img + '@' + L + '_' + C, img + '@' + Lb + '_' + C] : []).concat([img + '@' + L, img + '@' + Lb]);
      for (const k of ks) if (V.has(k)) return k;
    } catch (er) { /* */ }
    return img;
  }
  // paros meto ir oro variantas (img@diena, img@naktis_slapia, img@diena_sauleta…), jei toks sugeneruotas; kitaip – pagrindinis vaizdas
  function lightVar(img) { return varOf(img); }
  function sceneVar(img, l) { return (!l || l.room !== 'out') ? img : varOf(img); }

  // ---- oras lauko vietose: sniegas / šlapdriba ----
  let wxRaf = null;
  function startWx(cv0) {
    if (!cv0) cancelAnimationFrame(wxRaf);
    const cv = cv0 || document.querySelector('.locfs canvas.wx'); if (!cv) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const g = cv.getContext('2d'); const W = cv.width, H = cv.height; const K = cv.dataset.k;
    if (K === 'fog') return; // rūkas – CSS sluoksnis
    const sleet = K === 'sleet' || K === 'rain', rain = K === 'rain', bliz = K === 'blizzard' || K === 'drift', drift = K === 'drift';
    const N = rain ? 170 : sleet ? 110 : drift ? 90 : bliz ? 320 : K === 'flurry' ? 38 : 140; const P = [];
    for (let i = 0; i < N; i++) P.push([Math.random() * W, Math.random() * H, 0.5 + Math.random() * 1.6, Math.random() * 6.28]);
    let last = 0;
    let raf = null;
    const fr = (t) => {
      if (!cv.isConnected) return;
      raf = requestAnimationFrame(fr); if (!cv0) wxRaf = raf;
      if (t - last < 33) return; last = t; // ~30 kadrų
      g.clearRect(0, 0, W, H);
      g.fillStyle = rain ? 'rgba(170,190,210,.5)' : sleet ? 'rgba(200,215,230,.55)' : 'rgba(240,244,250,.8)';
      for (const q of P) {
        q[3] += 0.03; q[1] += rain ? q[2] * 6 : sleet ? q[2] * 3.2 : bliz ? q[2] * 2.2 : q[2] * 0.9; q[0] += rain ? -q[2] * 0.8 : sleet ? -q[2] * 0.6 : bliz ? q[2] * 4.5 + Math.sin(q[3]) : Math.sin(q[3]) * 0.5;
        if (q[1] > H || q[0] > W + 4) { q[1] = bliz ? Math.random() * H : -4; q[0] = bliz ? -4 : Math.random() * W; }
        const sz = q[2] > 1.4 ? 3 : 2;
        if (sleet) g.fillRect(Math.round(q[0]), Math.round(q[1]), 1, sz + (rain ? 6 : 3)); else g.fillRect(Math.round(q[0]), Math.round(q[1]), sz, sz);
      }
    };
    raf = requestAnimationFrame(fr); if (!cv0) wxRaf = raf;
  }
  const wxOf = () => { if (clk()) { const w = wxAt(now()); return w.k || w.n ? { k: w.k, n: w.n + (w.tC != null ? ' · ' + (w.tC > 0 ? '+' : w.tC < 0 ? '−' : '') + Math.abs(w.tC) + ' °C' : '') } : null; } return ((GAME.assets || {}).wx || {})[CUR && CUR.id]; };
  function wxHud() {
    const el = document.getElementById('wxh'); if (!el) return;
    const w = wxOf();
    if (clk()) { el.textContent = `Kaunas · ${clockText(now())}${w ? ' · ' + w.n : ''}`; return; }
    const d = new Date();
    el.textContent = `Kaunas · ${pad2(d.getHours())}:${pad2(d.getMinutes())}${w ? ' · ' + w.n : ''}`;
  }
  setInterval(wxHud, 30000);

  function modal(html, cls) {
    removeModals();
    const m = document.createElement('div'); m.className = 'modal' + (cls ? ' ' + cls : ''); m.innerHTML = html; stage.appendChild(m);
    kf = null; autoFocus();
  }
  function closeModal() {
    const cz = stage.querySelector('.modal.cozy'), md = AUD.last === 'media';
    clearTimeout(mediaT); stopMedia();
    stopPuz();
    if (puz) { const p = puz; puz = null; if (p.won || p.sudeta) setTimeout(() => finishPuz(p), 0); }
    const ms = stage.querySelectorAll('.modal'); ms.forEach((m) => m.remove()); kf = null; if (cz) cozyEnd(); else if (md) { AUD.last = null; if (CUR && stage.querySelector('.hub')) AUD.scene(); }
    setTimeout(() => { if (!stage.querySelector('.modal')) flushEnv(); }, 60);
  }
  function confirmBox(txt, yes) {
    modal(`<div class="mbox"><p>${fmt(txt)}</p><div class="row end"><button class="btn" data-a="closeModal" data-first="1">Ne</button><button class="btn pri" data-a="yes">Taip</button></div></div>`);
    confirmYes = yes;
  }
  let confirmYes = null, kpCb = null, kpVal = '';
  function keypad(title, cb) {
    kpCb = cb; kpVal = '';
    modal(`<div class="mbox" style="width:720px;align-items:center"><h3 style="font-size:40px;text-align:center">${esc(title)}</h3><div class="screen" style="width:480px;text-align:center"><div class="inp" id="kpin" style="margin:0"><span style="opacity:.35">_</span></div></div>
      <div class="keypad">${[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `<button class="key" data-a="kp" data-v="${n}">${n}</button>`).join('')}<button class="key" data-a="kp" data-v="del">⌫</button><button class="key" data-a="kp" data-v="0">0</button><button class="key ok" data-a="kp" data-v="ok">OK</button></div>
      <button class="btn" data-a="closeModal">Atšaukti</button></div>`);
  }
  function kpKey(k) {
    SND.play('beep');
    if (k === 'del') kpVal = kpVal.slice(0, -1); else if (k === 'ok') { const v = kpVal; kpVal = ''; kpCb && kpCb(v); } else if (kpVal.length < 12) kpVal += k;
    const el = document.getElementById('kpin'); if (el) el.innerHTML = esc(kpVal) || '<span style="opacity:.35">_</span>';
  }
  function pinScreen() {
    keypad('Įveskite PIN kodą', (v) => { if (v === String(GAME.config.pin)) { S.pin = true; save(); closeModal(); titleScreen(); } else toast('lock', 'Neteisingas PIN.'); });
    const c = stage.querySelector('[data-a="closeModal"]'); if (c) c.remove();
  }

  /* ---------- galvosūkiai ---------- */
  // Tipai: torn (suplėšytas lapas / nuotrauka – sukeisti ir pasukti skiautes), cctv (prasukti įrašą ir pažymėti kadrą),
  // pattern (telefono atrakinimo raštas). Kombinacijos – CUR.combos (daiktų derinimas).
  let puz = null;
  const rnd = (a, b) => a + Math.random() * (b - a);
  function stopPuz() { if (puz && puz.t) { clearInterval(puz.t); puz.t = null; } }
  function openPuzzle(pid, done) {
    const P = CUR.puzzles && CUR.puzzles[pid];
    if (!P) { console.warn('nėra galvosūkio', pid); if (done) { CS.flags['p:' + pid] = 1; done(); } return; }
    stopPuz();
    puz = { pid, P, done, sel: -1, won: false };
    SND.play('paper');
    if (P.type === 'torn') tornOpen();
    else if (P.type === 'cctv') cctvOpen();
    else if (P.type === 'pattern') patOpen();
  }
  function puzShell(left, cls) {
    const P = puz.P;
    modal(`<div class="mbox puz ${cls || ''}"><div class="pzl" id="pzl">${left}</div><div class="pzr"><div class="lbl">${esc(P.kind || 'Galvosūkis')}</div><h3>${esc(P.title)}</h3><div class="pzi" id="pzi">${fmt(P.intro || '')}</div><div id="pzs" class="pzs"></div><div class="row end" style="margin-top:auto"><button class="btn" data-a="closeModal">Uždaryti</button></div></div></div>`, 'puzm');
  }
  function puzWin() {
    if (!puz || puz.won) return;
    puz.won = true; stopPuz(); SND.play('solve');
    const box = document.getElementById('pzs');
    if (box) box.innerHTML = `<div class="pzwin"><div class="lbl">Išspręsta</div>${fmt(puz.P.win || '')}</div>${puz.P.media ? mediaBtn(puz.P.media) : ''}<button class="btn pri" data-a="pzDone" data-first="1">Toliau ▸</button>`;
    const pzl = document.getElementById('pzl'); if (pzl) pzl.classList.add('won');
    kf = null; autoFocus();
  }
  function pzDone() { closeModal(); } // closeModal užbaigia išspręstą galvosūkį
  function finishPuz(p) {
    if (!p.pid) return; // ekrane dėliojama voko nuotrauka – be pasekmių
    if (has('p:' + p.pid)) return;
    CS.flags['p:' + p.pid] = 1; apply(p.P.fx); save();
    if (p.done) p.done(); else { if (view === 'items' && !sub) renderView(); checkTriggers(); }
  }

  // --- suplėšytas lapas ---
  function paperCanvas(P, cb) {
    const W = P.w || 1200, H = P.h || 800;
    const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
    const fam = P.font === 'type' ? '"Courier Prime"' : P.font === 'sans' ? '"IBM Plex Sans"' : 'Caveat';
    const marks = () => (P.marks || []).forEach((m) => {
      g.save(); g.translate(m.x, m.y); g.rotate((m.r || 0) * Math.PI / 180);
      g.font = `${m.bold ? '700 ' : ''}${m.size || 48}px ${m.font === 'hand' ? 'Caveat' : m.font === 'type' ? '"Courier Prime"' : '"IBM Plex Sans"'}`;
      if (m.bg) { const w = g.measureText(m.text).width; g.fillStyle = m.bg; g.fillRect(-12, -(m.size || 48) * 0.85, w + 24, (m.size || 48) * 1.15); }
      g.fillStyle = m.color || '#111'; g.fillText(m.text, 0, 0); g.restore();
    });
    const draw = (img) => {
      if (P.paper === 'photo') {
        g.fillStyle = '#efe9dc'; g.fillRect(0, 0, W, H);
        const m = 26;
        if (img) {
          g.imageSmoothingEnabled = false;
          const r = Math.max((W - 2 * m) / img.width, (H - 2 * m) / img.height), iw = img.width * r, ih = img.height * r;
          g.save(); g.beginPath(); g.rect(m, m, W - 2 * m, H - 2 * m); g.clip(); g.drawImage(img, m + (W - 2 * m - iw) / 2 + (P.dx || 0), m + (H - 2 * m - ih) / 2 + (P.dy || 0), iw, ih); g.restore();
        }
        marks();
      } else {
        g.fillStyle = P.bg || '#e7dec6'; g.fillRect(0, 0, W, H);
        for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(90,70,40,${Math.random() * 0.07})`; g.fillRect(Math.random() * W, Math.random() * H, 2 + Math.random() * 2, 2); }
        if (P.lines !== false) { g.strokeStyle = 'rgba(70,110,160,.28)'; g.lineWidth = 2; for (let y = (P.y0 || 150) + 18; y < H; y += (P.lh || 78)) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } }
        if (P.stain) { const [sx, sy, sr] = P.stain; const gr = g.createRadialGradient(sx, sy, sr * 0.75, sx, sy, sr); gr.addColorStop(0, 'rgba(120,80,40,0)'); gr.addColorStop(0.85, 'rgba(120,80,40,.18)'); gr.addColorStop(1, 'rgba(120,80,40,0)'); g.fillStyle = gr; g.beginPath(); g.arc(sx, sy, sr, 0, 7); g.fill(); }
        g.fillStyle = P.ink || '#1d2a4a'; g.font = `${P.size || 66}px ${fam}`;
        String(P.text || '').split('\n').forEach((ln, i) => { g.save(); g.translate(P.x || 80, (P.y0 || 150) + i * (P.lh || 78)); g.rotate((P.tilt == null ? -1.2 : P.tilt) * Math.PI / 180); g.fillText(ln, 0, 0); g.restore(); });
        marks();
      }
      cb(c);
    };
    const fontsReady = document.fonts && document.fonts.load ? Promise.all([document.fonts.load(`${P.size || 66}px ${fam}`), document.fonts.load('48px Caveat'), document.fonts.load('48px "IBM Plex Sans"')]).catch(() => 0) : Promise.resolve();
    if (P.paper === 'photo') { const im = new Image(); im.onload = () => fontsReady.then(() => draw(im)); im.onerror = () => draw(null); im.src = `${ART.base}img/s/${P.img}.webp`; }
    else fontsReady.then(() => draw());
  }
  function slicePieces(c, cols, rows) {
    const W = c.width, H = c.height, cw = W / cols, ch = H / rows, out = [];
    const edge = (n, fixed) => { const a = []; for (let i = 0; i <= n; i += 12) a.push(fixed ? 0 : rnd(0, 7)); return a; };
    // bendri kraštai tarp gretimų skiaučių – kad jos „tiktų“ viena prie kitos
    const hE = [], vE = [];
    for (let r = 0; r <= rows; r++) { hE[r] = []; for (let k = 0; k < cols; k++) hE[r][k] = edge(cw, r === 0 || r === rows); }
    for (let k = 0; k <= cols; k++) { vE[k] = []; for (let r = 0; r < rows; r++) vE[k][r] = edge(ch, k === 0 || k === cols); }
    for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) {
      const pc = document.createElement('canvas'); pc.width = Math.round(cw); pc.height = Math.round(ch); const g = pc.getContext('2d');
      g.beginPath();
      hE[r][k].forEach((d, i) => g.lineTo(Math.min(i * 12, cw), d));
      vE[k + 1][r].forEach((d, i) => g.lineTo(cw - d, Math.min(i * 12, ch)));
      hE[r + 1][k].slice().reverse().forEach((d, i, a) => g.lineTo(Math.min((a.length - 1 - i) * 12, cw), ch - d));
      vE[k][r].slice().reverse().forEach((d, i, a) => g.lineTo(d, Math.min((a.length - 1 - i) * 12, ch)));
      g.closePath(); g.save(); g.clip(); g.drawImage(c, -k * cw, -r * ch); g.restore();
      g.strokeStyle = 'rgba(255,250,235,.55)'; g.lineWidth = 2; g.stroke();
      out.push(pc.toDataURL('image/png'));
    }
    return out;
  }
  // Suplėšytas lapas: netaisyklingos skiautės (Voronojus + triukšmas, be salelių), kaip tikras plėštas popierius.
  // Kairėje – lenta su skiaučių kontūrais, dešinėje – išbarstytos skiautės. Pasirinkite skiautę, tada vietą lentoje.
  function tearCanvas(c, n, seed) {
    let sd = seed >>> 0 || 7; const R = () => ((sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296);
    const W = c.width, H = c.height, S = 2, w = Math.ceil(W / S), h = Math.ceil(H / S);
    const vnoise = (cell) => { const gw = Math.ceil(w / cell) + 2, gh = Math.ceil(h / cell) + 2, g = new Float32Array(gw * gh); for (let i = 0; i < g.length; i++) g[i] = R() * 2 - 1;
      const o = new Float32Array(w * h); for (let y = 0; y < h; y++) { const fy = y / cell, y0 = fy | 0, ty = fy - y0; for (let x = 0; x < w; x++) { const fx = x / cell, x0 = fx | 0, tx = fx - x0;
        const a = g[y0 * gw + x0], b = g[y0 * gw + x0 + 1], cc = g[(y0 + 1) * gw + x0], d = g[(y0 + 1) * gw + x0 + 1];
        const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty); o[y * w + x] = (a + (b - a) * sx) + ((cc + (d - cc) * sx) - (a + (b - a) * sx)) * sy; } } return o; };
    const amp = Math.min(w, h), nx1 = vnoise(Math.max(8, amp / 5)), nx2 = vnoise(Math.max(4, amp / 14)), ny1 = vnoise(Math.max(8, amp / 5)), ny2 = vnoise(Math.max(4, amp / 14)), fx = vnoise(3), fy = vnoise(3);
    const cols = Math.max(2, Math.round(Math.sqrt(n * w / h))), rows = Math.max(1, Math.ceil(n / cols)), pts = [];
    for (let r = 0; r < rows; r++) for (let q = 0; q < cols && pts.length < n; q++) pts.push([(q + 0.5 + (R() - 0.5) * 0.66) * w / cols, (r + 0.5 + (R() - 0.5) * 0.66) * h / rows]);
    const N = pts.length, lab = new Int8Array(w * h), lab2 = new Int8Array(w * h);
    for (let y = 0, k = 0; y < h; y++) for (let x = 0; x < w; x++, k++) {
      const X = x + (nx1[k] * 0.06 + nx2[k] * 0.02) * amp + fx[k] * 1.5, Y = y + (ny1[k] * 0.06 + ny2[k] * 0.02) * amp + fy[k] * 1.5;
      let b1 = 1e9, b2 = 1e9, i1 = 0, i2 = 0; for (let i = 0; i < N; i++) { const dx = X - pts[i][0], dy = Y - pts[i][1], d = dx * dx + dy * dy; if (d < b1) { b2 = b1; i2 = i1; b1 = d; i1 = i; } else if (d < b2) { b2 = d; i2 = i; } }
      lab[k] = i1; lab2[k] = i2;
    }
    // salelės → kaimynui (paliekama didžiausia vientisa dalis)
    const seen = new Int32Array(w * h).fill(-1), st = new Int32Array(w * h);
    for (let i = 0; i < N; i++) { let best = -1, bestN = 0, comp = 0; const comps = [];
      for (let k = 0; k < w * h; k++) { if (lab[k] !== i || seen[k] >= 0) continue; let sp = 0, cnt = 0; st[sp++] = k; seen[k] = comp;
        while (sp) { const z = st[--sp]; cnt++; const zx = z % w; for (const nb of [z - 1, z + 1, z - w, z + w]) { if (nb < 0 || nb >= w * h || (nb === z - 1 && zx === 0) || (nb === z + 1 && zx === w - 1)) continue; if (lab[nb] === i && seen[nb] < 0) { seen[nb] = comp; st[sp++] = nb; } } }
        comps.push(comp); if (cnt > bestN) { bestN = cnt; best = comp; } comp++; }
      for (let k = 0; k < w * h; k++) if (lab[k] === i && seen[k] !== best) lab[k] = lab2[k];
      seen.fill(-1);
    }
    const src = c.getContext('2d').getImageData(0, 0, W, H).data, pieces = [];
    const edgeAt = (x, y) => { const k = y * w + x, l = lab[k]; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const xx = x + dx, yy = y + dy; if (xx >= 0 && yy >= 0 && xx < w && yy < h && lab[yy * w + xx] !== l) return true; } return false; };
    for (let i = 0; i < N; i++) {
      let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1, sx = 0, sy = 0, cnt = 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (lab[y * w + x] === i) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; sx += x; sy += y; cnt++; }
      const px0 = x0 * S, py0 = y0 * S, pw = (x1 - x0 + 1) * S, ph = (y1 - y0 + 1) * S;
      const pc = document.createElement('canvas'); pc.width = pw; pc.height = ph; const g = pc.getContext('2d'), id = g.createImageData(pw, ph), o = id.data;
      for (let y = 0; y < ph; y++) for (let x = 0; x < pw; x++) { const X = px0 + x, Y = py0 + y; if (X >= W || Y >= H) continue; const lx = (X / S) | 0, ly = (Y / S) | 0; if (lab[ly * w + lx] !== i) continue;
        const so = (Y * W + X) * 4, oo = (y * pw + x) * 4;
        if (edgeAt(lx, ly) && fx[ly * w + lx] > -0.35) { o[oo] = 246; o[oo + 1] = 242; o[oo + 2] = 230; } else { o[oo] = src[so]; o[oo + 1] = src[so + 1]; o[oo + 2] = src[so + 2]; }
        o[oo + 3] = 255; }
      g.putImageData(id, 0, 0);
      // vieta lentoje paspaudimui – taškas skiautės viduje, arčiausiai svorio centro
      let cx = sx / cnt, cy = sy / cnt; if (lab[(cy | 0) * w + (cx | 0)] !== i) { let bd = 1e9; for (let y = y0; y <= y1; y += 2) for (let x = x0; x <= x1; x += 2) if (lab[y * w + x] === i && !edgeAt(x, y)) { const d = (x - cx) ** 2 + (y - cy) ** 2; if (d < bd) { bd = d; var bx = x, by = y; } } if (bd < 1e9) { cx = bx; cy = by; } }
      pieces.push({ url: pc.toDataURL('image/png'), x: px0, y: py0, w: pw, h: ph, cx: cx * S, cy: cy * S });
    }
    // lentos kontūrai
    const oc = document.createElement('canvas'); oc.width = W; oc.height = H; const og = oc.getContext('2d'), oid = og.createImageData(W, H), od = oid.data;
    for (let Y = 0; Y < H; Y++) for (let X = 0; X < W; X++) { const k = (Y * W + X) * 4, lx = (X / S) | 0, ly = (Y / S) | 0, e = edgeAt(lx, ly) || X < 2 || Y < 2 || X > W - 3 || Y > H - 3;
      od[k] = e ? 150 : 34; od[k + 1] = e ? 140 : 31; od[k + 2] = e ? 120 : 27; od[k + 3] = 255; }
    og.putImageData(oid, 0, 0);
    return { pieces, board: oc.toDataURL('image/png'), W, H };
  }
  function tornOpen() {
    const P = puz.P, n = P.n || (P.cols || 3) * (P.rows || 2);
    puzShell('<div class="dim" style="font-size:30px">Ruošiama…</div>', 'torn');
    paperCanvas(P, (c) => {
      if (!puz || puz.P !== P) return;
      setTimeout(() => {
        if (!puz || puz.P !== P) return;
        let T; try { T = tearCanvas(c, n, (P.seed || 0) + 7 + Math.floor(Math.random() * 1000)); } catch (e) { logErr('Skiautės: ' + e.message); T = null; }
        if (!T) { puzWin(); return; }
        puz.full = c.toDataURL('image/png'); puz.T = T; puz.placed = T.pieces.map(() => false); puz.sel = -1;
        puz.order = T.pieces.map((_, i) => i).sort(() => Math.random() - 0.5);
        puz.rot = T.pieces.map(() => (P.rotate ? [0, 90, 180, 270][Math.floor(Math.random() * 4)] : 0));
        puz.tilt = T.pieces.map(() => Math.round((Math.random() - 0.5) * 24));
        if (P.rotate && puz.rot.every((x) => !x)) puz.rot[0] = 90;
        puz.k = Math.min(720 / T.W, 820 / T.H);
        if (!document.getElementById('pzs')) return; // langas jau uždarytas
        document.getElementById('pzs').innerHTML = `<p class="dim">Pasirinkite skiautę dešinėje, tada – vietą lentoje, kurios kontūras jai tinka.${P.rotate ? ' Dar kartą paspaudus pasirinktą skiautę – ji pasisuka.' : ''}</p><p id="pzmsg" class="dim" style="min-height:40px"></p>`;
        tornDraw();
      }, 30);
    });
  }
  function tornDraw(focus) {
    const el = document.getElementById('pzl'); if (!el || !puz || !puz.T) return; const T = puz.T, k = puz.k;
    const bw = Math.round(T.W * k), bh = Math.round(T.H * k);
    const board = `<div class="tboard" style="width:${bw}px;height:${bh}px"><img class="tbg" src="${T.board}" alt="" style="width:${bw}px;height:${bh}px">${T.pieces.map((p, i) => puz.placed[i] ? `<img class="tput" src="${p.url}" alt="" style="left:${Math.round(p.x * k)}px;top:${Math.round(p.y * k)}px;width:${Math.round(p.w * k)}px;height:${Math.round(p.h * k)}px">` : '').join('')}${T.pieces.map((p, i) => puz.placed[i] ? '' : `<button class="tslot" data-a="pzSlot" data-v="${i}" aria-label="Vieta ${i + 1}" style="left:${Math.round(p.cx * k) - 34}px;top:${Math.round(p.cy * k) - 34}px"></button>`).join('')}</div>`;
    const tk = Math.min(1, 190 / Math.max(...T.pieces.map((p) => Math.max(p.w, p.h) * k)));
    const tray = `<div class="ttray">${puz.order.filter((i) => !puz.placed[i]).map((i) => { const p = T.pieces[i]; return `<button class="tpc ${puz.sel === i ? 'sel' : ''}" data-a="pzPiece" data-v="${i}"><img src="${p.url}" alt="" draggable="false" style="width:${Math.round(p.w * k * tk)}px;height:${Math.round(p.h * k * tk)}px;transform:rotate(${puz.rot[i] + puz.tilt[i]}deg)"></button>`; }).join('')}</div>`;
    el.innerHTML = `<div class="twrap">${board}${tray}</div>`;
    if (focus && lastInput === 'key') { const b = el.querySelector(focus); if (b) setKF(b); }
  }
  function tornMsg(t) { const m = document.getElementById('pzmsg'); if (m) m.textContent = t; }
  function tornPiece(i) {
    if (puz.won) return; i = +i;
    if (puz.sel === i && puz.P.rotate) { puz.rot[i] = (puz.rot[i] + 90) % 360; SND.play('paper2'); tornDraw(`.tpc[data-v="${i}"]`); return; }
    puz.sel = i; SND.play('tick'); tornMsg('Dabar pasirinkite vietą lentoje.'); tornDraw('.tslot');
  }
  function tornSlot(j) {
    if (puz.won) return; j = +j;
    if (puz.sel < 0) { tornMsg('Pirmiausia pasirinkite skiautę dešinėje.'); return; }
    const i = puz.sel;
    if (i !== j) { SND.play('tick'); tornMsg('Netinka – kontūras kitoks.'); return; }
    if (puz.rot[i] % 360) { SND.play('tick'); tornMsg('Vieta ta, bet skiautė apversta – pasukite ją.'); return; }
    puz.placed[i] = true; puz.sel = -1; SND.play('paper2'); tornMsg('');
    tornDraw('.tpc');
    const z = puz; if (z.placed.every(Boolean)) z.sudeta = true; // jei langas uždaromas iškart po paskutinės skiautės, galvosūkis vis tiek įskaitomas
    if (z.sudeta) setTimeout(() => { if (puz !== z) return; const el = document.getElementById('pzl'); if (el) el.innerHTML = `<div class="whole"><img src="${puz.full}" alt="" style="max-width:1150px;max-height:860px"></div>`; puzWin(); }, 450);
  }

  // --- vaizdo kameros įrašas ---
  function cctvOpen() {
    const P = puz.P;
    puz.i = 0; puz.marked = [];
    puzShell(`<div class="cscr" id="cscr"></div><div class="tl" id="ctl"></div><div class="row center ctrls"><button class="btn" data-a="pzF" data-v="-3">◂◂</button><button class="btn" data-a="pzF" data-v="-1">◂ Kadras</button><button class="btn" data-a="pzPlay" id="pzplay">▶ Paleisti</button><button class="btn" data-a="pzF" data-v="1" data-first="1">Kadras ▸</button><button class="btn" data-a="pzF" data-v="3">▸▸</button><button class="btn pri" data-a="pzMark">Pažymėti kadrą</button></div>`, 'cctvp');
    cctvDraw();
  }
  function cctvDraw() {
    const P = puz.P, f = P.frames[puz.i], scr = document.getElementById('cscr'); if (!scr) return;
    const z = f.zoom || P.zoom; const tr = z ? `transform:scale(${z[2]});transform-origin:${z[0]}% ${z[1]}%` : '';
    scr.className = 'cscr ' + (f.fx || '');
    scr.innerHTML = `<img src="${ART.base}img/s/${f.img}.webp" alt="" draggable="false" style="${tr}"><div class="cam">${esc(f.cam || P.cam || 'KAMERA 1')}</div><div class="ts">${esc(P.date || '')} ${esc(f.t || '')}</div><div class="rec">● REC</div><div class="scan"></div>${puz.marked.includes(puz.i) ? '<div class="mk">PAŽYMĖTA</div>' : ''}`;
    const tl = document.getElementById('ctl');
    if (tl) tl.innerHTML = P.frames.map((x, i) => `<i class="${i === puz.i ? 'on' : ''} ${puz.marked.includes(i) ? 'mk' : ''}"></i>`).join('');
    const tg = [].concat(P.target);
    const s = document.getElementById('pzs');
    if (s && !puz.won) s.innerHTML = `<div class="dim">Kadras ${puz.i + 1} iš ${P.frames.length}</div>${tg.length > 1 ? `<div>Pažymėta: <b>${puz.marked.length} iš ${tg.length}</b></div>` : ''}`;
  }
  function cctvStep(d) {
    if (puz.won) return;
    const n = puz.P.frames.length; puz.i = Math.max(0, Math.min(n - 1, puz.i + (+d)));
    SND.play('blip'); cctvDraw();
  }
  function cctvPlay() {
    if (puz.won) return;
    const b = document.getElementById('pzplay');
    if (puz.t) { stopPuz(); if (b) b.textContent = '▶ Paleisti'; return; }
    if (puz.i >= puz.P.frames.length - 1) puz.i = 0;
    if (b) b.textContent = '❚❚ Sustabdyti';
    puz.t = setInterval(() => { if (!puz) return; if (puz.i >= puz.P.frames.length - 1) { stopPuz(); const bb = document.getElementById('pzplay'); if (bb) bb.textContent = '▶ Paleisti'; return; } puz.i++; cctvDraw(); }, puz.P.speed || 900);
    cctvDraw();
  }
  function cctvMark() {
    if (puz.won) return;
    if (puz.t) cctvPlay();
    const tg = [].concat(puz.P.target);
    if (!tg.includes(puz.i)) { SND.play('wrong'); toast('camera', puz.P.miss || 'Šiame kadre nieko reikšmingo nesimato.'); return; }
    if (!puz.marked.includes(puz.i)) { puz.marked.push(puz.i); SND.play('shutter'); }
    cctvDraw();
    if (tg.every((x) => puz.marked.includes(x))) puzWin();
  }

  // --- telefono atrakinimo raštas ---
  function patOpen() {
    puz.seq = [];
    puzShell(`<div class="phonepz ${esc(puz.P.skin || '')}"><div class="ph-top">${esc(puz.P.phone || 'Užrakinta')}</div><div class="ph-clock">${esc(puz.P.clock == null ? '03:14' : puz.P.clock)}</div><div class="ph-grid" id="phg"></div><div class="ph-msg" id="phm">${esc(puz.P.prompt || 'Nubrėžkite raštą')}</div></div>`, 'pat');
    document.getElementById('pzs').innerHTML = `<p class="dim">${esc(puz.P.how || 'Spauskite taškus eilės tvarka. Kiekvienas taškas – tik kartą.')}</p><div class="row"><button class="btn" data-a="pzClr">Išvalyti</button><button class="btn pri" data-a="pzUnlock">Atrakinti</button></div>`;
    patDraw();
  }
  const DOT = (n) => [((n - 1) % 3) * 200 + 100, Math.floor((n - 1) / 3) * 200 + 100];
  function patDraw(focusN) {
    const P = puz.P, el = document.getElementById('phg'); if (!el) return;
    const path = (s) => s.map((n) => DOT(n).join(',')).join(' ');
    const smudge = P.smudge ? `<polyline points="${path(P.seq)}" fill="none" stroke="rgba(220,225,230,.065)" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>` : '';
    el.innerHTML = `<svg viewBox="0 0 600 600">${smudge}<polyline points="${path(puz.seq)}" fill="none" stroke="#9fc48a" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/></svg>${[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => { const [x, y] = DOT(n); return `<button class="dot ${puz.seq.includes(n) ? 'on' : ''}" data-a="pzDot" data-v="${n}" style="left:${x - 60}px;top:${y - 60}px"><i></i></button>`; }).join('')}`;
    if (focusN != null && lastInput === 'key') { const b = el.querySelector(`.dot[data-v="${focusN}"]`); if (b) setKF(b); }
  }
  function patDot(n) { if (puz.won) return; n = +n; if (!puz.seq.includes(n)) { puz.seq.push(n); SND.play('tick'); } patDraw(n); }
  function patUnlock() {
    if (puz.won) return;
    const m = document.getElementById('phm');
    if (puz.seq.join('') === puz.P.seq.join('')) { if (m) m.textContent = 'Atrakinta'; puzWin(); return; }
    SND.play('wrong'); if (m) m.textContent = 'Neteisingas raštas';
    const g = document.querySelector('.phonepz'); if (g) { g.classList.remove('shake'); void g.offsetWidth; g.classList.add('shake'); }
    puz.seq = []; patDraw();
  }

  // --- daiktų derinimas ---
  function comboPick(a) {
    const others = CS.items.filter((x) => x !== a);
    if (!others.length) { toast('bag', 'Daugiau įkalčių neturite.'); return; }
    modal(`<div class="mbox" style="width:1500px"><h3>Derinti „${esc(CUR.items[a].n)}“ su…</h3><div class="pick scroll">${others.map((id) => { const x = CUR.items[id]; return `<button class="itm" data-a="combo" data-v="${id}">${ART.icon(x.i)}<span>${esc(x.n)}</span></button>`; }).join('')}</div><div class="row end"><button class="btn" data-a="closeModal">Atšaukti</button></div></div>`);
    comboA = a;
  }
  let comboA = null;
  function combo(b) {
    const a = comboA; comboA = null;
    const r = (CUR.combos || []).find((x) => (x.a === a && x.b === b) || (x.a === b && x.b === a));
    if (!r) { closeModal(); SND.play('wrong'); toast('bag', 'Kartu šie daiktai nieko naujo neatskleidžia.'); return; }
    const f = 'k:' + r.a + '+' + r.b;
    if (has(f)) { closeModal(); toast('bag', 'Šį derinį jau išbandėte.'); return; }
    CS.flags[f] = 1; apply(r.fx || r); save(); SND.play('solve');
    modal(`<div class="mbox" style="width:1180px"><div class="lbl">Derinys</div><h3>${esc(r.title || 'Kažkas paaiškėjo')}</h3><p>${fmt(r.text || '')}</p><div class="row end"><button class="btn pri" data-a="comboOk" data-first="1">Gerai</button></div></div>`);
  }

  /* ---------- telefonas: skaitmeniniai įkalčiai per QR ---------- */
  function mediaUrl(k) { const o = /^https?:/.test(location.protocol) && !/localhost|127\.0/.test(location.host) ? location.origin : ((GAME.config && GAME.config.url) || 'https://d.pivor.lt'); return `${o}/m?k=${encodeURIComponent(k)}`; }
  function mediaBtn(k) { const m = CUR.media && CUR.media[k]; if (!m) return ''; const seen = has('q:' + k); return `<button class="btn ${seen ? '' : 'pri'} mbtn" data-a="media" data-v="${k}">${ART.icon('phone')} ${seen ? 'Vėl atidaryti telefone' : esc(m.btn || 'Peržiūrėti telefonu')}</button>`; }
  let mediaT = null;
  // Pirmiausia – telefonas (QR). Jei per 10 s nepavyksta, atsiranda galimybė peržiūrėti televizoriuje.
  function mediaModal(k) {
    const m = CUR.media[k]; SND.play('phone'); if (m.type !== 'photo') { voiceStop(); AUD.set(null, [], 'none', { ev: [] }); AUD.last = 'media'; } // kol klausomės įrašo, kambarys nutyla
    const qr = window.QR ? QR.svg(mediaUrl(k), 430) : '';
    const seen = has('q:' + k);
    modal(`<div class="mbox qrm" style="width:1300px"><div class="qrw">${qr}</div><div class="qrt"><div class="lbl">Skaitmeninis įkaltis</div><h3>${esc(m.title)}</h3><p>${fmt(m.tv || 'Nuskenuokite kodą telefono kamera – įkaltis atsidarys telefone. Pirmą kartą telefonas paprašys to paties PIN.')}</p><div class="dim sm">${esc(mediaUrl(k).replace(/^https?:\/\//, ''))}</div>
      <div class="qrtv ${seen ? '' : 'hidden'}" id="qrtv"><span>Nepavyksta su telefonu?</span><button class="btn sm" data-a="mediaTv" data-v="${k}">Rodyti ekrane</button></div>
      <div class="row end" style="margin-top:auto">${seen ? '' : `<button class="btn pri" data-a="mediaDone" data-v="${k}" data-first="1">Peržiūrėjome ✓</button>`}<button class="btn" data-a="closeModal">Uždaryti</button></div></div></div>`);
    clearTimeout(mediaT);
    if (!seen) mediaT = setTimeout(() => { const e = document.getElementById('qrtv'); if (e) { e.classList.remove('hidden'); e.classList.add('show'); } }, 10000);
  }
  // Atsarginis būdas: tas pats telefono puslapis televizoriuje + mygtukai pulteliui
  function mediaTv(k) {
    const m = CUR.media[k]; clearTimeout(mediaT);
    removeModals();
    let c = '';
    if (m.type === 'video' || m.type === 'audio' || m.type === 'phone') c += `<button class="btn" data-a="mtv" data-v="play" data-first="1">▶ / ❚❚</button><button class="btn" data-a="mtv" data-v="back">⟲ 10 s</button><button class="btn" data-a="mtv" data-v="fwd">10 s ⟳</button>`;
    if (m.transcript) c += `<button class="btn" data-a="mtv" data-v="tr">Rodyti tekstą</button>`;
    if (m.type === 'phone') c += [['msgs', 'Žinutės', m.msgs], ['calls', 'Skambučiai', m.calls], ['gal', 'Galerija', m.gallery], ['memos', 'Diktofonas', m.memos], ['notes', 'Užrašai', m.notes]].filter((t) => t[2]).map(([kk, n]) => `<button class="btn" data-a="mtv" data-v="tab:${kk}">${n}</button>`).join('');
    c += `<button class="btn" data-a="mtv" data-v="up">▲</button><button class="btn" data-a="mtv" data-v="down">▼</button>`;
    modal(`<div class="mbox mtv"><iframe id="mtvf" src="${ART.base}m/index.html?k=${encodeURIComponent(k)}&tv=1" allow="autoplay; fullscreen"></iframe><div class="mtvc"><div class="lbl">Skaitmeninis įkaltis · ekrane</div><h3>${esc(m.title)}</h3><div class="dim">${esc(m.meta || '')}</div><div class="mtvb">${c}</div>
      <div class="row end" style="margin-top:auto">${has('q:' + k) ? '' : `<button class="btn pri" data-a="mediaDone" data-v="${k}">Peržiūrėjome ✓</button>`}<button class="btn" data-a="closeModal">Uždaryti</button></div></div></div>`, 'mtvm');
  }
  function mtv(v) {
    const f = document.getElementById('mtvf'); if (!f) return; let d; try { d = f.contentDocument; } catch (e) { return; } if (!d) return;
    const vis = [...d.querySelectorAll('video,audio')].filter((x) => x.offsetParent !== null); const el = vis[0];
    if (v === 'play' && el) { if (el.paused) el.play(); else el.pause(); }
    if (v === 'back' && el) el.currentTime = Math.max(0, el.currentTime - 10);
    if (v === 'fwd' && el) el.currentTime = Math.min(el.duration || 1e9, el.currentTime + 10);
    if (v === 'tr') { const b = d.getElementById('trb'); if (b) b.click(); }
    if (v.startsWith('tab:')) { const b = d.querySelector(`.tabs button[data-k="${v.slice(4)}"]`); if (b) b.click(); }
    if (v === 'up' || v === 'down') f.contentWindow.scrollBy(0, v === 'up' ? -260 : 260);
  }
  function mediaDone(k) {
    const m = CUR.media[k]; const first = !has('q:' + k); if (first) { CS.flags['q:' + k] = 1; apply(m.fx); save(); SND.play('paper'); }
    closeModal(); if (view === 'items' && !sub) renderView(); checkTriggers();
    if (first && m.hint) toast(null, esc(m.hint));
  }

  /* ---------- veiksmai ---------- */
  const A = {
    title: titleScreen, archive, howto, howtoAll, settings, diag,
    dtest: (v) => { const d = document.getElementById('dres'); if (d) d.textContent = 'Paspaustas mygtukas ' + v + ' ✓'; },
    speed: (v) => { S.speed = +v; save(); settings(); },
    ptest: () => {
      const r = document.getElementById('pres'); if (r) r.textContent = 'Siunčiama…';
      fetch('api/push', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ send: { title: 'Kauno šešėliai', body: 'Bandymas iš televizoriaus: telefonas paruoštas tyrimui.', url: '/telefonas', tag: 'ks-test' } }) })
        .then((x) => x.json()).then((j) => { if (r) r.textContent = !j.ok ? 'Nepavyko ✗' : j.phones ? `Išsiųsta ✓ (telefonų: ${j.phones}, pristatyta: ${j.sent})` : 'Nė vienas telefonas neįjungęs pranešimų ✗'; })
        .catch((e) => { if (r) r.textContent = 'Klaida ✗ ' + e.message; });
    },
    vtest: () => { const r = document.getElementById('vres'); const V = (GAME.assets || {}).vset; const k = V && [...V][0]; if (!k) { if (r) r.textContent = 'Balsų sąrašo nėra ✗'; return; } if (r) r.textContent = 'Groja…'; playVoiceUrl(`snd/v_${k}.mp3`, Math.min(1, ((S.vol && S.vol.voice) || 8) / 10)).then((st) => { if (r) r.textContent = 'Balsas groja ✓ (' + st + ')'; }, (e) => { if (r) r.textContent = 'Balsas negroja ✗ ' + ((e && e.message) || ''); }); },
    dvSym: () => {
      const D0 = dv && dv.docs[dv.i]; if (!D0) return;
      const k = D0.sym; const had = k && S.syms && S.syms[k];
      if (k && !had) { apply({ sym: k }); save(); SND.play('paper2'); }
      else toast('note', had ? 'Šitą jau pažymėjau užrašinėje.' : pick(['Ne, čia nieko keisto.', 'Atrodo įprastai.', 'Nieko neįprasto nepastebiu.']));
    },
    caseRestart: (v) => { const c = caseById(v); confirmBox(`Pradėti bylą „${c ? c.title : v}“ iš naujo? Šios bylos eiga bus ištrinta, kitos bylos ir nustatymai liks.`, () => { delete S.cases[v]; save(); closeModal(); archive(); }); },
    resetAll: () => confirmBox('Ištrinti visą progresą? To atšaukti negalima.', () => { const o = S; S = { unlocked: ['c0', 'c1'], solved: {}, cases: {}, speed: o.speed == null ? 1 : o.speed, pin: o.pin, vol: Object.assign({ music: 6, sfx: 8, amb: 6, voice: 8 }, o.vol || {}), travel: o.travel == null ? true : o.travel, players: 1 }; save(); closeModal(); titleScreen(); }),
    yes: () => { const f = confirmYes; confirmYes = null; f && f(); },
    closeModal,
    notesP: () => { protoOn = false; voiceStop(); clearTimeout(prT); renderView(); autoFocus(); }, protoP: (v) => { protoOn = true; voiceStop(); clearTimeout(prT); if (v) prP = v; renderView(); if (lastInput === 'key') setTimeout(() => { const b = stage.querySelector(v ? '.prn.on' : '.prn.on, .ntabs .pri'); if (b) setKF(b); }, 40); }, protoSay: (v) => protoSay(+v),
    fsT: () => { S.full = true; save(); fsIn(true); }, fullT: () => { const v = !fsNori(); S.full = v; save(); FS.n = 0; if (v) fsIn(true); else fsOut(); settings(); },
    nightT: () => { S.night = !S.night; save(); try { window.AUDIO.night(S.night); } catch (e) { /* */ } settings(); }, pauzT: () => { S.pauze = S.pauze === false; save(); settings(); },
    pauzNo: () => { PZ.at = PZ.t + 45; closeModal(); }, pauzYes: () => { PZ.t = 0; PZ.at = 90; pauzRest(); },
    dlCase: (v) => dlStart(v, true),
    evening, goodnight: () => { closeModal(); titleScreen(); }, recapNotes: () => { closeModal(); tab('notes'); }, readScreen: (id) => { const e = CUR.envelopes.find((x) => x.id === id); closeModal(); if (e) docViewer(e.docs.filter((d) => d.t !== 'cover'), e.id + ' · ' + e.title); },
    cloudUse, cloudFind: () => cloudFind(false), mvT: () => { S.mv = S.mv === false; save(); settings(); }, rdT: () => { S.readMode = S.readMode === false; save(); settings(); }, duoT: () => { S.duo = S.duo === false; save(); settings(); },
    case: (id) => openCase(id),
    lockedCase: () => toast('lock', 'Ši byla atsirakins išsprendus ankstesnę.'),
    cineNext: () => { if (finishTyping()) return; const c = cineState; if (c.i < c.slides.length - 1) cine(c.slides, c.i + 1, c.onEnd, c.label); else { voiceStop(); c.onEnd(); } },
    film: () => film(titleScreen),
    filmSkip: () => filmDone(),
    skipIntro: () => { if (stage.querySelector('.film')) { const f = filmEnd; filmEnd = null; voiceStop(); if (f) f(); if (!cineState || !stage.querySelector('.cine')) return; } if (!cineState) return; voiceStop(); cineState.onEnd(); },
    replayIntro: () => intro(0),
    tab: (v) => tab(v),
    loc: (v) => openLoc(v),
    spot: (id) => doSpot(id),
    look: (v, el) => lookEmpty(window.__lastEv),
    lookAround: () => lookAround(),
    rdSkip: () => { if (window.AUDIO && window.AUDIO.radioNext) window.AUDIO.radioNext(); rdPanel(); },
    rdLoud: () => { S.rdLoud = !S.rdLoud; save(); AUD.scene(); rdPanel(); },
    rdOff: () => { S.radio = false; save(); AUD.last = null; AUD.scene(); rdPanel(); },
    rdOn: () => { delete S.radio; save(); AUD.last = null; rdNow = null; AUD.scene(); rdPanel(); },
    hold: (id) => holdItem(id),
    talk: (pid) => { const h = hold; hold = null; if (h && !CUR.items[h].light && has('m:' + pid)) { openTalk(pid); setTimeout(() => showItem(h), 350); } else openTalk(pid); }, person: personCard, endTalk,
    vol: (v) => { const [k, d] = v.split(':'); S.vol[k] = Math.max(0, Math.min(10, S.vol[k] + +d)); save(); if (window.AUDIO) window.AUDIO.setVol({ [k]: S.vol[k] / 10 }); SND.play(k === 'music' ? 'tick' : 'paper2'); const f = document.activeElement && document.activeElement.dataset.v; settings(); if (f) { const b = stage.querySelector(`[data-v="${f}"]`); if (b && lastInput === 'key') setKF(b); } },
    togglePanel: () => { S.panelHidden = !S.panelHidden; save(); const lf = stage.querySelector('.locfs'); if (lf) { lf.classList.toggle('nopanel', !!S.panelHidden); const b = lf.querySelector('[data-a="togglePanel"]'); if (b) b.textContent = S.panelHidden ? '☰' : 'Slėpti ▸'; } },
    next: () => { if (!dlg || dlg.done) return; if (!finishTyping()) step(); },
    skipTalk: () => { if (!dlg) return; finishTyping(); voiceStop(); if (dlg.leaving) { endTalk(); return; } dlg.i = dlg.q.length; const L = dlg.q[dlg.q.length - 1]; if (L && L[0] !== 'you' && L[0] !== 'narr') { dlg.emo = L[0]; dlg.ten = L[3] != null ? L[3] : null; } dlg.line = L; step(); }, // step() patikrina, ar žmogus po pokalbio neišeina
    ask: (v) => ask(v),
    showPick: () => {
      if (!CS.items.some((id) => !(CUR.items[id] || {}).tool)) { toast('bag', 'Įkalčių dar neturite.'); return; }
      modal(`<div class="mbox" style="width:1500px"><h3>Ką parodyti?</h3><div class="pick scroll">${CS.items.filter((id) => !(CUR.items[id] || {}).tool).map((id) => { const x = CUR.items[id]; const sh = has(`x:${dlg.pid}.${id}`); return `<button class="itm" data-a="showItem" data-v="${id}">${ART.icon(x.i)}<span>${sh ? '✓ ' : ''}${esc(x.n)}</span></button>`; }).join('')}</div><div class="row end"><button class="btn" data-a="closeModal">Atšaukti</button></div></div>`);
    },
    showItem,
    item: (id) => { selItem = id; renderView(); const b = stage.querySelector(`.itm[data-v="${id}"]`); if (b && lastInput === 'key') setKF(b); },
    readItem: (id) => { const it = CUR.items[id]; docViewer(Array.isArray(it.doc) ? it.doc : [it.doc], it.n); },
    env: (id) => { if (!CS.envAvail.includes(id)) { toast('lock', 'Šis vokas dar užantspauduotas. Tirkite toliau.'); return; } envModal(id, false); },
    envOpen: (id) => openEnv(id, has('e:' + id)),
    envScreen: (id) => openEnv(id, true),
    dvPrev: () => { dv.i--; dv.mask = false; SND.play('page'); dvRender(); }, dvNext: () => { dv.i++; dv.mask = false; SND.play('page'); dvRender(); },
    dvZoom: () => { dv.z = !dv.z; dvRender(); },
    dvCam: () => { vhsK = 0; vhsPlay(); },
    vhsAgain: () => { vhsPlay(); },
    vhsNext: () => { const D = dv && dv.docs[dv.i]; if (vhsK < camItems(D).length - 1) { vhsK++; vhsPlay(); } else { const b = stage.querySelector('.docv .vhs'); if (b) b.remove(); kf = null; autoFocus(); } },
    dvAlt: () => { const d = dv && dv.docs[dv.i]; if (!d) return; dv.docs[dv.i] = Object.assign({}, d, { _alt: !d._alt }); dvRender(); },
    dvTorn: () => {
      const d = dv && dv.docs[dv.i]; if (!d || d.t !== 'tornphoto') return;
      const k = 3, m = 26, W = 344 * k + 2 * m, H = 192 * k + 2 * m, n = d.n || 6, cols = Math.round(Math.sqrt(n * 1.8)), rows = Math.ceil(n / cols);
      const P = { type: 'torn', kind: 'Suplėšyta nuotrauka', title: d.title || 'Nuotrauka', intro: 'Popierinio voko nėra – sudėkite skiautes ekrane.', paper: 'photo', img: d.img, w: W, h: H, n, cols, rows, seed: d.seed || 1,
        marks: (d.marks || []).map((q) => ({ x: m + q.x / 100 * 344 * k, y: m + q.y / 100 * 192 * k, text: q.text, size: (q.size || 10) * k, color: q.color, bg: q.bg, font: 'type' })), win: d.after || 'Nuotrauka sudėta. Įsižiūrėkite į ją.' };
      const el = stage.querySelector('.docv'); if (el) el.remove(); dv = null;
      stopPuz(); puz = { pid: null, P, done: null, sel: -1, won: false }; SND.play('paper'); tornOpen();
    },
    dvMask: () => { dv.mask = !dv.mask; SND.play('paper2'); dvRender(); const pg = stage.querySelector('.docv .page'); if (pg) pg.classList.toggle('masked', !!dv.mask); },
    dvScroll: (v) => { const w = document.getElementById('pgw'); if (!w) return; if (v === 'h') w.scrollLeft = w.scrollLeft > 10 ? 0 : 9999; else w.scrollTop += (+v) * 420; },
    dvClose: () => { const el = stage.querySelector('.docv'); if (el) el.remove(); dv = null; kf = null; autoFocus(); flushEnv(); },
    tk: termKey, kp: kpKey,
    termPick, termKind, termBack: () => { termAsk = null; SND.play('click'); renderView(); },
    termHq: () => { termGo = true; if (!CS.locs.includes('hq')) CS.locs.push('hq'); A.loc('hq'); },
    accStart: () => { acc = { i: 0, a: [] }; renderView(); },
    accPick: (k) => accPick(+k),
    votePick: (v) => votePick(v), voteAgree: (v) => { vt.a = [v, v]; vt.who = 2; voteRender(); }, voteAgain: () => { vt.a = null; vt.who = 0; voteRender(); },
    bPick: (k) => bPick(k), bClear: () => confirmBox('Nuimti visus siūlus nuo lentos?', () => { CS.board = []; bMsg = ''; closeModal(); renderView(); }),
    trvSkip: () => {},
    dalis: (v) => eikDalin(v), miestan: () => miestan(), gatve: () => { tab('map', true); }, durys: (v, el) => durys(v, el),
    travelT: () => { S.travel = !S.travel; save(); settings(); },
    accBack: () => { if (acc.i) acc.i--; else acc = null; renderView(); },
    accRetry: () => { CS.tries++; save(); acc = null; closeModal(); tab('byla'); },
    giveUp: () => { CS.tries++; save(); epilogue(); },
    epi: epilogue,
    itemPuz: (id) => openPuzzle(CUR.items[id].puzzle, null),
    pzPiece: (v) => tornPiece(v), pzSlot: (v) => tornSlot(v), pzDesel: () => { if (puz) { puz.sel = -1; tornDraw(); } },
    pzF: (v) => cctvStep(v), pzPlay: () => cctvPlay(), pzMark: () => cctvMark(),
    pzDot: (v) => patDot(v), pzClr: () => { if (puz && !puz.won) { puz.seq = []; patDraw(); } }, pzUnlock: () => patUnlock(),
    pzDone, media: mediaModal, mediaDone, mediaTv, mtv,
    spotCode: (id) => doSpot(id, false, true),
    comboPick, combo, comboOk: () => { closeModal(); renderView(); checkTriggers(); },
  };

  document.addEventListener('keydown', (e) => { if (e.keyCode === 13) fsAuto(); }, true);
  stage.addEventListener('click', (ev) => {
    window.__lastEv = ev; if (ev.isTrusted && !ev.target.closest('[data-a="fsT"],[data-a="fullT"]')) fsAuto();
    const el = ev.target.closest('[data-a]'); if (!el || el.disabled) return;
    const f = A[el.dataset.a]; if (f) { try { f(el.dataset.v, el); } catch (er) { logErr('Veiksmas ' + el.dataset.a + ': ' + er.message); rescue(); } }
  });

  /* ---------- erdvinė navigacija pulteliu ---------- */
  let kf = null, lastInput = 'mouse';
  function topLayer() { return stage.querySelector('.docv') || [...stage.querySelectorAll('.modal')].pop() || stage; }
  function focusables() {
    return [...topLayer().querySelectorAll('button:not([disabled])')].filter((el) => { if (el.classList.contains('look') || el.classList.contains('mrod') || el.classList.contains('fout') || el.classList.contains('still')) return false; const r = el.getBoundingClientRect(); return r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < window.innerHeight; });
  }
  function setKF(el) {
    if (kf && kf !== el) kf.classList.remove('kf');
    kf = el; if (!el) return;
    el.classList.add('kf'); try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); }
    if (el.classList.contains('hot2') || el.classList.contains('fig')) { const r = el.getBoundingClientRect(), st = stage.getBoundingClientRect(), k = st.width / 1920; setLight((r.left + r.width / 2 - st.left) / k, (r.top + r.height / 2 - st.top) / k); }
    el.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  function move(dir) {
    const els = focusables(); if (!els.length) return;
    if (!kf || !els.includes(kf)) { setKF(els.find((x) => x.dataset.first) || els.find((x) => x.classList.contains('namas') || x.classList.contains('mkort')) || els[0]); return; }
    if ((dir === 'L' || dir === 'R') && kf.classList.contains('namas')) { const x0 = kf.getBoundingClientRect().left, N = els.filter((x) => x.classList.contains('namas') && (dir === 'R' ? x.getBoundingClientRect().left > x0 + 20 : x.getBoundingClientRect().left < x0 - 20)).sort((a, b) => Math.abs(a.getBoundingClientRect().left - x0) - Math.abs(b.getBoundingClientRect().left - x0)); if (N[0]) setKF(N[0]); else { const r = stage.querySelector('.mrod.' + (dir === 'R' ? 'r' : 'l')); if (r) r.click(); } return; }
    if (dir === 'R' && kf.classList.contains('prn')) { const q = els.find((x) => x.classList.contains('prq')); if (q) { setKF(q); return; } } // protokolai: iš žmonių sąrašo – į atsakymus ir atgal
    if (dir === 'L' && kf.classList.contains('prq')) { const q = els.find((x) => x.classList.contains('prn') && x.classList.contains('on')); if (q) { setKF(q); return; } }
    const a = kf.getBoundingClientRect(), ax = a.left + a.width / 2, ay = a.top + a.height / 2;
    let best = null, bd = 1e12;
    for (const el of els) {
      if (el === kf) continue;
      const b = el.getBoundingClientRect(), bx = b.left + b.width / 2, by = b.top + b.height / 2;
      const dx = bx - ax, dy = by - ay; let p, s;
      if (dir === 'R') { if (b.left < a.right - 6 && dx <= 4) continue; p = dx; s = Math.abs(dy); }
      if (dir === 'L') { if (b.right > a.left + 6 && dx >= -4) continue; p = -dx; s = Math.abs(dy); }
      if (dir === 'D') { if (b.top < a.bottom - 6 && dy <= 4) continue; p = dy; s = Math.abs(dx); }
      if (dir === 'U') { if (b.bottom > a.top + 6 && dy >= -4) continue; p = -dy; s = Math.abs(dx); }
      if (p <= 0) continue;
      const d = p + s * 2.2; if (d < bd) { bd = d; best = el; }
    }
    if (best) setKF(best); else if (dir === 'U' || dir === 'D') slinkti(dir === 'U' ? -1 : 1);
  }
  // rodyklėmis slenkamas ir ilgas tekstas be mygtukų (taisyklės, užrašai, bylos aprašas): paprastas pultelis neturi ratuko
  function slinkti(z) {
    const L = [...topLayer().querySelectorAll('.scroll')].filter((x) => x.scrollHeight > x.clientHeight + 4 && x.getBoundingClientRect().width > 2);
    const sav = kf && L.filter((x) => x.contains(kf)); (sav && sav.length ? sav : L).forEach((x) => { x.scrollTop += z * Math.min(360, x.clientHeight * 0.6); });
  }
  function back() {
    if (typing && cineState && stage.querySelector('.cine')) { finishTyping(); return; }
    if (stage.querySelector('.docv')) { A.dvClose(); return; }
    if (stage.querySelector('.modal')) { if (stage.querySelector('.modal.envm')) return; if (GAME.config.pin && !S.pin) return; closeModal(); return; }
    if (stage.querySelector('.cine')) return;
    if (stage.querySelector('.film')) { filmDone(); return; }
    if (termAsk && stage.querySelector('.term2')) { A.termBack(); return; }
    if (CUR && sub) {
      if (sub.type === 'talk' && dlg && !dlg.done) { A.skipTalk(); return; }
      if (sub.type === 'talk') { endTalk(); return; }
      if (hold) { holdItem(hold); return; }
      const l = CUR._l[sub.id]; if (l && l.parent) { openLoc(l.parent); return; }
      tab('map', true); return;
    }
    if (CUR && acc) { A.accBack(); return; }
    if (CUR && protoOn && view === 'notes') { A.notesP(); return; }
    if (CUR && view === 'map' && CS.msec !== 'P' && CS.msec !== 'M' && yraMiestas()) { miestan(); return; } // iš gatvės – į visą miestą
    if (CUR && view === 'map' && CS.msec === 'P') { const b = stage.querySelector('.msecs [data-a="dalis"]'); if (b) { eikDalin(b.dataset.v); return; } } // iš pastato – į gatvę
    if (CUR) { archive(); return; }
    if (stage.querySelector('.cases') || stage.querySelector('.howto, .howto5') || stage.querySelector('.diag') || stage.querySelector('[data-a="resetAll"]')) { titleScreen(); }
  }
  // „Atgal“ niekada neišveda iš žaidimo: televizoriaus naršyklė kartais vis tiek eina istorijoje atgal
  let lastBack = 0;
  function rescue() { try { if (stage.querySelector('.modal')) closeModal(); } catch (e) { /* */ } if (!stage.querySelector('button')) { try { if (CUR) archive(); else titleScreen(); } catch (e) { titleScreen(); } } }
  function safeBack() { try { back(); } catch (er) { logErr('Atgal: ' + er.message); rescue(); } }
  try { history.replaceState({ ks: 0 }, ''); history.pushState({ ks: 1 }, ''); } catch (e) { /* */ }
  window.addEventListener('popstate', () => { try { history.pushState({ ks: 1 }, ''); } catch (e) { /* */ } if (Date.now() - lastBack > 500) safeBack(); });
  const KEYN = { 37: '◀ Kairė', 38: '▲ Aukštyn', 39: '▶ Dešinė', 40: '▼ Žemyn', 13: 'OK', 461: 'Atgal', 8: 'Atgal (Backspace)', 27: 'Esc', 403: 'Raudonas', 404: 'Žalias', 405: 'Geltonas', 406: 'Mėlynas', 10009: 'Atgal (Samsung)' };
  document.addEventListener('keydown', (e) => {
    const k = e.keyCode;
    const dk = document.getElementById('dkey'); if (dk) dk.textContent = (KEYN[k] || (k >= 48 && k <= 57 ? 'Skaičius ' + (k - 48) : 'Kodas ' + k)) + '  (keyCode ' + k + ')';
    if (stage.querySelector('.trv') && [13, 27, 8, 461, 10009, 37, 38, 39, 40].includes(k)) { e.preventDefault(); A.trvSkip(); return; }
    const map = { 37: 'L', 38: 'U', 39: 'R', 40: 'D' };
    if (map[k]) { e.preventDefault(); lastInput = 'key'; move(map[k]); return; }
    if (k === 13) { e.preventDefault(); lastInput = 'key'; if (kf && document.body.contains(kf)) kf.click(); else move('D'); return; }
    if (k === 27 || k === 8 || k === 461 || k === 10009) { e.preventDefault(); lastBack = Date.now(); safeBack(); return; }
    const COLOR = { 403: 'map', 404: 'people', 405: 'items', 406: 'envs' };
    if (COLOR[k] && CUR && stage.querySelector('.hub') && !stage.querySelector('.modal') && !stage.querySelector('.docv')) { e.preventDefault(); tab(COLOR[k]); return; }
    if (stage.querySelector('#tin') && !stage.querySelector('.modal') && k >= 48 && k <= 57) { termKey(String(k - 48)); return; }
    if (stage.querySelector('#kpin') && k >= 48 && k <= 57) { kpKey(String(k - 48)); return; }
  });
  stage.addEventListener('pointermove', (ev) => { const lf = document.getElementById('locfs'); if (!lf || !lf.classList.contains('lit')) return; const st = stage.getBoundingClientRect(), k = st.width / 1920; setLight((ev.clientX - st.left) / k, (ev.clientY - st.top) / k); }, { passive: true });
  document.addEventListener('mousemove', () => { if (lastInput !== 'mouse') { lastInput = 'mouse'; if (kf) { kf.classList.remove('kf'); kf = null; } } }, { passive: true });

  // mirksėjimas portretuose (vienas perpiešimas kas kelias sekundes)
  setInterval(() => { const p = document.getElementById('pt'); if (!p) return; p.classList.add('blinking'); setTimeout(() => p.classList.remove('blinking'), 140); }, 3800);

  /* ---------- startas ---------- */
  load(); fit(); try { if (window.AUDIO) window.AUDIO.night(S.night); } catch (e) { /* */ } dlInit();
  if (GAME.config.pin && !S.pin) { stage.innerHTML = '<div class="scr" style="background:#0a0e10"></div>'; pinScreen(); }
  else { titleScreen(); if (fresh) cloudFind(true); }
  window.addEventListener('pagehide', () => { if (CLOUD.t) { try { const b = JSON.stringify({ dev: devId(), prog: progOf(S), label: 'Televizorius', data: S }); if (b.length < 60000) navigator.sendBeacon('api/progresas', new Blob([b], { type: 'application/json' })); } catch (e) { /* */ } } });
  window.__KS = { A, get S() { return S; }, get CS() { return CS; }, get CUR() { return CUR; }, get puz() { return puz; }, openCase, cond, apply, clueStat, tick, now, openPuzzle: (id) => openPuzzle(id, null), wxAmb, wxAt, SAY, recapNow, cloudNow, progOf, PZ, BD, DL, dlStart, dlLeft, pauzCheck, protoOf };
})();
