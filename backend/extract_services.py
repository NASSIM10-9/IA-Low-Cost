"""
Script pour extraire les services du site de l'université FST-UN
et les ajouter à la base de données
"""
import sqlite3
import json
import requests
from bs4 import BeautifulSoup
import re

DB_PATH = 'services.db'

def init_db_connection():
    """Initialise la connexion à la base de données"""
    return sqlite3.connect(DB_PATH)

def add_university_service(c, service_data):
    """Ajoute un service universitaire à la base de données"""
    try:
        c.execute('''INSERT INTO services 
                     (category, title_fr, title_ar, description_fr, description_ar, 
                      steps_fr, steps_ar, documents_fr, documents_ar)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (service_data['category'], 
                   service_data['title_fr'], 
                   service_data['title_ar'],
                   service_data['description_fr'], 
                   service_data['description_ar'],
                   service_data['steps_fr'], 
                   service_data['steps_ar'],
                   service_data['documents_fr'], 
                   service_data['documents_ar']))
        print(f"✅ Service ajouté : {service_data['title_fr']}")
        return True
    except sqlite3.IntegrityError as e:
        print(f"❌ Erreur lors de l'ajout : {e}")
        return False

def scrape_university_website(url, selectors=None):
    """
    Scrape le site web de l'université pour extraire les services
    
    Args:
        url: URL du site web de l'université
        selectors: Dictionnaire avec les sélecteurs CSS (optionnel)
            Exemple: {
                'container': 'div.services',  # Conteneur des services
                'title': 'h2.title',         # Titre du service
                'description': 'p.desc',      # Description
                'steps': 'ul.steps li',       # Liste des étapes
                'documents': 'ul.documents li' # Liste des documents
            }
    """
    try:
        print(f"🌐 Connexion au site : {url}")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Détecter l'encodage
        if response.encoding is None:
            response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.content, 'html.parser', from_encoding=response.encoding)
        
        services = []
        
        # Si des sélecteurs personnalisés sont fournis, les utiliser
        if selectors:
            containers = soup.select(selectors.get('container', 'div'))
            for container in containers:
                title_elem = container.select_one(selectors.get('title', 'h1, h2, h3, h4'))
                desc_elem = container.select_one(selectors.get('description', 'p'))
                steps_elems = container.select(selectors.get('steps', 'li'))
                docs_elems = container.select(selectors.get('documents', 'li'))
                
                if title_elem:
                    steps = [s.get_text(strip=True) for s in steps_elems]
                    documents = [d.get_text(strip=True) for d in docs_elems]
                    
                    service = {
                        'title_fr': title_elem.get_text(strip=True),
                        'title_ar': title_elem.get_text(strip=True),  # À traduire manuellement
                        'description_fr': desc_elem.get_text(strip=True) if desc_elem else '',
                        'description_ar': desc_elem.get_text(strip=True) if desc_elem else '',
                        'category': 'universite',
                        'steps_fr': json.dumps(steps),
                        'steps_ar': json.dumps(steps),  # À traduire
                        'documents_fr': json.dumps(documents),
                        'documents_ar': json.dumps(documents)  # À traduire
                    }
                    services.append(service)
        else:
            # Méthode par défaut : chercher les sections de services
            print("🔍 Recherche automatique des services...")
            
            # Essayer plusieurs patterns communs
            patterns = [
                (['div', 'section'], {'class': re.compile(r'service|demarche|procedure', re.I)}),
                (['div', 'section'], {'id': re.compile(r'service|demarche', re.I)}),
                (['article'], {}),
                (['div'], {'class': re.compile(r'card|item|service', re.I)})
            ]
            
            for tag_list, attrs in patterns:
                sections = soup.find_all(tag_list, attrs)
                if sections:
                    print(f"✅ Trouvé {len(sections)} sections avec pattern: {tag_list}")
                    for section in sections:
                        title = section.find(['h1', 'h2', 'h3', 'h4', 'h5'])
                        description = section.find('p') or section.find('div', class_=re.compile(r'desc|text|content', re.I))
                        
                        # Chercher les listes d'étapes et documents
                        steps_list = section.find(['ul', 'ol'], class_=re.compile(r'step|etape|procedure', re.I))
                        docs_list = section.find(['ul', 'ol'], class_=re.compile(r'doc|document|required', re.I))
                        
                        steps = []
                        if steps_list:
                            steps = [li.get_text(strip=True) for li in steps_list.find_all('li')]
                        
                        documents = []
                        if docs_list:
                            documents = [li.get_text(strip=True) for li in docs_list.find_all('li')]
                        
                        if title:
                            service = {
                                'title_fr': title.get_text(strip=True),
                                'title_ar': title.get_text(strip=True),  # À traduire manuellement
                                'description_fr': description.get_text(strip=True) if description else '',
                                'description_ar': description.get_text(strip=True) if description else '',
                                'category': 'universite',
                                'steps_fr': json.dumps(steps),
                                'steps_ar': json.dumps(steps),  # À traduire
                                'documents_fr': json.dumps(documents),
                                'documents_ar': json.dumps(documents)  # À traduire
                            }
                            services.append(service)
                    break  # Si on a trouvé des sections, arrêter
        
        print(f"📦 {len(services)} services extraits")
        return services
    
    except requests.RequestException as e:
        print(f"❌ Erreur lors du scraping : {e}")
        print(f"   URL: {url}")
        return []
    except Exception as e:
        print(f"❌ Erreur inattendue : {e}")
        return []

def add_fst_un_services():
    """
    Ajoute tous les services de FST-UN basés sur la liste fournie
    """
    conn = init_db_connection()
    c = conn.cursor()
    
    # Services complets de FST-UN
    university_services = [
        # ========== 1. SERVICES ACADÉMIQUES ==========
        {
            'category': 'programmes',
            'title_fr': 'Catalogue des programmes (Licences, Masters, Doctorats)',
            'title_ar': 'دليل البرامج (الإجازات، الماجستير، الدكتوراه)',
            'description_fr': 'Consultation du catalogue complet des formations proposées par FST-UN',
            'description_ar': 'استعراض دليل البرامج الكامل المقدم من كلية العلوم والتقنيات',
            'steps_fr': json.dumps([
                'Accéder au portail de l\'université',
                'Consulter la section "Formations"',
                'Sélectionner le niveau (Licence/Master/Doctorat)',
                'Consulter les fiches détaillées des modules'
            ]),
            'steps_ar': json.dumps([
                'الوصول إلى بوابة الجامعة',
                'استعراض قسم "التكوينات"',
                'اختيار المستوى (إجازة/ماجستير/دكتوراه)',
                'استعراض بطاقات الوحدات التفصيلية'
            ]),
            'documents_fr': json.dumps(['Aucun document requis pour la consultation']),
            'documents_ar': json.dumps(['لا توجد وثائق مطلوبة للاستشارة'])
        },
        {
            'category': 'calendrier',
            'title_fr': 'Calendrier universitaire',
            'title_ar': 'التقويم الجامعي',
            'description_fr': 'Consultation des dates importantes : rentrée, examens, rattrapages, inscriptions',
            'description_ar': 'استعراض التواريخ المهمة: العودة، الامتحانات، الاستدراك، التسجيلات',
            'steps_fr': json.dumps([
                'Se connecter au portail étudiant',
                'Accéder à la section "Calendrier"',
                'Consulter les dates de rentrée, examens, partiels',
                'Vérifier les sessions de rattrapage',
                'Noter les périodes d\'inscription'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى البوابة الطلابية',
                'الوصول إلى قسم "التقويم"',
                'استعراض تواريخ العودة والامتحانات والجزئيات',
                'التحقق من جلسات الاستدراك',
                'تدوين فترات التسجيل'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant ou identifiants du portail']),
            'documents_ar': json.dumps(['بطاقة الطالب أو معرفات البوابة'])
        },
        {
            'category': 'inscription',
            'title_fr': 'Pré-inscription en ligne',
            'title_ar': 'التسجيل المسبق عبر الإنترنت',
            'description_fr': 'Pré-inscription pour les nouveaux étudiants en première année',
            'description_ar': 'التسجيل المسبق للطلاب الجدد في السنة الأولى',
            'steps_fr': json.dumps([
                'Accéder au portail de pré-inscription',
                'Remplir le formulaire en ligne',
                'Télécharger les documents requis',
                'Valider la pré-inscription',
                'Payer les frais d\'inscription',
                'Confirmer au secrétariat'
            ]),
            'steps_ar': json.dumps([
                'الوصول إلى بوابة التسجيل المسبق',
                'ملء الاستمارة عبر الإنترنت',
                'تحميل الوثائق المطلوبة',
                'التحقق من التسجيل المسبق',
                'دفع رسوم التسجيل',
                'التأكيد في السكرتارية'
            ]),
            'documents_fr': json.dumps([
                'Baccalauréat (original + copie)',
                'Relevé de notes du bac',
                '4 photos d\'identité',
                'Copie de la carte d\'identité',
                'Certificat médical'
            ]),
            'documents_ar': json.dumps([
                'البكالوريا (الأصل + النسخة)',
                'كشف نقاط البكالوريا',
                '4 صور هوية',
                'نسخة من بطاقة الهوية',
                'شهادة طبية'
            ])
        },
        {
            'category': 'reinscription',
            'title_fr': 'Réinscription et paiement des frais',
            'title_ar': 'إعادة التسجيل ودفع الرسوم',
            'description_fr': 'Réinscription pour les étudiants déjà inscrits et mise à jour du dossier',
            'description_ar': 'إعادة التسجيل للطلاب المسجلين بالفعل وتحديث الملف',
            'steps_fr': json.dumps([
                'Se connecter au portail étudiant',
                'Accéder à la section "Réinscription"',
                'Remplir le formulaire de réinscription',
                'Mettre à jour les informations du dossier',
                'Payer les frais de scolarité en ligne',
                'Imprimer la confirmation de réinscription'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى البوابة الطلابية',
                'الوصول إلى قسم "إعادة التسجيل"',
                'ملء استمارة إعادة التسجيل',
                'تحديث معلومات الملف',
                'دفع الرسوم الدراسية عبر الإنترنت',
                'طباعة تأكيد إعادة التسجيل'
            ]),
            'documents_fr': json.dumps([
                'Carte d\'étudiant de l\'année précédente',
                'Relevé de notes',
                'Justificatif de paiement (si paiement hors ligne)'
            ]),
            'documents_ar': json.dumps([
                'بطاقة الطالب للعام السابق',
                'كشف النقاط',
                'إثبات الدفع (في حالة الدفع خارج الإنترنت)'
            ])
        },
        {
            'category': 'certificat_scolarite',
            'title_fr': 'Certificat de scolarité',
            'title_ar': 'شهادة التسجيل',
            'description_fr': 'Demande d\'attestation de scolarité officielle',
            'description_ar': 'طلب شهادة التسجيل الرسمية',
            'steps_fr': json.dumps([
                'Se connecter au portail étudiant',
                'Accéder à "Documents administratifs"',
                'Demander le certificat de scolarité',
                'Payer les frais administratifs si nécessaire',
                'Télécharger ou récupérer le document'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى البوابة الطلابية',
                'الوصول إلى "الوثائق الإدارية"',
                'طلب شهادة التسجيل',
                'دفع الرسوم الإدارية إذا لزم الأمر',
                'تحميل أو استلام الوثيقة'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant', 'Copie de la carte d\'identité']),
            'documents_ar': json.dumps(['بطاقة الطالب', 'نسخة من بطاقة الهوية'])
        },
        {
            'category': 'releve_notes',
            'title_fr': 'Relevé de notes',
            'title_ar': 'كشف النقاط',
            'description_fr': 'Consultation et téléchargement du relevé de notes officiel',
            'description_ar': 'استعراض وتحميل كشف النقاط الرسمي',
            'steps_fr': json.dumps([
                'Se connecter au portail étudiant',
                'Accéder à "Scolarité" > "Relevé de notes"',
                'Sélectionner le semestre ou l\'année',
                'Télécharger le relevé en PDF',
                'Pour version officielle : se rendre au secrétariat'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى البوابة الطلابية',
                'الوصول إلى "الدراسة" > "كشف النقاط"',
                'اختيار الفصل الدراسي أو السنة',
                'تحميل الكشف بصيغة PDF',
                'للنسخة الرسمية: التوجه إلى السكرتارية'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant', 'Identifiants du portail']),
            'documents_ar': json.dumps(['بطاقة الطالب', 'معرفات البوابة'])
        },
        {
            'category': 'attestation_reussite',
            'title_fr': 'Attestation de réussite',
            'title_ar': 'شهادة النجاح',
            'description_fr': 'Demande d\'attestation de réussite à un examen ou module',
            'description_ar': 'طلب شهادة النجاح في امتحان أو وحدة',
            'steps_fr': json.dumps([
                'Se rendre au secrétariat de la filière',
                'Remplir le formulaire de demande',
                'Fournir les documents requis',
                'Payer les frais administratifs',
                'Récupérer l\'attestation'
            ]),
            'steps_ar': json.dumps([
                'التوجه إلى سكرتارية التخصص',
                'ملء استمارة الطلب',
                'تقديم الوثائق المطلوبة',
                'دفع الرسوم الإدارية',
                'استلام الشهادة'
            ]),
            'documents_fr': json.dumps([
                'Carte d\'étudiant',
                'Relevé de notes',
                'Copie de la carte d\'identité'
            ]),
            'documents_ar': json.dumps([
                'بطاقة الطالب',
                'كشف النقاط',
                'نسخة من بطاقة الهوية'
            ])
        },
        {
            'category': 'reorientation',
            'title_fr': 'Demande de réorientation',
            'title_ar': 'طلب إعادة التوجيه',
            'description_fr': 'Changement de filière ou de spécialité',
            'description_ar': 'تغيير التخصص أو المجال',
            'steps_fr': json.dumps([
                'Remplir le formulaire de demande de réorientation',
                'Fournir le relevé de notes',
                'Rédiger une lettre de motivation',
                'Déposer le dossier au secrétariat',
                'Attendre la réponse de la commission pédagogique'
            ]),
            'steps_ar': json.dumps([
                'ملء استمارة طلب إعادة التوجيه',
                'تقديم كشف النقاط',
                'كتابة رسالة الدافع',
                'إيداع الملف في السكرتارية',
                'انتظار رد اللجنة التربوية'
            ]),
            'documents_fr': json.dumps([
                'Relevé de notes complet',
                'Lettre de motivation',
                'Copie de la carte d\'étudiant',
                'Formulaire de demande rempli'
            ]),
            'documents_ar': json.dumps([
                'كشف النقاط الكامل',
                'رسالة الدافع',
                'نسخة من بطاقة الطالب',
                'استمارة الطلب المملوءة'
            ])
        },
        # ========== 2. SERVICES ÉTUDIANTS ==========
        {
            'category': 'espace_etudiant',
            'title_fr': 'Accès à l\'espace étudiant (Intranet)',
            'title_ar': 'الوصول إلى الفضاء الطلابي (الإنترانت)',
            'description_fr': 'Accès à l\'intranet universitaire et messagerie',
            'description_ar': 'الوصول إلى الإنترانت الجامعي والبريد الإلكتروني',
            'steps_fr': json.dumps([
                'Se rendre sur le portail de l\'université',
                'Cliquer sur "Espace étudiant"',
                'Saisir l\'identifiant et le mot de passe',
                'Accéder à la messagerie universitaire',
                'Consulter l\'emploi du temps individualisé'
            ]),
            'steps_ar': json.dumps([
                'التوجه إلى بوابة الجامعة',
                'النقر على "الفضاء الطلابي"',
                'إدخال المعرف وكلمة المرور',
                'الوصول إلى البريد الإلكتروني الجامعي',
                'استعراض الجدول الزمني الفردي'
            ]),
            'documents_fr': json.dumps(['Identifiant et mot de passe fournis lors de l\'inscription']),
            'documents_ar': json.dumps(['المعرف وكلمة المرور المقدمان عند التسجيل'])
        },
        {
            'category': 'bibliotheque',
            'title_fr': 'Bibliothèque et e-Learning',
            'title_ar': 'المكتبة والتعلم الإلكتروني',
            'description_fr': 'Accès au catalogue, prêt de livres, Moodle et ressources numériques',
            'description_ar': 'الوصول إلى الكتالوج، استعارة الكتب، Moodle والموارد الرقمية',
            'steps_fr': json.dumps([
                'Se connecter au portail bibliothèque',
                'Consulter le catalogue des ouvrages',
                'Réserver ou emprunter un livre',
                'Accéder à Moodle pour les cours en ligne',
                'Télécharger les ressources numériques (PDF, vidéos)'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى بوابة المكتبة',
                'استعراض كتالوج المؤلفات',
                'حجز أو استعارة كتاب',
                'الوصول إلى Moodle للدروس عبر الإنترنت',
                'تحميل الموارد الرقمية (PDF، فيديو)'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant', 'Identifiants du portail']),
            'documents_ar': json.dumps(['بطاقة الطالب', 'معرفات البوابة'])
        },
        {
            'category': 'reservation_salles',
            'title_fr': 'Réservation de salles et équipements',
            'title_ar': 'حجز القاعات والمعدات',
            'description_fr': 'Réservation de salles de travail, PC, laboratoires, studios',
            'description_ar': 'حجز قاعات العمل، أجهزة الكمبيوتر، المختبرات، الاستوديوهات',
            'steps_fr': json.dumps([
                'Se connecter au système de réservation',
                'Sélectionner le type de ressource (salle, PC, labo)',
                'Choisir la date et l\'heure',
                'Confirmer la réservation',
                'Récupérer la clé ou l\'accès au secrétariat'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى نظام الحجز',
                'اختيار نوع المورد (قاعة، كمبيوتر، مختبر)',
                'اختيار التاريخ والوقت',
                'تأكيد الحجز',
                'استلام المفتاح أو الوصول من السكرتارية'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant']),
            'documents_ar': json.dumps(['بطاقة الطالب'])
        },
        # ========== 3. SERVICES ADMINISTRATIFS ==========
        {
            'category': 'carte_etudiant',
            'title_fr': 'Demande de carte étudiante',
            'title_ar': 'طلب بطاقة الطالب',
            'description_fr': 'Demande ou renouvellement de la carte d\'étudiant',
            'description_ar': 'طلب أو تجديد بطاقة الطالب',
            'steps_fr': json.dumps([
                'Remplir le formulaire de demande en ligne',
                'Fournir une photo d\'identité',
                'Payer les frais de fabrication',
                'Déposer le dossier au secrétariat',
                'Récupérer la carte après fabrication'
            ]),
            'steps_ar': json.dumps([
                'ملء استمارة الطلب عبر الإنترنت',
                'تقديم صورة هوية',
                'دفع رسوم التصنيع',
                'إيداع الملف في السكرتارية',
                'استلام البطاقة بعد التصنيع'
            ]),
            'documents_fr': json.dumps([
                'Photo d\'identité récente',
                'Copie de la carte d\'identité',
                'Attestation de scolarité'
            ]),
            'documents_ar': json.dumps([
                'صورة هوية حديثة',
                'نسخة من بطاقة الهوية',
                'شهادة التسجيل'
            ])
        },
        {
            'category': 'demandes_administratives',
            'title_fr': 'Demandes administratives en ligne',
            'title_ar': 'الطلبات الإدارية عبر الإنترنت',
            'description_fr': 'Effectuer diverses demandes administratives via le portail',
            'description_ar': 'تقديم طلبات إدارية متنوعة عبر البوابة',
            'steps_fr': json.dumps([
                'Se connecter au portail étudiant',
                'Accéder à "Demandes administratives"',
                'Sélectionner le type de demande',
                'Remplir le formulaire en ligne',
                'Télécharger les pièces justificatives',
                'Soumettre la demande',
                'Suivre le statut de la demande'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى البوابة الطلابية',
                'الوصول إلى "الطلبات الإدارية"',
                'اختيار نوع الطلب',
                'ملء الاستمارة عبر الإنترنت',
                'تحميل الوثائق المبررة',
                'تقديم الطلب',
                'متابعة حالة الطلب'
            ]),
            'documents_fr': json.dumps(['Documents varient selon le type de demande']),
            'documents_ar': json.dumps(['الوثائق تختلف حسب نوع الطلب'])
        },
        {
            'category': 'stage_emploi',
            'title_fr': 'Offres de stage et d\'emploi',
            'title_ar': 'عروض التدريب والوظائف',
            'description_fr': 'Consultation des offres, dépôt de CV, conventions de stage',
            'description_ar': 'استعراض العروض، إيداع السيرة الذاتية، اتفاقيات التدريب',
            'steps_fr': json.dumps([
                'Accéder au portail stage/emploi',
                'Consulter les offres disponibles',
                'Déposer son CV en ligne',
                'Postuler aux offres',
                'Télécharger la convention de stage si accepté',
                'Consulter le portail Alumni'
            ]),
            'steps_ar': json.dumps([
                'الوصول إلى بوابة التدريب/الوظائف',
                'استعراض العروض المتاحة',
                'إيداع السيرة الذاتية عبر الإنترنت',
                'التقدم للعروض',
                'تحميل اتفاقية التدريب في حالة القبول',
                'استعراض بوابة الخريجين'
            ]),
            'documents_fr': json.dumps([
                'CV à jour',
                'Lettre de motivation',
                'Relevé de notes',
                'Carte d\'étudiant'
            ]),
            'documents_ar': json.dumps([
                'سيرة ذاتية محدثة',
                'رسالة الدافع',
                'كشف النقاط',
                'بطاقة الطالب'
            ])
        },
        {
            'category': 'contacts_departements',
            'title_fr': 'Contacts des départements et services',
            'title_ar': 'جهات اتصال الأقسام والخدمات',
            'description_fr': 'Consultation des contacts, organigrammes, règlements',
            'description_ar': 'استعراض جهات الاتصال، الهياكل التنظيمية، اللوائح',
            'steps_fr': json.dumps([
                'Accéder à la section "À propos"',
                'Consulter les contacts des départements',
                'Voir les services internes',
                'Télécharger les organigrammes',
                'Consulter les règlements internes'
            ]),
            'steps_ar': json.dumps([
                'الوصول إلى قسم "حول"',
                'استعراض جهات اتصال الأقسام',
                'رؤية الخدمات الداخلية',
                'تحميل الهياكل التنظيمية',
                'استعراض اللوائح الداخلية'
            ]),
            'documents_fr': json.dumps(['Aucun document requis']),
            'documents_ar': json.dumps(['لا توجد وثائق مطلوبة'])
        },
        # ========== 4. SERVICES PÉDAGOGIQUES ==========
        {
            'category': 'espace_enseignant',
            'title_fr': 'Espace enseignants',
            'title_ar': 'فضاء الأساتذة',
            'description_fr': 'Accès à l\'espace pédagogique pour les enseignants',
            'description_ar': 'الوصول إلى الفضاء التربوي للأساتذة',
            'steps_fr': json.dumps([
                'Se connecter avec les identifiants enseignant',
                'Consulter l\'emploi du temps',
                'Saisir les notes et absences',
                'Gérer les modules',
                'Déposer les polycopiés'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول بمعرفات الأستاذ',
                'استعراض الجدول الزمني',
                'إدخال النقاط والغيابات',
                'إدارة الوحدات',
                'إيداع المطويات'
            ]),
            'documents_fr': json.dumps(['Identifiants enseignant']),
            'documents_ar': json.dumps(['معرفات الأستاذ'])
        },
        {
            'category': 'suivi_pedagogique',
            'title_fr': 'Suivi pédagogique (Absences, Notes, Bulletin)',
            'title_ar': 'المتابعة التربوية (الغيابات، النقاط، النشرة)',
            'description_fr': 'Consultation du suivi pédagogique par les étudiants',
            'description_ar': 'استعراض المتابعة التربوية من قبل الطلاب',
            'steps_fr': json.dumps([
                'Se connecter au portail étudiant',
                'Accéder à "Suivi pédagogique"',
                'Consulter les absences',
                'Voir les notes par module',
                'Télécharger le bulletin de suivi'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول إلى البوابة الطلابية',
                'الوصول إلى "المتابعة التربوية"',
                'استعراض الغيابات',
                'رؤية النقاط حسب الوحدة',
                'تحميل نشرة المتابعة'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant', 'Identifiants du portail']),
            'documents_ar': json.dumps(['بطاقة الطالب', 'معرفات البوابة'])
        },
        # ========== 5. SERVICES EXTRA-UNIVERSITAIRES ==========
        {
            'category': 'vie_etudiante',
            'title_fr': 'Vie étudiante (Clubs, Associations, Événements)',
            'title_ar': 'الحياة الطلابية (النوادي، الجمعيات، الفعاليات)',
            'description_fr': 'Information sur les clubs, associations, événements, logement et restauration',
            'description_ar': 'معلومات عن النوادي والجمعيات والفعاليات والسكن والمطاعم',
            'steps_fr': json.dumps([
                'Accéder à la section "Vie étudiante"',
                'Consulter les clubs et associations',
                'S\'inscrire aux événements',
                'Demander le logement universitaire (Cité U)',
                'Consulter les services de restauration'
            ]),
            'steps_ar': json.dumps([
                'الوصول إلى قسم "الحياة الطلابية"',
                'استعراض النوادي والجمعيات',
                'التسجيل في الفعاليات',
                'طلب السكن الجامعي (الحي الجامعي)',
                'استعراض خدمات المطاعم'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant (pour certaines activités)']),
            'documents_ar': json.dumps(['بطاقة الطالب (لبعض الأنشطة)'])
        },
        {
            'category': 'logement_universitaire',
            'title_fr': 'Demande de logement universitaire (Cité U)',
            'title_ar': 'طلب السكن الجامعي (الحي الجامعي)',
            'description_fr': 'Demande de place en résidence universitaire',
            'description_ar': 'طلب مكان في السكن الجامعي',
            'steps_fr': json.dumps([
                'Remplir le formulaire de demande de logement',
                'Fournir les documents requis',
                'Déposer le dossier au service du logement',
                'Attendre l\'attribution',
                'Payer les frais de logement'
            ]),
            'steps_ar': json.dumps([
                'ملء استمارة طلب السكن',
                'تقديم الوثائق المطلوبة',
                'إيداع الملف في خدمة السكن',
                'انتظار التخصيص',
                'دفع رسوم السكن'
            ]),
            'documents_fr': json.dumps([
                'Attestation de scolarité',
                'Copie de la carte d\'identité',
                'Justificatif de domicile',
                'Photos d\'identité',
                'Certificat médical'
            ]),
            'documents_ar': json.dumps([
                'شهادة التسجيل',
                'نسخة من بطاقة الهوية',
                'إثبات العنوان',
                'صور الهوية',
                'شهادة طبية'
            ])
        },
        {
            'category': 'support_orientation',
            'title_fr': 'Support et orientation (FAQ, Guide, Contact)',
            'title_ar': 'الدعم والتوجيه (الأسئلة الشائعة، الدليل، الاتصال)',
            'description_fr': 'Accès à la FAQ, guide de l\'étudiant, orientation et contact administratif',
            'description_ar': 'الوصول إلى الأسئلة الشائعة ودليل الطالب والتوجيه واتصال إداري',
            'steps_fr': json.dumps([
                'Consulter la FAQ en ligne',
                'Télécharger le guide de l\'étudiant',
                'Utiliser le service d\'orientation universitaire',
                'Contacter l\'administration via le formulaire de contact'
            ]),
            'steps_ar': json.dumps([
                'استعراض الأسئلة الشائعة عبر الإنترنت',
                'تحميل دليل الطالب',
                'استخدام خدمة التوجيه الجامعي',
                'الاتصال بالإدارة عبر استمارة الاتصال'
            ]),
            'documents_fr': json.dumps(['Aucun document requis']),
            'documents_ar': json.dumps(['لا توجد وثائق مطلوبة'])
        },
        # ========== 6. SERVICES TECHNIQUES ==========
        {
            'category': 'recuperation_mot_passe',
            'title_fr': 'Récupération du mot de passe',
            'title_ar': 'استعادة كلمة المرور',
            'description_fr': 'Récupération ou réinitialisation du mot de passe du compte universitaire',
            'description_ar': 'استعادة أو إعادة تعيين كلمة مرور الحساب الجامعي',
            'steps_fr': json.dumps([
                'Accéder à la page de connexion',
                'Cliquer sur "Mot de passe oublié"',
                'Saisir l\'identifiant ou l\'email',
                'Vérifier l\'email de récupération',
                'Suivre le lien de réinitialisation',
                'Créer un nouveau mot de passe'
            ]),
            'steps_ar': json.dumps([
                'الوصول إلى صفحة تسجيل الدخول',
                'النقر على "نسيت كلمة المرور"',
                'إدخال المعرف أو البريد الإلكتروني',
                'التحقق من بريد الاستعادة',
                'اتباع رابط إعادة التعيين',
                'إنشاء كلمة مرور جديدة'
            ]),
            'documents_fr': json.dumps(['Email universitaire ou identifiant']),
            'documents_ar': json.dumps(['البريد الإلكتروني الجامعي أو المعرف'])
        },
        {
            'category': 'assistance_informatique',
            'title_fr': 'Assistance informatique',
            'title_ar': 'المساعدة المعلوماتية',
            'description_fr': 'Support technique et activation du compte universitaire',
            'description_ar': 'الدعم التقني وتفعيل الحساب الجامعي',
            'steps_fr': json.dumps([
                'Contacter le service informatique',
                'Décrire le problème rencontré',
                'Fournir les informations du compte',
                'Suivre les instructions du support',
                'Activer le compte si nécessaire'
            ]),
            'steps_ar': json.dumps([
                'الاتصال بخدمة المعلوماتية',
                'وصف المشكلة',
                'تقديم معلومات الحساب',
                'اتباع تعليمات الدعم',
                'تفعيل الحساب إذا لزم الأمر'
            ]),
            'documents_fr': json.dumps(['Carte d\'étudiant', 'Informations du compte']),
            'documents_ar': json.dumps(['بطاقة الطالب', 'معلومات الحساب'])
        },
        {
            'category': 'plateformes_numeriques',
            'title_fr': 'Accès aux plateformes numériques (Moodle, Teams, WiFi, VPN)',
            'title_ar': 'الوصول إلى المنصات الرقمية (Moodle، Teams، WiFi، VPN)',
            'description_fr': 'Accès à Moodle, Teams/Google Classroom, WiFi Campus, VPN universitaire',
            'description_ar': 'الوصول إلى Moodle وTeams/Google Classroom وWiFi الحرم الجامعي وVPN الجامعي',
            'steps_fr': json.dumps([
                'Se connecter avec les identifiants universitaires',
                'Accéder à Moodle pour les cours en ligne',
                'Utiliser Teams ou Google Classroom',
                'Se connecter au WiFi Campus',
                'Configurer le VPN pour l\'accès distant'
            ]),
            'steps_ar': json.dumps([
                'تسجيل الدخول بمعرفات الجامعة',
                'الوصول إلى Moodle للدروس عبر الإنترنت',
                'استخدام Teams أو Google Classroom',
                'الاتصال بـ WiFi الحرم الجامعي',
                'تكوين VPN للوصول عن بُعد'
            ]),
            'documents_fr': json.dumps(['Identifiants universitaires']),
            'documents_ar': json.dumps(['معرفات الجامعة'])
        }
    ]
    
    # Ajouter les services
    added_count = 0
    for service in university_services:
        if add_university_service(c, service):
            added_count += 1
    
    conn.commit()
    conn.close()
    
    print(f"\n✅ {added_count} services FST-UN ajoutés avec succès !")
    return added_count

def add_manual_university_services():
    """
    Ancienne fonction - maintenant redirige vers add_fst_un_services()
    """
    return add_fst_un_services()

def update_ai_keywords():
    """
    Met à jour les mots-clés dans ai_engine.py pour inclure les services universitaires
    Note: Les mots-clés ont déjà été mis à jour dans ai_engine.py
    """
    print("\n✅ Les mots-clés ont été mis à jour dans ai_engine.py")
    print("   Tous les services FST-UN sont maintenant reconnaissables par l'IA")
    print("\n📋 Services disponibles :")
    print("   - Services académiques (programmes, calendrier, inscriptions)")
    print("   - Services étudiants (espace étudiant, bibliothèque, réservations)")
    print("   - Services administratifs (cartes, demandes, stages)")
    print("   - Services pédagogiques (enseignants, suivi)")
    print("   - Services extra-universitaires (vie étudiante, logement)")
    print("   - Services techniques (mot de passe, plateformes)")

if __name__ == '__main__':
    print("=" * 60)
    print("Extraction des services de l'université FST-UN")
    print("=" * 60)
    
    # ============================================
    # CONFIGURATION - Modifiez cette section
    # ============================================
    
    # URL du site de l'université (à remplir)
    UNIVERSITY_URL = ""  # Exemple: "https://www.fst.univ-nkc.mr"
    
    # Sélecteurs CSS personnalisés (optionnel)
    # Si None, le script essaiera de détecter automatiquement
    CUSTOM_SELECTORS = None
    # Exemple de sélecteurs personnalisés :
    # CUSTOM_SELECTORS = {
    #     'container': 'div.service-item',
    #     'title': 'h3.service-title',
    #     'description': 'p.service-desc',
    #     'steps': 'ul.steps li',
    #     'documents': 'ul.documents li'
    # }
    
    # ============================================
    
    # Option 1 : Ajouter manuellement les services
    print("\n1️⃣ Ajout manuel des services universitaires...")
    add_manual_university_services()
    
    # Option 2 : Scraper le site web
    if UNIVERSITY_URL:
        print(f"\n2️⃣ Scraping du site web : {UNIVERSITY_URL}")
        scraped_services = scrape_university_website(UNIVERSITY_URL, CUSTOM_SELECTORS)
        
        if scraped_services:
            print(f"\n📥 Ajout de {len(scraped_services)} services dans la base de données...")
            conn = init_db_connection()
            c = conn.cursor()
            added = 0
            for service in scraped_services:
                if add_university_service(c, service):
                    added += 1
            conn.commit()
            conn.close()
            print(f"✅ {added} services ajoutés depuis le site web")
        else:
            print("⚠️  Aucun service trouvé sur le site web")
            print("   Vérifiez l'URL ou utilisez des sélecteurs personnalisés")
    else:
        print("\n2️⃣ Scraping du site web : SKIPPÉ (URL non configurée)")
        print("   Pour activer le scraping, ajoutez l'URL dans UNIVERSITY_URL")
    
    # Mise à jour des mots-clés
    update_ai_keywords()
    
    print("\n✅ Extraction terminée !")
    print("\n💡 Astuce : Vérifiez les services dans la base de données")
    print("   et traduisez manuellement les titres/descriptions en arabe si nécessaire.")
    """
    Met à jour les mots-clés dans ai_engine.py pour inclure les services universitaires
    Note: Les mots-clés ont déjà été mis à jour dans ai_engine.py
    """
    print("\n✅ Les mots-clés ont été mis à jour dans ai_engine.py")
    print("   Tous les services FST-UN sont maintenant reconnaissables par l'IA")
    print("\n📋 Services disponibles :")
    print("   - Services académiques (programmes, calendrier, inscriptions)")
    print("   - Services étudiants (espace étudiant, bibliothèque, réservations)")
    print("   - Services administratifs (cartes, demandes, stages)")
    print("   - Services pédagogiques (enseignants, suivi)")
    print("   - Services extra-universitaires (vie étudiante, logement)")
    print("   - Services techniques (mot de passe, plateformes)")

if __name__ == '__main__':
    print("=" * 60)
    print("Extraction des services de l'université FST-UN")
    print("=" * 60)
    
    # ============================================
    # CONFIGURATION - Modifiez cette section
    # ============================================
    
    # URL du site de l'université (à remplir)
    UNIVERSITY_URL = ""  # Exemple: "https://www.fst.univ-nkc.mr"
    
    # Sélecteurs CSS personnalisés (optionnel)
    # Si None, le script essaiera de détecter automatiquement
    CUSTOM_SELECTORS = None
    # Exemple de sélecteurs personnalisés :
    # CUSTOM_SELECTORS = {
    #     'container': 'div.service-item',
    #     'title': 'h3.service-title',
    #     'description': 'p.service-desc',
    #     'steps': 'ul.steps li',
    #     'documents': 'ul.documents li'
    # }
    
    # ============================================
    
    # Option 1 : Ajouter manuellement les services
    print("\n1️⃣ Ajout manuel des services universitaires...")
    add_manual_university_services()
    
    # Option 2 : Scraper le site web
    if UNIVERSITY_URL:
        print(f"\n2️⃣ Scraping du site web : {UNIVERSITY_URL}")
        scraped_services = scrape_university_website(UNIVERSITY_URL, CUSTOM_SELECTORS)
        
        if scraped_services:
            print(f"\n📥 Ajout de {len(scraped_services)} services dans la base de données...")
            conn = init_db_connection()
            c = conn.cursor()
            added = 0
            for service in scraped_services:
                if add_university_service(c, service):
                    added += 1
            conn.commit()
            conn.close()
            print(f"✅ {added} services ajoutés depuis le site web")
        else:
            print("⚠️  Aucun service trouvé sur le site web")
            print("   Vérifiez l'URL ou utilisez des sélecteurs personnalisés")
    else:
        print("\n2️⃣ Scraping du site web : SKIPPÉ (URL non configurée)")
        print("   Pour activer le scraping, ajoutez l'URL dans UNIVERSITY_URL")
    
    # Mise à jour des mots-clés
    update_ai_keywords()
    
    print("\n✅ Extraction terminée !")
    print("\n💡 Astuce : Vérifiez les services dans la base de données")
    print("   et traduisez manuellement les titres/descriptions en arabe si nécessaire.")

