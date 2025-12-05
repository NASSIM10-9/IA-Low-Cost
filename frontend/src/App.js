import React, { useState, useEffect, useCallback, Suspense, lazy } from 'react';
import './App.css';
import ErrorBoundary from './components/ErrorBoundary';
import SkeletonLoader from './components/SkeletonLoader';
import SearchBar from './components/SearchBar';
import LanguageSelector from './components/LanguageSelector';
import OfflineIndicator from './components/OfflineIndicator';
import Footer from './components/Footer';
import { LanguageProvider } from './context/LanguageContext';
import { apiService } from './services/apiService';

// Lazy loading pour améliorer les performances
const ChatInterface = lazy(() => import('./components/ChatInterface'));
const ServiceList = lazy(() => import('./components/ServiceList'));

function App() {
  const [language, setLanguage] = useState('fr');
  const [isOnline, setIsOnline] = useState(navigator.onLine);
  const [connectionQuality, setConnectionQuality] = useState('good'); // 'good', 'slow', 'offline'
  const [services, setServices] = useState([]); // Toujours initialisé comme tableau vide
  const [servicesFromCache, setServicesFromCache] = useState(false);

  // Tester la qualité de la connexion
  const testConnectionQuality = useCallback(async () => {
    if (!navigator.onLine) {
      setConnectionQuality('offline');
      return;
    }

    try {
      const startTime = Date.now();
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 3000); // 3 secondes timeout

      await fetch('http://localhost:5000/api/health', {
        method: 'GET',
        signal: controller.signal,
        cache: 'no-cache'
      });

      clearTimeout(timeoutId);
      const duration = Date.now() - startTime;

      if (duration > 2000) {
        setConnectionQuality('slow');
      } else {
        setConnectionQuality('good');
      }
    } catch (error) {
      if (error.name === 'AbortError') {
        setConnectionQuality('slow');
      } else {
        setConnectionQuality('offline');
      }
    }
  }, []);

  const loadServices = useCallback(async () => {
    try {
      // Vérifier d'abord le cache
      const cached = localStorage.getItem('services_cache');
      const cacheTimestamp = localStorage.getItem('services_cache_timestamp');
      
      if (cached && cacheTimestamp) {
        const age = Date.now() - parseInt(cacheTimestamp, 10);
        // Utiliser le cache si moins de 24h
        if (age < 24 * 60 * 60 * 1000) {
          try {
            const parsed = JSON.parse(cached);
            setServices(Array.isArray(parsed) ? parsed : []);
            setServicesFromCache(true);
          } catch (e) {
            console.error('Erreur parsing cache:', e);
            setServices([]);
          }
          
          // Charger en arrière-plan pour mettre à jour
          if (navigator.onLine) {
            try {
              const data = await apiService.getServices(language);
              setServices(Array.isArray(data) ? data : []);
              setServicesFromCache(false);
            } catch (e) {
              // Garder le cache si erreur
              console.log('Mise à jour services échouée, utilisation du cache');
            }
          }
          return;
        }
      }

      // Charger depuis l'API
      const data = await apiService.getServices(language);
      // S'assurer que data est un tableau
      setServices(Array.isArray(data) ? data : []);
      setServicesFromCache(false);
    } catch (error) {
      console.error('Erreur chargement services:', error);
      // Charger depuis le cache local si disponible
      const cached = localStorage.getItem('services_cache');
      if (cached) {
        try {
          const parsed = JSON.parse(cached);
          setServices(Array.isArray(parsed) ? parsed : []);
          setServicesFromCache(true);
        } catch (e) {
          console.error('Erreur parsing cache:', e);
          setServices([]); // Tableau vide en cas d'erreur
        }
      } else {
        setServices([]); // Tableau vide si pas de cache
      }
    }
  }, [language]);

  useEffect(() => {
    // Précharger tous les services au démarrage pour garantir l'accès offline
    const preloadServices = async () => {
      try {
        await apiService.preloadAllServices();
        console.log('Services préchargés pour accès offline');
      } catch (error) {
        console.log('Préchargement échoué, utilisation du cache existant');
      }
    };

    // Écouter les changements de connexion
    const handleOnline = () => {
      setIsOnline(true);
      testConnectionQuality();
      // Précharger les services quand la connexion revient
      preloadServices();
    };
    
    const handleOffline = () => {
      setIsOnline(false);
      setConnectionQuality('offline');
    };

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    // Tester la qualité de connexion au démarrage
    testConnectionQuality();

    // Charger les services (utilise le cache si disponible)
    loadServices();

    // Précharger tous les services pour garantir l'accès offline
    preloadServices();

    // Tester périodiquement la qualité de connexion (toutes les 30 secondes)
    const qualityInterval = setInterval(testConnectionQuality, 30000);

    // Précharger périodiquement les services (toutes les heures)
    const preloadInterval = setInterval(preloadServices, 60 * 60 * 1000);

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
      clearInterval(qualityInterval);
      clearInterval(preloadInterval);
    };
  }, [language, loadServices, testConnectionQuality]);

  return (
    <ErrorBoundary language={language}>
      <LanguageProvider value={{ language, setLanguage }}>
        <div className="App" dir={language === 'ar' ? 'rtl' : 'ltr'}>
        <header className="App-header">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
            <div style={{ flex: 1, minWidth: '200px' }}>
              <h1>
                {language === 'fr' 
                  ? 'FST-UN — Services Numériques' 
                  : 'كلية العلوم والتقنيات — الخدمات الرقمية'}
              </h1>
              <p className="subtitle">
                {language === 'fr'
                  ? 'Faculté des Sciences et Techniques — Université de Nouakchott'
                  : 'كلية العلوم والتقنيات — جامعة نواكشوط'}
              </p>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <LanguageSelector />
              <OfflineIndicator 
                isOnline={isOnline} 
                connectionQuality={connectionQuality}
                language={language} 
              />
            </div>
          </div>
        </header>

        <main className="App-main">
          <div className="container">
            <div className="search-wrapper">
              <SearchBar 
                services={services}
                onResultSelect={(result) => {
                  // Scroll vers le service sélectionné ou ouvrir dans le chat
                  console.log('Résultat sélectionné:', result);
                }}
              />
            </div>
            
            <div className="chat-section">
              <Suspense fallback={<SkeletonLoader type="message" count={3} />}>
                <ChatInterface 
                  isOnline={isOnline} 
                  connectionQuality={connectionQuality}
                />
              </Suspense>
            </div>
            <div className="services-section">
              <Suspense fallback={<SkeletonLoader type="card" count={3} />}>
                <ServiceList 
                  services={services} 
                  fromCache={servicesFromCache}
                  connectionQuality={connectionQuality}
                />
              </Suspense>
            </div>
          </div>
        </main>

        <Footer />
        </div>
      </LanguageProvider>
    </ErrorBoundary>
  );
}

export default App;

