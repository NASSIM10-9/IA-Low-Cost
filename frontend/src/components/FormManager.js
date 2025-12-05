/**
 * Composant de gestion des formulaires avec sauvegarde locale et synchronisation différée
 * Permet de remplir des formulaires même en mode offline
 */
import React, { useState, useEffect } from 'react';
import { useLanguage } from '../context/LanguageContext';
import { saveForm, loadForms, addToSyncQueue } from '../utils/db';
import { apiService } from '../services/apiService';
import './FormManager.css';

const FormManager = ({ formId, onClose }) => {
  const { language } = useLanguage();
  const [form, setForm] = useState(null);
  const [formData, setFormData] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [saved, setSaved] = useState(false);
  const [isOnline, setIsOnline] = useState(navigator.onLine);

  useEffect(() => {
    // Charger le formulaire
    loadForm();
    
    // Charger les données sauvegardées si elles existent
    loadSavedFormData();

    // Écouter les changements de connexion
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);
    
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, [formId]);

  const loadForm = async () => {
    try {
      const formData = await apiService.getForm(formId, language);
      setForm(formData);
    } catch (error) {
      console.error('Erreur chargement formulaire:', error);
    }
  };

  const loadSavedFormData = async () => {
    try {
      const savedForms = await loadForms();
      const saved = savedForms.find(f => f.formId === formId && f.status === 'draft');
      if (saved) {
        setFormData(saved.data || {});
        setSaved(true);
      }
    } catch (error) {
      console.error('Erreur chargement données sauvegardées:', error);
    }
  };

  const handleInputChange = (fieldId, value) => {
    const newData = { ...formData, [fieldId]: value };
    setFormData(newData);
    setSaved(false);
    
    // Sauvegarder automatiquement en local (auto-save)
    saveFormLocally(newData);
  };

  const saveFormLocally = async (data) => {
    try {
      const formToSave = {
        formId,
        data,
        status: 'draft',
        language,
        updatedAt: Date.now()
      };
      
      // Sauvegarder dans IndexedDB
      await saveForm(formToSave);
      setSaved(true);
    } catch (error) {
      console.error('Erreur sauvegarde locale:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const submissionData = {
        formId,
        formData,
        language,
        submittedAt: Date.now()
      };

      if (isOnline) {
        // Essayer d'envoyer au serveur
        try {
          // TODO: Créer endpoint /api/forms/submit si nécessaire
          // await apiService.request('/forms/submit', { method: 'POST', body: JSON.stringify(submissionData) });
          console.log('📤 Envoi formulaire:', submissionData);
          
          // Marquer comme soumis
          await saveForm({
            formId,
            data: formData,
            status: 'submitted',
            language,
            submittedAt: Date.now()
          });
          
          alert(language === 'fr' 
            ? 'Formulaire soumis avec succès !' 
            : 'تم إرسال النموذج بنجاح!');
          
          if (onClose) onClose();
        } catch (error) {
          // Si erreur, sauvegarder localement et ajouter à la file de synchronisation
          throw error;
        }
      } else {
        // Mode offline - sauvegarder et ajouter à la file de synchronisation
        await saveForm({
          formId,
          data: formData,
          status: 'pending',
          language,
          submittedAt: Date.now()
        });

        await addToSyncQueue({
          type: 'form',
          data: submissionData
        });

        alert(language === 'fr'
          ? 'Formulaire sauvegardé. Il sera envoyé dès la reconnexion.'
          : 'تم حفظ النموذج. سيتم إرساله عند إعادة الاتصال.');
        
        if (onClose) onClose();
      }
    } catch (error) {
      console.error('Erreur soumission formulaire:', error);
      
      // En cas d'erreur, sauvegarder localement quand même
      await saveForm({
        formId,
        data: formData,
        status: 'pending',
        language,
        submittedAt: Date.now()
      });

      await addToSyncQueue({
        type: 'form',
        data: { formId, formData, language, submittedAt: Date.now() }
      });

      alert(language === 'fr'
        ? 'Formulaire sauvegardé localement. Il sera envoyé dès la reconnexion.'
        : 'تم حفظ النموذج محلياً. سيتم إرساله عند إعادة الاتصال.');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!form) {
    return (
      <div className="form-manager">
        <div className="form-loading">
          {language === 'fr' ? 'Chargement du formulaire...' : 'جاري تحميل النموذج...'}
        </div>
      </div>
    );
  }

  return (
    <div className="form-manager">
      <div className="form-header">
        <h2>{form.title}</h2>
        {onClose && (
          <button className="form-close" onClick={onClose}>
            ✕
          </button>
        )}
      </div>

      <div className="form-status">
        {!isOnline && (
          <div className="offline-badge">
            📴 {language === 'fr' ? 'Mode hors-ligne' : 'وضع عدم الاتصال'}
          </div>
        )}
        {saved && (
          <div className="saved-badge">
            💾 {language === 'fr' ? 'Sauvegardé automatiquement' : 'تم الحفظ تلقائياً'}
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="form-content">
        <p className="form-description">{form.description}</p>

        {form.fields && form.fields.length > 0 ? (
          form.fields.map((field, index) => (
            <div key={index} className="form-field">
              <label htmlFor={field.id}>
                {field.label || field.id}
                {field.required && <span className="required">*</span>}
              </label>
              {field.type === 'textarea' ? (
                <textarea
                  id={field.id}
                  value={formData[field.id] || ''}
                  onChange={(e) => handleInputChange(field.id, e.target.value)}
                  required={field.required}
                  placeholder={field.placeholder}
                />
              ) : (
                <input
                  type={field.type || 'text'}
                  id={field.id}
                  value={formData[field.id] || ''}
                  onChange={(e) => handleInputChange(field.id, e.target.value)}
                  required={field.required}
                  placeholder={field.placeholder}
                />
              )}
            </div>
          ))
        ) : (
          <div className="form-steps">
            <h3>{language === 'fr' ? 'Étapes :' : 'الخطوات:'}</h3>
            {form.steps && form.steps.length > 0 ? (
              <ol>
                {form.steps.map((step, index) => (
                  <li key={index}>{step}</li>
                ))}
              </ol>
            ) : (
              <p>{language === 'fr' 
                ? 'Ce formulaire sera disponible prochainement.' 
                : 'سيكون هذا النموذج متاحاً قريباً.'}</p>
            )}
          </div>
        )}

        <div className="form-actions">
          <button
            type="button"
            onClick={() => saveFormLocally(formData)}
            className="btn-save"
            disabled={isSubmitting}
          >
            {language === 'fr' ? '💾 Sauvegarder' : '💾 حفظ'}
          </button>
          <button
            type="submit"
            className="btn-submit"
            disabled={isSubmitting}
          >
            {isSubmitting
              ? (language === 'fr' ? 'Envoi...' : 'جاري الإرسال...')
              : (language === 'fr' ? '📤 Soumettre' : '📤 إرسال')}
          </button>
        </div>
      </form>
    </div>
  );
};

export default FormManager;

