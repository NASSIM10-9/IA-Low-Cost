/**
 * Service API avec support offline et cache local amélioré
 * Fonctionne même avec connexion instable ou faible
 * Utilise IndexedDB pour stockage robuste + Fuse.js pour recherche fuzzy
 */
import { loadFAQ, saveTicket } from '../utils/db';
import { createSearch } from '../utils/search';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';
const CACHE_DURATION = 7 * 24 * 60 * 60 * 1000; // 7 jours
const MAX_CACHE_SIZE = 1000; // Maximum 1000 entrées en cache

class ApiService {
  constructor() {
    this.cache = new Map();
    this.queryCache = new Map(); // Cache spécial pour les requêtes IA
    this.initCache();
    this.preloadCommonQueries();
  }

  initCache() {
    // Charger le cache depuis localStorage
    try {
      const cached = localStorage.getItem('api_cache');
      if (cached) {
        const parsed = JSON.parse(cached);
        this.cache = new Map(parsed);
      }

      // Charger le cache des requêtes
      const queryCached = localStorage.getItem('query_cache');
      if (queryCached) {
        const parsed = JSON.parse(queryCached);
        this.queryCache = new Map(parsed);
      }
    } catch (e) {
      console.error('Erreur chargement cache:', e);
      this.cache = new Map();
      this.queryCache = new Map();
    }
  }

  saveCache() {
    try {
      // Limiter la taille du cache
      if (this.cache.size > MAX_CACHE_SIZE) {
        const entries = Array.from(this.cache.entries());
        entries.sort((a, b) => b[1].timestamp - a[1].timestamp);
        this.cache = new Map(entries.slice(0, MAX_CACHE_SIZE));
      }

      localStorage.setItem('api_cache', JSON.stringify(Array.from(this.cache.entries())));
      
      // Sauvegarder le cache des requêtes
      if (this.queryCache.size > MAX_CACHE_SIZE) {
        const entries = Array.from(this.queryCache.entries());
        entries.sort((a, b) => b[1].timestamp - a[1].timestamp);
        this.queryCache = new Map(entries.slice(0, MAX_CACHE_SIZE));
      }
      localStorage.setItem('query_cache', JSON.stringify(Array.from(this.queryCache.entries())));
    } catch (e) {
      console.error('Erreur sauvegarde cache:', e);
    }
  }

  // Recherche de similarité simple dans le cache
  findSimilarCachedQuery(query, language) {
    const queryLower = query.toLowerCase().trim();
    const queryWords = queryLower.split(/\s+/);
    
    let bestMatch = null;
    let bestScore = 0;
    
    for (const [key, value] of this.queryCache.entries()) {
      if (!key.includes(`_${language}`)) continue;
      
      const cachedQuery = key.replace(`query_`, '').replace(`_${language}`, '').toLowerCase();
      const cachedWords = cachedQuery.split(/\s+/);
      
      // Calcul de similarité simple (Jaccard)
      const intersection = queryWords.filter(w => cachedWords.includes(w)).length;
      const union = new Set([...queryWords, ...cachedWords]).size;
      let similarity = union > 0 ? intersection / union : 0;
      
      // Bonus pour correspondance exacte ou partielle
      if (cachedQuery.includes(queryLower) || queryLower.includes(cachedQuery)) {
        similarity += 0.3;
      }
      
      if (similarity > bestScore && similarity > 0.3) { // Seuil de 30%
        bestScore = similarity;
        bestMatch = value.data;
      }
    }
    
    return bestMatch;
  }

  async request(endpoint, options = {}, useCache = true) {
    const cacheKey = `${endpoint}_${JSON.stringify(options)}`;
    
    // Vérifier le cache EN PREMIER (offline-first pour connexion faible)
    if (useCache && this.cache.has(cacheKey)) {
      const cached = this.cache.get(cacheKey);
      // Cache valide pendant la durée définie
      if (Date.now() - cached.timestamp < CACHE_DURATION) {
        // Retourner immédiatement depuis le cache
        // Mettre à jour en arrière-plan si en ligne
        if (navigator.onLine) {
          this.updateCacheInBackground(endpoint, options, cacheKey);
        }
        return cached.data;
      }
    }

    // Si pas de cache valide, essayer le réseau avec timeout réduit pour connexion faible
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 5000); // 5 secondes timeout (réduit pour connexion faible)

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        }
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Mettre en cache
      if (useCache) {
        this.cache.set(cacheKey, {
          data,
          timestamp: Date.now()
        });
        this.saveCache();
      }

      return data;
    } catch (error) {
      clearTimeout(timeoutId);
      console.warn('Erreur API (connexion faible?):', error.message);
      
      // En cas d'erreur, essayer le cache même expiré (offline-first)
      if (this.cache.has(cacheKey)) {
        console.log('Utilisation du cache en cas d\'erreur réseau');
        return this.cache.get(cacheKey).data;
      }
      
      // Dernière tentative : chercher dans le cache localStorage
      if (endpoint.includes('/services')) {
        const cached = localStorage.getItem('services_cache');
        if (cached) {
          console.log('Utilisation du cache localStorage pour services');
          return JSON.parse(cached);
        }
      }
      
      throw error;
    }
  }

  // Mettre à jour le cache en arrière-plan sans bloquer
  async updateCacheInBackground(endpoint, options, cacheKey) {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        }
      });

      if (response.ok) {
        const data = await response.json();
        this.cache.set(cacheKey, {
          data,
          timestamp: Date.now()
        });
        this.saveCache();
      }
    } catch (error) {
      // Ignorer silencieusement les erreurs de mise à jour en arrière-plan
    }
  }

  async query(text, language, isOnline) {
    const queryKey = `query_${text}_${language}`;
    
    // Toujours vérifier le cache d'abord (même en ligne)
    if (this.queryCache.has(queryKey)) {
      const cached = this.queryCache.get(queryKey);
      if (Date.now() - cached.timestamp < CACHE_DURATION) {
        console.log('Réponse depuis le cache');
        return cached.data;
      }
    }

    // Si offline ou connexion faible, chercher une requête similaire
    if (!isOnline) {
      const similar = this.findSimilarCachedQuery(text, language);
      if (similar) {
        console.log('Réponse similaire trouvée dans le cache');
        return similar;
      }
      
      // Réponse par défaut en mode offline
      return {
        type: 'general',
        answer: language === 'fr'
          ? 'Mode hors-ligne. Certaines fonctionnalités sont limitées. Veuillez vous reconnecter pour une assistance complète.'
          : 'وضع عدم الاتصال. بعض الوظائف محدودة. يرجى إعادة الاتصال للحصول على مساعدة كاملة.'
      };
    }

    // Essayer la requête réseau avec gestion d'erreur
    try {
      const data = await this.request('/query', {
        method: 'POST',
        body: JSON.stringify({ query: text, language })
      }, true);

      // Mettre en cache la réponse
      this.queryCache.set(queryKey, {
        data,
        timestamp: Date.now()
      });
      this.saveCache();

      return data;
    } catch (error) {
      // Si la requête échoue, chercher une requête similaire
      console.warn('Erreur réseau, recherche dans le cache similaire...');
      const similar = this.findSimilarCachedQuery(text, language);
      if (similar) {
        console.log('Réponse similaire trouvée après erreur réseau');
        return similar;
      }
      
      // Dernière tentative : réponse par défaut
      return {
        type: 'general',
        answer: language === 'fr'
          ? 'Connexion instable détectée. Veuillez réessayer ou vérifier votre connexion internet.'
          : 'تم اكتشاف اتصال غير مستقر. يرجى المحاولة مرة أخرى أو التحقق من اتصال الإنترنت.'
      };
    }
  }

  async getServices(language) {
    try {
      const data = await this.request(`/services?lang=${language}`, {}, true);
      
      // Sauvegarder dans localStorage pour mode offline
      localStorage.setItem('services_cache', JSON.stringify(data));
      localStorage.setItem('services_cache_timestamp', Date.now().toString());
      
      return data;
    } catch (error) {
      // En cas d'erreur, utiliser le cache
      const cached = localStorage.getItem('services_cache');
      if (cached) {
        console.log('Utilisation du cache des services');
        return JSON.parse(cached);
      }
      throw error;
    }
  }

  async getFAQ(language, category = null) {
    try {
      const url = category 
        ? `/faq?lang=${language}&category=${category}`
        : `/faq?lang=${language}`;
      return await this.request(url, {}, true);
    } catch (error) {
      // En cas d'erreur, retourner un tableau vide
      console.warn('Impossible de charger les FAQ, utilisation du cache');
      return [];
    }
  }

  async getSuggestions(language, limit = 5) {
    try {
      return await this.request(`/suggestions?lang=${language}&limit=${limit}`, {}, true);
    } catch (error) {
      console.warn('Impossible de charger les suggestions');
      return [];
    }
  }

  // Précharger les requêtes fréquentes et tous les services
  async preloadCommonQueries() {
    const commonQueries = [
      { text: 'inscription', lang: 'fr' },
      { text: 'certificat de scolarité', lang: 'fr' },
      { text: 'relevé de notes', lang: 'fr' },
      { text: 'calendrier', lang: 'fr' },
      { text: 'tasjil', lang: 'ar' },
      { text: 'shahada tasjil', lang: 'ar' }
    ];

    // Précharger tous les services pour garantir l'accès offline
    try {
      await this.preloadAllServices();
    } catch (e) {
      console.log('Préchargement services échoué, utilisation du cache existant');
    }

    // Les précharger en arrière-plan si en ligne
    if (navigator.onLine) {
      setTimeout(() => {
        commonQueries.forEach(({ text, lang }) => {
          this.query(text, lang, true).catch(() => {
            // Ignorer les erreurs silencieusement
          });
        });
      }, 2000); // Attendre 2 secondes après le chargement
    }
  }

  // Précharger tous les services pour garantir l'accès offline
  async preloadAllServices() {
    // Vérifier si les services sont déjà en cache
    const cached = localStorage.getItem('services_cache');
    const cacheTimestamp = localStorage.getItem('services_cache_timestamp');
    
    if (cached && cacheTimestamp) {
      const age = Date.now() - parseInt(cacheTimestamp, 10);
      // Si le cache est récent (< 24h), ne pas recharger
      if (age < 24 * 60 * 60 * 1000) {
        return JSON.parse(cached);
      }
    }

    // Charger tous les services en français et arabe
    try {
      const [servicesFr, servicesAr] = await Promise.all([
        this.getServices('fr'),
        this.getServices('ar')
      ]);
      
      // Précharger les FAQ aussi
      await Promise.all([
        this.getFAQ('fr'),
        this.getFAQ('ar')
      ]);

      return { fr: servicesFr, ar: servicesAr };
    } catch (error) {
      // En cas d'erreur, retourner le cache existant
      if (cached) {
        return JSON.parse(cached);
      }
      throw error;
    }
  }

  /**
   * Crée un ticket de demande d'aide humaine
   */
  async createTicket(ticketData) {
    try {
      const response = await this.request('/ticket', {
        method: 'POST',
        body: JSON.stringify(ticketData)
      }, false); // Ne pas mettre en cache les tickets
      
      // Sauvegarder aussi localement pour mode offline
      await saveTicket(ticketData);
      
      return response;
    } catch (error) {
      // En mode offline, sauvegarder localement et ajouter à la file de synchronisation
      await saveTicket(ticketData);
      
      // Ajouter à la file de synchronisation
      const { addToSyncQueue } = await import('../utils/db');
      await addToSyncQueue({
        type: 'ticket',
        data: ticketData
      });
      
      return {
        success: true,
        message: ticketData.language === 'fr' 
          ? 'Votre demande a été sauvegardée localement. Elle sera envoyée dès la reconnexion.'
          : 'تم حفظ طلبك محلياً. سيتم إرساله عند إعادة الاتصال.',
        offline: true
      };
    }
  }

  /**
   * Récupère un formulaire guidé par son ID
   */
  async getForm(formId, language = 'fr') {
    try {
      return await this.request(`/forms/${formId}?lang=${language}`, {}, true);
    } catch (error) {
      console.warn('Impossible de charger le formulaire');
      // Retourner un formulaire par défaut
      return {
        id: formId,
        title: language === 'fr' ? 'Formulaire de demande' : 'نموذج الطلب',
        description: language === 'fr' 
          ? 'Remplissez ce formulaire pour faire votre demande.'
          : 'املأ هذا النموذج لتقديم طلبك.',
        fields: [],
        steps: []
      };
    }
  }

  /**
   * Recherche fuzzy dans les FAQ
   */
  async searchFAQ(query, language = 'fr', limit = 10) {
    if (!query || !query.trim()) {
      return [];
    }
    
    try {
      return await this.request(`/faq/search?q=${encodeURIComponent(query)}&lang=${language}&limit=${limit}`, {}, true);
    } catch (error) {
      console.warn('Erreur recherche FAQ:', error);
      // En cas d'erreur, utiliser la recherche locale avec Fuse.js si disponible
      try {
        const faqList = await loadFAQ();
        if (faqList && faqList.length > 0) {
          const search = createSearch(faqList);
          return search(query, language).slice(0, limit);
        }
      } catch (e) {
        console.warn('Recherche locale échouée:', e);
      }
      return [];
    }
  }

  // Nettoyer le cache ancien
  cleanOldCache() {
    const now = Date.now();
    let cleaned = false;

    for (const [key, value] of this.cache.entries()) {
      if (now - value.timestamp > CACHE_DURATION) {
        this.cache.delete(key);
        cleaned = true;
      }
    }

    for (const [key, value] of this.queryCache.entries()) {
      if (now - value.timestamp > CACHE_DURATION) {
        this.queryCache.delete(key);
        cleaned = true;
      }
    }

    if (cleaned) {
      this.saveCache();
    }
  }
}

export const apiService = new ApiService();

// Nettoyer le cache ancien au démarrage
apiService.cleanOldCache();

