/* Kauno šešėliai – telefono pranešimai ir žaidimas be interneto.
   Pranešimai: paspaudus atidaromas balso ar vaizdo įkaltis.
   Be interneto: failus į saugyklą sudeda pats žaidimas (engine.js, „Paruošti vakarui“), čia jie tik atiduodami.
   Vaizdai ir garsai – pirmiausia iš saugyklos; puslapis ir kodas – pirmiausia iš interneto (kad atnaujinimai ateitų), o jo nesant – iš saugyklos. */
const SAUG = 'ks-failai';
self.addEventListener('fetch', (e) => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url); if (u.origin !== location.origin || /^\/(api|telefonas|m)(\/|$)/.test(u.pathname) || u.pathname === '/sw.js') return;
  let key = u.pathname === '/index.html' ? '/' : u.pathname; try { key = decodeURIComponent(key); } catch (er) { /* */ } // „@“ paveikslėlių varduose
  if (/^\/(img|snd|media|fonts)\//.test(key)) e.respondWith(isSaugyklos(r, key));
  else if (key === '/' || /\.(js|css)$/.test(key)) e.respondWith(isTinklo(r, key));
});
async function imk(key) { try { const c = await caches.open(SAUG); return await c.match(key); } catch (er) { return undefined; } }
async function isSaugyklos(r, key) {
  const m = await imk(key); if (!m) return fetch(r);
  const rg = /^bytes=(\d*)-(\d*)$/.exec(r.headers.get('range') || ''); if (!rg) return m;
  const b = await m.blob(), n = b.size; let a = rg[1] === '' ? Math.max(0, n - +rg[2]) : +rg[1], z = rg[1] === '' || rg[2] === '' ? n - 1 : Math.min(n - 1, +rg[2]);
  if (a >= n) return new Response(null, { status: 416, headers: { 'content-range': 'bytes */' + n } });
  return new Response(b.slice(a, z + 1), { status: 206, headers: { 'content-type': m.headers.get('content-type') || 'video/mp4', 'content-range': `bytes ${a}-${z}/${n}`, 'content-length': String(z - a + 1), 'accept-ranges': 'bytes' } });
}
async function isTinklo(r, key) {
  try {
    const x = await Promise.race([fetch(r), new Promise((_, no) => setTimeout(() => no(new Error('lėtas ryšys')), 9000))]);
    if (x.ok && x.type === 'basic' && !x.redirected) { const c = await caches.open(SAUG); if (await c.match(key)) await c.put(key, x.clone()); }
    return x;
  } catch (er) { const m = await imk(key); if (m) return m; return fetch(r); }
}
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('push', (e) => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (er) { d = { body: e.data ? e.data.text() : '' }; }
  e.waitUntil(self.registration.showNotification(d.title || 'Kauno šešėliai', {
    body: d.body || 'Naujas įkaltis.',
    icon: '/img/app/icon192.png',
    badge: '/img/app/icon192.png',
    tag: d.tag || 'ks',
    data: { url: d.url || '/telefonas' },
  }));
});
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/telefonas';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((cs) => {
    for (const c of cs) { if ('navigate' in c) { return c.navigate(url).then((w) => (w || c).focus()); } }
    return self.clients.openWindow(url);
  }));
});
