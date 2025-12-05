/**
 * Service Worker pour le mode offline amélioré
 * Cache les ressources statiques et les réponses API
 * Fonctionne même avec connexion instable ou faible
 */
const CACHE_NAME = 'services-publics-v2';
const API_CACHE = 'api-cache-v2';
const CACHE_DURATION = 7 * 24 * 60 * 60 * 1000; // 7 jours

const urlsToCache = [
  '/',
  '/manifest.json',
  '/static/css/main.css',
  '/static/js/main.js',
  '/static/js/bundle.js',
  '/static/css/bundle.css'
];

// Installation
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('[SW] Cache ouvert:', CACHE_NAME);
        return cache.addAll(urlsToCache.map(url => new Request(url, { cache: 'reload' })));
      })
      .catch((err) => {
        console.error('[SW] Erreur installation cache:', err);
      })
  );
  self.skipWaiting(); // Activer immédiatement
});

// Activation
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME && cacheName !== API_CACHE) {
            console.log('[SW] Suppression ancien cache:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
  return self.clients.claim(); // Prendre le contrôle immédiatement
});

// Stratégie de cache : Network First avec fallback Cache
async function networkFirstWithCache(request) {
  try {
    // Essayer le réseau d'abord avec timeout
    const networkResponse = await Promise.race([
      fetch(request),
      new Promise((_, reject) => 
        setTimeout(() => reject(new Error('Timeout')), 5000) // 5 secondes timeout
      )
    ]);

    // Si succès, mettre en cache et retourner
    if (networkResponse && networkResponse.status === 200) {
      const responseToCache = networkResponse.clone();
      
      if (request.url.includes('/api/')) {
        caches.open(API_CACHE).then((cache) => {
          cache.put(request, responseToCache);
        });
      } else {
        caches.open(CACHE_NAME).then((cache) => {
          cache.put(request, responseToCache);
        });
      }
      
      return networkResponse;
    }
  } catch (error) {
    console.log('[SW] Erreur réseau, utilisation du cache:', error.message);
  }

  // Fallback: chercher dans le cache
  const cachedResponse = await caches.match(request);
  if (cachedResponse) {
    return cachedResponse;
  }

  // Si c'est une requête API et qu'on a un cache, retourner une réponse par défaut
  if (request.url.includes('/api/')) {
    return new Response(
      JSON.stringify({
        type: 'general',
        answer: 'Mode hors-ligne. Données depuis le cache.'
      }),
      {
        headers: { 'Content-Type': 'application/json' },
        status: 200
      }
    );
  }

  throw new Error('Pas de réponse disponible');
}

// Interception des requêtes
self.addEventListener('fetch', (event) => {
  const { request } = event;
  
  // Ignorer les requêtes non-GET et les requêtes vers d'autres origines (sauf API)
  if (request.method !== 'GET') {
    return;
  }

  // Pour les requêtes API, utiliser Network First avec Cache
  if (request.url.includes('/api/')) {
    event.respondWith(networkFirstWithCache(request));
    return;
  }

  // Pour les autres ressources (statiques), utiliser Cache First (offline-first)
  event.respondWith(
    caches.match(request)
      .then((cachedResponse) => {
        // Retourner depuis le cache si disponible (priorité au cache)
        if (cachedResponse) {
          // Mettre à jour en arrière-plan si en ligne (stale-while-revalidate)
          if (navigator.onLine) {
            fetch(request).then((networkResponse) => {
              if (networkResponse && networkResponse.status === 200) {
                const responseToCache = networkResponse.clone();
                caches.open(CACHE_NAME).then((cache) => {
                  cache.put(request, responseToCache);
                });
              }
            }).catch(() => {
              // Ignorer les erreurs de mise à jour en arrière-plan
            });
          }
          return cachedResponse;
        }

        // Si pas de cache, essayer le réseau
        if (navigator.onLine) {
          return fetch(request)
            .then((response) => {
              // Vérifier si la réponse est valide
              if (!response || response.status !== 200) {
                return response;
              }

              // Cloner la réponse pour le cache
              const responseToCache = response.clone();

              // Mettre en cache pour usage futur
              caches.open(CACHE_NAME).then((cache) => {
                cache.put(request, responseToCache);
              });

              return response;
            })
            .catch(() => {
              // En cas d'erreur réseau, retourner une réponse par défaut si c'est une page
              if (request.destination === 'document') {
                return caches.match('/');
              }
              throw new Error('Network error');
            });
        } else {
          // Mode offline complet - retourner une page par défaut si c'est une page
          if (request.destination === 'document') {
            return caches.match('/');
          }
          throw new Error('Offline');
        }
      })
  );
});

// Nettoyer le cache ancien périodiquement
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'CLEAN_CACHE') {
    caches.keys().then((cacheNames) => {
      cacheNames.forEach((cacheName) => {
        caches.open(cacheName).then((cache) => {
          cache.keys().then((keys) => {
            keys.forEach((request) => {
              cache.match(request).then((response) => {
                if (response) {
                  const dateHeader = response.headers.get('date');
                  if (dateHeader) {
                    const cacheDate = new Date(dateHeader).getTime();
                    if (Date.now() - cacheDate > CACHE_DURATION) {
                      cache.delete(request);
                    }
                  }
                }
              });
            });
          });
        });
      });
    });
  }
});

