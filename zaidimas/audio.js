/* Kauno šešėliai – garsas: muzika (HTML audio su perėjimais), efektai ir aplinkos garsai (Web Audio),
   kambario akustika (sugeneruotas aidas pagal patalpos tipą).
   Naršyklės garsą leidžia tik po pirmo paspaudimo – iki tol norimi takeliai įsimenami. */
(function () {
  const base = () => (window.ART && window.ART.base) || '';
  const MUS = { ten1: 'm_ten1', ten2: 'm_ten2', ten3: 'm_ten3', title: 'm_title', hub: 'm_hub', investigate: 'm_investigate', interrogate: 'm_interrogate', accuse: 'm_accuse', ending: 'm_ending' };
  // Patalpų akustika: [aido trukmė s, aido kiekis, tamsumas 0..1]
  const ROOMS = { none: [0.3, 0, 0], room: [0.5, 0.14, 0.4], office: [0.6, 0.16, 0.35], small: [0.35, 0.1, 0.5], hall: [2.4, 0.32, 0.3], corridor: [1.3, 0.25, 0.4], stair: [1.8, 0.3, 0.35], basement: [1.6, 0.3, 0.7], out: [0.4, 0.06, 0.2], car: [0.2, 0.08, 0.7], church: [3.2, 0.38, 0.3] };
  // Efektų garsumas (santykinis)
  const SFXV = { click: 0.35, tick: 0.5, beep: 0.6, page: 0.8, paper2: 0.8, steps: 0.7, door: 0.7, item: 0.9, phone: 0.8, reveal: 0.8, sting: 0.8, heart: 0.8 };
  const DRY = { click: 1, tick: 1, beep: 1, phone: 1, solve: 1, reveal: 1, sting: 1, stamp: 0.9 }; // be patalpos aido (sąsajos garsai)
  const st = { ctx: null, on: false, vol: { music: 0.6, sfx: 0.85, amb: 0.55 }, want: { music: null, amb: [], room: 'none' }, buf: {}, loading: {}, amb: {}, mus: null, roomK: 'none' };
  let master, sfxG, ambG, wet, conv, lp, out, comp, vDry, vNk, lim, mDry, mNk, nT = null;
  // naktinis garsas: tylūs balsai pakeliami, trenksmai, muzika ir aplinka prislopinami. Balsai ir visa kita eina atskirais keliais:
  // DynamicsCompressor pats prideda garsumo (tyliems garsams ~18 dB), todėl per bendrą kelią vėjas naktį pagarsėdavo, užuot pritilęs
  let nakt = false; const NK = { music: 0.5, sfx: 0.6, amb: 0.65 }; const nk = (k) => (nakt ? NK[k] : 1);
  const AMBK = 0.75;

  function load(name) {
    if (st.buf[name]) return Promise.resolve(st.buf[name]);
    if (st.loading[name]) return st.loading[name];
    st.loading[name] = fetch(`${base()}snd/${name}.mp3`).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(r.status)))
      .then((a) => new Promise((ok, no) => st.ctx.decodeAudioData(a, ok, no)))
      .then((b) => { if (/^r(d|dm|x)_/.test(name)) delete st.loading[name]; else st.buf[name] = b; return b; }) // eterio nuotrupos nekaupiamos: ilgą vakarą televizoriui pritrūktų atminties
      .catch(() => { delete st.loading[name]; return null; }); // nutrūkus ryšiui, kitą kartą bandoma iš naujo
    return st.loading[name];
  }
  const imp = {}; // patalpos aidas suskaičiuojamas vieną kartą, o ne kaskart įėjus
  function impulse(sec, dark) {
    const ik = sec + '|' + dark; if (imp[ik]) return imp[ik];
    const sr = st.ctx.sampleRate, n = Math.max(1, Math.floor(sr * sec)), b = st.ctx.createBuffer(2, n, sr);
    for (let c = 0; c < 2; c++) {
      const d = b.getChannelData(c); let prev = 0;
      for (let i = 0; i < n; i++) { const t = i / n; const x = (Math.random() * 2 - 1) * Math.pow(1 - t, 2.4); prev = prev * dark + x * (1 - dark); d[i] = prev; }
    }
    return (imp[ik] = b);
  }
  function init() {
    if (st.ctx) return true;
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return false;
    try { st.ctx = new C(); } catch (e) { return false; }
    const x = st.ctx;
    const G = (v) => { const g = x.createGain(); g.gain.value = v; g.connect(x.destination); return g; }, K = (a, b, c, d, e) => { const k = x.createDynamicsCompressor(); k.threshold.value = a; k.knee.value = b; k.ratio.value = c; k.attack.value = d; k.release.value = e; return k; };
    out = x.createGain(); vDry = G(1); vNk = G(0); out.connect(vDry); comp = K(-36, 18, 7, 0.004, 0.22); comp.connect(vNk);
    master = x.createGain(); mDry = G(1); mNk = G(0); master.connect(mDry); lim = K(-22, 10, 6, 0.003, 0.25); lim.connect(mNk); outTo(true);
    sfxG = x.createGain(); ambG = x.createGain(); wet = x.createGain(); conv = x.createConvolver(); lp = x.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = 9000;
    sfxG.connect(lp); lp.connect(master); sfxG.connect(conv); conv.connect(wet); wet.connect(master);
    ambG.connect(master);
    sfxG.gain.value = st.vol.sfx * nk('sfx'); ambG.gain.value = st.vol.amb * AMBK * nk('amb'); wet.gain.value = 0;
    setRoom(st.want.room, true);
    ['click', 'tick', 'paper', 'page', 'item', 'beep', 'wrong', 'steps', 'door', 'phone', 'reveal'].forEach(load);
    return true;
  }
  const LIMK = 0.363; // lim pridėtą garsumą atima atgal: tylūs garsai lieka tokie, kokie buvo
  function outTo(now) { // perjungiama švelniai, be spragtelėjimo
    if (!out) return; const t = st.ctx.currentTime, to = (g, v) => { g.gain.cancelScheduledValues(t); if (now) g.gain.value = v; else g.gain.setTargetAtTime(v, t, 0.05); }; clearTimeout(nT);
    if (nakt) { try { out.connect(comp); master.connect(lim); } catch (e) { /* */ } } else nT = setTimeout(() => { try { out.disconnect(comp); master.disconnect(lim); } catch (e) { /* nebuvo prijungta */ } }, 400);
    to(vDry, nakt ? 0 : 1); to(vNk, nakt ? 1 : 0); to(mDry, nakt ? 0 : 1); to(mNk, nakt ? LIMK : 0);
  }
  function night(on) { nakt = !!on; outTo(); setVol({}); }
  function unlock() {
    if (st.on) { if (st.ctx && st.ctx.state === 'suspended') st.ctx.resume().catch(() => {}); return; }
    if (!init()) return;
    const go = () => { st.on = true; applyWant(); };
    if (st.ctx.state === 'suspended') st.ctx.resume().then(go, go); else go();
  }
  ['pointerdown', 'keydown', 'click'].forEach((ev) => window.addEventListener(ev, unlock, true));
  document.addEventListener('visibilitychange', () => { if (!document.hidden && st.ctx && st.ctx.state === 'suspended') st.ctx.resume().catch(() => {}); });

  /* --- balsai: per tą patį (jau atrakintą) WebAudio kontekstą, kad televizorius neblokuotų --- */
  const vCache = new Map(); let vSrc = null, vSeq = 0;
  function vLoad(url) {
    if (vCache.has(url)) return vCache.get(url);
    const p = fetch(url).then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + url); return r.arrayBuffer(); })
      .then((ab) => new Promise((ok, bad) => { const pr = st.ctx.decodeAudioData(ab, ok, bad); if (pr && pr.catch) pr.catch(bad); }));
    p.catch(() => vCache.delete(url));
    vCache.set(url, p); if (vCache.size > 16) vCache.delete(vCache.keys().next().value);
    return p;
  }
  function voiceStop() { vSeq++; if (vSrc) { try { vSrc.stop(); } catch (e) { /* */ } vSrc = null; } rdGain(); }
  function voice(url, vol) {
    voiceStop(); const my = vSeq;
    if (!init()) return Promise.reject(new Error('nėra WebAudio'));
    if (st.ctx.state === 'suspended') st.ctx.resume().catch(() => {});
    return vLoad(url).then((b) => {
      if (my !== vSeq) return 'praleista'; eterisStop();
      const s = st.ctx.createBufferSource(); s.buffer = b; const g = st.ctx.createGain(); g.gain.value = vol;
      s.connect(g); g.connect(out); s.start(); vSrc = s; rdGain(); s.onended = () => { if (vSrc === s) { vSrc = null; rdGain(); } };
      return st.ctx.state;
    });
  }

  /* --- kabineto radijas: eilę sudaro žaidimas (next() grąžina { n: failas, at: nuo kurios sekundės }), garsas – kaip iš seno „VEF“;
     kai kas nors kalba, radijas pats pritilsta --- */
  const rd = { next: null, vol: 0.5, src: null, g: null, inp: null, tok: 0, t: null };
  function rdGain() { if (!rd.g) return; const v = rd.next ? rd.vol * (vSrc ? 0.22 : 1) * Math.min(1.2, st.vol.amb / 0.55) * nk('amb') : 0; rd.g.gain.setTargetAtTime(v, st.ctx.currentTime, vSrc ? 0.12 : 0.45); }
  function rdChain() {
    if (rd.g) return; const x = st.ctx; rd.inp = x.createGain();
    const hp = x.createBiquadFilter(), pk = x.createBiquadFilter(), lo = x.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 230; pk.type = 'peaking'; pk.frequency.value = 1400; pk.Q.value = 0.8; pk.gain.value = 4; lo.type = 'lowpass'; lo.frequency.value = 4200;
    rd.g = x.createGain(); rd.g.gain.value = 0; rd.inp.connect(hp); hp.connect(pk); pk.connect(lo); lo.connect(rd.g); rd.g.connect(master); rd.g.connect(conv);
  }
  function rdNoise(sec) { // stoties ieškojimo traškesys
    const x = st.ctx, n = Math.floor(x.sampleRate * sec), b = x.createBuffer(1, n, x.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (0.55 + 0.45 * Math.sin(i / 900)) * Math.min(1, (n - i) / (n * 0.3));
    const s = x.createBufferSource(), f = x.createBiquadFilter(), g = x.createGain(); s.buffer = b; f.type = 'bandpass'; f.Q.value = 1.4; f.frequency.setValueAtTime(500, x.currentTime); f.frequency.linearRampToValueAtTime(3200, x.currentTime + sec); g.gain.value = 0.35; s.connect(f); f.connect(g); g.connect(rd.inp); s.start();
  }
  function rdStep(noise) {
    const tok = ++rd.tok; clearTimeout(rd.t); if (rd.src) { try { rd.src.onended = null; rd.src.stop(); } catch (e) { /* */ } rd.src = null; }
    if (!rd.next || !st.on) return;
    if (noise) rdNoise(0.55);
    const it = rd.next(); if (!it) return;
    fetch(`${base()}snd/${it.n}.mp3`).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(r.status))).then((ab) => new Promise((ok, no) => st.ctx.decodeAudioData(ab, ok, no))).then((b) => {
      if (tok !== rd.tok || !rd.next) return;
      const s = st.ctx.createBufferSource(); s.buffer = b; s.connect(rd.inp); const at = Math.min(it.at || 0, Math.max(0, b.duration - 8));
      s.start(st.ctx.currentTime + (noise ? 0.45 : 0), at); rd.src = s; s.onended = () => { if (tok === rd.tok) rd.t = setTimeout(() => rdStep(false), 500 + Math.random() * 900); };
    }).catch(() => { if (tok === rd.tok) rd.t = setTimeout(() => rdStep(false), 4000); });
  }
  function radio(next, vol) {
    if (vol != null) rd.vol = vol; const was = !!rd.next; rd.next = next || null;
    if (!st.on) return; rdChain(); rdGain();
    if (next && !was) rdStep(false);
    if (!next && was) { const tok = ++rd.tok; clearTimeout(rd.t); const s = rd.src; rd.src = null; if (s) { s.onended = null; setTimeout(() => { try { s.stop(); } catch (e) { /* */ } }, 1500); } void tok; }
  }
  /* --- muzika --- */
  function fade(el, to, ms, done) {
    clearInterval(el._f); const from = el.volume, t0 = Date.now(); // vienam takeliui – vienas garsumo keitimas vienu metu, kitaip du „traukia“ garsą į skirtingas puses
    const id = el._f = setInterval(() => { const k = Math.min(1, (Date.now() - t0) / ms); el.volume = Math.max(0, Math.min(1, from + (to - from) * k)); if (k >= 1) { clearInterval(id); if (done) done(); } }, 50);
  }
  function music(name, rel) {
    st.want.music = name || null; st.musRel = rel == null ? 1 : rel;
    if (!st.on) return;
    const file = name && MUS[name];
    if (st.mus && st.mus.name === name) { fade(st.mus.el, st.vol.music * st.musRel * nk('music'), 1500); return; }
    const old = st.mus; st.mus = null;
    if (old) fade(old.el, 0, 1500, () => { old.el.pause(); old.el.src = ''; });
    if (!file) return;
    const el = new Audio(`${base()}snd/${file}.mp3`); el.loop = true; el.volume = 0; el.preload = 'auto';
    const p = el.play(); if (p && p.catch) p.catch(() => {});
    st.mus = { name, el };
    fade(el, st.vol.music * st.musRel * nk('music'), 2200);
  }
  /* --- aplinka --- */
  // swell: įėjus į naują vietą aplinkos garsas trumpam garsesnis, po kelių sekundžių nurimsta iki malonaus lygio
  function amb(list, o) {
    st.want.amb = (list || []).slice();
    if (!st.on) return;
    if (o && o.swell) { const t = st.ctx.currentTime; ambG.gain.cancelScheduledValues(t); ambG.gain.setValueAtTime(st.vol.amb * (nakt ? AMBK : 1.35) * nk('amb'), t); ambG.gain.linearRampToValueAtTime(st.vol.amb * AMBK * nk('amb'), t + 7); }
    const want = new Set(st.want.amb);
    for (const n of Object.keys(st.amb)) if (!want.has(n)) { const s = st.amb[n]; delete st.amb[n]; s.g.gain.setTargetAtTime(0, st.ctx.currentTime, 0.5); setTimeout(() => { try { s.src.stop(); } catch (e) { /* jau sustabdytas */ } }, 2500); }
    for (const n of want) if (!st.amb[n]) {
      const slot = { g: st.ctx.createGain(), src: null }; st.amb[n] = slot; slot.g.gain.value = 0; slot.g.connect(ambG);
      const nm = n.split('*')[0], lv = parseFloat(n.split('*')[1]) || 1;
      // fono faile – sveikas sekundžių skaičius ir po 0,25 s atsargos galuose (tools/fonai.py), todėl kilpa susijungia negirdimai; kaskart pradedama nuo kitos vietos
      load('amb_' + nm).then((b) => { if (!b || st.amb[n] !== slot) return; const P = Math.max(1, Math.floor(b.duration)), s = st.ctx.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = 0.2; s.loopEnd = 0.2 + P; s.connect(slot.g); s.start(0, 0.2 + Math.random() * P * 0.95); slot.src = s; slot.g.gain.setTargetAtTime(lv, st.ctx.currentTime, 0.8); fonai('amb_' + nm); });
    }
  }
  // atmintyje laikomi tik keli paskutiniai fonai: televizoriui per ilgą vakarą nesikaupia visų vietų garsai
  let fonL = [];
  function fonai(k) { fonL = fonL.filter((x) => x !== k).concat(k); while (fonL.length > 6) { const s = fonL.shift(); if (Object.keys(st.amb).some((n) => 'amb_' + n.split('*')[0] === s)) { fonL.push(s); break; } delete st.buf[s]; delete st.loading[s]; } }
  /* --- patalpa --- */
  function setRoom(k, force) {
    st.want.room = k || 'none';
    if (!st.ctx || (!force && st.roomK === st.want.room)) return;
    st.roomK = st.want.room;
    const [sec, mix, dark] = ROOMS[st.roomK] || ROOMS.none;
    if (mix > 0) conv.buffer = impulse(sec, dark * 0.85);
    wet.gain.setTargetAtTime(mix, st.ctx.currentTime, 0.2);
    lp.frequency.setTargetAtTime(dark > 0.6 ? 5000 : 12000, st.ctx.currentTime, 0.2);
  }
  /* --- efektai --- */
  // dalis įrašų prasideda tyla (lapas – 0,6 s, daiktas ir telefonas – daugiau nei 1 s): leidžiama nuo pirmo tikro garso, kad jis sutaptų su veiksmu
  function tyla(b) {
    if (b.tyla != null) return b.tyla;
    const d = b.getChannelData(0); let p = 0, i = 0;
    for (let k = 0; k < d.length; k += 3) p = Math.max(p, Math.abs(d[k]));
    while (i < d.length && Math.abs(d[i]) < p * 0.12) i++;
    return (b.tyla = p ? Math.max(0, i / b.sampleRate - 0.008) : 0);
  }
  let etr = null, etN = 0; // automobilio radijo nuotrupa: nutyla, kai kas nors prabyla
  function eterisStop() { etN++; if (!etr) return; const { s, g } = etr; etr = null; try { g.gain.setTargetAtTime(0, st.ctx.currentTime, 0.15); s.stop(st.ctx.currentTime + 0.8); } catch (e) { /* jau baigėsi */ } }
  function sfx(name, o) {
    if (!st.on || !name) return;
    const my = o && o.eteris ? ++etN : 0;
    load(name).then((b) => {
      if (!b || (my && my !== etN)) return;
      const s = st.ctx.createBufferSource(); s.buffer = b;
      if (o && o.rate) s.playbackRate.value = o.rate;
      const g = st.ctx.createGain(); g.gain.value = (SFXV[name] || 1) * ((o && o.vol) || 1);
      s.connect(g);
      if (DRY[name]) { g.gain.value *= st.vol.sfx * nk('sfx'); g.connect(master); } else g.connect(sfxG);
      s.start(0, my ? 0 : tyla(b)); if (my) { etr = { s, g }; s.onended = () => { if (etr && etr.s === s) etr = null; }; }
    });
  }
  /* --- atsitiktiniai aplinkos garsai: retkarčiais, iš skirtingų pusių, su patalpos aidu --- */
  // Pirmą kartą atėjus pirmiausia pasigirsta vietos „parašas“ (sąrašo pirmasis), vėliau – bet kuris, tik ne vienas iš ką tik girdėtų.
  // Ta pati vieta laikmačio neperkrauna: kitaip kiekvienas veiksmas vėl paleisdavo tą patį pirmąjį garsą.
  let evT = null, evK = '', evP = [], evN = 0; const evB = {}, EVV = { ev_darbas: 4 }; // EVV – kiek yra to paties garso variantų
  function events(list) {
    st.want.ev = (list || []).slice();
    const key = st.want.ev.slice().sort().join();
    if (key && key === evK && evT) return;
    clearTimeout(evT); evT = null; evK = key; evN = 0;
    if (!key) return;
    const tick = () => {
      if (st.on && st.want.ev.length && !document.hidden) {
        const L = st.want.ev, pool = L.filter((x) => !evP.slice(-Math.min(3, Math.floor(L.length / 2))).includes(x));
        const name = !evB[key] || !pool.length ? L[0] : pool[Math.floor(Math.random() * pool.length)]; evB[key] = 1; evP = evP.slice(-5).concat(name);
        let f = name; if (EVV[name]) { EVV[name + '_'] = ((EVV[name + '_'] || Math.floor(Math.random() * EVV[name])) + 1 + Math.floor(Math.random() * (EVV[name] - 1))) % EVV[name]; f = name + (EVV[name + '_'] + 1); }
        load(f).then((b) => {
          if (!b || evK !== key) return;
          const x = st.ctx, s = x.createBufferSource(); s.buffer = b; s.playbackRate.value = 0.94 + Math.random() * 0.12;
          const g = x.createGain(); g.gain.value = 0.35 + Math.random() * 0.4;
          const pn = x.createStereoPanner ? x.createStereoPanner() : null;
          s.connect(g); if (pn) { pn.pan.value = Math.random() * 1.6 - 0.8; g.connect(pn); pn.connect(ambG); pn.connect(conv); } else { g.connect(ambG); g.connect(conv); }
          s.start();
        });
      }
      evN++; evT = setTimeout(tick, (18000 + Math.random() * 34000) * (st.want.ev.length < 4 ? 1.8 : 1) * (1 + Math.min(evN, 8) * 0.14)); // kuo ilgiau būnama (skaitoma), tuo ramiau
    };
    evT = setTimeout(tick, 5000 + Math.random() * 9000);
  }
  function applyWant() { if (rd.next) { const n = rd.next; rd.next = null; radio(n); } music(st.want.music, st.musRel); amb(st.want.amb); setRoom(st.want.room, true); if (st.want.ev) events(st.want.ev); }
  function setVol(v) {
    Object.assign(st.vol, v || {});
    if (sfxG) { sfxG.gain.value = st.vol.sfx * nk('sfx'); ambG.gain.cancelScheduledValues(st.ctx.currentTime); ambG.gain.value = st.vol.amb * AMBK * nk('amb'); }
    rdGain();
    if (st.mus) st.mus.el.volume = st.vol.music * (st.musRel == null ? 1 : st.musRel) * nk('music');
  }
  window.AUDIO = { night, preload: (u) => (init() ? vLoad(u) : Promise.reject(new Error('nėra WebAudio'))), music, amb, events, room: (k) => setRoom(k), sfx, eterisStop, setVol, unlock, voice, voiceStop, radio, radioNext: () => rdStep(true), get radioOn() { return !!(rd.next && rd.src); }, get state() { return st.ctx ? st.ctx.state : 'nėra'; }, get vol() { return Object.assign({}, st.vol); }, get on() { return st.on; } };
})();
