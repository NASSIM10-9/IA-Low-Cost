import React from 'react';
import './OfflineIndicator.css';

const OfflineIndicator = ({ isOnline, connectionQuality, language }) => {
  // Ne rien afficher si connexion bonne
  if (isOnline && connectionQuality === 'good') return null;

  const getIndicatorContent = () => {
    if (!isOnline || connectionQuality === 'offline') {
      return {
        icon: '📡',
        text: language === 'fr'
          ? 'Mode hors-ligne - Tous les services accessibles via le cache'
          : 'وضع عدم الاتصال - جميع الخدمات متاحة عبر الذاكرة المؤقتة',
        className: 'offline'
      };
    } else if (connectionQuality === 'slow') {
      return {
        icon: '🐌',
        text: language === 'fr'
          ? 'Connexion lente - Services accessibles via le cache'
          : 'اتصال بطيء - الخدمات متاحة عبر الذاكرة المؤقتة',
        className: 'slow'
      };
    }
    return null;
  };

  const content = getIndicatorContent();
  if (!content) return null;

  return (
    <div className={`connection-indicator ${content.className}`}>
      <span className="indicator-icon">{content.icon}</span>
      <span className="indicator-text">{content.text}</span>
      <div className="indicator-tooltip">
        {language === 'fr'
          ? 'L\'application fonctionne avec le cache local pour une meilleure expérience'
          : 'التطبيق يعمل مع الذاكرة المؤقتة المحلية لتجربة أفضل'}
      </div>
    </div>
  );
};

export default OfflineIndicator;

