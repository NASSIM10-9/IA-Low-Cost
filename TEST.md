# Guide de Test

## Tests Rapides

### 1. Test Backend

```bash
cd backend
python app.py
```

Dans un autre terminal :
```bash
# Test santé
curl http://localhost:5000/api/health

# Test requête
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Comment obtenir une carte d\'identité ?", "language": "fr"}'
```

### 2. Test Frontend

```bash
cd frontend
npm start
```

Ouvrir `http://localhost:3000` et tester :
- [ ] Changement de langue (français/arabe)
- [ ] Chat fonctionne
- [ ] Liste des services s'affiche
- [ ] Réponses correctes

### 3. Test Mode Offline

1. Ouvrir les DevTools (F12)
2. Aller dans "Application" > "Service Workers"
3. Cocher "Offline"
4. Tester :
   - [ ] L'application continue de fonctionner
   - [ ] L'indicateur "Mode hors-ligne" s'affiche
   - [ ] Les données en cache sont utilisées

### 4. Test Bilingue

- [ ] Interface en français fonctionne
- [ ] Interface en arabe fonctionne (RTL)
- [ ] Les réponses sont dans la bonne langue
- [ ] Les services s'affichent dans la bonne langue

## Scénarios de Test

### Scénario 1 : Demande de carte d'identité
1. Taper : "Comment obtenir une carte d'identité ?"
2. Vérifier : Réponse avec étapes et documents

### Scénario 2 : Question en arabe
1. Changer la langue en arabe
2. Taper : "كيف أحصل على بطاقة هوية؟"
3. Vérifier : Réponse en arabe

### Scénario 3 : Mode offline
1. Activer le mode offline
2. Poser une question déjà posée
3. Vérifier : Réponse depuis le cache

### Scénario 4 : Nouvelle question offline
1. Activer le mode offline
2. Poser une nouvelle question
3. Vérifier : Message "Mode offline limité"

## Tests de Performance

- Temps de réponse < 100ms (online)
- Temps de réponse < 10ms (cache)
- Pas de lag dans l'interface
- Chargement initial < 2s

## Tests de Compatibilité

Tester sur :
- [ ] Chrome/Edge
- [ ] Firefox
- [ ] Safari
- [ ] Mobile (Chrome Mobile)

