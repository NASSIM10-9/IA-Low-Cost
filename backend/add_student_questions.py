"""
Script pour ajouter les questions fréquentes des étudiants
Base de données locale pour mini-modèle
"""
import sqlite3
import json
import time

DB_PATH = 'services.db'

def add_student_questions():
    """Ajoute les questions fréquentes des étudiants à la base de données"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Questions fréquentes des étudiants FST-UN
    student_questions = [
        # Inscription et réinscription
        {
            'question_fr': 'Comment faire une pré-inscription en ligne ?',
            'question_ar': 'كيف أقوم بالتسجيل المسبق عبر الإنترنت؟',
            'answer_fr': 'Pour la pré-inscription, connectez-vous sur le portail étudiant, remplissez le formulaire en ligne, téléchargez les documents requis (bac, photos, CNI) et validez votre dossier.',
            'answer_ar': 'للتسجيل المسبق، قم بتسجيل الدخول إلى البوابة الطلابية، املأ النموذج عبر الإنترنت، قم بتحميل الوثائق المطلوبة (البكالوريا، الصور، بطاقة الهوية) وتحقق من ملفك.',
            'category': 'inscription',
            'frequency': 150
        },
        {
            'question_fr': 'Quand sont les dates d\'inscription pour la nouvelle année ?',
            'question_ar': 'متى تكون تواريخ التسجيل للسنة الجديدة؟',
            'answer_fr': 'Les inscriptions débutent généralement en septembre. Consultez le calendrier universitaire sur le site web ou contactez le secrétariat de votre filière.',
            'answer_ar': 'يبدأ التسجيل عادة في سبتمبر. راجع التقويم الجامعي على الموقع الإلكتروني أو اتصل بسكرتارية تخصصك.',
            'category': 'inscription',
            'frequency': 120
        },
        {
            'question_fr': 'Comment payer les frais de scolarité ?',
            'question_ar': 'كيف أدفع الرسوم الدراسية؟',
            'answer_fr': 'Vous pouvez payer les frais de scolarité en ligne via le portail étudiant ou en espèces au secrétariat. Les paiements en ligne acceptent les cartes bancaires.',
            'answer_ar': 'يمكنك دفع الرسوم الدراسية عبر الإنترنت من خلال البوابة الطلابية أو نقداً في السكرتارية. المدفوعات عبر الإنترنت تقبل البطاقات المصرفية.',
            'category': 'reinscription',
            'frequency': 100
        },
        
        # Certificats et documents
        {
            'question_fr': 'Comment obtenir un certificat de scolarité ?',
            'question_ar': 'كيف أحصل على شهادة التسجيل؟',
            'answer_fr': 'Rendez-vous au secrétariat de votre département avec votre carte étudiante. Le certificat est délivré sous 24-48h. Vous pouvez aussi le demander en ligne via le portail étudiant.',
            'answer_ar': 'توجه إلى سكرتارية قسمك مع بطاقة الطالب. يتم إصدار الشهادة خلال 24-48 ساعة. يمكنك أيضاً طلبها عبر الإنترنت من خلال البوابة الطلابية.',
            'category': 'certificat_scolarite',
            'frequency': 200
        },
        {
            'question_fr': 'Comment obtenir mon relevé de notes ?',
            'question_ar': 'كيف أحصل على كشف النقاط؟',
            'answer_fr': 'Connectez-vous à votre espace étudiant, section "Notes". Vous pouvez télécharger votre relevé en PDF. Pour une version officielle, demandez-la au secrétariat.',
            'answer_ar': 'قم بتسجيل الدخول إلى مساحتك الطلابية، قسم "الدرجات". يمكنك تحميل كشف النقاط بصيغة PDF. للحصول على نسخة رسمية، اطلبها من السكرتارية.',
            'category': 'releve_notes',
            'frequency': 180
        },
        {
            'question_fr': 'Comment obtenir une attestation de réussite ?',
            'question_ar': 'كيف أحصل على شهادة النجاح؟',
            'answer_fr': 'Après la publication des résultats, demandez l\'attestation au secrétariat de votre département. Elle est généralement disponible 2 semaines après les résultats.',
            'answer_ar': 'بعد نشر النتائج، اطلب الشهادة من سكرتارية قسمك. عادة ما تكون متاحة بعد أسبوعين من النتائج.',
            'category': 'attestation_reussite',
            'frequency': 90
        },
        
        # Calendrier et examens
        {
            'question_fr': 'Quand sont les examens de fin de semestre ?',
            'question_ar': 'متى تكون امتحانات نهاية الفصل الدراسي؟',
            'answer_fr': 'Les examens ont généralement lieu en décembre (semestre 1) et en mai-juin (semestre 2). Consultez le calendrier universitaire pour les dates exactes.',
            'answer_ar': 'عادة ما تكون الامتحانات في ديسمبر (الفصل الأول) وفي مايو-يونيو (الفصل الثاني). راجع التقويم الجامعي للتواريخ الدقيقة.',
            'category': 'calendrier',
            'frequency': 140
        },
        {
            'question_fr': 'Comment consulter mon emploi du temps ?',
            'question_ar': 'كيف أطلع على جدولي الدراسي؟',
            'answer_fr': 'Connectez-vous à votre espace étudiant, section "Emploi du temps". Vous pouvez aussi le consulter sur les panneaux d\'affichage de votre département.',
            'answer_ar': 'قم بتسجيل الدخول إلى مساحتك الطلابية، قسم "الجدول الدراسي". يمكنك أيضاً الاطلاع عليه على لوحات الإعلانات في قسمك.',
            'category': 'espace_etudiant',
            'frequency': 110
        },
        {
            'question_fr': 'Quand sont les sessions de rattrapage ?',
            'question_ar': 'متى تكون جلسات الاستدراك؟',
            'answer_fr': 'Les sessions de rattrapage ont généralement lieu 2-3 semaines après la publication des résultats. Consultez le calendrier pour les dates exactes.',
            'answer_ar': 'عادة ما تكون جلسات الاستدراك بعد 2-3 أسابيع من نشر النتائج. راجع التقويم للتواريخ الدقيقة.',
            'category': 'calendrier',
            'frequency': 80
        },
        
        # Bibliothèque et ressources
        {
            'question_fr': 'Comment emprunter un livre à la bibliothèque ?',
            'question_ar': 'كيف أستعير كتاباً من المكتبة؟',
            'answer_fr': 'Présentez votre carte étudiante à la bibliothèque. Vous pouvez emprunter jusqu\'à 3 livres pour 2 semaines. Renouvellement possible si le livre n\'est pas réservé.',
            'answer_ar': 'قدم بطاقة الطالب في المكتبة. يمكنك استعارة ما يصل إلى 3 كتب لمدة أسبوعين. التجديد ممكن إذا لم يكن الكتاب محجوزاً.',
            'category': 'bibliotheque',
            'frequency': 95
        },
        {
            'question_fr': 'Comment accéder à Moodle et aux cours en ligne ?',
            'question_ar': 'كيف أصل إلى Moodle والدروس عبر الإنترنت؟',
            'answer_fr': 'Connectez-vous à moodle.fst.univ-nkc.mr avec vos identifiants étudiants (même que l\'espace étudiant). Tous vos cours y sont disponibles avec les ressources pédagogiques.',
            'answer_ar': 'قم بتسجيل الدخول إلى moodle.fst.univ-nkc.mr باستخدام بيانات الطالب الخاصة بك (نفس بيانات المساحة الطلابية). جميع دوراتك متاحة هناك مع الموارد التعليمية.',
            'category': 'plateformes_numeriques',
            'frequency': 130
        },
        
        # Services administratifs
        {
            'question_fr': 'Comment obtenir ma carte étudiante ?',
            'question_ar': 'كيف أحصل على بطاقة الطالب؟',
            'answer_fr': 'Après votre inscription, présentez-vous au secrétariat avec une photo d\'identité. La carte est généralement prête sous 1-2 semaines.',
            'answer_ar': 'بعد التسجيل، توجه إلى السكرتارية مع صورة هوية. عادة ما تكون البطاقة جاهزة خلال 1-2 أسبوع.',
            'category': 'carte_etudiant',
            'frequency': 105
        },
        {
            'question_fr': 'Comment changer de filière ou se réorienter ?',
            'question_ar': 'كيف أغير التخصص أو أعيد التوجيه؟',
            'answer_fr': 'La réorientation est possible en fin de première année. Remplissez le formulaire de demande au secrétariat avant la date limite (généralement en juin).',
            'answer_ar': 'إعادة التوجيه ممكنة في نهاية السنة الأولى. املأ نموذج الطلب في السكرتارية قبل الموعد النهائي (عادة في يونيو).',
            'category': 'reorientation',
            'frequency': 70
        },
        
        # Vie étudiante
        {
            'question_fr': 'Comment réserver une salle d\'étude ?',
            'question_ar': 'كيف أحجز قاعة دراسة؟',
            'answer_fr': 'Connectez-vous au portail étudiant, section "Réservation de salles". Les salles sont disponibles pour les groupes d\'étudiants.',
            'answer_ar': 'قم بتسجيل الدخول إلى البوابة الطلابية، قسم "حجز القاعات". القاعات متاحة لمجموعات الطلاب.',
            'category': 'reservation_salles',
            'frequency': 60
        },
        {
            'question_fr': 'Comment obtenir un logement universitaire ?',
            'question_ar': 'كيف أحصل على سكن جامعي؟',
            'answer_fr': 'Remplissez le formulaire de demande de logement au service de la vie étudiante. Les places sont limitées et attribuées selon des critères sociaux.',
            'answer_ar': 'املأ نموذج طلب السكن في خدمة الحياة الطلابية. الأماكن محدودة ويتم تخصيصها وفقاً لمعايير اجتماعية.',
            'category': 'logement_universitaire',
            'frequency': 85
        },
        
        # Support technique
        {
            'question_fr': 'J\'ai oublié mon mot de passe, comment le récupérer ?',
            'question_ar': 'نسيت كلمة المرور، كيف أستعيدها؟',
            'answer_fr': 'Allez sur le portail étudiant, cliquez sur "Mot de passe oublié", entrez votre email universitaire. Un lien de réinitialisation vous sera envoyé.',
            'answer_ar': 'اذهب إلى البوابة الطلابية، انقر على "نسيت كلمة المرور"، أدخل بريدك الإلكتروني الجامعي. سيتم إرسال رابط إعادة التعيين إليك.',
            'category': 'recuperation_mot_passe',
            'frequency': 160
        },
        {
            'question_fr': 'Comment activer mon compte universitaire ?',
            'question_ar': 'كيف أفعّل حسابي الجامعي؟',
            'answer_fr': 'Votre compte est activé automatiquement après votre inscription. Utilisez votre numéro d\'inscription comme identifiant et votre date de naissance comme mot de passe initial.',
            'answer_ar': 'يتم تفعيل حسابك تلقائياً بعد التسجيل. استخدم رقم التسجيل الخاص بك كمعرف وتاريخ ميلادك ككلمة مرور أولية.',
            'category': 'assistance_informatique',
            'frequency': 75
        },
        {
            'question_fr': 'Comment accéder au WiFi du campus ?',
            'question_ar': 'كيف أصل إلى WiFi الحرم الجامعي؟',
            'answer_fr': 'Connectez-vous au réseau "FST-UN-Student" avec vos identifiants étudiants. Le mot de passe est le même que votre compte universitaire.',
            'answer_ar': 'قم بالاتصال بالشبكة "FST-UN-Student" باستخدام بيانات الطالب الخاصة بك. كلمة المرور هي نفسها حسابك الجامعي.',
            'category': 'plateformes_numeriques',
            'frequency': 125
        },
        
        # Stages et emploi
        {
            'question_fr': 'Comment trouver un stage ?',
            'question_ar': 'كيف أجد تدريباً؟',
            'answer_fr': 'Consultez le portail des stages et emplois sur le site de l\'université. Vous pouvez aussi contacter le service des stages de votre département.',
            'answer_ar': 'راجع بوابة التدريب والوظائف على موقع الجامعة. يمكنك أيضاً الاتصال بخدمة التدريب في قسمك.',
            'category': 'stage_emploi',
            'frequency': 115
        },
        {
            'question_fr': 'Comment obtenir une convention de stage ?',
            'question_ar': 'كيف أحصل على اتفاقية تدريب؟',
            'answer_fr': 'Remplissez le formulaire de demande de convention au secrétariat de votre département. La convention est généralement prête sous 3-5 jours ouvrables.',
            'answer_ar': 'املأ نموذج طلب الاتفاقية في سكرتارية قسمك. عادة ما تكون الاتفاقية جاهزة خلال 3-5 أيام عمل.',
            'category': 'stage_emploi',
            'frequency': 100
        }
    ]
    
    # Vérifier si les questions existent déjà
    c.execute('SELECT COUNT(*) FROM faq WHERE category IN (?, ?, ?, ?, ?, ?)', 
              ('inscription', 'certificat_scolarite', 'calendrier', 'bibliotheque', 'stage_emploi', 'recuperation_mot_passe'))
    existing_count = c.fetchone()[0]
    
    if existing_count == 0:
        print("Ajout des questions fréquentes des étudiants...")
        for q in student_questions:
            try:
                c.execute('''INSERT INTO faq 
                             (question_fr, question_ar, answer_fr, answer_ar, category, frequency)
                             VALUES (?, ?, ?, ?, ?, ?)''',
                          (q['question_fr'], q['question_ar'], 
                           q['answer_fr'], q['answer_ar'], 
                           q['category'], q['frequency']))
                print(f"✅ Question ajoutée: {q['question_fr'][:50]}...")
            except sqlite3.IntegrityError:
                # Mettre à jour la fréquence si la question existe déjà
                c.execute('''UPDATE faq SET frequency = frequency + ? 
                             WHERE question_fr = ?''',
                          (q['frequency'], q['question_fr']))
                print(f"🔄 Fréquence mise à jour: {q['question_fr'][:50]}...")
    else:
        print("Les questions des étudiants existent déjà. Mise à jour des fréquences...")
        for q in student_questions:
            c.execute('''UPDATE faq SET frequency = frequency + ? 
                         WHERE question_fr = ?''',
                      (q['frequency'], q['question_fr']))
    
    conn.commit()
    conn.close()
    print(f"✅ {len(student_questions)} questions d'étudiants ajoutées/mises à jour!")

if __name__ == '__main__':
    add_student_questions()

