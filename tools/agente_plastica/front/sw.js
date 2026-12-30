/* Permite instalar la app y abrirla si la red falla un momento. Primero la red; nunca guarda /api/. */
var V = 'cirugia-plastica-__V__';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x !== V; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.indexOf('/api/') === 0) return;
  e.respondWith(fetch(e.request).then(function (r) { if (r.ok) { var c = r.clone(); e.waitUntil(caches.open(V).then(function (x) { return x.put(e.request, c); })); } return r; }).catch(function () { return caches.match(e.request).then(function (m) { return m || Response.error(); }); }));
});
