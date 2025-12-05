# Guide de Dépôt - Défi 514

## Contenu du Dépôt

Ce dépôt contient tous les éléments requis pour le défi 514 :

### ✅ Code Source
- `backend/` : API Flask avec moteur IA low-cost
- `frontend/` : Application React avec support offline

### ✅ Documentation
- `docs/INSTALLATION.md` : Notice d'installation
- `docs/DOCUMENTATION_TECHNIQUE.md` : Documentation technique complète
- `docs/ARCHITECTURE.md` : Architecture et justification IA Low-Cost
- `docs/DEMO_VIDEO.md` : Guide pour la vidéo de démonstration

### ✅ Fichiers de Configuration
- `README.md` : Vue d'ensemble du projet
- `LICENSE` : Licence MIT
- `.gitignore` : Fichiers à ignorer
- `requirements.txt` : Dépendances Python
- `package.json` : Dépendances Node.js

## Génération du PDF

Le document d'architecture est disponible en Markdown dans `docs/ARCHITECTURE.md`.

Pour générer le PDF :

### Option 1 : Pandoc (recommandé)
```bash
pandoc docs/ARCHITECTURE.md -o docs/ARCHITECTURE.pdf
```

### Option 2 : Script Python
```bash
python scripts/generate_pdf.py
```

### Option 3 : Convertisseur en ligne
- Utiliser un service comme [Markdown to PDF](https://www.markdowntopdf.com/)
- Uploader le fichier `docs/ARCHITECTURE.md`
- Télécharger le PDF généré

## Vidéo de Démonstration

Voir `docs/DEMO_VIDEO.md` pour le script et les conseils.

**Durée recommandée** : 2-3 minutes

**Points à couvrir** :
1. Interface bilingue (français/arabe)
2. Chat avec l'IA
3. Liste des services
4. Mode offline
5. Architecture et justification

## Structure Recommandée du Dépôt

```
nuit_info/
├── README.md
├── LICENSE
├── .gitignore
├── backend/
│   ├── app.py
│   ├── ai_engine.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── docs/
│   ├── INSTALLATION.md
│   ├── DOCUMENTATION_TECHNIQUE.md
│   ├── ARCHITECTURE.md
│   ├── ARCHITECTURE.pdf (à générer)
│   └── DEMO_VIDEO.md
└── scripts/
    └── generate_pdf.py
```

## Checklist Avant Remise

- [ ] Code source complet et fonctionnel
- [ ] Documentation technique complète
- [ ] Notice d'installation claire
- [ ] PDF d'architecture généré
- [ ] Vidéo de démonstration (2-3 min)
- [ ] README.md à jour
- [ ] Tous les fichiers nécessaires dans le dépôt
- [ ] Tests effectués (online et offline)
- [ ] Pas d'erreurs de compilation
- [ ] .gitignore configuré correctement

## Instructions de Déploiement

Voir `docs/INSTALLATION.md` pour les instructions détaillées.

### Résumé rapide :
1. Backend : `cd backend && pip install -r requirements.txt && python app.py`
2. Frontend : `cd frontend && npm install && npm start`

## Support

Pour toute question, consulter la documentation dans le dossier `docs/`.

