/**
 * Service de synchronisation automatique
 * Synchronise les données en attente quand la connexion revient
 */
import { getPendingSyncItems, markSyncItemComplete, incrementSyncRetries } from '../utils/db';
import { apiService } from './apiService';

class SyncService {
  constructor() {
    this.isSyncing = false;
    this.syncInterval = null;
    this.init();
  }

  init() {
    // Écouter les événements de connexion
    window.addEventListener('online', () => {
      console.log('🌐 Connexion détectée, démarrage synchronisation...');
      this.sync();
    });

    // Synchroniser périodiquement (toutes les 5 minutes si en ligne)
    this.syncInterval = setInterval(() => {
      if (navigator.onLine && !this.isSyncing) {
        this.sync();
      }
    }, 5 * 60 * 1000); // 5 minutes

    // Synchroniser au démarrage si en ligne
    if (navigator.onLine) {
      setTimeout(() => this.sync(), 2000); // Attendre 2 secondes après le chargement
    }
  }

  async sync() {
    if (this.isSyncing || !navigator.onLine) {
      return;
    }

    this.isSyncing = true;
    console.log('🔄 Démarrage synchronisation...');

    try {
      const pendingItems = await getPendingSyncItems();
      
      if (pendingItems.length === 0) {
        console.log('✅ Aucun élément à synchroniser');
        this.isSyncing = false;
        return;
      }

      console.log(`📦 ${pendingItems.length} éléments à synchroniser`);

      for (const item of pendingItems) {
        try {
          await this.syncItem(item);
          await markSyncItemComplete(item.id);
          console.log(`✅ Élément ${item.id} synchronisé (${item.type})`);
        } catch (error) {
          console.error(`❌ Erreur synchronisation ${item.id}:`, error);
          await incrementSyncRetries(item.id);
        }
      }

      console.log('✅ Synchronisation terminée');
    } catch (error) {
      console.error('❌ Erreur lors de la synchronisation:', error);
    } finally {
      this.isSyncing = false;
    }
  }

  async syncItem(item) {
    switch (item.type) {
      case 'ticket':
        return await this.syncTicket(item.data);
      case 'form':
        return await this.syncForm(item.data);
      default:
        console.warn(`Type de synchronisation inconnu: ${item.type}`);
    }
  }

  async syncTicket(ticketData) {
    // Le ticket a déjà été sauvegardé localement, on l'envoie au serveur
    const response = await apiService.request('/ticket', {
      method: 'POST',
      body: JSON.stringify(ticketData)
    }, false);
    return response;
  }

  async syncForm(formData) {
    // Envoyer le formulaire au serveur
    // Pour l'instant, on peut juste logger ou envoyer à un endpoint dédié
    console.log('📝 Synchronisation formulaire:', formData);
    // TODO: Créer endpoint /api/forms/submit si nécessaire
    return { success: true };
  }

  destroy() {
    if (this.syncInterval) {
      clearInterval(this.syncInterval);
    }
  }
}

export const syncService = new SyncService();

