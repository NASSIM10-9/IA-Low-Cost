import React, { useMemo } from 'react';
import { useLanguage } from '../context/LanguageContext';
import './ServiceList.css';

const ServiceList = React.memo(({ services, fromCache, connectionQuality }) => {
  const { language } = useLanguage();

  // S'assurer que services est toujours un tableau (memoized pour performance)
  const servicesArray = useMemo(() => {
    return Array.isArray(services) ? services : [];
  }, [services]);

  if (servicesArray.length === 0) {
    return (
      <div className="service-list">
        <h2>
          {language === 'fr' ? 'Services disponibles' : 'الخدمات المتاحة'}
        </h2>
        <p className="loading-text">
          {language === 'fr' 
            ? 'Chargement des services... (Fonctionne même hors-ligne)' 
            : 'جاري تحميل الخدمات... (يعمل حتى بدون اتصال)'}
        </p>
        {fromCache && (
          <div className="offline-notice">
            💾 {language === 'fr' 
              ? 'Services chargés depuis le cache local' 
              : 'الخدمات المحملة من الذاكرة المؤقتة المحلية'}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="service-list">
      <div className="service-list-header">
        <h2>
          {language === 'fr' ? 'Services disponibles' : 'الخدمات المتاحة'}
        </h2>
        {fromCache && (
          <div className="cache-badge" title={language === 'fr' ? 'Données depuis le cache' : 'البيانات من الذاكرة المؤقتة'}>
            💾 {language === 'fr' ? 'Cache' : 'مخزن مؤقت'}
          </div>
        )}
        {connectionQuality === 'slow' && (
          <div className="slow-connection-badge" title={language === 'fr' ? 'Connexion lente détectée' : 'تم اكتشاف اتصال بطيء'}>
            🐌 {language === 'fr' ? 'Connexion lente' : 'اتصال بطيء'}
          </div>
        )}
      </div>
      <div className="services-grid">
        {servicesArray.map((service) => (
          <div key={service.id} className="service-card">
            <h3 className="service-title">{service.title}</h3>
            <p className="service-description">{service.description}</p>
            
            <div className="service-details">
              <div className="service-section">
                <h4>
                  {language === 'fr' ? 'Étapes :' : 'الخطوات:'}
                </h4>
                <ul>
                  {Array.isArray(service.steps) && service.steps.length > 0 ? (
                    service.steps.map((step, idx) => (
                      <li key={idx}>{step}</li>
                    ))
                  ) : (
                    <li>{language === 'fr' ? 'Aucune étape disponible' : 'لا توجد خطوات متاحة'}</li>
                  )}
                </ul>
              </div>
              
              <div className="service-section">
                <h4>
                  {language === 'fr' ? 'Documents :' : 'الوثائق:'}
                </h4>
                <ul>
                  {Array.isArray(service.documents) && service.documents.length > 0 ? (
                    service.documents.map((doc, idx) => (
                      <li key={idx}>{doc}</li>
                    ))
                  ) : (
                    <li>{language === 'fr' ? 'Aucun document requis' : 'لا توجد وثائق مطلوبة'}</li>
                  )}
                </ul>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
});

ServiceList.displayName = 'ServiceList';

export default ServiceList;

