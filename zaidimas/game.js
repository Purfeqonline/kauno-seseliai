/* KAUNO ŠEŠĖLIAI — branduolys: konfigūracija ir pasikartojantys veikėjai */
window.GAME = {
  config: { pin: null, url: 'https://d.pivor.lt' },
  cases: [],
  // detektyvo rinkinys – duodamas kiekvienoje byloje (naudojamas iš juostos apačioje)
  kit: {
    prozektorius: { n: 'Prožektorius', i: 'torch', tool: true, light: true, d: 'Galingas kišeninis prožektorius. Pasirinkite jį juostoje apačioje ir šviesdami ieškokite tamsiose vietose.' },
    uvlempa: { n: 'UV lempa', i: 'uv', tool: true, minCase: 2, hold: 'Įjungiu UV lempą. Ji parodo tai, ko akis nemato – išvalytas dėmes, pėdsakus. Kur pašviesti?', d: 'Ekspertės Laimos UV lempa. Pasirinkite ją juostoje apačioje ir pašvieskite ten, kur kažkas galėjo būti nuvalyta.' },
  },
  addCase(c) { this.cases.push(c); this.cases.sort((a, b) => a.num - b.num); if (c.symbols) this.symbols = Object.assign(this.symbols || {}, c.symbols); },
  // papildymai (cases/plus.js): nuotaika be naujų įkalčių; spausdinami lapai jų nenaudoja
  addPlus(P) { this.plus = Object.assign(this.plus || {}, P); },
  addPlusEnc(s) { this.addPlus(JSON.parse(decodeURIComponent(escape(atob(s))))); },
  applyPlus() {
    if (this.plusDone || !this.plus) return; this.plusDone = true;
    const A = this.assets || {};
    for (const id in this.plus) {
      const c = this.cases.find((x) => x.id === id), P = this.plus[id]; if (!c) continue;
      for (const l of P.locs || []) {
        if (c.locations.some((x) => x.id === l.id)) continue;
        c.locations.push(l);
        if (l.geo && A.geo) { A.geo[id] = A.geo[id] || {}; A.geo[id][l.id] = l.geo; }
        if (l.ext && A.ext) { A.ext[id] = A.ext[id] || {}; A.ext[id][l.id] = l.ext; }
      }
      for (const lid in P.spots || {}) { const l = c.locations.find((x) => x.id === lid); if (l) l.spots = (l.spots || []).concat(P.spots[lid]); }
      for (const lid in P.move || {}) { const l = c.locations.find((x) => x.id === lid); for (const sid in P.move[lid]) { const s = l && l.spots.find((x) => x.id === sid); if (s) Object.assign(s, P.move[lid][sid]); } }
      for (const q of P.people || []) if (!c.people.some((x) => x.id === q.id)) c.people.push(q);
      for (const q of c.people) {
        if ((P.def || {})[q.id]) q.defs = P.def[q.id];
        if ((P.re || {})[q.id]) q.re = P.re[q.id];
        const sh = (P.show || {})[q.id]; if (sh) { q.show = q.show || {}; for (const it in sh) if (!q.show[it]) q.show[it] = { a: sh[it] }; }
      }
      c.duo = P.duo;
    }
  },
  addEnc(s) { this.addCase(JSON.parse(decodeURIComponent(escape(atob(s))))); },
  cast: {
    vaitkus: { id: 'vaitkus', name: 'Komisaras Antanas Vaitkus', role: 'Kauno miesto VPK kriminalinės policijos viršininkas', age: 58, height: '1,79 m', look: { skin: '#e7b996', hair: '#9a9a9a', hs: 'bald', fh: 'mustache', cl: '#24324a', ct: 'suit', tie: '#5a1f2b', age: 58, gl: 'rect', face: 'square' } },
    lina: { id: 'lina', name: 'Ekspertė Laima Morkūnė', role: 'VPK ekspertė kriminalistė', age: 44, height: '1,66 m', look: { skin: '#f0c8a6', hair: '#1f1a1a', hs: 'ponytail', cl: '#e6e6e2', ct: 'coat', age: 44, gl: 'round', eye: '#5a4a3a' } },
    linas: { id: 'linas', name: 'Linas Vaičiulis', role: 'Kriminalinės policijos vyr. inspektorius', age: 39, height: '1,82 m', look: { skin: '#e3b28e', hair: '#3a2e26', hs: 'side', fh: 'stubble', cl: '#3a3630', ct: 'coat', age: 39, face: 'long', eye: '#5a6a70' } },
    stase: { id: 'stase', name: 'Stasė Jonaitienė', role: 'VPK archyvarė', age: 66, height: '1,58 m', look: { skin: '#eac2a2', hair: '#c8c2b8', hs: 'bun', cl: '#4a3a4a', ct: 'cardigan', age: 66, gl: 'round', face: 'round' } },
    agne: { id: 'agne', name: 'Agnė Butkutė', role: 'Paveldosaugininkė', age: 29, height: '1,62 m', look: { skin: '#f1c9a5', hair: '#7a3a22', hs: 'long', cl: '#3f6a5a', ct: 'blouse', age: 29, gl: 'thin', glc: '#7a5a2a', eye: '#4a6a3a' } },
    norkus: { id: 'norkus', name: 'Vyr. tyrėjas Saulius Norkus', role: 'Kolega iš gretimo kabineto', age: 52, height: '1,86 m', look: { skin: '#e8b994', hair: '#8c8c8c', hs: 'side', cl: '#2a3442', ct: 'coat', age: 52, scar: true, face: 'long', eye: '#6a7a80' } },
  },
};
