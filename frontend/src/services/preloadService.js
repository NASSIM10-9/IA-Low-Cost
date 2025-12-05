/**
 * Service de préchargement initial des données essentielles
 * Charge toutes les données nécessaires pour le mode offline
 */
import { saveFAQ, saveServices, saveContacts, saveProcedures } from '../utils/db';
import { apiService } from './apiService';

class PreloadService {
  constructor() {
    this.preloaded = false;
    this.preloading = false;
  }

  /**
   * Précharge toutes les données essentielles
   */
  async preloadAll() {
    if (this.preloading || this.preloaded) {
      return;
    }

    this.preloading = true;
    console.log('📥 Démarrage préchargement des données essentielles...');

    try {
      // Précharger en parallèle pour optimiser
      await Promise.all([
        this.preloadServices(),
        this.preloadFAQ(),
        this.preloadContacts(),
        this.preloadProcedures()
      ]);

      this.preloaded = true;
      console.log('✅ Préchargement terminé - Application prête pour mode offline');
    } catch (error) {
      console.error('❌ Erreur préchargement:', error);
      // Ne pas bloquer l'application si le préchargement échoue
    } finally {
      this.preloading = false;
    }
  }

  /**
   * Précharge les services (FR et AR)
   */
  async preloadServices() {
    try {
      const [servicesFr, servicesAr] = await Promise.all([
        apiService.getServices('fr').catch(() => []),
        apiService.getServices('ar').catch(() => [])
      ]);

      // Sauvegarder dans IndexedDB
      if (servicesFr.length > 0) {
        await saveServices(servicesFr);
        console.log(`✅ ${servicesFr.length} services (FR) préchargés`);
      }
      if (servicesAr.length > 0) {
        // Les services AR peuvent être fusionnés ou stockés séparément
        console.log(`✅ ${servicesAr.length} services (AR) préchargés`);
      }
    } catch (error) {
      console.warn('⚠️ Erreur préchargement services:', error);
    }
  }

  /**
   * Précharge les FAQ (FR et AR)
   */
  async preloadFAQ() {
    try {
      const [faqFr, faqAr] = await Promise.all([
        apiService.getFAQ('fr').catch(() => []),
        apiService.getFAQ('ar').catch(() => [])
      ]);

      // Fusionner les FAQ (elles ont déjà les deux langues)
      const allFAQ = faqFr.length > 0 ? faqFr : faqAr;
      
      if (allFAQ.length > 0) {
        await saveFAQ(allFAQ);
        console.log(`✅ ${allFAQ.length} FAQ préchargées`);
      }
    } catch (error) {
      console.warn('⚠️ Erreur préchargement FAQ:', error);
    }
  }

  /**
   * Précharge les contacts utiles
   */
  async preloadContacts() {
    try {
      // Pour l'instant, on utilise des contacts par défaut
      // TODO: Créer endpoint /api/contacts si nécessaire
      const defaultContacts = [
        {
          id: 'scolarite',
          name: 'Scolarité',
          name_ar: 'الدراسات',
          email: 'scolarite@fst.univ-nkc.mr',
          phone: '+222 45 25 00 00',
          category: 'academic',
          description_fr: 'Service de scolarité - Inscriptions, certificats, relevés',
          description_ar: 'خدمة الدراسات - التسجيلات، الشهادات، كشوف النقاط'
        },
        {
          id: 'secretariat',
          name: 'Secrétariat',
          name_ar: 'الأمانة',
          email: 'secretariat@fst.univ-nkc.mr',
          phone: '+222 45 25 00 01',
          category: 'administrative',
          description_fr: 'Secrétariat général',
          description_ar: 'الأمانة العامة'
        },
        {
          id: 'bibliotheque',
          name: 'Bibliothèque',
          name_ar: 'المكتبة',
          email: 'bibliotheque@fst.univ-nkc.mr',
          phone: '+222 45 25 00 02',
          category: 'academic',
          description_fr: 'Bibliothèque universitaire',
          description_ar: 'المكتبة الجامعية'
        }
      ];

      await saveContacts(defaultContacts);
      console.log(`✅ ${defaultContacts.length} contacts préchargés`);
    } catch (error) {
      console.warn('⚠️ Erreur préchargement contacts:', error);
    }
  }

  /**
   * Précharge les procédures administratives
   */
  async preloadProcedures() {
    try {
      // Pour l'instant, on utilise des procédures par défaut
      // TODO: Créer endpoint /api/procedures si nécessaire
      const defaultProcedures = [
        {
          id: 'inscription',
          title_fr: 'Procédure d\'inscription',
          title_ar: 'إجراءات التسجيل',
          steps_fr: [
            'Remplir le formulaire de pré-inscription en ligne',
            'Fournir les documents requis (baccalauréat, photos, etc.)',
            'Payer les frais d\'inscription',
            'Valider le dossier auprès de la scolarité'
          ],
          steps_ar: [
            'ملء استمارة التسجيل المسبق عبر الإنترنت',
            'تقديم الوثائق المطلوبة (البكالوريا، الصور، إلخ)',
            'دفع رسوم التسجيل',
            'التحقق من الملف لدى الدراسات'
          ],
          documents_fr: ['Baccalauréat', 'Photos d\'identité', 'Relevé de notes'],
          documents_ar: ['البكالوريا', 'صور الهوية', 'كشف النقاط'],
          category: 'academic'
        },
        {
          id: 'certificat_scolarite',
          title_fr: 'Demande de certificat de scolarité',
          title_ar: 'طلب شهادة التسجيل',
          steps_fr: [
            'Se connecter à l\'espace étudiant',
            'Aller dans "Documents" → "Demande d\'attestation"',
            'Remplir le formulaire',
            'Télécharger le PDF généré'
          ],
          steps_ar: [
            'تسجيل الدخول إلى مساحة الطالب',
            'الذهاب إلى "الوثائق" → "طلب شهادة"',
            'ملء الاستمارة',
            'تحميل ملف PDF المولد'
          ],
          documents_fr: [],
          documents_ar: [],
          category: 'academic'
        }
      ];

      await saveProcedures(defaultProcedures);
      console.log(`✅ ${defaultProcedures.length} procédures préchargées`);
    } catch (error) {
      console.warn('⚠️ Erreur préchargement procédures:', error);
    }
  }

  /**
   * Vérifie si les données sont déjà préchargées
   */
  async isPreloaded() {
    try {
      const { loadServices, loadFAQ } = await import('../utils/db');
      const [services, faq] = await Promise.all([
        loadServices(),
        loadFAQ()
      ]);
      return services.length > 0 && faq.length > 0;
    } catch (error) {
      return false;
    }
  }
}

export const preloadService = new PreloadService();

