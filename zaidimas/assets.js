/* KAUNO ŠEŠĖLIAI — pixel-art vaizdų prijungimas prie bylų (portretai, vietos, įvadai, dokumentų nuotraukos). */
(function () {
  const G = window.GAME;
  G.assets = {
    p: { minde: ['angry', 'calm', 'happy', 'nervous', 'scared'], karina: ['angry', 'calm', 'happy', 'nervous', 'scared'], petras: ['calm', 'happy', 'nervous', 'sad', 'scared'], zita: ['angry', 'calm'], agne: ['angry', 'calm', 'happy', 'sad', 'scared'], bronius: ['calm'], danute: ['calm', 'nervous', 'sad', 'scared'], darius: ['angry', 'calm', 'nervous', 'sad', 'scared'], elena: ['angry', 'calm', 'happy', 'nervous', 'sad', 'scared'], gintaras: ['angry', 'calm', 'nervous', 'scared'], ieva: ['calm', 'nervous', 'sad', 'scared'], jankauskas: ['calm', 'nervous', 'sad', 'scared'], justina: ['calm', 'nervous', 'sad', 'scared'], kairys: ['calm', 'nervous', 'scared', 'smug'], kestas: ['calm', 'nervous', 'sad', 'scared'], lina: ['calm'], lukas: ['angry', 'calm', 'nervous', 'sad', 'scared'], mantas: ['angry', 'calm', 'nervous', 'smug'], norkus: ['angry', 'calm', 'happy', 'nervous'], ona: ['angry', 'calm', 'nervous', 'sad', 'scared'], paulius: ['angry', 'calm', 'happy', 'nervous', 'sad', 'scared'], ramune: ['angry', 'calm', 'nervous', 'sad', 'scared', 'smug'], rasa: ['calm', 'happy', 'nervous', 'scared'], tomas: ['angry', 'calm', 'nervous', 'scared', 'smug'], vaitkus: ['calm', 'sad', 'smug'] },
    title: 'title_bg',
  };
  // vieta -> [vaizdas, {taškas: [x, y]}]  (koordinatės 1000x560)
  const LOC = {
    c0: { poilsis: ['c0_breakroom', {}], postas: ['c0_desk', {}] },
    c1: { room2: ['c1_room2', { case: [330, 350], table: [210, 470], window: [700, 200], note: [520, 500], coat: [470, 230] }], room3: ['c1_room3', { phone: [830, 500], bag: [330, 400], mirror: [920, 380], rack: [160, 230] }], stage: ['c1_stage', { piano: [300, 390], crate: [850, 420], backdoor: [730, 320] }], admin: ['c1_admin', { keys: [420, 200], monitors: [190, 250], desk: [580, 460] }], lobby: ['c1_lobby', { bar: [640, 400], door: [870, 340] }], yard: ['c1_yard', { butts: [880, 460], under: [730, 280] }] },
    c2: { butas: ['c2_flat', { desk: [650, 330], shelf: [440, 300], hall: [230, 330] }], savivaldybe: ['c2_office', { agnedesk: [200, 340], boss: [580, 260], guard: [900, 420] }], archyvas: ['c2_archive', { copier: [130, 450], log: [700, 460], yard: [880, 270] }], marios: ['c2_lake', { car: [900, 380], pier: [400, 390], prints: [300, 490] }], skydas: ['c2_skydas', { van: [300, 460], boots: [580, 360], office: [420, 260] }], linkuvos: ['c2_basement', { gate: [890, 190], basement: [420, 470], room: [610, 370] }] },
    c3: { vila: ['c3_living_burnt', { living: [330, 470], fireplace: [150, 200], stairs: [790, 260] }], sodas: ['c3_garden', { canister: [310, 430], gate: [820, 420], shed: [720, 250] }], ona: ['c3_kitchen', { window: [820, 270], pot: [210, 310] }], kairys: ['c3_devoffice', { model: [440, 430], desk: [870, 370], parking: [300, 250] }], degaline: ['c3_gas', { cashier: [170, 330], cctv: [400, 110], shelf: [590, 330] }], darius: ['c3_dealer', { car: [380, 390], office: [790, 290] }] },
    c4: { biuras: ['c4_notary', { desk: [360, 370], pc: [450, 290], safe: [670, 330], drawer: [370, 450], jdesk: [880, 330] }], pastatas: ['c4_lobby', { security: [380, 320], ruler: [720, 300] }], namai: ['c4_home', { study: [700, 340], cabinet: [580, 210], sofa: [410, 360] }], agnesbutas: ['c4_flat', { boxes: [540, 450] }], hq: ['c4_hq', { boss: [480, 260], desk: [680, 340], car: [800, 260] }] },
  };
  // taškų patikslinimai pagal tikrus daiktus paveikslėliuose: [x, y, spindulys]
  const FIX = {
    c1: { room3: { phone: [660, 488, 50], mess: [330, 505, 50] }, yard: { under: [565, 340, 55] } },
    c2: { butas: { desk: [640, 380, 60] }, skydas: { van: [330, 390, 75] }, linkuvos: { basement: [720, 130, 55] } },
    c3: { kairys: { desk: [790, 375, 55] }, degaline: { shelf: [95, 300, 40], cashier: [195, 335, 45] } },
    c4: { biuras: { desk: [360, 370, 38], pc: [450, 290, 42], drawer: [370, 452, 38] }, pastatas: { ruler: [775, 300, 40] } },
  };
  const INTRO = { c1: ['k_c1_intro', 'c1_room2', 'c1_window', 'c1_corridor', 'hq_board'], c2: ['k_c2_intro', 'c2_pier', 'c2_city_hall', 'hq_board', 'c2_basement'], c3: ['k_c3_intro', 'c3_living_burnt', 'c2_basement', 'hq_board'], c4: ['k_c4_intro', 'c4_notary', 'c4_monitor', 'hq_board', null] };
  const EPI = { c1: [null, 'c1_stage', 'c1_window', null, null], c2: ['c2_office', null, 'c2_lake', null, 'c3_villa_fire'], c3: ['c3_villa_living', null, 'c3_redcar', null, 'c3_villa_ext', null], c4: ['c4_notary', 'c4_cctv_hood', null, 'hq_board', null, 'c4_epi_street'] };
  // vokas -> dokumento indeksas -> nuotraukų sąrašas [vaizdas, nauja antraštė?]
  const DOCS = {
    '1-A': { 1: [['c1_room2', 'Bendras vaizdas. Atviras tuščias dėklas ant staliuko, atviras langas.'], ['c1_window', 'Lauko palangė ir gėlynas po langu. Lygus sniego sluoksnis, įspaudų nėra.']], 2: [['c1_note', 'Raštelis ant grindų prie durų (tekstas – atskirame lape).'], ['c1_rosin', 'Apversta kanifolijos dėžutė, baltos dulkės ant staliuko.']] },
    '1-B': { 0: [['c1_cctv_t1'], ['c1_cctv_t2']], 1: [['c1_cctv_r1'], ['c1_cctv_r2']], 2: [['c1_foyer1', '18:12–18:24 – E. Mockutė su organizatoriais ir rėmėjais (kadrai kas 2–4 min.).'], ['c1_foyer2', '18:29–18:37 – interviu regioninei televizijai; paskutinis kadras 18:36:52.']] },
    '2-A': { 2: [['c2_lake', 'Automobilis prie prieplaukos. Vairuotojo durelės atviros.'], ['c2_pier', 'Šalikas ant sniego. Pėdsakai – tik vienos poros didelių batų.']] },
    '3-A': { 1: [['c3_villa_ext', 'Vila po gaisro. Mansarda ir laiptinė išdegusios.'], ['c3_living_burnt', 'Svetainė. Kūno kontūras prie židinio; geltonais žymekliais pažymėtos degimo vietos.']] },
    '3-D': { 0: [['c3_cctv_cashier'], ['c3_cctv_pump']] },
    '4-A': { 1: [['c4_notary', 'Notaro kabinetas: stalas su taure, buteliu ir tablečių lizdu, šviečiantis monitorius, atviras seifas.'], ['c4_safe', 'Atviras tuščias seifas. Ant dugno – dulkių kontūras.']] },
    '4-B': { 1: [['c4_cctv_agne'], ['c4_cctv_hood']], 2: [['c4_cctv_justina'], ['c4_cctv_hood_out']] },
  };
  G.applyAssets = function () {
    for (const c of G.cases) {
      const L = LOC[c.id] || {};
      for (const l of c.locations) {
        const m = L[l.id]; if (!m) continue;
        l.img = m[0];
        for (const s of l.spots) if (m[1][s.id]) { s.x = m[1][s.id][0]; s.y = m[1][s.id][1]; }
        const fx = (FIX[c.id] || {})[l.id] || {};
        for (const s of l.spots) if (fx[s.id]) { s.x = fx[s.id][0]; s.y = fx[s.id][1]; if (fx[s.id][2]) s.r = fx[s.id][2]; }
      }
      (INTRO[c.id] || []).forEach((k, i) => { if (k && c.intro[i]) c.intro[i].img = k; });
      { const base = c.epilogue.filter((f) => !f.when); (EPI[c.id] || []).forEach((k, i) => { if (k && base[i]) base[i].img = k; }); } // pasirinkimų kadrai (when) – be indekso
      for (const e of c.envelopes) {
        const D = DOCS[e.id]; if (!D) continue;
        for (const di in D) {
          const d = e.docs[di]; if (!d || !d.items) continue;
          d.items = d.items.slice(0, D[di].length);
          D[di].forEach((m, j) => { const it = d.items[j]; if (!it) return; it.img = m[0]; if (m[1]) it.cap = m[1]; });
        }
        for (const d of e.docs) if (d.t === 'news') d.img = 'c3_news';
      }
    }
  };
  G.applyAssets();
})();
