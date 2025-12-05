/**
 * Gestion IndexedDB pour stockage local robuste
 * Utilise idb pour une API simplifiée
 */
import { openDB } from 'idb';

const DB_NAME = 'services_publics_db';
const DB_VERSION = 1;
const STORES = {
  FAQ: 'faq',
  SERVICES: 'services',
  CACHE: 'cache',
  FORMS: 'forms',
  TICKETS: 'tickets',
  CONTACTS: 'contacts',
  PROCEDURES: 'procedures',
  SYNC_QUEUE: 'sync_queue' // File d'attente pour la synchronisation
};

let dbInstance = null;

/**
 * Initialise la base de données IndexedDB
 */
export async function initDB() {
  if (dbInstance) {
    return dbInstance;
  }

  try {
    dbInstance = await openDB(DB_NAME, DB_VERSION, {
      upgrade(db) {
        // Store FAQ
        if (!db.objectStoreNames.contains(STORES.FAQ)) {
          const faqStore = db.createObjectStore(STORES.FAQ, { keyPath: 'id' });
          faqStore.createIndex('tags', 'tags', { multiEntry: true });
          faqStore.createIndex('category', 'category');
          faqStore.createIndex('frequency', 'frequency');
        }

        // Store Services
        if (!db.objectStoreNames.contains(STORES.SERVICES)) {
          const servicesStore = db.createObjectStore(STORES.SERVICES, { keyPath: 'id' });
          servicesStore.createIndex('category', 'category');
        }

        // Store Cache
        if (!db.objectStoreNames.contains(STORES.CACHE)) {
          const cacheStore = db.createObjectStore(STORES.CACHE, { keyPath: 'key' });
          cacheStore.createIndex('timestamp', 'timestamp');
        }

        // Store Forms (formulaires sauvegardés)
        if (!db.objectStoreNames.contains(STORES.FORMS)) {
          db.createObjectStore(STORES.FORMS, { keyPath: 'id', autoIncrement: true });
        }

        // Store Tickets (demandes d'aide)
        if (!db.objectStoreNames.contains(STORES.TICKETS)) {
          db.createObjectStore(STORES.TICKETS, { keyPath: 'id', autoIncrement: true });
        }

        // Store Contacts (contacts utiles)
        if (!db.objectStoreNames.contains(STORES.CONTACTS)) {
          const contactsStore = db.createObjectStore(STORES.CONTACTS, { keyPath: 'id' });
          contactsStore.createIndex('category', 'category');
        }

        // Store Procedures (procédures administratives)
        if (!db.objectStoreNames.contains(STORES.PROCEDURES)) {
          const proceduresStore = db.createObjectStore(STORES.PROCEDURES, { keyPath: 'id' });
          proceduresStore.createIndex('category', 'category');
        }

        // Store Sync Queue (file d'attente pour synchronisation)
        if (!db.objectStoreNames.contains(STORES.SYNC_QUEUE)) {
          const syncStore = db.createObjectStore(STORES.SYNC_QUEUE, { keyPath: 'id', autoIncrement: true });
          syncStore.createIndex('type', 'type');
          syncStore.createIndex('status', 'status');
          syncStore.createIndex('timestamp', 'timestamp');
        }
      }
    });

    console.log('✅ IndexedDB initialisée');
    return dbInstance;
  } catch (error) {
    console.error('❌ Erreur initialisation IndexedDB:', error);
    throw error;
  }
}

/**
 * Sauvegarde la FAQ dans IndexedDB
 */
export async function saveFAQ(faqList) {
  const db = await initDB();
  const tx = db.transaction(STORES.FAQ, 'readwrite');
  
  // Vider le store existant
  await tx.store.clear();
  
  // Ajouter toutes les FAQ
  for (const faq of faqList) {
    await tx.store.put(faq);
  }
  
  await tx.done;
  console.log(`✅ ${faqList.length} FAQ sauvegardées dans IndexedDB`);
}

/**
 * Charge la FAQ depuis IndexedDB
 */
export async function loadFAQ() {
  try {
    const db = await initDB();
    const allFAQ = await db.getAll(STORES.FAQ);
    console.log(`✅ ${allFAQ.length} FAQ chargées depuis IndexedDB`);
    return allFAQ;
  } catch (error) {
    console.error('❌ Erreur chargement FAQ:', error);
    return [];
  }
}

/**
 * Sauvegarde les services dans IndexedDB
 */
export async function saveServices(services) {
  const db = await initDB();
  const tx = db.transaction(STORES.SERVICES, 'readwrite');
  
  await tx.store.clear();
  
  for (const service of services) {
    await tx.store.put(service);
  }
  
  await tx.done;
  console.log(`✅ ${services.length} services sauvegardés`);
}

/**
 * Charge les services depuis IndexedDB
 */
export async function loadServices() {
  try {
    const db = await initDB();
    return await db.getAll(STORES.SERVICES);
  } catch (error) {
    console.error('❌ Erreur chargement services:', error);
    return [];
  }
}

/**
 * Mise en cache générique
 */
export async function saveToCache(key, data, ttl = 7 * 24 * 60 * 60 * 1000) {
  const db = await initDB();
  await db.put(STORES.CACHE, {
    key,
    data,
    timestamp: Date.now(),
    ttl
  });
}

/**
 * Récupération depuis le cache
 */
export async function getFromCache(key) {
  try {
    const db = await initDB();
    const cached = await db.get(STORES.CACHE, key);
    
    if (!cached) return null;
    
    // Vérifier expiration
    if (Date.now() - cached.timestamp > cached.ttl) {
      await db.delete(STORES.CACHE, key);
      return null;
    }
    
    return cached.data;
  } catch (error) {
    console.error('❌ Erreur récupération cache:', error);
    return null;
  }
}

/**
 * Sauvegarde un formulaire
 */
export async function saveForm(formData) {
  const db = await initDB();
  return await db.add(STORES.FORMS, {
    ...formData,
    createdAt: Date.now()
  });
}

/**
 * Charge les formulaires sauvegardés
 */
export async function loadForms() {
  try {
    const db = await initDB();
    return await db.getAll(STORES.FORMS);
  } catch (error) {
    console.error('❌ Erreur chargement formulaires:', error);
    return [];
  }
}

/**
 * Sauvegarde un ticket (demande d'aide)
 */
export async function saveTicket(ticketData) {
  const db = await initDB();
  const ticket = {
    ...ticketData,
    status: 'pending',
    createdAt: Date.now()
  };
  const id = await db.add(STORES.TICKETS, ticket);
  return { ...ticket, id };
}

/**
 * Charge les tickets
 */
export async function loadTickets() {
  try {
    const db = await initDB();
    return await db.getAll(STORES.TICKETS);
  } catch (error) {
    console.error('❌ Erreur chargement tickets:', error);
    return [];
  }
}

/**
 * Nettoie le cache expiré
 */
export async function cleanExpiredCache() {
  try {
    const db = await initDB();
    const tx = db.transaction(STORES.CACHE, 'readwrite');
    const index = tx.store.index('timestamp');
    
    let cursor = await index.openCursor();
    const now = Date.now();
    let deleted = 0;
    
    while (cursor) {
      const cached = cursor.value;
      if (now - cached.timestamp > cached.ttl) {
        await cursor.delete();
        deleted++;
      }
      cursor = await cursor.continue();
    }
    
    await tx.done;
    if (deleted > 0) {
      console.log(`🧹 ${deleted} entrées de cache expirées supprimées`);
    }
  } catch (error) {
    console.error('❌ Erreur nettoyage cache:', error);
  }
}

/**
 * Sauvegarde les contacts utiles
 */
export async function saveContacts(contacts) {
  const db = await initDB();
  const tx = db.transaction(STORES.CONTACTS, 'readwrite');
  
  await tx.store.clear();
  
  for (const contact of contacts) {
    await tx.store.put(contact);
  }
  
  await tx.done;
  console.log(`✅ ${contacts.length} contacts sauvegardés`);
}

/**
 * Charge les contacts
 */
export async function loadContacts() {
  try {
    const db = await initDB();
    return await db.getAll(STORES.CONTACTS);
  } catch (error) {
    console.error('❌ Erreur chargement contacts:', error);
    return [];
  }
}

/**
 * Sauvegarde les procédures administratives
 */
export async function saveProcedures(procedures) {
  const db = await initDB();
  const tx = db.transaction(STORES.PROCEDURES, 'readwrite');
  
  await tx.store.clear();
  
  for (const procedure of procedures) {
    await tx.store.put(procedure);
  }
  
  await tx.done;
  console.log(`✅ ${procedures.length} procédures sauvegardées`);
}

/**
 * Charge les procédures
 */
export async function loadProcedures() {
  try {
    const db = await initDB();
    return await db.getAll(STORES.PROCEDURES);
  } catch (error) {
    console.error('❌ Erreur chargement procédures:', error);
    return [];
  }
}

/**
 * Ajoute un élément à la file de synchronisation
 */
export async function addToSyncQueue(item) {
  const db = await initDB();
  const syncItem = {
    ...item,
    status: 'pending',
    timestamp: Date.now(),
    retries: 0
  };
  const id = await db.add(STORES.SYNC_QUEUE, syncItem);
  return { ...syncItem, id };
}

/**
 * Récupère les éléments en attente de synchronisation
 */
export async function getPendingSyncItems() {
  try {
    const db = await initDB();
    const index = db.transaction(STORES.SYNC_QUEUE).store.index('status');
    return await index.getAll('pending');
  } catch (error) {
    console.error('❌ Erreur récupération file sync:', error);
    return [];
  }
}

/**
 * Marque un élément comme synchronisé
 */
export async function markSyncItemComplete(id) {
  const db = await initDB();
  const item = await db.get(STORES.SYNC_QUEUE, id);
  if (item) {
    item.status = 'completed';
    item.completedAt = Date.now();
    await db.put(STORES.SYNC_QUEUE, item);
  }
}

/**
 * Incrémente le nombre de tentatives pour un élément
 */
export async function incrementSyncRetries(id) {
  const db = await initDB();
  const item = await db.get(STORES.SYNC_QUEUE, id);
  if (item) {
    item.retries = (item.retries || 0) + 1;
    if (item.retries > 5) {
      item.status = 'failed';
    }
    await db.put(STORES.SYNC_QUEUE, item);
  }
}


