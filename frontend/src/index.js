import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';
import { preloadService } from './services/preloadService';
// Import syncService pour initialiser la synchronisation automatique
import './services/syncService';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

// Enregistrer le Service Worker pour le mode offline
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/service-worker.js')
      .then((registration) => {
        console.log('✅ Service Worker enregistré:', registration);
        
        // Précharger les données essentielles après l'enregistrement du SW
        preloadService.preloadAll();
      })
      .catch((error) => {
        console.log('❌ Erreur Service Worker:', error);
        // Précharger quand même si le SW échoue
        preloadService.preloadAll();
      });
  });
} else {
  // Si pas de Service Worker, précharger quand même
  preloadService.preloadAll();
}

// Initialiser le service de synchronisation
// (déjà fait dans le constructeur, mais on s'assure qu'il est chargé)
console.log('🔄 Service de synchronisation initialisé');

