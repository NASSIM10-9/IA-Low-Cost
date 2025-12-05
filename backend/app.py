"""
Backend Flask pour l'application IA Low-Cost
Services publics numériques - Défi 514
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import os
from ai_engine import AIEngine

app = Flask(__name__)
CORS(app)

# Initialisation de l'IA
ai_engine = AIEngine()

# Base de données SQLite
DB_PATH = 'services.db'

def init_db():
    """Initialise la base de données avec les services publics"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Table des services
    c.execute('''CREATE TABLE IF NOT EXISTS services
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  category TEXT,
                  title_fr TEXT,
                  title_ar TEXT,
                  description_fr TEXT,
                  description_ar TEXT,
                  steps_fr TEXT,
                  steps_ar TEXT,
                  documents_fr TEXT,
                  documents_ar TEXT)''')
    
    # Table des questions fréquentes (avec fréquence pour mini-modèle)
    c.execute('''CREATE TABLE IF NOT EXISTS faq
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question_fr TEXT,
                  question_ar TEXT,
                  answer_fr TEXT,
                  answer_ar TEXT,
                  category TEXT,
                  frequency INTEGER DEFAULT 0)''')
    
    # Migration : Ajouter la colonne frequency si elle n'existe pas
    try:
        c.execute('ALTER TABLE faq ADD COLUMN frequency INTEGER DEFAULT 0')
    except sqlite3.OperationalError:
        pass  # La colonne existe déjà
    
    # Table du cache
    c.execute('''CREATE TABLE IF NOT EXISTS cache
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  query TEXT,
                  response TEXT,
                  timestamp INTEGER)''')
    
    # Table des statistiques de questions (mini-modèle local)
    c.execute('''CREATE TABLE IF NOT EXISTS question_stats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question_pattern TEXT,
                  category TEXT,
                  frequency INTEGER DEFAULT 1,
                  last_asked INTEGER,
                  language TEXT)''')
    
    # Données initiales
    if c.execute('SELECT COUNT(*) FROM services').fetchone()[0] == 0:
        insert_initial_data(c)
    
    # Ajouter les questions fréquentes des étudiants si elles n'existent pas
    try:
        from add_student_questions import add_student_questions
        add_student_questions()
    except ImportError:
        pass  # Le script sera exécuté manuellement
    
    conn.commit()
    conn.close()

def insert_initial_data(c):
    """Insère les données initiales des services publics"""
    services = [
        {
            'category': 'identite',
            'title_fr': 'Carte d\'identité nationale',
            'title_ar': 'بطاقة الهوية الوطنية',
            'description_fr': 'Demande de carte d\'identité nationale',
            'description_ar': 'طلب بطاقة الهوية الوطنية',
            'steps_fr': json.dumps([
                'Remplir le formulaire de demande',
                'Fournir 2 photos d\'identité',
                'Présenter l\'acte de naissance',
                'Payer les frais administratifs'
            ]),
            'steps_ar': json.dumps([
                'ملء استمارة الطلب',
                'تقديم صورتين للهوية',
                'تقديم شهادة الميلاد',
                'دفع الرسوم الإدارية'
            ]),
            'documents_fr': json.dumps(['Acte de naissance', 'Photos d\'identité', 'Ancienne carte (si renouvellement)']),
            'documents_ar': json.dumps(['شهادة الميلاد', 'صور الهوية', 'البطاقة القديمة (في حالة التجديد)'])
        },
        {
            'category': 'passeport',
            'title_fr': 'Passeport',
            'title_ar': 'جواز السفر',
            'description_fr': 'Demande de passeport',
            'description_ar': 'طلب جواز السفر',
            'steps_fr': json.dumps([
                'Remplir le formulaire',
                'Fournir les documents requis',
                'Prendre rendez-vous',
                'Payer les frais'
            ]),
            'steps_ar': json.dumps([
                'ملء الاستمارة',
                'تقديم الوثائق المطلوبة',
                'حجز موعد',
                'دفع الرسوم'
            ]),
            'documents_fr': json.dumps(['Carte d\'identité', 'Photos', 'Justificatif de domicile']),
            'documents_ar': json.dumps(['بطاقة الهوية', 'الصور', 'إثبات العنوان'])
        },
        {
            'category': 'acte_naissance',
            'title_fr': 'Acte de naissance',
            'title_ar': 'شهادة الميلاد',
            'description_fr': 'Demande d\'extrait d\'acte de naissance',
            'description_ar': 'طلب شهادة الميلاد',
            'steps_fr': json.dumps([
                'Se rendre à la mairie',
                'Fournir les informations nécessaires',
                'Payer les frais',
                'Récupérer le document'
            ]),
            'steps_ar': json.dumps([
                'التوجه إلى البلدية',
                'تقديم المعلومات اللازمة',
                'دفع الرسوم',
                'استلام الوثيقة'
            ]),
            'documents_fr': json.dumps(['Carte d\'identité', 'Justificatif de lien de parenté']),
            'documents_ar': json.dumps(['بطاقة الهوية', 'إثبات صلة القرابة'])
        }
    ]
    
    for service in services:
        c.execute('''INSERT INTO services 
                     (category, title_fr, title_ar, description_fr, description_ar, 
                      steps_fr, steps_ar, documents_fr, documents_ar)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (service['category'], service['title_fr'], service['title_ar'],
                   service['description_fr'], service['description_ar'],
                   service['steps_fr'], service['steps_ar'],
                   service['documents_fr'], service['documents_ar']))
    
    # FAQ initiale
    faqs = [
        {
            'question_fr': 'Comment obtenir une carte d\'identité ?',
            'question_ar': 'كيف أحصل على بطاقة هوية؟',
            'answer_fr': 'Vous devez vous rendre à la mairie avec votre acte de naissance et 2 photos d\'identité.',
            'answer_ar': 'يجب التوجه إلى البلدية مع شهادة الميلاد وصورتين للهوية.',
            'category': 'identite'
        },
        {
            'question_fr': 'Quels documents sont nécessaires pour un passeport ?',
            'question_ar': 'ما هي الوثائق اللازمة لجواز السفر؟',
            'answer_fr': 'Carte d\'identité, photos d\'identité et justificatif de domicile.',
            'answer_ar': 'بطاقة الهوية وصور الهوية وإثبات العنوان.',
            'category': 'passeport'
        }
    ]
    
    for faq in faqs:
        c.execute('''INSERT INTO faq 
                     (question_fr, question_ar, answer_fr, answer_ar, category)
                     VALUES (?, ?, ?, ?, ?)''',
                  (faq['question_fr'], faq['question_ar'],
                   faq['answer_fr'], faq['answer_ar'], faq['category']))

@app.route('/api/health', methods=['GET'])
def health():
    """Endpoint de santé"""
    return jsonify({'status': 'ok'})

def update_question_frequency(query_text, language, category=None):
    """Met à jour la fréquence des questions pour le mini-modèle local"""
    import time
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Normaliser la requête pour le pattern
    query_pattern = query_text.lower().strip()
    
    # Chercher une FAQ similaire pour mettre à jour sa fréquence
    c.execute('SELECT id, question_fr, question_ar, category FROM faq')
    all_faqs = c.fetchall()
    
    query_words = set(query_pattern.split())
    best_faq_id = None
    best_similarity = 0
    
    for faq in all_faqs:
        faq_id, q_fr, q_ar, faq_cat = faq
        # Comparer avec les deux versions (FR et AR)
        for q in [q_fr, q_ar]:
            if not q:
                continue
            q_lower = q.lower()
            q_words = set(q_lower.split())
            
            # Similarité Jaccard
            intersection = len(query_words.intersection(q_words))
            union = len(query_words.union(q_words))
            similarity = intersection / union if union > 0 else 0
            
            if query_pattern in q_lower or q_lower in query_pattern:
                similarity += 0.3
            
            if similarity > best_similarity and similarity > 0.3:
                best_similarity = similarity
                best_faq_id = faq_id
                category = faq_cat or category
    
    # Mettre à jour la fréquence de la FAQ trouvée
    if best_faq_id:
        c.execute('UPDATE faq SET frequency = frequency + 1 WHERE id = ?', (best_faq_id,))
    
    # Mettre à jour ou créer une entrée dans question_stats
    c.execute('''SELECT id, frequency FROM question_stats 
                 WHERE question_pattern = ? AND language = ?''', 
              (query_pattern, language))
    existing = c.fetchone()
    
    if existing:
        c.execute('''UPDATE question_stats 
                     SET frequency = frequency + 1, last_asked = ?, category = ?
                     WHERE id = ?''',
                  (int(time.time()), category or 'general', existing[0]))
    else:
        c.execute('''INSERT INTO question_stats 
                     (question_pattern, category, frequency, last_asked, language)
                     VALUES (?, ?, 1, ?, ?)''',
                  (query_pattern, category or 'general', int(time.time()), language))
    
    conn.commit()
    conn.close()

@app.route('/api/query', methods=['POST'])
def query():
    """Endpoint principal pour les requêtes utilisateur avec cache amélioré"""
    data = request.json
    query_text = data.get('query', '').strip()
    language = data.get('language', 'fr')
    
    if not query_text:
        return jsonify({'type': 'general', 'answer': 'Veuillez poser une question.'}), 400
    
    # Vérifier le cache (avec recherche de similarité)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Recherche exacte d'abord
    c.execute('SELECT response, timestamp FROM cache WHERE query = ?', (query_text,))
    cached = c.fetchone()
    
    if cached:
        import time
        # Vérifier si le cache est encore valide (7 jours)
        cache_age = int(time.time()) - cached[1]
        if cache_age < 7 * 24 * 60 * 60:  # 7 jours
            # Mettre à jour la fréquence même pour les réponses en cache
            update_question_frequency(query_text, language)
            conn.close()
            return jsonify(json.loads(cached[0]))
    
    # Recherche de similarité dans le cache (requêtes similaires)
    c.execute('SELECT query, response, timestamp FROM cache')
    all_cached = c.fetchall()
    
    query_lower = query_text.lower()
    query_words = set(query_lower.split())
    
    best_match = None
    best_score = 0
    
    for cached_query, cached_response, cached_timestamp in all_cached:
        cached_lower = cached_query.lower()
        cached_words = set(cached_lower.split())
        
        # Calcul de similarité Jaccard simple
        intersection = len(query_words.intersection(cached_words))
        union = len(query_words.union(cached_words))
        similarity = intersection / union if union > 0 else 0
        
        # Bonus pour correspondance partielle
        if query_lower in cached_lower or cached_lower in query_lower:
            similarity += 0.2
        
        if similarity > best_score and similarity > 0.4:  # Seuil de 40%
            best_score = similarity
            best_match = json.loads(cached_response)
    
    if best_match:
        # Mettre à jour la fréquence même pour les réponses similaires
        update_question_frequency(query_text, language)
        conn.close()
        return jsonify(best_match)
    
    # Traitement par l'IA si pas de cache
    try:
        response = ai_engine.process_query(query_text, language)
        
        # Extraire la catégorie de la réponse pour mettre à jour la fréquence
        category = response.get('category') or response.get('type')
        
        # Mettre à jour la fréquence des questions
        update_question_frequency(query_text, language, category)
        
        # Mettre en cache
        import time
        c.execute('INSERT OR REPLACE INTO cache (query, response, timestamp) VALUES (?, ?, ?)',
                  (query_text, json.dumps(response), int(time.time())))
        conn.commit()
        conn.close()
        
        return jsonify(response)
    except Exception as e:
        conn.close()
        print(f"Erreur traitement IA: {e}")
        return jsonify({
            'type': 'general',
            'answer': 'Une erreur est survenue lors du traitement de votre question.'
        }), 500

@app.route('/api/services', methods=['GET'])
def get_services():
    """Récupère tous les services disponibles"""
    language = request.args.get('lang', 'fr')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM services')
    services = c.fetchall()
    conn.close()
    
    result = []
    for s in services:
        result.append({
            'id': s[0],
            'category': s[1],
            'title': s[2] if language == 'fr' else s[3],
            'description': s[4] if language == 'fr' else s[5],
            'steps': json.loads(s[6] if language == 'fr' else s[7]),
            'documents': json.loads(s[8] if language == 'fr' else s[9])
        })
    
    return jsonify(result)

@app.route('/api/faq', methods=['GET'])
def get_faq():
    """Récupère les questions fréquentes, triées par fréquence (mini-modèle local)"""
    language = request.args.get('lang', 'fr')
    category = request.args.get('category', None)
    limit = request.args.get('limit', 20)  # Limite par défaut
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    if category:
        c.execute('SELECT * FROM faq WHERE category = ? ORDER BY frequency DESC LIMIT ?', 
                  (category, int(limit)))
    else:
        c.execute('SELECT * FROM faq ORDER BY frequency DESC LIMIT ?', (int(limit),))
    
    faqs = c.fetchall()
    conn.close()
    
    result = []
    for f in faqs:
        result.append({
            'id': f[0],
            'question': f[1] if language == 'fr' else f[2],
            'answer': f[3] if language == 'fr' else f[4],
            'category': f[5] if len(f) > 5 else 'general',
            'frequency': f[6] if len(f) > 6 else 0
        })
    
    return jsonify(result)

@app.route('/api/suggestions', methods=['GET'])
def get_suggestions():
    """Récupère les questions suggérées basées sur le mini-modèle local (fréquence)"""
    language = request.args.get('lang', 'fr')
    limit = request.args.get('limit', 5)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Récupérer les questions les plus fréquentes
    c.execute('''SELECT question_fr, question_ar, category, frequency 
                 FROM faq 
                 ORDER BY frequency DESC 
                 LIMIT ?''', (int(limit),))
    
    suggestions = c.fetchall()
    conn.close()
    
    result = []
    for s in suggestions:
        result.append({
            'question': s[0] if language == 'fr' else s[1],
            'category': s[2] if len(s) > 2 else 'general',
            'frequency': s[3] if len(s) > 3 else 0
        })
    
    return jsonify(result)

@app.route('/api/ticket', methods=['POST'])
def create_ticket():
    """Endpoint pour créer un ticket de demande d'aide humaine (escalade)"""
    data = request.json
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()
    language = data.get('language', 'fr')
    
    if not message:
        return jsonify({
            'success': False,
            'message': 'Le message est requis.' if language == 'fr' else 'الرسالة مطلوبة.'
        }), 400
    
    # Enregistrer le ticket dans la base de données
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Créer la table tickets si elle n'existe pas
    c.execute('''CREATE TABLE IF NOT EXISTS tickets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  email TEXT,
                  subject TEXT,
                  message TEXT,
                  language TEXT,
                  status TEXT DEFAULT 'pending',
                  created_at INTEGER)''')
    
    import time
    c.execute('''INSERT INTO tickets 
                 (name, email, subject, message, language, created_at)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (name, email, subject, message, language, int(time.time())))
    
    conn.commit()
    conn.close()
    
    # En production, ici on enverrait un email ou créerait un ticket dans un système de ticketing
    # Pour l'instant, on retourne juste une confirmation
    
    return jsonify({
        'success': True,
        'message': 'Votre demande a été enregistrée. Nous vous répondrons bientôt.' if language == 'fr' 
                   else 'تم تسجيل طلبك. سنرد عليك قريباً.',
        'ticket_id': c.lastrowid if 'c' in locals() else None
    })

@app.route('/api/forms/<form_id>', methods=['GET'])
def get_form(form_id):
    """Récupère un formulaire guidé par son ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Créer la table forms si elle n'existe pas
    c.execute('''CREATE TABLE IF NOT EXISTS forms
                 (id TEXT PRIMARY KEY,
                  title_fr TEXT,
                  title_ar TEXT,
                  description_fr TEXT,
                  description_ar TEXT,
                  fields TEXT,
                  steps_fr TEXT,
                  steps_ar TEXT)''')
    
    language = request.args.get('lang', 'fr')
    
    c.execute('SELECT * FROM forms WHERE id = ?', (form_id,))
    form = c.fetchone()
    conn.close()
    
    if not form:
        # Retourner un formulaire par défaut basé sur le service
        # On peut créer des formulaires dynamiques basés sur les services
        return jsonify({
            'id': form_id,
            'title': 'Formulaire de demande' if language == 'fr' else 'نموذج الطلب',
            'description': 'Remplissez ce formulaire pour faire votre demande.' if language == 'fr' 
                          else 'املأ هذا النموذج لتقديم طلبك.',
            'fields': [],
            'steps': []
        })
    
    # form structure: (id, title_fr, title_ar, description_fr, description_ar, fields, steps_fr, steps_ar)
    return jsonify({
        'id': form[0],
        'title': form[1] if language == 'fr' else form[2],
        'description': form[3] if language == 'fr' else form[4],
        'fields': json.loads(form[5]) if form[5] else [],
        'steps': json.loads(form[6] if language == 'fr' else form[7]) if (form[6] or form[7]) else []
    })

@app.route('/api/faq/search', methods=['GET'])
def search_faq():
    """Recherche fuzzy dans les FAQ (équivalent Fuse.js côté serveur)"""
    query = request.args.get('q', '').strip()
    language = request.args.get('lang', 'fr')
    limit = int(request.args.get('limit', 10))
    
    if not query:
        return jsonify([])
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Récupérer toutes les FAQ
    c.execute('SELECT * FROM faq')
    all_faqs = c.fetchall()
    conn.close()
    
    # Recherche fuzzy simple (similarité Jaccard)
    query_lower = query.lower()
    query_words = set(query_lower.split())
    
    results = []
    for faq in all_faqs:
        faq_id, q_fr, q_ar, a_fr, a_ar, category, frequency = faq
        
        # Comparer avec question et réponse
        search_text = (q_fr or '') + ' ' + (q_ar or '') + ' ' + (a_fr or '') + ' ' + (a_ar or '')
        search_lower = search_text.lower()
        search_words = set(search_lower.split())
        
        # Similarité Jaccard
        intersection = len(query_words.intersection(search_words))
        union = len(query_words.union(search_words))
        similarity = intersection / union if union > 0 else 0
        
        # Bonus pour correspondance exacte
        if query_lower in search_lower:
            similarity += 0.2
        
        if similarity > 0.2:  # Seuil de 20%
            results.append({
                'id': faq_id,
                'question': q_fr if language == 'fr' else q_ar,
                'answer': a_fr if language == 'fr' else a_ar,
                'category': category or 'general',
                'frequency': frequency or 0,
                'score': similarity
            })
    
    # Trier par score décroissant puis par fréquence
    results.sort(key=lambda x: (x['score'], x['frequency']), reverse=True)
    
    return jsonify(results[:limit])

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)

