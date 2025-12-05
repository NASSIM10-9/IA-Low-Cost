"""
Moteur IA Low-Cost amélioré avec techniques NLP légères
- TF-IDF pour similarité sémantique
- Stemming/Lemmatization
- Similarité de cosinus
- Système de scoring pondéré
Fonctionne entièrement offline - pas de modèle lourd
"""
import re
import sqlite3
import json
import math
from collections import Counter, defaultdict
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn non disponible, utilisation du mode basique")

class AIEngine:
    """Moteur IA léger avec NLP amélioré"""
    
    def __init__(self):
        self.db_path = 'services.db'
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.service_texts = []
        self.faq_texts = []
        self._init_tfidf()
        
        # Mots-clés pour catégorisation (français)
        self.keywords_fr = {
            'identite': ['carte', 'identité', 'identite', 'cni', 'nationale', 'national'],
            'passeport': ['passeport', 'passport', 'voyage', 'frontière'],
            'acte_naissance': ['naissance', 'acte', 'naissance', 'extrait', 'certificat'],
            'mariage': ['mariage', 'marier', 'union', 'célébration'],
            'divorce': ['divorce', 'séparation', 'dissolution'],
            'sante': ['santé', 'sante', 'médecin', 'medecin', 'hôpital', 'hopital'],
            'education': ['éducation', 'education', 'école', 'ecole', 'scolaire', 'étudiant'],
            'travail': ['travail', 'emploi', 'chômage', 'chomage', 'salaire'],
            # Services académiques FST-UN
            'programmes': ['programme', 'formation', 'licence', 'master', 'doctorat', 'catalogue', 'filière', 'spécialité', 'débouchés', 'admission'],
            'calendrier': ['calendrier', 'rentrée', 'examen', 'partiel', 'rattrapage', 'session', 'date', 'période'],
            'inscription': ['inscription', 'inscrire', 'pré-inscription', 'pre-inscription', 'nouveau', 'première année', 'premiere annee', 'bac', 'bachelier', 'nouvel étudiant'],
            'reinscription': ['réinscription', 'reinscription', 'réinscrire', 'reinscrire', 'frais', 'scolarité', 'scolarite'],
            'certificat_scolarite': ['certificat', 'scolarité', 'scolarite', 'attestation', 'attestation de scolarité'],
            'releve_notes': ['relevé', 'releve', 'notes', 'bulletin', 'résultats', 'resultats', 'moyenne', 'notes'],
            'attestation_reussite': ['attestation', 'réussite', 'reussite', 'succès', 'succes', 'diplôme', 'diplome'],
            'reorientation': ['réorientation', 'reorientation', 'changement', 'filière', 'filiere', 'transfert', 'orientation'],
            # Services étudiants
            'espace_etudiant': ['espace', 'étudiant', 'etudiant', 'intranet', 'messagerie', 'email', 'courriel', 'emploi du temps'],
            'bibliotheque': ['bibliothèque', 'bibliotheque', 'livre', 'prêt', 'pret', 'réservation', 'reservation', 'moodle', 'e-learning', 'elearning', 'catalogue'],
            'reservation_salles': ['réservation', 'reservation', 'salle', 'équipement', 'equipement', 'pc', 'laboratoire', 'labo', 'studio'],
            # Services administratifs
            'carte_etudiant': ['carte', 'étudiant', 'etudiant', 'badge', 'carte étudiante'],
            'demandes_administratives': ['demande', 'administratif', 'administrative', 'formulaire', 'dossier'],
            'stage_emploi': ['stage', 'emploi', 'job', 'cv', 'curriculum', 'convention', 'alumni', 'carrière', 'carriere'],
            'contacts_departements': ['contact', 'département', 'departement', 'organigramme', 'règlement', 'reglement', 'service'],
            # Services pédagogiques
            'espace_enseignant': ['enseignant', 'professeur', 'prof', 'enseignant', 'polycopié', 'polycopie', 'module'],
            'suivi_pedagogique': ['suivi', 'pédagogique', 'pedagogique', 'absence', 'absences', 'bulletin', 'suivi'],
            # Services extra-universitaires
            'vie_etudiante': ['vie', 'étudiante', 'etudiante', 'club', 'association', 'événement', 'evenement', 'activité', 'activite'],
            'logement_universitaire': ['logement', 'résidence', 'residence', 'cité', 'universitaire', 'hébergement', 'hebergement', 'chambre', 'salle'],
            'support_orientation': ['support', 'orientation', 'faq', 'guide', 'aide', 'assistance', 'contact'],
            # Services techniques
            'recuperation_mot_passe': ['mot de passe', 'password', 'oublié', 'oublie', 'récupération', 'recuperation', 'réinitialisation', 'reinitialisation'],
            'assistance_informatique': ['assistance', 'informatique', 'support', 'technique', 'compte', 'activation', 'problème', 'probleme'],
            'plateformes_numeriques': ['plateforme', 'moodle', 'teams', 'google', 'classroom', 'wifi', 'vpn', 'réseau', 'reseau', 'numérique', 'numerique']
        }
        
        # Mots-clés (arabe translittéré)
        self.keywords_ar_translit = {
            'identite': ['hawiya', 'hawiyya', 'bitaqa', 'bitaka'],
            'passeport': ['jawaz', 'safar', 'passport'],
            'acte_naissance': ['wilada', 'milad', 'shahada'],
            'mariage': ['zawaj', 'nikah'],
            'sante': ['sihha', 'tib', 'mustashfa'],
            'education': ['taalim', 'madrasa', 'jamia'],
            'travail': ['amal', 'wazifa', 'shughl'],
            # Services académiques FST-UN
            'programmes': ['barnamaj', 'takwin', 'ijaza', 'magistir', 'doktura', 'katalug', 'takhassus'],
            'calendrier': ['taqwim', 'awda', 'imtihan', 'juzi', 'istidrak', 'jalsa'],
            'inscription': ['tasjil', 'jadid', 'awwal', 'sanat', 'bac', 'qabla'],
            'reinscription': ['iadat', 'tasjil', 'marra', 'thaniya', 'rasm'],
            'certificat_scolarite': ['shahada', 'tasjil', 'tasjil', 'jamia'],
            'releve_notes': ['kashf', 'nukat', 'natija', 'darajat'],
            'attestation_reussite': ['shahada', 'najah', 'taqdir'],
            'reorientation': ['iadat', 'tawjih', 'taghyir', 'takhassus'],
            # Services étudiants
            'espace_etudiant': ['fada', 'talib', 'intranet', 'barid', 'jadwal'],
            'bibliotheque': ['maktaba', 'kitab', 'iara', 'hajz', 'moodle'],
            'reservation_salles': ['hajz', 'qaa', 'ajhiza', 'mukhtabar', 'istudiyu'],
            # Services administratifs
            'carte_etudiant': ['bitaqa', 'talib', 'badj'],
            'demandes_administratives': ['talab', 'idari', 'istimara', 'malaf'],
            'stage_emploi': ['tadrib', 'wazifa', 'cv', 'itafaq', 'kharijun'],
            'contacts_departements': ['ittisal', 'qism', 'haykal', 'nizam'],
            # Services pédagogiques
            'espace_enseignant': ['ustadh', 'mudarris', 'wahda', 'mukhtasar'],
            'suivi_pedagogique': ['mutaba', 'tarbawi', 'ghiyab', 'nashra'],
            # Services extra-universitaires
            'vie_etudiante': ['haya', 'talibiya', 'nadi', 'jamiya', 'hadath'],
            'logement_universitaire': ['sakan', 'qasr', 'jamia', 'ghurfa'],
            'support_orientation': ['daam', 'tawjih', 'asila', 'dalil', 'musaada'],
            # Services techniques
            'recuperation_mot_passe': ['kalima', 'murur', 'nisyan', 'istirdad', 'iadat'],
            'assistance_informatique': ['musaada', 'maalumat', 'hisab', 'tafaeil'],
            'plateformes_numeriques': ['minasa', 'moodle', 'teams', 'wifi', 'vpn', 'raqami']
        }
        
        # Patterns de questions améliorés
        self.question_patterns_fr = [
            (r'comment.*(obtenir|avoir|faire|demander|procéder)', 'how_to'),
            (r'quels?.*(documents?|papiers?|pièces?)', 'documents'),
            (r'où.*(aller|se rendre|adresse|localisation)', 'location'),
            (r'combien.*(coût|prix|frais|montant)', 'cost'),
            (r'combien.*(temps|délai|durée|période)', 'duration'),
            (r'quand.*(ouvert|disponible|horaires)', 'schedule'),
            (r'qui.*(contacter|appeler|écrire)', 'contact'),
            (r'pourquoi.*(nécessaire|besoin|requis)', 'why')
        ]
        
        self.question_patterns_ar = [
            (r'kayf.*(hassul|istilam|amal)', 'how_to'),
            (r'ay.*(wathaiq|asnad|awraq)', 'documents'),
            (r'ayn.*(dhahab|makan|mahal)', 'location'),
            (r'kam.*(thaman|siar|mablagh)', 'cost'),
            (r'kam.*(waqt|mudda|fatra)', 'duration'),
            (r'mata.*(maftuh|mawjud)', 'schedule'),
            (r'man.*(ittisal|ittasil)', 'contact')
        ]
        
        # Stop words simples (français)
        self.stop_words_fr = {
            'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'et', 'ou', 'à', 'pour', 'avec',
            'sur', 'dans', 'par', 'est', 'sont', 'être', 'avoir', 'faire', 'je', 'tu', 'il', 'elle',
            'nous', 'vous', 'ils', 'elles', 'ce', 'cette', 'ces', 'mon', 'ma', 'mes', 'ton', 'ta',
            'tes', 'son', 'sa', 'ses', 'notre', 'votre', 'leur', 'leurs', 'que', 'qui', 'quoi',
            'comment', 'pourquoi', 'où', 'quand', 'combien', 'quel', 'quelle', 'quels', 'quelles'
        }
        
        # Stop words (arabe translittéré)
        self.stop_words_ar = {
            'wa', 'fi', 'min', 'ila', 'ala', 'li', 'bi', 'ka', 'ma', 'la', 'an', 'in', 'alladhi',
            'allati', 'alladhina', 'huwa', 'hiya', 'hum', 'hunna', 'anta', 'anti', 'antum', 'antunna'
        }
    
    def _init_tfidf(self):
        """Initialise le système TF-IDF avec les données de la base"""
        global SKLEARN_AVAILABLE
        if not SKLEARN_AVAILABLE:
            return
        
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Charger les services
            c.execute('SELECT title_fr, description_fr, title_ar, description_ar FROM services')
            services = c.fetchall()
            
            # Charger les FAQ
            c.execute('SELECT question_fr, question_ar FROM faq')
            faqs = c.fetchall()
            
            conn.close()
            
            # Préparer les textes pour TF-IDF
            texts = []
            for service in services:
                text_fr = f"{service[0]} {service[1]}"
                text_ar = f"{service[2]} {service[3]}"
                texts.append(self._preprocess_text(text_fr))
                texts.append(self._preprocess_text(text_ar))
            
            for faq in faqs:
                texts.append(self._preprocess_text(faq[0]))
                texts.append(self._preprocess_text(faq[1]))
            
            if texts:
                self.service_texts = texts
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=500,
                    ngram_range=(1, 2),
                    stop_words=None,
                    lowercase=True
                )
                self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
        except Exception as e:
            print(f"Erreur initialisation TF-IDF: {e}")
            # Ne pas réassigner SKLEARN_AVAILABLE, juste désactiver TF-IDF pour cette instance
            self.tfidf_vectorizer = None
            self.tfidf_matrix = None
    
    def _preprocess_text(self, text):
        """Pré-traite le texte pour améliorer la correspondance"""
        if not text:
            return ""
        
        # Normalisation
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _stem_word(self, word):
        """Stemming simple (suffixes français courants)"""
        suffixes_fr = ['tion', 'sion', 'ment', 'ance', 'ence', 'ité', 'eur', 'euse', 'able', 'ible']
        for suffix in suffixes_fr:
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                return word[:-len(suffix)]
        return word
    
    def _calculate_tfidf_similarity(self, query, language='fr'):
        """Calcule la similarité TF-IDF entre la requête et les documents"""
        if not SKLEARN_AVAILABLE or self.tfidf_vectorizer is None:
            return None
        
        try:
            query_processed = self._preprocess_text(query)
            query_vector = self.tfidf_vectorizer.transform([query_processed])
            similarities = cosine_similarity(query_vector, self.tfidf_matrix)[0]
            
            # Retourner les indices triés par similarité
            sorted_indices = sorted(range(len(similarities)), key=lambda i: similarities[i], reverse=True)
            return [(idx, similarities[idx]) for idx in sorted_indices if similarities[idx] > 0.1]
        except Exception as e:
            print(f"Erreur TF-IDF: {e}")
            return None
    
    def _calculate_keyword_score(self, query, category, language):
        """Calcule un score basé sur les mots-clés avec pondération"""
        keywords = self.keywords_fr if language == 'fr' else self.keywords_ar_translit
        category_keywords = keywords.get(category, [])
        
        if not category_keywords:
            return 0
        
        query_words = set(self._preprocess_text(query).split())
        score = 0
        
        for keyword in category_keywords:
            keyword_stemmed = self._stem_word(keyword.lower())
            for word in query_words:
                word_stemmed = self._stem_word(word)
                # Correspondance exacte
                if keyword == word or keyword in word or word in keyword:
                    score += 2
                # Correspondance après stemming
                elif keyword_stemmed == word_stemmed:
                    score += 1.5
                # Correspondance partielle
                elif len(keyword) > 3 and (keyword[:4] in word or word[:4] in keyword):
                    score += 0.5
        
        return score
    
    def process_query(self, query, language='fr'):
        """Traite une requête utilisateur avec IA améliorée"""
        query_lower = query.lower().strip()
        
        # 1. Détection de catégorie améliorée (mots-clés + TF-IDF)
        category_scores = self._detect_category_advanced(query_lower, language)
        best_category = max(category_scores.items(), key=lambda x: x[1])[0] if category_scores else 'general'
        
        # 2. Détection du type de question
        question_type = self._detect_question_type(query_lower, language)
        
        # 3. Recherche avec TF-IDF si disponible
        if SKLEARN_AVAILABLE and self.tfidf_vectorizer is not None:
            tfidf_results = self._calculate_tfidf_similarity(query_lower, language)
        else:
            tfidf_results = None
        
        # 4. Récupération de la réponse
        response = self._get_response_advanced(
            best_category, question_type, language, query_lower, tfidf_results
        )
        
        return response
    
    def _detect_category_advanced(self, query, language):
        """Détection de catégorie améliorée avec scoring pondéré"""
        keywords = self.keywords_fr if language == 'fr' else self.keywords_ar_translit
        scores = {}
        
        for category in keywords.keys():
            # Score basé sur les mots-clés
            keyword_score = self._calculate_keyword_score(query, category, language)
            
            # Bonus pour les correspondances exactes
            category_keywords = keywords[category]
            exact_matches = sum(1 for kw in category_keywords if kw in query)
            exact_bonus = exact_matches * 1.5
            
            scores[category] = keyword_score + exact_bonus
        
        # Filtrer les scores trop faibles
        return {cat: score for cat, score in scores.items() if score > 0}
    
    def _detect_category(self, query, language):
        """Détecte la catégorie du service demandé (méthode de base)"""
        category_scores = self._detect_category_advanced(query, language)
        if category_scores:
            return max(category_scores.items(), key=lambda x: x[1])[0]
        return 'general'
    
    def _detect_question_type(self, query, language):
        """Détecte le type de question avec patterns améliorés"""
        patterns = self.question_patterns_fr if language == 'fr' else self.question_patterns_ar
        
        for pattern, q_type in patterns:
            if re.search(pattern, query, re.IGNORECASE):
                return q_type
        
        return 'general'
    
    def _get_response_advanced(self, category, question_type, language, query, tfidf_results=None):
        """Récupère la réponse avec recherche améliorée"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Chercher dans les services
        if category != 'general':
            c.execute('SELECT * FROM services WHERE category = ?', (category,))
            services = c.fetchall()
            
            if services:
                # Si plusieurs services, choisir le meilleur match
                best_service = None
                best_score = 0
                
                for service in services:
                    title_col = 2 if language == 'fr' else 3
                    desc_col = 4 if language == 'fr' else 5
                    service_text = f"{service[title_col]} {service[desc_col]}"
                    
                    # Score de similarité
                    score = self._calculate_text_similarity(query, service_text)
                    if score > best_score:
                        best_score = score
                        best_service = service
                
                if best_service:
                    title_col = 2 if language == 'fr' else 3
                    desc_col = 4 if language == 'fr' else 5
                    steps_col = 6 if language == 'fr' else 7
                    docs_col = 8 if language == 'fr' else 9
                    
                    response = {
                        'type': 'service',
                        'category': category,
                        'title': best_service[title_col],
                        'description': best_service[desc_col],
                        'steps': json.loads(best_service[steps_col]) if best_service[steps_col] else [],
                        'documents': json.loads(best_service[docs_col]) if best_service[docs_col] else [],
                        'confidence': min(best_score, 1.0)
                    }
                    
                    # Adapter selon le type de question
                    if question_type == 'documents':
                        response['focus'] = 'documents'
                    elif question_type == 'how_to':
                        response['focus'] = 'steps'
                    elif question_type == 'cost':
                        response['info'] = 'Veuillez contacter l\'administration pour les frais exacts.' if language == 'fr' else 'يرجى الاتصال بالإدارة للحصول على الرسوم الدقيقة.'
                    elif question_type == 'duration':
                        response['info'] = 'Le délai varie selon le service.' if language == 'fr' else 'تختلف المدة حسب الخدمة.'
                    
                    conn.close()
                    return response
        
        # Chercher dans la FAQ avec similarité améliorée
        c.execute('SELECT * FROM faq WHERE category = ? OR category = "general"', (category,))
        faqs = c.fetchall()
        
        best_match = None
        best_score = 0
        
        for faq in faqs:
            q_col = 1 if language == 'fr' else 2
            a_col = 3 if language == 'fr' else 4
            question = faq[q_col]
            answer = faq[a_col]
            
            # Score amélioré avec similarité de texte
            score = self._calculate_text_similarity(query, question)
            
            if score > best_score:
                best_score = score
                best_match = {
                    'type': 'faq',
                    'question': question,
                    'answer': answer,
                    'category': faq[5],
                    'confidence': min(score, 1.0)
                }
        
        conn.close()
        
        if best_match and best_score > 0.2:  # Seuil de confiance
            return best_match
        
        # Réponse par défaut améliorée
        if language == 'fr':
            return {
                'type': 'general',
                'answer': 'Je peux vous aider avec les services de la FST-UN. Pouvez-vous préciser votre demande ? (inscription, relevé de notes, certificat de scolarité, etc.)',
                'suggestions': ['Inscription', 'Relevé de notes', 'Certificat de scolarité', 'Calendrier académique']
            }
        else:
            return {
                'type': 'general',
                'answer': 'يمكنني مساعدتك في خدمات كلية العلوم والتقنيات. هل يمكنك توضيح طلبك؟ (التسجيل، كشف النقاط، شهادة التسجيل، إلخ)',
                'suggestions': ['التسجيل', 'كشف النقاط', 'شهادة التسجيل', 'التقويم الأكاديمي']
            }
    
    def _calculate_text_similarity(self, text1, text2):
        """Calcule la similarité entre deux textes"""
        if not text1 or not text2:
            return 0.0
        
        # Normalisation
        text1 = self._preprocess_text(text1)
        text2 = self._preprocess_text(text2)
        
        # Similarité de Jaccard (mots communs)
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        jaccard = intersection / union if union > 0 else 0.0
        
        # Bonus pour les correspondances exactes de phrases
        if text1 in text2 or text2 in text1:
            jaccard += 0.3
        
        # Similarité avec TF-IDF si disponible
        if SKLEARN_AVAILABLE and self.tfidf_vectorizer:
            try:
                vec1 = self.tfidf_vectorizer.transform([text1])
                vec2 = self.tfidf_vectorizer.transform([text2])
                tfidf_sim = cosine_similarity(vec1, vec2)[0][0]
                return (jaccard * 0.4 + tfidf_sim * 0.6)
            except:
                pass
        
        return jaccard
    
    def _get_response_from_db(self, category, question_type, language, query):
        """Méthode de compatibilité avec l'ancienne version"""
        return self._get_response_advanced(category, question_type, language, query)
