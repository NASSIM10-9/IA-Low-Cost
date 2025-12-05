# 🎓 Guide Rapide - Extraction des Services FST-UN

## 🚀 Démarrage Rapide

### Option 1 : Ajout Automatique (Recommandé)

Le script ajoute automatiquement 6 services universitaires typiques :

```bash
cd backend
python extract_services.py
```

**Services ajoutés :**
- ✅ Inscription en première année
- ✅ Réinscription
- ✅ Attestation de scolarité
- ✅ Relevé de notes
- ✅ Demande de bourse
- ✅ Demande de logement universitaire

### Option 2 : Personnaliser les Services

1. Ouvrez `backend/extract_services.py`
2. Modifiez la fonction `add_manual_university_services()`
3. Ajoutez vos propres services avec les vraies informations de FST-UN
4. Relancez le script

### Option 3 : Scraper le Site Web

Si le site de FST-UN a une page de services :

1. Installez les dépendances :
   ```bash
   pip install beautifulsoup4 requests lxml
   ```

2. Modifiez `extract_services.py` :
   - Décommentez la section scraping
   - Remplacez l'URL par celle du site FST-UN
   - Adaptez les sélecteurs HTML si nécessaire

3. Lancez :
   ```bash
   python extract_services.py
   ```

## 📝 Exemple d'Ajout Manuel

Pour ajouter un nouveau service, modifiez `extract_services.py` :

```python
{
    'category': 'transfert',
    'title_fr': 'Transfert de filière',
    'title_ar': 'نقل التخصص',
    'description_fr': 'Demande de changement de filière',
    'description_ar': 'طلب تغيير التخصص',
    'steps_fr': json.dumps([
        'Remplir le formulaire de transfert',
        'Fournir le relevé de notes',
        'Déposer au secrétariat',
        'Attendre la réponse'
    ]),
    'steps_ar': json.dumps([
        'ملء استمارة النقل',
        'تقديم كشف النقاط',
        'الإيداع في السكرتارية',
        'انتظار الرد'
    ]),
    'documents_fr': json.dumps([
        'Relevé de notes',
        'Lettre de motivation',
        'Copie carte d\'étudiant'
    ]),
    'documents_ar': json.dumps([
        'كشف النقاط',
        'رسالة الدافع',
        'نسخة بطاقة الطالب'
    ])
}
```

## ✅ Vérification

Après l'extraction, testez l'application :

1. Lancez le backend : `python backend/app.py`
2. Lancez le frontend : `cd frontend && npm start`
3. Testez une question : "Comment s'inscrire en première année ?"

## 🔧 Mise à Jour des Mots-Clés

Les mots-clés ont déjà été mis à jour dans `ai_engine.py` pour reconnaître :
- Inscription, réinscription
- Attestation, scolarité
- Relevé, notes, bulletin
- Bourse, aide financière
- Logement, résidence

Si vous ajoutez de nouvelles catégories, n'oubliez pas de mettre à jour les mots-clés !

## 📚 Documentation Complète

Voir `backend/README_EXTRACTION.md` pour plus de détails.

## 💡 Conseils

- **Traductions** : Utilisez Google Translate ou un traducteur professionnel pour l'arabe
- **Précision** : Vérifiez les étapes et documents avec le secrétariat de FST-UN
- **Test** : Testez chaque service après l'ajout
- **Backup** : Faites une copie de `services.db` avant de modifier

## 🆘 Problèmes Courants

**Erreur "Module not found"** :
```bash
pip install -r requirements.txt
```

**Services non reconnus** :
- Vérifiez que les mots-clés sont dans `ai_engine.py`
- Vérifiez la catégorie du service

**Traductions manquantes** :
- Ajoutez les traductions en arabe dans `extract_services.py`

