# Documentation Technique

## Architecture Générale

L'application est composée de deux parties principales :

1. **Backend** : API REST en Python (Flask) avec moteur IA léger
2. **Frontend** : Application React avec support offline (PWA)

## Backend

### Structure

```
backend/
├── app.py              # Application Flask principale
├── ai_engine.py        # Moteur IA low-cost
├── requirements.txt    # Dépendances Python
└── services.db         # Base de données SQLite (générée automatiquement)
```

### API Endpoints

#### `GET /api/health`
Vérifie l'état du serveur.

**Réponse :**
```json
{
  "status": "ok"
}
```

#### `POST /api/query`
Traite une requête utilisateur.

**Requête :**
```json
{
  "query": "Comment obtenir une carte d'identité ?",
  "language": "fr"
}
```

**Réponse :**
```json
{
  "type": "service",
  "category": "identite",
  "title": "Carte d'identité nationale",
  "description": "...",
  "steps": ["...", "..."],
  "documents": ["...", "..."]
}
```

#### `GET /api/services?lang=fr`
Récupère tous les services disponibles.

#### `GET /api/faq?lang=fr`
Récupère les questions fréquentes.

### Moteur IA Low-Cost

Le moteur IA (`ai_engine.py`) utilise une approche hybride :

1. **Détection de catégorie** : Correspondance de mots-clés
2. **Détection du type de question** : Patterns regex
3. **Recherche dans la base de données** : SQLite avec correspondance sémantique simple
4. **Cache** : Mise en cache des réponses pour améliorer les performances

**Pourquoi "Low-Cost" ?**
- Pas de modèle de deep learning lourd
- Pas de dépendance à des APIs externes payantes
- Fonctionne entièrement offline
- Faible consommation de ressources
- Temps de réponse rapide (< 100ms)

### Base de données

SQLite avec 3 tables principales :

- **services** : Informations sur les services publics
- **faq** : Questions fréquentes
- **cache** : Cache des requêtes pour améliorer les performances

## Frontend

### Structure

```
frontend/
├── public/
│   ├── index.html
│   └── service-worker.js    # Service Worker pour offline
├── src/
│   ├── components/          # Composants React
│   │   ├── ChatInterface.js
│   │   ├── ServiceList.js
│   │   ├── LanguageSelector.js
│   │   └── OfflineIndicator.js
│   ├── context/
│   │   └── LanguageContext.js
│   ├── services/
│   │   └── apiService.js   # Service API avec cache
│   ├── App.js
│   └── index.js
└── package.json
```

### Fonctionnalités

#### Support Bilingue
- Français et Arabe
- Support RTL (Right-to-Left) pour l'arabe
- Changement de langue en temps réel

#### Mode Offline
- **Service Worker** : Cache les ressources statiques
- **LocalStorage** : Stocke les données API en cache
- **Cache API** : Mise en cache des réponses avec expiration

#### Interface Chat
- Interface conversationnelle intuitive
- Affichage formaté des réponses (étapes, documents)
- Indicateur de chargement

#### Liste des Services
- Affichage de tous les services disponibles
- Détails complets (étapes, documents requis)

### Service Worker

Le Service Worker permet :
- Mise en cache des ressources statiques
- Mise en cache des réponses API
- Fonctionnement en mode offline
- Mise à jour automatique du cache

## Sécurité

- CORS configuré pour le développement
- Validation des entrées utilisateur
- Protection contre les injections SQL (utilisation de paramètres préparés)

## Performance

### Optimisations

1. **Cache multi-niveaux** :
   - Cache en mémoire (backend)
   - Cache localStorage (frontend)
   - Cache Service Worker

2. **Base de données légère** : SQLite pour un démarrage rapide

3. **Pas de dépendances lourdes** : Pas de modèles de deep learning

4. **Code optimisé** : React avec composants fonctionnels

## Extensibilité

### Ajouter un nouveau service

1. Ajouter une entrée dans la table `services` de la base de données
2. Ajouter les mots-clés correspondants dans `ai_engine.py`

### Ajouter une nouvelle langue

1. Ajouter les traductions dans la base de données
2. Ajouter les mots-clés dans `ai_engine.py`
3. Ajouter le sélecteur de langue dans `LanguageSelector.js`

### Améliorer l'IA

- Ajouter plus de patterns de questions
- Enrichir la base de connaissances
- Implémenter un système de scoring plus sophistiqué

## Technologies Utilisées

- **Backend** : Python 3.8+, Flask, SQLite
- **Frontend** : React 18, Service Worker API
- **IA** : Règles + correspondance sémantique simple
- **Cache** : LocalStorage, Service Worker Cache API

## Limitations

- L'IA est basée sur des règles, pas sur un modèle d'apprentissage
- Les réponses sont limitées aux données en base
- Le cache a une durée de vie limitée (1 heure)

## Améliorations Futures

- Intégration d'un modèle quantifié léger (TinyLlama, etc.)
- Support de plus de langues
- Amélioration de la compréhension du langage naturel
- Interface mobile native (React Native)

