# Guide d'Extraction des Services Universitaires

## Méthode 1 : Ajout Manuel (Recommandé)

### Étape 1 : Lancer le script

```bash
cd backend
python extract_services.py
```

Ce script ajoute automatiquement 6 services universitaires typiques :
- Inscription en première année
- Réinscription
- Attestation de scolarité
- Relevé de notes
- Demande de bourse
- Demande de logement universitaire

### Étape 2 : Personnaliser les services

Éditez `extract_services.py` et modifiez la fonction `add_manual_university_services()` pour :
- Ajouter vos propres services
- Modifier les étapes et documents
- Ajouter les traductions en arabe

## Méthode 2 : Scraping du Site Web

### Étape 1 : Installer les dépendances

```bash
pip install beautifulsoup4 requests lxml
```

### Étape 2 : Configurer l'URL

Éditez `extract_services.py` et remplacez l'URL dans la fonction `scrape_university_website()` :

```python
url = "https://www.fst.univ-nkc.mr"  # Votre URL
```

### Étape 3 : Adapter le scraping

Le script utilise BeautifulSoup pour parser le HTML. Adaptez les sélecteurs selon la structure de votre site :

```python
# Exemple : chercher les services dans des divs avec classe "service"
service_sections = soup.find_all('div', class_='service')
```

### Étape 4 : Lancer le scraping

Décommentez la section de scraping dans `extract_services.py` et lancez :

```bash
python extract_services.py
```

## Méthode 3 : Ajout Direct dans la Base de Données

### Via SQL

```python
import sqlite3
import json

conn = sqlite3.connect('services.db')
c = conn.cursor()

service = {
    'category': 'votre_categorie',
    'title_fr': 'Titre en français',
    'title_ar': 'العنوان بالعربية',
    'description_fr': 'Description...',
    'description_ar': 'الوصف...',
    'steps_fr': json.dumps(['Étape 1', 'Étape 2']),
    'steps_ar': json.dumps(['الخطوة 1', 'الخطوة 2']),
    'documents_fr': json.dumps(['Document 1', 'Document 2']),
    'documents_ar': json.dumps(['الوثيقة 1', 'الوثيقة 2'])
}

c.execute('''INSERT INTO services 
             (category, title_fr, title_ar, description_fr, description_ar, 
              steps_fr, steps_ar, documents_fr, documents_ar)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
          (service['category'], service['title_fr'], service['title_ar'],
           service['description_fr'], service['description_ar'],
           service['steps_fr'], service['steps_ar'],
           service['documents_fr'], service['documents_ar']))

conn.commit()
conn.close()
```

## Vérification

Pour vérifier que les services ont été ajoutés :

```python
import sqlite3

conn = sqlite3.connect('services.db')
c = conn.cursor()
c.execute('SELECT title_fr, category FROM services WHERE category LIKE "%inscription%" OR category LIKE "%universite%"')
services = c.fetchall()
for s in services:
    print(s)
conn.close()
```

## Mise à Jour des Mots-Clés

Après avoir ajouté de nouveaux services, mettez à jour `ai_engine.py` :

1. Ajoutez les mots-clés dans `keywords_fr`
2. Ajoutez les traductions dans `keywords_ar_translit`

Exemple :
```python
'nouvelle_categorie': ['mot1', 'mot2', 'mot3']
```

## Conseils

- **Traductions** : Utilisez un traducteur fiable pour l'arabe
- **Étapes** : Soyez précis et clair
- **Documents** : Listez tous les documents nécessaires
- **Catégories** : Utilisez des noms de catégories cohérents
- **Test** : Testez chaque service après l'ajout

## Structure d'un Service

```python
{
    'category': 'nom_categorie',           # Identifiant unique
    'title_fr': 'Titre français',           # Titre du service
    'title_ar': 'العنوان بالعربية',         # Titre en arabe
    'description_fr': 'Description...',     # Description
    'description_ar': 'الوصف...',           # Description en arabe
    'steps_fr': json.dumps([...]),         # Liste des étapes (JSON)
    'steps_ar': json.dumps([...]),         # Étapes en arabe
    'documents_fr': json.dumps([...]),     # Documents requis
    'documents_ar': json.dumps([...])      # Documents en arabe
}
```

## Support

Pour toute question, consultez la documentation principale dans `docs/`.

