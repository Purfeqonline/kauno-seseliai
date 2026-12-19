/* Kauno šešėliai – telefono pranešimai. Paspaudus pranešimą atidaromas balso ar vaizdo įkaltis. */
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
