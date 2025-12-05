# Notice d'Installation

## Prérequis

### Backend
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Frontend
- Node.js 16.0 ou supérieur
- npm ou yarn

## Installation étape par étape

### 1. Cloner le dépôt

```bash
git clone <url-du-depot>
cd nuit_info
```

### 2. Installation du Backend

```bash
cd backend
pip install -r requirements.txt
```

**Note** : Il est recommandé d'utiliser un environnement virtuel :

```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Initialisation de la base de données

La base de données SQLite sera créée automatiquement au premier lancement du serveur.

### 4. Lancer le serveur backend

```bash
python app.py
```

Le serveur sera accessible sur `http://localhost:5000`

### 5. Installation du Frontend

Ouvrir un nouveau terminal :

```bash
cd frontend
npm install
```

### 6. Configuration (optionnel)

Créer un fichier `.env` dans le dossier `frontend/` si vous voulez changer l'URL de l'API :

```
REACT_APP_API_URL=http://localhost:5000/api
```

### 7. Lancer l'application frontend

```bash
npm start
```

L'application sera accessible sur `http://localhost:3000`

## Vérification de l'installation

1. Ouvrir `http://localhost:3000` dans votre navigateur
2. Vérifier que l'interface s'affiche correctement
3. Tester le changement de langue (français/arabe)
4. Poser une question dans le chat pour vérifier la connexion avec le backend

## Mode Offline

L'application fonctionne en mode offline grâce au Service Worker. Pour tester :

1. Ouvrir les outils de développement (F12)
2. Aller dans l'onglet "Application" > "Service Workers"
3. Cocher "Offline" pour simuler une connexion coupée
4. L'application devrait continuer à fonctionner avec les données en cache

## Dépannage

### Erreur "Module not found"
- Vérifier que toutes les dépendances sont installées
- Relancer `pip install -r requirements.txt` ou `npm install`

### Erreur de connexion API
- Vérifier que le backend est bien lancé sur le port 5000
- Vérifier les CORS dans `backend/app.py`

### Service Worker ne fonctionne pas
- Vérifier que vous êtes en HTTPS ou en localhost
- Vider le cache du navigateur
- Réenregistrer le Service Worker depuis les outils de développement

## Production

### Build du frontend

```bash
cd frontend
npm run build
```

Les fichiers optimisés seront dans le dossier `frontend/build/`

### Déploiement

Le backend peut être déployé sur n'importe quel serveur Python (Heroku, Railway, etc.)
Le frontend peut être déployé sur Netlify, Vercel, ou tout hébergeur statique.

