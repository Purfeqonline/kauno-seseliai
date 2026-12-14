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
  const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const fmt = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>').replace(/\n/g, '<br>');
  const plain = (s) => String(s || '').replace(/\*\*(.+?)\*\*/g, '$1').replace(/\*(.+?)\*/g, '$1');
  const has = (f) => !!CS.flags[f];
  function cond(c) {
    if (!c) return true;
    const arr = Array.isArray(c) ? c : [c];
    return arr.every((t) => t.split('|').some((x) => (x[0] === '!' ? !CS.flags[x.slice(1)] : !!CS.flags[x])));
  }
  function load() {
    try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) { S = null; }
    if (!S || !S.cases) S = { unlocked: ['c0', 'c1'], solved: {}, cases: {}, speed: 1, pin: false };
    if (!S.unlocked.includes('c0')) S.unlocked.unshift('c0');
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* TV be saugyklos */ } }
  function fit() {
    const w = window.innerWidth, h = window.innerHeight, k = Math.min(w / 1920, h / 1080);
    stage.style.transform = `scale(${k})`;
    stage.style.left = ((w - 1920 * k) / 2) + 'px';
    stage.style.top = ((h - 1080 * k) / 2) + 'px';
  }
  window.addEventListener('resize', fit);

  /* ---------- bylos įkėlimas ---------- */
  function caseById(id) { return GAME.cases.find((c) => c.id === id); }
  function openCase(id) {
    CUR = caseById(id);
    CUR._p = {}; (CUR.people || []).forEach((p) => (CUR._p[p.id] = p));
    CUR._l = {}; (CUR.locations || []).forEach((l) => (CUR._l[l.id] = l));
    if (!S.cases[id]) S.cases[id] = { flags: {}, items: [], facts: [], envAvail: [], msgs: [], hints: 0, tries: 0, codes: [], known: [], locs: [], dots: {}, intro: false };
    CS = S.cases[id];
    view = 'byla'; sub = null; dlg = null;
    if (!CS.intro) intro(0); else { hub(); checkTriggers(true); }
  }
  function person(id) { return CUR._p[id] || GAME.cast[id]; }

  /* ---------- efektai / trigeriai ---------- */
  function addFact(t) {
    if (!t) return;
    for (const f of (Array.isArray(t) ? t : [t])) if (!CS.facts.some((x) => x.t === f)) { CS.facts.push({ t: f, n: 1 }); CS.dots.notes = 1; }
  }
  function give(ids) {
    for (const id of (ids || [])) {
      if (CS.items.includes(id)) continue;
      const it = CUR.items[id]; if (!it) { console.warn('nėra daikto', id); continue; }
      CS.items.push(id); CS.flags['i:' + id] = 1; CS.dots.items = 1;
      toast(it.i, '<b>Naujas įkaltis:</b> ' + esc(it.n));
    }
  }
  function apply(fx) {
    if (!fx) return;
    (fx.set || []).forEach((f) => (CS.flags[f] = 1));
    (fx.unset || []).forEach((f) => delete CS.flags[f]);
    give(fx.give);
    (fx.take || []).forEach((id) => { CS.items = CS.items.filter((x) => x !== id); });
    addFact(fx.fact);
  }
  function checkTriggers(silent) {
    let loop = 0, changed = true;
    while (changed && loop++ < 10) {
      changed = false;
      for (const e of (CUR.envelopes || [])) {
        if (!CS.envAvail.includes(e.id) && cond(e.when)) { CS.envAvail.push(e.id); CS.dots.envs = 1; pendingEnv.push(e.id); changed = true; }
      }
      for (const m of (CUR.messages || [])) {
        if (!CS.msgs.includes(m.id) && cond(m.when)) { CS.msgs.push(m.id); CS.dots.byla = 1; const p = person(m.from); if (!silent) toast(null, '<b>Žinutė:</b> ' + esc(p ? p.name : m.from), p); changed = true; if (m.fx) apply(m.fx); }
      }
      for (const p of (CUR.people || [])) {
        if (!CS.known.includes(p.id) && cond(p.when)) { CS.known.push(p.id); CS.dots.people = 1; if (!silent && p.when) toast(null, '<b>Naujas asmuo:</b> ' + esc(p.name), p); changed = true; }
      }
      for (const l of (CUR.locations || [])) {
        if (!CS.locs.includes(l.id) && cond(l.when)) { CS.locs.push(l.id); CS.dots.map = 1; if (!silent && l.when) toast('gps', '<b>Nauja vieta:</b> ' + esc(l.name)); changed = true; }
      }
    }
    save();
    if (!dlg || dlg.done) flushEnv();
    refreshDots();
  }
  function flushEnv() {
    if (!pendingEnv.length || stage.querySelector('.modal.envm')) return;
    const id = pendingEnv.shift();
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
  function autoFocus() { setTimeout(() => { if (lastInput === 'key') { const f = focusables(); if (f.length) setKF(f.find((x) => x.dataset.first) || f[0]); } }, 30); }

  function titleScreen() {
    CUR = null; CS = null;
    const bg = ART.view({ img: (GAME.assets && GAME.assets.title) || null, bg: 'street', snow: 1, fy: 440, props: [['streetlamp', 780, 470], ['person', 640, 480, { m: 1.84, c: '#1a1f24' }]] });
    setScreen(`<div class="scr"><div class="title-bg">${bg}</div><div class="title-shade"></div>
      <div class="title-box"><h1>KAUNO<br><span>ŠEŠĖLIAI</span></h1><div class="sub">DETEKTYVŲ BYLOS · 1 SEZONAS</div>
      <div class="menu"><button class="btn pri" data-a="archive" data-first="1">${ART.icon('folder')} Bylų archyvas</button>
      <button class="btn" data-a="howto">${ART.icon('note')} Kaip žaisti</button>
      <button class="btn" data-a="diag">${ART.icon('tv')} Televizoriaus patikra</button>
      <button class="btn" data-a="settings">${ART.icon('key')} Nustatymai</button></div></div>
      <div class="foot">Pultelis: rodyklės + OK · Atgal – grįžti</div></div>`);
  }
  function howto() {
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="title">◂ Atgal</button><h2>Kaip žaisti</h2></div>
    <div class="pad scroll" style="flex:1"><div class="howto">
    <p><b>Pirmiausia – bandymas.</b> Meniu punktas „Televizoriaus patikra“ parodo, ar veikia pultelio mygtukai, išsaugojimas ir vaizdai. <b>Bandomoji byla</b> (su voku 0-A) leidžia išbandyti visas mechanikas – su tikrosiomis bylomis ji nesusijusi.</p>
    <p><b>Jūs – detektyvų pora</b> Kauno kriminalinėje policijoje. Kiekviena byla prasideda trumpu įvadu, po to tyrimą vedate patys, savo tempu. Galite bet kada išeiti – progresas išsaugomas šiame televizoriuje.</p>
    <p><b>Žemėlapis.</b> Spauskite vietas ir apžiūrėkite numeruotus taškus. Rasti daiktai patenka į <b>Daiktus</b>, svarbūs faktai – į <b>Užrašus</b> (su laiko juosta).</p>
    <p><b>Apklausos.</b> Klauskite asmenų ir rodykite jiems įkalčius. Stebėkite veidą, kūno kalbą ir <b>įtampos skalę</b>. Bet atsiminkite: žmogus gali nervintis dėl visai kitos paslapties, o ramiausias – meluoti geriausiai.</p>
    <p><b>Vokai.</b> Kai žaidimas pasako „Atplėškite VOKĄ 2-B“, atplėškite tą fizinį voką su atspausdintais dokumentais. Juose – nuotraukos, išrašai, laiškai. Jei voko neturite po ranka, dokumentus galima peržiūrėti ir ekrane.</p>
    <p><b>Terminalas.</b> Dokumentuose rasite numerių: telefonų, automobilių, adresų, kodų. Įveskite juos policijos duomenų bazėje. Telefonams užtenka <b>paskutinių 5 skaitmenų</b>, automobiliams – <b>skaičių iš numerio</b>, adresams – <b>namo numerio</b>.</p>
    <p><b>Kaltinimas.</b> Kai būsite tikri, atsakykite į bylos klausimus. Klaidingas kaltinimas nėra pabaiga – galėsite tirti toliau, tik įvertinimas bus mažesnis. Užuominos irgi mažina žvaigždutes.</p>
    <p><b>Bylos susijusios.</b> Pirmoji byla – atskira. Vėlesnės persipina: saugokite visų vokų dokumentus, jų gali prireikti vėliau.</p>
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
      <div class="pad diag" style="display:grid;grid-template-columns:1fr 1fr;gap:30px">
        <div class="panel" style="padding:26px 30px;font-size:27px;line-height:1.6">
          <div class="lbl">Ekranas</div>Naršyklės dydis: <b>${window.innerWidth} × ${window.innerHeight}</b><br>Pikselių tankis: <b>${window.devicePixelRatio || 1}</b> · mastelis: <b>${k.toFixed(2)}</b>
          <div class="lbl" style="margin-top:18px">Išsaugojimas</div>${st}
          <div class="lbl" style="margin-top:18px">Pultelis</div>Paspauskite bet kurį mygtuką: <b id="dkey" class="amber">—</b>
          <div class="lbl" style="margin-top:18px">Lietuviškos raidės</div>
          <div style="font-family:var(--px)">${L}</div><div>${L}</div><div class="mono">${L}</div><div class="hand" style="font-size:34px">${L}</div>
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
          <div class="panel" style="padding:20px;font-size:24px;line-height:1.5" class="dim">Jei viskas rodo „✓“, vaizdai matosi ir mygtukai reaguoja – žaidimas šiame televizoriuje veiks. Tada išbandykite <b>bandomąją bylą</b> su atspausdintu voku 0-A.</div>
        </div></div></div>`);
    const imgs = [...stage.querySelectorAll('.diag img')]; let ok = 0;
    imgs.forEach((im) => { const f = () => { ok++; const d = document.getElementById('dimg'); if (d) d.textContent = ok >= imgs.length ? 'Vaizdai įkelti ✓' : 'Kraunama…'; }; if (im.complete && im.naturalWidth) f(); else { im.onload = f; im.onerror = () => { const d = document.getElementById('dimg'); if (d) d.textContent = 'Vaizdas neįsikėlė ✗'; }; } });
  }

  function settings() {
    const sp = ['Lėtas', 'Įprastas', 'Greitas', 'Iškart'];
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="title">◂ Atgal</button><h2>Nustatymai</h2></div>
    <div class="pad"><div class="lbl">Teksto greitis</div><div class="row" style="margin-bottom:40px">${sp.map((n, i) => `<button class="btn ${S.speed === i ? 'pri' : ''}" data-a="speed" data-v="${i}">${n}</button>`).join('')}</div>
    <div class="lbl">Progresas</div><button class="btn red" data-a="resetAll">Ištrinti visą progresą</button></div></div>`);
  }

  function archive() {
    CUR = null; CS = null; dlg = null;
    const cards = GAME.cases.map((c) => {
      const un = S.unlocked.includes(c.id), sv = S.solved[c.id];
      const st = sv ? '★'.repeat(sv.stars) + '☆'.repeat(3 - sv.stars) : '';
      return `<button class="casecard ${un ? '' : 'locked'} ${c.test ? 'test' : ''}" data-a="${un ? 'case' : 'lockedCase'}" data-v="${c.id}">
        <div class="tab">${c.test ? 'BANDOMOJI' : 'BYLA Nr. ' + c.num}</div><div class="body"><div class="kind">${esc(c.kind)}</div><h3>${esc(c.title)}</h3>
        <div class="diff">${'●'.repeat(c.diff)}${'○'.repeat(4 - c.diff)}</div>
        <div class="teaser">${un ? fmt(c.teaser) : ''}</div><div class="stars">${st}</div></div>
        ${sv ? '<div class="stamp">IŠSPRĘSTA</div>' : (un ? '' : '<div class="stamp" style="border-color:#333;color:#333">UŽRAKINTA</div>')}</button>`;
    }).join('');
    setScreen(`<div class="scr"><div class="top"><button class="btn" data-a="title">◂ Meniu</button><h2>Bylų archyvas<small>KAUNO KRIMINALINĖ POLICIJA · SUNKIŲJŲ NUSIKALTIMŲ SKYRIUS</small></h2></div><div class="cases">${cards}</div></div>`);
  }

  /* ---------- įvadas / epilogas ---------- */
  function cine(slides, i, onEnd, label) {
    const s = slides[i];
    const art = (s.img || s.scene) ? ART.view(Object.assign({}, s.scene || {}, s.img ? { img: s.img } : {})) : (s.who ? `<div class="cinewho">${ART.face(person(s.who), s.emo || 'calm')}</div>` : '');
    setScreen(`<div class="cine"><div class="art">${art}</div><div class="grad"></div>${s.stamp ? `<div class="stamp">${esc(s.stamp)}</div>` : ''}
      <div class="txt" id="ctx"></div><div class="prog">${slides.map((_, k) => `<i class="${k <= i ? 'on' : ''}"></i>`).join('')}</div>
      <div class="nav">${label === 'intro' ? '<button class="btn" data-a="skipIntro">Praleisti įvadą</button>' : ''}<button class="btn pri" data-a="cineNext" data-first="1">${i === slides.length - 1 ? (label === 'intro' ? 'Pradėti tyrimą ▸' : 'Toliau ▸') : 'Toliau ▸'}</button></div></div>`);
    typeInto(document.getElementById('ctx'), s.text);
    cineState = { slides, i, onEnd, label };
  }
  let cineState = null;
  function intro(i) { cine(CUR.intro, i, () => { CS.intro = true; save(); hub(); checkTriggers(true); }, 'intro'); }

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
  const TABS = [['byla', 'Byla', 'folder'], ['map', 'Žemėlapis', 'map', '#d1493b'], ['people', 'Asmenys', 'badge', '#4caf7a'], ['items', 'Daiktai', 'wallet', '#e3c349'], ['envs', 'Vokai', 'envelope', '#5aa0d0'], ['notes', 'Užrašai', 'note'], ['term', 'Terminalas', 'laptop'], ['accuse', 'Kaltinimas', 'lock']];
  function hub() {
    setScreen(`<div class="hub"><div class="top"><button class="btn" data-a="archive" style="padding:0 22px">◂</button><h2>${esc(CUR.title)}<small>BYLA Nr. ${CUR.num} · ${esc(CUR.kind).toUpperCase()}</small></h2>
      <div class="tabs">${TABS.map(([k, n, ic, col]) => `<button class="tabbtn ${view === k ? 'on' : ''}" data-a="tab" data-v="${k}">${ART.icon(ic)}${n}${col ? `<i class="ckey" style="background:${col}"></i>` : ''}<span class="dot hidden" id="dot-${k}"></span></button>`).join('')}</div></div>
      <div class="view" id="view"></div></div>`);
    renderView();
  }
  function refreshDots() {
    if (!CS) return;
    for (const [k] of TABS) { const d = document.getElementById('dot-' + k); if (d) d.classList.toggle('hidden', !(CS.dots[k] && view !== k)); }
  }
  function tab(k) {
    if (typing) finishTyping();
    view = k; sub = null; dlg = null; CS.dots[k] = 0; save();
    stage.querySelectorAll('.tabbtn').forEach((b) => b.classList.toggle('on', b.dataset.v === k));
    renderView(); refreshDots();
  }
  function renderView() {
    const v = document.getElementById('view'); if (!v) return;
    CS.dots[view] = 0;
    const f = { byla: vByla, map: vMap, people: vPeople, items: vItems, envs: vEnvs, notes: vNotes, term: vTerm, accuse: vAccuse }[view];
    if (sub && sub.type === 'loc') v.innerHTML = vLoc(sub.id);
    else if (sub && sub.type === 'talk') { v.innerHTML = vTalk(sub.id); talkRender(); }
    else v.innerHTML = f();
    if (view === 'notes') CS.facts.forEach((x) => (x.n = 0));
    save(); refreshDots(); autoFocus();
  }

  function vByla() {
    const b = CUR.brief;
    const msgs = CS.msgs.slice().reverse().map((id) => {
      const m = CUR.messages.find((x) => x.id === id); const p = person(m.from) || { name: m.from };
      return `<div class="msg"><div class="av">${p.look ? ART.face(p, 'calm') : ''}</div><div><div class="who">${esc(p.name)}<span>${esc(p.role || '')}</span></div><div class="tx">${fmt(m.text)}</div></div></div>`;
    }).join('') || '<div class="dim" style="padding:20px">Žinučių dar nėra.</div>';
    const hints = (CUR.hints || []).slice(0, CS.hints).map((h, i) => `<div class="msg"><div class="who" style="width:110px">Užuomina ${i + 1}</div><div class="tx">${fmt(h)}</div></div>`).join('');
    const left = (CUR.hints || []).length - CS.hints;
    return `<div class="brief pad"><div class="paperbox scroll" style="max-height:900px"><h4>${esc(b.title)}</h4><div class="meta">${esc(b.meta)}</div>${b.paras.map((p) => `<p>${fmt(p)}</p>`).join('')}<div class="task">${fmt(b.task)}</div></div>
      <div style="display:flex;flex-direction:column;gap:18px;min-height:0"><div class="panel scroll" style="flex:1;padding:10px 20px"><div class="lbl" style="padding:14px 4px 0">Pranešimai</div>${msgs}${hints}</div>
      <div class="row"><button class="btn" data-a="hint" ${left ? '' : 'disabled'}>${ART.icon('lighter')} Užuomina (${left})</button><button class="btn" data-a="replayIntro">${ART.icon('camera')} Įvadas</button></div></div></div>`;
  }

  function vMap() {
    const m = CUR.map;
    const base = m.kind === 'plan' ? ART.planMap(m) : ART.cityMap();
    const pins = CUR.locations.filter((l) => CS.locs.includes(l.id)).map((l) => {
      const vis = has('v:' + l.id);
      return `<button class="pin ${vis ? 'visited' : ''}" style="left:${l.pin[0]}px;top:${l.pin[1]}px" data-a="loc" data-v="${l.id}">${vis ? '' : '<span class="ring"></span>'}<span class="hd">${ART.icon(l.icon || 'gps')}</span><span class="nm">${esc(l.name)}</span></button>`;
    }).join('');
    return `<div class="mapwrap">${base}${pins}</div><div class="mapside"><div class="lbl">Vietos</div>${CS.locs.length} atrakinta<br><br>Pilka žymė – jau aplankyta.<br><br>Naujos vietos atsiranda tiriant.</div>`;
  }

  function spotsOf(l) { return (l.spots || []).filter((s) => cond(s.when)); }
  function vLoc(id) {
    const l = CUR._l[id];
    const sp = spotsOf(l);
    const hots = sp.map((s, i) => { const d = has(`s:${l.id}.${s.id}`); return `<button class="hot ${d ? 'done' : ''}" style="left:${s.x * 1.24}px;top:${s.y * 1.24}px" data-a="spot" data-v="${s.id}">${d ? '' : '<span class="rp"></span>'}${i + 1}</button>`; }).join('');
    const list = sp.map((s, i) => { const d = has(`s:${l.id}.${s.id}`); return `<button class="spot ${d ? 'done' : ''}" data-a="spot" data-v="${s.id}"><span class="n">${d ? '✓' : i + 1}</span>${esc(s.label)}</button>`; }).join('');
    return `<div class="loc"><div><div class="sceneBox">${ART.view(Object.assign({}, l.scene, l.img ? { img: l.img } : {}))}${hots}</div><div class="locdesc">${fmt(l.desc)}</div></div>
      <div style="display:flex;flex-direction:column;gap:16px;min-height:0"><div class="row"><button class="btn" data-a="tab" data-v="map">◂ Žemėlapis</button></div>
      <div class="lbl">${esc(l.name)}</div><div class="scroll" style="flex:1;min-height:0;padding:4px"><div class="spots">${list}</div><div id="found"></div></div></div></div>`;
  }
  function openLoc(id) {
    sub = { type: 'loc', id }; view = 'map';
    const first = !has('v:' + id); CS.flags['v:' + id] = 1;
    renderView();
    const l = CUR._l[id];
    if (first && l.arrive) { apply(l.arrive); }
    checkTriggers();
  }
  function doSpot(sid, codeOk) {
    const l = CUR._l[sub.id]; const s = l.spots.find((x) => x.id === sid);
    const key = `s:${l.id}.${s.id}`;
    const box = document.getElementById('found');
    if (s.req && !cond(s.req)) { box.innerHTML = `<div class="found"><div class="lbl">${esc(s.label)}</div>${fmt(s.lock || 'Kol kas čia nieko naujo nepastebite.')}</div>`; return; }
    if (s.code && !has(key) && !codeOk) { keypad(s.codeQ || 'Įveskite kodą', (v) => { if (v === String(s.code)) { closeModal(); doSpot(sid, true); } else { toast('lock', 'Neteisingas kodas.'); } }); return; }
    const first = !has(key);
    CS.flags[key] = 1;
    let gain = '';
    if (first) { apply(s); }
    (s.give || []).forEach((g) => { const it = CUR.items[g]; if (it) gain += `<div class="gain">${ART.icon(it.i)} Paimta: ${esc(it.n)}</div>`; });
    const curF = document.getElementById('found');
    // atnaujinam sąrašą
    const v = document.getElementById('view'); const sc = v.querySelector('.scroll').scrollTop;
    v.innerHTML = vLoc(l.id); v.querySelector('.scroll').scrollTop = sc;
    document.getElementById('found').innerHTML = `<div class="found"><div class="lbl">${esc(s.label)}</div>${fmt(s.text)}${gain}</div>`;
    const btn = v.querySelector(`.spot[data-v="${sid}"]`); if (btn && lastInput === 'key') setKF(btn);
    document.getElementById('found').scrollIntoView({ block: 'nearest' });
    checkTriggers();
  }

  function vPeople() {
    const ps = CUR.people.filter((p) => CS.known.includes(p.id));
    return `<div class="people scroll" style="height:100%">${ps.map((p) => `<button class="pcard" data-a="talk" data-v="${p.id}">${has('m:' + p.id) ? '' : '<span class="badge">NAUJAS</span>'}<div class="ph">${ART.face(p, p.base || 'calm')}</div><div class="nm">${esc(p.name)}</div><div class="rl">${esc(p.role)}</div></button>`).join('')}</div>`;
  }

  /* ---------- apklausa ---------- */
  function openTalk(pid) {
    sub = { type: 'talk', id: pid }; view = 'people';
    const p = CUR._p[pid];
    dlg = { pid, q: [], i: 0, emo: p.base || 'calm', ten: null, done: true, line: null };
    renderView();
    if (!has('m:' + pid)) { CS.flags['m:' + pid] = 1; play(p.intro || [[p.base || 'calm', 'Klausau.']], p.introFx); }
    checkTriggers();
  }
  function vTalk(pid) {
    const p = CUR._p[pid];
    return `<div class="intr"><div class="left"><div class="pt" id="pt"></div><div class="tension" id="ten"></div><div class="nameplate"><b>${esc(p.name)}</b><span>${esc(p.role)}${p.age ? ' · ' + p.age + ' m.' : ''}</span></div></div>
      <div class="right"><div class="say" id="say"><div class="who" id="who"></div><div class="tx" id="stx"></div><div class="cue hidden" id="cue"></div></div><div class="opts scroll" id="opts"></div></div></div>`;
  }
  function setPortrait(emo) {
    const p = CUR._p[dlg.pid]; const el = document.getElementById('pt'); if (!el) return;
    if (el.dataset.e === emo) return;
    el.dataset.e = emo;
    el.className = 'pt a-' + ((ART.EMO[emo] || ART.EMO.calm).anim || 'none');
    el.innerHTML = ART.face(p, emo);
  }
  function setTension(n) {
    const el = document.getElementById('ten'); if (!el) return;
    let h = 'ĮTAMPA '; for (let i = 1; i <= 5; i++) h += `<i class="${i <= n ? 'on' + n : ''}"></i>`;
    el.innerHTML = h;
  }
  function play(lines, fx) {
    dlg.q = lines.slice(); dlg.i = 0; dlg.done = false; dlg.fx = fx;
    if (fx) apply(fx);
    step();
  }
  function step() {
    if (!dlg) return;
    if (dlg.i >= dlg.q.length) { dlg.done = true; talkRender(); checkTriggers(); return; }
    const L = dlg.q[dlg.i++]; dlg.line = L; talkRender();
  }
  function talkRender() {
    if (!dlg) return;
    const p = CUR._p[dlg.pid];
    const L = dlg.line;
    const say = document.getElementById('say'); if (!say) return;
    const who = document.getElementById('who'), stx = document.getElementById('stx'), cue = document.getElementById('cue');
    if (L) {
      const k = L[0];
      say.className = 'say' + (k === 'you' ? ' you' : k === 'narr' ? ' narr' : '');
      who.textContent = k === 'you' ? 'Jūs' : k === 'narr' ? 'Stebite' : p.name;
      if (k !== 'you' && k !== 'narr') { dlg.emo = k; dlg.ten = L[3] != null ? L[3] : (ART.EMO[k] || ART.EMO.calm).ten; }
      if (L[2] && k !== 'you') { cue.classList.remove('hidden'); cue.innerHTML = fmt(L[2]); } else cue.classList.add('hidden');
      if (!dlg.done) typeInto(stx, L[1]); else stx.innerHTML = fmt(L[1]);
    } else { who.textContent = p.name; stx.innerHTML = '<span class="dim">…</span>'; cue.classList.add('hidden'); }
    setPortrait(dlg.emo); setTension(dlg.ten == null ? (ART.EMO[dlg.emo] || ART.EMO.calm).ten : dlg.ten);
    const o = document.getElementById('opts');
    if (!dlg.done) { o.innerHTML = `<div class="row end"><button class="btn" data-a="skipTalk">Praleisti</button><button class="btn pri" data-a="next" data-first="1">Toliau ▸</button></div>`; autoFocus(); return; }
    const tops = (p.topics || []).filter((t) => cond(t.req) && !(t.unless && cond(t.unless)));
    let h = tops.map((t) => { const asked = has(`t:${p.id}.${t.id}`); return `<button class="opt ${asked ? 'asked' : 'new'}" data-a="ask" data-v="${t.id}"><span class="q">${asked ? '✓' : '?'}</span>${esc(t.q)}</button>`; }).join('');
    h += `<button class="opt special" data-a="showPick"><span class="q">${ART.icon('photo')}</span>Parodyti įkaltį…</button>`;
    h += `<button class="opt" data-a="tab" data-v="people"><span class="q">◂</span>Baigti apklausą</button>`;
    o.innerHTML = h; o.scrollTop = 0; autoFocus();
  }
  function ask(tid) {
    const p = CUR._p[dlg.pid]; const t = p.topics.find((x) => x.id === tid);
    CS.flags[`t:${p.id}.${t.id}`] = 1;
    play([['you', t.q]].concat(t.a), t);
  }
  function showItem(iid) {
    closeModal();
    const p = CUR._p[dlg.pid]; const it = CUR.items[iid];
    const r = (p.show || {})[iid];
    CS.flags[`x:${p.id}.${iid}`] = 1;
    const q = ['you', `*Parodote: ${it.n}.*`];
    if (r) play([q].concat(r.a), r);
    else play([q].concat(p.showDefault || [[p.base || 'calm', 'Nežinau, ką jums apie tai pasakyti.']]));
  }

  /* ---------- daiktai ---------- */
  let selItem = null;
  function vItems() {
    if (!CS.items.length) return `<div class="pad dim">Įkalčių dar neturite. Apžiūrėkite vietas ir apklauskite žmones.</div>`;
    if (!selItem || !CS.items.includes(selItem)) selItem = CS.items[CS.items.length - 1];
    const it = CUR.items[selItem];
    return `<div class="inv"><div class="scroll"><div class="grid">${CS.items.map((id) => { const x = CUR.items[id]; return `<button class="itm ${id === selItem ? 'sel' : ''}" data-a="item" data-v="${id}">${ART.icon(x.i)}<span>${esc(x.n)}</span></button>`; }).join('')}</div></div>
      <div class="panel idet scroll"><div class="big">${ART.icon(it.i)}</div><h4>${esc(it.n)}</h4><p>${fmt(it.d)}</p>${it.doc ? `<button class="btn pri" data-a="readItem" data-v="${selItem}">${ART.icon('doc')} Skaityti</button>` : ''}</div></div>`;
  }

  /* ---------- vokai ---------- */
  function vEnvs() {
    return `<div class="envs scroll" style="height:100%">${CUR.envelopes.map((e) => {
      const av = CS.envAvail.includes(e.id), op = has('e:' + e.id);
      return `<button class="env ${av ? (op ? '' : 'avail') : 'locked'}" data-a="env" data-v="${e.id}"><div class="code">${e.id}</div>${av && !op ? '<div class="seal">!</div>' : ''}<div class="tt">${av ? esc(e.title) : 'Užantspauduota'}</div><div class="st">${op ? '✓ Atplėšta' : av ? 'ATPLĖŠKITE DABAR' : 'Dar negalima atplėšti'}</div></button>`;
    }).join('')}</div>`;
  }
  function envModal(id, fresh) {
    const e = CUR.envelopes.find((x) => x.id === id);
    const op = has('e:' + id);
    modal(`<div class="mbox envm" style="width:1180px"><div class="lbl">${fresh ? 'Nauja medžiaga' : 'Vokas'}</div><div class="envbig"><div class="code">${e.id}</div>${op ? '' : '<div class="seal">K</div>'}</div>
      <h3>${esc(e.title)}</h3><p>${fmt(e.msg || '')}</p><p class="amber">${op ? 'Šis vokas jau atplėštas. Dokumentus galite peržiūrėti ir ekrane.' : `Paimkite fizinį voką <b>${e.id}</b> ir atplėškite jį. Peržiūrėkite visus dokumentus kartu.`}</p>
      <div class="row end">${op ? '' : `<button class="btn" data-a="envScreen" data-v="${id}">Neturime popierinio – rodyti ekrane</button>`}<button class="btn pri" data-a="envOpen" data-v="${id}" data-first="1">${op ? 'Peržiūrėti ekrane' : 'Atplėšėme ✓'}</button>${op ? '<button class="btn" data-a="closeModal">Uždaryti</button>' : ''}</div></div>`, 'envm');
  }
  function openEnv(id, view) {
    const e = CUR.envelopes.find((x) => x.id === id);
    if (!has('e:' + id)) { CS.flags['e:' + id] = 1; apply(e); }
    closeModal();
    if (view) docViewer(e.docs.filter((d) => d.t !== 'cover'), e.id + ' · ' + e.title);
    if (!sub) renderView();
    checkTriggers();
  }

  /* ---------- dokumentų peržiūra ---------- */
  let dv = null;
  function docViewer(docs, title) {
    dv = { docs, i: 0, title };
    let el = stage.querySelector('.docv'); if (!el) { el = document.createElement('div'); el.className = 'docv'; stage.appendChild(el); }
    dvRender();
  }
  function dvRender() {
    const el = stage.querySelector('.docv'); if (!el || !dv) return;
    el.classList.toggle('zoom', !!dv.z);
    el.innerHTML = `<div class="pgw" id="pgw"><div class="pg">${DOCS.page(dv.docs[dv.i], CUR)}</div></div><div class="side"><div class="h">${esc(dv.title)}</div><div class="dim">Lapas ${dv.i + 1} iš ${dv.docs.length}</div>
      <button class="btn" data-a="dvPrev" ${dv.i ? '' : 'disabled'}>◂ Ankstesnis</button><button class="btn pri" data-a="dvNext" data-first="1" ${dv.i < dv.docs.length - 1 ? '' : 'disabled'}>Kitas ▸</button>
      <button class="btn" data-a="dvZoom">${dv.z ? 'Sumažinti' : 'Padidinti'}</button>${dv.z ? '<div class="row"><button class="btn" data-a="dvScroll" data-v="-1">▲</button><button class="btn" data-a="dvScroll" data-v="1">▼</button><button class="btn" data-a="dvScroll" data-v="h">◂▸</button></div>' : ''}<button class="btn" data-a="dvClose">Uždaryti</button></div>`;
    kf = null; autoFocus();
  }

  /* ---------- užrašai ---------- */
  function vNotes() {
    const tl = CS.facts.filter((f) => /^\d{1,2}:\d{2}/.test(f.t)).sort((a, b) => {
      const pa = a.t.match(/^(\d{1,2}):(\d{2})/), pb = b.t.match(/^(\d{1,2}):(\d{2})/);
      const ta = (+pa[1] < (CUR.dayStart || 6) ? 24 + +pa[1] : +pa[1]) * 60 + +pa[2], tb = (+pb[1] < (CUR.dayStart || 6) ? 24 + +pb[1] : +pb[1]) * 60 + +pb[2];
      return ta - tb;
    });
    const other = CS.facts.filter((f) => !/^\d{1,2}:\d{2}/.test(f.t));
    const row = (f) => { const m = f.t.match(/^(\d{1,2}:\d{2})\s*[–-]?\s*(.*)$/); return `<div class="note ${f.n ? 'new' : ''}"><span class="tm">${m ? m[1] : '•'}</span><span>${fmt(m ? m[2] : f.t)}</span></div>`; };
    return `<div class="notes"><div class="panel scroll" style="padding:20px 28px"><div class="lbl">Laiko juosta</div>${tl.map(row).join('') || '<div class="dim">Kol kas tuščia.</div>'}</div>
      <div class="panel scroll" style="padding:20px 28px"><div class="lbl">Faktai ir pastebėjimai</div>${other.map(row).join('') || '<div class="dim">Kol kas tuščia.</div>'}</div></div>`;
  }

  /* ---------- terminalas ---------- */
  let termIn = '';
  function vTerm() {
    const hist = CS.codes.slice().reverse().map((c) => { const r = CUR.codes[c]; return r ? `<div class="res"><b>${esc(c)} — ${esc(r.t)}</b><br>${fmt(r.x)}</div>` : `<div class="res miss">${esc(c)} — įrašų nerasta</div>`; }).join('');
    return `<div class="term"><div><div class="screen"><div>POLICIJOS REGISTRAI · UŽKLAUSA</div><div class="inp" id="tin">${esc(termIn) || '<span style="opacity:.35">_</span>'}</div>
      <div style="font-size:22px;opacity:.75">Tel.: paskutiniai 5 skaitm. · Auto: skaičiai iš numerio · Adresas: namo Nr. · Kitiems – visas kodas</div></div>
      <div class="keys">${[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `<button class="key" data-a="tk" data-v="${n}">${n}</button>`).join('')}<button class="key" data-a="tk" data-v="del">⌫</button><button class="key" data-a="tk" data-v="0">0</button><button class="key ok" data-a="tk" data-v="ok">OK</button></div></div>
      <div class="screen scroll" style="max-height:880px">${hist || '<div style="opacity:.6">Užklausų istorija tuščia.</div>'}</div></div>`;
  }
  function termKey(k) {
    if (k === 'del') termIn = termIn.slice(0, -1);
    else if (k === 'ok') {
      if (!termIn) return;
      const c = termIn; termIn = '';
      const r = CUR.codes[c];
      if (r && r.req && !cond(r.req)) { toast('laptop', esc(r.lock || 'Užklausai trūksta teisinio pagrindo. Surinkite daugiau duomenų.')); renderView(); return; }
      CS.codes = CS.codes.filter((x) => x !== c); CS.codes.push(c);
      if (r) { const first = !has('c:' + c); CS.flags['c:' + c] = 1; if (first) apply(r); }
      renderView(); checkTriggers(); return;
    } else if (termIn.length < 12) termIn += k;
    const el = document.getElementById('tin'); if (el) el.innerHTML = esc(termIn) || '<span style="opacity:.35">_</span>';
  }

  /* ---------- kaltinimas ---------- */
  let acc = null;
  function vAccuse() {
    if (!acc) return `<div class="acc"><div class="q">Ar pasiruošę kaltinti?</div><p style="font-size:30px;max-width:1300px;line-height:1.5">Atsakysite į ${CUR.accuse.length} bylos klausimus. Klaidingi atsakymai nepabaigia žaidimo – galėsite tirti toliau, bet įvertinimas mažės. Pasitarkite: ar tikrai turite įrodymų, o ne tik nuojautą?</p>
      <div class="row"><button class="btn pri" data-a="accStart" data-first="1">Pradėti kaltinimą</button><button class="btn" data-a="tab" data-v="notes">Peržiūrėti užrašus</button></div>${CS.tries ? `<p class="dim" style="font-size:26px">Nesėkmingų bandymų: ${CS.tries}</p>` : ''}</div>`;
    const Q = CUR.accuse[acc.i];
    const ops = Q.o.map((o, k) => {
      const p = Q.type === 'person' ? person(o) : null;
      return `<button class="op ${acc.a[acc.i] === k ? 'sel' : ''}" data-a="accPick" data-v="${k}">${p ? `<span class="mini">${ART.face(p, 'calm')}</span>${esc(p.name)}` : esc(o)}</button>`;
    }).join('');
    return `<div class="acc"><div class="stepper">${CUR.accuse.map((_, k) => `<i class="${k <= acc.i ? 'on' : ''}"></i>`).join('')}</div><div class="lbl">Klausimas ${acc.i + 1} iš ${CUR.accuse.length}</div><div class="q">${esc(Q.q)}</div>
      <div class="ops scroll" style="flex:1">${ops}</div><div class="row"><button class="btn" data-a="accBack">◂ ${acc.i ? 'Ankstesnis' : 'Atšaukti'}</button></div></div>`;
  }
  function accPick(k) {
    acc.a[acc.i] = k;
    if (acc.i < CUR.accuse.length - 1) { acc.i++; renderView(); return; }
    const ok = CUR.accuse.map((q, i) => acc.a[i] === q.c);
    const all = ok.every(Boolean);
    const okN = ok.filter(Boolean).length;
    let res = `<div class="mbox" style="width:1300px"><h3>${all ? 'Byla išspręsta!' : 'Prokuroras abejoja…'}</h3><div class="reslist">${CUR.accuse.map((q, i) => `<div class="r"><b class="${ok[i] ? 'ok' : 'bad'}">${ok[i] ? '✓' : '✗'}</b>${esc(q.q)}</div>`).join('')}</div>`;
    if (all) {
      let st = 3; if (CS.hints >= 2) st--; if (CS.tries >= 1) st--; st = Math.max(1, st);
      acc.stars = st;
      res += `<div class="bigstars">${'★'.repeat(st)}${'☆'.repeat(3 - st)}</div><div class="row end"><button class="btn pri" data-a="epi" data-first="1">Atskleisti visą tiesą ▸</button></div></div>`;
    } else {
      res += `<p>Teisingai: ${okN} iš ${ok.length}. Kai kurie atsakymai neatlaikytų teisme. Galite tirti toliau arba sužinoti tiesą (byla bus įvertinta 0–1 žvaigždute).</p><div class="row end"><button class="btn" data-a="giveUp">Atskleisti tiesą</button><button class="btn pri" data-a="accRetry" data-first="1">Tirti toliau</button></div></div>`;
      acc.stars = okN >= Math.ceil(ok.length / 2) ? 1 : 0;
    }
    modal(res);
  }
  function epilogue() {
    closeModal();
    const st = acc ? acc.stars : 0; acc = null;
    const prev = S.solved[CUR.id];
    S.solved[CUR.id] = { stars: Math.max(st, prev ? prev.stars : 0) };
    if (CUR.next && !S.unlocked.includes(CUR.next)) S.unlocked.push(CUR.next);
    save();
    cine(CUR.epilogue, 0, () => threads(), 'epi');
  }
  function threads() {
    const t = CUR.threads || [];
    const nx = CUR.next ? caseById(CUR.next) : null;
    setScreen(`<div class="scr"><div class="top"><h2>${esc(CUR.title)}<small>BYLA UŽDARYTA</small></h2></div><div class="pad" style="display:flex;gap:50px">
      <div style="flex:1"><div class="h3">${t.length ? 'Neatsakyti klausimai' : 'Byla baigta'}</div>${t.map((x) => `<div class="msg"><div class="tx">${ART.icon('note')}</div><div class="tx">${fmt(x)}</div></div>`).join('')}
      ${t.length ? '<p class="dim" style="font-size:26px;margin-top:20px">Užsirašykite šiuos klausimus. Atsakymai – ateinančiose bylose.</p>' : ''}</div>
      <div style="width:560px;display:flex;flex-direction:column;gap:20px">${CUR.test ? '<div class="panel" style="padding:30px"><div class="h3">Bandymas baigtas</div><p style="font-size:26px">Jei viskas veikė – pradėkite bylą Nr. 1. Bandomąją bylą galite žaisti iš naujo bet kada.</p></div>' : nx ? `<div class="panel" style="padding:30px"><div class="lbl">Atrakinta</div><div class="h3">Byla Nr. ${nx.num}: ${esc(nx.title)}</div><p style="font-size:26px">${fmt(nx.teaser)}</p></div>` : '<div class="panel" style="padding:30px"><div class="h3">Sezono pabaiga</div><p style="font-size:26px">Ačiū, detektyvai.</p></div>'}
      <button class="btn pri" data-a="archive" data-first="1">Į bylų archyvą ▸</button></div></div></div>`);
  }

  /* ---------- modalai ---------- */
  function modal(html, cls) {
    closeModal();
    const m = document.createElement('div'); m.className = 'modal' + (cls ? ' ' + cls : ''); m.innerHTML = html; stage.appendChild(m);
    kf = null; autoFocus();
  }
  function closeModal() {
    const ms = stage.querySelectorAll('.modal'); ms.forEach((m) => m.remove()); kf = null;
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
    if (k === 'del') kpVal = kpVal.slice(0, -1); else if (k === 'ok') { const v = kpVal; kpVal = ''; kpCb && kpCb(v); } else if (kpVal.length < 12) kpVal += k;
    const el = document.getElementById('kpin'); if (el) el.innerHTML = esc(kpVal) || '<span style="opacity:.35">_</span>';
  }
  function pinScreen() {
    keypad('Įveskite PIN kodą', (v) => { if (v === String(GAME.config.pin)) { S.pin = true; save(); closeModal(); titleScreen(); } else toast('lock', 'Neteisingas PIN.'); });
    const c = stage.querySelector('[data-a="closeModal"]'); if (c) c.remove();
  }

  /* ---------- veiksmai ---------- */
  const A = {
    title: titleScreen, archive, howto, settings, diag,
    dtest: (v) => { const d = document.getElementById('dres'); if (d) d.textContent = 'Paspaustas mygtukas ' + v + ' ✓'; },
    speed: (v) => { S.speed = +v; save(); settings(); },
    resetAll: () => confirmBox('Ištrinti visą progresą? To atšaukti negalima.', () => { const p = S.pin; S = { unlocked: ['c0', 'c1'], solved: {}, cases: {}, speed: 1, pin: p }; save(); closeModal(); titleScreen(); }),
    yes: () => { const f = confirmYes; confirmYes = null; f && f(); },
    closeModal,
    case: (id) => openCase(id),
    lockedCase: () => toast('lock', 'Ši byla atsirakins išsprendus ankstesnę.'),
    cineNext: () => { if (finishTyping()) return; const c = cineState; if (c.i < c.slides.length - 1) cine(c.slides, c.i + 1, c.onEnd, c.label); else c.onEnd(); },
    skipIntro: () => { cineState.onEnd(); },
    replayIntro: () => intro(0),
    tab,
    loc: openLoc,
    spot: (id) => doSpot(id),
    talk: openTalk,
    next: () => { if (!finishTyping()) step(); },
    skipTalk: () => { finishTyping(); dlg.i = dlg.q.length; const L = dlg.q[dlg.q.length - 1]; if (L && L[0] !== 'you' && L[0] !== 'narr') { dlg.emo = L[0]; dlg.ten = L[3] != null ? L[3] : null; } dlg.line = L; dlg.done = true; talkRender(); checkTriggers(); },
    ask,
    showPick: () => {
      if (!CS.items.length) { toast('bag', 'Įkalčių dar neturite.'); return; }
      modal(`<div class="mbox" style="width:1500px"><h3>Ką parodyti?</h3><div class="pick scroll">${CS.items.map((id) => { const x = CUR.items[id]; const sh = has(`x:${dlg.pid}.${id}`); return `<button class="itm" data-a="showItem" data-v="${id}">${ART.icon(x.i)}<span>${sh ? '✓ ' : ''}${esc(x.n)}</span></button>`; }).join('')}</div><div class="row end"><button class="btn" data-a="closeModal">Atšaukti</button></div></div>`);
    },
    showItem,
    item: (id) => { selItem = id; renderView(); const b = stage.querySelector(`.itm[data-v="${id}"]`); if (b && lastInput === 'key') setKF(b); },
    readItem: (id) => { const it = CUR.items[id]; docViewer(Array.isArray(it.doc) ? it.doc : [it.doc], it.n); },
    env: (id) => { if (!CS.envAvail.includes(id)) { toast('lock', 'Šis vokas dar užantspauduotas. Tirkite toliau.'); return; } envModal(id, false); },
    envOpen: (id) => openEnv(id, has('e:' + id)),
    envScreen: (id) => openEnv(id, true),
    dvPrev: () => { dv.i--; dvRender(); }, dvNext: () => { dv.i++; dvRender(); },
    dvZoom: () => { dv.z = !dv.z; dvRender(); },
    dvScroll: (v) => { const w = document.getElementById('pgw'); if (!w) return; if (v === 'h') w.scrollLeft = w.scrollLeft > 10 ? 0 : 9999; else w.scrollTop += (+v) * 420; },
    dvClose: () => { const el = stage.querySelector('.docv'); if (el) el.remove(); dv = null; kf = null; autoFocus(); flushEnv(); },
    tk: termKey, kp: kpKey,
    hint: () => confirmBox('Užuomina sumažins bylos įvertinimą (nuo antros užuominos). Rodyti?', () => { CS.hints++; save(); closeModal(); renderView(); }),
    accStart: () => { acc = { i: 0, a: [] }; renderView(); },
    accPick: (k) => accPick(+k),
    accBack: () => { if (acc.i) acc.i--; else acc = null; renderView(); },
    accRetry: () => { CS.tries++; save(); acc = null; closeModal(); tab('byla'); },
    giveUp: () => { CS.tries++; save(); epilogue(); },
    epi: epilogue,
  };

  stage.addEventListener('click', (ev) => {
    const el = ev.target.closest('[data-a]'); if (!el || el.disabled) return;
    const f = A[el.dataset.a]; if (f) f(el.dataset.v, el);
  });

  /* ---------- erdvinė navigacija pulteliu ---------- */
  let kf = null, lastInput = 'mouse';
  function topLayer() { return stage.querySelector('.docv') || [...stage.querySelectorAll('.modal')].pop() || stage; }
  function focusables() {
    return [...topLayer().querySelectorAll('button:not([disabled])')].filter((el) => { const r = el.getBoundingClientRect(); return r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < window.innerHeight; });
  }
  function setKF(el) {
    if (kf && kf !== el) kf.classList.remove('kf');
    kf = el; if (!el) return;
    el.classList.add('kf'); try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); }
    el.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  function move(dir) {
    const els = focusables(); if (!els.length) return;
    if (!kf || !els.includes(kf)) { setKF(els.find((x) => x.dataset.first) || els[0]); return; }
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
    if (best) setKF(best);
  }
  function back() {
    if (typing && cineState && stage.querySelector('.cine')) { finishTyping(); return; }
    if (stage.querySelector('.docv')) { A.dvClose(); return; }
    if (stage.querySelector('.modal')) { if (stage.querySelector('.modal.envm')) return; if (GAME.config.pin && !S.pin) return; closeModal(); return; }
    if (stage.querySelector('.cine')) return;
    if (CUR && sub) { if (sub.type === 'talk' && dlg && !dlg.done) { A.skipTalk(); return; } tab(sub.type === 'loc' ? 'map' : 'people'); return; }
    if (CUR && acc) { A.accBack(); return; }
    if (CUR) { archive(); return; }
    if (stage.querySelector('.cases') || stage.querySelector('.howto') || stage.querySelector('.diag') || stage.querySelector('[data-a="resetAll"]')) { titleScreen(); }
  }
  const KEYN = { 37: '◀ Kairė', 38: '▲ Aukštyn', 39: '▶ Dešinė', 40: '▼ Žemyn', 13: 'OK', 461: 'Atgal', 8: 'Atgal (Backspace)', 27: 'Esc', 403: 'Raudonas', 404: 'Žalias', 405: 'Geltonas', 406: 'Mėlynas', 10009: 'Atgal (Samsung)' };
  document.addEventListener('keydown', (e) => {
    const k = e.keyCode;
    const dk = document.getElementById('dkey'); if (dk) dk.textContent = (KEYN[k] || (k >= 48 && k <= 57 ? 'Skaičius ' + (k - 48) : 'Kodas ' + k)) + '  (keyCode ' + k + ')';
    const map = { 37: 'L', 38: 'U', 39: 'R', 40: 'D' };
    if (map[k]) { e.preventDefault(); lastInput = 'key'; move(map[k]); return; }
    if (k === 13) { e.preventDefault(); lastInput = 'key'; if (kf && document.body.contains(kf)) kf.click(); else move('D'); return; }
    if (k === 27 || k === 8 || k === 461 || k === 10009) { e.preventDefault(); back(); return; }
    const COLOR = { 403: 'map', 404: 'people', 405: 'items', 406: 'envs' };
    if (COLOR[k] && CUR && stage.querySelector('.hub') && !stage.querySelector('.modal') && !stage.querySelector('.docv')) { e.preventDefault(); tab(COLOR[k]); return; }
    if (stage.querySelector('#tin') && !stage.querySelector('.modal') && k >= 48 && k <= 57) { termKey(String(k - 48)); return; }
    if (stage.querySelector('#kpin') && k >= 48 && k <= 57) { kpKey(String(k - 48)); return; }
  });
  document.addEventListener('mousemove', () => { if (lastInput !== 'mouse') { lastInput = 'mouse'; if (kf) { kf.classList.remove('kf'); kf = null; } } }, { passive: true });

  // mirksėjimas portretuose (vienas perpiešimas kas kelias sekundes)
  setInterval(() => { const p = document.getElementById('pt'); if (!p) return; p.classList.add('blinking'); setTimeout(() => p.classList.remove('blinking'), 140); }, 3800);

  /* ---------- startas ---------- */
  load(); fit();
  if (GAME.config.pin && !S.pin) { stage.innerHTML = '<div class="scr" style="background:#0a0e10"></div>'; pinScreen(); }
  else titleScreen();
  window.__KS = { A, get S() { return S; }, get CS() { return CS; }, get CUR() { return CUR; }, openCase, cond };
})();
