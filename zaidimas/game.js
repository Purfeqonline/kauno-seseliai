/* KAUNO ŠEŠĖLIAI — branduolys: konfigūracija ir pasikartojantys veikėjai */
window.GAME = {
  config: { pin: null, url: 'https://d.pivor.lt' },
  cases: [],
  // detektyvo rinkinys – duodamas kiekvienoje byloje (naudojamas iš juostos apačioje)
  kit: {
    prozektorius: { n: 'Prožektorius', i: 'torch', tool: true, light: true, d: 'Galingas kišeninis prožektorius. Pasirinkite jį juostoje apačioje ir šviesdami ieškokite tamsiose vietose.' },
    uvlempa: { n: 'UV lempa', i: 'uv', tool: true, minCase: 2, hold: 'Įjungiu UV lempą. Ji parodo tai, ko akis nemato – išvalytas dėmes, pėdsakus. Kur pašviesti?', d: 'Ekspertės Linos UV lempa. Pasirinkite ją juostoje apačioje ir pašvieskite ten, kur kažkas galėjo būti nuvalyta.' },
  },
  addCase(c) { this.cases.push(c); this.cases.sort((a, b) => a.num - b.num); },
  addEnc(s) { this.addCase(JSON.parse(decodeURIComponent(escape(atob(s))))); },
  cast: {
    vaitkus: { id: 'vaitkus', name: 'Komisaras Arūnas Vaitkus', role: 'Sunkiųjų nusikaltimų skyriaus vadovas', age: 58, height: '1,79 m', look: { skin: '#e7b996', hair: '#9a9a9a', hs: 'bald', fh: 'mustache', cl: '#24324a', ct: 'suit', tie: '#5a1f2b', age: 58, gl: 'rect', face: 'square' } },
    lina: { id: 'lina', name: 'Ekspertė Lina Morkūnė', role: 'Kriminalistė', age: 36, height: '1,66 m', look: { skin: '#f0c8a6', hair: '#1f1a1a', hs: 'ponytail', cl: '#e6e6e2', ct: 'coat', age: 36, gl: 'round', eye: '#5a4a3a' } },
    agne: { id: 'agne', name: 'Agnė Butkutė', role: 'Paveldosaugininkė', age: 29, height: '1,62 m', look: { skin: '#f1c9a5', hair: '#7a3a22', hs: 'long', cl: '#3f6a5a', ct: 'blouse', age: 29, gl: 'thin', glc: '#7a5a2a', eye: '#4a6a3a' } },
    norkus: { id: 'norkus', name: 'Vyr. tyrėjas Saulius Norkus', role: 'Kolega iš gretimo kabineto', age: 52, height: '1,86 m', look: { skin: '#e8b994', hair: '#8c8c8c', hs: 'side', cl: '#2a3442', ct: 'coat', age: 52, scar: true, face: 'long', eye: '#6a7a80' } },
  },
};
