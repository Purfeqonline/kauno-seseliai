/* KAUNO ŠEŠĖLIAI — pixel-art vaizdų prijungimas prie bylų (portretai, vietos, įvadai, dokumentų nuotraukos). */
(function () {
  const G = window.GAME;
  G.assets = {
    svar: new Set(['c2_skydas@diena', 'c3_garden@naktis', 'c3_gas@diena', 'ext_archyvas@diena', 'ext_butas@diena', 'ext_degaline@diena', 'ext_hq@diena', 'ext_kairys@diena', 'ext_linkuvos@diena', 'ext_notaras@diena', 'ext_plovykla@diena', 'ext_ratas@diena', 'ext_restoranas@diena', 'ext_savivaldybe@diena', 'ext_skydas@diena', 'ext_slezai@diena', 'ext_zaliakalnis@diena', 'tr_highway@diena', 'tr_taxi@diena']),
    p: { benas: ['calm', 'happy'], adriana: ['calm', 'happy'], sharas: ['angry', 'calm', 'nervous', 'scared', 'smug'], erna: ['angry', 'calm', 'happy', 'nervous', 'smug'], algis: ['angry', 'calm', 'happy', 'nervous', 'sad'], danguole: ['calm', 'happy', 'nervous', 'sad', 'scared'], ramas: ['angry', 'calm', 'nervous', 'scared', 'smug'], vilma: ['angry', 'calm', 'happy', 'nervous', 'smug'], algirdas: ['angry', 'calm', 'nervous', 'sad', 'smug'], jurga: ['calm', 'happy', 'nervous', 'sad', 'scared'], minde: ['angry', 'calm', 'happy', 'nervous', 'scared'], karina: ['angry', 'calm', 'happy', 'nervous', 'scared'], petras: ['calm', 'happy', 'nervous', 'sad', 'scared'], zita: ['angry', 'calm'], agne: ['angry', 'calm', 'happy', 'sad', 'scared'], bronius: ['calm'], danute: ['calm', 'nervous', 'sad', 'scared'], darius: ['angry', 'calm', 'nervous', 'sad', 'scared'], elena: ['angry', 'calm', 'happy', 'nervous', 'sad', 'scared'], gintaras: ['angry', 'calm', 'nervous', 'scared'], ieva: ['calm', 'nervous', 'sad', 'scared'], jankauskas: ['calm', 'nervous', 'sad', 'scared'], justina: ['calm', 'nervous', 'sad', 'scared'], kairys: ['calm', 'nervous', 'scared', 'smug'], kestas: ['calm', 'nervous', 'sad', 'scared'], lina: ['calm'], lukas: ['angry', 'calm', 'nervous', 'sad', 'scared'], mantas: ['angry', 'calm', 'nervous', 'smug'], norkus: ['angry', 'calm', 'happy', 'nervous'], ona: ['angry', 'calm', 'nervous', 'sad', 'scared'], paulius: ['angry', 'calm', 'happy', 'nervous', 'sad', 'scared'], ramune: ['angry', 'calm', 'nervous', 'sad', 'scared', 'smug'], rasa: ['calm', 'happy', 'nervous', 'scared'], tomas: ['angry', 'calm', 'nervous', 'scared', 'smug'], vaitkus: ['calm', 'sad', 'smug'] },
    title: 'title_kaunas',
    blink: true, // kiekvienam portretui yra *_b.png (užsimerkęs)
    v: [], // įgarsintų eilučių raktai (žr. VOICES apačioje)
    // atvykimo vaizdai: vieta -> [išorės vaizdas, rajonas]; ta pati išorė (pvz. vienas pastatas) rodoma tik kartą
    ext: {
      c1: { hq: ['ext_hq', 'Kauno miesto VPK'], sanciai: ['ext_sanciai', 'Žemieji Šančiai'], room2: ['ext_aidas', 'Laisvės alėja'], room3: ['ext_aidas', 'Laisvės alėja'], stage: ['ext_aidas', 'Laisvės alėja'], admin: ['ext_aidas', 'Laisvės alėja'], lobby: ['ext_aidas', 'Laisvės alėja'], yard: ['ext_aidas', 'Laisvės alėja'] },
      c2: { ratas: ['ext_ratas', 'Petrašiūnai'], butas: ['ext_butas', 'Žaliakalnis'], savivaldybe: ['ext_savivaldybe', 'Laisvės alėja, Naujamiestis'], archyvas: ['ext_archyvas', 'Maironio gatvė, Naujamiestis'], marios: ['k_c2_intro', 'Pažaislis, Petrašiūnai'], skydas: ['ext_skydas', 'Raudondvario plentas, Vilijampolė'], linkuvos: ['ext_linkuvos', 'Žaliakalnio pakraštys'] },
      c3: { plovykla: ['ext_plovykla', 'Žemieji Šančiai'], vila: ['ext_zaliakalnis', 'Perkūno alėja, Žaliakalnis'], sodas: ['ext_zaliakalnis', 'Perkūno alėja, Žaliakalnis'], ona: ['ext_zaliakalnis', 'Perkūno alėja, Žaliakalnis'], kairys: ['ext_kairys', 'Karaliaus Mindaugo prospektas'], degaline: ['ext_degaline', 'Savanorių prospektas'], darius: ['ext_darius', 'Vilnius'] },
      c4: { restoranas: ['ext_restoranas', 'Panemunė, Nemuno krantas'], biuras: ['ext_notaras', 'Laisvės al. 53'], pastatas: ['ext_notaras', 'Laisvės al. 53'], namai: ['ext_slezai', 'Dainavos pakraštys'], agnesbutas: ['ext_butas', 'Žaliakalnis'], hq: ['ext_hq', 'Kriminalinė policija'] },
    },
    // vietos žemėlapyje: [dalis, x, y] (1600×900, iš tikrų koordinačių)
    geo: {"c1": {"sanciai": ["B", 324, 373], "hq": ["A", 880, 657]}, "c2": {"butas": ["A", 933, 473], "savivaldybe": ["A", 813, 553], "archyvas": ["A", 716, 576], "marios": ["B", 1156, 404], "skydas": ["A", 249, 381], "linkuvos": ["A", 1004, 320], "ratas": ["B", 924, 181]}, "c3": {"vila": ["A", 1004, 442], "sodas": ["A", 1080, 470], "ona": ["A", 935, 398], "kairys": ["A", 902, 657], "degaline": ["A", 1173, 274], "darius": ["A", 1440, 175], "plovykla": ["B", 351, 450]}, "c4": {"biuras": ["A", 747, 562], "pastatas": ["A", 689, 593], "namai": ["A", 1458, 181], "agnesbutas": ["A", 933, 473], "hq": ["A", 880, 657], "restoranas": ["B", 613, 527]}},
    // kelionė: kuo važiuojame į vietą (numatytai – troleibusu)
    travel: { sanciai: 'tr_taxi', ratas: 'tr_taxi', plovykla: 'tr_taxi', restoranas: 'tr_taxi', marios: 'tr_taxi', darius: 'tr_highway', skydas: 'tr_taxi', linkuvos: 'tr_taxi', namai: 'tr_taxi' },
    // oras pagal bylą
    wx: { c0: null, c1: { k: 'snow', n: 'Sninga · −3 °C' }, c2: { k: 'snow', n: 'Šąla · −11 °C' }, c3: { k: 'snow', n: 'Sninga · −6 °C' }, c4: { k: 'sleet', n: 'Šlapdriba · +1 °C' } },
  };
  // vieta -> [vaizdas, {taškas: [x, y]}]  (koordinatės 1000x560)
  const LOC = {
    c0: { poilsis: ['c0_breakroom', {}], postas: ['c0_desk', {}] },
    c1: { hq: ['c4_hq', { lighter: [130, 500], board: [280, 240], radio: [60, 330] }], room2: ['c1_room2', { case: [330, 350], table: [210, 470], window: [700, 200], note: [520, 500], coat: [470, 230] }], room3: ['c1_room3', { floor: [470, 545], phone: [830, 500], bag: [330, 400], mirror: [920, 380], rack: [160, 230] }], stage: ['c1_stage', { piano: [300, 390], crate: [850, 420], backdoor: [730, 320] }], admin: ['c1_admin', { keys: [420, 200], monitors: [190, 250], desk: [580, 460] }], lobby: ['c1_lobby', { bar: [640, 400], door: [870, 340] }], yard: ['c1_yard', { butts: [880, 460], under: [730, 280] }] },
    c2: { butas: ['c2_flat', { desk: [650, 330], shelf: [440, 300], hall: [230, 330] }], savivaldybe: ['c2_office', { agnedesk: [200, 340], boss: [580, 260], guard: [900, 420] }], archyvas: ['c2_archive', { copier: [130, 450], log: [700, 460], yard: [880, 270] }], marios: ['c2_lake', { shreds: [470, 470], car: [900, 380], pier: [400, 390], prints: [300, 490] }], skydas: ['c2_skydas', { van: [300, 460], boots: [580, 360], office: [420, 260] }], linkuvos: ['c2_basement', { gate: [890, 190], basement: [420, 470], room: [610, 370] }] },
    c3: { vila: ['c3_living_burnt', { stone: [155, 528], living: [330, 470], fireplace: [150, 200], stairs: [790, 260] }], sodas: ['c3_garden', { shreds: [690, 510], canister: [310, 430], gate: [820, 420], shed: [720, 250] }], ona: ['c3_kitchen', { window: [820, 270], pot: [210, 310] }], kairys: ['c3_devoffice', { model: [440, 430], desk: [870, 370], parking: [300, 250] }], degaline: ['c3_gas', { cashier: [170, 330], cctv: [400, 110], shelf: [590, 330] }], darius: ['c3_dealer', { car: [380, 390], office: [790, 290] }] },
    c4: { biuras: ['c4_notary', { desk: [360, 370], pc: [450, 290], safe: [670, 330], drawer: [370, 450], jdesk: [880, 330] }], pastatas: ['c4_lobby', { security: [380, 320], ruler: [720, 300] }], namai: ['c4_home', { study: [700, 340], cabinet: [580, 210], sofa: [410, 360] }], agnesbutas: ['c4_flat', { boxes: [540, 450] }], hq: ['c4_hq', { boss: [480, 260], desk: [680, 340], car: [800, 260] }] },
  };
  // taškų patikslinimai pagal tikrus daiktus paveikslėliuose: [x, y, spindulys]
  const FIX = {
    c1: { room3: { phone: [660, 488, 50], mess: [330, 505, 50], floor: [565, 535, 45] }, yard: { under: [565, 340, 55] } },
    c2: { butas: { desk: [640, 380, 60] }, skydas: { van: [330, 390, 75] }, linkuvos: { basement: [720, 130, 55] } },
    c3: { kairys: { desk: [790, 375, 55] }, degaline: { shelf: [95, 300, 40], cashier: [195, 335, 45] } },
    c4: { biuras: { desk: [360, 370, 38], pc: [450, 290, 42], drawer: [370, 452, 38] }, pastatas: { ruler: [775, 300, 40] } },
  };
  const CINE = new Set(['k_c1_intro', 'c1_room2', 'k_c2_intro', 'c2_pier', 'k_c3_intro', 'c3_living_burnt', 'k_c4_intro', 'c1_stage', 'c3_villa_fire', 'c3_villa_ext', 'c4_epi_street']);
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
      (INTRO[c.id] || []).forEach((k, i) => { if (k && c.intro[i] && CINE.has(k)) c.intro[i].vid = 'cine_' + k; }); // judantys kadrai (Kling)
      for (const f of c.epilogue) if (f.when && !f.img) { if (/teismas/i.test(f.stamp || '')) f.img = 'court'; else if (/kapinės/i.test(f.stamp || '')) f.img = 'cemetery'; }
      { const base = c.epilogue.filter((f) => !f.when); (EPI[c.id] || []).forEach((k, i) => { if (k && base[i]) { base[i].img = k; if (CINE.has(k)) base[i].vid = 'cine_' + k; } }); } // pasirinkimų kadrai (when) – be indekso
      for (const e of c.envelopes) {
        const D = DOCS[e.id]; if (!D) continue;
        for (const di in D) {
          const d = e.docs[di]; if (!d || !d.items) continue;
          d.items = d.items.slice(0, D[di].length);
          D[di].forEach((m, j) => { const it = d.items[j]; if (!it) return; it.img = m[0]; if (m[1]) it.cap = m[1]; });
        }
        for (const d of e.docs) if (d.t === 'news' && !d.img) d.img = 'c3_news';
      }
    }
  };
  G.applyAssets();
})();
/* VOICES */
GAME.assets.vset = new Set('1010d42,106dvhp,10df3p3,10j7628,10s3tcl,10yp2b,11f6wcm,11h9pg9,11mty05,11syuew,123rbf4,127w3ny,12800m0,12i2e5a,12o9u8b,12rtx54,12uk2mn,12w9q2g,131me7o,134lmog,13a1gve,13djxcl,13hfmz5,13hmiad,13irunm,13k5g4p,13mxw1y,13pj926,140awaj,146tfi6,149olw6,14a257a,14dqf30,14gel4j,14ilpt,14kb165,14nx99w,14qdztc,14uqlud,14w5f7q,155mhdn,157buye,15kygkj,169wtvd,16bquag,16cmem6,16l4kxr,16rqfgk,16vhcgp,1739fzt,1784775,178gr4y,1792n0u,17akfsm,17dzgks,17i2v13,17uccfl,1875zi8,18kz7io,18t962i,18zjtr0,191vkg6,1981f2h,199sj2t,19f9xej,19k55fu,19qcdw1,19shswl,19zn1vc,1a2gf8o,1afg30r,1ahy3zd,1ajnoh1,1alzdgs,1aosooe,1apzk9t,1awhsrd,1b0802m,1b2nc74,1ba5wms,1bfp6l3,1bjikl9,1bl4kp7,1c2fv4q,1cc3x0h,1cc4y1l,1ckfa3,1cl9wix,1crt062,1crvdxh,1cxseba,1d7shkr,1db4p4s,1dd0iq8,1dptnqm,1dq2gbz,1dxo4sq,1e0rx2z,1e5u287,1e6wov4,1e8fm5o,1ead9qq,1etwls9,1euvnrs,1ewc4sj,1exx76k,1f2vzss,1f58049,1ffaizu,1fgxos6,1fi8hb1,1fpilpm,1fpqro7,1fqyt3w,1fzbbdc,1g5stiv,1ge1mrg,1gstgyw,1gtx3th,1gwo4av,1h8mtum,1harsfo,1hbnvtm,1hvd0yi,1hvk0gz,1i4viys,1i6vcg4,1iof6pf,1iuxsib,1iw6kc1,1izb4k9,1izoz9v,1j64rx,1jedz6u,1jhzvz5,1jslj6o,1kd5h15,1kdy3zd,1lb57j1,1lfai6t,1lm6qjw,1lp7jmp,1lryuqp,1ltztwa,1lyiomj,1m0n6hs,1m0s0iq,1m5iccn,1man2ez,1mbybwi,1mexzcx,1mfesvh,1mjv01g,1mk4qk1,1n4ygu7,1n6jvrg,1nee89u,1nfxhzq,1ng9v2f,1nkdcdu,1nlm1gc,1nmwmm9,1nog1ph,1nwyvcx,1ny1kai,1nykl9g,1nyldkc,1nz4vhk,1o0ocl7,1o3dvqt,1o58eml,1o9ws59,1olb3tr,1oxbxxa,1oxlaid,1p2o7gj,1p4geyy,1p7g4i2,1p8nnkj,1p9k4ks,1pc53sx,1pix2mt,1pnia6g,1pvtyn8,1q0nmsd,1q1rfsk,1q4uqrk,1q5cs63,1qbathb,1qm7678,1qn4y79,1qnuhhp,1qtsl7,1qx9ex1,1r1zgo9,1r5dj7b,1r63toe,1r8bm5h,1regzxo,1ruji57,1s2n59k,1s43d91,1srjvxj,1stxddm,1sww540,1t3cmui,1talpjr,1tdktt8,1tj1gw3,1tpliv3,1tun1wz,1u0kwi3,1u6gtj4,1ubjqvc,1ugoaxq,1ui08dp,1utmjt,1utt3l5,1v0i85r,1v86c9l,1vblmxa,1vbvpo1,1vhp4t0,1vi2bb7,1w24zxu,1w3ai57,1w3cc62,1w5qdrm,1wgpqdz,1wncir0,1wp525v,1wuaq7o,1wysene,1x1abed,1x668p9,1x6pjwm,1x9gx72,1xcf9rh,1xgyyuz,1xiyui6,1xwxpr9,1xxpjro,1y65tns,1yi3yu,1yiu62g,1ylg8bw,1ynlsxg,1ynqgnc,23b9g9,23oc9x,25ekjq,28e1xi,2f4oju,2fqq36,2lbaqc,2olwuj,2p5708,2v515k,2w7q67,2xvreg,33yntd,3jlmse,3k4mbq,3omfya,3pzr1j,3qzzvi,3xdfsp,40oqud,43vg7x,47syvu,4aiyor,4as5lh,4axfut,4bxci,4c7g14,4cpcjm,4gcjxl,4ly9th,4ryn5l,4u5mtr,4wuc5d,4ye6s2,518dl5,55bhqv,55qr2o,5fze21,5k9p78,5k9tsk,5kz219,5owmyn,5wi6wr,6281ez,658qjw,6drld9,6feeg5,6l5urp,6nbs9n,6qz4dk,7949m6,7ew43d,7ezvb5,7k3qsz,7mjf5y,7mqehw,7nzngo,7r25xj,7sqqr4,7tpvxm,7tza0v,7xmy6r,84mjxb,84v4lx,8becov,8gryqx,8holsi,8ics76,8jjb5b,8uxy28,8zjqto,8zrkn7,92285,9a5zo7,9apv1y,9e5pyl,9lotfl,9njvf6,9sobbq,9vd8jj,9vrfqf,a26f0c,a70b7m,a9fl99,a9vpo5,aagtl9,ad9enj,aelcl9,aok7gg,asfrqc,avmo9,ay9yir,b6qeoj,bg9rfg,bi81z8,c06jxe,c86kal,cmjhmu,cpr2j,d8j1at,d8wggr,dghrat,digvwd,dttjel,dwl5l5,dz9wz1,e2xwxx,e9n91e,e9zzdr,ec1lod,ej9twg,encqoa,eo546,eszzva,f0qesh,f1nc78,fkqp4f,fl7maa,fn3i9u,fvknri,fwsdym,g2ovpd,g2ss38,g59h2p,gg9w0k,gmilof,gsax55,gsmv75,gyk5u9,h0m8je,h3qo3u,h8txtn,hdnvu2,hio7gd,hoo670,i12wib,i1wbif,i2s7kl,i7nxpg,il9gu1,ipli37,izn9rn,j6avy9,j8pore,je0ls1,jgzsjw,jhb8fy,jj8m94,jp0s1j,jvsxxw,k34jdz,kmx2b8,koyvzd,ksq4qd,kv0rg1,kxkitk,kxs9qy,l0m6ru,l4h9fq,lkiyvj,lm3afv,lq10hb,lr2ao2,lwelew,m0cnbk,m1e2v2,m50nyy,macywj,mgc3e7,mglvbr,mhd9bn,mjuzjn,mmqq5r,mr1zt8,mrav1c,mtgkt0,n43124,n64oxu,n65w39,n9u1a5,naw41s,ndx1hj,nicf7k,nojz0m,nx0ge1,o0ikui,o37x7u,o5vnl5,o5wlmi,o6wxsp,o86kwj,o9ept3,ogklc6,ojjfl4,oldqcz,omygtz,oovftg,p50k3o,p73f1b,pej8fh,pfe56u,phalz9,pk5qcx,pkvwzn,pl502x,pqls6k,pt2b1f,pvj515,q5uppa,q5zcq6,qepr27,qwvo35,qwy541,r8ib41,rb5x51,rdc6bh,rhivvs,rozyk8,rsfi5f,rslacv,rwg0t4,rwqtq4,s4v4v9,s58e42,s8ldzd,sa00rm,sesijh,skcixw,smobsd,sn1od5,so2z4h,sok6gj,somz0t,szqgn3,szvhb7,t39ezx,t4hwf0,t553kc,t63xhg,tbnfpg,tfghto,tha02a,tilfqd,tlzjr0,tomgwn,u9u5lh,uev6dj,ufbgh9,ugnjd8,upr5ue,ushqdt,vcr5eq,vf5m1o,vkdbss,vma8an,vn3p2w,vz3wcf,wus6dn,x1t7kq,x3gb6b,x714f9,xa7k5c,xjjway,xpot69,xqxe1q,xspqkk,xue5ts,xw9ko7,xwz336,xxxfid,y3b77j,yd4mz5,yngiwc,yp9kxr,ypxa0l,yspwcm,yyr6wm,za56u9,zcjx5w,zicysj,zjtq77,zpdmcv,zpv774,zqot7f,zs0um5,zzw375'.split(','));
