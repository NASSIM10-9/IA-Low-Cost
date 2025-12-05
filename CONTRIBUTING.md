# Guide de Contribution

## Structure du Projet

```
nuit_info/
├── backend/          # API Flask
│   ├── app.py
│   ├── ai_engine.py
│   └── requirements.txt
├── frontend/         # Application React
│   ├── src/
│   └── public/
├── docs/            # Documentation
└── scripts/         # Scripts utilitaires
```

## Ajout d'un Nouveau Service

1. Modifier `backend/app.py` dans la fonction `insert_initial_data()`
2. Ajouter les mots-clés dans `backend/ai_engine.py` dans `keywords_fr` et `keywords_ar_translit`

## Ajout d'une Nouvelle Langue

1. Ajouter les colonnes dans la base de données (table `services` et `faq`)
2. Modifier `backend/app.py` pour gérer la nouvelle langue
3. Ajouter le sélecteur dans `frontend/src/components/LanguageSelector.js`
4. Ajouter les traductions dans tous les composants

## Tests

Pour tester l'application :

1. Lancer le backend : `cd backend && python app.py`
2. Lancer le frontend : `cd frontend && npm start`
3. Tester le mode offline via les DevTools (F12 > Application > Service Workers)

## Format de Code

- Python : PEP 8
- JavaScript : ESLint (configuré par create-react-app)
- Utiliser des noms de variables descriptifs
- Commenter le code complexe

