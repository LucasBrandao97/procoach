// ProCoach Football · guarda o jogo para uso offline. (6.9: S2 e S3 da análise de código)
// Estratégia: com internet, sempre busca a versão nova (e guarda uma cópia); sem internet, usa a cópia guardada.
const CACHE = 'procoach-v1';
const BASE = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(BASE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    // 6.9 (S2): só apaga caches antigos do próprio ProCoach (procoach-…), nunca os de outras páginas do mesmo endereço
    caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k.indexOf('procoach-') === 0).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const fonte = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin !== self.location.origin && !fonte) return;

  if (fonte) {
    // fontes: usa a guardada e atualiza em segundo plano
    e.respondWith(caches.open(CACHE).then(c => c.match(req).then(hit => {
      const rede = fetch(req).then(r => { c.put(req, r.clone()); return r; }).catch(() => hit);
      return hit || rede;
    })));
    return;
  }
  // jogo e arquivos do site: rede primeiro, cópia guardada se estiver sem sinal
  // 7.1 (M4): sinal fraco = espera até 4 s e abre a cópia guardada; a versão nova continua baixando por trás (waitUntil) e abre na próxima vez
  const rede = fetch(req);
  e.waitUntil(rede.then(r => {
    if (r && r.ok) { const cp = r.clone(); return caches.open(CACHE).then(c => c.put(req, cp)); }
  }).catch(() => {}));
  const guardada = caches.match(req).then(h => h || (req.mode === 'navigate' ? caches.match('index.html') : undefined));
  e.respondWith(guardada.then(h => {
    const r = rede.catch(() => h || Response.error()); // 6.9 (S3): sem rede e sem cópia, erro de rede válido
    return h ? Promise.race([r, new Promise(ok => setTimeout(ok, 4000, h))]) : r;
  }));
});
